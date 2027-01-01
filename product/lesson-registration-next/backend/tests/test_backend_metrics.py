from app.observability.metrics import HttpMetrics
from tests.r03.support import Harness


def test_http_metrics_use_bounded_template_method_and_status_labels():
    metrics = HttpMetrics()
    metrics.start()
    metrics.finish("/lessons/{lesson_id}", "GET", 404, 0.2)
    text = metrics.exposition()
    assert 'http_requests_total{route="/lessons/{lesson_id}",method="GET",status_class="4xx"} 1' in text
    assert 'http_request_duration_seconds_bucket{route="/lessons/{lesson_id}",method="GET",le="0.25"} 1' in text
    assert "http_inflight_requests{service=\"backend\"} 0" in text
    assert "lesson_id_value" not in text


def test_metrics_endpoint_requires_configured_bearer_and_is_not_in_openapi():
    token = "test-metrics-token-" + "x" * 32
    h = Harness(env={"METRICS_BEARER_TOKEN": token})
    client = h.client
    assert client.get("/_internal/metrics").status_code == 404
    assert client.get("/_internal/metrics", headers={"Authorization": "Bearer wrong"}).status_code == 404
    response = client.get("/_internal/metrics", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "/_internal/metrics" not in client.get("/openapi.json").text


def test_metrics_endpoint_is_disabled_without_token():
    h = Harness()
    assert h.client.get("/_internal/metrics", headers={"Authorization": "Bearer " + "x" * 40}).status_code == 404


def test_metrics_bearer_can_be_loaded_from_a_file(tmp_path):
    token = "file-metrics-token-" + "x" * 32
    path = tmp_path / "metrics-token"
    path.write_text(token + "\n", encoding="utf-8")
    h = Harness(env={"METRICS_BEARER_TOKEN_FILE": str(path)})
    response = h.client.get("/_internal/metrics", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200


def test_metrics_recording_failure_does_not_change_business_response(monkeypatch):
    from app.observability.metrics import HTTP_METRICS

    h = Harness()
    before = int(next(line.split()[-1] for line in HTTP_METRICS.exposition().splitlines()
                      if line.startswith("telemetry_failures_total ")))

    def fail(*args):
        raise RuntimeError("telemetry offline")

    monkeypatch.setattr(HTTP_METRICS, "finish", fail)
    response = h.client.get("/health")
    assert response.status_code == 200 and response.json()["status"] == "bootstrap"
    after = int(next(line.split()[-1] for line in HTTP_METRICS.exposition().splitlines()
                     if line.startswith("telemetry_failures_total ")))
    assert after == before + 1


def test_security_count_is_bounded_and_latency_buckets_include_slo():
    metrics = HttpMetrics()
    for status in (401, 403, 429, 404, 500):
        metrics.start()
        metrics.finish("/account", "GET", status, 2.1)
    text = metrics.exposition()
    for status in (401, 403, 429):
        assert f'http_security_responses_total{{route="/account",status_code="{status}"}} 1' in text
    assert 'status_code="404"' not in text and 'status_code="500"' not in text
    assert 'http_request_duration_seconds_bucket{route="/account",method="GET",le="2"} 0' in text
    assert 'http_request_duration_seconds_bucket{route="/account",method="GET",le="2.5"} 5' in text
