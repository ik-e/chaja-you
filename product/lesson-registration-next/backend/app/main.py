"""Composition root."""

import hmac
import os
import uuid
from collections.abc import Mapping
from contextlib import asynccontextmanager
from pathlib import Path
from time import monotonic

from uuid import UUID
from fastapi import FastAPI, HTTPException, Request, Response

from app.ai.runtime import AIRuntime
from app.api import identity, lessons, platforms, preparations, works
from app.api.envelope import success
from app.api.errors import install_error_handlers, internal_error_response
from app.config import Settings, load_settings
from app.observability.access_audit import WebSocketAccessMiddleware, install_protocol_redaction, record_access
from app.observability.metrics import HTTP_METRICS
from app.observability.service_metrics import METRICS
from app.services.container import Services
from app.services.errors import ServiceUnavailable
from app.services.incident import request_trace_id
from app.services.scheduled_listing import scheduled_listing_sweeper
from app.services.reference.schedule import reference_observation_sweeper
from app.services.work_recovery import recovery_sweeper

REQUEST_ID_HEADER = "X-Request-ID"


def create_app(
    settings: Settings | None = None, services: Services | None = None
) -> FastAPI:
    settings = settings or load_settings()
    install_protocol_redaction()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        current = app.state.services
        app.state.runtime_started = False
        if current is None:
            yield
            return
        current.materials_base_url = settings.materials_base_url
        with (
            recovery_sweeper(
                current,
                settings.work_recovery_sweep_seconds,
                settings.file_cleanup_grace_seconds,
            ),
            scheduled_listing_sweeper(current, settings.external_execution_enabled),
            reference_observation_sweeper(current, settings),
        ):
            app.state.runtime_started = True
            try:
                yield
            finally:
                app.state.runtime_started = False

    app = FastAPI(title="Chaja-you service API", lifespan=lifespan)
    app.state.settings = settings
    app.state.services = services
    app.state.runtime_started = False
    if services is not None:
        services.materials_base_url = settings.materials_base_url
    install_error_handlers(app)
    app.add_middleware(WebSocketAccessMiddleware)

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        rid = uuid.uuid4().hex
        request.state.request_id = rid
        scope = request_trace_id.set(rid)
        started = monotonic()
        status_code = 500
        try:
            HTTP_METRICS.start()
        except Exception:
            HTTP_METRICS.failure()  # telemetry must never change a business response
        try:
            release_id = getattr(request.app.state, 'release_id', None)
            response = (await _release_fence(request, call_next, release_id)
                        if release_id else await call_next(request))
            status_code = response.status_code
        except (
            Exception
        ) as exc:  # converted here so the 500 response still carries X-Request-ID
            response = internal_error_response(exc)
        finally:
            try:
                route = getattr(request.scope.get("route"), "path", "unmatched")
                HTTP_METRICS.finish(
                    route or "unmatched",
                    request.method,
                    status_code,
                    monotonic() - started,
                )
            except Exception:
                HTTP_METRICS.failure()
            try:
                record_access(request, rid, status_code, monotonic() - started)
            except Exception:
                HTTP_METRICS.failure()
            request_trace_id.reset(scope)
        response.headers[REQUEST_ID_HEADER] = rid
        return response

    @app.get("/_internal/metrics", include_in_schema=False)
    def metrics(request: Request):
        expected = settings.metrics_bearer_token
        if expected is None:
            raise HTTPException(status_code=404)
        supplied = request.headers.get("authorization", "")
        if not hmac.compare_digest(supplied, f"Bearer {expected}"):
            raise HTTPException(status_code=404)
        gauges = {}
        external_counters = {}
        current = request.app.state.services
        if current is not None:
            for component in (current.live_work, current.ai_runtime, current.browser_worker_client, current.ai_cost_budget):
                snapshot = getattr(component, "metric_snapshot", None)
                if snapshot:
                    try:
                        bundle = getattr(component, "observability_snapshot", None)
                        if component is current.browser_worker_client and bundle is not None:
                            values, external_counters = bundle()
                        else:
                            values = snapshot()
                        for name, value in values.items():
                            if value is not None:
                                gauges[name, (("service", "backend"),)] = value
                    except Exception:
                        HTTP_METRICS.failure()
                        if component is current.browser_worker_client:
                            gauges["browser_external_http_observation_up", (("service", "backend"),)] = 0
        return Response(
            HTTP_METRICS.exposition() + METRICS.exposition(gauges.items(), external_counters.items()),
            media_type="text/plain; version=0.0.4; charset=utf-8",
        )

    @app.get("/health")
    def health():
        return {
            "status": "bootstrap",
            "external": "enabled"
            if settings.external_execution_enabled
            else "disabled",
        }

    @app.get("/ready")
    def ready(request: Request):
        current = request.app.state.services
        if (
            current is None
            or not request.app.state.runtime_started
            or not settings.identity_configured
        ):
            raise ServiceUnavailable()
        if settings.external_execution_enabled and (
            current.external_access is None
            or current.external_commands is None
            or current.external_profiles is None
            or not getattr(current, "browser_isolated", False)
        ):
            raise ServiceUnavailable()
        worker = getattr(current, "browser_worker_client", None)
        if worker is not None:
            worker_ready = (worker.check_read_only_ready() if current.browser_read_only_workbench
                            else worker.check_ready(require_writes=settings.external_execution_enabled))
            if not worker_ready:
                raise ServiceUnavailable()
        try:
            from app.services.transaction import run_read

            run_read(current.uow_factory, lambda uow: uow.platforms.list_all())
        except Exception:
            raise ServiceUnavailable() from None
        return success({"ready": True}, "서비스를 사용할 수 있습니다.")

    app.include_router(identity.router)
    app.include_router(lessons.router)
    app.include_router(platforms.router)
    app.include_router(preparations.router)
    app.include_router(works.router)
    if services is not None:
        from app.adapters.browser.viewer import PlaywrightRemoteViewer
        from app.adapters.browser.viewer_http import viewer_routes, worker_viewer_routes
        from app.services.identity.service import IdentityService

        viewer = services.external_viewer
        if getattr(services, "browser_worker_client", None) is not None:

            def authenticate_proxy(token: str | None) -> int | None:
                if not token:
                    return None
                try:
                    return (
                        IdentityService(services, settings)
                        .authenticate(token)
                        .account.id
                    )
                except Exception:
                    return None

            app.router.routes.extend(
                worker_viewer_routes(
                    services.browser_worker_client,
                    authenticate_proxy,
                    settings.trusted_origins,
                )
            )
        if isinstance(viewer, PlaywrightRemoteViewer):

            def authenticate_viewer(token: str | None) -> int | None:
                if not token:
                    return None
                try:
                    return (
                        IdentityService(services, settings)
                        .authenticate(token)
                        .account.id
                    )
                except Exception:
                    return None

            app.router.routes.extend(
                viewer_routes(viewer, authenticate_viewer, settings.trusted_origins)
            )
    return app


