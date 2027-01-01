"""W03 retry tests use only in-memory service and trusted synthetic recovery evidence."""
from dataclasses import replace

import pytest

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, WriteFailureStage
from app.ports.types import OperationType
from app.services.operations.retry import NoEffectProof, command_digest
from tests.r03.support import conforms, mutate
from tests.r03.test_applied_write import TITLE, URL, write_fixture


def proof_for(command):
    return NoEffectProof(command.claim_record_id, command_digest(command), "a"*64, "a"*64, True, True, 0)


@pytest.mark.parametrize("mode, calls, result", [
    ("verified", 2, "confirmed"), ("no_adapter", 1, "not_reached"), ("no_executor", 1, "not_reached"),
    ("no_proof", 1, "not_reached"), ("partial_scope", 1, "not_reached"),
    ("gate_opened", 1, "not_reached"), ("dispatch", 1, "not_reached"),
    ("changed", 1, "not_reached"), ("wrong_claim", 1, "not_reached"),
    ("wrong_command", 1, "not_reached"), ("unknown", 1, "unknown"),
    ("denied", 1, "not_reached"), ("second_failure", 2, "not_reached"),
    ("second_unknown", 2, "unknown"),
])
def test_retry_requires_independent_proof_and_never_third(mode, calls, result):
    harness, client, csrf, account, browser, lesson_id, body = write_fixture("CREATE")
    sent = []
    verified = []

    def execute(command, reference):
        sent.append(command)
        if len(sent)==1 or mode in ("second_failure", "second_unknown"):
            effect = EffectState.UNKNOWN if mode in ("unknown", "second_unknown") and (mode == "unknown" or len(sent)==2) else EffectState.NOT_REACHED
            return AttemptEvidence(effect, command.claim_record_id, reason_code="structure_changed",
                                   failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, URL,
                               command.expected_effects, (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),))

    def verify(command, attempt, reference):
        verified.append(command.claim_record_id)
        p = proof_for(command)
        if mode == "no_proof": return None
        if mode == "partial_scope": return replace(p, scope_complete=False)
        if mode == "gate_opened": return replace(p, effect_gate_never_opened=False)
        if mode == "dispatch": return replace(p, effect_dispatches=1)
        if mode == "changed": return replace(p, after_digest="b"*64)
        if mode == "wrong_claim": return replace(p, claim_record_id=command.claim_record_id+1)
        if mode == "wrong_command": return replace(p, command_digest="c"*64)
        return p

    browser.execute=execute
    if mode != "no_adapter": harness.app.state.services.write_retry_proof=verify
    if mode != "no_executor": harness.app.state.services.write_retry_executor=browser.execute
    if mode == "denied":
        original = browser.execute
        def denied(command, reference):
            attempt = original(command, reference)
            return replace(attempt, reason_code="access_unavailable")
        browser.execute=denied
    response=mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code==202, response.text
    final=client.get(response.headers["location"])
    assert final.status_code==200, final.text
    conforms("W04", final)
    wire,=final.json()["data"]["results"]
    assert wire["external_effect"]==result, wire
    assert len(sent)==calls
    work_id=int(response.headers["location"].rsplit("/",1)[1])
    claims=harness.db.operations.find_by_first_ref(work_id,OperationType.TASK,"CREATE_EXTERNAL")
    assert [c.data["attempt_no"] for c in claims]==list(range(1,calls+1))
    if calls==2:
        first_end,=harness.db.operations.find_by_first_ref(claims[0].id,OperationType.END)
        assert first_end.data["result"]["external_effect"]=="not_reached"
        assert claims[1].record_refs[-2:]==(claims[0].id,first_end.id)
        assert replace(sent[1],claim_record_id=sent[0].claim_record_id)==sent[0]
        assert len(verified)==1
    if mode in ("unknown", "denied", "no_adapter", "no_executor"):
        assert verified==[]
    assert client.get(response.headers["location"]).json()==final.json()
    assert len(sent)==calls


