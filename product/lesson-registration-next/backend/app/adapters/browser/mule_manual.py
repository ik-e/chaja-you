"""Offline manual Mule handoff, comparison and receipt assessment.

The inputs are user-attested native observations, not browser/wire evidence.
There is deliberately no browser, HTTP, persistence or product admission API.
A matching receipt is a manual QA record, never W03 external-effect proof.
"""
from dataclasses import dataclass, field

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CORE, CREATE_PAGE, EDIT_TEMPLATE, LOCATORS, PRICE, REGION,
    TITLE, WEBSITE, MuleFormState, _form_actions, _validated_value,
    UNSPECIFIED_REGION,
)
from app.adapters.browser.mule_read import exact_lesson_url, post_identity
from app.adapters.browser.mule_observation import preview_mule_scalar_reverse
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import Purpose
from app.services.operations.safety import UnsafePayload, assert_safe_payload

FREE_PREMIUM_LABEL = "유료서비스 이용안함"
UPDATE_ALERT = "수정되었습니다."
DELETE_ALERT = "삭제되었습니다."
NEW_POST_CREDIT = 100
DELETE_BASE_DEBIT = 100
DELETE_RECOMMENDATION_DEBIT = 50


@dataclass(frozen=True)
class ManualMulePlan:
    purpose: Purpose
    target_url: str | None
    before_owner_urls: tuple[str, ...]
    expected_values: tuple[tuple[str, str | int | None], ...]
    changes: tuple[tuple[str, str | int | None, str | int | None], ...]
    requires_native_terms: bool
    point_delta: int
    free_premium_only: bool
    unsupported_inputs: tuple[str, ...]
    recommendations: int | None = None
    # This handoff is not an API approval or external action admission.
    automation_admitted: bool = field(default=False, init=False)


@dataclass(frozen=True)
class NativeOwnerList:
    """Human-reviewed complete own-list snapshot, exact canonical URLs only."""
    urls: tuple[str, ...]
    complete: bool
    fresh: bool


@dataclass(frozen=True)
class ManualReceipt:
    """User-supplied facts gathered independently after a manual action."""
    target_url: str
    owner_list: NativeOwnerList
    after_form: MuleFormState | None
    submitted_once: bool
    # Explicit user confirmation of this exact manual action.
    user_confirmed_action: bool = False
    terms_assented_by_user: bool | None = None
    premium_choice: str | None = None
    premium_return_url: str | None = None
    paid_or_premium_activated: bool = False
    alert: str | None = None
    ledger_delta: int | None = None
    usable_before: int | None = None
    usable_after: int | None = None
    delete_confirmation_delta: int | None = None
    user_approved_delete_delta: int | None = None
    recommendations_at_delete: int | None = None
    # Not asserted merely because text matches; media/HTML may have changed.
    all_unedited_native_fields_reviewed: bool = False


@dataclass(frozen=True)
class ManualReceiptAssessment:
    status: str       # MATCHED_MANUAL_SCALARS / UNKNOWN
    reasons: tuple[str, ...]
    target_url: str | None
    # No receipt or unknown state grants execution or a retry.
    retry_allowed: bool = field(default=False, init=False)
    external_effect_confirmed: bool = field(default=False, init=False)
    automatic_import_allowed: bool = field(default=False, init=False)


def _valid_state(state, reference, purpose):
    actions = _form_actions(reference)
    if not isinstance(state, MuleFormState) or state.purpose is not purpose:
        raise WritePlanRejected("approved_input_invalid")
    values = dict(state.values)
    if len(values) != len(state.values) or set(values) != set(LOCATORS):
        raise WritePlanRejected("approved_input_invalid")
    if purpose is Purpose.CREATE:
        if (state.page_url != CREATE_PAGE or state.target_url is not None
                or state.body_has_elements or values != {
                    CATEGORY: "", REGION: UNSPECIFIED_REGION, TITLE: "", BODY: "",
                    PRICE: None, WEBSITE: "",
                }):
            raise WritePlanRejected("approved_input_invalid")
    else:
        if (not isinstance(state.target_url, str) or not exact_lesson_url(state.target_url)
                or state.page_url != EDIT_TEMPLATE.replace("{postId}", post_identity(state.target_url)[1])):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        if any(not isinstance(values[key], str) or not values[key].strip() for key in CORE):
            raise WritePlanRejected("approved_input_invalid")
    for key, value in values.items():
        if value not in ("", None):
            _validated_value(key, value, actions[key])
    return values


def _validate_owner(owner):
    if (not isinstance(owner, NativeOwnerList) or owner.complete is not True
            or owner.fresh is not True or len(set(owner.urls)) != len(owner.urls)
            or any(not isinstance(url, str) or not exact_lesson_url(url) for url in owner.urls)):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")


def inspect_manual_mule_read(reference, owner_list, state):
    """Review human-supplied same-ID READ and expose only a lossy preview."""
    _validate_owner(owner_list)
    _valid_state(state, reference, Purpose.UPDATE)
    if state.target_url not in owner_list.urls:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return preview_mule_scalar_reverse(state, reference)



