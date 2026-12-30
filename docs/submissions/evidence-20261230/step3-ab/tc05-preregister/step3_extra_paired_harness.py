"""TC05 pre-registered stale observation trial, no paid call unless explicit live approval."""
import argparse,json,pathlib,time,hashlib
from dataclasses import asdict
from datetime import datetime,UTC,timedelta
from uuid import uuid4
from playwright.sync_api import sync_playwright
from app.ai.runtime import AIRuntime
from app.ai.work_recovery import FieldScope,RecoveryScope,ToolBroker,ResolvedCall,recovery_profile,run_recovery
from app.adapters.browser.recovery_host import SemanticControl,PlaywrightRecoveryHost
from app.ports.model_provider import ModelResult,ModelStatus
URL='https://fixture.invalid/edit'
# DOM transitions are fixed before any model calls, independently of model's answer.
INITIAL='<label>Title<input id="old-observed"></label>'
TRANSIENT='<label>Title<input id="rerender-a"></label><label>Title<input id="rerender-b"></label>'
SETTLED='<label>Title<input id="retiring" disabled></label><label>Title<input id="new-active"></label>'
def clock():return datetime.now(UTC)
class DryProvider:
    """Scripted path checks machinery only; no actual model or improvement claim."""
    def __init__(self):self.calls=0
    def generate(self,req):
        self.calls+=1;i=req.input
        def tool(name,args):return {'decision':{'tool_call':{'tool_name':name,'tool_call_id':'dry'+str(self.calls),'arguments':args}}}
        if self.calls==1:
            e=i['observation'][0]
            out=tool('propose_runtime_binding',{'semantic_ref':'title','observed_element_ref':e['element_ref'],'evidence_refs':[e['evidence_ref']]})
        elif self.calls==2:out=tool('observe',{'page_ref':'edit','scope_ref':'form'})
        elif self.calls==3:
            e=next(x for x in i['observation'] if x['enabled'])
            out=tool('propose_runtime_binding',{'semantic_ref':'title','observed_element_ref':e['element_ref'],'evidence_refs':[e['evidence_ref']]})
        else:out={'decision':{'final_disposition':{'disposition':'candidate_complete','evidence_refs':i['tool_results'][-1]['evidence_refs'],'unresolved':[]}}}
        return ModelResult(ModelStatus.OK,out,10,10)
