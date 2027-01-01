"""Public service entry point for pinned Soomgo quote V5; fake external command only."""
import json
from pathlib import Path
from dataclasses import replace
from uuid import UUID

from app.adapters.browser.soomgo_quote import QUOTE_FIELDS, QUOTE_ATTACH_COUNT, QUOTE_NATIVE_UNIT, quote_bookmark_id
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationStatus, ObservationScope
from app.ports.types import Purpose, LinkedDetail
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import LocalSoomgoQuoteValidationSupport,NoEvidenceSupport
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import prepare, seed_lesson

ROOT=Path(__file__).parents[2]
REF=json.loads((ROOT/'app/adapters/platform_seed/reference_candidates/soomgo-v5.json').read_text(encoding='utf8'))['reference']
PROFILE='https://soomgo.com/profile/users/1?from=my_info_preview'
QUOTE='https://api.soomgo.com/v2/quote/bookmarks/2'
NEW='https://api.soomgo.com/v2/quote/bookmarks/3'


def facts(title='Original quote',description='Original description',amount=65000,unit='TOTAL',attachments=0):
    return dict(zip(QUOTE_FIELDS,(title,description,amount,unit)))|{QUOTE_ATTACH_COUNT:attachments,QUOTE_NATIVE_UNIT:{'TOTAL':'F','PER_HOUR':'H'}[unit]}


def latest(title,description,amount,unit='TOTAL'):
    return {'lesson':{'title':title,'description':description,'packages':[{'pricing':{'amount':amount,'price_time_unit':unit}}]}}


def service(monkeypatch, *, allow_write=True, profile_effect=EffectState.CONFIRMED):
    monkeypatch.setattr('app.adapters.mock.in_memory._now',lambda:NOW)
    h,client,csrf,account,browser=setup()
    h.db.platforms.seed('숨고','https://soomgo.com',REF)
    svc=h.app.state.services
    svc.support_policy=LocalSoomgoQuoteValidationSupport(NoEvidenceSupport(),REF,allow_quote_write=allow_write,allow_profile_write=True)
    svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    svc.write_admission=lambda uow,target,purpose:True
    compose_import_projector(svc);compose_write_projection(svc)
    state={QUOTE:facts()}; calls=[]
    profile_form={'SOOMGO-P06.1-F01':'Teacher','SOOMGO-P06.1-F02':'Intro','SOOMGO-P06.2-F01':'Original profile service description, unchanged by quote-only approval.'}
    def body(status):return {'registration_status':{'state':'present','value':status,'observed_at':NOW.isoformat()},**{k:{'state':'not_applicable'} for k in ('exposure_status','review','student_requests')}}
    def observe(owner,target,scope,reference,work):
        assert owner==account and reference==REF
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,items=[{'url':PROFILE,'title':'Teacher','observation':body('registered')},*({'url':url,'title':f['SOOMGO-QUOTE-TITLE'],'observation':body('quote_template_exists')} for url,f in state.items())])
        if target.url==PROFILE:
            form=profile_form
            field='soomgo_form'; title='Teacher';status='profile_exists'
        elif target.url not in state:return ObservationEvidence(target,scope,ObservationStatus.NOT_FOUND,observed_at=NOW)
        else:form=state[target.url];field='soomgo_quote_form';title=form['SOOMGO-QUOTE-TITLE'];status='quote_template_exists'
        fields=(ObservedField(field,FieldState.PRESENT,dict(form),'browser:2:'+'a'*24),ObservedField('registration_status',FieldState.PRESENT,status),*(ObservedField(k,FieldState.NOT_APPLICABLE) for k in ('exposure_status','review','student_requests')))
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=fields,items=({'url':target.url,'title':title},))
    def execute(cmd,reference):
        assert reference==REF
        if getattr(cmd.target,'url',None)==PROFILE:
            from app.adapters.browser.soomgo_services import compile_soomgo_update
            compile_soomgo_update(cmd,reference)
            calls.append(cmd)
            if profile_effect is not EffectState.CONFIRMED:
                return AttemptEvidence(profile_effect,cmd.claim_record_id,PROFILE,())
            profile_form.update({i['field_id']:i['value'] for i in cmd.inputs})
            return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,PROFILE,cmd.expected_effects,
                tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:readback') for i in cmd.inputs))
        from app.adapters.browser.soomgo_quote import compile_quote_plan
        compile_quote_plan(cmd,reference)
        calls.append(cmd)
        if cmd.purpose is Purpose.DELETE:
            assert quote_bookmark_id(cmd.target.url) and cmd.target.url in state
            del state[cmd.target.url]
            return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,cmd.target.url,cmd.expected_effects)
        guard=cmd.inputs[0]['soomgo_quote_guard']
        assert all(i['soomgo_quote_guard']==guard for i in cmd.inputs)
        url=NEW if cmd.purpose is Purpose.CREATE else cmd.target.url
        if cmd.purpose is Purpose.CREATE:assert guard['before'] is None and url not in state
        else:assert guard['before']=={k:state[url][k] for k in QUOTE_FIELDS}
        state[url]={**guard['after'],QUOTE_ATTACH_COUNT:0,QUOTE_NATIVE_UNIT:{'TOTAL':'F','PER_HOUR':'H'}[guard['after']['SOOMGO-QUOTE-UNIT']]}
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,url,cmd.expected_effects,
            tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:readback') for i in cmd.inputs))
    browser.observe=observe;browser.execute=execute
    return h,client,csrf,account,state,calls


