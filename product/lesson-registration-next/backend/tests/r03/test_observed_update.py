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



def curriculum_case():
    from app.services.kmong_delta import CURRICULUM, CURRICULUM_IMAGE
    lesson, applied, result, actual = make()
    old = ["기존 내용"]
    new = ["수정된 내용"]
    actual.update({CURRICULUM:old, CURRICULUM_IMAGE:[{"row_index":0,"file_name":"stored.png"}]})
    lesson.materials=[{"url":"https://files.example.test/curriculum.png","purpose":"curriculum_image",
        "targets":["/latest/lesson/packages/0/curriculum/items/0","/applied/0/content/lesson/packages/0/curriculum/items/0"]}]
    result.items.append({"field_id":CURRICULUM,"status":"READY","value":new,"applied_value":old,"applied_diff":"CHANGED"})
    return lesson,applied,result,actual


def test_curriculum_same_row_edit_preserves_image_and_other_package_values():
    from app.services.kmong_delta import CURRICULUM, CURRICULUM_IMAGE, COMMON_TEXT
    lesson,applied,result,actual=curriculum_case()
    for field in COMMON_TEXT:
        actual[field]="Old common text"
        result.items.append({"field_id":field,"status":"READY","value":"New common text","applied_value":actual[field],"applied_diff":"CHANGED"})
    applied["content"]["lesson"]["platform_source"]={"kmong":{"common_location":{"online":True}}}
    rows,guard,values,_=derive_observed_edit(lesson,applied,result,actual)
    assert valid_observed_guard(guard)
    assert guard["context"][CURRICULUM_IMAGE]==actual[CURRICULUM_IMAGE]
    assert guard["after"][CURRICULUM]==["수정된 내용"]
    assert values["packages"][0]["curriculum"]=={"items":[{"title":"수정된 내용"}]}
    assert values["platform_source"]["kmong"]=={"common_location":{"online":True},"service_process":"New common text","common_preparation":"New common text"}
    assert values["packages"][0]["pricing"]["amount"]==160000
    assert lesson.materials[0]["targets"]==["/latest/lesson/packages/0/curriculum/items/0","/applied/0/content/lesson/packages/0/curriculum/items/0"]


@pytest.mark.parametrize("invalid",["missing_image", "row_count", "wrong_image_row", "ambiguous_inverse", "wrong_name"])
def test_curriculum_delta_refuses_unproven_row_identity(invalid):
    from app.services.kmong_delta import CURRICULUM, CURRICULUM_IMAGE
    lesson,applied,result,actual=curriculum_case()
    if invalid=="missing_image": actual.pop(CURRICULUM_IMAGE)
    elif invalid=="row_count": result.items[-1]["value"].append("new row")
    elif invalid=="wrong_image_row": actual[CURRICULUM_IMAGE][0]["row_index"]=1
    elif invalid=="ambiguous_inverse": applied["content"]["lesson"]["packages"][0]["curriculum"]["stages"]=[{"title":"stage","item_indices":[0]}]
    elif invalid=="wrong_name": actual[NAMES]=["different"]
    assert derive_observed_edit(lesson,applied,result,actual) is None


