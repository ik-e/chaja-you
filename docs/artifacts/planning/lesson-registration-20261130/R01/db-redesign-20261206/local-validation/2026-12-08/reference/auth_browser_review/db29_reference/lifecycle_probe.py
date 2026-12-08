"""DB29 v06 reference: lifecycle/retention and selected durable I/O.
No live auth, no actual external execution, no business-data physical purge.
Run on disposable SQLite only. v04/v05 files preserved for independent regression.
"""
import copy, datetime as dt, hashlib, json, pathlib, sqlite3, sys, tempfile
import recovery_probe as r
import integrated_probe as b
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
P=pathlib.Path(__file__).parent
S=copy.deepcopy(r.SCHEMA);D=S['$defs'];ref=r.ref;obj=r.obj;en=r.enum;arr=r.arr
ID=ref('Id');STR={'type':'string','minLength':1};TIME={'type':'string','format':'date-time'};BOOL={'type':'boolean'};NULL={'type':'null'}
def nullable(x):return {'anyOf':[x,NULL]}
def result_schema(data,required=None):
 return obj({**D['ResultFrame']['properties'],'data':obj(data,required)})
# Transport QxxInput stays intact. Persist only semantic fingerprint + target for saves.
D['NewSaveRecord']=obj({'payload_digest':ref('Digest')})
D['ExistingSaveRecord']=obj({'lesson_id':ID,'payload_digest':ref('Digest')})
for e in D['OperationEnvelope']['oneOf']:
 k=e['properties']['definition_id']['enum'][0]
 if k in ('Q10','Q11','Q14','Q15'):e['properties']['input']=ref('NewSaveRecord' if k in ('Q10','Q11') else 'ExistingSaveRecord')
# A historical v04 full-content REQUEST requires migration/read compatibility, not silent rewrite.
D['ConnectionLocation']=en('LOCAL','REMOTE',None)
D['ConnectionStart']=obj({'platform_id':ref('PlatformId'),'verified_external_account':STR})
D['ConnectionEnd']=result_schema({'platform_id':ref('PlatformId'),'connected':BOOL,'auth_location':ref('ConnectionLocation'),'access_blocked':nullable(BOOL),'disposal':en('NOT_REQUIRED','CONFIRMED','PENDING','UNKNOWN')})
D['DisconnectStart']=obj({'platform_id':ref('PlatformId'),'previous_location':ref('ConnectionLocation'),'connection_record_id':ID})
D['RetireLessonStart']=obj({'lesson_id':ID})
D['RetireLessonEnd']=result_schema({'lesson_id':ID,'retired':BOOL,'affected_acceptance_ids':arr(ID),'open_attempt_ids':arr(ID)})
D['RetireAccountStart']=obj({'reauth_ref':STR})
D['RetireAccountEnd']=result_schema({'account_id':ID,'retired':BOOL,'affected_lesson_ids':arr(ID),'affected_acceptance_ids':arr(ID),'open_attempt_ids':arr(ID),'access_blocked':nullable(BOOL),'cleanup':en('NOT_REQUIRED','CONFIRMED','PENDING','UNKNOWN')})
D['AuthScope']={'oneOf':[
 obj({'kind':en('ACCESS'),'platform_id':ref('PlatformId'),'purpose':STR,'verified_external_account':STR,'connection_record_id':ID,'environment':en('LOCAL','REMOTE'),'valid_until':TIME}),
 obj({'kind':en('RETAIN'),'platform_id':ref('PlatformId'),'purpose':STR,'verified_external_account':STR,'connection_record_id':ID,'location':en('LOCAL','REMOTE'),'valid_until':TIME}),
 obj({'kind':en('TRANSFER'),'platform_id':ref('PlatformId'),'purpose':STR,'verified_external_account':STR,'connection_record_id':ID,'from_location':en('LOCAL','REMOTE'),'to_location':en('LOCAL','REMOTE'),'valid_until':TIME})]}
D['AuthDecisionRecord']=obj({'condition_ref':STR,'decision':ref('Decision'),'scope':ref('AuthScope')})
D['AuthDecisionEnd']=result_schema({'decision_record_id':ID,'decision':ref('Decision'),'accepted':BOOL})
D['AuthTerminationStart']=obj({'platform_id':ref('PlatformId'),'decision_record_ids':arr(ID,1)})
D['AuthTerminationEnd']=result_schema({'platform_id':ref('PlatformId'),'decision_record_ids':arr(ID,1),'access_blocked':nullable(BOOL),'disposal':en('NOT_REQUIRED','CONFIRMED','PENDING','UNKNOWN')})
D['PreserveAuthStart']=obj({'platform_id':ref('PlatformId'),'decision_record_id':ID,'location':en('LOCAL','REMOTE')})
D['PreserveAuthEnd']=result_schema({'platform_id':ref('PlatformId'),'location':en('LOCAL','REMOTE'),'preserved':BOOL})
D['ConfirmDisposalStart']=obj({'disconnect_end_id':ID,'connection_record_id':ID})
D['ConfirmDisposalEnd']=result_schema({'disconnect_end_id':ID,'disposal':en('CONFIRMED','UNKNOWN')})
D['MaterialCleanupTarget']=obj({'lesson_id':ID,'material_id':ID})
D['CleanupEvaluationEnd']=result_schema({'target':ref('MaterialCleanupTarget'),'eligibility':en('HOLD','PROTECTED','ELIGIBLE','UNKNOWN'),'protected_by':arr(STR),'actual_disposal':en('NOT_ATTEMPTED','CONFIRMED','UNKNOWN')})
for e in D['OperationEnvelope']['oneOf']:
 if e['properties']['definition_id']['enum'][0] in ('Q24','Q25','Q26'):e['properties']['input']=ref('AuthDecisionRecord')
