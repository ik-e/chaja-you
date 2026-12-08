"""DB29 v05 supplemental SQLite probe. No live auth, browser effects or PG.
Uses pinned v04 SQL and JSON contract; additional shapes are candidate only.
"""
import copy, json, pathlib, tempfile, subprocess, os, sys, sqlite3, hashlib
import integrated_probe as b
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
P=pathlib.Path(__file__).parent
BASE=copy.deepcopy(b.S)
D=copy.deepcopy(BASE['$defs'])
ref=lambda n:{'$ref':'#/$defs/'+n}
string={'type':'string','minLength':1};id_=ref('Id')
def obj(props,req=None):return {'type':'object','properties':props,'required':list(props) if req is None else req,'additionalProperties':False}
def enum(*v):return {'enum':list(v)}
def arr(x,minimum=0):return {'type':'array','items':x,'minItems':minimum}
D['LinkStart']=obj({'binding':ref('Binding'),'verified_external_account':string})
D['UnlinkStart']=obj({'binding':ref('Binding'),'anchor_id':id_})
D['BindingEnd']=obj({**D['ResultFrame']['properties'],'data':obj({'binding':ref('Binding'),'anchor_id':id_,'retired':{'type':'boolean'}},['binding'])})
# Limited observation codecs for two evidenced mismatches; no free-form native blob.
D['UnmappedFact']={'oneOf':[obj({'field':enum('values.title'),'value':{'type':'string','maxLength':4096},'observed_at':{'type':'string','format':'date-time'},'evidence_refs':arr(string,1),'reason':enum('OUTSIDE_INPUT_DOMAIN')}),obj({'field':enum('values.daw'),'value':{'type':'array','items':{'type':'string','maxLength':256},'maxItems':64},'observed_at':{'type':'string','format':'date-time'},'evidence_refs':arr(string,1),'reason':enum('OUTSIDE_INPUT_DOMAIN')})]}
D['ConflictObservation']=obj({'prior_resolution':enum('CONFIRMED','NO_EFFECT'),'observed_resolution':enum('CONFIRMED','NO_EFFECT')})
for name in ('ExecutionEnd','VerificationEnd'):
 for variant in D[name]['oneOf']:
  variant['properties']['data']['properties']['unmapped_facts']=arr(ref('UnmappedFact'),1)
  if name=='VerificationEnd' and variant['properties']['outcome']['enum']==['UNKNOWN']:
   variant['properties']['data']['properties']['conflict']=ref('ConflictObservation')
D['OperationEnvelope']['oneOf'].extend(obj({'definition_id':enum(k),'input':ref(v)}) for k,v in [('LINK_EXTERNAL','LinkStart'),('UNLINK_EXTERNAL','UnlinkStart')])
SCHEMA={**BASE,'$defs':D}
Draft202012Validator.check_schema(SCHEMA)
b.S=SCHEMA;b.D=D;b.V={k:Draft202012Validator({'$schema':SCHEMA['$schema'],'$defs':D,'$ref':'#/$defs/'+k},format_checker=FormatChecker()) for k in D}
b.REQS.update({'Q16','Q17','Q18','Q31'})
b.END_SCHEMAS.update({k:'BindingEnd' for k in ('LINK_EXTERNAL','UNLINK_EXTERNAL')})

def binding(lid,pid='PL01',kind='service_listing',target='fixture-target'):
 return {'lesson_id':lid,'target':{'platform_id':pid,'object_kind':kind,'external_id':target}}
def key_of(x):return (x['platform_id'],x['target']['type'],x['target']['id'])
def target_key(bind):t=bind['target'];return (t['platform_id'],t['object_kind'],t['external_id'])
def records(c,aid,definition):return [r for r in c.execute("SELECT * FROM operations WHERE account_id=? AND type='START' AND json_extract(operation,'$.definition_id')=? ORDER BY id",(aid,definition))]
def find_binding(c,aid,bind):
 r=b.lesson(c,aid,bind['lesson_id']);ap=b.load(r['applied']) or [];hits=[x for x in ap if key_of(x)==target_key(bind)];b.require(len(hits)<=1,'ambiguous binding');return r,ap,hits[0] if hits else None

