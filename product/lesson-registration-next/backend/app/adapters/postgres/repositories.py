"""PostgreSQL repositories for the V12 schema (ports v0.2).

Every method runs on the connection of the UnitOfWork that created it, inside its open transaction.
- Unique conflicts use INSERT ... ON CONFLICT DO NOTHING so the transaction stays usable (None/False).
- Version mismatches are filtered in the WHERE clause (None).
- Timestamps come from the database: one clock_timestamp() per row write. Caller-supplied
  created_at/updated_at are ignored; a non-null retired_at means "retire now" (an existing value is kept).
"""

from collections.abc import Sequence
from uuid import UUID

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.adapters.postgres.errors import mapped_errors
from app.ports.types import (
    AccountRow,
    JsonObject,
    LessonRow,
    NewOperation,
    OperationRow,
    OperationType,
    PlatformRow,
)


class _Base:
    def __init__(self, conn: psycopg.Connection) -> None:
        self._conn = conn

    def _all(self, query: str, params: tuple = ()) -> list[dict]:
        with mapped_errors(), self._conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            return cur.fetchall()

    def _one(self, query: str, params: tuple = ()) -> dict | None:
        rows = self._all(query, params)
        return rows[0] if rows else None

    def _count(self, query: str, params: tuple = ()) -> int:
        with mapped_errors(), self._conn.cursor() as cur:
            cur.execute(query, params)
            return cur.rowcount


