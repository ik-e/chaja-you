"""R03 transaction policy over the UnitOfWork port (ports v0.2).

- Locks are taken first, in LOCK_ORDER (account -> file -> scope; files by ascending id), each once.
- `work(uow)` runs domain logic and writes; it must not perform external I/O (browser, S3, model, Google).
- COMMITTED -> value. NOT_COMMITTED -> ServiceUnavailable (nothing stored).
- UNKNOWN -> `reconcile(uow)` rereads under the *same locks* (waits for an in-flight lost COMMIT) without writing:
  found -> value; absent under locks -> ServiceUnavailable; absent without locks, reread failure, or no
  reconcile -> MutationUnknown. The work is never repeated.
- RepositoryUnavailable -> ServiceUnavailable; RepositoryRejected -> ServiceInternalError.
"""

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import TypeVar
from uuid import UUID

from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryRejected, RepositoryUnavailable
from app.ports.uow import LOCK_ORDER, UnitOfWork, UnitOfWorkFactory
from app.services.errors import MutationUnknown, ServiceInternalError, ServiceUnavailable

logger = logging.getLogger(__name__)
T = TypeVar("T")


@dataclass(frozen=True)
class Lock:
    kind: str
    key: tuple

    @classmethod
    def account(cls, account_id: int) -> "Lock":
        return cls("account", (account_id,))

    @classmethod
    def file(cls, account_id: int, file_id: UUID) -> "Lock":
        return cls("file", (account_id, file_id))

    @classmethod
    def scope(cls, scope_key: str) -> "Lock":
        return cls("scope", (scope_key,))

    def _sort_key(self) -> tuple:
        return (LOCK_ORDER.index(self.kind), tuple(str(k) for k in self.key))

    def apply(self, uow: UnitOfWork) -> None:
        if self.kind == "account":
            uow.lock_account(*self.key)
        elif self.kind == "file":
            uow.lock_owner_file(*self.key)
        else:
            uow.lock_scope(*self.key)


def _ordered(locks: Iterable[Lock]) -> list[Lock]:
    return sorted(set(locks), key=Lock._sort_key)


def _open(factory: UnitOfWorkFactory, locks: list[Lock]):
    uow = factory()
    entered = uow.__enter__()
    try:
        for lock in locks:
            lock.apply(entered)
    except BaseException:
        uow.__exit__(None, None, None)
        raise
    return uow, entered


def run_read(factory: UnitOfWorkFactory, read: Callable[[UnitOfWork], T]) -> T:
    """Read-only unit of work: never commits (exit rolls back). Same failure mapping as run_transaction."""
    try:
        ctx, uow = _open(factory, [])
        try:
            return read(uow)
        finally:
            ctx.__exit__(None, None, None)
    except RepositoryUnavailable:
        raise ServiceUnavailable() from None
    except RepositoryRejected as exc:
        logger.error("storage rule rejected R03 read: %s", type(exc).__name__)
        raise ServiceInternalError() from None


def run_transaction(
    factory: UnitOfWorkFactory,
    work: Callable[[UnitOfWork], T],
    *,
    locks: Iterable[Lock] = (),
    reconcile: Callable[[UnitOfWork], T | None] | None = None,
) -> T:
    ordered = _ordered(locks)
    try:
        ctx, uow = _open(factory, ordered)
        try:
            value = work(uow)
            outcome = uow.commit()
        finally:
            ctx.__exit__(None, None, None)
    except RepositoryUnavailable:
        raise ServiceUnavailable() from None
    except RepositoryRejected as exc:
        logger.error("storage rule rejected R03 write: %s", type(exc).__name__)
        raise ServiceInternalError() from None

    if outcome is CommitOutcome.COMMITTED:
        return value
    if outcome is CommitOutcome.NOT_COMMITTED:
        raise ServiceUnavailable()
    if reconcile is None:
        raise MutationUnknown()

    try:
        ctx, uow = _open(factory, ordered)
        try:
            found = reconcile(uow)
        finally:
            ctx.__exit__(None, None, None)
    except (RepositoryUnavailable, RepositoryRejected):
        raise MutationUnknown() from None
    if found is not None:
        return found
    if ordered:
        raise ServiceUnavailable()
    raise MutationUnknown()
