from datetime import UTC, datetime, timedelta

import pytest

from app.services.session_maintenance import maintenance_decision, resolve_policy_references


NOW = datetime(2026, 12, 23, 4, 0, tzinfo=UTC)
POLICY = {
    "idle_timeout_seconds": 3600,
    "absolute_timeout_seconds": 86400,
    "maintenance_interval_seconds": 1800,
    "maintenance_action": "/pages/0/items/0/actions/0",
    "auth_check": "/pages/0/items/1/actions/0",
    "evidence": ["reference-page-1"],
    "automation_permission": "allowed",
}
SUPPORTED = frozenset({"/pages/0/items/0/actions/0", "/pages/0/items/1/actions/0"})
REFERENCE = {"version": 1, "pages": [{"page_url": "https://platform.example/account", "items": [
    {"locator": {"fixed": "css=.refresh"}, "actions": [{"type": "READ", "property": "visible"}]},
    {"locator": {"fixed": "css=.account-menu"}, "actions": [{"type": "READ", "property": "visible"}]},
    {"locator": {"fixed": "css=.lesson-title"}, "actions": [{"type": "READ", "property": "visible"}]},
]}]}
AUTH_CHECK_LOCATION = ("https://platform.example/account", "css=.account-menu")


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
              "profile_generation_current": True, "auth_generation_current": True, "policy": POLICY,
              "last_maintained_at": None}
    values.update(kwargs)
    decision = maintenance_decision(now=NOW, auth_started_at=NOW - timedelta(seconds=60),
                                    authorized_pointers=SUPPORTED, **values)
    assert (decision.status, decision.reason) == ("HOLD", reason)


def test_maintenance_is_due_when_authorized_profile_has_never_been_checked():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy=POLICY, auth_started_at=NOW - timedelta(seconds=1800), last_maintained_at=None, now=NOW,
        authorized_pointers=SUPPORTED)
    assert (decision.status, decision.action, decision.auth_check) == (
        "DUE", "/pages/0/items/0/actions/0", "/pages/0/items/1/actions/0")


def test_maintenance_interval_is_not_due_until_elapsed():
    last = NOW - timedelta(seconds=1799)
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy=POLICY, auth_started_at=NOW - timedelta(seconds=3600), last_maintained_at=last, now=NOW,
        authorized_pointers=SUPPORTED)
    assert (decision.status, decision.reason) == ("SKIP", "NOT_DUE")


def test_maintenance_becomes_due_at_exact_interval():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy=POLICY, auth_started_at=NOW - timedelta(seconds=7200),
        last_maintained_at=NOW - timedelta(seconds=1800), now=NOW, authorized_pointers=SUPPORTED)
    assert decision.status == "DUE"


@pytest.mark.parametrize("last,now", [(datetime(2026, 12, 23, 3), NOW), (NOW + timedelta(seconds=1), NOW)])
def test_naive_or_future_maintenance_timestamp_is_held(last, now):
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy=POLICY, auth_started_at=NOW - timedelta(seconds=60), last_maintained_at=last, now=now,
        authorized_pointers=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "TIME_BASIS_UNKNOWN")


def test_invalid_policy_shape_is_held():
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy={"automation_permission": "allowed"}, auth_started_at=NOW - timedelta(seconds=60),
        last_maintained_at=None, now=NOW, authorized_pointers=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "POLICY_INVALID")


@pytest.mark.parametrize("field,value", [
    ("idle_timeout_seconds", True), ("absolute_timeout_seconds", 0),
    ("maintenance_action", 7), ("auth_check", " "),
])
def test_malformed_reference_policy_values_are_held(field, value):
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True,
        policy={**POLICY, field: value}, auth_started_at=NOW - timedelta(seconds=60),
        last_maintained_at=None, now=NOW, authorized_pointers=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", "POLICY_INVALID")


@pytest.mark.parametrize("policy,reason", [
    ({**POLICY, "idle_timeout_seconds": None}, "TIMEOUT_UNKNOWN"),
    ({**POLICY, "absolute_timeout_seconds": None}, "TIMEOUT_UNKNOWN"),
    ({**POLICY, "maintenance_interval_seconds": 3600}, "INTERVAL_NOT_BEFORE_IDLE"),
])
def test_maintenance_requires_known_timeouts_and_interval_before_idle(policy, reason):
    decision = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True, policy=policy, auth_started_at=NOW - timedelta(seconds=60),
        last_maintained_at=None, now=NOW, authorized_pointers=SUPPORTED)
    assert (decision.status, decision.reason) == ("HOLD", reason)


def test_maintenance_holds_when_auth_generation_is_unknown_or_stale():
    for current, reason in ((None, "AUTH_GENERATION_UNKNOWN"), (False, "AUTH_GENERATION_STALE")):
        decision = maintenance_decision(
            background_consent=True, profile_exists=True, profile_generation_current=True,
            auth_generation_current=current, policy=POLICY, auth_started_at=NOW - timedelta(seconds=60),
            last_maintained_at=None, now=NOW, authorized_pointers=SUPPORTED)
        assert (decision.status, decision.reason) == ("HOLD", reason)


def test_maintenance_holds_after_idle_or_absolute_expiry():
    idle_expired = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True, policy=POLICY, auth_started_at=NOW - timedelta(seconds=7200),
        last_maintained_at=None, now=NOW, authorized_pointers=SUPPORTED)
    absolute_expired = maintenance_decision(
        background_consent=True, profile_exists=True, profile_generation_current=True,
        auth_generation_current=True, policy=POLICY, auth_started_at=NOW - timedelta(seconds=86400),
        last_maintained_at=NOW - timedelta(seconds=1), now=NOW, authorized_pointers=SUPPORTED)
    assert (idle_expired.status, idle_expired.reason) == ("HOLD", "SESSION_EXPIRED")
    assert (absolute_expired.status, absolute_expired.reason) == ("HOLD", "SESSION_EXPIRED")


def test_policy_action_and_auth_check_must_resolve_to_exact_read_only_reference_pointers():
    resolved = resolve_policy_references(REFERENCE, "https://platform.example", POLICY, AUTH_CHECK_LOCATION)
    assert resolved == SUPPORTED


@pytest.mark.parametrize("action", ["/pages/0/items/0/actions/1", "/pages/8/items/0/actions/0", "refresh-cookie"])
def test_policy_pointer_that_is_missing_or_not_read_only_is_rejected(action):
    reference = {"version": 1, "pages": [{"page_url": "https://platform.example/account", "items": [
        {"locator": {"fixed": "css=.refresh"}, "actions": [
            {"type": "READ", "property": "visible"}, {"type": "CLICK", "changes": []}]},
        {"locator": {"fixed": "css=.account-menu"}, "actions": [{"type": "READ", "property": "visible"}]},
    ]}]}
    policy = {**POLICY, "maintenance_action": action}
    assert resolve_policy_references(reference, "https://platform.example", policy, AUTH_CHECK_LOCATION) is None


def test_policy_pointer_rejects_cross_origin_auth_check():
    reference = {**REFERENCE, "pages": [{**REFERENCE["pages"][0], "page_url": "https://evil.example/account"}]}
    assert resolve_policy_references(reference, "https://platform.example", POLICY, AUTH_CHECK_LOCATION) is None


def test_auth_check_pointer_must_match_independent_login_marker():
    policy = {**POLICY, "auth_check": "/pages/0/items/2/actions/0"}
    assert resolve_policy_references(REFERENCE, "https://platform.example", policy, AUTH_CHECK_LOCATION) is None
