"""Exact media-only replacement contract; no external traffic."""
from copy import deepcopy
from types import SimpleNamespace
from uuid import UUID
import pytest
from app.services.kmong_media_delta import FIELD,ROLE,derive_media_edit,valid_media_guard,media_routes_match,confirmed_media_replacement
from app.services.kmong_delta import TITLE_LIST,CATEGORIES,DESCRIPTION
from app.services.preparation.conversion import ConversionResult
from app.services.lesson.materials import approved_material_routes_match

OLD="https://materials.example.test/materials/11111111-1111-4111-8111-111111111111"
NEW="https://materials.example.test/materials/22222222-2222-4222-8222-222222222222"
DETAIL="https://materials.example.test/materials/33333333-3333-4333-8333-333333333333"
APPLIED="/applied/0/content/lesson"

@pytest.mark.parametrize("invalid",[None,"multi_cover","other_media_changed","changed_text","wrong_owner_status","missing_gallery","bad_gallery","missing_file"])
def test_media_delta_only_replaces_approved_cover(invalid):
    materials=[{"url":OLD,"purpose":ROLE,"targets":[APPLIED,"/draft/lesson"]},{"url":NEW,"purpose":ROLE,"targets":["/latest/lesson"]},{"url":DETAIL,"purpose":"detail_image","targets":[APPLIED,"/latest/lesson"]}]
    applied={"url":"https://kmong.com/gig/123"}
    lesson=SimpleNamespace(materials=materials,applied=[applied])
    actual={TITLE_LIST:"title",**dict(zip(CATEGORIES,["A","B","C"])),DESCRIPTION:"same",FIELD:[{"file_name":"old.png","url":"https://static.cdn.kmong.com/gigs/old.png"}],"KMONG-OWNER-REGISTRATION-STATUS":"승인 전"}
    result=ConversionResult("COMPLETED","READY_FOR_APPROVAL",[
        {"field_id":FIELD,"status":"READY","value":[NEW],"applied_diff":"CHANGED"},
        {"field_id":DESCRIPTION,"status":"READY","value":"same","applied_diff":"SAME"}],[],{})
    files=[{"url":NEW,"file_id":"22222222-2222-4222-8222-222222222222","sha256":"x"}]
    if invalid=="multi_cover":materials.append({"url":"https://other.test/file","purpose":ROLE,"targets":["/latest/lesson"]})
    if invalid=="other_media_changed":materials[-1]["targets"]=[APPLIED]
    if invalid=="changed_text":result.items[-1]["applied_diff"]="CHANGED"
    if invalid=="wrong_owner_status":actual["KMONG-OWNER-REGISTRATION-STATUS"]="판매중"
    if invalid=="missing_gallery":actual.pop(FIELD)
    if invalid=="bad_gallery":actual[FIELD][0]["url"]="https://example.com/old.png"
    if invalid=="missing_file":files=[]
    edit=derive_media_edit(lesson,applied,result,actual,files)
    if invalid:assert edit is None
    else:
        row,guard,selected=edit
        assert valid_media_guard(guard) and selected==files
        basis={"pins":{"kmong_delta_guard":guard},"plan_items":[{**row,"kmong_delta_guard":guard,"expected_previous":guard["before"]}],"material_files":files}
        assert media_routes_match(materials,basis) and approved_material_routes_match(materials,basis,"UPDATE","https://kmong.com")
        updated=confirmed_media_replacement(materials,basis,0)
        assert updated[0]["targets"]==["/draft/lesson"]
        assert updated[1]["targets"]==["/latest/lesson",APPLIED]
        assert updated[2]==materials[2]
        with pytest.raises(ValueError):confirmed_media_replacement(materials,basis,1)

