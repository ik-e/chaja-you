"""API-side client for the isolated Playwright worker."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from contextlib import nullcontext
from app.observability.service_metrics import METRICS
from app.observability.external_http import validated_counters
from time import monotonic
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
    WriteFailureStage,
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
        self.material_transfer = None
        self.recovery_admission_allowed = None  # set only by consented W03 composition

    def _call(
        self,
        path: str,
        body: dict | None = None,
        *,
        method: str | None = None,
        timeout: float | None = None,
    ):
        # Only exact static command paths get labels; dynamic preview IDs and URLs never enter metrics.
        known = {"access", "observe", "execute", "reference/inspect", "recovery/proof",
                 "recovery/promote", "recovery/native", "recovery/finish", "recovery/step", "work/release",
                 "profile/list", "profile/purge", "viewer/open", "viewer/revoke"}
        kind = path.removeprefix("/internal/v1/").partition("?")[0]
        if kind != "health":
            started = monotonic()
            outcome = "returned"
            try:
                result = self._call_unmeasured(path, body, method=method, timeout=timeout)
                if isinstance(result, dict):
                    fact = result.get("effect") if kind in {"execute", "recovery/native", "recovery/finish"} else result.get("status") if kind == "observe" else None
                    if isinstance(fact, str) and fact in {"confirmed", "unknown", "not_reached", "not_found", "partial", "failed", "unsupported"}:
                        outcome = fact
                return result
            except BaseException:
                outcome = "raised"
                raise
            finally:
                labels = (("command_kind", kind if kind in known else "other"), ("outcome", outcome))
                METRICS.count("browser_commands_total", labels)
                METRICS.duration("browser_command_duration_seconds", labels, monotonic() - started)
        return self._call_unmeasured(path, body, method=method, timeout=timeout)

    @staticmethod
    def _viewer_metrics(value):
        return {key: number for key, number in value.items()
                if key in {"browser_active", "browser_capacity", "browser_capacity_configured", "browser_waiting", "browser_admission_deferred", "browser_peak_active"} and type(number) is int and number >= 0}

    def metric_snapshot(self):
        return self._viewer_metrics(self._call("/internal/v1/health", method="GET", timeout=2).get("metrics", {}))

    def observability_snapshot(self):
        # One authenticated call for both existing gauges and network counters.
        bundle = self._call("/internal/v1/health?external_http=true", method="GET", timeout=2)
        gauges = self._viewer_metrics(bundle.get("metrics", {}))
        counters = validated_counters(bundle.get("external_http_metrics"))
        gauges["browser_external_http_observation_up"] = int(counters is not None)
        return gauges, counters or {}

    def _call_unmeasured(self, path, body=None, *, method=None, timeout=None):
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

    def test_preview(self, account_id: int, work_id: int, seq: int | None = None):
        path = f"/internal/v1/test-preview/{account_id}/{work_id}"
        return self._call(path + (f"?seq={seq}" if seq is not None else ""), timeout=3)

    def close_test_preview(self, account_id: int, work_id: int):
        return self._call(f"/internal/v1/test-preview/{account_id}/{work_id}/close", method="POST", timeout=3)

    def check_ready(self, require_writes: bool = False) -> bool:
        status = self._call("/internal/v1/health", method="GET", timeout=2)
        return status.get("ready") is True and (
            not require_writes or status.get("read_only") is False
        )

    def check_read_only_ready(self) -> bool:
        status = self._call("/internal/v1/health", method="GET", timeout=2)
        return status.get("ready") is True and status.get("read_only") is True

    def _profile(self, platform_id: int) -> ReadProfile:
        return self.profiles[platform_id]

    def _body(
        self, account_id: int, target: Target, work_record_id: int | None, **extra
    ):
        pinned = getattr(self.profiles, "for_reference", None)
        profile = (pinned(target.platform_id, extra["reference"])
                   if callable(pinned) and isinstance(extra.get("reference"), dict)
                   else self._profile(target.platform_id))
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
            account_id, target, scope, reference, work_record_id, False, False
        )

    def observe_in_viewer(
        self,
        account_id: int,
        target: Target,
        scope: ObservationScope,
        reference: dict,
        work_record_id: int,
    ) -> ObservationEvidence:
        """Run the post-login observation only in the work's existing authenticated viewer."""
        return self._observe(
            account_id, target, scope, reference, work_record_id, False, True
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
        self, account_id, target, scope, reference, work_record_id, existing_only,
        viewer_session_required=False,
    ):
        from app.adapters.browser.reference_profile import ReferenceMismatch
        try:
            body = self._body(
                account_id,
                target,
                work_record_id,
                scope=scope.value,
                reference=reference,
                existing_only=existing_only,
                viewer_session_required=viewer_session_required,
            )
        except ReferenceMismatch:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN,
                                       reason_code="reference_version_mismatch")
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
        from app.adapters.browser.reference_profile import ReferenceMismatch
        try:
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
        except ReferenceMismatch:
            # No IPC request was made: no external effect could have occurred.
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                  reason_code="reference_version_mismatch", failure_stage=WriteFailureStage.BROWSER_CREATION)
        if command.prompie_membership is not None:
            body["prompie_membership"] = command.prompie_membership
        if command.prompie_service is not None:
            body["prompie_service"] = command.prompie_service
        if command.locator_bindings:
            body["locator_bindings"] = [list(pair) for pair in command.locator_bindings]
        if command.prompie_membership is None and self.recovery_admission_allowed is not None and self.recovery_admission_allowed(command) is True:
            body["allow_recovery"] = True
        upload_requested = any(row.get("value_type") in {"file", "file[]"} for row in command.inputs)
        transfer = self.material_transfer if upload_requested else None
        with transfer.open(command) if transfer is not None else nullcontext() as ticket:
            if ticket:
                body["material_ticket"] = ticket
            value = self._call("/internal/v1/execute", body, timeout=480)
        return self._attempt_evidence(value)

    @staticmethod
    def _attempt_evidence(value):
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
            WriteFailureStage(value["failure_stage"])
            if value.get("failure_stage") in {stage.value for stage in WriteFailureStage}
            else None,
        )

    def inspect_reference(self,base):
        """Accountless, exact persisted public Reference inspection; no user browser profile."""
        from app.services.operations.digest import canonical_digest
        if (not isinstance(base.reference,dict) or type(base.reference.get("version")) is not int
                or base.reference["version"]!=base.version or canonical_digest(base.reference)!=base.digest):
            raise ValueError("reference inspection identity mismatch")
        value=self._call("/internal/v1/reference/inspect",{"platform_id":base.platform_id,"row_id":base.row_id,
            "version":base.version,"digest":base.digest,"homepage_url":base.homepage_url,"reference":base.reference})
        if (not isinstance(value,dict) or value.get("status")!="partial" or value.get("platform_id")!=base.platform_id
                or value.get("version")!=base.version or value.get("digest")!=base.digest):
            raise ValueError("reference inspection identity mismatch")
        return value

    def recovery_proof(self, command, attempt, reference):
        """Fetch only a Worker-staged, independently verified first-attempt proof."""
        from app.services.operations.retry import NoEffectProof, valid_proof
        try:
            value = self._call("/internal/v1/recovery/proof", {
                "account_id":command.account_id,"platform_id":command.target.platform_id,
                "work_record_id":command.work_record_id,"first_claim_record_id":command.claim_record_id})
            proof=NoEffectProof(**value)
            return proof if valid_proof(command,attempt,proof) else None
        except (RuntimeError,TypeError,ValueError):
            return None

    def promote_recovery(self, command, first_claim_id, invocation_id, active, clock):
        """Call only after the API committed the second TASK. No candidate values in IPC."""
        from app.ai.work_recovery import RecoveryScope, FieldScope
        value=self._call("/internal/v1/recovery/promote", {
            "account_id":command.account_id,"platform_id":command.target.platform_id,
            "work_record_id":command.work_record_id,"claim_record_id":command.claim_record_id,
            "first_claim_record_id":first_claim_id,"invocation_id":invocation_id})
        if set(value)-{"native_continuation","current_page_ref","generic_recovery_digest"}!={"pages","observation_scopes","actions","fields","deadline","max_calls"} or ("native_continuation" in value and value["native_continuation"] is not True):
            raise ValueError("invalid recovery admission")
        scope=RecoveryScope(frozenset(value["pages"]),{p:frozenset(v) for p,v in value["observation_scopes"].items()},dict(value["actions"]),
                            {f:FieldScope(v["page_ref"],frozenset(v["approved_value_refs"]),frozenset(v["approved_option_refs"])) for f,v in value["fields"].items()})
        deadline=datetime.fromisoformat(value["deadline"])
        if deadline.tzinfo is None or deadline<=clock(): raise ValueError("recovery deadline expired")
        broker=self.recovery_broker(command,invocation_id,scope,deadline,value["max_calls"],active,clock)
        current_page=value.get("current_page_ref")
        if current_page is not None and (not isinstance(current_page,str) or current_page not in scope.pages):
            raise ValueError("invalid current recovery page")
        broker.current_page=current_page
        broker.native_continuation=value.get("native_continuation") is True
        digest=value.get("generic_recovery_digest")
        if digest is not None and (not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest) or not broker.native_continuation):
            raise ValueError("invalid generic recovery digest")
        broker.generic_recovery_digest=digest
        return broker

    def native_recovery(self,command,invocation_id):
        return self._attempt_evidence(self._call("/internal/v1/recovery/native", {"account_id":command.account_id,"platform_id":command.target.platform_id,"work_record_id":command.work_record_id,"claim_record_id":command.claim_record_id,"invocation_id":invocation_id}))

    def finish_recovery(self, command, invocation_id):
        return self._attempt_evidence(self._call("/internal/v1/recovery/finish",{
            "account_id":command.account_id,"platform_id":command.target.platform_id,
            "work_record_id":command.work_record_id,"claim_record_id":command.claim_record_id,
            "invocation_id":invocation_id}))

    def recovery_step(self, command, invocation_id: str, tool_request: dict):
        """Only a code-registered Worker session may accept this opaque typed request."""
        return self._call("/internal/v1/recovery/step", {
            "account_id": command.account_id, "platform_id": command.target.platform_id,
            "work_record_id": command.work_record_id, "claim_record_id": command.claim_record_id,
            "invocation_id": invocation_id, "tool_request": tool_request,
        })

    def recovery_broker(self, command, invocation_id, scope, deadline, max_calls, active, clock):
        """Construct a bounded API mirror of a separately admitted Worker session."""
        from app.ai.work_recovery import RemoteToolBroker

        return RemoteToolBroker(scope, lambda request: self.recovery_step(command, invocation_id, request),
                                clock, deadline, max_calls, invocation_id, active)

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
        result=self._call("/internal/v1/work/release", {"work_record_id":work_record_id})
        return Tri(result["result"])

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
        keep = False
        if work_record_id is None:
            try:
                keep = bool(self.keep_profile(account_id))
            except Exception:
                pass  # fail closed even if the account-consent lookup failed
        self._call(
            "/internal/v1/viewer/revoke",
            {"account_id": account_id, "work_record_id": work_record_id, "keep_profile": keep},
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
