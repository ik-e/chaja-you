"""Synthetic native UI/DTO browser integration for scoped education write candidate.

No external contact. Run in isolated worker image with --network none.
"""
from copy import deepcopy
import json
from pathlib import Path
from uuid import UUID

from playwright.sync_api import sync_playwright
from app.adapters.browser.soomgo_education_write_candidate import (
    BINDING, VALUE_TYPE, compile_education_update, execute_education_update,
)
from app.services.lesson.soomgo_education_candidate import native_education_projection, EDUCATION_RECORDS_FIELD
from app.ports.external import WriteCommand, EffectState
from app.ports.types import LinkedDetail, Purpose

PUBLIC = "https://soomgo.com/profile/users/123?from=my_info_preview"
PROFILE = "https://soomgo.com/profile"
EDITOR = "https://soomgo.com/profile/education"
ENDPOINT = "https://api.soomgo.com/v2/user/123/profile?role=provider"
ROOT = Path(__file__).resolve().parents[2]
REFERENCE = json.loads((ROOT / "app/adapters/platform_seed/reference_candidates/soomgo-v7-education-observed.json").read_text(encoding="utf8"))["reference"]


def native():
    return {"data": [
        {"id": 11, "school": "Example College", "major": "Music", "startYear": 2018, "startMonth": 3,
         "endYear": 2022, "endMonth": 2, "inprogress": False, "imageUrl": "https://example.invalid/proof1"},
        {"id": 23, "school": "Other College", "major": "Other", "startYear": 2023, "startMonth": 3,
         "endYear": 2025, "endMonth": 2, "inprogress": False, "imageUrl": "https://example.invalid/proof2"},
    ]}


def command():
    before = native_education_projection(native())
    after = deepcopy(before)
    after[0]["description"] = "학교: Example College\n전공: Composition"
    return WriteCommand(10,11,1,LinkedDetail(2, UUID(int=1), PUBLIC),Purpose.UPDATE,7,
        inputs=({"field_id": EDUCATION_RECORDS_FIELD, "binding":BINDING, "value_type":VALUE_TYPE,
                 "status":"READY","value":after,"expected_previous":before},),
        expected_effects=("EXTERNAL_UPDATE",))


def public_html(rows):
    def row(a):
        return f'''<div class="education-list-item"><div class="contents"><h3>{a["school"]}</h3>
        <div class="date-info">{a["startYear"]}년 {a["startMonth"]}월 - {a["endYear"]}년 {a["endMonth"]}월</div>
        <div class="description">{a["major"]}</div></div></div>'''
    return '<div class="profile-info"><h1 class="profile-name">Example Teacher</h1><p>Music</p></div><div id="about"><div class="profile-education">'+''.join(map(row,rows))+'</div></div>'


def editor_html(case):
    return """<!doctype html><meta charset="utf-8"><h1>학력</h1><div id="rows"></div>
    <button id="commit">저장하기</button>
    <section id="modal" hidden><form id="education-post-form">
      <input name="school"><input name="major">
      <select name="sy"></select><select name="sm"></select>
      <label><input type="checkbox">현재 재학 중</label>
      <select name="ey"></select><select name="em"></select>
    </form><button form="education-post-form" type="submit">등록</button></section>
    <script>
    const endpoint = """+json.dumps(ENDPOINT)+"""; const testCase = """+json.dumps(case)+""";
    const $ = s=>document.querySelector(s), form=$("#education-post-form"), modal=$("#modal");
    let rows=[], index=-1, modified=[];
    for(const [k,a,b] of [["sy",1960,2030],["ey",1960,2030],["sm",1,12],["em",1,12]]) {
      for(let i=a;i<=b;i++) form.elements[k].append(new Option(String(i),String(i)));
    }
    const text=r=>r.school+" "+r.startYear+"년 "+r.startMonth+"월 - "+r.endYear+"년 "+r.endMonth+"월 "+r.major;
    function render(){ $("#rows").replaceChildren(...rows.map((r,i)=>{const b=document.createElement('button');b.textContent=text(r);b.onclick=()=>{
      index=i;form.elements.school.value=r.school;form.elements.major.value=r.major;
      for(const [k,v] of [["sy",r.startYear],["sm",r.startMonth],["ey",r.endYear],["em",r.endMonth]])form.elements[k].value=String(v);
      form.querySelector('input[type=checkbox]').checked=r.inprogress;modal.hidden=false;
    };return b;}));}
    fetch(endpoint).then(r=>r.json()).then(d=>{rows=d.response.education.data;render();});
    form.onsubmit=e=>{e.preventDefault();const r=rows[index];
      rows[index]={...r,school:form.elements.school.value,major:form.elements.major.value,
      startYear:Number(form.elements.sy.value),startMonth:Number(form.elements.sm.value),
      endYear:Number(form.elements.ey.value),endMonth:Number(form.elements.em.value),inprogress:form.querySelector('input[type=checkbox]').checked};
      modified=[r.id];modal.hidden=true;render();
    };
    $("#commit").onclick=()=>{const data=structuredClone(rows);if(testCase==="tamper-proof")data[0].imageUrl="";
      fetch(endpoint,{method:"PUT",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({education:{updatedIds:modified,deletedIds:[],data}})}).catch(()=>{});
    };
    </script>"""


