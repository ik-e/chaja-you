"""Closed vocabularies R05 adapters emit (R03/R05 agreement 2026-12-21, AI and exception handling).

ExecutorAction: the only actions the browser executor performs. Identical to the normal-path Reference rule
actions (OpenAPI 17.5 DB_Reference_action.type). Exception plans reuse this list; no new action types.

PRESS_KEYS: PRESS is limited to single navigation/confirmation keys (the Reference schema allows any string;
the executor narrows it). No modifier combinations (Ctrl/Alt/Meta), so no shortcuts can trigger side effects.

ReasonCode: every reason_code an R05 adapter returns, grouped by where it appears. R03 enters exception
diagnosis only for AttemptEvidence NOT_REACHED + STRUCTURE_CHANGED.
"""

from enum import Enum


class ExecutorAction(str, Enum):
    INPUT = "INPUT"  # approved value into a field; value_type "file" covers uploads
    READ = "READ"  # text/value/checked/visible/enabled/exists/count/attribute
    CLICK = "CLICK"
    HOVER = "HOVER"
    PRESS = "PRESS"  # one key from PRESS_KEYS


PRESS_KEYS = frozenset(
    {
        "Enter",
        "Tab",
        "Escape",
        "Space",
        "Backspace",
        "Delete",
        "Home",
        "End",
        "PageUp",
        "PageDown",
        "ArrowUp",
        "ArrowDown",
        "ArrowLeft",
        "ArrowRight",
    }
)

# Actions that may carry an external effect (Reference `effect`); READ and HOVER never may.
EFFECT_CAPABLE_ACTIONS = frozenset(
    {ExecutorAction.INPUT, ExecutorAction.CLICK, ExecutorAction.PRESS}
)


class ReasonCode(str, Enum):
    # AttemptEvidence, NOT_REACHED (proven: no effect-capable step was sent)
    CLAIM_UNVERIFIED = "claim_unverified"
    CLAIM_ALREADY_ATTEMPTED = "claim_already_attempted"
    AUTH_REQUIRED = "auth_required"
    BROWSER_WRITE_DISABLED = "browser_write_disabled"
    STRUCTURE_CHANGED = (
        "structure_changed"  # Reference step did not match the page before any effect
    )
    # AttemptEvidence, FAILED (effect proven absent after an attempt)
    PLATFORM_REJECTED = "platform_rejected"
    TARGET_NOT_FOUND = "target_not_found"
    # AttemptEvidence, UNKNOWN
    RESPONSE_LOST = "response_lost"
    # AccessObservation (D8)
    LOGIN_REQUIRED = "login_required"
    LOGIN_STATE_UNCLEAR = "login_state_unclear"
    ACCOUNT_MISMATCH = "account_mismatch"
    PERMISSION_DENIED = "permission_denied"
    # ObservationEvidence (D1)
    URL_OUTSIDE_PLATFORM = "url_outside_platform"
    UNSUPPORTED_TARGET = "unsupported_target"
    HTTP_ERROR = "http_error"
    # shared by attempts and observations
    PLATFORM_UNREACHABLE = "platform_unreachable"
    PLATFORM_NOT_SUPPORTED = "platform_not_supported"
    PROFILE_BUSY = "profile_busy"


ATTEMPT_REASONS = {
    "not_reached": frozenset(
        {
            ReasonCode.CLAIM_UNVERIFIED,
            ReasonCode.CLAIM_ALREADY_ATTEMPTED,
            ReasonCode.AUTH_REQUIRED,
            ReasonCode.BROWSER_WRITE_DISABLED,
            ReasonCode.STRUCTURE_CHANGED,
            ReasonCode.PLATFORM_UNREACHABLE,
            ReasonCode.PLATFORM_NOT_SUPPORTED,
            ReasonCode.PROFILE_BUSY,
        }
    ),
    "failed": frozenset({ReasonCode.PLATFORM_REJECTED, ReasonCode.TARGET_NOT_FOUND}),
    "unknown": frozenset({ReasonCode.RESPONSE_LOST}),
}
