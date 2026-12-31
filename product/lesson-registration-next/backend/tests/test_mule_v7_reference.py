"""V7 preserves the reference schema and binds observed login markers; no live I/O."""
import json
from pathlib import Path
from dataclasses import replace
from unittest.mock import Mock

from app.adapters.browser.mule_form import pinned_v6_observation, pinned_v7_observation, TITLE, BODY, CATEGORY
from app.adapters.browser.mule_native_contract import prepare_native_mule
from app.adapters.browser.mule_wire_contract import load_mule_wire_contract, review_mule_wire
from app.adapters.browser.mule_read import ORIGIN
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.browser.session import BrowserSettings
from app.adapters.platform_seed import load_read_roles
from app.ports.types import Purpose, PlatformList
from app.ports.external import ObservationScope, ObservationStatus, EffectState
from app.schemas.contract import CONTRACT
from tests.test_mule_wire_contract import V6, observed
from tests.test_mule_native_form_candidate import (
    CATEGORY_OPTIONS, POST, TARGET, CREATE_TARGET, browser, page, render, owner, row, command,
)
from app.adapters.browser.mule_form import read_mule_form

V7_FILE=Path(__file__).parents[1] / "app/adapters/platform_seed/reference_candidates/mule-v7-observation.json"
V7=json.loads(V7_FILE.read_text(encoding="utf8"))["reference"]

def test_v7_reference_uses_same_profile_contract_without_admitting_access():
    CONTRACT.validate_component("DB_PlatformReference",V7)
    assert set(json.loads(V7_FILE.read_text(encoding="utf8")))=={"name","homepage_url","reference"}
    assert pinned_v6_observation(V6) and pinned_v7_observation(V7)
    assert V7["session_policy"]["automation_permission"] == "denied"
    assert V7["pages"] == V6["pages"]
    profile=read_profile(4,ORIGIN,V7,load_read_roles()[ORIGIN])
    assert profile.login_form_selector=="css=.profile-box.l-login"
    assert profile.logged_in_selector=="css=ul.header-icon li.l-logout"
    opener=Mock(side_effect=AssertionError("no context allowed"))
    live=Mock()
    reader=PlaywrightReadAdapter({4:profile},opener,BrowserSettings(),mule_read_workbench=True,live=live)
    result=reader.observe(3,PlatformList(4),ObservationScope.LIST,V7,work_record_id=2)
    assert result.status is ObservationStatus.UNKNOWN and result.reason_code=="read_support_unverified"
    writer=ReferenceBrowserWriter({4:profile},opener,BrowserSettings(),enabled=True,live=live,require_live=True)
    c=replace(command(Purpose.CREATE,(),target=CREATE_TARGET), reference_version=7)
    assert writer.execute(c,V7).effect is EffectState.NOT_REACHED
    opener.assert_not_called()
    live.run_authorized_write.assert_not_called()

def test_v7_static_create_source_never_confirms_actual_create(page):
    wire=load_mule_wire_contract(V7)
    assert wire["CREATE"]["source_contract"]["exact_top_level"]=={"bbs":"object","part":"string:lesson","request_id":"string"}
    assert wire["CREATE"]["preflight_observed"]["response"]=={"limit":0,"count":0,"remain":0,"message":""}
    assert wire["CREATE"]["source_contract"]["live_response_required"] is True
    assert wire["CREATE"]["terms_observed"]["checked_state"]=="unobserved"
    baseline=read_mule_form(render(page),V7,Purpose.CREATE)
    c=replace(command(Purpose.CREATE,(row(TITLE,"New lesson"),row(BODY,"Description"),row(CATEGORY,CATEGORY_OPTIONS[0]))),reference_version=7)
    plan=prepare_native_mule(c,V7,baseline,owner())
    assert "NATIVE_WIRE_RESPONSE_UNVERIFIED" in plan.blockers
    receipt=review_mule_wire(V7,plan,method="POST",url=ORIGIN+"/api/saveBbs",request_json='{"bbs":{},"part":"lesson","request_id":"synthetic"}',status=200,response_json="123",owner_id="synthetic",baseline_bbs={})
    assert receipt.reason=="create_live_wire_unobserved" and not receipt.execution_admitted and not receipt.response_match

def test_v7_historical_update_delete_continuity(page):
    for purpose in (Purpose.UPDATE,Purpose.DELETE):
        baseline=read_mule_form(render(page,edit=True),V7,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
        c=replace(command(purpose,(row(TITLE,"Updated lesson",before="Old lesson"),) if purpose is Purpose.UPDATE else (),target=TARGET),reference_version=7)
        plan=prepare_native_mule(c,V7,baseline,owner(POST),**({"recommendations":0} if purpose is Purpose.DELETE else {}))
        assert review_mule_wire(V7,plan,**observed(plan)).response_match
        assert not plan.execution_admitted
