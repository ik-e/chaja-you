"""Runnable R03 server on PostgreSQL (explicit MOCK environment only).

    LR_DATABASE_URL=postgresql://... python -m lesson_registration.app.pg_serve

Settings (environment only, never logged): LR_DATABASE_URL (required), LR_ENVIRONMENT (only ``mock``),
LR_BIND (loopback only, default 127.0.0.1), LR_PORT (default 8000), LR_WORKER_INTERVAL (seconds, default 2),
LR_ALLOWED_ORIGINS (comma separated exact browser origins such as http://127.0.0.1:5173; none by default),
LR_PORTS (``mock`` default: independent test only; ``integration``: R02's preparation and R05's facade, see
pg_integration), LR_R05_PORTS (with integration: ``package.module:factory`` or an explicit ``mock``),
LR_PREPARATION_PROVIDER (``mock`` default or explicit ``openai-responses``; the latter requires OPENAI_API_KEY,
OPENAI_MODEL and LR_OPENAI_SYNTHETIC_INPUT_CONFIRMED=true; values are never logged),
LR_AUTH_STATE_DIR (optional local MOCK retained-auth directory; Windows DPAPI CurrentUser only; requires
``LR_PORTS=integration`` and a non-MOCK R05 factory),
LR_WEB_DIR (R04's screen folder, e.g. web/: served on the same origin as the API and the Viewer, so one address is the
whole local MOCK; with it LR_ALLOWED_ORIGINS may be left out and defaults to this server's own address),
LR_MOCK_OWNER (the synthetic owner the served page's Viewer socket runs as when the page is opened without ?owner=),
LR_MOCK_ASSET_DIR (an existing folder of synthetic image files named by asset id; what R05 may read through
``host.read_approved_asset``, only for images the instructor approved).
Authentication is the synthetic ``X-Mock-Owner`` header accepted from loopback clients only; there is no
production authentication here, so the server refuses to bind a non-loopback address.
"""
import logging
import os
import inspect
import re
import sys
from uuid import UUID

from .errors import AppError
from .catalog import CapabilityCatalog
from .http import create_app
from .pg_integration import FACTORY, MOCK_LABELS, integration_ports
from .rule_evaluator import RuleEvaluator
from .mock_ports import MockExecutor, MockObserver, MockPreparer, MockRegistry, MockRuntime
from .store.pg_auth import PgAuth
from .store.pg_exec import PgExecution
from .store.pg_host import MockAssetSource, PgHost
from .store.pg_lessons import PgLessons
from .store.pg_result import PgResult
from .store.pg_retire import PgRetire
from .store.pg_worker import PgWorker
from .store.pg_works import PgWorks
from .store.postgres import PostgresStore

LOOPBACK = ("127.0.0.1", "::1", "localhost")
OWNER_COOKIE = "lr_mock_owner"  # the mock session of a served page: loopback only, never a production identity
_ORIGIN = re.compile(r"^https?://[A-Za-z0-9.-]+(:[0-9]{1,5})?$")  # scheme://host[:port], nothing else


class NullCoordinator:
    """This server has no legacy H1-H9 flow: those routes answer 404 instead of touching any SQLite code."""
    on_accepted = None

    def recover(self):
        pass

    def __getattr__(self, name):
        def unsupported(*args, **kwargs):
            raise AppError("NOT_FOUND", "지원하지 않는 경로입니다.")
        return unsupported


def build_services(dsn, *, registry=None, preparer=None, runtime=None, executor=None, evaluator=None,
                   port_labels=None, strict_proofs=False, asset_source=None, viewer_router=None,
                   auth_state_store=None):
    """Compose every R03 service on one store. Ports default to the MOCK ones; inject real ports to replace them."""
    store = PostgresStore(dsn)
    auth = PgAuth(store, runtime or MockRuntime(store), demo_retention=auth_state_store is not None)
    execution = PgExecution(store, auth, executor or MockExecutor())
    result = PgResult(store, evaluator or RuleEvaluator(MockObserver()), strict_proofs=strict_proofs)
    services = {"ports": dict(port_labels or MOCK_LABELS), "store": store, "auth": auth, "exec": execution, "result": result,
                "auth_state_store": auth_state_store,
                "lessons": PgLessons(store), "works": PgWorks(store, registry or MockRegistry(),
                                                              preparer or MockPreparer()),
                "retire": PgRetire(store, auth)}
    services["catalog"] = CapabilityCatalog(store, registry or MockRegistry())
    services["worker"] = PgWorker(store, execution, result,
                                  dispose_demo_work=auth.dispose_demo_work if auth.demo_retention else None)
    services["host"] = PgHost(store, auth, asset_source)
    services["viewer_router"] = viewer_router
    return services