new_defs={'CONNECT_PLATFORM':'ConnectionStart','DISCONNECT_PLATFORM':'DisconnectStart','RETIRE_LESSON':'RetireLessonStart','RETIRE_ACCOUNT':'RetireAccountStart','ACCEPT_AUTH_DECISION':None,'TERMINATE_AUTHORITY':'AuthTerminationStart','CONFIRM_AUTH_PRESERVATION':'PreserveAuthStart','EVALUATE_MATERIAL_CLEANUP':'MaterialCleanupTarget','CONFIRM_AUTH_DISPOSAL':'ConfirmDisposalStart'}
for k,v in new_defs.items():D['OperationEnvelope']['oneOf'].append(obj({'definition_id':en(k),'input':ref(v) if v else obj({})}))
Draft202012Validator.check_schema(S)
b.S=S;b.D=D;b.V={k:Draft202012Validator({'$schema':S['$schema'],'$defs':D,'$ref':'#/$defs/'+k},format_checker=FormatChecker()) for k in D}
b.REQS.update({'Q07','Q08','Q09','Q20','Q23','Q24','Q25','Q26'})
b.END_SCHEMAS.update(dict(zip(new_defs,['ConnectionEnd','ConnectionEnd','RetireLessonEnd','RetireAccountEnd','AuthDecisionEnd','AuthTerminationEnd','PreserveAuthEnd','CleanupEvaluationEnd','ConfirmDisposalEnd'])))

def save(c,aid,q,values,key):
 b.require(q in ('Q10','Q11','Q14','Q15','Q19'),'save route');b.valid(q+'Input',values)
 # Canonical JSON after typed validation; digest is comparison data, not copy revision.
 stored=values if q=='Q19' else {'payload_digest':hashlib.sha256(b.dump({'definition_id':q,'input':values}).encode('utf-8')).hexdigest(),**({'lesson_id':values['lesson_id']} if 'lesson_id'in values else {})}
 req,fresh=b.request(c,aid,q,stored,key);kind='DELETE_DRAFT' if q=='Q19' else 'SAVE_LESSON'
 if not fresh:
  st=b.start_for(c,aid,req,kind);b.require(st and b.end_for(c,st['id']),'unresolved save');return b.load(b.end_for(c,st['id'])['result'])
 st=b.add(c,aid,'START',kind,{},[req]);copy_kind='DRAFT' if q in ('Q10','Q14','Q19') else 'LATEST';ts=b.now();retired=False
 if q in ('Q10','Q11'):
  b.check_content(values['content'],[]);lid=c.execute(f'INSERT INTO lessons(account_id,{copy_kind.lower()},created_at,updated_at) VALUES(?,?,?,?)',(aid,b.dump(values['content']),ts,ts)).lastrowid
 else:
  lid=values['lesson_id'];rr=active_lesson(c,aid,lid)
  if q=='Q19':
   b.require(rr['draft'] is not None,'no draft');retired=rr['latest'] is None and rr['applied'] is None
   c.execute('UPDATE lessons SET '+('retired_at=?,updated_at=?' if retired else 'draft=NULL,updated_at=?')+' WHERE id=?',(ts,ts,lid) if retired else (ts,lid))
  else:b.check_content(values['content'],b.load(rr['materials']));c.execute(f'UPDATE lessons SET {copy_kind.lower()}=?,updated_at=? WHERE id=?',(b.dump(values['content']),ts,lid))
 res=b.result(data={'receipt':{'lesson_id':lid,'copy':copy_kind,'retired':retired}});b.add(c,aid,'END',refs=[st],res=res);return res

def active_lesson(c,aid,lid):b.active(c,aid);return b.lesson(c,aid,lid)
def settings(c,aid):
 a=c.execute('SELECT * FROM accounts WHERE id=?',(aid,)).fetchone();b.require(a,'unknown account');s=b.load(a['settings']);b.valid('Settings',s);return s
def set_settings(c,aid,s):b.valid('Settings',s);c.execute('UPDATE accounts SET settings=?,updated_at=? WHERE id=?',(b.dump(s),b.now(),aid))
def replay(c,aid,req,definition):
 st=b.start_for(c,aid,req,definition);b.require(st and b.end_for(c,st['id']),'unresolved request');return b.load(b.end_for(c,st['id'])['result'])
def platform(c,p):b.require(c.execute('SELECT 1 FROM platforms WHERE id=? AND is_supported=1',(p,)).fetchone(),'unsupported platform')
def connection_anchor(c,aid,p):
 b.require(p in settings(c,aid)['connections'],'not connected');hits=[]
 for st in r.records(c,aid,'CONNECT_PLATFORM'):
  end=b.end_for(c,st['id'])
  if b.inp(st)['platform_id']==p and end and b.load(end['result'])['outcome']=='CONFIRMED':hits.append((end['id'],b.inp(st)['verified_external_account']))
 b.require(hits,'missing verified connection anchor');anchor,identity=max(hits)
 for st in r.records(c,aid,'DISCONNECT_PLATFORM'):
  end=b.end_for(c,st['id'])
  b.require(not(b.inp(st)['connection_record_id']==anchor and end and b.load(end['result'])['data']['connected'] is False),'connection ended')
 return anchor,identity

def pending_disposal(c,aid,p):
 pending=[]
 for st in r.records(c,aid,'DISCONNECT_PLATFORM'):
  end=b.end_for(c,st['id'])
  if b.inp(st)['platform_id']!=p or not end or b.load(end['result'])['data']['disposal'] not in ('UNKNOWN','PENDING'):continue
  resolved=False
  for verify in r.records(c,aid,'CONFIRM_AUTH_DISPOSAL'):
   ve=b.end_for(c,verify['id'])
   if b.inp(verify)['disconnect_end_id']==end['id'] and ve and b.load(ve['result'])['outcome']=='CONFIRMED':resolved=True
  if not resolved:pending.append(end['id'])
 return pending

