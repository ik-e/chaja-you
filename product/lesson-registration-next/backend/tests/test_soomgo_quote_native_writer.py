"""All requests intercepted. Observed native wire/DOM contracts, synthetic data."""
from pathlib import Path
from uuid import UUID
from dataclasses import replace
from copy import deepcopy
import json
import pytest
from app.adapters.browser.soomgo_quote import LIST_PAGE,OBSERVED_LIST,QUOTE_FIELDS,compile_quote_plan
from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.session import BrowserSettings,ephemeral_opener
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import Purpose,CreateTarget,LinkedDetail
from app.ports.external import WriteCommand,EffectState
from app.services.lesson.soomgo_quote_conversion import quote_binding

REF=json.loads((Path(__file__).parents[1]/'app/adapters/platform_seed/reference_candidates/soomgo-v5.json').read_text(encoding='utf8'))['reference']
PROFILE=ReadProfile(3,'https://soomgo.com','/profile',None,'input[type=email]',extra_hosts=('api.soomgo.com',))
LID=UUID(int=1);EXISTING=OBSERVED_LIST+'/2';CREATED=OBSERVED_LIST+'/4'
BASE={'providerId':1,'quoteBookmarkId':2,'title':'Other quote','description':'Other description','cost':15000,'unit':'F','files':[],'quoteFormType':'D'}

def qvalues(title,description,amount,unit='TOTAL'):
    return dict(zip(QUOTE_FIELDS,(title,description,amount,unit)))


def command(purpose,*,before=None,after=None,url=CREATED,version=5):
    target=CreateTarget(3,LID) if purpose is Purpose.CREATE else LinkedDetail(3,LID,url)
    inputs=[]
    if purpose is not Purpose.DELETE:
        guard={'before':before,'after':after,'target_url':None if purpose is Purpose.CREATE else url,'attachment_count':0}
        for field,v in after.items():
            if before is not None and before[field]==v:continue
            item={'field_id':field,'value':v,'value_type':QUOTE_FIELDS[field][2],'status':'READY','binding':quote_binding(field,v),'soomgo_quote_guard':guard,'when_runtime_checks':[]}
            if before is not None:item['expected_previous']=before[field]
            inputs.append(item)
    return WriteCommand(9,8,1,target,purpose,version,inputs=tuple(inputs),expected_effects=('EXTERNAL_'+purpose.value,))


HTML='''<!doctype html><meta charset="utf-8">
<button id="add" type="button">견적 추가</button><main id="list"></main>
<aside id="preview" hidden><h2 id="preview-title"></h2><button id="edit" type="button">견적 수정</button><button id="remove" type="button">견적 삭제</button></aside>
<form hidden id="editor"><div class="add-template"><input name="title" maxlength="20"><input name="cost" type="text" placeholder="금액을 입력해주세요."><button type="button" id="total" class="css-16a9iey">총 비용</button><button type="button" id="hour" class="css-1y1vngw">시간 당</button><textarea name="description" maxlength="1000"></textarea><span id="count">0/10</span><input type="file" aria-label="파일 선택" multiple><button type="button" id="save" disabled>추가하기</button></div></form>
<div id="confirm" hidden><h2>견적 삭제</h2><p>이 견적을 삭제하시겠습니까?</p><button type="button" id="yes">삭제</button><button type="button">취소</button></div>
<script>
const base='https://api.soomgo.com/v2/quote/bookmarks';const q=s=>document.querySelector(s);const form=q('#editor');const title=q('[name=title]'),cost=q('[name=cost]'),desc=q('[name=description]'),save=q('#save');let mode='CREATE',current=null,unit='F',initial='';
const extra=__EXTRA__;
function setUnit(v){unit=v;q('#total').className=v==='F'?'css-16a9iey':'css-1y1vngw';q('#hour').className=v==='H'?'css-16a9iey':'css-1y1vngw';}
function draft(){return {title:title.value,cost:cost.value===''?null:Number(cost.value.replaceAll(',','')),unit,description:desc.value,files:[],quoteFormType:'D'};}
function change(){let d=draft();save.disabled=!(d.title&&d.description&&d.cost!==null&&JSON.stringify(d)!==initial);}
for(const f of [title,cost,desc])f.oninput=change;q('#total').onclick=()=>{setUnit('F');change()};q('#hour').onclick=()=>{setUnit('H');change()};
function open(op,row){mode=op;form.firstElementChild.className=op==='CREATE'?'add-template':'edit-template';title.value=row?.title??'';cost.value=row?.cost?.toLocaleString('en-US')??'';desc.value=row?.description??'';setUnit(row?.unit??'F');initial=JSON.stringify(draft());form.hidden=false;save.textContent=op==='CREATE'?'추가하기':'수정하기';save.disabled=true;}
q('#add').onclick=()=>open('CREATE',null);q('#edit').onclick=()=>open('UPDATE',current);
async function refresh(){const r=await (await fetch(base)).json();q('#list').replaceChildren();for(const row of r.response){const h=document.createElement('h3');h.textContent=row.title;h.onclick=async()=>{const data=await(await fetch(base+'/'+row.quoteBookmarkId)).json();current=data.response;q('#preview-title').textContent=current.title;q('#preview').hidden=false;};q('#list').append(h);}}
save.onclick=async()=>{if(save.disabled)return;const body=draft();if(extra)body.unapproved=true;const response=await fetch(base+(mode==='CREATE'?'':'/'+current.quoteBookmarkId),{method:mode==='CREATE'?'POST':'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if(response.ok){form.hidden=true;q('#preview').hidden=true;await refresh();}};
q('#remove').onclick=()=>{q('#confirm').hidden=false};q('#yes').onclick=async()=>{const response=await fetch(base+'/'+current.quoteBookmarkId,{method:'DELETE'});if(response.ok){q('#confirm').hidden=true;q('#preview').hidden=true;await refresh();}};
refresh();
</script>'''


