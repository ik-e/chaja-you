"""Data-minimised HTTP access records. Values are allowlisted, never payloads."""
import ipaddress
import json
import logging
from datetime import datetime, timezone
from time import monotonic
from uuid import uuid4

_LOG = logging.getLogger("uvicorn.error")
_METHODS = frozenset(("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"))
_ROUTES = frozenset(("auth", "account", "lessons", "platforms", "preparations",
                     "external-targets", "executions", "works", "imports",
                     "materials", "viewer", "health", "ready", "_internal"))
_REASONS = {
    400: "bad_request", 401: "authentication_required", 403: "forbidden",
    404: "not_found_or_not_disclosed", 405: "method_not_allowed",
    409: "conflict", 422: "unprocessable", 429: "rate_limited",
    500: "internal_error", 503: "unavailable",
}
_EXPLICIT = frozenset(("csrf_invalid", "account_retired", "release_mismatch", "login_bad_request",
                       "login_csrf_invalid", "login_rejected", "login_unavailable"))


def route_category(scope) -> str:
    # Before routing (release fence, viewer mounts) the same fixed category
    # list is applied to the submitted path in memory. No raw segments output.
    route = getattr(scope.get("route"), "path", "") or scope.get("path", "")
    first = route.split("/")[1] if route.startswith("/") else ""
    return first if first in _ROUTES else "unmatched"


def transport_peer(scope):
    try:
        return str(ipaddress.ip_address(scope["client"][0])) if scope.get("client") else None
    except (ValueError, TypeError, IndexError):
        return None


def record_access(request, request_id: str, status: int, elapsed: float) -> None:
    category = route_category(request.scope)
    peer = transport_peer(request.scope)
    account_id = getattr(request.state, "audit_account_id", None)
    reason = getattr(request.state, "audit_denial_reason", None)
    # State is set solely by successful server authentication/login and fixed
    # error handlers, not a header, submitted field, or parsed cookie.
    event = {
        "layer": "api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "peer_ip": peer,
        "source_kind": "transport_peer",
        "method": request.method if request.method in _METHODS else "OTHER",
        "route_category": category,
        "status": status,
        "duration_ms": round(elapsed * 1000, 3),
        "account_id": account_id if type(account_id) is int and account_id > 0 else None,
        "denial_reason": reason if reason in _EXPLICIT else (
            _REASONS.get(status, "client_error" if status < 500 else "server_error")
            if status >= 400 else None
        ),
    }
    _LOG.info("http_access %s", json.dumps(event, separators=(",", ":"), sort_keys=True))


class _NoRawProtocol(logging.Filter):
    """Uvicorn WebSocket handshake logs bypass --no-access-log."""
    def filter(self, record: logging.LogRecord) -> bool:
        return record.module not in {"websockets_impl", "websockets_sansio_impl", "wsproto_impl"}


def install_protocol_redaction() -> None:
    if not any(isinstance(item, _NoRawProtocol) for item in _LOG.filters):
        _LOG.addFilter(_NoRawProtocol())
    # The library's own debug/error protocol output may contain frames or
    # handshake material. Use explicit application outcome records instead.
    for name in ("websockets.server", "websockets.client"):
        logging.getLogger(name).disabled = True


class WebSocketAccessMiddleware:
    """Log WebSocket handshake outcome and connection duration without URL/grant."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return
        started = monotonic()
        request_id = uuid4().hex
        status = 500
        close_code = None

        async def observed_send(message):
            nonlocal status, close_code
            kind = message["type"]
            if kind == "websocket.accept":
                status = 101
                message = dict(message)
                message["headers"] = list(message.get("headers", [])) + [
                    (b"x-request-id", request_id.encode("ascii"))
                ]
            elif kind == "websocket.close":
                close_code = message.get("code")
                if status != 101:
                    status = 403
            elif kind == "websocket.http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, observed_send)
        finally:
            try:
                from starlette.requests import HTTPConnection
                connection = HTTPConnection(scope)
                peer = transport_peer(scope)
                account = getattr(connection.state, "audit_account_id", None)
                event = {
                    "layer": "api_websocket",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "request_id": request_id, "peer_ip": peer,
                    "source_kind": "transport_peer", "method": "GET",
                    "route_category": route_category(scope),
                    "status": status, "duration_ms": round((monotonic() - started) * 1000, 3),
                    "account_id": account if type(account) is int and account > 0 else None,
                    "close_code": close_code if type(close_code) is int else None,
                    "denial_reason": "websocket_handshake_rejected" if status >= 400 else None,
                }
                _LOG.info("http_access %s", json.dumps(event, separators=(",", ":"), sort_keys=True))
            except Exception:
                pass
