"""DB29 v07 focused reference checks; disposable DB, synthetic trusted runtime facts.
No live authentication, transfer, object storage, external effect, physical purge, or PostgreSQL.
"""
import copy, datetime as dt, hashlib, json, pathlib, sqlite3, sys, tempfile
import lifecycle_probe as l
import recovery_probe as r
import integrated_probe as b
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
P=pathlib.Path(__file__).parent
S=copy.deepcopy(l.S);D=S['$defs'];ref=r.ref;obj=r.obj;en=r.enum;arr=r.arr
I=ref('Id');T={'type':'string','minLength':1};B={'type':'boolean'};WHEN={'type':'string','format':'date-time'}
# Candidate service input: selected non-secret staged upload identifiers, not storage paths.
for q in ('Q10','Q11','Q14','Q15'):
 D[q+'Input']['properties']['upload_refs']=arr(T)
 D[q+'Input']['properties']['upload_refs']['uniqueItems']=True
D['CreateAccountStart']=obj({'onboarding':en('NOT_REQUIRED','APPROVED')})
D['CreateAccountEnd']=l.result_schema({'account_id':I,'created':B})
D['TransferStart']=obj({'decision_record_id':I})
D['TransferEnd']=l.result_schema({'transfer':en('CONFIRMED','NOT_REACHED','UNKNOWN'),'destination_disposal':en('NOT_REQUIRED','CONFIRMED','PENDING','UNKNOWN')})
D['TransferCleanupStart']=obj({'transfer_start_id':I})
D['TransferCleanupEnd']=l.result_schema({'transfer_start_id':I,'destination_disposal':en('CONFIRMED','UNKNOWN')})
D['AccountView']=obj({'id':I,'settings':ref('Settings'),'created_at':WHEN,'updated_at':WHEN})
D['LessonView']=obj({'id':I,'draft':l.nullable(ref('Content')),'latest':l.nullable(ref('Content')),'applied':l.nullable(ref('Applied')),'materials':ref('Materials'),'created_at':WHEN,'updated_at':WHEN})
D['LessonListItem']=obj({'id':I,'copies':{'type':'array','items':ref('Copy'),'minItems':1,'uniqueItems':True},'updated_at':WHEN})
D['LessonList']=arr(ref('LessonListItem'))
D['PlatformView']=obj({'id':ref('PlatformId'),'name':T,'is_supported':B,'homepage_url':T})
D['PlatformList']=arr(ref('PlatformView'))
for k,v in [('CREATE_ACCOUNT','CreateAccountStart'),('TRANSFER_AUTH','TransferStart'),('CONFIRM_TRANSFER_CLEANUP','TransferCleanupStart')]:
 D['OperationEnvelope']['oneOf'].append(obj({'definition_id':en(k),'input':ref(v)}))
Draft202012Validator.check_schema(S)
b.S=S;b.D=D;b.V={k:Draft202012Validator({'$schema':S['$schema'],'$defs':D,'$ref':'#/$defs/'+k},format_checker=FormatChecker()) for k in D}
b.REQS.update({'Q01','Q02'});b.END_SCHEMAS.update({'CREATE_ACCOUNT':'CreateAccountEnd','TRANSFER_AUTH':'TransferEnd','CONFIRM_TRANSFER_CLEANUP':'TransferCleanupEnd'})

def create_or_login(c,proof,flow_key,onboarding):
 # Only server-verified Google identity reaches this boundary; no tokens stored.
 # The actual authentication and onboarding policy evaluation are outside this fixture.
 b.require(c.in_transaction,'transaction required');b.require(proof.get('verified') is True and proof.get('issuer') in ('accounts.google.com','https://accounts.google.com') and isinstance(proof.get('sub'),str) and bool(proof['sub'].strip()),'verified Google identity required')
 sub=proof['sub'];existing=c.execute('SELECT * FROM accounts WHERE google_sub=?',(sub,)).fetchone()
 if existing:
  b.require(existing['retired_at'] is None,'retired account');return existing['id'],False
 b.require(onboarding.get('sub')==sub and onboarding.get('policy_checked') is True,'onboarding applicability unknown')
 state=onboarding.get('status');b.require(state in ('NOT_REQUIRED','APPROVED'),'onboarding not accepted')
 if state=='APPROVED':b.require(onboarding.get('condition_ref') and onboarding.get('decision')=='APPROVE','exact first-use decision required')
 # Identity row is not visible outside the transaction until creation result commits.
 aid=b.account(c,sub)
 if state=='APPROVED':req,_=b.request(c,aid,'Q02',{'condition_ref':onboarding['condition_ref'],'decision':'APPROVE'},flow_key)
 else:req,_=b.request(c,aid,'Q01',{},flow_key)
 st=b.add(c,aid,'START','CREATE_ACCOUNT',{'onboarding':state},[req]);b.add(c,aid,'END',refs=[st],res=b.result(data={'account_id':aid,'created':True}));return aid,True

