"""Composition root."""

import os
import uuid
from collections.abc import Mapping
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request

from app.api import identity, lessons, platforms, preparations, works
from app.api.errors import install_error_handlers, internal_error_response
from app.config import Settings, load_settings
from app.services.container import Services
from app.services.incident import request_trace_id
from app.services.work_recovery import recovery_sweeper

REQUEST_ID_HEADER = "X-Request-ID"


def create_app(settings: Settings | None = None, services: Services | None = None) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        current = app.state.services
        if current is None:
            yield
            return
        with recovery_sweeper(current, settings.work_recovery_sweep_seconds):
            yield

    app = FastAPI(title="Chaja-you service API", lifespan=lifespan)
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
        return {
            "status": "bootstrap",
            "external": "enabled" if settings.external_execution_enabled else "disabled",
        }

    app.include_router(identity.router)
    app.include_router(lessons.router)
    app.include_router(platforms.router)
    app.include_router(preparations.router)
    app.include_router(works.router)
    return app


def create_runtime_app(env: Mapping[str, str] | None = None) -> FastAPI:
    """Compose configured R05 adapters only. No implicit mocks or external execution."""
    env = os.environ if env is None else env
    settings = load_settings(env)
    if not env.get("DB_DSN") or not settings.identity_configured:
        return create_app(settings)

    from app.adapters.google import GoogleIdTokenVerifier
    from app.adapters.postgres import (
        PostgresSettings,
        PostgresUnitOfWorkFactory,
        unresolved_work_inventory,
    )

    factory = PostgresUnitOfWorkFactory(PostgresSettings.from_env(env))
    services = Services(
        uow_factory=factory,
        google_verifier=GoogleIdTokenVerifier((settings.google_client_id,)),
        unresolved_work=unresolved_work_inventory(factory),
    )
    if root := env.get("BROWSER_PROFILE_ROOT"):
        from app.adapters.profile_store import FileSystemProfileStore

        if not Path(root).is_absolute():
            raise ValueError("BROWSER_PROFILE_ROOT must be an absolute, dedicated directory")
        services.external_profiles = FileSystemProfileStore(Path(root))
    if settings.external_execution_enabled:
        # Read-only platform observation (W02/I01, D8). Writes stay disabled inside the adapter.
        if services.external_profiles is None:
            raise ValueError("EXTERNAL_EXECUTION_ENABLED requires BROWSER_PROFILE_ROOT")
        from app.adapters.browser.reader import PlaywrightReadAdapter
        from app.adapters.browser.session import ephemeral_opener, profile_opener, settings_from_env
        from app.adapters.platform_seed import load_read_roles
        from app.runtime_browser import StoredReadProfiles, consent_opener

        browser = settings_from_env(env)
        reader = PlaywrightReadAdapter(
            StoredReadProfiles(factory, load_read_roles()),
            consent_opener(
                factory,
                persistent=profile_opener(services.external_profiles, browser),
                temporary=ephemeral_opener(browser),
            ),
            browser,
        )
        services.external_access = reader
        services.external_commands = reader
    if bucket := env.get("S3_BUCKET"):
        import boto3
        from botocore.config import Config

        from app.adapters.s3 import S3ObjectStorage, S3Settings

        if not settings.materials_base_url or not settings.upload_grant_budget_bytes:
            raise ValueError("S3 requires MATERIALS_BASE_URL and UPLOAD_GRANT_BUDGET_BYTES")
        client = boto3.client(
            "s3", region_name=env.get("AWS_REGION"), config=Config(signature_version="s3v4")
        )
        services.storage = S3ObjectStorage(client, S3Settings(bucket=bucket))
    return create_app(settings, services)


app = create_runtime_app()
