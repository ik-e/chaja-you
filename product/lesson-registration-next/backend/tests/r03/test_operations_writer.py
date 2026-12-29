"""Trusted Operations writer: envelope/ref/owner rules checked before append (Operations V03, DB V12)."""

import pytest

from app.ports.types import OperationType
from app.services.operations.outcomes import Outcome
from app.services.operations.safety import UnsafePayload
from app.services.operations.writer import (
    RECORD_VERSION,
    DuplicateRecord,
    OperationContractError,
    OperationWriter,
)
from tests.r03.fakes import InMemoryOperations

ACC = 7
OTHER = 8


@pytest.fixture
def repo():
    return InMemoryOperations()


@pytest.fixture
def writer(repo):
    return OperationWriter(repo)


def _claim(goal=0, **over):
    data = {
        "execution_claim": True,
        "goal_index": goal,
        "scope_key": "acc7/p1/https://x.example/1",
        "platforms_version": 3,
    }
    data.update(over)
    return data


# --- REQUEST ---


def test_request_is_appended_with_action_and_record_version(writer, repo):
    rid = writer.request(ACC, "L01", {"request_id": "r1", "input": {"snapshot_type": "draft"}})
    row = repo.get(rid)
    assert (row.type, row.action, row.account_id, row.version, row.record_refs) == (
        OperationType.REQUEST,
        "L01",
        ACC,
        RECORD_VERSION,
        (),
    )


@pytest.mark.parametrize("action", ["NOPE", "F01", "EXTERNAL_WORK", "S04"])
def test_request_rejects_unregistered_or_telemetry_action(writer, action):
    with pytest.raises(OperationContractError):
        writer.request(ACC, action, {"request_id": "r1"})


@pytest.mark.parametrize("data", [{}, {"request_id": ""}, {"request_id": 1}])
def test_api_request_requires_request_id(writer, data):
    with pytest.raises(OperationContractError):
        writer.request(ACC, "L01", data)


def test_request_rejects_unsafe_payload(writer, repo):
    with pytest.raises(UnsafePayload):
        writer.request(ACC, "A01", {"request_id": "r1", "input": {"credential": "proof"}})
    assert repo.rows == []


# --- RESPONSE ---


def test_response_references_its_request(writer, repo):
    req = writer.request(ACC, "L01", {"request_id": "r1"})
    res = writer.response(
        req, {"http_status": 201, "result": {"lesson_id": "u", "mutation": "confirmed"}}
    )
    row = repo.get(res)
    assert (
        row.type is OperationType.RESPONSE
        and row.action is None
        and row.record_refs == (req,)
        and row.account_id == ACC
    )


