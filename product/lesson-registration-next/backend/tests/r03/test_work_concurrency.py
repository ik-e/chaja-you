"""Exercise the HTTP workflow while the first verified effect is in flight.

The event gates hold only the browser double, after the first claim commits.
The memory repository is deliberately not used to prove database lock behavior.
"""

from concurrent.futures import ThreadPoolExecutor
from threading import Event

from app.ports.external import AttemptEvidence, EffectState
from app.ports.types import OperationType
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import setup
from tests.r03.test_work_admission import prepped


def test_overlapping_retransmission_and_foreign_approval_do_not_dispatch_the_same_target():
    harness, owner, csrf, account, browser = setup()
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    foreign, foreign_csrf, foreign_account = harness.sign_in(harness.new_client(), "second-owner")
    _, owner_body = prepped(harness, owner, csrf, account)
    foreign_lesson, foreign_body = prepped(harness, foreign, foreign_csrf, foreign_account)
    observer = harness.new_client()
    observer.cookies.update(owner.cookies)
    entered, release = Event(), Event()
    commands = []

    def execute(command, reference):
        commands.append(command)
        entered.set()
        assert release.wait(10)
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            command.target.url,
            command.expected_effects,
        )

    browser.execute = execute
    with ThreadPoolExecutor(max_workers=1) as pool:
        initial = pool.submit(mutate, owner, "POST", "/executions", csrf, json=owner_body)
        try:
            assert entered.wait(5), (
                "first claim should be committed before the external driver is invoked"
            )
            work_id = commands[0].work_record_id
            active = observer.get(f"/works/{work_id}")
            conforms("W04", active)
            assert active.json()["data"]["status"] == "running"
            assert foreign.get(f"/works/{work_id}").status_code == 404

            retransmitted = mutate(observer, "POST", "/executions", csrf, json=owner_body)
            assert retransmitted.status_code == 202
            assert retransmitted.json()["data"]["work_id"] == work_id
            assert mutate(observer, "DELETE", "/account", csrf).status_code == 409

            concurrent = mutate(foreign, "POST", "/executions", foreign_csrf, json=foreign_body)
            assert concurrent.status_code == 202
            blocked = foreign.get(concurrent.headers["location"])
            conforms("W04", blocked)
            assert blocked.json()["data"]["results"][0]["external_effect"] == "not_reached"
            assert harness.db.lessons.get(foreign_lesson, foreign_account).applied
            assert len(commands) == 1
        finally:
            release.set()
        assert initial.result(timeout=5).json() == retransmitted.json()

    completed = observer.get(f"/works/{work_id}")
    conforms("W04", completed)
    assert completed.json()["data"]["results"][0]["applied_update"] == "confirmed"
    (winner,) = harness.db.operations.find_by_first_ref(
        work_id, OperationType.TASK, "DELETE_EXTERNAL"
    )
    assert winner.id == commands[0].claim_record_id
    assert len(commands) == 1


def test_commit_response_loss_never_exposes_or_executes_a_second_approval():
    harness, owner, csrf, account, browser = setup()
    harness.app.state.services.write_admission = lambda uow, target, purpose: True
    lesson_id, body = prepped(harness, owner, csrf, account)
    entered, release = Event(), Event()
    commands = []

    def execute(command, reference):
        commands.append(command)
        entered.set()
        assert release.wait(10)
        raise ConnectionError("injected loss after the external command boundary")

    browser.execute = execute
    replay = harness.new_client()
    replay.cookies.update(owner.cookies)
    harness.db.commit_script = ["unknown_applied"]
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(mutate, owner, "POST", "/executions", csrf, json=body)
        try:
            assert entered.wait(5)
            same = mutate(replay, "POST", "/executions", csrf, json=body)
            assert same.status_code == 202
            assert same.json()["data"]["work_id"] == commands[0].work_record_id
            assert (
                len(
                    harness.db.operations.find_requests(
                        account,
                        "W03",
                        {
                            "preparation_id": body["preparation_id"],
                        },
                    )
                )
                == 1
            )
        finally:
            release.set()
        assert pending.result(timeout=5).json() == same.json()

    result = replay.get(same.headers["location"])
    conforms("W04", result)
    assert result.json()["data"]["results"][0]["external_effect"] == "unknown"
    assert harness.db.lessons.get(lesson_id, account).applied
    assert len(commands) == 1
