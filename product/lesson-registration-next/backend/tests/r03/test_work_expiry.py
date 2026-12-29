"""S04 takeover for expired work already identified by an internal caller."""

from dataclasses import replace
from datetime import timedelta

import pytest

from app.ports.external import AttemptEvidence, EffectState
from app.ports.types import OperationType
from app.services.change_work import ChangeWorkService
from app.services.errors import NotFound
from app.services.read_work import ReadWorkService
from app.services.work_recovery import recover_expired_work
from app.services.work_runtime import WORK_DEADLINE, LiveWork
from tests.r03.support import NOW, conforms
from tests.r03.test_external_read import setup
from tests.r03.test_work_admission import prepped


def test_delayed_read_dispatch_closes_an_expired_acceptance_without_observation():
    harness, owner, _, account, browser = setup()
    services = harness.app.state.services
    worker = ReadWorkService(services, True)
    work_id = worker.accept(account, "delayed-observation", [(1, None)])
    assert harness.db.operations.get(work_id).created_at == NOW
    harness.clock.now = NOW + WORK_DEADLINE

    assert owner.get(f"/works/{work_id}").status_code == 503
    worker.run(account, work_id)
    observed = owner.get(f"/works/{work_id}")
    conforms("W04", observed)
    assert observed.json()["data"]["results"][0]["error"]["code"] == "WORK_INTERRUPTED"
    assert not browser.probes and not browser.reads


def test_expiry_recovery_protects_fresh_active_and_foreign_work():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    _, body = prepped(harness, owner, csrf, account)
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(
        account, "delayed-execution", body["preparation_id"], [(body["targets"][0]["lesson_id"], 1)]
    )
    assert not recover_expired_work(services, account, work_id)
    deadline = NOW + WORK_DEADLINE
    harness.clock.now = deadline
    with services.live_work.claim(account, work_id, deadline) as owned:
        assert owned
        assert not recover_expired_work(services, account, work_id)

    with pytest.raises(NotFound):
        recover_expired_work(services, account + 1, work_id)
    assert owner.get(f"/works/{work_id}").status_code == 503
    worker.run(account, work_id)
    result = owner.get(f"/works/{work_id}")
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "not_reached"
    assert recover_expired_work(services, account, work_id)
    assert not browser.probes


def test_another_worker_holds_expired_claim_and_original_worker_can_record_its_result():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    _, body = prepped(harness, owner, csrf, account)
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(
        account, "running-execution", body["preparation_id"], [(body["targets"][0]["lesson_id"], 1)]
    )
    expired = replace(services, clock=lambda: NOW + WORK_DEADLINE, live_work=LiveWork())
    commands = []

    def execute(command, reference):
        commands.append(command)
        fresh_worker = replace(services, live_work=LiveWork())
        ChangeWorkService(fresh_worker, True).run(account, work_id)
        assert not harness.db.operations.find_by_first_ref(
            command.claim_record_id, OperationType.END
        )
        assert not recover_expired_work(expired, account, work_id)
        ChangeWorkService(expired, True).run(account, work_id)
        assert not harness.db.operations.find_by_first_ref(
            command.claim_record_id, OperationType.END
        )
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    worker.run(account, work_id)
    result = owner.get(f"/works/{work_id}")
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["applied_update"] == "confirmed"
    assert len(commands) == 1
    assert recover_expired_work(expired, account, work_id)


def test_database_and_service_share_an_advancing_clock():
    harness, _, _, account, _ = setup()
    services = harness.app.state.services
    worker = ReadWorkService(services, True)
    harness.clock.now = NOW + timedelta(days=3)
    work_id = worker.accept(account, "advanced-clock", [(1, None)])
    assert harness.db.operations.get(work_id).created_at == services.clock()
