from uuid import uuid4

import pytest

from app.ports.external import (
    FieldState,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
    ObservedField,
)
from app.ports.types import ExternalDetail, LessonRow, OperationType, Purpose
from app.services.import_projection import ImportProjection
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import URL, accept, setup


def listed_import():
    harness, client, csrf, account, browser = setup()
    browser.items = [
        {
            "url": URL,
            "title": "Listing only",
            "observation": {
                "registration_status": {
                    "state": "present",
                    "value": "active",
                    "observed_at": NOW.isoformat(),
                },
                "exposure_status": {"state": "unsupported"},
                "review": {"state": "unsupported"},
                "student_requests": {"state": "unsupported"},
            },
        }
    ]
    source = accept(client, csrf).json()["data"]["work_id"]
    return harness, client, csrf, account, browser, source


@pytest.mark.parametrize("existing", [False, True])
def test_i01_atomically_saves_only_the_applied_slot_from_verified_detail(existing):
    harness, client, csrf, account, browser, source = listed_import()
    destination = uuid4() if existing else None
    draft = {"lesson": {"title": "Existing draft"}}
    latest = {"lesson": {"title": "Existing latest"}}
    if destination:
        harness.db.lessons.insert(
            LessonRow(destination, 1, account, draft, latest, None, [], NOW, NOW, None)
        )
    mapped = []
    observe_access = browser.observe_access

    def access(owner, target, purpose, work):
        assert purpose is Purpose.IMPORT
        return observe_access(owner, target, purpose, work)

    def observe(owner, target, scope, reference, work):
        assert owner == account and target == ExternalDetail(1, URL)
        assert scope is ObservationScope.DETAIL
        assert harness.db.operations.find_by_first_ref(work, OperationType.TASK, "EXTERNAL_GOAL")
        return ObservationEvidence(
            target,
            scope,
            ObservationStatus.CONFIRMED,
            fields=(
                ObservedField("title", FieldState.PRESENT, "Verified detail", "fixture:title"),
                ObservedField("internal_only", FieldState.PRESENT, "unmapped", "fixture:unmapped"),
            ),
            observed_at=NOW,
        )

    def project(target, fields, snapshot):
        assert target == ExternalDetail(1, URL) and snapshot.version == 1
        mapped.append(fields)
        return ImportProjection({"lesson": {"title": fields[0].value}})

    browser.observe_access = access
    browser.observe = observe
    harness.app.state.services.import_projector = project
    body = {
        "work_id": source,
        "targets": [
            {"platform_id": 1, "url": URL, "lesson_id": str(destination) if destination else None}
        ],
    }
    harness.db.commit_script = ["committed", "committed", "unknown_applied"]
    first = mutate(client, "POST", "/imports", csrf, json=body)
    assert first.status_code == 202
    result = client.get(first.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["result"] == "confirmed"
    if destination:
        assert wire["lesson_id"] == str(destination)
    (row,) = harness.db.lessons.list_active(account)
    assert str(row.id) == wire["lesson_id"]
    assert (row.draft, row.latest) == ((draft, latest) if existing else (None, None))
    (link,) = row.applied
    assert link["content"] == {"lesson": {"title": "Verified detail"}}
    end = harness.db.operations.get(link["record_id"])
    assert end.type is OperationType.END and end.data["result"]["result"] == wire
    repeated = mutate(client, "POST", "/imports", csrf, json=body)
    assert repeated.json() == first.json()
    assert len(mapped) == 1
    assert [field.field_id for field in mapped[0]] == ["title"]


@pytest.mark.parametrize(
    "case",
    ("wrong_target", "invalid_content", "unverified_field", "stale_reference", "rejected_write"),
)
def test_i01_leaves_the_lesson_unchanged_when_verified_content_cannot_be_applied(case, monkeypatch):
    harness, client, csrf, account, browser, source = listed_import()
    calls = []
    if case == "rejected_write":
        monkeypatch.setattr("tests.r03.fakes.InMemoryLessons.insert", lambda self, row: False)

    def observe(owner, target, scope, reference, work):
        actual = ExternalDetail(1, URL + "/different") if case == "wrong_target" else target
        return ObservationEvidence(
            actual,
            scope,
            ObservationStatus.CONFIRMED,
            fields=(
                ObservedField("title", FieldState.PRESENT, "Verified detail", "fixture:title"),
            ),
            observed_at=NOW,
        )

    def project(target, fields, snapshot):
        calls.append(target)
        if case == "stale_reference":
            harness.db.platforms.seed("Test", "https://platform.invalid", {"version": 2})
        if case == "unverified_field":
            return ImportProjection({"lesson": {"title": "Unobserved title"}})
        return ImportProjection(
            {"lesson": {"unknown_property": "wrong"}}
            if case == "invalid_content"
            else {"lesson": {"title": "Verified detail"}}
        )

    browser.observe = observe
    harness.app.state.services.import_projector = project
    body = {"work_id": source, "targets": [{"platform_id": 1, "url": URL, "lesson_id": None}]}
    response = mutate(client, "POST", "/imports", csrf, json=body)
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["result"] == (
        "failed" if case == "rejected_write" else "not_reached"
    )
    if case == "rejected_write":
        request_id = response.json()["data"]["work_id"]
        (goal,) = harness.db.operations.find_by_first_ref(
            request_id, OperationType.TASK, "EXTERNAL_GOAL"
        )
        (end,) = harness.db.operations.find_by_first_ref(goal.id, OperationType.END)
        assert end.data["outcome"] == "FAILED"
    assert result.json()["data"]["results"][0]["lesson_id"] is None
    assert not harness.db.lessons.list_active(account)
    assert len(calls) == (0 if case == "wrong_target" else 1)