@pytest.mark.parametrize("invalid",[None,"different_count","reversed_time","missing_field","ambiguous_source"])
def test_timetable_existing_row_consistent_triplet(invalid):
    from app.services.kmong_delta import TIMETABLE
    lesson,applied,result,actual=make()
    day,start,end=TIMETABLE
    actual.update({day:["수"],start:["18:00"],end:["20:00"]})
    proposed={day:["목"],start:["18:30"],end:["20:00"]}
    if invalid=="different_count": proposed[day].append("금")
    if invalid=="reversed_time": proposed[start]=["21:00"]
    for k in TIMETABLE:
        result.items.append({"field_id":k,"status":"READY","value":proposed[k],"applied_value":actual[k],"applied_diff":"CHANGED" if proposed[k]!=actual[k] else "SAME"})
    prior=[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"},"available_times":[{"day":"WED","start":"18:00","end":"20:00"}]}]
    applied["content"]["lesson"]["packages"][0]["schedule"]=prior
    if invalid=="missing_field": actual.pop(end)
    if invalid=="ambiguous_source": prior.append({"available_times":[{"day":"FRI","start":"10:00","end":"11:00"}]})
    edit=derive_observed_edit(lesson,applied,result,actual)
    if invalid: assert edit is None
    else:
        rows,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert guard["context"][end]==["20:00"]
        assert values["packages"][0]["schedule"]==[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"},"available_times":[{"day":"THU","start":"18:30","end":"20:00"}]}]


@pytest.mark.parametrize("invalid",[None,"changed_count","stale_summary","ambiguous_names"])
def test_existing_name_and_summary_rows_map_without_losing_other_facts(invalid):
    from app.services.kmong_delta import SUMMARY_LISTS
    lesson,applied,result,actual=make()
    audience,service,ready=SUMMARY_LISTS
    actual.update({audience:["초보자"],service:["발성"],ready:["물"]})
    prior=applied["content"]["lesson"]
    prior["summary"]="제공 방식: 개인레슨\n대상자: 초보자\n서비스 내용: 발성\n준비물: 물"
    prior["packages"][0]["preparations"]=["물"]
    for row in result.items:
        if row["field_id"]==NAMES:row.update(value=["새 기본"],applied_diff="CHANGED")
    for k,v in ((audience,["입문자"]),(service,["기초 발성"]),(ready,["필기구"])):
        result.items.append({"field_id":k,"status":"READY","value":v,"applied_value":actual[k],"applied_diff":"CHANGED"})
    if invalid=="changed_count":result.items[-1]["value"].append("물")
    if invalid=="stale_summary":prior["summary"]="대상자: 다른 값"
    if invalid=="ambiguous_names":actual[NAMES]=["다른 이름"]
    edit=derive_observed_edit(lesson,applied,result,actual)
    if invalid:assert edit is None
    else:
        _,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert values["packages"][0]["title"]=="새 기본"
        assert values["packages"][0]["preparations"]==["필기구"]
        assert values["summary"]=="제공 방식: 개인레슨\n대상자: 입문자\n서비스 내용: 기초 발성\n준비물: 필기구"


@pytest.mark.parametrize("direction",["group","individual","unknown"])
def test_summary_type_inverse_never_invents_group_bounds(direction):
    from app.services.kmong_delta import SUMMARY_TYPE
    lesson,applied,result,actual=make()
    prior=applied["content"]["lesson"]
    old,new=("개인레슨","그룹교육") if direction=="group" else ("그룹교육","개인레슨") if direction=="individual" else ("개인레슨","미확인")
    prior["summary"]="제공 방식: "+old+"\n대상자: 초보자"
    prior["packages"][0]["participants"]={"description":"초보자",**({"min":1,"max":1} if old=="개인레슨" else {})}
    actual[SUMMARY_TYPE]=old
    result.items.append({"field_id":SUMMARY_TYPE,"status":"READY","value":new,"applied_value":old,"applied_diff":"CHANGED"})
    edit=derive_observed_edit(lesson,applied,result,actual)
    if direction=="unknown":assert edit is None
    else:
        _,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert values["summary"]=="제공 방식: "+new+"\n대상자: 초보자"
        expected={"description":"초보자",**({"min":1,"max":1} if new=="개인레슨" else {})}
        assert values["packages"][0]["participants"]==expected

@pytest.mark.parametrize("invalid", [None, "different_region", "non_negotiable", "unknown_detail", "stale_projection", "duplicate_offline"])
def test_observed_offline_detail_preserves_same_region_and_other_schedule(invalid):
    from app.services.kmong_delta import OFFLINE_MODE, ONLINE_MODE, OFFLINE_REGION, OFFLINE_NEGOTIABLE, OFFLINE_DETAIL
    lesson,applied,result,actual=make()
    actual.update({OFFLINE_MODE:True,ONLINE_MODE:True,OFFLINE_NEGOTIABLE:True,OFFLINE_REGION:"관악/동작",OFFLINE_DETAIL:"서울대"})
    prior=applied["content"]["lesson"]
    prior["platform_source"]={"kmong":{"common_location":{"offline":True,"online":True,"region":"관악/동작","detail":"서울대","negotiable":True,"online_meeting_place":"Zoom"}}}
    schedule=[{"location":{"mode":"IN_PERSON","region":"관악/동작 서울대","negotiable":True,"address_visibility":"REGION_ONLY"},"available_times":[{"day":"THU","start":"18:30","end":"20:30"}]},{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}]
    prior["packages"][0]["schedule"]=schedule
    proposed="신림" if invalid!="unknown_detail" else "미확인"
    result.items.append({"field_id":OFFLINE_DETAIL,"status":"READY","value":proposed,"applied_value":"서울대","applied_diff":"CHANGED"})
    if invalid=="different_region":actual[OFFLINE_REGION]="강남/서초"
    if invalid=="non_negotiable":actual[OFFLINE_NEGOTIABLE]=False
    if invalid=="stale_projection":prior["platform_source"]["kmong"]["common_location"]["detail"]="사당"
    if invalid=="duplicate_offline":schedule.append(deepcopy(schedule[0]))
    edit=derive_observed_edit(lesson,applied,result,actual)
    if invalid:
        assert edit is None
    else:
        rows,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert guard["context"]=={OFFLINE_MODE:True,ONLINE_MODE:True,OFFLINE_NEGOTIABLE:True,OFFLINE_REGION:"관악/동작"}
        assert values["packages"][0]["schedule"][0]["location"]["region"]=="관악/동작 신림"
        assert values["packages"][0]["schedule"][0]["available_times"]==schedule[0]["available_times"]
        assert values["packages"][0]["schedule"][1]==schedule[1]
        assert values["platform_source"]["kmong"]["common_location"]["detail"]=="신림"
        assert values["platform_source"]["kmong"]["common_location"]["online_meeting_place"]=="Zoom"

@pytest.mark.parametrize("invalid",[None,"not_absent","wrong_switch","wrong_source","missing_pair"])
def test_address_activation_requires_known_negotiation_and_absent_address(invalid):
    from app.services.kmong_delta import OFFLINE_MODE, ONLINE_MODE, OFFLINE_REGION, OFFLINE_NEGOTIABLE, OFFLINE_DETAIL, OFFLINE_ADDRESS
    lesson,applied,result,actual=make()
    actual.update({OFFLINE_MODE:True,ONLINE_MODE:True,OFFLINE_NEGOTIABLE:True,OFFLINE_REGION:"관악/동작",OFFLINE_DETAIL:"신림"})
    prior=applied["content"]["lesson"]
    prior["platform_source"]={"kmong":{"common_location":{"offline":True,"online":True,"region":"관악/동작","detail":"신림","negotiable":True,"online_meeting_place":"Zoom"}}}
    schedule=[{"location":{"mode":"IN_PERSON","region":"관악/동작 신림","negotiable":True,"address_visibility":"REGION_ONLY"},"available_times":[{"day":"THU","start":"18:30","end":"20:30"}]},{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}]
    prior["packages"][0]["schedule"]=schedule
    result.items.append({"field_id":OFFLINE_NEGOTIABLE,"status":"READY","value":False,"applied_value":True,"applied_diff":"CHANGED"})
    result.items.append({"field_id":OFFLINE_ADDRESS,"status":"READY","value":"QA test address","applied_value":None,"applied_diff":"CHANGED"})
    if invalid=="not_absent":actual[OFFLINE_ADDRESS]="Different"
    if invalid=="wrong_switch":actual[OFFLINE_NEGOTIABLE]=False
    if invalid=="wrong_source":schedule[0]["location"]["address"]="Existing"
    if invalid=="missing_pair":result.items.pop()
    edit=derive_observed_edit(lesson,applied,result,actual)
    if invalid:
        assert edit is None
    else:
        _,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert guard["before"][OFFLINE_ADDRESS] is None
        assert guard["after"][OFFLINE_NEGOTIABLE] is False
        assert values["packages"][0]["schedule"][0]["location"]=={"mode":"IN_PERSON","region":"관악/동작 신림","negotiable":False,"address_visibility":"FULL_ADDRESS","address":"QA test address"}
        assert values["packages"][0]["schedule"][0]["available_times"]==schedule[0]["available_times"]
        assert values["platform_source"]["kmong"]["common_location"]["address"]=="QA test address"

@pytest.mark.parametrize("invalid",[None,"unknown_detail","missing_detail_change","stale_address"])
def test_pinned_region_transition_keeps_nonnegotiated_address(invalid):
    from app.services.kmong_delta import OFFLINE_MODE, ONLINE_MODE, OFFLINE_REGION, OFFLINE_NEGOTIABLE, OFFLINE_DETAIL, OFFLINE_ADDRESS
    lesson,applied,result,actual=make()
    actual.update({OFFLINE_MODE:True,ONLINE_MODE:True,OFFLINE_NEGOTIABLE:False,OFFLINE_REGION:"관악/동작",OFFLINE_DETAIL:"신림",OFFLINE_ADDRESS:"QA address"})
    prior=applied["content"]["lesson"]
    prior["platform_source"]={"kmong":{"common_location":{"offline":True,"online":True,"region":"관악/동작","detail":"신림","negotiable":False,"address":"QA address","online_meeting_place":"Zoom"}}}
    schedule=[{"location":{"mode":"IN_PERSON","region":"관악/동작 신림","negotiable":False,"address_visibility":"FULL_ADDRESS","address":"QA address"}},{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}]
    prior["packages"][0]["schedule"]=schedule
    result.items.extend([{"field_id":OFFLINE_REGION,"status":"READY","value":"강남/서초","applied_value":"관악/동작","applied_diff":"CHANGED"},{"field_id":OFFLINE_DETAIL,"status":"READY","value":"강남" if invalid!="unknown_detail" else "미확인","applied_value":"신림","applied_diff":"CHANGED"}])
    if invalid=="missing_detail_change":result.items.pop()
    if invalid=="stale_address":actual[OFFLINE_ADDRESS]="Different"
    edit=derive_observed_edit(lesson,applied,result,actual)
    if invalid:assert edit is None
    else:
        _,guard,values,_=edit
        assert valid_observed_guard(guard)
        assert guard["context"][OFFLINE_ADDRESS]=="QA address"
        assert values["packages"][0]["schedule"][0]["location"]["region"]=="강남/서초 강남"
        assert values["packages"][0]["schedule"][0]["location"]["address"]=="QA address"
        assert values["platform_source"]["kmong"]["common_location"]["region"]=="강남/서초"
