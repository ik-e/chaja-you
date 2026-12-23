"""W01 HTTP layer (OpenAPI 17.5)."""

from fastapi import APIRouter, Depends, Request

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.identity import csrf_guard
from app.schemas.requests import W01Request
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.preparation.service import PreparationService

router = APIRouter()


def preparations(request: Request) -> PreparationService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return PreparationService(services, request.app.state.settings)


@router.post("/preparations")
def w01_prepare(
    request: Request,
    ctx: AuthContext = Depends(csrf_guard),
    body: W01Request = Depends(contract_body("W01", W01Request)),
    svc: PreparationService = Depends(preparations),
):
    data = svc.prepare(
        ctx.account.id,
        request.state.request_id,
        body.operation,
        [(t.lesson_id, t.platform_id) for t in body.targets],
    )
    return success(data, "준비되었습니다.")