def anchor_identity(c,aid,anchor):
 e=b.owned(c,aid,anchor,'END');s=b.owned(c,aid,b.load(e['record_refs'])[0],'START');d=b.op(s)['definition_id'];r=b.load(e['result']);b.require(r['outcome']=='CONFIRMED','unconfirmed anchor')
 if d=='LINK_EXTERNAL':return b.inp(s)['verified_external_account'],b.inp(s)['binding']
 if d=='VERIFY_EXTERNAL':s=b.owned(c,aid,b.inp(s)['original_start_id'],'START');d=b.op(s)['definition_id']
 b.require(d=='EXECUTE_EXTERNAL','anchor definition');item=b.item_for_start(c,s);b.require(r['data'].get('external_target_id'),'anchor missing target');return item['verified_external_account'],binding(item['goal']['lesson_id'],item['goal']['platform_id'],item['goal']['object_kind'],r['data']['external_target_id'])

def proof_binding(bind,identity,proof):
 # Trusted fixture resolved by adapter, not an API request field.
 b.require(proof.get('binding')==bind and proof.get('identity')==identity and proof.get('owns') is True and proof.get('method')=='independent_readback','ownership proof')
def link(c,aid,bind,identity,proof,key,q='Q16'):
 b.valid('Binding',bind);req,fresh=b.request(c,aid,q,bind,key)
 if not fresh:
  st=b.start_for(c,aid,req,'LINK_EXTERNAL');b.require(st and b.end_for(c,st['id']),'unresolved link');return b.end_for(c,st['id'])['id']
 proof_binding(bind,identity,proof);r,ap,existing=find_binding(c,aid,bind);b.require(not existing,'existing binding; explicit unlink first')
 b.require(c.execute('SELECT 1 FROM platforms WHERE id=? AND is_supported=1',(bind['target']['platform_id'],)).fetchone(),'unsupported platform')
 # The candidate does not share one external object across local lessons/owners.
 for l in c.execute('SELECT * FROM lessons WHERE retired_at IS NULL'):
  for x in b.load(l['applied']) or []:
   if key_of(x)==target_key(bind):
    other,_=anchor_identity(c,l['account_id'],x['record_id']);b.require(other!=identity,'already bound external object')
 st=b.add(c,aid,'START','LINK_EXTERNAL',{'binding':bind,'verified_external_account':identity},[req]);e=b.add(c,aid,'END',refs=[st],res=b.result(data={'binding':bind},evidence=[{'kind':'independent_readback','ref':proof['ref'],'observed_at':proof['observed_at']}]))
 t=bind['target'];ap.append({'platform_id':t['platform_id'],'target':{'type':t['object_kind'],'id':t['external_id']},'record_id':e,'content':None});b.valid('Applied',ap);c.execute('UPDATE lessons SET applied=?,updated_at=? WHERE id=?',(b.dump(ap),b.now(),r['id']));return e

def has_conflict(c,start_id):
 return any(b.load(e['result'])['data'].get('conflict') for e in b.verification_ends(c,start_id))

def unlink(c,aid,bind,key):
 b.valid('Binding',bind);req,fresh=b.request(c,aid,'Q17',bind,key)
 if not fresh:
  st=b.start_for(c,aid,req,'UNLINK_EXTERNAL');b.require(st and b.end_for(c,st['id']),'unresolved unlink');return b.load(b.end_for(c,st['id'])['result'])
 r,ap,x=find_binding(c,aid,bind);b.require(x,'binding absent');identity,_=anchor_identity(c,aid,x['record_id'])
 # Block removal when matching creation scope remains unresolved; conservative per platform/account/lesson.
 for st in b.execution_starts(c):
  it=b.item_for_start(c,st)
  if st['account_id']==aid and it['goal']['lesson_id']==r['id'] and it['goal']['platform_id']==bind['target']['platform_id'] and it['verified_external_account']==identity:b.require(b.resolution(c,st['id'])!='UNRESOLVED' and not has_conflict(c,st['id']),'unresolved external effect')
 st=b.add(c,aid,'START','UNLINK_EXTERNAL',{'binding':bind,'anchor_id':x['record_id']},[req,x['record_id']]);ap.remove(x);retire=not ap and r['draft'] is None and r['latest'] is None;ts=b.now()
 if retire:c.execute('UPDATE lessons SET retired_at=?,updated_at=? WHERE id=?',(ts,ts,r['id']))
 else:c.execute('UPDATE lessons SET applied=?,updated_at=? WHERE id=?',(b.dump(ap) if ap else None,ts,r['id']))
 res=b.result(data={'binding':bind,'anchor_id':x['record_id'],'retired':retire});b.add(c,aid,'END',refs=[st],res=res);return res

