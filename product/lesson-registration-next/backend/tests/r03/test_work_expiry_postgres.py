"""S04 contention on separate PostgreSQL connections using the integrated R05 test fixture."""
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
def factory(pg_conninfo):
    settings = postgres.PostgresSettings(conninfo=pg_conninfo, lock_timeout_ms=8_000)
    return postgres.PostgresUnitOfWorkFactory(settings)


def acceptance(factory, action, operation, target):
    with factory() as uow:
        owner = uow.accounts.create(f"s04-{uuid4().hex}").id
        writer = OperationWriter(uow.operations)
        extra = {}
        if action == "W03":
            extra["preparation_id"] = writer.request(owner, "W01", {"request_id": uuid4().hex})
        work_id = writer.request(owner, action, {
            "request_id": uuid4().hex, "operation": operation, "targets": [target], **extra,
        })
        writer.response(work_id, {"http_status": 202, "result": {"accepted": True, "work_id": work_id}})
        representative = writer.task(owner, "EXTERNAL_WORK", (work_id,), {
            "operation": operation, "work_id": work_id,
        })
        assert uow.commit() is CommitOutcome.COMMITTED
    return owner, work_id, representative


def wait_for_advisory_locks(observer, count):
    deadline = monotonic() + 4
    while monotonic() < deadline:
        waiting, = observer.execute("""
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


def test_two_recovery_connections_commit_one_goal_and_representative_end(factory, raw):
    owner, work_id, representative = acceptance(factory, "W02", "READ", {"platform_id": 1})
    with ThreadPoolExecutor(max_workers=2) as pool:
        with factory() as blocker:
            blocker.lock_scope(f"work:{work_id}")
            contenders = [pool.submit(recover_expired_work, recovery_worker(factory), owner, work_id)
                          for _ in range(2)]
            wait_for_advisory_locks(raw, 2)
        assert all(job.result(timeout=8) for job in contenders)

    with factory() as uow:
        goal, = uow.operations.find_by_first_ref(work_id, OperationType.TASK, "EXTERNAL_GOAL")
        goal_end, = uow.operations.find_by_first_ref(goal.id, OperationType.END)
        end, = uow.operations.find_by_first_ref(representative, OperationType.END)
        assert end.record_refs == (representative, goal_end.id)
        assert goal_end.data["result"]["read_status"] == "blocked"
    status = work_status(recovery_worker(factory), owner, work_id)
    assert status["status"] == "ended"


def test_recovery_rereads_claim_that_commits_while_it_waits(factory, raw):
    target = {"platform_id": 1, "lesson_id": str(uuid4()), "url": "https://fixture.invalid/lesson/1"}
    owner, work_id, representative = acceptance(factory, "W03", "DELETE", target)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with factory() as claimant:
            claimant.lock_account(owner)
            claimant.lock_scope(f"work:{work_id}")
            writer = OperationWriter(claimant.operations)
            goal = writer.task(owner, "EXTERNAL_GOAL", (work_id,), {
                "goal_index": 0, "operation": "DELETE", "target": target,
            })
            preparation = claimant.operations.get(work_id).data["preparation_id"]
            claim = writer.task(owner, "DELETE_EXTERNAL", (work_id, goal, preparation), {
                "execution_claim": True, "goal_index": 0, "scope_key": "external:fixture",
                "platforms_version": 1, "goal_task_ref": goal, "preparation_id": preparation,
            })
            recovery = pool.submit(recover_expired_work, recovery_worker(factory), owner, work_id)
            wait_for_advisory_locks(raw, 1)
            assert claimant.commit() is CommitOutcome.COMMITTED
        assert not recovery.result(timeout=8)

    with factory() as uow:
        assert not uow.operations.find_by_first_ref(goal, OperationType.END)
        assert not uow.operations.find_by_first_ref(claim, OperationType.END)
        assert not uow.operations.find_by_first_ref(representative, OperationType.END)


def test_runtime_connects_identity_lessons_and_sweeper(pg_conninfo, tmp_path):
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
        assert client.post("/auth/google", data={"credential": "proof", "g_csrf_token": "gtok"}).status_code == 303
        assert client.get("/account").status_code == 200
        response = mutate(client, "POST", "/lessons", client.cookies.get("XSRF-TOKEN"),
                          json={"snapshot_type": "draft", "content": {"lesson": {"title": "integration"}},
                                "materials": []})
        assert response.status_code == 201
        listing = client.get("/lessons")
        assert listing.status_code == 200 and "integration" in listing.text
        assert client.get("/platforms").status_code == 200


def test_p01_returns_all_six_postgres_seeded_platforms_with_board_import_excluded(pg_conninfo, tmp_path):
    from fastapi.testclient import TestClient
    from app.adapters.platform_seed import seed_all
    from app.main import create_runtime_app
    from tests.r03.support import ENV, FakeGoogle

    app = create_runtime_app({**ENV, "DB_DSN": pg_conninfo, "BROWSER_PROFILE_ROOT": str(tmp_path)})
    app.state.services.google_verifier = FakeGoogle()
    seed_all(app.state.services.uow_factory)
    with TestClient(app, base_url="https://testserver", follow_redirects=False) as client:
        client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
        signed_in = client.post("/auth/google", data={"credential": "proof", "g_csrf_token": "gtok"})
        assert signed_in.status_code == 303
        response = client.get("/platforms")

    assert response.status_code == 200
    rows = response.json()["data"]
    assert len(rows) == 6
    assert len({row["platform_id"] for row in rows}) == 6
    assert all(set(row["operations"]) == {"CREATE", "READ", "UPDATE", "DELETE", "IMPORT"} for row in rows)
    from app.adapters.platform_seed import load_seeds
    seeds = {seed.key: seed.name for seed in load_seeds()}
    suspended_names = {seeds[key] for key in ("hiphople", "mule")}
    for row in rows:
        expected = {
            purpose: ("unsupported" if row["name"] in suspended_names
                      or (purpose == "IMPORT" and row["name"] == seeds["hiphopplaya"])
                      else "unverified")
            for purpose in ("CREATE", "READ", "UPDATE", "DELETE", "IMPORT")
        }
        assert row["operations"] == expected, row["name"]


def test_runtime_wires_s3_only_with_a_configured_budget(pg_conninfo, monkeypatch):
    import boto3
    from app.adapters.s3 import S3ObjectStorage
    from app.main import create_runtime_app
    from tests.r03.support import ENV

    env = {**ENV, "DB_DSN": pg_conninfo, "S3_BUCKET": "fixture", "MATERIALS_BASE_URL": "https://app.invalid"}
    monkeypatch.setattr(boto3, "client", lambda *args, **kwargs: object())
    with pytest.raises(ValueError, match="UPLOAD_GRANT_BUDGET_BYTES"):
        create_runtime_app(env)
    app = create_runtime_app({**env, "UPLOAD_GRANT_BUDGET_BYTES": "1000"})
    assert isinstance(app.state.services.storage, S3ObjectStorage)


def test_w04_terminal_commit_between_first_read_and_lease_lookup(factory, monkeypatch):
    """Real READ COMMITTED worker/Operations interleaving; no external adapter."""
    from threading import Event
    import app.services.work_status as status_module
    from app.services.read_work import ReadWorkService
    from app.services.errors import NotFound

    owner, work_id, representative = acceptance(factory, 'W02', 'READ', {'platform_id': 1})
    services = Services(factory, FakeGoogle())
    runner = ReadWorkService(services, external_enabled=False)
    before_finish, allow_finish = Event(), Event()
    original_finish = runner._finish
    original_terminal = status_module.terminal
    first_reads = []

    def finish_barrier(request, locks):
        before_finish.set()
        assert allow_finish.wait(5), 'status read did not release worker'
        return original_finish(request, locks)

    monkeypatch.setattr(runner, '_finish', finish_barrier)
    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(runner.run, owner, work_id)
        try:
            assert before_finish.wait(5), 'worker never reached terminal commit boundary'
            assert services.live_work.current(owner, work_id, services.clock()) is not None

            def first_terminal(uow, request, rep):
                result = original_terminal(uow, request, rep)
                first_reads.append(result)
                if len(first_reads) == 1:
                    assert result is None
                    allow_finish.set()
                    worker.result(timeout=5)
                    assert services.live_work.current(owner, work_id, services.clock()) is None
                return result

            monkeypatch.setattr(status_module, 'terminal', first_terminal)
            status = status_module.work_status(services, owner, work_id)
            assert status['status'] == 'ended' and status['operation'] == 'READ'
            assert status['results'][0]['read_status'] == 'blocked'
            assert first_reads[0] is None and len(first_reads) == 2
            with factory() as uow:
                assert len(uow.operations.find_by_first_ref(representative, OperationType.END)) == 1
            # Identity gate is unchanged; no cross-owner terminal disclosure.
            with pytest.raises(NotFound):
                status_module.work_status(services, owner + 1000000, work_id)
        finally:
            allow_finish.set()


@pytest.mark.parametrize('operation', ['READ', 'DELETE'])
def test_w04_missing_lease_without_terminal_stays_unavailable(factory, operation, monkeypatch):
    import app.services.work_status as status_module
    from app.services.errors import ServiceUnavailable

    target = {'platform_id': 1}
    if operation == 'DELETE':
        target.update(lesson_id=str(uuid4()), url='https://fixture.invalid/lesson/1')
    owner, work_id, representative = acceptance(factory, 'W02' if operation == 'READ' else 'W03', operation, target)
    services = Services(factory, FakeGoogle())
    with factory() as uow:
        goal = OperationWriter(uow.operations).task(owner, 'EXTERNAL_GOAL', (work_id,),
            {'goal_index': 0, 'operation': operation, 'target': target})
        assert uow.commit() is CommitOutcome.COMMITTED
    calls = []
    original_terminal = status_module.terminal

    def count_terminal(uow, request, rep):
        calls.append(rep.id)
        return original_terminal(uow, request, rep)

    monkeypatch.setattr(status_module, 'terminal', count_terminal)
    assert services.live_work.current(owner, work_id, services.clock()) is None
    with pytest.raises(ServiceUnavailable):
        status_module.work_status(services, owner, work_id)
    assert calls == [representative, representative]  # bounded one additional read
    with factory() as uow:
        assert not uow.operations.find_by_first_ref(goal, OperationType.END)
        assert not uow.operations.find_by_first_ref(representative, OperationType.END)
        assert not uow.operations.find_by_first_ref(work_id, OperationType.TASK, 'DELETE_EXTERNAL')


def test_w04_write_recovery_terminal_during_lease_release_never_replays(factory, monkeypatch):
    from threading import Event
    import app.services.work_status as status_module
    from app.services.work_recovery import recover_owned_work

    target = {'platform_id': 1, 'lesson_id': str(uuid4()), 'url': 'https://fixture.invalid/lesson/1'}
    owner, work_id, representative = acceptance(factory, 'W03', 'DELETE', target)
    services = Services(factory, FakeGoogle())
    with factory() as uow:
        goal = OperationWriter(uow.operations).task(owner, 'EXTERNAL_GOAL', (work_id,),
            {'goal_index': 0, 'operation': 'DELETE', 'target': target})
        assert uow.commit() is CommitOutcome.COMMITTED
    ready, release = Event(), Event()
    original_terminal = status_module.terminal
    observations = []

    def worker():
        with services.live_work.claim(owner, work_id, services.clock() + WORK_DEADLINE) as owned:
            assert owned
            ready.set()
            assert release.wait(5)
            recover_owned_work(services, owner, work_id)

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(worker)
        try:
            assert ready.wait(5)

            def interleave(uow, request, rep):
                result = original_terminal(uow, request, rep)
                observations.append(result)
                if len(observations) == 1:
                    assert result is None
                    release.set()
                    future.result(timeout=5)
                    assert services.live_work.current(owner, work_id, services.clock()) is None
                return result

            monkeypatch.setattr(status_module, 'terminal', interleave)
            status = status_module.work_status(services, owner, work_id)
            assert status['status'] == 'ended' and status['operation'] == 'DELETE'
            assert status['results'][0]['external_effect'] == 'not_reached'
            assert observations[0] is None and len(observations) == 2
            with factory() as uow:
                assert len(uow.operations.find_by_first_ref(goal, OperationType.END)) == 1
                assert len(uow.operations.find_by_first_ref(representative, OperationType.END)) == 1
                assert not uow.operations.find_by_first_ref(work_id, OperationType.TASK, 'DELETE_EXTERNAL')
        finally:
            release.set()
