"""P01 HTTP layer (OpenAPI 17.5: session required)."""

from fastapi import APIRouter, Depends, Request

from app.api.envelope import success
from app.api.identity import current_auth
from app.services.errors import ServiceUnavailable
from app.services.identity.service import AuthContext
from app.services.reference.service import ReferenceService

router = APIRouter()


def references(request: Request) -> ReferenceService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    return ReferenceService(services.uow_factory, services.support_policy)


@router.get("/platforms")
def p01_platforms(
    ctx: AuthContext = Depends(current_auth), svc: ReferenceService = Depends(references)
):
    return success(svc.list_platforms(), "조회되었습니다.")
