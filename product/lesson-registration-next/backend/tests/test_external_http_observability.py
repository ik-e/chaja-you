from copy import deepcopy
from types import SimpleNamespace
import json
import os

import pytest
from fastapi.testclient import TestClient

from app.adapters.browser.worker_client import BrowserWorkerClient
from app.adapters.platform_seed import load_read_roles
from app.browser_worker import create_browser_worker_app
from app.observability.external_http import (
    ExternalHttpMetrics, REQUEST, RESPONSE, FAILURE, validated_counters,
)
from tests.r03.support import Harness


def _req(url, resource="document", failure=None):
    return SimpleNamespace(url=url, resource_type=resource, failure=failure)


def _row(snapshot, metric, platform, dest="primary", resource="document", source="browser", detail=""):
    return next(row[-1] for row in snapshot["rows"] if row[:-1] == [metric, platform, dest, resource, source, detail])


class FakeContext:
    def __init__(self):
        self.handlers = {}

    def on(self, event, callback):
        assert event not in self.handlers
        self.handlers[event] = callback

    def emit(self, event, value):
        self.handlers[event](value)


def test_observed_http_counts_status_dependency_failures_and_privacy():
    collector = ExternalHttpMetrics(load_read_roles())
    context = FakeContext()
    collector.install(context)
    for url, status in [("https://hiphopplaya.com/private?secret=123", 429), ("https://hiphople.com/private", 403)]:
        request = _req(url)
        context.emit("request", request)
        context.emit("response", SimpleNamespace(request=request, status=status, headers={"set-cookie": "secret-cookie"}))
    for url, failure in [("https://kid.kmong.com/auth?secret=456", "net::ERR_BLOCKED_BY_CLIENT"), ("https://not-a-platform.test/secret", "net::ERR_NAME_NOT_RESOLVED")]:
        request = _req(url, "script", failure)
        context.emit("request", request)
        context.emit("requestfailed", request)
    context.emit("request", _req("data:text/plain,secret"))
    req = _req("https://prompie.com/approved")
    collector.request(req, "reference")
    collector.response(req, 302, "reference")
    collector.direct_request("https://static.cdn.kmong.com/private?secret=99", "image")
    collector.direct_response("https://static.cdn.kmong.com/private?secret=99", "image", 200)
    collector.request(req, "recovery")
    collector.response(req, 302, "recovery")
    snapshot = collector.snapshot()
    assert _row(snapshot, REQUEST, "hiphopplaya") == 1
    assert _row(snapshot, RESPONSE, "hiphopplaya", detail="429") == 1
    assert _row(snapshot, RESPONSE, "hiphople", detail="403") == 1
    assert _row(snapshot, FAILURE, "kmong", "dependency", "subresource", detail="blocked_by_client") == 1
    assert _row(snapshot, FAILURE, "other", "other", "subresource", detail="other") == 1
    assert _row(snapshot, REQUEST, "other", "other", "document") == 0
    assert _row(snapshot, RESPONSE, "prompie", source="reference", detail="302") == 1
    assert _row(snapshot, RESPONSE, "kmong", "dependency", "subresource", "direct", "200") == 1
    assert _row(snapshot, RESPONSE, "prompie", source="recovery", detail="302") == 1
    assert _row(snapshot, REQUEST, "mule") == 0
    assert "secret" not in json.dumps(snapshot) and "not-a-platform" not in json.dumps(snapshot)
    assert validated_counters(snapshot) is not None


@pytest.mark.parametrize("mutate", [
    lambda s: s["rows"][0].__setitem__(1, "private.example"),
    lambda s: s["rows"][0].__setitem__(0, "arbitrary_metric"),
    lambda s: s["rows"][0].__setitem__(-1, True),
    lambda s: s["rows"][0].__setitem__(5, "private"),
    lambda s: s["rows"].append(s["rows"][0]),
    lambda s: s.__setitem__("errors", -1),
])
def test_invalid_worker_data_omitted(mutate):
    data = ExternalHttpMetrics(load_read_roles()).snapshot()
    mutate(data)
    assert validated_counters(data) is None


def test_telemetry_errors_never_change_browsing():
    collector = ExternalHttpMetrics(load_read_roles())
    context = FakeContext()
    collector.install(context)
    context.emit("request", object())
    collector.request(object(), "reference")
    assert collector.snapshot()["errors"] == 2
    collector.request(_req("https://kmong.com/anything"))
    assert _row(collector.snapshot(), REQUEST, "kmong") == 1


