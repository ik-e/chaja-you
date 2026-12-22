"""S07 strict policy and time gates. Runtime dispatch remains a separate service boundary."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlsplit

from app.services.operations.safety import is_safe_business_url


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
_READ_PROPERTIES = frozenset({"text", "value", "checked", "visible", "enabled", "exists", "count", "attribute"})


def _same_origin(left: str, right: str) -> bool:
    try:
        a, b = urlsplit(left), urlsplit(right)
        if not (is_safe_business_url(left) and is_safe_business_url(right)):
            return False
        def origin(parts):
            scheme = parts.scheme.lower()
            host = (parts.hostname or "").lower()
            port = parts.port
            if port is None or (scheme == "https" and port == 443) or (scheme == "http" and port == 80):
                port = None
            return scheme, host, port
        return origin(a) == origin(b)
    except ValueError:
        return False


def _pointer_tokens(pointer: str) -> tuple[str, ...] | None:
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        return None
    values = []
    for raw in pointer[1:].split("/"):
        i = 0
        while i < len(raw):
            if raw[i] == "~":
                if i + 1 >= len(raw) or raw[i + 1] not in "01":
                    return None
                i += 2
            else:
                i += 1
        values.append(raw.replace("~1", "/").replace("~0", "~"))
    return tuple(values)


def _resolve(document: Any, tokens: tuple[str, ...]) -> Any | None:
    current = document
    for token in tokens:
        if isinstance(current, dict):
            if token not in current:
                return None
            current = current[token]
        elif isinstance(current, list) and token.isdigit() and (token == "0" or not token.startswith("0")):
            index = int(token)
            if index >= len(current):
                return None
            current = current[index]
        else:
            return None
    return current


def _reference_read(reference: dict[str, Any], homepage_url: str, pointer: str) -> dict[str, Any] | None:
    tokens = _pointer_tokens(pointer)
    if (tokens is None or len(tokens) != 6 or tokens[0] != "pages" or tokens[2] != "items"
            or tokens[4] != "actions"):
        return None
    action = _resolve(reference, tokens)
    page = _resolve(reference, tokens[:2])
    if (not isinstance(action, dict) or action.get("type") != "READ"
            or action.get("property") not in _READ_PROPERTIES or not isinstance(page, dict)
            or not isinstance(page.get("page_url"), str)
            or not _same_origin(homepage_url, page["page_url"])):
        return None
    return action


def resolve_policy_references(reference: dict[str, Any], homepage_url: str, policy: dict[str, Any],
                              auth_check_location: tuple[str, str]) -> frozenset[str] | None:
    """Resolve the exact N05 JSON Pointers to same-origin, read-only Reference actions."""
    if not isinstance(policy, dict):
        return None
    action_pointer, auth_pointer = policy.get("maintenance_action"), policy.get("auth_check")
    if (not isinstance(action_pointer, str) or not isinstance(auth_pointer, str)
            or action_pointer == auth_pointer):
        return None
    action = _reference_read(reference, homepage_url, action_pointer)
    auth = _reference_read(reference, homepage_url, auth_pointer)
    if action is None or auth is None or auth.get("property") not in {"visible", "exists"}:
        return None
    tokens = _pointer_tokens(auth_pointer)
    page = None if tokens is None else _resolve(reference, tokens[:2])
    item = None if tokens is None else _resolve(reference, tokens[:4])
    if (not isinstance(auth_check_location, tuple) or len(auth_check_location) != 2
            or not isinstance(page, dict) or not isinstance(item, dict)
            or page.get("page_url") != auth_check_location[0]
            or not isinstance(item.get("locator"), dict)
            or item["locator"].get("fixed") != auth_check_location[1]):
        return None
    return frozenset({action_pointer, auth_pointer})


def maintenance_decision(*, background_consent: bool | None, profile_exists: bool | None,
                         profile_generation_current: bool | None, auth_generation_current: bool | None,
                         policy: dict[str, Any] | None, auth_started_at: datetime | None,
                         last_maintained_at: datetime | None, now: datetime,
                         authorized_pointers: frozenset[str]) -> MaintenanceDecision:
    """Permit a due read-only action only for the consented, same-generation, unexpired session."""
    if background_consent is not True:
        return MaintenanceDecision("HOLD", "CONSENT_UNKNOWN" if background_consent is None else "CONSENT_REQUIRED")
    if profile_exists is not True:
        return MaintenanceDecision("HOLD", "PROFILE_UNKNOWN" if profile_exists is None else "PROFILE_MISSING")
    if profile_generation_current is not True:
        return MaintenanceDecision("HOLD", "PROFILE_GENERATION_UNKNOWN" if profile_generation_current is None
                                   else "PROFILE_GENERATION_STALE")
    if auth_generation_current is not True:
        return MaintenanceDecision("HOLD", "AUTH_GENERATION_UNKNOWN" if auth_generation_current is None
                                   else "AUTH_GENERATION_STALE")
    if not isinstance(policy, dict) or set(policy) != _POLICY_KEYS:
        return MaintenanceDecision("HOLD", "POLICY_INVALID")
    for field in ("idle_timeout_seconds", "absolute_timeout_seconds", "maintenance_interval_seconds"):
        value = policy[field]
        if value is not None and (type(value) is not int or value < 1):
            return MaintenanceDecision("HOLD", "POLICY_INVALID")
    if any(policy[field] is not None and (not isinstance(policy[field], str) or not policy[field].strip())
           for field in ("maintenance_action", "auth_check")):
        return MaintenanceDecision("HOLD", "POLICY_INVALID")
    if policy["automation_permission"] != "allowed":
        reason = "POLICY_UNKNOWN" if policy["automation_permission"] == "unknown" else "POLICY_DENIED"
        return MaintenanceDecision("HOLD", reason)
    evidence = policy["evidence"]
    if (not isinstance(evidence, list) or not evidence
            or any(not isinstance(item, str) or not item.strip() for item in evidence)):
        return MaintenanceDecision("HOLD", "POLICY_EVIDENCE_MISSING")
    interval = policy["maintenance_interval_seconds"]
    if interval is None:
        return MaintenanceDecision("HOLD", "INTERVAL_UNKNOWN")
    idle, absolute = policy["idle_timeout_seconds"], policy["absolute_timeout_seconds"]
    if idle is None or absolute is None:
        return MaintenanceDecision("HOLD", "TIMEOUT_UNKNOWN")
    if interval >= idle:
        return MaintenanceDecision("HOLD", "INTERVAL_NOT_BEFORE_IDLE")
    action, check = policy["maintenance_action"], policy["auth_check"]
    if not isinstance(action, str) or action not in authorized_pointers:
        return MaintenanceDecision("HOLD", "ACTION_UNSUPPORTED")
    if not isinstance(check, str) or check not in authorized_pointers:
        return MaintenanceDecision("HOLD", "AUTH_CHECK_UNSUPPORTED")
    if (now.tzinfo is None or now.utcoffset() is None or auth_started_at is None
            or auth_started_at.tzinfo is None or auth_started_at.utcoffset() is None
            or auth_started_at > now):
        return MaintenanceDecision("HOLD", "TIME_BASIS_UNKNOWN")
    if (last_maintained_at is not None and (last_maintained_at.tzinfo is None
            or last_maintained_at.utcoffset() is None or last_maintained_at > now)):
        return MaintenanceDecision("HOLD", "TIME_BASIS_UNKNOWN")
    last_activity = last_maintained_at or auth_started_at
    if now >= auth_started_at + timedelta(seconds=absolute):
        return MaintenanceDecision("HOLD", "SESSION_EXPIRED")
    elapsed = (now - last_activity).total_seconds()
    if elapsed >= idle:
        return MaintenanceDecision("HOLD", "SESSION_EXPIRED")
    if elapsed < interval:
        return MaintenanceDecision("SKIP", "NOT_DUE", action, check)
    return MaintenanceDecision("DUE", action=action, auth_check=check)