def save_with_uploads(c,aid,q,values,key,staging):
 b.require(c.in_transaction,'transaction required');b.require(q in ('Q10','Q11','Q14','Q15'),'save route');b.valid(q+'Input',values)
 stored={'payload_digest':hashlib.sha256(b.dump({'definition_id':q,'input':values}).encode()).hexdigest(),**({'lesson_id':values['lesson_id']} if 'lesson_id'in values else {})}
 req,fresh=b.request(c,aid,q,stored,key)
 if not fresh:return l.replay(c,aid,req,'SAVE_LESSON')
 old=None if q in ('Q10','Q11') else l.active_lesson(c,aid,values['lesson_id']);m=[] if old is None else b.load(old['materials']);m=copy.deepcopy(m)
 for u in values.get('upload_refs',[]):
  proof=staging.get(u);b.require(proof and proof.get('owner')==aid and proof.get('immutable_verified') is True and proof.get('rights_confirmed') is True,'staged upload owner/rights/immutability')
  mat=proof['material'];b.valid('Material',mat);b.require(mat['id'] not in {x['id'] for x in m},'duplicate lesson material id')
  # Narrow lesson-owned fixture storage rule: no reusing an already attached object path.
  b.require(not any(mat['location']==x['location'] for rr in c.execute('SELECT materials FROM lessons') for x in b.load(rr['materials'])),'object already attached')
  m.append(mat)
 b.check_content(values['content'],m);st=b.add(c,aid,'START','SAVE_LESSON',{},[req]);kind='DRAFT' if q in ('Q10','Q14') else 'LATEST';ts=b.now()
 if old is None:lid=c.execute(f'INSERT INTO lessons(account_id,{kind.lower()},materials,created_at,updated_at) VALUES(?,?,?,?,?)',(aid,b.dump(values['content']),b.dump(m),ts,ts)).lastrowid
 else:
  lid=old['id'];c.execute(f'UPDATE lessons SET {kind.lower()}=?,materials=?,updated_at=? WHERE id=?',(b.dump(values['content']),b.dump(m),ts,lid))
 res=b.result(data={'receipt':{'lesson_id':lid,'copy':kind,'retired':False}});b.add(c,aid,'END',refs=[st],res=res);return res

def transfer_pending(c,aid,p):
 pending=[]
 for st in r.records(c,aid,'TRANSFER_AUTH'):
  rr=b.owned(c,aid,b.inp(st)['decision_record_id'],'REQUEST');scope=b.inp(rr)['scope']
  if scope['platform_id']!=p:continue
  end=b.end_for(c,st['id'])
  if end and b.load(end['result'])['data']['destination_disposal'] in ('CONFIRMED','NOT_REQUIRED'):continue
  if any(b.inp(x)['transfer_start_id']==st['id'] and (e:=b.end_for(c,x['id'])) and b.load(e['result'])['data']['destination_disposal']=='CONFIRMED' for x in r.records(c,aid,'CONFIRM_TRANSFER_CLEANUP')):continue
  pending.append(st['id'])
 return pending

def transfer_start(c,aid,p,rid,at,purpose,runtime):
 b.require(c.in_transaction,'transaction required');scope=l.valid_grant(c,aid,rid,'TRANSFER',p,at=at,purpose=purpose)
 b.require(scope['from_location']!=scope['to_location'] and l.settings(c,aid)['connections'].get(p)==scope['from_location'],'source location mismatch')
 b.require(runtime=={'source_verified':True,'destination_isolated':True,'connection_record_id':scope['connection_record_id'],'verified_external_account':scope['verified_external_account'],'from_location':scope['from_location'],'to_location':scope['to_location']},'actual runtime preconditions')
 b.require(not transfer_pending(c,aid,p),'prior transfer cleanup unresolved')
 # A repeat grant is not a new transfer request. One attempt per approval in this narrow probe.
 b.require(not any(b.inp(x)['decision_record_id']==rid for x in r.records(c,aid,'TRANSFER_AUTH')),'approval already used')
 return b.add(c,aid,'START','TRANSFER_AUTH',{'decision_record_id':rid},[rid])

