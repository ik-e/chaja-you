"""Repository ports (R05 implements with psycopg against V12 schema; schema name from DB_SCHEMA).

All methods run inside the UnitOfWork transaction that produced the repository.
Mutations use optimistic `expected_version`; a version mismatch returns None/False, it does not raise.
Unique conflicts are returned as None/False (adapter uses INSERT ... ON CONFLICT DO NOTHING so the
transaction stays usable).

Failure semantics (v0.2, agreed with R05):
- A failure on any statement before commit rolls back the whole transaction, so it has *no effect*.
  `RepositoryRejected`: a CHECK/trigger/constraint rule refused the statement (data is invalid; do not retry as is).
  `RepositoryUnavailable`: connection/infrastructure failure (transaction rolled back; safe to retry the whole UoW).
- Only `UnitOfWork.commit()` can have an uncertain outcome (CommitOutcome.UNKNOWN).

Timestamps (v0.2.1, R05 PostgreSQL 17 evidence): created_at/updated_at/retired_at are assigned by the database
with clock_timestamp() (now() would precede rows created earlier in the same transaction and fail CHECKs).
Caller-supplied created_at/updated_at are ignored; a non-null retired_at in an update means "retire now".
"""

from collections.abc import Sequence
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.ports.types import (
    AccountRow,
    JsonObject,
    LessonRow,
    NewOperation,
    OperationRow,
    OperationType,
    PlatformRow,
)


class RepositoryUnavailable(Exception):
    """Connection/infrastructure failure before commit; the transaction is rolled back. No secret detail."""


class RepositoryRejected(Exception):
    """A database rule (CHECK, trigger, constraint other than handled unique conflicts) refused the statement.
    The transaction is rolled back; nothing was stored. No secret detail or row values in message."""


@runtime_checkable
class AccountRepository(Protocol):
    def get(self, account_id: int) -> AccountRow | None: ...
    def get_by_google_sub(self, google_sub: str) -> AccountRow | None: ...
    def create(self, google_sub: str) -> AccountRow | None:
        """None when google_sub already exists (concurrent creation); caller rereads."""

    def update_settings(
        self, account_id: int, settings: JsonObject, expected_version: int
    ) -> AccountRow | None: ...
    def retire(self, account_id: int, expected_version: int) -> AccountRow | None: ...


@runtime_checkable
class LessonRepository(Protocol):
    def get(self, lesson_id: UUID, account_id: int) -> LessonRow | None:
        """Owner-scoped; foreign or missing lesson both return None. Retired rows included (caller filters)."""

    def list_active(self, account_id: int) -> Sequence[LessonRow]: ...
    def insert(self, row: LessonRow) -> bool:
        """False on id collision."""

    def update(self, row: LessonRow, expected_version: int) -> LessonRow | None:
        """Writes draft/latest/applied/materials/retired_at; bumps version and updated_at."""

    def retire_all_for_account(self, account_id: int) -> int: ...
    def list_referencing_material(self, account_id: int, material_url: str) -> Sequence[LessonRow]:
        """Includes retired rows (FILE-01 cleanup must see retained snapshots)."""


@runtime_checkable
class PlatformRepository(Protocol):
    def list_all(self) -> Sequence[PlatformRow]:
        """All rows incl. null reference; R03 derives anchors (min id per homepage_url) and generations."""

    def list_group(self, homepage_url: str) -> Sequence[PlatformRow]: ...
    def insert_reference_version(
        self, anchor_id: int, homepage_url: str, name: str, reference: JsonObject
    ) -> PlatformRow | None:
        """Guarded insert of a new generation; None when (homepage_url, version) already exists."""


@runtime_checkable
class OperationRepository(Protocol):
    def append(self, op: NewOperation) -> int | None:
        """Append only. Returns id; None when a unique guard rejects it (END per TASK, RESPONSE per REQUEST, claim per goal)."""

    def get(self, operation_id: int) -> OperationRow | None: ...
    def find_by_first_ref(
        self, first_ref: int, type: OperationType, action: str | None = None
    ) -> Sequence[OperationRow]:
        """record_refs[1] = first_ref (and action when given). Rereads RESPONSE/END/TASK after an unknown commit."""

    def find_requests(
        self, account_id: int | None, action: str, match: JsonObject
    ) -> Sequence[OperationRow]:
        """REQUEST rows of owner+action whose data contains `match` (jsonb @>). Rereads a REQUEST after an
        unknown commit using existing fields only (request_id; S01 run_id; S06 local_date/platform) —
        Operations V03 forbids a new idempotency key."""

    def list_for_account(
        self,
        account_id: int,
        type: OperationType | None = None,
        action: str | None = None,
        after_id: int | None = None,
        limit: int = 100,
    ) -> Sequence[OperationRow]: ...
    def list_claims_by_scope(self, scope_key: str) -> Sequence[OperationRow]: ...
