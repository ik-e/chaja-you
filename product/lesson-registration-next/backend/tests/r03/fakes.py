"""R03 test doubles for ports (not the R05 adapters).

InMemoryDatabase + InMemoryUnitOfWork reproduce what R03 logic depends on:
- transaction isolation: work happens on a copy, applied only on commit; exceptions roll back
- scripted commit outcomes for fault injection: committed | not_committed | unknown_applied | unknown_lost
- V12 unique guards (google_sub, lesson id, END per TASK, RESPONSE per REQUEST, claim per goal,
  platform (homepage_url, reference.version))
- an ordered lock log
"""

import copy
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID

from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryRejected, RepositoryUnavailable
from app.ports.types import (
    AccountRow,
    LessonRow,
    NewOperation,
    OperationRow,
    OperationType,
    PlatformRow,
)

EFFECT_ACTIONS = {"CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL"}


def _now() -> datetime:
    return datetime.now(UTC)


class InMemoryOperations:
    def __init__(
        self, rows: list[OperationRow] | None = None, clock: Callable[[], datetime] | None = None
    ) -> None:
        self._clock = clock or _now
        self.rows: list[OperationRow] = [] if rows is None else rows

    def append(self, op: NewOperation) -> int | None:
        first = op.record_refs[0] if op.record_refs else None
        for row in self.rows:
            same_first = row.record_refs[:1] == (first,) and first is not None
            if (
                same_first
                and row.type == op.type
                and op.type in (OperationType.END, OperationType.RESPONSE)
            ):
                return None
            if (
                same_first
                and op.type == row.type == OperationType.TASK
                and op.data.get("execution_claim") is True
                and row.data.get("execution_claim") is True
                and row.action in EFFECT_ACTIONS
                and row.data.get("goal_index") == op.data.get("goal_index")
            ):
                return None
        new_id = (max((r.id for r in self.rows), default=0)) + 1
        self.rows.append(
            OperationRow(
                id=new_id,
                account_id=op.account_id,
                version=op.version,
                type=op.type,
                action=op.action,
                record_refs=tuple(op.record_refs),
                data=copy.deepcopy(op.data),
                created_at=self._clock(),
            )
        )
        return new_id

    def get(self, operation_id: int) -> OperationRow | None:
        return next((r for r in self.rows if r.id == operation_id), None)

    def find_by_first_ref(self, first_ref: int, type: OperationType, action: str | None = None):
        return [
            r
            for r in self.rows
            if r.record_refs[:1] == (first_ref,)
            and r.type == type
            and (action is None or r.action == action)
        ]

    def find_requests(self, account_id, action, match):
        return [
            r
            for r in self.rows
            if r.type == OperationType.REQUEST
            and r.account_id == account_id
            and r.action == action
            and all(r.data.get(k) == v for k, v in match.items())
        ]

    def list_for_account(self, account_id, type=None, action=None, after_id=None, limit=100):
        rows = [
            r
            for r in self.rows
            if r.account_id == account_id
            and (type is None or r.type == type)
            and (action is None or r.action == action)
            and (after_id is None or r.id > after_id)
        ]
        return rows[:limit]

    def list_claims_by_scope(self, scope_key: str):
        return [
            r
            for r in self.rows
            if r.type == OperationType.TASK
            and r.data.get("scope_key") == scope_key
            and r.data.get("execution_claim") is True
        ]


class _State:
    def __init__(self) -> None:
        self.accounts: dict[int, AccountRow] = {}
        self.lessons: dict[UUID, LessonRow] = {}
        self.platforms: dict[int, PlatformRow] = {}
        self.operations: list[OperationRow] = []


class InMemoryAccounts:
    def __init__(self, state: _State, clock: Callable[[], datetime] | None = None) -> None:
        self._s = state
        self._clock = clock or _now

    def get(self, account_id):
        return self._s.accounts.get(account_id)

    def get_by_google_sub(self, google_sub):
        return next((a for a in self._s.accounts.values() if a.google_sub == google_sub), None)

    def create(self, google_sub):
        if self.get_by_google_sub(google_sub):
            return None
        now = self._clock()
        row = AccountRow(
            id=max(self._s.accounts, default=0) + 1,
            version=1,
            settings={"background_access": False},
            google_sub=google_sub,
            created_at=now,
            updated_at=now,
            retired_at=None,
        )
        self._s.accounts[row.id] = row
        return row

    def update_settings(self, account_id, settings, expected_version):
        row = self._s.accounts.get(account_id)
        if row is None or row.version != expected_version:
            return None
        row = replace(
            row, settings=dict(settings), version=row.version + 1, updated_at=self._clock()
        )
        self._s.accounts[account_id] = row
        return row

    def retire(self, account_id, expected_version):
        row = self._s.accounts.get(account_id)
        if row is None or row.version != expected_version or row.retired_at is not None:
            return None
        now = self._clock()
        row = replace(row, retired_at=now, version=row.version + 1, updated_at=now)
        self._s.accounts[account_id] = row
        return row


