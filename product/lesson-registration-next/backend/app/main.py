"""Composition root."""
import uuid

from fastapi import FastAPI, Request

from app.api import identity, lessons, platforms, preparations, works
from app.api.errors import install_error_handlers, internal_error_response
from app.config import Settings, load_settings
from app.services.container import Services
from app.services.incident import request_trace_id

REQUEST_ID_HEADER = "X-Request-ID"


def create_app(settings: Settings | None = None, services: Services | None = None) -> FastAPI:
    settings = settings or load_settings()
    app = FastAPI(title="Chaja-you service API")
    app.state.settings = settings
    app.state.services = services
    install_error_handlers(app)

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        rid = uuid.uuid4().hex
        request.state.request_id = rid
        scope = request_trace_id.set(rid)
        try:
            response = await call_next(request)
        except Exception as exc:  # converted here so the 500 response still carries X-Request-ID
            response = internal_error_response(exc)
        finally:
            request_trace_id.reset(scope)
        response.headers[REQUEST_ID_HEADER] = rid
        return response

    @app.get("/health")
    def health():
        return {"status": "bootstrap", "external": "enabled" if settings.external_execution_enabled else "disabled"}

    app.include_router(identity.router)
    app.include_router(lessons.router)
    app.include_router(platforms.router)
    app.include_router(preparations.router)
    app.include_router(works.router)
    return app


app = create_app()