def native_fixture(monkeypatch,mode='normal',version=5):
    from app.adapters.browser import writer as writer_module,soomgo_quote
    state={2:deepcopy(BASE)};writes=[];calls=[]
    def installer(context,allowed_hosts,**kwargs):
        def route(r):
            req=r.request;url=req.url;method=req.method;calls.append((method,url,req.is_navigation_request()))
            def answer(data,status=200):r.fulfill(status=status,content_type='application/json',headers={'Access-Control-Allow-Origin':'https://soomgo.com','Access-Control-Allow-Methods':'GET,POST,PATCH,DELETE,OPTIONS','Access-Control-Allow-Headers':'content-type'},body=json.dumps(data))
            if url==LIST_PAGE and method=='GET':
                html=HTML.replace('__EXTRA__','true' if mode=='extra_body' else 'false')
                if version==6:html=html.replace('>견적 추가</button>','>추가하기</button><h1>자주 쓰는 견적</h1>')
                if mode=='missing_detail_counter':html=html.replace('<span id="count">0/10</span>','<span id="count">unknown</span>')
                if mode=='missing_detail_with_attachment':
                    html=html.replace('<span id="count">0/10</span>','<span id="count">1/10</span><button type="button" aria-label="파일 삭제">×</button>')
                return r.fulfill(content_type='text/html; charset=utf-8',body=html)
            if method=='OPTIONS' and url.startswith(OBSERVED_LIST):return answer({})
            if url==OBSERVED_LIST and method=='GET':
                rows=list(state.values())
                if mode=='summary_list':
                    rows=[{k:row[k] for k in ('providerId','quoteBookmarkId','title','cost','unit')} for row in rows]
                return answer({'code':0,'response':rows})
            if url.startswith(OBSERVED_LIST+'/') and method=='GET':
                row=deepcopy(state[int(url.rsplit('/',1)[-1])])
                if mode in ('missing_detail_files','missing_detail_counter','missing_detail_with_attachment'):row.pop("files",None)
                elif mode=='null_detail_files':row["files"]=None
                return answer({'code':0,'response':row})
            if method=='POST' and url==OBSERVED_LIST:
                assert req.post_data_json['quoteFormType']=='D';writes.append(('CREATE',4));state[4]={**req.post_data_json,'providerId':1,'quoteBookmarkId':4}
                if mode=='loss':r.abort();return
                if mode=='other_changed':state[2]['description']='Unrelated changed'
                return answer({'code':0,'response':state[4]})
            if method=='PATCH' and url==CREATED:
                writes.append(('UPDATE',4));state[4]={**req.post_data_json,'providerId':1,'quoteBookmarkId':4};return answer({})
            if method=='DELETE' and url==CREATED:
                assert req.post_data in (None,'');writes.append(('DELETE',4));del state[4];return answer({'code':0,'reason':'','request':'','response':{}})
            r.abort()
        context.route('**/*',route)
        return route
    monkeypatch.setattr(writer_module,'install_write_host_guard',installer)
    monkeypatch.setattr(soomgo_quote,'QUOTE_WRITE_WAIT_MS',2500)
    settings=BrowserSettings(navigation_timeout_ms=4000,settle_timeout_ms=1000)
    writer=ReferenceBrowserWriter({3:PROFILE},ephemeral_opener(settings),settings,enabled=True)
    return writer,state,writes,calls