def transfer_end(c,aid,stid,proof):
 b.require(c.in_transaction,'transaction required');st=b.owned(c,aid,stid,'START');b.require(b.op(st)['definition_id']=='TRANSFER_AUTH','transfer start required');scope=b.inp(b.owned(c,aid,b.inp(st)['decision_record_id'],'REQUEST'))['scope']
 b.require(all(proof.get(k)==v for k,v in {'account_id':aid,'start_id':stid,'connection_record_id':scope['connection_record_id'],'platform_id':scope['platform_id'],'verified_external_account':scope['verified_external_account'],'from_location':scope['from_location'],'to_location':scope['to_location']}.items()),'exact transfer proof')
 state=proof.get('transfer');disposal=proof.get('destination_disposal');b.require(state in ('CONFIRMED','NOT_REACHED','UNKNOWN') and disposal in ('NOT_REQUIRED','CONFIRMED','PENDING','UNKNOWN'),'transfer outcome shape')
 b.require(disposal!='NOT_REQUIRED' or state=='NOT_REACHED' and proof.get('quiesced') is True,'no destination effect unproven');b.require(disposal!='CONFIRMED' or proof.get('disposal_verified') is True and proof.get('quiesced') is True,'cleanup not verified or late transfer possible')
 b.require(state!='CONFIRMED' or proof.get('transfer_verified') is True,'transfer not verified');b.require(state!='NOT_REACHED' or proof.get('quiesced') is True,'late transfer possible')
 return b.add(c,aid,'END',refs=[stid],res=b.result(state,data={'transfer':state,'destination_disposal':disposal}))

def transfer_cleanup(c,aid,stid,proof):
 b.require(c.in_transaction,'transaction required');st=b.owned(c,aid,stid,'START');b.require(b.op(st)['definition_id']=='TRANSFER_AUTH','transfer start required');scope=b.inp(b.owned(c,aid,b.inp(st)['decision_record_id'],'REQUEST'))['scope']
 b.require(proof=={'account_id':aid,'start_id':stid,'connection_record_id':scope['connection_record_id'],'platform_id':scope['platform_id'],'to_location':scope['to_location'],'disposal_verified':True,'quiesced':True},'exact disposal and quiescence proof')
 s=b.add(c,aid,'START','CONFIRM_TRANSFER_CLEANUP',{'transfer_start_id':stid},[stid]);return b.add(c,aid,'END',refs=[s],res=b.result(data={'transfer_start_id':stid,'destination_disposal':'CONFIRMED'}))

def connect_checked(c,aid,p,key,proof):
 b.require(not transfer_pending(c,aid,p),'prior transfer cleanup unresolved');return l.connect_platform(c,aid,p,key,proof)

def record_gate(c,aid,ids,policy):
 # A linked transfer can retain necessary evidence even after disconnect.
 status,reasons=l.record_group_gate(c,aid,ids,policy);requested=set(ids)
 for st in r.records(c,aid,'TRANSFER_AUTH'):
  grant=b.inp(st)['decision_record_id'];scope=b.inp(b.owned(c,aid,grant,'REQUEST'))['scope'];e=b.end_for(c,st['id'])
  if st['id'] in transfer_pending(c,aid,scope['platform_id']) and requested&{st['id'],grant,scope['connection_record_id'],e['id'] if e else None}:reasons.append('UNRESOLVED_TRANSFER:'+str(st['id']));status='PROTECTED'
 return status,reasons

def account_view(c,aid):
 b.active(c,aid);a=c.execute('SELECT * FROM accounts WHERE id=?',(aid,)).fetchone();out={k:a[k] for k in ('id','created_at','updated_at')};out['settings']=b.load(a['settings']);b.valid('AccountView',out);return out

def lesson_view(c,aid,lid):
 rr=l.active_lesson(c,aid,lid);out={k:rr[k] for k in ('id','created_at','updated_at')};out.update({k:b.load(rr[k]) for k in ('draft','latest','applied','materials')});b.valid('LessonView',out);return out

