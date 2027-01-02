"""Isolated Playwright worker HTTP boundary.

This process has no database or application credentials. The API sends one pinned ReadProfile and
one bounded read request over the private worker network; writes are deliberately not exposed.
"""

from __future__ import annotations

import hmac
import itertools
import logging
import os
from contextlib import asynccontextmanager
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.browser.profile import ReadProfile
from app.observability.external_http import ExternalHttpMetrics
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.session import (
    ephemeral_opener,
    profile_opener,
    settings_from_env,
)
from app.adapters.browser.viewer import (
    PlaywrightRemoteViewer,
    ViewerSettings,
    ViewerUnavailable,
)
from app.adapters.browser.viewer_http import viewer_routes
from app.adapters.browser.writer import ReferenceBrowserWriter, _PLAYA_EDITOR_HOST
from app.adapters.browser.test_preview import TestPreview
from app.adapters.browser.recovery_session import RecoveryKey, RecoverySessions
from app.adapters.profile_store import FileSystemProfileStore
from app.ports.external import ObservationScope, ObservationStatus, Tri, WriteCommand
from app.ports.types import (
    CreateTarget,
    ExternalDetail,
    LinkedDetail,
    PlatformList,
    Purpose,
)


class WorkerBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RecoveryProofBody(WorkerBody):
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    work_record_id: int = Field(gt=0)
    first_claim_record_id: int = Field(gt=0)


class RecoveryFinishBody(WorkerBody):
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    work_record_id: int = Field(gt=0)
    claim_record_id: int = Field(gt=0)
    invocation_id: str = Field(min_length=1,max_length=128)


class RecoveryPromoteBody(RecoveryFinishBody):
    first_claim_record_id: int = Field(gt=0)


class RecoveryStepBody(WorkerBody):
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    work_record_id: int = Field(gt=0)
    claim_record_id: int = Field(gt=0)
    invocation_id: str = Field(min_length=1, max_length=128)
    tool_request: dict[str, Any]


class ReferenceInspectBody(WorkerBody):
    platform_id: int = Field(gt=0)
    row_id: int = Field(gt=0)
    version: int = Field(gt=0)
    digest: str = Field(pattern="^[a-f0-9]{64}$")
    homepage_url: str
    reference: dict[str, Any] | None = None  # exact persisted Reference, never model-supplied URLs


class ObserveBody(WorkerBody):
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    profile: dict[str, Any]
    work_record_id: int | None = Field(default=None, gt=0)
    keep_profile: bool
    target: dict[str, Any]
    purpose: str | None = None
    scope: str | None = None
    reference: dict[str, Any] | None = None
    existing_only: bool = False
    viewer_session_required: bool = False


class ViewerOpenBody(WorkerBody):
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    profile: dict[str, Any]
    work_record_id: int = Field(gt=0)
    target_url: str
    expires_at: datetime
    keep_profile: bool


class ViewerRevokeBody(WorkerBody):
    account_id: int = Field(gt=0)
    work_record_id: int | None = Field(default=None, gt=0)
    keep_profile: bool = False


class ExecuteBody(WorkerBody):
    claim_record_id: int = Field(gt=0)
    account_id: int = Field(gt=0)
    platform_id: int = Field(gt=0)
    profile: dict[str, Any]
    work_record_id: int = Field(gt=0)
    keep_profile: bool
    target: dict[str, Any]
    purpose: str
    reference_version: int = Field(gt=0)
    inputs: list[dict[str, Any]] = Field(default_factory=list)
    materials: list[dict[str, Any]] = Field(default_factory=list)
    material_ticket: str | None = Field(default=None, min_length=32, max_length=64)
    expected_effects: list[str]
    reference: dict[str, Any]
    allow_recovery: bool = False  # private API gate; not a user-supplied public field
    prompie_membership: dict[str, Any] | None = None
    prompie_service: dict[str, Any] | None = None
    locator_bindings: list[tuple[str,str,str]] = Field(default_factory=list, max_length=16)


def _profile(raw: dict[str, Any]) -> ReadProfile:
    value = dict(raw)
    # Anchor zero is the private account-level storage namespace, not a platform ID.
    value["anchor_id"] = 0
    value["extra_hosts"] = tuple(value.get("extra_hosts", ()))
    value["login_hosts"] = tuple(value.get("login_hosts", ()))
    for key in ("detail_fields", "status_selectors", "list_status_selectors"):
        if value.get(key) is None:
            value[key] = {} if key != "list_status_selectors" else None
    profile = ReadProfile(**value)
    from app.services.reference.service import DISCONTINUED_PLATFORM_ORIGINS, SUSPENDED_PLATFORM_ORIGINS
    if profile.origin in DISCONTINUED_PLATFORM_ORIGINS:
        raise HTTPException(status_code=403, detail="platform_support_discontinued")
    if profile.origin in SUSPENDED_PLATFORM_ORIGINS:
        raise HTTPException(status_code=403, detail="platform_support_suspended")
    return profile