def confirm_disposal(c,aid,p,eid,proof):
 e=b.owned(c,aid,eid,'END');st=b.owned(c,aid,b.load(e['record_refs'])[0],'START');b.require(b.op(st)['definition_id']=='DISCONNECT_PLATFORM' and b.inp(st)['platform_id']==p and eid in pending_disposal(c,aid,p),'wrong pending cleanup')
 old=b.inp(st);b.require(proof=={'account_id':aid,'platform_id':p,'connection_record_id':old['connection_record_id'],'location':old['previous_location'],'disposed':True},'exact disposal proof')
 vs=b.add(c,aid,'START','CONFIRM_AUTH_DISPOSAL',{'disconnect_end_id':eid,'connection_record_id':old['connection_record_id']},[eid]);out=b.result(data={'disconnect_end_id':eid,'disposal':'CONFIRMED'});b.add(c,aid,'END',refs=[vs],res=out);return out

def connect_platform(c,aid,p,key,proof):
 req,fresh=b.request(c,aid,'Q07',{'platform_id':p},key)
 if not fresh:return replay(c,aid,req,'CONNECT_PLATFORM')
 platform(c,p);b.require(proof.get('account_id')==aid and proof.get('platform_id')==p and proof.get('identity_verified') is True and isinstance(proof.get('verified_external_account'),str) and bool(proof['verified_external_account']),'exact trusted external identity check')
 s=settings(c,aid);b.require(p not in s['connections'],'already connected');b.require(not pending_disposal(c,aid,p),'prior auth disposal unconfirmed');st=b.add(c,aid,'START','CONNECT_PLATFORM',{'platform_id':p,'verified_external_account':proof['verified_external_account']},[req]);s['connections'][p]=None;set_settings(c,aid,s)
 out=b.result(data={'platform_id':p,'connected':True,'auth_location':None,'access_blocked':None,'disposal':'NOT_REQUIRED'});b.add(c,aid,'END',refs=[st],res=out);return out

def authority_decision(c,aid,q,condition,decision,key):
 # condition is the trusted server-presented exact scope, not arbitrary user fields.
 k={'Q24':'ACCESS','Q25':'RETAIN','Q26':'TRANSFER'}[q];b.valid('AuthScope',condition['scope']);b.require(condition['scope']['kind']==k and condition['account_id']==aid,'wrong condition');platform(c,condition['scope']['platform_id']);
 anchor,identity=connection_anchor(c,aid,condition['scope']['platform_id']);b.require(condition['scope']['connection_record_id']==anchor and condition['scope']['verified_external_account']==identity,'condition connection scope')
 if k=='TRANSFER':b.require(condition['scope']['from_location']!=condition['scope']['to_location'],'same environment')
 inp={'condition_ref':condition['ref'],'scope':condition['scope'],'decision':decision};req,fresh=b.request(c,aid,q,inp,key)
 if not fresh:return req
 st=b.add(c,aid,'START','ACCEPT_AUTH_DECISION',{},[req]);b.add(c,aid,'END',refs=[st],res=b.result(data={'decision_record_id':req,'decision':decision,'accepted':True}));return req

def valid_grant(c,aid,rid,kind,p,location=None,at='2026-12-08T00:00:00Z',purpose='fixture'):
 b.active(c,aid);rr=b.owned(c,aid,rid,'REQUEST');q={'ACCESS':'Q24','RETAIN':'Q25','TRANSFER':'Q26'}[kind];b.require(b.op(rr)['definition_id']==q,'wrong grant kind');v=b.inp(rr);s=v['scope'];st=b.start_for(c,aid,rid,'ACCEPT_AUTH_DECISION');end=b.end_for(c,st['id']) if st else None
 b.require(end and b.load(end['result'])['outcome']=='CONFIRMED' and v['decision']=='APPROVE' and s['platform_id']==p,'not accepted/approved grant');b.require(dt.datetime.fromisoformat(at)<dt.datetime.fromisoformat(s['valid_until']),'expired')
 anchor,identity=connection_anchor(c,aid,p);b.require(s['connection_record_id']==anchor and s['verified_external_account']==identity and s['purpose']==purpose,'wrong current connection or purpose')
 if location is not None:b.require(s.get('location')==location,'wrong location')
 for x in r.records(c,aid,'TERMINATE_AUTHORITY'):
  if rid in b.inp(x)['decision_record_ids']:
   # A termination begun with validated intent prevents new use, even when actual disposal is unknown.
   b.require(False,'grant termination pending or ended')
 return s

def preserve_auth(c,aid,p,rid,location,proof):
 b.active(c,aid);s=settings(c,aid);b.require(p in s['connections'],'not connected');scope=valid_grant(c,aid,rid,'RETAIN',p,location);b.require(proof=={'account_id':aid,'platform_id':p,'location':location,'preserved':True,'connection_record_id':scope['connection_record_id'],'verified_external_account':scope['verified_external_account']},'actual storage proof')
 old=s['connections'][p];b.require(old in (None,location),'explicit prior disposal or transfer required');st=b.add(c,aid,'START','CONFIRM_AUTH_PRESERVATION',{'platform_id':p,'decision_record_id':rid,'location':location},[rid]);s['connections'][p]=location;set_settings(c,aid,s);out=b.result(data={'platform_id':p,'location':location,'preserved':True});b.add(c,aid,'END',refs=[st],res=out);return out