def lesson_list(c,aid):
 b.active(c,aid);out=[{'id':x['id'],'copies':[k.upper() for k in ('draft','latest','applied') if x[k] is not None],'updated_at':x['updated_at']} for x in c.execute('SELECT * FROM lessons WHERE account_id=? AND retired_at IS NULL ORDER BY id',(aid,))];b.valid('LessonList',out);return out

def platform_list(c,aid):
 b.active(c,aid);out=[dict(id=x['id'],name=x['name'],is_supported=bool(x['is_supported']),homepage_url=x['homepage_url']) for x in c.execute('SELECT * FROM platforms ORDER BY id')];b.valid('PlatformList',out);return out

def run(path):
 c=b.connect(path);c.executescript((P/'schema_sqlite.sql').read_text());ts=b.now();c.executemany('INSERT INTO platforms VALUES(?,?,?,?,?,?)',[(p,p,1,'https://example.invalid',ts,ts) for p in b.CAT]);checks=[]
 def tr(fn):
  with b.Tx(c):return fn()
 def deny(fn):
  try:fn();return False
  except (b.Reject,sqlite3.IntegrityError,ValidationError):return True
 def t(k,fn):
  try:checks.append(dict(id=k,passed=bool(fn())))
  except Exception as e:checks.append(dict(id=k,passed=False,error=repr(e)))
 def identity(sub):return {'verified':True,'issuer':'https://accounts.google.com','sub':sub}
 def onboarding(sub):return {'sub':sub,'policy_checked':True,'status':'NOT_REQUIRED'}
 def cnt():return c.execute('SELECT count(*) FROM operations').fetchone()[0]
 a,created=tr(lambda:create_or_login(c,identity('A'),'flow-a',onboarding('A')));z,_=tr(lambda:create_or_login(c,identity('Z'),'flow-z',{'sub':'Z','policy_checked':True,'status':'APPROVED','condition_ref':'terms-fixture','decision':'APPROVE'}))
 t('F01_creation_record_atomic',lambda:created and cnt()==6 and c.execute('SELECT count(*) FROM accounts').fetchone()[0]==2)
 t('F02_same_google_sub_relogin_no_creation',lambda:tr(lambda:create_or_login(c,{**identity('A'),'issuer':'accounts.google.com'},'new-flow',{}))==(a,False) and cnt()==6)
 t('F03_unverified_identity',lambda:deny(lambda:tr(lambda:create_or_login(c,{**identity('X'),'verified':False},'x',onboarding('X')))))
 t('F04_onboarding_unknown',lambda:deny(lambda:tr(lambda:create_or_login(c,identity('X'),'x',{}))))
 t('F05_onboarding_denied_no_account',lambda:deny(lambda:tr(lambda:create_or_login(c,identity('X'),'x',{'sub':'X','policy_checked':True,'status':'DENIED'}))) and c.execute("SELECT count(*) FROM accounts WHERE google_sub='X'").fetchone()[0]==0)
 t('F06_onboarding_other_subject',lambda:deny(lambda:tr(lambda:create_or_login(c,identity('X'),'x',onboarding('Z')))))
 t('F07_first_use_approved_fact',lambda:bool(c.execute("SELECT 1 FROM operations WHERE account_id=? AND json_extract(operation,'$.definition_id')='Q02' AND json_extract(operation,'$.input.condition_ref')='terms-fixture'",(z,)).fetchone()))
 def rollback_create():
  try:
   with b.Tx(c):create_or_login(c,identity('X'),'x',onboarding('X'));raise b.Reject('rollback')
  except b.Reject:pass
  return c.execute("SELECT count(*) FROM accounts WHERE google_sub='X'").fetchone()[0]==0 and cnt()==6
 t('F08_account_and_records_rollback',rollback_create)
 mat={'id':1,'location':'fixture/a/immutable-image','filename':'image.png','media_type':'image/png','size_bytes':1};staging={'upload-a':{'owner':a,'immutable_verified':True,'rights_confirmed':True,'material':mat}};content={'profile':{},'lesson':{'title':'A','material_refs':[{'id':1,'role':'image'}]}};payload={'content':content,'upload_refs':['upload-a']}
 receipt=tr(lambda:save_with_uploads(c,a,'Q10',payload,'first-save',staging));lid=receipt['data']['receipt']['lesson_id']
 t('F09_first_save_with_material',lambda:lesson_view(c,a,lid)['materials']==[mat] and lesson_view(c,a,lid)['draft']==content)
 t('F10_replay_no_staging_required',lambda:tr(lambda:save_with_uploads(c,a,'Q10',payload,'first-save',{}))==receipt)
 t('F11_different_upload_same_key',lambda:deny(lambda:tr(lambda:save_with_uploads(c,a,'Q10',{**payload,'upload_refs':['different']},'first-save',{}))))
 t('F12_other_owner_upload',lambda:deny(lambda:tr(lambda:save_with_uploads(c,z,'Q10',payload,'foreign',staging))))
 t('F13_missing_upload',lambda:deny(lambda:tr(lambda:save_with_uploads(c,a,'Q10',payload,'missing',{}))))
 t('F14_reusing_material_object',lambda:deny(lambda:tr(lambda:save_with_uploads(c,a,'Q10',payload,'another',staging))))
 t('F15_client_path_rejected',lambda:deny(lambda:b.valid('Q10Input',{**payload,'location':'injected'})))
 t('F16_material_ref_must_resolve',lambda:deny(lambda:tr(lambda:save_with_uploads(c,a,'Q10',{'content':content},'no-ref',{}))))
 t('F17_no_full_content_or_upload_path_in_request',lambda:not c.execute("SELECT 1 FROM operations WHERE json_extract(operation,'$.definition_id')='Q10' AND (json_extract(operation,'$.input.content') IS NOT NULL OR json_extract(operation,'$.input.upload_refs') IS NOT NULL)").fetchone())
 t('F18_same_lesson_latest_preserves_draft',lambda:tr(lambda:save_with_uploads(c,a,'Q15',{'lesson_id':lid,'content':content},'latest',{}))['outcome']=='CONFIRMED' and lesson_view(c,a,lid)['draft']==content)
 t('F19_foreign_read_denied',lambda:deny(lambda:lesson_view(c,z,lid)))
 t('F20_list_owner_and_copy',lambda:lesson_list(c,a)==[{'id':lid,'copies':['DRAFT','LATEST'],'updated_at':lesson_view(c,a,lid)['updated_at']}] and lesson_list(c,z)==[])
 t('F21_account_view_no_google_sub',lambda:'google_sub' not in account_view(c,a))
 t('F22_platform_list_no_execution_permission',lambda:len(platform_list(c,a))==2 and all(set(x)=={'id','name','is_supported','homepage_url'} for x in platform_list(c,a)))
 cp={'account_id':a,'platform_id':'PL01','identity_verified':True,'verified_external_account':'fixture-user'};tr(lambda:connect_checked(c,a,'PL01','conn',cp));anchor,identity_ext=l.connection_anchor(c,a,'PL01');base={'platform_id':'PL01','purpose':'fixture','connection_record_id':anchor,'verified_external_account':identity_ext,'valid_until':'2027-01-01T00:00:00Z'}
 def decision(kind,q,k,**extra):return tr(lambda:l.authority_decision(c,a,q,{'ref':k,'account_id':a,'scope':{**base,'kind':kind,**extra}},'APPROVE',k))
 g=decision('RETAIN','Q25','keep',location='LOCAL');tr(lambda:l.preserve_auth(c,a,'PL01',g,'LOCAL',{'account_id':a,'platform_id':'PL01','location':'LOCAL','preserved':True,'connection_record_id':anchor,'verified_external_account':identity_ext}));x=decision('TRANSFER','Q26','transfer',from_location='LOCAL',to_location='REMOTE')
 runtime={'source_verified':True,'destination_isolated':True,'connection_record_id':anchor,'verified_external_account':identity_ext,'from_location':'LOCAL','to_location':'REMOTE'};at='2026-12-08T00:00:00Z'
 t('F23_wrong_grant_kind',lambda:deny(lambda:tr(lambda:transfer_start(c,a,'PL01',g,at,'fixture',runtime))))
 t('F24_wrong_destination',lambda:deny(lambda:tr(lambda:transfer_start(c,a,'PL01',x,at,'fixture',{**runtime,'to_location':'LOCAL'}))))
 t('F25_expired_transfer_grant',lambda:deny(lambda:tr(lambda:transfer_start(c,a,'PL01',x,'2027-01-01T00:00:00Z','fixture',runtime))))
 st=tr(lambda:transfer_start(c,a,'PL01',x,at,'fixture',runtime));t('F26_start_is_unresolved',lambda:transfer_pending(c,a,'PL01')==[st])
 t('F27_duplicate_transfer_blocked',lambda:deny(lambda:tr(lambda:transfer_start(c,a,'PL01',x,at,'fixture',runtime))))
 proof={'account_id':a,'start_id':st,'connection_record_id':anchor,'platform_id':'PL01','verified_external_account':identity_ext,'from_location':'LOCAL','to_location':'REMOTE','transfer':'UNKNOWN','destination_disposal':'UNKNOWN'}
 t('F28_wrong_attempt_proof',lambda:deny(lambda:tr(lambda:transfer_end(c,a,st,{**proof,'start_id':st+1}))))
 t('F29_unknown_cannot_claim_no_disposal_needed',lambda:deny(lambda:tr(lambda:transfer_end(c,a,st,{**proof,'destination_disposal':'NOT_REQUIRED'}))))
 tr(lambda:transfer_end(c,a,st,proof));t('F30_unknown_preserves_original_storage',lambda:l.settings(c,a)['connections']['PL01']=='LOCAL' and transfer_pending(c,a,'PL01')==[st])
 t('F31_pending_protects_record',lambda:record_gate(c,a,[st],None)[0]=='PROTECTED')
 cleanup={'account_id':a,'start_id':st,'connection_record_id':anchor,'platform_id':'PL01','to_location':'REMOTE','disposal_verified':True,'quiesced':True}
 t('F32_cleanup_without_quiescence_rejected',lambda:deny(lambda:tr(lambda:transfer_cleanup(c,a,st,{**cleanup,'quiesced':False}))))
 tr(lambda:l.disconnect(c,a,'PL01','disconnect',{'connection_record_id':anchor,'account_id':a,'platform_id':'PL01','access_blocked':True,'all_authority_terminated':True,'disposal':'CONFIRMED'}));t('F33_disconnect_does_not_prove_destination_cleanup',lambda:transfer_pending(c,a,'PL01')==[st])
 t('F34_reconnect_pending_blocked',lambda:deny(lambda:tr(lambda:connect_checked(c,a,'PL01','again',cp))))
 tr(lambda:transfer_cleanup(c,a,st,cleanup));t('F35_exact_cleanup_allows_reconnection',lambda:not transfer_pending(c,a,'PL01') and tr(lambda:connect_checked(c,a,'PL01','again',cp))['data']['connected'])
 t('F36_old_approval_no_reuse_after_reconnect',lambda:deny(lambda:tr(lambda:transfer_start(c,a,'PL01',x,at,'fixture',runtime))))
 t('F37_three_copy_nonempty_invariant',lambda:deny(lambda:tr(lambda:c.execute('UPDATE lessons SET draft=NULL,latest=NULL,applied=NULL WHERE id=?',(lid,)))))
 tr(lambda:l.retire_lesson(c,a,lid,'retire'));t('F38_retired_not_general_list_or_read',lambda:lesson_list(c,a)==[] and deny(lambda:lesson_view(c,a,lid)))
 t('F39_physical_counts',lambda:sum(len(c.execute('PRAGMA table_info('+k+')').fetchall()) for k in ('accounts','lessons','platforms','operations'))==29)
 c.close();return checks
if __name__=='__main__':
 (P/'review-schema-v07.json').write_text(json.dumps(S,ensure_ascii=False,indent=2)+'\n')
 n=int(sys.argv[1]) if len(sys.argv)>1 else 1;all_checks=[]
 for _ in range(n):
  with tempfile.TemporaryDirectory() as td:all_checks.append(run(str(pathlib.Path(td)/'test.db')))
 result={'engine':sqlite3.sqlite_version,'runs':n,'tests_per_run':len(all_checks[0]),'passed':sum(x['passed'] for y in all_checks for x in y),'total':sum(len(y) for y in all_checks),'first_run':all_checks[0],'failures':[dict(run=i+1,**x) for i,y in enumerate(all_checks) for x in y if not x['passed']]};print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['failures']))
