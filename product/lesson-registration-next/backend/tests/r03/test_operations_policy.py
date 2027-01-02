"""Registry V02, outcome rules (Operations V03 / EXTERNAL-WORK-COMMON §4), payload safety, digest."""
import pytest

from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome, aggregate, end_payload, write_goal_outcome
from app.services.operations.registry import (
    REQUEST_POLICIES, TASK_ACTIONS, API_ACTIONS, Policy, records_api_call,
)
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url

OPENAPI_18 = {"A01", "A02", "A03", "A04", "A05", "L01", "L02", "L03", "L04", "L05", "L06", "L07",
              "P01", "W01", "W02", "W03", "W04", "I01"}


# --- registry ---

def test_request_actions_are_18_operations_plus_system_runs_and_file_telemetry():
    assert set(REQUEST_POLICIES) == OPENAPI_18 | {"S01", "S02", "S03", "S06", "F01", "F02", "W02_CANCEL", "W03_CANCEL_TARGET_LOGIN", "W03_STRUCTURE_RECOVERY"}
    assert REQUEST_POLICIES["F01"] is Policy.TELEMETRY_ONLY and REQUEST_POLICIES["F02"] is Policy.TELEMETRY_ONLY
    assert not {"S04", "S05", "S07"} & set(REQUEST_POLICIES)


def test_api_registry_matches_published_contract():
    from app.schemas.contract import CONTRACT
    assert API_ACTIONS == CONTRACT.operation_ids()
    assert REQUEST_POLICIES["W02_CANCEL"] is Policy.TELEMETRY_ONLY
    assert not records_api_call("W02_CANCEL", False)
    assert not records_api_call("W02_CANCEL", True)


def test_task_actions_match_registry_v02_with_reconciliation_overlay():
    assert TASK_ACTIONS == {"EXTERNAL_WORK", "EXTERNAL_GOAL", "CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL",
                            "OBSERVE_REFERENCE", "REFERENCE_RUN", "RESTORE_REFERENCE", "REFERENCE_INCIDENT",
                            "CLEANUP_RESOURCES", "RECORD_CONSENT", "CREATE_AUTH_PROFILE", "RECORD_AUTH_EVIDENCE", "RECONCILE_APPLIED_DELETE", "RECONCILE_PROFILE_BASELINE", "RECONCILE_CREATE_ABSENCE", "RECONCILE_KMONG_COVER_BASELINE", "RECONCILE_KMONG_MEDIA_UNCHANGED", "RECOVER_STRUCTURE"}


@pytest.mark.parametrize("action,is_error,expected", [
    ("L01", False, True), ("L01", True, True),
    ("L02", False, False), ("L02", True, True),
    ("W04", False, False), ("W04", True, True),
    ("F01", False, False), ("F01", True, False),
])
def test_api_recording_policy(action, is_error, expected):
    assert records_api_call(action, is_error) is expected


def test_system_actions_are_not_api_calls():
    with pytest.raises(ValueError):
        records_api_call("S01", False)
    with pytest.raises(ValueError):
        records_api_call("W03_STRUCTURE_RECOVERY", False)


# --- outcomes ---

@pytest.mark.parametrize("effect,applied,expected", [
    ("confirmed", "confirmed", Outcome.SUCCESS),
    ("confirmed", "not_required", Outcome.SUCCESS),
    ("confirmed", "failed", Outcome.FAILED),
    ("confirmed", "unknown", Outcome.UNKNOWN),
    ("failed", "not_required", Outcome.FAILED),
    ("not_reached", "not_required", Outcome.FAILED),
    ("unknown", "not_required", Outcome.UNKNOWN),
])
def test_allowed_write_combinations(effect, applied, expected):
    assert write_goal_outcome(effect, applied) is expected


@pytest.mark.parametrize("effect,applied", [
    ("failed", "confirmed"), ("not_reached", "failed"), ("unknown", "confirmed"), ("unknown", "unknown"),
    ("confirmed", "bogus"),
])
def test_forbidden_write_combinations(effect, applied):
    with pytest.raises(ValueError):
        write_goal_outcome(effect, applied)


@pytest.mark.parametrize("outcomes,expected", [
    ([Outcome.SUCCESS, Outcome.SUCCESS], Outcome.SUCCESS),
    ([Outcome.SUCCESS, Outcome.FAILED], Outcome.FAILED),
    ([Outcome.FAILED, Outcome.UNKNOWN, Outcome.SUCCESS], Outcome.UNKNOWN),
])
def test_representative_aggregate(outcomes, expected):
    assert aggregate(outcomes) is expected


def test_aggregate_of_nothing_is_rejected():
    with pytest.raises(ValueError):
        aggregate([])


def test_end_payload_success_may_omit_errors():
    assert end_payload(Outcome.SUCCESS, result={"a": 1}) == {"outcome": "SUCCESS", "result": {"a": 1}}


@pytest.mark.parametrize("outcome", [Outcome.FAILED, Outcome.UNKNOWN])
def test_end_payload_non_success_requires_errors(outcome):
    with pytest.raises(ValueError):
        end_payload(outcome)
    assert end_payload(outcome, errors=[{"code": "X", "message": "m"}])["errors"]


def test_end_payload_rejects_empty_result_and_empty_errors():
    with pytest.raises(ValueError):
        end_payload(Outcome.SUCCESS, result={})
    with pytest.raises(ValueError):
        end_payload(Outcome.FAILED, errors=[])


# --- payload safety ---

@pytest.mark.parametrize("data", [
    {"credential": "x"},
    {"input": {"nested": [{"session_cookie": "x"}]}},
    {"id_token": "x"},
    {"g_csrf_token": "x"},
    {"Authorization": "Bearer x"},
    {"viewer_url": "https://v.example/abc"},
    {"password": "x"},
    {"url": "https://user:pw@example.com/a"},
    {"url": "https://bucket.s3.amazonaws.com/k?X-Amz-Signature=abc&X-Amz-Credential=c"},
    {"items": ["https://example.com/a?access_token=abc"]},
])
def test_unsafe_payload_is_rejected_without_echoing_value(data):
    with pytest.raises(UnsafePayload) as e:
        assert_safe_payload(data)
    assert "abc" not in str(e.value) and "pw" not in str(e.value)


def test_safe_business_payload_passes():
    assert_safe_payload({"request_id": "r1", "targets": [{"platform_id": 1, "lesson_id": "u"}],
                         "url": "https://example.com/lesson/123?page=2"})


@pytest.mark.parametrize("url,ok", [
    ("https://example.com/lesson/123", True),
    ("http://example.com/a?b=1", True),
    ("https://example.com/a#frag", False),
    ("https://u@example.com/a", False),
    ("ftp://example.com/a", False),
    ("https://example.com/a b", False),
    ("https://example.com/a?signature=1", False),
    ("https://example.com/a?X-Amz-Signature=1", False),
    ("https://example.com/search?keyword=python&author=kim&monkey=1", True),
    ("https://example.com/a?api_key=1", False),
    ("https://example.com/a?X-Goog-Credential=1", False),
    ("https://example.com/a?sig=1", False),
])
def test_business_url_policy(url, ok):
    assert is_safe_business_url(url) is ok


# --- digest ---

def test_digest_is_key_order_independent_and_value_sensitive():
    a = canonical_digest({"b": 1, "a": {"y": "한글", "x": [1, 2]}})
    assert a == canonical_digest({"a": {"x": [1, 2], "y": "한글"}, "b": 1})
    assert a != canonical_digest({"b": 2, "a": {"y": "한글", "x": [1, 2]}})
    assert len(a) == 64 and int(a, 16) >= 0
