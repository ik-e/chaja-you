"""R05 PostgreSQL repositories: port contract (ports v0.2) on the real V12 schema."""

import uuid
from datetime import UTC, datetime

import pytest

from app.ports.outcome import CommitOutcome
from app.ports.repositories import (
    AccountRepository,
    LessonRepository,
    OperationRepository,
    PlatformRepository,
    RepositoryRejected,
)
from app.ports.types import LessonRow, NewOperation, OperationType
from app.ports.uow import UnitOfWork

LONG_AGO = datetime(2000, 1, 1, tzinfo=UTC)


def lesson(account_id, **kw):
    base = dict(
        id=uuid.uuid4(),
        version=1,
        account_id=account_id,
        draft={"profile": {}, "lesson": {"title": "t"}},
        latest=None,
        applied=None,
        materials=[],
        created_at=LONG_AGO,
        updated_at=LONG_AGO,
        retired_at=None,
    )
    base.update(kw)
    return LessonRow(**base)


def test_protocols(factory):
    with factory() as uow:
        assert isinstance(uow, UnitOfWork)
        assert isinstance(uow.accounts, AccountRepository)
        assert isinstance(uow.lessons, LessonRepository)
        assert isinstance(uow.platforms, PlatformRepository)
        assert isinstance(uow.operations, OperationRepository)


# ---------------------------------------------------------------- accounts
def test_account_create_and_duplicate_keeps_transaction_usable(factory):
    sub = f"sub-{uuid.uuid4().hex[:8]}"
    with factory() as uow:
        row = uow.accounts.create(sub)
        assert row.version == 1 and row.settings == {"background_access": False}
        assert row.created_at == row.updated_at and row.retired_at is None
        assert uow.accounts.create(sub) is None  # ON CONFLICT DO NOTHING
        assert uow.accounts.get_by_google_sub(sub).id == row.id  # transaction still usable
        assert uow.commit() is CommitOutcome.COMMITTED
    with factory() as uow:
        assert uow.accounts.get(row.id) == row


def test_account_settings_and_retire_use_optimistic_version(factory, account):
    with factory() as uow:
        assert (
            uow.accounts.update_settings(account, {"background_access": True}, expected_version=9)
            is None
        )
        updated = uow.accounts.update_settings(
            account, {"background_access": True}, expected_version=1
        )
        assert updated.version == 2 and updated.settings == {"background_access": True}
        assert updated.updated_at >= updated.created_at
        retired = uow.accounts.retire(account, expected_version=2)
        assert retired.version == 3 and retired.retired_at is not None
        assert uow.accounts.retire(account, expected_version=3) is None  # already retired
        assert uow.commit() is CommitOutcome.COMMITTED


def test_account_rule_violation_is_rejected(factory, account):
    with factory() as uow:
        with pytest.raises(RepositoryRejected):
            uow.accounts.update_settings(account, {"unknown": 1}, expected_version=1)


# ---------------------------------------------------------------- lessons
def test_lesson_insert_get_owner_scoped_and_db_timestamps(factory, account, raw):
    other = raw.execute(
        "INSERT INTO accounts(version, google_sub) VALUES (1, %s) RETURNING id",
        (f"o-{uuid.uuid4().hex[:8]}",),
    ).fetchone()[0]
    row = lesson(account)
    with factory() as uow:
        assert uow.lessons.insert(row) is True
        assert uow.lessons.insert(row) is False  # id collision
        got = uow.lessons.get(row.id, account)
        assert (
            got.created_at > LONG_AGO and got.created_at == got.updated_at
        )  # caller timestamps ignored
        assert uow.lessons.get(row.id, other) is None  # foreign owner looks missing
        assert uow.commit() is CommitOutcome.COMMITTED


def test_lesson_without_content_is_rejected(factory, account):
    with factory() as uow:
        with pytest.raises(RepositoryRejected):
            uow.lessons.insert(lesson(account, draft=None))


def test_lesson_update_in_same_transaction_as_insert(factory, account):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
        updated = uow.lessons.update(
            lesson(account, id=row.id, latest={"profile": {}, "lesson": {}}), expected_version=1
        )
        assert (
            updated.version == 2 and updated.updated_at >= updated.created_at
        )  # clock_timestamp, not now()
        assert uow.lessons.update(row, expected_version=1) is None  # stale version
        assert uow.commit() is CommitOutcome.COMMITTED


def test_lesson_retire_now_keeps_first_retirement_time(factory, account):
    row = lesson(account)
    with factory() as uow:
        uow.lessons.insert(row)
        first = uow.lessons.update(
            lesson(account, id=row.id, retired_at=LONG_AGO), expected_version=1
        )
        assert first.retired_at > LONG_AGO  # "retire now", value from the database
        again = uow.lessons.update(
            lesson(account, id=row.id, retired_at=LONG_AGO, latest={"x": 1}), expected_version=2
        )
        assert again.retired_at == first.retired_at
        assert row.id not in [r.id for r in uow.lessons.list_active(account)]
        assert uow.commit() is CommitOutcome.COMMITTED


