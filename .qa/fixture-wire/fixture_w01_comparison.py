"""Paired W01 wire test; exact app entry, PG17 disposable, synthetic inputs."""
import asyncio,json,math,multiprocessing as mp,os,re,ssl,tempfile,time
from pathlib import Path
from uuid import uuid4
from devtools.fixture_load_wire import require_fixture_isolation,disposable_db,drop_db,fixture_certificate,serve,percentile

async def driver(manifest,cert):
    import httpx
    origin,platforms,sessions,token=manifest
    ctx=ssl.create_default_context(cafile=cert)
    async with httpx.AsyncClient(base_url=origin,verify=ctx,trust_env=False,timeout=5) as probe:
        for _ in range(100):
            try:
                if (await probe.get("/health")).status_code==200: break
            except httpx.HTTPError: pass
            await asyncio.sleep(.1)
        else: raise RuntimeError("API startup")
        async def metrics():
            r=await probe.get("/_internal/metrics",headers={"Authorization":"Bearer "+token})
            assert r.status_code==200
            results={}
            for line in r.text.splitlines():
                m=re.fullmatch(r'(domain_duration_seconds|db_query_duration_seconds)_bucket\{([^}]+)\}\s+([0-9.eE+\-]+)',line)
                if not m: continue
                metric,raw,count=m.groups()
                labels=dict(re.findall(r'([a-z_]+)="([^"]*)"',raw))
                bucket=labels.pop("le")
                key=metric+"/"+"/".join(v for k,v in sorted(labels.items()))
                results.setdefault(key,{})[float("inf") if bucket=="+Inf" else float(bucket)]=float(count)
            return results
        clients=[]; lids=[]; targets=[]
        for account,lid,session,csrf in sessions[:20]:
            clients.append(httpx.AsyncClient(base_url=origin,verify=ctx,trust_env=False,timeout=5,
              headers={"Origin":origin,"X-CSRF-Token":csrf,"Cookie":f"session={session}; XSRF-TOKEN={csrf}"}))
            lids.append(lid)
            targets.append([{"lesson_id":lid,"platform_id":p} for p in platforms])
        async def request(i,method,path,status,payload=None):
            r=await clients[i].request(method,path,**({"json":payload} if payload is not None else {}))
            assert r.status_code==status, (path,r.status_code)
            return r
        async def prepare(i,op="CREATE",selected=None):
            return await request(i,"POST","/preparations",200,{"operation":op,"targets":selected or targets[i]})
        async def poll(i,loc):
            for _ in range(100):
                data=(await request(i,"GET",loc,200)).json()["data"]
                if data["status"]=="ended": return data
                await asyncio.sleep(.1)
            raise RuntimeError("W04 timeout")
        try:
            await asyncio.gather(*(request(i,"PATCH","/account/settings",200,{"background_access":True}) for i in range(20)))
            before=await metrics()
            async def task(i):
                t=time.monotonic()
                r=await prepare(i)
                dt=(time.monotonic()-t)*1000
                d=r.json()["data"]
                assert "preparation_id" in d and len(d["targets"])==3 and all(x["executable"] for x in d["targets"])
                return dt,d["preparation_id"]
            t=time.monotonic()
            values=await asyncio.gather(*(task(i) for i in range(20)))
            wall=time.monotonic()-t
            after=await metrics()
            hist={}
            for key,end in after.items():
                first=before.get(key,{})
                delta={b:n-first.get(b,0) for b,n in end.items()}
                count=delta.get(float("inf"),0)
                if count<=0: continue
                bound=next((b for b,v in sorted(delta.items()) if v>=math.ceil(.95*count)),float("inf"))
                hist[key]={"calls":int(count),"p95_upper_s":bound if math.isfinite(bound) else None}
            vals=[x[0] for x in values]
            # Negative owner case must never produce executable platform work.
            foreign=(await prepare(0,selected=targets[1])).json()["data"]
            assert "preparation_id" not in foreign and not any(x["executable"] for x in foreign["targets"])
            # Mutate the lesson after W01; W03 must refuse stale pinned input.
            await request(0,"PUT",f"/lessons/{lids[0]}/latest",200,
                          {"content":{"lesson":{"title":"Changed "+uuid4().hex[:10]}},"materials":[]})
            await request(0,"POST","/executions",409,{"preparation_id":values[0][1],"targets":targets[0]})
            # The unchanged owned preparation still succeeds via actual W03/04.
            body={"preparation_id":values[1][1],"targets":targets[1]}
            created=await request(1,"POST","/executions",202,body)
            result=await poll(1,created.headers["location"])
            assert len(result["results"])==3 and all(x["external_effect"]=="confirmed" for x in result["results"])
            retry=await request(1,"POST","/executions",202,body)
            assert retry.json()==created.json()
            detail=(await request(1,"GET",f"/lessons/{lids[1]}",200)).json()["data"]
            urls={x["url"] for x in detail["applied"]}
            assert len(urls)==3
            read=await request(1,"POST","/external-targets/observe",202,{"targets":[{"platform_id":p} for p in platforms],"allow_login":False})
            observed=await poll(1,read.headers["location"])
            assert urls<={x["url"] for r in observed["results"] for x in r["items"]}
            deletion=(await prepare(1,op="DELETE")).json()["data"]
            assert all(x["executable"] for x in deletion["targets"])
            deleted=await request(1,"POST","/executions",202,{"preparation_id":deletion["preparation_id"],"targets":targets[1]})
            result=await poll(1,deleted.headers["location"])
            assert all(x["external_effect"]=="confirmed" for x in result["results"])
            read=await request(1,"POST","/external-targets/observe",202,{"targets":[{"platform_id":p} for p in platforms],"allow_login":False})
            observed=await poll(1,read.headers["location"])
            assert urls.isdisjoint({x["url"] for r in observed["results"] for x in r["items"]})
            detail=(await request(1,"GET",f"/lessons/{lids[1]}",200)).json()["data"]
            assert not detail["applied"] and detail["latest"]
            return {"concurrency":20,"success":20,"p95_ms":percentile(vals,.95),"p99_ms":percentile(vals,.99),
                    "elapsed_s":wall,"module_sql_histograms":hist,
                    "security":["foreign-owner-blocked","stale-lesson-pin-W03-rejected","correct-execution","duplicate-replay-no-effect","delete-and-reread"]}
        finally:
            await asyncio.gather(*(c.aclose() for c in clients))

