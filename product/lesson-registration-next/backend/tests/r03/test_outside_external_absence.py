"""Explicit W02 external disappearance QA via the real API and in-memory adapter."""
from dataclasses import replace

import pytest

from app.ports.external import ObservationEvidence, ObservationScope, ObservationStatus
from app.ports.types import OperationType
from tests.r03.support import NOW, mutate, conforms
from tests.r03.test_external_read import URL,accept,setup,database_clock
from tests.r03.test_preparation import seed_lesson,linked,prepare,LATEST
from app.services.lesson.reconciliation import ACTION


OTHER='https://platform.invalid/lessons/2'


def item(url):
    return {'url':url,'title':'Other listing','observation':{
        'registration_status':{'state':'present','value':'등록됨','observed_at':NOW.isoformat()},
        **{state:{'state':'unsupported'} for state in ('exposure_status','review','student_requests')}}}


@pytest.mark.parametrize('mode',['exact_absent','native_inventory_absent','owner_list_only','partial_list','list_auth','403','429','owner_mismatch','redirect','untrusted_absence','contradiction','same_url_alias','applied_only','link_changed','other_owner','newer_reference'])
def test_outside_absence_requires_independent_complete_read_and_preserves_source(mode):
    h,client,csrf,account,browser=setup()
    latest=None if mode=='applied_only' else LATEST
    draft=None if mode=='applied_only' else {'lesson':{'title':'Pending draft'}}
    lid=seed_lesson(h,account,latest=latest,draft=draft,applied=[linked(URL,content={'lesson':{'title':'Previous native value'}})])
    original=h.db.lessons.get(lid,account)
    if mode=='other_owner':
        _,_,other=h.sign_in(h.new_client(),'other-owner')
        lid_other=seed_lesson(h,other,latest=LATEST,applied=[linked(URL)])
        old_other=h.db.lessons.get(lid_other,other)
    calls=[]
    def observe(owner,target,scope,reference,work):
        assert owner==account
        calls.append(scope)
        if scope is ObservationScope.LIST:
            status={'partial_list':ObservationStatus.PARTIAL,'list_auth':ObservationStatus.AUTH_REQUIRED}.get(mode,ObservationStatus.CONFIRMED)
            urls=[URL] if mode=='contradiction' else [URL+'?view=1'] if mode=='same_url_alias' else [OTHER]
            if mode=='link_changed':
                r=h.db.lessons.get(lid,account);h.db.lessons.update(replace(r,applied=[linked(URL,content={'lesson':{'title':'Updated link snapshot'}})]),r.version)
            if mode=='newer_reference':h.db.platforms.seed('Test','https://platform.invalid',{'version':2})
            return ObservationEvidence(target,scope,status,items=[item(u) for u in urls] if status is not ObservationStatus.AUTH_REQUIRED else [],observed_at=NOW,reason_code='owner_list_complete' if status is ObservationStatus.CONFIRMED else None)
        reason={'403':'http_403','429':'http_429','owner_mismatch':'ownership_unconfirmed','redirect':'detail_redirect_unconfirmed'}.get(mode)
        if reason:return ObservationEvidence(target,scope,ObservationStatus.UNKNOWN,observed_at=NOW,reason_code=reason)
        return ObservationEvidence(target,scope,ObservationStatus.NOT_FOUND,observed_at=NOW,
                reason_code=None if mode=='untrusted_absence' else 'owner_inventory_exact_absence' if mode=='native_inventory_absent' else 'exact_http_not_found')
    browser.observe=observe
    targets=[{'platform_id':1}] if mode=='owner_list_only' else [{'platform_id':1,'lesson_id':str(lid)}]
    read=accept(client,csrf,targets);assert read.status_code==202,read.text
    work_id=read.json()['data']['work_id'];res=client.get(read.headers['location']);conforms('W04',res)
    status=res.json()['data']['results'][0]['read_status']
    old=h.db.lessons.get(lid,account)
    assert old.latest==latest and old.draft==draft and old.retired_at is None
    success=mode in ('exact_absent','native_inventory_absent','other_owner')
    assert (old.applied is None) is success,mode
    if success:
        assert status=='not_found' and calls==[ObservationScope.DETAIL,ObservationScope.LIST]
        read_task=h.db.operations.find_by_first_ref(work_id,OperationType.TASK,'EXTERNAL_GOAL')[0]
        end=h.db.operations.find_by_first_ref(read_task.id,OperationType.END)[0]
        proof=end.data['result']['outside_absence']
        assert proof['owner_list_count']==1 and proof['exact_target_absent'] is True
        task=h.db.operations.find_by_first_ref(end.id,OperationType.TASK,ACTION)[0]
        assert task.data['source']=='external_absence' and task.data['previous_applied']==original.applied[0]
        # No new external execution is accepted or triggered by reconciliation.
        assert not h.db.operations.find_requests(account,'W03',{})
        data=client.get(f'/lessons/{lid}').json()['data'];assert data['applied'] is None and data['latest']==latest and data['draft']==draft
        assert client.get(read.headers['location']).json()==res.json()
    elif mode not in ('link_changed','newer_reference'):
        assert old==original
    if mode in ('partial_list','list_auth','403','429','owner_mismatch','redirect','contradiction','same_url_alias'):
        assert status=='unknown'
    if mode=='other_owner':assert h.db.lessons.get(lid_other,other)==old_other


