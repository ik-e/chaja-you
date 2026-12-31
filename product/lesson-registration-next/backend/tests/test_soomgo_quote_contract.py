import pytest

from app.adapters.browser.soomgo_quote import (
    QuoteIdentity, confirmed_quote_detail, quote_form_draft, quote_owner_index,
)


def row(bookmark=2, provider=1, unit="F"):
    return dict(quoteBookmarkId=bookmark, providerId=provider, title="Same title",
                description="Lesson quote", cost=62500, unit=unit, files=[])


def test_distinct_targets_keep_same_title_and_confirm_matching_detail():
    index = quote_owner_index({"code": 0, "response": [row(2), row(3)]}, provider_id=1)
    assert set(index) == {QuoteIdentity(1, 2), QuoteIdentity(1, 3)}
    result = confirmed_quote_detail({"code": 0, "response": row(3)},
                                   expected_identity=QuoteIdentity(1, 3), owner_index=index)
    assert result.price_time_unit == "TOTAL"
    assert result.amount == 62500


@pytest.mark.parametrize("rows", [[row(2), row(2)], [row(2, provider=4)]])
def test_ambiguous_or_foreign_list_rejected(rows):
    with pytest.raises(ValueError):
        quote_owner_index({"code": 0, "response": rows}, provider_id=1)


def test_detail_requires_current_owned_id_and_no_inferred_unknown_unit():
    index = quote_owner_index({"code": 0, "response": [row(2)]}, provider_id=1)
    with pytest.raises(ValueError):
        confirmed_quote_detail({"code": 0, "response": row(3)},
                               expected_identity=QuoteIdentity(1, 2), owner_index=index)
    with pytest.raises(ValueError):
        confirmed_quote_detail({"code": 0, "response": row(3)},
                               expected_identity=QuoteIdentity(1, 3), owner_index=index)
    result = confirmed_quote_detail({"code": 0, "response": row(2, unit="UNKNOWN")},
                                   expected_identity=QuoteIdentity(1, 2), owner_index=index)
    assert result.price_time_unit is None
    assert result.native_unit == "UNKNOWN"


@pytest.mark.parametrize("unit", ["TOTAL", "PER_HOUR"])
def test_draft_preserves_supported_price_and_text(unit):
    draft = quote_form_draft(title="T" * 20, description="D" * 1000,
                             amount=65000, price_time_unit=unit)
    assert len(draft.title) == 20 and len(draft.description) == 1000
    assert draft.amount == 65000 and draft.price_time_unit == unit


@pytest.mark.parametrize("overrides", [
    {"title": "T" * 21}, {"description": "D" * 1001}, {"amount": True},
    {"amount": -1}, {"price_time_unit": "PER_CLASS"}, {"price_time_unit": "UNKNOWN"},
])
def test_draft_does_not_invent_or_truncate_fields(overrides):
    data = dict(title="T", description="D", amount=1000, price_time_unit="TOTAL")
    with pytest.raises(ValueError):
        quote_form_draft(**(data | overrides))


def confirmed(row_value):
    identity = QuoteIdentity(1, 2)
    index = quote_owner_index({"code": 0, "response": [row_value]}, provider_id=1)
    return confirmed_quote_detail({"code": 0, "response": row_value},
                                  expected_identity=identity, owner_index=index)


def test_canonical_quote_mapping_round_trip_excludes_profile_and_session_inference():
    from app.adapters.browser.soomgo_quote import project_quote_facts, quote_form_from_lesson
    facts = confirmed(row())
    inverse = project_quote_facts(facts)
    assert inverse.content == {"lesson": {"title": "Same title", "description": "Lesson quote",
                                          "packages": [{"pricing": {"amount": 62500, "price_time_unit": "TOTAL"}}]}}
    native = quote_form_from_lesson(inverse.content)
    assert (native.title, native.description, native.amount, native.price_time_unit) == (
        facts.title, facts.description, facts.amount, facts.price_time_unit)
    assert "DURATION_AND_CLASS_COUNT_NOT_OBSERVED" in inverse.limitations
    assert "profile" not in inverse.content


