"""Scoped Prompie curriculum contract and offline browser normal path."""
import html,json
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID
import pytest
from playwright.sync_api import sync_playwright
from app.adapters.browser.prompie_lesson import ADD,EDIT,LIST,PRICE,ORIGIN,DELETE_API,compile_prompie_plan,execute_prompie_page
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import CreateTarget,LinkedDetail,Purpose
from app.ports.external import WriteCommand,EffectState

REF=json.loads((Path(__file__).resolve().parents[2]/"app/adapters/platform_seed/references/prompie.json").read_text(encoding="utf8"))["reference"]
LID=UUID("11111111-1111-4111-8111-111111111111")
SERVICE="rap"
TARGET=EDIT.format(lessonId="fixtureA")
ADD_URL=ADD.format(service_code=SERVICE)
LIST_URL=LIST.format(service_code=SERVICE)
DATA={"title":"Title","purpose":"Hobby","level":"Beginner","location":"Online","period":"4 classes","description":"Description","type":"private","time":"60","amount":"30000","step":"Stage 1","steptext":"Practice"}

def command(purpose,data=None):
    rows=[]
    if data is not None:
        create=purpose is Purpose.CREATE
        for k in ("title","purpose","level","location","period","description"):
            selector=(f'css=input[name="{k}"]' if k!="description" else 'css=textarea[name="description"]') if create else f'css=#id_{k}'
            rows.append((selector,data[k]))
        if create:
            rows.append(('css=input[type=radio][name="type"]',data["type"]))
        else:
            rows.extend((f"css=#id_type_{i}",data["type"]==v) for i,v in enumerate(("private","small_group","big_group")))
        rows.extend((("css=select.price-time-input",data["time"]+"분"),("css=input.price-price-input",data["amount"]),
                     ("css=input.step-title-input",data["step"]),("css=textarea.step-text-input",data["steptext"])))
    base=ADD if purpose is Purpose.CREATE else EDIT
    inputs=tuple({"field_id":f"f{i}","binding":{"page_url":base,"locator":selector,"locator_kind":"fixed"},"value":value} for i,(selector,value) in enumerate(rows))
    if purpose is Purpose.UPDATE:
        old=[DATA[k] for k in ("title","purpose","level","location","period","description")]+[DATA["type"]==v for v in ("private","small_group","big_group")]+[DATA["time"]+"분",DATA["amount"],DATA["step"],DATA["steptext"]]
        inputs=tuple({**row,"expected_previous":value} for row,value in zip(inputs,old,strict=True))
    return WriteCommand(9,8,1,CreateTarget(3,LID) if purpose is Purpose.CREATE else LinkedDetail(3,LID,TARGET),purpose,REF["version"],inputs,expected_effects=(f"EXTERNAL_{purpose.value}",),prompie_service={"code":SERVICE,"label":"Rap"} if purpose is Purpose.CREATE else None)

def test_prompie_plan_requires_scope_and_coupled_rows():
    cmd=command(Purpose.CREATE,DATA)
    plan=compile_prompie_plan(cmd,REF,SERVICE)
    assert plan.price_rows[2]==(("60분","30000"),)
    assert plan.stages[2]==(("Stage 1","Practice"),)
    with pytest.raises(WritePlanRejected):
        compile_prompie_plan(cmd,REF,"")
    with pytest.raises(WritePlanRejected):
        compile_prompie_plan(command(Purpose.CREATE,{**DATA,"time":"47"}),REF,SERVICE)

