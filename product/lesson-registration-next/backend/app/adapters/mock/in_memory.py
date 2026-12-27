"""Deterministic in-memory unit-of-work adapter for local development and tests.

It models copy-on-write transactions, scripted commit outcomes, V12 uniqueness guards and lock logging.
It is never selected by production runtime composition.
"""
import copy
from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID

from app.ports.outcome import CommitOutcome
from app.ports.repositories import RepositoryRejected, RepositoryUnavailable
from app.ports.types import AccountRow, LessonRow, NewOperation, OperationRow, OperationType, PlatformRow

EFFECT_ACTIONS = {"CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL"}


def _now() -> datetime:
    return datetime.now(UTC)


class InMemoryOperations:
    def __init__(self, rows: list[OperationRow] | None = None) -> None:
        self.rows: list[OperationRow] = [] if rows is None else rows

    def append(self, op: NewOperation) -> int | None:
        first = op.record_refs[0] if op.record_refs else None
        for row in self.rows:
            same_first = row.record_refs[:1] == (first,) and first is not None
            if same_first and row.type == op.type and op.type in (OperationType.END, OperationType.RESPONSE):
                return None
            if (same_first and op.type == row.type == OperationType.TASK and op.data.get("execution_claim") is True
                    and row.data.get("execution_claim") is True and row.action in EFFECT_ACTIONS
                    and row.data.get("goal_index") == op.data.get("goal_index")
                    and row.data.get("attempt_no", 1) == op.data.get("attempt_no", 1)):
                return None
        new_id = (max((r.id for r in self.rows), default=0)) + 1
        self.rows.append(OperationRow(id=new_id, account_id=op.account_id, version=op.version, type=op.type,
                                      action=op.action, record_refs=tuple(op.record_refs), data=copy.deepcopy(op.data),
                                      created_at=_now()))
        return new_id

    def get(self, operation_id: int) -> OperationRow | None:
        return next((r for r in self.rows if r.id == operation_id), None)

    def find_by_first_ref(self, first_ref: int, type: OperationType, action: str | None = None):
        return [r for r in self.rows if r.record_refs[:1] == (first_ref,) and r.type == type
                and (action is None or r.action == action)]

    def find_requests(self, account_id, action, match):
        return [r for r in self.rows if r.type == OperationType.REQUEST and r.account_id == account_id
                and r.action == action and all(r.data.get(k) == v for k, v in match.items())]

    def list_for_account(self, account_id, type=None, action=None, after_id=None, limit=100):
        rows = [r for r in self.rows if r.account_id == account_id and (type is None or r.type == type)
                and (action is None or r.action == action) and (after_id is None or r.id > after_id)]
        return rows[:limit]

    def list_claims_by_scope(self, scope_key: str):
        return [r for r in self.rows if r.type == OperationType.TASK and r.data.get("scope_key") == scope_key
                and r.data.get("execution_claim") is True]


class _State:
    def __init__(self) -> None:
        self.accounts: dict[int, AccountRow] = {}
        self.lessons: dict[UUID, LessonRow] = {}
        self.platforms: dict[int, PlatformRow] = {}
        self.operations: list[OperationRow] = []


class InMemoryAccounts:
    def __init__(self, state: _State) -> None:
        self._s = state

    def get(self, account_id):
        return self._s.accounts.get(account_id)

    def get_by_google_sub(self, google_sub):
        return next((a for a in self._s.accounts.values() if a.google_sub == google_sub), None)

    def create(self, google_sub):
        if self.get_by_google_sub(google_sub):
            return None
        now = _now()
        row = AccountRow(id=max(self._s.accounts, default=0) + 1, version=1, settings={"background_access": False},
                         google_sub=google_sub, created_at=now, updated_at=now, retired_at=None)
        self._s.accounts[row.id] = row
        return row

    def update_settings(self, account_id, settings, expected_version):
        row = self._s.accounts.get(account_id)
        if row is None or row.version != expected_version:
            return None
        row = replace(row, settings=dict(settings), version=row.version + 1, updated_at=_now())
        self._s.accounts[account_id] = row
        return row

    def retire(self, account_id, expected_version):
        row = self._s.accounts.get(account_id)
        if row is None or row.version != expected_version or row.retired_at is not None:
            return None
        now = _now()
        row = replace(row, retired_at=now, version=row.version + 1, updated_at=now)
        self._s.accounts[account_id] = row
        return row


