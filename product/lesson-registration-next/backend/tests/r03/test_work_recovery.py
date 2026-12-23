"""S04 fault injection through the normal background worker entry points."""

from app.ports.external import (
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservationEvidence,
    ObservationStatus,
    ObservedField,
)
from app.ports.types import OperationType
from app.services.import_projection import ImportProjection
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import URL, accept, records, setup
from tests.r03.test_import_execution import listed_import
from tests.r03.test_work_admission import prepped


def test_interrupted_write_with_claim_ends_unknown_without_replaying_or_changing_applied():
    harness, owner, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, owner, csrf, account)
    original = harness.db.lessons.get(lesson_id, account)
    commands = []

    def execute(command, reference):
        commands.append(command)
        # Fail both internal attempts to record the uncertain effect.
        harness.db.commit_script = ["not_committed", "not_committed", "unknown_applied"]
        raise ConnectionError("response lost past the external command boundary")

    browser.execute = execute
    response = mutate(owner, "POST", "/executions", csrf, json=body)
    work_id = response.json()["data"]["work_id"]
    result = owner.get(response.headers["location"])
    conforms("W04", result)
    (goal,) = result.json()["data"]["results"]
    assert (goal["external_effect"], goal["applied_update"]) == ("unknown", "not_required")
    assert harness.db.lessons.get(lesson_id, account) == original
    repeated = mutate(owner, "POST", "/executions", csrf, json=body)
    assert repeated.json() == response.json()
    assert len(commands) == 1
    (request,) = harness.db.operations.find_requests(
        account, "W03", {"preparation_id": body["preparation_id"]}
    )
    assert request.id == work_id
    (claim_end,) = harness.db.operations.find_by_first_ref(
        commands[0].claim_record_id, OperationType.END
    )
    assert claim_end.data["result"] == {"external_effect": "unknown"}


def test_interrupted_write_without_claim_is_not_reached():
    harness, owner, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, owner, csrf, account)
    original = harness.db.lessons.get(lesson_id, account)

    def unexpected_execute(*args):
        raise AssertionError("unexpected external command")

    browser.execute = unexpected_execute
    # Acceptance and the goal TASK commit. The external claim never commits.
    harness.db.commit_script = ["committed", "committed", "not_committed"]

    response = mutate(owner, "POST", "/executions", csrf, json=body)
    result = owner.get(response.headers["location"])
    conforms("W04", result)
    (goal,) = result.json()["data"]["results"]
    assert (goal["external_effect"], goal["applied_update"]) == ("not_reached", "not_required")
    assert harness.db.lessons.get(lesson_id, account) == original
    assert not harness.db.operations.find_by_first_ref(
        response.json()["data"]["work_id"], OperationType.TASK, "DELETE_EXTERNAL"
    )


def test_interrupted_read_preserves_completed_goal_and_closes_remaining_inventory():
    harness, owner, csrf, account, browser = setup()
    harness.db.platforms.seed("Second", "https://second.invalid", {"version": 1})
    harness.db.platforms.seed("Third", "https://third.invalid", {"version": 1})
    observe = browser.observe

    def interrupt_second_read(*args):
        evidence = observe(*args)
        if len(browser.reads) == 2:
            harness.db.commit_script = ["not_committed"]
        return evidence

    browser.observe = interrupt_second_read
    response = accept(owner, csrf, [{"platform_id": n} for n in (1, 2, 3)])
    assert response.status_code == 202
    result = owner.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    representative, goals = records(harness, account, response.json()["data"]["work_id"])
    assert [row.data["result"]["read_status"] for row in goals] == [
        "confirmed",
        "unknown",
        "blocked",
    ]
    assert representative.data["result"]["read_status"] == "partial"
    assert len(browser.probes) == len(browser.reads) == 2
    commits = harness.db.commits
    assert owner.get(response.headers["location"]).json() == result.json()
    assert harness.db.commits == commits


def test_interrupted_import_rolls_back_lesson_and_does_not_repeat_observation():
    harness, owner, csrf, account, browser, source = listed_import()
    detail_reads = []

    def observe(owner_id, target, scope, reference, work_id):
        detail_reads.append(target)
        harness.db.commit_script = ["not_committed"]
        return ObservationEvidence(
            target,
            scope,
            ObservationStatus.CONFIRMED,
            fields=(ObservedField("title", FieldState.PRESENT, "Verified", "fixture:title"),),
            observed_at=NOW,
        )

    browser.observe = observe
    harness.app.state.services.import_projector = lambda target, fields, snapshot: ImportProjection(
        {"lesson": {"title": fields[0].value}}
    )
    body = {"work_id": source, "targets": [{"platform_id": 1, "url": URL, "lesson_id": None}]}
    response = mutate(owner, "POST", "/imports", csrf, json=body)
    assert response.status_code == 202
    result = owner.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (goal,) = result.json()["data"]["results"]
    assert (goal["result"], goal["lesson_id"]) == ("not_reached", None)
    assert not harness.db.lessons.list_active(account)
    assert mutate(owner, "POST", "/imports", csrf, json=body).json() == response.json()
    assert len(detail_reads) == 1


def test_confirmed_external_effect_with_persistent_record_failure_stays_unresolved():
    harness, owner, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, owner, csrf, account)
    original = harness.db.lessons.get(lesson_id, account)
    commands = []

    def execute(command, reference):
        commands.append(command)
        harness.db.commit_script = ["not_committed", "not_committed"]
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    response = mutate(owner, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    commits = harness.db.commits
    assert owner.get(response.headers["location"]).status_code == 503
    assert harness.db.commits == commits
    assert not harness.db.operations.find_by_first_ref(
        commands[0].claim_record_id, OperationType.END
    )
    assert harness.db.lessons.get(lesson_id, account) == original
    assert mutate(owner, "POST", "/executions", csrf, json=body).json() == response.json()
    assert len(commands) == 1
