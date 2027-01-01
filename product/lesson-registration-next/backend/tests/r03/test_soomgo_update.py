"""Soomgo update contract: real service API with mock external adapter and native UI fixture."""
import json
from dataclasses import replace
from uuid import UUID

import pytest
from app.adapters.browser.soomgo_services import compile_soomgo_update, execute_soomgo_update, UPDATE_FIELDS
from app.adapters.browser.write_plan import WritePlanRejected
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus, WriteCommand, WriteFailureStage
from app.ports.types import LinkedDetail, Purpose
from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import LocalSoomgoValidationSupport
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import prepare
from tests.test_backend_candidate_conversion import _seed

URL = 'https://soomgo.com/profile/users/123?from=my_info_preview'
SEED = _seed('soomgo')
REF = SEED['reference']
DESC = 'SOOMGO-P06.2-F01'
INTRO = 'SOOMGO-P06.1-F02'
FAQ = 'SOOMGO-QNA-1'
FORM = {'SOOMGO-P06.1-F01':'Teacher', INTRO:'Music lessons', DESC:'This is the original public lesson description for testing.', FAQ:'Original answer', 'SOOMGO-QNA-2':'Untouched answer', 'SOOMGO-OFFERED-SERVICES':['Rap','Recording']}
NEW = 'This is the revised public lesson description for the test.'