def test_unknown_native_unit_and_attachments_not_fabricated():
    from app.adapters.browser.soomgo_quote import project_quote_facts, quote_form_from_lesson
    facts = confirmed({**row(unit="unobserved-unit"), "files": [{}]})
    result = project_quote_facts(facts)
    assert result.content == {"lesson": {"title": "Same title", "description": "Lesson quote"}}
    assert "QUOTE_NATIVE_PRICE_UNIT_UNMAPPED" in result.limitations
    assert "QUOTE_ATTACHMENT_ORIGINAL_NOT_OBSERVED" in result.limitations
    with pytest.raises(ValueError):
        quote_form_from_lesson(result.content)


@pytest.mark.parametrize("bad", [
    [],
    [{"pricing": {"amount": 1000, "price_time_unit": "TOTAL"}},
     {"pricing": {"amount": 2000, "price_time_unit": "TOTAL"}}],
    [{"pricing": {"amount": 1000, "price_time_unit": "PER_CLASS"}}],
    [{"pricing": {"amount": 1000, "price_time_unit": "TOTAL", "price_group_scope": "PER_GROUP"}}],
    [{"pricing": {"amount": 1000, "price_time_unit": "TOTAL", "price_group_scope": "PER_PERSON"}}],
    [{"pricing": {"amount": 9007199254740992, "price_time_unit": "TOTAL"}}],
])
def test_quote_canonical_mapping_rejects_ambiguous_or_unrepresentable_price(bad):
    from app.adapters.browser.soomgo_quote import quote_form_from_lesson
    with pytest.raises(ValueError):
        quote_form_from_lesson({"lesson": {"title": "Title", "description": "Desc", "packages": bad}})


def test_quote_canonical_hourly_roundtrip_from_observed_native_code():
    from app.adapters.browser.soomgo_quote import quote_form_from_lesson, project_quote_facts
    assert confirmed(row(unit="H")).price_time_unit == "PER_HOUR"
    observed = project_quote_facts(confirmed(row(unit="H")))
    assert quote_form_from_lesson(observed.content).price_time_unit == "PER_HOUR"
    native = quote_form_from_lesson({"lesson": {"title": "Title", "description": "Desc", "packages": [
        {"pricing": {"amount": 1000, "price_time_unit": "PER_HOUR", "minutes_per_class": 90}}]}})
    assert native.price_time_unit == "PER_HOUR" and native.amount == 1000
    assert not hasattr(native, "minutes_per_class")


def test_quote_reference_candidate_is_separate_from_seed_and_native_hourly_observed():
    import json
    from pathlib import Path
    from app.adapters.platform_seed import load_seeds
    from app.adapters.browser.soomgo_quote import LIST_PAGE
    candidate_path = Path(__file__).parents[1] / "app/adapters/platform_seed/reference_candidates/soomgo-quote-observed.json"
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    assert candidate["status"] == "OBSERVED_NOT_ACTIVATED"
    assert candidate["identity"]["owner_key"] == "providerId"
    assert candidate["identity"]["target_key"] == "quoteBookmarkId"
    fields = {f["field_id"]: f for f in candidate["form"]["fields"]}
    assert fields["SOOMGO-QUOTE-TITLE"]["max_length"] == 20
    assert fields["SOOMGO-QUOTE-DESCRIPTION"]["max_length"] == 1000
    assert fields["SOOMGO-QUOTE-UNIT"]["options"][1]["observed_response_value"] == "H"
    assert candidate["read_surface"]["exact_detail_request_path"] == "/v2/quote/bookmarks/{quoteBookmarkId}"
    assert candidate["form"]["write_controls_verified"] is True
    assert candidate["form"]["write_endpoint_verified"] is True
    assert all(candidate["readiness"]["frequent_quote"][p] == "NATIVE_EFFECT_CONFIRMED" for p in ("create", "update"))
    assert candidate["readiness"]["frequent_quote"]["delete"] == "NATIVE_EFFECT_CONFIRMED"
    assert candidate["native_qa"]["delete"]["application_code"] == 0
    assert candidate["native_qa"]["delete"]["independent_fresh_read"] == "absent"
    assert candidate["native_qa"]["actual_product_W03_verified"] is False
    seed = next(s for s in load_seeds() if s.key == "soomgo")
    assert seed.reference["version"] == 4
    assert LIST_PAGE not in {p["page_url"] for p in seed.reference["pages"]}


