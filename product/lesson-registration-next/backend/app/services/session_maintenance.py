"""S07 policy gate. This module decides eligibility only; it never opens a profile or performs an action."""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class MaintenanceDecision:
    status: str  # DUE | SKIP | HOLD
    reason: str | None = None
    action: str | None = None
    auth_check: str | None = None


_POLICY_KEYS = frozenset({
    "idle_timeout_seconds", "absolute_timeout_seconds", "maintenance_interval_seconds",
    "maintenance_action", "auth_check", "evidence", "automation_permission",
})


def maintenance_decision(*, background_consent: bool | None, profile_exists: bool | None,
                         profile_generation_current: bool | None, policy: dict[str, Any] | None,
                         last_maintained_at: datetime | None, now: datetime,
                         supported_actions: frozenset[str]) -> MaintenanceDecision:
    """Return a strict S07 eligibility result using only explicit trusted inputs.

    Supported action identifiers come from the platform adapter, not from the Reference value itself.
    A DUE result is only permission for a caller to enqueue; it does not authorize a browser effect.
    """
    if background_consent is not True:
        return MaintenanceDecision("HOLD", "CONSENT_UNKNOWN" if background_consent is None else "CONSENT_REQUIRED")
    if profile_exists is not True:
        return MaintenanceDecision("HOLD", "PROFILE_UNKNOWN" if profile_exists is None else "PROFILE_MISSING")
    if profile_generation_current is not True:
        return MaintenanceDecision("HOLD", "PROFILE_GENERATION_UNKNOWN" if profile_generation_current is None
                                   else "PROFILE_GENERATION_STALE")
    if not isinstance(policy, dict) or set(policy) != _POLICY_KEYS:
        return MaintenanceDecision("HOLD", "POLICY_INVALID")
    for field in ("idle_timeout_seconds", "absolute_timeout_seconds", "maintenance_interval_seconds"):
        value = policy[field]
        if value is not None and (type(value) is not int or value < 1):
            return MaintenanceDecision("HOLD", "POLICY_INVALID")
    if any(policy[field] is not None and (not isinstance(policy[field], str) or not policy[field].strip())
           for field in ("maintenance_action", "auth_check")):
        return MaintenanceDecision("HOLD", "POLICY_INVALID")
    permission = policy["automation_permission"]
    if permission != "allowed":
        return MaintenanceDecision("HOLD", "POLICY_UNKNOWN" if permission == "unknown" else "POLICY_DENIED")
    evidence = policy["evidence"]
    if (not isinstance(evidence, list) or not evidence
            or any(not isinstance(item, str) or not item.strip() for item in evidence)):
        return MaintenanceDecision("HOLD", "POLICY_EVIDENCE_MISSING")
    interval = policy["maintenance_interval_seconds"]
    if interval is None:
        return MaintenanceDecision("HOLD", "INTERVAL_UNKNOWN")
    if type(interval) is not int or interval < 1:
        return MaintenanceDecision("HOLD", "POLICY_INVALID")
    action, check = policy["maintenance_action"], policy["auth_check"]
    if not isinstance(action, str) or not action.strip() or action not in supported_actions:
        return MaintenanceDecision("HOLD", "ACTION_UNSUPPORTED")
    if not isinstance(check, str) or not check.strip() or check not in supported_actions:
        return MaintenanceDecision("HOLD", "AUTH_CHECK_UNSUPPORTED")
    if now.tzinfo is None or now.utcoffset() is None:
        return MaintenanceDecision("HOLD", "TIME_BASIS_UNKNOWN")
    if last_maintained_at is None:
        return MaintenanceDecision("DUE", action=action, auth_check=check)
    if (last_maintained_at.tzinfo is None or last_maintained_at.utcoffset() is None
            or last_maintained_at > now):
        return MaintenanceDecision("HOLD", "TIME_BASIS_UNKNOWN")
    if (now - last_maintained_at).total_seconds() < interval:
        return MaintenanceDecision("SKIP", "NOT_DUE", action, check)
    return MaintenanceDecision("DUE", action=action, auth_check=check)
