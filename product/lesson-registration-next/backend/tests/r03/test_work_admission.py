from dataclasses import replace
from uuid import uuid4

from app.ports.types import LessonRow, OperationType
from app.services.lesson.materials import remove_applied_link
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import URL, accept, setup


def seed_lesson(harness, account, url=URL):
    lesson_id = uuid4()
    content = {"lesson": {"title": "Applied"}}
    harness.db.lessons.insert(
        LessonRow(
            lesson_id,
            1,
            account,
            None,
            None,
            [
                {"platform_id": 1, "url": url, "record_id": 1, "content": content},
            ],
            [],
            NOW,
            NOW,
            None,
        )
    )
    return lesson_id


def prepped(harness, client, csrf, account):
    lesson_id = seed_lesson(harness, account)
    selected = {"platform_id": 1, "lesson_id": str(lesson_id)}
    prep = mutate(
        client, "POST", "/preparations", csrf, json={"operation": "DELETE", "targets": [selected]}
    )
    assert prep.status_code == 200
    return lesson_id, {
        "preparation_id": prep.json()["data"]["preparation_id"],
        "targets": [selected],
    }


def test_w03_rechecks_basis_and_returns_the_same_work_after_expiry():
    from datetime import timedelta

    harness, client, csrf, account, browser = setup(enabled=False)
    lesson_id, body = prepped(harness, client, csrf, account)
    row = harness.db.lessons.get(lesson_id, account)
    harness.db.lessons.update(
        replace(row, applied=[{**row.applied[0], "url": URL + "?changed=1"}]), row.version
    )
    assert mutate(client, "POST", "/executions", csrf, json=body).status_code == 409
    _, fresh = prepped(harness, client, csrf, account)
    first = mutate(client, "POST", "/executions", csrf, json=fresh)
    assert first.status_code == 202
    conforms("W03", first)
    result = client.get(first.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "not_reached"
    harness.clock.now += timedelta(minutes=35)
    again = mutate(client, "POST", "/executions", csrf, json=fresh)
    assert again.status_code == 202 and again.json() == first.json()
    assert not browser.reads and not browser.probes


def test_i01_uses_only_owned_confirmed_unlinked_results_and_deduplicates():
    harness, client, csrf, account, browser = setup()
    observed_at = NOW.isoformat()
    browser.items = [
        {
            "url": URL,
            "title": "Registered",
            "observation": {
                "registration_status": {
                    "state": "present",
                    "value": "active",
                    "observed_at": observed_at,
                },
                "exposure_status": {
                    "state": "present",
                    "value": "visible",
                    "observed_at": observed_at,
                },
                "review": {"state": "unsupported", "observed_at": observed_at},
                "student_requests": {"state": "unsupported", "observed_at": observed_at},
            },
        }
    ]
    source = accept(client, csrf).json()["data"]["work_id"]
    body = {"work_id": source, "targets": [{"platform_id": 1, "url": URL, "lesson_id": None}]}
    unknown = {"work_id": source, "targets": [{**body["targets"][0], "url": URL + "/other"}]}
    assert mutate(client, "POST", "/imports", csrf, json=unknown).status_code == 422
    foreign, foreign_csrf, _ = harness.sign_in(harness.new_client(), "foreign")
    assert mutate(foreign, "POST", "/imports", foreign_csrf, json=body).status_code == 404
    first = mutate(client, "POST", "/imports", csrf, json=body)
    assert first.status_code == 202
    conforms("I01", first)
    same = mutate(client, "POST", "/imports", csrf, json=body)
    assert same.status_code == 202 and same.json() == first.json()
    result = client.get(first.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["result"] == "not_reached"
    assert harness.db.lessons.list_active(account) == []


def test_l6_removes_only_matched_link_and_remaps_following_pointers():
    harness, _, _, account, _ = setup()
    lesson_id = seed_lesson(harness, account)
    row = harness.db.lessons.get(lesson_id, account)
    second = {**row.applied[0], "platform_id": 2, "url": URL + "2"}
    row = replace(
        row,
        applied=[*row.applied, second],
        materials=[
            {
                "url": "https://materials.invalid/file",
                "targets": ["/applied/0/content/lesson", "/applied/1/content/lesson"],
            },
        ],
    )
    result = remove_applied_link(row, 0, NOW)
    assert result.applied == [second]
    assert result.materials[0]["targets"] == ["/applied/0/content/lesson"]
    removed = remove_applied_link(result, 0, NOW)
    assert removed.applied is None and removed.retired_at == NOW
    assert removed.materials[0]["targets"] == []


def test_a03_conflicts_with_started_unended_effect_and_a04_revokes_viewer():
    class Viewer:
        revoked = []

        def revoke(self, account_id, work_record_id=None):
            self.revoked.append((account_id, work_record_id))

    harness, client, csrf, account, _ = setup()
    viewer = Viewer()
    harness.app.state.services.external_viewer = viewer
    from app.services.operations.writer import OperationWriter

    writer = OperationWriter(harness.db.operations)
    request = writer.request(
        account, "W03", {"request_id": "fixture", "operation": "DELETE", "targets": []}
    )
    writer.task(
        account,
        "DELETE_EXTERNAL",
        (request,),
        {"execution_claim": True, "goal_index": 0, "scope_key": "fixture", "platforms_version": 1},
    )
    assert mutate(client, "DELETE", "/account", csrf).status_code == 409
    assert harness.db.accounts.get(account).retired_at is None
    assert mutate(client, "DELETE", "/auth/session", csrf).status_code == 200
    assert viewer.revoked == [(account, None)]
    assert harness.db.operations.find_by_first_ref(request, OperationType.TASK, "DELETE_EXTERNAL")
