"""Work API; W02 accepts before dispatching read work."""
import os
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Path, Request
from fastapi.responses import JSONResponse

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.identity import csrf_guard, current_auth
from app.schemas.requests import I01Request, W02Request, W03Request
from app.services.change_work import ChangeWorkService
from app.services.errors import Conflict, ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.read_work import ReadWorkService
from app.services.work_status import accepted, work_status
from app.services.transaction import run_read

from app.observability.service_metrics import METRICS

router = APIRouter()
METRICS.gauge_delta("work_pending", (("service", "backend"),), 0)


def _dispatch(background, runner, account_id, work_id):
    token = METRICS.dispatch_queued()
    labels = (("service", "backend"),)
    METRICS.gauge_delta("work_pending", labels, 1)

    def run():
        METRICS.gauge_delta("work_pending", labels, -1)
        METRICS.dispatch_finished(token, measure=True)
        runner(account_id, work_id)

    try:
        background.add_task(run)
    except BaseException:
        METRICS.gauge_delta("work_pending", labels, -1)
        METRICS.dispatch_finished(token, measure=False)
        raise



@router.post("/external-targets/observe")
def w02_observe(request: Request, background: BackgroundTasks, ctx: AuthContext = Depends(csrf_guard),
                body: W02Request = Depends(contract_body("W02", W02Request))):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    service = ReadWorkService(services, request.app.state.settings.external_execution_enabled)
    work_id = service.accept(ctx.account.id, request.state.request_id,
                             [(target.platform_id, target.lesson_id) for target in body.targets],
                               allow_login=body.allow_login)
    _dispatch(background, service.run, ctx.account.id, work_id)
    return JSONResponse(success({"work_id": work_id}, "조회 요청이 접수되었습니다."), status_code=202,
                        headers={"Location": f"/works/{work_id}"}, background=background)


@router.get("/works/{work_id}")
def w04_get(request: Request, work_id: Annotated[int, Path(ge=1, le=9007199254740991)],
            ctx: AuthContext = Depends(current_auth)):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return success(work_status(services, ctx.account.id, work_id), "조회되었습니다.")


@router.post("/works/{work_id}/cancel-login")
def w02_cancel_login(request: Request, work_id: Annotated[int, Path(ge=1, le=9007199254740991)],
                     ctx: AuthContext = Depends(csrf_guard)):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    owned, _ = run_read(services.uow_factory, lambda uow: accepted(uow, ctx.account.id, work_id))
    if owned.action != "W02":
        raise Conflict("조회 업무의 로그인 대기만 취소할 수 있습니다.")
    if not services.live_work.cancel_login(ctx.account.id, work_id, services.clock()):
        raise Conflict("로그인 대기가 끝났거나 조회 상태가 변경되었습니다. 상태를 확인해 주세요.")
    return success({"cancel_requested": True}, "로그인 취소가 요청되었습니다.")


@router.post("/works/{work_id}/targets/{goal_index}/cancel-login")
def w03_cancel_goal_login(request: Request, work_id: Annotated[int, Path(ge=1, le=9007199254740991)],
                          goal_index: Annotated[int, Path(ge=0, le=99)],
                          ctx: AuthContext = Depends(csrf_guard)):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    owned, _ = run_read(services.uow_factory, lambda uow: accepted(uow, ctx.account.id, work_id))
    if owned.action != "W03" or goal_index >= len(owned.data.get("targets", [])):
        raise Conflict("해당 W03 목표를 찾을 수 없습니다.")
    if not services.live_work.cancel_goal_login(ctx.account.id, work_id, goal_index, services.clock()):
        raise Conflict("해당 목표의 로그인 대기가 끝났거나 외부 작업이 시작되었습니다. 상태를 확인해 주세요.")
    return success({"goal_index": goal_index, "cancel_requested": True}, "목표의 로그인 취소가 요청되었습니다.")


def _test_worker(request: Request, account_id: int, work_id: int):
    if os.environ.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=404)
    services = request.app.state.services
    worker = getattr(services, "browser_worker_client", None)
    if worker is None:
        raise HTTPException(status_code=404)
    work_request, _ = run_read(services.uow_factory, lambda uow: accepted(uow, account_id, work_id))
    if work_request.action != "W03":
        raise HTTPException(status_code=404)
    return worker


@router.get("/works/{work_id}/test-preview", include_in_schema=False)
def test_preview(request: Request, work_id: Annotated[int, Path(ge=1)], seq: int | None = None,
                 ctx: AuthContext = Depends(current_auth)):
    worker = _test_worker(request, ctx.account.id, work_id)
    return JSONResponse(worker.test_preview(ctx.account.id, work_id, seq), headers={"Cache-Control": "no-store"})


@router.post("/works/{work_id}/test-preview/close", include_in_schema=False)
def close_test_preview(request: Request, work_id: Annotated[int, Path(ge=1)], ctx: AuthContext = Depends(csrf_guard)):
    worker = _test_worker(request, ctx.account.id, work_id)
    return JSONResponse(worker.close_test_preview(ctx.account.id, work_id), headers={"Cache-Control": "no-store"})


def _change_work(request: Request) -> ChangeWorkService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return ChangeWorkService(services, request.app.state.settings.external_execution_enabled)


def _change_response(service: ChangeWorkService, account_id: int, acceptance: tuple[int, bool],
                     background: BackgroundTasks) -> JSONResponse:
    work_id, dispatch = acceptance
    if dispatch:
        _dispatch(background, service.run, account_id, work_id)
    return JSONResponse(success({"work_id": work_id}, "작업 요청이 접수되었습니다."), status_code=202,
                        headers={"Location": f"/works/{work_id}"}, background=background)


@router.post("/executions")
def w03_execute(request: Request, background: BackgroundTasks, ctx: AuthContext = Depends(csrf_guard),
                body: W03Request = Depends(contract_body("W03", W03Request)),
                service: ChangeWorkService = Depends(_change_work)):
    account_id = ctx.account.id
    targets = [(target.lesson_id, target.platform_id) for target in body.targets]
    acceptance = service.accept_execution(account_id, request.state.request_id, body.preparation_id, targets)
    return _change_response(service, account_id, acceptance, background)


@router.post("/imports")
def i01_import(request: Request, background: BackgroundTasks, ctx: AuthContext = Depends(csrf_guard),
               body: I01Request = Depends(contract_body("I01", I01Request)),
               service: ChangeWorkService = Depends(_change_work)):
    account_id = ctx.account.id
    targets = [(target.platform_id, target.url, target.lesson_id) for target in body.targets]
    acceptance = service.accept_import(account_id, request.state.request_id, body.work_id, targets)
    return _change_response(service, account_id, acceptance, background)
