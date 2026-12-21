from app.services.incident import Delivery, IncidentClass
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import database_clock, setup
from tests.r03.test_work_admission import prepped


def test_unknown_external_effect_notifies_once_without_leaking_evidence_or_replaying():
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
    response = mutate(client, "POST", "/executions", csrf, json=body)
    repeated = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == repeated.status_code == 202
    event, = incidents
    assert event.event_class is IncidentClass.EXTERNAL_EFFECT_UNKNOWN
    assert event.work_id == response.json()["data"]["work_id"]
    assert event.record_id is not None
    assert "private" not in repr(event)
    result = client.get(response.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "unknown"


def test_logout_viewer_failure_never_becomes_a_logout_failure():
    harness, client, csrf, account, _ = setup()
    incidents = []

    class Viewer:
        def revoke(self, account_id, work_record_id=None):
            raise ConnectionError()

    services = harness.app.state.services
    services.external_viewer = Viewer()

    def notify(event):
        incidents.append(event)
        return Delivery.FAILED

    services.incident_notifier = notify
    response = mutate(client, "DELETE", "/auth/session", csrf)
    assert response.status_code == 200
    event, = incidents
    assert event.event_class is IncidentClass.VIEWER_RELEASE_UNKNOWN
    assert event.work_id is None and event.record_id is None