def test_passive_multi_omission_mixed_results_are_bounded_and_independent(monkeypatch):
    from app.ports.external import AccessObservation, Tri
    h,client,csrf,account,browser=setup()
    urls=[URL,'https://platform.invalid/lessons/3','https://platform.invalid/lessons/4']
    lids=[seed_lesson(h,account,latest=LATEST,applied=[linked(url)]) for url in urls]
    originals=[h.db.lessons.get(lid,account) for lid in lids]
    calls=[]
    events=[]
    original_access=browser.observe_access
    def access(owner,target,purpose,work):
        events.append(('access',getattr(target,'url',None)))
        if getattr(target,'url',None)==urls[2]:
            return AccessObservation(Tri.YES,Tri.YES,Tri.UNKNOWN,Tri.UNKNOWN,NOW)
        return original_access(owner,target,purpose,work)
    browser.observe_access=access
    def no_login(*args,**kwargs):
        pytest.fail('Passive W02 must never open login viewer')
    monkeypatch.setattr('app.services.external.await_login',no_login)
    def observation(owner,target,scope,reference,work):
        assert owner==account
        calls.append((scope,getattr(target,'url',None)))
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,
                items=[item(OTHER)],observed_at=NOW,reason_code='owner_list_complete')
        if target.url==urls[0]:
            return ObservationEvidence(target,scope,ObservationStatus.NOT_FOUND,
                observed_at=NOW,reason_code='exact_http_not_found')
        assert target.url==urls[1]
        return ObservationEvidence(target,scope,ObservationStatus.UNKNOWN,
                observed_at=NOW,reason_code='http_429')
    browser.observe=observation
    def passive(targets):
        response=mutate(client,'POST','/external-targets/observe',csrf,
            json={'targets':targets,'allow_login':False})
        assert response.status_code==202,response.text
        end=client.get(response.headers['location'])
        conforms('W04',end)
        return end.json()['data']['results']
    discovery=passive([{'platform_id':1}])
    assert discovery[0]['read_status']=='confirmed'
    assert [h.db.lessons.get(lid,account) for lid in lids]==originals
    results=passive([{'platform_id':1,'lesson_id':str(lid)} for lid in lids])
    assert [r['read_status'] for r in results]==['not_found','unknown','auth_required']
    assert calls==[(ObservationScope.LIST,None),(ObservationScope.DETAIL,urls[0]),
                   (ObservationScope.LIST,None),(ObservationScope.DETAIL,urls[1])]
    assert len(events)==5
    after=[h.db.lessons.get(lid,account) for lid in lids]
    assert after[0].applied is None and after[0].latest==originals[0].latest
    assert after[1:]==originals[1:]
    assert not h.db.operations.find_requests(account,'W03',{})


