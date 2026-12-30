from dataclasses import replace
from uuid import uuid4

import pytest

from app.ports.external import (
    AccessObservation, AttemptEvidence, EffectState, FieldState, ObservationEvidence, ObservationScope,
    ObservationStatus, ObservedField, Tri, WriteCommand,
)
from app.ports.types import ExternalDetail, LessonRow, LinkedDetail, OperationType, Purpose
from app.services.external import AccessDecision, access_decision, aggregate_read, verify_effect, verify_read
from app.services.reference.service import SupportFacts, SupportPolicy
from tests.r03.support import Harness, NOW, conforms, mutate

URL = "https://platform.invalid/lessons/1"


@pytest.fixture(autouse=True)
def database_clock(monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)



class ReadSupport(SupportPolicy):
    def facts(self, anchor, row, purpose, target=None):
        return SupportFacts("supported", None)


class Browser:
    def __init__(self):
        self.probes = []
        self.reads = []
        self.login_required = False
        self.items = []

    def observe_access(self, account_id, target, purpose, work_record_id):
        self.probes.append((account_id, target, purpose, work_record_id))
        if self.login_required:
            return AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, NOW)
        return AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.YES, NOW)

    def observe_access_existing(self, account_id, target, purpose, work_record_id):
        return self.observe_access(account_id, target, purpose, work_record_id)

    def observe(self, account_id, target, scope, reference, work_record_id):
        self.reads.append((account_id, target, scope, reference, work_record_id))
        return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, items=self.items, observed_at=NOW)

    def observe_existing(self, account_id, target, scope, reference, work_record_id):
        return self.observe(account_id, target, scope, reference, work_record_id)


def setup(browser=None, enabled=True, env=None, **services):
    browser = browser or Browser()
    harness = Harness(env={"EXTERNAL_EXECUTION_ENABLED": str(enabled).lower(), **(env or {})},
                      external_access=browser, external_commands=browser, support_policy=ReadSupport(), **services)
    client, csrf, account = harness.sign_in()
    harness.db.platforms.seed("Test", "https://platform.invalid", {"version": 1})
    return harness, client, csrf, account, browser


def accept(client, csrf, targets=None):
    return mutate(client, "POST", "/external-targets/observe", csrf,
                  json={"targets": targets if targets is not None else [{"platform_id": 1}]})


def records(harness, account, work_id):
    repo = harness.db.operations
    representative, = repo.find_by_first_ref(work_id, OperationType.TASK, "EXTERNAL_WORK")
    response, = repo.find_by_first_ref(work_id, OperationType.RESPONSE)
    end, = repo.find_by_first_ref(representative.id, OperationType.END)
    goals = repo.find_by_first_ref(work_id, OperationType.TASK, "EXTERNAL_GOAL")
    assert all(r.account_id == account for r in (representative, response, end, *goals))
    return end, [repo.find_by_first_ref(goal.id, OperationType.END)[0] for goal in goals]


@pytest.mark.parametrize(("facts", "expected"), [
    ((Tri.NO, Tri.UNKNOWN, Tri.YES, Tri.YES), AccessDecision.AVAILABLE),
    ((Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN), AccessDecision.INTERACTION_REQUIRED),
    ((Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN), AccessDecision.UNKNOWN),
    ((Tri.NO, Tri.YES, Tri.NO, Tri.YES), AccessDecision.DENIED),
    ((Tri.UNKNOWN, Tri.YES, Tri.YES, Tri.YES), AccessDecision.UNKNOWN),
])
def test_d8_requires_verified_identity_and_permission(facts, expected):
    assert access_decision(AccessObservation(*facts, NOW)) is expected


def test_d7_effect_needs_same_claim_and_exact_approved_scope():
    command = WriteCommand(3, 2, 1, LinkedDetail(1, uuid4(), URL), Purpose.UPDATE, 1,
                           expected_effects=("UPDATE",))
    attempt = AttemptEvidence(EffectState.CONFIRMED, 3, URL, ("UPDATE",))
    assert verify_effect(command, attempt) is EffectState.CONFIRMED
    assert verify_effect(command, replace(attempt, claim_record_id=4)) is EffectState.UNKNOWN
    assert verify_effect(command, replace(attempt, url=URL + "0")) is EffectState.UNKNOWN
    assert verify_effect(command, replace(attempt, effects=("CREATE",))) is EffectState.UNKNOWN


