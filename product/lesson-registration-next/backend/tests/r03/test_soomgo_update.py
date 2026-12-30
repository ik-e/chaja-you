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

@pytest.mark.parametrize('unknown', [False, True])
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
            return AttemptEvidence(EffectState.UNKNOWN,cmd.claim_record_id,URL,reason_code='response_lost',failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,URL,cmd.expected_effects,tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:profile') for i in cmd.inputs))
    browser.observe=observe; browser.execute=execute
    read=accept(client,csrf,[{'platform_id':2}]); assert read.status_code==202,read.text
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':read.json()['data']['work_id'],'targets':[{'platform_id':2,'url':URL,'lesson_id':None}]})
    assert imp.status_code==202,imp.text
    lid=UUID(client.get(imp.headers['location']).json()['data']['results'][0]['lesson_id'])
    row=h.db.lessons.get(lid,account)
    old=row.applied[0]['content']
    latest={'profile':{**old['profile'],'summary':'Revised intro'},'lesson':{**old['lesson'],'description':NEW,'faq':[{'question':FAQ_QUESTIONS[0],'answer':'Updated answer'}]}}
    h.db.lessons.update(replace(row,latest=latest,version=row.version+1),row.version)
    detail=accept(client,csrf,[{'platform_id':2,'lesson_id':str(lid)}]); assert detail.status_code==202,detail.text
    resp=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=detail.json()['data']['work_id']); assert resp.status_code==200,resp.text
    pd=resp.json()['data']; t=pd['targets'][0]; assert t['executable'],json.dumps(t,ensure_ascii=True)
    assert {i['field_id'] for i in t['changes']}=={DESC,INTRO,FAQ}
    res=mutate(client,'POST','/executions',csrf,json={'preparation_id':pd['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
    assert res.status_code==202,res.text
    ended=client.get(res.headers['location']).json()['data']['results'][0]
    assert ended['external_effect']==('unknown' if unknown else 'confirmed'),ended
    assert len(calls)==1
    applied=h.db.lessons.get(lid,account).applied[0]['content']
    if unknown:
        assert applied==old
        assert not prepare((client,csrf,account),'UPDATE',(lid,2)).json()['data']['targets'][0]['executable']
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
    original={"nickName":"Teacher","intro":"Old","basic":{"distance":10},"additional":{},"links":[],"qna":[{"id":i,"answer":"old","question":f"q{i}"} for i in range(1,6)]}
    intro=SOOMGO_WRITE_ROUTES["intro"][2]; native={k:original[k] for k in ("nickName","intro","basic","additional","links")};native["intro"]=expected[INTRO]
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
