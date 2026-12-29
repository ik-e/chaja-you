"""Any adapter exception is an unknown outcome at the R03 boundary, never a stuck work or a leaked message."""

import pytest

from app.ports.types import OperationType
from app.services.change_work import ChangeWorkService
from app.services.incident import IncidentClass
from app.services.read_work import ReadWorkService
from tests.r03.support import mutate
from tests.r03.test_external_read import URL, database_clock, setup  # noqa: F401 (autouse fixture)
from tests.r03.test_import_execution import listed_import
from tests.r03.test_work_admission import prepped

SECRET = "cookie=s3cr3t-session"


class AdapterCrash(RuntimeError):
    pass


def failing(error):
    def call(*args, **kwargs):
        raise error

    return call


def run_w03(method, error):
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    incidents = []
    services.incident_notifier = incidents.append
    setattr(browser, method, failing(error))
    _, body = prepped(harness, owner, csrf, account)
    worker = ChangeWorkService(services, True)
    work_id, _ = worker.accept_execution(
        account, "adapter-failure", body["preparation_id"], [(body["targets"][0]["lesson_id"], 1)]
    )
    worker.run(account, work_id)
    return harness, owner.get(f"/works/{work_id}"), incidents


def run_w02(method, error):
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    incidents = []
    services.incident_notifier = incidents.append
    setattr(browser, method, failing(error))
    worker = ReadWorkService(services, True)
    work_id = worker.accept(account, "adapter-failure", [(1, None)])
    worker.run(account, work_id)
    return harness, owner.get(f"/works/{work_id}"), incidents


def run_i01(method, error):
    harness, client, csrf, account, browser, source = listed_import()
    harness.app.state.services.import_projector = lambda target, fields, snapshot: None
    incidents = []
    harness.app.state.services.incident_notifier = incidents.append
    setattr(browser, method, failing(error))
    body = {"work_id": source, "targets": [{"platform_id": 1, "url": URL, "lesson_id": None}]}
    accepted = mutate(client, "POST", "/imports", csrf, json=body)
    assert accepted.status_code == 202, accepted.text
    return harness, client.get(accepted.headers["location"]), incidents


def results(response):
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    return data["status"], [
        {k: v for k, v in r.items() if k not in ("work_id", "lesson_id")} for r in data["results"]
    ]


CASES = [
    (run_w03, "observe_access"),
    (run_w03, "execute"),
    (run_w02, "observe_access"),
    (run_w02, "observe"),
    (run_i01, "observe_access"),
    (run_i01, "observe"),
]


@pytest.mark.parametrize(("flow", "method"), CASES)
def test_unexpected_adapter_exception_ends_like_a_lost_connection(flow, method):
    _, expected, expected_incidents = flow(method, ConnectionError("lost"))
    harness, actual, incidents = flow(method, AdapterCrash(SECRET))

    assert results(actual) == results(expected)
    assert [i.event_class for i in incidents] == [i.event_class for i in expected_incidents]
    assert SECRET not in repr([row.data for row in harness.db.operations.rows])


def test_unexpected_exception_after_the_claim_is_reported_as_unknown_effect_with_the_claim():
    harness, response, incidents = run_w03("execute", AdapterCrash(SECRET))
    (claim,) = [
        row
        for row in harness.db.operations.rows
        if row.type is OperationType.TASK and row.data.get("execution_claim")
    ]
    assert results(response)[1][0]["external_effect"] == "unknown"
    assert (IncidentClass.EXTERNAL_EFFECT_UNKNOWN, claim.id) in [
        (i.event_class, i.record_id) for i in incidents
    ]


@pytest.mark.parametrize("error", [ConnectionError("lost"), AdapterCrash(SECRET)])
def test_profile_release_failure_is_recorded_as_unknown_cleanup(error):
    class Profiles:
        def release_work_resources(self, work_id):
            raise error

    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.external_profiles = Profiles()
    worker = ReadWorkService(services, True)
    work_id = worker.accept(account, "release-failure", [(1, None)])
    worker.run(account, work_id)

    assert results(owner.get(f"/works/{work_id}"))[0] == "ended"
    (task,) = harness.db.operations.find_by_first_ref(
        work_id, OperationType.TASK, "CLEANUP_RESOURCES"
    )
    (end,) = harness.db.operations.find_by_first_ref(task.id, OperationType.END)
    assert end.data["outcome"] == "UNKNOWN"
    assert SECRET not in repr([row.data for row in harness.db.operations.rows])