def test_unrelated_profile_credentials_do_not_enter_quote_draft():
    from app.adapters.browser.soomgo_quote import quote_form_from_lesson
    content = {"profile": {"credentials": [{"type": "학력", "description": "Music School"}]},
               "lesson": {"title": "T", "description": "D", "packages": [{"pricing": {"amount": 0, "price_time_unit": "TOTAL"}}]}}
    draft = quote_form_from_lesson(content)
    assert draft.title == "T" and draft.amount == 0

# This is a completely synthetic browser UI fixture with intercepted requests.
# It is not a reconstruction of actual Soomgo markup or a private endpoint.
# The only observed elements reused here are the public button labels, form
# control names/limits and selected-state class tokens from 2026-12-31.
QUOTE_HTML = '''<!doctype html><meta charset="utf-8">
<main><button type="button" id="add">견적 추가</button><div id="list"></div>
<section id="preview" hidden><h2 id="preview-title"></h2><button type="button" id="edit">견적 수정</button><button type="button" id="delete">견적 삭제</button></section>
<section id="quote-editor" hidden>
  <input name="title" maxlength="20" type="text">
  <input name="cost" type="text" placeholder="금액을 입력해주세요.">
  <button type="button" id="total" class="css-16a9iey">총 비용</button>
  <button type="button" id="hour" class="css-1y1vngw">시간 당</button>
  <textarea name="description" maxlength="1000"></textarea>
  <div id="existing"></div><span id="count">0/10</span><input type="file" aria-label="파일 선택" multiple>
  <button type="button" id="submit" disabled>추가하기</button>
</section></main>
<script>
const base='/__fixture_quote';
const q=s=>document.querySelector(s); const editor=q('#quote-editor');
const title=q('[name=title]'),desc=q('[name=description]'),cost=q('[name=cost]'),total=q('#total'),hour=q('#hour'),submit=q('#submit');
let current=null,mode=null,unit='TOTAL',attachments=[],original=null;
function setUnit(value){unit=value;total.className=value==='TOTAL'?'css-16a9iey':'css-1y1vngw';hour.className=value==='PER_HOUR'?'css-16a9iey':'css-1y1vngw';}
function form(){return {title:title.value,description:desc.value,cost:cost.value===''?null:Number(cost.value.replaceAll(',','')),unit,files:[...attachments]};}
function updateEnabled(){const f=form();submit.disabled=!(f.title.trim()&&f.description.trim()&&f.cost!==null&&Number.isInteger(f.cost)&&f.cost>=0&&JSON.stringify(f)!==original);}
function showEditor(operation, old){mode=operation;editor.dataset.fixtureBookmark=old?.quoteBookmarkId??"";editor.dataset.fixtureProvider=old?.providerId??"";title.value=old?.title??'';desc.value=old?.description??'';cost.value=old?.cost==null?'':old.cost.toLocaleString('en-US');setUnit(old?.unit==='H'?'PER_HOUR':'TOTAL');attachments=old?.files.map(x=>({...x}))??[];q('#existing').replaceChildren();for(const f of attachments){const wrapper=document.createElement('div');wrapper.dataset.fixtureAttachment=f.id;const btn=document.createElement('button');btn.type='button';btn.textContent='파일 삭제';btn.onclick=()=>{attachments=attachments.filter(a=>a.id!==f.id);wrapper.remove();q('#count').textContent=attachments.length+'/10';updateEnabled();};wrapper.append(btn);q('#existing').append(wrapper);}
q('#count').textContent=attachments.length+'/10';original=JSON.stringify(form());submit.textContent=operation==='CREATE'?'추가하기':'수정하기';editor.hidden=false;submit.disabled=true;}
for(const x of [title,desc,cost])x.oninput=updateEnabled;
total.onclick=()=>{setUnit('TOTAL');updateEnabled();};hour.onclick=()=>{setUnit('PER_HOUR');updateEnabled();};
async function refresh(){const x=await (await fetch(base+'/list')).json();q('#list').replaceChildren();for(const r of x.response){const b=document.createElement('button');b.type='button';b.dataset.fixtureBookmark=r.quoteBookmarkId;b.textContent=r.title;b.onclick=async()=>{const result=await (await fetch(base+'/detail/'+r.quoteBookmarkId)).json();current=result.response;q('#preview-title').textContent=current.title;q('#preview').hidden=false;};q('#list').append(b);} }
q('#add').onclick=()=>{current=null;q('#preview').hidden=true;showEditor('CREATE',null);};
q('#edit').onclick=()=>showEditor('UPDATE',current);
submit.onclick=async()=>{if(submit.disabled)return;const f=form();const data={...f,unit:f.unit==='TOTAL'?'F':'H'};const response=await fetch(base+(mode==='CREATE'?'/create':'/update/'+current.quoteBookmarkId),{method:mode==='CREATE'?'POST':'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});if(response.ok){editor.hidden=true;q('#preview').hidden=true;await refresh();}};
q('#delete').onclick=async()=>{if(!confirm('FIXTURE only: delete this test quote?'))return;const response=await fetch(base+'/delete/'+current.quoteBookmarkId,{method:'DELETE'});if(response.ok){q('#preview').hidden=true;await refresh();}};
refresh();
</script>'''


