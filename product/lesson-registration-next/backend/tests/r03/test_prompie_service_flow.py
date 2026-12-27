import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from uuid import UUID

from app.adapters.browser.prompie_lesson import compile_prompie_plan, PROMPIE_PREFIX, EDIT
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus, ViewerGrant
from app.ports.types import Purpose
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import seed_lesson, prepare
from tests.r03.test_platform_full_form_preview import _normal_package

SEED=json.loads((Path(__file__).resolve().parents[2]/'app/adapters/platform_seed/references/prompie.json').read_text(encoding='utf8'))
URL=EDIT.format(lessonId='fixtureA')
IMPORT_URL=EDIT.format(lessonId='fixtureB')


import pytest

@pytest.mark.parametrize("unknown_update", [False, True])
def test_prompie_service_normal_forms_crud_and_import(unknown_update, monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    h,client,csrf,account,browser=setup()
    h.db.platforms.seed(SEED['name'],SEED['homepage_url'],SEED['reference'])
    svc=h.app.state.services;svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(svc);compose_import_projector(svc)
    svc.write_admission=lambda uow,target,purpose:True
    state={'exists':False,'facts':{},'calls':[]}
    opened=[]; revoked=[]
    browser.login_required=True
    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            assert owner==account and platform==2 and target_url=='https://prompie.com'
            opened.append(work)
            browser.login_required=False
            return ViewerGrant("https://viewer.invalid/prompie", platform, target_url, NOW+timedelta(seconds=10))
        def revoke(self, owner, work=None):
            revoked.append((owner,work))
    svc.external_viewer=Viewer()

    def execute(command,ref):
        if command.purpose is Purpose.CREATE:
            assert opened==[command.work_record_id] and not revoked
        plan=compile_prompie_plan(command,ref,'rap')
        state['calls'].append(command.purpose.value)
        if command.purpose is Purpose.DELETE:
            assert state['exists'] and plan.target_url==URL
            state['exists']=False
            return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects)
        assert state['exists']==(command.purpose is Purpose.UPDATE)
        values={i['field_id']:i['value'] for i in command.inputs}
        if command.purpose is Purpose.UPDATE:
            prior=state['facts']
            for i in command.inputs:
                k=i['field_id'];old=(prior[PROMPIE_PREFIX+'F06']==('private','small_group','big_group')[int(k[-1])]) if k.startswith(PROMPIE_PREFIX+'F06-') else prior[k]
                assert i['expected_previous']==old
            radios=[values.pop(PROMPIE_PREFIX+f'F06-{i}') for i in range(3)]
            values[PROMPIE_PREFIX+'F06']=('private','small_group','big_group')[radios.index(True)]
        state['facts']=values;state['exists']=True
        if unknown_update and command.purpose is Purpose.UPDATE:
            from app.ports.external import WriteFailureStage
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, URL,
                                   reason_code="response_lost", failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects,tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:'+i['field_id']) for i in command.inputs))
    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,items=[{'url':u,'title':'Fixture','observation':{'registration_status':{'state':'present','value':'registered','observed_at':NOW.isoformat()},'exposure_status':{'state':'unsupported'},'review':{'state':'unsupported'},'student_requests':{'state':'unsupported'}}} for u in [IMPORT_URL]+([URL] if state['exists'] else [])])
        facts={**state['facts'],PROMPIE_PREFIX+'F01':'Imported fixture'}
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(ObservedField('prompie_form',FieldState.PRESENT,facts,'fixture-form'), ObservedField('registration_status',FieldState.PRESENT,'registered','fixture-registration'), *(ObservedField(k,FieldState.UNSUPPORTED,None,None) for k in ('exposure_status','review','student_requests'))),items=({'url':target.url,'title':'Imported fixture'},))
    browser.execute=execute;browser.observe=observe
    package=_normal_package();package['description']='\ucde8\ubbf8 \uc785\ubb38 \ud14c\uc2a4\ud2b8';latest={'lesson':{'title':'Fixture','description':package['description'],'packages':[package]}}
    lid=seed_lesson(h,account,latest=latest)
    def run(op):
        prep=prepare((client,csrf,account),op,(lid,2)); assert prep.status_code==200,prep.text
        pd=prep.json()['data'];assert pd['targets'][0]['executable'],json.dumps(pd,ensure_ascii=True)
        res=mutate(client,'POST','/executions',csrf,json={'preparation_id':pd['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
        assert res.status_code==202,res.text
        result=client.get(res.headers['location']).json()['data']['results'][0]
        if unknown_update and op == 'UPDATE':
            assert result['external_effect']=='unknown' and result['applied_update']=='not_required',result
        else:
            assert result['external_effect']=='confirmed' and result['applied_update']=='confirmed',result
        return res.headers['location']
    run('CREATE')
    assert revoked==[(account,opened[0])]
    row=h.db.lessons.get(lid,account)
    h.db.lessons.update(replace(row,latest={'lesson':{**latest['lesson'],'packages':[{**package,'title':'Changed title'}]}},version=row.version+1),row.version)
    update_work=run('UPDATE')
    if unknown_update:
        old=client.get(update_work).json()
        for op in ('UPDATE','DELETE'):
            blocked=prepare((client,csrf,account),op,(lid,2)).json()['data']
            assert not blocked['targets'][0]['executable']
        linked=accept(client,csrf,[{'platform_id':2,'lesson_id':str(lid)}])
        assert linked.status_code==202
        from app.services.transaction import run_read
        from app.services.work_status import independent_delete_basis
        basis=lambda owner,url,now: run_read(svc.uow_factory,lambda uow: independent_delete_basis(uow,owner,2,lid,url,now))
        assert basis(account,URL,NOW) is not None, json.dumps([old,client.get(linked.headers['location']).json()],ensure_ascii=True)
        assert basis(account,URL,NOW)['read_work_id']==linked.json()['data']['work_id']
        assert basis(account+1,URL,NOW) is None
        assert basis(account,IMPORT_URL,NOW) is None
        assert basis(account,URL,NOW+timedelta(minutes=16)) is None
        assert not prepare((client,csrf,account),'UPDATE',(lid,2)).json()['data']['targets'][0]['executable']
    assert state['facts'][PROMPIE_PREFIX+'F01']=='Changed title'
    observed=accept(client,csrf,[{'platform_id':2}]);assert observed.status_code==202
    imported=mutate(client,'POST','/imports',csrf,json={'work_id':observed.json()['data']['work_id'],'targets':[{'platform_id':2,'url':IMPORT_URL,'lesson_id':None}]})
    assert imported.status_code==202,imported.text
    end=client.get(imported.headers['location']).json()['data']['results'][0]
    assert end['result']=='confirmed',end
    lesson=h.db.lessons.get(UUID(end['lesson_id']),account).draft['lesson']
    assert lesson['packages'][0]['pricing']['amount']==30000 and 'tax_included' not in lesson['packages'][0]['pricing']
    run('DELETE')
    assert state['calls']==['CREATE','UPDATE','DELETE'] and not state['exists']
    if unknown_update:
        current = client.get(update_work).json()
        checks = current["data"].pop("current_checks")
        assert current == old
        assert checks[0]["url"] == URL and checks[0]["presence"] == "present"
        assert old["data"]["results"][0]["external_effect"] == "unknown"


def test_prompie_price_display_normalizes_only_valid_grouping():
    from app.adapters.browser.prompie_lesson import canonical_price_input, WritePlanRejected
    import pytest
    assert canonical_price_input('65,000')=='65000'
    assert canonical_price_input('65000')=='65000'
    for bad in ('65,00','65.000','65,000\uac19\uc740','-1','1,000,000,000,000'):
        with pytest.raises(WritePlanRejected): canonical_price_input(bad)