class InMemoryLessons:
    def __init__(self, state: _State, clock: Callable[[], datetime] | None = None) -> None:
        self._s = state
        self._clock = clock or _now

    def get(self, lesson_id, account_id):
        row = self._s.lessons.get(lesson_id)
        return row if row is not None and row.account_id == account_id else None

    def list_active(self, account_id):
        return [
            r
            for r in self._s.lessons.values()
            if r.account_id == account_id and r.retired_at is None
        ]

    def insert(self, row):
        if row.id in self._s.lessons:
            return False
        if (
            row.retired_at is None
            and row.draft is None
            and row.latest is None
            and row.applied is None
        ):
            raise RepositoryRejected("lessons check")
        self._s.lessons[row.id] = row
        return True

    def update(self, row, expected_version):
        current = self._s.lessons.get(row.id)
        if (
            current is None
            or current.account_id != row.account_id
            or current.version != expected_version
        ):
            return None
        if (
            row.retired_at is None
            and row.draft is None
            and row.latest is None
            and row.applied is None
        ):
            raise RepositoryRejected("lessons check")
        row = replace(row, version=expected_version + 1, updated_at=self._clock())
        self._s.lessons[row.id] = row
        return row

    def retire_all_for_account(self, account_id):
        now, count = self._clock(), 0
        for key, row in list(self._s.lessons.items()):
            if row.account_id == account_id and row.retired_at is None:
                self._s.lessons[key] = replace(
                    row, retired_at=now, version=row.version + 1, updated_at=now
                )
                count += 1
        return count

    def list_referencing_material(self, account_id, material_url):
        return [
            r
            for r in self._s.lessons.values()
            if r.account_id == account_id and any(m.get("url") == material_url for m in r.materials)
        ]


class InMemoryPlatforms:
    def __init__(self, state: _State, clock: Callable[[], datetime] | None = None) -> None:
        self._s = state
        self._clock = clock or _now

    def list_all(self):
        return sorted(self._s.platforms.values(), key=lambda r: r.id)

    def list_group(self, homepage_url):
        return [r for r in self.list_all() if r.homepage_url == homepage_url]

    def insert_reference_version(self, anchor_id, homepage_url, name, reference):
        version = reference.get("version")
        group = self.list_group(homepage_url)
        if any(r.reference and r.reference.get("version") == version for r in group):
            return None

        # Match R05: reference.version DESC NULLS LAST, then id DESC.
        def support_order(row):
            ref_version = row.reference.get("version") if row.reference else None
            return (ref_version is not None, ref_version if ref_version is not None else 0, row.id)

        latest = max(group, key=support_order, default=None)
        is_supported = latest.is_supported if latest is not None else False
        now = self._clock()
        row = PlatformRow(
            id=max(self._s.platforms, default=0) + 1,
            version=1,
            name=name,
            is_supported=is_supported,
            homepage_url=homepage_url,
            reference=copy.deepcopy(reference),
            created_at=now,
            updated_at=now,
        )
        self._s.platforms[row.id] = row
        return row

    def seed(self, name, homepage_url, reference=None, is_supported=False):
        now = self._clock()
        row = PlatformRow(
            id=max(self._s.platforms, default=0) + 1,
            version=1,
            name=name,
            is_supported=is_supported,
            homepage_url=homepage_url,
            reference=reference,
            created_at=now,
            updated_at=now,
        )
        self._s.platforms[row.id] = row
        return row


class InMemoryDatabase:
    """Committed state plus fault-injection knobs."""

    def __init__(self, clock: Callable[[], datetime] | None = None) -> None:
        self.clock = clock or _now
        self.state = _State()
        self.commit_script: list[str] = []  # consumed per commit; default "committed"
        self.fail_on_enter: Exception | None = None
        self.fail_from_enter: int | None = (
            None  # 1-based count of transactions opened (see `enters`)
        )
        self.enters = 0
        self.lock_log: list[list[tuple[str, ...]]] = []
        self.commits = 0

    def uow(self) -> "InMemoryUnitOfWork":
        return InMemoryUnitOfWork(self)

    __call__ = uow

    # convenience for seeding committed data outside a transaction
    @property
    def platforms(self) -> InMemoryPlatforms:
        return InMemoryPlatforms(self.state, self.clock)

    @property
    def accounts(self) -> InMemoryAccounts:
        return InMemoryAccounts(self.state, self.clock)

    @property
    def lessons(self) -> InMemoryLessons:
        return InMemoryLessons(self.state, self.clock)

    @property
    def operations(self) -> InMemoryOperations:
        return InMemoryOperations(self.state.operations, self.clock)


