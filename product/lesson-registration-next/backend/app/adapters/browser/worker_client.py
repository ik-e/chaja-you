"""API-side client for the isolated Playwright worker."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote, urlsplit

from app.adapters.browser.profile import ReadProfile
from app.ports.external import (
    AccessObservation,
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
    ObservedField,
    Tri,
)
from app.ports.types import (
    CreateTarget,
    ExternalDetail,
    LinkedDetail,
    PlatformList,
    Purpose,
    Target,
)


def _target(value: Target) -> dict[str, Any]:
    if isinstance(value, CreateTarget):
        return {
            "kind": "create",
            "platform_id": value.platform_id,
            "lesson_id": str(value.lesson_id),
        }
    if isinstance(value, PlatformList):
        return {"kind": "list", "platform_id": value.platform_id}
    if isinstance(value, LinkedDetail):
        return {
            "kind": "detail",
            "platform_id": value.platform_id,
            "lesson_id": str(value.lesson_id),
            "url": value.url,
        }
    if isinstance(value, ExternalDetail):
        return {"kind": "external", "platform_id": value.platform_id, "url": value.url}
    raise TypeError("unsupported browser target")


class BrowserWorkerClient:
    """Implements browser read, profile and login-viewer ports without importing Playwright in the API."""

    def __init__(
        self,
        base_url: str,
        token: str,
        profiles,
        keep_profile,
        viewer_base_url: str | None = None,
        timeout: float = 90.0,
    ) -> None:
        parts = urlsplit(base_url)
        if (
            parts.scheme not in {"http", "https"}
            or not parts.hostname
            or parts.username
            or parts.path not in {"", "/"}
            or parts.query
            or parts.fragment
            or not token
            or len(token.encode()) < 32
        ):
            raise ValueError("private browser worker URL and token are required")
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.profiles = profiles
        self.keep_profile = keep_profile
        self.viewer_base_url = (viewer_base_url or "").rstrip("/")
        self.timeout = timeout

    def _call(
        self,
        path: str,
        body: dict | None = None,
        *,
        method: str | None = None,
        timeout: float | None = None,
    ):
        data = (
            None if body is None else json.dumps(body, separators=(",", ":")).encode()
        )
        request = urllib.request.Request(
            self.base_url + path,
            data=data,
            method=method or ("POST" if body else "GET"),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(
                request, timeout=timeout or self.timeout
            ) as response:
                return json.loads(response.read())
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            raise RuntimeError("browser worker unavailable") from exc

    def check_ready(self, require_writes: bool = False) -> bool:
        status = self._call("/internal/v1/health", method="GET", timeout=2)
        return status.get("ready") is True and (
            not require_writes or status.get("read_only") is False
        )

    def _profile(self, platform_id: int) -> ReadProfile:
        return self.profiles[platform_id]

    def _body(
        self, account_id: int, target: Target, work_record_id: int | None, **extra
    ):
        profile = self._profile(target.platform_id)
        return {
            "account_id": account_id,
            "platform_id": target.platform_id,
            "profile": asdict(profile),
            "work_record_id": work_record_id,
            "keep_profile": bool(self.keep_profile(account_id)),
            "target": _target(target),
            **extra,
        }

    def observe_access(
        self,
        account_id: int,
        target: Target,
        purpose: Purpose,
        work_record_id: int | None = None,
    ) -> AccessObservation:
        return self._access(account_id, target, purpose, work_record_id, False)

    def observe_access_existing(
        self,
        account_id: int,
        target: Target,
        purpose: Purpose,
        work_record_id: int | None = None,
    ) -> AccessObservation:
        return self._access(account_id, target, purpose, work_record_id, True)

    def _access(self, account_id, target, purpose, work_record_id, existing_only):
        body = self._body(
            account_id,
            target,
            work_record_id,
            purpose=purpose.value,
            existing_only=existing_only,
        )
        value = self._call("/internal/v1/access", body)
        return AccessObservation(
            Tri(value["login_required"]),
            Tri(value["login_reachable"]),
            Tri(value["account_matches"]),
            Tri(value["permission"]),
            datetime.fromisoformat(value["observed_at"]),
            value.get("reason_code"),
        )

    def observe(
        self,
        account_id: int,
        target: Target,
        scope: ObservationScope,
        reference: dict,
        work_record_id: int | None = None,
    ) -> ObservationEvidence:
        return self._observe(
            account_id, target, scope, reference, work_record_id, False
        )

    def observe_existing(
        self,
        account_id: int,
        target: Target,
        scope: ObservationScope,
        reference: dict,
        work_record_id: int | None = None,
    ) -> ObservationEvidence:
        return self._observe(account_id, target, scope, reference, work_record_id, True)

    def _observe(
        self, account_id, target, scope, reference, work_record_id, existing_only
    ):
        body = self._body(
            account_id,
            target,
            work_record_id,
            scope=scope.value,
            reference=reference,
            existing_only=existing_only,
        )
        value = self._call("/internal/v1/observe", body)
        return ObservationEvidence(
            target,
            scope,
            ObservationStatus(value["status"]),
            tuple(value.get("items", [])),
            tuple(
                ObservedField(
                    row["field_id"],
                    FieldState(row["state"]),
                    row.get("value"),
                    row.get("evidence_ref"),
                )
                for row in value.get("fields", [])
            ),
            datetime.fromisoformat(value["observed_at"])
            if value.get("observed_at")
            else None,
            value.get("reason_code"),
        )

    def execute(self, command, reference):
        body = self._body(
            command.account_id,
            command.target,
            command.work_record_id,
            claim_record_id=command.claim_record_id,
            purpose=command.purpose.value,
            reference_version=command.reference_version,
            inputs=list(command.inputs),
            materials=list(command.materials),
            expected_effects=list(command.expected_effects),
            reference=reference,
        )
        value = self._call("/internal/v1/execute", body)
        return AttemptEvidence(
            EffectState(value["effect"]),
            value["claim_record_id"],
            value.get("url"),
            tuple(value.get("effects", [])),
            tuple(
                ObservedField(
                    row["field_id"],
                    FieldState(row["state"]),
                    row.get("value"),
                    row.get("evidence_ref"),
                )
                for row in value.get("observed", [])
            ),
            value.get("reason_code"),
        )

    def exists(self, account_id: int, platform_anchor: int) -> bool:
        return (
            self._call(
                "/internal/v1/profile/exists",
                {"account_id": account_id, "platform_id": platform_anchor},
            ).get("exists")
            is True
        )

    def purge(
        self, account_id: int, platform_anchor: int | None, creation_task_id: int | None
    ) -> Tri:
        result = self._call(
            "/internal/v1/profile/purge",
            {
                "account_id": account_id,
                "platform_id": platform_anchor,
                "creation_task_id": creation_task_id,
            },
        )
        return Tri(result["result"])

    def release_work_resources(self, work_record_id: int) -> Tri:
        return Tri.YES

    def list_retained(self, account_id: int | None = None):
        suffix = "" if account_id is None else "?account_id=" + quote(str(account_id))
        value = self._call("/internal/v1/profile/list" + suffix, method="GET")
        return [tuple(row) for row in value.get("profiles", [])]

    def open(
        self,
        account_id: int,
        work_record_id: int,
        platform_id: int,
        target_url: str,
        expires_at: datetime,
    ):
        if not self.viewer_base_url:
            raise RuntimeError("remote viewer is not configured")
        value = self._call(
            "/internal/v1/viewer/open",
            {
                "account_id": account_id,
                "work_record_id": work_record_id,
                "platform_id": platform_id,
                "profile": asdict(self._profile(platform_id)),
                "target_url": target_url,
                "expires_at": expires_at.astimezone(UTC).isoformat(),
                "keep_profile": bool(self.keep_profile(account_id)),
            },
        )
        from app.ports.external import ViewerGrant

        return ViewerGrant(
            f"{self.viewer_base_url}/viewer/{value['session_id']}",
            platform_id,
            target_url,
            datetime.fromisoformat(value["expires_at"]),
        )

    def revoke(self, account_id: int, work_record_id: int | None = None) -> None:
        self._call(
            "/internal/v1/viewer/revoke",
            {"account_id": account_id, "work_record_id": work_record_id},
        )

    def viewer_page(self, session_id: str, account_id: int) -> bytes | None:
        request = urllib.request.Request(
            self.base_url + "/viewer/" + quote(session_id, safe=""),
            headers={
                "X-Browser-Worker-Token": self.token,
                "X-Viewer-Account": str(account_id),
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return response.read() if response.status == 200 else None
        except urllib.error.HTTPError:
            return None
        except (urllib.error.URLError, TimeoutError, OSError):
            return None