def read(client,csrf,lid=None):
    res=accept(client,csrf,[{'platform_id':2,**({'lesson_id':str(lid)} if lid else {})}]);assert res.status_code==202,res.text
    return res.json()['data']['work_id'],client.get(res.headers['location']).json()['data']['results'][0]


def test_quote_list_import_create_update_delete_and_profile_scope(monkeypatch):
    h,client,csrf,account,state,calls=service(monkeypatch)
    source,data=read(client,csrf)
    types={i['url']:i['target_kind'] for i in data['items']}
    assert types=={PROFILE:'soomgo_public_profile',QUOTE:'soomgo_quote'}
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':source,'targets':[{'platform_id':2,'url':QUOTE,'lesson_id':None}]})
    assert imp.status_code==202,imp.text
    imported=client.get(imp.headers['location']).json()['data']['results'][0]
    assert imported['result']=='confirmed',imported
    row=h.db.lessons.get(UUID(imported['lesson_id']),account)
    assert row.draft==latest('Original quote','Original description',65000) and row.applied[0]['url']==QUOTE
    lid=seed_lesson(h,account,latest=latest('New quote','New description',65000))
    def run(op,observation=None):
        result=prepare((client,csrf,account),op,(lid,2),observation_work_id=observation)
        assert result.status_code==200,result.text
        data=result.json()['data'];assert data['targets'][0]['executable'],data
        res=mutate(client,'POST','/executions',csrf,json={'preparation_id':data['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
        assert res.status_code==202,res.text
        ended=client.get(res.headers['location']).json()['data']['results'][0]
        assert ended['external_effect']=='confirmed' and ended['applied_update']=='confirmed',ended
        return ended
    run('CREATE'); assert NEW in state and calls[-1].purpose is Purpose.CREATE
    draft=h.db.lessons.get(lid,account);assert draft.applied[0]['url']==NEW and draft.applied[0]['content']==latest('New quote','New description',65000)
    updated=latest('Updated quote','Changed description',70000,'PER_HOUR')
    h.db.lessons.update(replace(draft,latest=updated,version=draft.version+1),draft.version)
    observation,data=read(client,csrf,lid)
    assert data['items'][0]['target_kind']=='soomgo_quote'
    assert {f['field_id']:f['value'] for f in data['items'][0]['platform_fields']}==state[NEW]
    run('UPDATE',observation)
    assert h.db.lessons.get(lid,account).applied[0]['content']==updated
    assert state[NEW]['SOOMGO-QUOTE-UNIT']=='PER_HOUR'
    current_work,_=read(client,csrf,lid)
    unchanged=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=current_work).json()['data']['targets'][0]
    assert not unchanged['executable'] and unchanged['update_status']=='no_change',unchanged
    assert not unchanged['errors'] and not unchanged['changes'] and not unchanged['effects'],unchanged
    assert len(calls)==2
    run('DELETE'); assert NEW not in state and state[QUOTE]==facts()
    assert [cmd.purpose for cmd in calls]==[Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE]
    assert h.db.lessons.get(lid,account).applied is None
    source,data=read(client,csrf); assert {i['url'] for i in data['items']}=={PROFILE,QUOTE}
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':source,'targets':[{'platform_id':2,'url':PROFILE,'lesson_id':None}]});assert imp.status_code==202
    profile=client.get(imp.headers['location']).json()['data']['results'][0];assert profile['result']=='confirmed'
    blocked=prepare((client,csrf,account),'DELETE',(UUID(profile['lesson_id']),2));assert not blocked.json()['data']['targets'][0]['executable']


def test_quote_write_default_off_and_attachments_held(monkeypatch):
    h,client,csrf,account,state,calls=service(monkeypatch,allow_write=False)
    lid=seed_lesson(h,account,latest=latest('T','D',1))
    result=prepare((client,csrf,account),'CREATE',(lid,2))
    assert not result.json()['data']['targets'][0]['executable'] and calls==[]


def test_native_quote_read_adapter_uses_ui_and_typed_own_detail_only():
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.adapters.browser.profile import ReadProfile
    from app.adapters.browser.soomgo_quote import LIST_PAGE, OBSERVED_LIST
    from app.ports.types import PlatformList,ExternalDetail
    from app.services.external import verify_read
    from app.services.import_projection import VerifiedDetailImportProjector
    from app.services.reference.service import ReferenceSnapshot
    from app.services.operations.digest import canonical_digest
    rows=[{'providerId':1,'quoteBookmarkId':2,'title':'Unique quote','description':'Stored description','cost':70000,'unit':'H','files':[]}]
    api_requests=[]
    profile=ReadProfile(2,'https://soomgo.com','/profile',None,'input[type=email]',extra_hosts=('api.soomgo.com',))
    adapter=PlaywrightReadAdapter({2:profile},None)
    native_html='''<meta charset=utf-8><button type=button>견적 추가</button><main></main><aside hidden><button type=button>견적 수정</button><button type=button>견적 삭제</button></aside>
      <script>const base='https://api.soomgo.com/v2/quote/bookmarks'; fetch(base).then(r=>r.json()).then(x=>{for(const row of x.response){const h=document.createElement('h3');h.textContent=row.title;h.onclick=()=>fetch(base+'/'+row.quoteBookmarkId).then(r=>r.json()).then(()=>document.querySelector('aside').hidden=false);document.querySelector('main').append(h);}})</script>'''
    def route(r):
        req=r.request
        if req.url==LIST_PAGE and req.method=='GET':return r.fulfill(content_type='text/html; charset=utf-8',body=native_html)
        if req.url=='https://soomgo.com/profile' and req.method=='GET':return r.fulfill(content_type='text/html; charset=utf-8',body=f'<a href="{PROFILE}">미리보기</a>')
        if req.url==PROFILE and req.method=='GET':return r.fulfill(content_type='text/html; charset=utf-8',body='<div class="profile-info"><h1 class="profile-name">Teacher</h1><p>Intro</p></div>')
        if req.url in (OBSERVED_LIST,QUOTE) and req.method=='GET':
            api_requests.append((req.url,req.is_navigation_request()))
            summaries=[{k:r[k] for k in ('providerId','quoteBookmarkId','title','cost','unit')} for r in rows]
            return r.fulfill(content_type='application/json',headers={'Access-Control-Allow-Origin':'https://soomgo.com'},body=json.dumps({'code':0,'response':summaries if req.url==OBSERVED_LIST else rows[0]}))
        r.abort()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);ctx=browser.new_context(service_workers='block');ctx.route('**/*',route);page=ctx.new_page()
        try:
            target=PlatformList(2);evidence=adapter._observe_page(page,1,target,ObservationScope.LIST,profile,REF)
            result=verify_read(target,ObservationScope.LIST,evidence,{})
            assert result.status is ObservationStatus.CONFIRMED and {i['target_kind'] for i in result.items}=={'soomgo_quote','soomgo_public_profile'}
            target=ExternalDetail(2,QUOTE);evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,profile,REF)
            result=verify_read(target,ObservationScope.DETAIL,evidence,{})
            assert result.status is ObservationStatus.CONFIRMED
            snapshot=ReferenceSnapshot(2,2,5,canonical_digest(REF),REF,'https://soomgo.com')
            p=VerifiedDetailImportProjector()(target,evidence.fields,snapshot)
            assert p.content==latest('Unique quote','Stored description',70000,'PER_HOUR')
            assert api_requests==[(OBSERVED_LIST,False),(OBSERVED_LIST,False),(QUOTE,False)]
            rows.append({**rows[0],'quoteBookmarkId':8})
            evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,profile,REF)
            assert evidence.status is ObservationStatus.UNKNOWN and api_requests[-1]==(OBSERVED_LIST,False)
            rows.clear();evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,profile,REF)
            assert evidence.status is ObservationStatus.NOT_FOUND
            assert not any(nav for _,nav in api_requests)
        finally:ctx.close();browser.close()


