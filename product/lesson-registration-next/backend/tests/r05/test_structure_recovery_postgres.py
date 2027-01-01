from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.adapters.postgres import PostgresUnitOfWorkFactory
from app.ai.work_recovery import ObservedElement, RecoveryScope
from app.ports.external import AttemptEvidence, EffectState
from app.services.operations import structure_recovery as shared
from app.services.operations.recovery_execution import _singleflight_native
from app.services.operations.digest import canonical_digest


class OwnWorker:
    scope = RecoveryScope(frozenset({"form"}), {"form": frozenset({"save-control"})},
                          {"native-save": "form"}, {})
    unknown = False
    partial_effect = False

    def __init__(self, serial):
        self.serial = serial
        self.observations = {}
        self.calls = []

    def is_active(self):
        return True

    def handle(self, request):
        self.calls.append(request)
        if request["tool_name"] == "observe":
            e = ObservedElement("el:" + self.serial, "ev:" + self.serial, "form",
                                "button", "Save", "button", True, True)
            self.observations = {e.element_ref: e}
            return {"execution_status": "completed"}
        element = next(iter(self.observations.values()))
        assert request["arguments"]["observed_element_ref"] == element.element_ref
        assert request["arguments"]["evidence_refs"] == [element.evidence_ref]
        return {"execution_status": "completed", "bounded_projection": {"runtime_binding_ref": "binding:" + self.serial}}


def command(account, claim):
    return SimpleNamespace(account_id=account, claim_record_id=claim,
                           target=SimpleNamespace(url=None), expected_effects=("create",))


def evidence(cmd, state):
    return AttemptEvidence(state, cmd.claim_record_id,
                           "https://fixture.invalid/listing" if state is EffectState.CONFIRMED else None,
                           ("create",) if state is EffectState.CONFIRMED else ())


def test_cross_account_workers_one_leader_and_fresh_follower_binding(settings):
    # Two independently created UoW factories (as different API workers) talk to
    # the same disposable PostgreSQL. No platform or paid model traffic.
    factories = [PostgresUnitOfWorkFactory(settings) for _ in range(2)]
    key = canonical_digest(str(uuid4()))
    leader, follower = command(11, 111), command(22, 222)
    a, b = OwnWorker("leader"), OwnWorker("follower")
    started, release = Event(), Event()
    calls = []

    def lead():
        calls.append("ai")
        started.set()
        assert release.wait(10)
        return evidence(leader, EffectState.CONFIRMED)

    def unexpected_ai():
        pytest.fail("follower invoked AI")

    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(_singleflight_native, factories[0], key, leader, a, lead,
                            lambda: evidence(leader, EffectState.NOT_REACHED), unexpected_ai)
        assert started.wait(10)
        try:
            joined = Event()
            def follower_active():
                joined.set()
                return True
            b.is_active = follower_active
            second = pool.submit(_singleflight_native, factories[1], key, follower, b,
                                 unexpected_ai, lambda: evidence(follower, EffectState.NOT_REACHED),
                                 lambda: evidence(follower, EffectState.CONFIRMED))
            assert joined.wait(5)
            assert not b.calls
        finally:
            release.set()
        assert first.result(timeout=10).effect is EffectState.CONFIRMED
        result = second.result(timeout=10)
    # Follower independently verifies own scope and never receives leader's
    # element or external effect; its own approved effect is independently run.
    assert result.claim_record_id == follower.claim_record_id
    assert result.effect is EffectState.CONFIRMED
    assert calls == ["ai"]
    assert [r["tool_name"] for r in b.calls] == ["observe", "propose_runtime_binding"]
    with factories[0]() as uow:
        rows = uow.operations.find_requests(None, shared.ACTION, {"change_key": key})
        assert len(rows) == 1 and rows[0].account_id is None
        assert rows[0].data == {"change_key": key}
        for account in (11,22):
            assert not uow.operations.list_for_account(account, action=shared.ACTION)


@pytest.mark.parametrize("outcome", [EffectState.UNKNOWN, EffectState.NOT_REACHED])
def test_failed_or_unknown_leader_never_repeats(factory, outcome):
    key = canonical_digest(str(uuid4()))
    cmd = command(11, 111)
    b = OwnWorker("leader")
    result = _singleflight_native(factory, key, cmd, b, lambda: evidence(cmd, outcome),
                                  lambda: evidence(cmd, EffectState.NOT_REACHED),
                                  lambda: pytest.fail("unexpected native"))
    assert result.effect is outcome
    other = command(22, 222)
    result = _singleflight_native(factory, key, other, OwnWorker("follower"),
                                  lambda: pytest.fail("duplicate model"),
                                  lambda: evidence(other, EffectState.NOT_REACHED),
                                  lambda: pytest.fail("unverified reuse"))
    assert result.effect is EffectState.NOT_REACHED
    # Distinct structural key may independently lead.
    assert shared.admit(factory, canonical_digest(str(uuid4()))).status == "leader"
