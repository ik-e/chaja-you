import json
import pytest
from pathlib import Path
from app.services.preparation.engine import ConversionEngine,StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.import_projection import project_kmong_form
from tests.test_backend_candidate_conversion import _request,_seed


def test_reverse_does_not_invent_lost_package_associations():
    fixture=json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"));seed=_seed("kmong")
    materials=[{"url":"https://files.test/cover.jpg","targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1000,"width":652,"height":488}]
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())));request=_request(seed,latest=fixture,materials=materials);converted=engine.convert_form(fixture,1,snapshot=request.snapshot,materials=materials)
    fields={row['field_id']:{'state':'present','value':row['value']} if row['status']=='READY' else {'state':'absent'} for row in converted.items}
    result=project_kmong_form(fields);assert result is not None
    lesson=result.content['lesson'];original=fixture['lesson']
    for key in ('title','description','keywords','faq'):assert lesson[key]==original[key]
    assert lesson['summary'].startswith(original['summary'])
    assert 'notice' not in lesson
    assert 'PLATFORM_SERVICE_PROCESS_NO_COMMON_FIELD' not in result.limitations
    source=lesson['platform_source']['kmong']
    assert source['service_process']==fields['KMONG-P08.2-F06']['value']
    assert source['common_curriculum']==fields['KMONG-P08.5-F04']['value']
    assert source['common_preparation']==fields['KMONG-P08.2-F07']['value']
    assert '서비스 제공 절차: ' not in lesson['summary']
    assert '공통 커리큘럼: ' not in lesson['summary']
    assert '공통 수업 준비: ' not in lesson['summary']
    assert [p['pricing']['amount'] for p in lesson['packages']]==[p['pricing']['amount'] for p in original['packages']]
    assert 'CURRICULUM_PACKAGE_ASSOCIATION_LOST' in result.limitations
    assert 'EXTERNAL_IMAGES_NOT_IMPORTED_TO_PRIVATE_STORAGE' in result.limitations
    assert all('curriculum' not in p for p in lesson['packages'])