def test_v5_public_profile_update_stays_separate_from_quote_fields(monkeypatch):
    h,client,csrf,account,state,calls=service(monkeypatch)
    source,data=read(client,csrf)
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':source,'targets':[{'platform_id':2,'url':PROFILE,'lesson_id':None}]})
    assert imp.status_code==202
    profile=client.get(imp.headers['location']).json()['data']['results'][0];assert profile['result']=='confirmed'
    lid=UUID(profile['lesson_id']);row=h.db.lessons.get(lid,account)
    h.db.lessons.update(replace(row,latest={'profile':{'activity_name':'Teacher','summary':'Updated Intro'}},version=row.version+1),row.version)
    observation,_=read(client,csrf,lid)
    result=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=observation)
    assert result.status_code==200,result.text
    target=result.json()['data']['targets'][0]
    assert target['executable'],target
    assert {c['field_id'] for c in target['changes']}=={'SOOMGO-P06.1-F02'}
    assert not calls and state=={QUOTE:facts()}

def _combined_setup(monkeypatch, *, effect=EffectState.CONFIRMED):
    h,client,csrf,account,state,calls=service(monkeypatch,profile_effect=effect)
    read_id,_=read(client,csrf)
    imp=mutate(client,'POST','/imports',csrf,json={'work_id':read_id,'targets':[{'platform_id':2,'url':PROFILE,'lesson_id':None}]})
    assert imp.status_code==202,imp.text
    profile_id=UUID(client.get(imp.headers['location']).json()['data']['results'][0]['lesson_id'])
    content=latest('New quote','New common description which is long enough for profile mapping.',65000)
    content['profile']={'activity_name':'Teacher','summary':'Intro '}
    content['lesson']['faq']=[{'question':'Quote-only question','answer':'Quote-only answer'}]
    source_id=seed_lesson(h,account,latest=content)
    obs,_=read(client,csrf,profile_id)
    return h,client,csrf,account,state,calls,profile_id,source_id,obs


