"""Real local Chromium, hermetic owner/editor fixtures; never contact Kmong."""
import html
import json
import os
import shutil
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser import writer
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings, ephemeral_opener
from app.ports.external import EffectState, WriteCommand
from app.ports.types import LinkedDetail, Purpose
from app.services.kmong_delta import PRICE, TITLE
from app.services.preparation.platform_rules import candidate_rule_sets


@pytest.mark.parametrize("field,mode", [
    (PRICE,"one"), (PRICE,"one_placeholders"), (PRICE,"three"), (PRICE,"stale_price"), (PRICE,"wrong_package"),
    (PRICE,"filled_placeholder"), (PRICE,"mode_mismatch"),
    (PRICE,"wrong_count"), (PRICE,"published"), (PRICE,"lost_readback"),
    (TITLE,"success"), (TITLE,"stale_title"), (TITLE,"published"), (TITLE,"lost_readback"),
    (TITLE,"missing_reference"),
])
def test_scoped_update_native_compare_and_readback(monkeypatch, field, mode):
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    executable = None
    with sync_playwright() as pw:
        try:
            pw.chromium.launch(channel=channel, headless=True).close()
        except Error:
            executable = shutil.which("chromium") if channel is None else None
            if executable is None:
                pytest.skip("test browser unavailable")
            try:
                pw.chromium.launch(executable_path=executable, headless=True).close()
            except Error:
                pytest.skip("test browser unavailable")
    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    seed = json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf8"))
    ref = seed["reference"]
    roles = json.loads((seed_dir/"read_roles.json").read_text(encoding="utf8"))
    profile = replace(read_profile(1, seed["homepage_url"], ref, roles[seed["homepage_url"]]),
                      logged_in_selector="css=#owner")
    if mode == "missing_reference":
        for p in ref["pages"]:
            for item in p["items"]:
                if item.get("locator", {}).get("fixed") == 'css=[role="dialog"] button:has-text("변경하기")':
                    item["actions"] = []
    rules = {r.field_id:r for s in candidate_rule_sets() if s.platform_key=="https://kmong.com" for r in s.rules}
    old_title, new_title = "Original title", "Changed title"
    names = ["Basic", "Standard", "Premium"] if mode=="three" else ["Basic"]
    past = [150000,250000,350000] if mode=="three" else [150000]
    future = [160000,*past[1:]]
    cats = ["category one","category two","category three"]
    guard = {"version":1,"field":field,"title":old_title,"categories":cats,
             "before":past if field==PRICE else old_title,"after":future if field==PRICE else new_title}
    if field==PRICE: guard["names"]=names
    row = {"field_id":field,"destination":"kmong-edit:"+field,"binding":rules[field].binding,
           "value":guard["after"],"expected_previous":guard["before"],"kmong_delta_guard":guard}
    link="https://kmong.com/gig/123"
    edit="https://kmong.com/my-gigs/edit/123?rootCategoryId=1&subCategoryId=2&thirdCategoryId=3"
    command=WriteCommand(41,9,3,LinkedDetail(1,UUID(int=1),link),Purpose.UPDATE,ref["version"],
                         inputs=(row,),expected_effects=("EXTERNAL_UPDATE",))
    state={"title":"Other title" if mode=="stale_title" else old_title,
           "names":["Other"] if mode=="wrong_package" else (["Basic","Extra"] if mode=="wrong_count" else names),
           "prices":[140000] if mode=="stale_price" else ([150000,200000] if mode=="wrong_count" else past),
           "media":"keep untouched"}
    writes=[]
    def fixture(context, *_):
        def handle(route):
            request=route.request
            path=urlsplit(request.url).path
            cors={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Methods":"PUT",
                  "Access-Control-Allow-Headers":"content-type"}
            if request.method=="OPTIONS":
                route.fulfill(status=200,headers=cors);return
            if request.method=="PUT" and path=="/gig-app/gig-module/v1/gig-modules/form/123/draft":
                writes.append(("title",request.post_data_json))
                if mode!="lost_readback":state["title"]=request.post_data_json["title"]
                route.fulfill(status=200,headers=cors,body="{}");return
            if request.method=="POST" and path=="/mock-save":
                writes.append(("price",request.post_data_json))
                if mode!="lost_readback":state["prices"]=request.post_data_json
                route.fulfill(status=200,body="ok");return
            if request.method!="GET" or urlsplit(request.url).hostname!="kmong.com":
                route.abort();return
            if path=="/my-gigs":
                status="판매중" if mode=="published" else "승인 전"
                category="".join(f"<span>{html.escape(c)}</span>" for c in cats)
                body=f'<div id="owner">Signed in</div><main><div class="py-6"><h3>{html.escape(state["title"])}</h3><nav aria-label="카테고리">{category}</nav><span>#123</span><span class="font-bold typo-14">{status}</span><a href="{edit}">edit</a></div></main>'
            elif path=="/my-gigs/edit/123":
                controls="".join(f'<textarea name="PACKAGE_OPTION_GROUP.valueData.packages.0.values.{i}.packageValue">{html.escape(n)}</textarea><div><label>금액(VAT 포함)</label><input class="price" value="{v}"></div>' for i,(n,v) in enumerate(zip(state["names"],state["prices"])))
                if mode in ("one_placeholders", "filled_placeholder"):
                    controls += "".join(
                        f'<textarea name="PACKAGE_OPTION_GROUP.valueData.packages.0.values.-1.packageValue" disabled></textarea><div><label>금액(VAT 포함)</label><input class="price-placeholder" disabled value="{v}"></div>'
                        for v in (("1","") if mode=="filled_placeholder" else ("","")))
                mode_checked = "checked" if len(names)==3 or mode=="mode_mismatch" else ""
                t=html.escape(state["title"],quote=True)
                body=f'''<!doctype html><meta charset=utf-8><h2>{t}</h2><button id=edit>편집</button>
                <section role=dialog hidden><input placeholder="제목을 입력해 주세요" value="{t}"><span id=count>{len(t)}/30</span><button id=submit>변경하기</button></section>
                <input id="package-type-switch" role="switch" type="checkbox" {mode_checked}><div id="PACKAGE_OPTION_GROUP">{controls}</div><div id=media>{state["media"]}</div>
                <button id=save>임시 저장하기</button><div id=saved hidden>지금까지 작성한 내용이 저장됐어요</div>
                <script>
                  const d=document.querySelector('section'),t=d.querySelector('input');
                  document.querySelector('#edit').onclick=()=>d.hidden=false;
                  t.oninput=()=>document.querySelector('#count').textContent=t.value.length+'/30';
                  document.querySelector('#submit').onclick=async()=>{{const r=await fetch('https://api.kmong.com/gig-app/gig-module/v1/gig-modules/form/123/draft',{{method:'PUT',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{title:t.value}})}});if(r.ok){{document.querySelector('h2').textContent=t.value;d.hidden=true;}}}};
                  document.querySelector('#save').onclick=async()=>{{await fetch('/mock-save',{{method:'POST',body:JSON.stringify([...document.querySelectorAll('.price')].map(x=>Number(x.value.replaceAll(',',''))))}});document.querySelector('#saved').hidden=false;}};
                </script>'''
            else:
                route.abort();return
            route.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        context.route("**/*",handle)
        return handle
    monkeypatch.setattr(writer,"install_write_host_guard",fixture)
    monkeypatch.setattr(writer,"install_read_only_guard",fixture)
    settings=BrowserSettings(channel=channel,executable_path=executable,navigation_timeout_ms=2500,settle_timeout_ms=1200,block_service_workers=True)
    executor=writer.ReferenceBrowserWriter({1:profile},ephemeral_opener(settings),settings,enabled=True)
    result=executor.execute(command,ref)
    if mode in ("one","one_placeholders","three","success"):
        assert result.effect is EffectState.CONFIRMED,result
        assert len(writes)==1 and result.observed[0].value==guard["after"]
    elif mode=="lost_readback":
        assert result.effect is EffectState.UNKNOWN,result
        assert len(writes)==1
    else:
        assert result.effect is EffectState.NOT_REACHED,result
        assert not writes
    assert state["media"]=="keep untouched"


