"""R01 integration smoke: authenticated lesson -> preparation -> mock external effect -> durable outcome."""
from uuid import UUID

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField
from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionResult
from app.services.write_projection import LessonTextMapping
from tests.r03.support import conforms, mutate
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