def main():
    sha=os.environ.get("CHAJA_FIXTURE_CANDIDATE_SHA","")
    assert sha=="1f2b35fde801c98ba2f32179d11f5f7136fa8887"
    variant=os.environ.get("CHAJA_FIXTURE_VARIANT")
    assert variant in ("baseline_w01","candidate_request_snapshot")
    admin=require_fixture_isolation(); db,dsn=disposable_db(admin)
    ctx=mp.get_context("spawn"); receiver,sender=ctx.Pipe(duplex=False); stop=ctx.Event(); child=None
    result={"candidate_sha":sha,"variant":variant,"actual_model_calls":0,"external_calls":0,"failure":None}
    try:
        with tempfile.TemporaryDirectory(prefix="allio-w01-") as tmp:
            cert,key=fixture_certificate(Path(tmp))
            child=ctx.Process(target=serve,args=(dsn,20,cert,key,.05,sender,stop))
            child.start();sender.close()
            assert receiver.poll(60)
            result.update(asyncio.run(driver(receiver.recv(),cert)))
            stop.set();child.join(30)
            assert not child.is_alive() and receiver.poll(5)
            counts=receiver.recv();result.update(counts)
            assert counts["mock_write_claims"]==counts["mock_confirmed"]==6
            assert counts["duplicate_claims"]==counts["mock_remaining"]==0
    except Exception as exc:
        result["failure"]=type(exc).__name__
        raise
    finally:
        stop.set()
        if child and child.is_alive():child.terminate();child.join(10)
        Path("/artifacts/w01-comparison.json").write_text(json.dumps(result,indent=2),encoding="utf8")
        drop_db(admin,db)
if __name__=="__main__":main()
