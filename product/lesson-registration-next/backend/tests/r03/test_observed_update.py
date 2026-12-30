from datetime import datetime, timezone, timedelta
from copy import deepcopy
from types import SimpleNamespace
import pytest

from app.services.preparation.observed_update import exact_observed_values, ObservationInvalid
from app.services.preparation.conversion import ConversionResult
from app.services.kmong_delta import derive_observed_edit, valid_observed_guard, DESCRIPTION, PRICE, TITLE_LIST, CATEGORIES, NAMES

NOW = datetime(2026,12,30,tzinfo=timezone.utc)
URL = "https://kmong.com/gig/123"
CATS = ["취미 레슨", "보컬·랩 레슨", "랩 레슨"]


def observation():
    return {"operation":"READ", "status":"ended", "results":[{"platform_id":1,"lesson_id":"lesson",
        "read_status":"confirmed","items":[{"url":URL,"platform_fields":[
            {"field_id":DESCRIPTION,"state":"present","value":{"state":"present","value":"실제 설명"},"observed_at":NOW.isoformat()},
            {"field_id":PRICE,"state":"present","value":{"state":"unknown"},"observed_at":NOW.isoformat()},
        ]}]}]}


def test_exact_nested_status_and_stale_wrong_target():
    assert exact_observed_values(observation(),1,"lesson",URL,NOW,kmong=True)[0] == {DESCRIPTION:"실제 설명"}
    with pytest.raises(ObservationInvalid): exact_observed_values(observation(),1,"lesson",URL,NOW+timedelta(minutes=16),kmong=True)
    with pytest.raises(ObservationInvalid): exact_observed_values(observation(),1,"lesson",URL+"/other",NOW,kmong=True)
    w=observation();w["results"][0]["items"][0]["platform_fields"].append(deepcopy(w["results"][0]["items"][0]["platform_fields"][0]))
    with pytest.raises(ObservationInvalid): exact_observed_values(w,1,"lesson",URL,NOW,kmong=True)


def make():
    actual={TITLE_LIST:"제목", **dict(zip(CATEGORIES,CATS)), NAMES:["기본"], DESCRIPTION:"외부 설명", PRICE:[150000],
            "KMONG-P08.3.1-F07":[60], "KMONG-OWNER-REGISTRATION-STATUS":"승인 전"}
    desired={**actual,DESCRIPTION:"새 설명",PRICE:[160000],"KMONG-P08.3.1-F07":[90]}
    rows=[{"field_id":k,"status":"READY","value":v,"applied_value":actual[k],
           "applied_diff":"SAME" if v==actual[k] else "CHANGED"} for k,v in desired.items()
          if k!="KMONG-OWNER-REGISTRATION-STATUS"]
    applied={"content":{"lesson":{"title":"제목","description":"오래된 DB 설명","packages":[{"title":"기본",
        "pricing":{"amount":130000,"minutes_per_class":45,"price_time_unit":"TOTAL","tax_included":True},
        "curriculum":{"items":[{"title":"기존 내용"}]}}]}}}
    lesson=SimpleNamespace(applied=[applied],materials=[])
    result=ConversionResult("COMPLETED","READY_FOR_APPROVAL",rows,[],{})
    return lesson,applied,result,actual


def test_multiple_fields_use_live_before_and_preserve_unrelated_values():
    lesson,applied,result,actual=make()
    rows,guard,values,index=derive_observed_edit(lesson,applied,result,actual)
    assert valid_observed_guard(guard)
    assert {r["field_id"] for r in rows}=={DESCRIPTION,PRICE,"KMONG-P08.3.1-F07"}
    assert guard["before"][PRICE]==[150000] and guard["before"][DESCRIPTION]=="외부 설명"
    assert values["packages"][0]["pricing"]["amount"]==160000
    assert values["packages"][0]["pricing"]["minutes_per_class"]==90
    assert values["packages"][0]["curriculum"]==applied["content"]["lesson"]["packages"][0]["curriculum"]
    assert index==0


def test_refuses_category_unknown_and_non_draft():
    lesson,applied,result,actual=make()
    altered=deepcopy(actual);altered["KMONG-OWNER-REGISTRATION-STATUS"]="판매중"
    assert derive_observed_edit(lesson,applied,result,altered) is None
    result.items[0]["applied_diff"]="UNKNOWN"
    assert derive_observed_edit(lesson,applied,result,actual) is None