def test_reference_or_lesson_change_between_attempts_blocks_second():
    harness, client, csrf, account, browser, lesson_id, body = write_fixture("CREATE")
    sent = []
    def execute(command, reference):
        sent.append(command)
        return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="structure_changed",
                               failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
    def verify(command, attempt, reference):
        old = harness.db.lessons.get(lesson_id, account)
        # Simulate a trusted concurrent basis change; the admission must recheck the approved version.
        harness.db.lessons.update(replace(old, latest={"lesson":{"title":"changed"}}), old.version)
        return proof_for(command)
    browser.execute=execute
    harness.app.state.services.write_retry_proof=verify
    harness.app.state.services.write_retry_executor=browser.execute
    response=mutate(client,"POST","/executions",csrf,json=body)
    final=client.get(response.headers["location"])
    assert final.status_code==200, final.text
    assert final.json()["data"]["results"][0]["external_effect"]=="not_reached"
    assert len(sent)==1


def test_recovery_of_second_attempt_keeps_first_end_immutable_and_never_replays():
    from app.services.change_work import ChangeWorkService
    from app.services.work_recovery import CLAIM_SETTLE_GRACE, recover_expired_work
    from app.services.work_runtime import WORK_DEADLINE, LiveWork

    class WorkerExited(BaseException): pass
    harness, client, csrf, account, browser, lesson_id, body = write_fixture("CREATE")
    services=harness.app.state.services
    sent=[]
    def execute(command, reference):
        sent.append(command)
        if len(sent)==2: raise WorkerExited()
        return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="structure_changed",
                               failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
    browser.execute=execute
    services.write_retry_proof=lambda command,*_:proof_for(command)
    services.write_retry_executor=browser.execute
    worker=ChangeWorkService(services,True)
    work_id,_=worker.accept_execution(account,"retry-crash",body["preparation_id"],[(lesson_id,1)])
    with pytest.raises(WorkerExited): worker.run(account,work_id)
    first,second=harness.db.operations.find_by_first_ref(work_id,OperationType.TASK,"CREATE_EXTERNAL")
    before,=harness.db.operations.find_by_first_ref(first.id,OperationType.END)
    assert not harness.db.operations.find_by_first_ref(second.id,OperationType.END)
    created = harness.db.operations.get(work_id).created_at
    later=replace(services,clock=lambda:created+WORK_DEADLINE+CLAIM_SETTLE_GRACE,live_work=LiveWork())
    assert recover_expired_work(later,account,work_id)
    after,=harness.db.operations.find_by_first_ref(first.id,OperationType.END)
    assert after==before
    end,=harness.db.operations.find_by_first_ref(second.id,OperationType.END)
    assert end.data["result"]["external_effect"]=="unknown"
    wire=client.get(f"/works/{work_id}").json()["data"]["results"][0]
    assert wire["external_effect"]=="unknown"
    ChangeWorkService(later,True).run(account,work_id)
    assert len(sent)==2


def test_browser_capacity_deferred_never_admits_write_claim_or_replay():
    from app.ports.external import AccessObservation, Tri
    from tests.r03.support import NOW
    harness, client, csrf, account, browser, _, body = write_fixture("CREATE")
    browser.observe_access = lambda *args: AccessObservation(
        Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, NOW, "browser_capacity_deferred")
    sent = []
    browser.execute = lambda *args: sent.append(args) or pytest.fail("no external write allowed")
    response = mutate(client, "POST", "/executions", csrf, json=body)
    assert response.status_code == 202, response.text
    final=client.get(response.headers["location"])
    assert final.status_code == 200, final.text
    conforms("W04", final)
    wire,=final.json()["data"]["results"]
    assert wire["external_effect"] == "not_reached", wire
    assert "아직 외부 작업을 시작하지 않았습니다" in str(wire)
    work_id=int(response.headers["location"].rsplit("/",1)[1])
    assert not harness.db.operations.find_by_first_ref(work_id,OperationType.TASK,"CREATE_EXTERNAL")
    assert not sent
    assert client.get(response.headers["location"]).json()==final.json()
    assert not sent
