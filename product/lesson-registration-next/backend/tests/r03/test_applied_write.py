from dataclasses import replace

import pytest

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, WriteFailureStage
from app.ports.storage import ObjectFacts
from app.ports.types import CreateTarget, LinkedDetail, OperationType, Purpose
from app.services.write_projection import LessonTextMapping
from tests.r03.fakes import FakeStorage
from tests.r03.support import NOW, conforms, mutate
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
OLD = {
    "lesson": {"title": "old"},
    "profile": {"description": "Existing", "credentials": []},
}


def write_fixture(
    operation,
    *,
    mapping=True,
    extra_inputs=False,
    latest_file=False,
    consent=True,
    details=False,
    internal_material=False,
    kmong_categories=False,
):
    storage = FakeStorage() if internal_material else None
    harness = (
        setup(env={"MATERIALS_BASE_URL": "https://materials.test"}, storage=storage)
        if internal_material
        else setup()
    )
    harness, client, csrf, account, browser = harness
    if consent:  # the registration consent checkbox (A05) was ticked
        assert (
            mutate(
                client,
                "PATCH",
                "/account/settings",
                csrf,
                json={"background_access": True},
            ).status_code
            == 200
        )
    services = harness.app.state.services
    approved = {**item("title", TITLE), "binding": {"field": "fixture_title"}}
    if operation == "UPDATE":
        # The linked fixture has an independently observed title "old".
        # Model the real converter's changed-field comparison explicitly.
        approved.update(applied_diff="CHANGED", applied_value="old")
    category_values = ["취미 레슨", "보컬·랩 레슨", "랩 레슨"]
    items = [approved]
    if kmong_categories:
        items.extend(
            {
                **item(f"KMONG-P07-F0{index + 2}", value),
                "binding": {"field": f"fixture_category_{index + 1}"},
            }
            for index, value in enumerate(category_values)
        )
    elif extra_inputs:
        items.append(item("other", "not mapped"))
    if details:
        detail = {
            **item("intro", "Details"),
            "binding": {"field": "fixture_intro"},
            "sources": [{"pointer": "/latest/lesson/description"}],
        }
        if operation == "UPDATE":
            detail.update(applied_diff="CHANGED", applied_value="Existing")
        items.append(detail)
    services.converter = FakeConverter(ready(items))
    services.write_admission = lambda uow, target, purpose: True
    if mapping:
        services.write_text_mappings = (
            LessonTextMapping(1, 1, "sha256:rules", "title"),
        )
    if kmong_categories:
        services.write_text_mappings += tuple(
            LessonTextMapping(
                1, 1, "sha256:rules", f"KMONG-P07-F0{index + 2}", f"keywords[{index}]"
            )
            for index in range(3)
        )
    if details:
        services.write_text_mappings += (
            LessonTextMapping(1, 1, "sha256:rules", "intro", "description"),
        )
    old_link = linked(url=URL, content=OLD)
    prior_applied = [old_link] if operation == "UPDATE" else None
    lesson_id = seed_lesson(
        harness,
        account,
        latest=(
            {"lesson": {"title": TITLE, "description": "Details"}}
            if details
            else LATEST
        ),
        draft={"lesson": {"title": "Draft"}},
        applied=prior_applied,
    )
    if internal_material:
        from uuid import uuid4

        file_id, digest = uuid4(), "sha256-file-pin"
        storage.final[(account, file_id)] = (
            b"fixture",
            ObjectFacts("final-v1", 7, digest, "image/png", NOW),
        )
        row = harness.db.lessons.get(lesson_id, account)
        harness.db.lessons.update(
            replace(
                row,
                materials=[
                    {
                        "url": f"https://materials.test/materials/{file_id}",
                        "targets": ["/latest/lesson"],
                    }
                ],
            ),
            row.version,
        )
    if latest_file:
        row = harness.db.lessons.get(lesson_id, account)
        harness.db.lessons.update(
            replace(
                row,
                materials=[
                    {
                        "url": "https://materials.invalid/1",
                        "targets": ["/latest/lesson"],
                    },
                ],
            ),
            row.version,
        )
    body = {"targets": [{"lesson_id": str(lesson_id), "platform_id": 1}]}
    prep = prepare((client, csrf, account), operation, (lesson_id, 1))
    assert prep.status_code == 200
    if "preparation_id" in prep.json()["data"]:
        body["preparation_id"] = prep.json()["data"]["preparation_id"]
    return harness, client, csrf, account, browser, lesson_id, body


