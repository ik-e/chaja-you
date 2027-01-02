"""Real service entrypoint W02/I01/W01/W03/W04 with synthetic own profile observer."""
from copy import deepcopy
from dataclasses import replace
from uuid import UUID

import pytest
import json
from app.adapters.browser.soomgo_education_write_candidate import compile_education_update
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import LocalSoomgoQuoteValidationSupport
from app.services.lesson.soomgo_education_candidate import EDUCATION_RECORDS_FIELD, native_education_projection
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import prepare
from tests.r03.test_soomgo_education_write_candidate_browser import REFERENCE, native, PUBLIC


@pytest.mark.parametrize("companion", [False, True])
@pytest.mark.parametrize("external_change", [False, True])
def test_education_actual_service_entrypoint(monkeypatch, companion, external_change, unknown_result=False):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    h, client, csrf, account, browser = setup()
    h.db.platforms.seed("숨고", "https://soomgo.com", REFERENCE)
    svc=h.app.state.services
    svc.support_policy=LocalSoomgoQuoteValidationSupport(svc.support_policy, REFERENCE,
        allow_profile_write=True, allow_quote_write=True)
    svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_import_projector(svc)
    compose_write_projection(svc)
    svc.write_admission=lambda uow,target,purpose:True
    facts={"SOOMGO-P06.1-F01":"Teacher","SOOMGO-P06.1-F02":"Music lessons",
           EDUCATION_RECORDS_FIELD:native_education_projection(native())}
    calls=[]

    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,
                items=[{"url":PUBLIC,"title":"Teacher","observation":{
                    "registration_status":{"state":"present","value":"registered","observed_at":NOW.isoformat()},
                    "exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},
                    "student_requests":{"state":"unsupported"}}}])
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,
            fields=[ObservedField("soomgo_form",FieldState.PRESENT,deepcopy(facts),"browser:2:aaaaaaaaaaaaaaaaaaaaaaaa"),
              ObservedField("registration_status",FieldState.PRESENT,"registered"),
              *(ObservedField(k,FieldState.NOT_APPLICABLE) for k in ("exposure_status","review","student_requests"))],
            items=[{"url":PUBLIC,"title":"Teacher"}])

    def execute(cmd,ref):
        compile_education_update(cmd,ref)
        calls.append(cmd)
        row=cmd.inputs[0]
        if facts[EDUCATION_RECORDS_FIELD]!=row["expected_previous"]:
            return AttemptEvidence(EffectState.NOT_REACHED,cmd.claim_record_id,reason_code="precondition_failed")
        facts[EDUCATION_RECORDS_FIELD]=deepcopy(row["value"])
        if unknown_result:
            from app.ports.external import WriteFailureStage
            return AttemptEvidence(EffectState.UNKNOWN,cmd.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,PUBLIC,cmd.expected_effects,
            [ObservedField(EDUCATION_RECORDS_FIELD,FieldState.PRESENT,row["value"],"browser:2:aaaaaaaaaaaaaaaaaaaaaaaa")])

    browser.observe=observe; browser.execute=execute
    read=accept(client,csrf,[{"platform_id":2}]); assert read.status_code==202,read.text
    imp=mutate(client,"POST","/imports",csrf,json={"work_id":read.json()["data"]["work_id"],
        "targets":[{"platform_id":2,"url":PUBLIC,"lesson_id":None}]})
    assert imp.status_code==202,imp.text
    result=client.get(imp.headers["location"]).json()["data"]["results"][0]
    assert result["result"]=="confirmed",result
    lid=UUID(result["lesson_id"])
    current=h.db.lessons.get(lid,account)
    old=deepcopy(current.applied[0]["content"])
    desired=deepcopy(old)
    desired["profile"]["credentials"][0]["description"]="학교: Example College\n전공: Composition"
    source_id=None
    if companion:
        from tests.r03.test_soomgo_quote_service_flow import seed_lesson
        desired["lesson"]={"title":"Quote-only title","description":"Quote-only description, do not write on profile."}
        source_id=seed_lesson(h,account,latest=desired)
    else:
        h.db.lessons.update(replace(current,latest=desired,version=current.version+1),current.version)
    detail=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}]); assert detail.status_code==202,detail.text
    observation=detail.json()["data"]["work_id"]
    if companion:
        input_row={"lesson_id":str(lid),"platform_id":2,"observation_work_id":observation,
                   "soomgo_profile_source_lesson_id":str(source_id)}
        resp=mutate(client,"POST","/preparations",csrf,json={"operation":"UPDATE","targets":[input_row]})
    else:
        resp=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=observation)
    assert resp.status_code==200,resp.text
    data=resp.json()["data"]; target=data["targets"][0]
    assert target["executable"],json.dumps(target,ensure_ascii=False)
    assert {i["field_id"] for i in target["changes"]} == {EDUCATION_RECORDS_FIELD}
    assert not calls
    if external_change:
        facts[EDUCATION_RECORDS_FIELD][1]["description"]="학교: Other College\n전공: External change"
    res=mutate(client,"POST","/executions",csrf,json={"preparation_id":data["preparation_id"],
        "targets":[{"lesson_id":str(lid),"platform_id":2}]})
    assert res.status_code==202,res.text
    ended=client.get(res.headers["location"]).json()["data"]["results"][0]
    if external_change:
        assert ended["external_effect"]=="not_reached",ended
        assert h.db.lessons.get(lid,account).applied[0]["content"]==old
    elif unknown_result:
        assert ended["external_effect"]=="unknown",ended
        assert h.db.lessons.get(lid,account).applied[0]["content"]==old
        changed=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
        blocked=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=changed.json()["data"]["work_id"])
        assert not blocked.json()["data"]["targets"][0]["executable"]
        facts[EDUCATION_RECORDS_FIELD]=deepcopy(old["profile"]["credentials"])
        restored=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
        approved=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=restored.json()["data"]["work_id"])
        assert approved.json()["data"]["targets"][0]["executable"],approved.text
        assert client.get(res.headers["location"]).json()["data"]["results"][0]["external_effect"]=="unknown"
        assert h.db.lessons.get(lid,account).applied[0]["content"]==old
    else:
        assert ended["external_effect"]=="confirmed" and ended["applied_update"]=="confirmed",ended
        applied=h.db.lessons.get(lid,account).applied[0]["content"]
        assert applied["profile"]["credentials"]==facts[EDUCATION_RECORDS_FIELD]
        assert applied["profile"]["summary"]==old["profile"]["summary"]
        assert applied.get("lesson",{})==old.get("lesson",{})
    assert len(calls)==1