@pytest.mark.parametrize("mode", ["single", "three", "enabled_extra", "filled_extra"])
def test_full_detail_reads_only_active_grades(monkeypatch, mode):
    from app.adapters.browser.kmong_detail import read_kmong_form
    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    ref = json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf8"))["reference"]
    # The unrelated expandable sections are outside this fixture.
    monkeypatch.setattr(writer, "_open_kmong_edit_sections", lambda *_: True)
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=channel, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        count = 3 if mode=="three" else 1
        checked = "checked" if count==3 else ""
        chunks = [f'<input id="package-type-switch" role="switch" type="checkbox" {checked}>']
        for i in range(3):
            active = i<count
            disabled = "" if active or mode=="enabled_extra" else "disabled"
            grade = i if active else -1
            chunks.append(f'<textarea name="PACKAGE_OPTION_GROUP.valueData.packages.0.values.{grade}.packageValue" {disabled}>{"Package "+str(i) if active else ""}</textarea>')
            chunks.append(f'<textarea name="PACKAGE_OPTION_GROUP.valueData.packages.1.values.{grade}.packageValue" {disabled}>{"Description "+str(i) if active else ""}</textarea>')
            for name, value in [
                ("금액(VAT 포함)", str(150000+i*10000)),
                ("작업 기간","30"),
                ("수정 횟수","0"),
                ("1회당 레슨시간","60"),
                ("레슨 횟수","4"),
            ]:
                raw_value=value if active else ("1" if mode=="filled_extra" and name.startswith("금액") else "")
                chunks.append(f'<div><label>{name}*</label><input value="{raw_value}" {disabled}></div>')
            chunks.append(f'<div><label>강의실 제공 포함</label><input type="checkbox" {disabled}></div>')
        page.set_content('<div id="PACKAGE_OPTION_GROUP">'+''.join(chunks)+'</div>')
        result=read_kmong_form(page,ref,"Title",["A","B","C"],500)
        browser.close()
        assert result["KMONG-P08.3.1-F01"]=={"state":"present","value":count==3}
        if mode in ("enabled_extra","filled_extra"):
            assert result[PRICE]["state"]=="unknown"
        else:
            assert result[PRICE]=={"state":"present","value":[150000+i*10000 for i in range(count)]}
            assert result["KMONG-P08.3.1-F02"]["value"]==["Package "+str(i) for i in range(count)]
            assert result["KMONG-P08.3.1-F10"]["value"]==[False]*count
            for key in ("F03","F05","F06","F07","F08"):
                assert len(result["KMONG-P08.3.1-"+key]["value"])==count


