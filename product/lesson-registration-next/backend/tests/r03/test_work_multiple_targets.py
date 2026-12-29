"""An approved work can update different applied slots on the same lesson."""
from dataclasses import replace

import pytest

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, Tri
from app.ports.types import OperationType
from app.services.write_projection import LessonTextMapping
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import URL, database_clock, setup
from tests.r03.test_preparation import FakeConverter, LATEST, item, linked, prepare, ready, seed_lesson

SECOND_URL = "https://second.invalid/listings/1"
TITLE = LATEST["lesson"]["title"]


def batch(operation, *, latest=LATEST):
    harness, client, csrf, account, browser = setup()
    assert mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True}).status_code == 200
    harness.db.platforms.seed("Second", "https://second.invalid", {"version": 1})
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    services.write_text_mappings = tuple(LessonTextMapping(i, 1, "sha256:rules", "title") for i in (1, 2))
    candidate = {**item("title", TITLE), "binding": {"field": "fixture_title"}}
    if operation == "UPDATE":
        candidate.update(applied_diff="CHANGED", applied_value="old")
    services.converter = FakeConverter(ready([candidate]))
    applied = None if operation == "CREATE" else [
        linked(URL, content={"lesson": {"title": "old"}}),
        linked(SECOND_URL, platform_id=2, content={"lesson": {"title": "old"}}),
    ]
    lesson_id = seed_lesson(harness, account, latest=latest, applied=applied)
    prepared = prepare((client, csrf, account), operation, (lesson_id, 1), (lesson_id, 2))
    assert prepared.status_code == 200
    data = prepared.json()["data"]
    assert [target["executable"] for target in data["targets"]] == [True, True]
    body = {"preparation_id": data["preparation_id"],
            "targets": [{"lesson_id": str(lesson_id), "platform_id": i} for i in (1, 2)]}
    commands = []

    def execute(command, reference):
        commands.append(command)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id,
                               URL if command.target.platform_id == 1 else SECOND_URL,
                               command.expected_effects,
                               (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),))

    browser.execute = execute
    return harness, client, csrf, account, lesson_id, body, commands


def submit(client, csrf, body):
    request = mutate(client, "POST", "/executions", csrf, json=body)
    assert request.status_code == 202
    result = client.get(request.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    return request.json()["data"]["work_id"], result.json()["data"]["results"]


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE", "DELETE"))
def test_same_work_can_apply_each_approved_platform_goal_to_the_same_lesson(operation):
    harness, client, csrf, account, lesson_id, body, commands = batch(operation)
    harness.db.commit_script = ["committed", "committed", "committed", "unknown_applied"]

    work_id, results = submit(client, csrf, body)

    assert [entry["platform_id"] for entry in results] == [1, 2]
    assert [(entry["external_effect"], entry["applied_update"]) for entry in results] == [
        ("confirmed", "confirmed"), ("confirmed", "confirmed"),
    ]
    assert [command.target.platform_id for command in commands] == [1, 2]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.latest == LATEST and row.version == 3
    if operation == "DELETE":
        assert row.applied is None
    else:
        assert [link["platform_id"] for link in row.applied] == [1, 2]
    claims = harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, operation + "_EXTERNAL")
    claim_results = [harness.db.operations.find_by_first_ref(task.id, OperationType.END)[0].data["result"]
                     for task in claims]
    assert [entry["applied_lesson_versions"] for entry in claim_results] == [
        {"before": 1, "after": 2}, {"before": 2, "after": 3},
    ]


def test_an_outside_lesson_change_between_sibling_goals_still_requires_reapproval():
    harness, client, csrf, account, lesson_id, body, commands = batch("DELETE")
    users_edit = {"lesson": {"title": "Edited while work was in progress"}}

    class Profiles:
        def release_work_resources(self, work_id):
            row = harness.db.lessons.get(lesson_id, account)
            assert harness.db.lessons.update(replace(row, draft=users_edit), row.version)
            return Tri.YES

    harness.app.state.services.external_profiles = Profiles()
    _, results = submit(client, csrf, body)

    assert [entry["external_effect"] for entry in results] == ["confirmed", "not_reached"]
    assert [command.target.platform_id for command in commands] == [1]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.draft == users_edit
    assert [link["platform_id"] for link in row.applied] == [2]


def test_second_deletion_cannot_retire_lesson_without_approved_retirement():
    harness, client, csrf, account, lesson_id, body, commands = batch("DELETE", latest=None)
    _, results = submit(client, csrf, body)

    assert [entry["external_effect"] for entry in results] == ["confirmed", "not_reached"]
    assert [command.target.platform_id for command in commands] == [1]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.retired_at is None and [link["platform_id"] for link in row.applied] == [2]
