"""Synthetic DOM only: no external navigation, input, submission or deletion."""
from dataclasses import replace
from datetime import UTC, datetime
from html import escape
from uuid import uuid4

import pytest
from playwright.sync_api import Error, sync_playwright

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CREATE_PAGE, EDIT_TEMPLATE, LOCATORS, PRICE, REGION, TITLE, WEBSITE,
    UNSPECIFIED_REGION, compile_mule_form_candidate, read_mule_form, require_mule_effect_execution,
)
from app.adapters.browser.mule_read import ORIGIN
from app.adapters.browser.write_plan import WritePlanRejected
from app.adapters.platform_seed import load_seeds
from app.ports.external import ObservationEvidence, ObservationScope, ObservationStatus, WriteCommand
from app.ports.types import CreateTarget, LinkedDetail, PlatformList, Purpose

REFERENCE = next(s.reference for s in load_seeds() if s.key == "mule")
POST = ORIGIN + "/bbs/info/lesson?v=v&idx=123"
EDIT = EDIT_TEMPLATE.replace("{postId}", "123")
TARGET = LinkedDetail(4, uuid4(), POST)
CREATE_TARGET = CreateTarget(4, uuid4())
CATEGORY_OPTIONS = (
    "\uae30\ud0c0\ub808\uc2a8", "\ubca0\uc774\uc2a4\ub808\uc2a8", "\ub4dc\ub7fc\ub808\uc2a8", "\uc774\ub860/\uc791\ud3b8\uace1", "\ubcf4\uceec\ub808\uc2a8", "\uc74c\ud5a5/\ubbf9\uc2f1/\ubbf8\ub514", "\uac74\ubc18/\ud53c\uc544\ub178", "\uad50\ud658\ub808\uc2a8", "\uadf8\uc678",
)
REGION_OPTIONS = ("\ubb34\uad00", "\uc11c\uc6b8", "\uad11\uc8fc", "\ub300\uad6c", "\ub300\uc804", "\ubd80\uc0b0", "\uc6b8\uc0b0", "\uc778\ucc9c", "\uacbd\uae30", "\uac15\uc6d0", "\uacbd\ub0a8", "\uacbd\ubd81", "\uc804\ub0a8", "\uc804\ubd81", "\ucda9\ub0a8", "\ucda9\ubd81", "\uc81c\uc8fc")


class FixturePage:
    """Use a real browser DOM at about:blank; URL metadata is purely synthetic."""
    def __init__(self, page, url):
        self.page, self.url = page, url

    def locator(self, selector):
        return self.page.locator(selector)


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=True, args=["--disable-background-networking"])
        except Error:
            try:
                browser = pw.chromium.launch(channel="msedge", headless=True, args=["--disable-background-networking"])
            except Error:
                pytest.skip("offline browser not installed")
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(service_workers="block")
    unexpected = []
    def deny(route):
        unexpected.append(route.request.url)
        route.abort()
    context.route("**/*", deny)
    page = context.new_page()
    yield page
    context.close()
    assert unexpected == []


def _options(choices, selected):
    return "".join(
        f'<option value="{escape(label)}" {"selected" if label == selected else ""}>{escape(label)}</option>'
        for label in choices
    )


def render(page, *, edit=False, extra="", body_html=None, category_options=CATEGORY_OPTIONS, title_count=1):
    selected = category_options[0] if edit else ""
    title = "Old lesson" if edit else ""
    body = body_html if body_html is not None else ("Old body" if edit else "")
    price = "120000" if edit else ""
    site = "https://example.test/old" if edit else ""
    region = REGION_OPTIONS[1] if edit else UNSPECIFIED_REGION
    placeholder = escape(LOCATORS[WEBSITE].split("=", 1)[1], quote=True)
    title_node = f'<input type="text" id="input-title" value="{title}">'
    page.set_content(f"""<!doctype html><meta charset="utf-8">
        <ul class="header-icon"><li class="l-logout">Logout</li></ul>
        <select id="input-category"><option value="" {"selected" if not edit else ""}>::\ud544\uc218\uc120\ud0dd::</option>{_options(category_options, selected)}</select>
        <select>{_options(REGION_OPTIONS, region)}</select>
        <input type="text" placeholder="{placeholder}" value="{site}">
        <input type="number" min="0" step="1000" value="{price}">
        {title_node * title_count}
        <div role="textbox" contenteditable="true" style="min-height:1em">{body}</div>
        <input type="tel" id="input-sell-tel" value="PRIVATE_NOT_READ">
        <input type="file" id="input-main-img">
        <button id="bt-save" type="button" onclick="window.didSave=true">Save</button>
        <button type="button" onclick="window.didDelete=true">Delete</button>
        {extra}""")
    return FixturePage(page, EDIT if edit else CREATE_PAGE)


def owner(*urls, status=ObservationStatus.CONFIRMED, platform_id=4):
    return ObservationEvidence(PlatformList(platform_id), ObservationScope.LIST,
        status, items=[{"url": url} for url in urls], observed_at=datetime.now(UTC))


def row(field, value, *, before=...):
    result = {"field_id": field, "value": value,
        "binding": {"page_url": CREATE_PAGE, "locator_kind": "fixed", "locator": LOCATORS[field]}}
    if before is not ...:
        result["expected_previous"] = before
    return result