def terminate(c,aid,p,ids,key,proof):
 b.require(bool(ids) and len(set(ids))==len(ids),'exact grant list');q={'platform_id':p,'approval_record_ids':ids};req,fresh=b.request(c,aid,'Q23',q,key)
 if not fresh:return replay(c,aid,req,'TERMINATE_AUTHORITY')
 anchor,identity=connection_anchor(c,aid,p)
 for rid in ids:
  rr=b.owned(c,aid,rid,'REQUEST');b.require(b.op(rr)['definition_id'] in ('Q24','Q25','Q26') and b.inp(rr)['scope']['platform_id']==p and b.inp(rr)['scope']['connection_record_id']==anchor and b.inp(rr)['scope']['verified_external_account']==identity,'wrong authority scope')
 b.require(proof.get('connection_record_id')==anchor and proof.get('decision_record_ids')==ids and proof.get('account_id')==aid and proof.get('platform_id')==p and proof.get('access_blocked') in (True,None) and proof.get('disposal') in ('CONFIRMED','UNKNOWN','PENDING'),'termination evidence')
 st=b.add(c,aid,'START','TERMINATE_AUTHORITY',{'platform_id':p,'decision_record_ids':ids},[req]+ids);s=settings(c,aid)
 if p in s['connections'] and proof['disposal']=='CONFIRMED':s['connections'][p]=None;set_settings(c,aid,s)
 out=b.result('CONFIRMED' if proof['access_blocked'] is True and proof['disposal']=='CONFIRMED' else 'UNKNOWN',{'platform_id':p,'decision_record_ids':ids,'access_blocked':proof['access_blocked'],'disposal':proof['disposal']});b.add(c,aid,'END',refs=[st],res=out);return out

def disconnect(c,aid,p,key,proof):
 req,fresh=b.request(c,aid,'Q08',{'platform_id':p},key)
 if not fresh:return replay(c,aid,req,'DISCONNECT_PLATFORM')
 s=settings(c,aid);b.require(p in s['connections'],'not connected');old=s['connections'][p];anchor,identity=connection_anchor(c,aid,p);b.require(proof.get('connection_record_id')==anchor and proof.get('account_id')==aid and proof.get('platform_id')==p and proof.get('access_blocked') is True and proof.get('all_authority_terminated') is True and proof.get('disposal') in ('CONFIRMED','UNKNOWN','PENDING','NOT_REQUIRED'),'exact access cutoff proof');b.require(old is None or proof['disposal']!='NOT_REQUIRED','stored auth needs disposition')
 st=b.add(c,aid,'START','DISCONNECT_PLATFORM',{'platform_id':p,'previous_location':old,'connection_record_id':anchor},[req,anchor]);del s['connections'][p];set_settings(c,aid,s);out=b.result(data={'platform_id':p,'connected':False,'auth_location':None,'access_blocked':True,'disposal':proof['disposal']});b.add(c,aid,'END',refs=[st],res=out);return out

def impact(c,aid,lid=None):
 accepted=[];opened=[]
 for st in r.records(c,aid,'ACCEPT_EXTERNAL'):
  e=b.end_for(c,st['id'])
  if not e or b.load(e['result'])['outcome']!='CONFIRMED':continue
  refs=b.load(e['result'])['data']['accepted']['accepted_items']
  if any(lid is None or b.approval_item(c,aid,x)['goal']['lesson_id']==lid for x in refs):accepted.append(e['id'])
 for st in b.execution_starts(c):
  if st['account_id']==aid and (lid is None or b.item_for_start(c,st)['goal']['lesson_id']==lid) and (b.resolution(c,st['id'])=='UNRESOLVED' or r.has_conflict(c,st['id'])):opened.append(st['id'])
 return accepted,opened

def retire_lesson(c,aid,lid,key):
 req,fresh=b.request(c,aid,'Q20',{'lesson_id':lid},key)
 if not fresh:return replay(c,aid,req,'RETIRE_LESSON')
 active_lesson(c,aid,lid);ac,op=impact(c,aid,lid);st=b.add(c,aid,'START','RETIRE_LESSON',{'lesson_id':lid},[req]);ts=b.now();c.execute('UPDATE lessons SET retired_at=?,updated_at=? WHERE id=?',(ts,ts,lid));out=b.result(data={'lesson_id':lid,'retired':True,'affected_acceptance_ids':ac,'open_attempt_ids':op});b.add(c,aid,'END',refs=[st],res=out);return out

def retire_account(c,aid,key,proof):
 # Exact prior request can be queried only through a separately authorized recovery path.
 b.active(c,aid);a=c.execute('SELECT * FROM accounts WHERE id=?',(aid,)).fetchone();b.require(proof.get('google_sub')==a['google_sub'] and proof.get('account_id')==aid and proof.get('reauth_ref') and proof.get('access_blocked') is True and proof.get('cleanup') in ('CONFIRMED','PENDING','UNKNOWN','NOT_REQUIRED'),'reauth/block proof')
 req,_=b.request(c,aid,'Q09',{'confirm':True},key);ac,op=impact(c,aid);ls=[x['id'] for x in c.execute('SELECT id FROM lessons WHERE account_id=?',(aid,))];st=b.add(c,aid,'START','RETIRE_ACCOUNT',{'reauth_ref':proof['reauth_ref']},[req]);ts=b.now();c.execute('UPDATE accounts SET retired_at=?,updated_at=? WHERE id=?',(ts,ts,aid));out=b.result(data={'account_id':aid,'retired':True,'affected_lesson_ids':ls,'affected_acceptance_ids':ac,'open_attempt_ids':op,'access_blocked':True,'cleanup':proof['cleanup']});b.add(c,aid,'END',refs=[st],res=out);return out

