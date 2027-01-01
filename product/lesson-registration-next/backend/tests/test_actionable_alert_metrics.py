from datetime import UTC, datetime
from types import SimpleNamespace

from app.ai.openai_budget import OpenAICostBudget
from app.observability import service_metrics as sm
from app.services import incident as incidents


def test_queue_age_is_pending_only_and_no_identifiers(monkeypatch):
    now = [10.0]
    monkeypatch.setattr(sm, "monotonic", lambda: now[0])
    m = sm.ServiceMetrics()
    a = m.dispatch_queued()
    now[0] = 20
    b = m.dispatch_queued()
    now[0] = 100
    assert 'work_pending_oldest_seconds{service="backend"} 90' in m.exposition()
    m.dispatch_finished(a, measure=True)
    assert 'work_pending_oldest_seconds{service="backend"} 80' in m.exposition()
    m.dispatch_finished(b, measure=False)  # registration failed, do not measure completion
    assert 'work_pending_oldest_seconds{service="backend"} 0' in m.exposition()
    assert 'work_wait_seconds_count{service="backend"} 1' in m.exposition()
    assert "object at" not in m.exposition()


def test_incident_counter_counts_class_not_private_identity(monkeypatch):
    m = sm.ServiceMetrics()
    monkeypatch.setattr(incidents, "METRICS", m)
    svc = SimpleNamespace(clock=lambda: datetime.now(UTC), incident_notifier=None)
    assert incidents.notify(svc, incidents.IncidentClass.EXTERNAL_EFFECT_UNKNOWN,
                            work_id=918273, record_id=921738) is incidents.Delivery.UNKNOWN
    text = m.exposition()
    assert 'service_incidents_total{event="external_effect_unknown"} 1' in text
    assert "918273" not in text and "921738" not in text


def test_budget_snapshot_read_only_and_missing_coverage(tmp_path):
    path = tmp_path / "cost.sqlite3"
    budget = OpenAICostBudget(path, model="gpt-6-luna")
    snap = budget.metric_snapshot()
    assert snap == {"ai_development_budget_observation_up": 1,
                    "ai_development_budget_cutoff_usd": 18,
                    "ai_development_budget_limit_usd": 20,
                    "ai_development_budget_committed_or_reserved_usd": 0,
                    "ai_development_budget_reconciliation_required": 0}
    budget._reserve(100)
    assert budget.metric_snapshot()["ai_development_budget_committed_or_reserved_usd"] > 0
    # Normal in-flight reservation is not a reconciliation stop flag.
    assert budget.metric_snapshot()["ai_development_budget_reconciliation_required"] == 0
    budget._stop("2020-01", "synthetic")
    assert budget.metric_snapshot()["ai_development_budget_reconciliation_required"] == 1
    path.rename(tmp_path / "moved.sqlite3")
    assert budget.metric_snapshot() == {"ai_development_budget_observation_up": 0}
    assert not path.exists()