def test_unresolved_previous_unknown_write_blocks_outside_absence_reconciliation():
    from app.ports.external import AttemptEvidence,EffectState
    from tests.r03.test_work_multiple_targets import batch,submit
    h,client,csrf,account,lid,body,commands=batch('UPDATE')
    browser=h.app.state.services.external_commands;execute=browser.execute
    def unknown(command,reference):
        if command.target.platform_id==1:return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,command.target.url,reason_code='response_lost')
        return execute(command,reference)
    browser.execute=unknown
    first,results=submit(client,csrf,body)
    assert results[0]['external_effect']=='unknown'
    original=h.db.lessons.get(lid,account)
    browser.observe=lambda owner,target,scope,reference,work: ObservationEvidence(target,scope,
        ObservationStatus.NOT_FOUND if scope is ObservationScope.DETAIL else ObservationStatus.CONFIRMED,
        observed_at=NOW,reason_code='exact_http_not_found' if scope is ObservationScope.DETAIL else 'owner_list_complete')
    read=accept(client,csrf,[{'platform_id':1,'lesson_id':str(lid)}]);assert read.status_code==202
    assert client.get(read.headers['location']).json()['data']['results'][0]['read_status']=='not_found'
    assert h.db.lessons.get(lid,account)==original
    result=client.get(f'/works/{first}').json()['data'];assert result['results']==results
    blocked=prepare((client,csrf,account),'UPDATE',(lid,1)).json()['data']['targets'][0]
    assert not blocked['executable'] and blocked['errors'][0]['code']=='EXTERNAL_SCOPE_UNRESOLVED'


def test_confirmed_outside_absence_allows_new_create_preparation_only():
    from tests.r03.test_preparation import FakeConverter,ready,item
    from app.services.write_projection import LessonTextMapping
    h,client,csrf,account,browser=setup()
    lid=seed_lesson(h,account,latest=LATEST,applied=[linked(URL)])
    svc=h.app.state.services;svc.write_admission=lambda *_: True
    svc.converter=FakeConverter(ready([{**item('title',LATEST['lesson']['title']),'binding':{'field':'fixture_title'}}]))
    svc.write_text_mappings=(LessonTextMapping(1,1,'sha256:rules','title'),)
    browser.observe=lambda owner,target,scope,reference,work: ObservationEvidence(target,scope,
        ObservationStatus.NOT_FOUND if scope is ObservationScope.DETAIL else ObservationStatus.CONFIRMED,
        observed_at=NOW,reason_code='exact_http_not_found' if scope is ObservationScope.DETAIL else 'owner_list_complete')
    read=accept(client,csrf,[{'platform_id':1,'lesson_id':str(lid)}]);assert read.status_code==202
    assert h.db.lessons.get(lid,account).applied is None
    ready_data=prepare((client,csrf,account),'CREATE',(lid,1)).json()['data']
    assert ready_data['targets'][0]['executable'] and 'preparation_id' in ready_data
    assert not h.db.operations.find_requests(account,'W03',{})
    assert h.db.lessons.get(lid,account).latest==LATEST


def test_soomgo_external_quote_edit_uses_native_value_not_stale_applied(monkeypatch):
    from tests.r03.test_soomgo_quote_service_flow import service,latest,read,QUOTE,_approve
    h,client,csrf,account,state,calls=service(monkeypatch)
    old=latest('Original quote','Original description',65000)
    desired=latest('Updated quote','New draft content',70000)
    lid=seed_lesson(h,account,latest=desired,draft=old,applied=[linked(QUOTE,2,old)])
    initial=h.db.lessons.get(lid,account)
    state[QUOTE]['SOOMGO-QUOTE-TITLE']='Native outside edit'
    state[QUOTE]['SOOMGO-QUOTE-AMOUNT']=69000
    observation,data=read(client,csrf,lid)
    assert data['read_status']=='confirmed'
    response=prepare((client,csrf,account),'UPDATE',(lid,2),observation_work_id=observation)
    assert response.status_code==200,response.text
    result=response.json()['data'];target=result['targets'][0]
    assert target['executable'],target
    changes={c['field_id']:c for c in target['changes']}
    assert changes['SOOMGO-QUOTE-TITLE']['before']=='Native outside edit'
    assert changes['SOOMGO-QUOTE-TITLE']['after']=='Updated quote'
    assert changes['SOOMGO-QUOTE-AMOUNT']['before']==69000 and changes['SOOMGO-QUOTE-AMOUNT']['after']==70000
    assert h.db.lessons.get(lid,account)==initial and not calls
    outcome=_approve(client,csrf,lid,result['preparation_id'])
    assert outcome['external_effect']==outcome['applied_update']=='confirmed'
    assert h.db.lessons.get(lid,account).latest==desired and h.db.lessons.get(lid,account).draft==old
    assert h.db.lessons.get(lid,account).applied[0]['content']==desired