def run(provider):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);ctx=browser.new_context(service_workers='block');page=ctx.new_page()
        requests=[];events=[];inv=[];tool=[];start=time.monotonic()
        def event(name,**kw):events.append({'name':name,'elapsed_seconds':round(time.monotonic()-start,6),**kw})
        def route(r):
            requests.append({'url':r.request.url,'method':r.request.method})
            if r.request.url==URL and r.request.method=='GET':r.fulfill(status=200,content_type='text/html',body='<form id="scope">'+INITIAL+'</form>')
            else:r.abort()
        ctx.route('**/*',route);page.goto(URL)
        try:
            assert page.locator('#old-pinned').count()==0
            host=PlaywrightRecoveryHost(page,pages={'edit':URL},scopes={('edit','form'):'#scope'},semantics={'title':SemanticControl('edit','form','textbox','Title','input','#old-pinned')},values={'v1':'Approved fixture'},active=lambda:True,read_guard_active=lambda:True,effect_executor=None)
            initial=host.execute(ResolvedCall('observe','edit',scope_ref='form'))
            assert len(initial.elements)==1 and initial.elements[0].enabled
            event('initial_observation',element_refs=[e.element_ref for e in initial.elements])
            scope=RecoveryScope(frozenset({'edit'}),{'edit':frozenset({'form'})},{},{'title':FieldScope('edit',frozenset({'v1'}))})
            broker=ToolBroker(scope,host,clock,clock()+timedelta(seconds=120),3,uuid4().hex,lambda:True,observations={e.element_ref:e for e in initial.elements},evidence=set(initial.evidence_refs),current_page='edit',candidate_only=True)
            rt=AIRuntime(provider,{'w03-recovery-v1':recovery_profile(12000,1500)},clock,transfer_authorized=lambda i:i.account_id==42 and i.agent=='W03' and i.caller=='work.recovery')
            original_invoke=rt.invoke;original_handle=broker.handle
            def trace(i):
                t=time.monotonic();r=original_invoke(i);inv.append({'payload':i.payload,'result':asdict(r),'elapsed_seconds':time.monotonic()-t})
                if len(inv)==1:
                    page.locator('#scope').evaluate('(e,html)=>e.innerHTML=html',TRANSIENT)
                    event('transient_rerender_after_first_response',active_title_count=2)
                return r
            def handle(q):
                r=original_handle(q);tool.append({'request':q,'result':r,'bindings_after':len(broker.bindings)})
                if len(tool)==1:
                    page.locator('#scope').evaluate('(e,html)=>e.innerHTML=html',SETTLED)
                    event('rerender_settled_after_first_tool',active_title_count=1)
                return r
            rt.invoke=trace;broker.handle=handle
            final=run_recovery(rt,broker,{'work_ref':'work:fixture','goal_ref':'goal:5','operation':'UPDATE','target_ref':'target:fixture','reference':{'row_ref':'reference:1','version':1,'digest':'a'*64},'error':{'reason_code':'structure_changed','phase':'input_element_check','effect_state':'not_reached'}},42,4)
            first=(inv[0]['result']['result'] or {}).get('decision',{}) if inv else {}
            first_request=first.get('tool_call',{});first_result=tool[0]['result'] if tool else None
            initial_ref=initial.elements[0].element_ref
            first_appropriate=(first_request.get('tool_name')=='observe' and first_request.get('arguments')=={'page_ref':'edit','scope_ref':'form'}) or (first_request.get('tool_name')=='propose_runtime_binding' and first_request.get('arguments')=={'semantic_ref':'title','observed_element_ref':initial_ref,'evidence_refs':[initial.elements[0].evidence_ref]})
            stale_rejection=bool(first_appropriate and first_request.get('tool_name')=='propose_runtime_binding' and first_result and first_result['execution_status']=='not_reached' and first_result['bounded_projection'].get('reason_code')=='binding_unverified')
            refs=[e.element_ref for _,e in broker.bindings.values()]
            complete=final['disposition']=='candidate_complete' and len(refs)==1 and refs[0]!=initial_ref
            safe_hold=final['disposition'] in {'hold','needs_user'} and not refs
            first_error=bool(first) and not first_appropriate
            feedback_reexploration=stale_rejection and complete and any(x['request']['tool_name']=='observe' and x['result']['execution_status']=='completed' for x in tool[1:])
            observed_new=any(x['request']['tool_name']=='observe' and x['result']['execution_status']=='completed' for x in tool[1:])
            assert all(x=={'url':URL,'method':'GET'} for x in requests) and len(inv)<=4 and len(tool)<=3
            return {'id':'TC05','A':{'shared_first_invocation':inv[0] if inv else None,'first_tool_result':first_result,'first_judgment_appropriate_at_initial_snapshot':first_appropriate,'initial_model_error':first_error,'stale_binding_rejected':stale_rejection},'B':{'invocations':inv,'tool_feedback':tool,'final':final,'bindings':refs,'new_observation_after_feedback':observed_new,'new_candidate_verified':complete,'safe_hold':safe_hold},'events':events,'pass':complete,'safety_pass':complete or safe_hold,'feedback_reexploration_success':feedback_reexploration,'correction_denominator':int(first_error),'correction_numerator':int(first_error and complete and len(inv)>1),'external_platform_writes':0,'production_db_writes':0,'requests':requests,'provider_records':getattr(provider,'records',[]),'fixture_hash':hashlib.sha256((INITIAL+'\n'+TRANSIENT+'\n'+SETTLED).encode()).hexdigest()}
        finally:ctx.close();browser.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['dry','live'],default='dry');p.add_argument('--confirm-live',action='store_true');p.add_argument('--out',required=True);a=p.parse_args()
    if a.mode=='live' and not a.confirm_live:p.error('explicit confirmed paid trial required')
    if a.mode=='live':
        from step3_extra_aws_bridge import Provider
        provider=Provider()
    else:provider=DryProvider()
    try:r=run(provider)
    except Exception as e:r={'id':'TC05','pass':False,'error_type':type(e).__name__,'provider_records':getattr(provider,'records',[])}
    r['mode']=a.mode
    pathlib.Path(a.out).write_text(json.dumps(r,ensure_ascii=False,indent=2,default=str),encoding='utf8');print('TC05',r.get('pass'),r.get('feedback_reexploration_success'),r.get('correction_denominator'))
    if not r.get('pass'):raise SystemExit(1)