@pytest.mark.parametrize('native',[False,True])
@pytest.mark.parametrize('recover',[False,True])
def test_prompie_offline_curriculum_crud(native,recover,monkeypatch):
    if recover and not native:pytest.skip('native recovery uses the actual approved POST form')
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(headless=True)
        except Exception as e:pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context(service_workers="block" if recover else "allow")
        state={"exists":False,"other_exists":True,"data":DATA.copy(),"writes":[]}
        def form(url):
            d=state["data"]
            fields="".join(f'<input id="id_{k}" value="{html.escape(d[k],quote=True)}">' for k in ("title","purpose","level","location","period"))
            radios="".join(f'<input type="radio" id="id_type_{i}" name="type" value="{v}" {"checked" if d["type"]==v else ""}>' for i,v in enumerate(("private","small_group","big_group")))
            markup=fields+radios+f"""<textarea id="id_description">{html.escape(d["description"])}</textarea>
            <div class="price-element"><select class="price-time-input"><option value="60">60분</option><option value="90">90분</option></select><input class="price-price-input" value="{d['amount']}"></div>
            <div class="step-element"><input class="step-title-input" value="{d['step']}"><textarea class="step-text-input">{d['steptext']}</textarea></div>
            <button id="save-lesson">Save</button>
            <script>
            document.querySelector('select').value='{d['time']}';
            document.querySelector('button').onclick=()=>{{
              const obj={{}};for(const k of ['title','purpose','level','location','period','description'])obj[k]=document.querySelector('#id_'+k).value;
              obj.type=document.querySelector('input[name=type]:checked').value;
              obj.time=document.querySelector('select').value;obj.amount=document.querySelector('.price-price-input').value;
              obj.step=document.querySelector('.step-title-input').value;obj.steptext=document.querySelector('.step-text-input').value;
              fetch('/fixture-save',{{method:'POST',body:JSON.stringify(obj)}}).then(()=>location.href='{LIST_URL}')
            }}
            </script>"""
            if recover and url==ADD_URL:markup=markup.replace('id="save-lesson"','id="changed-save"')
            if native:
                # Same controls but real native HTML form submission; the
                # platform's successful redirect need not be the owner list.
                markup=markup.split("<script>")[0]+f"<script>document.querySelector('select').value='{d['time']}';for(const el of document.querySelectorAll('input,textarea,select')){{if(!el.name)el.name=el.id||el.className;}}</script>"
                return f'<form action="{url}" method="post">'+markup+'</form>'
            return markup
        def handler(r):
            u=r.request.url
            if r.request.method=="POST":
                if u==ORIGIN+"/fixture-save":
                    state["data"]=json.loads(r.request.post_data);state["exists"]=True;state["writes"].append("save")
                elif native and u in (ADD_URL,TARGET):
                    from urllib.parse import parse_qs
                    vals=parse_qs(r.request.post_data)
                    state["data"]={**{k:vals["id_"+k][0] for k in ("title","purpose","level","location","period","description")},
                                   "type":vals["type"][0],"time":vals["price-time-input"][0],"amount":vals["price-price-input"][0],
                                   "step":vals["step-title-input"][0],"steptext":vals["step-text-input"][0]}
                    state["exists"]=True;state["writes"].append("save")
                    r.fulfill(status=303,headers={"location":ORIGIN+"/fixture-return"},body="");return
                else:r.abort();return
                r.fulfill(status=200,body="ok");return
            if r.request.method=="DELETE" and u==DELETE_API.format(lessonId="fixtureA"):
                state["exists"]=False;state["writes"].append("delete")
                r.fulfill(status=204,body="");return
            if r.request.method!="GET":r.abort();return
            from app.adapters.browser.prompie_lesson import SERVICE_INTRO
            if u in (LIST_URL,SERVICE_INTRO):
                existing=f'<div id="lessonfixtureA"><h6 class="sub-title">{state["data"]["title"]}</h6><a class="modify-btn" href="{TARGET}">Edit</a></div>' if state["exists"] else ""
                other=f'<div id="lessonfixtureB"><h6 class="sub-title">{state["data"]["title"]}</h6><a class="modify-btn" href="{EDIT.format(lessonId="fixtureB")}">Edit</a></div>' if state["other_exists"] else ""
                body=f'<li data-code="{SERVICE}">Rap</li><div id="serviceLessonDetail">{existing}{other}<a href="{ADD_URL}">Add</a></div>'
                if u==SERVICE_INTRO:body+=f'<script>history.replaceState(null,"","{LIST_URL}")</script>'
            elif u in (ADD_URL,TARGET):body=form(u)
            elif u==ORIGIN+"/fixture-return":body="Saved"
            elif u==PRICE:
                body="""<button class="delete-btn" data-lesson-key="fixtureA" data-lesson-title="TITLE" onclick="if(confirm('[TITLE] 레슨을 삭제 하시겠습니까?'))fetch('/api/partners/profile/me/lesson/fixtureA/',{method:'DELETE'}).then(()=>this.remove())">Delete</button>""".replace("TITLE",state["data"]["title"]) if state["exists"] else "Empty"
                if state["other_exists"]:
                    body+=f'<button class="delete-btn" data-lesson-key="fixtureB" data-lesson-title="{state["data"]["title"]}" onclick="throw Error(\'wrong target\')">Delete</button>'
            else:r.abort();return
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        ctx.route("**/*",handler)
        page=ctx.new_page();page.set_default_timeout(3000)
        settings=SimpleNamespace(navigation_timeout_ms=5000)
        try:
            permit={"url":None,"method":None,"used":False,"status":None}
            def guard(route):
                req=route.request
                if req.method in ("GET","HEAD","OPTIONS"):
                    route.fallback()
                elif not permit["used"] and req.method==permit["method"] and req.url==permit["url"]:
                    permit["used"]=True;route.fallback()
                else:route.abort()
            def response(r):
                if permit["used"] and r.request.method==permit["method"] and r.url==permit["url"]:
                    permit["status"]=r.status
            def enable_guard():
                page.route("**/*",guard)
                page.on("response",response)
            c=command(Purpose.CREATE,DATA)
            if recover:
                from app.adapters.browser import native_recovery as recovery_module,writer as writer_module
                from app.adapters.browser.profile import ReadProfile
                from app.adapters.browser.writer import ReferenceBrowserWriter
                from app.adapters.browser.session import BrowserSettings
                from app.adapters.browser.prompie_lesson import SERVICE_INTRO
                from app.adapters.browser.recovery_session import RecoverySessions
                from app.services.operations.digest import canonical_digest
                from tests.r05.recovery_fixture import FixtureReadFence,admit_fixture_candidate
                from datetime import datetime,UTC
                class Live:
                    def run_authorized_write(self,account,platform,work,fn):return True,fn(page)
                def write_guard(context,*args,**kwargs):context.route('**/*',handler);return handler
                monkeypatch.setattr(writer_module,'install_write_host_guard',write_guard)
                monkeypatch.setattr(recovery_module,'ReadOnlyEffectFence',FixtureReadFence)
                wr=ReferenceBrowserWriter({3:ReadProfile(3,ORIGIN,"/account","#owner","#login")},None,BrowserSettings(navigation_timeout_ms=5000,block_service_workers=True),True,live=Live())
                registry=RecoverySessions(wr.live,lambda:datetime.now(UTC))
                wr.recovery_sessions=registry;wr.recovery_scopes={ORIGIN:(canonical_digest(REF),frozenset({SERVICE_INTRO,LIST_URL,ADD_URL}),"Save","button")}
                result=wr.execute(c,REF)
                assert result.effect is EffectState.NOT_REACHED and result.reason_code=="structure_changed",result
                assert not state["writes"]
                key=admit_fixture_candidate(registry,c)
                r=registry.execute_native(key);assert registry.execute_native(key) is None
                assert state["writes"]==["save"]
                ctx.route("**/*",handler)
                enable_guard()
            else:
                if native:enable_guard()
                r=execute_prompie_page(page,compile_prompie_plan(c,REF,SERVICE),c,REF,settings,permit=permit if native else None)
            assert r.effect is EffectState.CONFIRMED and r.url==TARGET,r
            permit.update(url=None,method=None,used=False,status=None)
            u=command(Purpose.UPDATE,{**DATA,"title":"Edited","time":"90"});r=execute_prompie_page(page,compile_prompie_plan(u,REF,SERVICE),u,REF,settings,permit=permit if native else None)
            assert r.effect is EffectState.CONFIRMED,r
            permit.update(url=None,method=None,used=False,status=None)
            if not native:enable_guard()
            d=command(Purpose.DELETE);r=execute_prompie_page(page,compile_prompie_plan(d,REF,SERVICE),d,REF,settings,permit=permit)
            assert permit=={"url":DELETE_API.format(lessonId="fixtureA"),"method":"DELETE","used":True,"status":204}
            assert r.effect is EffectState.CONFIRMED and not state["exists"] and state["other_exists"],r
            assert state["writes"]==["save","save","delete"]
        finally:ctx.close();browser.close()


