import json
import pytest
from pathlib import Path
from app.services.preparation.engine import ConversionEngine,StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.import_projection import project_kmong_form
from tests.test_backend_candidate_conversion import _request,_seed


def test_reverse_does_not_invent_lost_package_associations():
    fixture=json.loads((Path(__file__).resolve().parent / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"));seed=_seed("kmong")
    materials=[{"url":"https://files.test/cover.jpg","targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1000,"width":652,"height":488}]
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())));request=_request(seed,latest=fixture,materials=materials);converted=engine.convert_form(fixture,1,snapshot=request.snapshot,materials=materials)
    fields={row['field_id']:{'state':'present','value':row['value']} if row['status']=='READY' else {'state':'absent'} for row in converted.items}
    result=project_kmong_form(fields);assert result is not None
    lesson=result.content['lesson'];original=fixture['lesson']
    for key in ('title','description','keywords','faq'):assert lesson[key]==original[key]
    assert lesson['summary'].startswith(original['summary'])
    assert 'notice' not in lesson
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
    assert [m["purpose"] for m in row.materials]==["cover_image","intro_video"]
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
    if materialized:
        from dataclasses import replace
        from app.services.lesson.materials import partition_optional_materials
        # Simulate an already imported old row: same evidence, role field absent.
        legacy=[{k:v for k,v in m.items() if k!="purpose"} for m in row.materials]
        assert h.db.lessons.update(replace(row,materials=legacy),row.version)
        read=client.get(f"/lessons/{row.id}"); conforms("L03",read)
        assert [m["purpose"] for m in read.json()["data"]["materials"]]==["cover_image","intro_video"]
        assert all("purpose" not in m for m in h.db.lessons.get(row.id,account).materials)
        promoted=[{"url":m["url"],"purpose":m["purpose"],"targets":["/latest/lesson"]} for m in read.json()["data"]["materials"]]
        saved=mutate(client,"PUT",f"/lessons/{row.id}/latest",csrf,json={"content":expected,"materials":promoted})
        assert saved.status_code==200,saved.text
        persisted=h.db.lessons.get(row.id,account)
        assert [m["purpose"] for m in persisted.materials]==["cover_image","intro_video"]
        chosen,omitted=partition_optional_materials(promoted,"https://kmong.com")
        assert [m["purpose"] for m in chosen]==["cover_image"] and omitted==[{"url":expected_urls[1],"purpose":"intro_video","reason":"OPTIONAL_ROUTE_UNVERIFIED"}]
        assert persisted.draft==expected and persisted.applied[0]["content"]==expected

    assert mutate(client,"POST","/imports",csrf,json=body).json()==response.json()
    # The already-linked item cannot be selected as a new import.
    reread=accept(client,csrf).json()["data"]["work_id"]
    rejected=mutate(client,"POST","/imports",csrf,json={**body,"work_id":reread})
    assert rejected.status_code in (409,422)
    assert len(h.db.lessons.list_active(account))==1

def test_forward_native_mp4_and_external_video_reference_are_not_interchangeable():
    fixture=json.loads((Path(__file__).resolve().parent / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"));seed=_seed("kmong")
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
    fixture=json.loads((Path(__file__).resolve().parent / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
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
    assert list(dict(result.media_purposes).values())==["cover_image","cover_image","detail_image","intro_video"]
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


@pytest.mark.parametrize("description_state,owner_status,expected", [
    ("absent", "승인 전", True),
    ("unknown", "승인 전", False),
    ("absent", "판매중", False),
    ("absent", None, False),
])
def test_kmong_owner_draft_projection_only_accepts_proven_blank(description_state, owner_status, expected):
    def present(value): return {"state": "present", "value": value}
    form = {"KMONG-P07-F01": present("Draft lesson"),
            "KMONG-P07-F02": present("취미 레슨"), "KMONG-P07-F03": present("보컬·랩 레슨"),
            "KMONG-P07-F04": present("랩 레슨"), "KMONG-P08.2-F01": {"state": description_state}}
    if owner_status is not None:
        form["KMONG-OWNER-REGISTRATION-STATUS"] = present(owner_status)
    result = project_kmong_form(form)
    assert (result is not None) == expected
    if result:
        assert result.content["lesson"]["title"] == "Draft lesson"
        assert "description" not in result.content["lesson"]
        assert "UNPUBLISHED_DRAFT_DESCRIPTION_ABSENT" in result.limitations
        assert result.content["lesson"]["subject"] == "랩"
        form["KMONG-P07-F04"] = {"state": "unknown"}
        assert project_kmong_form(form) is None


@pytest.mark.parametrize("status_evidence", [True, False])
def test_i01_link_owner_draft_preserves_saved_latest(monkeypatch,status_evidence):
    from uuid import uuid4
    from app.ports.external import FieldState,ObservedField,ObservationEvidence,ObservationScope,ObservationStatus
    from app.ports.types import LessonRow
    from app.services.import_projection import VerifiedDetailImportProjector
    from tests.r03.support import Harness,NOW,mutate,conforms
    from tests.r03.test_external_read import Browser,ReadSupport,accept
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    browser=Browser(); url="https://kmong.com/gig/1001"
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},external_access=browser,
              external_commands=browser,support_policy=ReadSupport(),import_projector=VerifiedDetailImportProjector())
    h.db.platforms.seed("Kmong","https://kmong.com",_seed("kmong")["reference"])
    client,csrf,account=h.sign_in(); lid=uuid4()
    latest={"lesson":{"title":"Draft lesson","description":"Complete local lesson"}}
    draft={"lesson":{"title":"Draft lesson","description":"Separate local draft"}}
    h.db.lessons.insert(LessonRow(lid,1,account,draft,latest,[],[],NOW,NOW,None))
    def present(v):return {"state":"present","value":v}
    form={"KMONG-P07-F01":present("Draft lesson"),"KMONG-P07-F02":present("취미 레슨"),
          "KMONG-P07-F03":present("보컬·랩 레슨"),"KMONG-P07-F04":present("랩 레슨"),
          "KMONG-P08.2-F01":{"state":"absent"},"KMONG-OWNER-REGISTRATION-STATUS":present("승인 전")}
    browser.items=[{"url":url,"title":"Draft lesson","observation":{"registration_status":{"state":"present","value":"승인 전","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}]
    original=browser.observe
    def observe(owner,target,scope,reference,work):
        if scope is ObservationScope.LIST:return original(owner,target,scope,reference,work)
        fields=(ObservedField("kmong_form",FieldState.PRESENT,form,"fixture:form"),)
        if status_evidence:
            fields+= (ObservedField("registration_status",FieldState.PRESENT,"승인 전","fixture:owner-list"),)
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=[{"url":url,"title":"Draft lesson"}],fields=fields,observed_at=NOW)
    browser.observe=observe
    source=accept(client,csrf).json()["data"]["work_id"]
    response=mutate(client,"POST","/imports",csrf,json={"work_id":source,"targets":[{"platform_id":1,"url":url,"lesson_id":str(lid)}]})
    assert response.status_code==202,response.text
    status=client.get(response.headers["location"]);conforms("W04",status)
    assert status.json()["data"]["results"][0]["result"]==("confirmed" if status_evidence else "not_reached")
    row,=h.db.lessons.list_active(account)
    assert row.id==lid and row.latest==latest and row.draft==draft
    if not status_evidence:
        assert not row.applied
        return
    assert row.applied[0]["url"]==url and row.applied[0]["content"]==project_kmong_form(form).content
    assert "description" not in row.applied[0]["content"]["lesson"]
