"""V6 candidate port integration on isolated DOM; never network or live effects."""
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from app.adapters.browser.mule_candidate import (
    candidate_mule_read, MuleCandidateContext, prepare_mule_v6_candidate,
    review_mule_v6_receipt, unadmitted_receipt_attempt,
)
from app.adapters.browser.mule_form import (
    BODY, CATEGORY, TITLE, read_mule_form,
)
from app.adapters.browser.mule_native_contract import (
    inspect_mule_owned_dom, inspect_mule_detail_dom,
)
from app.adapters.browser.mule_read import ORIGIN, OWN
from app.adapters.browser.reference_profile import read_profile, ReferenceMismatch
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.session import BrowserSettings
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.browser.write_plan import WritePlanRejected
from app.adapters.platform_seed import load_read_roles
from app.ports.external import (
    ObservationStatus, ObservationScope, EffectState, WriteFailureStage,
)
from app.ports.types import PlatformList, ExternalDetail, LinkedDetail, CreateTarget, Purpose
from app.services.external import verify_read, verify_effect
from tests.r03.support import Harness, NOW, conforms
from tests.r03.test_external_read import Browser, ReadSupport, accept
from tests.r03.test_preparation import linked, seed_lesson
from tests.test_mule_native_form_candidate import (
    FixturePage, POST, TARGET, CREATE_TARGET, browser, page, render, row, command,
    REFERENCE, CATEGORY_OPTIONS,
)
from tests.test_mule_native_contract import OTHER
from tests.test_mule_points_contract import OLD, OLDER, NEW, REMOVE, points
from tests.test_mule_wire_contract import V6, observed


def list_dom(page, urls, *, total=None):
    rows = "".join(f'<tr><td>\uac1c\uc778\ub808\uc2a8</td><td><a href="{url}">{title}</a></td></tr>' for url, title in urls)
    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
        f'<div class="mymule-box"><h2 class="my-title">\ub098\uc758 \uae00 ({len(urls) if total is None else total})</h2>'
        f'<table class="small-table">{rows}</table></div>')
    return inspect_mule_owned_dom(FixturePage(page, OWN), V6)


def context(page, command, urls, at):
    owned = list_dom(page, urls)
    target = PlatformList(command.target.platform_id)
    partial = candidate_mule_read(V6, target, ObservationScope.LIST, owned, observed_at=at)
    # Only this isolated harness simulates independently proven server response.
    # Production DOM projection above can never upgrade its own evidence.
    data = tuple({**item, "observation": {**item["observation"],
        "registration_status": {"state": "present", "value": "active", "observed_at": at.isoformat()}}}
        for item in partial.items)
    evidence = replace(partial, status=ObservationStatus.CONFIRMED, reason_code=None, items=data)
    return MuleCandidateContext(command.account_id, command.work_record_id, command.target.platform_id, owned, evidence)


def cmd(purpose, inputs=(), *, target=None):
    return replace(command(purpose,inputs,target=target),reference_version=6)