@pytest.fixture
def quote_browser_fixture():
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.soomgo_quote import LIST_PAGE
    from urllib.parse import urlsplit
    import json
    from copy import deepcopy
    initial = {2: {**row(2), "files": [{"id": "attachment-fixture-one"}]}, 3: row(3)}
    records = deepcopy(initial)
    state = {"records": records, "writes": [], "approved": None, "reads": 0}
    def fixture(route):
        req = route.request
        path = urlsplit(req.url).path
        def answer(data, status=200):
            route.fulfill(status=status, content_type="application/json", body=json.dumps(data))
        if req.method == "GET" and req.url == LIST_PAGE:
            return route.fulfill(status=200, content_type="text/html; charset=utf-8", body=QUOTE_HTML)
        if req.method == "GET" and path == "/__fixture_quote/list":
            state["reads"] += 1
            return answer({"code": 0, "response": list(records.values())})
        if req.method == "GET" and path.startswith("/__fixture_quote/detail/"):
            key = int(path.rsplit("/", 1)[-1]); state["reads"] += 1
            return answer({"code": 0, "response": records[key]})
        # The fixture's server enforces per-action approval and target; there
        # is no real host request. Direct outbound traffic is always aborted.
        if path == "/__fixture_quote/create" and req.method == "POST":
            action, key = "CREATE", 4
        elif path.startswith("/__fixture_quote/update/") and req.method == "PUT":
            action, key = "UPDATE", int(path.rsplit("/", 1)[-1])
        elif path.startswith("/__fixture_quote/delete/") and req.method == "DELETE":
            action, key = "DELETE", int(path.rsplit("/", 1)[-1])
        else:
            return route.abort()
        if state["approved"] != (action, key):
            return answer({"code": 403}, 403)
        state["approved"] = None
        if action == "DELETE":
            del records[key]
        else:
            data = req.post_data_json
            records[key] = dict(data, quoteBookmarkId=key, providerId=1)
        state["writes"].append((action, key))
        return answer({"code": 0, "response": {}})
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(service_workers="block")
        ctx.route("**/*", fixture)
        try:
            page = ctx.new_page()
            with page.expect_response(lambda response: response.url.endswith('/__fixture_quote/list')) as first:
                page.goto(LIST_PAGE)
            page.locator('#list button[data-fixture-bookmark="2"]').wait_for()
            state["first"] = first.value.json()
            yield page, state, initial
        finally:
            ctx.close();browser.close()


