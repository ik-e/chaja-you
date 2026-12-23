from dataclasses import replace

import pytest

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField
from app.ports.types import CreateTarget, LinkedDetail, OperationType, Purpose
from app.services.write_projection import LessonTextMapping
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import URL, setup
from tests.r03.test_preparation import (
    LATEST,
    FakeConverter,
    item,
    linked,
    prepare,
    ready,
    seed_lesson,
)

TITLE = LATEST["lesson"]["title"]
OLD = {"lesson": {"title": "old"}, "profile": {"description": "Existing", "credentials": []}}


def write_fixture(
    operation, *, mapping=True, extra_inputs=False, latest_file=False, consent=True, details=False
):
    harness, client, csrf, account, browser = setup()
    if consent:  # the registration consent checkbox (A05) was ticked
        assert (
            mutate(
                client, "PATCH", "/account/settings", csrf, json={"background_access": True}
            ).status_code
            == 200
        )
    services = harness.app.state.services
    approved = {**item("title", TITLE), "binding": {"field": "fixture_title"}}
    items = [approved, item("other", "not mapped")] if extra_inputs else [approved]
    if details:
        items.append(
            {
                **item("intro", "Details"),
                "binding": {"field": "fixture_intro"},
                "sources": [{"pointer": "/latest/lesson/description"}],
            }
        )
    services.converter = FakeConverter(ready(items))
    services.write_admission = lambda uow, target, purpose: True
    if mapping:
        services.write_text_mappings = (LessonTextMapping(1, 1, "sha256:rules", "title"),)
    if details:
        services.write_text_mappings += (
            LessonTextMapping(1, 1, "sha256:rules", "intro", "description"),
        )
    old_link = linked(url=URL, content=OLD)
    prior_applied = [old_link] if operation == "UPDATE" else None
    lesson_id = seed_lesson(
        harness,
        account,
        latest=({"lesson": {"title": TITLE, "description": "Details"}} if details else LATEST),
        draft={"lesson": {"title": "Draft"}},
        applied=prior_applied,
    )
    body = {"targets": [{"lesson_id": str(lesson_id), "platform_id": 1}]}
    prep = prepare((client, csrf, account), operation, (lesson_id, 1))
    assert prep.status_code == 200
    body["preparation_id"] = prep.json()["data"]["preparation_id"]
    if (
        latest_file
    ):  # W01 now blocks this earlier; attach during execution so the execution-time guard must hold
        observe_access = browser.observe_access

        def attach_while_checking_login(*args):
            row = harness.db.lessons.get(lesson_id, account)
            harness.db.lessons.update(
                replace(
                    row,
                    materials=[
                        {"url": "https://materials.invalid/1", "targets": ["/latest/lesson"]},
                    ],
                ),
                row.version,
            )
            return observe_access(*args)

        browser.observe_access = attach_while_checking_login
    return harness, client, csrf, account, browser, lesson_id, body


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE"))
def test_w03_projects_only_confirmed_approved_title_and_links_its_goal_end(operation):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(operation)
    sent = []
    before = harness.db.lessons.get(lesson_id, account)

    def execute(command, reference):
        sent.append(command)
        assert command.purpose is Purpose(operation)
        target_type = CreateTarget if operation == "CREATE" else LinkedDetail
        assert isinstance(command.target, target_type)
        assert command.inputs[0]["value"] == TITLE and len(command.inputs) == 1
        assert command.materials == ()
        assert harness.db.operations.get(command.claim_record_id).action == f"{operation}_EXTERNAL"
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),),
        )

    browser.execute = execute
    harness.db.commit_script = ["committed", "committed", "unknown_applied", "unknown_applied"]
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == wire["applied_update"] == "confirmed"
    assert wire["url"] == URL and wire["effects"] == [f"EXTERNAL_{operation}"]
    row = harness.db.lessons.get(lesson_id, account)
    assert (row.draft, row.latest, row.materials) == (before.draft, before.latest, before.materials)
    (applied,) = row.applied
    assert applied["url"] == URL and applied["content"]["lesson"]["title"] == TITLE
    assert applied["content"].get("profile") == (OLD["profile"] if operation == "UPDATE" else None)
    end = harness.db.operations.get(applied["record_id"])
    assert end.type is OperationType.END and end.data["result"]["result"] == wire
    assert mutate(client, "POST", "/executions", csrf, json=body).json() == response.json()
    assert len(sent) == 1