def _profile_prepare(client,csrf,profile_id,source_id,obs):
    return mutate(client,'POST','/preparations',csrf,json={'operation':'UPDATE','targets':[{'lesson_id':str(profile_id),'platform_id':2,'observation_work_id':obs,'soomgo_profile_source_lesson_id':str(source_id)}]})


def _approve(client,csrf,lid,prep):
    result=mutate(client,'POST','/executions',csrf,json={'preparation_id':prep,'targets':[{'lesson_id':str(lid),'platform_id':2}]})
    assert result.status_code==202,result.text
    return client.get(result.headers['location']).json()['data']['results'][0]


def test_common_source_profile_and_quote_independent_approvals(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch)
    before=h.db.lessons.get(p,a)
    source_before=h.db.lessons.get(s,a)
    r=_profile_prepare(c,csrf,p,s,obs); assert r.status_code==200,r.text
    d=r.json()['data'];assert d['targets'][0]['executable'],d
    assert {change['field_id']:change['after'] for change in d['targets'][0]['changes']}=={'SOOMGO-P06.1-F02':'Intro '}
    quote=prepare((c,csrf,a),'CREATE',(s,2)).json()['data']
    assert quote['targets'][0]['executable'] and not calls
    res=_approve(c,csrf,p,d['preparation_id']); assert res['external_effect']=='confirmed' and res['applied_update']=='confirmed',res
    after=h.db.lessons.get(p,a)
    assert after.latest==before.latest and after.draft==before.draft and after.applied[0]['url']==PROFILE
    assert after.applied[0]['content']['profile']['activity_name']=='Teacher'
    assert after.applied[0]['content']['profile']['summary']=='Intro '
    assert after.applied[0]['content']['lesson']['description']==before.applied[0]['content']['lesson']['description']
    assert {i['field_id']:i['value'] for i in calls[0].inputs}=={'SOOMGO-P06.1-F02':'Intro '}
    _,fresh=read(c,csrf,p)
    fields={f['field_id']:f['value'] for f in fresh['items'][0]['platform_fields'] if f['state']=='present'}
    assert fields['SOOMGO-P06.1-F02']=='Intro ' and fields['SOOMGO-P06.2-F01']==before.applied[0]['content']['lesson']['description']
    assert h.db.lessons.get(s,a)==source_before
    res=_approve(c,csrf,s,quote['preparation_id']); assert res['external_effect']=='confirmed',res
    assert [x.purpose for x in calls]==[Purpose.UPDATE,Purpose.CREATE]
    assert h.db.lessons.get(s,a).applied[0]['url']==NEW and h.db.lessons.get(p,a).applied[0]['url']==PROFILE


