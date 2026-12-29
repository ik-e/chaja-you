"""Transaction runner: R03 transaction policy over the UnitOfWork port (ports v0.2)."""

from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.ports.repositories import (
    AccountRepository,
    LessonRepository,
    OperationRepository,
    PlatformRepository,
)
from app.ports.uow import UnitOfWork
from app.services.errors import MutationUnknown, ServiceInternalError, ServiceUnavailable
from app.services.transaction import Lock, run_read, run_transaction
from tests.r03.fakes import InMemoryDatabase, RepositoryRejected, RepositoryUnavailable

F1 = UUID("00000000-0000-0000-0000-000000000001")
F2 = UUID("00000000-0000-0000-0000-000000000002")


@pytest.fixture
def db():
    return InMemoryDatabase()


def _create(uow):
    return uow.accounts.create("sub-1").id


def _reread(uow):
    row = uow.accounts.get_by_google_sub("sub-1")
    return None if row is None else row.id


# --- fake satisfies the ports (so R03 tests exercise the real contract surface) ---


def test_fake_uow_satisfies_ports(db):
    with db.uow() as uow:
        assert isinstance(uow, UnitOfWork)
        assert isinstance(uow.accounts, AccountRepository) and isinstance(
            uow.lessons, LessonRepository
        )
        assert isinstance(uow.platforms, PlatformRepository) and isinstance(
            uow.operations, OperationRepository
        )


# --- commit outcomes ---


def test_committed_returns_value_and_persists(db):
    assert run_transaction(db, _create) == 1
    assert db.accounts.get(1) is not None


def test_exception_in_work_rolls_back(db):
    def work(uow):
        uow.accounts.create("sub-1")
        raise LookupError("domain decision")

    with pytest.raises(LookupError):
        run_transaction(db, work)
    assert db.accounts.get(1) is None and db.commits == 0


def test_not_committed_is_unavailable_and_nothing_persists(db):
    db.commit_script = ["not_committed"]
    with pytest.raises(ServiceUnavailable):
        run_transaction(db, _create)
    assert db.accounts.get(1) is None


def test_unknown_commit_resolved_by_reread_when_applied(db):
    db.commit_script = ["unknown_applied"]
    assert run_transaction(db, _create, reconcile=_reread) == 1


def test_unknown_commit_proven_absent_by_locked_reread_is_unavailable(db):
    db.commit_script = ["unknown_lost"]
    with pytest.raises(ServiceUnavailable):
        run_transaction(db, _create, locks=[Lock.account(1)], reconcile=_reread)
    assert db.accounts.get(1) is None


def test_reread_takes_the_same_locks_as_the_work(db):
    db.commit_script = ["unknown_applied"]
    run_transaction(db, _create, locks=[Lock.scope("s"), Lock.account(1)], reconcile=_reread)
    assert db.lock_log[0] == db.lock_log[1] == [("account", 1), ("scope", "s")]


def test_absent_on_unlocked_reread_is_not_proof(db):
    """Without a lock the lost COMMIT may still be in flight; absence proves nothing."""
    db.commit_script = ["unknown_lost"]
    with pytest.raises(MutationUnknown):
        run_transaction(db, _create, reconcile=_reread)


def test_unknown_commit_without_reconcile_is_mutation_unknown(db):
    db.commit_script = ["unknown_applied"]
    with pytest.raises(MutationUnknown):
        run_transaction(db, _create)


def test_unknown_commit_with_failing_reread_is_mutation_unknown(db):
    db.commit_script = ["unknown_applied"]

    def reread(uow):
        raise RepositoryUnavailable()

    with pytest.raises(MutationUnknown):
        run_transaction(db, _create, reconcile=reread)


def test_reread_is_read_only(db):
    db.commit_script = ["unknown_applied"]
    run_transaction(db, _create, reconcile=_reread)
    assert db.commits == 1


def test_reconcile_never_repeats_the_work(db):
    calls = []

    def work(uow):
        calls.append(1)
        return _create(uow)

    db.commit_script = ["unknown_lost"]
    with pytest.raises(ServiceUnavailable):
        run_transaction(db, work, locks=[Lock.account(1)], reconcile=_reread)
    assert calls == [1]


# --- repository failures ---


def test_repository_unavailable_maps_to_service_unavailable(db):
    def work(uow):
        raise RepositoryUnavailable()

    with pytest.raises(ServiceUnavailable):
        run_transaction(db, work)


def test_unavailable_on_open_maps_to_service_unavailable(db):
    db.fail_on_enter = RepositoryUnavailable()
    with pytest.raises(ServiceUnavailable):
        run_transaction(db, _create)


def test_repository_rejected_is_internal_error(db):
    def work(uow):
        raise RepositoryRejected("check")

    with pytest.raises(ServiceInternalError):
        run_transaction(db, work)


def test_none_value_is_allowed_for_commands(db):
    assert run_transaction(db, lambda uow: None) is None


# --- locks ---


def test_locks_taken_in_fixed_order_regardless_of_request_order(db):
    locks = [Lock.scope("acc1/p1/x"), Lock.file(1, F2), Lock.account(1), Lock.file(1, F1)]
    run_transaction(db, lambda uow: None, locks=locks)
    assert db.lock_log[-1] == [
        ("account", 1),
        ("file", 1, F1),
        ("file", 1, F2),
        ("scope", "acc1/p1/x"),
    ]


def test_duplicate_locks_are_taken_once(db):
    run_transaction(db, lambda uow: None, locks=[Lock.account(1), Lock.account(1)])
    assert db.lock_log[-1] == [("account", 1)]


def test_locks_are_taken_before_work(db):
    seen = []

    def work(uow):
        seen.append(list(db.lock_log[-1]))

    run_transaction(db, work, locks=[Lock.account(3)])
    assert seen == [[("account", 3)]]


# --- read-only ---


def test_run_read_returns_value_without_commit(db):
    run_transaction(db, _create)
    assert run_read(db, _reread) == 1 and db.commits == 1


def test_run_read_discards_accidental_writes(db):
    run_read(db, _create)
    assert db.accounts.get(1) is None


def test_run_read_maps_repository_failures(db):
    db.fail_on_enter = RepositoryUnavailable()
    with pytest.raises(ServiceUnavailable):
        run_read(db, _reread)


# --- HTTP mapping of service errors ---


def test_service_errors_map_to_contract_codes():
    from app.config import load_settings
    from app.main import create_app

    app = create_app(load_settings({}))

    @app.get("/_probe/{kind}")
    def probe(kind: str):
        raise {
            "unknown": MutationUnknown(),
            "unavailable": ServiceUnavailable(),
            "internal": ServiceInternalError(),
        }[kind]

    client = TestClient(app, raise_server_exceptions=False)
    assert (
        client.get("/_probe/unknown").status_code,
        client.get("/_probe/unknown").json()["code"],
    ) == (503, "MUTATION_UNKNOWN")
    assert (
        client.get("/_probe/unavailable").status_code,
        client.get("/_probe/unavailable").json()["code"],
    ) == (503, "UNAVAILABLE")
    assert (
        client.get("/_probe/internal").status_code,
        client.get("/_probe/internal").json()["code"],
    ) == (500, "INTERNAL_ERROR")
    assert client.get("/_probe/unknown").json()["data"] is None
