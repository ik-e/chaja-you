"""Local Mule READ-only worker readiness is distinct from write activation."""
import pytest
from fastapi.testclient import TestClient
from app.config import load_settings
from app.main import compose_browser_services, create_app
from app.services.container import Services
from tests.r03.fakes import InMemoryDatabase
from tests.r03.support import ENV, FakeGoogle

BASE = {
    **ENV, "TRUSTED_ORIGINS": "http://127.0.0.1:15176",
    "COOKIE_SECURE": "false",
    "BROWSER_WORKER_URL": "http://worker:8100",
    "BROWSER_WORKER_TOKEN": "x" * 48,
    "EXTERNAL_EXECUTION_ENABLED": "true",
    "CHAJAYOU_DEPLOYMENT_ENV": "local",
    "CHAJAYOU_TEST_PREVIEW_ENABLED": "true",
    "CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED": "true",
    "BROWSER_EXTERNAL_WRITES_ENABLED": "false",
}
def services():
    return Services(uow_factory=InMemoryDatabase(), google_verifier=FakeGoogle())

class FakeWorker:
    def __init__(self, *a):
        self.read_only = True
        self.calls = []
    def check_ready(self, require_writes=False):
        self.calls.append(("normal", require_writes))
        return not require_writes or not self.read_only
    def check_read_only_ready(self):
        self.calls.append(("readonly", True))
        return self.read_only

def test_local_read_only_worker_both_start_and_ready_and_no_write(monkeypatch):
    monkeypatch.setattr("app.adapters.browser.worker_client.BrowserWorkerClient", FakeWorker)
    s = services()
    settings = load_settings(BASE)
    compose_browser_services(s, BASE, settings)
    assert s.browser_read_only_workbench
    assert s.write_admission(None,None,None) is False
    assert s.browser_worker_client.calls == [("readonly",True)]
    app = create_app(settings, s)
    with TestClient(app, base_url=BASE["TRUSTED_ORIGINS"]) as client:
        assert client.get("/ready").status_code == 200
        s.browser_worker_client.read_only = False
        assert client.get("/ready").status_code == 503

@pytest.mark.parametrize("extra", [
    {"BROWSER_EXTERNAL_WRITES_ENABLED":"true"},
    {"BROWSER_EXTERNAL_WRITE_HOSTS":"www.mule.co.kr"},
])
def test_mixed_local_write_configuration_rejected(monkeypatch,extra):
    monkeypatch.setattr("app.adapters.browser.worker_client.BrowserWorkerClient", FakeWorker)
    env={**BASE,**extra}
    with pytest.raises(ValueError,match="cannot enable writes"):
        compose_browser_services(services(), env, load_settings(env))

def test_production_or_non_mule_needs_worker_write_ready(monkeypatch):
    monkeypatch.setattr("app.adapters.browser.worker_client.BrowserWorkerClient", FakeWorker)
    env={**BASE, "CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED":"false"}
    with pytest.raises(ValueError, match="browser worker is not ready"):
        compose_browser_services(services(),env,load_settings(env))
