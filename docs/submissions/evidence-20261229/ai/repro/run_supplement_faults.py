import os
import pathlib,time,json
from dataclasses import replace
from app.ports.external import AttemptEvidence,EffectState
from app.ports.types import OperationType
from app.services.change_work import ChangeWorkService
from app.services.work_recovery import CLAIM_SETTLE_GRACE,recover_expired_work
from app.services.work_runtime import LiveWork,WORK_DEADLINE
from tests.r03.test_work_restart_recovery import orphaned_claim
from tests.r03.test_work_recovery import setup, prepped, mutate, NOW
import pytest
from app.adapters.mock import in_memory
in_memory._now=lambda: NOW # same autouse DB clock as source tests
OUT=pathlib.Path(os.environ['EVIDENCE_DIR'])
rows=[]
for mode in ('transient_db_record','persistent_db_record'):
    t0=time.monotonic();events=[];commands=[];incidents=[]
    def event(name,**d):events.append({'event':name,'elapsed_seconds':round(time.monotonic()-t0,6),**d})
    h,owner,csrf,account,browser=setup();services=h.app.state.services
    services.write_admission=lambda uow,target,purpose:True
    services.incident_notifier=lambda inc:(incidents.append(inc),event('incident_generated',event_class=str(inc.event_class)))
    lesson_id,body=prepped(h,owner,csrf,account)
    original=h.db.lessons.get(lesson_id,account)
    def execute(cmd,ref):
        commands.append(cmd)
        event('t1_db_commit_failure_injected')
        h.db.commit_script=['not_committed','committed' if mode=='transient_db_record' else 'not_committed']
        return AttemptEvidence(EffectState.CONFIRMED,cmd.claim_record_id,cmd.target.url,cmd.expected_effects)
    browser.execute=execute
    with pytest.MonkeyPatch.context() as mp:
        orig=ChangeWorkService._record_effect
        def wrapped(*args,**kw):
            event('t3_record_effect_begin')
            try:return orig(*args,**kw)
            finally:event('record_effect_call_end')
        mp.setattr(ChangeWorkService,'_record_effect',wrapped)
        response=mutate(owner,'POST','/executions',csrf,json=body)
        result=owner.get(response.headers['location'])
        event('t4_result_lookup',status_code=result.status_code)
        effect=(result.json()['data']['results'][0]['external_effect'] if result.status_code==200 else None)
        if effect:event('api_effect',value=effect)
        repeated=mutate(owner,'POST','/executions',csrf,json=body)
        ends=h.db.operations.find_by_first_ref(commands[0].claim_record_id,OperationType.END)
        passed=(response.status_code==202 and repeated.json()==response.json() and len(commands)==1 and (result.status_code==200 and effect=='confirmed' and len(ends)==1 if mode=='transient_db_record' else result.status_code==503 and not ends and h.db.lessons.get(lesson_id,account)==original))
        rows.append({'case_id':mode,'injection':'one or two synthetic DB commits fail after already confirmed synthetic external effect','pass':passed,'status_code':result.status_code,'external_effect':effect,'commands':len(commands),'claim_end_count':len(ends),'virtual_db':True,'events':events,'elapsed_seconds':round(time.monotonic()-t0,6),'real_external_writes':0,'production_db_writes':0,'provider_calls':0})
for mode in ('orphaned_process_before_grace','orphaned_process_after_grace'):
    t0=time.monotonic();events=[]
    def event(name,**d):events.append({'event':name,'elapsed_seconds':round(time.monotonic()-t0,6),**d})
    event('fault_fixture_start')
    h,owner,account,services,work_id,claim,commands,incidents=orphaned_claim()
    event('synthetic_process_died_after_claim',claim_attempt=1)
    later=replace(services,clock=lambda: NOW+WORK_DEADLINE+(CLAIM_SETTLE_GRACE/2 if mode.endswith('before_grace') else CLAIM_SETTLE_GRACE),live_work=LiveWork())
    def notify(inc):incidents.append(inc);event('incident_generated',event_class=str(inc.event_class))
    later.incident_notifier=notify
    event('t3_recovery_sweep_begin',policy_virtual_elapsed_s=(WORK_DEADLINE+(CLAIM_SETTLE_GRACE/2 if mode.endswith('before_grace') else CLAIM_SETTLE_GRACE)).total_seconds())
    recovered=recover_expired_work(later,account,work_id)
    event('recovery_sweep_end',recovered=recovered)
    result=owner.get(f'/works/{work_id}')
    event('t4_work_lookup',status_code=result.status_code)
    effect=result.json()['data']['results'][0]['external_effect'] if result.status_code==200 else None
    if recovered:ChangeWorkService(later,True).run(account,work_id)
    passed=(len(commands)==1 and (not recovered and result.status_code==503 if mode.endswith('before_grace') else recovered and effect=='unknown'))
    rows.append({'case_id':mode,'injection':'ProcessDied exception after claim, fake clock advancement (no real OS kill)','pass':passed,'status_code':result.status_code,'external_effect':effect,'commands':len(commands),'events':events,'elapsed_seconds':round(time.monotonic()-t0,6),'real_external_writes':0,'production_db_writes':0,'provider_calls':0})
(OUT/'w03-supplement-fault-injection.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for row in rows:print(json.dumps(row,ensure_ascii=False))
