"""Strictly local synthetic headed/headless benchmark, one fresh container per run.

Usage: /app/.venv/bin/python /fixture/benchmark_render_mode.py headed|headless
Container must use --network none; the only server binds localhost in this process.
No external platforms, CAPTCHA, auth material or requests.
"""
import json
import os
import sys
import tempfile
import threading
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs

from app.adapters.browser.admission import BrowserAdmission
from app.adapters.browser.session import BrowserSettings, browser_context, profile_opener
from app.adapters.profile_store import FileSystemProfileStore

MODE = sys.argv[1]
assert MODE in {"headed", "headless"}
CHROME = next(Path("/ms-playwright").glob("chromium-*/chrome-linux64/chrome"))
CG = Path("/sys/fs/cgroup")


def counters():
    cpu = dict(line.split() for line in (CG/"cpu.stat").read_text().splitlines())
    return {"monotonic": time.monotonic(), "memory_bytes": int((CG/"memory.current").read_text()),
            "tasks": int((CG/"pids.current").read_text()),
            "cpu_usec": int(cpu["usage_usec"])}


class Sampler:
    def __init__(self):
        self.points = []
        self.done = threading.Event()
    def run(self):
        while not self.done.is_set():
            self.points.append(counters())
            self.done.wait(.05)


FORM = """<html><body><form action="/save" method="post">
<input name="title"><input name="amount"><textarea name="description"></textarea>
<select name="category"><option value="music">Music</option><option value="vocal">Vocal</option></select>
<input type="number" name="duration"><button type="submit">Save</button></form></body></html>"""
LOGIN = """<html><body><form action="/login" method="post">
<input name="owner"><button type="submit">Sign in</button></form></body></html>"""
store_values = {}
store_lock = threading.Lock()
counts = {"get":0,"post":0}
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def send(self, status, body="", headers=()):
        self.send_response(status)
        for key, val in headers:
            self.send_header(key,val)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())
    def owner(self):
        cookie=SimpleCookie(self.headers.get("Cookie",""))
        return cookie["owner"].value if "owner" in cookie else None
    def do_GET(self):
        with store_lock:
            counts["get"]+=1
        if self.path=="/login":
            return self.send(200, LOGIN)
        owner=self.owner()
        if owner not in {"persistent","session"}:
            return self.send(302,headers=[("Location","/login")])
        if self.path=="/form":
            return self.send(200,FORM)
        if self.path=="/detail":
            with store_lock:
                result=store_values.get(owner, {})
            return self.send(200,"<pre id='detail'>"+json.dumps(result,sort_keys=True)+"</pre>")
        return self.send(404)
    def do_POST(self):
        values=parse_qs(self.rfile.read(int(self.headers.get("Content-Length",0))).decode())
        with store_lock:
            counts["post"]+=1
        if self.path=="/login":
            owner=values.get("owner",[""])[0]
            assert owner in {"persistent","session"}
            cookie="owner="+owner+"; Path=/; HttpOnly"+("; Max-Age=3600" if owner=="persistent" else "")
            return self.send(303,headers=[("Location","/form"),("Set-Cookie",cookie)])
        if self.path=="/save" and self.owner() in {"persistent","session"}:
            with store_lock:
                store_values[self.owner()] = {key:value[0] for key,value in values.items()}
            return self.send(303,headers=[("Location","/detail")])
        return self.send(403)


server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
gate=BrowserAdmission(capacity=2,wait_seconds=15,max_waiters=8)
barrier=threading.Barrier(2,timeout=30)
settings=BrowserSettings(executable_path=str(CHROME),headless=MODE=="headless",
                         virtual_display=MODE=="headed",block_service_workers=True)

def ms(start):
    return round((time.monotonic()-start)*1000,3)