def dom_witness():
    from app.adapters.browser.soomgo_quote import QuoteDomWitness
    def attachments(modal):
        return tuple(x.get_attribute("data-fixture-attachment") for x in modal.locator("[data-fixture-attachment]").all())
    def identity(modal):
        bookmark,provider = (modal.get_attribute("data-fixture-bookmark"),modal.get_attribute("data-fixture-provider"))
        return QuoteIdentity(int(provider),int(bookmark)) if bookmark and provider else None
    return QuoteDomWitness(identity, attachments)


def fixture_open_edit(page, key):
    with page.expect_response(lambda response: response.url.endswith(f'/__fixture_quote/detail/{key}')) as detail:
        # Fixture identity, NOT a claim that real page exposes this attribute.
        page.locator(f'#list button[data-fixture-bookmark="{key}"]').click()
    payload = detail.value.json()
    page.get_by_role("button", name="견적 수정", exact=True).click()
    return payload


def test_quote_browser_fixture_end_to_end_create_read_update_delete_and_approval(quote_browser_fixture):
    from app.adapters.browser.soomgo_quote import prepare_quote_modal, project_quote_facts
    page,state,initial = quote_browser_fixture
    prior=quote_owner_index(state["first"], provider_id=1)
    page.get_by_role("button", name="견적 추가", exact=True).click()
    modal=page.locator("#quote-editor")
    desired=quote_form_draft(title="Test quote",description="Original test quote",amount=15000,price_time_unit="TOTAL")
    prepared=prepare_quote_modal(page,modal,"CREATE",desired,witness=dom_witness())
    assert prepared.submit_enabled and state["writes"]==[] and state["records"]==initial
    # Explicitly denied fixture request cannot modify any record.
    with page.expect_response(lambda r:r.url.endswith('/__fixture_quote/create')) as denied:
        page.get_by_role("button",name="추가하기",exact=True).click()
    assert denied.value.status==403 and state["writes"]==[]
    state["approved"]=("CREATE",4)
    with page.expect_response(lambda r:r.url.endswith('/__fixture_quote/list')) as created:
        page.get_by_role("button",name="추가하기",exact=True).click()
    after_create=quote_owner_index(created.value.json(),provider_id=1)
    identity=QuoteIdentity(1,4)
    assert set(after_create)-set(prior)=={identity}
    detail=fixture_open_edit(page,4)
    facts=confirmed_quote_detail(detail,expected_identity=identity,owner_index=after_create)
    assert facts.title==desired.title and facts.amount==15000
    assert project_quote_facts(facts).content["lesson"]["packages"][0]["pricing"]["price_time_unit"]=="TOTAL"
    new=quote_form_draft(title="Changed quote",description="Updated test quote",amount=16000,price_time_unit="TOTAL")
    prepare_quote_modal(page,modal,"UPDATE",new,witness=dom_witness(),expected_identity=identity,
                        owner_index=after_create,detail_payload=detail)
    assert state["writes"]==[("CREATE",4)]
    state["approved"]=("UPDATE",4)
    with page.expect_response(lambda r:r.url.endswith('/__fixture_quote/list')) as updated:
        page.get_by_role("button",name="수정하기",exact=True).click()
    after_update=quote_owner_index(updated.value.json(),provider_id=1)
    with page.expect_response(lambda r:r.url.endswith('/__fixture_quote/detail/4')) as result:
        page.locator('#list button[data-fixture-bookmark="4"]').click()
    actual=confirmed_quote_detail(result.value.json(),expected_identity=identity,owner_index=after_update)
    assert (actual.title,actual.description,actual.amount)==(new.title,new.description,new.amount)
    # Confirmation behaviour here is intentionally synthetic; no real delete
    # confirmation is assumed. Only the newly created fixture target is deleted.
    state["approved"]=("DELETE",4);page.once("dialog",lambda dialog:dialog.accept())
    with page.expect_response(lambda r:r.url.endswith('/__fixture_quote/list')) as deleted:
        page.get_by_role("button",name="견적 삭제",exact=True).click()
    after_delete=quote_owner_index(deleted.value.json(),provider_id=1)
    assert set(after_delete)==set(prior) and state["records"]==initial
    assert state["writes"]==[("CREATE",4),("UPDATE",4),("DELETE",4)] and state["reads"]>=6


