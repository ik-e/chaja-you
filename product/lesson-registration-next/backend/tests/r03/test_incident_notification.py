import json
import logging

from app.services.incident import Delivery, IncidentClass, notify
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import setup
from tests.r03.test_work_admission import prepped


def test_unknown_external_effect_notifies_once_without_leaking_evidence_or_replaying(caplog):
    harness, client, csrf, account, browser = setup()
    service = harness.app.state.services
    service.write_admission = lambda uow, target, purpose: True
    incidents = []

    def delivery(event):
        incidents.append(event)
        raise TimeoutError("private upstream message https://private.invalid/")

    def execute(command, reference):
        raise TimeoutError("private browser details")

    service.incident_notifier = delivery
    browser.execute = execute
    _, body = prepped(harness, client, csrf, account)
    response = mutate(
        client,
        "POST",
        "/executions",
        csrf,
        json=body,
        headers={"X-Request-ID": "caller-controlled-secret"},
    )
    repeated = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == repeated.status_code == 202
    (event,) = incidents
    assert event.event_class is IncidentClass.EXTERNAL_EFFECT_UNKNOWN
    assert event.work_id == response.json()["data"]["work_id"]
    assert event.record_id is not None
    assert event.request_id == response.headers["X-Request-ID"]
    (log,) = [record for record in caplog.records if record.name == "app.services.incident"]
    payload = json.loads(log.getMessage())
    assert set(payload) == {
        "timestamp",
        "severity",
        "service",
        "event",
        "outcome",
        "safe_error_code",
        "request_id",
        "work_ref",
        "record_ref",
        "duration_ms",
    }
    assert payload["event"] == "external_effect_unknown" and payload["outcome"] == "unknown"
    assert payload["request_id"] == event.request_id and payload["work_ref"] == event.work_id
    assert payload["record_ref"] == event.record_id and payload["timestamp"].endswith("Z")
    assert payload["duration_ms"] >= 0
    assert (
        "private.invalid" not in log.getMessage()
        and "caller-controlled-secret" not in log.getMessage()
    )
    assert "private" not in repr(event)
    result = client.get(response.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "unknown"


def test_logout_viewer_failure_never_becomes_a_logout_failure(caplog):
    harness, client, csrf, account, _ = setup()
    incidents = []

    class Viewer:
        def revoke(self, account_id, work_record_id=None):
            raise ConnectionError()

    services = harness.app.state.services
    services.external_viewer = Viewer()

    def deliver_failure(event):
        incidents.append(event)
        return Delivery.FAILED

    services.incident_notifier = deliver_failure
    response = mutate(client, "DELETE", "/auth/session", csrf)
    assert response.status_code == 200
    (event,) = incidents
    assert event.event_class is IncidentClass.VIEWER_RELEASE_UNKNOWN
    assert event.work_id is None and event.record_id is None
    (record,) = [entry for entry in caplog.records if entry.name == "app.services.incident"]
    payload = json.loads(record.getMessage())
    assert payload["outcome"] == "failed" and payload["safe_error_code"] == "N1_DELIVERY_FAILED"
    assert payload["request_id"] == response.headers["X-Request-ID"]
    assert "work_ref" not in payload and "record_ref" not in payload


def test_notifier_cannot_recursively_emit_another_incident(caplog):
    harness, *_ = setup()
    services = harness.app.state.services
    received = []

    def deliver(event):
        received.append(event)
        assert notify(services, IncidentClass.WORK_RECORD_UNCONFIRMED) is Delivery.UNKNOWN
        return Delivery.CONFIRMED

    services.incident_notifier = deliver
    with caplog.at_level(logging.INFO, logger="app.services.incident"):
        delivery = notify(services, IncidentClass.WORK_RECORD_UNCONFIRMED)
    assert delivery is Delivery.CONFIRMED
    assert len(received) == 1 and received[0].request_id is None
    (record,) = [entry for entry in caplog.records if entry.name == "app.services.incident"]
    data = json.loads(record.getMessage())
    assert data["outcome"] == "confirmed" and "request_id" not in data


def test_transport_connection_loss_has_unknown_delivery_and_logger_failure_isolated(monkeypatch):
    harness, client, csrf, account, _ = setup()
    services = harness.app.state.services

    def deliver(event):
        raise ConnectionError("connection may have been lost after delivery")

    services.incident_notifier = deliver
    assert notify(services, IncidentClass.BROWSER_RELEASE_UNKNOWN) is Delivery.UNKNOWN

    class Viewer:
        def revoke(self, account_id, work_record_id=None):
            raise ConnectionError()

    def broken_log(*args, **kwargs):
        raise OSError("local log destination unavailable")

    services.external_viewer = Viewer()
    monkeypatch.setattr("app.services.incident.logger.log", broken_log)
    response = mutate(client, "DELETE", "/auth/session", csrf)
    assert response.status_code == 200
    conforms("A04", response)
