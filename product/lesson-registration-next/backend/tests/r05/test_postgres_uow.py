"""R05 PostgreSQL UnitOfWork: commit outcomes, rollback, advisory locks, failure mapping, R03 runner integration."""
import threading
import time
import uuid

import psycopg
import pytest

from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryUnavailable
from app.services.errors import ServiceUnavailable
from app.services.transaction import Lock, run_transaction
from tests.r05.test_postgres_repositories import lesson


def _exists(raw, lesson_id) -> bool:
    return raw.execute("SELECT count(*) FROM lessons WHERE id = %s", (lesson_id,)).fetchone()[0] == 1


def test_session_guards_applied(factory):
    with factory() as uow:
        cur = uow._conn.execute("SELECT current_setting('transaction_isolation'), current_setting('lock_timeout'), "
                                "current_setting('search_path'), current_setting('idle_in_transaction_session_timeout')")
        iso, lock_timeout, path, idle = cur.fetchone()
    assert iso == "read committed" and lock_timeout == "1s" and path.startswith("chajayou") and idle == "30s"


def test_exit_without_commit_rolls_back(factory, account, raw):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
    assert not _exists(raw, row.id)


def test_commit_committed(factory, account, raw):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
        assert uow.commit() is CommitOutcome.COMMITTED
    assert _exists(raw, row.id)


def test_commit_refused_by_server_is_not_committed(factory, account, raw):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
        uow._conn.execute("INSERT INTO lab.fail_on_commit VALUES (1)")  # deferred trigger raises at COMMIT
        assert uow.commit() is CommitOutcome.NOT_COMMITTED
    assert not _exists(raw, row.id)


def _terminate_during_commit(pg_conninfo, uow, delay=0.7):
    pid = uow._conn.info.backend_pid

    def kill():
        time.sleep(delay)
        with psycopg.connect(pg_conninfo, autocommit=True) as admin:
            admin.execute("SELECT pg_terminate_backend(%s)", (pid,))
    t = threading.Thread(target=kill)
    t.start()
    return t


def test_connection_lost_during_commit_is_unknown(factory, account, pg_conninfo):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
        uow._conn.execute("INSERT INTO lab.slow_on_commit VALUES (1)")  # COMMIT takes ~3s on the server
        killer = _terminate_during_commit(pg_conninfo, uow)
        assert uow.commit() is CommitOutcome.UNKNOWN
        killer.join()


def test_r03_runner_reconciles_unknown_under_same_lock(factory, account, pg_conninfo):
    """UNKNOWN commit -> R03 rereads under the same account lock -> absent -> ServiceUnavailable (not MutationUnknown)."""
    row = lesson(account)
    killers = []

    def work(uow):
        uow.lessons.insert(row)
        uow._conn.execute("INSERT INTO lab.slow_on_commit VALUES (1)")
        killers.append(_terminate_during_commit(pg_conninfo, uow))
        return row.id

    rereads = []

    def reconcile(uow):
        rereads.append(1)
        return row.id if uow.lessons.get(row.id, account) else None

    with pytest.raises(ServiceUnavailable):
        run_transaction(factory, work, locks=[Lock.account(account)], reconcile=reconcile)
    killers[0].join()
    assert rereads == [1]  # the UNKNOWN path ran the read-only reconcile exactly once


def test_reread_waits_for_in_flight_commit_then_sees_it(factory, account, raw):
    """A second unit of work taking the same lock waits for the first COMMIT and then sees its row."""
    row = lesson(account)
    seen = {}

    def writer():
        with factory() as uow:
            uow.lock_account(account)
            uow.lessons.insert(row)
            uow._conn.execute("INSERT INTO lab.slow_on_commit VALUES (1)")
            seen["writer"] = uow.commit()

    t = threading.Thread(target=writer)
    t.start()
    time.sleep(0.5)
    slow = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=factory.settings.conninfo, lock_timeout_ms=10_000))
    started = time.monotonic()
    with slow() as uow:
        uow.lock_account(account)
        seen["waited"] = time.monotonic() - started
        seen["found"] = uow.lessons.get(row.id, account) is not None
    t.join()
    assert seen["writer"] is CommitOutcome.COMMITTED
    assert seen["waited"] > 1.5 and seen["found"] is True


def test_file_gate_waits_across_postgres_connections_until_cleanup_commit(factory, account):
    """The S03 owner/file gate serializes independent workers through the durable cleanup commit."""
    file_id = uuid.uuid4()
    seen = {}

    def cleanup_worker():
        with factory() as uow:
            uow.lock_account(account)
            uow.lock_owner_file(account, file_id)
            uow._conn.execute("INSERT INTO lab.slow_on_commit VALUES (1)")
            seen["writer"] = uow.commit()

    worker = threading.Thread(target=cleanup_worker)
    worker.start()
    time.sleep(0.5)
    slow = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=factory.settings.conninfo, lock_timeout_ms=10_000))
    started = time.monotonic()
    with slow() as uow:
        uow.lock_account(account)
        uow.lock_owner_file(account, file_id)
        seen["waited"] = time.monotonic() - started
    worker.join()
    assert seen["writer"] is CommitOutcome.COMMITTED
    assert seen["waited"] > 1.5


def test_lock_timeout_raises_unavailable_not_absent(factory, account):
    holder = factory().__enter__()
    try:
        holder.lock_account(account)
        with factory() as uow:
            with pytest.raises(RepositoryUnavailable):
                uow.lock_account(account)          # lock_timeout 1s in the test settings
    finally:
        holder.__exit__(None, None, None)


def test_locks_are_released_at_commit(factory, account):
    with factory() as uow:
        uow.lock_account(account)
        uow.lock_owner_file(account, uuid.uuid4())
        uow.lock_scope("kmong:acct:1")
        assert uow.commit() is CommitOutcome.COMMITTED
    with factory() as uow:
        uow.lock_account(account)                   # would time out if still held


def test_unreachable_database_is_unavailable():
    bad = PostgresUnitOfWorkFactory(PostgresSettings(conninfo="host=127.0.0.1 port=1 dbname=x user=x", connect_timeout_s=2))
    with pytest.raises(RepositoryUnavailable):
        with bad():
            pass


def test_settings_reject_unsafe_schema_name():
    with pytest.raises(ValueError):
        PostgresSettings(conninfo="", schema="chajayou; DROP")


def test_settings_from_env_defaults_and_overrides():
    base = PostgresSettings.from_env({"DB_DSN": "host=db dbname=x"})
    assert (base.schema, base.idle_in_transaction_ms, base.statement_timeout_ms) == ("chajayou", 30_000, 30_000)
    custom = PostgresSettings.from_env({"DB_DSN": "host=db", "DB_SCHEMA": "chajayou_stage",
                                        "DB_IDLE_IN_TRANSACTION_TIMEOUT_MS": "10000", "DB_LOCK_TIMEOUT_MS": "2000"})
    assert (custom.schema, custom.idle_in_transaction_ms, custom.lock_timeout_ms) == ("chajayou_stage", 10_000, 2_000)
    assert "idle_in_transaction_session_timeout=10000" in custom.session_options()
    for bad in ({}, {"DB_DSN": "x", "DB_LOCK_TIMEOUT_MS": "-1"}, {"DB_DSN": "x", "DB_SCHEMA": "Bad-Name"}):
        with pytest.raises(ValueError):
            PostgresSettings.from_env(bad)
