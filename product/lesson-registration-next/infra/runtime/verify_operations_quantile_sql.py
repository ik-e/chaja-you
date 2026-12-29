"""Pure synthetic SQL fixtures; run with existing authorized read-only PG connection."""
import os
import json
import time
import psycopg
import operations_metrics_query as q

OLD = q.BASE + """
, ended AS (
 SELECT extract(epoch from e.created_at-a.created_at) AS elapsed
 FROM accepted a JOIN chajayou.operations t ON t.type='TASK' AND t.action='EXTERNAL_WORK'
 AND t.record_refs[1]=a.id AND t.account_id=a.account_id AND t.version=a.version
 AND t.data->>'operation'=a.operation
 JOIN chajayou.operations e ON e.type='END' AND e.record_refs[1]=t.id
 AND e.account_id=a.account_id AND e.version=a.version AND e.created_at>=a.created_at
 AND e.data->>'outcome' IN ('SUCCESS','FAILED','UNKNOWN')
 AND e.data#>>'{result,operation}'=a.operation
 WHERE (SELECT count(*) FROM chajayou.operations x WHERE x.type='TASK'
 AND x.action='EXTERNAL_WORK' AND x.record_refs[1]=a.id)=1
)
SELECT count(*),percentile_cont(0.5) within group(order by elapsed),
 percentile_cont(0.95) within group(order by elapsed) FROM ended
"""
def fixture():
    values=[]
    def row(i,typ,action,ref,seconds,data,account=1):
        # All values are hard-coded synthetic test constants.
        payload=json.dumps(data).replace("'","''")
        values.append(f"({i},{account},1,'{typ}','{action}',ARRAY[{ref}]::int[],now()+interval '{seconds} seconds','{payload}'::jsonb)")
    for n in range(1,9):
        base=n*10
        row(base,"REQUEST","W03",0,-60,{"operation":"CREATE","targets":[{"platform_id":1},{"platform_id":2}] if n==3 else [{"platform_id":1}]})
        row(base+1,"RESPONSE","W03",base,-60,{"http_status":409 if n==2 else 202,"result":{"accepted":n!=2,"work_id":base}})
        if n!=5:
            row(base+2,"TASK","EXTERNAL_WORK",base,-60,{"operation":"CREATE"})
        if n==4: row(base+3,"TASK","EXTERNAL_WORK",base,-60,{"operation":"CREATE"},account=2)
        if n not in (5,6):
            row(base+4,"END","EXTERNAL_WORK",base+2,-60 if n==1 else -50,{"outcome":"SUCCESS","result":{"operation":"UPDATE" if n==7 else "CREATE"}})
        if n==8: row(base+5,"END","EXTERNAL_WORK",base+2,-40,{"outcome":"UNKNOWN","result":{"operation":"CREATE"}})
    return "WITH fixture(id,account_id,version,type,action,record_refs,created_at,data) AS (VALUES "+",".join(values)+"), "
def query(sql):
    return fixture()+sql.strip().removeprefix("WITH ").replace("chajayou.operations","fixture")
def run():
    with psycopg.connect(os.environ["DB_DSN"],sslmode="verify-full",sslrootcert="/etc/ssl/certs/rds-global-bundle.pem",connect_timeout=4) as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            cur.execute("SET LOCAL statement_timeout = '2s'")
            results=[]
            for sql in (OLD,q.QUANTILE_SQL):
                start=time.monotonic()
                cur.execute(query(sql),(24,))
                results.append(cur.fetchone())
                print("fixture query milliseconds",round((time.monotonic()-start)*1000,2))
            assert results[0]==results[1], results
            assert results[0][0]==4 and results[0][1]==10 and abs(float(results[0][2])-18.5)<1e-6, results
            print("fixture parity PASS",results[0])
if __name__=="__main__": run()
