"""Work API; W02 accepts before dispatching read work."""
from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import JSONResponse

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.identity import csrf_guard
from app.schemas.requests import W02Request
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.read_work import ReadWorkService

router = APIRouter()


@router.post("/external-targets/observe")
def w02_observe(request: Request, background: BackgroundTasks, ctx: AuthContext = Depends(csrf_guard),
                body: W02Request = Depends(contract_body("W02", W02Request))):
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    service = ReadWorkService(services, request.app.state.settings.external_execution_enabled)
    work_id = service.accept(ctx.account.id, request.state.request_id,
                             [(target.platform_id, target.lesson_id) for target in body.targets])
    background.add_task(service.run, ctx.account.id, work_id)
    return JSONResponse(success({"work_id": work_id}, "조회 요청이 접수되었습니다."), status_code=202,
                        headers={"Location": f"/works/{work_id}"}, background=background)