# ---------------------------------------------------------------- accounts
def _account(r: dict | None) -> AccountRow | None:
    return (
        None
        if r is None
        else AccountRow(
            id=r["id"],
            version=r["version"],
            settings=r["settings"],
            google_sub=r["google_sub"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            retired_at=r["retired_at"],
        )
    )


class PostgresAccounts(_Base):
    def get(self, account_id: int) -> AccountRow | None:
        return _account(self._one("SELECT * FROM accounts WHERE id = %s", (account_id,)))

    def get_by_google_sub(self, google_sub: str) -> AccountRow | None:
        return _account(self._one("SELECT * FROM accounts WHERE google_sub = %s", (google_sub,)))

    def create(self, google_sub: str) -> AccountRow | None:
        return _account(
            self._one(
                "INSERT INTO accounts (version, google_sub, created_at, updated_at) "
                "SELECT 1, %s, t, t FROM (SELECT clock_timestamp() AS t) AS now "
                "ON CONFLICT DO NOTHING RETURNING *",
                (google_sub,),
            )
        )

    def update_settings(
        self, account_id: int, settings: JsonObject, expected_version: int
    ) -> AccountRow | None:
        return _account(
            self._one(
                "UPDATE accounts SET settings = %s, version = version + 1, updated_at = clock_timestamp() "
                "WHERE id = %s AND version = %s RETURNING *",
                (Jsonb(settings), account_id, expected_version),
            )
        )

    def retire(self, account_id: int, expected_version: int) -> AccountRow | None:
        return _account(
            self._one(
                "UPDATE accounts SET retired_at = clock_timestamp(), updated_at = clock_timestamp(), version = version + 1 "
                "WHERE id = %s AND version = %s AND retired_at IS NULL RETURNING *",
                (account_id, expected_version),
            )
        )


# ---------------------------------------------------------------- lessons
def _lesson(r: dict | None) -> LessonRow | None:
    return (
        None
        if r is None
        else LessonRow(
            id=r["id"],
            version=r["version"],
            account_id=r["account_id"],
            draft=r["draft"],
            latest=r["latest"],
            applied=r["applied"],
            materials=r["materials"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            retired_at=r["retired_at"],
        )
    )


def _json_or_null(value):
    return None if value is None else Jsonb(value)


class PostgresLessons(_Base):
    def get(self, lesson_id: UUID, account_id: int) -> LessonRow | None:
        return _lesson(
            self._one(
                "SELECT * FROM lessons WHERE id = %s AND account_id = %s", (lesson_id, account_id)
            )
        )

    def list_active(self, account_id: int) -> Sequence[LessonRow]:
        return [
            _lesson(r)
            for r in self._all(
                "SELECT * FROM lessons WHERE account_id = %s AND retired_at IS NULL ORDER BY created_at, id",
                (account_id,),
            )
        ]

    def insert(self, row: LessonRow) -> bool:
        inserted = self._one(
            "INSERT INTO lessons (id, version, account_id, draft, latest, applied, materials, created_at, updated_at, retired_at) "
            "SELECT %s, %s, %s, %s, %s, %s, %s, t, t, CASE WHEN %s THEN t END FROM (SELECT clock_timestamp() AS t) AS now "
            "ON CONFLICT DO NOTHING RETURNING id",
            (
                row.id,
                row.version,
                row.account_id,
                _json_or_null(row.draft),
                _json_or_null(row.latest),
                _json_or_null(row.applied),
                Jsonb(list(row.materials)),
                row.retired_at is not None,
            ),
        )
        return inserted is not None

    def update(self, row: LessonRow, expected_version: int) -> LessonRow | None:
        return _lesson(
            self._one(
                "UPDATE lessons SET draft = %s, latest = %s, applied = %s, materials = %s, "
                "retired_at = CASE WHEN %s THEN COALESCE(retired_at, clock_timestamp()) END, "
                "version = version + 1, updated_at = clock_timestamp() "
                "WHERE id = %s AND account_id = %s AND version = %s RETURNING *",
                (
                    _json_or_null(row.draft),
                    _json_or_null(row.latest),
                    _json_or_null(row.applied),
                    Jsonb(list(row.materials)),
                    row.retired_at is not None,
                    row.id,
                    row.account_id,
                    expected_version,
                ),
            )
        )

    def retire_all_for_account(self, account_id: int) -> int:
        return self._count(
            "UPDATE lessons SET retired_at = clock_timestamp(), updated_at = clock_timestamp(), version = version + 1 "
            "WHERE account_id = %s AND retired_at IS NULL",
            (account_id,),
        )

    def list_referencing_material(self, account_id: int, material_url: str) -> Sequence[LessonRow]:
        return [
            _lesson(r)
            for r in self._all(
                "SELECT * FROM lessons WHERE account_id = %s AND materials @> %s ORDER BY created_at, id",
                (account_id, Jsonb([{"url": material_url}])),
            )
        ]


# ---------------------------------------------------------------- platforms
def _platform(r: dict | None) -> PlatformRow | None:
    return (
        None
        if r is None
        else PlatformRow(
            id=r["id"],
            version=r["version"],
            name=r["name"],
            is_supported=r["is_supported"],
            homepage_url=r["homepage_url"],
            reference=r["reference"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
    )


class PostgresPlatforms(_Base):
    def list_all(self) -> Sequence[PlatformRow]:
        return [_platform(r) for r in self._all("SELECT * FROM platforms ORDER BY id")]

    def list_group(self, homepage_url: str) -> Sequence[PlatformRow]:
        return [
            _platform(r)
            for r in self._all(
                "SELECT * FROM platforms WHERE homepage_url = %s ORDER BY id", (homepage_url,)
            )
        ]

    def insert_reference_version(
        self, anchor_id: int, homepage_url: str, name: str, reference: JsonObject
    ) -> PlatformRow | None:
        # anchor_id is accepted per the port; grouping is by exact homepage_url (V12 unique index).
        # is_supported is copied from the highest version row (R03 decision 2026-12-18): saving a new Reference
        # must not change whether the platform is supported. A platform without earlier rows starts unsupported.
        return _platform(
            self._one(
                "INSERT INTO platforms (version, name, is_supported, homepage_url, reference, created_at, updated_at) "
                "SELECT 1, %s, COALESCE((SELECT p.is_supported FROM platforms p WHERE p.homepage_url = %s "
                "ORDER BY (p.reference->>'version')::numeric DESC NULLS LAST, p.id DESC LIMIT 1), false), %s, %s, t, t "
                "FROM (SELECT clock_timestamp() AS t) AS now "
                "ON CONFLICT DO NOTHING RETURNING *",
                (name, homepage_url, homepage_url, Jsonb(reference)),
            )
        )


# ---------------------------------------------------------------- operations
def _operation(r: dict | None) -> OperationRow | None:
    return (
        None
        if r is None
        else OperationRow(
            id=r["id"],
            account_id=r["account_id"],
            version=r["version"],
            type=OperationType(r["type"]),
            action=r["action"],
            record_refs=tuple(r["record_refs"]),
            data=r["data"],
            created_at=r["created_at"],
        )
    )


class PostgresOperations(_Base):
    def append(self, op: NewOperation) -> int | None:
        row = self._one(
            "INSERT INTO operations (account_id, version, type, action, record_refs, data) "
            "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING RETURNING id",
            (
                op.account_id,
                op.version,
                op.type.value,
                op.action,
                list(op.record_refs),
                Jsonb(op.data),
            ),
        )
        return None if row is None else row["id"]

    def get(self, operation_id: int) -> OperationRow | None:
        return _operation(self._one("SELECT * FROM operations WHERE id = %s", (operation_id,)))

    def find_by_first_ref(
        self, first_ref: int, type: OperationType, action: str | None = None
    ) -> Sequence[OperationRow]:
        return [
            _operation(r)
            for r in self._all(
                "SELECT * FROM operations WHERE record_refs[1] = %s AND type = %s AND (%s::text IS NULL OR action = %s) ORDER BY id",
                (first_ref, type.value, action, action),
            )
        ]

    def find_requests(
        self, account_id: int | None, action: str, match: JsonObject
    ) -> Sequence[OperationRow]:
        return [
            _operation(r)
            for r in self._all(
                "SELECT * FROM operations WHERE type = 'REQUEST' AND account_id IS NOT DISTINCT FROM %s "
                "AND action = %s AND data @> %s ORDER BY id",
                (account_id, action, Jsonb(match)),
            )
        ]

    def list_for_account(
        self,
        account_id: int,
        type: OperationType | None = None,
        action: str | None = None,
        after_id: int | None = None,
        limit: int = 100,
    ) -> Sequence[OperationRow]:
        return [
            _operation(r)
            for r in self._all(
                "SELECT * FROM operations WHERE account_id = %s AND (%s::text IS NULL OR type = %s) "
                "AND (%s::text IS NULL OR action = %s) AND (%s::bigint IS NULL OR id > %s) ORDER BY id LIMIT %s",
                (
                    account_id,
                    None if type is None else type.value,
                    None if type is None else type.value,
                    action,
                    action,
                    after_id,
                    after_id,
                    limit,
                ),
            )
        ]

    def list_claims_by_scope(self, scope_key: str) -> Sequence[OperationRow]:
        # Same predicate as ix_external_claim_scope so the partial index is usable.
        return [
            _operation(r)
            for r in self._all(
                "SELECT * FROM operations WHERE type = 'TASK' "
                "AND action IN ('CREATE_EXTERNAL', 'UPDATE_EXTERNAL', 'DELETE_EXTERNAL') "
                "AND data->'execution_claim' = 'true'::jsonb AND data->>'scope_key' = %s ORDER BY id",
                (scope_key,),
            )
        ]


# ---------------------------------------------------------------- S04 inventory (R03 Services.unresolved_work)
_WORK_ACTIONS = ("W02", "W03", "I01")


def list_unresolved_work(conn: psycopg.Connection) -> list[tuple[int, int]]:
    """(account_id, work_id) for every W02/W03/I01 REQUEST whose representative TASK (EXTERNAL_WORK) has no END.

    Mirrors R03 work_status.accepted/terminal. Deliberately broad: R03 validates each candidate (accepted
    RESPONSE, task shape) and reports anomalies, so a malformed history is surfaced rather than hidden here.
    The END lookup uses uq_operations_end_task.
    """
    with mapped_errors(), conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT r.account_id, r.id FROM operations r "
            "JOIN operations t ON t.type = 'TASK' AND t.action = 'EXTERNAL_WORK' AND t.record_refs[1] = r.id "
            "WHERE r.type = 'REQUEST' AND r.action = ANY(%s) AND r.account_id IS NOT NULL "
            "AND NOT EXISTS (SELECT 1 FROM operations e WHERE e.type = 'END' AND e.record_refs[1] = t.id) "
            "ORDER BY r.id",
            (list(_WORK_ACTIONS),),
        )
        return [(int(a), int(w)) for a, w in cur.fetchall()]