@pytest.mark.parametrize("materialized", [False, True])
def test_i01_full_kmong_form_api_persists_verified_inverse_and_rejects_same_link(monkeypatch, materialized):
    from app.ports.external import FieldState,ObservedField,ObservationEvidence,ObservationScope,ObservationStatus
    from app.services.import_projection import VerifiedDetailImportProjector
    from tests.r03.support import Harness,NOW,mutate,conforms
    from tests.r03.test_external_read import Browser,ReadSupport,accept
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    url="https://kmong.com/gig/1001";browser=Browser()
    from app.adapters.mock.services import MockObjectStorage
    from app.services.lesson.files import FileService
    from app.config import load_settings
    from tests.r03.support import ENV
    from io import BytesIO
    from PIL import Image
    from urllib.request import Request
    storage=MockObjectStorage()
    env={"EXTERNAL_EXECUTION_ENABLED":"true", "MATERIALS_BASE_URL":"https://materials.chaja-you.local"}
    h=Harness(env=env,storage=storage,external_access=browser,external_commands=browser,support_policy=ReadSupport(),import_projector=VerifiedDetailImportProjector())
    fetched=[]
    if materialized:
        buf=BytesIO();Image.new("RGB",(652,488),"blue").save(buf,format="JPEG");payload=buf.getvalue()
        class Reply(BytesIO):
            status=200
            headers={"content-length":str(len(payload))}
        class Opener:
            def open(self, req, timeout):
                assert isinstance(req,Request) and req.full_url=="https://static.cdn.kmong.com/gigs/mock.jpg"
                fetched.append(req.full_url)
                return Reply(payload)
        monkeypatch.setattr("urllib.request.build_opener",lambda *_:Opener())
        h.app.state.services.import_image=FileService(h.app.state.services,load_settings({**ENV,**env})).import_kmong_image
    h.db.platforms.seed("Kmong","https://kmong.com",_seed("kmong")["reference"]);client,csrf,account=h.sign_in()
    form={k:{"state":"present","value":v} for k,v in {"KMONG-P07-F01":"Synthetic lesson title","KMONG-P08.2-F01":"Synthetic lesson description","KMONG-P07-F02":"A","KMONG-P07-F03":"B","KMONG-P07-F04":"C","KMONG-P08.4-F01":["tag"],"KMONG-P08.4-F02":["Question"],"KMONG-P08.4-F03":["Answer"]}.items()}
    form["KMONG-P08.2-F03"]={"state":"present","value":[{"url":"https://static.cdn.kmong.com/gigs/mock.jpg?width=600","file_name":"mock.jpg"}]}
    form["KMONG-P08.2-F05"]={"state":"present","value":[{"url":"https://player.vimeo.com/video/123456?autoplay=0","file_name":"123456"}]}
    browser.items=[{"url":url,"title":"Synthetic lesson title","observation":{"registration_status":{"state":"present","value":"승인 전","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}]
    original=browser.observe
    def observe(owner,target,scope,reference,work):
        if scope is ObservationScope.LIST:return original(owner,target,scope,reference,work)
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=[{"url":url,"title":"Synthetic lesson title"}],fields=(ObservedField("kmong_form",FieldState.PRESENT,form,"fixture:form"),),observed_at=NOW)
    browser.observe=observe
    source=accept(client,csrf).json()["data"]["work_id"]
    body={"work_id":source,"targets":[{"platform_id":1,"url":url,"lesson_id":None}]}
    response=mutate(client,"POST","/imports",csrf,json=body);assert response.status_code==202,response.text
    status=client.get(response.headers["location"]);conforms("W04",status);assert status.json()["data"]["results"][0]["result"]=="confirmed"
    row,=h.db.lessons.list_active(account);expected=project_kmong_form(form).content
    expected_urls=["https://static.cdn.kmong.com/gigs/mock.jpg","https://player.vimeo.com/video/123456"]
    if materialized:
        from uuid import UUID
        from app.services.import_projection import materialize_kmong_images
        assert fetched==[expected_urls[0]] and len(storage.final)==1
        image_url=row.materials[0]["url"];fid=UUID(image_url.rsplit("/",1)[1]);facts=storage.stat_final(account,fid)
        assert facts and storage.read_final_bytes(account,fid,facts.version_id,facts.size_bytes)==payload
        expected=materialize_kmong_images(project_kmong_form(form),account,lambda *_:image_url).content
        expected_urls[0]=image_url
    assert row.draft==expected and row.latest is None and row.applied[0]["content"]==expected
    assert [m["url"] for m in row.materials]==expected_urls
    assert all(m["targets"]==["/draft/lesson","/applied/0/content/lesson"] for m in row.materials)
    # User-promoted links must not disappear or masquerade as uploaded MP4/image bytes.
    materials=[{"url":url,"targets":["/latest/lesson"]} for url in expected_urls]
    seed=_seed("kmong");engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    request=_request(seed,latest=expected,materials=materials)
    if materialized:
        materials[0].update(media_type="image/jpeg",size_bytes=len(payload),width=652,height=488)
    converted=engine.convert_form(expected,1,snapshot=request.snapshot,materials=materials)
    fields={i["field_id"]:i for i in converted.items}
    assert fields["KMONG-P08.2-F03"]["status"]==("READY" if materialized else "NEEDS_INPUT")
    assert fields["KMONG-P08.2-F03"]["value"]==[expected_urls[0]]
    assert any(u["target"]=="KMONG-P08.2-F03" and u["reason_code"]=="EXTERNAL_MEDIA_SOURCE_REQUIRED" for u in converted.unresolved) is (not materialized)
    assert fields["KMONG-P08.2-F05"]["status"]=="NOT_CONVERTED"
    assert not any(u["target"]=="KMONG-P08.2-F05" for u in converted.unresolved)

    assert mutate(client,"POST","/imports",csrf,json=body).json()==response.json()
    # The already-linked item cannot be selected as a new import.
    reread=accept(client,csrf).json()["data"]["work_id"]
    rejected=mutate(client,"POST","/imports",csrf,json={**body,"work_id":reread})
    assert rejected.status_code in (409,422)
    assert len(h.db.lessons.list_active(account))==1

def test_forward_native_mp4_and_external_video_reference_are_not_interchangeable():
    fixture=json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"));seed=_seed("kmong")
    materials=[{"url":"https://files.test/cover.jpg","targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1000,"width":652,"height":488},
               {"url":"https://materials.chaja-you.local/materials/11111111-1111-4111-8111-111111111111","targets":["/latest/lesson"],"media_type":"video/mp4","size_bytes":10000}]
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    request=_request(seed,latest=fixture,materials=materials)
    result=engine.convert_form(fixture,1,snapshot=request.snapshot,materials=materials)
    video=next(x for x in result.items if x["field_id"]=="KMONG-P08.2-F05")
    assert video["status"]=="READY" and video["value"]==[materials[1]["url"]]


def test_import_materializes_image_roles_in_order_without_fetching_video():
    from app.services.import_projection import materialize_kmong_images
    from uuid import UUID
    seed=_seed("kmong")
    fixture=json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    def present(value):return {"state":"present","value":value}
    a,b,c=[f"https://static.cdn.kmong.com/gigs/{name}.jpg" for name in "abc"]
    video="https://player.vimeo.com/video/1"
    form={"KMONG-P07-F01":present("Rap lesson"),"KMONG-P08.2-F01":present("Description"),
          "KMONG-P08.2-F03":present([{"url":a},{"url":b}]),
          "KMONG-P08.2-F04":present([{"url":c}]),"KMONG-P08.2-F05":present([{"url":video}])}
    original=project_kmong_form(form);calls=[]
    def importer(owner,url):
        calls.append((owner,url))
        return f"https://materials.chaja-you.local/materials/{UUID(int=len(calls))}"
    result=materialize_kmong_images(original,19,importer)
    assert calls==[(19,a),(19,b),(19,c)]
    assert result.media_urls[-1]==video
    assert "EXTERNAL_IMAGES_NOT_IMPORTED_TO_PRIVATE_STORAGE" not in result.limitations
    assert "EXTERNAL_VIDEO_LINK_NOT_MP4_FILE" in result.limitations
    fixture["lesson"]["summary"]=fixture["lesson"]["summary"]+"\n"+result.content["lesson"]["summary"]
    materials=[{"url":url,"targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1024,"width":652,"height":488} for url in reversed(result.media_urls[:-1])]
    materials.append({"url":video,"targets":["/latest/lesson"]})
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    request=_request(seed,latest=fixture,materials=materials)
    converted=engine.convert_form(fixture,1,snapshot=request.snapshot,materials=materials)
    fields={i["field_id"]:i for i in converted.items}
    assert fields["KMONG-P08.2-F03"]["value"]==list(result.media_urls[:2])
    assert fields["KMONG-P08.2-F04"]["value"]==[result.media_urls[2]]
    assert fields["KMONG-P08.2-F05"]["status"]=="NOT_CONVERTED"
    assert not any(u["target"] in {"KMONG-P08.2-F03","KMONG-P08.2-F04","KMONG-P08.2-F05"} for u in converted.unresolved)


def test_public_kmong_multirate_import_save_prepare_preserves_exact_observed_fields(monkeypatch):
    """I01 -> L latest save -> real W01, using only a synthetic browser observation."""
    from copy import deepcopy
    from io import BytesIO
    from PIL import Image
    from app.adapters.mock.services import MockObjectStorage
    from app.config import load_settings
    from app.main import compose_write_projection
    from app.ports.external import FieldState,ObservedField,ObservationEvidence,ObservationScope,ObservationStatus
    from app.services.import_projection import VerifiedDetailImportProjector
    from app.services.lesson.files import FileService
    from tests.r03.support import ENV,Harness,NOW,mutate
    from tests.r03.test_external_read import Browser,ReadSupport,accept
    from tests.r03.test_preparation import prepare
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    seed=_seed("kmong")
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    fixture=json.loads((Path(__file__).resolve().parents[1]/"fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    cover="https://static.cdn.kmong.com/gigs/qa-synthetic.jpg"
    req=_request(seed,latest=fixture,materials=[{"url":cover,"targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1000,"width":652,"height":488}])
    before=engine.convert_form(fixture,1,snapshot=req.snapshot,materials=req.materials)
    form={row["field_id"]:{"state":"present","value":row["value"]} for row in before.items if row["status"]=="READY"}
    def present(key,value):form[key]={"state":"present","value":value}
    process="서비스 제공 절차\n1. 상담 및 목표 확인과 일정 조율을 진행합니다.\n\n2. 연습 과정에서 맞춤형 피드백을 제공합니다.\n3. 최종 작업물과 연습 방향을 전달합니다."
    common=[f"{name} 회차\n\n{topic}을 반복하고 실전에서 활용하는 방법과 연습 과제를 정리합니다." for name,topic in [("첫","리듬 연습"),("둘째","가사 작성"),("셋째","녹음"),("넷째","피드백")]]
    present("KMONG-P08.2-F06",process)
    present("KMONG-P08.5-F04",common)
    preparation="연습할 음악과 가사를 준비하고 희망하는 스타일을 전달해 주세요.\n별도 장비가 없어도 준비물을 안내해 드립니다."
    present("KMONG-P08.2-F07",preparation)
    present("PUBLIC_LOCATION",["오프라인","서울대","상세한 진행 장소는 협의를 통해 정해요"])
    for key in ("KMONG-P08.2.1-F01","KMONG-P08.2.1-F01-ONLINE","KMONG-P08.2.1-F02","KMONG-P08.2.1-F03","KMONG-P08.2.1-F04","KMONG-P08.2.1-F05"):
        form.pop(key,None)
    for key,values in {
        "F02":["기본","중간","심화"],"F03":["설명 A","설명 B","설명 C"],
        "F04":[150000,250000,350000],"F05":[30,30,30],"F06":[0,1,2],
        "F07":[60,120,180],"F08":[4,4,4],"F10":[True,True,True]
    }.items():present("KMONG-P08.3.1-"+key,values)
    cover_urls=[cover]+[f"https://static.cdn.kmong.com/gigs/qa-cover-{i}.jpg" for i in range(3)]
    detail_url="https://static.cdn.kmong.com/gigs/qa-detail.jpg"
    present("KMONG-P08.2-F03",[{"url":u} for u in cover_urls])
    present("KMONG-P08.2-F04",[{"url":detail_url}])
    present("KMONG-P08.2-F05",[{"url":f"https://player.vimeo.com/video/{i}"} for i in range(100,106)])
    browser=Browser()
    storage=MockObjectStorage()
    env={"EXTERNAL_EXECUTION_ENABLED":"true","MATERIALS_BASE_URL":"https://materials.chaja-you.local"}
    h=Harness(env=env,storage=storage,converter=engine,external_access=browser,external_commands=browser,
        support_policy=ReadSupport(),import_projector=VerifiedDetailImportProjector())
    compose_write_projection(h.app.state.services)
    buf=BytesIO();Image.new("RGB",(652,488),"blue").save(buf,format="JPEG");payload=buf.getvalue()
    class Reply(BytesIO):
        status=200
        headers={"content-length":str(len(payload))}
    class Opener:
        def open(self,req,timeout):
            assert req.full_url in [*cover_urls,detail_url]
            return Reply(payload)
    monkeypatch.setattr("urllib.request.build_opener",lambda *_:Opener())
    h.app.state.services.import_image=FileService(h.app.state.services,load_settings({**ENV,**env})).import_kmong_image
    h.db.platforms.seed("Kmong","https://kmong.com",seed["reference"])
    client,csrf,account=h.sign_in()
    url="https://kmong.com/gig/1002"
    title=form["KMONG-P07-F01"]["value"]
    browser.items=[{"url":url,"title":title,"observation":{"registration_status":{"state":"present","value":"등록","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}]
    original=browser.observe
    def observe(owner,target,scope,reference,work):
        if scope is ObservationScope.LIST:return original(owner,target,scope,reference,work)
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=[{"url":url,"title":title}],fields=(ObservedField("kmong_form",FieldState.PRESENT,form,"fixture:form"),),observed_at=NOW)
    browser.observe=observe
    browser.execute=lambda *a:pytest.fail("External write not permitted")
    source=accept(client,csrf).json()["data"]["work_id"]
    imported=mutate(client,"POST","/imports",csrf,json={"work_id":source,"targets":[{"platform_id":1,"url":url,"lesson_id":None}]})
    assert imported.status_code==202,imported.text
    result=client.get(imported.headers["location"]).json()["data"]["results"][0]
    assert result["result"]=="confirmed",result
    row,=h.db.lessons.list_active(account);latest=deepcopy(row.draft)
    exact=latest["lesson"]["platform_source"]["kmong"]
    assert exact["service_process"]==process and exact["common_curriculum"]==common
    assert exact["common_preparation"]==preparation
    assert exact["public_location"]==form["PUBLIC_LOCATION"]["value"]
    packages=latest["lesson"]["packages"]
    assert [p["pricing"]["minutes_per_class"] for p in packages]==[60,120,180]
    assert all("curriculum" not in p and "schedule" not in p for p in packages)
    assert len(row.materials)==11
    assert sum(m.get("purpose")=="cover_image" for m in row.materials)==4
    assert sum(m.get("purpose")=="detail_image" for m in row.materials)==1
    # Edit only actual package pricing, leave unrelated common procedure unchanged.
    packages[0]["pricing"]["amount"]=160000
    materials=[{**m,"targets":["/latest/lesson"]} for m in row.materials]
    saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,json={"content":latest,"materials":materials})
    assert saved.status_code==200,saved.text
    prepared=prepare((client,csrf,account),"UPDATE",(row.id,1)).json()["data"]
    target=prepared["targets"][0]
    fields={r["field_id"]:r for r in target["inputs"]}
    assert set(fields)=={"KMONG-P08.3.1-F04"},target
    assert fields["KMONG-P08.3.1-F04"]["value"]==[160000,250000,350000]
    assert target["executable"] and not target["errors"], target
    assert len(target["changes"]) == 1
    assert target["changes"][0]["before"] == [150000,250000,350000]
    # Exact unchanged attachments must not be replayed. Only a native price
    # delta with a rechecked owner/editor guard can be submitted.

    legacy=deepcopy(latest);legacy_lesson=legacy["lesson"]
    legacy_lesson.pop("platform_source")
    legacy_lesson["summary"] += "\n서비스 제공 절차: "+process+"\n장소 공개 정보: "+" | ".join(exact["public_location"])+"\n공통 커리큘럼: "+json.dumps(common,ensure_ascii=False)+"\n공통 수업 준비: "+json.dumps(preparation,ensure_ascii=False)
    # Reproduce the old dump ordering: media markers occur after the procedure.
    lines=legacy_lesson["summary"].splitlines()
    legacy_lesson["summary"]="\n".join([line for line in lines if not line.startswith("크몽 ")]+[line for line in lines if line.startswith("크몽 ")])
    saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,json={"content":legacy,"materials":materials})
    assert saved.status_code==200,saved.text
    legacy_target=prepare((client,csrf,account),"UPDATE",(row.id,1)).json()["data"]["targets"][0]
    assert legacy_target["executable"], legacy_target
    assert {r["field_id"] for r in legacy_target["inputs"]}=={"KMONG-P08.3.1-F04"}

    # Removing even one existing image changes the intended media set;
    # it must NOT be silently ignored by the price-only plan.
    saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,
        json={"content":latest,"materials":materials[1:]})
    assert saved.status_code==200,saved.text
    blocked=prepare((client,csrf,account),"UPDATE",(row.id,1)).json()["data"]["targets"][0]
    assert not blocked["executable"], blocked
    saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,
        json={"content":latest,"materials":materials})
    assert saved.status_code==200,saved.text
    prepared=prepare((client,csrf,account),"UPDATE",(row.id,1)).json()["data"]
    assert prepared["targets"][0]["executable"], prepared
    from app.ports.external import AttemptEvidence, EffectState
    from app.services.kmong_delta import PRICE, TITLE
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.browser.write_plan import compile_write_plan
    h.app.state.services.write_admission=lambda *_: True
    calls=[]
    def execute(command, reference):
        guard=ReferenceBrowserWriter._normal_delta_guard(command)
        assert command.target.url==url and not command.materials
        assert len(command.inputs)==1
        change=command.inputs[0]
        assert guard["before"]==form[guard["field"]]["value"]
        if guard["field"]==PRICE:
            compiled=compile_write_plan(command,reference,own_list_links=[
                "https://kmong.com/my-gigs/edit/1002?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
            assert {i.field_id for i in compiled.inputs}=={PRICE}
        form[guard["field"]]["value"]=guard["after"]
        calls.append(guard["field"])
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,url,command.expected_effects,
            (ObservedField(change["field_id"],FieldState.PRESENT,change["value"],"fixture:delta-readback"),))
    browser.execute=execute
    def approve(prepared):
        res=mutate(client,"POST","/executions",csrf,json={"preparation_id":prepared["preparation_id"],
            "targets":[{"lesson_id":str(row.id),"platform_id":1}]})
        assert res.status_code==202,res.text
        out=client.get(res.headers["location"]).json()["data"]["results"][0]
        assert out["external_effect"]==out["applied_update"]=="confirmed",out
        return h.db.lessons.get(row.id,account)
    updated=approve(prepared)
    assert calls==[PRICE]
    observed=updated.applied[0]["content"]["lesson"]
    assert [p["pricing"]["amount"] for p in observed["packages"]]==[160000,250000,350000]
    assert observed["platform_source"]["kmong"]==exact
    assert len(updated.materials)==11
    # Now change the title only; the old title is pinned for the dialog
    # and no media/price inputs can be admitted by this second approval.
    updated_title=deepcopy(latest)
    updated_title["lesson"]["title"]="서울대입구 랩레슨 수정"
    saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,
        json={"content":updated_title,"materials":materials})
    assert saved.status_code==200,saved.text
    prepared=prepare((client,csrf,account),"UPDATE",(row.id,1)).json()["data"]
    assert prepared["targets"][0]["executable"], prepared
    assert [r["field_id"] for r in prepared["targets"][0]["inputs"]]==[TITLE]
    form[TITLE]={"value":title}
    updated=approve(prepared)
    assert calls==[PRICE,TITLE]
    assert updated.applied[0]["content"]["lesson"]["title"]==updated_title["lesson"]["title"]
    assert updated.applied[0]["content"]["lesson"]["packages"]==observed["packages"]
    assert len(updated.materials)==11


def test_legacy_multiline_service_process_exact_and_ambiguous_boundaries():
    from app.services.preparation.engine import _kmong_service_process,UnresolvedMapping
    procedure="절차 제목\n1. 상담\n\n2. 작업"
    summary="제공 방식: 개인레슨\n서비스 제공 절차: "+procedure+"\n장소 공개 정보: 오프라인 | 서울대\n공통 커리큘럼: [\"회차 1\"]\n공통 수업 준비: \"준비물\""
    assert _kmong_service_process([[],summary,None])==procedure
    with pytest.raises(UnresolvedMapping):
        _kmong_service_process([[],summary+"\n서비스 제공 절차: 중복",None])
    with pytest.raises(UnresolvedMapping):
        _kmong_service_process([[],"서비스 제공 절차: 절차\n공통 수업 준비: 잘못된 형식",None])
