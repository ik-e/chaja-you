from dataclasses import replace
from datetime import timedelta

import pytest

from app.ports.external import AttemptEvidence, EffectState, ViewerGrant
from app.ports.types import OperationType, Purpose
from app.services.work_runtime import LiveWork
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import accept, database_clock, records, setup
from tests.r03.test_work_admission import prepped


def test_live_work_target_cancel_is_atomic_and_does_not_cancel_neighbor_or_success():
    live=LiveWork();deadline=NOW+timedelta(minutes=1);grant=ViewerGrant(
        "https://viewer.invalid/target",1,"https://platform.invalid/item",deadline)
    with live.claim(7,99,deadline) as owned:
        assert owned and live.publish(99,grant,0)
        assert live.cancel_goal_login(7,99,0,NOW)
        assert live.goal_cancelled(7,99,0,NOW)
        assert not live.goal_cancelled(7,99,1,NOW)
        assert not live.complete_goal_login(99,0)
        assert not live.start_goal_effect(7,99,0,NOW)
        assert live.publish(99,grant,1)
        assert live.complete_goal_login(99,1)
        assert live.start_goal_effect(7,99,1,NOW)
        assert not live.cancel_goal_login(7,99,1,NOW)


def test_login_wait_exposes_only_owned_viewer_and_reobserves_before_d1():
    harness, client, csrf, account, browser = setup()
    browser.login_required = True
    foreign, _, _ = harness.sign_in(harness.new_client(), "foreign")
    seen, revoked = [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            assert owner == account and platform == 1
            return ViewerGrant("https://viewer.invalid/session", platform, target_url, NOW + timedelta(seconds=10))

        def revoke(self, owner, work_record_id=None):
            revoked.append((owner, work_record_id))

    harness.app.state.services.external_viewer = Viewer()
    original = browser.observe_access

    def observe_access(owner, target, purpose, work):
        if browser.probes:
            response = client.get(f"/works/{work}")
            conforms("W04", response)
            seen.append(response.json()["data"])
            assert foreign.get(f"/works/{work}").status_code == 404
            browser.login_required = False
        return original(owner, target, purpose, work)

    browser.observe_access = observe_access
    response = accept(client, csrf)
    work_id = response.json()["data"]["work_id"]
    assert seen == [{
        "operation": "READ", "status": "interaction_required",
        "interaction": {"url": "https://viewer.invalid/session", "platform_id": 1,
                        "expires_at": (NOW + timedelta(seconds=10)).isoformat()},
        "target_progress": [{"goal_index": 0, "lesson_id": None, "platform_id": 1,
                             "state": "login_required"}],
    }]
    assert revoked == [(account, work_id)]
    assert len(browser.probes) == 2 and len(browser.reads) == 1
    assert "viewer.invalid" not in str(harness.db.operations.rows)


def test_local_diagnostic_hold_keeps_remote_viewer_open_after_login(monkeypatch):
    harness, client, csrf, account, browser = setup()
    browser.login_required = True
    services = harness.app.state.services
    services.viewer_diagnostic_hold_seconds = 120
    revoked, timers = [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            return ViewerGrant("https://viewer.invalid/session", platform, target_url,
                               NOW + timedelta(seconds=10))

        def revoke(self, owner, work_record_id=None):
            revoked.append((owner, work_record_id))

    class DeferredTimer:
        def __init__(self, seconds, callback):
            self.seconds, self.callback = seconds, callback

        def start(self):
            timers.append(self)

    monkeypatch.setattr("app.services.external.Timer", DeferredTimer)
    services.external_viewer = Viewer()
    original = browser.observe_access

    def observe_access(owner, target, purpose, work):
        if browser.probes:
            browser.login_required = False
        return original(owner, target, purpose, work)

    browser.observe_access = observe_access
    response = accept(client, csrf)
    work_id = response.json()["data"]["work_id"]
    end, _ = records(harness, account, work_id)
    assert end.data["result"]["read_status"] == "confirmed"
    assert revoked == [] and len(timers) == 1 and timers[0].seconds == 120
    timers[0].callback()
    assert revoked == [(account, work_id)]


@pytest.mark.parametrize("while_waiting", ("login", "logout", "basis_changed", "expired", "corrupt_start"))
def test_w03_persists_start_before_waiting_and_fences_claim_until_verified_login(while_waiting):
    harness, client, csrf, account, browser = setup()
    another, _, _ = harness.sign_in(harness.new_client(), "foreign")
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    services.viewer_diagnostic_hold_seconds = 600
    lesson_id, body = prepped(harness, client, csrf, account)
    browser.login_required = True
    viewers, revoked, sent = [], [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            assert owner == account
            viewers.append((work, target_url))
            return ViewerGrant("https://viewer.invalid/delete", platform, target_url, NOW + timedelta(seconds=10))

        def revoke(self, owner, work_record_id=None):
            revoked.append((owner, work_record_id))

    services.external_viewer = Viewer()
    original = browser.observe_access

    def observe_access(owner, target, purpose, work):
        assert purpose is Purpose.DELETE
        if browser.probes:
            state = client.get(f"/works/{work}")
            conforms("W04", state)
            assert state.json()["data"]["status"] == "interaction_required"
            assert another.get(f"/works/{work}").status_code == 404
            goal, = harness.db.operations.find_by_first_ref(work, OperationType.TASK, "EXTERNAL_GOAL")
            assert goal.data["target"]["url"] == target.url
            assert not harness.db.operations.find_by_first_ref(work, OperationType.TASK, "DELETE_EXTERNAL")
            if while_waiting == "logout":
                assert mutate(client, "DELETE", "/auth/session", csrf).status_code == 200
            elif while_waiting == "basis_changed":
                changed = mutate(client, "PUT", f"/lessons/{lesson_id}/draft", csrf,
                                 json={"content": {"lesson": {"title": "New draft"}}, "materials": []})
                assert changed.status_code == 200
            elif while_waiting == "expired":
                harness.clock.now += timedelta(seconds=11)
            elif while_waiting == "corrupt_start":
                rows = harness.db.operations.rows
                position = rows.index(goal)
                rows[position] = replace(goal, data={**goal.data, "target": {"platform_id": 2}})
                inconsistent = client.get(f"/works/{work}")
                assert inconsistent.status_code == 503
                conforms("W04", inconsistent)
                rows[position] = goal
            browser.login_required = False
        return original(owner, target, purpose, work)

    def execute(command, reference):
        assert (account, command.work_record_id) not in revoked  # authenticated work keeps its viewer until completion
        assert harness.db.operations.get(command.claim_record_id).data["execution_claim"] is True
        sent.append(command)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, command.target.url,
                               command.expected_effects)

    browser.observe_access = observe_access
    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    work_id = response.json()["data"]["work_id"]
    if while_waiting == "logout":
        client, _, _ = harness.sign_in(client)
    finished = client.get(response.headers["location"])
    conforms("W04", finished)
    wire, = finished.json()["data"]["results"]
    assert len(viewers) == 1 and (account, work_id) in revoked
    assert "viewer.invalid" not in str(harness.db.operations.rows)
    if while_waiting in ("login", "corrupt_start"):
        assert len(sent) == 1 and wire["external_effect"] == "confirmed"
    else:
        assert not sent and wire["external_effect"] == "not_reached"
        assert harness.db.lessons.get(lesson_id, account).applied


def test_w03_target_cancel_wins_login_race_without_claim_or_effect():
    harness, client, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    _, body = prepped(harness, client, csrf, account)
    browser.login_required = True
    revoked, sent = [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            return ViewerGrant("https://viewer.invalid/goal", platform, target_url, NOW + timedelta(seconds=10))
        def revoke(self, owner, work_record_id=None):
            revoked.append(work_record_id)

    services.external_viewer = Viewer()
    original = browser.observe_access
    def observe(owner, target, purpose, work):
        result = original(owner, target, purpose, work)
        if len(browser.probes) > 1:
            cancel = mutate(client, "POST", f"/works/{work}/targets/0/cancel-login", csrf)
            assert cancel.status_code == 200, cancel.text
        return result
    def execute(command, reference):
        sent.append(command)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, command.target.url, command.expected_effects)
    browser.observe_access = observe
    browser.execute = execute
    accepted = mutate(client, "POST", "/executions", csrf, json=body)
    work_id = accepted.json()["data"]["work_id"]
    response = client.get(accepted.headers["location"])
    conforms("W04", response)
    wire = response.json()["data"]["results"][0]
    assert wire["external_effect"] == "not_reached"
    assert wire["execution_diagnostic"]["reason_code"] == "goal_cancelled"
    assert not sent and revoked == [work_id]


def test_w03_revokes_a_viewer_even_when_the_grant_response_is_lost():
    harness, client, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    browser.login_required = True
    lesson_id, body = prepped(harness, client, csrf, account)
    attempts, revoked = [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            attempts.append((owner, work))
            raise TimeoutError("grant response lost")

        def revoke(self, owner, work_record_id=None):
            revoked.append((owner, work_record_id))

    services.external_viewer = Viewer()
    response = mutate(client, "POST", "/executions", csrf, json=body)
    work_id = response.json()["data"]["work_id"]
    assert attempts == revoked == [(account, work_id)]
    wire, = client.get(response.headers["location"]).json()["data"]["results"]
    assert wire["external_effect"] == "not_reached"
    assert wire["error"]["code"] == "EXTERNAL_AUTH_REQUIRED"
    assert harness.db.lessons.get(lesson_id, account).applied