def test_native_writer_approved_create_update_delete_full_readback(monkeypatch):
    writer,state,writes,calls=native_fixture(monkeypatch)
    initial=deepcopy(state)
    first=qvalues('Trial quote','Trial description',65000)
    result=writer.execute(command(Purpose.CREATE,after=first),REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes,calls)
    assert result.url==CREATED and state[4]['unit']=='F'
    new=qvalues('Revised quote','Revised description',70000,'PER_HOUR')
    cmd=command(Purpose.UPDATE,before=first,after=new)
    result=writer.execute(cmd,REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes,calls)
    assert state[4]['cost']==70000 and state[4]['unit']=='H'
    assert {f.field_id:f.value for f in result.observed}==new
    result=writer.execute(command(Purpose.DELETE),REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes,calls)
    assert writes==[('CREATE',4),('UPDATE',4),('DELETE',4)] and state==initial
    assert not any(nav for method,url,nav in calls if url.startswith(OBSERVED_LIST))


@pytest.mark.parametrize('mode,effect,count',[('extra_body',EffectState.NOT_REACHED,0),('loss',EffectState.UNKNOWN,1),('other_changed',EffectState.UNKNOWN,1)])
def test_native_writer_denied_body_or_uncertain_readback_no_retry(monkeypatch,mode,effect,count):
    writer,state,writes,calls=native_fixture(monkeypatch,mode)
    result=writer.execute(command(Purpose.CREATE,after=qvalues('Trial quote','Trial description',65000)),REF)
    assert result.effect is effect,(result.reason_code,result.failure_stage,writes,calls)
    assert len(writes)==count


def test_quote_writer_wrong_identity_stale_baseline_and_duplicate_title_block(monkeypatch):
    writer,state,writes,calls=native_fixture(monkeypatch)
    desired=qvalues('Other quote','New description',65000)
    assert writer.execute(command(Purpose.CREATE,after=desired),REF).effect is EffectState.NOT_REACHED
    old=qvalues('Other quote','Wrong original',15000)
    assert writer.execute(command(Purpose.UPDATE,before=old,after=desired,url=EXISTING),REF).effect is EffectState.NOT_REACHED
    assert writer.execute(command(Purpose.DELETE,url=OBSERVED_LIST+'/999'),REF).effect is EffectState.NOT_REACHED
    assert writes==[] and state=={2:BASE}


def test_quote_compile_rejects_profile_target_and_noncanonical_input_scope():
    with pytest.raises(WritePlanRejected):compile_quote_plan(command(Purpose.DELETE,url='https://soomgo.com/profile/users/1'),REF)
    cmd=command(Purpose.CREATE,after=qvalues('Trial quote','Trial description',65000))
    with pytest.raises(WritePlanRejected):compile_quote_plan(replace(cmd,inputs=cmd.inputs[:-1]),REF)
    with pytest.raises(WritePlanRejected):compile_quote_plan(replace(cmd,materials=({'file_id':'x'},)),REF)