@pytest.mark.parametrize('unknown', [False, True, 'baseline_restored', 'baseline_drift'])
def test_soomgo_update_service_retains_other_fields(monkeypatch, unknown):
    monkeypatch.setattr('app.adapters.mock.in_memory._now',lambda:NOW)
    h,client,csrf,account,browser=setup()
    h.db.platforms.seed(SEED['name'],SEED['homepage_url'],REF)
    svc=h.app.state.services
    svc.support_policy=LocalSoomgoValidationSupport(svc.support_policy,REF,allow_write=True)
    monkeypatch.setattr('app.adapters.browser.soomgo_services.SOOMGO_WRITE_ROUTES', {k: None for k in ('intro','description','faq')})
    svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_import_projector(svc); compose_write_projection(svc)
    svc.write_admission=lambda uow,target,purpose:True
    facts=dict(FORM); calls=[]
    profile_reconcile = isinstance(unknown,str)
    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,items=[{'url':URL,'title':'Teacher','observation':{'registration_status':{'state':'present','value':'registered','observed_at':NOW.isoformat()},'exposure_status':{'state':'unsupported'},'review':{'state':'unsupported'},'student_requests':{'state':'unsupported'}}}])
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=[ObservedField('soomgo_form',FieldState.PRESENT,dict(facts),'browser:2:aaaaaaaaaaaaaaaaaaaaaaaa'),ObservedField('registration_status',FieldState.PRESENT,'등록'),ObservedField('exposure_status',FieldState.UNSUPPORTED),ObservedField('review',FieldState.UNSUPPORTED),ObservedField('student_requests',FieldState.UNSUPPORTED)],items=[{'url':URL,'title':'Teacher'}])
    def execute(cmd,ref):
        groups=compile_soomgo_update(cmd,ref)
        calls.append(groups)
        for row in cmd.inputs:
            assert facts[row['field_id']]==row['expected_previous']
            facts[row['field_id']]=row['value']
        if unknown:
            return AttemptEvidence(EffectState.UNKNOWN,cmd.claim_record_id,URL,reason_code='save_unconfirmed' if profile_reconcile else 'response_lost',failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,URL,cmd.expected_effects,tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:profile') for i in cmd.inputs))
    browser.observe=observe; browser.execute=execute
    read=accept(client,csrf,[{'platform_id':2}]); assert read.status_code==202,read.text
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':read.json()['data']['work_id'],'targets':[{'platform_id':2,'url':URL,'lesson_id':None}]})
    assert imp.status_code==202,imp.text
    lid=UUID(client.get(imp.headers['location']).json()['data']['results'][0]['lesson_id'])
    row=h.db.lessons.get(lid,account)
    old=row.applied[0]['content']
    latest={'profile':{**old['profile'],'summary':'Revised intro'},'lesson':{**old['lesson'],'description':NEW,'faq':[{'question':FAQ_QUESTIONS[0],'answer':'Updated answer'}]}}
    if profile_reconcile:
        latest={'profile':{**old['profile'],'summary':'Revised intro'},'lesson':old['lesson']}
    h.db.lessons.update(replace(row,latest=latest,version=row.version+1),row.version)
    detail=accept(client,csrf,[{'platform_id':2,'lesson_id':str(lid)}]); assert detail.status_code==202,detail.text
    resp=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=detail.json()['data']['work_id']); assert resp.status_code==200,resp.text
    pd=resp.json()['data']; t=pd['targets'][0]; assert t['executable'],json.dumps(t,ensure_ascii=True)
    assert {i['field_id'] for i in t['changes']}==({INTRO} if profile_reconcile else {DESC,INTRO,FAQ})
    res=mutate(client,'POST','/executions',csrf,json={'preparation_id':pd['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
    assert res.status_code==202,res.text
    ended=client.get(res.headers['location']).json()['data']['results'][0]
    assert ended['external_effect']==('unknown' if unknown else 'confirmed'),ended
    assert len(calls)==1
    applied=h.db.lessons.get(lid,account).applied[0]['content']
    if unknown:
        assert applied==old
        assert not prepare((client,csrf,account),'UPDATE',(lid,2)).json()['data']['targets'][0]['executable']
        if profile_reconcile:
            facts.clear(); facts.update(FORM)
            if unknown=='baseline_drift':
                facts[FAQ]='Changed independently'
            fresh=accept(client,csrf,[{'platform_id':2,'lesson_id':str(lid)}]); assert fresh.status_code==202
            assert fresh.json()['data']['work_id']
            new=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=fresh.json()['data']['work_id']).json()['data']['targets'][0]
            assert new['executable']==(unknown=='baseline_restored'), new
            assert len(calls)==1
            assert h.db.lessons.get(lid,account).applied[0]['content']==old
            assert client.get(res.headers['location']).json()['data']['results'][0]['external_effect']=='unknown'
    else:
        assert ended['applied_update']=='confirmed',ended
        assert applied['profile']['activity_name']=='Teacher' and applied['profile']['summary']=='Revised intro'
        assert applied['lesson']['description']==NEW and applied['lesson']['keywords']==['Rap','Recording']
        assert {f['question']:f['answer'] for f in applied['lesson']['faq']}=={FAQ_QUESTIONS[0]:'Updated answer',FAQ_QUESTIONS[1]:'Untouched answer'}
    assert not prepare((client,csrf,account),'DELETE',(lid,2)).json()['data']['targets'][0]['executable']


def command(old=FORM[DESC], new=NEW, url=URL):
    _, page, locator, _, _=UPDATE_FIELDS[DESC]
    item={'field_id':DESC,'status':'READY','value_type':'string','value':new,'expected_previous':old,
          'binding':{'page_url':page,'locator':locator,'locator_kind':'fixed'}}
    return WriteCommand(101,100,1,LinkedDetail(2,UUID(int=1),url),Purpose.UPDATE,4,inputs=(item,),expected_effects=('EXTERNAL_UPDATE',))

@pytest.mark.parametrize('case',['success','whitespace','stale','wrong_owner','lost_response','no_route','probe'])
def test_soomgo_native_ui_save_fixture(case):
    from playwright.sync_api import sync_playwright
    import html
    from urllib.parse import urlsplit
    suffix = ' \n' + ' ' * 32 if case=='whitespace' else ''
    state={'description':FORM[DESC]+suffix,'writes':0}
    endpoint='https://soomgo.com/mock-profile/123'
    def public_html():
        return '<div class="profile-info"><h1 class="profile-name">Teacher</h1><p>Music lessons</p></div><div id="about"><div class="profile-service-desc"><span class="description">'+html.escape(state['description'])+'</span></div><div class="profile-service-list"><button>Rap</button></div></div>'
    def edit_html():
        return f'''<a href="{URL}">미리보기</a><button onclick="document.querySelector('section').hidden=false">서비스 상세 설명</button><section hidden><textarea placeholder="최소 30자 이상 입력해 주세요">{html.escape(state['description'])}</textarea><button onclick="fetch('/mock-profile/123',{{method:'PUT',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{description:document.querySelector('textarea').value}})}})">저장하기</button></section>'''
    def fixture(route):
        req=route.request
        if req.method=='GET' and req.url=='https://soomgo.com/profile': route.fulfill(status=200,content_type='text/html; charset=utf-8',body=edit_html());return
        if req.method=='GET' and req.url==URL: route.fulfill(status=200,content_type='text/html; charset=utf-8',body=public_html());return
        if req.method=='PUT' and req.url==endpoint:
            state['writes']+=1;state['description']=req.post_data_json['description']
            if case=='lost_response': route.fulfill(status=503,body='lost');return
            route.fulfill(status=200,content_type='application/json',body='{}');return
        route.abort()
    routes={'description':('PUT','https://soomgo.com/mock-profile/{user_id}',lambda payload,expected,baseline,original:payload=={'description':expected[DESC]})}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context(service_workers='block'); context.route('**/*',fixture)
        try:
            page=context.new_page()
            cmd=command(old='Outdated description' if case=='stale' else FORM[DESC],url=URL.replace('123','124') if case=='wrong_owner' else URL)
            evidence=execute_soomgo_update(page,cmd,REF,routes={} if case=='no_route' else routes,probe=case=='probe')
            if case in ('success','whitespace'):
                assert evidence.effect is EffectState.CONFIRMED,evidence
                assert state['writes']==1 and state['description']==NEW+suffix
            elif case=='lost_response':
                assert evidence.effect is EffectState.UNKNOWN,evidence
                assert state['writes']==1
            else:
                assert evidence.effect is EffectState.NOT_REACHED,evidence
                assert state['writes']==0 and state['description']==FORM[DESC]
        finally:
            context.close();browser.close()


def test_wrong_field_and_category_route_rejected():
    cmd=command(); row=cmd.inputs[0]
    with pytest.raises(WritePlanRejected): compile_soomgo_update(replace(cmd,inputs=({**row,'field_id':'SOOMGO-OFFERED-SERVICES'},)),REF)
    with pytest.raises(WritePlanRejected): compile_soomgo_update(replace(cmd,purpose=Purpose.DELETE),REF)


def test_pinned_real_wire_payloads_preserve_complete_native_group():
    from app.adapters.browser.soomgo_services import SOOMGO_WRITE_ROUTES,PROFILE_PUT_URL
    assert all(route[0]=="PUT" and route[1]==PROFILE_PUT_URL for route in SOOMGO_WRITE_ROUTES.values())
    expected={DESC:NEW,INTRO:"Changed intro","SOOMGO-P06.1-F01":"Teacher",**{f"SOOMGO-QNA-{i}":f"answer{i}" for i in range(1,6)}}
    description=SOOMGO_WRITE_ROUTES["description"][2]
    assert description({"serviceDescription":NEW},expected,None)
    assert not description({"serviceDescription":NEW,"basic":{}},expected,None)
    original={"nickName":"Teacher","intro":"Old","basic":{"distance":10,"callStartTm":10,"callEndTm":20},"additional":{"staffs":1},"links":[],"qna":[{"id":i,"answer":"old","question":f"q{i}"} for i in range(1,6)]}
    intro=SOOMGO_WRITE_ROUTES["intro"][2]; native={k:original[k] for k in ("nickName","intro","basic","additional","links")};native["intro"]=expected[INTRO]; native["basic"]={"callStartTm":10,"callEndTm":20}
    assert intro(native,expected,original)
    assert not intro({**native,"basic":{"distance":20}},expected,original)
    assert not intro(native,expected,None)
    faq=SOOMGO_WRITE_ROUTES["faq"][2]; body={"qna":[{**q,"answer":expected[f"SOOMGO-QNA-{q['id']}"]} for q in original["qna"]]}
    assert faq(body,expected,original)
    assert not faq({"qna":body["qna"][:-1]},expected,original)
    assert not faq({"qna":[{**row,"question":"other"} for row in body["qna"]]},expected,original)
    assert not faq(body,expected,None)
    assert not faq(body,expected,original,{f"SOOMGO-QNA-{i}":"stale" for i in range(1,6)})
    assert not intro(native,expected,original,{"SOOMGO-P06.1-F01":"Teacher","SOOMGO-P06.1-F02":"Stale intro"})



def test_soomgo_native_writer_recovery_of_changed_save_control(monkeypatch):
    import html
    from datetime import datetime, UTC
    from playwright.sync_api import sync_playwright, Error
    from app.adapters.browser import native_recovery as recovery_module, writer as writer_module
    from app.adapters.browser.soomgo_services import PROFILE_PUT_URL,GROUP_OPEN,UPDATE_FIELDS
    from app.adapters.browser.profile import ReadProfile
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.browser.session import BrowserSettings
    from app.adapters.browser.recovery_session import RecoverySessions
    from app.services.operations.digest import canonical_digest
    from tests.r05.recovery_fixture import FixtureReadFence,admit_fixture_candidate
    cmd=command();endpoint=PROFILE_PUT_URL.format(user_id="123")
    state={"description":FORM[DESC],"writes":0}
    label=GROUP_OPEN['description'].split('=',1)[1];placeholder=UPDATE_FIELDS[DESC][2].split('=',1)[1]
    def public():
        return f'<h1 class="profile-name">Teacher</h1><div class="profile-info"><p>Music lessons</p></div><div id="about"><div class="profile-service-desc"><span class="description">{html.escape(state["description"])}</span></div><div class="profile-service-list"><button>Rap</button></div></div>'
    def editor():
        return f'''<a href="{URL}">\ubbf8\ub9ac\ubcf4\uae30</a><button id="open" disabled>{label}</button><section hidden><textarea placeholder="{placeholder}">{html.escape(state["description"])}</textarea><button id="changed-save">Review save</button></section><script>
        fetch('{endpoint}',{{credentials:'include'}}).then(r=>r.json()).then(()=>document.querySelector('#open').disabled=false);
        document.querySelector('#open').onclick=()=>document.querySelector('section').hidden=false;
        document.querySelector('#changed-save').onclick=()=>fetch('{endpoint}',{{method:'PUT',credentials:'include',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{serviceDescription:document.querySelector('textarea').value}})}});
        </script>'''
    cors={'Access-Control-Allow-Origin':'https://soomgo.com','Access-Control-Allow-Credentials':'true','Access-Control-Allow-Methods':'GET,PUT,OPTIONS','Access-Control-Allow-Headers':'Content-Type'}
    def fixture(route):
        req=route.request
        if req.method=='GET' and req.url=='https://soomgo.com/profile':route.fulfill(status=200,content_type='text/html; charset=utf-8',body=editor());return
        if req.method=='GET' and req.url==URL:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=public());return
        if req.url==endpoint and req.method=='GET':route.fulfill(status=200,headers=cors,json={'response':{'serviceDescription':state['description']}});return
        if req.url==endpoint and req.method=='OPTIONS':route.fulfill(status=204,headers=cors);return
        if req.url==endpoint and req.method=='PUT':
            assert req.post_data_json=={'serviceDescription':NEW}
            state['writes']+=1;state['description']=NEW
            route.fulfill(status=200,headers=cors,json={});return
        route.abort()
    def write_guard(context,*args,**kwargs):context.route('**/*',fixture);return fixture
    monkeypatch.setattr(writer_module,'install_write_host_guard',write_guard)
    monkeypatch.setattr(recovery_module,'ReadOnlyEffectFence',FixtureReadFence)
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(headless=True)
        except Error:pytest.skip('test browser unavailable')
        context=browser.new_context(service_workers='block');context.route('**/*',fixture);page=context.new_page()
        try:
            class Live:
                def run_authorized_write(self,account,platform,work,fn):return True,fn(page)
            wr=ReferenceBrowserWriter({cmd.target.platform_id:ReadProfile(cmd.target.platform_id,'https://soomgo.com','/profile','#owner','#login',extra_hosts=('api.soomgo.com',))},None,BrowserSettings(block_service_workers=True),True,live=Live())
            registry=RecoverySessions(wr.live,lambda:datetime.now(UTC));wr.recovery_sessions=registry
            wr.recovery_scopes={'https://soomgo.com':(canonical_digest(REF),frozenset({'https://soomgo.com/profile',URL,endpoint}),"Review save","button")}
            first=wr.execute(cmd,REF)
            assert first.effect is EffectState.NOT_REACHED and first.reason_code=='structure_changed',first
            assert state['writes']==0
            key=admit_fixture_candidate(registry,cmd)
            result=registry.execute_native(key)
            assert result is not None and result.effect is EffectState.CONFIRMED,result
            assert registry.execute_native(key) is None and state=={'description':NEW,'writes':1}
        finally:context.close();browser.close()

def test_v6_native_profile_description_exact_edit_and_restore():
    """The verified profile write scope is one existing profile, never a quote."""
    from pathlib import Path
    import html
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.soomgo_services import PROFILE_PUT_URL, GROUP_OPEN, GROUP_SAVE

    reference = json.loads((Path(__file__).parents[2] /
        "app/adapters/platform_seed/reference_candidates/soomgo-v6.json").read_text(encoding="utf-8"))["reference"]
    original = "  " + FORM[DESC] + "\n "
    updated = NEW
    state = {"description": original, "writes": [], "quote": {"title": "Existing quote", "amount": 250000}}
    endpoint = PROFILE_PUT_URL.format(user_id="123")
    label = GROUP_OPEN["description"].split("=", 1)[1]
    placeholder = UPDATE_FIELDS[DESC][2].split("=", 1)[1]
    save_label = GROUP_SAVE["description"].split('name="', 1)[1].split('"', 1)[0]
    cors = {"Access-Control-Allow-Origin": "https://soomgo.com",
            "Access-Control-Allow-Methods": "GET,PUT,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"}

    def fixture(route):
        req = route.request
        if req.method == "GET" and req.url == "https://soomgo.com/profile":
            body = f"""<a href="{URL}">\ubbf8\ub9ac\ubcf4\uae30</a><button onclick="document.querySelector('section').hidden=false">{label}</button>
            <section hidden><textarea placeholder="{placeholder}">{html.escape(state['description'])}</textarea>
              <button onclick="fetch('{endpoint}',{{method:'PUT',headers:{{'Content-Type':'application/json'}},
                body:JSON.stringify({{serviceDescription:document.querySelector('textarea').value}})}})">{save_label}</button></section>"""
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)
        elif req.method == "GET" and req.url == URL:
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=(
                '<div class="profile-info"><h1 class="profile-name">Teacher</h1><p>Music lessons</p></div>'
                '<div id="about"><div class="profile-service-desc"><span class="description">' +
                html.escape(state["description"]) +
                '</span></div><div class="profile-service-list"><button>Rap</button></div></div>'))
        elif req.url == endpoint and req.method == "OPTIONS":
            route.fulfill(status=204, headers=cors)
        elif req.url == endpoint and req.method == "PUT":
            body = req.post_data_json
            assert set(body) == {"serviceDescription"}
            state["writes"].append(body)
            state["description"] = body["serviceDescription"]
            route.fulfill(status=200, headers=cors, json={})
        else:
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(service_workers="block")
        context.route("**/*", fixture)
        page = context.new_page()
        try:
            change = replace(command(old=original.strip(), new=updated), reference_version=6)
            result = execute_soomgo_update(page, change, reference)
            assert result.effect is EffectState.CONFIRMED, result
            assert state["description"] == "  " + updated + "\n "
            # Restore is separately authorized, with independent current-value
            # precondition and new claim, rather than a replay of the first.
            restore = replace(command(old=updated, new=original.strip()), reference_version=6,
                              claim_record_id=102, work_record_id=103)
            result = execute_soomgo_update(page, restore, reference)
            assert result.effect is EffectState.CONFIRMED, result
            assert state["description"] == original
            assert state["writes"] == [
                {"serviceDescription": "  " + updated + "\n "},
                {"serviceDescription": original},
            ]
            assert state["quote"] == {"title": "Existing quote", "amount": 250000}
        finally:
            context.close()
            browser.close()

