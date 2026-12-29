"""S04 contention on separate PostgreSQL connections using the integrated R05 test fixture."""

# Imported pytest fixtures are also named as test parameters in this module.
# ruff: noqa: F811

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from time import monotonic, sleep
from uuid import uuid4

import pytest

from app.ports.outcome import CommitOutcome
from app.ports.types import OperationType
from app.services.container import Services
from app.services.operations.writer import OperationWriter
from app.services.work_recovery import recover_expired_work
from app.services.work_runtime import WORK_DEADLINE
from app.services.work_status import work_status
from tests.r03.support import FakeGoogle

postgres = pytest.importorskip("app.adapters.postgres")
from tests.r05.conftest import pg_conninfo, raw  # noqa: E402, F401


@pytest.fixture
def factory(pg_conninfo):  # noqa: F811
    settings = postgres.PostgresSettings(conninfo=pg_conninfo, lock_timeout_ms=8_000)
    return postgres.PostgresUnitOfWorkFactory(settings)


def acceptance(factory, action, operation, target):
    with factory() as uow:
        owner = uow.accounts.create(f"s04-{uuid4().hex}").id
        writer = OperationWriter(uow.operations)
        extra = {}
        if action == "W03":
            extra["preparation_id"] = writer.request(owner, "W01", {"request_id": uuid4().hex})
        work_id = writer.request(
            owner,
            action,
            {
                "request_id": uuid4().hex,
                "operation": operation,
                "targets": [target],
                **extra,
            },
        )
        writer.response(
            work_id, {"http_status": 202, "result": {"accepted": True, "work_id": work_id}}
        )
        representative = writer.task(
            owner,
            "EXTERNAL_WORK",
            (work_id,),
            {
                "operation": operation,
                "work_id": work_id,
            },
        )
        assert uow.commit() is CommitOutcome.COMMITTED
    return owner, work_id, representative


def wait_for_advisory_locks(observer, count):
    deadline = monotonic() + 4
    while monotonic() < deadline:
        (waiting,) = observer.execute("""
            SELECT count(*) FROM pg_stat_activity
            WHERE datname = current_database() AND wait_event = 'advisory'
              AND cardinality(pg_blocking_pids(pid)) > 0
        """).fetchone()
        if waiting >= count:
            return
        sleep(0.02)
    pytest.fail(f"did not observe {count} recovery connections waiting on advisory locks")


def recovery_worker(factory):
    return Services(factory, FakeGoogle(), clock=lambda: datetime.now(UTC) + WORK_DEADLINE)


def test_two_recovery_connections_commit_one_goal_and_representative_end(factory, raw):  # noqa: F811
    owner, work_id, representative = acceptance(factory, "W02", "READ", {"platform_id": 1})
    with ThreadPoolExecutor(max_workers=2) as pool:
        with factory() as blocker:
            blocker.lock_scope(f"work:{work_id}")
            contenders = [
                pool.submit(recover_expired_work, recovery_worker(factory), owner, work_id)
                for _ in range(2)
            ]
            wait_for_advisory_locks(raw, 2)
        assert all(job.result(timeout=8) for job in contenders)

    with factory() as uow:
        (goal,) = uow.operations.find_by_first_ref(work_id, OperationType.TASK, "EXTERNAL_GOAL")
        (goal_end,) = uow.operations.find_by_first_ref(goal.id, OperationType.END)
        (end,) = uow.operations.find_by_first_ref(representative, OperationType.END)
        assert end.record_refs == (representative, goal_end.id)
        assert goal_end.data["result"]["read_status"] == "blocked"
    status = work_status(recovery_worker(factory), owner, work_id)
    assert status["status"] == "ended"


