"""SQLite SQL + full Draft202012 JSON Schema + candidate event protocol.
Trusted review/auth/proof inputs and native profiles are mock fixtures only.
No production adapter, Google authentication, PG, or external side effect executed.
"""
import json,sqlite3,tempfile,pathlib,datetime,threading,hashlib,sys,copy
from jsonschema import Draft202012Validator,FormatChecker,ValidationError
P=pathlib.Path(__file__).parent; S=json.loads((P/'integrated-schema.json').read_text());D=S['$defs']
V={k:Draft202012Validator({'$schema':S['$schema'],'$defs':D,'$ref':'#/$defs/'+k},format_checker=FormatChecker()) for k in D}
Draft202012Validator.check_schema(S)
def valid(k,v):V[k].validate(v)
def dump(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def load(v):return None if v is None else json.loads(v)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
class Reject(Exception):pass
def require(c,msg):
 if not c:raise Reject(msg)
def connect(p):
 c=sqlite3.connect(p,isolation_level=None,timeout=10);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON');return c
class Tx:
 def __init__(self,c):self.c=c
 def __enter__(self):self.c.execute('BEGIN IMMEDIATE');return self.c
 def __exit__(self,t,v,b):self.c.execute('ROLLBACK' if t else 'COMMIT')
def row(c,i):return c.execute('SELECT * FROM operations WHERE id=?',(i,)).fetchone()
def owned(c,aid,i,t=None):
 r=row(c,i);require(r is not None and r['account_id']==aid and (t is None or r['type']==t),'wrong owner/type/reference');return r
def op(r):return load(r['operation'])
def inp(r):return op(r)['input']
def end_for(c,i):return c.execute("SELECT * FROM operations WHERE type='END' AND json_extract(record_refs,'$[0]')=?",(i,)).fetchone()
def start_for(c,aid,req,definition):
 rows=c.execute("SELECT o.* FROM operations o,json_each(o.record_refs) j WHERE o.type='START' AND o.account_id=? AND j.value=? AND json_extract(o.operation,'$.definition_id')=?",(aid,req,definition)).fetchall();require(len(rows)<=1,'duplicate start');return rows[0] if rows else None
END_SCHEMAS={'SAVE_LESSON':'SaveEnd','DELETE_DRAFT':'SaveEnd','ACCEPT_EXTERNAL':'AcceptanceEnd','EXECUTE_EXTERNAL':'ExecutionEnd','VERIFY_EXTERNAL':'VerificationEnd','REFLECT_EXTERNAL':'ReflectionEnd'}
REQS={'Q10','Q11','Q14','Q15','Q19','Q27','Q33','Q32'}
def add(c,aid,t,definition=None,input=None,refs=(),key=None,res=None):
 valid('RecordRefs',list(refs));rs=[owned(c,aid,i) for i in refs]
 if t=='REQUEST':require(definition in REQS and bool(key),'unsupported request or missing key')
 if t=='START':require(definition in END_SCHEMAS,'unsupported start')
 if t!='END':operation={'definition_id':definition,'input':input};valid('OperationEnvelope',operation)
 else:
  operation=None;require(len(rs)==1 and rs[0]['type']=='START','exact start required');require(not end_for(c,rs[0]['id']),'duplicate end');valid(END_SCHEMAS[op(rs[0])['definition_id']],res)
 return c.execute('INSERT INTO operations(account_id,type,operation,record_refs,request_key,result,created_at) VALUES(?,?,?,?,?,?,?)',(aid,t,None if operation is None else dump(operation),dump(list(refs)),key,None if res is None else dump(res),now())).lastrowid
def account(c,sub):
 require(bool(sub.strip()),'verified sub required');r=c.execute('SELECT * FROM accounts WHERE google_sub=?',(sub,)).fetchone()
 if r:require(r['retired_at'] is None,'retired account');return r['id']
 ts=now();return c.execute('INSERT INTO accounts(google_sub,created_at,updated_at) VALUES(?,?,?)',(sub,ts,ts)).lastrowid
def active(c,aid):require(c.execute('SELECT 1 FROM accounts WHERE id=? AND retired_at IS NULL',(aid,)).fetchone(),'inactive account')
def lesson(c,aid,lid,allow_retired=False):
 r=c.execute('SELECT * FROM lessons WHERE id=? AND account_id=?',(lid,aid)).fetchone();require(r and (allow_retired or r['retired_at'] is None),'lesson owner/lifetime');return r
def request(c,aid,definition,values,key,refs=()):
 active(c,aid);require(definition in REQS,'request not implemented');valid('OperationEnvelope',{'definition_id':definition,'input':values});require(bool(key),'key required')
 r=c.execute("SELECT * FROM operations WHERE account_id=? AND type='REQUEST' AND request_key=?",(aid,key)).fetchone()
 if r:require(op(r)=={'definition_id':definition,'input':values} and load(r['record_refs'])==list(refs),'same key different meaning');return r['id'],False
 return add(c,aid,'REQUEST',definition,values,refs,key),True
def result(outcome='CONFIRMED',data=None,effects=None,evidence=None,errors=None):return dict(outcome=outcome,data=data or {},effects=effects or [],evidence=evidence or [],errors=errors or [])
def material_ids(content):
 if isinstance(content,dict):
  for k,v in content.items():
   if k=='material_refs':
    for ref in v:yield ref['id']
   else:yield from material_ids(v)
 elif isinstance(content,list):
  for v in content:yield from material_ids(v)
def check_content(content,materials):
 valid('Content',content);valid('Materials',materials);p=content['lesson'].get('participants');require(not p or p['min']<=p['max'],'participant range');require(set(material_ids(content))<={m['id'] for m in materials},'material refs')
def save(c,aid,q,values,key):
 require(q in ('Q10','Q11','Q14','Q15','Q19'),'save route');valid(q+'Input',values);req,fresh=request(c,aid,q,values,key);kind='DELETE_DRAFT' if q=='Q19' else 'SAVE_LESSON'
 if not fresh:
  st=start_for(c,aid,req,kind);require(st and end_for(c,st['id']),'unresolved save');return load(end_for(c,st['id'])['result'])
 st=add(c,aid,'START',kind,{},[req]);copy_kind='DRAFT' if q in ('Q10','Q14','Q19') else 'LATEST';ts=now();retired=False
 if q in ('Q10','Q11'):
  check_content(values['content'],[]);lid=c.execute(f'INSERT INTO lessons(account_id,{copy_kind.lower()},created_at,updated_at) VALUES(?,?,?,?)',(aid,dump(values['content']),ts,ts)).lastrowid
 else:
  lid=values['lesson_id'];r=lesson(c,aid,lid)
  if q=='Q19':
   require(r['draft'] is not None,'no draft')
   if r['latest'] is None and r['applied'] is None:c.execute('UPDATE lessons SET retired_at=?,updated_at=? WHERE id=?',(ts,ts,lid));retired=True
   else:c.execute('UPDATE lessons SET draft=NULL,updated_at=? WHERE id=?',(ts,lid))
  else:check_content(values['content'],load(r['materials']));c.execute(f'UPDATE lessons SET {copy_kind.lower()}=?,updated_at=? WHERE id=?',(dump(values['content']),ts,lid))
 res=result(data={'receipt':{'lesson_id':lid,'copy':copy_kind,'retired':retired}});add(c,aid,'END',refs=[st],res=res);return res
# Trusted mock catalogue, not adopted PLxx mapping. All actual routes blocked.
CAT={'PL01':('kmong','service_listing','mock_listing_receipt','mock_submitted',0),'PL03':('soomgo','service_configuration','mock_service_configuration_saved','mock_saved',1)}
PIN='d2269247135fda97295964b657c3154704de5049'
def profile(c,item):
 valid('MockReviewedGoal',item);g=item['goal'];p=CAT.get(g['platform_id']);require(p and g['object_kind']==p[1] and item['profile_ref']==p[0]+'.'+p[1]+'.mock.v2@'+PIN,'profile binding');require(c.execute('SELECT 1 FROM platforms WHERE id=?',(g['platform_id'],)).fetchone(),'missing platform');return p
# A fixture asset resolver: actual bytes are not loaded from production object store.
ASSET={'asset_id':'fixture-img','digest':hashlib.sha256(b'fixture-image-content').hexdigest(),'mime':'image/png','bytes':21,'width':652,'height':488,'rights_confirmed':True}
MAT={'id':1,'location':'immutable/fixture-img','filename':'image.png','media_type':'image/png','size_bytes':21}
def check_item(c,aid,item):
 p=profile(c,item);require(c.execute('SELECT 1 FROM platforms WHERE id=? AND is_supported=1',(item['goal']['platform_id'],)).fetchone(),'unsupported platform');r=lesson(c,aid,item['goal']['lesson_id']);mats=load(r['materials']);require(set(item['material_ids'])<={m['id'] for m in mats},'approved materials owner');v=item['values'];valid('P'+str(p[-1])+'_Values',v)
 if p[-1]==0:
  require(v['delivery']=='offline' and v.get('region') is not None or v['delivery']=='online' and 'region' not in v,'region rule');require('region' not in v or [v['region']['region_key'],v['region']['district_key']]==['mock_region','mock_district'],'region choice');require(v['category_path'] in [['lesson','music','vocal_mock'],['lesson','music','rap_mock']],'category choice');require(sorted(x['tier'] for x in v['packages'])==['DELUXE','PREMIUM','STANDARD'],'tier set');require(all(x['minutes_per_session'] in range(30,541,15) and x['sessions']==4 and x['period']=='month' and 1<=x['work_days']<=90 and 0<=x['revision_count']<=15 for x in v['packages']),'package options');require(not any(ch in v['description'] for ch in '<`'),'description');require(all(x==ASSET for x in v['main_images']) and MAT in mats and 1 in item['material_ids'],'fixture material identity/rights')
 require(item['expected_effect_scopes']==['create'],'mock expected effect scope');return p
def approve(c,aid,items,key):
 # Server-constructed snapshot of the actual approved review, not arbitrary client fields.
 for item in items:check_item(c,aid,item)
 a={'kind':'MUTATE','condition_ref':'fixture-reviewed-condition','decision':'APPROVE','reviewed_goals':items};return request(c,aid,'Q27',a,key)[0]
def approval_item(c,aid,ref):
 r=owned(c,aid,ref['approval_record_id'],'REQUEST');require(op(r)['definition_id']=='Q27' and inp(r)['decision']=='APPROVE','approval decision');items=inp(r)['reviewed_goals'];require(0<=ref['item_index']<len(items),'approval index');return items[ref['item_index']]
def accept(c,aid,goals,refs,key):
 q={'goals':goals,'approvals':refs};valid('Q33Input',q);req,fresh=request(c,aid,'Q33',q,key)
 if not fresh:
  st=start_for(c,aid,req,'ACCEPT_EXTERNAL');require(st and end_for(c,st['id']),'unresolved acceptance');return end_for(c,st['id'])['id']
 require(len(goals)==len(refs) and len({dump(r) for r in refs})==len(refs),'approval cardinality')
 for g,ref in zip(goals,refs):
  item=approval_item(c,aid,ref);require(item['goal']==g,'exact approved goal');check_item(c,aid,item)
 st=add(c,aid,'START','ACCEPT_EXTERNAL',{'request_record_id':req,'approved_items':refs},list(dict.fromkeys([req]+[r['approval_record_id'] for r in refs])));return add(c,aid,'END',refs=[st],res=result(data={'accepted':{'accepted_items':refs}}))
def accepted_item(c,aid,acceptance_end_id,i):
 end=owned(c,aid,acceptance_end_id,'END');st=owned(c,aid,load(end['record_refs'])[0],'START');require(op(st)['definition_id']=='ACCEPT_EXTERNAL','acceptance reference');res=load(end['result']);require(res['outcome']=='CONFIRMED','not accepted');items=res['data']['accepted']['accepted_items'];require(items==inp(st)['approved_items'],'acceptance exactness');require(0<=i<len(items),'accepted item index');return approval_item(c,aid,items[i])
def execution_starts(c):return c.execute("SELECT * FROM operations WHERE type='START' AND json_extract(operation,'$.definition_id')='EXECUTE_EXTERNAL' ORDER BY id").fetchall()
def item_for_start(c,st):return accepted_item(c,st['account_id'],inp(st)['acceptance_end_id'],inp(st)['item_index'])
def verification_ends(c,start_id):
 return c.execute("SELECT e.* FROM operations s JOIN operations e ON json_extract(e.record_refs,'$[0]')=s.id AND e.type='END' WHERE s.type='START' AND json_extract(s.operation,'$.definition_id')='VERIFY_EXTERNAL' AND json_extract(s.operation,'$.input.original_start_id')=? ORDER BY e.id",(start_id,)).fetchall()
def resolution(c,start_id):
 # Persisted validated critical facts are authoritative for this CANDIDATE only.
 end=end_for(c,start_id)
 if end and load(end['result'])['outcome']=='CONFIRMED':return 'CONFIRMED'
 for e in reversed(verification_ends(c,start_id)):
  r=load(e['result'])
  if r['outcome']=='CONFIRMED':return r['data']['resolution']
 return 'UNRESOLVED'
def scope(item):return (item['goal']['platform_id'],item['verified_external_account'],item['goal']['object_kind'],item['creation_scope'])
def claim(c,aid,ae,i,verified_identity,authorized=True):
 active(c,aid);item=accepted_item(c,aid,ae,i);check_item(c,aid,item);require(authorized and verified_identity==item['verified_external_account'],'current authorization/identity')
 for st in execution_starts(c):
  other=item_for_start(c,st)
  if st['account_id']==aid and inp(st)=={'acceptance_end_id':ae,'item_index':i}:return st['id'],False
  if scope(other)==scope(item):
   # Confirmed create of same slot also requires explicit new target or relation review.
   require(resolution(c,st['id'])=='NO_EFFECT','overlapping unresolved or confirmed create slot')
 st=add(c,aid,'START','EXECUTE_EXTERNAL',{'acceptance_end_id':ae,'item_index':i},[ae]);return st,True
# A strict fixture proof registry is provided by the hypothetical trusted adapter, not by the caller.
def guard_result(c,st,res,proofs,verify=False):
 if verify:
  original=owned(c,st['account_id'],inp(st)['original_start_id'],'START');require(op(original)['definition_id']=='EXECUTE_EXTERNAL','wrong attempt');require(res['data']['original_start_id']==original['id'],'wrong original');item=item_for_start(c,original)
 else:original=st;item=item_for_start(c,st)
 p=profile(c,item);valid('VerificationEnd' if verify else 'ExecutionEnd',res)
 data=res['data'];target=data.get('external_target_id');confirmed=res['outcome']=='CONFIRMED';absence=verify and data['resolution']=='NO_EFFECT';E={}
 if verify and confirmed:
  prior=resolution(c,original['id']);require(prior=='UNRESOLVED' or prior==('NO_EFFECT' if absence else 'CONFIRMED'),'contradictory prior resolution')
 for e in res['evidence']:
  proof=proofs.get(e['ref']);require(proof and e['ref'] not in E and proof['attempt_id']==original['id'] and proof['scope']==scope(item) and proof['profile_ref']==item['profile_ref'] and proof['kind']==e['kind'] and proof['observed_at']==e.get('observed_at'),'exact proof attribution');E[e['ref']]=proof
 def proves(refs,fn):return bool(refs) and all(x in E for x in refs) and any(fn(E[x]) for x in refs)
 seen=set()
 for e in res['effects']:
  require(e['scope'] in item['expected_effect_scopes'] and e['scope'] not in seen,'effect scope');seen.add(e['scope'])
  if e['outcome']=='CONFIRMED':require(e.get('external_id') and proves(e['evidence_refs'],lambda pr:pr['kind']=='independent_readback' and pr.get('external_target_id')==e['external_id'] and pr['effects'].get(e['scope'])=='CONFIRMED'),'effect proof')
  elif e['outcome']=='NOT_REACHED':require(proves(e['evidence_refs'],lambda pr:pr['kind']=='verified_no_effect' and pr.get('quiesced') is True and pr['effects'].get(e['scope'])=='NOT_REACHED'),'absence proof')
  else:require(all(x in E for x in e['evidence_refs']),'unresolved refs')
 if confirmed:
  require(E and seen==set(item['expected_effect_scopes']),'missing confirmation evidence');require(all(e['outcome']==('NOT_REACHED' if absence else 'CONFIRMED') and (absence or e.get('external_id')==target) for e in res['effects']),'expected effects')
  if not absence:require(target and (verify or data.get('goal_kind')==p[2]) and any(pr['kind']=='independent_readback' and pr['observed_state']==p[3] and pr['external_target_id']==target for pr in E.values()),'goal proof')
  else:require(any(pr['kind']=='verified_no_effect' and pr.get('quiesced') is True for pr in E.values()),'late effect unexcluded')
 fields=D[f'P{p[-1]}_Values']['properties'];fseen=set()
 for fact in data.get('confirmed_facts',[]):
  path=fact['field'];require(path.startswith('values.') and path[7:] in fields and path not in fseen,'profile fact path');fseen.add(path)
  if fact['value'] is not None:Draft202012Validator({'$schema':S['$schema'],'$defs':D,**fields[path[7:]]},format_checker=FormatChecker()).validate(fact['value'])
  require(proves(fact['evidence_refs'],lambda pr:pr['kind']=='independent_readback' and target and pr['external_target_id']==target and any(f==fact for f in pr['facts'])),'fact proof')
 return item

def finish(c,aid,st_id,res,proofs):
 st=owned(c,aid,st_id,'START');definition=op(st)['definition_id'];require(definition in ('EXECUTE_EXTERNAL','VERIFY_EXTERNAL'),'finish definition');guard_result(c,st,res,proofs,definition=='VERIFY_EXTERNAL');return add(c,aid,'END',refs=[st_id],res=res)
def verify_start(c,aid,original,key):
 st=owned(c,aid,original,'START');require(op(st)['definition_id']=='EXECUTE_EXTERNAL','original attempt');req,fresh=request(c,aid,'Q32',{'original_start_id':original},key,[original]);prior=start_for(c,aid,req,'VERIFY_EXTERNAL');return prior['id'] if prior else add(c,aid,'START','VERIFY_EXTERNAL',{'original_start_id':original},[req,original])
def reflect(c,aid,eid,fail=False):
 e=owned(c,aid,eid,'END');st=owned(c,aid,load(e['record_refs'])[0],'START');defn=op(st)['definition_id'];require(defn in ('EXECUTE_EXTERNAL','VERIFY_EXTERNAL'),'not external observation');res=load(e['result']);require(res['outcome']=='CONFIRMED' and res['data'].get('resolution')!='NO_EFFECT','no confirmed external target');original=st if defn=='EXECUTE_EXTERNAL' else owned(c,aid,inp(st)['original_start_id'],'START');item=item_for_start(c,original);lid=item['goal']['lesson_id'];r=lesson(c,aid,lid)
 prior=start_for(c,aid,eid,'REFLECT_EXTERNAL')
 if prior:require(end_for(c,prior['id']),'unresolved reflection');return load(end_for(c,prior['id'])['result'])
 rs=add(c,aid,'START','REFLECT_EXTERNAL',{'observed_end_id':eid},[eid]);data={'source_end_id':eid,'lesson_id':lid}
 if fail:
  res2=result('FAILED',data,errors=[{'code':'FIXTURE_REFLECTION_FAILURE','message':'internal reflection failed'}]);add(c,aid,'END',refs=[rs],res=res2);return res2
 facts=[{k:v for k,v in f.items() if k!='evidence_refs'}|{'record_id':eid} for f in res['data'].get('confirmed_facts',[])];target={'type':item['goal']['object_kind'],'id':res['data']['external_target_id']};applied=load(r['applied']) or []
 existing=next((x for x in applied if x['platform_id']==item['goal']['platform_id'] and x['target']==target),None)
 if existing:
  anchor=owned(c,aid,existing['record_id'],'END');ast=owned(c,aid,load(anchor['record_refs'])[0],'START');anchor_original=ast['id'] if op(ast)['definition_id']=='EXECUTE_EXTERNAL' else inp(ast)['original_start_id'];require(anchor_original==original['id'],'unverified new relation lifetime');old={f['field']:f for f in existing['content'] or []}
  for f in facts:
   if f['field'] in old:require(datetime.datetime.fromisoformat(f['observed_at'])>datetime.datetime.fromisoformat(old[f['field']]['observed_at']) or f==old[f['field']],'stale observation');old[f['field']]=f
   else:old[f['field']]=f
  existing['content']=list(old.values()) or None
 else:applied.append({'platform_id':item['goal']['platform_id'],'target':target,'record_id':eid,'content':facts or None})
 valid('Applied',applied);c.execute('UPDATE lessons SET applied=?,updated_at=? WHERE id=?',(dump(applied),now(),lid));res2=result(data=data);add(c,aid,'END',refs=[rs],res=res2);return res2

def add_material(c,aid,lid,material):
 valid('Material',material);r=lesson(c,aid,lid);ms=load(r['materials']);require(all(x['id']!=material['id'] for x in ms),'immutable material id');ms.append(material);c.execute('UPDATE lessons SET materials=?,updated_at=? WHERE id=?',(dump(ms),now(),lid))
def remove_material(c,aid,lid,mid):
 r=lesson(c,aid,lid);require(all(mid not in set(material_ids(load(r[k]))) for k in ('draft','latest')),'copy reference');rows=c.execute("SELECT * FROM operations WHERE account_id=? AND type='REQUEST' AND json_extract(operation,'$.definition_id')='Q27'",(aid,)).fetchall();require(not any(item['goal']['lesson_id']==lid and mid in item['material_ids'] for rr in rows for item in inp(rr).get('reviewed_goals',[])),'retained approval reference');ms=[m for m in load(r['materials']) if m['id']!=mid];c.execute('UPDATE lessons SET materials=?,updated_at=? WHERE id=?',(dump(ms),now(),lid))

def fixture_items(lid):
 k={'title':'합성 음악 레슨 안내 제목','category_path':['lesson','music','vocal_mock'],'description':'합성 테스트 수업 내용입니다. '*10,'recruitment':'individual','delivery':'online','main_images':[ASSET],'process':'합성 수업 절차 안내입니다. '*6,'preparation':'필수 준비물은 없습니다. 참고곡은 선택입니다. '*4,'packages':[dict(tier=t,title='합성 요금제',description='합성 설명',amount_vat_included_krw=250000,work_days=14,revision_count=0,minutes_per_session=60,sessions=4,period='month') for t in ('STANDARD','DELUXE','PREMIUM')]}
 s={'category':'midi_mock','daw':['logic'],'goals':['hobby'],'keyboard':'yes','ages':['20s'],'genders':['female'],'format':['individual'],'location_mode':['studio']}
 return [dict(goal=dict(action='CREATE',platform_id=pid,object_kind=CAT[pid][1],lesson_id=lid),profile_ref=CAT[pid][0]+'.'+CAT[pid][1]+'.mock.v2@'+PIN,verified_external_account='fixture-user',creation_scope='slot-1',values=v,material_ids=m,expected_effect_scopes=['create']) for pid,v,m in [('PL01',k,[1]),('PL03',s,[])]]
def fixture_proof(c,st,field=None,value=None,target='external-fixture-1',ts='2026-12-08T00:00:00Z',absence=False):
 item=item_for_start(c,row(c,st));p=profile(c,item);kind='verified_no_effect' if absence else 'independent_readback';ref='proof-'+str(st)+'-'+ts;fact=[] if field is None else [dict(field=field,value=value,observed_at=ts,evidence_refs=[ref])];proof=dict(attempt_id=st,scope=scope(item),profile_ref=item['profile_ref'],kind=kind,observed_at=ts,external_target_id=None if absence else target,observed_state=p[3],effects={'create':'NOT_REACHED' if absence else 'CONFIRMED'},facts=fact,quiesced=absence)
 data={'original_start_id':st,'resolution':'NO_EFFECT'} if absence else {'external_target_id':target,'goal_kind':p[2],'confirmed_facts':fact};effect=dict(scope='create',outcome='NOT_REACHED' if absence else 'CONFIRMED',evidence_refs=[ref]);
 if not absence:effect['external_id']=target
 return result(data=data,effects=[effect],evidence=[dict(kind=kind,ref=ref,observed_at=ts)]),{ref:proof}

def run(path):
 c=connect(path);c.executescript((P/'schema_sqlite.sql').read_text());out=[]
 def tr(fn):
  with Tx(c):return fn()
 def denied(fn):
  try:fn();return False
  except (Reject,sqlite3.IntegrityError,ValidationError):return True
 def test(name,fn):
  try:ok=bool(fn());out.append({'id':name,'passed':ok})
  except Exception as e:out.append({'id':name,'passed':False,'error':repr(e)})
 def count():return c.execute('SELECT count(*) FROM operations').fetchone()[0]
 a=tr(lambda:account(c,'fixture-google-1'));b=tr(lambda:account(c,'fixture-google-2'));ts=now();c.executemany('INSERT INTO platforms VALUES(?,?,?,?,?,?)',[(p,p,1,'https://example.invalid',ts,ts) for p in CAT]);A={'profile':{},'lesson':{'title':'A'}};B={'profile':{},'lesson':{'title':'B'}}
 test('I01_catalog_4_29',lambda:sum(len(c.execute('PRAGMA table_info('+x+')').fetchall()) for x in ('accounts','platforms','lessons','operations'))==29 and len(c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall())==4)
 test('I02_all_null_reject',lambda:denied(lambda:c.execute('INSERT INTO lessons(account_id,created_at,updated_at) VALUES(?,?,?)',(a,ts,ts))))
 test('I03_json_null_reject',lambda:denied(lambda:c.execute("INSERT INTO lessons(account_id,draft,created_at,updated_at) VALUES(?,'null',?,?)",(a,ts,ts))))
 test('I04_empty_applied_reject',lambda:denied(lambda:c.execute("INSERT INTO lessons(account_id,applied,created_at,updated_at) VALUES(?,'[]',?,?)",(a,ts,ts))))
 r=tr(lambda:save(c,a,'Q10',{'content':A},'new'));lid=r['data']['receipt']['lesson_id'];other=tr(lambda:save(c,b,'Q10',{'content':A},'new'))['data']['receipt']['lesson_id']
 test('I05_creation_receipt_replay',lambda:tr(lambda:save(c,a,'Q10',{'content':A},'new'))==r and c.execute('SELECT count(*) FROM lessons WHERE account_id=?',(a,)).fetchone()[0]==1)
 test('I06_different_key_meaning_reject',lambda:denied(lambda:tr(lambda:save(c,a,'Q10',{'content':B},'new'))))
 test('I07_cross_owner_save',lambda:denied(lambda:tr(lambda:save(c,b,'Q14',{'lesson_id':lid,'content':B},'cross'))))
 test('I08_ordered_save',lambda:tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':A},'save1')) and tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':B},'save2')) and load(lesson(c,a,lid)['draft'])==B)
 test('I09_old_key_replay_no_overwrite',lambda:tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':A},'save1')) and load(lesson(c,a,lid)['draft'])==B)
 test('I10_copy_independence',lambda:tr(lambda:save(c,a,'Q15',{'lesson_id':lid,'content':A},'latest')) and load(lesson(c,a,lid)['draft'])==B and load(lesson(c,a,lid)['latest'])==A)
 test('I11_bad_content',lambda:denied(lambda:tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':{'profile':{},'lesson':{'participants':{'min':3,'max':1}}}},'bad'))))
 before=count();old=lesson(c,a,lid)['draft']
 def abort_save():
  with Tx(c):save(c,a,'Q14',{'lesson_id':lid,'content':A},'rollback');raise Reject('fault')
 test('I12_atomic_rollback',lambda:denied(abort_save) and count()==before and lesson(c,a,lid)['draft']==old)
 last=tr(lambda:save(c,a,'Q10',{'content':A},'last'))['data']['receipt']['lesson_id']
 test('I13_last_draft_retire',lambda:tr(lambda:save(c,a,'Q19',{'lesson_id':last},'delete-last'))['data']['receipt']['retired'] and lesson(c,a,last,True)['draft'] is not None)
 test('I14_retired_no_save',lambda:denied(lambda:tr(lambda:save(c,a,'Q14',{'lesson_id':last,'content':A},'retired'))))
 test('I15_delete_draft_other_copy',lambda:tr(lambda:save(c,a,'Q19',{'lesson_id':lid},'delete-draft'))['outcome']=='CONFIRMED' and lesson(c,a,lid)['draft'] is None)
 tr(lambda:add_material(c,a,lid,MAT));tr(lambda:add_material(c,b,other,MAT));items=fixture_items(lid);other_items=fixture_items(other)
 test('I16_profile_mismatch',lambda:denied(lambda:tr(lambda:approve(c,a,[{**items[0],'goal':{**items[0]['goal'],'platform_id':'PL03'}}],'bad-profile'))))
 test('I17_wrong_native_option',lambda:denied(lambda:tr(lambda:approve(c,a,[{**items[1],'values':{**items[1]['values'],'daw':['wrong']}}],'bad-option'))))
 ap=tr(lambda:approve(c,a,items,'approval'));refs=[dict(approval_record_id=ap,item_index=i) for i in (0,1)];goals=[x['goal'] for x in items]
 test('I18_approval_immutable',lambda:tr(lambda:save(c,a,'Q15',{'lesson_id':lid,'content':B},'change-latest')) and inp(row(c,ap))['reviewed_goals']==items)
 test('I19_material_protected',lambda:denied(lambda:tr(lambda:remove_material(c,a,lid,1))))
 test('I20_accept_wrong_items',lambda:denied(lambda:tr(lambda:accept(c,a,goals,list(reversed(refs)),'bad-order'))))
 ae=tr(lambda:accept(c,a,goals,refs,'accept'))
 test('I21_multi_goal_accepted',lambda:load(row(c,ae)['result'])['data']['accepted']['accepted_items']==refs)
 test('I22_accept_replay',lambda:tr(lambda:accept(c,a,goals,refs,'accept'))==ae)
 test('I23_wrong_identity',lambda:denied(lambda:tr(lambda:claim(c,a,ae,0,'other-user'))))
 test('I24_revoked_authority_fixture',lambda:denied(lambda:tr(lambda:claim(c,a,ae,0,'fixture-user',False))))
 s0,fresh=tr(lambda:claim(c,a,ae,0,'fixture-user'));s1,_=tr(lambda:claim(c,a,ae,1,'fixture-user'))
 test('I25_start_committed_before_effect',lambda:fresh and resolution(c,s0)=='UNRESOLVED' and resolution(c,s1)=='UNRESOLVED')
 test('I26_same_item_no_second_dispatch',lambda:tr(lambda:claim(c,a,ae,0,'fixture-user'))==(s0,False))
 res,proofs=fixture_proof(c,s0,'values.title',items[0]['values']['title'])
 test('I27_no_evidence_reject',lambda:denied(lambda:tr(lambda:finish(c,a,s0,{**res,'evidence':[]},{}))))
 bad=copy.deepcopy(res);bad['data']['confirmed_facts'][0]['field']='values.category';bad['data']['confirmed_facts'][0]['value']='midi_mock';bp=copy.deepcopy(proofs);next(iter(bp.values()))['facts']=bad['data']['confirmed_facts']
 test('I28_other_profile_fact_reject',lambda:denied(lambda:tr(lambda:finish(c,a,s0,bad,bp))))
 wrong=copy.deepcopy(proofs);next(iter(wrong.values()))['attempt_id']=s1
 test('I29_wrong_attempt_proof',lambda:denied(lambda:tr(lambda:finish(c,a,s0,res,wrong))))
 e0=tr(lambda:finish(c,a,s0,res,proofs));e1=tr(lambda:finish(c,a,s1,result('UNKNOWN'),{}))
 test('I30_independent_goal_results',lambda:resolution(c,s0)=='CONFIRMED' and resolution(c,s1)=='UNRESOLVED')
 test('I31_duplicate_end_reject',lambda:denied(lambda:tr(lambda:finish(c,a,s0,res,proofs))))
 test('I32_raw_duplicate_end_index',lambda:denied(lambda:c.execute('INSERT INTO operations(account_id,type,record_refs,result,created_at) VALUES(?,?,?,?,?)',(a,'END',dump([s0]),dump(res),ts))))
 test('I33_unknown_not_reflected',lambda:denied(lambda:tr(lambda:reflect(c,a,e1))))
 test('I34_exact_reflection',lambda:tr(lambda:reflect(c,a,e0))['outcome']=='CONFIRMED' and load(lesson(c,a,lid)['applied'])[0]['content'][0]['value']==items[0]['values']['title'] and load(lesson(c,a,lid)['applied'])[0]['record_id']==e0)
 test('I35_reflection_replay',lambda:tr(lambda:reflect(c,a,e0))['outcome']=='CONFIRMED' and len(load(lesson(c,a,lid)['applied']))==1)
 apb=tr(lambda:approve(c,b,other_items,'approval'));rb=[dict(approval_record_id=apb,item_index=i) for i in (0,1)];aeb=tr(lambda:accept(c,b,[x['goal'] for x in other_items],rb,'accept'))
 test('I36_unknown_protects_other_owner',lambda:denied(lambda:tr(lambda:claim(c,b,aeb,1,'fixture-user'))))
 c.close();c=connect(path) # restart connection; no memory state required for existing event projection
 test('I37_restart_recovery',lambda:resolution(c,s1)=='UNRESOLVED' and denied(lambda:tr(lambda:claim(c,b,aeb,1,'fixture-user'))))
 vs=tr(lambda:verify_start(c,a,s1,'verify'));vr,vp=fixture_proof(c,s1,absence=True);unfenced=copy.deepcopy(vp);next(iter(unfenced.values()))['quiesced']=False
 test('I38_no_effect_without_fence_reject',lambda:denied(lambda:tr(lambda:finish(c,a,vs,vr,unfenced))))
 ve=tr(lambda:finish(c,a,vs,vr,vp));test('I39_confirmed_absence_release',lambda:resolution(c,s1)=='NO_EFFECT')
 bs,_=tr(lambda:claim(c,b,aeb,1,'fixture-user'));br,bp=fixture_proof(c,bs,'values.category','midi_mock',target='external-fixture-2');be=tr(lambda:finish(c,b,bs,br,bp))
 test('I40_reflection_failure_separate',lambda:tr(lambda:reflect(c,b,be,True))['outcome']=='FAILED' and resolution(c,bs)=='CONFIRMED' and lesson(c,b,other)['applied'] is None)
 test('I41_immutable_update',lambda:denied(lambda:c.execute('UPDATE operations SET created_at=? WHERE id=?',(ts,ap))))
 test('I42_immutable_delete',lambda:denied(lambda:c.execute('DELETE FROM operations WHERE id=?',(ap,))))
 test('I43_cross_owner_record_ref',lambda:denied(lambda:tr(lambda:add(c,b,'START','REFLECT_EXTERNAL',{'observed_end_id':e0},[e0]))))
 test('I44_no_legacy_actions',lambda:denied(lambda:valid('OperationEnvelope',{'definition_id':'SAVE_LESSON','input':{},'actions':[]})))
 test('I45_hold_requests',lambda:denied(lambda:valid('Q06Input',{})) and denied(lambda:valid('Q39Input',{})))
 def race(fn):
  out2=[];barrier=threading.Barrier(2)
  def go(i):
   cc=connect(path)
   try:
    barrier.wait(timeout=5)
    with Tx(cc):out2.append(fn(cc,i))
   except Reject:out2.append('BLOCKED')
   except Exception as e:out2.append('ERROR:'+repr(e))
   finally:cc.close()
  tt=[threading.Thread(target=go,args=(i,)) for i in range(2)]
  for t in tt:t.start()
  for t in tt:t.join(15)
  return out2
 test('I46_concurrent_same_google_sub',lambda:len(set(race(lambda cc,i:account(cc,'race-google'))))==1 and c.execute("SELECT count(*) FROM accounts WHERE google_sub='race-google'").fetchone()[0]==1)
 test('I47_concurrent_same_save',lambda:len(set(race(lambda cc,i:dump(save(cc,a,'Q14',{'lesson_id':lid,'content':A},'race-save')))))==1 and c.execute("SELECT count(*) FROM operations WHERE request_key='race-save'").fetchone()[0]==1)
 x=copy.deepcopy(items[1]);y=copy.deepcopy(other_items[1]);x['creation_scope']=y['creation_scope']='race-slot';apx=tr(lambda:approve(c,a,[x],'race-approval'));apy=tr(lambda:approve(c,b,[y],'race-approval'));ax=tr(lambda:accept(c,a,[x['goal']],[dict(approval_record_id=apx,item_index=0)],'race-accept'));ay=tr(lambda:accept(c,b,[y['goal']],[dict(approval_record_id=apy,item_index=0)],'race-accept'))
 test('I48_concurrent_effect_claim',lambda:sorted(map(str,race(lambda cc,i:claim(cc,[a,b][i],[ax,ay][i],0,'fixture-user')[1])))==['BLOCKED','True'])
 # Additional integrated regression: observed facts and support change after admission.
 old_applied=load(lesson(c,a,lid)['applied']);vnew=tr(lambda:verify_start(c,a,s0,'verify-new'));rn,pn=fixture_proof(c,s0,'values.title','최신 확인된 음악 레슨 제목',ts='2026-12-08T00:02:00Z');rn['data'].update(original_start_id=s0,resolution='CONFIRMED');rn['data'].pop('goal_kind');enew=tr(lambda:finish(c,a,vnew,rn,pn))
 test('I49_later_observation_reflects',lambda:tr(lambda:reflect(c,a,enew))['outcome']=='CONFIRMED' and load(lesson(c,a,lid)['applied'])[0]['content'][0]['value']=='최신 확인된 음악 레슨 제목')
 vold=tr(lambda:verify_start(c,a,s0,'verify-old'));ro,po=fixture_proof(c,s0,'values.title','이전 확인된 음악 레슨 제목',ts='2026-12-08T00:01:00Z');ro['data'].update(original_start_id=s0,resolution='CONFIRMED');ro['data'].pop('goal_kind');eold=tr(lambda:finish(c,a,vold,ro,po))
 test('I50_late_old_observation_no_overwrite',lambda:denied(lambda:tr(lambda:reflect(c,a,eold))) and load(lesson(c,a,lid)['applied'])[0]['content'][0]['value']=='최신 확인된 음악 레슨 제목')
 va=tr(lambda:verify_start(c,a,s0,'contradictory'));ra,pa=fixture_proof(c,s0,absence=True)
 test('I51_contradictory_absence_reject',lambda:denied(lambda:tr(lambda:finish(c,a,va,ra,pa))) and resolution(c,s0)=='CONFIRMED')
 # Confirmed historical result must remain recordable even if support is turned off.
 z=copy.deepcopy(items[1]);z['creation_scope']='disable-slot';az=tr(lambda:approve(c,a,[z],'disable-approval'));ez=tr(lambda:accept(c,a,[z['goal']],[dict(approval_record_id=az,item_index=0)],'disable-accept'));sz=tr(lambda:claim(c,a,ez,0,'fixture-user'))[0]
 c.execute("UPDATE platforms SET is_supported=0 WHERE id='PL03'");rz,pz=fixture_proof(c,sz,target='external-fixture-3');ezend=tr(lambda:finish(c,a,sz,rz,pz))
 test('I52_support_loss_preserves_actual_result',lambda:resolution(c,sz)=='CONFIRMED' and denied(lambda:tr(lambda:approve(c,a,[z],'disabled-approval'))))
 test('I53_binding_without_content_has_evidence_anchor',lambda:tr(lambda:reflect(c,a,ezend))['outcome']=='CONFIRMED' and any(x['record_id']==ezend and x['content'] is None for x in load(lesson(c,a,lid)['applied'])))
 test('I54_new_latest_only',lambda:(lambda r: r['draft'] is None and r['latest'] is not None)(lesson(c,a,tr(lambda:save(c,a,'Q11',{'content':A},'new-latest'))['data']['receipt']['lesson_id'])))
 test('I55_raw_all_null_update_reject',lambda:denied(lambda:c.execute('UPDATE lessons SET draft=NULL,latest=NULL,applied=NULL WHERE id=?',(lid,))))
 test('I56_raw_end_two_refs_reject',lambda:denied(lambda:c.execute('INSERT INTO operations(account_id,type,record_refs,result,created_at) VALUES(?,?,?,?,?)',(a,'END',dump([s0,s1]),dump(res),ts))))
 test('I57_no_dangling_fk',lambda:not c.execute('PRAGMA foreign_key_check').fetchall())
 test('I58_no_raw_secrets_in_settings',lambda:all(valid('Settings',load(r[0])) is None for r in c.execute('SELECT settings FROM accounts')))
 c.close();return out
if __name__=='__main__':
 n=int(sys.argv[1]) if len(sys.argv)>1 else 1;runs=[]
 for i in range(n):
  with tempfile.TemporaryDirectory() as d:runs.append(run(str(pathlib.Path(d)/'test.db')))
 res={'engine':sqlite3.sqlite_version,'schema_engine':'jsonschema Draft202012Validator with FormatChecker','runs':n,'tests_per_run':len(runs[0]),'passed':sum(x['passed'] for a in runs for x in a),'total':sum(len(a) for a in runs),'first_run':runs[0],'failures':[{'run':i+1,**x} for i,a in enumerate(runs) for x in a if not x['passed']]};print(json.dumps(res,ensure_ascii=False,indent=2));sys.exit(bool(res['failures']))