def _target(raw: dict[str, Any]):
    kind = raw.get("kind")
    platform_id = raw.get("platform_id")
    if type(platform_id) is not int or platform_id < 1:
        raise ValueError("target")
    if kind == "create" and set(raw) == {"kind", "platform_id", "lesson_id"}:
        return CreateTarget(platform_id, UUID(raw["lesson_id"]))
    if kind == "list" and set(raw) == {"kind", "platform_id"}:
        return PlatformList(platform_id)
    if kind == "detail" and set(raw) == {"kind", "platform_id", "url", "lesson_id"}:
        return LinkedDetail(platform_id, UUID(raw["lesson_id"]), raw["url"])
    if kind == "external" and set(raw) == {"kind", "platform_id", "url"}:
        return ExternalDetail(platform_id, raw["url"])
    raise ValueError("target")


def _target_json(target) -> dict[str, Any]:
    if isinstance(target, PlatformList):
        return {"kind": "list", "platform_id": target.platform_id}
    if isinstance(target, LinkedDetail):
        return {
            "kind": "detail",
            "platform_id": target.platform_id,
            "lesson_id": str(target.lesson_id),
            "url": target.url,
        }
    if isinstance(target, ExternalDetail):
        return {
            "kind": "external",
            "platform_id": target.platform_id,
            "url": target.url,
        }
    raise ValueError("target")


def _profile_json(profile: ReadProfile) -> dict[str, Any]:
    return asdict(profile)


def _playa_headed_local(values) -> bool:
    """Explicit local validation only, not a production capability declaration."""
    origins = [x.strip() for x in values.get("TRUSTED_ORIGINS", "").split(",") if x.strip()]
    return (values.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() == "true"
            and values.get("CHAJAYOU_TEST_PLAYA_WORKBENCH_ENABLED", "false").lower() == "true"
            and bool(origins)
            and all(urlsplit(x).scheme == "http" and urlsplit(x).hostname in
                    ("127.0.0.1", "localhost", "::1") for x in origins))


def _soomgo_dev_candidate_enabled(values, origins) -> bool:
    """The private Worker receives these exact, existing DevCell01 loader values.

    The API admission policy separately verifies its development policy opt-in;
    the Worker does not accept a generic HTTPS origin or any local QA flags as
    proof of cloud deployment identity. Native writes remain gated by the
    configured platform write host, exact Reference digest, and typed target.
    """
    import re

    if (values.get("CHAJAYOU_DEPLOYMENT_ENV") != "development"
            or values.get("DEV_QA_CELL_NAME") != "DevCell01"
            or values.get("BROWSER_UPSTREAM_PROXY") != "egress-proxy:3128"
            or values.get("BROWSER_LOGIN_ALLOW_ANY_HOSTS") != "false"
            or len(origins) != 1):
        return False
    # Match the canonical HTTPS CloudFront origin installed by the dev loader,
    # not arbitrary origins, userinfo, paths, ports, or extra trusted origins.
    origin = origins[0]
    return re.fullmatch(r"https://[a-z0-9]+\.cloudfront\.net", origin) is not None


