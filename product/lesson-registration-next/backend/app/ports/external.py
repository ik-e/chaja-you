"""Remote browser boundary (R05): D8 observation, D1/D4/D5/D6 commands, viewer, retained profiles.

Split agreed 2026-12-21: adapters return observed facts only; R03 services decide
(AccessDecision, verification D7, outcome aggregation). No credentials, cookies or raw page data cross this port.
Every effect-capable call requires a committed claim (record id) issued by R03 before the first possible effect.
"""
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Protocol, runtime_checkable

from app.ports.types import JsonObject, Purpose, Target


class Tri(Enum):
    YES = "yes"
    NO = "no"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class AccessObservation:
    """Facts for D8. R03 maps these to available / interaction_required / denied / unknown."""
    login_required: Tri
    login_reachable: Tri
    account_matches: Tri      # current external account is the one bound to this owner/profile
    permission: Tri           # account may perform `purpose` on target
    observed_at: datetime
    reason_code: str | None = None


class FieldState(Enum):
    PRESENT = "present"
    ABSENT = "absent"
    NOT_APPLICABLE = "not_applicable"
    UNSUPPORTED = "unsupported"
    UNKNOWN = "unknown"


class ObservationStatus(Enum):
    CONFIRMED = "confirmed"
    NOT_FOUND = "not_found"
    PARTIAL = "partial"
    BLOCKED = "blocked"
    AUTH_REQUIRED = "auth_required"
    UNKNOWN = "unknown"


class ObservationScope(Enum):
    LIST = "list"
    DETAIL = "detail"
    PREVIEW = "preview"
    RESULT = "result"


@dataclass(frozen=True)
class ObservedField:
    field_id: str
    state: FieldState
    value: object | None = None
    evidence_ref: str | None = None


@dataclass(frozen=True)
class ObservationEvidence:
    """D1 result: what was seen, scoped to target/observation_scope."""
    target: Target
    scope: ObservationScope
    status: ObservationStatus
    items: Sequence[JsonObject] = ()
    fields: Sequence[ObservedField] = ()
    observed_at: datetime | None = None
    reason_code: str | None = None


class EffectState(Enum):
    CONFIRMED = "confirmed"
    FAILED = "failed"            # effect proven not to have happened after attempt
    NOT_REACHED = "not_reached"  # proven the effect-capable action was never reached
    UNKNOWN = "unknown"


class WriteFailureStage(Enum):
    """Safe execution boundary at which the worker stopped before confirming a write."""

    BROWSER_CREATION = "browser_creation"
    PAGE_ACCESS = "page_access"
    INPUT_ELEMENT_CHECK = "input_element_check"
    INPUT = "input"
    SAVE = "save"
    UNKNOWN = "unknown"


SAFE_WRITE_FAILURE_CODES = frozenset({
    "goal_cancelled",
    "approved_effect_mismatch", "approved_file_loader_unavailable", "approved_input_binding_unresolved",
    "approved_input_invalid", "approved_input_reference_mismatch", "approved_inputs_not_on_effect_page",
    "auth_required", "browser_write_disabled", "input_unavailable", "page_unavailable",
    "platform_not_supported", "platform_unreachable", "purpose_not_writable", "reference_dialog_path_unresolved",
    "reference_locator_invalid", "reference_locator_unresolved", "reference_operation_ambiguous",
    "reference_operation_missing", "reference_page_url_invalid", "reference_page_url_parameter_unresolved",
    "reference_pages_missing", "reference_plan_rejected", "reference_result_check_missing",
    "reference_result_readback_missing", "reference_result_url_invalid", "reference_url_outside_platform",
    "reference_version_mismatch", "required_create_input_missing", "response_lost", "save_unconfirmed",
    "current_values_match_effect_unknown",
    "structure_changed", "worker_failure", "worker_unavailable", "access_unknown", "access_unavailable",
    "precondition_failed",
})


@dataclass(frozen=True)
class AttemptEvidence:
    """D4/D5/D6 result. R03 D7 judges it; adapters never retry an uncertain effect."""
    effect: EffectState
    claim_record_id: int
    url: str | None = None
    effects: Sequence[str] = ()
    observed: Sequence[ObservedField] = ()
    reason_code: str | None = None
    failure_stage: WriteFailureStage | None = None


@dataclass(frozen=True)
class WriteCommand:
    """Approved, pinned scope for one goal."""
    claim_record_id: int
    work_record_id: int
    account_id: int
    target: Target
    purpose: Purpose
    reference_version: int
    inputs: Sequence[JsonObject] = ()                 # approved executable inputs
    materials: Sequence[JsonObject] = ()              # pinned {file_id, sha256} identities
    expected_effects: Sequence[str] = field(default_factory=tuple)
    locator_bindings: tuple[tuple[str,str,str], ...] = ()  # verified runtime-only old→new Reference locations
    prompie_service: JsonObject | None = None  # approved exact authenticated service identity
    prompie_membership: JsonObject | None = None  # account-scoped separately approved service set change


@runtime_checkable
class ExternalAccessProbe(Protocol):
    def observe_access(self, account_id: int, target: Target, purpose: Purpose,
                       work_record_id: int | None = None) -> AccessObservation: ...
    def observe_access_existing(self, account_id: int, target: Target, purpose: Purpose,
                                work_record_id: int | None = None) -> AccessObservation:
        """S06 only: inspect an existing profile without reopening interactive login or creating a profile."""


@runtime_checkable
class ExternalCommands(Protocol):
    def observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                work_record_id: int | None = None) -> ObservationEvidence:
        """Read-only (D1)."""
    def observe_existing(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                         work_record_id: int | None = None) -> ObservationEvidence:
        """S06 only: read through a retained profile without allowing profile recreation."""

    def execute(self, command: WriteCommand, reference: JsonObject) -> AttemptEvidence:
        """Effect-capable (D4/D5/D6). Must stop before effect if the claim/pins cannot be verified."""


@dataclass(frozen=True)
class ViewerGrant:
    viewer_url: str          # owner-bound, short-lived
    platform_id: int
    target_url: str
    expires_at: datetime


@runtime_checkable
class RemoteViewer(Protocol):
    def open(self, account_id: int, work_record_id: int, platform_id: int, target_url: str,
             expires_at: datetime) -> ViewerGrant: ...
    def revoke(self, account_id: int, work_record_id: int | None = None) -> None:
        """work_record_id None revokes all of the account's viewers (logout/retirement)."""


@runtime_checkable
class ProfileStore(Protocol):
    """Retained encrypted browser profiles keyed by account + stable platform anchor (SESSION-LIFECYCLE)."""
    def exists(self, account_id: int, platform_anchor: int) -> bool: ...
    def purge(self, account_id: int, platform_anchor: int | None, creation_task_id: int | None) -> Tri:
        """platform_anchor None purges all for the account. Only the given creation generation (N07)."""
    def release_work_resources(self, work_record_id: int) -> Tri: ...
    def list_retained(self, account_id: int | None = None) -> Sequence[tuple[int, int, int | None]]:
        """(account_id, platform_anchor, creation_task_id)."""
