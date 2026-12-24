"""R01 integration smoke: authenticated lesson -> preparation -> mock external effect -> durable outcome."""
from uuid import UUID

from app.ports.external import (AttemptEvidence, EffectState, FieldState, ObservationEvidence,
                                ObservationScope, ObservationStatus, ObservedField)
from app.ports.types import Purpose
from app.services.import_projection import ImportProjection
from app.services.preparation.conversion import ConversionResult
from app.services.write_projection import LessonTextMapping
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import URL, setup


TITLE = "기타 초급 레슨"


class ApprovedFixtureConverter:
    def convert(self, request):
        assert request.purpose is Purpose.CREATE
        return ConversionResult(
            run_status="COMPLETED",
            readiness="READY_FOR_APPROVAL",
            items=[{
                "field_id": "title",
                "field_name": "레슨 제목",
                "mode": "CODE",
                "executor": "CODE",
                "value": TITLE,
                "value_type": "string",
                "status": "READY",
                "produced_by": "CODE",
                "sources": [{"pointer": "/latest/lesson/title"}],
                "constraint_results": [],
                "binding": {"field": "fixture_title"},
                "requires": [],
                "when_runtime_checks": [],
                "applied_diff": "NOT_APPLICABLE",
            }],
            unresolved=[],
            pins={"rules_blob": "sha256:fixture-rules"},
        )


