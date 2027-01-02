from dataclasses import replace

from app.ports.types import OperationType
from tests.r03.support import conforms
from tests.r03.test_external_read import accept, database_clock, records, setup


def test_w04_projects_end_and_is_read_only_and_owner_scoped():
    harness, client, csrf, account, browser = setup()
    response = accept(client, csrf)
    work_id = response.json()["data"]["work_id"]
    path = f"/works/{work_id}"
    counts = harness.db.commits, len(browser.probes), len(browser.reads)
    observed = client.get(path)
    assert observed.status_code == 200
    conforms("W04", observed)
    assert observed.json()["data"] == {
        "operation": "READ", "status": "ended", "results": [{"platform_id": 1, "read_status": "confirmed", "items": []}],
    }
    foreign, _, _ = harness.sign_in(harness.new_client(), "another")
    assert foreign.get(path).status_code == 404
    assert (harness.db.commits, len(browser.probes), len(browser.reads)) == (counts[0] + 1, *counts[1:])


def test_w04_inconsistent_goal_end_is_503_without_repair():
    harness, client, csrf, account, browser = setup()
    work_id = accept(client, csrf).json()["data"]["work_id"]
    representative, goals = records(harness, account, work_id)
    goal = goals[0]
    rows = harness.db.operations.rows
    rows[rows.index(goal)] = replace(goal, data={
        **goal.data, "result": {**goal.data["result"], "result": {"platform_id": 2, "items": []}},
    })
    before = harness.db.commits, len(browser.reads)
    response = client.get(f"/works/{work_id}")
    assert response.status_code == 503
    conforms("W04", response)
    assert (harness.db.commits, len(browser.reads)) == before


def test_w04_lost_worker_does_not_turn_a_started_goal_back_into_accepted():
    harness, client, csrf, account, browser = setup()
    work_id = accept(client, csrf).json()["data"]["work_id"]
    representative_end, _ = records(harness, account, work_id)
    rows = harness.db.operations.rows
    rows.remove(representative_end)
    assert any(row.type is OperationType.TASK and row.action == "EXTERNAL_GOAL" for row in rows)
    assert client.get(f"/works/{work_id}").status_code == 503


def test_w04_read_progress_updates_per_target_before_work_ends():
    harness, client, csrf, account, browser = setup()
    harness.db.platforms.seed("Second", "https://second.invalid", {"version": 1})
    harness.db.platforms.seed("Third", "https://third.invalid", {"version": 1})
    foreign, _, _ = harness.sign_in(harness.new_client(), "foreign")
    observed = []
    original = browser.observe

    def observe(owner, target, scope, reference, work):
        before = harness.db.commits, len(browser.reads)
        response = client.get(f"/works/{work}")
        conforms("W04", response)
        assert foreign.get(f"/works/{work}").status_code == 404
        assert before == (harness.db.commits, len(browser.reads))
        data = response.json()["data"]
        assert data["status"] == "running" and "results" not in data
        observed.append(data["target_progress"])
        return original(owner, target, scope, reference, work)

    browser.observe = observe
    response = accept(client, csrf, [{"platform_id": i} for i in (1, 2, 3)])
    assert response.status_code == 202
    assert len(observed) == 3
    for current, rows in enumerate(observed):
        assert rows == [{"goal_index": i, "lesson_id": None, "platform_id": i+1,
                         "state": "ended" if i < current else "running" if i == current else "pending",
                         **({"read_status": "confirmed"} if i < current else {})}
                        for i in range(3)]
    final = client.get(response.headers["location"])
    conforms("W04", final)
    assert [r["read_status"] for r in final.json()["data"]["results"]] == ["confirmed"] * 3
    assert len(browser.reads) == 3
