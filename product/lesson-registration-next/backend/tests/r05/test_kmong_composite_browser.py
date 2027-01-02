"""Actual Chromium CREATE/UPDATE composition, with every network request mocked."""
import html
import json
import os
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser import writer as writer_module
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings, ephemeral_opener
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.ports.external import EffectState, WriteCommand
from app.ports.types import CreateTarget, LinkedDetail, Purpose


@pytest.mark.parametrize("borrowed", [False, True])
@pytest.mark.parametrize("mode", ["create", "update", "partial", "readback_lost", "no_proof", "detail_reset", "recovery", "missing_toast", "preexisting_match", "readback_mismatch", "wrong_target"])
def test_same_detail_save_is_used_for_create_and_update(monkeypatch, mode, borrowed):
    if mode=="recovery" and not borrowed:pytest.skip("recovery requires owner context")
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=channel,headless=True).close()
    except Error:
        pytest.skip("test browser unavailable")
    seed_dir=Path(__file__).parents[2]/"app/adapters/platform_seed"
    seed=json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf-8"))
    ref=seed["reference"]
    roles=json.loads((seed_dir/"read_roles.json").read_text(encoding="utf-8"))
    profile=replace(read_profile(1,seed["homepage_url"],ref,roles[seed["homepage_url"]]),logged_in_selector="css=#owner")
    from app.services.preparation.platform_rules import candidate_rule_sets
    rules={r.field_id:r for s in candidate_rule_sets() if s.platform_key==seed["homepage_url"] for r in s.rules}
    ids=["KMONG-P07-F01","KMONG-P07-F02","KMONG-P07-F03","KMONG-P07-F04","KMONG-EDIT-TITLE","KMONG-P08.2-F01"]
    values=["new synthetic title","category one","category two","category three","new synthetic title","full synthetic description"]
    inputs=tuple({"field_id":i,"destination":"title" if i=="KMONG-P07-F01" else "fixture:"+i,
                 "value":v,"binding":rules[i].binding} for i,v in zip(ids,values,strict=True))
    lesson=UUID("11111111-1111-4111-8111-111111111111")
    is_update = mode in {"update", "missing_toast", "preexisting_match", "readback_mismatch", "wrong_target"}
    target=LinkedDetail(1,lesson,"https://kmong.com/gig/123") if is_update else CreateTarget(1,lesson)
    purpose=Purpose.UPDATE if is_update else Purpose.CREATE
    command=WriteCommand(41,9,3,target,purpose,ref["version"],inputs=inputs,expected_effects=("EXTERNAL_"+purpose.value,))
    result_url="https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702"
    labels=[rules[i].binding["locator"].split("=",1)[1] for i in ids[1:4]]
    placeholder=rules[ids[0]].binding["locator"].split("=",1)[1]
    title_binding=rules[ids[4]].binding["locator"]
    # Pin the actual Reference's title selector, not a hard-coded replacement.
    assert title_binding.startswith("placeholder=") or title_binding.startswith("css=")
    edit_placeholder=title_binding.split("=",1)[1] if title_binding.startswith("placeholder=") else placeholder
    # The deployed Kmong edit title uses a placeholder or a named text field.
    edit_input='<input id="edit-title" placeholder="'+html.escape(edit_placeholder,quote=True)+'" name="title">'
    if title_binding.startswith("css="):
        import re
        m=re.search(r'\[name="([^"]+)"\]',title_binding)
        if m: edit_input='<input id="edit-title" name="'+html.escape(m[1],quote=True)+'">'
        else:
            m=re.search(r'\[placeholder="([^"]+)"\]',title_binding)
            if m: edit_input='<input id="edit-title" placeholder="'+html.escape(m[1],quote=True)+'">'
    new_html=f"""<!doctype html><meta charset=utf-8><div><input id="title" placeholder="{html.escape(placeholder,quote=True)}"><span id="counter">0/30</span></div><div id="cats"></div><div id="choices"></div>
     <button id="next" disabled>실행</button><script>
     const labels={json.dumps(labels)}, vals={json.dumps(values[1:4])}, selected=[];
     document.querySelector('#next').textContent='\ub2e4\uc74c';
     function draw() {{
       document.querySelector('#cats').innerHTML=labels.slice(0,Math.min(selected.length+1,3)).map((l,i)=>'<button data-i="'+i+'"><label>'+l+'</label><span>'+(selected[i]||'')+'</span></button>').join('');
       for(const button of document.querySelectorAll('button[data-i]')) button.onclick=()=>{{const i=Number(button.dataset.i);const o=document.createElement('button');o.textContent=vals[i];o.onclick=()=>{{selected[i]=vals[i];document.querySelector('#choices').replaceChildren();draw()}};document.querySelector('#choices').replaceChildren(o)}};
       document.querySelector('#next').disabled=selected.length!==3||!document.querySelector('#title').value;
     }}
     document.querySelector('#title').oninput=()=>{{document.querySelector('#counter').textContent=document.querySelector('#title').value.length+'/30';draw()}};draw();
     document.querySelector('#next').onclick=async()=>{{await fetch('/mock-create',{{method:'POST',body:JSON.stringify([document.querySelector('#title').value,...selected])}});location.href={json.dumps(result_url)}}};
     </script>"""
    if mode=="recovery":new_html=new_html.replace("'\\ub2e4\\uc74c'","'Next step'").replace("'\ub2e4\uc74c'","'Next step'")
    # Use exact observed role label change; the DOM id and native handler remain native.
    if mode=="recovery":new_html=new_html.replace("textContent='다음'","textContent='Next step'")
    writes=[]
    state={"new": is_update, "title": values[0], "description": values[-1] if mode=="preexisting_match" else "original description" if is_update else "", "list_reads": 0, "edit_reads": 0}
    def fixture(context,_):
        def handle(route):
            req=route.request; parts=urlsplit(req.url)
            if mode=="recovery" and req.url=="https://api.kmong.com/gig-app/seller/seller-dashboard/v1/gigs/registration-status-counts":
                route.fulfill(status=200,headers={"Access-Control-Allow-Origin":"https://kmong.com"},json={"statusCounts":[{"status":"TEMP","count":1+int(state["new"])}]});return
            if parts.hostname!="kmong.com": route.abort();return
            if req.method=="POST" and parts.path=="/mock-create":
                writes.append("create"); state["new"]=True;state["title"]=json.loads(req.post_data)[0]
                route.fulfill(status=200,body="ok");return
            if req.method=="POST" and parts.path=="/mock-save":
                writes.append("edit")
                state["edit_reads_before_save"] = state["edit_reads"]
                if mode=="partial":
                    route.abort();return
                if mode != "readback_mismatch": state.update(json.loads(req.post_data))
                route.fulfill(status=200,body="ok");return
            if req.method!="GET":route.abort();return
            if parts.path=="/my-gigs/new": body=new_html
            elif parts.path=="/my-gigs":
                state["list_reads"] += 1
                if mode=="readback_lost" and state["list_reads"]==1:
                    route.abort();return
                if mode=="no_proof":
                    route.fulfill(status=200,content_type="text/html",body='<div id="owner">Signed in</div><main></main>');return
                label=profile.list_item_selector.split('aria-label="')[1].split('"')[0]
                cats="".join(f"<span>{html.escape(v)}</span>" for v in values[1:4])
                body=f"""<div id="owner">Signed in</div><main><div class="py-6"><h3>{html.escape(state['title'])}</h3><nav aria-label="{html.escape(label)}">{cats}</nav><span>#123</span><a href="{result_url}">edit</a></div></main>""" if state["new"] else "<main></main>"
                if mode=="recovery":
                    total_label=profile.list_total_selector.split('aria-label="')[1].split('"')[0]
                    row_label=profile.list_item_selector.split('aria-label="')[1].split('"')[0]
                    rows=f'<div class="py-6"><h3>Existing listing</h3><nav aria-label="{row_label}"></nav><span>#999</span><span class="font-bold typo-14">TEMP</span></div>'
                    if state["new"]:rows+=f'<div class="py-6"><h3>{html.escape(state["title"])}</h3><nav aria-label="{row_label}">{cats}</nav><span>#123</span><span class="font-bold typo-14">TEMP</span><a href="{result_url}">edit</a></div>'
                    body=f'<div id="owner">Signed in</div><nav aria-label="{total_label}"><a href="?statusType=ALL">{1+int(state["new"])}</a></nav><main>{rows}</main><script>fetch("https://api.kmong.com/gig-app/seller/seller-dashboard/v1/gigs/registration-status-counts").then(r=>r.json())</script>'
            elif parts.path=="/my-gigs/edit/123":
                state["edit_reads"]+=1
                if mode=="wrong_target" and writes:
                    route.fulfill(status=302, headers={"location":"/my-gigs/edit/999"});return
                payload=json.dumps({"title":state["title"],"description":state["description"]})
                body=f"""<!doctype html><meta charset=utf-8>{edit_input}
                <div id="DESCRIPTION"><div class="tiptap" contenteditable="true"></div></div>
                <button id="save">임시 저장하기</button><div id="saved" hidden>지금까지 작성한 내용이 저장됐어요</div>
                <script>
                const data={payload};document.querySelector('#edit-title').value=data.title;document.querySelector('.tiptap').textContent=data.description;
                document.querySelector('#save').onclick=async()=>{{await fetch('/mock-save',{{method:'POST',body:JSON.stringify({{title:document.querySelector('#edit-title').value,description:document.querySelector('.tiptap').textContent}})}});document.querySelector('#saved').hidden=false}};
                </script>"""
            else:route.abort();return
            if mode in {"missing_toast", "preexisting_match", "readback_mismatch", "wrong_target"} and parts.path=="/my-gigs/edit/123":
                body=body.replace("document.querySelector('#saved').hidden=false", "")
            if mode=="detail_reset" and parts.path=="/my-gigs/edit/123":
                body += "<script>document.querySelector('.tiptap').addEventListener('input',()=>setTimeout(()=>document.querySelector('.tiptap').textContent='',30));</script>"
            route.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        context.route("**/*",handle)
        return handle
    monkeypatch.setattr(writer_module,"install_write_host_guard",fixture)
    monkeypatch.setattr(writer_module,"install_read_only_guard",lambda context,hosts,log: fixture(context,hosts))
    settings=BrowserSettings(channel=channel,navigation_timeout_ms=3000,settle_timeout_ms=2000,block_service_workers=mode=="recovery")
    if borrowed:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=channel, headless=True)
            context = browser.new_context(service_workers="block" if mode=="recovery" else "allow")
            context.route("**/*", lambda route: route.abort())  # never contact a live platform
            anchor = context.new_page()
            page = context.new_page()
            class Live:
                def run_authorized_write(self, owner, platform, work, run):
                    assert (owner, platform, work) == (3, 1, 9)
                    return True, run(page)
            def unexpected_open(*args):
                pytest.fail("new browser opened despite authenticated context")
            wr=ReferenceBrowserWriter({1:profile},unexpected_open,settings,enabled=True,live=Live())
            if mode=="recovery":
                from app.adapters.browser import native_recovery as recovery_module
                from app.adapters.browser.recovery_session import RecoverySessions
                from app.services.operations.digest import canonical_digest
                from tests.r05.recovery_fixture import FixtureReadFence,admit_fixture_candidate
                from datetime import datetime,UTC
                monkeypatch.setattr(recovery_module,"ReadOnlyEffectFence",FixtureReadFence)
                fixture(context,None)
                registry=RecoverySessions(wr.live,lambda:datetime.now(UTC))
                wr.recovery_sessions=registry
                wr.recovery_scopes={profile.origin:(canonical_digest(ref),frozenset({profile.list_path,"https://kmong.com/my-gigs/new","https://api.kmong.com/gig-app/seller/seller-dashboard/v1/gigs/registration-status-counts"}),"Next step","button")}
                initial=wr.execute(command,ref)
                assert initial.effect is EffectState.NOT_REACHED and initial.reason_code=="structure_changed",initial
                assert writes==[]
                key=admit_fixture_candidate(registry,command)
                result=registry.execute_native(key)
                assert registry.execute_native(key) is None
            else:result=wr.execute(command,ref)
            assert set(context.pages) == {anchor, page}
            assert anchor.url == "about:blank"
            browser.close()
    else:
        result=ReferenceBrowserWriter({1:profile},ephemeral_opener(settings),settings,enabled=True).execute(command,ref)
    if mode=="detail_reset":
        assert writes == ["create"]  # Never click the detail save on a reset field.
        assert result.effect is EffectState.UNKNOWN
        assert result.url=="https://kmong.com/gig/123"
        assert len(result.observed)==4
        return
    if mode=="no_proof":
        assert writes == ["create"]
        assert result.effect is EffectState.UNKNOWN
        assert result.url == "https://kmong.com/gig/123"
        assert not result.observed
        return
    assert writes==(["edit"] if is_update else ["create","edit"]), (result.reason_code,result.failure_stage,writes)
    if mode in {"preexisting_match", "readback_mismatch", "wrong_target"}:
        assert result.effect is EffectState.UNKNOWN
        assert state["edit_reads"]==2
        assert result.reason_code==("current_values_match_effect_unknown" if mode=="preexisting_match" else "response_lost")
        assert result.claim_record_id==command.claim_record_id
        assert not result.effects
        return
    if mode=="create":
        # The borrowed flow retains the initial editor, rather than opening
        # a second document before save. Independent post-save proof remains.
        assert state["edit_reads_before_save"] == (1 if borrowed else 2)
        assert state["edit_reads"] > state["edit_reads_before_save"]
    if mode=="missing_toast":
        assert state["edit_reads"]==2
        assert result.claim_record_id==command.claim_record_id
    if mode=="partial":
        assert result.effect is EffectState.UNKNOWN
        assert result.url=="https://kmong.com/gig/123"
        assert len(result.observed)==4
    else:
        assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage)
        assert {field.field_id:field.value for field in result.observed}==dict(zip(ids,values))