def read_binding(c,aid,bind,identity,proof):
 r,ap,x=find_binding(c,aid,bind);b.require(x,'binding absent');expected,exact=anchor_identity(c,aid,x['record_id']);b.require(expected==identity and exact==bind,'different external identity or binding');proof_binding(bind,identity,proof);return x['record_id']
def reflect(c,aid,eid):
 e=b.owned(c,aid,eid,'END');st=b.owned(c,aid,b.load(e['record_refs'])[0],'START');d=b.op(st)['definition_id'];original=st if d=='EXECUTE_EXTERNAL' else b.owned(c,aid,b.inp(st)['original_start_id'],'START');it=b.item_for_start(c,original);r=b.load(e['result']);target=r['data'].get('external_target_id');b.require(target,'no target');bind=binding(it['goal']['lesson_id'],it['goal']['platform_id'],it['goal']['object_kind'],target);_,_,current=find_binding(c,aid,bind)
 # A link/unlink after original admission prevents late results from reviving an old relation.
 for d in ('LINK_EXTERNAL','UNLINK_EXTERNAL'):
  for change in records(c,aid,d):
   end=b.end_for(c,change['id']);b.require(not(change['id']>original['id'] and b.inp(change)['binding']==bind and end and b.load(end['result'])['outcome']=='CONFIRMED'),'intervening relation change')
 if current:
  identity,exact=anchor_identity(c,aid,current['record_id']);b.require(identity==it['verified_external_account'] and exact==bind,'different external identity')
 for lr in c.execute('SELECT * FROM lessons WHERE retired_at IS NULL'):
  if lr['id']==it['goal']['lesson_id']:continue
  for x in b.load(lr['applied']) or []:
   if key_of(x)==target_key(bind):
    other,_=anchor_identity(c,lr['account_id'],x['record_id']);b.require(other!=it['verified_external_account'],'external target already bound')
 return b.reflect(c,aid,eid)

def unmapped_finish(c,aid,st_id,res,proofs):
 st=b.owned(c,aid,st_id,'START');verify=b.op(st)['definition_id']=='VERIFY_EXTERNAL';original=b.owned(c,aid,b.inp(st)['original_start_id'],'START') if verify else st;item=b.item_for_start(c,original);p=b.profile(c,item);b.valid('VerificationEnd' if verify else 'ExecutionEnd',res)
 clean=copy.deepcopy(res);data=clean['data'];extras=data.pop('unmapped_facts',[]);fields=D[f'P{p[-1]}_Values']['properties'];seen={x['field'] for x in data.get('confirmed_facts',[])}
 for f in extras:
  path=f['field'];b.require(path.startswith('values.') and path[7:] in fields and path not in seen,'unmapped field wrong profile/duplicate');seen.add(path)
  val=Draft202012Validator({'$schema':SCHEMA['$schema'],'$defs':D,**fields[path[7:]]},format_checker=FormatChecker());b.require(not val.is_valid(f['value']),'not outside input domain')
  proof_fact={k:v for k,v in f.items() if k!='reason'};b.require(all(x in proofs and any(e['ref']==x for e in clean['evidence']) for x in f['evidence_refs']) and any(proofs[x]['kind']=='independent_readback' and proofs[x]['attempt_id']==original['id'] and proofs[x]['scope']==b.scope(item) and proofs[x]['profile_ref']==item['profile_ref'] and proofs[x]['external_target_id']==data.get('external_target_id') and proof_fact in proofs[x]['facts'] for x in f['evidence_refs']),'unmapped fact proof')
 b.guard_result(c,st,clean,proofs,verify);return b.add(c,aid,'END',refs=[st_id],res=res)

def conflicting_finish(c,aid,verify_id,res,proofs):
 # In this fixture only a late positive effect after NO_EFFECT is implemented.
 # It must be recorded, not discarded or treated as a new current binding.
 st=b.owned(c,aid,verify_id,'START');b.require(b.op(st)['definition_id']=='VERIFY_EXTERNAL','verify required');original=b.owned(c,aid,b.inp(st)['original_start_id'],'START');prior=b.resolution(c,original['id']);b.valid('VerificationEnd',res);b.require(prior=='NO_EFFECT' and res['outcome']=='CONFIRMED' and res['data']['resolution']=='CONFIRMED' and res['data']['original_start_id']==original['id'],'conflict variant not supported')
 item=b.item_for_start(c,original);p=b.profile(c,item);as_exec=copy.deepcopy(res);as_exec['data'].pop('original_start_id');as_exec['data'].pop('resolution');as_exec['data']['goal_kind']=p[2];b.guard_result(c,original,as_exec,proofs,False)
 out=copy.deepcopy(res);out['outcome']='UNKNOWN';out['data']['resolution']='UNRESOLVED';out['data']['conflict']={'prior_resolution':prior,'observed_resolution':'CONFIRMED'};out['errors'].append({'code':'CONTRADICTORY_EFFECT','message':'late verified effect conflicts with prior absence'});return b.add(c,aid,'END',refs=[verify_id],res=out)
