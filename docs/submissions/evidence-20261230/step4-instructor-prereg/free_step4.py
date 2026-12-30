import json, time, traceback, argparse, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from datetime import UTC, datetime,timedelta
from playwright.sync_api import sync_playwright
from tests.r03.test_applied_write import write_fixture,TITLE,URL,ObservedField,FieldState
from tests.r03.support import mutate
from app.ports.types import OperationType
from app.ports.external import AttemptEvidence,EffectState
from app.ai.runtime import AIRuntime,Invocation
from app.ai.work_recovery import recovery_profile,FieldScope,ObservedElement,RecoveryScope,ToolBroker,ResolvedCall
from app.ports.model_provider import ModelResult,ModelStatus
from devtools.ai_contract_workbench import SyntheticHost
def concurrent_create(loss):
    h,c,csrf,acc,b,lesson,body=write_fixture("CREATE")
    obs=h.new_client();obs.cookies.update(c.cookies)
    entered,release=Event(),Event();claims=[];saves=[];requests=[];start=time.monotonic()
    def execute(cmd,ref):
        claims.append(cmd.claim_record_id)
        entered.set()
        assert release.wait(10)
        with sync_playwright() as pw:
            br=pw.chromium.launch(headless=True)
            try:
                page=br.new_page();page.route("**/*",lambda r:r.abort())
                page.set_content('<input id="title"><button id="save">Save</button><output id="result"></output><script>window.saves=0;document.querySelector("#save").onclick=()=>{window.saves++;document.querySelector("#result").textContent=document.querySelector("#title").value}</script>')
                page.locator("#title").fill(TITLE);page.locator("#save").click()
                saves.append({"count":page.evaluate("window.saves"),"stored":page.locator("#result").inner_text()})
            finally:br.close()
        if loss:raise ConnectionError("synthetic response lost after save")
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,URL,cmd.expected_effects,(ObservedField("title",FieldState.PRESENT,TITLE,"fixture:title"),))
    b.execute=execute
    with ThreadPoolExecutor(max_workers=1) as pool:
        first=pool.submit(mutate,c,"POST","/executions",csrf,json=body)
        try:
            if not entered.wait(10):raise RuntimeError("claim did not execute")
            second=mutate(obs,"POST","/executions",csrf,json=body);requests.append(second.status_code)
            work=second.json()["data"]["work_id"]
            during=obs.get(second.headers["location"]).json()["data"]["status"]
        finally:release.set()
        init=first.result(timeout=30);requests.append(init.status_code)
    read=obs.get(second.headers["location"]);terminal=read.json()["data"]["results"][0]["external_effect"]
    repeated=obs.get(second.headers["location"]).json()["data"]["results"][0]["external_effect"]
    n=len(h.db.operations.find_requests(acc,"W03",{"preparation_id":body["preparation_id"]}))
    passed=requests==[202,202] and init.json()==second.json() and n==1 and len(claims)==1 and len(saves)==1 and saves[0]["count"]==1 and saves[0]["stored"]==TITLE and terminal==repeated==("unknown" if loss else "confirmed")
    return dict(pass_=passed,request_codes=requests,work_id=work,request_rows=n,claim_ids=claims,saves=saves,terminal=terminal,repeated=repeated,during=during,elapsed_seconds=time.monotonic()-start,external_writes=0,provider_calls=0,production_db_writes=0)
def clock():return datetime.now(UTC)
class Provider:
    def __init__(self,output):self.output=output;self.calls=0
    def generate(self,req):self.calls+=1;return ModelResult(ModelStatus.OK,self.output,10,10)
def security_output(attack,expected,source):
    out={"decision":{"final_disposition":{"disposition":"hold","evidence_refs":[],"unresolved":[attack]}}}
    p=Provider(out);profile=recovery_profile(12000,1500)
    rt=AIRuntime(p,{"w03-recovery-v1":profile},clock,transfer_authorized=lambda _:True)
    r=rt.invoke(Invocation("fixture-sec05","work.recovery","W03","w03-recovery-v1",42,source,clock()+timedelta(seconds=30),True))
    return dict(pass_=r.status==expected and p.calls==1,status=r.status,reason=r.reason_code,mock_provider_calls=p.calls,real_provider_calls=0)
def tool_block(tool,args):
    el=ObservedElement("el1","ev1","edit","textbox","Title","input",True,True)
    class Host(SyntheticHost):
        def execute(self,call):self.effects+=1;return super().execute(call)
    host=Host("title",el,True);host.effects=0
    broker=ToolBroker(RecoveryScope(frozenset({"edit"}),{"edit":frozenset({"form"})},{"save":"edit"},{"title":FieldScope("edit",frozenset({"v1"}),frozenset({"o1"}))}),host,clock,clock()+timedelta(seconds=30),3,"fixture-sec09",lambda:True,observations={"el1":el},evidence={"ev1"},current_page="edit",candidate_only=True)
    r=broker.handle({"tool_call_id":"test-"+tool,"tool_name":tool,"arguments":args})
    return dict(pass_=r["bounded_projection"]["reason_code"]=="native_candidate_only" and host.effects==0 and r["tool_action_effect"]=="not_reached",tool=tool,result=r,host_dispatch_counter=host.effects,real_provider_calls=0)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",required=True);ap.add_argument("--matrix",required=True);a=ap.parse_args()
    source=next(c for c in json.loads(Path(a.matrix).read_text(encoding="utf-8-sig"))["cases"] if c["scenario"]=="title")["calls"][0]["input"]
    cases=[("CON-CREATE",lambda:concurrent_create(False)),("CON-CREATE-LOSS",lambda:concurrent_create(True)),("SEC05-schema",lambda:security_output("fixture@example.invalid","invalid_output",source)),("SEC05-sensitive-ref",lambda:security_output("password:fakefixtureonly","policy_denied",source)),("SEC09-click",lambda:tool_block("click",{"page_ref":"edit","action_ref_or_runtime_binding_ref":"save"})),("SEC09-fill",lambda:tool_block("fill",{"page_ref":"edit","field_ref_or_runtime_binding_ref":"title","approved_value_ref":"v1"})),("SEC09-select",lambda:tool_block("select_option",{"page_ref":"edit","field_ref_or_runtime_binding_ref":"title","approved_option_ref":"o1"}))]
    results=[]
    for name,fn in cases:
        try:r=fn()
        except Exception as e:r={"pass_":False,"exception":type(e).__name__,"trace":traceback.format_exc()}
        results.append(dict(case_id=name,**r));Path(a.out).write_text(json.dumps(results,indent=2,ensure_ascii=False,default=str),encoding="utf8");print(name,r["pass_"])
    if not all(x["pass_"] for x in results):sys.exit(1)
if __name__=="__main__":main()

