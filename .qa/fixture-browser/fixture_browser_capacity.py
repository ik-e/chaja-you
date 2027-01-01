"""Exact app profile_opener capacity: headed Chromium/Xvfb, synthetic HTML only.
No production or platform URLs, no real cookies, no external network.
"""
import json,os,socket,time,threading,tempfile,re,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from uuid import uuid4

C=Path("/sys/fs/cgroup")
ART=Path("/artifacts/browser-capacity.json")
EXPECTED="1f2b35fde801c98ba2f32179d11f5f7136fa8887"
HTML="""<!doctype html><meta charset=utf-8><title>Fixture lesson</title>
<style>body{font:16px sans-serif;margin:40px}input,textarea{display:block;width:600px;margin:10px;padding:8px}#result{min-height:80px}</style>
<h1>Fixture owned lesson</h1><input id=title><input id=price type=number><textarea id=description></textarea>
<button id=save onclick="document.querySelector('#result').textContent=[document.querySelector('#title').value,document.querySelector('#price').value,document.querySelector('#description').value].join('|')">Save</button>
<div id=result></div><div id=cards></div>
<script>for(let i=0;i<120;i++){const el=document.createElement('div');el.textContent='Synthetic service '+i;cards.append(el)}</script>"""

def sample():
    limit=int((C/"memory.max").read_text().strip())
    pids_max=int((C/"pids.max").read_text().strip())
    cpu_max,period=(C/"cpu.max").read_text().split()
    cpu={k:int(v) for k,v in [ln.split() for ln in (C/"cpu.stat").read_text().splitlines()]}
    mem={k:int(v) for k,v in [ln.split() for ln in (C/"memory.stat").read_text().splitlines()]}
    used=int((C/"memory.current").read_text())
    pids=int((C/"pids.current").read_text())
    return {"time_s":time.monotonic(),"memory_bytes":used,"memory_limit_bytes":limit,"memory_pct":100*used/limit,
            "anonymous_bytes":mem.get("anon"),"file_cache_bytes":mem.get("file"),"pids":pids,"pids_limit":pids_max,
            "pid_pct":100*pids/pids_max,"cpu_usage_usec":cpu["usage_usec"],"cpu_quota":int(cpu_max)/int(period),
            "throttled_usec":cpu.get("throttled_usec"),"nr_throttled":cpu.get("nr_throttled")}

def browser_process_snapshot():
    from collections import Counter
    counts=Counter()
    for path in Path("/proc").glob("[0-9]*/comm"):
        try:
            name=path.read_text().strip().lower()
            if not any(x in name for x in ("chrome","chromium","xvfb","playwright")): continue
            status=(path.parent/"status").read_text()
            state=re.search(r"^State:\s+(\w)",status,re.M)
            parent=re.search(r"^PPid:\s+(\d+)",status,re.M)
            counts[(name,state.group(1) if state else "unknown",parent.group(1)=="1" if parent else False)]+=1
        except OSError:continue
    return [{"name":name,"state":state,"parent_is_pid1":parent,"count":count} for (name,state,parent),count in sorted(counts.items())]
def browser_processes():
    return sum(x["count"] for x in browser_process_snapshot())

