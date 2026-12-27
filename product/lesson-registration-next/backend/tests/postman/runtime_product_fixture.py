"""Isolated product FastAPI app using the existing R03 Harness and synthetic adapters only."""
import base64, hashlib, sys
from pathlib import Path
from datetime import timedelta
from uuid import UUID

BACKEND = Path(__file__).resolve().parents[2]
RUNTIME_ROOT = HARNESS_BACKEND = BACKEND
sys.path.insert(0, str(BACKEND))
from fastapi import Request
from fastapi.responses import JSONResponse
import uvicorn
from app.adapters.mock.external import FakePlatform, FakePlatformWorld, MockAccessProbe, MockExternalCommands, MockProfileStore, MockRemoteViewer, operations_claim_verifier
from app.adapters.mock.services import MockObjectStorage
from app.main import create_app
from app.ports.storage import UploadGrant
from app.services.container import Services
from app.services.preparation.conversion import ConversionResult
from app.services.import_projection import ImportProjection
from app.services.reference.service import SupportFacts, SupportPolicy
from app.services.write_projection import LessonTextMapping
from tests.r03.support import Harness

HOST, PORT, ORIGIN = '127.0.0.1', 18178, 'http://127.0.0.1:18178'
RULES = 'sha256:postman-local-fixture'
class Support(SupportPolicy):
    def facts(self, anchor, row, purpose, target=None): return SupportFacts('supported', None)
class Converter:
    fail = False
    last_supplement = {}
    race_lesson = False
    race_reference = False
    def convert(self, request):
        if self.race_lesson:
            self.race_lesson=False
            from dataclasses import replace
            row=harness.db.lessons.get(request.lesson_id,request.account_id)
            assert row is not None
            harness.db.lessons.update(replace(row,latest={"lesson":{"title":"Synthetic concurrent latest edit"}}),row.version)
        if self.race_reference:
            self.race_reference=False
            harness.db.platforms.insert_reference_version(0,'https://synthetic-platform.invalid','Synthetic Platform',{'version':2,'pages':[{'page_url':'https://synthetic-platform.invalid/new-v2','items':[]}]})
        if self.fail: raise TimeoutError('synthetic converter timeout')
        self.last_supplement = dict(request.supplement or {})
        title=((request.latest or {}).get('lesson') or {}).get('title')
        title = self.last_supplement.get('title', title)
        if not title:
            return ConversionResult('NEEDS_USER','NOT_READY',[],[{'target':'title','field_name':'Title','reason_code':'MISSING_FACT','owner':'USER','lesson_path':'/latest/lesson/title'}],None)
        item={'field_id':'title','field_name':'Title','mode':'CODE','executor':'CODE','value':title,'value_type':'string','status':'READY','produced_by':'CODE','sources':[{'pointer':'/latest/lesson/title'}],'constraint_results':[],'binding':{'field':'title'},'requires':[],'when_runtime_checks':[],'applied_diff':'NOT_APPLICABLE'}
        return ConversionResult('COMPLETED','READY_FOR_APPROVAL',[item],[],{'rules_blob':RULES})
class Storage(MockObjectStorage):
    unavailable=False
    def issue_upload_grant(self, account_id, file_id, size_bytes, media_type, sha256, ttl_seconds):
        if self.unavailable: raise ConnectionError('synthetic storage unavailable')
        grant=super().issue_upload_grant(account_id,file_id,size_bytes,media_type,sha256,ttl_seconds)
        return UploadGrant(url=f'{ORIGIN}/__fixture/upload',fields={**grant.fields,'x-key':f'{account_id}/{file_id}'},expires_at=grant.expires_at)

platform=FakePlatform(1,base_url='https://synthetic-platform.invalid')
platform2=FakePlatform(2,base_url='https://synthetic-platform-2.invalid')
world=FakePlatformWorld(platform,platform2)
converter=Converter(); storage=Storage()
harness=Harness(env={'TRUSTED_ORIGINS':ORIGIN,'COOKIE_SECURE':'false','EXTERNAL_EXECUTION_ENABLED':'true','AI_TRANSFER_POLICY_VERSION':'postman-runtime-fixture-v1','METRICS_BEARER_TOKEN':'postman-runtime-metrics-token-0123456789','MATERIALS_BASE_URL':'https://fixture.invalid','UPLOAD_GRANT_BUDGET_BYTES':'20000000'},
    storage=storage,converter=converter,support_policy=Support(),external_access=MockAccessProbe(world),
    external_commands=MockExternalCommands(world,operations_claim_verifier(None)) if False else None)
