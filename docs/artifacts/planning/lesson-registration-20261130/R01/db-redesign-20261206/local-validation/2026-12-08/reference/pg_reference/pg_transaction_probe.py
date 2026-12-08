"""Prepared PostgreSQL 14 acceptance probe; NOT executed in author environment.
Uses a random disposable schema in a database named db29_test*. No external effects.
Requires psycopg 3.2.10. Tests selected DB transactions, not the full application.
"""
import os,sys,uuid,json,pathlib,threading,concurrent.futures
P=pathlib.Path(__file__).parent

def run(dsn):
 import psycopg
 from psycopg import sql
 from psycopg.types.json import Jsonb
 from psycopg.errors import CheckViolation,UniqueViolation
 namespace='db29_'+uuid.uuid4().hex
 admin=psycopg.connect(dsn,autocommit=True)
 name,version=admin.execute('SELECT current_database(), current_setting(\'server_version_num\')::int').fetchone()
 if not name.startswith('db29_test') or not 140000<=version<150000:
  admin.close();raise RuntimeError('Require disposable database named db29_test* and PostgreSQL 14')
 admin.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(namespace)))
 def conn():
  c=psycopg.connect(dsn,autocommit=True);c.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)));c.execute("SET lock_timeout='10s'");c.execute("SET statement_timeout='20s'");return c
 def lock(c,key):c.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',(key,))
 def add(c,aid,typ,definition=None,payload=None,refs=None,key=None,result=None):
  return c.execute('INSERT INTO operations(account_id,type,operation,record_refs,request_key,result) VALUES(%s,%s,%s,%s,%s,%s) RETURNING id',(aid,typ,None if definition is None else Jsonb({'definition_id':definition,'input':payload or {}}),refs or [],key,None if result is None else Jsonb(result))).fetchone()[0]
 def end(c,aid,st,data):return add(c,aid,'END',refs=[st],result={'outcome':'CONFIRMED','data':data,'effects':[],'errors':[],'evidence':[]})
 def save(c,aid,lid,value,key,fail=False):
  # Admission is lock acquisition, not network arrival timestamp. READ COMMITTED is mandatory.
  with c.transaction():
   lock(c,'account:'+str(aid));content={'profile':{},'lesson':{'title':value}};operation={'definition_id':'Q14','input':{'lesson_id':lid,'content':content}}
   old=c.execute("SELECT id,operation FROM operations WHERE account_id=%s AND type='REQUEST' AND request_key=%s",(aid,key)).fetchone()
   if old:
    if old[1]!=operation: return 'CONFLICT'
    rr=c.execute("SELECT e.result FROM operations s JOIN operations e ON e.record_refs[1]=s.id AND e.type='END' WHERE s.type='START' AND s.account_id=%s AND s.operation->>'definition_id'='SAVE_LESSON' AND %s=ANY(s.record_refs)",(aid,old[0])).fetchone()
    if rr is None:raise RuntimeError('unresolved request')
    return rr[0]
   req=add(c,aid,'REQUEST','Q14',operation['input'],key=key);st=add(c,aid,'START','SAVE_LESSON',refs=[req]);row=c.execute('UPDATE lessons SET draft=%s,updated_at=clock_timestamp() WHERE id=%s AND account_id=%s AND retired_at IS NULL RETURNING id',(Jsonb(content),lid,aid)).fetchone()
   if row is None:raise RuntimeError('wrong owner/lifetime')
   if fail:raise RuntimeError('synthetic interruption before END')
   receipt={'receipt':{'lesson_id':lid,'copy':'DRAFT','retired':False}};e=end(c,aid,st,receipt);return c.execute('SELECT result FROM operations WHERE id=%s',(e,)).fetchone()[0]
 checks=[]
 def test(k,ok):checks.append({'id':k,'passed':bool(ok)})
 def reject(fn,errors):
  try:fn();return False
  except errors:return True
 def race(fn):
  barrier=threading.Barrier(2)
  def worker(i):
   with conn() as c:barrier.wait(timeout=5);return fn(c,i)
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
   futures=[ex.submit(worker,i) for i in range(2)];return [f.result(timeout=30) for f in futures]
 try:
  with conn() as c:
   c.execute((P/'schema.sql').read_text());test('P01_catalog',c.execute('SELECT count(*),count(DISTINCT table_name) FROM information_schema.columns WHERE table_schema=%s',(namespace,)).fetchone()==(29,4));test('P02_read_committed',c.execute('SHOW transaction_isolation').fetchone()[0]=='read committed')
   a=c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-a') RETURNING id").fetchone()[0];b=c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-b') RETURNING id").fetchone()[0]
   test('P03_unique_google_sub',reject(lambda:c.execute("INSERT INTO accounts(google_sub) VALUES('fixture-a')"),UniqueViolation));test('P04_no_empty_lesson',reject(lambda:c.execute('INSERT INTO lessons(account_id) VALUES(%s)',(a,)),CheckViolation));test('P05_no_json_null',reject(lambda:c.execute("INSERT INTO lessons(account_id,draft) VALUES(%s,'null'::jsonb)",(a,)),CheckViolation));test('P06_no_empty_applied',reject(lambda:c.execute("INSERT INTO lessons(account_id,applied) VALUES(%s,'[]'::jsonb)",(a,)),CheckViolation))
   lid=c.execute('INSERT INTO lessons(account_id,draft) VALUES(%s,%s) RETURNING id',(a,Jsonb({'profile':{},'lesson':{'title':'initial'}}))).fetchone()[0]
   out=race(lambda cc,i:save(cc,a,lid,'same','duplicate-key'));test('P07_concurrent_idempotency',out[0]==out[1] and c.execute("SELECT count(*) FROM operations WHERE request_key='duplicate-key'").fetchone()[0]==1)
   test('P08_key_meaning_conflict',save(c,a,lid,'different','duplicate-key')=='CONFLICT')
   test('P09_atomic_rollback',reject(lambda:save(c,a,lid,'rollback','rollback-key',True),RuntimeError) and c.execute("SELECT count(*) FROM operations WHERE request_key='rollback-key'").fetchone()[0]==0 and c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]['lesson']['title']=='same')
   save(c,a,lid,'accepted-later','later-key');save(c,a,lid,'same','duplicate-key');test('P10_replay_no_overwrite',c.execute('SELECT draft FROM lessons WHERE id=%s',(lid,)).fetchone()[0]['lesson']['title']=='accepted-later')
   test('P11_copy_independence',c.execute('SELECT latest,applied FROM lessons WHERE id=%s',(lid,)).fetchone()==(None,None))
   # Isolated PG lock/protection probe, using synthetic raw START payloads solely to test
   # the locking protocol; NOT a valid service EXECUTE_EXTERNAL contract or product path.
   # A separate statement AFTER the identity lock rereads committed START rows.
   def reserve(cc,i):
    with cc.transaction():
     lock(cc,'effect:fixture-platform:verified-external-account');prior=cc.execute("SELECT id FROM operations WHERE type='START' AND operation->>'definition_id'='PG_FIXTURE_CLAIM' AND operation->'input'->>'scope'='fixture-slot'").fetchone()
     if prior:return 'BLOCKED'
     add(cc,[a,b][i],'START','PG_FIXTURE_CLAIM',{'scope':'fixture-slot'});return 'RESERVED'
   test('P12_two_owner_effect_lock',sorted(race(reserve))==['BLOCKED','RESERVED'])
   test('P13_restart_scope_still_protected',reserve(c,0)=='BLOCKED')
   st=add(c,a,'START','PG_FIXTURE_END');end(c,a,st,{})
   test('P14_one_end',reject(lambda:end(c,a,st,{}),UniqueViolation));test('P15_end_one_ref',reject(lambda:add(c,a,'END',refs=[st,st],result={}),CheckViolation))
  return {'version_num':version,'engine':'PostgreSQL','checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks),'limitations':'DDL, selected transactions and raw synthetic effect-lock probe only; no app role, full v04/v05 port, adapter, live platform or all PG01-14 claims'}
 finally:
  admin.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(namespace)));admin.close()
if __name__=='__main__':
 dsn=os.environ.get('DB29_TEST_DSN')
 if not dsn:sys.exit('Set DB29_TEST_DSN to a disposable PostgreSQL 14 database named db29_test*.')
 r=run(dsn);print(json.dumps(r,indent=2));sys.exit(r['passed']!=r['total'])
