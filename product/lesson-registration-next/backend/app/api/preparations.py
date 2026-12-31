"""W01 HTTP layer (OpenAPI 17.5)."""
import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.identity import csrf_guard, current_auth
from app.schemas.requests import W01Request
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.preparation.service import PreparationService
from app.services.work_status import work_status

router = APIRouter()


def preparations(request: Request) -> PreparationService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return PreparationService(services, request.app.state.settings)


@router.get("/lessons/{lesson_id}/conversion-form/{platform_id}", include_in_schema=False)
def conversion_form_preview(request: Request, lesson_id: UUID, platform_id: int,
                            ctx: AuthContext = Depends(current_auth)):
    if os.environ.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=404)
    return success(preparations(request).preview_form(ctx.account.id, lesson_id, platform_id), "Form converted")


def _test_external_form(request, account_id, lesson_id, platform_id):
    from app.ports.types import LinkedDetail, Purpose
    from app.ports.external import ObservationScope, ObservationStatus, FieldState
    from app.services.reference.service import ReferenceService
    from app.services.transaction import run_read
    from app.services.errors import NotFound, Conflict
    from app.services.operations.safety import assert_safe_payload, UnsafePayload
    if os.environ.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=404)
    services=request.app.state.services
    lesson=run_read(services.uow_factory,lambda uow:uow.lessons.get(lesson_id,account_id))
    if lesson is None or lesson.retired_at is not None:raise NotFound()
    reference=ReferenceService(services.uow_factory,services.support_policy)
    groups=reference.groups();group=next((g for g in groups if g.anchor_id==platform_id),None)
    keys={"https://kmong.com":"kmong_form","https://hiphopplaya.com":"playa_form","https://hiphople.com":"le_form","https://prompie.com":"prompie_form","https://soomgo.com":"soomgo_form"}
    if group is None or group.homepage_url not in keys:raise NotFound()
    links=[entry for entry in lesson.applied or [] if entry.get("platform_id") in {r.id for r in group.rows}]
    if len(links)!=1:raise Conflict("연결된 등록물 하나를 먼저 선택해 주세요.")
    target=LinkedDetail(platform_id,lesson_id,links[0]["url"])
    snapshot,support=reference.snapshot(platform_id,Purpose.READ,target)
    if support.availability!="supported":raise Conflict("플랫폼 조회 지원이 확인되지 않았습니다.")
    result=services.external_commands.observe_existing(account_id,target,ObservationScope.DETAIL,snapshot.reference)
    key=keys[group.homepage_url]
    form=next((f.value for f in result.fields if f.field_id==key and f.state is FieldState.PRESENT),None)
    data={"status":result.status.value,"url":target.url,"reference_version":snapshot.version,"fields":form or {},"reason":result.reason_code,"platform_url":group.homepage_url}
    try:assert_safe_payload(data)
    except UnsafePayload:raise Conflict("안전하게 표시할 수 없는 조회 값입니다.")
    return data


@router.get("/lessons/{lesson_id}/external-detail/{platform_id}", include_in_schema=False)
def test_external_detail(request: Request, lesson_id: UUID, platform_id: int, ctx: AuthContext=Depends(current_auth)):
    return success(_test_external_form(request,ctx.account.id,lesson_id,platform_id),"External form observed")


@router.get("/lessons/{lesson_id}/reverse-conversion/{platform_id}", include_in_schema=False)
def test_reverse_conversion(request: Request, lesson_id: UUID, platform_id: int, ctx: AuthContext=Depends(current_auth)):
    from app.services.import_projection import project_kmong_form,project_prompie_form,project_soomgo_form
    from app.services.reference.service import ReferenceService, board_import_excluded
    services = request.app.state.services
    if os.environ.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=404)
    group = next((g for g in ReferenceService(services.uow_factory, services.support_policy).groups()
                  if g.anchor_id == platform_id), None)
    if group is not None and board_import_excluded(group.homepage_url):
        raise HTTPException(status_code=422, detail="Board reverse conversion is excluded")
    data=_test_external_form(request,ctx.account.id,lesson_id,platform_id)
    candidate={"https://kmong.com":project_kmong_form,"https://prompie.com":project_prompie_form,"https://soomgo.com":project_soomgo_form}[data["platform_url"]](data["fields"])
    return success({**data,"content":candidate.content if candidate else None,"media_urls":list(candidate.media_urls) if candidate else [],"limitations":list(candidate.limitations) if candidate else ["INSUFFICIENT_READBACK"]},"Reverse conversion preview")


@router.post("/preparations")
def w01_prepare(request: Request, ctx: AuthContext = Depends(csrf_guard),
                body: W01Request = Depends(contract_body("W01", W01Request)),
                svc: PreparationService = Depends(preparations)):
    if any(t.prompie_membership is not None for t in body.targets):
        from app.services.errors import Conflict
        from app.services.prompie_membership import prepare_membership
        if body.operation != "UPDATE" or len(body.targets)!=1 or any(t.soomgo_profile_source_lesson_id is not None for t in body.targets):
            raise Conflict("Service membership requires a separate approval.")
        t=body.targets[0]
        if t.lesson_id is not None or t.prompie_membership is None or t.observation_work_id is None:
            raise Conflict("Invalid service membership target.")
        return success(prepare_membership(svc,ctx.account.id,request.state.request_id,
            t.platform_id,t.observation_work_id,t.prompie_membership),"서비스 변경 준비 완료")
    from app.services.errors import Conflict
    if any(t.lesson_id is None for t in body.targets):
        raise Conflict("Lesson identity required.")
    observations = {(t.lesson_id,t.platform_id):{**work_status(svc._s,ctx.account.id,t.observation_work_id),
                      "work_id":t.observation_work_id}
                   for t in body.targets if t.observation_work_id is not None}
    data = svc.prepare(ctx.account.id, request.state.request_id, body.operation,
                       [(t.lesson_id, t.platform_id) for t in body.targets],
                       supplements={(t.lesson_id, t.platform_id): (t.supplement or {}, t.omit_materials)
                                    for t in body.targets if t.supplement or t.omit_materials},
                       update_fields={(t.lesson_id,t.platform_id):t.update_fields
                                      for t in body.targets if t.update_fields is not None},
                       observations=observations,
                       profile_sources={(t.lesson_id,t.platform_id):t.soomgo_profile_source_lesson_id
                                        for t in body.targets if t.soomgo_profile_source_lesson_id is not None})
    return success(data, "준비되었습니다.")