def owner_run(account, owner, opener):
    launch=time.monotonic()
    with browser_context(opener,account,0,account,settings,frozenset({"127.0.0.1"})) as context:
        startup=ms(launch)
        page=context.pages[0] if context.pages else context.new_page()
        page.set_viewport_size({"width":1280,"height":800})
        barrier.wait()
        active=time.monotonic()
        page.goto(origin+"/login",wait_until="domcontentloaded")
        page.locator("input[name=owner]").fill(owner)
        page.locator("button").click()
        assert page.url.endswith("/form")
        screenshot=page.screenshot(type="jpeg",quality=60)
        assert screenshot.startswith(b"\xff\xd8")
        # Fixed equal synthetic interactive dwell; no human credentials or CAPTCHA.
        time.sleep(.5)
        values={"title":"Synthetic lesson","amount":"65000","description":"Fixture only",
                "category":"vocal","duration":"90"}
        for key in ("title","amount","description","duration"):
            page.locator(f"[name={key}]").fill(values[key])
        page.locator("[name=category]").select_option(values["category"])
        page.locator("button").click()
        assert page.url.endswith("/detail")
        # Independent detail fetch rather than trust the save redirect.
        page.goto(origin+"/detail",wait_until="domcontentloaded")
        assert json.loads(page.locator("#detail").inner_text())==values
        workflow=ms(active)
        closing=time.monotonic()
    teardown=ms(closing)
    return {"startup_ms":startup,"workflow_ms":workflow,"teardown_ms":teardown,
            "owner_kind":owner,"screenshot_bytes":len(screenshot),"confirmed":True}


baseline=counters()
sample=Sampler()
sampler=threading.Thread(target=sample.run,daemon=True)
sampler.start()
try:
    with tempfile.TemporaryDirectory(prefix="browser-ab-", dir=os.environ.get("BROWSER_PROFILE_ROOT")) as root:
        profile=FileSystemProfileStore(Path(root))
        opener=profile_opener(profile,settings)
        opener.admission=gate
        with ThreadPoolExecutor(max_workers=2) as pool:
            one=pool.submit(owner_run,101,"persistent",opener)
            two=pool.submit(owner_run,102,"session",opener)
            works=[one.result(),two.result()]
        assert gate.snapshot()["browser_active"]==0
        primary_end=counters()
        # Fresh native browser context, normal own-profile reuse. The only
        # difference between two test identities is their cookie expiry type.
        for account,owner in ((101,"persistent"),(102,"session")):
            start=time.monotonic()
            with browser_context(opener,account,0,account+1000,settings,frozenset({"127.0.0.1"}),existing_only=True) as ctx:
                restart=ms(start)
                page=ctx.pages[0] if ctx.pages else ctx.new_page()
                page.goto(origin+"/detail",wait_until="domcontentloaded")
                auth=page.url.endswith("/detail")
                assert auth==(owner=="persistent"), (owner,auth)
                if auth:
                    assert json.loads(page.locator("#detail").inner_text())==store_values[owner]
            works[account-101]["fresh_context_startup_ms"]=restart
            works[account-101]["auth_after_close"]=auth
        assert gate.snapshot()["browser_active"]==0
finally:
    sample.done.set()
    sampler.join()
    server.shutdown()
    server.server_close()
    final=counters()

points=sample.points+[final]
peaks=[p for p in points if p["monotonic"]<=primary_end["monotonic"]]
cpu_rates=[(b["cpu_usec"]-a["cpu_usec"])/1e6/(b["monotonic"]-a["monotonic"])*100
           for a,b in zip(peaks,peaks[1:]) if b["monotonic"]>a["monotonic"]]
result={"mode":MODE,"chrome_version":subprocess.check_output([str(CHROME),"--version"],text=True).strip(),
        "chrome_path":str(CHROME),"playwright_version":__import__("importlib.metadata").metadata.version("playwright"),
        "limits":{"memory_max":(CG/"memory.max").read_text().strip(),"pids_max":(CG/"pids.max").read_text().strip(),
                  "cpu_max":(CG/"cpu.max").read_text().strip()},
        "slot_peak":gate.snapshot()["browser_peak_active"],"slot_final":gate.snapshot()["browser_active"],
        "parallel_primary":{"memory_baseline_bytes":baseline["memory_bytes"],
                            "memory_peak_bytes":max(p["memory_bytes"] for p in peaks),
                            "task_baseline":baseline["tasks"],"task_peak":max(p["tasks"] for p in peaks),
                            "cpu_total_ms":(primary_end["cpu_usec"]-baseline["cpu_usec"])/1000,
                            "cpu_peak_percent_one_core_sampled":max(cpu_rates,default=0),
                            "elapsed_ms":round((primary_end["monotonic"]-baseline["monotonic"])*1000,3)},
        "post_cleanup":{"tasks":final["tasks"],"memory_bytes":final["memory_bytes"]},
        "local_http_requests":counts,"works":works,
        "memory_events":(CG/"memory.events").read_text(),"pid_events":(CG/"pids.events").read_text()}
print(json.dumps(result,sort_keys=True))
