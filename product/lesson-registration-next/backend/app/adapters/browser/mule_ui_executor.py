"""Mule V7/V8 owner-scoped W03 UI staging, with production admission closed.

The candidate operates only through exact visible native controls. It never
constructs/replays a native request or selects paid options. CREATE/DELETE
fixture stages use explicit synthetic approval facts. A future worker must
supply the independently verified, claim-bound
owner context and native request boundary before this path can be activated.

Current admission is intentionally hard closed at the ordinary writer dispatch.
The isolated browser harness exercises stage/click/readback without network.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone

from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.mule_candidate import prepare_mule_v6_candidate
from app.adapters.browser.mule_form import (
    TITLE, LOCATORS, _one_visible, pinned_mule_wire_observation, read_mule_form,
)
from app.adapters.browser.mule_native_contract import (
    MuleNativePlan, reject_unadmitted_mule,
)
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import AttemptEvidence, EffectState, WriteCommand, WriteFailureStage
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest


SAVE_CONTROL = "css=#bt-save"

def _pinned_native_ui(reference):
    return pinned_mule_wire_observation(reference) and reference["version"] in (7, 8, 9)


def execute_mule_owned_ui(command, reference):
    """W03 adapter entrypoint; no Mule production activation or browser creation.

    Merely selecting an owned target, setting a QA flag or changing JSON policy
    cannot convert historical observations into authority. This is also the
    single early boundary for stale V2/V6 and unknown reference versions.
    """
    return reject_unadmitted_mule(command, reference)


@dataclass
class MuleTitleUIStage:
    """A single stage owns its exact browser page and approved command.

    No persisted data, cookies, media or raw native DTO enter this object.
    A staged candidate may not be replayed after the click was initiated.
    The UI runner is used only by isolated test harnesses until runtime
    admission and the native request boundary exist.
    """
    page: object
    command: WriteCommand
    plan: MuleNativePlan
    reference_pin: str
    baseline: object
    _consumed: bool = field(default=False, init=False, repr=False)


def _title_candidate(page, command, reference, owner_context, now):
    if (not _pinned_native_ui(reference) or not isinstance(command, WriteCommand)
            or command.purpose is not Purpose.UPDATE or len(command.inputs) != 1
            or not isinstance(command.inputs[0], dict) or command.inputs[0].get("field_id") != TITLE):
        raise WritePlanRejected("purpose_not_writable")
    baseline = read_mule_form(page, reference, Purpose.UPDATE, target=command.target,
                              owner_evidence=owner_context.evidence)
    plan = prepare_mule_v6_candidate(command, reference, baseline, owner_context, now=now)
    if len(plan.changes) != 1 or plan.changes[0][0] != TITLE:
        raise WritePlanRejected("approved_input_invalid")
    # Save must already be a unique native control on this exact page.
    _one_visible(page, SAVE_CONTROL)
    return baseline, plan


def _stage_title_in_isolated_browser(page, command, reference, owner_context, *, now=None):
    """Internal UI staging implementation exercised with a deny-all fixture.

    A production caller must not invoke this directly: dispatch above has no
    grant. The test context blocks every network request, including input
    event autosaves. No generic arbitrary locator or scripted app state.
    """
    now = now or datetime.now(timezone.utc)
    baseline, plan = _title_candidate(page, command, reference, owner_context, now)
    _, before, after = plan.changes[0]
    title = _one_visible(page, LOCATORS[TITLE])
    if title.input_value() != before:
        raise WritePlanRejected("precondition_failed")
    title.fill(after)
    current = read_mule_form(page, reference, Purpose.UPDATE, target=command.target,
                             owner_evidence=owner_context.evidence)
    if (current.values != plan.expected_scalars or current.page_url != baseline.page_url
            or current.target_url != baseline.target_url
            or current.body_has_elements != baseline.body_has_elements):
        raise WritePlanRejected("precondition_failed")
    return MuleTitleUIStage(page, command, plan, canonical_digest(reference), baseline)


def _click_title_save_in_isolated_browser(stage, command, reference, owner_context, *, now=None):
    """One approved browser-originated Save click, never a replay.

    This is the existing W03 output shape for an unproven isolated receipt.
    Even if the fixture click succeeds, it cannot prove external effect.
    """
    now = now or datetime.now(timezone.utc)
    claim = command.claim_record_id
    if not isinstance(stage, MuleTitleUIStage) or stage._consumed:
        return AttemptEvidence(EffectState.UNKNOWN, claim, reason_code="save_unconfirmed",
                               failure_stage=WriteFailureStage.SAVE)
    try:
        if (stage.command != command or stage.reference_pin != canonical_digest(reference)
                or not _pinned_native_ui(reference)
                or stage.plan != prepare_mule_v6_candidate(
                    command, reference, stage.baseline, owner_context, now=now)):
            raise WritePlanRejected("approved_effect_mismatch")
        current = read_mule_form(stage.page, reference, Purpose.UPDATE, target=command.target,
                                 owner_evidence=owner_context.evidence)
        if (current.values != stage.plan.expected_scalars
                or current.body_has_elements != stage.baseline.body_has_elements
                or current.page_url != stage.baseline.page_url or current.target_url != stage.baseline.target_url):
            raise WritePlanRejected("precondition_failed")
        save = _one_visible(stage.page, SAVE_CONTROL)
    except (WritePlanRejected, PlaywrightError, ValueError, TypeError):
        return AttemptEvidence(EffectState.NOT_REACHED, claim, reason_code="precondition_failed",
                               failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
    # Mark before click, including errors: the UI may already have sent a
    # browser request before navigation/response fails. Never click again.
    stage._consumed = True
    try:
        save.click()
    except PlaywrightError:
        return AttemptEvidence(EffectState.UNKNOWN, claim, reason_code="response_lost",
                               failure_stage=WriteFailureStage.SAVE)
    return AttemptEvidence(EffectState.UNKNOWN, claim, reason_code="save_unconfirmed",
                           failure_stage=WriteFailureStage.SAVE)


@dataclass
class MuleTitleRequestBoundary:
    """One browser-originated request decision; never forwards any traffic.

    The current full native DTO and owner identity are supplied transiently
    by the separately verified account session, never from the lesson or
    untrusted page script. This candidate enforces native request shape,
    approved title delta, exact edit-frame scope and no redirects or retries.
    A production route would still need reviewed permission before using it.
    """
    stage: MuleTitleUIStage
    owner_id: str = field(repr=False)
    baseline_bbs: dict = field(repr=False)
    _seen: bool = field(default=False, init=False, repr=False)

    def accept(self, request, reference):
        from app.adapters.browser.mule_form import CATEGORY, PRICE
        from app.adapters.browser.mule_wire_contract import review_mule_wire
        if self._seen or not isinstance(self.stage,MuleTitleUIStage) or not self.stage._consumed:
            return False
        if not _pinned_native_ui(reference) or self.stage.reference_pin != canonical_digest(reference):
            return False
        # One attempted write only (even a mismatch closes the candidate).
        self._seen = True
        try:
            page = self.stage.page
            if (request.method != "POST" or request.resource_type not in {"fetch","xhr"}
                    or request.redirected_from is not None or request.is_navigation_request()
                    or request.frame is not page.main_frame or request.frame.page is not page
                    or request.frame.url != self.stage.baseline.page_url
                    or page.url != self.stage.baseline.page_url):
                return False
            values = dict(self.stage.baseline.values)
            baseline = self.baseline_bbs
            if (not isinstance(baseline,dict) or baseline.get("title") != values[TITLE]
                    or baseline.get("category") != values[CATEGORY]
                    or type(baseline.get("price")) is not type(values[PRICE])
                    or baseline.get("price") != values[PRICE]):
                return False
            # Use only the request-match portion of the native wire verifier.
            # status=None deliberately supplies no response or effect evidence.
            result = review_mule_wire(reference,self.stage.plan,method=request.method,url=request.url,
                request_json=request.post_data,status=None,response_json=None,
                owner_id=self.owner_id,baseline_bbs=baseline)
            return result.request_match
        except (AttributeError, PlaywrightError, TypeError, ValueError):
            return False


@dataclass(frozen=True)
class MuleExplicitFixtureApproval:
    """Synthetic stand-in for a future user-approved, claim-bound native fact.

    Neither ordinary delegated-work consent nor a QA flag sets these facts.
    Checked state and point agreement must be independently observed. This
    type is not connected to a real user acknowledgement or production route.
    """
    claim_record_id: int
    work_record_id: int
    account_id: int
    platform_id: int
    reference_pin: str
    purpose: Purpose
    target_url: str | None
    terms_confirmed: bool = False
    native_terms_checked: bool = False
    point_delta: int | None = None
    confirm_message: str | None = None


def _match_fixture_approval(approval,command,reference,plan):
    if (not isinstance(approval,MuleExplicitFixtureApproval)
            or (approval.claim_record_id,approval.work_record_id,approval.account_id,
                approval.platform_id,approval.reference_pin,approval.purpose,approval.target_url) !=
               (command.claim_record_id,command.work_record_id,command.account_id,
                command.target.platform_id,canonical_digest(reference),command.purpose,plan.target_url)):
        raise WritePlanRejected("approved_effect_mismatch")
    if command.purpose is Purpose.CREATE:
        if approval.terms_confirmed is not True or approval.native_terms_checked is not True or approval.point_delta is not None:
            raise WritePlanRejected("precondition_failed")
    elif command.purpose is Purpose.DELETE:
        if (type(approval.point_delta) is not int or approval.point_delta != plan.expected_point_delta
                or not isinstance(approval.confirm_message,str) or not approval.confirm_message.strip()):
            raise WritePlanRejected("precondition_failed")


@dataclass
class MuleCreateDeleteFixtureStage:
    page: object
    command: WriteCommand
    reference_pin: str
    plan: MuleNativePlan
    baseline: object
    approval: MuleExplicitFixtureApproval
    _consumed: bool = field(default=False,init=False)
    _free_consumed: bool = field(default=False,init=False)
    _free_target_url: str | None = field(default=None,init=False)


def _stage_create_in_isolated_browser(page,command,reference,owner_context,approval,*,now=None):
    """Fixture-only native create field staging; no automatic terms action."""
    from app.adapters.browser.mule_form import CATEGORY,REGION,PRICE
    from app.adapters.browser.mule_native_contract import inspect_mule_form_dom
    now=now or datetime.now(timezone.utc)
    if not _pinned_native_ui(reference) or command.purpose is not Purpose.CREATE:
        raise WritePlanRejected("purpose_not_writable")
    form=inspect_mule_form_dom(page,reference,Purpose.CREATE)
    plan=prepare_mule_v6_candidate(command,reference,form.state,owner_context,now=now)
    _match_fixture_approval(approval,command,reference,plan)
    if not form.terms_control_present:
        raise WritePlanRejected("precondition_failed")
    for key,_,value in plan.changes:
        control=_one_visible(page,LOCATORS[key])
        if key in (CATEGORY,REGION):
            control.select_option(value)
        else:
            control.fill(str(value) if key == PRICE else value)
    after=read_mule_form(page,reference,Purpose.CREATE)
    if after.values!=plan.expected_scalars or after.body_has_elements:
        raise WritePlanRejected("precondition_failed")
    return MuleCreateDeleteFixtureStage(page,command,canonical_digest(reference),plan,form.state,approval)


def _click_create_in_isolated_browser(stage,command,reference,owner_context,approval,*,now=None):
    now=now or datetime.now(timezone.utc)
    if stage._consumed:
        return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)
    try:
        if stage.command!=command or stage.approval!=approval or not _pinned_native_ui(reference):
            raise WritePlanRejected("approved_effect_mismatch")
        plan=prepare_mule_v6_candidate(command,reference,stage.baseline,owner_context,now=now)
        if plan!=stage.plan:
            raise WritePlanRejected("approved_effect_mismatch")
        _match_fixture_approval(approval,command,reference,plan)
        from app.adapters.browser.mule_native_contract import inspect_mule_form_dom
        current=inspect_mule_form_dom(stage.page,reference,Purpose.CREATE)
        if current.state.values!=plan.expected_scalars or current.state.body_has_elements or not current.terms_control_present:
            raise WritePlanRejected("precondition_failed")
        save=_one_visible(stage.page,SAVE_CONTROL)
    except (WritePlanRejected, PlaywrightError, ValueError, TypeError):
        return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="precondition_failed",failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
    stage._consumed=True
    try:
        save.click()
    except PlaywrightError:
        return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="response_lost",failure_stage=WriteFailureStage.SAVE)
    # V7/V8 CREATE response is still not live-observed. A click is not proof.
    return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)


def _click_free_in_isolated_browser(stage,page,reference,*,synthetic_receipt_url):
    """Fixture-only exact new same-ID premium branch. Never paid selection."""
    from app.adapters.browser.mule_native_contract import inspect_mule_free_premium_dom
    from app.adapters.browser.mule_read import exact_lesson_url
    if (not _pinned_native_ui(reference) or stage.reference_pin!=canonical_digest(reference)
            or stage.command.purpose is not Purpose.CREATE or not stage._consumed or stage._free_consumed
            or page is not stage.page or not exact_lesson_url(synthetic_receipt_url)
            or synthetic_receipt_url in stage.plan.owned_before):
        raise WritePlanRejected("precondition_failed")
    free=inspect_mule_free_premium_dom(page,reference,synthetic_receipt_url)
    stage._free_consumed=True
    stage._free_target_url=synthetic_receipt_url
    _one_visible(page,free).click()
    return AttemptEvidence(EffectState.UNKNOWN,stage.command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)


def _inspect_free_return_in_isolated_browser(stage,page,reference):
    # Same-ID UI return is only candidate evidence; never live effect proof.
    if (not _pinned_native_ui(reference) or stage.reference_pin!=canonical_digest(reference)
            or page is not stage.page or not stage._free_consumed
            or page.url!=stage._free_target_url):
        raise WritePlanRejected("reference_result_readback_missing")
    return AttemptEvidence(EffectState.UNKNOWN,stage.command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)


def _stage_delete_in_isolated_browser(detail_page,edit_page,command,reference,owner_context,approval,*,recommendations,now=None):
    """Fixture-only exact owned native post and explicit approved point debit."""
    from app.adapters.browser.mule_native_contract import inspect_mule_detail_dom
    now=now or datetime.now(timezone.utc)
    if not _pinned_native_ui(reference) or command.purpose is not Purpose.DELETE:
        raise WritePlanRejected("purpose_not_writable")
    baseline=read_mule_form(edit_page,reference,Purpose.UPDATE,target=command.target,owner_evidence=owner_context.evidence)
    plan=prepare_mule_v6_candidate(command,reference,baseline,owner_context,recommendations=recommendations,now=now)
    _match_fixture_approval(approval,command,reference,plan)
    detail=inspect_mule_detail_dom(detail_page,reference,command.target.url,owner_context.owned)
    from app.adapters.browser.mule_form import BODY,CATEGORY
    expected=dict(baseline.values)
    if (detail.title!=expected[TITLE] or detail.body!=expected[BODY] or detail.category!=expected[CATEGORY]):
        raise WritePlanRejected("precondition_failed")
    return MuleCreateDeleteFixtureStage(detail_page,command,canonical_digest(reference),plan,baseline,approval)


def _click_delete_in_isolated_browser(stage,command,reference,owner_context,approval,*,recommendations,now=None):
    now=now or datetime.now(timezone.utc)
    if stage._consumed:
        return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)
    try:
        if stage.command!=command or stage.approval!=approval or not _pinned_native_ui(reference):
            raise WritePlanRejected("approved_effect_mismatch")
        plan=prepare_mule_v6_candidate(command,reference,stage.baseline,owner_context,
                                        recommendations=recommendations,now=now)
        if stage.plan!=plan:
            raise WritePlanRejected("approved_effect_mismatch")
        _match_fixture_approval(approval,command,reference,plan)
        from app.adapters.browser.mule_native_contract import inspect_mule_detail_dom
        from app.adapters.browser.mule_form import BODY,CATEGORY
        detail=inspect_mule_detail_dom(stage.page,reference,command.target.url,owner_context.owned)
        expected=dict(stage.baseline.values)
        if (detail.title,detail.body,detail.category)!=(expected[TITLE],expected[BODY],expected[CATEGORY]):
            raise WritePlanRejected("precondition_failed")
        control=_one_visible(stage.page,detail.delete_control)
    except (WritePlanRejected,PlaywrightError,ValueError,TypeError):
        return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="precondition_failed",failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
    # The fixture can supply an explicitly observed confirmation message; the
    # historical V7/V8 reference has no exact current message/debit fact.
    answered=False
    def dialog_handler(dialog):
        nonlocal answered
        if not answered and dialog.type=="confirm" and dialog.message==approval.confirm_message:
            answered=True
            dialog.accept()
        else:
            dialog.dismiss()
    # Exact approved target only. Mark consumed before any possible effect.
    stage._consumed=True
    try:
        stage.page.on("dialog",dialog_handler)
        try:
            control.click()
        finally:
            stage.page.remove_listener("dialog",dialog_handler)
    except PlaywrightError:
        return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="response_lost",failure_stage=WriteFailureStage.SAVE)
    return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="save_unconfirmed",failure_stage=WriteFailureStage.SAVE)