def test_recovery_rereads_claim_that_commits_while_it_waits(factory, raw):  # noqa: F811
    target = {
        "platform_id": 1,
        "lesson_id": str(uuid4()),
        "url": "https://fixture.invalid/lesson/1",
    }
    owner, work_id, representative = acceptance(factory, "W03", "DELETE", target)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with factory() as claimant:
            claimant.lock_account(owner)
            claimant.lock_scope(f"work:{work_id}")
            writer = OperationWriter(claimant.operations)
            goal = writer.task(
                owner,
                "EXTERNAL_GOAL",
                (work_id,),
                {
                    "goal_index": 0,
                    "operation": "DELETE",
                    "target": target,
                },
            )
            preparation = claimant.operations.get(work_id).data["preparation_id"]
            claim = writer.task(
                owner,
                "DELETE_EXTERNAL",
                (work_id, goal, preparation),
                {
                    "execution_claim": True,
                    "goal_index": 0,
                    "scope_key": "external:fixture",
                    "platforms_version": 1,
                    "goal_task_ref": goal,
                    "preparation_id": preparation,
                },
            )
            recovery = pool.submit(recover_expired_work, recovery_worker(factory), owner, work_id)
            wait_for_advisory_locks(raw, 1)
            assert claimant.commit() is CommitOutcome.COMMITTED
        assert not recovery.result(timeout=8)

    with factory() as uow:
        assert not uow.operations.find_by_first_ref(goal, OperationType.END)
        assert not uow.operations.find_by_first_ref(claim, OperationType.END)
        assert not uow.operations.find_by_first_ref(representative, OperationType.END)


def test_runtime_connects_identity_lessons_and_sweeper(pg_conninfo, tmp_path):  # noqa: F811
    from fastapi.testclient import TestClient

    from app.main import create_runtime_app
    from tests.r03.support import ENV, mutate

    app = create_runtime_app({**ENV, "DB_DSN": pg_conninfo, "BROWSER_PROFILE_ROOT": str(tmp_path)})
    services = app.state.services
    assert services.external_profiles is not None
    assert callable(services.unresolved_work)
    assert services.external_commands is None
    services.google_verifier = FakeGoogle()
    with TestClient(app, base_url="https://testserver", follow_redirects=False) as client:
        assert client.get("/account").status_code == 401
        client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
        assert (
            client.post(
                "/auth/google", data={"credential": "proof", "g_csrf_token": "gtok"}
            ).status_code
            == 303
        )
        assert client.get("/account").status_code == 200
        response = mutate(
            client,
            "POST",
            "/lessons",
            client.cookies.get("XSRF-TOKEN"),
            json={
                "snapshot_type": "draft",
                "content": {"lesson": {"title": "integration"}},
                "materials": [],
            },
        )
        assert response.status_code == 201
        listing = client.get("/lessons")
        assert listing.status_code == 200 and "integration" in listing.text
        assert client.get("/platforms").status_code == 200


def test_runtime_wires_the_read_only_browser_only_when_external_execution_is_enabled(
    pg_conninfo,
    tmp_path,
):
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.main import create_runtime_app
    from tests.r03.support import ENV

    env = {**ENV, "DB_DSN": pg_conninfo, "EXTERNAL_EXECUTION_ENABLED": "true"}
    with pytest.raises(ValueError, match="BROWSER_PROFILE_ROOT"):
        create_runtime_app(env)
    services = create_runtime_app({**env, "BROWSER_PROFILE_ROOT": str(tmp_path)}).state.services
    assert isinstance(services.external_access, PlaywrightReadAdapter)
    assert (
        services.external_commands is services.external_access
    )  # observe only; writes stay disabled
    assert services.external_viewer is None


def test_runtime_wires_s3_only_with_a_configured_budget(pg_conninfo, monkeypatch):  # noqa: F811
    import boto3

    from app.adapters.s3 import S3ObjectStorage
    from app.main import create_runtime_app
    from tests.r03.support import ENV

    env = {
        **ENV,
        "DB_DSN": pg_conninfo,
        "S3_BUCKET": "fixture",
        "MATERIALS_BASE_URL": "https://app.invalid",
    }
    monkeypatch.setattr(boto3, "client", lambda *args, **kwargs: object())
    with pytest.raises(ValueError, match="UPLOAD_GRANT_BUDGET_BYTES"):
        create_runtime_app(env)
    app = create_runtime_app({**env, "UPLOAD_GRANT_BUDGET_BYTES": "1000"})
    assert isinstance(app.state.services.storage, S3ObjectStorage)