@pytest.mark.parametrize("tamper_postread",[None,"private","editor","public",
    "private_exception","editor_exception","public_exception","double_space", "image_metadata", "image_url"])
def test_v6_native_profile_summary_only_preserves_full_group_and_restores(tamper_postread,caplog,monkeypatch):
    """Same intro modal sends all native settings, but only summary may change."""
    import logging
    caplog.set_level(logging.INFO,logger="uvicorn.error")
    from pathlib import Path
    from copy import deepcopy
    import html
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.soomgo_services import PROFILE_PUT_URL, GROUP_OPEN

    reference = json.loads((Path(__file__).parents[2] /
        "app/adapters/platform_seed/reference_candidates/soomgo-v6.json").read_text(encoding="utf-8"))["reference"]
    double_space = tamper_postread == "double_space"
    image_metadata = tamper_postread == "image_metadata"
    if double_space or image_metadata:
        tamper_postread = None
    original_summary = "Music recording,album production and personal lessons"
    if double_space:
        original_summary = original_summary.replace("recording,album", "recording, album")
        modified_summary = original_summary.replace("recording, album", "recording,  album")
    else:
        modified_summary = original_summary.replace("recording,album", "recording, album")
    link_hosts = ("mywebsite.com", "facebook.com", "x.com", "instagram.com", "blog.naver.com", "story.kakao.com")
    links = [{"type": "HOMEPAGE", "url": "https://teacher.example.com"},{"type":"FACEBOOK","url":""}]
    baseline = {"nickName": "Teacher", "intro": original_summary,
                "basic": {"distance": 10, "callStartTm": 10, "callEndTm": 20},
                "additional": {"staffs": 1,"unrelated":True}, "links": links, "serviceDescription":"Unchanged service description", "providerId":456,"role":"provider"}
    if image_metadata or tamper_postread == "image_url":
        baseline["profileImgUrl"]={"id":"old","url":"https://images.example.test/picture.jpg"}
    state = {"profile": deepcopy(baseline), "writes": [], "quote": {"title": "Existing quote", "amount": 250000}}
    endpoint = PROFILE_PUT_URL.format(user_id="123")
    from app.adapters.browser import soomgo_services as adapter
    if tamper_postread in ("private_exception", "editor_exception"):
        real_open=adapter._open_intro_with_snapshot
        class FailingRead:
            def input_value(self):
                raise ValueError("synthetic sensitive editor read error")
        def fail_after_save(*args, **kwargs):
            if state["writes"] and tamper_postread=="private_exception":
                raise ValueError("synthetic sensitive private read error")
            nodes,snapshot=real_open(*args, **kwargs)
            if state["writes"] and tamper_postread=="editor_exception":
                nodes={**nodes, INTRO:FailingRead()}
            return nodes,snapshot
        monkeypatch.setattr(adapter,"_open_intro_with_snapshot",fail_after_save)
    if tamper_postread=="public_exception":
        real_public=adapter.read_own_soomgo_profile_form
        def fail_public_after_save(*args, **kwargs):
            if state["writes"]:
                raise ValueError("synthetic sensitive public read error")
            return real_public(*args, **kwargs)
        monkeypatch.setattr(adapter,"read_own_soomgo_profile_form",fail_public_after_save)
    open_label = GROUP_OPEN["intro"].split("=", 1)[1]
    cors = {"Access-Control-Allow-Origin": "https://soomgo.com",
            "Access-Control-Allow-Methods": "GET,PUT,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"}

    def fixture(route):
        req = route.request
        if req.method == "GET" and req.url == "https://soomgo.com/profile":
            native = state["profile"]
            shown_link = "https://unexpected.example/private-editor" if tamper_postread=="editor" and state["writes"] else links[0]["url"]
            inputs = "".join(f'<input placeholder="{host}" value="{html.escape(shown_link if idx == 0 else "")}">' for idx, host in enumerate(link_hosts))
            body = f"""<a href="{URL}">\ubbf8\ub9ac\ubcf4\uae30</a><button id="open" disabled>{open_label}</button>
            <section role="dialog" hidden><input name="nickName" value="{html.escape(native['nickName'])}">
            <textarea name="introduce">{html.escape(native['intro'])}</textarea>{inputs}
            <input name="startTime" value="{native['basic']['callStartTm']}"><input name="endTime" value="{native['basic']['callEndTm']}">
            <input name="employeeCount" value="{native['additional']['staffs']}">
            <button id="save">\uc800\uc7a5</button></section>
            <script>
            let base; fetch('{endpoint}').then(r=>r.json()).then(x=>{{base=x.response;document.querySelector('#open').disabled=false;}});
            document.querySelector('#open').onclick=()=>document.querySelector('section').hidden=false;
            document.querySelector('#save').onclick=()=>fetch('{endpoint}',{{method:'PUT',headers:{{'Content-Type':'application/json'}},
              body:JSON.stringify({{nickName:document.querySelector('[name=nickName]').value,intro:document.querySelector('[name=introduce]').value,
                basic:{{callStartTm:Number(document.querySelector('[name=startTime]').value),callEndTm:Number(document.querySelector('[name=endTime]').value)}},
                additional:{{staffs:Number(document.querySelector('[name=employeeCount]').value)}},links:base.links.filter(x=>!!x.url)}})}});
            </script>"""
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)
        elif req.method == "GET" and req.url == URL:
            native = state["profile"]
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=(
                '<div class="profile-info"><h1 class="profile-name">' + html.escape(native["nickName"]) +
                '</h1><p>' + html.escape("Unexpected public summary" if tamper_postread=="public" and state["writes"] else native["intro"]) + '</p></div>'
                '<div id="about"><div class="profile-service-desc"><span class="description">Unchanged service description</span></div>'
                '<div class="profile-service-list"><button>Rap</button></div></div>'))
        elif req.url == endpoint and req.method == "OPTIONS":
            route.fulfill(status=204, headers=cors)
        elif req.url == endpoint and req.method == "GET":
            route.fulfill(status=200, headers=cors, json={"response": deepcopy(state["profile"])})
        elif req.url == endpoint and req.method == "PUT":
            body = req.post_data_json
            expected_body = {"nickName":baseline["nickName"],"basic":{"callStartTm":10,"callEndTm":20},
                             "additional":{"staffs":1},"links":[links[0]]}
            assert {k:v for k,v in body.items() if k!="intro"} == expected_body
            state["writes"].append(deepcopy(body))
            state["profile"] = {**state["profile"],"nickName":body["nickName"],"intro":body["intro"],
                                "basic":{**state["profile"]["basic"],**body["basic"]},
                                "additional":{**state["profile"]["additional"],**body["additional"]},"links":state["profile"]["links"]}
            if tamper_postread=="private": state["profile"]["basic"]["distance"]=20
            if image_metadata:
                state["profile"]["profileImgUrl"]={**baseline["profileImgUrl"],"id":f"new-{len(state['writes'])}"}
            if tamper_postread=="image_url":
                state["profile"]["profileImgUrl"]={**baseline["profileImgUrl"],"url":"https://images.example.test/different.jpg"}
            route.fulfill(status=200, headers=cors, json={})
        else:
            route.abort()

    def approved(old, new, claim, work):
        _, page_url, locator, _, _ = UPDATE_FIELDS[INTRO]
        row = {"field_id": INTRO, "status":"READY", "value_type":"string", "value":new, "expected_previous":old,
               "binding":{"page_url":page_url,"locator":locator,"locator_kind":"fixed"}}
        return replace(command(), claim_record_id=claim, work_record_id=work, reference_version=6, inputs=(row,))

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(service_workers="block")
        context.route("**/*", fixture)
        page = context.new_page()
        try:
            result = execute_soomgo_update(page, approved(original_summary, modified_summary, 101, 100), reference)
            if tamper_postread:
                assert result.effect is EffectState.UNKNOWN and result.reason_code=="save_unconfirmed",result
                assert len(state["writes"])==1
                held=[r.message for r in caplog.records if "soomgo_profile_write" in r.message and "result=held" in r.message]
                phase="private" if tamper_postread=="image_url" else tamper_postread.removesuffix("_exception")
                assert len(held)==1 and f"phase=postread_{phase}" in held[0],held
                if tamper_postread.endswith("_exception"):
                    assert "error_type=ValueError" in held[0] and "synthetic sensitive" not in held[0]
                    return
                assert all(secret not in held[0] for secret in (original_summary,modified_summary,"Unexpected public summary",
                                                                "unexpected.example","private-editor","https://teacher.example.com"))
                if tamper_postread=="private":
                    assert "'basic': {'expected': 'object', 'actual': 'object', 'equal': False}" in held[0]
                    assert "'scalar_mismatch': 1" in held[0]
                elif tamper_postread=="image_url":
                    assert "'url_equal': False" in held[0] and "'same_reference': False" in held[0]
                elif tamper_postread=="editor":
                    assert "'unmodified_link_0': {'expected': 'string', 'actual': 'string', 'equal': False}" in held[0]
                else:
                    assert "'SOOMGO-P06.1-F02': {'expected': 'string', 'actual': 'string', 'equal': False}" in held[0]
                return
            assert result.effect is EffectState.CONFIRMED, result
            expected_after={**baseline, "intro":modified_summary}
            if image_metadata:
                expected_after["profileImgUrl"]={**baseline["profileImgUrl"],"id":"new-1"}
            assert state["profile"] == expected_after
            result = execute_soomgo_update(page, approved(modified_summary, original_summary, 102, 103), reference)
            assert result.effect is EffectState.CONFIRMED, result
            expected_restore=deepcopy(baseline)
            if image_metadata:
                expected_restore["profileImgUrl"]["id"]="new-2"
            assert state["profile"] == expected_restore
            wire={"nickName":baseline["nickName"],"basic":{"callStartTm":10,"callEndTm":20}, "additional":{"staffs":1},"links":[links[0]]}
            assert state["writes"] == [{**wire,"intro":modified_summary},{**wire,"intro":original_summary}]
            assert state["quote"] == {"title": "Existing quote", "amount": 250000}
        finally:
            context.close()
            browser.close()

