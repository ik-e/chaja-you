"""Offline Mule reference assessment and manual scalar reverse preview.

This is deliberately not an ImportProjector: the board does not represent
canonical packages, unit or location semantics. No operation is admitted.
"""
from dataclasses import dataclass, field
from typing import Any

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CREATE_PAGE, EDIT_TEMPLATE, LOCATORS, PRICE, REGION, TITLE, WEBSITE,
    MuleFormState, _form_actions, _validated_value,
)
from app.adapters.browser.mule_read import ORIGIN, OWN, exact_lesson_url, post_identity
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.operations.safety import UnsafePayload, assert_safe_payload


@dataclass(frozen=True)
class MuleWorkflowEvidence:
    operation: Purpose
    reference_path: tuple[str, ...]
    disposition: str
    # Paths are historical reference facts only. It is an explicit invariant
    # that this assessment never grants access or execution.
    external_execution_admitted: bool = field(default=False, init=False)


@dataclass(frozen=True)
class MuleManualScalarPreview:
    target_url: str
    content: dict[str, Any]       # title and displayed text only
    unprojected_native_fields: tuple[tuple[str, str | int | None], ...]
    limitations: tuple[str, ...]
    automated_import_admitted: bool = field(default=False, init=False)


def _action(reference, page_url, locator, action_type):
    matches = [a for p in reference["pages"] if p["page_url"] == page_url
               for i in p["items"] if i["locator"].get("fixed") == locator
               for a in i.get("actions", []) if a.get("type") == action_type]
    if len(matches) != 1:
        raise WritePlanRejected("reference_operation_missing")
    return matches[0]


def inspect_mule_workflows(reference):
    """Inventory only paths actually present in the exact immutable V2 seed."""
    _form_actions(reference)  # full, exact pin verification rather than guessed path
    listing = ORIGIN + "/bbs/info/lesson"
    detail = ORIGIN + "/bbs/info/lesson?v=v&idx={postId}"
    premium = ORIGIN + "/premium/lesson/{postId}"
    create = _action(reference, CREATE_PAGE, "css=#bt-save", "CLICK")
    edit = _action(reference, detail, "text=\uc218\uc815", "CLICK")
    delete_prompt = _action(reference, detail, "text=\uc0ad\uc81c", "CLICK")
    delete = _action(reference, detail, "dialog=confirm", "CLICK")
    free = _action(reference, premium, "text=\uc720\ub8cc\uc11c\ube44\uc2a4 \uc774\uc6a9\uc548\ud568", "CLICK")
    if (create.get("effect", {}).get("operation") != "CREATE" or create.get("to") != premium
            or free.get("to") != detail or edit.get("to") != EDIT_TEMPLATE
            or delete.get("effect", {}).get("operation") != "DELETE" or delete.get("to") != listing
            or not any(c.get("target", {}).get("locator") == "dialog=confirm"
                       for c in delete_prompt.get("changes", []))
            or any(a.get("effect", {}).get("operation") == "UPDATE"
                   for p in reference["pages"] for i in p["items"] for a in i.get("actions", []))):
        raise WritePlanRejected("reference_operation_missing")
    return (
        MuleWorkflowEvidence(Purpose.READ, (OWN, detail), "LOCAL_READ_CODE_ONLY_NO_CONSENT"),
        MuleWorkflowEvidence(Purpose.CREATE, (listing, CREATE_PAGE, premium, detail),
                             "HISTORICAL_PUBLIC_EFFECT_NO_CURRENT_WIRE_OR_CONSENT"),
        MuleWorkflowEvidence(Purpose.UPDATE, (detail, EDIT_TEMPLATE),
                             "OWN_EDIT_FORM_OBSERVED_SAVE_EFFECT_UNVERIFIED"),
        MuleWorkflowEvidence(Purpose.DELETE, (detail, "dialog=confirm", listing),
                             "HISTORICAL_DELETE_EFFECT_POINT_COST_UNVERIFIED"),
        MuleWorkflowEvidence(Purpose.IMPORT, (), "FREE_FORM_REVERSE_CONVERSION_EXCLUDED"),
    )


def preview_mule_scalar_reverse(state, reference):
    """Manual candidate only: a pinned, owned edit-form scalar readback.

    This never parses body into packages, infers category/region/location or
    assigns a price unit. Native facts are retained outside canonical content.
    It is not an I01 mapping, and creating a lesson from it requires separate
    manual confirmation rather than a supported automatic import.
    """
    actions = _form_actions(reference)
    if (not isinstance(state, MuleFormState) or state.purpose is not Purpose.UPDATE
            or not exact_lesson_url(state.target_url)
            or state.page_url != EDIT_TEMPLATE.replace("{postId}", post_identity(state.target_url)[1])):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    values = dict(state.values)
    if set(values) != set(LOCATORS) or len(values) != len(state.values):
        raise WritePlanRejected("approved_input_reference_mismatch")
    for key, value in values.items():
        if value not in ("", None):
            _validated_value(key, value, actions[key])
    title, text = values[TITLE], values[BODY]
    if not isinstance(title, str) or not title.strip():
        raise WritePlanRejected("approved_input_invalid")
    content = {"lesson": {"title": title}}
    if isinstance(text, str) and text.strip():
        content["lesson"]["description"] = text
    # Even a plain-looking body can describe several offerings. No attempt
    # to derive one package, amount unit, frequency, or schedule.
    limitations = [
        "MANUAL_SCALARS_ONLY_AUTOMATIC_IMPORT_UNSUPPORTED",
        "CATEGORY_NATIVE_LABEL_NOT_CANONICAL_SUBJECT",
        "REGION_NATIVE_NOT_SCHEDULE_LOCATION",
        "DISPLAY_PRICE_UNIT_AND_SCOPE_UNKNOWN",
        "HOMEPAGE_NATIVE_NOT_GLOBAL_PROFILE_LINK",
        "BODY_STRUCTURE_AND_MEDIA_NOT_RECOVERABLE",
    ]
    if state.body_has_elements:
        limitations.append("RICH_BODY_RENDERED_TEXT_ONLY")
    try:
        CONTRACT.validate_component("Content", content)
        assert_safe_payload(content)
        native = {k: values[k] for k in (CATEGORY, REGION, PRICE, WEBSITE)}
        assert_safe_payload(native)
    except (ContractViolation, UnsafePayload) as exc:
        raise WritePlanRejected("approved_input_invalid") from exc
    return MuleManualScalarPreview(state.target_url, content, tuple(sorted(native.items())), tuple(limitations))