def _viewer_owner(services):
    """The mock owner of a Viewer WebSocket: the same loopback-only X-Mock-Owner as the HTTP routes.

    A browser cannot put a header on a WebSocket by itself, so the screen's dev server (or a same-origin proxy) adds
    it. Production authentication is not here; this is for the local MOCK only."""
    async def resolve_owner(websocket):
        client = websocket.client
        if client is None or client.host not in ("127.0.0.1", "::1"):
            return None
        raw = websocket.headers.get("x-mock-owner") or websocket.cookies.get(OWNER_COOKIE)
        try:
            return str(UUID(raw)) if raw else None
        except ValueError:
            return None

    def authorize_access(owner, access_id, generation):
        return services["auth"].owns_access(owner, access_id, generation) is True

    def resolve_access(owner, grant, generation):
        return services["auth"].access_for_grant(owner, grant, generation)

    return resolve_owner, authorize_access, resolve_access


def build_app(services, allowed_origins=(), web_dir=None, mock_owner=None):
    app = create_app(NullCoordinator(), dev_owner_header=True, allowed_origins=tuple(allowed_origins),
                     lessons_v03=services["lessons"],
                     works_v03=services["works"], auth_v03=services["auth"], result_v03=services["result"],
                     retire_v03=services["retire"], catalog_v03=services["catalog"])

    factory = services.get("viewer_router")
    if factory is not None:
        origins = tuple(allowed_origins)
        if len(origins) != 1:  # the viewer accepts exactly the one screen origin: no guessing, no wildcard
            raise ValueError("the R05 viewer needs exactly one LR_ALLOWED_ORIGINS entry")
        resolve_owner, authorize_access, resolve_access = _viewer_owner(services)
        wanted = {"allowed_origin": origins[0], "resolve_owner": resolve_owner, "authorize_access": authorize_access,
                  "resolve_access": resolve_access,
                  "resolve_observer": services["exec"].live_browser_attempt}
        accepted = inspect.signature(factory).parameters  # an older factory without resolve_access still works
        app.include_router(factory(**{k: v for k, v in wanted.items() if k in accepted}))

    @app.get("/healthz")
    def healthz():
        from starlette.responses import JSONResponse
        try:
            with services["store"].transaction() as conn:
                conn.execute("SELECT 1")
        except AppError:
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return JSONResponse({"status": "ok", "environment": "mock", "ports": services["ports"]})

    if web_dir:
        _serve_screen(app, web_dir, mock_owner)
    return app


def _serve_screen(app, web_dir, default_owner):
    """Serve R04's screen on the same origin as the API and the Viewer (added last, so every API route wins).

    The page's mock owner comes from ``?owner=`` (the same value the page itself keeps) or ``LR_MOCK_OWNER`` and is set
    as a cookie so the Viewer's WebSocket, which the browser cannot give a header, runs as the same owner."""
    from pathlib import Path

    from starlette.responses import HTMLResponse
    from starlette.staticfiles import StaticFiles

    root = Path(web_dir).resolve()

    @app.get("/")
    def index(owner: str = ""):
        page = HTMLResponse((root / "index.html").read_text(encoding="utf-8"))
        for candidate in (owner, default_owner or ""):
            try:
                page.set_cookie(OWNER_COOKIE, str(UUID(candidate)), path="/", httponly=True, samesite="strict")
                break
            except ValueError:
                continue
        return page

    app.mount("/", StaticFiles(directory=str(root)), name="screen")