def test_intro_mismatching_native_group_diagnostics_do_not_grant_equivalence():
    from app.adapters.browser.soomgo_services import _intro_group_shape_delta, _intro_payload
    baseline = {
        "nickName": "Teacher", "intro": "Original summary",
        "basic": {"private_dynamic_key": None, "count": 1},
        "additional": {"employees": 2},
        "links": [{"url": "https://example.test/private-a"}, {"url": "https://example.test/private-b"}],
    }
    payload = {
        **baseline, "intro": "Changed summary",
        "basic": {"count": "1", "private_extra": False},
        "additional": {"employees": 3},
        "links": list(reversed(baseline["links"])),
    }
    expected = {"SOOMGO-P06.1-F01": "Teacher", INTRO: "Changed summary"}
    original = {"SOOMGO-P06.1-F01": "Teacher", INTRO: "Original summary"}
    assert not _intro_payload(payload, expected, baseline, original)
    shape = _intro_group_shape_delta(baseline, payload)
    assert shape["basic"] == {"baseline_type":"object","payload_type":"object",
        "object_missing_keys":1,"object_missing_null":1,"object_added_keys":1,"type_mismatch":1}
    assert shape["additional"]["scalar_mismatch"] == 1
    assert shape["links"]["array_reordered"] == 1
    logged = repr(shape)
    for forbidden in ("private_dynamic_key","private_extra","employees","https://","Teacher","Original summary","Changed summary"):
        assert forbidden not in logged
    # Even a shape-only permutation of links is not accepted as equivalent.
    assert not _intro_payload({**baseline,"intro":"Changed summary","links":payload["links"]},
                              expected, baseline, original)
    assert not _intro_payload({**baseline,"intro":"Changed summary"}, expected, baseline, original)