def test_user_can_create_lesson_prepare_mock_write_and_read_durable_result():
    harness, client, csrf, account_id, browser = setup()
    assert mutate(client, "PATCH", "/account/settings", csrf,
                  json={"background_access": True}).status_code == 200
    services = harness.app.state.services
    services.converter = ApprovedFixtureConverter()
    services.write_text_mappings = (LessonTextMapping(1, 1, "sha256:fixture-rules", "title"),)
    services.write_admission = lambda uow, target, purpose: True

    created = mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": "latest",
        "content": {"lesson": {"title": TITLE}},
        "materials": [],
    })
    assert created.status_code == 201
    lesson_id = created.json()["data"]["lesson_id"]

    prepared = mutate(client, "POST", "/preparations", csrf, json={
        "operation": "CREATE",
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    assert prepared.status_code == 200
    conforms("W01", prepared)
    assert prepared.json()["data"]["targets"][0]["executable"] is True

    attempts = []

    def execute(command, reference):
        attempts.append(command)
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),),
        )

    browser.execute = execute
    accepted = mutate(client, "POST", "/executions", csrf, json={
        "preparation_id": prepared.json()["data"]["preparation_id"],
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    assert accepted.status_code == 202
    result = client.get(accepted.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "confirmed"
    assert result.json()["data"]["results"][0]["applied_update"] == "confirmed"
    assert len(attempts) == 1

    lesson = harness.db.lessons.get(UUID(lesson_id), account_id)
    assert lesson.applied[0]["url"] == URL
    assert lesson.applied[0]["content"]["lesson"]["title"] == TITLE


def test_converter_failure_stops_before_external_write_and_preserves_lesson():
    harness, client, csrf, account_id, browser = setup()
    services = harness.app.state.services

    class FailedConverter:
        def convert(self, request):
            raise TimeoutError("fixture model timeout")

    services.converter = FailedConverter()
    created = mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": "latest",
        "content": {"lesson": {"title": TITLE}},
        "materials": [],
    })
    lesson_id = created.json()["data"]["lesson_id"]
    before = harness.db.lessons.get(UUID(lesson_id), account_id)

    prepared = mutate(client, "POST", "/preparations", csrf, json={
        "operation": "CREATE",
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    assert prepared.status_code == 200
    target = prepared.json()["data"]["targets"][0]
    assert target["executable"] is False
    assert browser.reads == []
    assert browser.probes == []
    assert harness.db.lessons.get(UUID(lesson_id), account_id) == before


def test_unknown_external_effect_is_not_replayed_or_projected_as_applied():
    harness, client, csrf, account_id, browser = setup()
    assert mutate(client, "PATCH", "/account/settings", csrf,
                  json={"background_access": True}).status_code == 200
    services = harness.app.state.services
    services.converter = ApprovedFixtureConverter()
    services.write_text_mappings = (LessonTextMapping(1, 1, "sha256:fixture-rules", "title"),)
    services.write_admission = lambda uow, target, purpose: True
    created = mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": "latest",
        "content": {"lesson": {"title": TITLE}},
        "materials": [],
    })
    lesson_id = created.json()["data"]["lesson_id"]
    prepared = mutate(client, "POST", "/preparations", csrf, json={
        "operation": "CREATE",
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    assert prepared.json()["data"]["targets"][0]["executable"] is True

    attempts = []

    def execute(command, reference):
        attempts.append(command.claim_record_id)
        return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, reason_code="response_lost")

    browser.execute = execute
    body = {
        "preparation_id": prepared.json()["data"]["preparation_id"],
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    }
    accepted = mutate(client, "POST", "/executions", csrf, json=body)
    assert accepted.status_code == 202
    result = client.get(accepted.headers["location"])
    assert result.json()["data"]["results"][0]["external_effect"] == "unknown"
    assert result.json()["data"]["results"][0]["applied_update"] == "not_required"

    repeated = mutate(client, "POST", "/executions", csrf, json=body)
    assert repeated.json() == accepted.json()
    assert len(attempts) == 1
    lesson = harness.db.lessons.get(UUID(lesson_id), account_id)
    assert lesson.applied is None

def test_write_read_import_chain_uses_separate_durable_work_ids_and_verified_detail():
    """Exercise W01/W03/W04 and W02/I01/W04 in one authenticated mock session.

    The read/import fixture is a DIFFERENT listing from the newly written item:
    importing a known linked listing would hide the intended I01 unlinked-source test.
    """
    harness, client, csrf, account_id, browser = setup()
    services = harness.app.state.services
    assert mutate(client, "PATCH", "/account/settings", csrf,
                  json={"background_access": True}).status_code == 200
    services.converter = ApprovedFixtureConverter()
    services.write_text_mappings = (LessonTextMapping(1, 1, "sha256:fixture-rules", "title"),)
    services.write_admission = lambda uow, target, purpose: True

    lesson_response = mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": "latest", "content": {"lesson": {"title": TITLE}}, "materials": [],
    })
    assert lesson_response.status_code == 201
    lesson_id = lesson_response.json()["data"]["lesson_id"]
    preparation = mutate(client, "POST", "/preparations", csrf, json={
        "operation": "CREATE", "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    conforms("W01", preparation)
    assert preparation.json()["data"]["targets"][0]["executable"] is True

    write_calls = []

    def execute(command, reference):
        write_calls.append(command.claim_record_id)
        return AttemptEvidence(
            EffectState.CONFIRMED, command.claim_record_id, URL,
            command.expected_effects,
            (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:write-title"),),
        )

    browser.execute = execute
    write = mutate(client, "POST", "/executions", csrf, json={
        "preparation_id": preparation.json()["data"]["preparation_id"],
        "targets": [{"lesson_id": lesson_id, "platform_id": 1}],
    })
    assert write.status_code == 202
    write_work = write.json()["data"]["work_id"]
    write_status = client.get(write.headers["location"])
    conforms("W04", write_status)
    assert write_status.json()["data"]["results"][0]["external_effect"] == "confirmed"
    assert len(write_calls) == 1

    other_url = "https://platform.invalid/lessons/2"
    browser.items = [{
        "url": other_url, "title": "External verified lesson", "observation": {
            "registration_status": {
                "state": "present", "value": "active", "observed_at": NOW.isoformat(),
            },
            "exposure_status": {"state": "unsupported"},
            "review": {"state": "unsupported"},
            "student_requests": {"state": "unsupported"},
        },
    }]
    source = mutate(client, "POST", "/external-targets/observe", csrf, json={
        "targets": [{"platform_id": 1}],
    })
    assert source.status_code == 202
    conforms("W02", source)
    read_work = source.json()["data"]["work_id"]
    assert read_work != write_work
    assert client.get(source.headers["location"]).status_code == 200

    def observe(owner, target, scope, reference, work):
        assert scope is ObservationScope.DETAIL and target.url == other_url
        return ObservationEvidence(
            target, scope, ObservationStatus.CONFIRMED,
            fields=(
                ObservedField("title", FieldState.PRESENT, "Verified imported title", "fixture:read-title"),
                ObservedField("description", FieldState.PRESENT, "Verified introduction", "fixture:read-body"),
            ),
            observed_at=NOW,
        )

    browser.observe = observe
    services.import_projector = lambda target, fields, reference: ImportProjection({
        "lesson": {field.field_id: field.value for field in fields}
    })
    imported = mutate(client, "POST", "/imports", csrf, json={
        "work_id": read_work,
        "targets": [{"platform_id": 1, "url": other_url, "lesson_id": None}],
    })
    assert imported.status_code == 202
    import_work = imported.json()["data"]["work_id"]
    assert len({write_work, read_work, import_work}) == 3
    import_status = client.get(imported.headers["location"])
    conforms("W04", import_status)
    result, = import_status.json()["data"]["results"]
    assert result["result"] == "confirmed"
    saved = harness.db.lessons.get(UUID(result["lesson_id"]), account_id)
    assert saved.applied[0]["url"] == other_url
    assert saved.applied[0]["content"]["lesson"] == {
        "title": "Verified imported title", "description": "Verified introduction",
    }
    assert len(write_calls) == 1
