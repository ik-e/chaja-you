from app.ports.external import AttemptEvidence, EffectState
from app.ports.types import OperationType
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import database_clock, setup
from tests.r03.test_work_admission import prepped


def test_delete_requires_durable_claim_and_does_not_repeat_external_effect():
    harness, client, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, client, csrf, account)
    calls = []

    def execute(command, reference):
        claim = harness.db.operations.get(command.claim_record_id)
        assert claim.data["execution_claim"] is True
        assert claim.record_refs[0] == command.work_record_id
        calls.append(command)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, command.target.url,
                               command.expected_effects)

    browser.execute = execute
    harness.db.commit_script = ["committed", "unknown_applied", "unknown_applied"]
    first = mutate(client, "POST", "/executions", csrf, json=body)
    assert first.status_code == 202
    work_id = first.json()["data"]["work_id"]
    result = client.get(first.headers["location"])
    conforms("W04", result)
    wire, = result.json()["data"]["results"]
    assert (wire["external_effect"], wire["applied_update"]) == ("confirmed", "confirmed")
    retired = harness.db.lessons.get(lesson_id, account)
    assert retired.applied is None and retired.retired_at is not None
    claim, = harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, "DELETE_EXTERNAL")
    claim_end, = harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
    assert claim_end.data["outcome"] == "SUCCESS"
    retry = mutate(client, "POST", "/executions", csrf, json=body)
    assert retry.json() == first.json()
    assert len(calls) == 1


def test_delete_unknown_claim_or_effect_preserves_applied():
    for failure in ("claim", "effect"):
        harness, client, csrf, account, browser = setup()
        harness.app.state.services.write_admission = lambda uow, target, purpose: True
        lesson_id, body = prepped(harness, client, csrf, account)
        calls = []

        def execute(command, reference):
            calls.append(command)
            raise TimeoutError()

        browser.execute = execute
        if failure == "claim":
            harness.db.commit_script = ["committed", "unknown_lost"]
        response = mutate(client, "POST", "/executions", csrf, json=body)
        assert response.status_code == 202
        assert harness.db.lessons.get(lesson_id, account).applied
        assert len(calls) == (failure == "effect")
        if failure == "effect":
            result = client.get(response.headers["location"])
            conforms("W04", result)
            assert result.json()["data"]["results"][0]["external_effect"] == "unknown"