@pytest.mark.parametrize("gallery, expected", [
    ('<div id="VIDEO_GALLERY"><p>(1/6)</p><span>stored.mp4</span></div>', {"state":"present", "value":[{"file_name":"stored.mp4"}]}),
    ('<div id="VIDEO_GALLERY"><p>(0/6)</p></div>', {"state":"absent"}),
    ('<div id="VIDEO_GALLERY"><p>(2/6)</p><span>stored.mp4</span></div>', {"state":"unknown"}),
])
def test_full_detail_reads_pinned_video_names_without_inventing_urls(monkeypatch, gallery, expected):
    from app.adapters.browser.kmong_detail import read_kmong_form
    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    ref = json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf8"))["reference"]
    monkeypatch.setattr(writer, "_open_kmong_edit_sections", lambda *_: True)
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=channel, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(gallery)
        result = read_kmong_form(page, ref, "Title", ["A", "B", "C"], 500)
        browser.close()
    assert result["KMONG-P08.2-F05"] == expected



def test_guarded_curriculum_compiles_only_existing_row_and_native_readback(monkeypatch):
    from app.adapters.browser.write_plan import compile_write_plan
    from app.services.kmong_delta import CURRICULUM, CURRICULUM_IMAGE
    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    ref = json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf8"))["reference"]
    rules = {r.field_id:r for s in candidate_rule_sets() if s.platform_key=="https://kmong.com" for r in s.rules}
    guard={"version":2,"title":"Title","categories":["A","B","C"],"before":{CURRICULUM:["old content"]},"after":{CURRICULUM:["new content"]},"names":["Basic"],"context":{CURRICULUM_IMAGE:[{"row_index":0,"file_name":"stored.png"}]}}
    row={"field_id":CURRICULUM,"destination":"kmong-edit:"+CURRICULUM,"binding":rules[CURRICULUM].binding,"value":guard["after"][CURRICULUM],"expected_previous":guard["before"][CURRICULUM],"kmong_delta_guard":guard}
    command=WriteCommand(41,9,3,LinkedDetail(1,UUID(int=1),"https://kmong.com/gig/123"),Purpose.UPDATE,ref["version"],inputs=(row,),expected_effects=("EXTERNAL_UPDATE",))
    plan=compile_write_plan(command,ref,own_list_links=["https://kmong.com/my-gigs/edit/123?rootCategoryId=1&subCategoryId=2&thirdCategoryId=3"])
    assert len(plan.inputs)==1 and plan.inputs[0].add_selector is None
    assert plan.inputs[0].selector.endswith('curriculums.0.description"]')
    monkeypatch.setattr(writer,"_open_kmong_edit_sections",lambda *_:True)
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(channel=channel,headless=True)
        except Error: pytest.skip("test browser unavailable")
        page=browser.new_page(); page.route("**/*",lambda route:route.abort())
        page.set_content('<textarea name="CURRICULUM.valueData.curriculums.0.description">old content</textarea>')
        assert page.locator(plan.inputs[0].selector).count()==1
        page.locator(plan.inputs[0].selector).fill(plan.inputs[0].value)
        assert page.locator(plan.inputs[0].selector).input_value()=="new content"
        browser.close()