class InMemoryLessons:
    def __init__(self, state: _State) -> None:
        self._s = state

    def get(self, lesson_id, account_id):
        row = self._s.lessons.get(lesson_id)
        return row if row is not None and row.account_id == account_id else None

    def list_active(self, account_id):
        return [r for r in self._s.lessons.values() if r.account_id == account_id and r.retired_at is None]

    def insert(self, row):
        if row.id in self._s.lessons:
            return False
        if row.retired_at is None and row.draft is None and row.latest is None and row.applied is None:
            raise RepositoryRejected("lessons check")
        self._s.lessons[row.id] = row
        return True

    def update(self, row, expected_version):
        current = self._s.lessons.get(row.id)
        if current is None or current.account_id != row.account_id or current.version != expected_version:
            return None
        if row.retired_at is None and row.draft is None and row.latest is None and row.applied is None:
            raise RepositoryRejected("lessons check")
        row = replace(row, version=expected_version + 1, updated_at=_now())
        self._s.lessons[row.id] = row
        return row

    def retire_all_for_account(self, account_id):
        now, count = _now(), 0
        for key, row in list(self._s.lessons.items()):
            if row.account_id == account_id and row.retired_at is None:
                self._s.lessons[key] = replace(row, retired_at=now, version=row.version + 1, updated_at=now)
                count += 1
        return count

    def list_referencing_material(self, account_id, material_url):
        return [r for r in self._s.lessons.values()
                if r.account_id == account_id and any(m.get("url") == material_url for m in r.materials)]


class InMemoryPlatforms:
    def __init__(self, state: _State) -> None:
        self._s = state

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
        now = _now()
        row = PlatformRow(id=max(self._s.platforms, default=0) + 1, version=1, name=name, is_supported=is_supported,
                          homepage_url=homepage_url, reference=copy.deepcopy(reference), created_at=now, updated_at=now)
        self._s.platforms[row.id] = row
        return row

    def seed(self, name, homepage_url, reference=None, is_supported=False):
        now = _now()
        row = PlatformRow(id=max(self._s.platforms, default=0) + 1, version=1, name=name, is_supported=is_supported,
                          homepage_url=homepage_url, reference=reference, created_at=now, updated_at=now)
        self._s.platforms[row.id] = row
        return row


class InMemoryDatabase:
    """Committed state plus fault-injection knobs."""

    def __init__(self) -> None:
        self.state = _State()
        self.commit_script: list[str] = []      # consumed per commit; default "committed"
        self.fail_on_enter: Exception | None = None
        self.fail_from_enter: int | None = None   # 1-based count of transactions opened (see `enters`)
        self.enters = 0
        self.lock_log: list[list[tuple[str, ...]]] = []
        self.commits = 0

    def uow(self) -> "InMemoryUnitOfWork":
        return InMemoryUnitOfWork(self)

    __call__ = uow

    # convenience for seeding committed data outside a transaction
    @property
    def platforms(self) -> InMemoryPlatforms:
        return InMemoryPlatforms(self.state)

    @property
    def accounts(self) -> InMemoryAccounts:
        return InMemoryAccounts(self.state)

    @property
    def lessons(self) -> InMemoryLessons:
        return InMemoryLessons(self.state)

    @property
    def operations(self) -> InMemoryOperations:
        return InMemoryOperations(self.state.operations)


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
        self.accounts = InMemoryAccounts(self._work)
        self.lessons = InMemoryLessons(self._work)
        self.platforms = InMemoryPlatforms(self._work)
        self.operations = InMemoryOperations(self._work.operations)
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
        return {"committed": CommitOutcome.COMMITTED, "not_committed": CommitOutcome.NOT_COMMITTED,
                "unknown_applied": CommitOutcome.UNKNOWN, "unknown_lost": CommitOutcome.UNKNOWN}[mode]

    def lock_account(self, account_id):
        self._locks.append(("account", account_id))

    def lock_owner_file(self, account_id, file_id):
        self._locks.append(("file", account_id, file_id))

    def lock_scope(self, scope_key):
        self._locks.append(("scope", scope_key))

__all__ = ["InMemoryDatabase", "InMemoryOperations", "RepositoryRejected", "RepositoryUnavailable"]