@dataclass(frozen=True)
class ManualScalarComparison:
    target_url: str
    # Equal only for observed scalar values. Never complete lesson equivalence.
    matches: tuple[str, ...]
    differences: tuple[tuple[str, str | int | None, str | int | None], ...]
    unresolved: tuple[str, ...]
    rich_body_text_only: bool
    complete_equivalence_proved: bool = field(default=False, init=False)


def compare_manual_mule_fields(reference, owner_list, state, conversion_fields):
    """Compare actual latest product conversion and human-reviewed native scalars.

    Only READY mapped controls can be compared; a missing/unconverted native
    field never becomes blank or zero in the result. This is a non-mutating
    review to inform the user's explicit selection of changes.
    """
    _validate_owner(owner_list)
    values = _valid_state(state, reference, Purpose.UPDATE)
    if state.target_url not in owner_list.urls:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    actions = _form_actions(reference)
    matches, differences, uncertain, seen = [], [], [], set()
    for item in conversion_fields:
        if not isinstance(item, dict) or not isinstance(item.get("field_id"), str):
            raise WritePlanRejected("approved_input_invalid")
        key = item["field_id"]
        if key in seen:
            raise WritePlanRejected("approved_input_invalid")
        seen.add(key)
        if key not in LOCATORS or item.get("status") != "READY":
            uncertain.append(key)
            continue
        value = _validated_value(key, item.get("value"), actions[key])
        if type(values[key]) is type(value) and values[key] == value:
            matches.append(key)
        else:
            differences.append((key, values[key], value))
    uncertain.extend(set(LOCATORS) - seen)
    return ManualScalarComparison(state.target_url,tuple(sorted(matches)),tuple(sorted(differences)),
                                  tuple(sorted(uncertain)),state.body_has_elements)

def prepare_manual_mule(reference, purpose, baseline, *, conversion_fields=(),
                        explicit_values=None, owner_list=None, recommendations=None):
    """Generate a native-field handoff from the actual product preview.

    READY fields can be used; unresolved optional fields remain explicitly
    unresolved, never guessed. An explicit value may fill only one of the
    six reviewed scalars. For UPDATE the caller chooses changed fields
    explicitly; the latest conversion is not automatically overlaid.
    """
    _form_actions(reference)
    if purpose not in {Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE}:
        raise WritePlanRejected("purpose_not_writable")
    if not isinstance(explicit_values, (dict, type(None))):
        raise WritePlanRejected("approved_input_invalid")
    explicit = dict(explicit_values or {})
    values = _valid_state(baseline, reference, Purpose.CREATE if purpose is Purpose.CREATE else Purpose.UPDATE)
    if owner_list is None:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    _validate_owner(owner_list)
    if purpose != Purpose.CREATE and baseline.target_url not in owner_list.urls:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    if purpose is Purpose.DELETE:
        if (explicit or conversion_fields or type(recommendations) is not int or recommendations < 0):
            raise WritePlanRejected("approved_input_invalid")
        return ManualMulePlan(purpose, baseline.target_url, tuple(sorted(owner_list.urls)), tuple(sorted(values.items())), (),
                              False, -(DELETE_BASE_DEBIT + DELETE_RECOMMENDATION_DEBIT * recommendations),
                              False, (), recommendations)

    actions = _form_actions(reference)
    conversion = {}
    unresolved = set()
    seen = set()
    for item in conversion_fields:
        if not isinstance(item, dict) or not isinstance(item.get("field_id"), str):
            raise WritePlanRejected("approved_input_invalid")
        key = item["field_id"]
        if key in seen:
            raise WritePlanRejected("approved_input_invalid")
        seen.add(key)
        if key not in LOCATORS or item.get("status") != "READY":
            unresolved.add(key)
        elif purpose is Purpose.CREATE:
            conversion[key] = _validated_value(key, item.get("value"), actions[key])
    if any(k not in LOCATORS for k in explicit):
        raise WritePlanRejected("approved_input_reference_mismatch")
    for key, value in explicit.items():
        if purpose is Purpose.UPDATE and key == BODY and baseline.body_has_elements:
            raise WritePlanRejected("approved_input_invalid")
        conversion[key] = _validated_value(key, value, actions[key])
        unresolved.discard(key)
    if purpose is Purpose.CREATE and not CORE <= set(conversion):
        raise WritePlanRejected("required_create_input_missing")
    changes = tuple(sorted((k, values[k], value) for k, value in conversion.items() if values[k] != value))
    if not changes:
        raise WritePlanRejected("approved_input_invalid")
    values.update(conversion)
    try:
        assert_safe_payload(values)
    except UnsafePayload as exc:
        raise WritePlanRejected("approved_input_invalid") from exc
    return ManualMulePlan(purpose, baseline.target_url, tuple(sorted(owner_list.urls)), tuple(sorted(values.items())), changes,
                          purpose is Purpose.CREATE, NEW_POST_CREDIT if purpose is Purpose.CREATE else 0,
                          purpose is Purpose.CREATE, tuple(sorted(unresolved)))


