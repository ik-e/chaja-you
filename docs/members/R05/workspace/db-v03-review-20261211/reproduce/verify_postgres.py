
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import json, time
from pathlib import Path
import psycopg
from psycopg.types.json import Jsonb

ROOT=Path(__file__).parent
BASE='host=127.0.0.1 port=55471 user=review_user connect_timeout=8'
DATABASE='r05_v02_review'
with psycopg.connect(BASE+' dbname=postgres',autocommit=True) as bootstrap:
    version=bootstrap.execute('show server_version').fetchone()[0]
    assert version.startswith('14.25'), version
    assert not bootstrap.execute('select 1 from pg_database where datname=%s',(DATABASE,)).fetchone(), 'Use a fresh disposable review cluster'
    bootstrap.execute('CREATE DATABASE r05_v02_review')

def connect(autocommit=True):
    return psycopg.connect(BASE+' dbname='+DATABASE,autocommit=autocommit)

checked=[]
with connect() as c:
    file=ROOT/'input'/'db-physical-review-v02.sql'
    c.execute(file.read_text(encoding='utf-8'))
    c.execute('SET search_path=chaja_db_review,pg_catalog')
    tables=dict(c.execute(
        "SELECT table_name,count(*) FROM information_schema.columns WHERE table_schema='chaja_db_review' GROUP BY table_name"
    ).fetchall())
    checked.append(dict(case='SQL01',expect='fresh schema 5 tables / 33 columns',result=tables,match=sum(tables.values())==33 and len(tables)==5))
    configs=[
      ('SYN@1.REQUEST','REQUEST'),('SYN@1.START','START'),('SYN@1.END','END'),('SYN@2.END','END'),
      ('ACCEPT_EXTERNAL@1.START','START'),('ACCEPT_EXTERNAL@1.END','END'),
      ('EXECUTE_EXTERNAL@1.START','START'),('EXECUTE_EXTERNAL@2.START','START'),
    ]
    for key,phase in configs:
        c.execute('insert into operations values (%s,%s,%s,%s,%s)',
                  (key,phase,Jsonb({}) if phase=='START' else None,Jsonb({}),Jsonb({})))
    a=c.execute("INSERT INTO accounts(google_sub) VALUES ('review-a') RETURNING id").fetchone()[0]
    b=c.execute("INSERT INTO accounts(google_sub) VALUES ('review-b') RETURNING id").fetchone()[0]
    lesson='a0000000-0000-4000-8000-000000000001'
    def record(owner, op, refs, data=None):
        return c.execute('INSERT INTO operation_records(account_id,ops_id,record_refs,data) VALUES (%s,%s,%s,%s) RETURNING id',
                         (owner,op,refs,Jsonb(data or {}))).fetchone()[0]
    def stmt(sql,params=()):
        return c.execute(sql,params).rowcount
    def case(num,description,expected,action,layer):
        try:
            output=action()
            details={'actual':'accepted','value':output}
        except psycopg.Error as exc:
            details={'actual':exc.sqlstate,'primary':exc.diag.message_primary}
        checked.append(dict(case=num,expect=expected,description=description,layer=layer,match=details['actual']==expected,**details))

    req=record(a,'SYN@1.REQUEST',[])
    start=record(a,'SYN@1.START',[req])
    case('SQL02','Same-owner exact START yields one END','accepted',lambda: record(a,'SYN@1.END',[start]),'V02 constraint')
    case('SQL03','Second END for same START','23505',lambda: record(a,'SYN@1.END',[start]),'V02 constraint')
    case('SQL04','END claiming a START of another version','P0001',lambda: record(a,'SYN@2.END',[start]),'V02 constraint')
    case('SQL05','Cross-owner reference','P0001',lambda: record(b,'SYN@1.START',[req]),'V02 constraint')
    case('SQL06','Missing reference','P0001',lambda: record(a,'SYN@1.START',[777777]),'V02 constraint')
    case('SQL07','Repeated reference in bigint array','23514',lambda: record(a,'SYN@1.START',[req,req]),'V02 constraint')
    case('SQL08','Two-dimensional or non-one-based reference arrays','23514',lambda:stmt(
      "insert into operation_records(account_id,ops_id,record_refs,data) values (%s,'SYN@1.START','[0:0]={1}'::bigint[],'{}')",(a,)),'V02 constraint')
    case('SQL09','Duplicate verified subject string','23505',lambda: stmt("INSERT INTO accounts(google_sub) VALUES ('review-a')"),'V02 constraint')
    case('SQL10','Update an immutable event','P0001',lambda: stmt("UPDATE operation_records SET data='{}' WHERE id=%s",(req,)),'V02 constraint')
    case('SQL11','Delete an immutable definition','P0001',lambda: stmt("DELETE FROM operations WHERE id='SYN@1.END'"),'V02 constraint')
    case('SQL12','Active lesson without a copy','23514',lambda: stmt('INSERT INTO lessons(id,account_id) VALUES (%s,%s)',(lesson,a)),'V02 constraint')
    case('SQL13','Active lesson with one draft','accepted',lambda: stmt("INSERT INTO lessons(id,account_id,draft) VALUES (%s,%s,'{}')",(lesson,a)),'V02 constraint')
    case('SQL14','Invalid apply envelope as nonempty array [null] is accepted by shape-only check','accepted',
         lambda: stmt("UPDATE lessons SET applied='[null]' WHERE id=%s",(lesson,)),'V02 versus V03 full JSON writer contract')
    case('SQL15','Impossible settings date passes regex-only database check','accepted',
         lambda: stmt("UPDATE accounts SET settings=%s WHERE id=%s",
         (Jsonb(dict(auth_storage='SERVER',auth_discard_at='2026-02-30T12:00:00Z',auth_storage_ref=None)),a)),
         'V02 versus V03 format assertion')
    case('SQL16','DDL permits replacing a lesson owner via generic update','accepted',
         lambda: stmt('UPDATE lessons SET account_id=%s WHERE id=%s',(b,lesson)),'Writer-only ownership contract')
    case('SQL17','Owner has TRUNCATE privilege and no BEFORE TRUNCATE trigger is declared','accepted',
         lambda: c.execute("SELECT has_table_privilege(current_user,'chaja_db_review.operation_records','TRUNCATE') "
                           "AND NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgrelid='operation_records'::regclass AND NOT tgisinternal AND (tgtype & 32)<>0)").fetchone()[0],
         'V02 environment prerequisite; no table is truncated')
    case('SQL18','Invalid request/phase ref accepted for non-END row under baseline trigger','accepted',
         lambda: record(a,'SYN@1.REQUEST',[start]),'Writer-only typed causal role contract')
    acceptance_start=record(a,'ACCEPT_EXTERNAL@1.START',[])
    accepted=record(a,'ACCEPT_EXTERNAL@1.END',[acceptance_start])
    # Synthetic references satisfy the V02 trigger only. They intentionally do not claim V03 writer admission validity.
    fixture=dict(item_index=0,scope_key='synthetic-scope',binding_anchor_id=None)
    sid=record(a,'EXECUTE_EXTERNAL@1.START',[accepted],fixture)
    case('SQL19','Same acceptance/item can be inserted again across versions without V03 claim index','accepted',
         lambda:record(a,'EXECUTE_EXTERNAL@2.START',[accepted],fixture),'Explicit V03 delta versus V02')
    waiting_start=record(a,'SYN@1.START',[req])

