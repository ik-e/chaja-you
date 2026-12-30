import os, json, base64, sys, time
from pathlib import Path
from app.adapters.openai_model import OpenAIResponsesProvider,_http_transport
from app.ai.work_recovery import recovery_profile
from app.ports.model_provider import ModelRequest
from app.services.operations.safety import assert_safe_payload
from jsonschema import Draft202012Validator
from ai_campaign_budget import CampaignBudget,BudgetDenied
class Budget(CampaignBudget):
    def reserve(self, model, output_cap):
        snap=self.snapshot()
        if snap['unknown_or_inflight_usd'] or snap['blocked'] or sum(snap['generation_reservations'].values())>=18:
            raise BudgetDenied('step4_healing_campaign_stop')
        if model!='gpt-6-luna' or output_cap>1500:raise BudgetDenied('model_or_output_cap')
        return super().reserve(model,output_cap)
root=Path('/evidence')
data=json.loads(base64.b64decode(sys.argv[1]))
profile=recovery_profile(12000,1500)
assert data['agent']=='W03' and data['instructions']==profile.instructions and data['output_schema']==profile.output_schema
assert Draft202012Validator(profile.input_schema).is_valid(data['input'])
assert_safe_payload(data['input'])
assert data['input']['target_ref'] and set(data['input']['limits']['allowed_tools']) <= {'navigate','observe','propose_runtime_binding'}
assert os.environ['OPENAI_MODEL']=='gpt-6-luna'
budget=Budget(root/'campaign.sqlite3',limit=100000000)
key=Path('/run/secrets/openai_api_key').read_text().strip()
record={}
def transport(url,headers,payload,timeout):
    record.update(schema=payload['text']['format']['name'],strict=payload['text']['format']['strict'],store=payload['store'],provider_tools_present='tools' in payload,max_output_tokens=payload['max_output_tokens'])
    try:code,body=budget.request(_http_transport,url,headers,payload,timeout,record)
    except BudgetDenied as exc:record['budget_denial']=str(exc);code,body=429,None
    record['http_status']=code
    return code,body
provider=OpenAIResponsesProvider(key,os.environ['OPENAI_MODEL'],transport=transport)
t=time.monotonic()
result=provider.generate(ModelRequest(data['agent'],data['instructions'],data['input'],data['output_schema'],min(1500,data['max_output_tokens']),min(30,data['timeout_seconds'])))
output=result.output if result.output is not None and Draft202012Validator(profile.output_schema).is_valid(result.output) else None
if output is not None:assert_safe_payload(output)
answer={'status':result.status.value,'output':output,'input_tokens':result.input_tokens,'output_tokens':result.output_tokens,'elapsed_seconds':round(time.monotonic()-t,3),'transport':record,'budget':budget.snapshot()}
(root/('fixture-reply-'+data['probe_id']+'.json')).write_text(json.dumps(answer,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(answer,ensure_ascii=False),flush=True)

