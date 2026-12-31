from copy import deepcopy
from uuid import UUID
import pytest,json
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.preparation.engine import ConversionEngine, StaticRules, UnresolvedMapping, _MISSING, _prompie_details
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.import_projection import project_kmong_form,project_prompie_form,project_soomgo_form
from app.services.lesson.service import _validate_public_links
from app.services.errors import Unprocessable
from tests.r03.support import Harness,mutate
from tests.r03.test_external_read import setup
from tests.r03.test_preparation import seed_lesson,prepare
from tests.r03.test_platform_full_form_preview import _normal_package
from app.main import compose_write_projection
from pathlib import Path
from app.adapters.browser.prompie_lesson import PROMPIE_PREFIX

ENGINE=ConversionEngine(StaticRules(list(candidate_rule_sets())))
RULES={rule.field_id:rule for rule_set in candidate_rule_sets() for rule in rule_set.rules}
def value(fid,c):return ENGINE._code_value(RULES[fid],c)
def content():
 p=deepcopy(_normal_package())
 p['description']='음악 수업의 실제 상품입니다.'
 p['participants'].update(purposes=['취미'],levels=['초급'])
 p['pricing'].update(classroom_included=False,note='작업 기간 30일 · 수정 5회')
 p['platform_options']={'kmong':{'work_days':1,'revision_count':0}}
 return {'lesson':{'title':'테스트 랩 기초 레슨입니다','subject':'랩','keywords':['보컬','피아노'],'description':'음악 수업의 실제 상품입니다.','packages':[p]},'profile':{'public_links':[{'kind':'HOMEPAGE','url':'https://www.example.com/about'}]}}
def test_new_api_types_preserved_roundtrip():
 c=content();c['lesson']['packages'][0]['pricing']['materials_included']=False
 h=Harness();client,csrf,account=h.sign_in()
 response=mutate(client,'POST','/lessons',csrf,json={'snapshot_type':'latest','content':c,'materials':[]})
 assert response.status_code==201,response.text
 lid=response.json()['data']['lesson_id']
 before=client.get('/lessons/'+lid).json()['data'];assert before['latest']==c
 assert type(before['latest']['lesson']['packages'][0]['platform_options']['kmong']['revision_count']) is int
 assert before['latest']['lesson']['packages'][0]['pricing']['classroom_included'] is False
 c2=deepcopy(c);c2['profile']['public_links']=[];c2['lesson']['packages'][0]['pricing'].pop('classroom_included')
 response=mutate(client,'PUT','/lessons/'+lid+'/latest',csrf,json={'content':c2,'materials':[]})
 assert response.status_code in (200,204),response.text
 assert client.get('/lessons/'+lid).json()['data']['latest']==c2
 assert h.db.lessons.get(UUID(lid),account).latest==c2

@pytest.mark.parametrize("bad", [
 {'lesson':{'subject':1}},
 {'lesson':{'packages':[{'participants':{'purposes':'취미'}}]}},
 {'lesson':{'packages':[{'participants':{'levels':['초급',1]}}]}},
 {'lesson':{'packages':[{'pricing':{'classroom_included':'false'}}]}},
 {'lesson':{'packages':[{'pricing':{'materials_included':0}}]}},
 {'lesson':{'packages':[{'platform_options':{'kmong':{'revision_count':'0'}}}]}},
 {'lesson':{'packages':[{'platform_options':{'kmong':{'revision_count':True}}}]}},
 {'lesson':{'packages':[{'platform_options':{'kmong':{'work_days':0}}}]}},
 {'profile':{'public_links':[{'kind':'HOMEPAGE','url':'http://example.com'}]}},
 {'profile':{'public_links':[{'kind':'HOMEPAGE','url':'https://example.com'},{'kind':'HOMEPAGE','url':'https://example.org'}]}},
 {'lesson':{'packages':[{'platform_options':{'kmong':{'script':'bad'}}}]}}
])
def test_contract_rejects_wrong_type(bad):
 with pytest.raises(ContractViolation):CONTRACT.validate_component('Content',bad)

@pytest.mark.parametrize('unsafe',['https://a.example/?token=secret','https://user:pass@a.example/','https://a.example/#frag'])
def test_public_link_safety(unsafe):
 with pytest.raises(Unprocessable):_validate_public_links({'profile':{'public_links':[{'kind':'HOMEPAGE','url':unsafe}]}})

def test_kmong_subject_controls_category_keywords_stay_search_tags_and_typed_options_win_legacy_note():
 c=content()
 assert value('KMONG-P07-F04',c)=='랩 레슨'
 assert value('KMONG-P08.4-F01',c)==['보컬','피아노']
 assert value('KMONG-P08.3.1-F05',c)==[1]
 assert value('KMONG-P08.3.1-F06',c)==[0]
 assert value('KMONG-P08.3.1-F10',c)==[False]
 assert value('PROMPIE-P15-F01',c)=='음악'
 assert value('PROMPIE-P18-F02',c)=='취미'
 assert value('PROMPIE-P18-F03',c)=='초급'
 assert value('SOOMGO-P06.1-F06',c)=='https://www.example.com/about'
 c['profile']['description']='홈페이지: https://old.example.com'
 c['profile']['public_links']=[]
 assert value('SOOMGO-P06.1-F06',c) is _MISSING
 del c['profile']['public_links']
 assert value('SOOMGO-P06.1-F06',c)=='https://old.example.com'
 p=c['lesson']['packages'][0];p.pop('platform_options')
 assert value('KMONG-P08.3.1-F05',c)==[30]
 assert value('KMONG-P08.3.1-F06',c)==[5]
 p['participants']['purposes']=['취미','입시']
 with pytest.raises(UnresolvedMapping):value('PROMPIE-P18-F02',c)
