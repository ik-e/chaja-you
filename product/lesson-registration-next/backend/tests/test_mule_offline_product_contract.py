"""Mule offline product entrypoints: real conversion, no access/effect admission."""
import json
from pathlib import Path
from uuid import uuid4

import pytest

from app.adapters.browser.mule_form import BODY, CATEGORY, EDIT_TEMPLATE, PRICE, REGION, TITLE, WEBSITE, MuleFormState
from app.adapters.browser.mule_observation import inspect_mule_workflows, preview_mule_scalar_reverse
from app.adapters.browser.mule_read import ORIGIN, pinned_reference
from app.adapters.browser.write_plan import WritePlanRejected
from app.adapters.platform_seed import load_seeds
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import DevelopmentQASupport, NoEvidenceSupport
from tests.r03.support import Harness, NOW, conforms, mutate
from tests.r03.test_external_read import Browser, ReadSupport, accept
from tests.r03.test_preparation import linked, prepare, seed_lesson

SEED = next(seed for seed in load_seeds() if seed.key == "mule")
REFERENCE = SEED.reference
POST = ORIGIN + "/bbs/info/lesson?v=v&idx=123"
LATEST = {"lesson": {"title": "Guitar lesson", "description": "Private instruction", "subject": "\uae30\ud0c0",
    "packages": [{"title":"Package","pricing":{"amount":65000,"price_time_unit":"PER_CLASS",
                "minutes_per_class":90,"class_count":4}}]},
    "profile":{"public_links":[{"kind":"HOMEPAGE","url":"https://example.test/lessons"}]}}


class NoExternal:
    def __init__(self):
        self.calls = []

    def __getattr__(self, method):
        def reject(*args, **kwargs):
            self.calls.append(method)
            raise AssertionError("external callbacks must not run")
        return reject


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)


def make_harness():
    external=NoExternal()
    support=DevelopmentQASupport(NoEvidenceSupport(),{SEED.homepage_url:REFERENCE})
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},support_policy=support,
        converter=ConversionEngine(StaticRules(candidate_rule_sets())),
        external_access=external,external_commands=external,write_admission=lambda *_:False)
    account=h.sign_in()
    h.db.platforms.seed(SEED.name,SEED.homepage_url,REFERENCE)
    return h,account,external


def test_reference_candidate_v4_is_schema_valid_effect_free_and_not_active_seed():
    path=Path(__file__).resolve().parents[1]/"app"/"adapters"/"platform_seed"/"reference_candidates"/"mule-v4-observation.json"
    candidate=json.loads(path.read_text(encoding="utf-8"))
    ref=candidate["reference"]
    CONTRACT.validate_component("DB_PlatformReference",ref)
    assert ref["version"]==4 and ref["session_policy"]["automation_permission"]=="denied"
    assert not any("effect" in a for p in ref["pages"] for i in p["items"] for a in i.get("actions",[]))
    def observed_choices(reference):
        return [tuple(choice["label"] for choice in c["value"]["values"])
            for p in reference["pages"] if p["page_url"].endswith("?v=w")
            for i in p["items"] for a in i.get("actions",[])
            for c in a.get("constraints") or [] if c["kind"]=="value_choices"]
    assert [len(values) for values in observed_choices(ref)]==[9,17]
    assert observed_choices(ref)==observed_choices(REFERENCE)
    assert REFERENCE["version"]==2 and pinned_reference(REFERENCE) and not pinned_reference(ref)
    with pytest.raises(WritePlanRejected):
        inspect_mule_workflows(ref)


def test_current_reference_workflow_inventory_is_never_execution_permission():
    rows=inspect_mule_workflows(REFERENCE)
    assert {row.operation for row in rows}==set(Purpose)
    assert not any(r.external_execution_admitted for r in rows)
    by_type={r.operation:r for r in rows}
    assert by_type[Purpose.READ].reference_path[0].endswith("/mymule/mybbs")
    assert by_type[Purpose.CREATE].reference_path[2].endswith("/premium/lesson/{postId}")
    assert by_type[Purpose.UPDATE].reference_path[-1]==EDIT_TEMPLATE
    assert by_type[Purpose.DELETE].reference_path[1]=="dialog=confirm"
    assert by_type[Purpose.IMPORT].reference_path==()


