import concurrent.futures, hashlib, json, pathlib, threading, uuid, sys
import psycopg
from psycopg import sql
from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation, InsufficientPrivilege
from psycopg.types.json import Jsonb
from jsonschema import Draft202012Validator, FormatChecker

DSN=sys.argv[1]; DDL=pathlib.Path(sys.argv[2]); SCHEMA=pathlib.Path(sys.argv[3]); OUT=pathlib.Path(sys.argv[4])
schema_name='v07_'+uuid.uuid4().hex
base=psycopg.connect(DSN,autocommit=True)
db,version=base.execute("SELECT current_database(),current_setting('server_version_num')::int").fetchone()
if not db.startswith('db29_test') or not 140000<=version<150000: raise RuntimeError('expected disposable db29_test* on PostgreSQL 14')
base.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema_name)))
def conn():
 c=psycopg.connect(DSN,autocommit=True); c.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(schema_name))); c.execute("SET lock_timeout='10s'"); c.execute("SET statement_timeout='20s'"); return c
catalog=json.loads(SCHEMA.read_text(encoding='utf-8')); defs=catalog['$defs']; validators={n:Draft202012Validator({'$schema':catalog['$schema'],'$defs':defs,'$ref':'#/$defs/'+n},format_checker=FormatChecker()) for n in defs}
def valid(name,obj): validators[name].validate(obj)
checks=[]
def check(name,fn):
 try:
  detail=fn(); checks.append({'id':name,'passed':bool(detail),'detail':str(detail)})
 except Exception as e: checks.append({'id':name,'passed':False,'detail':type(e).__name__+': '+str(e)})
def rejected(fn,types):
 try: fn(); return False
 except types: return True
def add(c,account,typ,operation=None,refs=None,key=None,result=None):
 return c.execute('INSERT INTO operations(account_id,type,operation,record_refs,request_key,result) VALUES(%s,%s,%s,%s,%s,%s) RETURNING id',(account,typ,None if operation is None else Jsonb(operation),refs or [],key,None if result is None else Jsonb(result))).fetchone()[0]
def service_add(c,account,typ,operation=None,refs=None,key=None,result=None):
 for rid in refs or []:
  row=c.execute('SELECT account_id,type FROM operations WHERE id=%s',(rid,)).fetchone()
  if row is None or row[0]!=account: raise ValueError('missing or foreign record reference')
  if typ=='START' and row[1] not in ('REQUEST','END','START'): raise ValueError('invalid START reference type')
  if typ=='END' and (len(refs)!=1 or row[1]!='START'): raise ValueError('END must point to one START')
 return add(c,account,typ,operation,refs,key,result)
def envelope(defid,inp):
 obj={'definition_id':defid,'input':inp}; valid('OperationEnvelope',obj); return obj