def test_unknown_education_requires_exact_restored_baseline(monkeypatch):
    test_education_actual_service_entrypoint(monkeypatch, False, False, unknown_result=True)


def test_local_education_reference_never_selected_by_production_or_default_flags():
    from app.services.reference.service import local_soomgo_education_validation_enabled
    from app.adapters.browser.soomgo_quote import load_active_quote_reference, load_local_education_reference
    env = {"CHAJAYOU_DEPLOYMENT_ENV":"local", "CHAJAYOU_TEST_PREVIEW_ENABLED":"true",
           "CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"true",
           "CHAJAYOU_TEST_SOOMGO_EDUCATION_WORKBENCH_ENABLED":"true"}
    origin = ("http://127.0.0.1:15176",)
    assert local_soomgo_education_validation_enabled(env, origin)
    for env2 in ({**env,"CHAJAYOU_DEPLOYMENT_ENV":"development"},
                 {**env,"CHAJAYOU_TEST_SOOMGO_EDUCATION_WORKBENCH_ENABLED":"false"}):
        assert not local_soomgo_education_validation_enabled(env2,origin)
    assert not local_soomgo_education_validation_enabled(env,("https://allio.example",))
    assert load_active_quote_reference()["version"]==6
    assert load_local_education_reference()==REFERENCE

def test_local_candidate_reference_append_preserves_v6_and_is_idempotent():
    from app.adapters.browser.soomgo_quote import load_active_quote_reference
    from app.adapters.platform_seed.soomgo_education_local import append_local_education_reference
    h, client, csrf, account, browser = setup()
    old = load_active_quote_reference()
    h.db.platforms.seed("숨고","https://soomgo.com",old)
    factory=h.app.state.services.uow_factory
    env={"CHAJAYOU_DEPLOYMENT_ENV":"local","CHAJAYOU_TEST_PREVIEW_ENABLED":"true",
         "CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_EDUCATION_WORKBENCH_ENABLED":"true"}
    origin=("http://127.0.0.1:15176",)
    with pytest.raises(ValueError):
        append_local_education_reference(factory,{**env,"CHAJAYOU_DEPLOYMENT_ENV":"development"},origin)
    assert append_local_education_reference(factory,env,origin)=="inserted"
    assert append_local_education_reference(factory,env,origin)=="unchanged"
    rows=[r for r in h.db.platforms.list_all() if r.homepage_url=="https://soomgo.com"]
    refs={r.reference["version"]:r.reference for r in rows if r.reference}
    assert refs[6]==old and refs[7]==REFERENCE
