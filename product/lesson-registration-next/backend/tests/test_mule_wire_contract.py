from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path

import pytest

from app.adapters.browser.mule_form import CATEGORY, BODY, TITLE, pinned_v6_observation, read_mule_form
from app.adapters.browser.mule_native_contract import prepare_native_mule
from app.adapters.browser.mule_wire_contract import load_mule_wire_contract, review_mule_wire
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT
from tests.test_mule_native_form_candidate import (
    CATEGORY_OPTIONS, POST, TARGET, browser, page, render, owner, row, command,
)

V6 = json.loads((Path(__file__).parents[1] / "app/adapters/platform_seed/reference_candidates/mule-v6-observation.json").read_text(encoding="utf8"))["reference"]
BASELINE = dict(idx=123, userid="synthetic-owner", part="lesson", category=CATEGORY_OPTIONS[0],
                region="test region", title="Old lesson", content="<p>synthetic</p>",
                content_text="synthetic", price=0, homepage=None, tel="synthetic-contact",
                isAgree=False, isHiddenNumber=False, isDeleteBbsAttachments=False,
                good=0, hasVirtualNumber=False, location=None, media=[{"id":42,"visibility":True}])

def make_plan(page,purpose):
    if purpose is Purpose.CREATE:
        baseline=read_mule_form(render(page),V6,Purpose.CREATE)
        c=command(purpose,(row(TITLE,"New lesson"),row(BODY,"Description"),row(CATEGORY,CATEGORY_OPTIONS[0])))
        return prepare_native_mule(replace(c,reference_version=6),V6,baseline,owner())
    baseline=read_mule_form(render(page,edit=True),V6,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST))
    c=command(purpose,(row(TITLE,"Updated lesson",before="Old lesson"),) if purpose is Purpose.UPDATE else (),target=TARGET)
    return prepare_native_mule(replace(c,reference_version=6),V6,baseline,owner(POST),**({"recommendations":0} if purpose is Purpose.DELETE else {}))

def observed(plan):
    baseline=deepcopy(BASELINE)
    baseline["idx"]=int(plan.target_url.split("idx=")[1])
    data=load_mule_wire_contract(V6)[plan.purpose.value]
    body={"bbs":{**baseline,"title":"Updated lesson"},"part":"lesson","request_id":"synthetic"} if plan.purpose is Purpose.UPDATE else {k:baseline[k] for k in ("idx","userid","part","category","good")}
    response=baseline["idx"] if plan.purpose is Purpose.UPDATE else "success delete All"
    return dict(method="POST",url=data["request"]["url"],request_json=json.dumps(body),status=200,response_json=json.dumps(response),owner_id=baseline["userid"],baseline_bbs=baseline)

def test_v6_reference_matches_schema_and_wire_pin():
    candidate=json.loads((Path(__file__).parents[1] / "app/adapters/platform_seed/reference_candidates/mule-v6-observation.json").read_text(encoding="utf8"))
    assert set(candidate)=={"name","homepage_url","reference"}
    CONTRACT.validate_component("DB_PlatformReference",V6)
    assert pinned_v6_observation(V6)
    assert load_mule_wire_contract(V6)["CREATE"]["request_status"]=="unobserved"
    changed=deepcopy(V6)
    changed["version"]=7
    with pytest.raises(ValueError):
        load_mule_wire_contract(changed)

@pytest.mark.parametrize("purpose",[Purpose.UPDATE,Purpose.DELETE])
def test_exact_wire_matches_receipt_not_effect(page,purpose):
    plan=make_plan(page,purpose)
    assert "CURRENT_NATIVE_WIRE_BINDING_REQUIRED" in plan.blockers
    assert "PLATFORM_AUTOMATION_NOT_AUTHORIZED" in plan.blockers
    result=review_mule_wire(V6,plan,**observed(plan))
    assert result.request_match and result.response_match
    assert not result.execution_admitted and not result.external_effect_confirmed and not result.retry_allowed

@pytest.mark.parametrize("change",["price","media","contact","owner","extra","bool","duplicate","route","bad_status","bad_id"])
def test_update_mismatch_never_grants_effect(page,change):
    plan=make_plan(page,Purpose.UPDATE)
    args=observed(plan)
    body=json.loads(args["request_json"])
    if change=="price": body["bbs"]["price"]=1
    if change=="media": body["bbs"]["media"][0]["visibility"]=1
    if change=="contact": body["bbs"]["tel"]="different"
    if change=="owner": body["bbs"]["userid"]="different"
    if change=="extra": body["unexpected"]=False
    if change=="bool": body["bbs"]["idx"]=True
    args["request_json"]=json.dumps(body)
    if change=="duplicate": args["request_json"]=args["request_json"][:-1]+',"part":"lesson"}'
    if change=="route": args["url"]+="?other=1"
    if change=="bad_status": args["status"]=201
    if change=="bad_id": args["response_json"]="999999"
    result=review_mule_wire(V6,plan,**args)
    assert not result.response_match and not result.external_effect_confirmed and not result.retry_allowed

def test_delete_recommendation_and_point_mismatch(page):
    plan=make_plan(page,Purpose.DELETE)
    args=observed(plan)
    body=json.loads(args["request_json"])
    body["good"]=1
    args["baseline_bbs"]["good"]=1
    args["request_json"]=json.dumps(body)
    assert review_mule_wire(V6,plan,**args).reason=="delete_identity_or_point_mismatch"

def test_create_requires_observed_wire(page):
    plan=make_plan(page,Purpose.CREATE)
    assert "NATIVE_WIRE_RESPONSE_UNVERIFIED" in plan.blockers
    result=review_mule_wire(V6,plan,method="POST",url="",request_json="{}",status=200,response_json="123",owner_id="synthetic",baseline_bbs={})
    assert result.reason=="create_wire_unobserved" and not result.execution_admitted
