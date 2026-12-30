from datetime import timedelta
import pytest

from app.observability.service_metrics import ServiceMetrics, db_query, sql_class
from tests.r03.support import Harness, mutate


def _metric_descriptors(text):
    # A numeric identifier may coincidentally occur in a measured sample value.
    # Only metric names and labels carry identifiers in this exposition format.
    return "\n".join(line.rsplit(" ", 1)[0] for line in text.splitlines()
                     if line and not line.startswith("#"))


def test_numeric_identifier_check_ignores_sample_value_but_not_labels():
    duration = 'db_query_duration_seconds_sum{operation_class="connect"} 5.987e-06'
    assert "987" not in _metric_descriptors(duration)
    assert "987" in _metric_descriptors('db_pool_active{account="987"} 0')

def test_service_metrics_entrypoint_uses_bounded_labels_and_local_work_state():
    token = "metrics-secret-" + "x" * 32
    h = Harness(env={"METRICS_BEARER_TOKEN": token})
    client, csrf, account = h.sign_in(sub="private-google-sub")
    response = mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": "latest", "content": {"lesson": {"title": "private lesson text"}}, "materials": []})
    assert response.status_code == 201
    service = h.app.state.services
    with service.live_work.claim(account, 987654321, service.clock() + timedelta(seconds=20)) as owned:
        assert owned
        text = client.get("/_internal/metrics", headers={"Authorization": f"Bearer {token}"}).text
        assert 'work_running{service="backend"} 1' in text
        assert 'domain_calls_total{module="lesson",operation="create",outcome="returned"}' in text
        assert 'work_pending{service="backend"} 0' in text
        assert "private-google-sub" not in text and "private lesson text" not in text and "987654321" not in _metric_descriptors(text)
    assert 'work_running{service="backend"} 0' in client.get("/_internal/metrics", headers={"Authorization": f"Bearer {token}"}).text


def test_ai_known_zero_unknown_coverage_and_reservation(monkeypatch):
    from app.ai import runtime as mod
    from app.ai.runtime import AIRuntime
    from app.ports.model_provider import ModelResult, ModelStatus
    from tests.r03.test_ai_runtime import FakeProvider, Clock, profile, inv
    isolated = ServiceMetrics()
    monkeypatch.setattr(mod, "METRICS", isolated)
    clock = Clock()
    provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, 0, None))
    rt = AIRuntime(provider, {"ma-v1": profile(agent="MA")}, clock, transfer_authorized=lambda _: True)
    call = inv(clock, agent="MA", profile_ref="ma-v1", invocation_id="private-id")
    result = rt.invoke(call)
    assert result.status == "ok"
    text = isolated.exposition()
    assert 'ai_tokens_total{model_profile="ma-v1",direction="input"} 0' in text
    assert 'ai_tokens_total{model_profile="ma-v1",direction="output"}' not in text
    assert 'ai_usage_reports_total{model_profile="ma-v1",direction="output",coverage="unknown"} 1' in text
    assert 'ai_cost_reports_total{model_profile="ma-v1",coverage="unknown"} 1' in text
    assert "ai_cost_estimated_total" not in text and "private-id" not in text
    snapshot = rt.metric_snapshot()
    assert snapshot["ai_inflight"] == 0 and snapshot["ai_reserved_tokens"] > 0
    rt.reconcile("private-id", 4)
    assert rt.metric_snapshot()["ai_reserved_tokens"] == 0


def test_db_query_class_and_error_duration_no_sql(monkeypatch):
    from app.observability import service_metrics as mod
    isolated = ServiceMetrics()
    monkeypatch.setattr(mod, "METRICS", isolated)
    with db_query(sql_class("SELECT private_secret")):
        pass
    with pytest.raises(ConnectionError):
        with db_query("update"):
            raise ConnectionError("database credential")
    text = isolated.exposition()
    assert 'db_query_duration_seconds_count{operation_class="select"} 1' in text
    assert 'db_errors_total{operation_class="update"} 1' in text
    assert "private_secret" not in text and "database credential" not in text


def test_browser_command_unknown_not_confused_with_success_or_urls(monkeypatch):
    from app.adapters.browser import worker_client
    isolated = ServiceMetrics()
    monkeypatch.setattr(worker_client, "METRICS", isolated)
    worker = worker_client.BrowserWorkerClient("http://127.0.0.1:99", "x" * 32, None, None)
    monkeypatch.setattr(worker, "_call_unmeasured", lambda *args, **kwargs: {"effect": "unknown", "url": "https://private.test"})
    assert worker._call("/internal/v1/execute", {"secret": "private"})["effect"] == "unknown"
    worker._call("/internal/v1/test-preview/123/456")
    text = isolated.exposition()
    assert 'browser_commands_total{command_kind="execute",outcome="unknown"} 1' in text
    assert 'browser_commands_total{command_kind="other",outcome="returned"} 1' in text
    assert "123/456" not in text and "private.test" not in text

def test_dispatch_queue_and_wait_histogram_tracks_actual_background_entry():
    from fastapi import BackgroundTasks
    from app.api.works import _dispatch
    from app.observability.service_metrics import METRICS
    import asyncio
    calls = []
    background = BackgroundTasks()
    _dispatch(background, lambda account, work: calls.append((account, work)), 42, 90210)
    assert 'work_pending{service="backend"} 1' in METRICS.exposition()
    assert not calls
    asyncio.run(background())
    assert calls == [(42, 90210)]
    text = METRICS.exposition()
    assert 'work_pending{service="backend"} 0' in text
    assert 'work_wait_seconds_count{service="backend"}' in text
    assert "90210" not in _metric_descriptors(text)

def test_direct_postgres_adapter_counts_actual_connection_and_repository_query(monkeypatch):
    from app.adapters.postgres import uow as adapter
    from app.adapters.postgres.settings import PostgresSettings
    from app.ports.outcome import CommitOutcome
    from app.observability import service_metrics as mod
    isolated = ServiceMetrics()
    monkeypatch.setattr(mod, "METRICS", isolated)
    monkeypatch.setattr(adapter, "METRICS", isolated)

    class Cursor:
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def execute(self, query, params): assert query.startswith("SELECT")
        def fetchall(self): return []

    class Connection:
        closed = False
        broken = False
        def cursor(self, **kwargs): return Cursor()
        def commit(self): pass
        def close(self): self.closed = True

    connection = Connection()
    monkeypatch.setattr(adapter.psycopg, "connect", lambda *args, **kw: connection)
    factory = adapter.PostgresUnitOfWorkFactory(PostgresSettings("dbname=synthetic"))
    with factory() as unit:
        assert 'db_pool_active{pool="direct"} 1' in isolated.exposition()
        assert unit.accounts.get(987) is None
        assert unit.commit() == CommitOutcome.COMMITTED
    text = isolated.exposition()
    assert connection.closed and 'db_pool_active{pool="direct"} 0' in text
    assert 'db_query_duration_seconds_count{operation_class="select"} 1' in text
    assert 'db_query_duration_seconds_count{operation_class="connect"} 1' in text
    assert 'db_query_duration_seconds_count{operation_class="commit"} 1' in text
    assert 'db_pool_capacity_configured{pool="direct"} 0' in text
    assert 'db_pool_capacity{' not in text and "987" not in _metric_descriptors(text)