def protected_claim(c,aid,ae,index,identity):
 item=b.accepted_item(c,aid,ae,index)
 for st in b.execution_starts(c):
  if b.scope(b.item_for_start(c,st))!=b.scope(item):continue
  b.require(not has_conflict(c,st['id']),'unresolved contradictory proof')
 return b.claim(c,aid,ae,index,identity)

def setup(path):
 c=b.connect(path);c.executescript((P/'schema_sqlite.sql').read_text());ts=b.now();c.executemany('INSERT INTO platforms VALUES(?,?,?,?,?,?)',[(p,p,1,'https://example.invalid',ts,ts) for p in b.CAT]);
 with b.Tx(c):
  aid=b.account(c,'fixture-google-a');bid=b.account(c,'fixture-google-b');lid=b.save(c,aid,'Q11',{'content':{'profile':{},'lesson':{'title':'A'}}},'lesson')['data']['receipt']['lesson_id'];b.add_material(c,aid,lid,b.MAT);other=b.save(c,bid,'Q11',{'content':{'profile':{},'lesson':{'title':'B'}}},'lesson')['data']['receipt']['lesson_id'];b.add_material(c,bid,other,b.MAT)
 return c,aid,bid,lid,other
def accepted(c,aid,lid,slot,p=0):
 it=b.fixture_items(lid)[p];it['creation_scope']=slot;ap=b.approve(c,aid,[it],slot+'-approval');return b.accept(c,aid,[it['goal']],[{'approval_record_id':ap,'item_index':0}],slot+'-accept')
def verified(bind,identity='fixture-user'):return dict(binding=bind,identity=identity,owns=True,method='independent_readback',ref='fixture-binding-proof',observed_at='2026-12-08T00:00:00Z')

def child(path,aid,ae,mode):
 c=b.connect(path);c.execute('BEGIN IMMEDIATE');st,fresh=protected_claim(c,aid,ae,0,'fixture-user')
 if mode=='before_commit':os._exit(31)
 c.execute('COMMIT')
 if mode=='after_commit':os._exit(32)
 # Simulated external call marker written to a separate local file after commit.
 with open(path+'.sent','a') as f:f.write(str(st)+'\n');f.flush();os.fsync(f.fileno())
 os._exit(33)

