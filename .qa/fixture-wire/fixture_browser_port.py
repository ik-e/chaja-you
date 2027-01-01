"""Isolated synthetic browser port for actual wire lifecycle QA.

Only local routed synthetic HTML: real product headless profile opener + DOM
interactions. No network, actual platform, WSS, model or credentials.
"""
from contextlib import contextmanager
from pathlib import Path
from threading import Lock,Thread,Event
from time import monotonic, time, sleep
import html
import json
import tempfile
import hashlib

class FixtureBrowserPort:
    def __init__(self, ids, origins, target_sec, artifact_dir, unknown_account):
        from app.adapters.profile_store import FileSystemProfileStore
        from app.adapters.browser.session import profile_opener, BrowserSettings
        self.ids=ids
        self.origins=origins
        self.target_sec=target_sec
        self.unknown_account=unknown_account
        self.lock=Lock()
        from app.adapters.browser.admission import BrowserAdmission
        self.admission=BrowserAdmission(capacity=2,wait_seconds=15,max_waiters=8)
        self.active=0
        self.peak=0
        self.inventory={}
        self.attempts={}
        self.effects=[]
        self.profile_root=Path(tempfile.mkdtemp(prefix="fixture-browser-",dir="/var/lib/chajayou/browser-profiles"))
        self.store=FileSystemProfileStore(self.profile_root)
        self.opener=profile_opener(self.store,BrowserSettings(headless=True,virtual_display=False,block_service_workers=True))
        self.art=Path(artifact_dir)/"browser-jobs.jsonl"
        self.art.touch()
        self.stop_file=Path(artifact_dir)/"resource-stop.txt"
        self.completed=0
        self.profiles=set()
        self.monitor_stop=Event()
        self.monitor_thread=Thread(target=self.monitor,daemon=True)
        self.monitor_thread.start()

    def monitor(self):
        c=Path("/sys/fs/cgroup")
        path=self.art.parent/"browser-resource.jsonl"
        previous=None;hot=0
        try:
            while not self.monitor_stop.wait(1):
                now=time()
                memory=int((c/"memory.current").read_text()); limit=int((c/"memory.max").read_text())
                pids=int((c/"pids.current").read_text()); pmax=int((c/"pids.max").read_text())
                cpu=dict((k,int(v)) for k,v in (line.split() for line in (c/"cpu.stat").read_text().splitlines()))
                pe=dict((k,int(v)) for k,v in (line.split() for line in (c/"pids.events").read_text().splitlines()))
                row={"epoch_s":now,"mem_current":memory,"mem_max":limit,"pids_current":pids,"pids_max":pmax,
                     "pids_events_max":pe.get("max",0),"cpu_usage_usec":cpu["usage_usec"],
                     "throttled_usec":cpu.get("throttled_usec",0),"cpu_pct_of_quota":None,"cpu_quota":float((c/"cpu.max").read_text().split()[0])/float((c/"cpu.max").read_text().split()[1]),
                     **self.admission.snapshot()}
                # Numeric aggregate memory accounting only; no filenames, cookies, or process argv.
                stat=dict((k,int(v)) for k,v in (line.split() for line in (c/"memory.stat").read_text().splitlines()))
                for k in ("anon","file","shmem","kernel","kernel_stack","pagetables","slab","slab_reclaimable","slab_unreclaimable","inactive_file","active_file","sock"):
                    row["mem_stat_"+k]=stat.get(k,0)
                events=dict((k,int(v)) for k,v in (line.split() for line in (c/"memory.events").read_text().splitlines()))
                for k in ("high","max","oom","oom_kill"):
                    row["mem_events_"+k]=events.get(k,0)
                status=Path("/proc/self/status").read_text().splitlines()
                for line in status:
                    if line.startswith(("VmRSS:","RssAnon:","RssFile:","RssShmem:","Threads:")):
                        key,value=line.split(":",1)
                        row["self_"+key]=int(value.split()[0])*(1 if key=="Threads" else 1024)
                if (c/"pids.peak").is_file():row["pids_peak"]=int((c/"pids.peak").read_text())
                if previous:
                    row["cpu_pct_of_quota"]=(row["cpu_usage_usec"]-previous["cpu_usage_usec"])/1e6/(now-previous["epoch_s"])/row["cpu_quota"]*100
                    hot=hot+1 if row["cpu_pct_of_quota"]>=80 else 0
                previous=row
                with path.open("a",encoding="utf8") as f:f.write(json.dumps(row,separators=(",",":"))+"\n")
                if not self.stop_file.exists():
                    reason = "browser_memory_80_percent" if memory/limit>=.8 else "browser_tasks_80_percent" if pids/pmax>=.8 else "browser_kernel_task_limit" if pe.get("max",0)>0 else "browser_cpu_sustained_80_percent_5s" if hot>=5 else None
                    if reason:self.stop_file.write_text(reason)
        except Exception:
            self.stop_file.write_text("browser resource telemetry failure")


    def _record(self,row):
        with self.lock:
            with self.art.open("a",encoding="utf8") as f:
                f.write(json.dumps(row,separators=(",",":"))+"\n")

    @contextmanager
    def context(self,owner,platform,work,kind):
        from playwright.sync_api import sync_playwright
        queued=monotonic(); row={"epoch_s":time(),"kind":kind,"queue_s":None,"launch_s":None,
            "login_wait_s":0.0,"processing_s":None,"cleanup_s":None,"occupancy_s":None,
            "success":False,"error":None,"active_at_start":None}
        taken=False;ctx=None;opened=None;process=None;slot=None
        try:
            if self.stop_file.exists():
                raise RuntimeError("resource_guard")
            slot=self.admission.slot((owner,0))
            slot.__enter__();taken=True
            row["queue_s"]=monotonic()-queued
            if not taken or self.stop_file.exists():
                raise RuntimeError("admission_queue")
            opened=monotonic()
            with self.lock:
                self.profiles.add((owner,platform))
                self.active+=1
                self.peak=max(self.peak,self.active)
                row["active_at_start"]=self.active
            with sync_playwright() as pw:
                origin=self.origins[self.ids.index(platform)]
                host=origin.split("://",1)[1]
                ctx=self.opener(pw,owner,platform,work,frozenset({host}))
                row["launch_s"]=monotonic()-opened
                try:
                    # Persistent synthetic marker only; cross-owner marker impossible
                    # without profile contamination. No marker persisted to evidence.
                    marker=hashlib.sha256(f"{owner}:{platform}:fixture".encode()).hexdigest()
                    values=[c["value"] for c in ctx.cookies(origin) if c["name"]=="fixture_owner"]
                    assert not values or values==[marker],"profile owner mismatch"
                    if not values:
                        ctx.add_cookies([{"name":"fixture_owner","value":marker,"url":origin}])
                        # Local login UX dwell only, never a real platform authentication.
                        lt=monotonic();sleep(.10);row["login_wait_s"]=monotonic()-lt
                    page=ctx.pages[0] if ctx.pages else ctx.new_page()
                    process=monotonic()
                    yield ctx,page,origin
                    row["processing_s"]=monotonic()-process
                    row["success"]=True
                finally:
                    ct=monotonic()
                    if ctx is not None:ctx.close()
                    row["cleanup_s"]=monotonic()-ct
            with self.lock:self.completed+=1
        except Exception as exc:
            row["error"]=type(exc).__name__
            if not self.stop_file.exists():self.stop_file.write_text("browser job failure")
            raise
        finally:
            if taken:
                if opened is not None:
                    row["occupancy_s"]=monotonic()-opened
                    with self.lock:self.active-=1
                slot.__exit__(None,None,None)
            self._record(row)

    def observe_access(self, owner, target, purpose, work):
        from datetime import datetime,UTC
        from app.ports.external import AccessObservation,Tri
        # Synthetic fixture authorization metadata; actual login not claimed.
        return AccessObservation(Tri.NO,Tri.YES,Tri.YES,Tri.YES,datetime.now(UTC))
    observe_access_existing=observe_access

    def observe(self,owner,target,scope,ref,work):
        from datetime import datetime,UTC
        from app.ports.external import ObservationEvidence,ObservationStatus
        pid=target.platform_id
        with self.lock:
            snapshot=list(self.inventory.get((owner,pid),{}).items())
        # Browser reads synthetic UI generated from independent fixture inventory.
        with self.context(owner,pid,None,"READ") as (ctx,page,origin):
            cards="".join(f'<article data-url="{html.escape(url,quote=True)}"><h2>{html.escape(title)}</h2></article>' for url,title in snapshot)
            body="<!doctype html><meta charset=utf-8><title>Fixture inventory</title>"+cards
            ctx.route("**/*",lambda route: route.fulfill(status=200,content_type="text/html",body=body) if route.request.url==origin+"/inventory" else route.abort())
            page.goto(origin+"/inventory",wait_until="domcontentloaded",timeout=15000)
            observed=[(str(e.get_attribute("data-url")),e.locator("h2").inner_text()) for e in page.locator("article[data-url]").all()]
            assert observed==snapshot
        now=datetime.now(UTC)
        items=[{"url":url,"title":title,"observation":{
            "registration_status":{"state":"present","value":"active","observed_at":now.isoformat()},
            "exposure_status":{"state":"present","value":"visible","observed_at":now.isoformat()},
            "review":{"state":"unsupported","observed_at":now.isoformat()},
            "student_requests":{"state":"unsupported","observed_at":now.isoformat()}}}
            for url,title in observed]
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=items,observed_at=now)
    observe_existing=observe

    def execute(self,command,reference):
        from app.ports.external import AttemptEvidence,EffectState,ObservedField,FieldState
        from app.ports.types import Purpose
        claim=command.claim_record_id;owner=command.account_id;pid=command.target.platform_id
        with self.lock:
            self.attempts[claim]=self.attempts.get(claim,0)+1
            assert self.attempts[claim]==1
        unknown=owner==self.unknown_account[0]
        operation=command.purpose.value
        title="" if command.purpose is Purpose.DELETE else next(i["value"] for i in command.inputs if i["field_id"]=="title")
        url=self.origins[self.ids.index(pid)]+"/lessons/"+str(claim) if command.purpose is Purpose.CREATE else command.target.url
        # Actual native form interaction, local synthetic endpoint commits only
        # through the browser's fetch callback; no Python shortcut effect.
        with self.context(owner,pid,claim,operation) as (ctx,page,origin):
            body="""<!doctype html><meta charset=utf-8><title>Fixture form</title>
            <input id=title><button id=save>Commit</button><div id=status></div><div id=result></div>
            <script>document.querySelector('#save').onclick=async()=>{const r=await fetch('/commit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:document.querySelector('#title').value})});const v=await r.json();document.querySelector('#status').textContent=v.status;document.querySelector('#result').textContent=v.title||'';}</script>"""
            def route(request):
                if request.request.url==origin+"/form" and request.request.method=="GET":
                    return request.fulfill(status=200,content_type="text/html",body=body)
                if request.request.url==origin+"/commit" and request.request.method=="POST":
                    data=request.request.post_data_json
                    assert isinstance(data,dict) and data=={"title":title}
                    sleep(self.target_sec)
                    if unknown:
                        return request.fulfill(status=200,content_type="application/json",body=json.dumps({"status":"unknown"}))
                    with self.lock:
                        inventory=self.inventory.setdefault((owner,pid),{})
                        if command.purpose is Purpose.CREATE: assert url not in inventory
                        else: assert url in inventory
                        if command.purpose is Purpose.DELETE:
                            del inventory[url]
                        else:
                            if command.purpose is Purpose.UPDATE:assert inventory[url]!=title
                            inventory[url]=title
                        self.effects.append(operation)
                    return request.fulfill(status=200,content_type="application/json",body=json.dumps({"status":"confirmed","title":title}))
                request.abort()
            ctx.route("**/*",route)
            page.goto(origin+"/form",wait_until="domcontentloaded",timeout=15000)
            page.locator("#title").fill(title)
            page.locator("#save").click()
            page.wait_for_function("document.querySelector('#status').textContent !== ''",timeout=10000)
            assert page.locator("#status").inner_text()==("unknown" if unknown else "confirmed")
            if not unknown:assert page.locator("#result").inner_text()==title
        if unknown:
            return AttemptEvidence(EffectState.UNKNOWN,claim,reason_code="response_lost")
        observed=() if command.purpose is Purpose.DELETE else (ObservedField("title",FieldState.PRESENT,title,"fixture:title"),)
        return AttemptEvidence(EffectState.CONFIRMED,claim,url,command.expected_effects,observed)

    def counts(self):
        from app.ports.external import Tri
        import time
        profiles=list(self.profiles)
        self.monitor_stop.set();self.monitor_thread.join(3)
        results=[self.store.purge(owner,pid,None)==Tri.YES for owner,pid in profiles]
        cleanup=all(results)
        for _ in range(10):
            alive=0
            for p in Path("/proc").glob("[0-9]*/comm"):
                try:
                    name=p.read_text().strip().lower()
                    if any(k in name for k in ("chrome","chromium","xvfb","playwright")):alive+=1
                except OSError:pass
            if not alive:break
            time.sleep(.5)
        with self.lock:
            return {"mock_write_claims":len(self.attempts),"duplicate_claims":sum(n!=1 for n in self.attempts.values()),
                    "mock_confirmed":len(self.effects),"mock_remaining":sum(len(items) for items in self.inventory.values()),
                    "mock_effect_by_operation":{p:self.effects.count(p) for p in ("CREATE","UPDATE","DELETE")},
                    "actual_browser_jobs":self.completed,"peak_browser_contexts":self.peak,"profile_cleanup":cleanup,"residual_browser_processes":alive,"admission_final":self.admission.snapshot()}