def read_config(env=os.environ):
    dsn = env.get("LR_DATABASE_URL", "").strip()
    if not dsn:
        raise ValueError("LR_DATABASE_URL is required")
    if env.get("LR_ENVIRONMENT", "mock") != "mock":
        raise ValueError("only the mock environment is supported")
    bind = env.get("LR_BIND", "127.0.0.1")
    if bind not in LOOPBACK:
        raise ValueError("LR_BIND must be a loopback address: there is no production authentication")
    try:
        port, interval = int(env.get("LR_PORT", "8000")), float(env.get("LR_WORKER_INTERVAL", "2"))
    except ValueError:
        raise ValueError("LR_PORT and LR_WORKER_INTERVAL must be numbers") from None
    if not 1 <= port <= 65535 or interval <= 0:
        raise ValueError("LR_PORT or LR_WORKER_INTERVAL is out of range")
    ports, r05 = env.get("LR_PORTS", "mock").strip(), env.get("LR_R05_PORTS", "").strip()
    if ports not in ("mock", "integration"):
        raise ValueError("LR_PORTS must be mock or integration")
    if ports == "mock" and r05:
        raise ValueError("LR_R05_PORTS is only used with LR_PORTS=integration")
    if ports == "integration" and r05 != "mock" and not FACTORY.fullmatch(r05):
        raise ValueError("LR_PORTS=integration needs LR_R05_PORTS=package.module:factory (or an explicit mock)")
    auth_state_dir = env.get("LR_AUTH_STATE_DIR", "").strip()
    if auth_state_dir and (ports != "integration" or r05 == "mock" or os.name != "nt"):
        raise ValueError("LR_AUTH_STATE_DIR is available only for the Windows local R05 integration runtime")
    preparation_provider = env.get("LR_PREPARATION_PROVIDER", "mock").strip()
    if preparation_provider not in ("mock", "openai-responses"):
        raise ValueError("LR_PREPARATION_PROVIDER must be mock or openai-responses")
    preparation = {"provider": preparation_provider}
    if preparation_provider == "openai-responses":
        api_key = env.get("OPENAI_API_KEY", "").strip()
        model = env.get("OPENAI_MODEL", "").strip()
        confirmed = env.get("LR_OPENAI_SYNTHETIC_INPUT_CONFIRMED", "").strip().lower() == "true"
        try:
            timeout = float(env.get("LR_OPENAI_TIMEOUT_SECONDS", "20"))
        except ValueError:
            raise ValueError("LR_OPENAI_TIMEOUT_SECONDS must be a number") from None
        if not api_key or not model or not confirmed or not 0 < timeout <= 120:
            raise ValueError("openai-responses requires credentials, model, bounded timeout and explicit synthetic-input confirmation")
        preparation = {"provider": preparation_provider, "api_key": api_key, "model": model,
                       "timeout_seconds": timeout, "synthetic_input_confirmed": True}
    asset_dir = env.get("LR_MOCK_ASSET_DIR", "").strip()
    if asset_dir and not os.path.isdir(asset_dir):
        raise ValueError("LR_MOCK_ASSET_DIR must be an existing folder")
    web_dir, mock_owner = env.get("LR_WEB_DIR", "").strip(), env.get("LR_MOCK_OWNER", "").strip()
    if web_dir and not os.path.isfile(os.path.join(web_dir, "index.html")):
        raise ValueError("LR_WEB_DIR must be a folder with an index.html")
    if mock_owner:
        try:
            mock_owner = str(UUID(mock_owner))
        except ValueError:
            raise ValueError("LR_MOCK_OWNER must be a UUID") from None
    origins = [o.strip() for o in env.get("LR_ALLOWED_ORIGINS", "").split(",") if o.strip()]
    for origin in origins:
        if not _ORIGIN.fullmatch(origin) or origin.startswith("http://") and not any(
                origin.startswith(f"http://{h}") for h in ("127.0.0.1", "localhost", "[::1]")):
            raise ValueError("LR_ALLOWED_ORIGINS needs exact origins (https, or http on loopback only)")
    if web_dir and not origins:  # the screen and the API are one address: that address is the one allowed origin
        host = {"::1": "[::1]"}.get(bind, bind)
        origins = [f"http://{host}:{port}"]
    return {"dsn": dsn, "bind": bind, "port": port, "interval": interval, "origins": origins, "ports": ports,
            "r05": r05, "preparation": preparation, "asset_dir": asset_dir,
            "auth_state_dir": auth_state_dir, "web_dir": web_dir, "mock_owner": mock_owner}


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    try:
        config = read_config()
    except ValueError as exc:  # message never contains the DSN
        print(f"r03-server: configuration error: {exc}", file=sys.stderr)
        return 2
    import uvicorn
    kwargs, labels, host = {}, None, None
    if config["ports"] == "integration":
        try:
            kwargs, labels, host = integration_ports(config["r05"], preparation_config=config["preparation"])
        except ValueError as exc:  # the message never contains values
            print(f"r03-server: integration ports: {exc}", file=sys.stderr)
            return 2
    elif config["preparation"]["provider"] == "openai-responses":
        from .pg_integration import MOCK_LABELS, build_preparer
        kwargs["preparer"] = build_preparer(config["preparation"])
        labels = {**MOCK_LABELS, "preparer": "r02+openai-responses"}
    if config["auth_state_dir"]:
        from .local_dpapi_auth_store import LocalDpapiAuthStateStore
        kwargs["auth_state_store"] = LocalDpapiAuthStateStore(config["auth_state_dir"])
    if config["asset_dir"]:
        kwargs["asset_source"] = MockAssetSource(config["asset_dir"])
    services = build_services(config["dsn"], port_labels=labels, **kwargs)
    if host is not None:
        host.bind(services)  # R05's viewer can reach the grant check and the cleanup report from here on
    print("ports:", ", ".join(f"{k}={v}" for k, v in services["ports"].items()), flush=True)
    services["worker"].start(config["interval"])
    print(f"R03 mock API (PostgreSQL): http://{config['bind']}:{config['port']}", flush=True)
    try:
        try:
            app = build_app(services, config["origins"], config["web_dir"] or None, config["mock_owner"] or None)
        except ValueError as exc:
            print(f"r03-server: viewer: {exc}", file=sys.stderr)
            return 2
        uvicorn.run(app, host=config["bind"], port=config["port"], access_log=False,
                    ws="websockets" if services.get("viewer_router") else "none")
    finally:
        services["worker"].stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