@pytest.mark.parametrize("delayed", [False, True])
def test_prompie_owned_list_enumerates_service_codes_without_writes(delayed):
    from app.adapters.browser.prompie_lesson import SERVICE_INTRO, read_prompie_own
    from app.ports.external import ObservationStatus
    with sync_playwright() as pw:
        try: browser = pw.chromium.launch(headless=True)
        except Exception as e: pytest.skip(type(e).__name__)
        ctx = browser.new_context()
        calls = []
        def route(r):
            calls.append(r.request.method)
            if r.request.method != 'GET': r.abort(); return
            code = 'rap' if r.request.url in {SERVICE_INTRO, LIST_URL} else 'other' if r.request.url == LIST.format(service_code='other') else None
            if code is None: r.abort(); return
            body = f'''<ul><li data-code="rap">Rap</li><li data-code="other">Other</li></ul>
                <div id="serviceLessonDetail"><div id="lesson{code}"><h6 class="sub-title">{code}</h6>
                <a class="modify-btn" href="{EDIT.format(lessonId=code)}">Edit</a></div>
                <a href="{ADD.format(service_code=code)}">Add</a></div>'''
            if r.request.url == SERVICE_INTRO:
                if delayed:
                    body = f'<div id="placeholder"></div><script>setTimeout(()=>{{history.replaceState(null,"","{LIST_URL}");document.querySelector("#placeholder").innerHTML={json.dumps(body)};}},300)</script>'
                else:
                    body += f'<script>history.replaceState(null, "", "{LIST_URL}")</script>'
            r.fulfill(status=200, content_type='text/html; charset=utf-8', body=body)
        ctx.route('**/*', route)
        try:
            groups=[]
            status, items = read_prompie_own(ctx.new_page(), REF, service_groups=groups)
            assert status is ObservationStatus.CONFIRMED
            assert [g['code'] for g in groups] == ['rap', 'other']
            assert [g['curriculum_urls'] for g in groups] == [[EDIT.format(lessonId='rap')], [EDIT.format(lessonId='other')]]
            assert [i['url'] for i in items] == [EDIT.format(lessonId='rap'), EDIT.format(lessonId='other')]
            from app.adapters.browser.prompie_lesson import resolve_curriculum_service
            assert resolve_curriculum_service(ctx.new_page(), REF, EDIT.format(lessonId='other')) == 'other'
            assert all(m == 'GET' for m in calls)
        finally: ctx.close(); browser.close()