def test_last_applied_removed_requires_null_and_retire(factory, account):
    applied = [
        {
            "platform_id": 1,
            "url": "https://kmong.com/gig/1",
            "record_id": 10,
            "content": {"profile": {}, "lesson": {}},
        }
    ]
    row = lesson(account, draft=None, applied=applied)
    with factory() as uow:
        uow.lessons.insert(row)
        done = uow.lessons.update(
            lesson(account, id=row.id, draft=None, applied=None, retired_at=LONG_AGO),
            expected_version=1,
        )
        assert done.applied is None and done.retired_at is not None
        assert uow.commit() is CommitOutcome.COMMITTED


def test_retire_all_and_material_references_include_retired(factory, account):
    url = f"https://files.example/{uuid.uuid4().hex}.png"
    with_material = lesson(account, materials=[{"url": url, "targets": ["/draft/lesson"]}])
    with factory() as uow:
        uow.lessons.insert(with_material)
        uow.lessons.insert(lesson(account))
        assert uow.lessons.retire_all_for_account(account) == 2
        assert uow.lessons.list_active(account) == []
        assert [r.id for r in uow.lessons.list_referencing_material(account, url)] == [
            with_material.id
        ]
        assert uow.commit() is CommitOutcome.COMMITTED


# ---------------------------------------------------------------- platforms
def test_platform_reference_generation_is_unique(factory):
    home = f"https://p{uuid.uuid4().hex[:6]}.example"
    ref = {"version": 1, "pages": [{"page_url": f"{home}/new", "items": []}]}
    with factory() as uow:
        first = uow.platforms.insert_reference_version(0, home, "P", ref)
        assert first.version == 1 and first.reference == ref and first.is_supported is False
        assert uow.platforms.insert_reference_version(first.id, home, "P", ref) is None
        second = uow.platforms.insert_reference_version(first.id, home, "P", {**ref, "version": 2})
        assert [r.id for r in uow.platforms.list_group(home)] == [first.id, second.id]
        assert {first.id, second.id} <= {r.id for r in uow.platforms.list_all()}
        assert uow.commit() is CommitOutcome.COMMITTED


def test_new_reference_version_keeps_the_support_decision(factory, raw):
    """R03 decision 2026-12-18: copied from the highest version row; only R01/operators change it."""
    home = f"https://p{uuid.uuid4().hex[:6]}.example"

    def ref(version):
        return {"version": version, "pages": [{"page_url": f"{home}/new", "items": []}]}

    def add(version):
        with factory() as uow:
            row = uow.platforms.insert_reference_version(0, home, "P", ref(version))
            assert uow.commit() is CommitOutcome.COMMITTED
        return row

    first = add(1)
    assert first.is_supported is False  # a new platform starts unsupported
    raw.execute("UPDATE platforms SET is_supported = true WHERE id = %s", (first.id,))
    tenth = add(10)
    assert tenth.is_supported is True
    raw.execute("UPDATE platforms SET is_supported = false WHERE id = %s", (tenth.id,))
    assert add(11).is_supported is False  # from 10, not from 1
    other = f"https://q{uuid.uuid4().hex[:6]}.example"
    with factory() as uow:  # another platform's value is never used
        assert (
            uow.platforms.insert_reference_version(
                0, other, "Q", {**ref(1), "pages": [{"page_url": f"{other}/new", "items": []}]}
            ).is_supported
            is False
        )


# ---------------------------------------------------------------- operations
def claim(account, request_id, goal=0, scope="kmong:acct:1"):
    return NewOperation(
        account_id=account,
        version=3,
        type=OperationType.TASK,
        action="CREATE_EXTERNAL",
        record_refs=(request_id,),
        data={
            "execution_claim": True,
            "goal_index": goal,
            "scope_key": scope,
            "platforms_version": 1,
        },
    )


def test_operation_unique_guards_return_none(factory, account):
    scope = f"scope-{uuid.uuid4().hex[:6]}"
    with factory() as uow:
        ops = uow.operations
        req = ops.append(
            NewOperation(account, 3, OperationType.REQUEST, "W03_ACCEPT", (), {"request_id": "r-1"})
        )
        assert (
            ops.append(
                NewOperation(account, 3, OperationType.RESPONSE, None, (req,), {"status": 202})
            )
            is not None
        )
        assert (
            ops.append(
                NewOperation(account, 3, OperationType.RESPONSE, None, (req,), {"status": 202})
            )
            is None
        )
        task = ops.append(claim(account, req, scope=scope))
        assert ops.append(claim(account, req, scope=scope)) is None
        assert ops.append(claim(account, req, goal=1, scope=scope)) is not None
        end = NewOperation(account, 3, OperationType.END, None, (task,), {"outcome": "SUCCESS"})
        assert ops.append(end) is not None and ops.append(end) is None
        assert [r.id for r in ops.find_by_first_ref(req, OperationType.TASK, "CREATE_EXTERNAL")][
            :1
        ] == [task]
        assert ops.find_by_first_ref(req, OperationType.TASK, "DELETE_EXTERNAL") == []
        assert len(ops.list_claims_by_scope(scope)) == 2
        assert ops.get(task).data["goal_index"] == 0
        assert uow.commit() is CommitOutcome.COMMITTED