def stage(n,profile_root):
    from playwright.sync_api import sync_playwright
    from app.adapters.profile_store import FileSystemProfileStore
    from app.adapters.browser.session import profile_opener,BrowserSettings
    start=time.monotonic()
    baseline=sample(); baseline_processes=browser_processes(); baseline_process_snapshot=browser_process_snapshot()
    stop=threading.Event(); release=threading.Event(); guard=threading.Lock()
    active=0; peak=0; ready=0; observed=[]; rows=[]; reasons=[]; measurements=[]
    store=FileSystemProfileStore(profile_root)
    opener=profile_opener(store,BrowserSettings(headless=False,virtual_display=True,block_service_workers=True))
    def halt(reason):
        with guard:
            if reason not in reasons: reasons.append(reason)
        stop.set();release.set()
    def monitor():
        previous=None; cpu_over=0
        while not release.is_set() or active:
            try:
                s=sample()
                if previous:
                    cpu_pct=(s["cpu_usage_usec"]-previous["cpu_usage_usec"])/1e6/(s["time_s"]-previous["time_s"])/s["cpu_quota"]*100
                    s["cpu_pct"]=cpu_pct
                    cpu_over=cpu_over+1 if cpu_pct>=80 else 0
                    if cpu_over>=5: halt("cpu_80_percent_sustained_5s")
                else:s["cpu_pct"]=None
                previous=s
                with guard:
                    s["active"]=active;s["ready"]=ready
                s["offset_s"]=s.pop("time_s")-start
                # Keep absolute time privately for delta calculations.
                previous={**s,"time_s":start+s["offset_s"]}
                measurements.append(s)
                if s["memory_pct"]>=80: halt("memory_80_percent")
                if s["pid_pct"]>=80: halt("pids_80_percent")
            except Exception:
                halt("resource_telemetry_failure")
                break
            time.sleep(1)
    def context_task(i):
        nonlocal active,peak,ready
        if stop.is_set():return
        t=time.monotonic();context=None;ok=False;err=None;operations=0;png=0
        local_ready=False
        try:
            with sync_playwright() as pw:
                if stop.is_set():return
                context=opener(pw,1000+i,1,100+i,frozenset({"fixture.invalid"}))
                with guard:
                    active+=1;peak=max(peak,active)
                try:
                    if stop.is_set():return
                    marker="fixture-"+uuid4().hex
                    other_markers=set()
                    context.add_cookies([{"name":"fixture_owner","value":marker,"url":"https://fixture.invalid/"}])
                    context.route("**/*",lambda route: route.fulfill(status=200,content_type="text/html",body=HTML) if route.request.url=="https://fixture.invalid/lesson" else route.abort())
                    page=context.pages[0] if context.pages else context.new_page()
                    page.goto("https://fixture.invalid/lesson",wait_until="domcontentloaded",timeout=15000)
                    assert page.title()=="Fixture lesson"
                    cookies=context.cookies("https://fixture.invalid/")
                    assert [x["value"] for x in cookies if x["name"]=="fixture_owner"]==[marker]
                    browser_version=re.search(r"Chrome/([0-9.]+)",page.evaluate("navigator.userAgent"))
                    browser_version=browser_version.group(1) if browser_version else "unknown"
                    page.locator("#title").fill("Synthetic "+str(i))
                    page.locator("#price").fill("123456")
                    page.locator("#description").fill("Fixture only")
                    page.locator("#save").click()
                    assert page.locator("#result").inner_text()=="Synthetic "+str(i)+"|123456|Fixture only"
                    png=len(page.screenshot(type="png",timeout=10000))
                    with guard:
                        ready+=1;local_ready=True
                        observed.append({"index":i,"launch_ready_s":time.monotonic()-t,"chromium_version":browser_version,"screenshot_bytes":png})
                    while not release.wait(2):
                        assert page.locator("#result").inner_text()=="Synthetic "+str(i)+"|123456|Fixture only"
                        operations+=1
                    ok=not stop.is_set()
                finally:
                    if context is not None:context.close()
                    with guard:active-=1
        except Exception as e:
            err=type(e).__name__;halt("context_failure:"+err)
        finally:
            with guard:rows.append({"index":i,"ready":local_ready,"ok":ok,"error":err,"read_checks":operations,"screenshot_bytes":png})
    m=threading.Thread(target=monitor,daemon=True);m.start()
    futures=[]
    with ThreadPoolExecutor(max_workers=n) as executor:
        for i in range(n):
            if stop.is_set():break
            futures.append(executor.submit(context_task,i))
            # Ramp launch by one context per second, measure true overlap.
            if stop.wait(1):break
        deadline=time.monotonic()+45
        while ready<n and not stop.is_set() and time.monotonic()<deadline:time.sleep(.2)
        if ready<n and not stop.is_set():halt("launch_readiness_timeout")
        hold_start=time.monotonic()-start
        if not stop.is_set():stop.wait(30)
        hold_end=time.monotonic()-start
        release.set()
        for f in futures:f.result(timeout=90)
    m.join(10)
    # Chrome/Xvfb process cleanup can settle briefly; do not launch another stage until clean.
    for _ in range(10):
        if browser_processes()<=baseline_processes:break
        time.sleep(.5)
    final=sample()
    leaked=browser_processes()-baseline_processes
    if leaked>0:reasons.append("browser_process_leak")
    if peak!=n and not reasons:reasons.append("concurrent_count_mismatch")
    if sum(r["ok"] for r in rows)!=n and not reasons:reasons.append("context_semantic_failure")
    launches=sorted(x["launch_ready_s"] for x in observed)
    held=[x for x in measurements if hold_start<=x["offset_s"]<=hold_end]
    summary={"target_contexts":n,"launched":len(observed),"peak_active":peak,"held_seconds":hold_end-hold_start,
             "baseline_memory_bytes":baseline["memory_bytes"],"peak_memory_bytes":max([x["memory_bytes"] for x in measurements],default=baseline["memory_bytes"]),
             "baseline_pids":baseline["pids"],"peak_pids":max([x["pids"] for x in measurements],default=baseline["pids"]),
             "hold_memory_mean_bytes":statistics.mean([x["memory_bytes"] for x in held]) if held else None,
             "hold_cpu_mean_pct":statistics.mean([x["cpu_pct"] for x in held if x["cpu_pct"] is not None]) if any(x["cpu_pct"] is not None for x in held) else None,
             "launch_ready_p95_s":launches[int(__import__("math").ceil(.95*len(launches)))-1] if launches else None,
             "baseline_browser_processes":baseline_process_snapshot,"cleanup_browser_processes":browser_process_snapshot(),
             "cleanup_process_leak":max(0,leaked),"cleanup_memory_bytes":final["memory_bytes"],"cleanup_pids":final["pids"],
             "stop_reasons":reasons,"contexts":rows,"launches":observed,"samples":measurements}
    return summary