def test_response_requires_result_error_or_result_ref(writer):
    req = writer.request(ACC, "L01", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.response(req, {"http_status": 201})


@pytest.mark.parametrize("status", [99, 600, "201"])
def test_response_http_status_range(writer, status):
    req = writer.request(ACC, "L01", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.response(req, {"http_status": status, "result": {"a": 1}})


def test_response_first_ref_must_be_a_request(writer):
    task = writer.task(ACC, "RECORD_CONSENT", (), {"background_access": True})
    with pytest.raises(OperationContractError):
        writer.response(task, {"result": {"a": 1}})


def test_response_to_missing_request_is_rejected(writer):
    with pytest.raises(OperationContractError):
        writer.response(999, {"result": {"a": 1}})


def test_second_response_for_same_request_is_duplicate(writer):
    req = writer.request(ACC, "L01", {"request_id": "r1"})
    writer.response(req, {"result": {"a": 1}})
    with pytest.raises(DuplicateRecord):
        writer.response(req, {"result": {"a": 2}})


def test_result_ref_must_be_listed_in_refs_and_exist(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    prior = writer.request(ACC, "W03", {"request_id": "r0"})
    writer.response(req, {"result_ref": prior}, extra_refs=(prior,))
    req2 = writer.request(ACC, "W03", {"request_id": "r2"})
    with pytest.raises(OperationContractError):
        writer.response(req2, {"result_ref": prior})


# --- TASK ---


def test_request_driven_task_references_accepted_request(writer, repo):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    task = writer.task(ACC, "EXTERNAL_WORK", (req,), {"operation": "UPDATE"})
    assert repo.get(task).record_refs == (req,) and repo.get(task).action == "EXTERNAL_WORK"


def test_task_rejects_unknown_action(writer):
    with pytest.raises(OperationContractError):
        writer.task(ACC, "L01", (), {})


def test_task_rejects_foreign_owner_ref(writer):
    req = writer.request(OTHER, "W03", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.task(ACC, "EXTERNAL_WORK", (req,), {"operation": "UPDATE"})


def test_task_rejects_missing_ref(writer):
    with pytest.raises(OperationContractError):
        writer.task(ACC, "EXTERNAL_WORK", (123,), {"operation": "UPDATE"})


def test_execution_claim_valid(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    goal = writer.task(ACC, "EXTERNAL_GOAL", (req,), {"goal_index": 0, "operation": "UPDATE"})
    assert writer.task(ACC, "UPDATE_EXTERNAL", (req, goal), _claim())


@pytest.mark.parametrize(
    "over",
    [
        {"goal_index": -1},
        {"goal_index": 1.5},
        {"goal_index": True},
        {"scope_key": ""},
        {"platforms_version": 0},
        {"execution_claim": "true"},
    ],
)
def test_execution_claim_field_rules(writer, over):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.task(ACC, "UPDATE_EXTERNAL", (req,), _claim(**over))


def test_execution_claim_requires_owner_and_ref(writer):
    with pytest.raises(OperationContractError):
        writer.task(None, "UPDATE_EXTERNAL", (), _claim())


def test_execution_claim_only_on_effect_actions(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.task(ACC, "EXTERNAL_GOAL", (req,), _claim())


def test_duplicate_claim_for_same_goal_is_duplicate(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    writer.task(ACC, "UPDATE_EXTERNAL", (req,), _claim(goal=0))
    with pytest.raises(DuplicateRecord):
        writer.task(ACC, "UPDATE_EXTERNAL", (req,), _claim(goal=0))


# --- END ---


def test_end_closes_task_with_owner_and_payload(writer, repo):
    task = writer.task(ACC, "RECORD_CONSENT", (), {"background_access": True})
    end = writer.end(task, Outcome.SUCCESS, result={"background_access": True})
    row = repo.get(end)
    assert (row.type, row.action, row.account_id, row.record_refs) == (
        OperationType.END,
        None,
        ACC,
        (task,),
    )
    assert row.data == {"outcome": "SUCCESS", "result": {"background_access": True}}


def test_end_first_ref_must_be_task(writer):
    req = writer.request(ACC, "L01", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.end(req, Outcome.SUCCESS, result={"a": 1})


def test_failed_end_requires_errors(writer):
    task = writer.task(ACC, "RECORD_CONSENT", (), {"background_access": True})
    with pytest.raises(ValueError):
        writer.end(task, Outcome.FAILED)


def test_second_end_for_same_task_is_duplicate(writer):
    task = writer.task(ACC, "RECORD_CONSENT", (), {"background_access": True})
    writer.end(task, Outcome.SUCCESS, result={"a": 1})
    with pytest.raises(DuplicateRecord):
        writer.end(task, Outcome.UNKNOWN, errors=[{"code": "X", "message": "m"}])


def test_end_extra_refs_must_exist_and_share_owner(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    work = writer.task(ACC, "EXTERNAL_WORK", (req,), {"operation": "UPDATE"})
    goal = writer.task(ACC, "EXTERNAL_GOAL", (req,), {"goal_index": 0})
    goal_end = writer.end(goal, Outcome.SUCCESS, result={"goal_index": 0})
    assert writer.end(
        work, Outcome.SUCCESS, result={"goal_ends": [goal_end]}, extra_refs=(goal_end,)
    )
    other = writer.request(OTHER, "W03", {"request_id": "x"})
    work2 = writer.task(ACC, "EXTERNAL_WORK", (req,), {"operation": "UPDATE"})
    with pytest.raises(OperationContractError):
        writer.end(work2, Outcome.SUCCESS, result={"a": 1}, extra_refs=(other,))


def test_refs_must_not_repeat(writer):
    req = writer.request(ACC, "W03", {"request_id": "r1"})
    with pytest.raises(OperationContractError):
        writer.task(ACC, "EXTERNAL_WORK", (req, req), {"operation": "UPDATE"})