def test_manual_scalar_reverse_retains_zero_and_native_facts_but_never_invents_package():
    values={TITLE:"Native title",BODY:"One body mentions two packages",CATEGORY:"\uadf8\uc678",
            REGION:"\ubb34\uad00",PRICE:0,WEBSITE:"https://example.test/lesson"}
    state=MuleFormState(EDIT_TEMPLATE.replace("{postId}","123"),Purpose.UPDATE,POST,
                        tuple(sorted(values.items())),True)
    result=preview_mule_scalar_reverse(state,REFERENCE)
    CONTRACT.validate_component("Content",result.content)
    assert result.content=={"lesson":{"title":values[TITLE],"description":values[BODY]}}
    assert dict(result.unprojected_native_fields)=={k:values[k] for k in (CATEGORY,REGION,PRICE,WEBSITE)}
    assert "RICH_BODY_RENDERED_TEXT_ONLY" in result.limitations
    assert not result.automated_import_admitted
    assert "packages" not in result.content["lesson"]


def test_product_forward_preview_has_no_preparation_effect_and_no_guessed_price(monkeypatch):
    h,user,external=make_harness()
    client,csrf,account=user
    monkeypatch.setenv("CHAJAYOU_TEST_PREVIEW_ENABLED","true")
    lid=seed_lesson(h,account,latest=LATEST)
    before=len(h.db.state.operations)
    r=client.get(f"/lessons/{lid}/conversion-form/1")
    assert r.status_code==200,r.text
    data=r.json()["data"]
    values={item["field_id"]:item for item in data["fields"]}
    assert len(values)>=11
    assert values[TITLE]["value"]==LATEST["lesson"]["title"] and values[TITLE]["status"]=="READY"
    assert "65,000" in values[BODY]["value"] and "90" in values[BODY]["value"]
    assert values[WEBSITE]["value"]=="https://example.test/lessons"
    assert values[PRICE]["value"] is None and values[PRICE]["status"]=="NOT_CONVERTED"
    assert data["readiness"]!="READY_FOR_APPROVAL"
    assert len(h.db.state.operations)==before and not external.calls


@pytest.mark.parametrize("operation",["CREATE","UPDATE","DELETE"])
def test_w01_mule_never_issues_approval_or_executes(operation):
    h,user,external=make_harness()
    lid=seed_lesson(h,user[2],latest=LATEST,applied=[linked(POST,content=LATEST)] if operation!="CREATE" else None)
    r=prepare(user,operation,(lid,1))
    assert r.status_code==200,r.text
    conforms("W01",r)
    data=r.json()["data"]
    assert "preparation_id" not in data and not data["targets"][0]["executable"]
    assert data["targets"][0]["errors"][0]["code"]=="SUPPORT_UNVERIFIED"
    assert not external.calls


def test_w02_mule_blocked_without_any_external_probe_and_reverse_preview_denied(monkeypatch):
    h,user,external=make_harness()
    client,csrf,account=user
    r=accept(client,csrf)
    assert r.status_code==202,r.text
    work=client.get(r.headers["location"])
    assert work.status_code==200,work.text
    conforms("W04",work)
    assert work.json()["data"]["results"][0]["read_status"]=="blocked"
    assert not external.calls
    lid=seed_lesson(h,account,latest=LATEST,applied=[linked(POST,content=LATEST)])
    monkeypatch.setenv("CHAJAYOU_TEST_PREVIEW_ENABLED","true")
    assert client.get(f"/lessons/{lid}/reverse-conversion/1").status_code==422
    assert not external.calls


def test_i01_exclusion_even_after_synthetic_owned_list():
    # Supply prior observation using an in-memory fake only, never enable the
    # product support policy or connect an actual external reader.
    browser=Browser()
    browser.items=[{"url":POST,"title":"Fixture","observation":{
        "registration_status":{"state":"present","value":"active","observed_at":NOW.isoformat()},
        "exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},
        "student_requests":{"state":"unsupported"}}}]
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},support_policy=ReadSupport(),
        external_access=browser,external_commands=browser)
    client,csrf,account=h.sign_in()
    h.db.platforms.seed(SEED.name,ORIGIN,REFERENCE)
    source=accept(client,csrf).json()["data"]["work_id"]
    before=(len(browser.probes),len(browser.reads))
    r=mutate(client,"POST","/imports",csrf,json={"work_id":source,
        "targets":[{"platform_id":1,"url":POST,"lesson_id":None}]})
    assert r.status_code==422,r.text
    assert (len(browser.probes),len(browser.reads))==before
    assert not h.db.lessons.list_active(account)