def test_prompie_detail_waits_for_hydrated_controls_and_reads_without_writes():
    from app.adapters.browser.prompie_lesson import SERVICE_INTRO, read_prompie_form
    from app.ports.external import ObservationStatus

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=True)
        except Exception as exc:
            pytest.skip(type(exc).__name__)
        ctx = browser.new_context()
        methods = []
        listing = f"""<li data-code="rap">Rap</li><div id="serviceLessonDetail">
            <div id="lessonfixtureA"><h6 class="sub-title">Test</h6>
            <a class="modify-btn" href="{TARGET}">Edit</a></div>
            <a href="{ADD_URL}">Add</a></div>"""
        fields = "".join(f'<input id="id_{name}" value="{DATA[name]}">' for name in
                         ("title","purpose","level","location","period"))
        form = fields + """
            <textarea id="id_description">Description</textarea>
            <input id="id_type_0" type="radio" name="type" value="private" checked>
            <div class="price-element"><select class="price-time-input">
            <option value="60">60 min</option></select>
            <input class="price-price-input" value="30,000"></div>
            <div class="step-element"><input class="step-title-input" value="Stage 1">
            <textarea class="step-text-input">Practice</textarea></div>"""

        def route(r):
            methods.append(r.request.method)
            if r.request.method != "GET":
                r.abort()
                return
            if r.request.url == SERVICE_INTRO:
                body = f'<script>history.replaceState(null,"","{LIST_URL}")</script>' + listing
            elif r.request.url == TARGET:
                body = f'<div id="placeholder"></div><script>setTimeout(()=>{{document.querySelector("#placeholder").innerHTML={json.dumps(form)};}},300)</script>'
            else:
                r.abort()
                return
            r.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)

        ctx.route("**/*", route)
        try:
            status, form_values = read_prompie_form(ctx.new_page(), REF, TARGET)
            assert status is ObservationStatus.CONFIRMED
            assert form_values["PROMPIE-P18-F01"] == "Title"
            assert form_values["PROMPIE-P18-F08"] == "30000"
            assert form_values["PROMPIE-P18-F12"] == ["Practice"]
            assert all(method == "GET" for method in methods)
        finally:
            ctx.close()
            browser.close()
