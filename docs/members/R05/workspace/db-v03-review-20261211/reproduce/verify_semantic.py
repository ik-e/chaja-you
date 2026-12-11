
import json,re
from pathlib import Path
from datetime import datetime
import psycopg
from psycopg.types.json import Jsonb
from jsonschema import Draft202012Validator,FormatChecker

ROOT=Path(__file__).parent
IN=ROOT/'input'
D=json.loads((IN/'db-operations-review-v03.json').read_text(encoding='utf-8'))
O={x['id']:x for x in D['operations']}
DDL=(IN/'db-physical-review-v02.sql').read_text(encoding='utf-8')
FORMAT=FormatChecker()
@FORMAT.checks('date-time',raises=ValueError)
def check_datetime(value):
    if not isinstance(value,str):
        return True
    if re.fullmatch(r'\d{4}-\d\d-\d\d[Tt]\d\d:\d\d:\d\d(?:\.\d+)?(?:[Zz]|[+-]\d\d:\d\d)',value) is None:
        return False
    # The cases in this review use ordinary UTC date-times, not leap seconds.
    return datetime.fromisoformat(value.replace('Z','+00:00').replace('z','+00:00')).tzinfo is not None
def is_valid(name,value):
    return Draft202012Validator(O[name]['data_schema'],format_checker=FORMAT).is_valid(value)
report=[]
def result(id,subject,observed,expected):
    assert observed==expected,(id,observed,expected)
    report.append(dict(case=id,subject=subject,actual=observed,expected=expected))
def branch(name,node,value):
    n=next(n for n in O[name]['actions']['nodes'] if n['id']==node)
    return next(x for x in n['branches'] if x['value']==value)

lesson_id='a0000000-0000-4000-8000-000000000001'
M='SAVE_MATERIAL@1.START'
result('S01','SAVE_MATERIAL M02 INVALID accepts a NOT_REACHED END payload without a URL but demands a URL in its START',
       {'exit':branch(M,'M02','INVALID')['exit'],'start_without_url':is_valid(M,{}),
        'start_null_url':is_valid(M,{'reserved_url':None}),
        'end_without_url':is_valid('SAVE_MATERIAL@1.END',{'outcome':'NOT_REACHED',
        'errors':[{'code':'INPUT_INVALID','message':'invalid upload','field':'/upload_ref'}],
        'effects':[],'evidence':[],'data':{'lesson_id':lesson_id,'disposition':'NOT_WRITTEN'}})},
       {'exit':'RECORD_END','start_without_url':False,'start_null_url':False,'end_without_url':True})
R='READ_EXTERNAL@1.START'
valid_target={'platform_id':'review-catalog','object_kind':'SYNTHETIC','external_id':'item'}
valid_identity={'platform_id':'review-catalog','environment':'SANDBOX','external_account_id':'synthetic'}
env=O[R]['data_schema']['$defs']['Environment']['enum'][0]
valid_identity['environment']=env
read_intro=dict(target=valid_target,identity=valid_identity,binding_anchor_id=None)
result('S02','READ_EXTERNAL X02 RULE_UNKNOWN attempts a persisted END while the missing rule is mandatory in its START',
       {'exit':branch(R,'X02','RULE_UNKNOWN')['exit'],'start_without_rule':is_valid(R,read_intro),
        'start_null_rule':is_valid(R,{**read_intro,'rule':None}),
        'start_with_rule':is_valid(R,{**read_intro,'rule':{'rule_ref':'test-rule@1','digest':'a'*64}})},
       {'exit':'RECORD_END','start_without_rule':False,'start_null_rule':False,'start_with_rule':True})
X='EXECUTE_EXTERNAL@1.START'
result('S03','Second dispatch already has its only START/END; graph DUPLICATE still chooses a new RECORD_END',
       {'duplicate_exit':branch(X,'X22','DUPLICATE')['exit'],'one_start_in_guard':'One durable START per accepted item' in D['semantic_guards'][14]['rule'],
        'end_ref_exact':O['EXECUTE_EXTERNAL@1.END']['ref_rules']['roles'][0]['allowed_ops_ids'],
        'one_end_per_start':O['EXECUTE_EXTERNAL@1.END']['ref_rules']['unique_per_start']},
       {'duplicate_exit':'RECORD_END','one_start_in_guard':True,'end_ref_exact':[X],'one_end_per_start':True})

target_257={**valid_target,'external_id':'x'*257}
payload={**read_intro,'target':target_257,'rule':{'rule_ref':'test-rule@1','digest':'a'*64}}
applied_schema=D['physical']['json_contracts']['lessons_applied']
applied=[{'platform_id':'review-catalog','target':{'type':'SYNTHETIC','id':'x'*257},'record_id':1,'content':None}]
result('S04','A 257-character source target is valid in an operation but invalid when written as the same target in APPLIED',
       {'read_target_257':is_valid(R,payload),
        'applied_target_257':Draft202012Validator(applied_schema,format_checker=FORMAT).is_valid(applied),
        'applied_target_256':Draft202012Validator(applied_schema,format_checker=FORMAT).is_valid(
            [{**applied[0],'target':{'type':'SYNTHETIC','id':'x'*256}}])},
       {'read_target_257':True,'applied_target_257':False,'applied_target_256':True})

