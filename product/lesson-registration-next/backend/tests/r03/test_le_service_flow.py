from dataclasses import replace
import json
from pathlib import Path
from uuid import UUID

from app.adapters.browser.board import LE, compile_board_plan
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus
from app.ports.types import Purpose
from app.services.import_projection import project_le_form
from app.services.preparation.engine import ConversionEngine, StaticRules, _hiphople_price
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import LocalLEValidationSupport, NoEvidenceSupport, local_le_validation_enabled
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import seed_lesson, prepare

ROOT = Path(__file__).resolve().parents[2] / 'app/adapters/platform_seed/references'
SEED = json.loads((ROOT / 'hiphople.json').read_text(encoding='utf8'))
URL = 'https://hiphople.com/market/314'
IMPORT_URL = 'https://hiphople.com/market/315'
PRICING = {'amount':30000,'price_time_unit':'PER_CLASS','minutes_per_class':60,'class_count':4,'tax_included':True}


def test_le_inverse_only_establishes_exact_pricing_basis():
    form = {'title':'Fixture','description':'Body','category':'27718911','price':_hiphople_price([[{'pricing':PRICING}]]),'image_count':0}
    candidate = project_le_form(form)
    assert candidate.content['lesson']['packages'] == [{'pricing':PRICING}]
    candidate = project_le_form({**form,'price':'150000','image_count':8})
    assert 'packages' not in candidate.content['lesson']
    assert '150000' in candidate.content['lesson']['summary']
    assert 'BOARD_IMAGES_NOT_IMPORTED' in candidate.limitations
    assert project_le_form({**form,'category':'27718912'}) is None


def test_le_loopback_policy_pins_only_read_import():
    h,_,_,_,_=setup()
    h.db.platforms.seed(SEED['name'], SEED['homepage_url'], SEED['reference'])
    row=next(r for r in h.db.platforms.list_all() if r.homepage_url==SEED['homepage_url'])
    env={'CHAJAYOU_TEST_LE_WORKBENCH_ENABLED':'true','CHAJAYOU_TEST_PREVIEW_ENABLED':'true'}
    assert local_le_validation_enabled(env,('http://127.0.0.1:15173',))
    assert not local_le_validation_enabled(env,('https://production.example',))
    assert not local_le_validation_enabled({},('http://127.0.0.1:15173',))
    policy=LocalLEValidationSupport(NoEvidenceSupport(),SEED['reference'])
    for purpose in Purpose:
        assert policy.facts(2,row,purpose).availability==('supported' if purpose in {Purpose.READ,Purpose.IMPORT} else 'unverified')
    assert policy.facts(2,replace(row,reference={**row.reference,'version':4}),Purpose.READ).availability=='unverified'


def test_le_service_create_read_update_import_delete_offline():
    h,client,csrf,account,browser=setup()
    h.db.platforms.seed(SEED['name'],SEED['homepage_url'],SEED['reference'])
    svc=h.app.state.services
    svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(svc);compose_import_projector(svc)
    svc.write_admission=lambda uow,target,purpose: True
    state={'exists':False,'fields':{},'calls':[]}
    def execute(command,ref):
        plan=compile_board_plan(command,ref,LE.origin)
        state['calls'].append(command.purpose.value)
        if command.purpose is Purpose.DELETE:
            assert state['exists'] and plan.target_url==URL
            state['exists']=False
            return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects)
        assert state['exists'] == (command.purpose is Purpose.UPDATE)
        for _,selector,value,previous in plan.rows:
            if command.purpose is Purpose.UPDATE: assert state['fields'][selector]==previous
            state['fields'][selector]=value
        state['exists']=True
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects,
                tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:'+i['field_id']) for i in command.inputs))
    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            urls=[IMPORT_URL]+([URL] if state['exists'] else [])
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,items=[{'url':url,'title':'Fixture','observation':{'registration_status':{'state':'present','value':'registered','observed_at':NOW.isoformat()},'exposure_status':{'state':'unsupported'},'review':{'state':'unsupported'},'student_requests':{'state':'unsupported'}}} for url in urls])
        facts={'title':'Imported lesson','description':'Imported body','category':'27718911','price':_hiphople_price([[{'pricing':PRICING}]]),'image_count':0}
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(ObservedField('title',FieldState.PRESENT,facts['title'],'fixture-title'),ObservedField('description',FieldState.PRESENT,facts['description'],'fixture-description'),ObservedField('le_form',FieldState.PRESENT,facts,'fixture-form')),items=({'url':target.url,'title':facts['title']},))
    browser.execute=execute;browser.observe=observe
    latest={'lesson':{'title':'Fixture title','description':'Fixture body','keywords':['rap'],'packages':[{'pricing':PRICING}]}}
    lid=seed_lesson(h,account,latest=latest)
    def run(operation):
        prep=prepare((client,csrf,account),operation,(lid,2))
        assert prep.status_code==200,prep.text
        pd=prep.json()['data'];assert pd['targets'][0]['executable'],pd
        res=mutate(client,'POST','/executions',csrf,json={'preparation_id':pd['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
        assert res.status_code==202,res.text
        outcome=client.get(res.headers['location']).json()['data']['results'][0]
        assert outcome['external_effect']=='confirmed' and outcome['applied_update']=='confirmed',outcome
    run('CREATE')
    row=h.db.lessons.get(lid,account)
    h.db.lessons.update(replace(row,latest={'lesson':{**latest['lesson'],'title':'Updated title'}},version=row.version+1),row.version)
    run('UPDATE')
    assert state['fields'][LE.title]=='Updated title'
    observed=accept(client,csrf,[{'platform_id':2}]);assert observed.status_code==202,observed.text
    imported=mutate(client,'POST','/imports',csrf,json={'work_id':observed.json()['data']['work_id'],'targets':[{'platform_id':2,'url':IMPORT_URL,'lesson_id':None}]})
    assert imported.status_code==202,imported.text
    end=client.get(imported.headers['location']).json()['data']['results'][0]
    assert end['result']=='confirmed',json.dumps(end,ensure_ascii=True)
    assert h.db.lessons.get(UUID(end['lesson_id']),account).draft['lesson']['packages']==[{'pricing':PRICING}]
    run('DELETE')
    assert state['calls']==['CREATE','UPDATE','DELETE'] and not state['exists']
    assert not h.db.lessons.get(lid,account).applied


def test_le_inverse_preserves_observed_image_and_youtube_reference_only():
    form={"title":"Fixture","description":"Body","category":"27718911","price":"150000","image_count":3,
          "image_urls":["https://img.hiphople.com/files/attach/images/123/photo.png"],
          "video_urls":["https://www.youtube.com/watch?v=AbCdEf12345"]}
    from app.adapters.browser.board_read import le_attachment_reference
    from app.services.lesson.materials import youtube_embed_reference
    assert le_attachment_reference("https://hiphople.com/modules/parserlink/skins/icon.png") is None
    assert youtube_embed_reference("https://www.youtube.com/embed/AbCdEf12345?wmode=transparent")==form["video_urls"][0]
    candidate=project_le_form(form)
    assert candidate.media_urls==tuple(form["image_urls"]+form["video_urls"])
    assert "packages" not in candidate.content["lesson"]
