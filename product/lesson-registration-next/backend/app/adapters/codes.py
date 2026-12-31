"""Closed vocabularies R05 adapters emit (R03/R05 agreement 2026-12-21, AI and exception handling).

ExecutorAction: the only actions the browser executor performs. Identical to the normal-path Reference rule
actions (OpenAPI 17.5 DB_Reference_action.type). Exception plans reuse this list; no new action types.

PRESS_KEYS: PRESS is limited to single navigation/confirmation keys (the Reference schema allows any string;
the executor narrows it). No modifier combinations (Ctrl/Alt/Meta), so no shortcuts can trigger side effects.

ReasonCode: every reason_code an R05 adapter returns. The effect is a separate fact.
NOT_REACHED + STRUCTURE_CHANGED is a preliminary candidate for diagnosis only; an independently
verified no-effect boundary and authorized scope are still required before another write attempt.
"""
from enum import Enum


class ExecutorAction(str, Enum):
    INPUT = "INPUT"        # approved value into a field; value_type "file" covers uploads
    READ = "READ"          # text/value/checked/visible/enabled/exists/count/attribute
    CLICK = "CLICK"
    HOVER = "HOVER"
    PRESS = "PRESS"        # one key from PRESS_KEYS


PRESS_KEYS = frozenset({"Enter", "Tab", "Escape", "Space", "Backspace", "Delete", "Home", "End",
                        "PageUp", "PageDown", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"})

# Actions that may carry an external effect (Reference `effect`); READ and HOVER never may.
EFFECT_CAPABLE_ACTIONS = frozenset({ExecutorAction.INPUT, ExecutorAction.CLICK, ExecutorAction.PRESS})


class ReasonCode(str, Enum):
    # AttemptEvidence, NOT_REACHED (proven: no effect-capable step was sent)
    CLAIM_UNVERIFIED = "claim_unverified"
    CLAIM_ALREADY_ATTEMPTED = "claim_already_attempted"
    AUTH_REQUIRED = "auth_required"
    BROWSER_WRITE_DISABLED = "browser_write_disabled"
    STRUCTURE_CHANGED = "structure_changed"        # Reference step did not match the page before any effect
    # AttemptEvidence, FAILED (effect proven absent after an attempt)
    PLATFORM_REJECTED = "platform_rejected"
    TARGET_NOT_FOUND = "target_not_found"
    # AttemptEvidence, UNKNOWN
    RESPONSE_LOST = "response_lost"
    GOAL_CANCELLED = "goal_cancelled"
    # AccessObservation (D8)
    LOGIN_REQUIRED = "login_required"
    LOGIN_STATE_UNCLEAR = "login_state_unclear"
    ACCOUNT_MISMATCH = "account_mismatch"
    PERMISSION_DENIED = "permission_denied"
    # ObservationEvidence (D1)
    URL_OUTSIDE_PLATFORM = "url_outside_platform"
    UNSUPPORTED_TARGET = "unsupported_target"
    READ_SUPPORT_UNVERIFIED = "read_support_unverified"
    HTTP_ERROR = "http_error"
    HTTP_403 = "http_403"
    HTTP_429 = "http_429"
    # Observation provenance only; never authorizes a write or retry by itself.
    DETAIL_REDIRECT_UNCONFIRMED = "detail_redirect_unconfirmed"
    EXACT_HTTP_NOT_FOUND = "exact_http_not_found"
    OWNER_INVENTORY_EXACT_ABSENCE = "owner_inventory_exact_absence"
    OWNER_LIST_COMPLETE = "owner_list_complete"
    # shared by attempts and observations
    PLATFORM_UNREACHABLE = "platform_unreachable"
    PLATFORM_NOT_SUPPORTED = "platform_not_supported"
    PROFILE_BUSY = "profile_busy"
    PROFILE_MISSING = "profile_missing"  # existing-profile-only S06 access/observation

    # Runtime diagnostics: reason does not establish the external effect or AI eligibility.
    ACCESS_UNAVAILABLE = "access_unavailable"
    ACCESS_UNKNOWN = "access_unknown"
    APPROVED_EFFECT_MISMATCH = "approved_effect_mismatch"
    APPROVED_FILE_LOADER_UNAVAILABLE = "approved_file_loader_unavailable"
    APPROVED_INPUT_BINDING_UNRESOLVED = "approved_input_binding_unresolved"
    APPROVED_INPUT_INVALID = "approved_input_invalid"
    APPROVED_INPUT_REFERENCE_MISMATCH = "approved_input_reference_mismatch"
    APPROVED_INPUTS_NOT_ON_EFFECT_PAGE = "approved_inputs_not_on_effect_page"
    INPUT_UNAVAILABLE = "input_unavailable"
    OWNERSHIP_UNCONFIRMED = "ownership_unconfirmed"
    PAGE_UNAVAILABLE = "page_unavailable"
    PRECONDITION_FAILED = "precondition_failed"
    PURPOSE_NOT_WRITABLE = "purpose_not_writable"
    REFERENCE_DIALOG_PATH_UNRESOLVED = "reference_dialog_path_unresolved"
    REFERENCE_LOCATOR_INVALID = "reference_locator_invalid"
    REFERENCE_LOCATOR_UNRESOLVED = "reference_locator_unresolved"
    REFERENCE_OPERATION_AMBIGUOUS = "reference_operation_ambiguous"
    REFERENCE_OPERATION_MISSING = "reference_operation_missing"
    REFERENCE_PAGE_URL_INVALID = "reference_page_url_invalid"
    REFERENCE_PAGE_URL_PARAMETER_UNRESOLVED = "reference_page_url_parameter_unresolved"
    REFERENCE_PAGES_MISSING = "reference_pages_missing"
    REFERENCE_PLAN_REJECTED = "reference_plan_rejected"
    REFERENCE_RESULT_CHECK_MISSING = "reference_result_check_missing"
    REFERENCE_RESULT_READBACK_MISSING = "reference_result_readback_missing"
    REFERENCE_RESULT_URL_INVALID = "reference_result_url_invalid"
    REFERENCE_URL_OUTSIDE_PLATFORM = "reference_url_outside_platform"
    REFERENCE_VERSION_MISMATCH = "reference_version_mismatch"
    REQUIRED_CREATE_INPUT_MISSING = "required_create_input_missing"
    SAVE_UNCONFIRMED = "save_unconfirmed"
    # Prompie service-membership diagnostics; effect is classified independently.
    CLEANUP_DELETE_UNCONFIRMED = "cleanup_delete_unconfirmed"
    MEMBERSHIP_VERIFICATION_FAILED = "membership_verification_failed"
    RECEIPT_UNCONFIRMED = "receipt_unconfirmed"
    SAVE_NOT_REACHED = "save_not_reached"
    SAVE_RECEIPT_UNKNOWN = "save_receipt_unknown"
    CURRENT_VALUES_MATCH_EFFECT_UNKNOWN = "current_values_match_effect_unknown"
    VIEWER_SESSION_UNAVAILABLE = "viewer_session_unavailable"
    WORKER_FAILURE = "worker_failure"
    WORKER_UNAVAILABLE = "worker_unavailable"


ATTEMPT_REASONS = {
    "not_reached": frozenset({ReasonCode.CLAIM_UNVERIFIED, ReasonCode.CLAIM_ALREADY_ATTEMPTED, ReasonCode.AUTH_REQUIRED,
                              ReasonCode.BROWSER_WRITE_DISABLED, ReasonCode.STRUCTURE_CHANGED,
                              ReasonCode.PLATFORM_UNREACHABLE, ReasonCode.PLATFORM_NOT_SUPPORTED, ReasonCode.PROFILE_BUSY}),
    "failed": frozenset({ReasonCode.PLATFORM_REJECTED, ReasonCode.TARGET_NOT_FOUND}),
    "unknown": frozenset({ReasonCode.RESPONSE_LOST}),
}