@pytest.mark.parametrize(
    "case", ("missing_mapping", "extra_input", "latest_file", "wrong_value", "missing_observation")
)
def test_unverified_create_update_cannot_overwrite_applied(case):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(
        "UPDATE",
        mapping=case != "missing_mapping",
        extra_inputs=case == "extra_input",
        latest_file=case == "latest_file",
    )
    sent = []
    original = harness.db.lessons.get(lesson_id, account)

    def execute(command, reference):
        sent.append(command)
        fields = (
            (ObservedField("title", FieldState.PRESENT, "different", "fixture:title"),)
            if case == "wrong_value"
            else ()
        )
        return AttemptEvidence(
            EffectState.CONFIRMED, command.claim_record_id, URL, command.expected_effects, fields
        )

    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    expected = {
        "wrong_value": ("confirmed", "failed"),
        "missing_observation": ("confirmed", "unknown"),
    }
    assert (wire["external_effect"], wire["applied_update"]) == expected.get(
        case, ("not_reached", "not_required")
    )
    assert len(sent) == (case in expected)
    after = harness.db.lessons.get(lesson_id, account)
    if (
        case == "latest_file"
    ):  # the test itself attached the file; what must not change is the applied link
        assert (after.applied, after.latest) == (original.applied, original.latest)
    else:
        assert after == original


def test_confirmed_create_with_missing_value_evidence_cannot_be_resent_by_new_approval():
    harness, client, csrf, account, browser, lesson_id, body = write_fixture("CREATE")
    attempts = []

    def execute(command, reference):
        attempts.append(command)
        return AttemptEvidence(
            EffectState.CONFIRMED, command.claim_record_id, URL, command.expected_effects
        )

    browser.execute = execute
    first = mutate(client, "POST", "/executions", csrf, json=body)
    first_result = client.get(first.headers["location"])
    assert first_result.json()["data"]["results"][0]["applied_update"] == "unknown"
    prep = prepare((client, csrf, account), "CREATE", (lesson_id, 1))
    assert prep.status_code == 200
    next_body = {**body, "preparation_id": prep.json()["data"]["preparation_id"]}
    second = mutate(client, "POST", "/executions", csrf, json=next_body)
    assert second.status_code == 202
    result = client.get(second.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "not_reached"
    assert len(attempts) == 1


def test_converter_cannot_replace_server_approval_pins():
    harness, client, csrf, account, _, lesson_id, _ = write_fixture("CREATE")
    converter = harness.app.state.services.converter
    converter.result = replace(
        converter.result,
        pins={
            "rules_blob": "sha256:rules",
            "lesson_version": 999,
            "reference_row_id": 999,
        },
    )
    response = prepare((client, csrf, account), "CREATE", (lesson_id, 1))
    preparation = harness.db.operations.get(response.json()["data"]["preparation_id"])
    pins = preparation.data["result"]["targets"][0]["pins"]
    assert pins["lesson_version"] == 1 and pins["reference_row_id"] == 1
    assert pins["rules_blob"] == "sha256:rules"


@pytest.mark.parametrize("operation", ["CREATE", "UPDATE"])
@pytest.mark.parametrize("readback", ["Details", "different", None])
def test_multiple_fields_require_complete_matching_readback(operation, readback):
    h, client, csrf, account, browser, lesson_id, body = write_fixture(operation, details=True)
    before = h.db.lessons.get(lesson_id, account)
    sent = []

    def execute(command, reference):
        sent.extend(i["field_id"] for i in command.inputs)
        fields = [ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title")]
        if readback:
            fields.append(ObservedField("intro", FieldState.PRESENT, readback, "fixture:intro"))
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            tuple(fields),
        )

    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    result = client.get(response.headers["location"])
    conforms("W04", result)
    assert sent == ["title", "intro"]
    row = h.db.lessons.get(lesson_id, account)
    (wire,) = result.json()["data"]["results"]
    if readback == "Details":
        assert wire["applied_update"] == "confirmed"
        assert row.applied[0]["content"]["lesson"] == {"title": TITLE, "description": "Details"}
    else:
        assert wire["applied_update"] == ("failed" if readback else "unknown")
        assert row == before