def test_w02_w04_common_projection_candidate_is_partial_and_owner_mismatch_holds(page):
    own = list_dom(page, ((POST, "Old lesson"),(OTHER,"Other lesson")))
    target = PlatformList(1)
    before = candidate_mule_read(V6,target,ObservationScope.LIST,own,observed_at=NOW)
    assert before.status is ObservationStatus.PARTIAL
    assert verify_read(target,ObservationScope.LIST,before,{}).status is ObservationStatus.PARTIAL

    class CandidateBrowser(Browser):
        def observe(self, account_id, target, scope, reference, work_record_id):
            assert account_id == user[2] and work_record_id > 0 and reference == V6
            self.reads.append((account_id,target,scope,reference,work_record_id))
            return candidate_mule_read(reference,target,scope,own,observed_at=NOW)

    fake = CandidateBrowser()
    h=Harness(env={"EXTERNAL_EXECUTION_ENABLED":"true"},support_policy=ReadSupport(),
              external_access=fake,external_commands=fake)
    user=h.sign_in()
    h.db.platforms.seed("Mule",ORIGIN,V6)
    lid=seed_lesson(h,user[2],applied=[linked(POST)])
    response=accept(user[0],user[1])
    assert response.status_code==202
    conforms("W02",response)
    result=user[0].get(response.headers["location"])
    assert result.status_code==200
    conforms("W04",result)
    observed_result=result.json()["data"]["results"][0]
    assert observed_result["read_status"] == "partial"
    assert {i["url"] for i in observed_result["items"]}=={POST,OTHER}
    assert not any(i["observation"]["registration_status"]["state"]=="present" for i in observed_result["items"])
    assert len(fake.reads)==1
    # Ordinary W04 current projection retains existing linkage.
    assert str(lid) in {i.get("lesson_id") for i in observed_result["items"]}

    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
        '<div class="body-wrapper-board"><h2>Old lesson</h2></div>'
        '<div id="bbsContent">Old body</div><div class="category-box">\uae30\ud0c0\ub808\uc2a8</div>'
        '<button>\uc218\uc815</button><button>\uc0ad\uc81c</button>')
    detail=inspect_mule_detail_dom(FixturePage(page,POST),V6,POST,own)
    partial=candidate_mule_read(V6,ExternalDetail(1,POST),ObservationScope.DETAIL,own,detail=detail,observed_at=NOW)
    assert partial.status is ObservationStatus.PARTIAL
    assert candidate_mule_read(V6,ExternalDetail(1,OTHER),ObservationScope.DETAIL,own,detail=detail).status is ObservationStatus.UNKNOWN


@pytest.mark.parametrize("purpose",[Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE])
def test_real_worker_entrypoint_v6_never_opens_context_and_v2_gate_is_unchanged(purpose):
    # V6 is an observation candidate, not a deployment seed. Its policy has no auth_check.
    # Keep the V2 runtime profile even when a stale caller supplies V6.
    with pytest.raises(ReferenceMismatch):
        read_profile(4,ORIGIN,V6,load_read_roles()[ORIGIN])
    profile=read_profile(4,ORIGIN,REFERENCE,load_read_roles()[ORIGIN])
    opener=Mock(side_effect=AssertionError("no browser context allowed"))
    live=Mock()
    reader=PlaywrightReadAdapter({4:profile},opener,BrowserSettings(),mule_read_workbench=True,live=live)
    result=reader.observe(3,PlatformList(4),ObservationScope.LIST,V6,work_record_id=2)
    assert result.status is ObservationStatus.UNKNOWN and result.reason_code=="read_support_unverified"
    writer=ReferenceBrowserWriter({4:profile},opener,BrowserSettings(),enabled=True,live=live,require_live=True)
    c=cmd(purpose,target=TARGET if purpose is not Purpose.CREATE else CREATE_TARGET)
    result=writer.execute(c,V6)
    assert result.effect is EffectState.NOT_REACHED and result.failure_stage is WriteFailureStage.BROWSER_CREATION
    assert verify_effect(c,result) is EffectState.NOT_REACHED
    opener.assert_not_called()
    live.run_authorized_write.assert_not_called()
    live.run_observation.assert_not_called()