@pytest.mark.parametrize("path,before,after", [
    ("basic", {"open":True}, {"open":1}),
    ("basic", {"open":1}, {"open":True}),
    ("basic", {"limit":1}, {"limit":1.0}),
    ("additional", {"employees":[{"verified":False}]}, {"employees":[{"verified":0}]}),
    ("additional", {"staffs":1}, {"staffs":1.0}),
])
def test_intro_wire_guard_rejects_nested_json_type_drift(path, before, after):
    from app.adapters.browser.soomgo_services import _intro_payload, _intro_group_shape_delta, _intro_readback_preserved, _intro_native_projection

    baseline={"nickName":"Teacher","intro":"Original","basic":{"callStartTm":10,"callEndTm":20},"additional":{"staffs":1},"links":[]}
    if path=="links":
        before=[{**r,"url":"https://example.test"} for r in before]; after=[{**r,"url":"https://example.test"} for r in after]
        baseline[path]=before
    else:
        baseline[path].update(before); after={**baseline[path],**after}
    expected={"SOOMGO-P06.1-F01":"Teacher",INTRO:"Changed"}
    original={"SOOMGO-P06.1-F01":"Teacher",INTRO:"Original"}
    correct={**baseline,"intro":"Changed"}
    changed={**correct,path:after}
    # Python ordinary equality considers these unlike JSON types equal.
    assert changed == correct
    wire={**_intro_native_projection(baseline),"nickName":"Teacher","intro":"Changed"}
    assert _intro_payload(wire, expected, baseline, original)
    assert not _intro_readback_preserved(baseline,changed,expected)
    assert _intro_group_shape_delta(baseline, changed)[path]["type_mismatch"] == 1