def test_quote_browser_same_title_exact_owner_update_preserves_attachment_and_unit_selection(quote_browser_fixture):
    from app.adapters.browser.soomgo_quote import prepare_quote_modal, read_quote_modal
    page,state,initial=quote_browser_fixture
    owner_index=quote_owner_index(state["first"],provider_id=1)
    detail=fixture_open_edit(page,2);modal=page.locator("#quote-editor")
    changed=quote_form_draft(title="Same title",description="Hourly quote",amount=30000,price_time_unit="PER_HOUR")
    with pytest.raises(ValueError,match="identity mismatch"):
        prepare_quote_modal(page,modal,"UPDATE",changed,witness=dom_witness(),expected_identity=QuoteIdentity(1,3),owner_index=owner_index,detail_payload=detail)
    assert state["writes"]==[] and read_quote_modal(page,modal,"UPDATE",witness=dom_witness()).description==initial[2]["description"]
    result=prepare_quote_modal(page,modal,"UPDATE",changed,witness=dom_witness(),expected_identity=QuoteIdentity(1,2),owner_index=owner_index,detail_payload=detail)
    assert result.attachment_identities==("attachment-fixture-one",) and result.price_time_unit=="PER_HOUR"
    assert state["records"]==initial and state["writes"]==[]
    # No real or synthetic mutation of either existing record; preparation only.
    assert page.locator('#hour').get_attribute('class')=='css-16a9iey'


@pytest.mark.parametrize("fault", ["selected_class_drift", "two_selected", "no_attachment_identity", "counter_drift", "duplicate_title_input", "unexpected_dirty_form", "wrong_bound_modal"])
def test_quote_browser_modal_fail_closed(quote_browser_fixture,fault):
    from app.adapters.browser.soomgo_quote import prepare_quote_modal, QuoteDomWitness, read_observed_quote_unit
    page,state,initial=quote_browser_fixture
    owner_index=quote_owner_index(state["first"],provider_id=1)
    detail=fixture_open_edit(page,2);modal=page.locator("#quote-editor")
    witness=dom_witness()
    if fault=="selected_class_drift":page.locator('#total').evaluate("el=>el.className='unknown'")
    elif fault=="two_selected":page.locator('#hour').evaluate("el=>el.className='css-16a9iey'")
    elif fault=="no_attachment_identity":witness=QuoteDomWitness(witness.read_identity,lambda _:())
    elif fault=="counter_drift":page.locator('#count').evaluate("el=>el.textContent='0/10'")
    elif fault=="duplicate_title_input":page.locator('[name=title]').evaluate("el=>el.after(el.cloneNode())")
    elif fault=="unexpected_dirty_form":page.locator('[name=title]').fill('Unexpected')
    elif fault=="wrong_bound_modal":modal.evaluate("el=>el.dataset.fixtureBookmark='3'")
    desired=quote_form_draft(title="New",description="Changed",amount=16000,price_time_unit="TOTAL")
    with pytest.raises(ValueError):
        prepare_quote_modal(page,modal,"UPDATE",desired,witness=witness,expected_identity=QuoteIdentity(1,2),owner_index=owner_index,detail_payload=detail)
    assert state["writes"]==[] and state["records"]==initial