def test_kmong_inverse_keeps_native_numbers_and_false_without_fabricated_note():
 def p(v):return {'state':'present','value':v}
 form={'KMONG-P07-F01':p('랩 수업 테스트'), 'KMONG-P08.2-F01':p('테스트 설명'),
       'KMONG-P07-F02':p('취미 레슨'),'KMONG-P07-F03':p('보컬·랩 레슨'),'KMONG-P07-F04':p('랩 레슨'),
       'KMONG-P08.4-F01':p(['보컬','검색'])}
 for k,v in dict(F02=['기초반'],F03=['설명'],F04=[30000],F05=[1],F06=[0],F07=[60],F08=[1],F10=[False]).items():form['KMONG-P08.3.1-'+k]=p(v)
 result=project_kmong_form(form);assert result is not None
 c=result.content;p=c['lesson']['packages'][0]
 assert c['lesson']['subject']=='랩'
 assert c['lesson']['keywords']==['취미 레슨','보컬·랩 레슨','랩 레슨','보컬','검색']
 assert value('KMONG-P07-F04',c)=='랩 레슨' and value('KMONG-P08.4-F01',c)==['보컬','검색']
 assert p['platform_options']['kmong']=={'work_days':1,'revision_count':0}
 assert p['pricing']['classroom_included'] is False and 'note' not in p['pricing']
 assert value('KMONG-P08.3.1-F05',c)==[1] and value('KMONG-P08.3.1-F06',c)==[0]
def test_prompie_inverse_preserves_mixed_shape_and_legacy_summary_not_used():
 form={PROMPIE_PREFIX+k:v for k,v in dict(F01='수업',F02='취미',F03='초급',F04='온라인 · Zoom',F05='총 4회',F06='private',F07=['60분','90분'],F08=['30000','45000'],F10='설명',F11=['첫 단계'],F12=['']).items()}
 result=project_prompie_form(form);assert result is not None
 c=result.content;assert c['lesson']['platform_source']['prompie']==form
 assert 'summary' not in c['lesson']
 p=c['lesson']['packages'][0]
 assert p['participants']['purposes']==['취미'] and p['participants']['levels']==['초급']
 assert 'pricing' not in p
 assert value('PROMPIE-P18-F02',c)=='취미' and value('PROMPIE-P18-F03',c)=='초급'
 assert 'MULTIPLE_PRICE_OPTIONS_PRESERVED_WITHOUT_PACKAGE_INFERENCE' in result.limitations
def test_soomgo_reverses_links_into_typed_roles():
 result=project_soomgo_form({'SOOMGO-P06.1-F06':'https://example.com','SOOMGO-P06.1-F09':'https://instagram.com/teacher'})
 assert result is not None
 assert result.content['profile']['public_links']==[{'kind':'HOMEPAGE','url':'https://example.com'},{'kind':'INSTAGRAM','url':'https://instagram.com/teacher'}]
 assert 'description' not in result.content['profile']
@pytest.mark.parametrize("subject,required", [("랩",None),("보컬","보컬 레슨")])
def test_w01_reads_saved_typed_purpose_and_level(monkeypatch,subject,required):
 from tests.r03.support import NOW
 from tests.r03.test_external_read import accept
 from app.ports.external import ObservationEvidence, ObservationStatus, ObservedField, FieldState
 from app.adapters.browser.prompie_lesson import LIST
 monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
 h,client,csrf,account,browser=setup()
 seed=json.loads((Path(__file__).resolve().parents[1]/'app/adapters/platform_seed/reference_candidates/prompie-v4.json').read_text(encoding='utf-8'))
 h.db.platforms.seed(seed['name'],seed['homepage_url'],seed['reference'])
 h.app.state.services.converter=ENGINE
 compose_write_projection(h.app.state.services)
 c=content();c["lesson"]["subject"]=subject
 lid=seed_lesson(h,account,latest=c)
 groups=[{'code':'rap','label':'랩 레슨','url':LIST.format(service_code='rap'),'curriculum_urls':[]}]
 browser.observe=lambda owner,target,scope,reference,work: ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(ObservedField('prompie_service_groups',FieldState.PRESENT,groups),),items=())
 read=accept(client,csrf,[{'platform_id':2}]);assert read.status_code==202,read.text
 prep=prepare((client,csrf,account),'CREATE',(lid,2),observation_work_id=read.json()['data']['work_id'])
 assert prep.status_code==200,prep.text
 d=prep.json()['data']['targets'][0];fields={i['field_id']:i['value'] for i in d['inputs']}
 assert fields['PROMPIE-P18-F02']=='취미' and fields['PROMPIE-P18-F03']=='초급'
 assert fields['PROMPIE-P18-F07']=='60분' and fields['PROMPIE-P18-F08']=='30000'
 if required:
  assert d['prompie_service_required']==required and not d['executable'] and not d['effects'],d
  assert prep.json()['data'].get('preparation_id') is None
 else:
  assert d['executable'],d