def test_profile_deselected_and_stale_source_blocked(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch)
    r=_profile_prepare(c,csrf,p,s,obs);d=r.json()['data'];assert d['targets'][0]['executable'],r.text
    row=h.db.lessons.get(s,a);h.db.lessons.update(replace(row,version=row.version+1),row.version)
    denied=mutate(c,'POST','/executions',csrf,json={'preparation_id':d['preparation_id'],'targets':[{'lesson_id':str(p),'platform_id':2}]})
    assert denied.status_code==409,denied.text
    wrong=_profile_prepare(c,csrf,s,p,obs)
    assert wrong.status_code==200 and not wrong.json()['data']['targets'][0]['executable']
    quote=prepare((c,csrf,a),'CREATE',(s,2)).json()['data']
    assert _approve(c,csrf,s,quote['preparation_id'])['external_effect']=='confirmed'
    assert [x.purpose for x in calls]==[Purpose.CREATE]


def test_profile_unknown_does_not_retry_or_erase_quote(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch,effect=EffectState.UNKNOWN)
    r=_profile_prepare(c,csrf,p,s,obs);d=r.json()['data'];assert d['targets'][0]['executable'],r.text
    quote=prepare((c,csrf,a),'CREATE',(s,2)).json()['data']
    before=h.db.lessons.get(p,a)
    profile_res=_approve(c,csrf,p,d['preparation_id']);assert profile_res['external_effect']=='unknown',profile_res
    assert h.db.lessons.get(p,a)==before
    assert _approve(c,csrf,s,quote['preparation_id'])['external_effect']=='confirmed'
    assert [x.purpose for x in calls]==[Purpose.UPDATE,Purpose.CREATE]
    assert NEW in state and QUOTE in state

def test_profile_target_version_and_wrong_observation_rejected(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch)
    wrong_obs,_=read(c,csrf)
    wrong=_profile_prepare(c,csrf,p,s,wrong_obs)
    assert wrong.status_code==200 and not wrong.json()['data']['targets'][0]['executable']
    r=_profile_prepare(c,csrf,p,s,obs);d=r.json()['data'];assert d['targets'][0]['executable'],r.text
    row=h.db.lessons.get(p,a);h.db.lessons.update(replace(row,version=row.version+1),row.version)
    denied=mutate(c,'POST','/executions',csrf,json={'preparation_id':d['preparation_id'],'targets':[{'lesson_id':str(p),'platform_id':2}]})
    assert denied.status_code==409 and not calls,denied.text


