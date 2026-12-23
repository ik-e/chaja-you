"""Work API; W02 accepts before dispatching read work."""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Path, Request
from fastapi.responses import JSONResponse

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.identity import csrf_guard, current_auth
from app.schemas.requests import I01Request, W02Request, W03Request
from app.services.change_work import ChangeWorkService
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.read_work import ReadWorkService
from app.services.work_status import work_status

router = APIRouter()


@router.post("/external-targets/observe")
def w02_observe(
    request: Request,
    background: BackgroundTasks,
    ctx: AuthContext = Depends(csrf_guard),
    body: W02Request = Depends(contract_body("W02", W02Request)),
):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    service = ReadWorkService(services, request.app.state.settings.external_execution_enabled)
    work_id = service.accept(
        ctx.account.id,
        request.state.request_id,
        [(target.platform_id, target.lesson_id) for target in body.targets],
    )
    background.add_task(service.run, ctx.account.id, work_id)
    return JSONResponse(
        success({"work_id": work_id}, "조회 요청이 접수되었습니다."),
        status_code=202,
        headers={"Location": f"/works/{work_id}"},
        background=background,
    )


@router.get("/works/{work_id}")
def w04_get(
    request: Request,
    work_id: Annotated[int, Path(ge=1, le=9007199254740991)],
    ctx: AuthContext = Depends(current_auth),
):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return success(work_status(services, ctx.account.id, work_id), "조회되었습니다.")


def _change_work(request: Request) -> ChangeWorkService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return ChangeWorkService(services, request.app.state.settings.external_execution_enabled)


def _change_response(
    service: ChangeWorkService,
    account_id: int,
    acceptance: tuple[int, bool],
    background: BackgroundTasks,
) -> JSONResponse:
    work_id, dispatch = acceptance
    if dispatch:
        background.add_task(service.run, account_id, work_id)
    return JSONResponse(
        success({"work_id": work_id}, "작업 요청이 접수되었습니다."),
        status_code=202,
        headers={"Location": f"/works/{work_id}"},
        background=background,
    )


@router.post("/executions")
def w03_execute(
    request: Request,
    background: BackgroundTasks,
    ctx: AuthContext = Depends(csrf_guard),
    body: W03Request = Depends(contract_body("W03", W03Request)),
    service: ChangeWorkService = Depends(_change_work),
):
    account_id = ctx.account.id
    targets = [(target.lesson_id, target.platform_id) for target in body.targets]
    acceptance = service.accept_execution(
        account_id, request.state.request_id, body.preparation_id, targets
    )
    return _change_response(service, account_id, acceptance, background)


@router.post("/imports")
def i01_import(
    request: Request,
    background: BackgroundTasks,
    ctx: AuthContext = Depends(csrf_guard),
    body: I01Request = Depends(contract_body("I01", I01Request)),
    service: ChangeWorkService = Depends(_change_work),
):
    account_id = ctx.account.id
    targets = [(target.platform_id, target.url, target.lesson_id) for target in body.targets]
    acceptance = service.accept_import(account_id, request.state.request_id, body.work_id, targets)
    return _change_response(service, account_id, acceptance, background)