def compose_browser_services(
    services: Services, env: Mapping[str, str], settings: Settings
) -> None:
    """Compose the Reference-bound read adapter and optional, same-origin login viewer.

    The isolated worker serves reads and has a Reference-driven write route. Writes still require both
    EXTERNAL_EXECUTION_ENABLED and the worker's host allowlist; the default support policy remains unverified.
    """
    root = env.get("BROWSER_PROFILE_ROOT")
    viewer_base = env.get("REMOTE_VIEWER_BASE_URL")
    hold_seconds = env.get("REMOTE_VIEWER_DIAGNOSTIC_HOLD_SECONDS", "0")
    if not hold_seconds.isdigit() or int(hold_seconds) > 600:
        raise ValueError("REMOTE_VIEWER_DIAGNOSTIC_HOLD_SECONDS must be between 0 and 600")
    services.viewer_diagnostic_hold_seconds = int(hold_seconds)
    worker_url, worker_token = (
        env.get("BROWSER_WORKER_URL"),
        env.get("BROWSER_WORKER_TOKEN"),
    )
    if worker_url or worker_token:
        if not worker_url or not worker_token or len(worker_token.encode()) < 32:
            raise ValueError(
                "BROWSER_WORKER_URL and a 32-byte BROWSER_WORKER_TOKEN are required together"
            )
        if viewer_base and (
            not settings.identity_configured
            or viewer_base.rstrip("/") not in settings.trusted_origins
        ):
            raise ValueError(
                "REMOTE_VIEWER_BASE_URL must be a trusted origin with service identity configured"
            )
        from app.adapters.browser.worker_client import BrowserWorkerClient
        from app.adapters.platform_seed import load_read_roles
        from app.runtime_browser import StoredReadProfiles
        from app.services.transaction import run_read

        profiles = StoredReadProfiles(services.uow_factory, load_read_roles())

        def keep_profile(account_id: int) -> bool:
            from app.services.profile_purge import retention_permitted
            return run_read(services.uow_factory, lambda uow: retention_permitted(uow, account_id))

        worker = BrowserWorkerClient(
            worker_url.rstrip("/"), worker_token, profiles, keep_profile, viewer_base
        )
        from urllib.parse import urlsplit

        viewer_parts = urlsplit(viewer_base or "")
        services.allow_local_http_viewer = bool(
            env.get("ALLOW_LOCAL_HTTP_VIEWER", "false").lower() == "true"
            and viewer_parts.scheme == "http"
            and viewer_parts.hostname in {"localhost", "127.0.0.1", "::1"}
            and viewer_base.rstrip("/") in settings.trusted_origins
        )
        from app.services.reference.service import local_mule_validation_enabled
        read_only_workbench = local_mule_validation_enabled(env, settings.trusted_origins)
        if read_only_workbench and (env.get("BROWSER_EXTERNAL_WRITES_ENABLED", "false").lower() != "false"
                                    or env.get("BROWSER_EXTERNAL_WRITE_HOSTS", "").strip()):
            raise ValueError("Local Mule read workbench cannot enable writes")
        services.browser_read_only_workbench = read_only_workbench
        worker_ready = (worker.check_read_only_ready() if read_only_workbench
                        else worker.check_ready(require_writes=settings.external_execution_enabled))
        if not worker_ready:
            raise ValueError("browser worker is not ready")
        services.external_profiles = worker
        services.external_access = worker
        services.external_commands = worker
        services.external_viewer = worker if viewer_base else None
        services.browser_worker_client = worker
        services.browser_isolated = True
        if settings.external_execution_enabled:
            # ReferenceService still has to prove purpose support before work is accepted. This
            # second gate only confirms the explicit deployment switch and isolated worker.
            services.write_admission = lambda uow, target, purpose: bool(
                not read_only_workbench and services.browser_isolated and services.browser_worker_client is worker
            )
        return
    if viewer_base:
        raise ValueError(
            "REMOTE_VIEWER_BASE_URL requires an isolated browser worker; configure "
            "BROWSER_WORKER_URL and BROWSER_WORKER_TOKEN"
        )
    if not root:
        if settings.external_execution_enabled:
            raise ValueError(
                "EXTERNAL_EXECUTION_ENABLED requires an isolated browser worker"
            )
        return

    # Playwright is currently composed in this API process. Do not mistake a dedicated profile directory
    # for process/container isolation; external browser work must stay off until the worker boundary exists.
    if settings.external_execution_enabled:
        raise ValueError(
            "EXTERNAL_EXECUTION_ENABLED requires an isolated browser worker"
        )

    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.adapters.browser.session import (
        ephemeral_opener,
        profile_opener,
        settings_from_env,
    )
    from app.adapters.browser.viewer import PlaywrightRemoteViewer, ViewerSettings
    from app.adapters.platform_seed import load_read_roles
    from app.adapters.profile_store import FileSystemProfileStore
    from app.runtime_browser import StoredReadProfiles, consent_opener

    root_path = Path(root)
    if not root_path.is_absolute():
        raise ValueError(
            "BROWSER_PROFILE_ROOT must be an absolute, dedicated directory"
        )

    browser_settings = settings_from_env(env)
    store = FileSystemProfileStore(root_path)
    profiles = StoredReadProfiles(services.uow_factory, load_read_roles())
    services.external_profiles = store
    if not profiles:
        if viewer_base:
            raise ValueError(
                "REMOTE_VIEWER_BASE_URL requires at least one compatible Reference"
            )
        return
    opener = consent_opener(
        services.uow_factory,
        persistent=profile_opener(store, browser_settings),
        temporary=ephemeral_opener(browser_settings),
    )

    viewer = None
    if viewer_base:
        if not settings.identity_configured:
            raise ValueError(
                "REMOTE_VIEWER_BASE_URL requires configured service identity"
            )
        if viewer_base.rstrip("/") not in settings.trusted_origins:
            raise ValueError(
                "REMOTE_VIEWER_BASE_URL must match an entry in TRUSTED_ORIGINS"
            )
        viewer = PlaywrightRemoteViewer(
            profiles,
            opener,
            ViewerSettings(
                base_url=viewer_base, max_sessions=settings.remote_viewer_max_sessions
            ),
            browser_settings,
        )

    from app.services.reference.service import local_mule_validation_enabled
    reader = PlaywrightReadAdapter(profiles, opener, browser_settings, live=viewer,
        mule_read_workbench=local_mule_validation_enabled(env,settings.trusted_origins))
    services.external_access = reader
    services.external_commands = reader
    services.external_viewer = viewer