def test_w01_prepares_lesson_with_owned_materials_for_w03_review():
    _, _, _, _, _, _, body = write_fixture("CREATE", internal_material=True)
    assert "preparation_id" in body


def test_w03_records_worker_failure_with_pinned_materials():
    harness, client, csrf, account, browser, _lesson_id, body = write_fixture(
        "CREATE", internal_material=True
    )
    calls = []

    def execute(command, reference):
        calls.append(command)
        assert command.materials
        return AttemptEvidence(
            EffectState.NOT_REACHED,
            command.claim_record_id,
            reason_code="reference_result_readback_missing",
            failure_stage=WriteFailureStage.BROWSER_CREATION,
        )

    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == "not_reached"
    assert wire["execution_diagnostic"] == {
        "reason_code": "reference_result_readback_missing",
        "stage": "browser_creation",
    }
    assert "materials" not in wire
    assert len(calls) == 1



@pytest.mark.parametrize("binding", ["same", "wrong_claim", "wrong_target"])
def test_w03_current_value_match_diagnostic_preserves_unknown_history(binding):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture("UPDATE")
    original = harness.db.lessons.get(lesson_id, account)
    calls = []
    def execute(command, reference):
        calls.append(command)
        return AttemptEvidence(
            EffectState.UNKNOWN,
            command.claim_record_id + (1 if binding == "wrong_claim" else 0),
            "https://kmong.com/gig/999" if binding == "wrong_target" else command.target.url,
            reason_code="current_values_match_effect_unknown",
            failure_stage=WriteFailureStage.SAVE,
        )
    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == "unknown"
    assert wire["applied_update"] == "not_required"
    assert wire["execution_diagnostic"] == {
        "reason_code": "current_values_match_effect_unknown" if binding == "same" else "worker_failure",
        "stage": "save",
    }
    assert harness.db.lessons.get(lesson_id, account) == original
    assert len(calls) == 1



@pytest.mark.parametrize("prior_difference,external_effect,applied_update", [
    (True, "confirmed", "confirmed"),
    (False, "unknown", "not_required"),
])
def test_w03_save_receipt_loss_actual_writer_boundary_to_w04(
    monkeypatch, prior_difference, external_effect, applied_update
):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from playwright.sync_api import Error
    from app.adapters.browser.writer import ReferenceBrowserWriter

    harness, client, csrf, account, browser, lesson_id, body = write_fixture("UPDATE")
    original = harness.db.lessons.get(lesson_id, account)
    calls = []
    effect, saved, context = Mock(), Mock(), Mock()
    saved.wait_for.side_effect = Error("missing receipt")
    native = ReferenceBrowserWriter({}, None, SimpleNamespace(navigation_timeout_ms=1))
    readback = Mock(return_value=True)
    monkeypatch.setattr(native, "_kmong_independent_readback", readback)
    def execute(command, reference):
        calls.append(command)
        return native._save_edit_once(context, effect, saved, command,
            SimpleNamespace(origin="https://kmong.com"), reference, Mock(), ({}, {}), {},
            prior_difference)
    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == external_effect
    assert wire["applied_update"] == applied_update
    if not prior_difference:
        assert wire["execution_diagnostic"]["reason_code"] == "current_values_match_effect_unknown"
        assert harness.db.lessons.get(lesson_id, account) == original
    assert len(calls) == effect.click.call_count == readback.call_count == 1