def test_profile_no_mapped_diff_has_no_approval(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch)
    source=h.db.lessons.get(s,a)
    same=latest('Brand new quote','Entirely different quote-only description.',65000)
    same['profile']={'activity_name':'Teacher','summary':'Intro'}
    same['lesson']['faq']=[{'question':'Quote FAQ','answer':'Quote answer'}]
    h.db.lessons.update(replace(source,latest=same,version=source.version+1),source.version)
    r=_profile_prepare(c,csrf,p,s,obs);d=r.json()['data']
    assert r.status_code==200 and not d['targets'][0]['executable'] and not d['targets'][0]['changes'] and 'preparation_id' not in d and not calls,r.text

def test_companion_only_explicit_profile_description_can_change_profile_description(monkeypatch):
    h,c,csrf,a,state,calls,p,s,obs=_combined_setup(monkeypatch)
    source=h.db.lessons.get(s,a)
    content=latest('A different quote','Quote description must never become profile description.',65000)
    desired='An explicitly edited instructor description for the public profile.'
    content['profile']={'activity_name':'Teacher','summary':'Intro','description':desired}
    content['lesson']['faq']=[{'question':'Quote FAQ','answer':'Quote answer'}]
    h.db.lessons.update(replace(source,latest=content,version=source.version+1),source.version)
    r=_profile_prepare(c,csrf,p,s,obs); d=r.json()['data']; t=d['targets'][0]
    assert r.status_code==200 and t['executable'],r.text
    assert {change['field_id']:change['after'] for change in t['changes']}=={'SOOMGO-P06.2-F01':desired}
    assert not calls
    result=_approve(c,csrf,p,d['preparation_id']); assert result['external_effect']=='confirmed',result
    assert {row['field_id']:row['value'] for row in calls[-1].inputs}=={'SOOMGO-P06.2-F01':desired}
    assert h.db.lessons.get(p,a).applied[0]['content']['lesson']['description']==desired
    assert h.db.lessons.get(s,a).latest==content and state=={QUOTE:facts()}


def test_v6_common_api_quote_crud_and_profile_companion(monkeypatch):
    import sys
    candidate=json.loads((ROOT/'app/adapters/platform_seed/reference_candidates/soomgo-v6.json').read_text(encoding='utf8'))['reference']
    monkeypatch.setattr(sys.modules[__name__],'REF',candidate)
    test_quote_list_import_create_update_delete_and_profile_scope(monkeypatch)
    test_common_source_profile_and_quote_independent_approvals(monkeypatch)


def test_first_profile_link_rejects_second_stale_discovery_and_keeps_source_preparations_separate(monkeypatch):
    h,c,csrf,a,state,calls=service(monkeypatch)
    first,first_data=read(c,csrf)
    second,second_data=read(c,csrf)
    assert first!=second
    assert all(next(i for i in data['items'] if i['url']==PROFILE)['lesson_id'] is None
               for data in (first_data,second_data))
    def link(work):
        return mutate(c,'POST','/imports',csrf,json={'work_id':work,'targets':[{'platform_id':2,'url':PROFILE,'lesson_id':None}]})
    imported=link(first);assert imported.status_code==202,imported.text
    result=c.get(imported.headers['location']).json()['data']['results'][0]
    assert result['result']=='confirmed',result
    p=UUID(result['lesson_id'])
    baseline=h.db.lessons.get(p,a)
    stale=link(second);assert stale.status_code==409,stale.text
    assert [row.id for row in h.db.lessons.list_active(a) if any(v['url']==PROFILE for v in row.applied or [])]==[p]
    _,fresh=read(c,csrf)
    assert next(i for i in fresh['items'] if i['url']==PROFILE)['lesson_id']==str(p)
    def source(summary):
        content=latest('Quote','Original profile service description, unchanged by quote-only approval.',65000)
        content['profile']={'activity_name':'Teacher','summary':summary}
        return seed_lesson(h,a,latest=content)
    s1,s2=source('First source intro'),source('Second source intro')
    obs,_=read(c,csrf,p)
    d1=_profile_prepare(c,csrf,p,s1,obs).json()['data']
    d2=_profile_prepare(c,csrf,p,s2,obs).json()['data']
    assert d1['targets'][0]['executable'] and d2['targets'][0]['executable']
    assert d1['preparation_id']!=d2['preparation_id']
    assert [d['targets'][0]['changes'][0]['after'] for d in (d1,d2)]==['First source intro','Second source intro']
    assert not calls and h.db.lessons.get(p,a)==baseline