def run(path):
 c,a,z,l,other=setup(path);checks=[]
 def tr(fn):
  with b.Tx(c):return fn()
 def deny(fn):
  try:fn();return False
  except (b.Reject,ValidationError,sqlite3.IntegrityError):return True
 def test(name,fn):
  try:checks.append({'id':name,'passed':bool(fn())})
  except Exception as e:checks.append({'id':name,'passed':False,'error':repr(e)})
 def spawn(ae,mode,code):return subprocess.run([sys.executable,__file__,'child',path,str(a),str(ae),mode],capture_output=True,timeout=15).returncode==code
 ae=tr(lambda:accepted(c,a,l,'before'))
 test('R01_process_exit_before_commit_rolls_back',lambda:spawn(ae,'before_commit',31) and not any(b.inp(s)['acceptance_end_id']==ae for s in b.execution_starts(c)))
 test('R02_before_commit_safe_new_claim',lambda:tr(lambda:protected_claim(c,a,ae,0,'fixture-user'))[1])
 ae2=tr(lambda:accepted(c,a,l,'after'))
 test('R03_process_exit_after_commit_persists_START',lambda:spawn(ae2,'after_commit',32) and len([s for s in b.execution_starts(c) if b.inp(s)['acceptance_end_id']==ae2])==1)
 s2=next(s['id'] for s in b.execution_starts(c) if b.inp(s)['acceptance_end_id']==ae2)
 test('R04_restart_no_dispatch_for_existing_START',lambda:tr(lambda:protected_claim(c,a,ae2,0,'fixture-user'))==(s2,False) and b.resolution(c,s2)=='UNRESOLVED')
 ae3=tr(lambda:accepted(c,a,l,'sent'))
 test('R05_simulated_send_then_process_exit',lambda:spawn(ae3,'after_send',33) and pathlib.Path(path+'.sent').exists())
 s3=int(pathlib.Path(path+'.sent').read_text().strip());test('R06_send_without_END_no_redispatch',lambda:tr(lambda:protected_claim(c,a,ae3,0,'fixture-user'))==(s3,False) and b.resolution(c,s3)=='UNRESOLVED')
 # Existing registration and deliberate unlink/relink, same native target ID.
 ae4=tr(lambda:accepted(c,a,l,'bind-create'));s4=tr(lambda:protected_claim(c,a,ae4,0,'fixture-user'))[0];rs,ps=b.fixture_proof(c,s4,'values.title','정상 확인 음악 레슨 제목',target='fixture-target');e4=tr(lambda:b.finish(c,a,s4,rs,ps));bind=binding(l)
 test('R07_first_confirmed_binding',lambda:tr(lambda:reflect(c,a,e4))['outcome']=='CONFIRMED')
 test('R08_same_identity_reauth_keeps_anchor',lambda:read_binding(c,a,bind,'fixture-user',verified(bind))==e4)
 test('R09_changed_identity_blocks_old_binding',lambda:deny(lambda:read_binding(c,a,bind,'different',verified(bind,'different'))))
 test('R10_no_automatic_rebind',lambda:deny(lambda:tr(lambda:link(c,a,bind,'different',verified(bind,'different'),'implicit'))))
 # Resolve unrelated same-lesson claims for the unlink guard without assuming absence from no END.
 for s in list(b.execution_starts(c)):
  if s['id']==s4:continue
  vs=tr(lambda s=s:b.verify_start(c,a,s['id'],'resolve-'+str(s['id'])));r,p=b.fixture_proof(c,s['id'],absence=True);tr(lambda:b.finish(c,a,vs,r,p))
 test('R11_explicit_unlink',lambda:tr(lambda:unlink(c,a,bind,'unlink'))['outcome']=='CONFIRMED' and b.lesson(c,a,l)['applied'] is None)
 test('R12_late_old_reflect_no_resurrection',lambda:deny(lambda:tr(lambda:reflect(c,a,e4))) and b.lesson(c,a,l)['applied'] is None)
 test('R13_relink_wrong_proof',lambda:deny(lambda:tr(lambda:link(c,a,bind,'different',verified(bind),'wrong-link','Q18'))))
 new=tr(lambda:link(c,a,bind,'different',verified(bind,'different'),'relink','Q18'))
 test('R14_new_identity_new_anchor',lambda:new!=e4 and read_binding(c,a,bind,'different',verified(bind,'different'))==new)
 test('R15_old_identity_no_access',lambda:deny(lambda:read_binding(c,a,bind,'fixture-user',verified(bind))))
 test('R16_old_result_no_overwrite_new_binding',lambda:deny(lambda:tr(lambda:reflect(c,a,e4))) and b.load(b.lesson(c,a,l)['applied'])[0]['record_id']==new)
 test('R17_link_replay_no_duplicate',lambda:tr(lambda:link(c,a,bind,'different',verified(bind,'different'),'relink','Q18'))==new and len(b.load(b.lesson(c,a,l)['applied']))==1)
 test('R18_other_owner_reference_rejected',lambda:deny(lambda:anchor_identity(c,z,new)))
 test('R19_duplicate_external_target_binding_rejected',lambda:deny(lambda:tr(lambda:link(c,z,binding(other),'different',verified(binding(other),'different'),'duplicate'))))
 # Short native title is real observation, not valid submission input. Retain proof; no auto mapping.
 ae5=tr(lambda:accepted(c,a,l,'native'));s5=tr(lambda:protected_claim(c,a,ae5,0,'fixture-user'))[0];r5,p5=b.fixture_proof(c,s5,'values.title','짧음',target='native-target');r5['data']['unmapped_facts']=[r5['data'].pop('confirmed_facts')[0]|{'reason':'OUTSIDE_INPUT_DOMAIN'}]
 test('R20_unmapped_forged_proof_rejected',lambda:deny(lambda:tr(lambda:unmapped_finish(c,a,s5,r5,{}))))
 e5=tr(lambda:unmapped_finish(c,a,s5,r5,p5));test('R21_outside_input_domain_retained',lambda:b.load(b.row(c,e5)['result'])['data']['unmapped_facts'][0]['value']=='짧음' and b.resolution(c,s5)=='CONFIRMED')
 test('R22_unmapped_not_auto_applied',lambda:tr(lambda:reflect(c,a,e5))['outcome']=='CONFIRMED' and next(x for x in b.load(b.lesson(c,a,l)['applied']) if x['target']['id']=='native-target')['content'] is None)
 ae6=tr(lambda:accepted(c,a,l,'conflict',1));s6=tr(lambda:protected_claim(c,a,ae6,0,'fixture-user'))[0];v6=tr(lambda:b.verify_start(c,a,s6,'absent'));r6,p6=b.fixture_proof(c,s6,absence=True);tr(lambda:b.finish(c,a,v6,r6,p6));v7=tr(lambda:b.verify_start(c,a,s6,'late'));r7,p7=b.fixture_proof(c,s6,'values.category','midi_mock',target='late-target');r7['data'].update(original_start_id=s6,resolution='CONFIRMED');r7['data'].pop('goal_kind')
 test('R23_conflicting_proof_must_be_exact',lambda:deny(lambda:tr(lambda:conflicting_finish(c,a,v7,r7,{}))))
 e7=tr(lambda:conflicting_finish(c,a,v7,r7,p7));test('R24_conflict_retained_prior_fact_unchanged',lambda:b.resolution(c,s6)=='NO_EFFECT' and b.load(b.row(c,e7)['result'])['data']['conflict']['observed_resolution']=='CONFIRMED')
 ae7=tr(lambda:accepted(c,z,other,'conflict',1));test('R25_conflict_blocks_new_effect_cross_owner',lambda:deny(lambda:tr(lambda:protected_claim(c,z,ae7,0,'fixture-user'))))
 c.close();c=b.connect(path);test('R26_conflict_survives_restart',lambda:deny(lambda:tr(lambda:protected_claim(c,z,ae7,0,'fixture-user'))))
 
 # A target ID scoped to another verified external account is not the same external object.
 other_bind=binding(other);other_anchor=tr(lambda:link(c,z,other_bind,'third-user',verified(other_bind,'third-user'),'distinct-identity'))
 test('R29_native_id_scoped_by_verified_account',lambda:read_binding(c,z,other_bind,'third-user',verified(other_bind,'third-user'))==other_anchor)
 # Rebind after unlink to the same account still creates a new relationship lifetime.
 test('R30_unlink_replay',lambda:tr(lambda:unlink(c,a,bind,'unlink'))['outcome']=='CONFIRMED' and b.load(b.lesson(c,a,l)['applied'])[0]['record_id']==new)
 tr(lambda:unlink(c,a,bind,'unlink-new'));same=tr(lambda:link(c,a,bind,'fixture-user',verified(bind),'same-account-relink','Q18'))
 test('R31_same_account_relink_new_anchor',lambda:same!=e4 and read_binding(c,a,bind,'fixture-user',verified(bind))==same and deny(lambda:tr(lambda:reflect(c,a,e4))))
 # A distinct goal that unexpectedly resolves to the same native object must not bind two lessons.
 ae8=tr(lambda:accepted(c,z,other,'duplicate-observed'));s8=tr(lambda:protected_claim(c,z,ae8,0,'fixture-user'))[0];r8,p8=b.fixture_proof(c,s8,target='fixture-target');e8=tr(lambda:b.finish(c,z,s8,r8,p8))
 test('R32_confirmed_duplicate_external_result_no_second_binding',lambda:deny(lambda:tr(lambda:reflect(c,z,e8))) and b.resolution(c,s8)=='CONFIRMED')
 test('R27_29_columns_unchanged',lambda:sum(len(c.execute('PRAGMA table_info('+t+')').fetchall()) for t in ('accounts','lessons','platforms','operations'))==29)
 test('R28_integrity',lambda:not c.execute('PRAGMA foreign_key_check').fetchall());c.close();return checks
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='child':child(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
 n=int(sys.argv[1]) if len(sys.argv)>1 else 1;runs=[]
 for i in range(n):
  with tempfile.TemporaryDirectory() as td:runs.append(run(str(pathlib.Path(td)/'db.sqlite')))
 out={'engine':sqlite3.sqlite_version,'runs':n,'tests_per_run':len(runs[0]),'passed':sum(x['passed'] for r in runs for x in r),'total':sum(len(r) for r in runs),'first_run':runs[0],'failures':[{'run':i+1,**x} for i,r in enumerate(runs) for x in r if not x['passed']]};print(json.dumps(out,ensure_ascii=False,indent=2));sys.exit(bool(out['failures']))