def exercise(case):
    state = {"education":native(),"put_count":0,"postwrite_public_reads":0}
    cmd=command()
    compile_education_update(cmd, REFERENCE)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context(service_workers="block")
        def handler(route):
            req=route.request
            cors={"access-control-allow-origin":"https://soomgo.com",
                  "access-control-allow-methods":"PUT, GET, OPTIONS",
                  "access-control-allow-headers":"content-type"}
            if req.url==ENDPOINT and req.method=="OPTIONS":
                route.fulfill(status=204,headers=cors)
            elif req.url==ENDPOINT and req.method=="GET":
                route.fulfill(status=200,content_type="application/json",headers=cors,
                    body=json.dumps({"code":0,"response":{"role":"provider","education":state["education"]}}))
            elif req.url==ENDPOINT and req.method=="PUT":
                state["put_count"]+=1
                state["education"]={"data":req.post_data_json["education"]["data"]}
                if case=="alter-postread":
                    state["education"]["data"][1]["imageUrl"]=""
                route.fulfill(status=200,headers=cors,body='{"code":0}')
            elif req.method=="GET" and req.url==PROFILE:
                route.fulfill(status=200,content_type="text/html; charset=utf-8",body=f'<a href="{PUBLIC}">미리보기</a>')
            elif req.method=="GET" and req.url==PUBLIC:
                rows = state["education"]["data"]
                if state["put_count"]:
                    state["postwrite_public_reads"] += 1
                    if case == "stale-public-once" and state["postwrite_public_reads"] == 1:
                        rows = native()["data"]
                    if case == "stale-public-always":
                        rows = native()["data"]
                route.fulfill(status=200,content_type="text/html; charset=utf-8",body=public_html(rows))
            elif req.method=="GET" and req.url==EDITOR:
                route.fulfill(status=200,content_type="text/html; charset=utf-8",body=editor_html(case))
            else:
                route.abort()
        context.route("**/*",handler)
        page=context.new_page()
        result=execute_education_update(page,cmd,REFERENCE)
        if case in ("confirmed", "stale-public-once"):
            assert result.effect is EffectState.CONFIRMED, result
            assert state["put_count"]==1
            assert state["education"]["data"][0]["major"]=="Composition"
            assert state["education"]["data"][0]["imageUrl"]==native()["data"][0]["imageUrl"]
            assert state["education"]["data"][1]==native()["data"][1]
            if case == "stale-public-once":
                assert state["postwrite_public_reads"] == 2
        elif case=="tamper-proof":
            assert result.effect is EffectState.NOT_REACHED and state["put_count"]==0, result
        else:
            assert result.effect is EffectState.UNKNOWN and state["put_count"]==1, result
            if case == "stale-public-always":
                assert state["postwrite_public_reads"] == 2
            if case == "alter-postread":
                assert state["postwrite_public_reads"] == 0
        browser.close()
    print(case,"passed")

def test_candidate_browser_write_scope():
    for case in ("confirmed","tamper-proof","alter-postread","stale-public-once","stale-public-always"):
        exercise(case)

if __name__=="__main__":
    test_candidate_browser_write_scope()