def test_api_reads_real_before_values_then_prepares_multi_field_update(monkeypatch):
    import json
    from pathlib import Path
    from app.ports.external import ObservationEvidence, ObservationStatus, ObservedField, FieldState
    from app.services.preparation.engine import ConversionEngine, StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.main import compose_write_projection
    from tests.test_backend_candidate_conversion import _seed, _request
    from tests.r03.test_external_read import Browser, ReadSupport, accept
    from tests.r03.test_preparation import seed_lesson, linked, prepare
    from tests.r03.support import Harness, NOW
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda:NOW)
    seed=_seed("kmong")
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    prior=json.loads((Path(__file__).resolve().parents[1]/"fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    prior["lesson"]["packages"]=prior["lesson"]["packages"][:1]
    prior["lesson"]["packages"][0]["schedule"]=[{"location":{"mode":"ONLINE"}}]
    prior["lesson"]["packages"][0]["pricing"]["classroom_included"]=False
    prior["lesson"]["description"]="기존에 저장했던 상세 소개입니다. 기존 설명과 실제 외부에 입력된 값은 다를 수 있습니다." * 3
    actual=deepcopy(prior)
    actual["lesson"]["description"]="외부에서 변경한 상세 소개입니다. 실제 등록물에서 독립적으로 조회된 내용입니다." * 3
    actual["lesson"]["packages"][0]["pricing"]["amount"]=155000
    latest=deepcopy(prior)
    latest["lesson"]["description"]="새롭게 작성한 상세 소개입니다. 수강 목표와 제공하는 레슨 내용을 구체적으로 안내합니다." * 3
    latest["lesson"]["packages"][0]["pricing"]["amount"]=165000
    latest["lesson"]["packages"][0]["schedule"][0]["location"]["online_meeting_place"]="Zoom"
    req=_request(seed,latest=actual)
    form=engine.convert_form(actual,1,snapshot=req.snapshot,materials=[])
    fields={r["field_id"]:{"state":"present","value":r["value"]} for r in form.items if r.get("status")=="READY"}
    from app.services.kmong_delta import ONLINE_PLACE, ONLINE_MODE, OFFLINE_MODE
    fields[ONLINE_PLACE]={"state":"present","value":""}
    fields[ONLINE_MODE]={"state":"present","value":True}
    fields[OFFLINE_MODE]={"state":"present","value":False}
    browser=Browser()
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},converter=engine,
              external_access=browser,external_commands=browser,support_policy=ReadSupport())
    compose_write_projection(h.app.state.services)
    h.db.platforms.seed("Kmong","https://kmong.com",seed["reference"])
    client,csrf,account=h.sign_in()
    lid=seed_lesson(h,account,latest=latest,applied=[linked(URL,1,prior)])
    browser.observe=lambda account_id,target,scope,ref,work: ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,
       fields=(ObservedField("title",FieldState.PRESENT,prior["lesson"]["title"],"fixture:title"),
               ObservedField("registration_status",FieldState.PRESENT,"승인 전","fixture:status"),
               ObservedField("exposure_status",FieldState.UNSUPPORTED),
               ObservedField("review",FieldState.UNSUPPORTED),
               ObservedField("student_requests",FieldState.UNSUPPORTED),
               ObservedField("kmong_form",FieldState.PRESENT,fields,"browser:1:aaaaaaaaaaaaaaaaaaaaaaaa")),
       items=[{"url":URL,"title":prior["lesson"]["title"],"observation":{"registration_status":{"state":"present","value":"승인 전","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}],observed_at=NOW)
    read=accept(client,csrf,[{"platform_id":1,"lesson_id":str(lid)}])
    assert read.status_code==202,read.text
    read_id=read.json()["data"]["work_id"]
    status=client.get(read.headers["location"]).json()["data"]
    assert status["results"][0]["read_status"]=="confirmed", status
    response=prepare((client,csrf,account),"UPDATE",(lid,1),observation_work_id=read_id)
    assert response.status_code==200,response.text
    target=response.json()["data"]["targets"][0]
    assert target["executable"], json.dumps(target,ensure_ascii=True)
    changes={r["field_id"]:r for r in target["changes"]}
    assert set(changes)=={DESCRIPTION,PRICE,ONLINE_PLACE}
    assert changes[DESCRIPTION]["before"]==actual["lesson"]["description"]
    assert changes[PRICE]["before"][0]==155000
    assert h.db.lessons.get(lid,account).latest==latest
    # W03 accepts exactly the two approved values; the fixture executor verifies
    # before/after and reports independent readback without any external network.
    from app.ports.external import AttemptEvidence, EffectState
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.browser.write_plan import compile_write_plan
    from tests.r03.support import mutate
    h.app.state.services.write_admission=lambda *_: True
    calls=[]
    def execute(command,reference):
        guard=ReferenceBrowserWriter._normal_delta_guard(command)
        assert guard["version"]==2 and not command.materials
        assert set(guard["after"])=={DESCRIPTION,PRICE,ONLINE_PLACE}
        plan=compile_write_plan(command,reference,own_list_links=[
            "https://kmong.com/my-gigs/edit/123?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
        assert {r.field_id for r in plan.inputs}=={DESCRIPTION,PRICE,ONLINE_PLACE}
        for key,value in guard["before"].items():
            assert fields[key]["value"]==value
        for key,value in guard["after"].items():
            fields[key]["value"]=value
        calls.append(command)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects,
             tuple(ObservedField(i["field_id"],FieldState.PRESENT,i["value"],"fixture:verified") for i in command.inputs))
    browser.execute=execute
    accepted=mutate(client,"POST","/executions",csrf,json={"preparation_id":response.json()["data"]["preparation_id"],
        "targets":[{"lesson_id":str(lid),"platform_id":1}]})
    assert accepted.status_code==202,accepted.text
    ended=client.get(accepted.headers["location"]).json()["data"]["results"][0]
    assert ended["external_effect"]==ended["applied_update"]=="confirmed",ended
    assert len(calls)==1
    stored=h.db.lessons.get(lid,account)
    assert stored.latest==latest
    assert stored.applied[0]["content"]["lesson"]["description"]==latest["lesson"]["description"]
    assert stored.applied[0]["content"]["lesson"]["packages"][0]["pricing"]["amount"]==165000
    assert fields[DESCRIPTION]["value"]==latest["lesson"]["description"]
    assert stored.applied[0]["content"]["lesson"]["packages"][0]["schedule"][0]["location"]["online_meeting_place"]=="Zoom"
    assert fields[ONLINE_PLACE]["value"]=="Zoom"
    read=accept(client,csrf,[{"platform_id":1,"lesson_id":str(lid)}])
    assert read.status_code==202,read.text
    response=prepare((client,csrf,account),"UPDATE",(lid,1),observation_work_id=read.json()["data"]["work_id"])
    target=response.json()["data"]["targets"][0]
    assert target["update_status"]=="no_change" and not target["executable"],target
    assert len(calls)==1


def test_online_place_blank_to_value_native_delta():
    from types import SimpleNamespace
    from app.services.kmong_delta import ONLINE_PLACE, ONLINE_MODE, OFFLINE_MODE, derive_observed_edit, valid_observed_guard
    from app.services.preparation.conversion import ConversionResult
    lesson,applied,result,actual=make()
    # The exact owner/editor returns the input's empty string, not UNKNOWN.
    actual[ONLINE_MODE]=True
    actual[OFFLINE_MODE]=False
    actual[ONLINE_PLACE]=""
    rows=[{**r,"value":actual[r["field_id"]],"applied_diff":"SAME"} for r in result.items]
    rows.append({"field_id":ONLINE_PLACE,"status":"READY","value":"Zoom","applied_value":"","applied_diff":"CHANGED"})
    result=ConversionResult("COMPLETED","READY_FOR_APPROVAL",rows,[],{})
    selected,guard,values,_=derive_observed_edit(lesson,applied,result,actual)
    assert valid_observed_guard(guard)
    assert [r["field_id"] for r in selected]==[ONLINE_PLACE]
    assert guard["before"][ONLINE_PLACE]=="" and guard["after"][ONLINE_PLACE]=="Zoom"
    assert guard["context"]=={ONLINE_MODE:True,OFFLINE_MODE:False}
    assert values["packages"][0]["schedule"]==[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}]
    assert values["platform_source"]["kmong"]["common_location"]["online_meeting_place"]=="Zoom"
    assert values["packages"][0]["pricing"]["amount"]==130000
    changed=deepcopy(actual);changed[OFFLINE_MODE]=True
    assert derive_observed_edit(lesson,applied,result,changed) is None
