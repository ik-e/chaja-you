"""Error envelope mapping. Codes from AUTH-DETAILED / SERVICE-API-DETAILED 공통; internal details never exposed."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.envelope import error_body
from app.services.errors import (
    AccountRetired, AuthRequired, Conflict, CsrfInvalid, FileRejected, MutationUnknown, NotFound, ServiceInternalError,
    ServiceUnavailable, Unprocessable,
)

logger = logging.getLogger(__name__)

# Fallback code/message per status when the framework (not a service) produces the error.
_DEFAULTS: dict[int, tuple[str, str]] = {
    400: ("BAD_REQUEST", "요청 형식이 올바르지 않습니다."),
    401: ("AUTH_REQUIRED", "다시 로그인해 주세요."),
    404: ("NOT_FOUND", "대상을 찾을 수 없습니다."),
    405: ("METHOD_NOT_ALLOWED", "지원하지 않는 요청입니다."),
    500: ("INTERNAL_ERROR", "일시적인 오류가 발생했습니다."),
    503: ("UNAVAILABLE", "잠시 후 다시 시도해 주세요."),
}


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message


def _respond(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content=error_body(code, message))


def _default(status: int) -> JSONResponse:
    code, message = _DEFAULTS.get(status, _DEFAULTS[500] if status >= 500 else _DEFAULTS[400])
    return _respond(status, code, message)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError) -> JSONResponse:
        return _respond(exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, __: RequestValidationError) -> JSONResponse:
        return _default(400)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _default(exc.status_code)

    @app.exception_handler(AuthRequired)
    async def _auth(_: Request, __: AuthRequired) -> JSONResponse:
        return _default(401)

    @app.exception_handler(AccountRetired)
    async def _retired(request: Request, __: AccountRetired) -> JSONResponse:
        request.state.audit_denial_reason = "account_retired"
        return _respond(403, "ACCOUNT_RETIRED", "폐기된 계정입니다.")

    @app.exception_handler(CsrfInvalid)
    async def _csrf(request: Request, __: CsrfInvalid) -> JSONResponse:
        request.state.audit_denial_reason = "csrf_invalid"
        return _respond(403, "CSRF_INVALID", "요청을 확인할 수 없습니다. 페이지를 새로고침해 주세요.")

    @app.exception_handler(NotFound)
    async def _not_found(_: Request, __: NotFound) -> JSONResponse:
        return _default(404)

    @app.exception_handler(Conflict)
    async def _conflict(_: Request, exc: Conflict) -> JSONResponse:
        return _respond(409, "CONFLICT", exc.message)

    @app.exception_handler(Unprocessable)
    async def _unprocessable(_: Request, exc: Unprocessable) -> JSONResponse:
        return _respond(422, "UNPROCESSABLE", exc.message)

    @app.exception_handler(FileRejected)
    async def _file(_: Request, exc: FileRejected) -> JSONResponse:
        return _respond(exc.status, exc.code, exc.message)

    @app.exception_handler(MutationUnknown)
    async def _unknown(_: Request, __: MutationUnknown) -> JSONResponse:
        return _respond(503, "MUTATION_UNKNOWN", "처리 결과를 확인하지 못했습니다. 다시 조회해 확인해 주세요.")

    @app.exception_handler(ServiceUnavailable)
    async def _unavailable(_: Request, __: ServiceUnavailable) -> JSONResponse:
        return _default(503)

    @app.exception_handler(ServiceInternalError)
    async def _internal(_: Request, __: ServiceInternalError) -> JSONResponse:
        return _default(500)


def internal_error_response(exc: Exception) -> JSONResponse:
    """Unhandled exceptions: log type only (no message, may hold secrets) and return 500 envelope."""
    logger.error("unhandled error: %s", type(exc).__name__)
    return _default(500)
