"""Runnable R03 server on PostgreSQL (explicit MOCK environment only).

    LR_DATABASE_URL=postgresql://... python -m lesson_registration.app.pg_serve

Settings (environment only, never logged): LR_DATABASE_URL (required), LR_ENVIRONMENT (only ``mock``),
LR_BIND (loopback only, default 127.0.0.1), LR_PORT (default 8000), LR_WORKER_INTERVAL (seconds, default 2),
LR_ALLOWED_ORIGINS (comma separated exact browser origins such as http://127.0.0.1:5173; none by default).
Authentication is the synthetic ``X-Mock-Owner`` header accepted from loopback clients only; there is no
production authentication here, so the server refuses to bind a non-loopback address.
"""
import logging
import os
import re
import sys

from .errors import AppError
from .catalog import CapabilityCatalog
from .http import create_app
from .rule_evaluator import RuleEvaluator
from .mock_ports import MockExecutor, MockObserver, MockPreparer, MockRegistry, MockRuntime
from .store.pg_auth import PgAuth
from .store.pg_exec import PgExecution
from .store.pg_lessons import PgLessons
from .store.pg_result import PgResult
from .store.pg_retire import PgRetire
from .store.pg_worker import PgWorker
from .store.pg_works import PgWorks
from .store.postgres import PostgresStore

LOOPBACK = ("127.0.0.1", "::1", "localhost")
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


def build_services(dsn, *, registry=None, preparer=None, runtime=None, executor=None, evaluator=None):
    """Compose every R03 service on one store. Ports default to the MOCK ones; inject real ports to replace them."""
    store = PostgresStore(dsn)
    auth = PgAuth(store, runtime or MockRuntime(store))
    execution = PgExecution(store, auth, executor or MockExecutor())
    result = PgResult(store, evaluator or RuleEvaluator(MockObserver()))
    services = {"store": store, "auth": auth, "exec": execution, "result": result,
                "lessons": PgLessons(store), "works": PgWorks(store, registry or MockRegistry(),
                                                              preparer or MockPreparer()),
                "retire": PgRetire(store, auth)}
    services["catalog"] = CapabilityCatalog(store, registry or MockRegistry())
    services["worker"] = PgWorker(store, execution, result)
    return services


def build_app(services, allowed_origins=()):
    app = create_app(NullCoordinator(), dev_owner_header=True, allowed_origins=tuple(allowed_origins),
                     lessons_v03=services["lessons"],
                     works_v03=services["works"], auth_v03=services["auth"], result_v03=services["result"],
                     retire_v03=services["retire"], catalog_v03=services["catalog"])

    @app.get("/healthz")
    def healthz():
        from starlette.responses import JSONResponse
        try:
            with services["store"].transaction() as conn:
                conn.execute("SELECT 1")
        except AppError:
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return JSONResponse({"status": "ok", "environment": "mock"})

    return app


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
    origins = [o.strip() for o in env.get("LR_ALLOWED_ORIGINS", "").split(",") if o.strip()]
    for origin in origins:
        if not _ORIGIN.fullmatch(origin) or origin.startswith("http://") and not any(
                origin.startswith(f"http://{h}") for h in ("127.0.0.1", "localhost", "[::1]")):
            raise ValueError("LR_ALLOWED_ORIGINS needs exact origins (https, or http on loopback only)")
    return {"dsn": dsn, "bind": bind, "port": port, "interval": interval, "origins": origins}


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    try:
        config = read_config()
    except ValueError as exc:  # message never contains the DSN
        print(f"r03-server: configuration error: {exc}", file=sys.stderr)
        return 2
    import uvicorn
    services = build_services(config["dsn"])
    services["worker"].start(config["interval"])
    print(f"R03 mock API (PostgreSQL): http://{config['bind']}:{config['port']}", flush=True)
    try:
        uvicorn.run(build_app(services, config["origins"]), host=config["bind"], port=config["port"], access_log=False, ws="none")
    finally:
        services["worker"].stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
