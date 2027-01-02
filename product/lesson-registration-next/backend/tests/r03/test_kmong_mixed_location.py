"""V16 native exact two-mode location observation; all requests offline."""
import copy
import json
from pathlib import Path
from uuid import UUID

import pytest

from app.adapters.browser.write_plan import compile_write_plan, WritePlanRejected
from app.ports.external import WriteCommand
from app.ports.types import LinkedDetail, Purpose
from app.services.import_projection import project_kmong_form
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.schemas.contract import CONTRACT
from tests.test_backend_candidate_conversion import _request, _seed

OFF = "KMONG-P08.2.1-F01"
ON = OFF + "-ONLINE"
REGION = "KMONG-P08.2.1-F03"
DETAIL = "KMONG-P08.2.1-F04"
PLACE = "KMONG-P08.2.1-ONLINE-PLACE"
NEGOTIATE = "KMONG-P08.2.1-F02"

def test_mixed_locations_conversion_plan_reverse_and_old_reference_hold():
    seed = _seed("kmong")
    reference = copy.deepcopy(seed["reference"])
    reference["version"] = 17
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    fixture["lesson"]["packages"] = fixture["lesson"]["packages"][:1]
    fixture["lesson"]["packages"][0]["schedule"] = [
        {"location":{"mode":"IN_PERSON","region":"서울 관악구 서울대","negotiable":True,"address_visibility":"REGION_ONLY"}},
        {"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}},
    ]
    materials = [{"url":"https://files.test/cover.jpg","targets":["/latest/lesson"],"media_type":"image/jpeg",
                  "size_bytes":1000,"width":652,"height":488}]
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    expected={OFF:True,ON:True,NEGOTIATE:True,REGION:"관악/동작",DETAIL:"서울대",PLACE:"Zoom"}
    def prepare(ref):
        req=_request(seed, reference=ref, latest=fixture, materials=materials, purpose=Purpose.CREATE)
        return engine.convert_form(fixture, 1, snapshot=req.snapshot, materials=materials)
    form=prepare(reference)
    rows={row["field_id"]:row for row in form.items}
    for field,value in expected.items():
        assert rows[field]["status"]=="READY", rows[field]
        assert rows[field]["value"]==value
    older=copy.deepcopy(reference);older["version"]=15
    legacy=prepare(older)
    assert any(row.get("reason_code")=="MAPPING_UNCONFIRMED" and row["target"]==OFF for row in legacy.unresolved)
    cmd=WriteCommand(41,9,3,LinkedDetail(1,UUID("11111111-1111-4111-8111-111111111111"),"https://kmong.com/gig/123"),
                     Purpose.UPDATE,17, inputs=tuple(rows[k] for k in expected), expected_effects=("EXTERNAL_UPDATE",))
    links=["https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701"]
    plan=compile_write_plan(cmd,reference,own_list_links=links)
    by_id={item.field_id:item for item in plan.inputs}
    assert by_id[OFF].selector.endswith(")[1]")
    assert by_id[ON].selector.endswith(")[2]")
    assert by_id[ON].add_selector and "GIG_PLACE" in by_id[ON].add_selector
    fields={row["field_id"]:{"state":"present","value":row["value"]} if row["status"]=="READY" else {"state":"absent"} for row in form.items}
    imported=project_kmong_form(fields)
    assert imported is not None
    CONTRACT.validate_component("DB_Lesson_Content", imported.content)
    locations=[row["location"] for row in imported.content["lesson"]["packages"][0]["schedule"]]
    assert [x["mode"] for x in locations]==["IN_PERSON","ONLINE"]
    assert locations[1]["online_meeting_place"]=="Zoom"
    assert locations[0]["negotiable"] is True
    rerun=engine.convert_form(imported.content,1,snapshot=_request(seed,reference=reference).snapshot,materials=materials)
    for row in rerun.items:
        if row["field_id"] in expected:
            assert row["value"]==expected[row["field_id"]]
def test_native_radio_rows_add_and_readback_without_unapproved_rows():
    import os
    from types import SimpleNamespace
    from playwright.sync_api import Error, sync_playwright
    from app.adapters.browser.writer import _apply_input, _kmong_location_rows_match
    from app.adapters.browser.write_plan import PlannedInput
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None,headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page=browser.new_page()
        page.set_content("""
        <div id=GIG_PLACE><button id=add><span>추가</span></button><div id=rows></div></div>
        <script>
        function addRow(){
            const row=document.createElement('div');
            for(const value of ['online','offline']){
                const b=document.createElement('button');b.type='button';b.setAttribute('role','radio');
                b.textContent=value;
                const input=document.createElement('input');input.type='radio';input.value=value;
                input.style='position:absolute;left:-9000px';
                b.append(input);row.append(b);
                b.onclick=()=>{row.querySelectorAll('input').forEach(e=>e.checked=false);input.checked=true};
            }
            document.querySelector('#rows').append(row)
        }
        addRow();document.querySelector('#add').onclick=addRow;
        </script>
        """)
        assert page.locator('css=#GIG_PLACE button:text-is("추가")').count()==0
        assert page.locator('css=#GIG_PLACE button:has-text("추가")').count()==1
        items=[
          PlannedInput('xpath=(//*[@id="GIG_PLACE"]//input[@type="radio" and @value="offline"])[1]',True,OFF,kind="bool"),
          PlannedInput('xpath=(//*[@id="GIG_PLACE"]//input[@type="radio" and @value="online"])[2]',True,ON,kind="bool",
                       add_selector='css=#GIG_PLACE button:has-text("추가")'),
        ]
        plan=SimpleNamespace(inputs=items)
        assert _kmong_location_rows_match(page,plan,exact=False)
        assert not _kmong_location_rows_match(page,plan,exact=True)
        assert all(_apply_input(page,i,None) for i in items)
        assert _kmong_location_rows_match(page,plan,exact=True)
        page.locator('#add').click()
        assert not _kmong_location_rows_match(page,plan,exact=False)
        assert not _kmong_location_rows_match(page,plan,exact=True)
        browser.close()
def test_v16_preserve_only_confirmed_curriculum_row_and_uploaded_video():
    from app.services.lesson.materials import confirmed_kmong_create_materials
    from app.services.kmong_delta import unchanged_media
    from app.adapters.browser.kmong_curriculum_image import FIELD,INPUT
    image="https://files.test/curriculum.png"; video="https://files.test/intro.mp4"; url="https://example.com/intro.mp4"
    source="/latest/lesson/packages/0/curriculum/items/0"
    materials=[{"url":image,"purpose":"curriculum_image","targets":[source],"media_type":"image/png"},
               {"url":video,"purpose":"intro_video","targets":["/latest/lesson"],"media_type":"video/mp4"},
               {"url":url,"purpose":"intro_video","targets":["/latest/lesson"]}]
    content={"lesson":{"packages":[{"curriculum":{"items":[{"title":"one row approved text"}]}}]}}
    basis={"material_files":[{"url":image},{"url":video}],"plan_items":[
        {"field_id":FIELD,"binding":{"locator":INPUT},"value":[image],
         "row_bindings":[{"row_index":0,"url":image,"source_target":source}]},
        {"field_id":"KMONG-P08.5-F04","value":["one row approved text"]},
        {"field_id":"KMONG-P08.2-F05","binding":{"locator":'css=#VIDEO_GALLERY input[type="file"]'},"value":[video]}]}
    result=confirmed_kmong_create_materials(materials,basis,0,content)
    assert "/applied/0/content/lesson/packages/0/curriculum/items/0" in result[0]["targets"]
    assert "/applied/0/content/lesson" in result[1]["targets"]
    assert result[2]==materials[2]
    assert unchanged_media(result,0)
    result[0]["targets"][0]="/latest/lesson/packages/0/curriculum/items/1"
    assert not unchanged_media(result,0)

@pytest.mark.parametrize("detail",["서울대","사당","흑석","신림","동작","노량진"])
def test_convert_observed_district_detail_and_reject_unobserved(detail):
    from app.services.preparation.engine import _kmong_location_value, UnresolvedMapping
    assert _kmong_location_value([[{"mode":"IN_PERSON","region":"관악/동작 "+detail}]],"detail")==detail
    with pytest.raises(UnresolvedMapping):
        _kmong_location_value([[{"mode":"IN_PERSON","region":"관악/동작 미확인"}]],"detail")

def test_existing_offline_detail_plan_uses_only_first_pinned_control():
    from app.services.kmong_delta import OFFLINE_MODE, ONLINE_MODE, OFFLINE_NEGOTIABLE, OFFLINE_REGION, OFFLINE_DETAIL
    from app.adapters.browser.write_plan import compile_write_plan
    reference = _seed("kmong")["reference"]
    rules = {r.field_id:r for s in candidate_rule_sets() if s.platform_key=="https://kmong.com" for r in s.rules}
    guard={"version":2,"title":"Title","categories":["A","B","C"],"before":{OFFLINE_DETAIL:"서울대"},"after":{OFFLINE_DETAIL:"신림"},"names":["Basic"],"context":{OFFLINE_MODE:True,ONLINE_MODE:True,OFFLINE_NEGOTIABLE:True,OFFLINE_REGION:"관악/동작"}}
    row={"field_id":OFFLINE_DETAIL,"binding":rules[OFFLINE_DETAIL].binding,"value":"신림","expected_previous":"서울대","kmong_delta_guard":guard}
    cmd=WriteCommand(41,9,3,LinkedDetail(1,UUID(int=1),"https://kmong.com/gig/123"),Purpose.UPDATE,reference["version"],inputs=(row,),expected_effects=("EXTERNAL_UPDATE",))
    plan=compile_write_plan(cmd,reference,own_list_links=["https://kmong.com/my-gigs/edit/123?rootCategoryId=1&subCategoryId=2&thirdCategoryId=3"])
    assert len(plan.inputs)==1 and plan.inputs[0].add_selector is None
    assert plan.inputs[0].selector.endswith(")[1]") and plan.inputs[0].field_id==OFFLINE_DETAIL

def test_kmong_nonnegotiable_address_condition_resolves_from_known_switch():
    seed = _seed("kmong")
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    fixture["lesson"]["packages"] = fixture["lesson"]["packages"][:1]
    fixture["lesson"]["packages"][0]["schedule"]=[{"location":{"mode":"IN_PERSON","region":"서울 관악구 신림","negotiable":False,"address_visibility":"FULL_ADDRESS","address":"QA test address"}}]
    materials=[{"url":"https://files.test/cover.jpg","targets":["/latest/lesson"],"media_type":"image/jpeg","size_bytes":1000,"width":652,"height":488}]
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req=_request(seed,reference=seed["reference"],latest=fixture,materials=materials,purpose=Purpose.CREATE)
    form=engine.convert_form(fixture,1,snapshot=req.snapshot,materials=materials)
    field="KMONG-P08.2.1-F05"
    row=next(r for r in form.items if r["field_id"]==field)
    assert row["value"]=="QA test address"
    assert not any(u.get("target")==field for u in form.unresolved), row

@pytest.mark.parametrize("detail",["강남","신사","서초","방배","삼성","압구정","논현","반포"])
def test_converts_only_observed_gangnam_detail(detail):
    from app.services.preparation.engine import _kmong_location_value, UnresolvedMapping
    values=[[{"mode":"IN_PERSON","region":"강남/서초 "+detail}]]
    assert _kmong_location_value(values,"region")=="강남/서초"
    assert _kmong_location_value(values,"detail")==detail
    with pytest.raises(UnresolvedMapping):
        _kmong_location_value([[{"mode":"IN_PERSON","region":"강남/서초 미확인"}]],"detail")
