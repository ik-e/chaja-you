"""S04 restart recovery: orphaned effect claims and the startup/ownership-expiry sweep."""
from dataclasses import replace

import pytest

from app.ports.types import OperationType
from app.services.change_work import ChangeWorkService
from app.services.incident import IncidentClass
from app.services.read_work import ReadWorkService
from app.services.work_recovery import CLAIM_SETTLE_GRACE, recover_expired_work, sweep_unresolved_work
from app.services.work_runtime import LiveWork, WORK_DEADLINE
from tests.r03.support import NOW, conforms
from tests.r03.test_external_read import database_clock, setup  # noqa: F401 (autouse fixture)
from tests.r03.test_work_admission import prepped


class ProcessDied(BaseException):
    """Stands in for the worker process vanishing after the claim commit, mid external call."""


def orphaned_claim():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    incidents = []
    services.incident_notifier = incidents.append
    _, body = prepped(harness, owner, csrf, account)
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(account, "orphaned-execution", body["preparation_id"],
                                        [(body["targets"][0]["lesson_id"], 1)])
    commands = []

    def execute(command, reference):
        commands.append(command)
        raise ProcessDied()

    browser.execute = execute
    with pytest.raises(ProcessDied):
        worker.run(account, work_id)
    claim, = harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, "DELETE_EXTERNAL")
    assert claim.data.get("attempt_no") == 1
    assert not harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
    return harness, owner, account, services, work_id, claim, commands, incidents


def test_orphaned_claim_is_held_until_the_effect_settle_grace_has_passed():
    harness, owner, account, services, work_id, claim, commands, _ = orphaned_claim()
    almost = replace(services, clock=lambda: NOW + WORK_DEADLINE + CLAIM_SETTLE_GRACE / 2, live_work=LiveWork())

    assert not recover_expired_work(almost, account, work_id)
    assert not harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
    assert owner.get(f"/works/{work_id}").status_code == 503
    assert len(commands) == 1


def test_orphaned_claim_closes_as_unknown_after_grace_without_replaying_the_command():
    harness, owner, account, services, work_id, claim, commands, incidents = orphaned_claim()
    later = replace(services, clock=lambda: NOW + WORK_DEADLINE + CLAIM_SETTLE_GRACE, live_work=LiveWork())

    assert recover_expired_work(later, account, work_id)
    end, = harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
    assert end.data["outcome"] == "UNKNOWN"
    result = owner.get(f"/works/{work_id}")
    conforms("W04", result)
    wire, = result.json()["data"]["results"]
    assert wire["external_effect"] == "unknown" and wire["error"]["code"] == "EXTERNAL_EFFECT_UNKNOWN"
    assert len(commands) == 1
    assert [(e.event_class, e.record_id) for e in incidents][-1] == (IncidentClass.EXTERNAL_EFFECT_UNKNOWN, claim.id)
    ChangeWorkService(later, True).run(account, work_id)
    assert len(commands) == 1


def test_claim_held_by_a_live_local_worker_is_never_taken_over():
    harness, owner, account, services, work_id, claim, commands, _ = orphaned_claim()
    later = replace(services, clock=lambda: NOW + WORK_DEADLINE + CLAIM_SETTLE_GRACE)
    with later.live_work.claim(account, work_id, NOW + WORK_DEADLINE) as owned:
        assert owned
        assert not recover_expired_work(later, account, work_id)
    assert not harness.db.operations.find_by_first_ref(claim.id, OperationType.END)


def test_sweep_recovers_only_expired_unresolved_work_from_the_inventory(monkeypatch):
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    reader = ReadWorkService(services, True)
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW - WORK_DEADLINE)
    expired = reader.accept(account, "expired-observation", [(1, None)])
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    fresh = reader.accept(account, "fresh-observation", [(1, None)])
    services.unresolved_work = lambda: [(account, expired), (account, fresh)]

    assert sweep_unresolved_work(services) == [expired]
    conforms("W04", owner.get(f"/works/{expired}"))
    assert owner.get(f"/works/{expired}").json()["data"]["results"][0]["error"]["code"] == "WORK_INTERRUPTED"
    pending = owner.get(f"/works/{fresh}")
    conforms("W04", pending)
    assert pending.json()["data"]["status"] != "ended"
    assert not browser.probes and not browser.reads


def test_sweep_without_inventory_is_a_noop_and_one_failing_work_does_not_stop_the_rest():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    assert sweep_unresolved_work(services) == []
    reader = ReadWorkService(services, True)
    expired = reader.accept(account, "expired-observation", [(1, None)])
    services.clock = lambda: NOW + WORK_DEADLINE
    services.unresolved_work = lambda: [(account + 1, expired), (account, expired)]

    assert sweep_unresolved_work(services) == [expired]