@pytest.mark.parametrize(("form_field", "prefix", "fields"), [
    ("kmong_form", "KMONG-", {"KMONG-P07-F01": "Lesson"}),
    ("prompie_form", "PROMPIE-", {"PROMPIE-P18-F01": "Lesson", "PROMPIE-P18-F11": ["Step 1", "Step 2"],
                                    "PROMPIE-P18-F12": ["Text 1", "Text 2"]}),
    ("soomgo_form", "SOOMGO-", {"SOOMGO-P06.1-F01": "Activity"}),
])
def test_structured_detail_fields_survive_common_projection_with_identity_and_time(form_field, prefix, fields):
    target=ExternalDetail(1,"https://platform.invalid/item/1")
    evidence=ObservationEvidence(target,ObservationScope.DETAIL,ObservationStatus.CONFIRMED,
        items=({"url":target.url,"title":"Observed"},),
        fields=(ObservedField(form_field,FieldState.PRESENT,
                    ({**{k: {"state":"present","value":v} for k,v in fields.items()},
                      "KMONG-UNKNOWN":{"state":"unknown"}} if form_field=="kmong_form" else fields),"browser:1:"+"a"*24),
                ObservedField("registration_status",FieldState.PRESENT,"profile_exists"),
                *(ObservedField(k,FieldState.NOT_APPLICABLE) for k in ("exposure_status","review","student_requests"))),
        observed_at=NOW)
    projected=verify_read(target,ObservationScope.DETAIL,evidence,{})
    assert projected.status is ObservationStatus.CONFIRMED
    item=projected.items[0]
    assert item["url"]==target.url and item["platform_fields"]
    values={row["field_id"]:row for row in item["platform_fields"]}
    assert set(values)==set(fields)
    assert all(row["observed_at"]==NOW.isoformat() for row in values.values())
    assert values[next(iter(fields))]["value"]==fields[next(iter(fields))]
@pytest.mark.parametrize(("states", "expected"), [
    ([], "confirmed"), (["confirmed", "not_found"], "confirmed"),
    (["blocked", "blocked"], "blocked"), (["unknown"], "unknown"), (["auth_required"], "auth_required"),
    (["confirmed", "unknown"], "partial"), (["partial"], "partial"),
])
def test_w02_aggregate(states, expected):
    assert aggregate_read(map(ObservationStatus, states)).value == expected


def test_w02_commits_acceptance_before_first_adapter_call_and_allows_explicit_new_read():
    harness, client, csrf, account, browser = setup()
    real_probe = browser.observe_access

    def probe(owner, target, purpose, work):
        repo = harness.db.operations
        assert repo.get(work).action == "W02"
        assert len(repo.find_by_first_ref(work, OperationType.RESPONSE)) == 1
        assert len(repo.find_by_first_ref(work, OperationType.TASK, "EXTERNAL_WORK")) == 1
        assert len(repo.find_by_first_ref(work, OperationType.TASK, "EXTERNAL_GOAL")) == 1
        return real_probe(owner, target, purpose, work)

    browser.observe_access = probe
    harness.db.commit_script = ["unknown_applied", "unknown_applied", "unknown_applied"]
    first = accept(client, csrf)
    second = accept(client, csrf)
    assert first.status_code == second.status_code == 202
    conforms("W02", first)
    work_id = first.json()["data"]["work_id"]
    assert first.headers["location"] == f"/works/{work_id}"
    assert work_id != second.json()["data"]["work_id"]
    end, goals = records(harness, account, work_id)
    assert end.data["result"]["read_status"] == "confirmed"
    assert goals[0].data["result"]["result"] == {"platform_id": 1, "read_status": "confirmed", "items": []}
    assert len(browser.reads) == 2


def test_w02_lost_acceptance_never_dispatches_and_disabled_read_remains_blocked():
    harness, client, csrf, account, browser = setup(enabled=False)
    harness.db.commit_script = ["unknown_lost"]
    assert accept(client, csrf).status_code == 503
    assert not browser.probes
    assert not harness.db.operations.find_requests(account, "W02", {})
    response = accept(client, csrf)
    assert response.status_code == 202
    end, _ = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "blocked"
    assert not browser.probes


def test_w02_auth_required_does_not_read_or_persist_login_details():
    browser = Browser()
    browser.login_required = True
    harness, client, csrf, account, _ = setup(browser)
    response = accept(client, csrf)
    assert response.status_code == 202
    end, goals = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "auth_required"
    assert goals[0].data["errors"][0]["code"] == "EXTERNAL_AUTH_REQUIRED"
    assert not browser.reads


