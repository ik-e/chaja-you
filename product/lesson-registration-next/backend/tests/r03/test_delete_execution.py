from app.ports.external import AttemptEvidence, EffectState, Tri
from app.ports.types import OperationType
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import setup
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
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    harness.db.commit_script = [
        "committed",
        "unknown_applied",
        "unknown_applied",
        "unknown_applied",
    ]
    first = mutate(client, "POST", "/executions", csrf, json=body)
    assert first.status_code == 202
    work_id = first.json()["data"]["work_id"]
    result = client.get(first.headers["location"])
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert (wire["external_effect"], wire["applied_update"]) == ("confirmed", "confirmed")
    retired = harness.db.lessons.get(lesson_id, account)
    assert retired.applied is None and retired.retired_at is not None
    (claim,) = harness.db.operations.find_by_first_ref(
        work_id, OperationType.TASK, "DELETE_EXTERNAL"
    )
    (claim_end,) = harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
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

        def execute(command, reference, calls=calls):
            calls.append(command)
            raise TimeoutError()

        browser.execute = execute
        if failure == "claim":
            harness.db.commit_script = ["committed", "committed", "unknown_lost"]
        response = mutate(client, "POST", "/executions", csrf, json=body)
        assert response.status_code == 202
        assert harness.db.lessons.get(lesson_id, account).applied
        assert len(calls) == (failure == "effect")
        if failure == "effect":
            result = client.get(response.headers["location"])
            conforms("W04", result)
            assert result.json()["data"]["results"][0]["external_effect"] == "unknown"


def test_delete_retries_only_the_internal_transaction_when_commit_is_proven_lost():
    harness, client, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, client, csrf, account)
    calls = []

    def execute(command, reference):
        calls.append(command)
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    harness.db.commit_script = ["committed", "committed", "committed", "unknown_lost"]
    first = mutate(client, "POST", "/executions", csrf, json=body)
    result = client.get(first.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert (wire["external_effect"], wire["applied_update"]) == ("confirmed", "confirmed")
    assert harness.db.lessons.get(lesson_id, account).retired_at is not None
    assert len(calls) == 1


def test_delete_storage_outage_after_effect_keeps_pending_records_and_never_resends():
    harness, client, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, client, csrf, account)
    calls = []

    def execute(command, reference):
        calls.append(command)
        harness.db.fail_from_enter = harness.db.enters + 1
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    accepted = mutate(client, "POST", "/executions", csrf, json=body)
    assert accepted.status_code == 202
    harness.db.fail_from_enter = None
    assert client.get(accepted.headers["location"]).status_code == 503
    assert harness.db.lessons.get(lesson_id, account).applied
    again = mutate(client, "POST", "/executions", csrf, json=body)
    assert again.json() == accepted.json()
    assert len(calls) == 1


def test_delete_cleanup_failure_has_separate_records_and_preserves_confirmed_result():
    harness, client, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True

    class ProfileStore:
        def release_work_resources(self, work_id):
            return Tri.UNKNOWN

    services.external_profiles = ProfileStore()
    _, body = prepped(harness, client, csrf, account)
    browser.execute = lambda command, reference: AttemptEvidence(
        EffectState.CONFIRMED, command.claim_record_id, command.target.url, command.expected_effects
    )
    response = mutate(client, "POST", "/executions", csrf, json=body)
    work_id = response.json()["data"]["work_id"]
    (cleanup,) = harness.db.operations.find_by_first_ref(
        work_id, OperationType.TASK, "CLEANUP_RESOURCES"
    )
    (cleanup_end,) = harness.db.operations.find_by_first_ref(cleanup.id, OperationType.END)
    assert cleanup_end.data["outcome"] == "UNKNOWN"
    result = client.get(response.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "confirmed"
