
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path
import json
import psycopg
from psycopg.types.json import Jsonb

ROOT=Path(__file__).parent
DSN='host=127.0.0.1 port=55471 dbname=r05_v02_review user=review_user connect_timeout=8'
table='r05_claim_probe.fixture_claims'
results=[]
with psycopg.connect(DSN,autocommit=True) as c:
    c.execute('CREATE SCHEMA r05_claim_probe')
    c.execute('CREATE TABLE r05_claim_probe.fixture_claims (ops_id text NOT NULL, record_refs bigint[] NOT NULL, data jsonb NOT NULL)')
    c.execute("""CREATE UNIQUE INDEX fixture_one_item ON r05_claim_probe.fixture_claims
        ((record_refs[1]),((data->>'item_index')::bigint))
        WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START$'""")

def insert(c,version,ref,item,scope):
    c.execute('INSERT INTO r05_claim_probe.fixture_claims VALUES (%s,%s,%s)',
      (f'EXECUTE_EXTERNAL@{version}.START',[ref],Jsonb({'item_index':item,'scope_key':scope})))

with psycopg.connect(DSN) as a, psycopg.connect(DSN) as b:
    insert(a,1,11,0,'synthetic-scope')
    with ThreadPoolExecutor(1) as pool:
        def rival():
            try:
                b.execute("SET lock_timeout='5s'")
                insert(b,2,11,0,'synthetic-scope')
                b.commit()
                return 'accepted'
            except psycopg.Error as exc:
                b.rollback()
                return exc.sqlstate
        second=pool.submit(rival)
        try:
            rejected=second.result(timeout=.35)
            waited=False
        except TimeoutError:
            waited=True
        a.commit()
        rejected=second.result(timeout=6)
    results.append(dict(case='PGX01',actual=rejected,waited=waited,match=waited and rejected=='23505',
                        note='Proposed index on a separate fixture table; same acceptance and item across two exact versions'))
    insert(b,2,11,1,'synthetic-scope')
    insert(b,2,12,0,'synthetic-scope')
    b.commit()
    count=b.execute('SELECT count(*) FROM r05_claim_probe.fixture_claims').fetchone()[0]
    results.append(dict(case='PGX02',rows=count,match=count==3,
                        note='Item uniqueness permits a different acceptance with the same scope; scope guard is separate'))

with psycopg.connect(DSN) as a, psycopg.connect(DSN) as b:
    a.execute('SELECT pg_advisory_xact_lock(746520, 260311)')
    first=b.execute('SELECT pg_try_advisory_xact_lock(746520, 260311)').fetchone()[0]
    a.commit()
    after=b.execute('SELECT pg_try_advisory_xact_lock(746520, 260311)').fetchone()[0]
    b.commit()
    a.execute('SELECT pg_advisory_lock(746520, 260312)')
    a.commit()
    still=b.execute('SELECT pg_try_advisory_lock(746520, 260312)').fetchone()[0]
    a.execute('SELECT pg_advisory_unlock(746520, 260312)')
    released=b.execute('SELECT pg_try_advisory_lock(746520, 260312)').fetchone()[0]
    if released: b.execute('SELECT pg_advisory_unlock(746520, 260312)')
    results.append(dict(case='PGX03',before_xact_commit=first,after_xact_commit=after,
                        session_lock_after_commit=still,after_session_unlock=released,match=[first,after,still,released]==[False,True,False,True],
                        note='Local lock lifetime only. No writer, external handoff or executor fencing was exercised.'))

(ROOT/'index-lock-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for row in results: print(json.dumps(row))
assert all(row['match'] for row in results)