@pytest.mark.parametrize("permission",["unknown","denied","allowed"])
@pytest.mark.parametrize("purpose",[Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE])
def test_w03_mule_writer_rejects_before_generic_or_live_context(permission,purpose):
    from copy import deepcopy
    from unittest.mock import Mock
    from app.adapters.browser.reference_profile import read_profile
    from app.adapters.browser.session import BrowserSettings
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.platform_seed import load_read_roles
    from app.ports.external import EffectState, WriteCommand, WriteFailureStage
    from app.ports.types import CreateTarget, LinkedDetail

    profile=read_profile(1,ORIGIN,REFERENCE,load_read_roles()[ORIGIN])
    opener=Mock(side_effect=AssertionError("no browser context creation"))
    live=Mock()
    live.run_authorized_write.side_effect=AssertionError("no live browser staging")
    writer=ReferenceBrowserWriter({1:profile},opener,BrowserSettings(),
                                  enabled=True,live=live,require_live=True)
    ref=deepcopy(REFERENCE)
    ref["session_policy"]["automation_permission"]=permission
    target=CreateTarget(1,uuid4()) if purpose is Purpose.CREATE else LinkedDetail(1,uuid4(),POST)
    command=WriteCommand(9,8,7,target,purpose,ref["version"],
                         expected_effects=(f"EXTERNAL_{purpose.value}",))
    result=writer.execute(command,ref)
    assert result.effect is EffectState.NOT_REACHED
    assert result.claim_record_id==9
    assert result.failure_stage is WriteFailureStage.BROWSER_CREATION
    assert result.reason_code=="purpose_not_writable"
    assert result.effects==()
    opener.assert_not_called()
    live.run_authorized_write.assert_not_called()


@pytest.mark.parametrize("permission",["unknown","denied"])
def test_development_p01_does_not_advertise_mule_qa_actions_even_if_stored_flag_is_true(permission):
    from copy import deepcopy
    from dataclasses import replace
    from app.services.reference.service import StoredPlatformSupport
    from tests.test_deployment_qa_policy import platform_row

    reference=deepcopy(REFERENCE)
    reference["session_policy"]["automation_permission"]=permission
    row=replace(platform_row(SEED),reference=reference,is_supported=True)
    support=DevelopmentQASupport(StoredPlatformSupport(),{ORIGIN:reference})
    assert not support.qa_candidate(row)
    assert support.facts(1,row,Purpose.IMPORT).availability=="unsupported"
    assert all(support.facts(1,row,p).availability=="unverified" for p in Purpose if p!=Purpose.IMPORT)

    h,user,external=make_harness()
    response=user[0].get("/platforms")
    assert response.status_code==200,response.text
    actual=response.json()["data"][0]
    assert actual["name"]==SEED.name
    assert "qa_enabled" not in actual
    assert actual["operations"]=={"READ":"unverified","IMPORT":"unsupported","CREATE":"unverified","UPDATE":"unverified","DELETE":"unverified"}
    assert not external.calls

def test_mule_v4_native_free_premium_branch_only():
    from pathlib import Path
    import json
    path=Path(__file__).resolve().parents[1]/"app"/"adapters"/"platform_seed"/"reference_candidates"/"mule-v4-observation.json"
    candidate=json.loads(path.read_text(encoding="utf-8"))["reference"]
    premium=next(p for p in candidate["pages"] if "/premium/" in p["page_url"])
    assert premium["items"]==[{"locator":{"fixed":"text=\uc720\ub8cc\uc11c\ube44\uc2a4 \uc774\uc6a9\uc548\ud568"},"actions":[{"type":"CLICK","to":"https://www.mule.co.kr/bbs/info/lesson?v=v&idx={postId}"}]}]
    assert candidate["session_policy"]["automation_permission"]=="denied"
