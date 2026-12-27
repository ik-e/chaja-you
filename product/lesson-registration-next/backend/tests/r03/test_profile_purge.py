"""S03 purge of retained browser profiles on consent withdrawal and account retirement (N07 generations)."""
from app.ports.external import Tri
from app.ports.types import OperationType
from app.services.incident import IncidentClass
from app.services.profile_purge import purge_obsolete_profiles
from tests.r03.support import Harness, mutate


class Profiles:
    """Retained profiles keyed by (account, anchor) -> creation generation (a work record id)."""

    def __init__(self):
        self.retained: dict[tuple[int, int], int | None] = {}
        self.results: list[Tri] = []
        self.calls: list[tuple[int, int | None, int | None]] = []

    def exists(self, account_id, platform_anchor):
        return (account_id, platform_anchor) in self.retained

    def purge(self, account_id, platform_anchor, creation_task_id):
        self.calls.append((account_id, platform_anchor, creation_task_id))
        result = self.results.pop(0) if self.results else Tri.YES
        if result is Tri.YES:
            self.retained.pop((account_id, platform_anchor), None)
        return result

    def release_work_resources(self, work_record_id):
        return Tri.YES

    def list_retained(self, account_id=None):
        return [(a, p, g) for (a, p), g in sorted(self.retained.items()) if account_id is None or a == account_id]


def signed_in(profiles=None, sub="google-sub-1", harness=None):
    harness = harness or Harness(external_profiles=profiles or Profiles())
    client, csrf, account = harness.sign_in(harness.new_client(), sub=sub)
    incidents = []
    harness.app.state.services.incident_notifier = incidents.append
    return harness, client, csrf, account, incidents


def ops(harness, action, type=OperationType.TASK):
    return [r for r in harness.db.operations.rows if r.type is type and r.action == action]


def attempts(harness):
    return [r for r in ops(harness, "CLEANUP_RESOURCES") if r.data.get("resource") == "retained_profile"]


def withdrawals(harness):
    return [t for t in ops(harness, "CLEANUP_RESOURCES") if t.data.get("resource") == "retained_profiles"]


def end_of(harness, task):
    ends = harness.db.operations.find_by_first_ref(task.id, OperationType.END)
    return ends[0] if ends else None


def withdraw(client, csrf):
    assert mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True}).status_code == 200
    assert mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": False}).status_code == 200


def test_withdrawal_purges_profiles_created_before_it_and_keeps_newer_generations():
    profiles = Profiles()
    harness, client, csrf, account, _ = signed_in(profiles)
    profiles.retained[(account, 7)] = 1            # created by an earlier work
    withdraw(client, csrf)
    obligation, = withdrawals(harness)
    profiles.retained[(account, 8)] = obligation.id + 1   # authorized after the withdrawal

    purge_obsolete_profiles(harness.app.state.services)

    assert profiles.calls == [(account, 7, 1)]
    assert set(profiles.retained) == {(account, 8)}
    attempt, = attempts(harness)
    assert attempt.record_refs[0] == obligation.id
    assert (attempt.data["platform_anchor"], attempt.data["creation_task_id"]) == (7, 1)
    assert end_of(harness, attempt).data["outcome"] == "SUCCESS"
    assert end_of(harness, obligation).data["outcome"] == "SUCCESS"


def test_withdrawal_purges_immediately_without_waiting_for_the_sweep():
    profiles = Profiles()
    harness, client, csrf, account, _ = signed_in(profiles)
    profiles.retained[(account, 7)] = 1
    withdraw(client, csrf)
    assert profiles.retained == {}


def test_retirement_purges_every_profile_of_the_account_only():
    profiles = Profiles()
    harness, client, csrf, account, _ = signed_in(profiles)
    _, _, _, other, _ = signed_in(sub="google-sub-2", harness=harness)
    profiles.retained.update({(account, 7): 1, (account, 9): None, (account, 11): 10**9, (other, 7): 2})

    assert mutate(client, "DELETE", "/account", csrf).status_code == 200

    assert set(profiles.retained) == {(other, 7)}          # a retired account has no newer authorized generation
    assert {(a.data["platform_anchor"], a.data["reason"]) for a in attempts(harness)} == {
        (7, "account_retired"), (9, "account_retired"), (11, "account_retired")}


