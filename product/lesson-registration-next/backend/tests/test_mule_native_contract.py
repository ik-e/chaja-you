"""V4 native candidate and standard product route boundary; no live traffic."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

import pytest

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, PRICE, TITLE, WEBSITE, REGION, pinned_v4_observation, pinned_v5_observation, pinned_v6_observation, pinned_v7_observation, read_mule_form,
)
from app.adapters.browser.mule_native_contract import (
    compare_mule_native_dom,inspect_mule_detail_dom,inspect_mule_form_dom,
    inspect_mule_free_premium_dom,inspect_mule_owned_dom,prepare_native_mule,reject_unadmitted_mule,
)
from app.adapters.browser.mule_read import pinned_reference
from app.adapters.browser.mule_observation import preview_mule_scalar_reverse
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import EffectState, ObservationStatus
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import DevelopmentQASupport, NoEvidenceSupport
from tests.r03.support import Harness, conforms, mutate
from tests.r03.test_external_read import accept
from tests.r03.test_preparation import linked, prepare, seed_lesson
from tests.test_mule_native_form_candidate import (
    CATEGORY_OPTIONS, POST, TARGET, FixturePage, browser, page, render, owner, row, command,
)
from tests.test_mule_offline_product_contract import LATEST, ORIGIN, NoExternal

V4=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/mule-v4-observation.json")
              .read_text(encoding="utf8"))["reference"]
OTHER=ORIGIN+"/bbs/info/lesson?v=v&idx=456"


def cmd(purpose,inputs=(),target=None):
    return replace(command(purpose,inputs,target=target),reference_version=4)


@pytest.mark.parametrize("version",[4,5,6,7])
def test_candidate_actual_conversion_preview_and_standard_api_entrypoints(monkeypatch,version):
    ref=json.loads((Path(__file__).parents[1]/f"app/adapters/platform_seed/reference_candidates/mule-v{version}-observation.json")
                   .read_text(encoding="utf8"))["reference"]
    CONTRACT.validate_component("DB_PlatformReference",ref)
    assert ({4:pinned_v4_observation,5:pinned_v5_observation,6:pinned_v6_observation,7:pinned_v7_observation}[version](ref)) and not pinned_reference(ref)
    external=NoExternal()
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},
        support_policy=DevelopmentQASupport(NoEvidenceSupport(),{ORIGIN:ref}),
        converter=ConversionEngine(StaticRules(candidate_rule_sets())),
        external_access=external,external_commands=external,write_admission=lambda *_:False)
    user=h.sign_in()
    h.db.platforms.seed("Mule",ORIGIN,ref)
    lid=seed_lesson(h,user[2],latest=LATEST,applied=[linked(POST,content=LATEST)])
    monkeypatch.setenv("CHAJAYOU_TEST_PREVIEW_ENABLED","true")
    preview=user[0].get(f"/lessons/{lid}/conversion-form/1")
    assert preview.status_code==200,preview.text
    fields={x["field_id"]:x for x in preview.json()["data"]["fields"]}
    assert len(fields)>=11
    assert fields[TITLE]["value"]==LATEST["lesson"]["title"]
    assert fields[CATEGORY]["status"]=="READY" and fields[CATEGORY]["value"]==CATEGORY_OPTIONS[0]
    assert "90" in fields[BODY]["value"] and "65,000" in fields[BODY]["value"]
    assert fields[WEBSITE]["value"]=="https://example.test/lessons"
    assert fields[PRICE]["value"] is None and fields[PRICE]["status"]=="NOT_CONVERTED"
    assert preview.json()["data"]["readiness"]!="READY_FOR_APPROVAL"
    p01=user[0].get("/platforms").json()["data"][0]
    assert "qa_enabled" not in p01 and p01["operations"]["READ"]=="unverified"
    assert p01["operations"]["IMPORT"]=="unsupported"
    for op in ("CREATE","UPDATE","DELETE"):
        target=seed_lesson(h,user[2],latest=LATEST,
            applied=[linked(POST,content=LATEST)] if op!="CREATE" else None)
        response=prepare(user,op,(target,1))
        assert response.status_code==200,response.text
        conforms("W01",response)
        data=response.json()["data"]
        assert "preparation_id" not in data and not data["targets"][0]["executable"]
    r=accept(user[0],user[1])
    assert r.status_code==202
    work=user[0].get(r.headers["location"])
    assert work.json()["data"]["results"][0]["read_status"]=="blocked"
    # No fabricated preparation ID can reach the native writer.
    r=mutate(user[0],"POST","/executions",user[1],json={"preparation_id":999999,
         "targets":[{"platform_id":1,"lesson_id":str(lid)}]})
    assert r.status_code in {404,409,422},r.text
    assert user[0].get(f"/lessons/{lid}/reverse-conversion/1").status_code==422
    assert not external.calls


def test_v4_standard_create_candidate_no_browser_mutation_or_effect(page):
    before=read_mule_form(render(page),V4,Purpose.CREATE)
    c=cmd(Purpose.CREATE,(row(TITLE,"New lesson"),row(BODY,"Per class 65,000 KRW"),
                           row(CATEGORY,CATEGORY_OPTIONS[0])))
    plan=prepare_native_mule(c,V4,before,owner(OTHER))
    assert plan.expected_point_delta==100 and plan.requires_native_terms
    assert "text=유료서비스 이용안함" in plan.observed_controls
    assert "TERMS_CHECKED_STATE_UNVERIFIED" in plan.blockers
    assert "PLATFORM_AUTOMATION_NOT_AUTHORIZED" in plan.blockers
    assert not plan.execution_admitted
    assert page.evaluate("() => !window.didSave && !window.didDelete")
    result=reject_unadmitted_mule(c,V4)
    assert result.effect is EffectState.NOT_REACHED and result.effects==()


def test_v4_standard_same_id_update_delta_and_partial_reverse(page):
    before=read_mule_form(render(page,edit=True),V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    c=cmd(Purpose.UPDATE,(row(TITLE,"Updated lesson",before="Old lesson"),))
    plan=prepare_native_mule(c,V4,before,owner(POST,OTHER))
    assert plan.changes==((TITLE,"Old lesson","Updated lesson"),)
    assert plan.expected_point_delta==0 and not plan.requires_native_terms
    assert plan.expected_success_alert=="수정되었습니다."
    assert plan.target_url==POST and plan.routes[0]==plan.routes[2]==POST
    expected=dict(plan.expected_scalars)
    assert expected[BODY]=="Old body" and expected[PRICE]==120000
    reverse=preview_mule_scalar_reverse(before,V4)
    assert reverse.content=={"lesson":{"title":"Old lesson","description":"Old body"}}
    assert not reverse.automated_import_admitted and dict(reverse.unprojected_native_fields)[PRICE]==120000
    price=cmd(Purpose.UPDATE,(row(PRICE,150000,before=120000),))
    assert "NON_TITLE_EDIT_ROUNDTRIP_UNVERIFIED" in prepare_native_mule(price,V4,before,owner(POST,OTHER)).blockers
    assert page.evaluate("() => !window.didSave && !window.didDelete")


@pytest.mark.parametrize("recommendations,cost",[(0,-100),(2,-200)])
def test_v4_standard_delete_target_and_cost_held(page,recommendations,cost):
    before=read_mule_form(render(page,edit=True),V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    c=cmd(Purpose.DELETE,target=TARGET)
    plan=prepare_native_mule(c,V4,before,owner(POST,OTHER),recommendations=recommendations)
    assert plan.target_url==POST and plan.expected_point_delta==cost
    assert plan.expected_success_alert=="삭제되었습니다."
    assert "CURRENT_POINT_DEBIT_APPROVAL_CONTRACT_MISSING" in plan.blockers
    assert not plan.execution_admitted
    assert page.evaluate("() => !window.didSave && !window.didDelete")


@pytest.mark.parametrize("bad",["drift","stale","incomplete","wrong_target","duplicate"])
def test_v4_candidate_drift_or_owner_evidence_invalid_before_effect(page,bad):
    reference=deepcopy(V4)
    before=read_mule_form(render(page,edit=True),V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    c=cmd(Purpose.UPDATE,(row(TITLE,"Updated",before="Old lesson"),))
    evidence=owner(POST)
    if bad=="drift":reference["session_policy"]["automation_permission"]="allowed"
    elif bad=="stale":evidence=replace(evidence,observed_at=datetime.now(timezone.utc)-timedelta(minutes=6))
    elif bad=="incomplete":evidence=replace(evidence,status=ObservationStatus.PARTIAL)
    elif bad=="wrong_target":evidence=owner(OTHER)
    else:evidence=owner(POST,POST)
    with pytest.raises(WritePlanRejected):
        prepare_native_mule(c,reference,before,evidence)
    assert reject_unadmitted_mule(c,reference).effect is EffectState.NOT_REACHED
    assert page.evaluate("() => !window.didSave && !window.didDelete")


def owned_dom(page,urls,total=None):
    rows="".join(f'<tr><td>개인레슨</td><td><a href="{u}">Lesson {i}</a></td></tr>' for i,u in enumerate(urls))
    page.set_content(f'<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
                     f'<div class="mymule-box"><h2 class="my-title">나의 글 ({len(urls) if total is None else total})</h2>'
                     f'<table class="small-table">{rows}</table></div>')
    return inspect_mule_owned_dom(FixturePage(page,ORIGIN+"/mymule/mybbs"),V4)


def test_v4_owned_dom_complete_detail_same_id_exact_controls_no_effect(page):
    owned=owned_dom(page,(OTHER,POST))
    assert owned.total_nonempty_rows_verified and not owned.independent_read_verified
    partial=owned_dom(page,(POST,),total=2)
    assert not partial.total_nonempty_rows_verified
    with pytest.raises(WritePlanRejected):
        owned_dom(page,())
    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
        '<div class="body-wrapper-board"><h2>Native title</h2></div>'
        '<div id="bbsContent">Original body</div><div class="category-box">기타레슨</div>'
        '<button onclick="window.edited=true">수정</button><button onclick="window.deleted=true">삭제</button>')
    detail=inspect_mule_detail_dom(FixturePage(page,POST),V4,POST,owned)
    assert detail.target_url==POST and detail.title=="Native title" and detail.body=="Original body"
    assert detail.edit_control=="text=수정" and detail.delete_control=="text=삭제"
    assert not detail.independent_read_verified
    with pytest.raises(WritePlanRejected):
        inspect_mule_detail_dom(FixturePage(page,OTHER),V4,POST,owned)
    with pytest.raises(WritePlanRejected):
        inspect_mule_detail_dom(FixturePage(page,POST),V4,POST,partial)
    assert page.evaluate("() => !window.edited && !window.deleted")


def test_v4_native_save_terms_and_free_exact_controls_are_only_observed(page):
    create=inspect_mule_form_dom(render(page,extra='<div class="check-box">Terms</div>'),V4,Purpose.CREATE)
    assert create.save_control=="css=#bt-save" and create.terms_control_present and create.terms_checked is None
    with pytest.raises(WritePlanRejected):
        inspect_mule_form_dom(render(page),V4,Purpose.CREATE)
    edit=inspect_mule_form_dom(render(page,edit=True),V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    assert edit.save_control=="css=#bt-save" and edit.terms_control_present is None
    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
        '<button onclick="window.skipped=true">유료서비스 이용안함</button>'
        '<button onclick="window.paid=true">결제하기</button>')
    premium=FixturePage(page,ORIGIN+"/premium/lesson/123")
    assert inspect_mule_free_premium_dom(premium,V4,POST)=="text=유료서비스 이용안함"
    with pytest.raises(WritePlanRejected):
        inspect_mule_free_premium_dom(premium,V4,OTHER)
    assert page.evaluate("() => !window.skipped && !window.paid")


def test_v4_dom_readback_matches_scalars_but_no_external_verification_and_retry(page):
    original=read_mule_form(render(page,edit=True),V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    c=cmd(Purpose.UPDATE,(row(TITLE,"Updated",before="Old lesson"),))
    plan=prepare_native_mule(c,V4,original,owner(POST,OTHER))
    after_page=render(page,edit=True)
    page.locator("#input-title").fill("Updated") # synthetic DOM only
    result=read_mule_form(after_page,V4,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    owned=owned_dom(page,(POST,OTHER))
    comparison=compare_mule_native_dom(plan,owned,after_form=result)
    assert comparison.scalar_match and comparison.exact_owned_id_set_match
    assert not comparison.external_effect_confirmed and not comparison.retry_allowed
    assert "NATIVE_WIRE_RESPONSE_UNVERIFIED" in comparison.missing
    delete=prepare_native_mule(cmd(Purpose.DELETE,target=TARGET),V4,original,owner(POST,OTHER),recommendations=0)
    observed=compare_mule_native_dom(delete,owned_dom(page,(OTHER,)))
    assert observed.exact_owned_id_set_match and not observed.external_effect_confirmed
    incomplete=compare_mule_native_dom(delete,owned_dom(page,(OTHER,),total=2))
    assert not incomplete.exact_owned_id_set_match and not incomplete.retry_allowed

def test_v4_i01_stays_blocked_after_synthetic_confirmed_own_list():
    from tests.r03.test_external_read import Browser, ReadSupport
    from tests.r03.support import NOW
    browser=Browser()
    browser.items=[{"url":POST,"title":"Fixture","observation":{
        "registration_status":{"state":"present","value":"active","observed_at":NOW.isoformat()},
        "exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},
        "student_requests":{"state":"unsupported"}}}]
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},support_policy=ReadSupport(),
        external_access=browser,external_commands=browser)
    client,csrf,account=h.sign_in()
    h.db.platforms.seed("Mule",ORIGIN,V4)
    source=accept(client,csrf).json()["data"]["work_id"]
    before=(len(browser.probes),len(browser.reads))
    response=mutate(client,"POST","/imports",csrf,json={"work_id":source,
        "targets":[{"platform_id":1,"url":POST,"lesson_id":None}]})
    assert response.status_code==422,response.text
    assert (len(browser.probes),len(browser.reads))==before
    assert not h.db.lessons.list_active(account)
