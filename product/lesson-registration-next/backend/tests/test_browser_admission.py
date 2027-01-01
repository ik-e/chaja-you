"""Shared browser admission and worker entry-point saturation; no external traffic."""
import threading
import time

import pytest
from fastapi.testclient import TestClient

from app.adapters.browser.admission import BrowserAdmission, AdmissionDeferred
from app.browser_worker import create_browser_worker_app
from app.ports.external import AccessObservation, Tri
from app.services.external import access_decision, AccessDecision, ReadObservation, ObservationStatus
from datetime import datetime, UTC


def wait_for(gate, count):
    deadline = time.monotonic() + 2
    while gate.snapshot()["browser_waiting"] != count:
        assert time.monotonic() < deadline
        time.sleep(.005)


def test_fifo_concurrent_across_account_and_reference_slots():
    gate = BrowserAdmission(2, wait_seconds=2)
    order = []
    release = threading.Event()
    first = threading.Event()

    def run(key, label):
        with gate.slot(key):
            order.append(label)
            if label == "first":
                first.set()
                assert release.wait(2)

    with gate.slot((1, 0)), gate.slot(None):
        a = threading.Thread(target=run, args=((2, 0), "first"))
        b = threading.Thread(target=run, args=((3, 0), "second"))
        a.start()
        wait_for(gate, 1)
        b.start()
        wait_for(gate, 2)
        assert gate.snapshot()["browser_active"] == 2
        with pytest.raises(AdmissionDeferred, match="profile_busy"):
            with gate.slot((1, 0)):
                pytest.fail("same persistent profile was concurrently admitted")
    assert first.wait(2)
    release.set()
    a.join(2); b.join(2)
    assert not a.is_alive() and not b.is_alive()
    assert order == ["first", "second"]
    assert gate.snapshot()["browser_peak_active"] == 2
    assert gate.snapshot()["browser_active"] == 0
    assert gate.snapshot()["browser_waiting"] == 0


def test_timeout_does_not_launch_or_leak_capacity_and_queue_is_bounded():
    gate = BrowserAdmission(1, wait_seconds=.05, max_waiters=1)
    errors = []
    def blocked():
        try:
            with gate.slot((2, 0)):
                pytest.fail("not launched")
        except AdmissionDeferred as exc:
            errors.append(str(exc))
    with gate.slot((1, 0)):
        t=threading.Thread(target=blocked)
        t.start()
        wait_for(gate, 1)
        with pytest.raises(AdmissionDeferred, match="browser_capacity_deferred"):
            with gate.slot((3, 0)):
                pytest.fail("queue full")
        t.join(2)
        assert errors == ["browser_capacity_deferred"]
        assert gate.snapshot()["browser_active"] == 1
    assert gate.snapshot()["browser_waiting"] == 0
    with pytest.raises(RuntimeError):
        with gate.slot((1, 0)):
            raise RuntimeError("synthetic driver startup failure")
    assert gate.snapshot()["browser_active"] == 0
    assert gate.snapshot()["browser_admission_deferred"] == 2


def test_worker_deferred_before_browser_launch_and_health_metrics(tmp_path, monkeypatch):
    import app.adapters.browser.session as session
    monkeypatch.setattr(session, "sync_playwright", lambda: pytest.fail("browser must not launch"))
    token = "fixture-only-browser-worker-token-long"
    app = create_browser_worker_app({"BROWSER_WORKER_TOKEN": token,
                                      "BROWSER_PROFILE_ROOT": str(tmp_path/"profiles")})
    gate = app.state.browser_admission
    assert app.state.viewer.settings.retained_idle_s == 0
    assert app.state.viewer.settings.expire_work_closes
    gate.wait_seconds = .03
    headers={"Authorization": f"Bearer {token}"}
    body={"account_id": 10,"platform_id": 7,"work_record_id": 53,
          "keep_profile": False, "purpose":"READ",
          "target":{"kind":"list","platform_id":7},
          "profile":{"platform_id":7,"origin":"https://kmong.com","account_path":"/my-gigs",
                     "login_form_selector":"css=.login","logged_in_selector":"css=.account"}}
    with TestClient(app) as client, gate.slot((11,0)), gate.slot(None):
        response = client.post("/internal/v1/access",headers=headers,json=body)
        assert response.status_code == 200
        assert response.json()["reason_code"] == "browser_capacity_deferred"
        assert response.json()["permission"] == "unknown"
        metrics=client.get("/internal/v1/health",headers=headers).json()["metrics"]
        assert metrics["browser_active"] == 2
        assert metrics["browser_admission_deferred"] == 1
        assert metrics["browser_waiting"] == 0
    assert not gate.snapshot()["browser_active"]
    assert not app.state.profile_store.exists(10,0)


def test_deferred_not_external_effect_unknown_and_wire_contract_compatible():
    fact = AccessObservation(Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,datetime.now(UTC),
                             "browser_capacity_deferred")
    assert access_decision(fact) is AccessDecision.DEFERRED
    read = ReadObservation(ObservationStatus.BLOCKED, reason_code="browser_capacity_deferred")
    assert read.error["reason_code"] == "profile_busy"
    assert "아직 외부 작업을 시작하지 않았습니다" in read.error["message"]


def test_cancelled_queue_entry_is_reaped_without_late_launch():
    gate = BrowserAdmission(1, wait_seconds=5)
    cancelled = threading.Event()
    observed = []
    def queued():
        try:
            with gate.slot((2,0),cancelled=cancelled):
                observed.append("launched")
        except AdmissionDeferred as exc:
            observed.append(str(exc))
    with gate.slot((1,0)):
        thread=threading.Thread(target=queued)
        thread.start()
        wait_for(gate,1)
        cancelled.set()
        thread.join(1)
        assert observed == ["browser_admission_cancelled"]
        assert gate.snapshot()["browser_waiting"] == 0
    assert gate.snapshot()["browser_active"] == 0