def compose_model_provider(services: Services, settings: Settings, env: Mapping[str, str] | None = None) -> None:
    """Compose deterministic conversion and explicitly budgeted AI profiles (no caller activation)."""
    from app.services.preparation.engine import ConversionEngine, StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets

    rule_sets = list(candidate_rule_sets())
    services.ai_runtime = None
    services.ai_cost_budget = None
    services.model_provider = None
    services.converter = ConversionEngine(StaticRules(rule_sets))
    if settings.openai_api_key is None:
        return
    from app.adapters.openai_model import OpenAIResponsesProvider

    transport = None
    if env is not None and env.get("DEV_QA_AI_BUDGET_ENABLED") == "true":
        from pathlib import Path
        from app.ai.openai_budget import OpenAICostBudget

        if (settings.openai_model != "gpt-6-luna"
                or env.get("AI_MONTHLY_BUDGET_USD") != "20"
                or env.get("AI_STOP_AT_USD") != "18"
                or env.get("AI_BUDGET_LEDGER_PATH") != "/var/lib/chaja-you-dev/ai-budget/spend.sqlite3"):
            raise ValueError("development AI cost gate does not match its pinned policy")
        services.ai_cost_budget = OpenAICostBudget(
            Path(env["AI_BUDGET_LEDGER_PATH"]), model=settings.openai_model,
            monthly_budget_usd=20, stop_at_usd=18,
            max_input_tokens=32768, max_output_tokens=2048,
        )
        transport = services.ai_cost_budget.transport
    services.model_provider = OpenAIResponsesProvider(
        settings.openai_api_key, settings.openai_model, **({"transport": transport} if transport else {})
    )
    profiles = {}
    if settings.w03_max_input_tokens is not None and settings.w03_max_output_tokens is not None:
        from app.ai.work_recovery import recovery_profile
        profiles["w03-recovery-v1"] = recovery_profile(settings.w03_max_input_tokens, settings.w03_max_output_tokens)
    if settings.ma_max_input_tokens is not None and settings.ma_max_output_tokens is not None:
        from app.ai.reference_mapping import ma_profile
        profiles["ma-v1"] = ma_profile(settings.ma_max_input_tokens, settings.ma_max_output_tokens)
    if not profiles:
        return
    from app.services.identity.ai_consent import account_transfer_gate
    services.ai_runtime = AIRuntime(
        services.model_provider, profiles, services.clock,
        transfer_authorized=account_transfer_gate(services.uow_factory, settings.ai_transfer_policy_version),
    )


