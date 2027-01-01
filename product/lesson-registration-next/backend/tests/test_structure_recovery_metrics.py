from types import SimpleNamespace

from app.ports.external import EffectState
from app.services.operations import recovery_execution as r
from app.services.operations.structure_recovery import Admission
from app.observability.service_metrics import ServiceMetrics


def test_singleflight_metrics_leader_and_follower_are_not_job_success(monkeypatch):
    metrics = ServiceMetrics()
    monkeypatch.setattr(r, "METRICS", metrics)
    command = SimpleNamespace(claim_record_id=1)
    broker = SimpleNamespace(is_active=lambda: True, unknown=False)
    monkeypatch.setattr(r.structure_recovery, "admit", lambda *_: Admission("leader", 2))
    monkeypatch.setattr(r.structure_recovery, "finish", lambda *_a, **_kw: True)
    monkeypatch.setattr(r, "verify_effect", lambda *_: EffectState.CONFIRMED)
    assert r._singleflight_native(None, "private-key", command, broker,
                                  lambda: "leader-effect", lambda: "hold", lambda: "execute") == "leader-effect"
    monkeypatch.setattr(r.structure_recovery, "admit", lambda *_: Admission("pending", 2))
    monkeypatch.setattr(r.structure_recovery, "wait_for_resolution", lambda *_a, **_kw: Admission("verified", 2))
    monkeypatch.setattr(r, "_bind_verified_native", lambda _: True)
    assert r._singleflight_native(None, "private-key", command, broker,
                                  lambda: "leader-effect", lambda: "hold", lambda: "execute") == "execute"
    text = metrics.exposition()
    for event in ("leader", "leader_verified", "follower_wait", "follower_verified", "reuse_own_binding_verified"):
        assert f'structure_recovery_events_total{{event="{event}"}} 1' in text
    assert "private-key" not in text
    assert 'event="leader_verified"} 2' not in text


def test_singleflight_unknown_preserves_hold_and_no_fabricated_success(monkeypatch):
    metrics = ServiceMetrics()
    monkeypatch.setattr(r, "METRICS", metrics)
    command = SimpleNamespace(claim_record_id=1)
    broker = SimpleNamespace(is_active=lambda: True, unknown=False)
    monkeypatch.setattr(r.structure_recovery, "admit", lambda *_: Admission("hold"))
    assert r._singleflight_native(None, "private-key", command, broker,
                                  lambda: "unexpected", lambda: "hold", lambda: "unexpected") == "hold"
    text = metrics.exposition()
    assert 'structure_recovery_events_total{event="admission_hold"} 1' in text
    assert "leader_verified" not in text