def command(purpose, inputs, *, target=None):
    return WriteCommand(1, 2, 3, target or (TARGET if purpose is Purpose.UPDATE else CREATE_TARGET),
        purpose, REFERENCE["version"], inputs=inputs, expected_effects=(f"EXTERNAL_{purpose.value}",))


def rejects(call, reason=None):
    with pytest.raises(WritePlanRejected) as caught:
        call()
    if reason:
        assert caught.value.reason == reason


def test_create_candidate_all_six_scalars_no_browser_mutation_or_effect(page):
    form = render(page)
    state = read_mule_form(form, REFERENCE, Purpose.CREATE)
    assert dict(state.values) == {BODY:"", CATEGORY:"", PRICE:None, REGION:UNSPECIFIED_REGION, TITLE:"", WEBSITE:""}
    inputs = (row(TITLE,"New lesson"), row(BODY,"Unit: per class"), row(CATEGORY,CATEGORY_OPTIONS[0]),
              row(REGION,REGION_OPTIONS[1]), row(WEBSITE,"https://example.test/lesson"), row(PRICE,0))
    candidate = compile_mule_form_candidate(command(Purpose.CREATE,inputs),REFERENCE,state)
    assert candidate.purpose is Purpose.CREATE
    assert len(candidate.changes) == 6 and not candidate.external_effect_admitted
    assert (PRICE,None,0) in candidate.changes
    assert read_mule_form(form,REFERENCE,Purpose.CREATE) == state
    assert "PRIVATE" not in repr(state)
    assert page.evaluate("() => !window.didSave && !window.didDelete")
    rejects(lambda: require_mule_effect_execution(candidate), "purpose_not_writable")


def test_update_same_owned_id_and_exact_prior_delta_only(page):
    form = render(page,edit=True)
    state = read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    inputs=(row(TITLE,"New lesson",before="Old lesson"), row(PRICE,150000,before=120000))
    candidate = compile_mule_form_candidate(command(Purpose.UPDATE,inputs),REFERENCE,state)
    assert candidate.target_url == POST
    assert candidate.changes == ((TITLE,"Old lesson","New lesson"),(PRICE,120000,150000))
    assert not candidate.external_effect_admitted
    assert read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST)) == state
    assert page.evaluate("() => !window.didSave && !window.didDelete")
    rejects(lambda: require_mule_effect_execution(candidate), "purpose_not_writable")


@pytest.mark.parametrize("evidence",[None,owner(),owner(POST,POST),owner(POST,status=ObservationStatus.PARTIAL),owner(POST,platform_id=9)])
def test_owner_evidence_is_required(page,evidence):
    form=render(page,edit=True)
    rejects(lambda: read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=evidence))


def test_exact_edit_route_and_pinned_controls_required(page):
    form=render(page,edit=True)
    form.url += "&extra=1"
    rejects(lambda:read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST)))
    form=render(page,category_options=CATEGORY_OPTIONS[:-1])
    rejects(lambda:read_mule_form(form,REFERENCE,Purpose.CREATE),"approved_input_reference_mismatch")
    form=render(page,title_count=2)
    rejects(lambda:read_mule_form(form,REFERENCE,Purpose.CREATE),"reference_locator_unresolved")
    form=render(page)
    page.locator(".l-logout").evaluate("node => node.remove()") # synthetic fixture only
    rejects(lambda:read_mule_form(form,REFERENCE,Purpose.CREATE))


@pytest.mark.parametrize("field,value",[(CATEGORY,"unsupported"),(PRICE,True),(PRICE,1001),(WEBSITE,"https://example.test/?token=x"),(TITLE,"#Forbidden")])
def test_unobserved_or_invalid_input_not_prepared(page,field,value):
    state=read_mule_form(render(page),REFERENCE,Purpose.CREATE)
    row_values={TITLE:"New lesson", BODY:"Body", CATEGORY:CATEGORY_OPTIONS[0], field:value}
    rejects(lambda:compile_mule_form_candidate(command(Purpose.CREATE,tuple(row(k,v) for k,v in row_values.items())),REFERENCE,state))


def test_no_materials_terms_delete_or_stale_update(page):
    form=render(page,edit=True)
    state=read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    valid=command(Purpose.UPDATE,(row(TITLE,"New lesson",before="Old lesson"),))
    rejects(lambda:compile_mule_form_candidate(replace(valid,materials=({"file_id":"x"},)),REFERENCE,state))
    rejects(lambda:compile_mule_form_candidate(replace(valid,inputs=(row(TITLE,"New lesson",before="Wrong"),)),REFERENCE,state))
    terms={"field_id":"MULE-P04-F12","value":True,"binding":{"page_url":CREATE_PAGE,"locator_kind":"fixed","locator":"css=div.check-box"}}
    rejects(lambda:compile_mule_form_candidate(replace(valid,inputs=(terms,)),REFERENCE,state))
    rejects(lambda:compile_mule_form_candidate(command(Purpose.DELETE,(),target=TARGET),REFERENCE,state))
    assert page.evaluate("() => !window.didSave && !window.didDelete")


def test_rich_body_read_is_only_plain_text_and_cannot_be_modified(page):
    form=render(page,edit=True,body_html="<b>Old body</b>")
    state=read_mule_form(form,REFERENCE,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    assert dict(state.values)[BODY] == "Old body" and state.body_has_elements
    rejects(lambda:compile_mule_form_candidate(command(Purpose.UPDATE,(row(BODY,"New body",before="Old body"),)),REFERENCE,state))