@pytest.mark.parametrize("outcome",["confirmed","unknown_match","unknown_mismatch","unknown_context","detail_confirmed","detail_unpinned","video_confirmed","video_unpinned","curriculum_confirmed","curriculum_unpinned","curriculum_unknown_unchanged","curriculum_unknown_changed","video_unknown_match","video_unknown_mismatch"])
def test_media_cover_full_api_and_storage_commit(monkeypatch,outcome):
    from dataclasses import replace
    from pathlib import Path
    from io import BytesIO
    import json,base64,hashlib
    from uuid import UUID, uuid4
    from PIL import Image
    from app.ports.storage import ObjectFacts
    from app.ports.external import ObservationEvidence, ObservationStatus, ObservedField, FieldState, AttemptEvidence, EffectState
    from app.services.preparation.engine import ConversionEngine,StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.services.kmong_media_delta import DETAIL_FIELD, VIDEO_FIELD, CURRICULUM_FIELD, CURRICULUM_DELETE
    detail=outcome.startswith("detail_")
    video=outcome.startswith("video_")
    curriculum=outcome.startswith("curriculum_")
    field=CURRICULUM_FIELD if curriculum else VIDEO_FIELD if video else DETAIL_FIELD if detail else FIELD
    role="curriculum_image" if curriculum else "intro_video" if video else "detail_image" if detail else ROLE
    latest_target="/latest/lesson/packages/0/curriculum/items/0" if curriculum else "/latest/lesson"
    applied_target=APPLIED+"/packages/0/curriculum/items/0" if curriculum else APPLIED
    from app.main import compose_write_projection
    from tests.r03.fakes import FakeStorage
    from tests.r03.test_external_read import Browser,ReadSupport,accept
    from tests.r03.test_preparation import seed_lesson,linked,prepare
    from tests.r03.support import Harness,NOW,mutate
    from tests.test_backend_candidate_conversion import _seed,_request
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    seed=_seed("kmong");engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    if outcome in ("detail_confirmed","video_confirmed","curriculum_confirmed","curriculum_unknown_unchanged","curriculum_unknown_changed","video_unknown_match","video_unknown_mismatch"):
        from app.adapters.platform_seed.kmong_media_candidate import candidate_seed
        seed=deepcopy(seed)
        seed["reference"]=candidate_seed().reference
    browser=Browser();storage=FakeStorage()
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true","MATERIALS_BASE_URL":"https://materials.test"},storage=storage,converter=engine,external_access=browser,external_commands=browser,support_policy=ReadSupport())
    compose_write_projection(h.app.state.services)
    h.db.platforms.seed("Kmong","https://kmong.com",seed["reference"])
    client,csrf,account=h.sign_in()
    prior=json.loads((Path(__file__).resolve().parents[1]/"fixtures/kmong-lesson-fixture.json").read_text(encoding="utf8"))
    prior["lesson"]["packages"]=prior["lesson"]["packages"][:1]
    prior["lesson"]["packages"][0]["schedule"]=[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}]
    prior["lesson"]["packages"][0]["pricing"]["classroom_included"]=False
    lid=seed_lesson(h,account,latest=prior,applied=[linked("https://kmong.com/gig/123",1,prior)])
    if outcome.startswith(("curriculum_unknown","video_unknown")):
        monkeypatch.setattr("app.adapters.platform_seed.kmong_media_candidate.QA_URL","https://kmong.com/gig/123")
        monkeypatch.setattr("app.adapters.platform_seed.kmong_media_candidate.QA_LESSON",str(lid))
    def asset(color,targets):
        fid=uuid4()
        if video:
            data=b"\x00\x00\x00\x0cftypisom"+color.encode()
        else:
            im=BytesIO();Image.new("RGB",(652,488),color).save(im,format="PNG");data=im.getvalue()
        storage.final[(account,fid)]=(data,ObjectFacts("v1",len(data),base64.b64encode(hashlib.sha256(data).digest()).decode(),"video/mp4" if video else "image/png",NOW))
        return {"url":f"https://materials.test/materials/{fid}","purpose":role,"targets":targets}
    old=asset("red",[applied_target]);new=asset("blue",[latest_target])
    row=h.db.lessons.get(lid,account);h.db.lessons.update(replace(row,materials=[old,new],version=2),1)
    req=_request(seed,latest=prior)
    form=engine.convert_form(prior,1,snapshot=req.snapshot,materials=[{**new,"media_type":"video/mp4" if video else "image/png","size_bytes":1000,"width":652,"height":488}])
    fields={r["field_id"]:{"state":"present","value":r["value"]} for r in form.items if r.get("status")=="READY"}
    fields[field]={"state":"present","value":[{"row_index":0,"file_name":"old.png"}] if curriculum else [{"file_name":"old.mp4"}] if video else [{"file_name":"old.png","url":"https://static.cdn.kmong.com/gigs/old.png"}]}
    fields["KMONG-P08.2.1-F01"]={"state":"present","value":False}
    url="https://kmong.com/gig/123"
    title=prior["lesson"]["title"]
    browser.observe=lambda account_id,target,scope,ref,work:ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,fields=(
        ObservedField("title",FieldState.PRESENT,title,"fixture:title"),ObservedField("registration_status",FieldState.PRESENT,"승인 전","fixture:status"),ObservedField("exposure_status",FieldState.UNSUPPORTED),ObservedField("review",FieldState.UNSUPPORTED),ObservedField("student_requests",FieldState.UNSUPPORTED),ObservedField("kmong_form",FieldState.PRESENT,fields,"browser:1:aaaaaaaaaaaaaaaaaaaaaaaa")),
        items=[{"url":url,"title":title,"observation":{"registration_status":{"state":"present","value":"승인 전","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}],observed_at=NOW)
    h.app.state.services.write_admission=lambda *_:True
    read=accept(client,csrf,[{"platform_id":1,"lesson_id":str(lid)}])
    assert read.status_code==202,read.text
    prep=prepare((client,csrf,account),"UPDATE",(lid,1),observation_work_id=read.json()["data"]["work_id"])
    assert prep.status_code==200,prep.text
    target=prep.json()["data"]["targets"][0]
    if outcome in ("detail_unpinned","video_unpinned","curriculum_unpinned"):
        assert not target["executable"]
        return
    assert target["executable"],target
    assert [x["field_id"] for x in target["changes"]]==[field]
    called=[]
    def execute(command,reference):
        guard=ReferenceBrowserWriter._normal_delta_guard(command)
        assert guard["version"]==3 and len(command.materials)==1
        assert guard["before"]==fields[field]["value"]
        called.append(command)
        if outcome=="curriculum_unknown_unchanged":
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="response_lost")
        fields[field]["value"]=[{"row_index":0,"file_name":"new.png"}] if curriculum else [{"file_name":"new.mp4"}] if video else [{"file_name":"new.png","url":"https://static.cdn.kmong.com/gigs/new.png"}]
        if outcome not in ("confirmed","detail_confirmed","video_confirmed","curriculum_confirmed"):
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="save_unconfirmed")
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,url,command.expected_effects,(ObservedField(field,FieldState.PRESENT,[new["url"]],"fixture:verified"),))
    browser.execute=execute
    work=mutate(client,"POST","/executions",csrf,json={"preparation_id":prep.json()["data"]["preparation_id"],"targets":[{"lesson_id":str(lid),"platform_id":1}]})
    assert work.status_code==202,work.text
    result=client.get(work.headers["location"]).json()["data"]["results"][0]
    if outcome in ("confirmed","detail_confirmed","video_confirmed","curriculum_confirmed"):
        assert result["external_effect"]==result["applied_update"]=="confirmed",result
    else:
        assert result["external_effect"]=="unknown",result
        assert h.db.lessons.get(lid,account).materials==[old,new]
        from app.services.work_status import external_write_scope, active_external_write_scope
        from app.services.transaction import run_read
        scope=external_write_scope(account,1,lid,url)
        blocked=lambda: run_read(h.app.state.services.uow_factory,lambda uow: active_external_write_scope(uow,scope))
        assert blocked()
        checksum=storage.final[(account,UUID(new["url"].rsplit("/",1)[1]))][1].sha256
        h.app.state.services.observed_image_checksum=lambda observed: checksum if outcome!="unknown_mismatch" else "wrong"
        h.app.state.services.observed_video_checksum=lambda observed: checksum if outcome=="video_unknown_match" else "wrong"
        if outcome=="unknown_context":
            fields["KMONG-P08.2-F01"]["value"]="external unrelated change"
        fresh=accept(client,csrf,[{"platform_id":1,"lesson_id":str(lid)}])
        assert fresh.status_code==202,fresh.text
        assert client.get(fresh.headers["location"]).json()["data"]["results"][0]["read_status"]=="confirmed"
        old_result=client.get(work.headers["location"]).json()["data"]["results"][0]
        assert old_result["external_effect"]=="unknown"
        if outcome=="curriculum_unknown_unchanged":
            assert h.db.lessons.get(lid,account).materials==[old,new]
            assert not blocked()
            assert len(called)==1
            return
        if outcome not in ("unknown_match","video_unknown_match"):
            assert h.db.lessons.get(lid,account).materials==[old,new]
            assert blocked()
            return
        assert not blocked()
        reread=accept(client,csrf,[{"platform_id":1,"lesson_id":str(lid)}])
        assert reread.status_code==202
        assert not blocked()
    assert len(called)==1
    stored=h.db.lessons.get(lid,account)
    assert stored.latest==prior
    assert stored.materials==[{**new,"targets":[latest_target,applied_target]}]


@pytest.mark.parametrize("detail_pin", [False, True])
def test_detail_replacement_requires_exact_reference_action(detail_pin):
    from app.services.kmong_media_delta import DETAIL_FIELD
    from app.adapters.platform_seed import load_seeds
    reference=deepcopy(next(seed.reference for seed in load_seeds() if seed.key=="kmong"))
    if detail_pin:
        edit=next(p for p in reference["pages"] if p["page_url"].startswith("https://kmong.com/my-gigs/edit/") and any(i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text") for i in p["items"]))
        # Synthetic candidate only; does not promote an unverified native action.
        pin=deepcopy(next(i for i in edit["items"] if i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text")))
        pin["locator"]["fixed"]=pin["locator"]["fixed"].replace("MAIN_GALLERY","IMAGE_GALLERY")
        edit["items"].append(pin)
    materials=[{"url":OLD,"purpose":"detail_image","targets":[APPLIED,"/draft/lesson"]},
               {"url":NEW,"purpose":"detail_image","targets":["/latest/lesson"]},
               {"url":DETAIL,"purpose":"cover_image","targets":[APPLIED,"/latest/lesson"]}]
    applied={"url":"https://kmong.com/gig/123"}
    lesson=SimpleNamespace(materials=materials,applied=[applied])
    values={TITLE_LIST:"title",**dict(zip(CATEGORIES,["A","B","C"])),DESCRIPTION:"same",
            DETAIL_FIELD:[{"file_name":"old.png","url":"https://static.cdn.kmong.com/gigs/old.png"}],
            FIELD:[{"file_name":"cover.png","url":"https://static.cdn.kmong.com/gigs/cover.png"}],
            "KMONG-OWNER-REGISTRATION-STATUS":"승인 전"}
    result=ConversionResult("COMPLETED","READY_FOR_APPROVAL",[
        {"field_id":DETAIL_FIELD,"status":"READY","value":[NEW],"applied_diff":"CHANGED"},
        {"field_id":DESCRIPTION,"status":"READY","value":"same","applied_diff":"SAME"}],[],{})
    files=[{"url":NEW,"file_id":NEW.rsplit("/",1)[1],"sha256":"x"}]
    edit=derive_media_edit(lesson,applied,result,values,files,reference)
    if not detail_pin:
        assert edit is None
        return
    row,guard,selected=edit
    assert guard["field"]==DETAIL_FIELD and guard["context"][FIELD]==values[FIELD]
    basis={"pins":{"kmong_delta_guard":guard},"plan_items":[{**row,"kmong_delta_guard":guard,"expected_previous":guard["before"]}],"material_files":selected}
    assert media_routes_match(materials,basis)
    updated=confirmed_media_replacement(materials,basis,0)
    assert updated[0]["targets"]==["/draft/lesson"]
    assert updated[1]["targets"]==["/latest/lesson",APPLIED]
    assert updated[2]==materials[2]

def test_provisional_media_reference_is_local_exact_test_only():
    from app.adapters.platform_seed.kmong_media_candidate import (
        candidate_seed,is_candidate,candidate_write_allowed,QA_URL,QA_LESSON,FIELDS,
    )
    from app.adapters.platform_seed import load_seeds
    from app.services.reference.service import LocalKmongMediaCandidateSupport,NoEvidenceSupport
    from app.ports.types import Purpose, LinkedDetail, PlatformList
    from dataclasses import replace
    seed=candidate_seed()
    assert seed.reference["version"]==19 and is_candidate(seed.reference)
    assert next(s.reference["version"] for s in load_seeds() if s.key=="kmong")==18
    row=SimpleNamespace(homepage_url=seed.homepage_url,reference=seed.reference)
    policy=LocalKmongMediaCandidateSupport(NoEvidenceSupport())
    owned=LinkedDetail(1,UUID(QA_LESSON),QA_URL)
    other=LinkedDetail(1,UUID(QA_LESSON),"https://kmong.com/gig/123")
    assert policy.facts(1,row,Purpose.UPDATE,owned).availability=="supported"
    assert policy.facts(1,row,Purpose.READ,PlatformList(1)).availability=="supported"
    assert policy.facts(1,row,Purpose.UPDATE,other).availability=="unsupported"
    assert policy.facts(1,row,Purpose.DELETE,owned).availability=="unsupported"
    field="KMONG-P08.2-F04"
    guard={"version":3,"field":field,"title":"title","categories":["A","B","C"],
           "before":[{"file_name":"old.png","url":"https://static.cdn.kmong.com/gigs/old.png"}],
           "after":[NEW],"old_local_url":OLD,"position":0,"context":{TITLE_LIST:"title",**dict(zip(CATEGORIES,["A","B","C"]))}}
    target={"url":QA_URL,"lesson_id":QA_LESSON,"kind":"detail"}
    inputs=[{"field_id":field,"kmong_delta_guard":guard}]
    env={"CHAJAYOU_DEPLOYMENT_ENV":"local","CHAJAYOU_LOCAL_QA_MANUAL_EXECUTION_ENABLED":"true"}
    assert candidate_write_allowed(seed.reference,19,target,"UPDATE",inputs,env)
    assert not candidate_write_allowed(seed.reference,19,target,"UPDATE",inputs,{**env,"CHAJAYOU_DEPLOYMENT_ENV":"development"})
    assert not candidate_write_allowed(seed.reference,19,{**target,"url":"https://kmong.com/gig/123"},"UPDATE",inputs,env)
    assert not candidate_write_allowed(seed.reference,19,target,"DELETE",inputs,env)
    assert not candidate_write_allowed(seed.reference,19,target,"UPDATE",[{**inputs[0],"field_id":FIELD}],env)
    changed=deepcopy(seed.reference);changed["pages"].pop()
    assert not candidate_write_allowed(changed,19,target,"UPDATE",inputs,env)
