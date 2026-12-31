"""V7 exact owned target native UI candidate; all browser traffic denied."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from app.adapters.browser.mule_form import TITLE, PRICE, CREATE_PAGE, LOCATORS
from app.adapters.browser.mule_ui_executor import (
    _stage_title_in_isolated_browser, _click_title_save_in_isolated_browser,
)
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.browser.write_plan import WritePlanRejected
from app.adapters.platform_seed import load_read_roles
from app.ports.external import EffectState, WriteFailureStage
from app.ports.types import Purpose
from app.services.external import verify_effect
from tests.test_mule_native_contract import OTHER
from tests.test_mule_native_form_candidate import (
    POST, TARGET, CREATE_TARGET, browser, page, render, row, command, FixturePage,
)
from tests.test_mule_v6_candidate import context

V7=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/mule-v7-observation.json").read_text(encoding="utf8"))["reference"]


def update():
    return replace(command(Purpose.UPDATE,(row(TITLE,"Updated lesson",before="Old lesson"),),target=TARGET),reference_version=7)


def staged(page):
    c=update()
    now=datetime.now(timezone.utc)
    ctx=context(page,c,((POST,"Old lesson"),(OTHER,"Other lesson")),now-timedelta(seconds=1))
    f=render(page,edit=True)
    # The native save callback changes a deterministic, local counter only.
    page.locator("#bt-save").evaluate("""el=>{window.saveClicks=0;el.onclick=()=>window.saveClicks++}""")
    stage=_stage_title_in_isolated_browser(f,c,V7,ctx,now=now)
    return c,ctx,stage,now


def test_exact_owner_approved_title_stage_one_native_save_unknown_effect(page):
    c,ctx,stage,now=staged(page)
    assert page.locator("#input-title").input_value()=="Updated lesson"
    assert page.locator("input[type=number]").input_value()=="120000"
    assert page.locator("[contenteditable=true]").inner_text()=="Old body"
    assert page.locator("input[type=tel]").input_value()=="PRIVATE_NOT_READ"
    assert page.evaluate("()=>window.saveClicks")==0
    attempt=_click_title_save_in_isolated_browser(stage,c,V7,ctx,now=now)
    assert verify_effect(c,attempt) is EffectState.UNKNOWN
    assert attempt.failure_stage is WriteFailureStage.SAVE
    assert attempt.effects==()
    assert page.evaluate("()=>window.saveClicks")==1
    second=_click_title_save_in_isolated_browser(stage,c,V7,ctx,now=now)
    assert second.effect is EffectState.UNKNOWN
    assert page.evaluate("()=>window.saveClicks")==1


@pytest.mark.parametrize("bad",["owner","account","work","stale","reference","target","duplicate","multi_field","non_title","create","delete"])
def test_bad_stage_never_edits_or_saves(page,bad):
    c=update()
    now=datetime.now(timezone.utc)
    ctx=context(page,c,((POST,"Old lesson"),(OTHER,"Other lesson")),now-timedelta(seconds=1))
    f=render(page,edit=True,title_count=2 if bad=="duplicate" else 1)
    reference=V7
    if bad=="owner":
        ctx=context(page,c,((OTHER,"Other lesson"),),now-timedelta(seconds=1))
        f=render(page,edit=True)
    elif bad=="account":ctx=replace(ctx,account_id=c.account_id+1)
    elif bad=="work":ctx=replace(ctx,work_record_id=c.work_record_id+1)
    elif bad=="stale":ctx=replace(ctx,evidence=replace(ctx.evidence,observed_at=now-timedelta(minutes=6)))
    elif bad=="reference":
        reference=deepcopy(V7)
        reference["session_policy"]["automation_permission"]="allowed"
    elif bad=="target": f=FixturePage(page,f.url.replace("idx=123","idx=456"))
    elif bad=="multi_field":c=replace(c,inputs=(*c.inputs,row(PRICE,150000,before=120000)))
    elif bad=="non_title":c=replace(c,inputs=(row(PRICE,150000,before=120000),))
    elif bad=="create":c=replace(c,purpose=Purpose.CREATE,target=CREATE_TARGET)
    elif bad=="delete":c=replace(c,purpose=Purpose.DELETE,inputs=())
    with pytest.raises(WritePlanRejected):
        _stage_title_in_isolated_browser(f,c,reference,ctx,now=now)
    assert all(el.input_value()=="Old lesson" for el in page.locator("#input-title").all())
    assert page.evaluate("()=>!window.didSave && !window.didDelete")


@pytest.mark.parametrize("bad",["claim","work","price","body","url","save_control"])
def test_save_rechecks_scope_and_all_visible_scalars_before_click(page,bad):
    c,ctx,stage,now=staged(page)
    if bad=="claim": c=replace(c,claim_record_id=c.claim_record_id+1)
    elif bad=="work":ctx=replace(ctx,work_record_id=c.work_record_id+1)
    elif bad=="price":page.locator("input[type=number]").fill("150000")
    elif bad=="body":page.locator("[contenteditable=true]").fill("Unapproved body")
    elif bad=="url":stage.page.url=stage.page.url.replace("idx=123","idx=456")
    elif bad=="save_control":page.locator("#bt-save").evaluate("el=>el.disabled=true")
    attempt=_click_title_save_in_isolated_browser(stage,c,V7,ctx,now=now)
    assert attempt.effect is EffectState.NOT_REACHED
    assert attempt.failure_stage is WriteFailureStage.INPUT_ELEMENT_CHECK
    assert page.evaluate("()=>window.saveClicks")==0


@pytest.mark.parametrize("purpose",[Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE])
def test_real_v7_common_writer_dispatch_remains_closed(purpose):
    profile=read_profile(4,"https://www.mule.co.kr",V7,load_read_roles()["https://www.mule.co.kr"])
    opener=Mock(side_effect=AssertionError("no context or request allowed"))
    live=Mock()
    writer=ReferenceBrowserWriter({4:profile},opener,BrowserSettings(),enabled=True,live=live,require_live=True)
    c=update() if purpose is Purpose.UPDATE else replace(update(),purpose=purpose,target=CREATE_TARGET if purpose is Purpose.CREATE else TARGET,inputs=())
    attempt=writer.execute(c,V7)
    assert verify_effect(c,attempt) is EffectState.NOT_REACHED
    assert attempt.reason_code=="purpose_not_writable"
    assert attempt.failure_stage is WriteFailureStage.BROWSER_CREATION
    opener.assert_not_called()
    live.run_authorized_write.assert_not_called()

@pytest.mark.parametrize("bad",[None,"duplicate","wrong_url","other_frame","redirect","changed_price","changed_owner","changed_media","wrong_baseline","method"])
def test_title_request_guard_accepts_only_one_exact_browser_originated_delta(page,bad):
    from types import SimpleNamespace
    from app.adapters.browser.mule_ui_executor import MuleTitleRequestBoundary
    from tests.test_mule_wire_contract import observed
    c,ctx,stage,now=staged(page)
    assert _click_title_save_in_isolated_browser(stage,c,V7,ctx,now=now).effect is EffectState.UNKNOWN
    stage.page.main_frame=SimpleNamespace(page=stage.page,url=stage.page.url)
    fixture=observed(stage.plan)
    native=fixture["baseline_bbs"]
    native["price"]=120000
    payload=json.loads(fixture["request_json"])
    payload["bbs"]["price"]=120000
    if bad=="changed_price":payload["bbs"]["price"]=150000
    elif bad=="changed_owner":payload["bbs"]["userid"]="another"
    elif bad=="changed_media":payload["bbs"]["media"]=[]
    elif bad=="wrong_baseline":native["price"]=90000
    request=SimpleNamespace(method="GET" if bad=="method" else "POST",
        resource_type="xhr",url=fixture["url"]+("?wrong" if bad=="wrong_url" else ""),
        redirected_from=object() if bad=="redirect" else None,
        frame=object() if bad=="other_frame" else stage.page.main_frame,
        is_navigation_request=lambda:False,post_data=json.dumps(payload))
    gate=MuleTitleRequestBoundary(stage,fixture["owner_id"],native)
    if bad in (None,"duplicate"):
        assert gate.accept(request,V7)
        assert not gate.accept(request,V7)
    else:
        assert not gate.accept(request,V7)
        assert not gate.accept(request,V7)
    # Guard produced a decision only; no route.fetch/continue or replay.
    assert page.evaluate("()=>window.saveClicks")==1

def test_v8_same_owned_ui_candidate_and_closed_real_dispatch(page):
    reference=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/mule-v8-observation.json").read_text(encoding="utf8"))["reference"]
    c=replace(update(),reference_version=8)
    now=datetime.now(timezone.utc)
    ctx=context(page,c,((POST,"Old lesson"),(OTHER,"Other lesson")),now-timedelta(seconds=1))
    f=render(page,edit=True)
    stage=_stage_title_in_isolated_browser(f,c,reference,ctx,now=now)
    assert _click_title_save_in_isolated_browser(stage,c,reference,ctx,now=now).effect is EffectState.UNKNOWN
    assert page.evaluate("()=>window.didSave")
    profile=read_profile(4,"https://www.mule.co.kr",reference,load_read_roles()["https://www.mule.co.kr"])
    opener=Mock(side_effect=AssertionError("no context allowed"))
    writer=ReferenceBrowserWriter({4:profile},opener,BrowserSettings(),enabled=True)
    assert writer.execute(c,reference).effect is EffectState.NOT_REACHED
    opener.assert_not_called()

def fixture_approval(c,reference,**kwargs):
    from app.adapters.browser.mule_ui_executor import MuleExplicitFixtureApproval
    from app.services.operations.digest import canonical_digest
    return MuleExplicitFixtureApproval(c.claim_record_id,c.work_record_id,c.account_id,c.target.platform_id,
        canonical_digest(reference),c.purpose,getattr(c.target,"url",None),**kwargs)


@pytest.mark.parametrize("decision",["approved","terms_unapproved","native_unchecked","wrong_claim","changed_input"])
def test_create_fixture_terms_exact_scalars_and_free_same_id_only(page,decision):
    from app.adapters.browser.mule_form import CATEGORY,BODY
    from app.adapters.browser.mule_ui_executor import (
        _stage_create_in_isolated_browser,_click_create_in_isolated_browser,_click_free_in_isolated_browser,_inspect_free_return_in_isolated_browser,
    )
    c=replace(command(Purpose.CREATE,(row(TITLE,"New lesson"),row(BODY,"New description"),row(CATEGORY,"\uae30\ud0c0\ub808\uc2a8")),target=CREATE_TARGET),reference_version=7)
    now=datetime.now(timezone.utc)
    ctx=context(page,c,((OTHER,"Other lesson"),),now-timedelta(seconds=1))
    f=render(page,extra='<div class="check-box">Synthetic terms already checked by user</div>')
    approval=fixture_approval(c,V7,terms_confirmed=decision!="terms_unapproved",native_terms_checked=decision!="native_unchecked")
    if decision=="wrong_claim":approval=replace(approval,claim_record_id=c.claim_record_id+1)
    if decision in ("terms_unapproved","native_unchecked","wrong_claim"):
        with pytest.raises(WritePlanRejected):
            _stage_create_in_isolated_browser(f,c,V7,ctx,approval,now=now)
        assert page.locator("#input-title").input_value()==""
        assert page.evaluate("()=>!window.didSave")
        return
    stage=_stage_create_in_isolated_browser(f,c,V7,ctx,approval,now=now)
    if decision=="changed_input":page.locator("#input-title").fill("Unauthorised")
    attempt=_click_create_in_isolated_browser(stage,c,V7,ctx,approval,now=now)
    if decision=="changed_input":
        assert attempt.effect is EffectState.NOT_REACHED and page.evaluate("()=>!window.didSave")
        return
    assert verify_effect(c,attempt) is EffectState.UNKNOWN and page.evaluate("()=>window.didSave")
    assert _click_create_in_isolated_browser(stage,c,V7,ctx,approval,now=now).effect is EffectState.UNKNOWN
    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
                     '<button onclick="window.free=true">\uc720\ub8cc\uc11c\ube44\uc2a4 \uc774\uc6a9\uc548\ud568</button>'
                     '<button onclick="window.paid=true">Paid option</button>')
    f.url="https://www.mule.co.kr/premium/lesson/123"
    with pytest.raises(WritePlanRejected):
        _click_free_in_isolated_browser(stage,f,V7,synthetic_receipt_url=OTHER)
    result=_click_free_in_isolated_browser(stage,f,V7,synthetic_receipt_url=POST)
    assert result.effect is EffectState.UNKNOWN and page.evaluate("()=>window.free && !window.paid")
    f.url=OTHER
    with pytest.raises(WritePlanRejected):
        _inspect_free_return_in_isolated_browser(stage,f,V7)
    f.url=POST
    assert _inspect_free_return_in_isolated_browser(stage,f,V7).effect is EffectState.UNKNOWN
    with pytest.raises(WritePlanRejected):
        _click_free_in_isolated_browser(stage,f,V7,synthetic_receipt_url=POST)


@pytest.mark.parametrize("decision",["approved","wrong_points","wrong_dialog","unknown_dialog","changed_target"])
def test_delete_fixture_exact_owner_and_explicit_point_debit(page,decision):
    from app.adapters.browser.mule_ui_executor import _stage_delete_in_isolated_browser,_click_delete_in_isolated_browser
    c=replace(command(Purpose.DELETE,(),target=TARGET),reference_version=7)
    now=datetime.now(timezone.utc)
    ctx=context(page,c,((POST,"Old lesson"),(OTHER,"Other lesson")),now-timedelta(seconds=1))
    edit=page.context.new_page()
    try:
        edit_form=render(edit,edit=True)
        page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
                         '<div class="body-wrapper-board"><h2>Old lesson</h2></div>'
                         '<div id="bbsContent">Old body</div><div class="category-box">\uae30\ud0c0\ub808\uc2a8</div>'
                         '<button>\uc218\uc815</button>'
                         '<button onclick="window.deleted=confirm(\'Synthetic exact debit 100P\')">\uc0ad\uc81c</button>')
        detail=FixturePage(page,POST)
        detail.on=page.on
        detail.remove_listener=page.remove_listener
        approval=fixture_approval(c,V7,point_delta=-101 if decision=="wrong_points" else -100,
            confirm_message=None if decision=="unknown_dialog" else "Other" if decision=="wrong_dialog" else "Synthetic exact debit 100P")
        if decision in ("wrong_points","unknown_dialog"):
            with pytest.raises(WritePlanRejected):
                _stage_delete_in_isolated_browser(detail,edit_form,c,V7,ctx,approval,recommendations=0,now=now)
            assert page.evaluate("()=>!window.deleted")
            return
        stage=_stage_delete_in_isolated_browser(detail,edit_form,c,V7,ctx,approval,recommendations=0,now=now)
        if decision=="changed_target":detail.url=OTHER
        result=_click_delete_in_isolated_browser(stage,c,V7,ctx,approval,recommendations=0,now=now)
        if decision=="changed_target":
            assert result.effect is EffectState.NOT_REACHED and page.evaluate("()=>!window.deleted")
        elif decision=="wrong_dialog":
            assert result.effect is EffectState.UNKNOWN and page.evaluate("()=>window.deleted===false")
        else:
            assert verify_effect(c,result) is EffectState.UNKNOWN and page.evaluate("()=>window.deleted")
            assert _click_delete_in_isolated_browser(stage,c,V7,ctx,approval,recommendations=0,now=now).effect is EffectState.UNKNOWN
    finally:
        edit.close()