def test_late_original_worker_keeps_the_takeover_record_and_reports_instead_of_overwriting():
    from app.ports.external import AttemptEvidence, EffectState

    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    incidents = []
    services.incident_notifier = incidents.append
    _, body = prepped(harness, owner, csrf, account)
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(account, "late-execution", body["preparation_id"],
                                        [(body["targets"][0]["lesson_id"], 1)])
    later = replace(services, clock=lambda: NOW + WORK_DEADLINE + CLAIM_SETTLE_GRACE, live_work=LiveWork())

    def execute(command, reference):
        assert recover_expired_work(later, account, work_id)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, command.target.url,
                               command.expected_effects)

    browser.execute = execute
    worker.run(account, work_id)
    claim, = harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, "DELETE_EXTERNAL")
    end, = harness.db.operations.find_by_first_ref(claim.id, OperationType.END)
    assert end.data["outcome"] == "UNKNOWN"
    result = owner.get(f"/works/{work_id}")
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "unknown"
    assert IncidentClass.WORK_RECORD_UNCONFIRMED in [e.event_class for e in incidents]


def test_app_startup_sweeps_and_keeps_sweeping_on_the_configured_interval(monkeypatch):
    from threading import Event

    from fastapi.testclient import TestClient

    from app.config import load_settings
    from app.main import create_app
    from tests.r03.support import ENV

    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    reader = ReadWorkService(services, True)
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW - WORK_DEADLINE)
    expired = reader.accept(account, "expired-at-startup", [(1, None)])
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    later = reader.accept(account, "expires-while-running", [(1, None)])
    calls = []
    second_sweep = Event()

    def inventory():
        calls.append(services.clock())
        if services.clock() >= NOW + WORK_DEADLINE:
            second_sweep.set()
        return [(account, expired), (account, later)]

    services.unresolved_work = inventory
    app = create_app(load_settings({**ENV, "WORK_RECOVERY_SWEEP_SECONDS": "1"}), services)
    with TestClient(app):
        assert len(calls) >= 1
        assert owner.get(f"/works/{expired}").json()["data"]["status"] == "ended"
        harness.clock.now = NOW + WORK_DEADLINE
        assert second_sweep.wait(5)
    assert owner.get(f"/works/{later}").json()["data"]["status"] == "ended"
    assert not browser.probes


def test_sweep_interval_must_be_positive():
    from app.config import load_settings
    from tests.r03.support import ENV

    assert load_settings(ENV).work_recovery_sweep_seconds == 60
    with pytest.raises(ValueError):
        load_settings({**ENV, "WORK_RECOVERY_SWEEP_SECONDS": "0"})


def test_one_work_raising_unexpectedly_does_not_skip_the_rest_of_the_sweep(monkeypatch):
    import app.services.work_recovery as recovery

    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    reader = ReadWorkService(services, True)
    broken = reader.accept(account, "broken-observation", [(1, None)])
    expired = reader.accept(account, "expired-observation", [(1, None)])
    services.clock = lambda: NOW + WORK_DEADLINE
    services.unresolved_work = lambda: [(account, broken), (account, expired)]
    real = recovery.recover_expired_work

    def flaky(services_, account_id, work_id):
        if work_id == broken:
            raise RuntimeError("unexpected")
        return real(services_, account_id, work_id)

    monkeypatch.setattr(recovery, "recover_expired_work", flaky)
    assert sweep_unresolved_work(services) == [expired]


def test_app_shutdown_does_not_wait_forever_for_a_stuck_sweep(monkeypatch):
    from threading import Event
    from time import monotonic, sleep

    import app.services.work_recovery as recovery

    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    monkeypatch.setattr(recovery, "SWEEPER_STOP_TIMEOUT_SECONDS", 0.2)
    entered, release = Event(), Event()

    def inventory():
        if entered.is_set():
            release.wait(10)
        entered.set()
        return []

    services.unresolved_work = inventory
    started = monotonic()
    try:
        with recovery.recovery_sweeper(services, 0.01):
            assert entered.wait(1)
            sleep(0.3)  # the periodic sweep is now stuck inside the inventory call
    finally:
        elapsed = monotonic() - started
        release.set()
    assert elapsed < 5


def test_repeated_sweeps_report_the_same_bad_work_only_once():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    incidents = []
    services.incident_notifier = incidents.append
    services.unresolved_work = lambda: [(account + 1, 12345)]   # a record that never passes acceptance
    reported = set()

    for _ in range(3):
        assert sweep_unresolved_work(services, reported) == []
    assert [(i.event_class, i.work_id) for i in incidents] == [(IncidentClass.WORK_RECORD_UNCONFIRMED, 12345)]


def test_orphaned_create_with_materials_closes_unknown_without_leaking_input_or_replay():
    from tests.r03.test_applied_write import write_fixture

    harness, owner, _, account, browser, lesson_id, body = write_fixture("CREATE", internal_material=True)
    services = harness.app.state.services
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(account, "orphaned-create-material", body["preparation_id"], [(lesson_id, 1)])
    sends = []

    def execute(command, reference):
        sends.append(command)
        assert command.materials
        raise ProcessDied()

    browser.execute = execute
    with pytest.raises(ProcessDied):
        worker.run(account, work_id)
    assert harness.db.operations.get(work_id).data["targets"][0]["materials"]
    later = replace(services, clock=lambda: NOW + WORK_DEADLINE + CLAIM_SETTLE_GRACE, live_work=LiveWork())
    assert recover_expired_work(later, account, work_id)
    result = owner.get(f"/works/{work_id}")
    conforms("W04", result)
    wire, = result.json()["data"]["results"]
    assert wire["external_effect"] == "unknown" and "materials" not in wire
    ChangeWorkService(later, True).run(account, work_id)
    assert len(sends) == 1
