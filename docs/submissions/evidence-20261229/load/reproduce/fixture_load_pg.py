"""Explicit opt-in ASGI + real disposable PostgreSQL + deterministic port load.
No actual network adapter, Google verifier, storage service, AI provider or platform.
Only invoked by fixture-load workflow; not collected by default.
"""
import csv
import json
import os
import platform
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

import psycopg
from psycopg.types.json import Jsonb
from fastapi.testclient import TestClient
from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.adapters.postgres.migrate import _material_purpose_ddl, _material_filename_ddl
from app.config import load_settings
from app.main import create_app
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField
from app.services.container import Services
from app.services.identity.service import IdentityService
from app.services.write_projection import LessonTextMapping
from tests.r03.test_external_read import Browser, ReadSupport
from tests.r03.test_files_api import BASE, PNG, sha
from tests.r03.test_lesson_api_postgres import ENV, ORIGIN
from tests.r03.fakes import FakeStorage
from tests.r05.conftest import pg_conninfo
from tests.test_backend_user_flow import ApprovedFixtureConverter, TITLE

STAGES={"C1":(5,300,2),"C2":(10,600,4),"D1":(1,180,None),"D2":(2,180,None),
        "D5":(5,180,None),"D10":(10,180,None),"D20":(20,180,None),"D20_LONG":(20,600,None),"SMOKE":(1,1,None)}
def p95(values):
    return sorted(values)[max(0,__import__("math").ceil(len(values)*.95)-1)] if values else None

