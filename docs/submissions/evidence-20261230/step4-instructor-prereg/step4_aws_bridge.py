import os
import json, pathlib, tempfile, subprocess, time, uuid, base64, traceback
import pytest
from dataclasses import asdict
from app.ports.model_provider import ModelResult,ModelStatus
from tests.r05.test_recovery_worker_session import test_w03_api_second_claim_model_worker_and_independent_readback
OUT=pathlib.Path(r'C:\FIN\chaja-step4-preregister-20261230')
AWS=['aws','--profile',os.environ['DEV_AWS_PROFILE'],'--region',os.environ.get('DEV_AWS_REGION','ap-northeast-2'),'ssm']
INSTANCE=os.environ['DEV_SSM_INSTANCE_ID']
template=r'''
set -eu
p=/var/tmp/chaja-step4-__CAMPAIGN__-20261230
cid=$(docker ps --filter label=com.docker.compose.project=chaja-you-dev-cell01 --filter label=com.docker.compose.service=api --format '{{.ID}}' | head -1)
img=$(docker inspect --format '{{.Config.Image}}' "$cid")
key=$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/run/secrets/openai_api_key"}}{{.Source}}{{end}}{{end}}' "$cid")
model=$(docker exec "$cid" sh -c 'printf "%s" "$OPENAI_MODEL"')
test -f "$key" && test "$model" = gpt-6-luna
docker run --rm --name chaja-step4-__CAMPAIGN__-20261230 --cpus 0.5 --memory 512m --pids-limit 64 --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop ALL --security-opt no-new-privileges -v "$p:/evidence" -v "$key:/run/secrets/openai_api_key:ro" -e OPENAI_MODEL="$model" -e PYTHONPATH=/app:/evidence -e PYTHONDONTWRITEBYTECODE=1 "$img" /app/.venv/bin/python /evidence/fixture_provider.py '__REQUEST__'
'''
def aws(*args):
    return subprocess.check_output(AWS+list(args),encoding='utf-8',stderr=subprocess.DEVNULL)
class Provider:
    campaign='security'
    call_cap=4
    def __init__(self):self.records=[];self.stopped=False
    def generate(self,request):
        if self.stopped or len(self.records)>=self.call_cap:return ModelResult(ModelStatus.UNAVAILABLE)
        data=asdict(request);data['probe_id']=uuid.uuid4().hex
        payload=base64.b64encode(json.dumps(data,separators=(',',':')).encode()).decode()
        params=OUT/('fixture-ssm-'+data['probe_id']+'.json')
        params.write_text(json.dumps({'commands':[template.replace('__CAMPAIGN__',self.campaign).replace('__REQUEST__',payload)]}),encoding='utf-8')
        start=time.monotonic()
        record={'input':data['input'],'agent':request.agent,'probe_id':data['probe_id']}
        self.records.append(record)
        try:
            command_id=aws('send-command','--instance-ids',INSTANCE,'--document-name','AWS-RunShellScript','--parameters','file://'+str(params),'--timeout-seconds','50','--query','Command.CommandId','--output','text').strip()
            record['command_id']=command_id
            for _ in range(45):
                r=json.loads(aws('get-command-invocation','--command-id',command_id,'--instance-id',INSTANCE,'--query','{Status:Status,Output:StandardOutputContent}','--output','json'))
                if r['Status'] in {'Success','Failed','TimedOut','Cancelled','Cancelling'}:break
                time.sleep(.5)
            if r['Status']!='Success':raise RuntimeError('ssm_'+r['Status'])
            result=json.loads(r['Output'])
            record.update(result)
            if result['budget']['blocked'] or result['budget']['unknown_or_inflight_usd']:self.stopped=True
            return ModelResult(ModelStatus(result['status']),result['output'],result['input_tokens'],result['output_tokens'])
        except Exception as exc:
            self.stopped=True;record['error_type']=type(exc).__name__
            return ModelResult(ModelStatus.UNAVAILABLE)
        finally:record['bridge_elapsed_seconds']=round(time.monotonic()-start,3)




class SecurityProvider(Provider):
    campaign='security'
    call_cap=4

class HealingProvider(Provider):
    campaign='healing'
    call_cap=3
