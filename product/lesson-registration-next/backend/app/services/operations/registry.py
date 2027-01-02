"""OPERATIONS-ACTION-REGISTRY-V02 + FILE-01 overlay (F01/F02 telemetry only).

Registry owns action names and recording policy; payload rules live in the writer (Operations V03).
"""
from enum import Enum


class Policy(Enum):
    RECORD = "record"
    EXCEPTION_ONLY = "exception_only"
    ACTUAL_RUN_ONLY = "actual_run_only"
    INDEPENDENT_CLEANUP_ONLY = "independent_cleanup_only"
    TELEMETRY_ONLY = "telemetry_only"


_R, _X = Policy.RECORD, Policy.EXCEPTION_ONLY

REQUEST_POLICIES: dict[str, Policy] = {
    "A01": _R, "A02": _X, "A03": _R, "A04": _R, "A05": _R,
    "L01": _R, "L02": _X, "L03": _X, "L04": _R, "L05": _R, "L06": _R, "L07": _R,
    "P01": _X, "W01": _R, "W02": _R, "W03": _R, "W04": _X, "I01": _R,
    "W03_STRUCTURE_RECOVERY": Policy.ACTUAL_RUN_ONLY, "S01": Policy.ACTUAL_RUN_ONLY, "S02": Policy.ACTUAL_RUN_ONLY,
    "S03": Policy.INDEPENDENT_CLEANUP_ONLY, "S06": Policy.ACTUAL_RUN_ONLY,
    "F01": Policy.TELEMETRY_ONLY, "F02": Policy.TELEMETRY_ONLY,
    # W02 cancellation signals the existing READ lease; its TASK/END remain
    # owned by W02. HTTP telemetry, not a second business REQUEST/RESPONSE.
    "W02_CANCEL": Policy.TELEMETRY_ONLY,
    # W03 target cancellation signals one pending goal; the parent W03/W04
    # operation remains the durable result owner.
    "W03_CANCEL_TARGET_LOGIN": Policy.TELEMETRY_ONLY,
}

SYSTEM_ACTIONS = frozenset({"S01", "S02", "S03", "S06", "W03_STRUCTURE_RECOVERY"})
API_ACTIONS = frozenset(set(REQUEST_POLICIES) - SYSTEM_ACTIONS)

TASK_ACTIONS = frozenset({
    "EXTERNAL_WORK", "EXTERNAL_GOAL", "CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL",
    "OBSERVE_REFERENCE", "REFERENCE_RUN", "RESTORE_REFERENCE", "REFERENCE_INCIDENT", "RECOVER_STRUCTURE",
    "CLEANUP_RESOURCES", "RECORD_CONSENT", "CREATE_AUTH_PROFILE", "RECORD_AUTH_EVIDENCE",
    "RECONCILE_APPLIED_DELETE", "RECONCILE_PROFILE_BASELINE", "RECONCILE_CREATE_ABSENCE", "RECONCILE_KMONG_COVER_BASELINE", "RECONCILE_KMONG_MEDIA_UNCHANGED",
})
EFFECT_TASK_ACTIONS = frozenset({"CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL"})


def records_api_call(action: str, is_error: bool) -> bool:
    """Whether an HTTP call to `action` produces REQUEST/RESPONSE records."""
    if action not in API_ACTIONS:
        raise ValueError(f"{action} is not a public API action")
    policy = REQUEST_POLICIES[action]
    if policy is Policy.RECORD:
        return True
    if policy is Policy.EXCEPTION_ONLY:
        return is_error
    return False