def compose_write_projection(services: Services) -> None:
    """Resolve approved semantic projections from the exact work Reference, not startup state."""
    from app.services.write_projection import reference_text_mappings

    services.write_mapping_resolver = reference_text_mappings



def create_runtime_app(env: Mapping[str, str] | None = None) -> FastAPI:
    """Compose configured R05 adapters only. No implicit mocks or external execution."""
    env = os.environ if env is None else env
    settings = load_settings(env)
    if not env.get("DB_DSN") or not settings.identity_configured:
        return _install_release_fence(create_app(settings), env.get("APP_RELEASE_ID"))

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
    from app.services.reference.service import ReviewedPurposeSupport
    from app.ports.types import Purpose
    from app.services.operations.digest import canonical_digest
    from pathlib import Path
    import json
    kmong_reference = json.loads((Path(__file__).parent / "adapters/platform_seed/references/kmong-v14.json").read_text(encoding="utf-8"))["reference"]
    services.support_policy = ReviewedPurposeSupport({
        ("https://kmong.com", 14, canonical_digest(kmong_reference)): frozenset(Purpose),
    })
    dev_qa_policy = env.get("DEV_QA_REFERENCE_POLICY_ENABLED", "false") == "true"
    if dev_qa_policy:
        from urllib.parse import urlsplit

        origin = env.get("PUBLIC_ORIGIN", "")
        parts = urlsplit(origin)
        from app.services.reference.service import development_qa_enabled
        if (env.get("EXTERNAL_EXECUTION_ENABLED") != "true"
                or env.get("BROWSER_EXTERNAL_WRITES_ENABLED") != "true"
                or env.get("DEV_QA_CELL_NAME") != "DevCell01"
                or not development_qa_enabled(env, settings.trusted_origins)
                or env.get("CHAJAYOU_DEV_QA_ORIGIN") != origin
                or env.get("REMOTE_VIEWER_BASE_URL") != origin
                or parts.scheme != "https" or not parts.hostname
                or not parts.hostname.endswith(".cloudfront.net") or parts.path or parts.query or parts.fragment):
            raise ValueError("development QA Reference policy requires the exact isolated DevCell01 HTTPS origin and Worker")
    from app.services.reference.service import LocalPlayaValidationSupport,local_playa_validation_enabled
    if local_playa_validation_enabled(env,settings.trusted_origins):
        playa_reference=json.loads((Path(__file__).parent / "adapters/platform_seed/references/hiphopplaya.json").read_text(encoding="utf8"))["reference"]
        services.support_policy=LocalPlayaValidationSupport(services.support_policy,playa_reference)
    from app.services.reference.service import LocalLEValidationSupport, local_le_validation_enabled
    if local_le_validation_enabled(env, settings.trusted_origins):
        le_reference = json.loads((Path(__file__).parent / "adapters/platform_seed/references/hiphople.json").read_text(encoding="utf8"))["reference"]
        services.support_policy = LocalLEValidationSupport(services.support_policy, le_reference)
    from app.services.reference.service import LocalMuleValidationSupport, local_mule_validation_enabled
    if local_mule_validation_enabled(env, settings.trusted_origins):
        mule_reference = json.loads((Path(__file__).parent / "adapters/platform_seed/references/mule.json").read_text(encoding="utf8"))["reference"]
        services.support_policy = LocalMuleValidationSupport(services.support_policy,mule_reference)
    from app.services.reference.service import LocalPrompieValidationSupport, local_platform_validation_enabled
    if local_platform_validation_enabled(env, settings.trusted_origins, "CHAJAYOU_TEST_PROMPIE_WORKBENCH_ENABLED"):
        prompie_reference = json.loads((Path(__file__).parent / "adapters/platform_seed/references/prompie.json").read_text(encoding="utf8"))["reference"]
        prompie_candidate = json.loads((Path(__file__).parent / "adapters/platform_seed/reference_candidates/prompie-v4.json").read_text(encoding="utf8"))["reference"]
        services.support_policy = LocalPrompieValidationSupport(services.support_policy, prompie_reference, candidate_reference=prompie_candidate,
            allow_write=env.get("CHAJAYOU_TEST_PROMPIE_WRITE_ENABLED", "false").lower() == "true")
    from app.services.reference.service import LocalSoomgoValidationSupport
    if local_platform_validation_enabled(env, settings.trusted_origins, "CHAJAYOU_TEST_SOOMGO_WORKBENCH_ENABLED"):
        soomgo_reference = json.loads((Path(__file__).parent / "adapters/platform_seed/references/soomgo.json").read_text(encoding="utf8"))["reference"]
        from app.adapters.browser.soomgo_services import SOOMGO_WRITE_ROUTES
        services.support_policy=LocalSoomgoValidationSupport(services.support_policy,soomgo_reference,
            allow_write=bool(SOOMGO_WRITE_ROUTES) and env.get("CHAJAYOU_TEST_SOOMGO_WRITE_ENABLED", "false").lower() == "true")
    from app.services.reference.service import LocalSoomgoQuoteValidationSupport
    if local_platform_validation_enabled(env, settings.trusted_origins, "CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED"):
        from app.adapters.browser.soomgo_quote import load_active_quote_reference
        quote_reference=load_active_quote_reference()
        services.support_policy=LocalSoomgoQuoteValidationSupport(services.support_policy,quote_reference,
            allow_quote_write=env.get("CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED","false").lower()=="true",
            allow_profile_write=env.get(f"CHAJAYOU_TEST_SOOMGO_V{quote_reference['version']}_PROFILE_WRITE_ENABLED","false").lower()=="true")
    from app.services.reference.service import DevelopmentQASupport, development_qa_enabled
    if dev_qa_policy and development_qa_enabled(env, settings.trusted_origins):
        from app.adapters.platform_seed import load_seeds
        from app.adapters.platform_seed.release_references import load_reviewed_release_seeds

        reviewed = {seed.homepage_url: seed.reference for seed in load_reviewed_release_seeds()}
        services.support_policy = DevelopmentQASupport(
            services.support_policy, {seed.homepage_url: seed.reference for seed in load_seeds()},
            reviewed_soomgo_reference=reviewed["https://soomgo.com"],
        )
    from app.services.reference.service import LocalMuleOwnerQASupport, local_mule_owner_qa_account
    if local_mule_owner_qa_account(env, settings.trusted_origins) is not None:
        services.support_policy = LocalMuleOwnerQASupport(services.support_policy)
    from app.services.reference.revision_support import VerifiedRevisionSupport
    services.support_policy = VerifiedRevisionSupport(services.support_policy, services.uow_factory)
    from app.services.reference.service import DiscontinuedPlatformSupport
    services.support_policy = DiscontinuedPlatformSupport(services.support_policy)
    compose_import_projector(services)
    if settings.openai_api_key and env.get("DEV_QA_AI_BUDGET_ENABLED") != "true":
        raise ValueError("OpenAI calls require the synchronous development cost gate")
    compose_model_provider(services, settings, env)
    compose_write_projection(services)
    compose_browser_services(services, env, settings)
    if services.browser_isolated and services.browser_worker_client is not None:
        services.reference_inspection = services.browser_worker_client.inspect_reference
    from app.services.operations.recovery_execution import compose_recovery_execution
    compose_recovery_execution(services, settings)
    if bucket := env.get("S3_BUCKET"):
        import boto3
        from botocore.config import Config

        from app.adapters.s3 import S3ObjectStorage, S3Settings

        if not settings.materials_base_url or not settings.upload_grant_budget_bytes:
            raise ValueError(
                "S3 requires MATERIALS_BASE_URL and UPLOAD_GRANT_BUDGET_BYTES"
            )
        s3_config = Config(signature_version="s3v4", s3={"addressing_style": "path"})
        client = boto3.client(
            "s3",
            region_name=env.get("AWS_REGION"),
            endpoint_url=env.get("S3_ENDPOINT_URL") or None,
            config=s3_config,
        )
        public_endpoint = env.get("S3_PUBLIC_ENDPOINT_URL")
        presign_client = (
            boto3.client("s3", region_name=env.get("AWS_REGION"), endpoint_url=public_endpoint,
                         config=s3_config)
            if public_endpoint
            else client
        )
        services.storage = S3ObjectStorage(client, S3Settings(bucket=bucket), presign_client)
        from app.services.lesson.files import FileService
        services.import_image = FileService(services, settings).import_observed_image
    runtime = create_app(settings, services)
    if env.get("CHAJAYOU_DEV_LOCAL_DEMO_ENABLED") == "true":
        from app.adapters.browser.local_demo import LocalDemoRelay, configured_owner
        demo_owner = configured_owner(env, settings.trusted_origins)
        if demo_owner is None:
            raise ValueError("local demo is not configured")
        from app.api.identity import csrf_guard
        from app.adapters.browser.viewer import VIEWER_KEYS, parse_input
        from app.adapters.browser.viewer_http import _PAGE
        from app.services.identity.service import IdentityService

        def authenticate_demo(token):
            return IdentityService(services, settings).authenticate(token).account.id

        LocalDemoRelay(demo_owner, env["CHAJAYOU_DEV_QA_ORIGIN"], authenticate_demo,
                       csrf_dependency=csrf_guard, page_template=_PAGE,
                       parse_event=parse_input, keys=VIEWER_KEYS).install(runtime)
        runtime.state.local_demo_enabled = True
    if services.browser_worker_client is not None and services.storage is not None:
        from fastapi import Header
        from app.adapters.browser.file_transfer import MaterialTransfer

        transfer = MaterialTransfer(services.storage, env["BROWSER_WORKER_TOKEN"])
        services.browser_worker_client.material_transfer = transfer

        @runtime.get("/internal/v1/browser-materials/{claim_id}/{file_id}", include_in_schema=False)
        def browser_material(claim_id: int, file_id: UUID,
                             authorization: str = Header(default=""),
                             x_material_ticket: str = Header(default="")):
            return transfer.respond(authorization, x_material_ticket, claim_id, file_id)
    return _install_release_fence(runtime, env.get("APP_RELEASE_ID"))