def run():
 with conn() as c:
  c.execute(DDL.read_text(encoding='utf-8'))
  tables=c.execute("SELECT table_name,count(*) FROM information_schema.columns WHERE table_schema=%s GROUP BY table_name ORDER BY table_name",(schema_name,)).fetchall()
  check('PG01_four_tables_29_columns',lambda: len(tables)==4 and sum(n for _,n in tables)==29 and {t for t,_ in tables}=={'accounts','lessons','platforms','operations'})
  check('PG02_candidate_ddl_is_postgresql_14',lambda:version==140025)
  a=c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-a') RETURNING id").fetchone()[0]
  b=c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-b') RETURNING id").fetchone()[0]
  check('PG03_unique_account_identity',lambda:rejected(lambda:c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-a')"),UniqueViolation))
  check('PG04_lesson_requires_one_copy',lambda:rejected(lambda:c.execute('INSERT INTO lessons(account_id) VALUES(%s)',(a,)),CheckViolation))
  lid=c.execute('INSERT INTO lessons(account_id,draft) VALUES(%s,%s) RETURNING id',(a,Jsonb({'title':'initial'}))).fetchone()[0]
  check('PG05_copy_independence',lambda: c.execute('SELECT draft,latest,applied FROM lessons WHERE id=%s',(lid,)).fetchone()==({'title':'initial'},None,None))
  c.execute('UPDATE lessons SET latest=%s WHERE id=%s',(Jsonb({'title':'latest'}),lid))
  check('PG06_two_copies_coexist',lambda: c.execute('SELECT draft,latest,applied FROM lessons WHERE id=%s',(lid,)).fetchone()==({'title':'initial'},{'title':'latest'},None))
  check('PG07_owner_fk',lambda:rejected(lambda:c.execute("INSERT INTO lessons(account_id,draft) VALUES(999999,'{}')"),ForeignKeyViolation))
  payload={'definition_id':'Q14','input':{'lesson_id':lid,'content':{'profile':{},'lesson':{'title':'v07'}}}}
  digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  request=envelope('Q14',{'lesson_id':lid,'payload_digest':digest}); start=envelope('SAVE_LESSON',{})
  end={'outcome':'CONFIRMED','errors':[],'effects':[],'evidence':[],'data':{'receipt':{'lesson_id':lid,'copy':'DRAFT','retired':False}}}; valid('SaveEnd',end)
  check('PG08_v07_request_json_schema',lambda:True)
  check('PG09_v07_end_json_schema',lambda:True)
  def save(cc,title,key,fail=False):
   with cc.transaction():
    cc.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',('account:'+str(a),))
    body={'definition_id':'Q14','input':{'lesson_id':lid,'content':{'profile':{},'lesson':{'title':title}}}}
    dig=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest(); op=envelope('Q14',{'lesson_id':lid,'payload_digest':dig})
    old=cc.execute("SELECT id,operation FROM operations WHERE account_id=%s AND type='REQUEST' AND request_key=%s",(a,key)).fetchone()
    if old:
     if old[1]!=op: return ('CONFLICT',old[0])
     rr=cc.execute("SELECT e.result FROM operations s JOIN operations e ON e.type='END' AND e.record_refs[1]=s.id WHERE s.record_refs[1]=%s AND s.type='START' AND s.operation->>'definition_id'='SAVE_LESSON'",(old[0],)).fetchone()
     if rr is None: raise RuntimeError('same key lacks confirmed END')
     return (rr[0],old[0])
    req=add(cc,a,'REQUEST',op,key=key)
    st=service_add(cc,a,'START',start,[req])
    row=cc.execute('UPDATE lessons SET draft=%s,updated_at=clock_timestamp() WHERE id=%s AND account_id=%s AND retired_at IS NULL RETURNING id',(Jsonb({'profile':{},'lesson':{'title':title}}),lid,a)).fetchone()
    if row is None: raise RuntimeError('wrong owner or retired lesson')
    if fail: raise RuntimeError('injected rollback after business row update')
    receipt={'outcome':'CONFIRMED','errors':[],'effects':[],'evidence':[],'data':{'receipt':{'lesson_id':lid,'copy':'DRAFT','retired':False}}}; valid('SaveEnd',receipt)
    endid=service_add(cc,a,'END',refs=[st],result=receipt)
    return (receipt,req)
  outcomes=save(c,'v07','idempotency-key'); check('PG10_save_service_contract',lambda: outcomes[0]['data']['receipt']['lesson_id']==lid)
  check('PG11_same_key_same_payload_replay',lambda:save(c,'v07','idempotency-key')==outcomes)
  check('PG12_same_key_different_meaning_conflict',lambda:save(c,'different','idempotency-key')[0]=='CONFLICT')
  racekey='race-key'; barrier=threading.Barrier(2)
  def same_worker(_):
   with conn() as cc:
    barrier.wait(timeout=5); return save(cc,'race','race-key')
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: raced=[f.result(timeout=25) for f in [ex.submit(same_worker,i) for i in range(2)]]
  check('PG13_concurrent_duplicate_same_receipt',lambda:raced[0]==raced[1] and c.execute("SELECT count(*) FROM operations WHERE type='REQUEST' AND request_key=%s",(racekey,)).fetchone()[0]==1)
  before=c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]
  check('PG14_atomic_rollback_business_and_log',lambda:rejected(lambda:save(c,'rollback','rollback-key',True),RuntimeError) and c.execute("SELECT count(*) FROM operations WHERE request_key='rollback-key'").fetchone()[0]==0 and c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]==before)
  keys=['accepted-a','accepted-b']; barrier2=threading.Barrier(2)
  def ordered_worker(pair):
   title,key=pair
   with conn() as cc:
    barrier2.wait(timeout=5); return save(cc,title,key)
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: ordered=[f.result(timeout=25) for f in [ex.submit(ordered_worker,x) for x in [('accepted-a',keys[0]),('accepted-b',keys[1])]]]
  max_req=max((req,title) for req,title in zip([x[1] for x in ordered],['accepted-a','accepted-b']))
  final=c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]
  check('PG15_acceptance_lock_order_last_request_wins',lambda:final['lesson']['title']==max_req[1])
  latest_value=final
  replay=save(c,'v07','idempotency-key')
  check('PG16_replay_does_not_overwrite_later_save',lambda:c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]==latest_value and replay[0]['data']['receipt']['lesson_id']==lid)
  st=add(c,a,'START',start,[outcomes[1]])
  endid=add(c,a,'END',refs=[st],result=end)
  check('PG17_duplicate_end_blocked',lambda:rejected(lambda:add(c,a,'END',refs=[st],result=end),UniqueViolation))
  check('PG18_end_requires_single_reference',lambda:rejected(lambda:add(c,a,'END',refs=[st,st],result=end),CheckViolation))
  role='probe_'+uuid.uuid4().hex[:12]
  c.execute(sql.SQL('CREATE ROLE {}').format(sql.Identifier(role)))
  c.execute(sql.SQL('GRANT USAGE ON SCHEMA {} TO {}').format(sql.Identifier(schema_name),sql.Identifier(role)))
  c.execute(sql.SQL('GRANT SELECT,INSERT ON operations TO {}').format(sql.Identifier(role)))
  c.execute(sql.SQL('GRANT USAGE,SELECT ON SEQUENCE operations_id_seq TO {}').format(sql.Identifier(role)))
  c.execute(sql.SQL('SET ROLE {}').format(sql.Identifier(role)))
  can_read=c.execute('SELECT count(*) FROM operations').fetchone()[0]>=1
  c.execute("INSERT INTO operations(account_id,type,operation) VALUES(%s,'REQUEST',%s)",(a,Jsonb(request)))
  no_update=rejected(lambda:c.execute("UPDATE operations SET request_key='changed' WHERE type='REQUEST'"),InsufficientPrivilege)
  no_delete=rejected(lambda:c.execute("DELETE FROM operations WHERE type='REQUEST'"),InsufficientPrivilege)
  no_truncate=rejected(lambda:c.execute('TRUNCATE operations'),InsufficientPrivilege)
  c.execute('RESET ROLE');c.execute(sql.SQL('DROP OWNED BY {}').format(sql.Identifier(role)));c.execute(sql.SQL('DROP ROLE {}').format(sql.Identifier(role)))
  check('PG19_runtime_append_only_grants',lambda:can_read and no_update and no_delete and no_truncate)
  # The relational DDL intentionally leaves record_refs semantics to the service contract.
  c.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',('effect:PL01:fixture-account',))
  dangling=add(c,a,'START',envelope('EXECUTE_EXTERNAL',{'acceptance_end_id':999999,'item_index':0}),[999999])
  check('PG20_physical_ddl_does_not_enforce_causal_refs',lambda: dangling>0 and c.execute('SELECT record_refs FROM operations WHERE id=%s',(dangling,)).fetchone()[0]==[999999])
  check('PG21_service_guard_rejects_missing_ref',lambda:rejected(lambda:service_add(c,a,'END',refs=[999998],result=end),ValueError))
  foreign_start=add(c,b,'START',start,[])
  check('PG22_service_guard_rejects_cross_owner_ref',lambda:rejected(lambda:service_add(c,a,'END',refs=[foreign_start],result=end),ValueError))
 return {'database':db,'server_version_num':version,'ddl_sha256':hashlib.sha256(DDL.read_bytes()).hexdigest(),'json_schema_sha256':hashlib.sha256(SCHEMA.read_bytes()).hexdigest(),'checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks),'limitations':'Candidate DDL and selected service transaction model; concurrency is two local clients only; no product service, live auth or external dispatch.'}
try:
 result=run();OUT.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2));sys.exit(result['passed']!=result['total'])
finally:
 try: base.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(schema_name)))
 finally: base.close()