@pytest.mark.parametrize(("facts", "expected"), [
    ((Tri.NO, Tri.YES, Tri.NO, Tri.YES), "blocked"),
    ((Tri.UNKNOWN, Tri.YES, Tri.YES, Tri.YES), "unknown"),
])
def test_w02_denied_or_unknown_access_never_dispatches_read(facts, expected):
    browser = Browser()
    browser.observe_access = lambda *_: AccessObservation(*facts, NOW)
    harness, client, csrf, account, _ = setup(browser)

    response = accept(client, csrf)

    assert response.status_code == 202
    end, goals = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == expected
    assert goals[0].data["result"]["read_status"] == expected
    assert not browser.reads


def test_w02_owned_lesson_without_exact_external_link_is_blocked_without_probe():
    harness, client, csrf, account, browser = setup()
    lesson_id = uuid4()
    harness.db.lessons.insert(LessonRow(lesson_id, 1, account, None, None, [], [], NOW, NOW, None))

    response = accept(client, csrf, [{"platform_id": 1, "lesson_id": str(lesson_id)}])

    assert response.status_code == 202
    end, goals = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "blocked"
    assert goals[0].data["result"]["read_status"] == "blocked"
    assert not browser.probes and not browser.reads


@pytest.mark.parametrize("failure_at", ("access", "read"))
def test_w02_adapter_failure_is_recorded_unknown_and_work_is_closed(failure_at):
    browser = Browser()
    if failure_at == "access":
        browser.observe_access = lambda *_: (_ for _ in ()).throw(TimeoutError("probe timed out"))
    else:
        browser.observe = lambda *_: (_ for _ in ()).throw(TimeoutError("read timed out"))
    harness, client, csrf, account, _ = setup(browser)

    response = accept(client, csrf)

    assert response.status_code == 202
    end, goals = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "unknown"
    assert goals[0].data["result"]["read_status"] == "unknown"
    assert goals[0].data["outcome"] == "UNKNOWN"


def test_w02_omits_unsafe_list_identity_and_marks_result_partial():
    browser = Browser()
    browser.items = [{"url": URL + "?token=dummy", "title": "Unsafe", "observation": {}}]
    harness, client, csrf, account, _ = setup(browser)
    response = accept(client, csrf)
    assert response.status_code == 202
    end, goals = records(harness, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "partial"
    assert goals[0].data["result"]["result"]["items"] == []
    assert "dummy" not in str(goals)


def test_l02_l03_use_owned_exact_read_end_values_and_preserve_them_on_failure():
    harness, client, csrf, account, browser = setup()
    lesson_id = uuid4()
    harness.db.lessons.insert(LessonRow(lesson_id, 1, account, None, None,
                                       [{"platform_id": 1, "url": URL, "record_id": 1, "content": {"lesson": {"title": "Applied"}}}],
                                       [], NOW, NOW, None))

    def details(owner, target, scope, reference, work):
        assert target == LinkedDetail(1, lesson_id, URL)
        assert scope is ObservationScope.DETAIL
        return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, fields=(
            ObservedField("registration_status", FieldState.PRESENT, "active"),
            ObservedField("exposure_status", FieldState.PRESENT, "visible"),
            ObservedField("review", FieldState.PRESENT, review[0]),
            ObservedField("student_requests", FieldState.PRESENT, 2),
        ), observed_at=NOW)

    browser.observe = details
    review = ["pending"]
    assert client.get(f"/lessons/{lesson_id}").json()["data"]["observations"] == []
    assert accept(client, csrf, [{"platform_id": 1, "lesson_id": str(lesson_id)}]).status_code == 202
    review[0] = "approved"
    assert accept(client, csrf, [{"platform_id": 1, "lesson_id": str(lesson_id)}]).status_code == 202
    browser.login_required = True
    assert accept(client, csrf, [{"platform_id": 1, "lesson_id": str(lesson_id)}]).status_code == 202
    detail = client.get(f"/lessons/{lesson_id}")
    summary = client.get("/lessons")
    conforms("L03", detail)
    conforms("L02", summary)
    full, = detail.json()["data"]["observations"]
    short, = summary.json()["data"][0]["observations"]
    assert full["registration_status"]["value"] == "active"
    assert short["review"]["value"] == "approved"
    assert short["review"]["changed"] is True
    assert short["student_requests"]["changed"] is False
    assert full["error"]["code"] == short["error"]["code"] == "EXTERNAL_AUTH_REQUIRED"
    other, other_csrf, other_id = harness.sign_in(harness.new_client(), "other")
    foreign = accept(other, other_csrf, [{"platform_id": 1, "lesson_id": str(lesson_id)}])
    assert foreign.status_code == 422
    assert not harness.db.operations.find_requests(other_id, "W02", {})
