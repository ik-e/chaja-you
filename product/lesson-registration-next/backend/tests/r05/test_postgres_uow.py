"""R05 PostgreSQL UnitOfWork: commit outcomes, rollback, advisory locks, failure mapping, R03 runner integration."""
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta

import psycopg
import pytest
from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.config import load_settings
from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryUnavailable
from app.ports.storage import ObjectFacts
from app.ports.types import OperationType
from app.services.container import Services
from app.services.errors import Conflict, ServiceUnavailable
from app.services.file_cleanup import sweep_file_objects
from app.services.lesson.files import FileService
from app.services.lesson.service import LessonService
from app.services.transaction import Lock, run_transaction
from tests.r03.fakes import FakeStorage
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


def test_postgres_application_cleanup_admission_blocks_concurrent_lesson_attachment(factory, account):
    """A committed S03 admission wins the owner/file gate; the later L01 attach cannot race deletion."""
    base = "https://materials.test"
    file_id = uuid.uuid4()
    old = datetime.now(UTC) - timedelta(hours=2)
    facts = ObjectFacts("final-v1", 7, "sha256-fixture", "image/png", old)
    delete_started = threading.Event()
    finish_delete = threading.Event()

    class PausedDeleteStorage(FakeStorage):
        def delete_final(self, owner, candidate):
            delete_started.set()
            assert finish_delete.wait(5), "test did not release cleanup delete"
            return super().delete_final(owner, candidate)

    storage = PausedDeleteStorage()
    storage.final[(account, file_id)] = (b"fixture", facts)
    services = Services(uow_factory=factory, google_verifier=None, storage=storage,
                        materials_base_url=base)
    settings = load_settings({"MATERIALS_BASE_URL": base})
    lessons = LessonService(services, FileService(services, settings))
    materials = [{"url": f"{base}/materials/{file_id}", "targets": ["/latest/lesson"]}]
    result = {}

    cleanup = threading.Thread(target=lambda: result.setdefault("sweep", sweep_file_objects(services, 3600)))
    cleanup.start()
    assert delete_started.wait(5), "cleanup did not reach the storage effect after admission"
    try:
        with pytest.raises(Conflict, match="정리 중인 파일"):
            lessons.create(account, "attach-race", "latest", {"lesson": {"title": "candidate"}}, materials)
    finally:
        finish_delete.set()
        cleanup.join(10)

    assert not cleanup.is_alive()
    assert result["sweep"] == (1, 0)
    assert (account, file_id) not in storage.final
    with factory() as uow:
        assert uow.lessons.list_active(account) == []
        requests = uow.operations.find_requests(account, "S03", {"resource_id": str(file_id)})
        assert len(requests) == 1
        task, = uow.operations.find_by_first_ref(requests[0].id, OperationType.TASK, "CLEANUP_RESOURCES")
        end, = uow.operations.find_by_first_ref(task.id, OperationType.END)
        assert end.data["outcome"] == "SUCCESS"


def test_postgres_application_attachment_commits_before_cleanup_and_preserves_object(factory, account):
    """If L01 wins first, S03's DB-side admission observes the attachment and does not delete it."""
    base = "https://materials.test"
    file_id = uuid.uuid4()
    old = datetime.now(UTC) - timedelta(hours=2)
    storage = FakeStorage()
    storage.final[(account, file_id)] = (b"fixture", ObjectFacts(
        "final-v1", 7, "sha256-fixture", "image/png", old))
    services = Services(uow_factory=factory, google_verifier=None, storage=storage,
                        materials_base_url=base)
    settings = load_settings({"MATERIALS_BASE_URL": base})
    lessons = LessonService(services, FileService(services, settings))

    lesson_id = lessons.create(account, "attach-before-cleanup", "latest",
                               {"lesson": {"title": "candidate"}},
                               [{"url": f"{base}/materials/{file_id}", "targets": ["/latest/lesson"]}])

    assert sweep_file_objects(services, 3600) == (0, 1)
    assert (account, file_id) in storage.final
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account)
        assert row is not None and row.materials[0]["url"].endswith(str(file_id))
        assert uow.operations.find_requests(account, "S03", {"resource_id": str(file_id)}) == []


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


def test_settings_support_verify_full_with_an_absolute_rds_ca_path(tmp_path):
    ca_path = str(tmp_path / "rds-ca.pem")
    secure = PostgresSettings.from_env({"DB_DSN": "host=db", "DB_SSLMODE": "verify-full",
                                        "DB_SSLROOTCERT": ca_path})
    assert secure.sslmode == "verify-full"
    assert secure.sslrootcert == ca_path
    for invalid in (
        {"DB_DSN": "host=db", "DB_SSLMODE": "require"},
        {"DB_DSN": "host=db", "DB_SSLMODE": "verify-full"},
        {"DB_DSN": "host=db", "DB_SSLROOTCERT": ca_path},
        {"DB_DSN": "host=db", "DB_SSLMODE": "verify-full", "DB_SSLROOTCERT": "relative.pem"},
    ):
        with pytest.raises(ValueError):
            PostgresSettings.from_env(invalid)