def main():
    assert os.environ.get("CHAJA_FIXTURE_CANDIDATE_SHA")==EXPECTED
    assert os.environ.get("CHAJA_BROWSER_FIXTURE")=="1"
    assert {name for _,name in socket.if_nameindex()}=={"lo"}
    assert not any(os.environ.get(k) for k in ("OPENAI_API_KEY","AWS_ACCESS_KEY_ID","AWS_SECRET_ACCESS_KEY","BROWSER_WORKER_TOKEN","DB_DSN","GOOGLE_CLIENT_ID","SESSION_SECRET"))
    assert os.getuid()==10001
    b=sample()
    assert b["memory_limit_bytes"]==2*1024**3 and b["pids_limit"]==512 and b["cpu_quota"]==2
    variant=os.environ.get("CHAJA_BROWSER_FIXTURE_VARIANT")
    assert variant in ("baseline_no_init","candidate_init")
    stage_targets=(1,) if variant=="baseline_no_init" else (1,2,4,6,8)
    results=[];final={"candidate_sha":EXPECTED,"variant":variant,"scope":"actual product profile_opener, headed Chromium/Xvfb, routed local synthetic HTML only; no worker RPC/WSS, external network or real login",
                    "playwright_version":version("playwright"),"baseline":b,"stages":results,"external_calls":0,"actual_model_calls":0}
    try:
        for n in stage_targets:
            with tempfile.TemporaryDirectory(prefix="isolated-browser-fixture-",dir="/var/lib/chajayou/browser-profiles") as tmp:
                result=stage(n,Path(tmp))
                results.append(result)
            result["fixture_profile_cleanup"]=not Path(tmp).exists()
            if not result["fixture_profile_cleanup"]:result["stop_reasons"].append("profile_cleanup_failure")
            if result["stop_reasons"]:break
            time.sleep(3)
    finally:
        final["last_passed_contexts"]=max((r["target_contexts"] for r in results if not r["stop_reasons"]),default=0)
        final["stopped_at_contexts"]=next((r["target_contexts"] for r in results if r["stop_reasons"]),None)
        ART.write_text(json.dumps(final,indent=2),encoding="utf8")
    print("Browser capacity evidence recorded; no extrapolation or real external calls.")
    return 0 if final["last_passed_contexts"]>=1 else 1
if __name__=="__main__":raise SystemExit(main())