def assess_manual_receipt(reference, plan, before_owner, receipt):
    """Strict comparison of reported manual evidence; no platform effect claim."""
    _form_actions(reference)
    if not isinstance(plan, ManualMulePlan) or not isinstance(receipt, ManualReceipt):
        raise WritePlanRejected("approved_input_invalid")
    if receipt.submitted_once is not True:
        # The evidence cannot distinguish no action from an incomplete/multiple
        # attempt, so never authorize a second submission.
        return ManualReceiptAssessment("UNKNOWN", ("SINGLE_ATTEMPT_NOT_PROVED",), plan.target_url)
    reasons = []
    if receipt.user_confirmed_action is not True:
        reasons.append("EXACT_USER_ACTION_CONFIRMATION_NOT_PROVED")
    try:
        _validate_owner(before_owner)
        _validate_owner(receipt.owner_list)
    except WritePlanRejected:
        return ManualReceiptAssessment("UNKNOWN", ("FRESH_COMPLETE_OWNER_LIST_REQUIRED",), plan.target_url)
    target = receipt.target_url
    if not isinstance(target, str) or not exact_lesson_url(target) or (plan.target_url is not None and plan.target_url != target):
        return ManualReceiptAssessment("UNKNOWN", ("EXACT_TARGET_ID_MISMATCH",), plan.target_url)
    before, after = set(before_owner.urls), set(receipt.owner_list.urls)
    if tuple(sorted(before)) != plan.before_owner_urls:
        reasons.append("BEFORE_OWNER_LIST_NOT_BOUND_TO_PLAN")
    if receipt.paid_or_premium_activated is not False:
        reasons.append("PAID_BRANCH_NOT_AUTHORIZED")
    if plan.purpose is Purpose.CREATE:
        if target in before or after != before | {target}:
            reasons.append("EXACT_NEW_OWNER_ID_NOT_PROVED")
        if receipt.terms_assented_by_user is not True:
            reasons.append("NATIVE_TERMS_ASSENT_NOT_PROVED")
        if receipt.premium_choice != FREE_PREMIUM_LABEL or receipt.premium_return_url != target:
            reasons.append("FREE_SAME_ID_RETURN_NOT_PROVED")
    elif plan.purpose is Purpose.UPDATE:
        if target not in before or after != before:
            reasons.append("SAME_OWNER_ID_NOT_PROVED")
        if receipt.alert != UPDATE_ALERT:
            reasons.append("UPDATE_ALERT_NOT_PROVED")
        if receipt.premium_choice is not None or receipt.premium_return_url is not None:
            reasons.append("UNEXPECTED_PREMIUM_BRANCH")
        if receipt.all_unedited_native_fields_reviewed is not True:
            reasons.append("UNEDITED_NATIVE_FIELDS_NOT_REVIEWED")
    elif plan.purpose is Purpose.DELETE:
        if target not in before or after != before - {target}:
            reasons.append("EXACT_OWNER_ID_ABSENCE_NOT_PROVED")
        if receipt.alert != DELETE_ALERT:
            reasons.append("DELETE_ALERT_NOT_PROVED")
        if (type(receipt.recommendations_at_delete) is not int
                or receipt.recommendations_at_delete != plan.recommendations
                or type(receipt.delete_confirmation_delta) is not int
                or receipt.delete_confirmation_delta != plan.point_delta
                or type(receipt.user_approved_delete_delta) is not int
                or receipt.user_approved_delete_delta != plan.point_delta):
            reasons.append("DELETE_CURRENT_POINT_COST_NOT_PROVED")
        if receipt.after_form is not None:
            reasons.append("DELETED_FORM_STILL_REPORTED")
        if receipt.premium_choice is not None or receipt.premium_return_url is not None:
            reasons.append("UNEXPECTED_PREMIUM_BRANCH")
    else:
        raise WritePlanRejected("purpose_not_writable")
    if plan.purpose is not Purpose.DELETE:
        try:
            observed = _valid_state(receipt.after_form, reference, Purpose.UPDATE)
            if receipt.after_form.target_url != target or tuple(sorted(observed.items())) != plan.expected_values:
                reasons.append("DIRECT_NATIVE_SCALAR_MISMATCH")
        except WritePlanRejected:
            reasons.append("SAME_ID_NATIVE_FORM_NOT_PROVED")
    if (type(receipt.ledger_delta) is not int or receipt.ledger_delta != plan.point_delta
            or type(receipt.usable_before) is not int or type(receipt.usable_after) is not int
            or min(receipt.usable_before, receipt.usable_after) < 0
            or receipt.usable_after - receipt.usable_before != plan.point_delta):
        reasons.append("INDEPENDENT_USABLE_POINT_DELTA_NOT_PROVED")
    return ManualReceiptAssessment("UNKNOWN" if reasons else "MATCHED_MANUAL_SCALARS",
                                   tuple(reasons), target)
