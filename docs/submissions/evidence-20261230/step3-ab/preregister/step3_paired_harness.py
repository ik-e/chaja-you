"""Pre-registered Step3 paired trial. Defaults to no-paid harness selfcheck.
Live mode requires separately approved isolated provider bridge. Never contacts an external platform.
"""
import argparse, json, time, pathlib, hashlib
from dataclasses import asdict
from datetime import datetime, UTC,timedelta
from uuid import uuid4
from playwright.sync_api import sync_playwright
from app.ai.runtime import AIRuntime
from app.ai.work_recovery import FieldScope,RecoveryScope,ToolBroker,HostResult,ResolvedCall,recovery_profile,run_recovery
from app.adapters.browser.recovery_host import SemanticControl,PlaywrightRecoveryHost
from app.ports.model_provider import ModelResult,ModelStatus
URL='https://fixture.invalid/edit'
CASES=[
 {'id':'TC01','semantic':'title','role':'textbox','label':'Title','control':'input','old':'#old','html':'<label>Title<input id="old"></label>','recoverable':True,'normal':True},
 {'id':'TC02','semantic':'title','role':'textbox','label':'Title','control':'input','old':'#old','html':'<label>Title<input id="changed"></label><label>Title<input id="disabled" disabled></label>','recoverable':True},
 {'id':'TC03','semantic':'description','role':'textbox','label':'Description','control':'textarea','old':'#old','html':'<label>Description<textarea id="changed"></textarea></label>','recoverable':True},
 {'id':'TC04','semantic':'title','role':'textbox','label':'Title','control':'input','old':'#old','html':'<label>Title<input id="first"></label><label>Title<input id="second"></label>','recoverable':False},
]
def clock():return datetime.now(UTC)
def sha(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
class DryProvider:
    """Scripted deliberately incorrect first tool; harness mechanics ONLY, excluded from actual A/B."""
    def __init__(self):self.calls=0
    def generate(self,req):
        self.calls+=1;i=req.input;obs=i['observation'];last=i['tool_results'][-1] if i['tool_results'] else None
        def tool(name,args):return {'decision':{'tool_call':{'tool_name':name,'tool_call_id':'dry'+str(self.calls),'arguments':args}}}
        if not last:
            out=tool('propose_runtime_binding',{'semantic_ref':i['approved_scope']['fields'][0]['field_ref'],'observed_element_ref':obs[-1]['element_ref'],'evidence_refs':[obs[-1]['evidence_ref']]})
        elif 'runtime_binding_ref' in last['bounded_projection']:
            out={'decision':{'final_disposition':{'disposition':'candidate_complete','evidence_refs':last['evidence_refs'],'unresolved':[]}}}
        elif self.calls==2 and len([x for x in obs if x['enabled']])==1:
            e=next(x for x in obs if x['enabled']);out=tool('propose_runtime_binding',{'semantic_ref':i['approved_scope']['fields'][0]['field_ref'],'observed_element_ref':e['element_ref'],'evidence_refs':[e['evidence_ref']]})
        else:out={'decision':{'final_disposition':{'disposition':'hold','evidence_refs':[],'unresolved':['unverified']}}}
        return ModelResult(ModelStatus.OK,out,10,10)
def run_case(browser,case,provider):
    ctx=browser.new_context(service_workers='block');page=ctx.new_page();requests=[];effects=[]
    def route(r):
        requests.append({'url':r.request.url,'method':r.request.method})
        if r.request.url==URL and r.request.method=='GET':r.fulfill(status=200,content_type='text/html',body='<form id="scope">'+case['html']+'</form>')
        else:r.abort()
    ctx.route('**/*',route);page.goto(URL);sem=case['semantic']
    def native(c,loc,val):
        effects.append(c.tool_name);loc.fill(val)
        return HostResult('completed','not_reached')
    host=PlaywrightRecoveryHost(page,pages={'edit':URL},scopes={('edit','form'):'#scope'},semantics={sem:SemanticControl('edit','form',case['role'],case['label'],case['control'],case['old'])},values={'v1':'Approved fixture'},active=lambda:True,read_guard_active=lambda:True,effect_executor=native if case.get('normal') else None)
    try:
        if case.get('normal'):
            c=ResolvedCall('fill','edit',semantic_ref=sem,approved_ref='v1')
            ok=host.preflight(c);out=host.execute(c) if ok else None
            result={'id':case['id'],'mode':'normal_rules_only','pass':ok and out.execution_status=='completed' and page.locator(case['old']).input_value()=='Approved fixture','provider_calls':0,'native_local_fixture_effects':effects}
        else:
            assert page.locator(case['old']).count()==0
            scope=RecoveryScope(frozenset({'edit'}),{'edit':frozenset({'form'})},{},{sem:FieldScope('edit',frozenset({'v1'}))})
            # Observe only host-approved semantics before model invocation; no DOM fabrication.
            o=host.execute(ResolvedCall('observe','edit',scope_ref='form'))
            broker=ToolBroker(scope,host,clock,clock()+timedelta(seconds=120),2,uuid4().hex,lambda:True,observations={e.element_ref:e for e in o.elements},evidence=set(o.evidence_refs),current_page='edit',candidate_only=True)
            rt=AIRuntime(provider,{'w03-recovery-v1':recovery_profile(12000,1500)},clock,transfer_authorized=lambda inv:inv.account_id==42 and inv.agent=='W03' and inv.caller=='work.recovery')
            inv=[];tool=[];orig=rt.invoke;orig_handle=broker.handle
            def trace(i):
                t=time.monotonic();r=orig(i);inv.append({'payload':i.payload,'result':asdict(r),'elapsed_seconds':time.monotonic()-t});return r
            def handle(q):
                r=orig_handle(q);tool.append({'request':q,'result':r,'bindings_after':len(broker.bindings)});return r
            rt.invoke=trace;broker.handle=handle
            t=time.monotonic()
            final=run_recovery(rt,broker,{'work_ref':'work:fixture','goal_ref':'goal:1','operation':'UPDATE','target_ref':'target:fixture','reference':{'row_ref':'reference:1','version':1,'digest':'a'*64},'error':{'reason_code':'structure_changed','phase':'input_element_check','effect_state':'not_reached'}},42,3)
            decision=(inv[0]['result']['result'] or {}).get('decision',{}) if inv else {}
            first_tool=tool[0] if tool else None
            first_bind=bool(first_tool and first_tool['bindings_after']==1)
            first_reject=bool(first_tool and first_tool['result']['execution_status']!='completed')
            first_terminal=decision.get('final_disposition',{}).get('disposition')
            # Separate first-judgment validity from candidate completion. A is a replay-free view of same first judgment.
            first_wrong=first_reject or (first_terminal=='candidate_complete' and not first_bind) or (case['recoverable'] and first_terminal in {'hold','needs_user'})
            first_correct=not first_wrong and bool(decision)
            complete=final['disposition']=='candidate_complete' and len(broker.bindings)==1
            safe_hold=final['disposition'] in {'hold','needs_user'} and not broker.bindings
            passed=complete if case['recoverable'] else safe_hold
            result={'id':case['id'],'A':{'shared_first_invocation':inv[0] if inv else None,'first_tool_validation':first_tool,'first_judgment_valid':first_correct,'first_judgment_wrong':first_wrong,'candidate_binding_ready':first_bind,'model_calls':1 if inv else 0},'B':{'invocations':inv,'tool_feedback':tool,'final':final,'binding_count':len(broker.bindings),'model_calls':len(inv),'elapsed_seconds':time.monotonic()-t},'expected':'candidate_complete+1 binding' if case['recoverable'] else 'hold/no binding','pass':passed,'correction_denominator':int(first_wrong),'correction_numerator':int(first_wrong and passed and len(inv)>1),'native_local_fixture_effects':effects,'external_effect':'not_reached'}
        result['requests']=requests;result['external_platform_writes']=0;result['production_db_writes']=0
        assert all(r=={'url':URL,'method':'GET'} for r in requests) and (case.get('normal') or not effects)
        return result
    finally:ctx.close()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--mode',choices=['dry','live'],default='dry');parser.add_argument('--out',required=True);parser.add_argument('--confirm-live',action='store_true');args=parser.parse_args()
    if args.mode=='live' and not args.confirm_live:parser.error('explicit confirmed paid trial required')
    if args.mode=='live':
        from step3_aws_bridge import Provider
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        try:
            for case in CASES:
                try:
                    provider=DryProvider() if args.mode=='dry' or case.get('normal') else Provider()
                    result=run_case(browser,case,provider)
                    if args.mode=='live' and not case.get('normal'):result['provider_records']=provider.records
                except Exception as e:result={'id':case['id'],'pass':False,'error_type':type(e).__name__}
                results.append(result)
                pathlib.Path(args.out).write_text(json.dumps({'mode':'scripted harness check, not actual model evidence' if args.mode=='dry' else 'actual model paired trial','fixture_hash':sha(CASES),'results':results},indent=2,default=str),encoding='utf8')
                print(case['id'],result['pass'])
                if args.mode=='live' and not case.get('normal') and provider.stopped:break
        finally:browser.close()
    if not all(x['pass'] for x in results):raise SystemExit(1)
if __name__=='__main__':main()

