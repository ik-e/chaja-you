"""R01 D-1 (2026-12-22): profile retention consent is optional. CREATE/UPDATE run without it; the browser then uses a
temporary profile (SESSION-LIFECYCLE-CONTRACT-V01). Consent only decides whether the platform login is kept."""

import pytest

from app.ports.external import AttemptEvidence, EffectState
from app.ports.types import OperationType
from tests.r03.support import conforms, mutate
from tests.r03.test_applied_write import write_fixture
from tests.r03.test_external_read import database_clock  # noqa: F401 (autouse fixture)
from tests.r03.test_preparation import LATEST, converter, h, prepare, seed_lesson, user  # noqa: F401
from tests.r03.test_work_admission import prepped

GUIDANCE = "필수 입력 또는 동의가 필요합니다. 다시 확인해 보시기 바랍니다."


def consent(client, csrf, value):
    response = mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": value})
    assert response.status_code == 200, response.text


def run(client, csrf, body):
    accepted = mutate(client, "POST", "/executions", csrf, json=body)
    assert accepted.status_code == 202, accepted.text
    result = client.get(accepted.headers["location"])
    conforms("W04", result)
    (wire,) = result.json()["data"]["results"]
    return wire


def claims(harness):
    return [
        r
        for r in harness.db.operations.rows
        if r.type is OperationType.TASK and r.data.get("execution_claim")
    ]


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE"))
def test_registration_without_consent_is_not_blocked(operation):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(
        operation, consent=False
    )
    sent = []
    browser.execute = lambda command, reference: (
        sent.append(command)
        or AttemptEvidence(
            EffectState.NOT_REACHED, command.claim_record_id, reason_code="browser_write_disabled"
        )
    )

    wire = run(client, csrf, body)

    assert wire.get("error", {}).get("code") != "CONSENT_REQUIRED"
    assert browser.probes and len(claims(harness)) == 1 and len(sent) == 1


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE"))
def test_consent_withdrawn_during_login_does_not_stop_the_write(operation):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture(operation)
    observe_access = browser.observe_access
    sent = []

    def withdraw_while_checking_login(*args):
        consent(client, csrf, False)
        return observe_access(*args)

    browser.observe_access = withdraw_while_checking_login
    browser.execute = lambda command, reference: (
        sent.append(command)
        or AttemptEvidence(
            EffectState.NOT_REACHED, command.claim_record_id, reason_code="browser_write_disabled"
        )
    )

    wire = run(client, csrf, body)

    assert wire.get("error", {}).get("code") != "CONSENT_REQUIRED"
    assert len(sent) == 1 and len(claims(harness)) == 1


def test_delete_does_not_require_consent():
    from tests.r03.test_external_read import setup

    harness, client, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    _, body = prepped(harness, client, csrf, account)
    browser.execute = lambda command, reference: AttemptEvidence(
        EffectState.CONFIRMED, command.claim_record_id, command.target.url, command.expected_effects
    )

    wire = run(client, csrf, body)

    assert wire["external_effect"] == "confirmed"


def test_selecting_a_target_with_missing_required_input_shows_the_same_guidance(h, user):  # noqa: F811
    ok = seed_lesson(h, user[2])
    missing = seed_lesson(
        h, user[2], latest=None, draft=LATEST
    )  # no latest content: not executable
    data = prepare(user, "CREATE", (ok, 1), (missing, 1)).json()["data"]
    client, csrf, _ = user
    response = mutate(
        client,
        "POST",
        "/executions",
        csrf,
        json={
            "preparation_id": data["preparation_id"],
            "targets": [{"lesson_id": str(missing), "platform_id": 1}],
        },
    )
    assert response.status_code == 422
    assert response.json()["message"] == GUIDANCE