# Replace commands after Harness created so its claim verifier closes over the in-memory DB.
from app.adapters.mock.external import MockExternalCommands
services=harness.app.state.services
_original_google_verify = harness.google.verify
services.external_commands=MockExternalCommands(world,operations_claim_verifier(harness.db))
services.external_access=MockAccessProbe(world); services.external_profiles=MockProfileStore(); services.external_viewer=MockRemoteViewer(f'{ORIGIN}/viewer')
services.browser_isolated=True
services.write_text_mappings=(LessonTextMapping(1,1,RULES,'title'),LessonTextMapping(2,1,RULES,'title'))
services.write_admission=lambda uow,target,purpose: True
services.import_projector=lambda target,fields,snapshot: ImportProjection({'lesson':{'title': next((x.value for x in fields if x.field_id=='title'), 'Imported')}})
harness.db.platforms.seed('Synthetic Platform','https://synthetic-platform.invalid',{'version':1,'pages':[{'page_url':'https://synthetic-platform.invalid/new','items':[]}]},is_supported=True)
harness.db.platforms.seed('Synthetic Platform 2','https://synthetic-platform-2.invalid',{'version':1,'pages':[{'page_url':'https://synthetic-platform-2.invalid/new','items':[]}]},is_supported=True)
# Static public reference fixture copied from the runtime source tree; no network access.
prompie_doc = __import__('json').loads((RUNTIME_ROOT/'app/adapters/platform_seed/references/prompie.json').read_text(encoding='utf-8'))
prompie_row = harness.db.platforms.seed('Prompie synthetic fixture','https://prompie.com',prompie_doc['reference'],is_supported=True)
app=harness.app