def test_operation_trigger_rule_is_rejected(factory, account):
    with factory() as uow:
        with pytest.raises(RepositoryRejected):
            uow.operations.append(
                NewOperation(account, 3, OperationType.RESPONSE, None, (999_999_999,), {})
            )


def test_find_requests_and_list_for_account(factory, account):
    rid = f"req-{uuid.uuid4().hex[:8]}"
    with factory() as uow:
        ops = uow.operations
        a = ops.append(
            NewOperation(
                account,
                3,
                OperationType.REQUEST,
                "S06_RUN",
                (),
                {"local_date": "2026-12-21", "platform": 1},
            )
        )
        b = ops.append(
            NewOperation(account, 3, OperationType.REQUEST, "L01_CREATE", (), {"request_id": rid})
        )
        assert [r.id for r in ops.find_requests(account, "L01_CREATE", {"request_id": rid})] == [b]
        assert [
            r.id for r in ops.find_requests(account, "S06_RUN", {"local_date": "2026-12-21"})
        ] == [a]
        assert ops.find_requests(account, "L01_CREATE", {"request_id": "other"}) == []
        page1 = ops.list_for_account(account, type=OperationType.REQUEST, limit=1)
        page2 = ops.list_for_account(
            account, type=OperationType.REQUEST, after_id=page1[0].id, limit=10
        )
        assert [r.id for r in page1 + list(page2)][-2:] == [a, b]
        assert [r.id for r in ops.list_for_account(account, action="L01_CREATE")] == [b]
        assert uow.commit() is CommitOutcome.COMMITTED


# ---------------------------------------------------------------- S04 inventory (R03 Services.unresolved_work)
def _work(uow, account, action, operation, *, accepted=True, end=False):
    """Records shaped as R03 writes an accepted work (work_status.accepted)."""
    from app.services.work_status import RECORD_VERSION

    ops = uow.operations
    req = ops.append(
        NewOperation(
            account,
            RECORD_VERSION,
            OperationType.REQUEST,
            action,
            (),
            {"operation": operation, "targets": [{"platform_id": 1}]},
        )
    )
    if not accepted:
        return req
    ops.append(
        NewOperation(
            account,
            RECORD_VERSION,
            OperationType.RESPONSE,
            None,
            (req,),
            {"http_status": 202, "result": {"accepted": True, "work_id": req}},
        )
    )
    task = ops.append(
        NewOperation(
            account,
            RECORD_VERSION,
            OperationType.TASK,
            "EXTERNAL_WORK",
            (req,),
            {"operation": operation, "work_id": req},
        )
    )
    if end:
        ops.append(
            NewOperation(
                account, RECORD_VERSION, OperationType.END, None, (task,), {"outcome": "SUCCESS"}
            )
        )
    return req


def test_unresolved_work_inventory_matches_r03_accepted(factory, account, raw):
    from app.adapters.postgres import unresolved_work_inventory
    from app.services.work_status import accepted

    other = raw.execute(
        "INSERT INTO accounts(version, google_sub) VALUES (1, %s) RETURNING id",
        (f"o-{uuid.uuid4().hex[:8]}",),
    ).fetchone()[0]
    with factory() as uow:
        open_w03 = _work(uow, account, "W03", "UPDATE")
        open_w02 = _work(uow, other, "W02", "READ")
        open_i01 = _work(uow, account, "I01", "IMPORT")
        done = _work(uow, account, "W03", "CREATE", end=True)
        not_accepted = _work(uow, account, "W03", "DELETE", accepted=False)
        unrelated = uow.operations.append(
            NewOperation(account, 3, OperationType.REQUEST, "L01_CREATE", (), {})
        )
        assert uow.commit() is CommitOutcome.COMMITTED
    found = list(unresolved_work_inventory(factory)())
    mine = {w for _, w in found}
    assert {open_w03, open_w02, open_i01} <= mine and not ({done, not_accepted, unrelated} & mine)
    assert (other, open_w02) in found and (account, open_w03) in found
    with factory() as uow:  # each candidate is a valid accepted work for R03
        for acc, work in found:
            if work in (open_w03, open_w02, open_i01):
                request, representative = accepted(uow, acc, work)
                assert request.id == work and representative.action == "EXTERNAL_WORK"