def test_unconfirmed_purge_is_reported_and_retried_until_it_succeeds():
    profiles = Profiles()
    harness, client, csrf, account, incidents = signed_in(profiles)
    profiles.retained[(account, 7)] = 1
    profiles.results = [Tri.UNKNOWN, Tri.NO]
    withdraw(client, csrf)                                   # immediate attempt: UNKNOWN
    purge_obsolete_profiles(harness.app.state.services)      # sweep: NO
    obligation, = withdrawals(harness)
    assert end_of(harness, obligation) is None
    purge_obsolete_profiles(harness.app.state.services)      # sweep: YES

    assert [end_of(harness, a).data["outcome"] for a in attempts(harness)] == ["UNKNOWN", "FAILED", "SUCCESS"]
    assert [i.event_class for i in incidents].count(IncidentClass.PROFILE_PURGE_UNCONFIRMED) == 2
    assert end_of(harness, obligation).data["outcome"] == "SUCCESS"
    assert profiles.retained == {}


def test_profiles_without_a_purge_obligation_are_left_alone():
    profiles = Profiles()
    harness, client, csrf, account, _ = signed_in(profiles)
    profiles.retained[(account, 7)] = 1
    assert mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True}).status_code == 200
    purge_obsolete_profiles(harness.app.state.services)
    assert profiles.calls == [] and attempts(harness) == []


def test_profile_store_failure_never_breaks_the_withdrawal_response():
    class Down(Profiles):
        def list_retained(self, account_id=None):
            raise RuntimeError("store down")

    harness, client, csrf, account, incidents = signed_in(Down())
    withdraw(client, csrf)
    assert IncidentClass.PROFILE_PURGE_UNCONFIRMED in [i.event_class for i in incidents]


def test_recovery_sweeper_retries_pending_purges_at_startup():
    from fastapi.testclient import TestClient

    from app.config import load_settings
    from app.main import create_app
    from tests.r03.support import ENV

    profiles = Profiles()
    harness, client, csrf, account, _ = signed_in(profiles)
    profiles.retained[(account, 7)] = 1
    profiles.results = [Tri.UNKNOWN]
    withdraw(client, csrf)
    assert (account, 7) in profiles.retained

    with TestClient(create_app(load_settings(ENV), harness.app.state.services)):
        pass
    assert profiles.retained == {}


def test_repeated_sweeps_report_the_same_stuck_profile_only_once():
    profiles = Profiles()
    harness, client, csrf, account, incidents = signed_in(profiles)
    profiles.retained[(account, 7)] = 1
    profiles.results = [Tri.YES]
    withdraw(client, csrf)
    profiles.retained[(account, 9)] = 1
    profiles.results = [Tri.NO, Tri.NO, Tri.NO]
    reported = set()

    for _ in range(3):
        purge_obsolete_profiles(harness.app.state.services, reported=reported)
    assert [i.event_class for i in incidents].count(IncidentClass.PROFILE_PURGE_UNCONFIRMED) == 1
    assert len(attempts(harness)) == 4                     # every attempt is still recorded


def test_obligation_lookup_failure_does_not_block_other_accounts(monkeypatch):
    from app.services import profile_purge

    profiles = Profiles()
    h, c, csrf, first, incidents = signed_in(profiles)
    _, other, token, second, _ = signed_in(sub="second", harness=h)
    profiles.retained.update({(first, 7): 1, (second, 7): 1})
    profiles.results = [Tri.UNKNOWN, Tri.UNKNOWN]
    withdraw(c, csrf)
    withdraw(other, token)
    profiles.calls.clear()
    original = profile_purge._obligations

    def lookup(uow, account):
        if account == first:
            raise RuntimeError()
        return original(uow, account)

    monkeypatch.setattr(profile_purge, "_obligations", lookup)
    purge_obsolete_profiles(h.app.state.services)
    assert profiles.calls == [(second, 7, 1)]
    assert profiles.retained == {(first, 7): 1}
    monkeypatch.undo()
    purge_obsolete_profiles(h.app.state.services)
    assert not profiles.retained


def test_shared_profile_consent_withdrawal_and_reconsent_wait_for_purge():
    from app.services.profile_purge import retention_permitted
    from app.services.transaction import run_read
    profiles=Profiles()
    harness,client,csrf,account,_=signed_in(profiles)
    profiles.retained[(account,0)]=1
    profiles.results=[Tri.UNKNOWN]
    withdraw(client,csrf)
    assert (account,0) in profiles.retained
    assert mutate(client,"PATCH","/account/settings",csrf,json={"background_access":True}).status_code==200
    permitted=lambda:run_read(harness.app.state.services.uow_factory,lambda uow:retention_permitted(uow,account))
    assert not permitted()
    purge_obsolete_profiles(harness.app.state.services)
    assert (account,0) not in profiles.retained and permitted()
