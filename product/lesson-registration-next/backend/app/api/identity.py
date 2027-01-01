"""A01–A05 HTTP layer (OpenAPI 17.5). Auth gate and CSRF guard are reused by every protected route."""
import hmac
from urllib.parse import parse_qsl

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.api.errors import ApiError
from app.schemas.requests import A05Request
from app.services.errors import CsrfInvalid, ServiceUnavailable
from app.services.identity.service import AuthContext, IdentityService, LoginError, LoginRejected
from app.services.identity.session import SESSION_TTL_SECONDS, csrf_matches

router = APIRouter()

SESSION_COOKIE = "session"
CSRF_COOKIE = "XSRF-TOKEN"
CSRF_HEADER = "X-CSRF-Token"
_A01_FIELDS = {"credential", "g_csrf_token", "client_id"}


# ---------- wiring ----------
def identity(request: Request) -> IdentityService:
    services = request.app.state.services
    if services is None:
        raise ServiceUnavailable()
    cached = getattr(request.app.state, "identity", None)
    if cached is None:
        cached = IdentityService(services, request.app.state.settings)
        request.app.state.identity = cached
    return cached


def current_auth(request: Request, svc: IdentityService = Depends(identity)) -> AuthContext:
    ctx = svc.authenticate(request.cookies.get(SESSION_COOKIE))
    request.state.audit_account_id = ctx.account.id
    return ctx


def _trusted_origin(request: Request) -> bool:
    return request.headers.get("origin") in request.app.state.settings.trusted_origins


def csrf_guard(request: Request, ctx: AuthContext = Depends(current_auth)) -> AuthContext:
    if not _trusted_origin(request):
        raise CsrfInvalid()
    if not csrf_matches(ctx.claims, request.cookies.get(CSRF_COOKIE), request.headers.get(CSRF_HEADER)):
        raise CsrfInvalid()
    return ctx


# ---------- cookies ----------
def _set_cookie(response: Response, request: Request, name: str, value: str, max_age: int, httponly: bool) -> None:
    response.set_cookie(name, value, max_age=max_age, path="/", secure=request.app.state.settings.cookie_secure,
                        httponly=httponly, samesite="lax")


def _issue_cookies(response: Response, request: Request, token: str, csrf: str) -> None:
    _set_cookie(response, request, SESSION_COOKIE, token, SESSION_TTL_SECONDS, True)
    _set_cookie(response, request, CSRF_COOKIE, csrf, SESSION_TTL_SECONDS, False)


def _clear_cookies(response: Response, request: Request) -> None:
    _set_cookie(response, request, SESSION_COOKIE, "", 0, True)
    _set_cookie(response, request, CSRF_COOKIE, "", 0, False)


def _login_error(request: Request, code: LoginError) -> RedirectResponse:
    request.state.audit_denial_reason = {
        LoginError.BAD_REQUEST: "login_bad_request",
        LoginError.LOGIN_CSRF_INVALID: "login_csrf_invalid",
        LoginError.UNAVAILABLE: "login_unavailable",
    }.get(code, "login_rejected")
    return RedirectResponse(f"/login?error={code.value}", status_code=303, headers={"Cache-Control": "no-store"})


# ---------- A01 ----------
def _parse_login_form(request: Request, raw: bytes) -> dict[str, str] | None:
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/x-www-form-urlencoded":
        return None
    try:
        pairs = parse_qsl(raw.decode("utf-8"), keep_blank_values=True, strict_parsing=True)
    except (UnicodeDecodeError, ValueError):
        return None
    form: dict[str, str] = {}
    for key, value in pairs:
        if key not in _A01_FIELDS:
            continue  # Google GIS adds fields (clientId, select_by, ...) over time; ignore what we don't use.
        if key in form:
            return None
        form[key] = value
    if not form.get("credential") or not form.get("g_csrf_token"):
        return None
    return form


@router.post("/auth/google")
async def a01_login(request: Request):
    form = _parse_login_form(request, await request.body())
    if form is None:
        return _login_error(request, LoginError.BAD_REQUEST)
    cookie = request.cookies.get("g_csrf_token")
    if not cookie or not hmac.compare_digest(cookie.encode("utf-8"), form["g_csrf_token"].encode("utf-8")):
        return _login_error(request, LoginError.LOGIN_CSRF_INVALID)
    try:
        svc = identity(request)
        account_id = svc.login(request.state.request_id, form["credential"])
        token, csrf = svc.codec.issue(account_id, request.app.state.services.clock())
    except LoginRejected as exc:
        return _login_error(request, exc.code)
    except ServiceUnavailable:
        return _login_error(request, LoginError.UNAVAILABLE)
    request.state.audit_account_id = account_id
    response = RedirectResponse("/", status_code=303, headers={"Cache-Control": "no-store"})
    _issue_cookies(response, request, token, csrf)
    return response


# ---------- A02 ----------
@router.get("/account")
def a02_account(ctx: AuthContext = Depends(current_auth), svc: IdentityService = Depends(identity)):
    return success({"settings": svc.settings_view(ctx)},
                   "인증되었습니다.")


# ---------- A05 ----------
@router.patch("/account/settings")
def a05_settings(request: Request, ctx: AuthContext = Depends(csrf_guard),
                 body: A05Request = Depends(contract_body("A05", A05Request)),
                 svc: IdentityService = Depends(identity)):
    consent = body.ai_data_transfer
    if consent is not None and consent.allowed:
        current = request.app.state.settings.ai_transfer_policy_version
        if current is None:
            raise ServiceUnavailable()
        if current != consent.policy_version:
            raise ApiError(400, "BAD_REQUEST", "현재 AI 데이터 전달 안내를 다시 확인해 주세요.")
    value = svc.update_settings(ctx, request.state.request_id, body.background_access,
                                consent.model_dump() if consent is not None else None)
    return success({"settings": value}, "설정이 변경되었습니다.")


# ---------- A04 ----------
@router.delete("/auth/session")
def a04_logout(request: Request, svc: IdentityService = Depends(identity)):
    if not _trusted_origin(request):
        raise CsrfInvalid()
    claims = svc.codec.verify(request.cookies.get(SESSION_COOKIE) or "", request.app.state.services.clock())
    if claims is not None:
        if not csrf_matches(claims, request.cookies.get(CSRF_COOKIE), request.headers.get(CSRF_HEADER)):
            raise CsrfInvalid()
        request.state.audit_account_id = claims.account_id
        svc.record_logout(claims.account_id, request.state.request_id)
    response = JSONResponse(success(None, "로그아웃되었습니다."))
    _clear_cookies(response, request)
    return response


# ---------- A03 ----------
@router.delete("/account")
def a03_retire(request: Request, ctx: AuthContext = Depends(csrf_guard), svc: IdentityService = Depends(identity)):
    svc.retire(ctx, request.state.request_id)
    response = JSONResponse(success(None, "계정이 폐기되었습니다."))
    _clear_cookies(response, request)
    return response