def test_worker_authenticated_optional_snapshot_and_existing_health(tmp_path):
    token = "worker-test-" + "x" * 32
    app = create_browser_worker_app({"BROWSER_WORKER_TOKEN": token, "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles")})
    h = {"Authorization": f"Bearer {token}"}
    request = _req("https://hiphopplaya.com/anything")
    app.state.external_http_metrics.request(request)
    app.state.external_http_metrics.response(request, 429)
    with TestClient(app) as client:
        assert client.get("/internal/v1/health?external_http=true").status_code == 404
        assert "external_http_metrics" not in client.get("/internal/v1/health", headers=h).json()
        data = client.get("/internal/v1/health?external_http=true", headers=h).json()["external_http_metrics"]
        assert _row(data, RESPONSE, "hiphopplaya", detail="429") == 1


def test_private_api_metrics_scrape_counters_not_double_counted_and_loss_visible(monkeypatch):
    token = "metrics-test-" + "x" * 32
    harness = Harness(env={"METRICS_BEARER_TOKEN": token})
    h = {"Authorization": f"Bearer {token}"}
    worker = BrowserWorkerClient("http://127.0.0.1:99", "x" * 32, None, None)
    collector = ExternalHttpMetrics(load_read_roles())
    req = _req("https://hiphopplaya.com/private?secret=123")
    collector.request(req)
    collector.response(req, 429)
    calls = []
    state = {"ready": True, "metrics": {"browser_active": 1}, "external_http_metrics": collector.snapshot()}
    def get(path, *args, **kwargs):
        calls.append(path)
        return deepcopy(state)
    monkeypatch.setattr(worker, "_call_unmeasured", get)
    harness.app.state.services.browser_worker_client = worker
    expected = (RESPONSE + '{platform="hiphopplaya",destination="primary",resource="document",source="browser",status_code="429"} 1')
    with TestClient(harness.app) as client:
        assert client.get("/_internal/metrics").status_code == 404
        for _ in range(2):
            text = client.get("/_internal/metrics", headers=h).text
            assert expected in text
            assert f"# TYPE {RESPONSE} counter" in text
            assert 'browser_external_http_observation_up{service="backend"} 1' in text
            assert 'browser_active{service="backend"} 1' in text
            assert "secret" not in text
        assert calls == ["/internal/v1/health?external_http=true"] * 2
        del state["external_http_metrics"]
        text = client.get("/_internal/metrics", headers=h).text
        assert 'browser_external_http_observation_up{service="backend"} 0' in text
        assert RESPONSE not in text and 'browser_active{service="backend"} 1' in text


def test_real_chromium_passive_events_on_synthetic_platform_responses():
    # Never contact a platform: intercept all URLs; Chromium produces real events
    # from local fulfills and route aborts, which are synthetic response evidence.
    from playwright.sync_api import sync_playwright, Error
    collector = ExternalHttpMetrics(load_read_roles())
    with sync_playwright() as pw:
        executable = os.environ.get("BROWSER_EXECUTABLE_PATH")
        try:
            browser = pw.chromium.launch(executable_path=executable, headless=True)
        except Error as exc:
            if "Executable doesn't exist" in str(exc):
                pytest.skip("Chromium not installed")
            raise
        try:
            context = browser.new_context(service_workers="block")
            collector.install(context)
            def guard(route):
                host = route.request.url.split("/")[2]
                if route.request.url.endswith("/blocked"):
                    route.abort("blockedbyclient")
                else:
                    route.fulfill(status=429 if host == "hiphopplaya.com" else 403, body="synthetic")
            context.route("**/*", guard)
            page = context.new_page()
            page.goto("https://hiphopplaya.com/test")
            page.goto("https://hiphople.com/test")
            with pytest.raises(Error):
                page.goto("https://hiphople.com/blocked")
            # get the queued requestfailed event before closing.
            page.wait_for_timeout(100)
            snap = collector.snapshot()
            assert _row(snap, RESPONSE, "hiphopplaya", detail="429") == 1
            assert _row(snap, RESPONSE, "hiphople", detail="403") == 1
            assert _row(snap, REQUEST, "hiphople") == 2
            assert _row(snap, FAILURE, "hiphople", detail="blocked_by_client") == 1
            context.close()
        finally:
            browser.close()
