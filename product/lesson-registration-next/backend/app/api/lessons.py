"""L01–L07 HTTP layer (OpenAPI 17.5)."""
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.api.contract_body import LATEST_EMPTY, contract_body, latest_create_semantic, latest_save_semantic
from app.api.envelope import success
from app.api.identity import csrf_guard, current_auth
from app.schemas.requests import F01Request, L01Request, L04Request, L05Request
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.lesson.files import FileService
from app.services.lesson.service import LessonService

router = APIRouter()


def files(request: Request) -> FileService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return FileService(services, request.app.state.settings)


def lessons(request: Request, file_service: FileService = Depends(files)) -> LessonService:
    return LessonService(request.app.state.services, file_service)


def _materials(items) -> list[dict]:
    return [{"url": m.url, "targets": list(m.targets), **({"purpose": m.purpose} if m.purpose is not None else {}), **({"original_filename": m.original_filename} if m.original_filename is not None else {})} for m in items]


@router.post("/lessons")
def l01_create(request: Request, ctx: AuthContext = Depends(csrf_guard),
               body: L01Request = Depends(contract_body("L01", L01Request, (latest_create_semantic, LATEST_EMPTY))),
               svc: LessonService = Depends(lessons)):
    lesson_id = svc.create(ctx.account.id, request.state.request_id, body.snapshot_type, body.content,
                           _materials(body.materials))
    return JSONResponse(success({"lesson_id": str(lesson_id)}, "레슨이 생성되었습니다."), status_code=201,
                        headers={"Location": f"/lessons/{lesson_id}"})


@router.get("/lessons")
def l02_list(ctx: AuthContext = Depends(current_auth), svc: LessonService = Depends(lessons)):
    return success(svc.list_lessons(ctx.account.id), "조회되었습니다.")


@router.get("/lessons/{lesson_id}")
def l03_get(lesson_id: UUID, ctx: AuthContext = Depends(current_auth), svc: LessonService = Depends(lessons)):
    return success(svc.get(ctx.account.id, lesson_id), "조회되었습니다.")


@router.put("/lessons/{lesson_id}/draft")
def l04_save_draft(lesson_id: UUID, request: Request, ctx: AuthContext = Depends(csrf_guard),
                   body: L04Request = Depends(contract_body("L04", L04Request)),
                   svc: LessonService = Depends(lessons)):
    svc.save(ctx.account.id, request.state.request_id, lesson_id, "draft", body.content, _materials(body.materials))
    return success(None, "초안이 저장되었습니다.")


@router.put("/lessons/{lesson_id}/latest")
def l05_save_latest(lesson_id: UUID, request: Request, ctx: AuthContext = Depends(csrf_guard),
                    body: L05Request = Depends(contract_body("L05", L05Request, (latest_save_semantic, LATEST_EMPTY))),
                    svc: LessonService = Depends(lessons)):
    svc.save(ctx.account.id, request.state.request_id, lesson_id, "latest", body.content, _materials(body.materials))
    return success(None, "최신본이 저장되었습니다.")


@router.delete("/lessons/{lesson_id}")
def l06_retire(lesson_id: UUID, request: Request, ctx: AuthContext = Depends(csrf_guard),
               svc: LessonService = Depends(lessons)):
    svc.retire(ctx.account.id, request.state.request_id, lesson_id)
    return success(None, "레슨이 삭제되었습니다.")


@router.post("/materials/uploads")
def f01_upload_grant(ctx: AuthContext = Depends(csrf_guard),
                     body: F01Request = Depends(contract_body("F01", F01Request)),
                     svc: FileService = Depends(files)):
    data = svc.grant(ctx.account.id, body.size_bytes, body.media_type, body.sha256)
    return JSONResponse(success(data, "업로드 권한이 발급되었습니다."), status_code=201)


@router.get("/materials/{file_id}")
def f02_read(file_id: UUID, ctx: AuthContext = Depends(current_auth), svc: FileService = Depends(files)):
    return RedirectResponse(svc.read_url(ctx.account.id, file_id), status_code=303,
                            headers={"Cache-Control": "no-store"})


@router.delete("/lessons/{lesson_id}/draft")
def l07_delete_draft(lesson_id: UUID, request: Request, ctx: AuthContext = Depends(csrf_guard),
                     svc: LessonService = Depends(lessons)):
    svc.delete_draft(ctx.account.id, request.state.request_id, lesson_id)
    return success(None, "초안이 삭제되었습니다.")