@app.get('/__fixture/state')
def fixture_state():
    account=harness.db.accounts.get_by_google_sub(harness.google.sub)
    from app.schemas.contract import CONTRACT
    import app.main as loaded_main
    spec_path=Path(__import__('app.schemas.contract',fromlist=['']).__file__).with_name('openapi-v17.5.json')
    return {'synthetic':True,'db':'in-memory product repository','app_source':Path(loaded_main.__file__).resolve().relative_to(BACKEND.resolve()).as_posix(),'contract_version':'17.5.0','openapi_sha256':hashlib.sha256(__import__('json').dumps(__import__('json').loads(spec_path.read_text(encoding='utf-8')),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest(),'account_id':account.id if account else None,'prompie_platform_id':prompie_row.id,'converter_supplement':converter.last_supplement,
      'lessons':[{'lesson_id':str(x.id),'account_id':x.account_id,'version':x.version,'draft':x.draft,'latest':x.latest,'applied':x.applied,'retired':x.retired_at is not None} for x in harness.db.state.lessons.values()],
      'operation_rows':[{'id':x.id,'type':x.type.value,'action':x.action,'refs':list(x.record_refs),'data':x.data} for x in harness.db.state.operations],
      'external_effects':[{'claim_id':x[0],'purpose':x[1],'url':x[2]} for x in world.effects],
      'platform_listings':[{'url':x.url,'title':x.content.get('title'),'owner':x.owner} for p in (platform,platform2) for x in p.listings.values()],
      'storage_final':[{'account_id':k[0],'file_id':str(k[1])} for k in storage.final]}

@app.post('/__fixture/control')
async def fixture_control(request: Request):
    body=await request.json(); account=harness.db.accounts.get_by_google_sub(harness.google.sub)
    target_platform=platform if body.get('platform_id',1)==1 else platform2
    if 'login' in body and account: target_platform.login[account.id]=body['login']
    if 'fault' in body: target_platform.fault=body['fault']
    if 'converter_fail' in body: converter.fail=bool(body['converter_fail'])
    if body.get('race_lesson'): converter.race_lesson=True
    if body.get('race_reference'): converter.race_reference=True
    if body.get('import_projection_invalid'):
        services.import_projector=lambda target,fields,snapshot: ImportProjection({'lesson':{'unknown_property':'invalid'}})
    if body.get('inject_active_claim') and account:
        from app.services.operations.writer import OperationWriter
        lid=str(UUID(body['inject_active_claim']))
        assert harness.db.lessons.get(UUID(lid),account.id)
        writer=OperationWriter(harness.db.operations)
        req=writer.request(account.id,'W03',{'request_id':'synthetic-fence-precondition','operation':'CREATE','targets':[{'lesson_id':lid,'platform_id':1}]})
        claim=writer.task(account.id,'CREATE_EXTERNAL',(req,),{'execution_claim':True,'goal_index':0,'scope_key':'synthetic-fence','platforms_version':1})
        return {'synthetic':True,'claim_id':claim,'work_request_id':req}

    if 'commit_script' in body: harness.db.commit_script=list(body['commit_script'])
    if 'storage_unavailable' in body: storage.unavailable=bool(body['storage_unavailable'])
    if 'bad_google_proof' in body:
        if body['bad_google_proof']:
            from app.ports.google_proof import GoogleProofResult, ProofStatus
            harness.google.verify=lambda credential,audience,nonce=None: GoogleProofResult(ProofStatus.INVALID)
        else: harness.google.verify=_original_google_verify
    if 'ai_policy_missing' in body: object.__setattr__(harness.app.state.settings,'ai_transfer_policy_version',None if body['ai_policy_missing'] else 'postman-runtime-fixture-v1')
    if 'upload_budget_bytes' in body: object.__setattr__(harness.app.state.settings,'upload_grant_budget_bytes',int(body['upload_budget_bytes']))
    if 'runtime_started' in body: harness.app.state.runtime_started=bool(body['runtime_started'])
    if 'clock_advance_seconds' in body: harness.clock.now += timedelta(seconds=int(body['clock_advance_seconds']))
    if body.get('db_next_unavailable'): harness.db.fail_from_enter=harness.db.enters+1
    if body.get('db_fail_offset'): harness.db.fail_from_enter=harness.db.enters+int(body['db_fail_offset'])
    if body.get('clear_db_fault'): harness.db.fail_from_enter=None; harness.db.fail_on_enter=None
    if body.get('db_unhandled'): harness.db.fail_on_enter=RuntimeError('synthetic repository fault')
    if body.get('change_reference'): harness.db.platforms.insert_reference_version(0,'https://synthetic-platform.invalid','Synthetic Platform',{'version':2,'pages':[{'page_url':'https://synthetic-platform.invalid/new-v2','items':[]}]})
    if body.get('create_listing') and account:
        platform.login[account.id]='ok'; listing=platform.new_listing(account.id,{'title':body.get('title','Synthetic external lesson')})
        return {'synthetic':True,'listing_url':listing.url,'account_id':account.id}
    return {'synthetic':True,'account_id':account.id if account else None,'login':target_platform.login.get(account.id) if account else None,'fault':target_platform.fault,'converter_fail':converter.fail}

@app.post('/__fixture/stage')
async def fixture_stage(request: Request):
    body=await request.json(); account_id=int(body['account_id']); fid=UUID(body['file_id'])
    data=base64.b64decode(body['data_b64']); grant=storage.grants[(account_id,fid)]
    ok=storage.upload(account_id,fid,data,body['media_type'],grant[2])
    return JSONResponse({'synthetic':True,'account_id':account_id,'file_id':str(fid),'staged_bytes':len(data),'staged':ok},status_code=200 if ok else 400)
@app.post('/__fixture/upload')
async def fixture_upload(request: Request):
    key=request.headers.get('x-key',''); account,file_id=key.split('/',1); fid=UUID(file_id)
    grant=storage.grants[(int(account),fid)]
    ok=storage.upload(int(account),fid,await request.body(),request.headers.get('content-type','application/octet-stream'),grant[2])
    return JSONResponse({'synthetic':True,'staged':ok},status_code=201 if ok else 400)

if __name__=='__main__':
    print(f'Runtime-copy product FastAPI routes on {ORIGIN}; in-memory repository; synthetic adapters; no egress',flush=True)
    uvicorn.run(app,host=HOST,port=PORT,log_level='warning')