def material_gate(c,aid,lid,mid,policy=None):
 rr=b.lesson(c,aid,lid,True);ms=b.load(rr['materials']);b.require(any(m['id']==mid for m in ms),'material absent');reasons=[]
 for k in ('draft','latest'):
  if mid in set(b.material_ids(b.load(rr[k]))):reasons.append(k.upper())
 # Native applied asset identifiers are not equivalent to local material IDs. Until exact
 # resolver exists, retain on an applied media observation rather than guessing.
 for x in b.load(rr['applied']) or []:
  for f in x['content'] or []:
   if 'material_refs' in f['field'] or f['field']=='values.main_images':reasons.append('APPLIED_MEDIA:'+str(x['record_id']))
 for x in c.execute("SELECT * FROM operations WHERE account_id=? AND type='REQUEST' AND json_extract(operation,'$.definition_id')='Q27'",(aid,)):
  if any(i['goal']['lesson_id']==lid and mid in i['material_ids'] for i in b.inp(x).get('reviewed_goals',[])):reasons.append('APPROVAL:'+str(x['id']))
 if reasons:return 'PROTECTED',sorted(set(reasons))
 if policy is None or not policy.get('approved') or not policy.get('purpose_ended') or not policy.get('rights_checked') or not policy.get('retention_elapsed') or not policy.get('backup_checked') or not policy.get('new_refs_blocked'):return 'HOLD',[]
 if not policy.get('reference_scan_complete'):return 'UNKNOWN',[]
 return 'ELIGIBLE',[] # evaluation only; H04 physical execution remains HOLD

def evaluate_material(c,aid,lid,mid,policy=None):
 gate,refs=material_gate(c,aid,lid,mid,policy);st=b.add(c,aid,'START','EVALUATE_MATERIAL_CLEANUP',{'lesson_id':lid,'material_id':mid});out=b.result(data={'target':{'lesson_id':lid,'material_id':mid},'eligibility':gate,'protected_by':refs,'actual_disposal':'NOT_ATTEMPTED'});b.add(c,aid,'END',refs=[st],res=out);return out

def record_group_gate(c,aid,ids,policy=None):
 # Preview only; whole group deletion/redaction, legal erasure and backups remain HOLD.
 # The explicit graph plus typed record references in current implemented contracts.
 b.require(ids and len(set(ids))==len(ids),'invalid purge group');ids=set(ids);reasons=[]
 for i in ids:b.owned(c,aid,i)
 for rr in c.execute('SELECT * FROM operations WHERE account_id=?',(aid,)):
  if rr['id'] in ids:continue
  refs=set(b.load(rr['record_refs']))
  # For this implementation, every input/result reference to an operational record
  # must be included in record_refs or in the following typed reference paths.
  if rr['type']=='START':
   x=b.inp(rr);k=b.op(rr)['definition_id']
   for name in ('request_record_id','acceptance_end_id','original_start_id','observed_end_id','connection_record_id','disconnect_end_id','decision_record_id','anchor_id'):
    if name in x:refs.add(x[name])
   refs.update(x.get('decision_record_ids',[]));refs.update(i['approval_record_id'] for i in x.get('approved_items',[]))
  elif rr['type']=='REQUEST':
   x=b.inp(rr);refs.update(i['approval_record_id'] for i in x.get('approvals',[]));refs.update(x.get('approval_record_ids',[]));refs.update([x['scope']['connection_record_id']] if isinstance(x.get('scope'),dict) and 'connection_record_id' in x['scope'] else [])
  else:
   x=b.load(rr['result'])['data'];refs.update(i['approval_record_id'] for i in (x['accepted'].get('accepted_items',[]) if isinstance(x.get('accepted'),dict) else []))
   for name in ('anchor_id','decision_record_id','source_end_id','original_start_id','disconnect_end_id'):
    if name in x:refs.add(x[name])
   refs.update(x.get('decision_record_ids',[]));refs.update(x.get('affected_acceptance_ids',[]));refs.update(x.get('open_attempt_ids',[]))
  if ids&refs:reasons.append('RETAINED_RECORD:'+str(rr['id']))
 for l in c.execute('SELECT * FROM lessons WHERE account_id=?',(aid,)):
  for x in b.load(l['applied']) or []:
   if x['record_id'] in ids or any(f['record_id'] in ids for f in x['content'] or []):reasons.append('APPLIED:'+str(l['id']))
 # Settings stores only location, so the current confirmed connection anchor is a
 # required reference even though it is not physically included in settings.
 for platform_id in settings(c,aid)['connections']:
  try:anchor,_=connection_anchor(c,aid,platform_id)
  except b.Reject:return 'UNKNOWN',['CONNECTION_ANCHOR_UNRESOLVED']
  if anchor in ids:reasons.append('CURRENT_CONNECTION:'+str(anchor))
 for rr in c.execute("SELECT * FROM operations WHERE account_id=? AND type='REQUEST' AND json_extract(operation,'$.definition_id') IN ('Q24','Q25','Q26')",(aid,)):
  if rr['id'] not in ids:continue
  v=b.inp(rr);scope=v['scope'];q=scope['kind']
  try:valid_grant(c,aid,rr['id'],q,scope['platform_id'],scope.get('location'),purpose=scope['purpose'])
  except b.Reject:continue
  reasons.append('CURRENT_AUTHORITY:'+str(rr['id']))
 # Pending auth cleanup uses old connection and disposal record as minimum evidence.
 for p in b.CAT:
  for e in pending_disposal(c,aid,p):
   ee=b.row(c,e);ss=b.row(c,b.load(ee['record_refs'])[0]);needed={e,ss['id'],b.inp(ss)['connection_record_id']}
   if needed&ids:reasons.append('AUTH_CLEANUP_PENDING:'+str(e))
 # Unresolved attempts/contradiction retain full causal chain; acceptance without a start
 # also requires a verified abandonment/termination policy, not inferred from age.
 for st in r.records(c,aid,'ACCEPT_EXTERNAL'):
  e=b.end_for(c,st['id'])
  if not e:continue
  data=b.load(e['result']);items=data['data'].get('accepted',{}).get('accepted_items',[])
  for index,item in enumerate(items):
   attempts=[x for x in b.execution_starts(c) if x['account_id']==aid and b.inp(x)['acceptance_end_id']==e['id'] and b.inp(x)['item_index']==index]
   unresolved=not attempts or any(b.resolution(c,x['id'])=='UNRESOLVED' or r.has_conflict(c,x['id']) for x in attempts)
   # A confirmed create also protects the scope until a separately verified safe-release
   # contract exists; the current candidate intentionally cannot purge it by age.
   protected_confirmed=any(b.resolution(c,x['id'])=='CONFIRMED' for x in attempts)
   needed={st['id'],e['id'],item['approval_record_id'],*b.load(st['record_refs'])}
   for x in attempts:
    needed.add(x['id']);xe=b.end_for(c,x['id'])
    if xe:needed.add(xe['id'])
    for ve in b.verification_ends(c,x['id']):needed.update([ve['id'],*b.load(ve['record_refs'])])
   if (unresolved or protected_confirmed) and needed&ids:reasons.append(('OPEN_ACCEPTED_ITEM:' if unresolved else 'CONFIRMED_EFFECT_SCOPE:')+str(e['id'])+':'+str(index))
 if reasons:return 'PROTECTED',sorted(set(reasons))
 if not policy or not all(policy.get(k) is True for k in ('approved','purpose_ended','rights_checked','retention_elapsed','backup_checked','new_refs_blocked','idempotency_retention_ended')):return 'HOLD',[]
 if policy.get('reference_scan_complete') is not True:return 'UNKNOWN',[]
 return 'ELIGIBLE',[]