def test_fixture_load(pg_conninfo):
    assert os.environ.get("CHAJA_FIXTURE_LOAD")=="1"
    assert psycopg.conninfo.conninfo_to_dict(pg_conninfo)["host"] in {"localhost","127.0.0.1"}
    stage=os.environ["CHAJA_FIXTURE_STAGE"]; vus,duration,rate=STAGES[stage]
    output=Path(os.environ["CHAJA_FIXTURE_ARTIFACT"]);output.mkdir(parents=True,exist_ok=True)
    factory=PostgresUnitOfWorkFactory(PostgresSettings(conninfo=pg_conninfo))
    settings=load_settings({**ENV,"EXTERNAL_EXECUTION_ENABLED":"true","MATERIALS_BASE_URL":BASE})
    storage=FakeStorage(); browser=Browser(); attempts={}; lock=threading.Lock()
    # Synthetic reference; no actual origin can be reached by the injected ports.
    origins=("https://platform.invalid","https://second.invalid")
    with psycopg.connect(pg_conninfo,autocommit=True) as conn:
        conn.execute("SET search_path = chajayou, pg_catalog")
        # Existing pg_conninfo creates V12. Apply the deployed V13/V14 pinned DDL only in this disposable DB.
        with conn.transaction():
            conn.execute(_material_purpose_ddl(), prepare=False)
            conn.execute(_material_filename_ddl(), prepare=False)
        ids=[conn.execute("INSERT INTO chajayou.platforms(version,name,is_supported,homepage_url,reference) VALUES (1,%s,true,%s,%s) RETURNING id",
                          (f"Fixture{i}",origin,Jsonb({"version":1,"pages":[{"page_url":origin+"/lessons","items":[]}]}))).fetchone()[0] for i,origin in enumerate(origins)]
    def execute(command,reference):
        with lock:
            attempts[command.claim_record_id]=attempts.get(command.claim_record_id,0)+1
        if command.target.platform_id==ids[1]:
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="response_lost")
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,
                               origins[0]+"/lessons/"+str(command.claim_record_id),command.expected_effects,
                               (ObservedField("title",FieldState.PRESENT,TITLE,"fixture:title"),))
    browser.execute=execute
    services=Services(uow_factory=factory,google_verifier=None,storage=storage,
                      external_access=browser,external_commands=browser,support_policy=ReadSupport(),
                      converter=ApprovedFixtureConverter(),write_admission=lambda *a:True,
                      write_text_mappings=tuple(LessonTextMapping(i,1,"sha256:fixture-rules","title") for i in ids))
    app=create_app(settings,services)
    users=[]
    for _ in range(vus):
        with factory() as uow:
            account=uow.accounts.create("fixture-load-"+uuid4().hex)
            assert account is not None and uow.commit().value=="committed"
        token,csrf=IdentityService(services,settings).codec.issue(account.id,datetime.now(UTC))
        users.append((account.id,token,csrf))
    rows=[]; flows=[]; samples=[]; effects={'confirmed':0,'unknown':0}; terminal_expected=0; w03_accepted=0; concurrency={'http_active':0,'http_peak':0,'workflow_active':0,'workflow_peak':0}; stopped=threading.Event(); finished=threading.Event(); start=time.monotonic(); slot=start
    def resources():
        last=None
        while not finished.is_set():
            try:
                mem=dict(x.split()[:2] for x in Path("/proc/meminfo").read_text().splitlines())
                mem_gib=int(mem["MemAvailable:"])/1048576
                cpu=[int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:]]
                now=(sum(cpu[:8]),cpu[3])
                cpu_pct=None if last is None else 100*(1-(now[1]-last[1])/max(1,now[0]-last[0]))
                last=now
                with psycopg.connect(pg_conninfo,connect_timeout=3,autocommit=True) as conn:
                    conn.execute("SET statement_timeout = '2s'")
                    version=conn.execute("SHOW server_version").fetchone()[0]
                    connections=conn.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database()").fetchone()[0]
                samples.append(dict(offset_s=round(time.monotonic()-start,3),memory_available_gib=mem_gib,cpu_pct=cpu_pct,db_connections=connections,postgres_version=version))
                if mem_gib<1 or connections>80 or len(samples)>=3 and all(x["cpu_pct"] is not None and x["cpu_pct"]>80 for x in samples[-2:]):
                    stopped.set();break
            except Exception as exc:
                samples.append({"error":type(exc).__name__});stopped.set();break
            finished.wait(10)
    resource_thread=threading.Thread(target=resources,daemon=True)
    resource_thread.start()
    wave=threading.Barrier(vus,timeout=15) if stage.startswith('D') else None
    def worker(idx):
        nonlocal slot
        account,token,csrf=users[idx]
        client=TestClient(app,base_url=ORIGIN,raise_server_exceptions=False)
        client.cookies.set("session",token,domain="testserver.local",path="/")
        client.cookies.set("XSRF-TOKEN",csrf,domain="testserver.local",path="/")
        headers={"Origin":ORIGIN,"X-CSRF-Token":csrf}
        def request(method,path,label,expected,body=None):
            t=time.monotonic()
            with lock:
                concurrency["http_active"]+=1
                concurrency["http_peak"]=max(concurrency["http_peak"],concurrency["http_active"])
            try:resp=client.request(method,path,headers=headers,**({"json":body} if body is not None else {}))
            finally:
                with lock:concurrency["http_active"]-=1
            ms=(time.monotonic()-t)*1000
            with lock: rows.append(dict(route=label,status=resp.status_code,expected=expected,ms=round(ms,3)))
            if resp.status_code!=expected or ms>5000:
                raise AssertionError("request failed/slow:"+label+":"+str(resp.status_code))
            return resp
        def flow():
            nonlocal terminal_expected,w03_accepted
            if stage.startswith("C") or stage=="SMOKE":
                files=[]
                for purpose in ("cover_image","detail_image"):
                    r=request("POST","/materials/uploads","F01",201,{"size_bytes":len(PNG),"media_type":"image/png","sha256":sha(PNG)}).json()["data"]
                    with lock:storage.put_staging(account,UUID(r["file_id"]),PNG,"image/png")
                    files.append(dict(url=r["url"],targets=["/latest/lesson"],purpose=purpose))
                lid=request("POST","/lessons","L01",201,{"snapshot_type":"draft","content":{"lesson":{"title":"draft"}}, "materials":[]}).json()["data"]["lesson_id"]
                request("PUT",f"/lessons/{lid}/latest","L05",200,{"content":{"lesson":{"title":TITLE}},"materials":files})
                r=request("GET",f"/lessons/{lid}","L03",200).json()["data"];assert r["latest"]["lesson"]["title"]==TITLE
                request("PUT",f"/lessons/{lid}/latest","L05-edit",200,{"content":{"lesson":{"title":TITLE+" edit"}},"materials":files})
                with factory() as uow:
                    row=uow.lessons.get(UUID(lid),account);assert row.latest["lesson"]["title"]==TITLE+" edit" and len(row.materials)==2
                request("DELETE",f"/lessons/{lid}","L06",200)
                request("GET",f"/lessons/{lid}","L03-deleted",404)
                # W01 multi-target uses independent material-free lesson; no guessed media mapping.
                lid=request("POST","/lessons","L01-W01",201,{"snapshot_type":"latest","content":{"lesson":{"title":TITLE}},"materials":[]}).json()["data"]["lesson_id"]
                targets=[{"lesson_id":lid,"platform_id":i} for i in ids]
                r=request("POST","/preparations","W01-two-platform",200,{"operation":"CREATE","targets":targets}).json()["data"]
                assert len(r["targets"])==2 and all(t["executable"] for t in r["targets"])
                request("DELETE",f"/lessons/{lid}","L06-W01",200)
            if stage.startswith("D") or stage=="SMOKE":
                request("PATCH","/account/settings","A05",200,{"background_access":True})
                lid=request("POST","/lessons","L01",201,{"snapshot_type":"latest","content":{"lesson":{"title":TITLE}},"materials":[]}).json()["data"]["lesson_id"]
                targets=[{"lesson_id":lid,"platform_id":i} for i in ids]
                r=request("POST","/preparations","W01",200,{"operation":"CREATE","targets":targets}).json()["data"]
                assert all(t["executable"] for t in r["targets"])
                body={"preparation_id":r["preparation_id"],"targets":targets}
                accepted=request("POST","/executions","W03",202,body)
                with lock:w03_accepted+=1
                result=request("GET",accepted.headers["location"],"W04",200).json()["data"]["results"]
                assert {i["platform_id"]:i["external_effect"] for i in result}=={ids[0]:"confirmed",ids[1]:"unknown"}
                with lock:
                    terminal_expected+=1
                    for entry in result: effects[entry["external_effect"]]+=1
                repeated=request("POST","/executions","W03-repeat",202,body)
                assert repeated.json()==accepted.json()
                with factory() as uow:
                    row=uow.lessons.get(UUID(lid),account);assert len(row.applied)==1 and row.applied[0]["platform_id"]==ids[0]
                read=request("POST","/external-targets/observe","W02",202,{"targets":[{"platform_id":ids[0]}]})
                read_result=request("GET",read.headers["location"],"W04-read",200).json()["data"]
                assert read_result.get("status")=="ended"
        next_due=start
        try:
            if wave is not None: wave.wait()
            while not stopped.is_set():
                if rate:
                    with lock: due=max(slot,time.monotonic());slot=due+60/rate
                else:due=max(next_due,time.monotonic())
                if due>=start+duration and stage!="SMOKE":break
                if stopped.wait(max(0,due-time.monotonic())):break
                t=time.monotonic()
                # Schedule from actual start, never catch up missed slots.
                if not rate: next_due=t+60
                with lock:
                    concurrency['workflow_active']+=1
                    concurrency['workflow_peak']=max(concurrency['workflow_peak'],concurrency['workflow_active'])
                try:
                    flow()
                    with lock:flows.append(dict(vu=idx,start_s=round(t-start,3),ms=round((time.monotonic()-t)*1000,3),ok=True))
                except Exception as exc:
                    with lock:flows.append(dict(vu=idx,start_s=round(t-start,3),ms=round((time.monotonic()-t)*1000,3),ok=False,reason=type(exc).__name__))
                    stopped.set();break
                finally:
                    with lock:concurrency['workflow_active']-=1
                if stage=="SMOKE":break
        finally:client.close()
    with ThreadPoolExecutor(max_workers=vus) as pool:list(pool.map(worker,range(vus)))
    # Include the final paced idle interval in the sustained observation window.
    if stage!="SMOKE" and not stopped.is_set(): stopped.wait(max(0,start+duration-time.monotonic()))
    finished.set();resource_thread.join(timeout=5)
    (output/"workflows.json").write_text(json.dumps(flows,indent=2))
    (output/"resources.json").write_text(json.dumps(samples,indent=2))
    with (output/"requests.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["route","status","expected","ms"]);w.writeheader();w.writerows(rows)
    result=dict(stage=stage,release=os.environ.get("GITHUB_SHA"),runner=platform.python_version(),transport="ASGI TestClient, not wire HTTP",
                database="disposable PostgreSQL real UOW, V12 baseline + exact V13/V14 material migrations",w03_latency_scope="ASGI response includes BackgroundTasks; not wire acceptance latency",w03_accepted=w03_accepted,w04_expected_terminal=terminal_expected,mock_effects=effects,external_adapter="deterministic in-process fixture",storage="fake",ai_calls=0,real_external_calls=0,
                vus=vus,duration_s=duration,actual_s=time.monotonic()-start,resource_stop=stopped.is_set(),workflows=len(flows),completed=sum(f["ok"] for f in flows),
                requests=len(rows),throughput_rps=len(rows)/max(time.monotonic()-start,.001),workflow_throughput_per_min=len(flows)*60/max(time.monotonic()-start,.001),peak_http_concurrency=concurrency['http_peak'],peak_workflow_concurrency=concurrency['workflow_peak'],expected_responses=sum(r["status"]==r["expected"] for r in rows),p95_ms=p95([r["ms"] for r in rows]),
                workflow_p95_ms=p95([r["ms"] for r in flows]),mock_write_attempts=len(attempts),duplicate_claims=sum(v>1 for v in attempts.values()),
                routes={k:dict(count=len(g),p95_ms=p95([r["ms"] for r in g])) for k in sorted({r["route"] for r in rows}) for g in [[r for r in rows if r["route"]==k]]})
    (output/"summary.json").write_text(json.dumps(result,indent=2))
    assert not stopped.is_set(), "resource or flow safety gate stopped"
    assert samples and "postgres_version" in samples[0]
    assert p95([r["ms"] for r in rows])<=2000
    assert flows and all(f["ok"] for f in flows), "fixture flow failed; inspect non-sensitive summary"
    if stage.startswith("D"):
        for vu in range(vus):
            offsets=sorted(f["start_s"] for f in flows if f["vu"]==vu)
            assert all(b-a>=59.999 for a,b in zip(offsets,offsets[1:])), "per-user pacing violated"
    assert not any(v!=1 for v in attempts.values())
    assert len(attempts)==(2*len(flows) if stage.startswith('D') or stage=='SMOKE' else 0), 'unexpected mock effect attempts'