def test_w03_without_text_projection_records_not_reached_even_with_materials():
    harness, client, csrf, account, browser, _lesson_id, body = write_fixture(
        "CREATE", mapping=False, internal_material=True
    )
    sent = []
    browser.execute = lambda command, reference: sent.append(command)

    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == "not_reached"
    assert wire["error"]["code"] == "EXECUTION_EVIDENCE_UNAVAILABLE"
    assert "materials" not in wire
    assert sent == []


def test_w03_projects_w01_title_and_ordered_categories_into_applied_lesson():
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(
        "CREATE", kmong_categories=True
    )
    expected = ["취미 레슨", "보컬·랩 레슨", "랩 레슨"]
    sent = []

    def execute(command, reference):
        sent.append(command)
        assert [item["value"] for item in command.inputs] == [TITLE, *expected]
        assert [item["destination"] for item in command.inputs] == [
            "title", "keywords[0]", "keywords[1]", "keywords[2]"
        ]
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            tuple(
                ObservedField(item["field_id"], FieldState.PRESENT, item["value"], f"mock:{index}")
                for index, item in enumerate(command.inputs)
            ),
        )

    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == wire["applied_update"] == "confirmed"
    assert len(sent) == 1
    (applied,) = harness.db.lessons.get(lesson_id, account).applied
    assert applied["content"]["lesson"] == {"title": TITLE, "keywords": expected}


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
        assert (
            harness.db.operations.get(command.claim_record_id).action
            == f"{operation}_EXTERNAL"
        )
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),),
        )

    browser.execute = execute
    harness.db.commit_script = [
        "committed",
        "committed",
        "unknown_applied",
        "unknown_applied",
    ]
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202
    result = client.get(response.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    assert wire["external_effect"] == wire["applied_update"] == "confirmed"
    assert wire["url"] == URL and wire["effects"] == [f"EXTERNAL_{operation}"]
    row = harness.db.lessons.get(lesson_id, account)
    assert (row.draft, row.latest, row.materials) == (
        before.draft,
        before.latest,
        before.materials,
    )
    (applied,) = row.applied
    assert applied["url"] == URL and applied["content"]["lesson"]["title"] == TITLE
    assert applied["content"].get("profile") == (
        OLD["profile"] if operation == "UPDATE" else None
    )
    end = harness.db.operations.get(applied["record_id"])
    assert end.type is OperationType.END and end.data["result"]["result"] == wire
    assert (
        mutate(client, "POST", "/executions", csrf, json=body).json() == response.json()
    )
    assert len(sent) == 1


@pytest.mark.parametrize(
    "case", ("missing_mapping", "extra_input", "wrong_value", "missing_observation")
)
def test_unverified_create_update_cannot_overwrite_applied(case):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(
        "UPDATE",
        mapping=case != "missing_mapping",
        extra_inputs=case == "extra_input",
        latest_file=False,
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
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            fields,
        )

    browser.execute = execute
    response = mutate(client, "POST", "/executions", csrf, json=body)
    if case == "extra_input":
        # An input without a comparable applied value blocks before any worker
        # call; it is not silently dropped from an UPDATE plan.
        assert response.status_code == 400
        assert sent == []
        assert harness.db.lessons.get(lesson_id, account) == original
        return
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
    assert harness.db.lessons.get(lesson_id, account) == original


def test_w01_prepares_latest_material_and_leaves_ownership_gate_to_w03():
    _, _, _, _, _, _, body = write_fixture("UPDATE", latest_file=True)
    assert "preparation_id" in body


def test_confirmed_create_with_missing_value_evidence_cannot_be_resent_by_new_approval():
    _harness, client, csrf, account, browser, lesson_id, body = write_fixture("CREATE")
    attempts = []

    def execute(command, reference):
        attempts.append(command)
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
        )

    browser.execute = execute
    first = mutate(client, "POST", "/executions", csrf, json=body)
    first_result = client.get(first.headers["location"])
    assert first_result.json()["data"]["results"][0]["applied_update"] == "unknown"
    prep = prepare((client, csrf, account), "CREATE", (lesson_id, 1))
    assert prep.status_code == 200
    # The stronger W01 admission rule blocks reconciliation-required scopes before
    # a second approval can even be issued.
    pd=prep.json()["data"]
    assert "preparation_id" not in pd
    assert not pd["targets"][0]["executable"]
    assert pd["targets"][0]["errors"][0]["code"]=="EXTERNAL_SCOPE_UNRESOLVED"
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
    h, client, csrf, account, browser, lesson_id, body = write_fixture(
        operation, details=True
    )
    before = h.db.lessons.get(lesson_id, account)
    sent = []

    def execute(command, reference):
        sent.extend(i["field_id"] for i in command.inputs)
        fields = [ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title")]
        if readback:
            fields.append(
                ObservedField("intro", FieldState.PRESENT, readback, "fixture:intro")
            )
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
        assert row.applied[0]["content"]["lesson"] == {
            "title": TITLE,
            "description": "Details",
        }
    else:
        assert wire["applied_update"] == ("failed" if readback else "unknown")
        assert row == before


@pytest.mark.parametrize("partial", [False, True])
def test_composite_create_preserves_confirmed_draft_identity_without_false_applied(partial):
    harness, client, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    latest = {"lesson": {"title": "Fixture lesson title", "description": "Fixture description",
                         "keywords": ["Category A", "Category B", "Category C", "Tag"]}}
    lesson_id = seed_lesson(harness, account, latest=latest)
    fields = [
        ("KMONG-P07-F01", latest["lesson"]["title"], "title"),
        ("KMONG-P07-F02", "Category A", "keywords[0]"),
        ("KMONG-P07-F03", "Category B", "keywords[1]"),
        ("KMONG-P07-F04", "Category C", "keywords[2]"),
        ("KMONG-EDIT-TITLE", latest["lesson"]["title"], "kmong-edit:KMONG-EDIT-TITLE"),
        ("KMONG-P08.2-F01", latest["lesson"]["description"], "kmong-edit:KMONG-P08.2-F01"),
    ]
    services.converter = FakeConverter(ready([{**item(k, v), "binding": {"field": k}} for k, v, _ in fields]))
    services.write_text_mappings = tuple(LessonTextMapping(1, 1, "sha256:rules", k, d) for k, _, d in fields)
    prep = prepare((client, csrf, account), "CREATE", (lesson_id, 1))
    assert prep.status_code == 200
    preparation_id = prep.json()["data"]["preparation_id"]
    calls=[]
    def execute(command, reference):
        calls.append(command)
        approved=command.inputs[:4] if partial else command.inputs
        return AttemptEvidence(
            EffectState.UNKNOWN if partial else EffectState.CONFIRMED, command.claim_record_id,
            "https://kmong.com/gig/123", () if partial else command.expected_effects,
            tuple(ObservedField(i["field_id"],FieldState.PRESENT,i["value"],"mock:confirmed")
                  for i in approved),
            reason_code="response_lost" if partial else None,
        )
    browser.execute=execute
    response=mutate(client,"POST","/executions",csrf,json={"preparation_id":preparation_id,
                      "targets":[{"lesson_id":str(lesson_id),"platform_id":1}]})
    assert response.status_code==202
    result=client.get(response.headers["location"])
    conforms("W04",result)
    wire=result.json()["data"]["results"][0]
    assert len(calls)==1 and len(calls[0].inputs)==6
    assert wire["url"]=="https://kmong.com/gig/123"
    assert wire["external_effect"]==("unknown" if partial else "confirmed")
    assert wire["applied_update"]==("not_required" if partial else "confirmed")
    lesson=harness.db.state.lessons[lesson_id]
    if partial:
        assert not lesson.applied
    else:
        assert lesson.applied[0]["content"]["lesson"]["description"]==latest["lesson"]["description"]
