
"""W02→I01→W01 DELETE→W03→W04; partial, title-only TEMP import and safe removal."""
from uuid import uuid4
import pytest
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservationEvidence, ObservationScope, ObservationStatus, ObservedField, WriteFailureStage
from app.ports.types import ExternalDetail, LessonRow, LinkedDetail, Purpose
from app.services.import_projection import VerifiedDetailImportProjector
from tests.r03.support import NOW, conforms, mutate
from tests.r03.test_external_read import URL
from tests.r03.test_import_execution import listed_import

@pytest.mark.parametrize("confirmed", [True,False])
def test_import_temp_then_delete_only_this_link(confirmed):
    harness,client,csrf,account,browser,source=listed_import()
    lesson_id=uuid4()
    latest={"lesson":{"title":"Full lesson"}}
    harness.db.lessons.insert(LessonRow(lesson_id,1,account,None,latest,None,[],NOW,NOW,None))
    def observe(owner,target,scope,reference,work):
        assert owner==account and target==ExternalDetail(1,URL) and scope is ObservationScope.DETAIL
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,fields=(
            ObservedField("title",FieldState.PRESENT,"Verified temporary title","fixture:title"),
            ObservedField("description",FieldState.UNSUPPORTED,None,"fixture:unsupported"),
        ),observed_at=NOW)
    browser.observe=observe
    services=harness.app.state.services
    services.import_projector=VerifiedDetailImportProjector()
    services.write_admission=lambda uow,target,purpose:True
    response=mutate(client,"POST","/imports",csrf,json={"work_id":source,"targets":[{"platform_id":1,"url":URL,"lesson_id":str(lesson_id)}]})
    assert response.status_code==202
    imported=client.get(response.headers["location"])
    conforms("W04",imported)
    assert imported.json()["data"]["results"][0]["result"]=="confirmed"
    row=harness.db.lessons.get(lesson_id,account)
    assert row.latest==latest and row.applied[0]["content"]=={"lesson":{"title":"Verified temporary title"}}
    prepared=mutate(client,"POST","/preparations",csrf,json={"operation":"DELETE","targets":[{"lesson_id":str(lesson_id),"platform_id":1}]})
    assert prepared.status_code==200
    target=prepared.json()["data"]["targets"][0]
    assert target["executable"] and target["target_url"]==URL and target["effects"]==["EXTERNAL_DELETE"]
    calls=[]
    def execute(command,reference):
        calls.append(command)
        assert command.target==LinkedDetail(1,lesson_id,URL) and command.purpose is Purpose.DELETE
        return AttemptEvidence(EffectState.CONFIRMED if confirmed else EffectState.UNKNOWN,command.claim_record_id,
                               url=URL,effects=("EXTERNAL_DELETE",) if confirmed else (),
                               reason_code=None if confirmed else "response_lost",failure_stage=None if confirmed else WriteFailureStage.SAVE)
    browser.execute=execute
    response=mutate(client,"POST","/executions",csrf,json={"preparation_id":prepared.json()["data"]["preparation_id"],"targets":[{"lesson_id":str(lesson_id),"platform_id":1}]})
    assert response.status_code==202
    result=client.get(response.headers["location"])
    conforms("W04",result)
    wire=result.json()["data"]["results"][0]
    assert wire["external_effect"]==("confirmed" if confirmed else "unknown")
    assert wire["applied_update"]==("confirmed" if confirmed else "not_required")
    row=harness.db.lessons.get(lesson_id,account)
    assert row.latest==latest and row.retired_at is None
    assert bool(row.applied) is not confirmed
    assert len(calls)==1
