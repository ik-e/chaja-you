from datetime import UTC, datetime, timedelta

import pytest

from app.services.session_maintenance import maintenance_decision


NOW = datetime(2026, 12, 23, 4, 0, tzinfo=UTC)
POLICY = {
    "idle_timeout_seconds": 3600,
    "absolute_timeout_seconds": 86400,
    "maintenance_interval_seconds": 3600,
    "maintenance_action": "refresh-cookie",
    "auth_check": "account-menu-visible",
    "evidence": ["reference-page-1"],
    "automation_permission": "allowed",
}
SUPPORTED = frozenset({"refresh-cookie", "account-menu-visible"})


@pytest.mark.parametrize("kwargs,reason", [
    ({"background_consent": False}, "CONSENT_REQUIRED"),
    ({"background_consent": None}, "CONSENT_UNKNOWN"),
    ({"profile_exists": False}, "PROFILE_MISSING"),
    ({"profile_generation_current": False}, "PROFILE_GENERATION_STALE"),
    ({"policy": {**POLICY, "automation_permission": "denied"}}, "POLICY_DENIED"),
    ({"policy": {**POLICY, "automation_permission": "unknown"}}, "POLICY_UNKNOWN"),
    ({"policy": {**POLICY, "maintenance_action": "unrecognized"}}, "ACTION_UNSUPPORTED"),
    ({"policy": {**POLICY, "auth_check": "unrecognized"}}, "AUTH_CHECK_UNSUPPORTED"),
    ({"policy": {**POLICY, "evidence": []}}, "POLICY_EVIDENCE_MISSING"),
    ({"policy": {**POLICY, "maintenance_interval_seconds": None}}, "INTERVAL_UNKNOWN"),
])
def test_maintenance_requires_every_consent_profile_and_reference_gate(kwargs, reason):
    values = {"background_consent": True, "profile_exists": True,
              "profile_generation_current": True, "policy": POLICY,
              "last_maintained_at": None}
    values.update(kwargs)
    decision = maintenance_decision(now=NOW, supported_actions=SUPPORTED, **values)
    assert (decision.status, decision.reason) == ("HOLD", reason)


def test_maintenance_is_due_when_authorized_profile_has_never_been_checked():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy=POLICY, last_maintained_at=None, now=NOW, supported_actions=SUPPORTED)
    assert (decision.status, decision.action, decision.auth_check) == (
        "DUE", "refresh-cookie", "account-menu-visible")


def test_maintenance_interval_is_not_due_until_elapsed():
    last = NOW - timedelta(seconds=3599)
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy=POLICY, last_maintained_at=last, now=NOW, supported_actions=SUPPORTED)
    assert (decision.status, decision.reason) == ("SKIP", "NOT_DUE")


def test_maintenance_becomes_due_at_exact_interval():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy=POLICY, last_maintained_at=NOW - timedelta(seconds=3600), now=NOW,
        supported_actions=SUPPORTED)
    assert decision.status == "DUE"


@pytest.mark.parametrize("last,now", [(datetime(2026, 12, 23, 3), NOW), (NOW + timedelta(seconds=1), NOW)])
def test_naive_or_future_maintenance_timestamp_is_held(last, now):
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy=POLICY, last_maintained_at=last, now=now, supported_actions=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "TIME_BASIS_UNKNOWN")


def test_invalid_policy_shape_is_held():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy={"automation_permission": "allowed"}, last_maintained_at=None, now=NOW,
        supported_actions=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "POLICY_INVALID")


@pytest.mark.parametrize("field,value", [
    ("idle_timeout_seconds", True), ("absolute_timeout_seconds", 0),
    ("maintenance_action", 7), ("auth_check", " "),
])
def test_malformed_reference_policy_values_are_held(field, value):
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        policy={**POLICY, field: value}, last_maintained_at=None, now=NOW,
        supported_actions=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "POLICY_INVALID")