def test_faq_wire_guard_rejects_same_value_different_id_type():
    from app.adapters.browser.soomgo_services import _faq_payload
    baseline={"qna":[{"id":i,"answer":"Old","question":f"Question {i}"} for i in range(1,6)]}
    expected={f"SOOMGO-QNA-{i}":f"New {i}" for i in range(1,6)}
    original={f"SOOMGO-QNA-{i}":"Old" for i in range(1,6)}
    correct={"qna":[{**row,"answer":expected[f"SOOMGO-QNA-{row['id']}"]} for row in baseline["qna"]]}
    changed={"qna":[{**row,"id":True if row["id"]==1 else row["id"]} for row in correct["qna"]]}
    assert changed == correct
    assert _faq_payload(correct, expected, baseline, original)
    assert not _faq_payload(changed, expected, baseline, original)

def test_actual_intro_dto_projects_only_source_fields_and_empty_url_filter():
    from app.adapters.browser.soomgo_services import _intro_payload, _intro_readback_preserved
    baseline={"nickName":"Teacher","intro":"Original","basic":{"callStartTm":10,"callEndTm":20,"distance":5},
              "additional":{"staffs":1,"unrelated":False},
              "links":[{"type":"HOME","url":"https://example.test"},{"type":"FB","url":""},{"type":"BLOG","url":"https://example.test/blog"}],
              "providerId":456,"role":"provider","services":[{"name":"Rap"}]}
    expected={"SOOMGO-P06.1-F01":"Teacher",INTRO:"Changed"}
    original={"SOOMGO-P06.1-F01":"Teacher",INTRO:"Original"}
    projected={"nickName":"Teacher","intro":"Changed","basic":{"callStartTm":10,"callEndTm":20},
               "additional":{"staffs":1},"links":[baseline["links"][0],baseline["links"][2]]}
    assert _intro_payload(projected,expected,baseline,original)
    assert not _intro_payload({**projected,"basic":{**projected["basic"],"distance":5}},expected,baseline,original)
    assert not _intro_payload({**projected,"basic":{**projected["basic"],"callStartTm":True}},expected,baseline,original)
    assert not _intro_payload({**projected,"additional":{"staffs":1.0}},expected,baseline,original)
    assert not _intro_payload({**projected,"links":list(reversed(projected["links"]))},expected,baseline,original)
    assert not _intro_payload({**projected,"links":[{**projected["links"][0],"url":"https://other.test"},projected["links"][1]]},expected,baseline,original)
    # Missing/null fields, malformed URLs/record shape cannot be guessed.
    for broken in ({**baseline,"additional":{"staffs":None}},
                   {**baseline,"additional":{}},
                   {**baseline,"basic":{"callStartTm":"10","callEndTm":20}},
                   {**baseline,"links":[{"type":"HOME"}]},
                   {**baseline,"links":[{"type":"HOME","url":" ","extra":1}]}):
        assert not _intro_payload(projected,expected,broken,original)
    current={**baseline,"intro":"Changed","links":projected["links"]}
    assert _intro_readback_preserved(baseline,current,expected)
    for broken in ({**current,"basic":{**current["basic"],"distance":10}},
                   {**current,"additional":{**current["additional"],"unrelated":0}},
                   {**current,"providerId":457},
                   {**current,"services":[]},
                   {**current,"links":list(reversed(current["links"]))}):
        assert not _intro_readback_preserved(baseline,broken,expected)


@pytest.mark.parametrize("after,accepted",[
    ({"id":"new","url":"https://images.example.test/picture.jpg"},True),
    ({"id":"old","url":"https://images.example.test/different.jpg"},False),
    ({"id":"new","url":"https://images.example.test/picture.jpg?version=2"},False),
    ({"id":"new","url":"https://images.example.test/picture.jpg","extra":True},False),
    ({"id":None,"url":"https://images.example.test/picture.jpg"},False),
])
def test_intro_confirmation_preserves_exact_profile_image_url(after,accepted):
    from app.adapters.browser.soomgo_services import _intro_readback_preserved
    before={"nickName":"Teacher","intro":"Original","basic":{"callStartTm":10,"callEndTm":20},"additional":{"staffs":1},"links":[],"profileImgUrl":{"id":"old","url":"https://images.example.test/picture.jpg"}}
    expected={"SOOMGO-P06.1-F01":"Teacher",INTRO:"Changed"}
    current={**before,"intro":"Changed","profileImgUrl":after}
    assert _intro_readback_preserved(before,current,expected) is accepted
    assert not _intro_readback_preserved(before,{**current,"intro":"Wrong"},expected)