class InMemoryUnitOfWork:
    def __init__(self, db: InMemoryDatabase) -> None:
        self._db = db
        self._work: _State | None = None
        self._locks: list[tuple[str, ...]] = []

    def __enter__(self):
        self._db.enters += 1
        if self._db.fail_on_enter is not None:
            raise self._db.fail_on_enter
        if self._db.fail_from_enter is not None and self._db.enters >= self._db.fail_from_enter:
            raise RepositoryUnavailable()
        self._work = copy.deepcopy(self._db.state)
        self.accounts = InMemoryAccounts(self._work, self._db.clock)
        self.lessons = InMemoryLessons(self._work, self._db.clock)
        self.platforms = InMemoryPlatforms(self._work, self._db.clock)
        self.operations = InMemoryOperations(self._work.operations, self._db.clock)
        self._db.lock_log.append(self._locks)
        return self

    def __exit__(self, exc_type, exc, tb):
        self._work = None

    def commit(self) -> CommitOutcome:
        if self._work is None:
            raise RuntimeError("commit outside transaction")
        mode = self._db.commit_script.pop(0) if self._db.commit_script else "committed"
        self._db.commits += 1
        if mode in ("committed", "unknown_applied"):
            self._db.state = self._work
        self._work = None
        return {
            "committed": CommitOutcome.COMMITTED,
            "not_committed": CommitOutcome.NOT_COMMITTED,
            "unknown_applied": CommitOutcome.UNKNOWN,
            "unknown_lost": CommitOutcome.UNKNOWN,
        }[mode]

    def lock_account(self, account_id):
        self._locks.append(("account", account_id))

    def lock_owner_file(self, account_id, file_id):
        self._locks.append(("file", account_id, file_id))

    def lock_scope(self, scope_key):
        self._locks.append(("scope", scope_key))


class FakeStorage:
    """ObjectStorage double: owner-scoped staging/final objects, scripted promotion outcome, call log."""

    def __init__(self) -> None:
        from app.ports.storage import (
            ObjectFacts,  # local import keeps fakes importable without storage use
        )

        self._Facts = ObjectFacts
        self.staging: dict[tuple[int, UUID], tuple[bytes, object]] = {}
        self.final: dict[tuple[int, UUID], tuple[bytes, object]] = {}
        self.grants: list[tuple] = []
        self.promotions: list[tuple] = []
        self.promote_outcome: CommitOutcome | None = None  # force NOT_COMMITTED / UNKNOWN
        self.unavailable = False

    def _check(self) -> None:
        if self.unavailable:
            raise ConnectionError("storage down")

    def put_staging(
        self,
        account_id: int,
        file_id: UUID,
        data: bytes,
        media_type: str,
        sha256: str | None = None,
    ) -> None:
        import base64
        import hashlib

        digest = sha256 or base64.b64encode(hashlib.sha256(data).digest()).decode()
        facts = self._Facts(
            version_id=f"v{len(self.staging) + 1}",
            size_bytes=len(data),
            sha256=digest,
            media_type=media_type,
            created_at=_now(),
        )
        self.staging[(account_id, file_id)] = (data, facts)

    def issue_upload_grant(self, account_id, file_id, size_bytes, media_type, sha256, ttl_seconds):
        from datetime import timedelta

        from app.ports.storage import UploadGrant

        self._check()
        self.grants.append((account_id, file_id, size_bytes, media_type, sha256, ttl_seconds))
        return UploadGrant(
            url="https://uploads.example/bucket",
            fields={"key": f"staging/{account_id}/{file_id}"},
            expires_at=_now() + timedelta(seconds=ttl_seconds),
        )

    def stat_staging(self, account_id, file_id):
        self._check()
        item = self.staging.get((account_id, file_id))
        return None if item is None else item[1]

    def read_staging_bytes(self, account_id, file_id, version_id, max_bytes):
        self._check()
        data, facts = self.staging[(account_id, file_id)]
        if facts.version_id != version_id:
            raise KeyError("version changed")
        return data[: max_bytes + 1]

    def promote_final(self, account_id, file_id, staging_version_id):
        from app.ports.outcome import WriteResult

        self._check()
        self.promotions.append((account_id, file_id, staging_version_id))
        if self.promote_outcome is not None:
            return WriteResult(self.promote_outcome)
        data, facts = self.staging[(account_id, file_id)]
        existing = self.final.get((account_id, file_id))
        if existing is not None:
            return (
                WriteResult.committed(existing[1])
                if existing[1].sha256 == facts.sha256
                else WriteResult.not_committed()
            )
        self.final[(account_id, file_id)] = (data, facts)
        return WriteResult.committed(facts)

    def stat_final(self, account_id, file_id):
        self._check()
        item = self.final.get((account_id, file_id))
        return None if item is None else item[1]

    def issue_read_url(self, account_id, file_id, ttl_seconds):
        self._check()
        return (
            f"https://downloads.example/{file_id}?X-Amz-Signature=sig&X-Amz-Expires={ttl_seconds}"
        )

    def list_expired_staging(self, older_than):
        return []

    def list_final(self, account_id=None):
        return list(self.final)

    def delete_staging(self, account_id, file_id):
        from app.ports.outcome import WriteResult

        self.staging.pop((account_id, file_id), None)
        return WriteResult.committed(None)

    def delete_final(self, account_id, file_id):
        from app.ports.outcome import WriteResult

        self.final.pop((account_id, file_id), None)
        return WriteResult.committed(None)


__all__ = [
    "FakeStorage",
    "InMemoryDatabase",
    "InMemoryOperations",
    "RepositoryRejected",
    "RepositoryUnavailable",
]
