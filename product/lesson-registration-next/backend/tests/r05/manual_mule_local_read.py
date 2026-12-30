"""Actual Playwright loopback-only qualification for local Mule read gate.
Never access external sites; run in an isolated --network none container.
"""
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from types import SimpleNamespace
from playwright.sync_api import sync_playwright
from app.adapters.browser import mule_read as module
from app.adapters.browser.reader import GuardLog, install_read_only_guard
from app.adapters.browser.session import CHROME_ARGS
from app.adapters.platform_seed import load_seeds
from app.ports.external import ObservationStatus

reference=next(s.reference for s in load_seeds() if s.key=="mule")
assert module.pinned_reference(reference)
wire=[]
mode="full"
def rows(start, stop):
    values=[]
    for i in range(start, stop):
        category="\uac1c\uc778\ub808\uc2a8" if i in (1,11,21) else "\uad6c\uc778\uad6c\uc9c1"
        path="lesson" if i in (1,11,21) else "recruit"
        values.append([category, f"{i:03}", f"https://www.mule.co.kr/bbs/info/{path}?v=v&idx={10000+i}"])
    return values

HTML=r"""<!doctype html><meta charset=utf-8>
<ul class="header-icon"><li class="l-logout">logged in</li></ul>
<div class="mymule-box"><div class="my-title">\ub098\uc758 \uae00 (0)</div>
<table class="small-table" hidden><thead><tr><th>board</th><th>title</th></tr></thead><tbody></tbody></table>
<div class="more-btn">\uc870\ud68c\ud558\uc2dc\ub824\uba74, \ud074\ub9ad\ud558\uc138\uc694</div></div>
<script>
const root=document.querySelector('.mymule-box'), title=root.querySelector('.my-title'), table=root.querySelector('table'), btn=root.querySelector('.more-btn');
let offset=0;
btn.onclick=async()=>{
 try{
  const rs=await Promise.all([fetch('/api/getMyBbs',{method:'POST',body:String(offset)}),...(offset===0?[fetch('/api/getMyBbsCount',{method:'POST'})]:[])]);
  const result=await rs[0].json();
  if(offset===0){const count=await rs[1].json();title.textContent='\ub098\uc758 \uae00 ('+count+')';}
  for(const item of result){
   const tr=document.createElement('tr'), category=document.createElement('td'), content=document.createElement('td'), a=document.createElement('a');
   category.textContent=item[0];a.textContent=item[1];a.href=item[2];content.append(a);tr.append(category,content);table.tBodies[0].append(tr);
  }
  table.hidden=false;offset+=result.length;btn.textContent='\ub354\ubcf4\uae30';if(offset>=26)btn.hidden=true;
 }catch(e){document.title='blocked'}
}
fetch('/unrelated-write',{method:'POST'}).catch(()=>{});
</script>"""
# Convert only the synthetic HTML's Python raw Unicode escapes, never user data.
HTML=HTML.encode().decode("unicode_escape")
class Site(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        wire.append(("GET",self.path))
        if self.path!="/mymule/mybbs":
            self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers()
        html=HTML if mode!="logged_out" else HTML.replace('<li class="l-logout">logged in</li>','<div class="profile-box l-login">login</div>')
        self.wfile.write(html.encode())
    def do_POST(self):
        wire.append(("POST",self.path))
        n=int(self.headers.get("Content-Length","0")); body=self.rfile.read(n)
        if self.path=="/api/getMyBbs" and mode=="redirect":
            self.send_response(307);self.send_header("Location","/unrelated-write");self.end_headers();return
        if self.path=="/api/getMyBbsCount":
            data=0 if mode=="empty" else 26
        elif self.path=="/api/getMyBbs":
            offset=int(body.decode())
            data=[] if mode=="empty" else rows(offset, min(offset+10,26))
            if mode=="duplicate" and offset==10:data=rows(0,10)
        else:
            self.send_error(405);return
        self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers()
        self.wfile.write(json.dumps(data).encode())

srv=ThreadingHTTPServer(("127.0.0.1",0),Site)
Thread(target=srv.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{srv.server_port}"
# Retain production adapter and gate behavior, pin synthetic endpoint URLs only in
# this throwaway process. Exact real reference pin was checked above.
module.OWN=origin+"/mymule/mybbs"
module.LIST_ENDPOINT=origin+"/api/getMyBbs"
module.READ_ENDPOINTS=frozenset({module.LIST_ENDPOINT,origin+"/api/getMyBbsCount"})
module.pinned_reference=lambda supplied: supplied is reference
profile=SimpleNamespace(origin="https://www.mule.co.kr",logged_in_selector=module.LOGIN_MARKER,login_form_selector=module.LOGIN_FORM)
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=[*CHROME_ARGS,"--no-sandbox"])
        try:
            for mode in ("full","duplicate","redirect","logged_out","empty"):
                wire.clear()
                context=browser.new_context(service_workers="block")
                try:
                    gate=module.MuleOwnReadGate()
                    log=GuardLog()
                    install_read_only_guard(context,frozenset({"127.0.0.1","www.mule.co.kr"}),log,mule_gate=gate)
                    page=context.new_page()
                    status,items,reason=module.read_mule_own(page,profile,reference,gate,settle_ms=900)
                    assert not any(path=="/unrelated-write" for _,path in wire)
                    if mode=="full":
                        assert status==ObservationStatus.CONFIRMED and len(items)==3, (status,reason,wire)
                        assert sum(t==("POST","/api/getMyBbs") for t in wire)==3
                        assert sum(t==("POST","/api/getMyBbsCount") for t in wire)==1
                    elif mode=="duplicate":
                        assert status==ObservationStatus.PARTIAL and len(items)==1, (status,reason,wire)
                    elif mode=="logged_out":
                        assert status==ObservationStatus.AUTH_REQUIRED and not any(x[0]=="POST" for x in wire)
                    else:
                        assert status==ObservationStatus.UNKNOWN and not items, (status,reason,wire)
                    print(json.dumps({"case":mode,"status":status.value,"reason":reason,"items":len(items),"wire":wire,"blocked_methods":log.blocked_methods}),flush=True)
                finally:context.close()
        finally:browser.close()
finally:srv.shutdown()