def create_browser_worker_app(env: dict[str, str] | None = None) -> FastAPI:
    from app.observability.access_audit import install_protocol_redaction

    install_protocol_redaction()
    values = os.environ if env is None else env
    token = values.get("BROWSER_WORKER_TOKEN", "")
    root = values.get("BROWSER_PROFILE_ROOT", "")
    if len(token.encode()) < 32 or not Path(root).is_absolute():
        raise ValueError("browser worker token and absolute profile root are required")
    browser = replace(settings_from_env(values), block_service_workers=True)
    from app.adapters.browser.native_recovery import load_reviewed_scopes
    recovery_scopes = load_reviewed_scopes(values.get("BROWSER_RECOVERY_SCOPES_JSON"))
    store = FileSystemProfileStore(Path(root))
    preview_enabled = values.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() == "true"
    from app.services.reference.service import local_mule_validation_enabled, local_platform_validation_enabled, local_mule_owner_qa_account
    origins=tuple(x.strip() for x in values.get("TRUSTED_ORIGINS","").split(",") if x.strip())
    mule_read_workbench = local_mule_validation_enabled(values,origins)
    mule_owner_qa_account = local_mule_owner_qa_account(values,origins)
    # Private RPC defense in depth: only the explicit loopback workbench or
    # the bounded DevCell01 deployment may execute the exact reviewed candidate.
    from app.services.operations.digest import canonical_digest
    soomgo_quote_pin=None
    local_soomgo_quote=local_platform_validation_enabled(
        values,origins,"CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED")
    dev_soomgo_quote=_soomgo_dev_candidate_enabled(values,origins)
    if local_soomgo_quote or dev_soomgo_quote:
        from app.adapters.browser.soomgo_quote import load_active_quote_reference, load_local_education_reference
        from app.services.reference.service import local_soomgo_education_validation_enabled
        education_local = local_soomgo_education_validation_enabled(values, origins)
        quote_reference=load_local_education_reference() if education_local else load_active_quote_reference()
        soomgo_quote_pin=(quote_reference["version"],canonical_digest(quote_reference))

    from app.adapters.browser.admission import BrowserAdmission, AdmissionDeferred
    capacity_raw = values.get("BROWSER_WORKER_MAX_CONTEXTS", "2")
    idle_raw = values.get("BROWSER_RETAIN_IDLE_SECONDS", "0")
    if not capacity_raw.isdigit() or not 1 <= int(capacity_raw) <= 2:
        raise ValueError("candidate browser capacity must be 1 or 2")
    if not idle_raw.isdigit() or not 0 <= int(idle_raw) <= 120:
        raise ValueError("candidate warm retention must be 0 to 120 seconds")
    admission = BrowserAdmission(int(capacity_raw), wait_seconds=15, max_waiters=8)
    previews = TestPreview()
    persistent = profile_opener(store, browser)
    temporary = ephemeral_opener(browser)
    headed = replace(browser, headless=False, virtual_display=True) if _playa_headed_local(values) else None
    headed_persistent = profile_opener(store, headed) if headed else None
    headed_temporary = ephemeral_opener(headed) if headed else None
    modes: dict[tuple[int, int | None], bool] = {}
    diagnostic_ids = itertools.count(-1, -1)  # existing-profile read only; never an operation ID
    profiles: dict[int, ReadProfile] = {}
    write_hosts = frozenset(
        host.strip().lower()
        for host in values.get("BROWSER_EXTERNAL_WRITE_HOSTS", "").split(",")
        if host.strip()
    )
    write_enabled = values.get(
        "BROWSER_EXTERNAL_WRITES_ENABLED", "false"
    ).lower() == "true" and bool(write_hosts)
    if mule_read_workbench and (values.get("BROWSER_EXTERNAL_WRITES_ENABLED", "false").lower() != "false" or write_hosts):
        raise ValueError("Local Mule read workbench cannot enable writes")

    from app.adapters.platform_seed import load_read_roles
    roles = load_read_roles()
    network_metrics = ExternalHttpMetrics(roles, {_PLAYA_EDITOR_HOST: "hiphopplaya"})

    def open_context(pw, account_id, platform_id, work_record_id, allowed_hosts):
        keep = modes.get((account_id, work_record_id), False)
        opener = ((headed_persistent if keep else headed_temporary) if headed is not None
                  else (persistent if keep else temporary))
        context = opener(pw, account_id, 0, work_record_id, allowed_hosts)
        network_metrics.install(context)
        return context

    def open_existing(pw, account_id, platform_id, work_record_id, allowed_hosts):
        opener = headed_persistent if headed is not None else persistent
        context = opener.open_existing(pw, account_id, 0, work_record_id, allowed_hosts)
        network_metrics.install(context)
        return context

    open_context.open_existing = open_existing
    open_context.admission = admission
    network_hosts = frozenset({host for origin, role in roles.items()
        for host in (urlsplit(origin).hostname, *role.get("extra_hosts", ()), *role.get("login_hosts", ())) if host}) | {_PLAYA_EDITOR_HOST}
    viewer = PlaywrightRemoteViewer(
        profiles,
        open_context,
        ViewerSettings(
            base_url=values.get(
                "BROWSER_VIEWER_INTERNAL_BASE", "https://browser-worker.invalid"
            ),
            max_sessions=int(capacity_raw),
            account_scoped=True,
            account_network_hosts=network_hosts,
            retained_idle_s=float(idle_raw), retained_max_s=1800.0, expire_work_closes=True,
            allow_any_login_host=values.get("BROWSER_LOGIN_ALLOW_ANY_HOSTS", "false").lower() == "true",
            # Same existing editor asset host as the normal board executor. It
            # is not an interactive login host; only the scoped action guard may use it.
            work_network_hosts={"https://hiphopplaya.com": frozenset({_PLAYA_EDITOR_HOST})},
        ),
        browser,
    )

    admission.on_pressure = viewer.evict_parked

    def authorize(header: str | None) -> None:
        supplied = "" if header is None else header.removeprefix("Bearer ")
        if not hmac.compare_digest(supplied.encode(), token.encode()):
            raise HTTPException(status_code=404)

    def retention_allowed(body):
        # The API derives this from the active account's background-access consent.
        # The platform's login markers are not a retention policy.
        return body.keep_profile

    def apply_retention_consent(body):
        if not body.keep_profile:
            viewer.revoke_retained(body.account_id, body.platform_id, body.work_record_id)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        for account_id in {a for a,_ in list(viewer._sessions)+list(viewer._retained)}:
            try:
                viewer.revoke(account_id)
            except (ViewerUnavailable, RuntimeError):
                pass

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.viewer = viewer
    app.state.browser_admission = admission
    app.state.external_http_metrics = network_metrics
    recovery_sessions = RecoverySessions(viewer, lambda: datetime.now(UTC))
    app.state.recovery_sessions = recovery_sessions
    app.state.profile_store = store
    public_origins = tuple(
        item.strip()
        for item in values.get("TRUSTED_ORIGINS", "").split(",")
        if item.strip()
    )

    def authenticate_proxy(request: Request) -> int | None:
        supplied = request.headers.get("x-browser-worker-token", "")
        account = request.headers.get("x-viewer-account", "")
        if (
            not hmac.compare_digest(supplied.encode(), token.encode())
            or not account.isdigit()
            or int(account) < 1
        ):
            return None
        return int(account)

    app.router.routes.extend(
        viewer_routes(
            viewer,
            lambda _: None,
            public_origins,
            authenticate_request=authenticate_proxy,
        )
    )

    @app.get("/internal/v1/health")
    def health(authorization: str | None = Header(default=None), external_http: bool = False):
        authorize(authorization)
        effective_browser = headed or browser
        result = {"ready": True, "read_only": not write_enabled,
                  "render_mode": "headless" if effective_browser.headless else "headed"}
        try:
            result["metrics"] = admission.snapshot()
        except Exception:
            # Monitoring cannot change readiness.
            pass
        if external_http:
            try:
                result["external_http_metrics"] = network_metrics.snapshot()
            except Exception:
                pass  # observation cannot change readiness
        return result

    @app.get("/internal/v1/test-preview/{owner}/{work}")
    def test_preview(owner: int, work: int, seq: int | None = None, authorization: str | None = Header(default=None)):
        authorize(authorization)
        if not preview_enabled:
            raise HTTPException(status_code=404)
        return previews.get(owner, work, seq)

    @app.post("/internal/v1/test-preview/{owner}/{work}/close")
    def close_test_preview(owner: int, work: int, authorization: str | None = Header(default=None)):
        authorize(authorization)
        if not preview_enabled:
            raise HTTPException(status_code=404)
        previews.close(owner, work)
        return {"closed": True}

    def start_diagnostic(body, profile):
        if not body.existing_only or not body.keep_profile or not store.exists(body.account_id, 0):
            return None
        work_id = next(diagnostic_ids)
        body = body.model_copy(update={"work_record_id": work_id})
        modes[(body.account_id, work_id)] = True
        profiles[body.platform_id] = profile
        try:
            if not viewer.ensure_access(body.account_id, body.platform_id, work_id, keep_profile=True, existing_only=True):
                modes.pop((body.account_id, work_id), None)
                return None
        except ViewerUnavailable:
            modes.pop((body.account_id, work_id), None)
            raise
        return body

    def finish_diagnostic(body):
        viewer.finish_work(body.account_id, body.work_record_id, True)
        modes.pop((body.account_id, body.work_record_id), None)

    def admission_reason(exc):
        return str(exc) if str(exc) in {"browser_capacity_deferred", "profile_busy"} else "profile_busy"

    def deferred_access(reason):
        return {"login_required": "unknown", "login_reachable": "unknown",
                "account_matches": "unknown", "permission": "unknown",
                "observed_at": datetime.now(UTC).isoformat(), "reason_code": reason}

    @app.post("/internal/v1/access")
    def access(body: ObserveBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        profile = _profile(body.profile)
        if profile.platform_id != body.platform_id or body.target.get("platform_id") != body.platform_id:
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.work_record_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        apply_retention_consent(body)
        if body.existing_only and not body.keep_profile:
            return {"login_required": "unknown", "login_reachable": "unknown",
                    "account_matches": "unknown", "permission": "no",
                    "observed_at": datetime.now(UTC).isoformat(), "reason_code": "consent_required"}
        if body.work_record_id is not None:
            if body.existing_only and not store.exists(body.account_id, 0):
                return {"login_required": "unknown", "login_reachable": "unknown", "account_matches": "unknown",
                        "permission": "unknown", "observed_at": datetime.now(UTC).isoformat(), "reason_code": "profile_missing"}
            try:
                if not viewer.ensure_access(body.account_id, body.platform_id, body.work_record_id,
                                            keep_profile=body.keep_profile, existing_only=body.existing_only):
                    return deferred_access("profile_busy")
            except ViewerUnavailable as exc:
                return deferred_access(admission_reason(exc))
        else:
            modes.pop((body.account_id, None), None)
            try:
                diagnostic = start_diagnostic(body, profile)
            except ViewerUnavailable as exc:
                return deferred_access(admission_reason(exc))
            if diagnostic is None:
                return {"login_required": "unknown", "login_reachable": "unknown", "account_matches": "unknown",
                        "permission": "unknown", "observed_at": datetime.now(UTC).isoformat(), "reason_code": "profile_busy"}
            body = diagnostic
        adapter = PlaywrightReadAdapter(
            {body.platform_id: profile}, open_context, browser, live=viewer, require_live_for_work=True,
            allow_kmong_foreground_renewal=(body.keep_profile and not body.existing_only
                                           and body.purpose in {"READ", "IMPORT", "CREATE", "UPDATE", "DELETE"}
                                           and body.work_record_id is not None
                                           and body.work_record_id > 0),
        )
        try:
            target = _target(body.target)
            purpose = Purpose(body.purpose or "READ")
            method = (
                adapter.observe_access_existing
                if body.existing_only
                else adapter.observe_access
            )
            seen = method(body.account_id, target, purpose, body.work_record_id)
            return {
                "login_required": seen.login_required.value,
                "login_reachable": seen.login_reachable.value,
                "account_matches": seen.account_matches.value,
                "permission": seen.permission.value,
                "observed_at": seen.observed_at.isoformat(),
                "reason_code": seen.reason_code,
            }
        except (ValueError, TypeError):
            raise HTTPException(status_code=422) from None
        finally:
            if body.work_record_id is not None and body.work_record_id < 0:
                finish_diagnostic(body)

    @app.post("/internal/v1/observe")
    def observe(body: ObserveBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        if body.reference is None or body.scope is None:
            raise HTTPException(status_code=422)
        profile = _profile(body.profile)
        if profile.platform_id != body.platform_id or body.target.get("platform_id") != body.platform_id:
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.work_record_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        apply_retention_consent(body)
        if body.existing_only and not body.keep_profile:
            target = _target(body.target)
            return {"target": _target_json(target), "scope": body.scope,
                    "status": "blocked", "items": [], "fields": [],
                    "observed_at": datetime.now(UTC).isoformat(), "reason_code": "consent_required"}
        if body.work_record_id is None:
            modes.pop((body.account_id, None), None)
            try:
                diagnostic = start_diagnostic(body, profile)
            except ViewerUnavailable as exc:
                return {"target": _target_json(_target(body.target)), "scope": body.scope, "status": "blocked",
                        "items": [], "fields": [], "observed_at": datetime.now(UTC).isoformat(),
                        "reason_code": admission_reason(exc)}
            if diagnostic is None:
                return {"target": _target_json(_target(body.target)), "scope": body.scope, "status": "unknown",
                        "items": [], "fields": [], "observed_at": datetime.now(UTC).isoformat(), "reason_code": "profile_busy"}
            body = diagnostic
        adapter = PlaywrightReadAdapter(
            {body.platform_id: profile}, open_context, browser, live=viewer, require_live_for_work=True,
            mule_read_workbench=mule_read_workbench and not body.existing_only and body.work_record_id is not None and body.work_record_id > 0,
            mule_owner_qa_account=mule_owner_qa_account
        )
        try:
            if body.work_record_id < 0:
                seen = adapter.observe_access_existing(body.account_id, _target(body.target), Purpose.READ, body.work_record_id)
                if seen.login_required is not Tri.NO or seen.account_matches is not Tri.YES or seen.permission is not Tri.YES:
                    return {"target": _target_json(_target(body.target)), "scope": body.scope,
                            "status": "auth_required" if seen.login_required is Tri.YES else "unknown",
                            "items": [], "fields": [], "observed_at": datetime.now(UTC).isoformat(), "reason_code": seen.reason_code}
            if body.work_record_id is not None and not viewer._session_for(body.account_id, body.platform_id, body.work_record_id):
                return {"target": _target_json(_target(body.target)), "scope": body.scope, "status": "unknown",
                        "items": [], "fields": [], "observed_at": datetime.now(UTC).isoformat(), "reason_code": "viewer_session_unavailable"}
            if body.work_record_id is None and viewer.account_busy(body.account_id):
                return {"target": _target_json(_target(body.target)), "scope": body.scope, "status": "unknown",
                        "items": [], "fields": [], "observed_at": datetime.now(UTC).isoformat(), "reason_code": "profile_busy"}
            method = (
                adapter.observe_existing
                if body.existing_only
                else adapter.observe_in_viewer
                if body.work_record_id is not None or body.viewer_session_required
                else adapter.observe
            )
            evidence = method(
                body.account_id,
                _target(body.target),
                ObservationScope(body.scope),
                body.reference,
                body.work_record_id,
            )
            # Authentication and work outcome are independent. The exact work
            # is detached before the consented account browser is reused.
            if retention_allowed(body) and body.work_record_id is not None and body.work_record_id > 0:
                parked = False
                parked = viewer.park(body.account_id, body.platform_id, body.work_record_id)
                if not parked:
                    viewer.finish_work(body.account_id, body.work_record_id, False)
                logging.getLogger("uvicorn.error").info(
                    "browser read platform=%s work=%s status=%s reason=%s context_parked=%s",
                    body.platform_id, body.work_record_id, evidence.status.value, evidence.reason_code, parked,
                )
            elif body.work_record_id is not None and body.work_record_id > 0:
                viewer.finish_work(body.account_id, body.work_record_id, False)
            return {
                "target": _target_json(evidence.target),
                "scope": evidence.scope.value,
                "status": evidence.status.value,
                "items": list(evidence.items),
                "fields": [
                    {
                        "field_id": item.field_id,
                        "state": item.state.value,
                        "value": item.value,
                        "evidence_ref": item.evidence_ref,
                    }
                    for item in evidence.fields
                ],
                "observed_at": evidence.observed_at.isoformat()
                if evidence.observed_at
                else None,
                "reason_code": evidence.reason_code,
            }
        except (ValueError, TypeError):
            raise HTTPException(status_code=422) from None
        finally:
            if body.work_record_id is not None and body.work_record_id < 0:
                finish_diagnostic(body)

    @app.post("/internal/v1/execute")
    def execute(body: ExecuteBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        profile = _profile(body.profile)
        if (
            profile.platform_id != body.platform_id
            or body.target.get("platform_id") != body.platform_id
        ):
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.work_record_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        apply_retention_consent(body)
        enabled_for_platform = (
            write_enabled and urlsplit(profile.origin).hostname in write_hosts
        )
        if profile.origin=="https://kmong.com" and (body.reference_version>=19 or body.reference.get("version",0)>=19):
            from app.adapters.platform_seed.kmong_media_candidate import candidate_write_allowed,is_restore,local_candidate_enabled
            enabled_for_platform=(enabled_for_platform and (
                local_candidate_enabled(values) and body.reference_version==20 and is_restore(body.reference)
                or candidate_write_allowed(body.reference,body.reference_version,body.target,body.purpose,body.inputs,values)))
        if profile.origin=="https://soomgo.com":
            import re
            from app.adapters.browser.soomgo_quote import quote_bookmark_id
            from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN
            url=body.target.get("url")
            quote_id=quote_bookmark_id(url)
            target_kind=body.target.get("kind")
            quote_target=((body.purpose=="CREATE" and target_kind=="create" and url is None)
                          or (body.purpose in {"UPDATE","DELETE"} and target_kind=="detail" and quote_id is not None))
            profile_target=(body.purpose=="UPDATE" and target_kind=="detail" and isinstance(url,str)
                            and re.fullmatch(PUBLIC_PROFILE_PATTERN,url) is not None)
            candidate=(body.reference_version>=5 or (type(body.reference.get("version")) is int and body.reference["version"]>=5)
                       or body.purpose in {"CREATE","DELETE"} or quote_id is not None)
            if candidate:
                flag="CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED" if quote_target else f"CHAJAYOU_TEST_SOOMGO_V{body.reference_version}_PROFILE_WRITE_ENABLED"
                # The native UI writer admits exactly one armed, independently
                # verified quote/profile save through api.soomgo.com. The dev
                # loader already includes that exact Reference role in its
                # egress scope; require it in the resolved profile as well.
                local_allowed=local_soomgo_quote and values.get(flag,"false").lower()=="true"
                dev_allowed=(dev_soomgo_quote and body.reference_version==6
                             and "api.soomgo.com" in profile.allowed_hosts)
                enabled_for_platform=(enabled_for_platform and (quote_target or profile_target)
                    and soomgo_quote_pin is not None and body.reference_version==body.reference.get("version")
                    and (body.reference_version,canonical_digest(body.reference))==soomgo_quote_pin
                    and (local_allowed or dev_allowed))
        from app.adapters.browser.file_transfer import fetch_material

        material_origin = values.get("BROWSER_MATERIAL_API_ORIGIN")
        loader = None
        if body.material_ticket and material_origin:
            def loader(_owner, file_id):
                return fetch_material(
                    material_origin, token, body.material_ticket, body.claim_record_id, file_id
                )

        capture = None
        if preview_enabled and body.purpose in {"CREATE", "UPDATE"} and profile.origin == "https://kmong.com":
            previews.begin(body.account_id, body.work_record_id)
            capture = lambda page, stage: previews.capture(body.account_id, body.work_record_id, page, stage)
        writer = ReferenceBrowserWriter(
            profiles, open_context, browser, enabled_for_platform, load_file=loader, preview=capture, live=viewer,
            require_live=True
        )
        try:
            command = WriteCommand(
                body.claim_record_id,
                body.work_record_id,
                body.account_id,
                _target(body.target),
                Purpose(body.purpose),
                body.reference_version,
                inputs=body.inputs,
                materials=body.materials,
                expected_effects=tuple(body.expected_effects),
                prompie_membership=body.prompie_membership,
                prompie_service=body.prompie_service,
                locator_bindings=tuple(body.locator_bindings),
            )
        except (KeyError, ValueError, TypeError):
            raise HTTPException(status_code=422) from None
        if body.allow_recovery:
            writer.recovery_sessions = recovery_sessions
            writer.recovery_scopes = recovery_scopes
        try:
            attempt = writer.execute(command, body.reference)
            from app.services.operations.retry import NoEffectProof, valid_proof
            staged_proof = recovery_sessions.proof(body.account_id, body.platform_id, body.work_record_id, body.claim_record_id) if body.allow_recovery else None
            staged = staged_proof is not None and valid_proof(command, attempt, NoEffectProof(**staged_proof))
            if not staged:
                recovery_sessions.close_work(body.work_record_id,body.account_id)
            if staged:
                # Only independently staged recovery keeps the exact active work
                # page and owner thread. This is not post-work auth retention.
                pass
            elif retention_allowed(body):
                parked = False
                # Work outcome is not an authentication verdict. Keep only a
                # consented, D8-confirmed context; park() invalidates the old
                # viewer and the next claim must revalidate access. UNKNOWN
                # remains UNKNOWN and the write-scope gate still forbids replay.
                parked = viewer.park(body.account_id, body.platform_id, body.work_record_id)
                if not parked:
                    viewer.finish_work(body.account_id, body.work_record_id, False)
                logging.getLogger("uvicorn.error").info(
                    "browser write platform=%s work=%s effect=%s reason=%s context_parked=%s",
                    body.platform_id, body.work_record_id, attempt.effect.value, attempt.reason_code, parked,
                )
            else:
                viewer.finish_work(body.account_id, body.work_record_id, False)
        finally:
            if capture is not None:
                previews.finish(body.account_id, body.work_record_id)
        return {
            "effect": attempt.effect.value,
            "claim_record_id": attempt.claim_record_id,
            "url": attempt.url,
            "effects": list(attempt.effects),
            "observed": [
                {
                    "field_id": item.field_id,
                    "state": item.state.value,
                    "value": item.value,
                    "evidence_ref": item.evidence_ref,
                }
                for item in attempt.observed
            ],
            "reason_code": attempt.reason_code,
            "failure_stage": attempt.failure_stage.value if attempt.failure_stage is not None else None,
        }

    @app.post("/internal/v1/viewer/open")
    def viewer_open(
        body: ViewerOpenBody, authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        profile = _profile(body.profile)
        if profile.platform_id != body.platform_id or not profile.owns_url(
            body.target_url
        ):
            raise HTTPException(status_code=422)
        profiles[body.platform_id] = profile
        apply_retention_consent(body)
        modes[(body.account_id, body.work_record_id)] = body.keep_profile
        try:
            grant = viewer.open(
                body.account_id,
                body.work_record_id,
                body.platform_id,
                body.target_url,
                body.expires_at,
            )
            return {
                "session_id": grant.viewer_url.rstrip("/").split("/")[-1],
                "platform_id": grant.platform_id,
                "target_url": grant.target_url,
                "expires_at": grant.expires_at.isoformat(),
            }
        except (ViewerUnavailable, ValueError, OSError) as exc:
            # Fixed diagnostic codes only; exception messages may contain page data.
            known = {"platform_not_supported", "expired", "no_owned_work_browser",
                     "already_open", "no_capacity", "login_viewer_attach_failed",
                     "login_navigation_failed", "ended"}
            reason = str(exc) if isinstance(exc, ViewerUnavailable) and str(exc) in known else type(exc).__name__
            logging.getLogger("uvicorn.error").warning(
                "viewer_open_failed work_id=%s reason=%s", body.work_record_id, reason
            )
            raise HTTPException(status_code=503, detail=reason) from None

    @app.post("/internal/v1/viewer/revoke")
    def viewer_revoke(
        body: ViewerRevokeBody, authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        if body.work_record_id is None:
            recovery_sessions.close_account(body.account_id)
        else:
            recovery_sessions.close_work(body.work_record_id,body.account_id)
        try:
            if body.work_record_id is None:
                if body.keep_profile:
                    viewer.finish_account_viewers(body.account_id)
                else:
                    viewer.revoke(body.account_id)
            else:
                viewer.finish_work(body.account_id, body.work_record_id, modes.get((body.account_id, body.work_record_id), False))
        except (ViewerUnavailable, RuntimeError):
            raise HTTPException(status_code=503) from None
        if body.work_record_id is not None:
            modes.pop((body.account_id, body.work_record_id), None)
        return {"revoked": True}

    @app.exception_handler(AdmissionDeferred)
    async def admission_deferred(_request, _exc):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=503, content={"detail": "browser_capacity_deferred"})

    @app.post("/internal/v1/reference/inspect")
    def reference_inspect(body:ReferenceInspectBody,authorization:str|None=Header(default=None)):
        authorize(authorization)
        from app.adapters.platform_seed import load_seeds
        from app.services.operations.digest import canonical_digest
        from app.services.reference.service import ReferenceSnapshot
        from app.adapters.browser.reference_observer import inspect_reference
        from app.adapters.browser.session import CHROME_ARGS,network_lock_args
        from playwright.sync_api import sync_playwright
        # These are operator-reviewed public resources, not model input or
        # arbitrary URLs supplied by API clients. Empty configuration is disabled.
        reviewed=frozenset(x.strip() for x in values.get("BROWSER_REFERENCE_PUBLIC_PAGES","").split(",") if x.strip())
        assets=frozenset(x.strip() for x in values.get("BROWSER_REFERENCE_PUBLIC_ASSETS","").split(",") if x.strip())
        seed=next((x for x in load_seeds() if x.homepage_url==body.homepage_url),None)
        from app.schemas.contract import CONTRACT, ContractViolation
        from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url
        reference=body.reference
        if (not reviewed or seed is None or not isinstance(reference,dict)
                or type(reference.get("version")) is not int or reference["version"]!=body.version
                or canonical_digest(reference)!=body.digest):
            raise HTTPException(status_code=409,detail="reference_inspection_unavailable")
        try:
            assert_safe_payload(reference)
            CONTRACT.validate_component("DB_PlatformReference",reference)
        except (UnsafePayload,ContractViolation,TypeError,ValueError):
            raise HTTPException(status_code=409,detail="reference_inspection_unavailable") from None
        home=urlsplit(seed.homepage_url)
        urls=reviewed & {p["page_url"] for p in reference["pages"]
                         if is_safe_business_url(p["page_url"])
                         and "{" not in p["page_url"] and "}" not in p["page_url"]
                         and (urlsplit(p["page_url"]).scheme,urlsplit(p["page_url"]).netloc)==(home.scheme,home.netloc)}
        if not urls: raise HTTPException(status_code=409,detail="reference_inspection_unavailable")
        base=ReferenceSnapshot(body.platform_id,body.row_id,body.version,body.digest,reference,seed.homepage_url)
        # Never open a retained user profile. Isolated browser process has a
        # network host lock, in addition to the observer's explicit request guard.
        host=urlsplit(seed.homepage_url).hostname
        with admission.slot(), sync_playwright() as pw:
            instance=pw.chromium.launch(channel=browser.channel,executable_path=browser.executable_path,headless=True,
                args=[*CHROME_ARGS,*network_lock_args(frozenset({host}),browser.upstream_proxy)])
            try: return asdict(inspect_reference(instance,base,urls,approved_asset_urls=assets,network_metrics=network_metrics))
            finally: instance.close()

    @app.post("/internal/v1/recovery/proof")
    def recovery_proof(body:RecoveryProofBody,authorization:str|None=Header(default=None)):
        authorize(authorization)
        result=recovery_sessions.proof(body.account_id,body.platform_id,body.work_record_id,body.first_claim_record_id)
        if result is None: raise HTTPException(status_code=409,detail="recovery_proof_unavailable")
        return result

    @app.post("/internal/v1/recovery/promote")
    def recovery_promote(body:RecoveryPromoteBody,authorization:str|None=Header(default=None)):
        authorize(authorization)
        key=RecoveryKey(body.account_id,body.platform_id,body.work_record_id,body.claim_record_id,body.invocation_id)
        result=recovery_sessions.promote(key,body.first_claim_record_id)
        if result is None: raise HTTPException(status_code=409,detail="recovery_session_unavailable")
        return result

    @app.post("/internal/v1/recovery/native")
    def recovery_native(body:RecoveryFinishBody,authorization:str|None=Header(default=None)):
        authorize(authorization)
        key=RecoveryKey(body.account_id,body.platform_id,body.work_record_id,body.claim_record_id,body.invocation_id)
        attempt=recovery_sessions.execute_native(key)
        if attempt is None: raise HTTPException(status_code=409,detail="native_candidate_unavailable")
        return {"effect":attempt.effect.value,"claim_record_id":attempt.claim_record_id,"url":attempt.url,"effects":list(attempt.effects),
                "observed":[{"field_id":item.field_id,"state":item.state.value,"value":item.value,"evidence_ref":item.evidence_ref} for item in attempt.observed],
                "reason_code":attempt.reason_code,"failure_stage":attempt.failure_stage.value if attempt.failure_stage is not None else None}

    @app.post("/internal/v1/recovery/finish")
    def recovery_finish(body:RecoveryFinishBody,authorization:str|None=Header(default=None)):
        authorize(authorization)
        key=RecoveryKey(body.account_id,body.platform_id,body.work_record_id,body.claim_record_id,body.invocation_id)
        attempt=recovery_sessions.finish(key)
        if attempt is None: raise HTTPException(status_code=409,detail="recovery_readback_unavailable")
        return {"effect":attempt.effect.value,"claim_record_id":attempt.claim_record_id,"url":attempt.url,"effects":list(attempt.effects),
                "observed":[{"field_id":item.field_id,"state":item.state.value,"value":item.value,"evidence_ref":item.evidence_ref} for item in attempt.observed],
                "reason_code":attempt.reason_code,"failure_stage":attempt.failure_stage.value if attempt.failure_stage is not None else None}

    @app.post("/internal/v1/recovery/step")
    def recovery_step(body: RecoveryStepBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        key = RecoveryKey(body.account_id, body.platform_id, body.work_record_id,
                          body.claim_record_id, body.invocation_id)
        result = recovery_sessions.step(key, body.tool_request)
        if result is None:
            raise HTTPException(status_code=409, detail="recovery_session_unavailable")
        return result

    @app.post("/internal/v1/work/release")
    def work_release(body: dict[str, Any], authorization: str | None = Header(default=None)):
        authorize(authorization)
        work_id=body.get("work_record_id")
        if type(work_id) is not int or work_id<1:
            raise HTTPException(status_code=422)
        recovery_sessions.close_work(work_id)
        try:
            owners = [owner for owner, wid in list(modes) if wid == work_id]
            for owner in owners:
                viewer.finish_work(owner, work_id, modes.pop((owner, work_id), False))
        except ViewerUnavailable:
            return {"result":"unknown"}
        return {"result":"yes"}

    @app.post("/internal/v1/profile/exists")
    def profile_exists(
        body: dict[str, Any], authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        account_id, platform_id = body.get("account_id"), body.get("platform_id")
        if (
            type(account_id) is not int
            or account_id < 1
            or type(platform_id) is not int
            or platform_id < 1
        ):
            raise HTTPException(status_code=422)
        return {"exists": store.exists(account_id, 0)}

    @app.post("/internal/v1/profile/purge")
    def profile_purge(
        body: dict[str, Any], authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        account_id, platform_id, generation = (
            body.get("account_id"),
            body.get("platform_id"),
            body.get("creation_task_id"),
        )
        if type(account_id) is not int or account_id < 1:
            raise HTTPException(status_code=422)
        if platform_id is not None and (
            type(platform_id) is not int or platform_id < 0
        ):
            raise HTTPException(status_code=422)
        if generation is not None and (type(generation) is not int or generation < 1):
            raise HTTPException(status_code=422)
        try:
            # Do not interrupt an unrelated active write or a newer generation.
            for _,anchor,profile_generation in store.list_retained(account_id):
                if platform_id in (None,anchor) and generation in (None,profile_generation):
                    viewer.revoke_idle_profiles(account_id,anchor)
        except ViewerUnavailable:
            return {"result":"unknown"}
        return {"result": store.purge(account_id, platform_id, generation).value}

    @app.get("/internal/v1/profile/list")
    def profile_list(
        account_id: int | None = None, authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        if account_id is not None and account_id < 1:
            raise HTTPException(status_code=422)
        return {"profiles": [list(row) for row in store.list_retained(account_id)]}

    return app