def test_quote_list_stage_logging_keeps_raw_fields_private(monkeypatch,caplog):
    from contextlib import contextmanager
    from types import SimpleNamespace
    from app.adapters.browser import soomgo_quote as quote
    caplog.set_level("INFO",logger="uvicorn.error")
    monkeypatch.setattr(quote,"quote_reference_supported",lambda reference:True)
    class Page:
        url=quote.LIST_PAGE
        def goto(self,*args,**kwargs):return SimpleNamespace(status=200)
        def get_by_role(self,*args,**kwargs):
            return SimpleNamespace(wait_for=lambda **kw:None,count=lambda:1)
        @contextmanager
        def expect_response(self,*args,**kwargs):
            yield SimpleNamespace(value=SimpleNamespace(status=200,json=lambda:self.payload))
    page=Page()
    monkeypatch.setattr(quote,"_fresh_quote_list_navigation",lambda page:(SimpleNamespace(status=200),SimpleNamespace(status=200,json=lambda:page.payload)))
    page.payload={"code":0,"response":[{"quoteBookmarkId":91723456,"providerId":1235479,"title":"PRIVATE_TITLE","cost":65000,"unit":"H"}]}
    index=quote.read_quote_owner_list(page,{"version":5})
    assert len(index)==1
    assert "description_rows=0 cost_rows=1 unit_rows=1 files_rows=0 full_field_rows=0" in caplog.text
    page.payload["response"].append({"quoteBookmarkId":11111,"providerId":22222,"title":"PRIVATE_OTHER"})
    with pytest.raises(ValueError):
        quote.read_quote_owner_list(page,{"version":5})
    assert "stage=list_owner_identity result=held" in caplog.text
    assert all(v not in caplog.text for v in ("PRIVATE_TITLE","PRIVATE_OTHER","91723456","1235479","65000"))

def test_v6_reference_replaces_only_observed_list_marker_and_scopes_create_submit():
    import json
    from pathlib import Path
    from copy import deepcopy
    from app.adapters.browser.soomgo_quote import quote_reference_supported,load_active_quote_reference
    root=Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates"
    old=json.loads((root/"soomgo-v5.json").read_text(encoding="utf8"))["reference"]
    active=load_active_quote_reference()
    assert old["version"]==5 and active["version"]==6 and quote_reference_supported(old)
    repaired=deepcopy(old);repaired["version"]=6
    p=next(p for p in repaired["pages"] if p["page_url"].endswith("quote-template"))
    assert p["items"][0]["locator"]["fixed"]=='role=button[name="견적 추가"]'
    p["items"][0]["locator"]["fixed"]='role=button[name="추가하기"]'
    p["items"].insert(0,{"locator":{"fixed":'role=heading[name="자주 쓰는 견적"]'},"actions":[{"type":"READ","property":"visible"}]})
    item=next(i for i in p["items"] if i["locator"]["fixed"]=='role=button[name="추가하기"]' and i["actions"][0].get("effect"))
    item["locator"]["fixed"]='css=form:has(.add-template) >> role=button[name="추가하기"]'
    assert repaired==active
    p["items"].pop(0)
    assert not quote_reference_supported(repaired)

