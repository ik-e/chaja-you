"""Isolated Playwright worker HTTP boundary.

This process has no database or application credentials. The API sends one pinned ReadProfile and
one bounded read request over the private worker network; writes are deliberately not exposed.
"""

from __future__ import annotations

import hmac
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.browser.profile import ReadProfile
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
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.profile_store import FileSystemProfileStore
from app.ports.external import ObservationScope, WriteCommand
from app.ports.types import (
    CreateTarget,
    ExternalDetail,
    LinkedDetail,
    PlatformList,
    Purpose,
)


class WorkerBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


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
    expected_effects: list[str]
    reference: dict[str, Any]


def _profile(raw: dict[str, Any]) -> ReadProfile:
    value = dict(raw)
    value["extra_hosts"] = tuple(value.get("extra_hosts", ()))
    for key in ("detail_fields", "status_selectors", "list_status_selectors"):
        if value.get(key) is None:
            value[key] = {} if key != "list_status_selectors" else None
    return ReadProfile(**value)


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


def create_browser_worker_app(env: dict[str, str] | None = None) -> FastAPI:
    values = os.environ if env is None else env
    token = values.get("BROWSER_WORKER_TOKEN", "")
    root = values.get("BROWSER_PROFILE_ROOT", "")
    if len(token.encode()) < 32 or not Path(root).is_absolute():
        raise ValueError("browser worker token and absolute profile root are required")
    browser = settings_from_env(values)
    store = FileSystemProfileStore(Path(root))
    persistent = profile_opener(store, browser)
    temporary = ephemeral_opener(browser)
    modes: dict[tuple[int, int], bool] = {}
    profiles: dict[int, ReadProfile] = {}
    write_hosts = frozenset(
        host.strip().lower()
        for host in values.get("BROWSER_EXTERNAL_WRITE_HOSTS", "").split(",")
        if host.strip()
    )
    write_enabled = values.get(
        "BROWSER_EXTERNAL_WRITES_ENABLED", "false"
    ).lower() == "true" and bool(write_hosts)

    def open_context(pw, account_id, platform_id, work_record_id, allowed_hosts):
        keep = modes.get((account_id, platform_id), False)
        return (persistent if keep else temporary)(
            pw, account_id, platform_id, work_record_id, allowed_hosts
        )

    def open_existing(pw, account_id, platform_id, work_record_id, allowed_hosts):
        return persistent.open_existing(
            pw, account_id, platform_id, work_record_id, allowed_hosts
        )

    open_context.open_existing = open_existing
    viewer = PlaywrightRemoteViewer(
        profiles,
        open_context,
        ViewerSettings(
            base_url=values.get(
                "BROWSER_VIEWER_INTERNAL_BASE", "https://browser-worker.invalid"
            ),
            max_sessions=int(values.get("REMOTE_VIEWER_MAX_SESSIONS", "1")),
        ),
        browser,
    )

    def authorize(header: str | None) -> None:
        supplied = "" if header is None else header.removeprefix("Bearer ")
        if not hmac.compare_digest(supplied.encode(), token.encode()):
            raise HTTPException(status_code=404)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        for account_id, work_id in list(viewer._sessions):
            try:
                viewer.revoke(account_id, work_id)
            except (ViewerUnavailable, RuntimeError):
                pass

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.viewer = viewer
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
    def health(authorization: str | None = Header(default=None)):
        authorize(authorization)
        return {"ready": True, "read_only": not write_enabled}

    @app.post("/internal/v1/access")
    def access(body: ObserveBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        profile = _profile(body.profile)
        if profile.platform_id != body.platform_id:
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.platform_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        adapter = PlaywrightReadAdapter(
            {body.platform_id: profile}, open_context, browser, live=viewer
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

    @app.post("/internal/v1/observe")
    def observe(body: ObserveBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        if body.reference is None or body.scope is None:
            raise HTTPException(status_code=422)
        profile = _profile(body.profile)
        if profile.platform_id != body.platform_id:
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.platform_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        adapter = PlaywrightReadAdapter(
            {body.platform_id: profile}, open_context, browser, live=viewer
        )
        try:
            method = adapter.observe_existing if body.existing_only else adapter.observe
            evidence = method(
                body.account_id,
                _target(body.target),
                ObservationScope(body.scope),
                body.reference,
                body.work_record_id,
            )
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

    @app.post("/internal/v1/execute")
    def execute(body: ExecuteBody, authorization: str | None = Header(default=None)):
        authorize(authorization)
        profile = _profile(body.profile)
        if (
            profile.platform_id != body.platform_id
            or body.target.get("platform_id") != body.platform_id
        ):
            raise HTTPException(status_code=422)
        modes[(body.account_id, body.platform_id)] = body.keep_profile
        profiles[body.platform_id] = profile
        enabled_for_platform = (
            write_enabled and urlsplit(profile.origin).hostname in write_hosts
        )
        writer = ReferenceBrowserWriter(
            profiles, open_context, browser, enabled_for_platform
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
            )
        except (KeyError, ValueError, TypeError):
            raise HTTPException(status_code=422) from None
        attempt = writer.execute(command, body.reference)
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
        modes[(body.account_id, body.platform_id)] = body.keep_profile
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
            raise HTTPException(status_code=503, detail=type(exc).__name__) from None

    @app.post("/internal/v1/viewer/revoke")
    def viewer_revoke(
        body: ViewerRevokeBody, authorization: str | None = Header(default=None)
    ):
        authorize(authorization)
        try:
            viewer.revoke(body.account_id, body.work_record_id)
        except (ViewerUnavailable, RuntimeError):
            raise HTTPException(status_code=503) from None
        return {"revoked": True}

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
        return {"exists": store.exists(account_id, platform_id)}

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
            type(platform_id) is not int or platform_id < 1
        ):
            raise HTTPException(status_code=422)
        if generation is not None and (type(generation) is not int or generation < 1):
            raise HTTPException(status_code=422)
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
