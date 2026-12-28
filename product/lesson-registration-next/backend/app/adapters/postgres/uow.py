"""PostgreSQL UnitOfWork (ports v0.2, transaction policy v0.2).

One UnitOfWork = one connection = one READ COMMITTED transaction.
- Session guards come from PostgresSettings: search_path, lock_timeout, idle_in_transaction_session_timeout,
  statement_timeout. READ COMMITTED is required so a reread taken after a lock wait sees the lost COMMIT
  (R05 PostgreSQL 17 evidence 2026-12-21: REPEATABLE READ misread it).
- Locks: pg_advisory_xact_lock(hashtextextended('chajayou:<kind>:<key>', 0)), released at commit/rollback.
- commit():
    COMMITTED      the server acknowledged COMMIT
    NOT_COMMITTED  the server answered COMMIT with an error and the session is still alive -> it rolled back
    UNKNOWN        the connection broke (or anything else) during COMMIT -> the effect may or may not exist
"""
from types import TracebackType
from uuid import UUID

import psycopg

from app.adapters.postgres.errors import mapped_errors
from app.observability.service_metrics import METRICS, db_query
from app.adapters.postgres.repositories import (PostgresAccounts, PostgresLessons, PostgresOperations, PostgresPlatforms,
                                                list_unresolved_work)
from app.adapters.postgres.settings import PostgresSettings
from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryUnavailable

LOCK_PREFIX = "chajayou"


class PostgresUnitOfWork:
    def __init__(self, settings: PostgresSettings) -> None:
        self._settings = settings
        self._conn: psycopg.Connection | None = None
        self._finished = False

    def __enter__(self) -> "PostgresUnitOfWork":
        try:
            tls = ({"sslmode": self._settings.sslmode, "sslrootcert": self._settings.sslrootcert}
                   if self._settings.sslmode else {})
            with db_query("connect"):
                self._conn = psycopg.connect(self._settings.conninfo, options=self._settings.session_options(),
                                             connect_timeout=self._settings.connect_timeout_s, autocommit=False, **tls)
        except psycopg.Error:
            raise RepositoryUnavailable("cannot connect to database") from None
        METRICS.gauge_delta("db_pool_active", (("pool", "direct"),), 1)
        self._conn.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
        self.accounts = PostgresAccounts(self._conn)
        self.lessons = PostgresLessons(self._conn)
        self.platforms = PostgresPlatforms(self._conn)
        self.operations = PostgresOperations(self._conn)
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 tb: TracebackType | None) -> None:
        conn, self._conn = self._conn, None
        if conn is None:
            return
        try:
            if not self._finished and not conn.closed and not conn.broken:
                conn.rollback()
        except psycopg.Error:
            pass  # closing the connection discards the transaction anyway
        finally:
            try:
                conn.close()
            finally:
                METRICS.gauge_delta("db_pool_active", (("pool", "direct"),), -1)

    def commit(self) -> CommitOutcome:
        conn = self._conn
        if conn is None or self._finished:
            raise RuntimeError("commit outside an open unit of work")
        self._finished = True
        try:
            with db_query("commit"):
                conn.commit()
            return CommitOutcome.COMMITTED
        except psycopg.Error:
            if conn.closed or conn.broken:
                return CommitOutcome.UNKNOWN
            try:
                conn.rollback()  # session alive: the server refused COMMIT and rolled the transaction back
            except psycopg.Error:
                return CommitOutcome.UNKNOWN
            return CommitOutcome.NOT_COMMITTED
        except BaseException:
            return CommitOutcome.UNKNOWN

    # ------------------------------------------------------------ transaction-scoped gates
    def _lock(self, key: str) -> None:
        if self._conn is None or self._finished:
            raise RuntimeError("lock outside an open unit of work")
        with db_query("advisory_lock"), mapped_errors(), self._conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (key,))

    def lock_account(self, account_id: int) -> None:
        self._lock(f"{LOCK_PREFIX}:account:{account_id}")

    def lock_owner_file(self, account_id: int, file_id: UUID) -> None:
        self._lock(f"{LOCK_PREFIX}:file:{account_id}:{file_id}")

    def lock_scope(self, scope_key: str) -> None:
        self._lock(f"{LOCK_PREFIX}:scope:{scope_key}")


class PostgresUnitOfWorkFactory:
    """UnitOfWorkFactory: one fresh connection per unit of work (pooling is a later R01/R05 decision)."""

    def __init__(self, settings: PostgresSettings) -> None:
        self.settings = settings
        METRICS.gauge_delta("db_pool_active", (("pool", "direct"),), 0)
        METRICS.gauge_delta("db_pool_capacity_configured", (("pool", "direct"),), 0)

    def __call__(self) -> PostgresUnitOfWork:
        return PostgresUnitOfWork(self.settings)


def unresolved_work_inventory(factory: PostgresUnitOfWorkFactory):
    """R03 Services.unresolved_work: () -> Iterable[(account_id, work_id)], read-only, one short transaction."""
    def inventory() -> list[tuple[int, int]]:
        with factory() as uow:
            return list_unresolved_work(uow._conn)
    return inventory