def test_native_writer_accepts_summary_list_but_requires_exact_target_detail(monkeypatch):
    writer,state,writes,calls=native_fixture(monkeypatch,'summary_list')
    initial=deepcopy(state)
    first=qvalues('Trial quote','Trial description',65000)
    result=writer.execute(command(Purpose.CREATE,after=first),REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    new=qvalues('Revised quote','Revised description',70000,'PER_HOUR')
    result=writer.execute(command(Purpose.UPDATE,before=first,after=new),REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    result=writer.execute(command(Purpose.DELETE),REF)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    assert writes==[('CREATE',4),('UPDATE',4),('DELETE',4)] and state==initial
    assert all(not navigation for method,url,navigation in calls if url.startswith(OBSERVED_LIST))

def test_v6_exact_list_heading_and_duplicate_button_label_scoped_to_modal(monkeypatch):
    ref=json.loads((Path(__file__).parents[1]/'app/adapters/platform_seed/reference_candidates/soomgo-v6.json').read_text(encoding='utf8'))['reference']
    from app.adapters.browser.soomgo_quote import quote_reference_supported
    from app.schemas.contract import CONTRACT
    CONTRACT.validate_component("DB_PlatformReference",ref)
    assert quote_reference_supported(REF) and quote_reference_supported(ref)
    writer,state,writes,calls=native_fixture(monkeypatch,'summary_list',version=6)
    original=deepcopy(state)
    first=qvalues('Trial quote','Trial description',65000)
    bad=writer.execute(command(Purpose.CREATE,after=first,version=5),ref)
    assert bad.effect is EffectState.NOT_REACHED and writes==[]
    result=writer.execute(command(Purpose.CREATE,after=first,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    second=qvalues('Revised quote','Revised description',70000,'PER_HOUR')
    result=writer.execute(command(Purpose.UPDATE,before=first,after=second,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    result=writer.execute(command(Purpose.DELETE,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    assert writes==[('CREATE',4),('UPDATE',4),('DELETE',4)] and state==original
    assert all(not navigation for method,url,navigation in calls if url.startswith(OBSERVED_LIST))

@pytest.mark.parametrize("mode",["missing_detail_files","null_detail_files"])
def test_quote_missing_file_metadata_requires_native_editor_count_for_crud(monkeypatch,mode):
    from app.adapters.browser.soomgo_quote import load_active_quote_reference
    ref=load_active_quote_reference()
    writer,state,writes,calls=native_fixture(monkeypatch,mode,version=6)
    initial=deepcopy(state)
    first=qvalues('Trial quote','Trial description',65000)
    result=writer.execute(command(Purpose.CREATE,after=first,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    new=qvalues('Revised quote','Revised description',70000,'PER_HOUR')
    result=writer.execute(command(Purpose.UPDATE,before=first,after=new,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    result=writer.execute(command(Purpose.DELETE,version=6),ref)
    assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage,writes)
    assert writes==[('CREATE',4),('UPDATE',4),('DELETE',4)] and state==initial


def test_quote_missing_file_metadata_without_native_counter_holds_before_update(monkeypatch):
    from app.adapters.browser.soomgo_quote import load_active_quote_reference
    writer,state,writes,calls=native_fixture(monkeypatch,'missing_detail_counter',version=6)
    first=qvalues(BASE['title'],BASE['description'],BASE['cost'])
    result=writer.execute(command(Purpose.UPDATE,url=EXISTING,before=first,after=qvalues('Changed','Changed description',16000),version=6),load_active_quote_reference())
    assert result.effect is EffectState.NOT_REACHED and writes==[]


def test_quote_native_read_resolves_attachment_count_without_file_mutation(monkeypatch):
    from playwright.sync_api import sync_playwright
    from app.adapters.browser import writer as writer_module
    from app.adapters.browser.soomgo_quote import load_active_quote_reference,read_owned_quote,project_quote_facts,project_quote_form,quote_observed_form
    writer,state,writes,calls=native_fixture(monkeypatch,'missing_detail_with_attachment',version=6)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);context=browser.new_context(service_workers='block')
        writer_module.install_write_host_guard(context,PROFILE.allowed_hosts)
        page=context.new_page()
        try:
            facts=read_owned_quote(page,load_active_quote_reference(),EXISTING)
            assert facts.attachment_count==1 and facts.amount==BASE["cost"]
            projection=project_quote_facts(facts)
            assert project_quote_form(quote_observed_form(facts)).content==projection.content
            assert "QUOTE_ATTACHMENT_ORIGINAL_NOT_OBSERVED" in projection.limitations
            assert projection.content["lesson"]["title"]==BASE["title"]
            assert page.locator("form:has(.edit-template)").is_visible()
            assert not writes
            assert not any(method in ("POST","PATCH","DELETE") for method,_,_ in calls)
        finally:context.close();browser.close()


def test_v6_price_only_update_preserves_all_other_quote_fields(monkeypatch):
    from app.adapters.browser.soomgo_quote import load_active_quote_reference
    ref = load_active_quote_reference()
    writer, state, writes, calls = native_fixture(monkeypatch, "null_detail_files", version=6)
    initial = deepcopy(state)
    old = qvalues("QA price only", "Unchanged description", 165000)
    result = writer.execute(command(Purpose.CREATE, after=old, version=6), ref)
    assert result.effect is EffectState.CONFIRMED
    new = qvalues("QA price only", "Unchanged description", 168000)
    result = writer.execute(command(Purpose.UPDATE, before=old, after=new, version=6), ref)
    assert result.effect is EffectState.CONFIRMED, (result.reason_code, result.failure_stage)
    assert {f.field_id:f.value for f in result.observed} == {"SOOMGO-QUOTE-AMOUNT": 168000}
    assert state[4]["cost"] == 168000 and state[4]["unit"] == "F"
    assert state[4]["title"] == "QA price only" and state[4]["description"] == "Unchanged description"
    assert state[2] == initial[2]
    assert writes == [("CREATE",4), ("UPDATE",4)]
