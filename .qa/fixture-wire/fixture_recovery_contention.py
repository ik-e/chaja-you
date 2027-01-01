"""QA-only app single-flight service contention with real disposable PostgreSQL.
No model, external browser, real accounts, or external network. Distinct worker
factories and synthetic command IDs. This is a direct production service-path
test, not a W03 HTTP request; wire API tests are separate.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from threading import Event, Lock
from time import monotonic, sleep
import json,math,os,sys
from uuid import uuid4

from devtools.fixture_load_wire import require_fixture_isolation,disposable_db,drop_db

def run_case(dsn,n,mode):
    from app.adapters.postgres import PostgresSettings,PostgresUnitOfWorkFactory
    from app.observability.service_metrics import METRICS
    from app.ports.external import EffectState
    from app.services.operations import structure_recovery as shared
    from app.services.operations.recovery_execution import _singleflight_native
    from app.services.operations.digest import canonical_digest
    from tests.r05.test_structure_recovery_postgres import OwnWorker,command,evidence
    counts=Counter(); guard=Lock()
    workers=[OwnWorker(f"synthetic-{i}") for i in range(n+1)]
    commands=[command(1000+i,2000+i) for i in range(n+1)]
    key=canonical_digest(str(uuid4()))
    started=Event(); release=Event()
    joined=[Event() for _ in range(n)]
    times=[None]*(n+1)
    results=[None]*(n+1)

    class CountedFactory:
        def __init__(self,idx):
            self.idx=idx
            self.base=PostgresUnitOfWorkFactory(PostgresSettings(conninfo=dsn))
        @contextmanager
        def __call__(self):
            with guard:
                counts[("uow",self.idx)]+=1
            with self.base() as uow:
                repo=uow.operations
                for name in ("find_requests","find_by_first_ref","append","get"):
                    fn=getattr(repo,name)
                    def counted(*args,_fn=fn,_name=name,**kwargs):
                        with guard:
                            counts[(_name,self.idx)]+=1
                        return _fn(*args,**kwargs)
                    setattr(repo,name,counted)
                yield uow
    factories=[CountedFactory(i) for i in range(n+1)]
    def snapshot():
        with METRICS.lock:
            return {k:list(v) for k,v in METRICS.histograms.items() if k[0]=="db_query_duration_seconds"}
    before=snapshot()
    def lead(i):
        with guard:
            counts[("representative_callback",i)]+=1
        if i:
            raise AssertionError("follower attempted representative")
        started.set()
        if not release.wait(15):
            raise AssertionError("representative release timeout")
        state={"fast":EffectState.CONFIRMED,"slow":EffectState.CONFIRMED,
               "failed":EffectState.FAILED,"unknown":EffectState.UNKNOWN,"near":EffectState.CONFIRMED}[mode]
        return evidence(commands[i],state)
    def hold(i):
        with guard:
            counts[("hold",i)]+=1
        return evidence(commands[i],EffectState.NOT_REACHED)
    def execute(i):
        with guard:
            counts[("native_callback",i)]+=1
        return evidence(commands[i],EffectState.CONFIRMED)
    def task(i):
        if i:
            event=joined[i-1]
            def active():
                event.set()
                return True
            workers[i].is_active=active
        t=monotonic()
        result=_singleflight_native(factories[i],key,commands[i],workers[i],
                    lambda:lead(i),lambda:hold(i),lambda:execute(i))
        times[i]=monotonic()-t
        results[i]=result
        return result
    with ThreadPoolExecutor(max_workers=n+1) as executor:
        representative=executor.submit(task,0)
        assert started.wait(10), "leader admission did not start"
        followers=[executor.submit(task,i) for i in range(1,n+1)]
        deadline=monotonic()+10
        all_joined=all(e.wait(max(0,deadline-monotonic())) for e in joined)
        try:
            assert all_joined, "followers did not join pending marker"
            if mode=="slow":
                # Followers finish bounded waits before the representative is released.
                for future in followers:
                    assert future.result(timeout=10).effect is EffectState.NOT_REACHED
            elif mode=="near":
                sleep(4.1)
            else:
                sleep(.05)
        finally:
            release.set()
        representative.result(timeout=15)
        for future in followers:
            future.result(timeout=15)
    expected={"fast":EffectState.CONFIRMED,"slow":EffectState.CONFIRMED,
              "failed":EffectState.FAILED,"unknown":EffectState.UNKNOWN,"near":EffectState.CONFIRMED}
    assert results[0].effect is expected[mode]
    assert all(r.claim_record_id==cmd.claim_record_id for r,cmd in zip(results,commands))
    wanted=EffectState.CONFIRMED if mode in ("fast","near") else EffectState.NOT_REACHED
    assert all(r.effect is wanted for r in results[1:])
    assert sum(v for (kind,_),v in counts.items() if kind=="representative_callback")==1
    assert sum(v for (kind,_),v in counts.items() if kind=="native_callback")== (n if mode in ("fast","near") else 0)
    assert all([x["tool_name"] for x in w.calls]==(["observe","propose_runtime_binding"] if mode in ("fast","near") else []) for w in workers[1:])
    assert max(times[1:])<=10, "bounded wait exceeded test ceiling"
    with factories[0].base() as uow:
        rows=uow.operations.find_requests(None,shared.ACTION,{"change_key":key})
        assert len(rows)==1 and rows[0].account_id is None
    after=snapshot()
    from app.observability.metrics import _BUCKETS
    sql={}
    for (metric,labels),end in after.items():
        prior=before.get((metric,labels),[0]*len(end))
        delta=[b-a for a,b in zip(prior,end)]
        count=delta[-2]
        if not count: continue
        bound=next((bucket for bucket,value in zip(_BUCKETS,delta) if value>=math.ceil(count*.95)),None)
        sql["/".join(v for _,v in labels)]={"calls":int(count),"p95_upper_s":bound,"total_s":delta[-1]}
    repo={}
    for kind in sorted({kind for kind,_ in counts}):
        fs=[counts[(kind,i)] for i in range(1,n+1)]
        repo[kind]={"representative":counts[(kind,0)],"followers_total":sum(fs),
                    "follower_min":min(fs),"follower_max":max(fs)}
    elapsed=sorted(times[1:])
    return {"followers":n,"representative_mode":mode,"representative_effect":results[0].effect.value,
            "confirmed_followers":sum(r.effect is EffectState.CONFIRMED for r in results[1:]),
            "held_followers":sum(r.effect is EffectState.NOT_REACHED for r in results[1:]),
            "follower_p95_s":elapsed[math.ceil(n*.95)-1],"follower_max_s":max(elapsed),
            "representative_s":times[0],"repo_calls":repo,"sql_metrics":sql,
            "shared_request_count":1,"model_stub_callbacks":1,"actual_model_calls":0,"external_calls":0}

def main():
    artifact=Path("/artifacts/recovery-contention.json")
    sha=os.environ.get("CHAJA_FIXTURE_CANDIDATE_SHA","")
    assert sha=="1f2b35fde801c98ba2f32179d11f5f7136fa8887"
    variant=os.environ.get("CHAJA_FIXTURE_VARIANT")
    assert variant in ("baseline_fixed_poll","candidate_backoff")
    admin=require_fixture_isolation()
    db,dsn=disposable_db(admin)
    cases=[]
    failed=None
    try:
        for n in (2,10,25):
            for mode in ("fast","near","slow","failed","unknown"):
                cases.append(run_case(dsn,n,mode))
    except Exception as exc:
        failed=type(exc).__name__
        raise
    finally:
        artifact.write_text(json.dumps({"candidate_sha":sha,"variant":variant,"scope":"direct production _singleflight_native with real disposable PostgreSQL; synthetic callbacks",
                    "cases":cases,"failed":failed,"actual_model_calls":0,"external_calls":0},indent=2),encoding="utf8")
        drop_db(admin,db)
    print("Recovery contention: 15/15 synthetic same-key cases verified.")
if __name__=="__main__":
    main()
