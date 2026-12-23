"""Unit of Work: transaction scope chosen by R03, atomic storage and locking implemented by R05.

Rules (EXTERNAL-WORK-COMMON §8, FILE-01):
- Never hold a UoW open across external I/O (browser, S3, model, Google).
- Locks are transaction-scoped and released at commit/rollback (adapter: pg_advisory_xact_lock on
  hashtextextended('chajayou:account:{id}' | 'chajayou:file:{account_id}:{file_id}' | 'chajayou:scope:{scope_key}')).
  A hash collision only causes extra waiting, never data corruption.
- When several locks are needed, the caller takes them in LOCK_ORDER (account -> file -> scope);
  multiple files are locked in ascending file_id order.

Reread after an UNKNOWN commit (v0.2.1, verified by R05 on PostgreSQL 17, 3 runs): a session taking the same
advisory lock waits until the lost COMMIT finishes, then sees the committed row; a client killed before COMMIT
rolls back. Hence "absent under the same lock = not committed", provided that:
- every write to the same record takes the same lock key;
- the transaction runs at READ COMMITTED (REPEATABLE READ snapshots before the lock wait and misreads);
- lock acquisition has a lock_timeout; a timeout raises RepositoryUnavailable (never reported as absent);
- writer sessions use idle_in_transaction_session_timeout so a hung client releases its locks (value: R01 infra).
"""

from types import TracebackType
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.ports.outcome import CommitOutcome
from app.ports.repositories import (
    AccountRepository,
    LessonRepository,
    OperationRepository,
    PlatformRepository,
)

LOCK_ORDER = ("account", "file", "scope")


@runtime_checkable
class UnitOfWork(Protocol):
    accounts: AccountRepository
    lessons: LessonRepository
    platforms: PlatformRepository
    operations: OperationRepository

    def __enter__(self) -> "UnitOfWork": ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Rolls back if commit() was not called successfully."""

    def commit(self) -> CommitOutcome:
        """COMMITTED / NOT_COMMITTED (rollback proven) / UNKNOWN (e.g. connection lost during COMMIT)."""

    # transaction-scoped gates (e.g. pg_advisory_xact_lock)
    def lock_account(self, account_id: int) -> None: ...
    def lock_owner_file(self, account_id: int, file_id: UUID) -> None: ...
    def lock_scope(self, scope_key: str) -> None:
        """Serialises effect work per external account/platform/exact target."""


@runtime_checkable
class UnitOfWorkFactory(Protocol):
    def __call__(self) -> UnitOfWork: ...