def run(path):
 c=b.connect(path);c.executescript((P/'schema_sqlite.sql').read_text());out=[]
 def tr(fn):
  with b.Tx(c):return fn()
 def deny(fn):
  try:fn();return False
  except (b.Reject,sqlite3.IntegrityError,ValidationError):return True
 def test(i,fn):
  try:out.append({'id':i,'passed':bool(fn())})
  except Exception as e:out.append({'id':i,'passed':False,'error':repr(e)})
 ts=b.now();c.executemany('INSERT INTO platforms VALUES(?,?,?,?,?,?)',[(p,p,1,'https://example.invalid',ts,ts) for p in b.CAT]);a=tr(lambda:b.account(c,'fixture-a'));z=tr(lambda:b.account(c,'fixture-z'));A={'profile':{},'lesson':{'title':'old private content'}};B={'profile':{},'lesson':{'title':'new content'}}
 receipt=tr(lambda:save(c,a,'Q11',{'content':A},'save'));lid=receipt['data']['receipt']['lesson_id'];other=tr(lambda:save(c,z,'Q11',{'content':B},'other'))['data']['receipt']['lesson_id'];tr(lambda:save(c,a,'Q15',{'lesson_id':lid,'content':B},'new'))
 test('L01_no_full_old_copy_in_operations',lambda:not c.execute("SELECT 1 FROM operations WHERE operation LIKE '%old private content%'").fetchone() and b.load(b.lesson(c,a,lid)['latest'])==B)
 test('L02_same_save_replay',lambda:tr(lambda:save(c,a,'Q11',{'content':A},'save'))==receipt and b.load(b.lesson(c,a,lid)['latest'])==B)
 test('L03_same_key_changed_input',lambda:deny(lambda:tr(lambda:save(c,a,'Q11',{'content':B},'save'))))
 test('L04_old_full_record_not_accepted_in_new_schema',lambda:deny(lambda:b.valid('OperationEnvelope',{'definition_id':'Q11','input':{'content':A}})))
 test('L05_foreign_save',lambda:deny(lambda:tr(lambda:save(c,z,'Q15',{'lesson_id':lid,'content':A},'foreign'))))
 test('L06_invalid_connection_proof',lambda:deny(lambda:tr(lambda:connect_platform(c,a,'PL01','bad',{'account_id':z,'platform_id':'PL01','identity_verified':True}))))
 proof={'account_id':a,'platform_id':'PL01','identity_verified':True,'verified_external_account':'fixture-user'};conn=tr(lambda:connect_platform(c,a,'PL01','conn',proof));test('L07_connection_without_retention',lambda:settings(c,a)=={'connections':{'PL01':None}} and conn['data']['auth_location'] is None)
 test('L08_connection_replay',lambda:tr(lambda:connect_platform(c,a,'PL01','conn',proof))==conn)
 def condition(kind,**extra):return {'ref':'condition-'+kind,'account_id':a,'scope':{'kind':kind,'platform_id':'PL01','purpose':'fixture','connection_record_id':connection_anchor(c,a,'PL01')[0],'verified_external_account':connection_anchor(c,a,'PL01')[1],'valid_until':'2027-01-01T00:00:00Z',**extra}}
 def preservation_proof(location):return {'account_id':a,'platform_id':'PL01','location':location,'preserved':True,'connection_record_id':connection_anchor(c,a,'PL01')[0],'verified_external_account':connection_anchor(c,a,'PL01')[1]}
 g=tr(lambda:authority_decision(c,a,'Q25',condition('RETAIN',location='LOCAL'),'APPROVE','grant'));gd=tr(lambda:authority_decision(c,a,'Q25',condition('RETAIN',location='LOCAL'),'DENY','deny-grant'));access=tr(lambda:authority_decision(c,a,'Q24',condition('ACCESS',environment='LOCAL'),'APPROVE','access'))
 test('L09_deny_not_permission',lambda:deny(lambda:valid_grant(c,a,gd,'RETAIN','PL01','LOCAL')))
 test('L10_approval_not_storage',lambda:settings(c,a)['connections']['PL01'] is None)
 test('L11_wrong_grant_kind',lambda:deny(lambda:valid_grant(c,a,access,'RETAIN','PL01','LOCAL')))
 test('L12_expired_grant',lambda:deny(lambda:valid_grant(c,a,g,'RETAIN','PL01','LOCAL','2027-01-01T00:00:00Z')))
 test('L13_wrong_preservation_location',lambda:deny(lambda:tr(lambda:preserve_auth(c,a,'PL01',g,'REMOTE',{'account_id':a,'platform_id':'PL01','location':'REMOTE','preserved':True}))))
 test('L14_no_storage_proof',lambda:deny(lambda:tr(lambda:preserve_auth(c,a,'PL01',g,'LOCAL',{}))))
 test('L15_confirmed_preservation',lambda:tr(lambda:preserve_auth(c,a,'PL01',g,'LOCAL',preservation_proof('LOCAL')))['data']['preserved'] and settings(c,a)['connections']['PL01']=='LOCAL')
 term=tr(lambda:terminate(c,a,'PL01',[g],'terminate',{'account_id':a,'platform_id':'PL01','connection_record_id':connection_anchor(c,a,'PL01')[0],'decision_record_ids':[g],'access_blocked':True,'disposal':'UNKNOWN'}));test('L16_unknown_disposal_not_absent',lambda:term['outcome']=='UNKNOWN' and settings(c,a)['connections']['PL01']=='LOCAL')
 test('L17_terminated_grant_no_reuse',lambda:deny(lambda:valid_grant(c,a,g,'RETAIN','PL01','LOCAL')))
 test('L18_disconnect_without_cutoff',lambda:deny(lambda:tr(lambda:disconnect(c,a,'PL01','bad-disc',{}))))
 disc=tr(lambda:disconnect(c,a,'PL01','disc',{'account_id':a,'platform_id':'PL01','connection_record_id':connection_anchor(c,a,'PL01')[0],'access_blocked':True,'all_authority_terminated':True,'disposal':'UNKNOWN'}));test('L19_disconnect_retains_cleanup_fact',lambda:'PL01' not in settings(c,a)['connections'] and disc['data']['disposal']=='UNKNOWN' and any(b.inp(x)['previous_location']=='LOCAL' for x in r.records(c,a,'DISCONNECT_PLATFORM')))
 old_anchor=conn_anchor=next(x['id'] for x in c.execute("SELECT * FROM operations WHERE type='END' AND json_extract(result,'$.data.connected')=1 AND account_id=?",(a,)))
 pending=pending_disposal(c,a,'PL01')[0]
 test('L44_reconnect_blocks_unknown_old_storage',lambda:deny(lambda:tr(lambda:connect_platform(c,a,'PL01','reconnect',proof))))
 test('L45_wrong_disposal_anchor',lambda:deny(lambda:tr(lambda:confirm_disposal(c,a,'PL01',pending,{'account_id':a,'platform_id':'PL01','connection_record_id':old_anchor+1,'location':'LOCAL','disposed':True}))))
 tr(lambda:confirm_disposal(c,a,'PL01',pending,{'account_id':a,'platform_id':'PL01','connection_record_id':old_anchor,'location':'LOCAL','disposed':True}))
 tr(lambda:connect_platform(c,a,'PL01','reconnect',proof))
 test('L39_reconnect_new_anchor',lambda:connection_anchor(c,a,'PL01')[0]!=old_anchor)
 test('L40_old_access_grant_not_resurrected',lambda:deny(lambda:valid_grant(c,a,access,'ACCESS','PL01')))
 g2=tr(lambda:authority_decision(c,a,'Q25',condition('RETAIN',location='LOCAL'),'APPROVE','new-grant'))
 test('L41_new_grant_exact_connection',lambda:valid_grant(c,a,g2,'RETAIN','PL01','LOCAL')['connection_record_id']==connection_anchor(c,a,'PL01')[0])
 test('L42_wrong_purpose_not_allowed',lambda:deny(lambda:valid_grant(c,a,g2,'RETAIN','PL01','LOCAL',purpose='other')))
 test('L46_old_termination_cannot_clear_new_storage',lambda:deny(lambda:tr(lambda:terminate(c,a,'PL01',[g],'stale-term',{'account_id':a,'platform_id':'PL01','connection_record_id':old_anchor,'decision_record_ids':[g],'access_blocked':True,'disposal':'CONFIRMED'}))))
 test('L43_stale_preservation_proof',lambda:deny(lambda:tr(lambda:preserve_auth(c,a,'PL01',g2,'LOCAL',{**preservation_proof('LOCAL'),'connection_record_id':old_anchor}))))
 tr(lambda:b.add_material(c,a,lid,b.MAT));tr(lambda:b.add_material(c,a,lid,dict(b.MAT,id=2,location='fixture/other')));tr(lambda:b.add_material(c,z,other,b.MAT));C={'profile':{},'lesson':{'title':'material','material_refs':[{'id':2,'role':'cover'}]}};tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':C},'draft'))
 test('L20_draft_material_protected',lambda:material_gate(c,a,lid,2)[0]=='PROTECTED')
 test('L21_no_blanket_30_day_purge',lambda:material_gate(c,a,lid,1,{'retention_elapsed':True})[0]=='HOLD')
 policy={k:True for k in ('approved','purpose_ended','rights_checked','retention_elapsed','backup_checked','new_refs_blocked','reference_scan_complete')}
 test('L22_incomplete_reference_scan',lambda:material_gate(c,a,lid,1,{**policy,'reference_scan_complete':False})[0]=='UNKNOWN')
 test('L23_eligible_not_disposed',lambda:tr(lambda:evaluate_material(c,a,lid,1,policy))['data']['actual_disposal']=='NOT_ATTEMPTED' and len(b.load(b.lesson(c,a,lid)['materials']))==2)
 ae=tr(lambda:r.accepted(c,a,lid,'keep',0));st=tr(lambda:r.protected_claim(c,a,ae,0,'fixture-user'))[0]
 test('L47_open_attempt_group_protected',lambda:record_group_gate(c,a,[st],policy)[0]=='PROTECTED')
 req_only=next(x['id'] for x in c.execute("SELECT * FROM operations WHERE account_id=? AND request_key='save'",(a,)))
 test('L48_partial_record_group_protected',lambda:record_group_gate(c,a,[req_only],policy)[0]=='PROTECTED')
 save_st=b.start_for(c,a,req_only,'SAVE_LESSON');save_end=b.end_for(c,save_st['id']);group=[req_only,save_st['id'],save_end['id']]
 test('L49_closed_group_without_key_retention_policy_hold',lambda:record_group_gate(c,a,group,policy)[0]=='HOLD')
 test('L50_closed_group_candidate_only',lambda:record_group_gate(c,a,group,{**policy,'idempotency_retention_ended':True})[0]=='ELIGIBLE' and all(b.row(c,i) for i in group))
 test('L51_record_group_foreign_denied',lambda:deny(lambda:record_group_gate(c,z,group,policy)))
 current_anchor=connection_anchor(c,a,'PL01')[0]
 test('L52_current_connection_anchor_protected',lambda:any(x.startswith('CURRENT_CONNECTION:') for x in record_group_gate(c,a,[current_anchor],policy)[1]))
 test('L53_current_grant_protected',lambda:any(x.startswith('CURRENT_AUTHORITY:') for x in record_group_gate(c,a,[g2],policy)[1]))
 test('L24_approval_asset_protected_even_policy',lambda:material_gate(c,a,lid,1,policy)[0]=='PROTECTED')
 test('L25_retire_foreign_denied',lambda:deny(lambda:tr(lambda:retire_lesson(c,z,lid,'bad-retire'))))
 before=dict(b.lesson(c,a,lid));ret=tr(lambda:retire_lesson(c,a,lid,'retire'));after=dict(b.lesson(c,a,lid,True));test('L26_retire_preserves_copies_and_refs',lambda:all(before[k]==after[k] for k in ('draft','latest','applied','materials')) and after['retired_at'] and st in ret['data']['open_attempt_ids'] and ae in ret['data']['affected_acceptance_ids'])
 test('L27_retired_no_new_save',lambda:deny(lambda:tr(lambda:save(c,a,'Q14',{'lesson_id':lid,'content':A},'after-retire'))))
 test('L28_retire_replay',lambda:tr(lambda:retire_lesson(c,a,lid,'retire'))==ret)
 rr,pp=b.fixture_proof(c,st,target='after-retire');eid=tr(lambda:b.finish(c,a,st,rr,pp));test('L29_existing_effect_result_recorded_after_retire',lambda:b.load(b.row(c,eid)['result'])['outcome']=='CONFIRMED' and b.lesson(c,a,lid,True)['applied'] is None)
 test('L54_confirmed_effect_still_protected',lambda:any(x.startswith('CONFIRMED_EFFECT_SCOPE:') for x in record_group_gate(c,a,[st,eid],policy)[1]))
 test('L30_no_implicit_reactivation',lambda:deny(lambda:tr(lambda:r.reflect(c,a,eid))))
 test('L31_wrong_account_reauth',lambda:deny(lambda:tr(lambda:retire_account(c,z,'delete',{'account_id':z,'google_sub':'fixture-a','reauth_ref':'auth','access_blocked':True,'cleanup':'UNKNOWN'}))))
 beforez=dict(b.lesson(c,z,other));ra=tr(lambda:retire_account(c,z,'delete',{'account_id':z,'google_sub':'fixture-z','reauth_ref':'auth','access_blocked':True,'cleanup':'UNKNOWN'}));test('L32_account_retire_no_cascade',lambda:dict(b.lesson(c,z,other,True))==beforez and ra['data']['cleanup']=='UNKNOWN')
 test('L33_retired_account_no_login',lambda:deny(lambda:tr(lambda:b.account(c,'fixture-z'))))
 test('L34_retired_account_no_new_write',lambda:deny(lambda:tr(lambda:save(c,z,'Q15',{'lesson_id':other,'content':A},'blocked'))))
 test('L35_operation_immutable',lambda:deny(lambda:c.execute('DELETE FROM operations WHERE id=?',(eid,))))
 test('L36_29_columns_no_new_tables',lambda:sum(len(c.execute('PRAGMA table_info('+t+')').fetchall()) for t in ('accounts','lessons','platforms','operations'))==29 and len(c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())==4)
 test('L37_all_null_constraint_preserved',lambda:deny(lambda:c.execute('INSERT INTO lessons(account_id,created_at,updated_at) VALUES(?,?,?)',(a,ts,ts))))
 test('L38_fk_integrity',lambda:not c.execute('PRAGMA foreign_key_check').fetchall())
 c.close();return out

if __name__=='__main__':
 (P/'lifecycle-schema-v06.json').write_text(json.dumps(S,ensure_ascii=False,indent=2)+'\n');n=int(sys.argv[1]) if len(sys.argv)>1 else 1;runs=[]
 for _ in range(n):
  with tempfile.TemporaryDirectory() as td:runs.append(run(str(pathlib.Path(td)/'test.sqlite')))
 result={'engine':sqlite3.sqlite_version,'runs':n,'tests_per_run':len(runs[0]),'passed':sum(x['passed'] for z in runs for x in z),'total':sum(len(z) for z in runs),'first_run':runs[0],'failures':[{'run':i+1,**x} for i,z in enumerate(runs) for x in z if not x['passed']]};print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['failures']))