@pytest.mark.parametrize("purpose",[Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE])
def test_v6_common_command_receipt_candidate_matching_never_confirms_effect(page,purpose):
    now=datetime.now(timezone.utc)
    before_urls=((OTHER,"Other lesson"),) if purpose is Purpose.CREATE else ((POST,"Old lesson"),(OTHER,"Other lesson"))
    c=cmd(purpose, (row(TITLE,"Updated lesson"),row(BODY,"New body"),row(CATEGORY,CATEGORY_OPTIONS[0])) if purpose is Purpose.CREATE
          else (row(TITLE,"Updated lesson",before="Old lesson"),) if purpose is Purpose.UPDATE else (),
          target=CREATE_TARGET if purpose is Purpose.CREATE else TARGET)
    before=context(page,c,before_urls,now-timedelta(seconds=10))
    state=read_mule_form(render(page,edit=purpose is not Purpose.CREATE),V6,
                Purpose.CREATE if purpose is Purpose.CREATE else Purpose.UPDATE,
                **({"target":TARGET,"owner_evidence":before.evidence} if purpose is not Purpose.CREATE else {}))
    plan=prepare_mule_v6_candidate(c,V6,state,before,now=now,
              **({"recommendations":0} if purpose is Purpose.DELETE else {}))
    assert not plan.execution_admitted
    after_urls=((OTHER,"Other lesson"),) if purpose is Purpose.DELETE else ((POST,"Updated lesson"),(OTHER,"Other lesson"))
    after=context(page,c,after_urls,now-timedelta(seconds=1))
    after_form=None
    if purpose is not Purpose.DELETE:
        f=render(page,edit=True)
        page.locator("#input-title").fill("Updated lesson")
        if purpose is Purpose.CREATE:
            page.locator('[contenteditable=true]').fill("New body")
            page.locator("input[type=number]").fill("")
            page.locator("input[type=text]").first.fill("")
            page.locator("select").nth(1).select_option("\ubb34\uad00")
        after_form=read_mule_form(f,V6,Purpose.UPDATE,target=TARGET,owner_evidence=after.evidence)
    points_before=points(page,1000,200,(OLD,OLDER)) if purpose is Purpose.CREATE else points(page,1100,300,(NEW,OLD,OLDER))
    points_after=points(page,1100,200,(REMOVE,NEW,OLD,OLDER)) if purpose is Purpose.DELETE else points(page,1100,300,(NEW,OLD,OLDER))
    wire=None if purpose is Purpose.CREATE else observed(plan)
    kwargs={"before_form":state,"recommendations":0 if purpose is Purpose.DELETE else None}
    if wire is not None:
        wire["baseline_bbs"]["price"]=120000
        payload=json.loads(wire["request_json"])
        if purpose is Purpose.UPDATE:
            payload["bbs"]["price"]=120000
        wire["request_json"]=json.dumps(payload)
    receipt=review_mule_v6_receipt(c,V6,plan,before,after,wire=wire,**kwargs,
            target_url=POST if purpose is Purpose.CREATE else None,after_form=after_form,
            before_points=points_before,after_points=points_after,now=now)
    assert receipt.observations_match
    assert receipt.response_match is (purpose is not Purpose.CREATE)
    assert not receipt.external_effect_confirmed and not receipt.execution_admitted and not receipt.retry_allowed
    assert verify_effect(c,unadmitted_receipt_attempt(c,receipt)) is EffectState.UNKNOWN
    if wire is not None:
        wire["baseline_bbs"]["price"]=1000
        mismatch=review_mule_v6_receipt(c,V6,plan,before,after,wire=wire,**kwargs,
                before_points=points_before,after_points=points_after,after_form=after_form,now=now)
        assert mismatch.reason=="native_baseline_form_mismatch" and not mismatch.response_match
    with pytest.raises(WritePlanRejected):
        review_mule_v6_receipt(c,V6,plan,before,replace(after,account_id=c.account_id+1),now=now,**kwargs)
    with pytest.raises(WritePlanRejected):
        review_mule_v6_receipt(replace(c,claim_record_id=c.claim_record_id+1),V6,plan,before,after,now=now,**kwargs)
    with pytest.raises(WritePlanRejected):
        review_mule_v6_receipt(c,V6,plan,before,before,now=now,**kwargs)
    with pytest.raises(WritePlanRejected):
        prepare_mule_v6_candidate(c,V6,state, replace(before,evidence=replace(before.evidence,status=ObservationStatus.PARTIAL)),now=now)