with psycopg.connect('host=127.0.0.1 port=55471 dbname=r05_v02_review user=review_user connect_timeout=6') as c:
    c.execute("INSERT INTO chaja_db_review.platforms(id,name,homepage_url) VALUES (%s,%s,%s)",('x'*129,'Review fixture','https://example.invalid'))
    n=c.execute("SELECT length(id) FROM chaja_db_review.platforms WHERE id=%s",('x'*129,)).fetchone()[0]
    c.rollback()
platform_id_validator=Draft202012Validator(O[R]['data_schema']['$defs']['PlatformId'])
result('S05','Catalog column allows 129 chars, the common operation PlatformId type does not',
       {'ddl_catalog_id_length':n,'op_accepts_129':platform_id_validator.is_valid('x'*129),
        'op_accepts_128':platform_id_validator.is_valid('x'*128)},
       {'ddl_catalog_id_length':129,'op_accepts_129':False,'op_accepts_128':True})

# This dataset models two plausible updates; the input text is not a persisted field in the specification.
p={'lesson_id':lesson_id}
data_schema=O['Q14@1.REQUEST']['data_schema']
op_keys=sorted(data_schema.get('$defs',{}).get(data_schema.get('$ref','').split('/')[-1],data_schema).get('properties',{}))
q36=D['request_coverage']['Q36']
result('S06','A caller without a returned record handle cannot distinguish the two Q14 request bodies from retained typed data alone',
       {'stored_request_1':p,'stored_request_2':dict(p),'both_valid':is_valid('Q14@1.REQUEST',p) and is_valid('Q14@1.REQUEST',dict(p)),
        'declared_read_route':q36[0],'stored_keys':op_keys,'record_lookup_has_wire_contract_in_target':any(
                 x['id'].startswith('Q36@') for x in D['operations'])},
       {'stored_request_1':p,'stored_request_2':dict(p),'both_valid':True,
        'declared_read_route':'READ','stored_keys':['lesson_id','stage_end_ids'],'record_lookup_has_wire_contract_in_target':False})

static=json.loads((ROOT/'static-results.json').read_text(encoding='utf-8'))
missing={(x[1],x[3]['error']) for x in static['issues'] if x[0]=='unknown_error'}
result('S07','Branch errors are absent from aggregate catalog; only CREATE_ACCOUNT defines these in graph diagnostic rules',
       {'distinct_missing':sorted({code for _,code in missing}),
        'missing_branches':sum(x[0]=='unknown_error' for x in static['issues']),
        'with_local_diagnostic_rules':sorted([code for op,code in missing if code in O[op]['actions'].get('diagnostic_rules',{})])},
       {'distinct_missing':['CONSENT_REQUIRED','REAUTH_REQUIRED','RESTORE_CONFLICT','SETTING_CONFLICT','TERMS_VERSION_MISMATCH'],
        'missing_branches':9,'with_local_diagnostic_rules':['CONSENT_REQUIRED','TERMS_VERSION_MISMATCH']})

content=[{'field':'synthetic-field','value':'v1','observed_at':'2026-12-11T00:00:00Z','record_id':1},
         {'field':'synthetic-field','value':'v2','observed_at':'2026-12-11T00:00:00Z','record_id':2}]
same_field=[{**applied[0],'target':{'type':'SYNTHETIC','id':'a'},'content':content}]
result('S08','Two values for the same field/binding/time are still valid under the JSON envelope',
       {'envelope_valid':Draft202012Validator(applied_schema,format_checker=FORMAT).is_valid(same_field),
        'logical_fields':len({x['field'] for x in content}),'items':len(content)},
       {'envelope_valid':True,'logical_fields':1,'items':2})

server_settings=D['physical']['json_contracts']['accounts_settings']
value={'auth_storage':'SERVER','auth_discard_at':'2026-02-30T12:00:00Z','auth_storage_ref':None}
result('S09','The deliberately impossible date accepted by the V02 regex is rejected by format assertion',
       {'format_checked':Draft202012Validator(server_settings,format_checker=FORMAT).is_valid(value),
        'shape_only':Draft202012Validator(server_settings).is_valid(value)},
       {'format_checked':False,'shape_only':True})

parsed=re.search(r"settings jsonb NOT NULL DEFAULT '([^']+)'::jsonb",DDL).group(1)
result('S10','V02 physical settings default already equals the V03 default despite a stale textual note',
       {'matches':json.loads(parsed)=={'auth_storage':'SERVER','auth_discard_at':None,'auth_storage_ref':None},
        'outdated_note':any('기존 SQL은 아직 이전 settings default' in x for x in D['shared_rules']['account']['physical'])},
       {'matches':True,'outdated_note':True})

(ROOT/'semantic-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for row in report: print(json.dumps(row,ensure_ascii=False))