def test_guarded_timetable_compiles_only_existing_slots():
    from app.adapters.browser.write_plan import compile_write_plan
    from app.services.kmong_delta import TIMETABLE
    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    ref = json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf8"))["reference"]
    rules = {r.field_id:r for s in candidate_rule_sets() if s.platform_key=="https://kmong.com" for r in s.rules}
    day,start,end=TIMETABLE
    guard={"version":2,"title":"Title","categories":["A","B","C"],"before":{day:["수"],start:["18:00"]},"after":{day:["목"],start:["18:30"]},"names":["Basic"],"context":{end:["20:00"]}}
    inputs=tuple({"field_id":key,"binding":rules[key].binding,"value":guard["after"][key],"expected_previous":guard["before"][key],"kmong_delta_guard":guard} for key in (day,start))
    cmd=WriteCommand(41,9,3,LinkedDetail(1,UUID(int=1),"https://kmong.com/gig/123"),Purpose.UPDATE,ref["version"],inputs=inputs,expected_effects=("EXTERNAL_UPDATE",))
    plan=compile_write_plan(cmd,ref,own_list_links=["https://kmong.com/my-gigs/edit/123?rootCategoryId=1&subCategoryId=2&thirdCategoryId=3"])
    assert len(plan.inputs)==2 and all(x.add_selector is None for x in plan.inputs)
    assert [x.field_id for x in plan.inputs]==[day,start]
    assert all('@role="combobox"' in x.selector for x in plan.inputs)

@pytest.mark.parametrize("mode", ["closed", "open", "ambiguous", "wrong_options", "same"])
def test_kmong_observed_recruitment_multiselect(mode):
    from app.adapters.browser.write_plan import PlannedInput
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=channel, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        choices = ["개인레슨", "그룹교육", "기업강의"]
        initial = choices[:2] if mode == "ambiguous" else choices[:1]
        if mode == "wrong_options":
            choices[-1] = "Other"
        fixture = """
        <div id="METADATA"><div id="control" style="width:200px; height:40px">
        <p class="truncate"></p><input role="combobox" readonly
        id="react-select-gig-metadata-0-input" aria-expanded="false"></div>
        <div id="menu"></div></div>
        <script>
        const choices = CHOICES, selected = new Set(INITIAL);
        const control = document.querySelector('#control'), menu = document.querySelector('#menu');
        const input = control.querySelector('input'), label = control.querySelector('p');
        const close = () => {menu.innerHTML=''; input.setAttribute('aria-expanded','false');};
        function render() {
          label.textContent = [...selected].join(', ');
          menu.innerHTML = '';
          if(input.getAttribute('aria-expanded') !== 'true') return;
          choices.forEach((name,i) => {
            const option=document.createElement('div');
            option.id='react-select-gig-metadata-0-option-'+i;
            option.setAttribute('role','option'); option.setAttribute('aria-selected', String(selected.has(name)));
            option.textContent = name;
            option.onclick=()=> {
              selected.has(name) ? selected.delete(name) : selected.add(name);
              if(CLOSE_AFTER) close();
              render();
            };
            menu.append(option);
          });
        }
        control.onclick=()=> {input.setAttribute('aria-expanded','true'); render();};
        input.onkeydown=e=> {if(e.key==='Escape') close();};
        render();
        </script>
        """.replace("CHOICES", json.dumps(choices, ensure_ascii=False)).replace(
            "INITIAL", json.dumps(initial, ensure_ascii=False)).replace(
            "CLOSE_AFTER", "false" if mode == "open" else "true")
        page.set_content(fixture)
        desired = "개인레슨" if mode == "same" else "그룹교육"
        locator = page.locator("#METADATA input")
        if mode == "ambiguous":
            assert not writer._replace_kmong_recruitment_type(page, locator, ", ".join(initial), desired)
        else:
            result = writer._replace_kmong_recruitment_type(page, locator, initial[0], desired)
            assert result is (mode != "wrong_options")
        assert writer._selected_combobox(locator) == (
            desired if mode in {"closed", "open", "same"} else ", ".join(initial)
        )
        browser.close()