def test_fresh_list_navigation_excludes_old_document_response_after_commit():
    """Same Page/Frame/URL but wrong document lifetime: the observed #1041 race."""
    from contextlib import contextmanager
    from types import SimpleNamespace
    from app.adapters.browser import soomgo_quote as quote
    class Request:
        def __init__(self,frame,url,navigation=False):
            self.frame=frame;self.url=url;self.method="GET";self.navigation=navigation
        def is_navigation_request(self):return self.navigation
    class Page:
        def __init__(self):
            self.main_frame=SimpleNamespace(page=self,url=quote.LIST_PAGE)
            self.callbacks={};self.matched=[];self.url=quote.LIST_PAGE
        def on(self,event,fn):self.callbacks[event]=fn
        def remove_listener(self,event,fn):
            assert self.callbacks[event] is fn
            del self.callbacks[event]
        @contextmanager
        def expect_response(self,predicate,**kwargs):
            self.predicate=predicate;self.waiter=SimpleNamespace(value=None)
            yield self.waiter
            assert self.waiter.value is not None
        def response(self,request,label):
            response=SimpleNamespace(request=request,url=request.url,label=label)
            matched=self.predicate(response);self.matched.append((label,matched))
            if matched and self.waiter.value is None:self.waiter.value=response
        def goto(self,*args,**kwargs):
            old=Request(self.main_frame,quote.OBSERVED_LIST)
            self.callbacks["request"](old)
            nav=Request(self.main_frame,quote.LIST_PAGE,True)
            self.callbacks["request"](nav)
            pending=Request(self.main_frame,quote.OBSERVED_LIST)
            self.callbacks["request"](pending)
            self.callbacks["framenavigated"](self.main_frame)
            self.response(old,"old-response-after-new-commit")
            self.response(pending,"request-before-new-commit")
            fresh=Request(self.main_frame,quote.OBSERVED_LIST)
            self.callbacks["request"](fresh)
            self.response(fresh,"fresh-document-response")
            return "navigation-200"
    page=Page()
    nav,response=quote._fresh_quote_list_navigation(page)
    assert nav=="navigation-200" and response.label=="fresh-document-response"
    assert page.matched==[("old-response-after-new-commit",False),("request-before-new-commit",False),("fresh-document-response",True)]
    assert not page.callbacks

@pytest.mark.parametrize("variant",["missing","null","wrong_type"])
def test_detail_missing_attachment_never_implies_empty_and_witness_is_owner_bound(variant):
    from app.adapters.browser.soomgo_quote import QuoteAttachmentWitness,QuoteDetailInvalid
    item=row()
    if variant=="missing":item.pop("files")
    elif variant=="null":item["files"]=None
    else:item["files"]={}
    identity=QuoteIdentity(1,2)
    owner_index=quote_owner_index({"code":0,"response":[row()]},provider_id=1)
    payload={"code":0,"response":item}
    with pytest.raises(QuoteDetailInvalid):
        confirmed_quote_detail(payload,expected_identity=identity,owner_index=owner_index)
    with pytest.raises(QuoteDetailInvalid):
        confirmed_quote_detail(payload,expected_identity=identity,owner_index=owner_index,
                               attachment_witness=QuoteAttachmentWitness(QuoteIdentity(1,3),0))
    if variant=="wrong_type":
        with pytest.raises(QuoteDetailInvalid):
            confirmed_quote_detail(payload,expected_identity=identity,owner_index=owner_index,
                                   attachment_witness=QuoteAttachmentWitness(identity,0))
    else:
        fact=confirmed_quote_detail(payload,expected_identity=identity,owner_index=owner_index,
                                    attachment_witness=QuoteAttachmentWitness(identity,1))
        assert fact.attachment_count==1


@pytest.mark.parametrize('scope',['PER_PERSON','PER_GROUP'])
@pytest.mark.parametrize('unit',['TOTAL','PER_HOUR'])
def test_quote_one_exact_participant_price_units_are_equivalent(scope,unit):
    from app.adapters.browser.soomgo_quote import quote_form_from_lesson
    package={'pricing':{'amount':1000,'price_time_unit':unit,'price_group_scope':scope},'participants':{'min':1,'max':1}}
    content={'lesson':{'title':'Title','description':'Desc','packages':[package]}}
    assert quote_form_from_lesson(content).amount==1000
    assert quote_form_from_lesson(content).price_time_unit==unit
    package['participants']['max']=2
    with pytest.raises(ValueError):quote_form_from_lesson(content)
