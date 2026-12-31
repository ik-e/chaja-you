"""Same owned-list adapter with the V8 reference; only fake Page/request transport."""
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import Mock

from app.adapters.browser.mule_read import (
    OWN, ORIGIN, READ_ENDPOINTS, MuleOwnReadGate, own_read_reference_compatible, pinned_reference, read_mule_own,
)
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings
from app.adapters.browser.mule_wire_contract import load_mule_wire_contract
from app.adapters.platform_seed import load_read_roles
from app.ports.external import ObservationScope, ObservationStatus
from app.ports.types import PlatformList
from app.schemas.contract import CONTRACT
from tests.r05.test_mule_local_read import Page, ROW1, ROW2, LESSON, SEED
from tests.test_mule_v7_reference import V7

V8=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/mule-v8-observation.json").read_text(encoding="utf8"))["reference"]

def test_v8_owned_reader_uses_existing_reference_contract_and_filters_other_boards():
    CONTRACT.validate_component("DB_PlatformReference", V8)
    assert own_read_reference_compatible(SEED.reference)
    assert own_read_reference_compatible(V8) and not pinned_reference(V8)
    assert not own_read_reference_compatible(V7)
    assert load_mule_wire_contract(V8)["OWN_READ"]["actual_admission"] is False
    profile=read_profile(4,ORIGIN,V8,load_read_roles()[ORIGIN])
    assert profile.account_path == ORIGIN + "/" and profile.login_path == ORIGIN + "/"
    page=Page([[ROW1,ROW2]])
    gate=MuleOwnReadGate()
    page.set_gate(gate)
    status,items,reason=read_mule_own(page,profile,V8,gate,settle_ms=5,max_expansions=1)
    assert status is ObservationStatus.CONFIRMED and reason is None
    assert [item["url"] for item in items]==[LESSON]
    assert page.navigated==[OWN] and page.actions==["initial"]
    assert {req.request.url for req in page.dispatch}==READ_ENDPOINTS
    assert all(req.fetch.called and req.fulfill.called and not req.abort.called for req in page.dispatch)
    assert not gate.active

def test_v8_compatibility_does_not_enable_browser_or_other_reference():
    profile=read_profile(4,ORIGIN,V8,load_read_roles()[ORIGIN])
    opener=Mock(side_effect=AssertionError("no context"))
    viewer=Mock()
    reader=PlaywrightReadAdapter({4:profile},opener,BrowserSettings(),mule_read_workbench=True,live=viewer)
    result=reader.observe(10,PlatformList(4),ObservationScope.LIST,V8,work_record_id=42)
    assert result.status is ObservationStatus.UNKNOWN and result.reason_code=="read_support_unverified"
    opener.assert_not_called()
    viewer.run_observation.assert_not_called()
    # A malformed reference cannot reach the reusable reader even in fixtures.
    invalid=deepcopy(V8)
    invalid["pages"].pop()
    page=Page([[ROW1,ROW2]])
    gate=MuleOwnReadGate()
    status,items,reason=read_mule_own(page,profile,invalid,gate,settle_ms=5)
    assert status is ObservationStatus.UNKNOWN and not items and not page.navigated


def test_v8_local_owner_qa_pins_one_account_and_keeps_write_disabled():
    from dataclasses import replace
    from app.services.reference.service import LocalMuleOwnerQASupport, NoEvidenceSupport, local_mule_owner_qa_account
    from app.ports.types import Purpose
    from tests.test_deployment_qa_policy import platform_row
    env={"CHAJAYOU_DEPLOYMENT_ENV":"local","CHAJAYOU_TEST_PREVIEW_ENABLED":"true",
         "CHAJAYOU_TEST_MULE_OWNER_QA_ACCOUNT_ID":"1","BROWSER_UPSTREAM_PROXY":"http://proxy.invalid:3128"}
    assert local_mule_owner_qa_account(env,["http://127.0.0.1:15176"])==1
    assert local_mule_owner_qa_account({**env,"CHAJAYOU_DEPLOYMENT_ENV":"production"},["http://127.0.0.1:15176"]) is None
    assert local_mule_owner_qa_account({**env,"BROWSER_UPSTREAM_PROXY":""},["http://127.0.0.1:15176"]) is None
    policy=LocalMuleOwnerQASupport(NoEvidenceSupport())
    row=replace(platform_row(SEED,4),reference=V8)
    assert {p for p in Purpose if policy.facts(4,row,p).availability=="supported"}=={Purpose.READ}
    profile=read_profile(4,ORIGIN,V8,load_read_roles()[ORIGIN])
    opener=Mock(side_effect=AssertionError("must use live viewer"))
    live=Mock()
    reader=PlaywrightReadAdapter({4:profile},opener,BrowserSettings(upstream_proxy="http://proxy.invalid:3128"),live=live,mule_owner_qa_account=1)
    wrong=reader.observe(2,PlatformList(4),ObservationScope.LIST,V8,work_record_id=42)
    assert wrong.status is ObservationStatus.UNKNOWN
    live.run_observation.assert_not_called()
    selected=reader.observe(1,PlatformList(4),ObservationScope.LIST,V8,work_record_id=42)
    live.run_observation.assert_called_once()
    assert selected.reason_code=="viewer_session_unavailable"
    opener.assert_not_called()


def test_v9_homepage_login_marker_uses_observed_header_and_same_own_read_scope():
    from app.adapters.browser.mule_read import HOME_LOGIN_FORM, LOGIN_MARKER
    from app.adapters.browser.mule_form import pinned_v9_observation
    p=Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/mule-v9-observation.json"
    v9=json.loads(p.read_text(encoding="utf8"))["reference"]
    CONTRACT.validate_component("DB_PlatformReference",v9)
    assert pinned_v9_observation(v9) and own_read_reference_compatible(v9)
    profile=read_profile(4,ORIGIN,v9,load_read_roles()[ORIGIN])
    assert profile.account_path==ORIGIN+"/" and profile.login_path==ORIGIN+"/"
    assert profile.login_form_selector==HOME_LOGIN_FORM and profile.logged_in_selector==LOGIN_MARKER
    assert load_mule_wire_contract(v9)["AUTH_ENTRY"]["logged_out_observed"] is True
    page=Page([[ROW1,ROW2]])
    gate=MuleOwnReadGate();page.set_gate(gate)
    assert read_mule_own(page,profile,v9,gate,settle_ms=5,max_expansions=1)[0] is ObservationStatus.CONFIRMED