def test_full_fixture_compiles_both_phases_without_duplicate_read_locators():
    from app.services.preparation.engine import ConversionEngine, StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.adapters.browser.write_plan import compile_write_plan
    from app.adapters.browser.writer import _edit_readback_contract
    from tests.test_backend_candidate_conversion import _request, _seed
    seed = _seed("kmong")
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req = _request(seed, latest=fixture, materials=[{"url": "https://files.test/cover.jpg", "targets": ["/latest/lesson"], "media_type": "image/jpeg", "size_bytes": 10000, "width": 1000, "height": 800}])
    form = engine.prepare_entire_form(req)
    ready = [i for i in form.items if i["status"] == "READY" and i["value"] is not None]
    assert len(ready) == 32
    initial = tuple(i for i in ready if i["binding"]["page_url"] == "https://kmong.com/my-gigs/new")
    detail = tuple(i for i in ready if "/my-gigs/edit/" in i["binding"]["page_url"] and i["field_id"] != "KMONG-EDIT-TITLE")
    lesson = UUID("11111111-1111-4111-8111-111111111111")
    create = WriteCommand(1, 1, 1, CreateTarget(1, lesson), Purpose.CREATE, seed["reference"]["version"], inputs=initial, expected_effects=("EXTERNAL_CREATE",))
    assert len(compile_write_plan(create, seed["reference"]).inputs) == 4
    edit=replace(create,target=LinkedDetail(1,lesson,"https://kmong.com/gig/1"),purpose=Purpose.UPDATE,inputs=detail,expected_effects=("EXTERNAL_UPDATE",))
    plan=compile_write_plan(edit,seed["reference"],own_list_links=["https://kmong.com/my-gigs/edit/1?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
    assert len(detail) == 27 and len(plan.inputs) == 52
    roles=json.loads((Path(__file__).parents[2]/"app/adapters/platform_seed/read_roles.json").read_text(encoding="utf-8"))
    profile=read_profile(1,seed["homepage_url"],seed["reference"],roles[seed["homepage_url"]])
    assert _edit_readback_contract(seed["reference"],profile,plan) is not None


def test_kmong_edit_opens_only_required_pinned_sections(monkeypatch):
    from types import SimpleNamespace
    from app.adapters.browser.writer import _open_kmong_edit_sections
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=channel,headless=True).close()
    except Error:
        pytest.skip("test browser unavailable")
    seed=json.loads((Path(__file__).parents[2]/"app/adapters/platform_seed/references/kmong.json").read_text(encoding="utf-8"))
    plan=SimpleNamespace(inputs=[SimpleNamespace(field_id="KMONG-P08.4-F01"),SimpleNamespace(field_id="KMONG-P08.5-F04")])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=channel,headless=True)
        page=browser.new_page()
        page.set_content("""<section id="core"><button aria-expanded="false">Core</button></section><section id="additional"><button aria-expanded="false">Additional</button></section>
           <script>window.clicked=0;for(const b of document.querySelectorAll('button'))b.onclick=()=>{window.clicked++;b.setAttribute('aria-expanded','true');b.parentElement.append(document.createElement('input'))};</script>""")
        assert _open_kmong_edit_sections(page,seed["reference"],plan,1000)
        assert page.locator("section input").count()==2
        assert page.evaluate("window.clicked")==2
        assert _open_kmong_edit_sections(page,seed["reference"],plan,1000)
        assert page.evaluate("window.clicked")==2
        page.set_content("<section id='core'><button aria-expanded='false'>Core</button></section>")
        assert not _open_kmong_edit_sections(page,{"pages":[]},plan,1000)
        assert page.locator("section > button").get_attribute("aria-expanded")=="false"
        # First click is swallowed while React hydrates; opening additional also resets core once.
        page.set_content("""<section id=core><button aria-expanded=false>Core</button></section><section id=additional><button aria-expanded=false>Additional</button></section><script>
        window.counts={core:0,additional:0};
        for(const b of document.querySelectorAll('button')) b.onclick=()=>{const id=b.parentElement.id;window.counts[id]++;if(id==='core'&&window.counts[id]===1)return;b.setAttribute('aria-expanded','true');if(id==='additional'&&window.counts[id]===1)document.querySelector('#core button').setAttribute('aria-expanded','false')};
        </script>""")
        assert _open_kmong_edit_sections(page,seed["reference"],plan,2500)
        assert page.locator('section button[aria-expanded=true]').count()==2
        assert page.evaluate('window.counts') == {'core':2,'additional':1}
        browser.close()
