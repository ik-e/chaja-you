"""Mule candidate for the standard W01/W02/W03 adapter contract.

No outbound operations: current native user observations establish routes and
form fields, not a reviewed automated request/response or policy grant. Keep
the generic writer and I01 blocked. This module is a preparation/evidence
boundary using ordinary WriteCommand and ObservationEvidence, not a manual
UI, alternative API, or live writer.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import re

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CORE, CREATE_PAGE, EDIT_TEMPLATE, LOCATORS, TITLE, MuleFormState,
    _form_actions, _validated_value, _one_visible, read_mule_form,
    compile_mule_form_candidate, pinned_mule_observation, pinned_mule_points, pinned_mule_wire_observation, V5_OBSERVATION_PIN, V6_OBSERVATION_PIN, V7_OBSERVATION_PIN, V8_OBSERVATION_PIN, V9_OBSERVATION_PIN,
)
from app.adapters.browser.mule_read import (
    ORIGIN, OWN, SECTION, LOGIN_MARKER, exact_lesson_url,post_identity,
    _one_visible as _visible, _snapshot,
)
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import (
    AttemptEvidence, EffectState, ObservationEvidence, ObservationScope, ObservationStatus,
    WriteCommand, WriteFailureStage,
)
from app.ports.types import CreateTarget, LinkedDetail, PlatformList, Purpose
from app.services.operations.digest import canonical_digest

PREMIUM_TEMPLATE = ORIGIN + "/premium/lesson/{postId}"
FREE_CONTROL = "text=\uc720\ub8cc\uc11c\ube44\uc2a4 \uc774\uc6a9\uc548\ud568"
UPDATE_ALERT = "\uc218\uc815\ub418\uc5c8\uc2b5\ub2c8\ub2e4."
DELETE_ALERT = "\uc0ad\uc81c\ub418\uc5c8\uc2b5\ub2c8\ub2e4."


@dataclass(frozen=True)
class MuleNativePlan:
    claim_record_id: int
    account_id: int
    work_record_id: int
    purpose: Purpose
    target_url: str | None
    reference_pin: str
    owned_before: tuple[str, ...]
    expected_scalars: tuple[tuple[str,str|int|None], ...]
    changes: tuple[tuple[str,str|int|None,str|int|None], ...]
    routes: tuple[str, ...]
    observed_controls: tuple[str, ...]
    blockers: tuple[str, ...]
    requires_native_terms: bool
    expected_point_delta: int | None
    expected_success_alert: str | None
    # No permission, write capability, retry or automatic import can be
    # obtained from a reference candidate.
    execution_admitted: bool = field(default=False,init=False)


def _owner_urls(target,evidence,now):
    if (not isinstance(evidence,ObservationEvidence)
            or not isinstance(evidence.target,PlatformList)
            or evidence.target.platform_id!=target.platform_id
            or evidence.scope is not ObservationScope.LIST
            or evidence.status is not ObservationStatus.CONFIRMED
            or evidence.reason_code is not None
            or not isinstance(evidence.observed_at,datetime)
            or evidence.observed_at.tzinfo is None
            or not timedelta(0)<=now-evidence.observed_at<=timedelta(minutes=5)):
        raise WritePlanRejected("reference_result_readback_missing")
    urls=tuple(i.get("url") for i in evidence.items if isinstance(i,dict))
    if (len(urls)!=len(evidence.items) or any(not exact_lesson_url(u) for u in urls)
            or len(set(urls))!=len(urls)):
        raise WritePlanRejected("reference_result_readback_missing")
    return tuple(sorted(urls))


def _item(reference,page_url,locator,kind):
    matches=[a for page in reference["pages"] if page["page_url"]==page_url
        for i in page["items"] if i["locator"].get("fixed")==locator
        for a in i.get("actions",[]) if a["type"]==kind]
    if len(matches)!=1:
        raise WritePlanRejected("reference_operation_missing")
    return matches[0]


def prepare_native_mule(command,reference,baseline,owner_evidence,*,recommendations=None,now=None):
    """Compile a standard command against exact V4 candidate and fresh owner facts.

    The W02 evidence here is synthetic until admitted platform access exists.
    Owner-to-account provenance and claim/consent freshness must additionally
    be enforced by the existing service/runtime, not inferred from a URL.
    """
    if (not pinned_mule_observation(reference) or not isinstance(command,WriteCommand)
            or command.reference_version!=reference["version"]
            or command.purpose not in {Purpose.CREATE,Purpose.UPDATE,Purpose.DELETE}):
        raise WritePlanRejected("reference_version_mismatch")
    if (any(type(v) is not int or v<=0 for v in (command.claim_record_id,command.work_record_id,command.account_id))
            or tuple(command.expected_effects)!=(f"EXTERNAL_{command.purpose.value}",)
            or command.materials or command.locator_bindings
            or command.prompie_service is not None or command.prompie_membership is not None):
        raise WritePlanRejected("approved_effect_mismatch")
    now=now or datetime.now(timezone.utc)
    if not isinstance(now,datetime) or now.tzinfo is None:
        raise WritePlanRejected("approved_input_invalid")
    purpose=command.purpose
    owned=_owner_urls(command.target,owner_evidence,now)
    target=getattr(command.target,"url",None)
    if purpose is Purpose.CREATE:
        if not isinstance(command.target,CreateTarget) or target is not None or recommendations is not None:
            raise WritePlanRejected("approved_input_invalid")
    elif not isinstance(command.target,LinkedDetail) or not exact_lesson_url(target) or target not in owned:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")

    common=("PLATFORM_AUTOMATION_NOT_AUTHORIZED","NATIVE_WIRE_RESPONSE_UNVERIFIED",
            "INDEPENDENT_NATIVE_RESULT_UNVERIFIED","ACCOUNT_BOUND_READ_AND_CLAIM_REQUIRED")
    if pinned_mule_wire_observation(reference):
        from app.adapters.browser.mule_wire_contract import load_mule_wire_contract
        wire = load_mule_wire_contract(reference)
        if "request" in wire[purpose.value] and "response" in wire[purpose.value]:
            common = tuple("CURRENT_NATIVE_WIRE_BINDING_REQUIRED" if b=="NATIVE_WIRE_RESPONSE_UNVERIFIED" else b for b in common)
    changes=()
    if purpose is Purpose.UPDATE and recommendations is not None:
        raise WritePlanRejected("approved_input_invalid")
    if purpose is not Purpose.DELETE:
        delta=compile_mule_form_candidate(command,reference,baseline)
        values=dict(baseline.values)
        changes=delta.changes
        values.update({key:after for key,_,after in changes})
    else:
        if command.inputs or not isinstance(baseline,MuleFormState) or baseline.target_url!=target:
            raise WritePlanRejected("approved_input_invalid")
        if (baseline.purpose is not Purpose.UPDATE
                or baseline.page_url!=EDIT_TEMPLATE.replace("{postId}",post_identity(target)[1])):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        values=dict(baseline.values)
        if (set(values)!=set(LOCATORS) or len(values)!=len(baseline.values)
                or any(not isinstance(values[k],str) or not values[k].strip() for k in CORE)):
            raise WritePlanRejected("approved_input_invalid")
        actions=_form_actions(reference)
        for key,value in values.items():
            if value not in ("",None):
                _validated_value(key,value,actions[key])

    if purpose is Purpose.CREATE:
        save=_item(reference,CREATE_PAGE,"css=#bt-save","CLICK")
        free=_item(reference,PREMIUM_TEMPLATE,FREE_CONTROL,"CLICK")
        detail=ORIGIN+"/bbs/info/lesson?v=v&idx={postId}"
        if save.get("to")!=PREMIUM_TEMPLATE or free.get("to")!=detail:
            raise WritePlanRejected("reference_operation_missing")
        _item(reference,CREATE_PAGE,"css=div.check-box","READ")
        routes=(CREATE_PAGE,PREMIUM_TEMPLATE,detail,OWN)
        controls=tuple(LOCATORS[k] for k,_,_ in changes)+("css=div.check-box","css=#bt-save",FREE_CONTROL)
        blockers=common+("TERMS_CHECKED_STATE_UNVERIFIED","POINT_LEDGER_CONTROL_UNVERIFIED",
                         "FREE_SAME_ID_RETURN_WIRE_UNVERIFIED")
        point=100
        alert=None
    elif purpose is Purpose.UPDATE:
        # Exact current title-only native update was observed. Other intended
        # changes remain in the conversion delta but are explicitly blocked:
        # no guessed field-specific write or unedited-media preservation.
        _item(reference,ORIGIN+"/bbs/info/lesson?v=v&idx={postId}","text=\uc218\uc815","CLICK")
        _item(reference,EDIT_TEMPLATE,"css=#bt-save","CLICK")
        routes=(target,baseline.page_url,target,OWN)
        controls=tuple(LOCATORS[k] for k,_,_ in changes)+("css=#bt-save",)
        blockers=common+("POINT_LEDGER_CONTROL_UNVERIFIED","UNEDITED_NATIVE_MEDIA_UNVERIFIED")
        if any(k!=TITLE for k,_,_ in changes):
            blockers+=("NON_TITLE_EDIT_ROUNDTRIP_UNVERIFIED",)
        point=0
        alert=UPDATE_ALERT
    else:
        _item(reference,ORIGIN+"/bbs/info/lesson?v=v&idx={postId}","text=\uc0ad\uc81c","READ")
        _item(reference,ORIGIN+"/bbs/info/lesson?v=v&idx={postId}","dialog=confirm","READ")
        if type(recommendations) is not int or recommendations<0:
            raise WritePlanRejected("approved_input_invalid")
        routes=(target,ORIGIN+"/bbs/info/lesson",OWN)
        controls=("text=\uc0ad\uc81c","dialog=confirm")
        point=-(100+50*recommendations)
        blockers=common+("CURRENT_RECOMMENDATION_COUNT_CONTROL_UNVERIFIED",
                         "CURRENT_POINT_DEBIT_APPROVAL_CONTRACT_MISSING",
                         "POINT_LEDGER_CONTROL_UNVERIFIED")
        alert=DELETE_ALERT
    if pinned_mule_points(reference):
        blockers=tuple("INDEPENDENT_POINT_LEDGER_READ_UNVERIFIED" if b=="POINT_LEDGER_CONTROL_UNVERIFIED" else b for b in blockers)
    return MuleNativePlan(command.claim_record_id, command.account_id,
        command.work_record_id,purpose,target,canonical_digest(reference),owned,
        tuple(sorted(values.items())),changes,routes,controls,blockers,
        purpose is Purpose.CREATE,point,alert)


def reject_unadmitted_mule(command,reference):
    """Standard W03 result shape at the real no-effect boundary.

    Deliberately no browser opener or network interface. Even a claimed
    support flag or changed permission field cannot turn the candidate into
    a live writer. Unknown effect is not eligible here because no effect path
    has been reached. Existing real writer uses the same early boundary.
    """
    return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,
        reason_code="purpose_not_writable",failure_stage=WriteFailureStage.BROWSER_CREATION)


@dataclass(frozen=True)
class MuleOwnedDOM:
    posts: tuple[tuple[str,str], ...]
    total_nonempty_rows_verified: bool
    # A DOM snapshot alone does not prove the current authenticated server
    # response; never convert it into confirmed W02 evidence.
    independent_read_verified: bool = field(default=False,init=False)


@dataclass(frozen=True)
class MuleDetailDOM:
    target_url: str
    title: str
    body: str
    category: str
    edit_control: str
    delete_control: str
    independent_read_verified: bool = field(default=False,init=False)


@dataclass(frozen=True)
class MuleFormDOM:
    state: MuleFormState
    save_control: str
    terms_control_present: bool | None
    # The observed generic terms div does not prove actual checked state.
    terms_checked: bool | None = field(default=None,init=False)


def inspect_mule_owned_dom(page,reference):
    """Inspect already-rendered owned rows; no click, request or W02 result."""
    if not pinned_mule_observation(reference) or page.url!=OWN:
        raise WritePlanRejected("reference_version_mismatch")
    _one_visible(page,LOGIN_MARKER)
    section=page.locator(SECTION)
    if not _visible(section):
        raise WritePlanRejected("reference_locator_unresolved")
    data=_snapshot(section)
    if data is None:
        raise WritePlanRejected("reference_result_readback_missing")
    total,rows,lessons,valid=data
    if not valid or len(rows)>total or page.url!=OWN:
        raise WritePlanRejected("reference_result_readback_missing")
    return MuleOwnedDOM(tuple(lessons),total>0 and len(rows)==total)


def inspect_mule_detail_dom(page,reference,target,owned):
    """Exact same-ID detail and controls from an observed own-list only."""
    if (not pinned_mule_observation(reference) or not isinstance(owned,MuleOwnedDOM)
            or not owned.total_nonempty_rows_verified or not exact_lesson_url(target)
            or sum(url==target for url,_ in owned.posts)!=1 or page.url!=target):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    _one_visible(page,LOGIN_MARKER)
    route=ORIGIN+"/bbs/info/lesson?v=v&idx={postId}"
    values={}
    for key,selector in ((TITLE,"css=.body-wrapper-board > h2"),
                         (BODY,"css=#bbsContent"),(CATEGORY,"css=.category-box")):
        _item(reference,route,selector,"READ")
        value=_one_visible(page,selector).inner_text().strip()
        if not value:
            raise WritePlanRejected("reference_result_readback_missing")
        values[key]=value
    edit_control,delete_control="text=수정","text=삭제"
    _item(reference,route,edit_control,"CLICK")
    _item(reference,route,delete_control,"READ")
    if (_one_visible(page,edit_control).inner_text().strip()!="수정"
            or _one_visible(page,delete_control).inner_text().strip()!="삭제"):
        raise WritePlanRejected("reference_operation_ambiguous")
    if page.url!=target:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return MuleDetailDOM(target,values[TITLE],values[BODY],values[CATEGORY],
                         edit_control,delete_control)


def inspect_mule_form_dom(page,reference,purpose,*,target=None,owner_evidence=None):
    """Exact native fields plus Save/terms marker; no DOM mutation or submit."""
    if not pinned_mule_observation(reference):
        raise WritePlanRejected("reference_version_mismatch")
    state=read_mule_form(page,reference,purpose,target=target,owner_evidence=owner_evidence)
    route=CREATE_PAGE if purpose is Purpose.CREATE else EDIT_TEMPLATE
    _item(reference,route,"css=#bt-save","CLICK")
    _one_visible(page,"css=#bt-save")
    terms=None
    if purpose is Purpose.CREATE:
        _item(reference,CREATE_PAGE,"css=div.check-box","READ")
        _one_visible(page,"css=div.check-box")
        terms=True
    return MuleFormDOM(state,"css=#bt-save",terms)


def inspect_mule_free_premium_dom(page,reference,post_url):
    """Check same-ID free control only, never click or select paid options."""
    if not pinned_mule_observation(reference) or not exact_lesson_url(post_url):
        raise WritePlanRejected("reference_version_mismatch")
    expected=PREMIUM_TEMPLATE.replace("{postId}",post_identity(post_url)[1])
    if page.url!=expected:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    _one_visible(page,LOGIN_MARKER)
    _item(reference,PREMIUM_TEMPLATE,FREE_CONTROL,"CLICK")
    if _one_visible(page,FREE_CONTROL).inner_text().strip()!=FREE_CONTROL.split("=",1)[1]:
        raise WritePlanRejected("reference_operation_ambiguous")
    # This is a candidate control, not proof that a new post was created.
    return FREE_CONTROL


@dataclass(frozen=True)
class MuleDOMComparison:
    scalar_match: bool
    exact_owned_id_set_match: bool
    missing: tuple[str, ...]
    point_match: bool | None = None
    external_effect_confirmed: bool = field(default=False,init=False)
    retry_allowed: bool = field(default=False,init=False)


def compare_mule_native_dom(plan,after_owned,*,target_url=None,after_form=None,before_points=None,after_points=None):
    """Compare DOM facts only; a match never means independent W03 proof.

    No writer currently records trusted wire/ledger evidence for V4. Absence
    after a partial or empty/unconfirmed own-list cannot prove deletion.
    """
    if not isinstance(plan,MuleNativePlan) or not isinstance(after_owned,MuleOwnedDOM):
        raise WritePlanRejected("approved_input_invalid")
    issues=[]
    target=target_url or plan.target_url
    before=set(plan.owned_before)
    after={url for url,_ in after_owned.posts}
    if not exact_lesson_url(target) or (plan.target_url is not None and target!=plan.target_url):
        issues.append("EXACT_TARGET_ID_UNVERIFIED")
    expected=before | {target} if plan.purpose is Purpose.CREATE else before-{target} if plan.purpose is Purpose.DELETE else before
    ids_match=(not issues and after_owned.total_nonempty_rows_verified and after==expected
               and len(after)==len(after_owned.posts)
               and (target not in before if plan.purpose is Purpose.CREATE else target in before))
    if not ids_match:
        issues.append("EXACT_OWNED_ID_SET_UNVERIFIED")
    if plan.purpose is Purpose.DELETE:
        match=after_form is None
    else:
        match=(isinstance(after_form,MuleFormState) and after_form.purpose is Purpose.UPDATE
               and after_form.target_url==target and exact_lesson_url(target)
               and after_form.page_url==EDIT_TEMPLATE.replace("{postId}",post_identity(target)[1])
               and tuple(sorted(after_form.values))==plan.expected_scalars)
    if not match:
        issues.append("NATIVE_SCALAR_MISMATCH")
    point_match=None
    if plan.reference_pin in {V5_OBSERVATION_PIN,V6_OBSERVATION_PIN,V7_OBSERVATION_PIN,V8_OBSERVATION_PIN,V9_OBSERVATION_PIN}:
        point_match=compare_mule_point_delta(plan,before_points,after_points)
        if not point_match:
            issues.append("NATIVE_POINT_DELTA_UNVERIFIED")
    return MuleDOMComparison(match,ids_match,tuple(issues)+plan.blockers,point_match)


POINT_PAGE = ORIGIN + "/mymule/profile"
BALANCE_LOCATOR = 'css=div.mymule-box > table.small-table:has(th:text-is("항목")):has(td:text-is("포인트"))'
LEDGER_LOCATOR = 'css=div.mymule-box > table.small-table:has(th:text-is("적립/차감")):has(th:text-is("등록일"))'
POINT_CREATE_REASON = "새로운 글 작성"
POINT_DELETE_REASON = "기존글 삭제"


@dataclass(frozen=True)
class MulePointEntry:
    delta: int
    reason: str
    minute: datetime


@dataclass(frozen=True)
class MulePointsDOM:
    accumulated: int
    available: int
    row_count: int
    newest: tuple[MulePointEntry, ...]
    # Current rendered DOM alone is not independent authenticated wire proof.
    independent_read_verified: bool = field(default=False, init=False)


def _point_number(value):
    if not isinstance(value,str) or not re.fullmatch(r"(?:0|[1-9]\d{0,2}(?:,\d{3})*|[1-9]\d*)",value):
        raise WritePlanRejected("reference_result_readback_missing")
    n=int(value.replace(",",""))
    if n>10**12:
        raise WritePlanRejected("reference_result_readback_missing")
    return n


def inspect_mule_points_dom(page,reference):
    """Observe the two tables on the already-open owner profile, no navigation.

    The live UI displays at most 100 entries and the apparent row number can
    be just a display ordinal. Retain only three recent events in memory;
    neither row number nor point totals authorize a write or identify its post.
    """
    if not pinned_mule_points(reference) or page.url!=POINT_PAGE:
        raise WritePlanRejected("reference_version_mismatch")
    _one_visible(page,LOGIN_MARKER)
    _item(reference,POINT_PAGE,BALANCE_LOCATOR,"READ")
    ledger_actions=[a.get("property") for p in reference["pages"] if p["page_url"]==POINT_PAGE
        for i in p["items"] if i["locator"].get("fixed")==LEDGER_LOCATOR
        for a in i["actions"] if a["type"]=="READ"]
    if sorted(ledger_actions)!=["count","text"]:
        raise WritePlanRejected("reference_operation_missing")
    balance=_one_visible(page,BALANCE_LOCATOR)
    ledger=_one_visible(page,LEDGER_LOCATOR)
    def header(table):
        return tuple(c.inner_text().strip() for c in table.locator("tr").first.locator("th").all())
    if header(balance)!=("항목","정보","") or header(ledger)!=("번호","적립/차감","포인트","메세지","등록일"):
        raise WritePlanRejected("reference_result_readback_missing")
    balance_rows=[]
    for row in balance.locator("tr").all():
        cells=row.locator("td")
        if cells.count() and cells.first.inner_text().strip()=="포인트":
            balance_rows.append(cells)
    if len(balance_rows)!=1 or balance_rows[0].count()!=2:
        raise WritePlanRejected("reference_result_readback_missing")
    match=re.fullmatch(r"누적: ([0-9,]+)P \(가용: ([0-9,]+)P\)",balance_rows[0].nth(1).inner_text().strip())
    if not match:
        raise WritePlanRejected("reference_result_readback_missing")
    accumulated,available=map(_point_number,match.groups())
    rows=ledger.locator("tr").all()[1:]
    if not 1<=len(rows)<=100:
        raise WritePlanRejected("reference_result_readback_missing")
    newest=[]
    for row in rows[:3]:
        cells=row.locator("td")
        if cells.count()!=5 or not row.is_visible():
            raise WritePlanRejected("reference_result_readback_missing")
        values=[c.inner_text().strip() for c in cells.all()]
        _,kind,amount,reason,at=values
        amount_match=re.fullmatch(r"(-?)([0-9,]+)P",amount)
        if (not amount_match or kind not in ("적립","차감")
                or (kind=="차감") != bool(amount_match[1]) or not reason or len(reason)>100):
            raise WritePlanRejected("reference_result_readback_missing")
        delta=_point_number(amount_match[2])*(-1 if amount_match[1] else 1)
        try:
            minute=datetime.strptime(at,"%Y-%m-%d %H:%M")
        except ValueError as exc:
            raise WritePlanRejected("reference_result_readback_missing") from exc
        if minute.strftime("%Y-%m-%d %H:%M")!=at or delta==0:
            raise WritePlanRejected("reference_result_readback_missing")
        newest.append(MulePointEntry(delta,reason,minute))
    if (any(a.minute<b.minute for a,b in zip(newest,newest[1:])) or page.url!=POINT_PAGE):
        raise WritePlanRejected("reference_result_readback_missing")
    return MulePointsDOM(accumulated,available,len(rows),tuple(newest))


def compare_mule_point_delta(plan,before,after):
    """Compare visible point facts without claiming payment or external effect.

    Creation credits both totals; deletion reduces available points only,
    as observed on the native UI. Update changes neither. A single new
    ledger message and retained prior prefix are required, otherwise hold.
    """
    if (not isinstance(plan,MuleNativePlan) or not isinstance(before,MulePointsDOM)
            or not isinstance(after,MulePointsDOM) or not before.newest or not after.newest
            or any(type(v) is not int or v<0 for v in (before.available,after.available,before.accumulated,after.accumulated))):
        return False
    delta=plan.expected_point_delta
    if type(delta) is not int or after.available-before.available!=delta:
        return False
    if plan.purpose is Purpose.UPDATE:
        return delta==0 and before==after
    if plan.purpose not in (Purpose.CREATE,Purpose.DELETE):
        return False
    if after.accumulated-before.accumulated!=(delta if plan.purpose is Purpose.CREATE else 0):
        return False
    reason=POINT_CREATE_REASON if plan.purpose is Purpose.CREATE else POINT_DELETE_REASON
    entry=after.newest[0]
    if (entry.delta!=delta or entry.reason!=reason or entry.minute<before.newest[0].minute
            or entry==before.newest[0] or after.row_count!=min(100,before.row_count+1)):
        return False
    return after.newest==(entry,*before.newest)[:min(3,after.row_count)]