def concurrent_end_case():
    aconn=connect(False)
    bconn=connect(False)
    sql='INSERT INTO chaja_db_review.operation_records(account_id,ops_id,record_refs,data) VALUES (%s,%s,%s,%s) RETURNING id'
    params=(a,'SYN@1.END',[waiting_start],Jsonb({}))
    def rival():
        try:
            bconn.execute("SET lock_timeout='5s'")
            bconn.execute(sql,params).fetchone()
            bconn.commit()
            return 'accepted'
        except psycopg.Error as exc:
            bconn.rollback()
            return exc.sqlstate
    try:
        aconn.execute(sql,params).fetchone()
        with ThreadPoolExecutor(1) as pool:
            run=pool.submit(rival)
            try:
                status=run.result(timeout=.35)
                waited=False
            except TimeoutError:
                waited=True
            aconn.commit()
            status=run.result(timeout=6)
        return dict(case='SQL20',expect='session B waits then unique violation',waited=waited,actual=status,match=waited and status=='23505',
                    layer='Observed V02 two-session behavior; no V03 worker replay performed')
    finally:
        aconn.close()
        bconn.close()

checked.append(concurrent_end_case())
# Fresh third table role grant trial only. V02 itself does not provision runtime grants.
with connect() as c:
    c.execute('CREATE ROLE r05_check_writer NOLOGIN')
    c.execute('GRANT USAGE ON SCHEMA chaja_db_review TO r05_check_writer')
    c.execute('GRANT SELECT,INSERT ON chaja_db_review.operation_records TO r05_check_writer')
    perms=c.execute("SELECT has_table_privilege('r05_check_writer','chaja_db_review.operation_records','SELECT'),"
        "has_table_privilege('r05_check_writer','chaja_db_review.operation_records','INSERT'),"
        "has_table_privilege('r05_check_writer','chaja_db_review.operation_records','UPDATE'),"
        "has_table_privilege('r05_check_writer','chaja_db_review.operation_records','DELETE'),"
        "has_table_privilege('r05_check_writer','chaja_db_review.operation_records','TRUNCATE')").fetchone()
    checked.append(dict(case='SQL21',expect='explicit example allows SELECT/INSERT and no UPDATE/DELETE/TRUNCATE',
                       result=list(perms),match=list(perms)==[True,True,False,False,False],
                       layer='Manual local grant example; V02 ships no runtime role'))
out=dict(version=version,tables=tables,scenarios=checked)
(ROOT/'postgres-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for item in checked: print(json.dumps(item,ensure_ascii=False))
assert all(i['match'] for i in checked), 'A scenario differed from its review prediction'