def _install_release_fence(app: FastAPI, release_id: str | None) -> FastAPI:
    """Bind API calls to the exact static client release during a dev rollout."""
    if not release_id:
        return app
    import re

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", release_id):
        raise ValueError("APP_RELEASE_ID is invalid")

    app.state.release_id = release_id
    return app


async def _release_fence(request: Request, call_next, release_id: str):
    import re
    from fastapi.responses import JSONResponse

    path = request.url.path
    # GIS posts to the same-origin login endpoint without a fetch header;
    # the Browser Worker fetches materials with its independent bearer + ticket.
    # A native img/video GET cannot add the SPA's release header. F02 still
    # authenticates the session, checks lesson ownership, and issues only a
    # short-lived read URL. F01 and every mutation keep the release fence.
    native_material_read = request.method == "GET" and re.fullmatch(
        r"/materials/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", path
    ) is not None
    # A native iframe/window GET has no SPA header. Viewer authentication,
    # ownership and one-time WebSocket permit remain enforced by its routes.
    native_viewer_read = request.method == "GET" and re.fullmatch(
        r"/viewer/[A-Za-z0-9_-]{43}", path
    ) is not None
    native_demo_read = (getattr(request.app.state, "local_demo_enabled", False) is True
                        and request.method == "GET"
                        and (path == "/viewer/local-demo/control"
                             or re.fullmatch(r"/viewer/local-demo/[A-Za-z0-9_-]{43}", path) is not None))
    exempt = (path in {"/health", "/ready", "/auth/google", "/_internal/metrics"}
              or path.startswith("/internal/v1/browser-materials/") or native_material_read or native_viewer_read or native_demo_read)
    if not exempt and request.headers.get("x-client-release") != release_id:
        request.state.audit_denial_reason = "release_mismatch"
        response = JSONResponse(
            {"code": "RELEASE_MISMATCH", "message": "클라이언트를 다시 불러와 주세요.", "data": None},
            status_code=409,
            headers={"Cache-Control": "no-store"},
        )
    else:
        response = await call_next(request)
    response.headers["X-Deployment-Release"] = release_id
    return response


def compose_import_projector(services: Services) -> None:
    """Install verified lesson detail mappings while preserving explicit adapter composition."""
    if services.import_projector is None:
        from app.services.import_projection import VerifiedDetailImportProjector

        services.import_projector = VerifiedDetailImportProjector()


app = create_runtime_app()
