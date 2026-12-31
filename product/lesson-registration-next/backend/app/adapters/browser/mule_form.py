"""Read-only Mule native form candidate. No navigation, mutation or effect path.

The observed V2/V4 inputs are a preparation contract, not permission to submit.
Only the six scalars with observed controls are read/prepared here. Exact
address search, contacts, attachments, SoundCloud and terms are not handled.
"""
from dataclasses import dataclass, field
import re
from typing import Any

from app.adapters.browser.mule_read import ORIGIN, LOGIN_MARKER, exact_lesson_url, pinned_reference, post_identity
from app.adapters.browser.reference_profile import to_selector
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import ObservationEvidence, ObservationScope, ObservationStatus, WriteCommand
from app.ports.types import CreateTarget, LinkedDetail, PlatformList, Purpose
from app.services.operations.safety import is_safe_business_url
from app.services.operations.digest import canonical_digest


# Pin of the non-seeded, denied-automation V4 observation candidate. This is
# only for isolated form comparison; the runtime V2 READ pin remains separate.
V4_OBSERVATION_PIN = "2f4704f8a87bbbc1ec5fc1c53e1675a559f329a50cf4448f77239794bd8cfaa1"


def pinned_v4_observation(reference):
    return (isinstance(reference, dict) and reference.get("version")==4
            and reference.get("session_policy",{}).get("automation_permission")=="denied"
            and canonical_digest(reference)==V4_OBSERVATION_PIN)

V5_OBSERVATION_PIN = "79fdff90433bb3dabf97850c22d3cea4c5862d204958aaaf31af71fa0903a2df"


def pinned_v5_observation(reference):
    return (isinstance(reference,dict) and reference.get("version")==5
            and reference.get("session_policy",{}).get("automation_permission")=="denied"
            and canonical_digest(reference)==V5_OBSERVATION_PIN)


V6_OBSERVATION_PIN = "458658e5015969ef188df694ccc7cfed4ce4bb2fa811a06d64eb4091a46704b7"


def pinned_v6_observation(reference):
    return (isinstance(reference,dict) and reference.get("version")==6
            and reference.get("session_policy",{}).get("automation_permission")=="denied"
            and canonical_digest(reference)==V6_OBSERVATION_PIN)


V7_OBSERVATION_PIN = "7c5f271e7e20b796b2d5138f06f45a5f174988d8a38525b2986fc4cce7e3552e"


def pinned_v7_observation(reference):
    return (isinstance(reference, dict) and reference.get("version") == 7
            and reference.get("session_policy", {}).get("automation_permission") == "denied"
            and canonical_digest(reference) == V7_OBSERVATION_PIN)


V8_OBSERVATION_PIN = "25719ae515d8925ccaa530b226228ca43677f4e461252c6602e09eb10924ee40"


def pinned_v8_observation(reference):
    return (isinstance(reference, dict) and reference.get("version") == 8
            and reference.get("session_policy", {}).get("automation_permission") == "denied"
            and canonical_digest(reference) == V8_OBSERVATION_PIN)


V9_OBSERVATION_PIN = "8cfe7442efa627c41235183460a6d3b36371a71a0365c308daa22b8f669cb5d0"


def pinned_v9_observation(reference):
    return (isinstance(reference, dict) and reference.get("version") == 9
            and reference.get("session_policy", {}).get("automation_permission") == "denied"
            and canonical_digest(reference) == V9_OBSERVATION_PIN)


def pinned_owner_qa_observation(reference):
    return pinned_v8_observation(reference) or pinned_v9_observation(reference)


def pinned_mule_wire_observation(reference):
    return (pinned_v6_observation(reference) or pinned_v7_observation(reference)
            or pinned_owner_qa_observation(reference))


def pinned_mule_points(reference):
    return pinned_v5_observation(reference) or pinned_mule_wire_observation(reference)


def pinned_mule_observation(reference):
    return pinned_v4_observation(reference) or pinned_mule_points(reference)


CREATE_PAGE = ORIGIN + "/bbs/info/lesson?v=w"
EDIT_TEMPLATE = ORIGIN + "/bbs/info/lesson?idx={postId}&v=w"
PREFIX = "MULE-P04-F"
CATEGORY, REGION, WEBSITE, PRICE, TITLE, BODY = (PREFIX + n for n in ("01", "02", "04", "07", "10", "11"))
CORE = frozenset({CATEGORY, TITLE, BODY})
LOCATORS = {
    CATEGORY: "css=#input-category",
    REGION: 'xpath=//select[option[normalize-space(.)="\ubb34\uad00"]]',
    WEBSITE: "placeholder=http://\ub97c \ud3ec\ud568\ud55c \uc804\uccb4 \uacbd\ub85c\ub97c \uc785\ub825\ud558\uc138\uc694.",
    PRICE: 'css=input[type="number"][min="0"][step="1000"]',
    TITLE: "css=#input-title",
    BODY: 'css=[contenteditable="true"][role="textbox"]',
}
UNSPECIFIED_REGION = "\ubb34\uad00"


@dataclass(frozen=True)
class MuleFormState:
    page_url: str
    purpose: Purpose
    target_url: str | None
    # Canonical tuples are ordered by field id. They contain only visible
    # scalar values, never cookies, inputs from account/login forms or HTML.
    values: tuple[tuple[str, str | int | None], ...]
    body_has_elements: bool


@dataclass(frozen=True)
class MuleFormCandidate:
    purpose: Purpose
    target_url: str | None
    reference_version: int
    changes: tuple[tuple[str, str | int | None, str | int | None], ...]
    # Always false: no exact current Mule write request/response path, verified
    # terms/points policy, or live external side-effect authorization here.
    external_effect_admitted: bool = field(default=False, init=False)


def _form_actions(reference):
    if not (pinned_reference(reference) or pinned_mule_observation(reference)):
        raise WritePlanRejected("reference_version_mismatch")
    pages = [p for p in reference["pages"] if p["page_url"] == CREATE_PAGE]
    if len(pages) != 1:
        raise WritePlanRejected("reference_pages_missing")
    actions = {}
    for field, selector in LOCATORS.items():
        matches = [
            action for item in pages[0]["items"]
            if item["locator"].get("fixed") == selector
            for action in item.get("actions", [])
            if action.get("type") == "INPUT"
        ]
        if len(matches) != 1:
            raise WritePlanRejected("reference_locator_unresolved")
        actions[field] = matches[0]
    return actions


def _choices(action):
    matches = [
        tuple(option["label"] for option in c["value"]["values"])
        for c in action.get("constraints") or [] if c["kind"] == "value_choices"
    ]
    if len(matches) != 1 or not matches[0] or len(set(matches[0])) != len(matches[0]):
        raise WritePlanRejected("approved_input_reference_mismatch")
    return matches[0]


def _one_visible(page, reference_locator):
    control = page.locator(to_selector(reference_locator))
    if control.count() != 1 or not control.is_visible() or not control.is_enabled():
        raise WritePlanRejected("reference_locator_unresolved")
    return control


def _owner_bound(target, evidence):
    # An arbitrary URL or a public-list match cannot prove identity. Require
    # the existing independent W02 authenticated owner-list observation.
    if (not isinstance(target, LinkedDetail) or not exact_lesson_url(target.url)
            or not isinstance(evidence, ObservationEvidence)
            or not isinstance(evidence.target, PlatformList)
            or evidence.target.platform_id != target.platform_id
            or evidence.scope is not ObservationScope.LIST
            or evidence.status is not ObservationStatus.CONFIRMED
            or evidence.observed_at is None):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    matches = [i for i in evidence.items if isinstance(i, dict) and i.get("url") == target.url]
    if len(matches) != 1:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return EDIT_TEMPLATE.replace("{postId}", post_identity(target.url)[1])


def read_mule_form(page, reference, purpose, *, target=None, owner_evidence=None):
    """Observe an already-open page only. No requests, events or inputs.

    UPDATE accepts the exact observed V2 edit template bound to a unique
    owned listing and rechecks all candidate controls against the live form.
    The historical edit observation does not prove current save behavior.
    """
    actions = _form_actions(reference)
    if purpose is Purpose.CREATE:
        if owner_evidence is not None or target is not None and not isinstance(target, CreateTarget):
            raise WritePlanRejected("approved_input_invalid")
        expected_url, target_url = CREATE_PAGE, None
    elif purpose is Purpose.UPDATE:
        expected_url, target_url = _owner_bound(target, owner_evidence), target.url
    else:
        raise WritePlanRejected("purpose_not_writable")
    if page.url != expected_url:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    _one_visible(page, LOGIN_MARKER)
    values: dict[str, Any] = {}
    body_has_elements = False
    for field, selector in LOCATORS.items():
        control = _one_visible(page, selector)
        if field in {CATEGORY, REGION}:
            options = control.evaluate(
                "el=>el.tagName==='SELECT'&&!el.multiple ? Array.from(el.options, o=>[o.value,o.text.trim()]) : null"
            )
            expected = [[value, value] for value in _choices(actions[field])]
            if field == CATEGORY:
                expected.insert(0, ["", "::\ud544\uc218\uc120\ud0dd::"])
            if options != expected:
                raise WritePlanRejected("approved_input_reference_mismatch")
            values[field] = control.input_value()
        elif field == BODY:
            if not control.evaluate("el=>el.isContentEditable && el.getAttribute('role')==='textbox'"):
                raise WritePlanRejected("approved_input_reference_mismatch")
            values[field] = control.inner_text()
            body_has_elements = bool(control.evaluate("el=>el.children.length"))
        else:
            expected_type = "number" if field == PRICE else "text"
            if control.evaluate("el=>el.tagName==='INPUT' ? el.type : null") != expected_type:
                raise WritePlanRejected("approved_input_reference_mismatch")
            raw = control.input_value()
            if field == PRICE:
                if raw and not re.fullmatch(r"(?:0|[1-9][0-9]{0,15})", raw):
                    raise WritePlanRejected("approved_input_invalid")
                values[field] = int(raw) if raw else None
            else:
                values[field] = raw
    if page.url != expected_url:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    # Use the preparation validator on every nonblank read. Empty fields are
    # preserved in the baseline, never confused with unsupported controls.
    for field, value in values.items():
        if value not in ("", None):
            _validated_value(field, value, actions[field])
    return MuleFormState(expected_url, purpose, target_url, tuple(sorted(values.items())), body_has_elements)


def _validated_value(field, value, action):
    if field in {CATEGORY, REGION}:
        if not isinstance(value, str) or value not in _choices(action):
            raise WritePlanRejected("approved_input_invalid")
    elif field == PRICE:
        # The display amount is an explicit native-field decision; there is
        # no observed native price-time/group-unit selector.
        if type(value) is not int or not 0 <= value <= 9007199254740991 or value % 1000:
            raise WritePlanRejected("approved_input_invalid")
    elif field == WEBSITE:
        if not isinstance(value, str) or not is_safe_business_url(value):
            raise WritePlanRejected("approved_input_invalid")
    elif field in CORE:
        if not isinstance(value, str) or not value.strip():
            raise WritePlanRejected("approved_input_invalid")
        for c in action.get("constraints") or []:
            if c["kind"] == "string_length" and not c["value"].get("min", 0) <= len(value) <= c["value"].get("max", 10**9):
                raise WritePlanRejected("approved_input_invalid")
            if c["kind"] == "string_forbidden" and c["value"].get("match") == "contains" and any(v in value for v in c["value"]["values"]):
                raise WritePlanRejected("approved_input_invalid")
    else:
        raise WritePlanRejected("approved_input_reference_mismatch")
    return value


def compile_mule_form_candidate(command, reference, baseline):
    """Validate the exact intended native scalar delta without touching page.

    Approved bindings keep the observed CREATE-page reference locator keys.
    The unreviewed edit page is checked at runtime by read_mule_form; no fake
    UPDATE effect action or newly invented Reference is created.
    """
    actions = _form_actions(reference)
    if (not isinstance(command, WriteCommand)
            or command.purpose not in {Purpose.CREATE, Purpose.UPDATE}
            or command.reference_version != reference["version"]
            or tuple(command.expected_effects) != (f"EXTERNAL_{command.purpose.value}",)):
        raise WritePlanRejected("approved_effect_mismatch")
    if command.materials or command.locator_bindings:
        raise WritePlanRejected("approved_input_invalid")
    if not isinstance(baseline, MuleFormState) or baseline.purpose is not command.purpose:
        raise WritePlanRejected("approved_input_invalid")
    values = dict(baseline.values)
    if set(values) != set(LOCATORS) or len(baseline.values) != len(LOCATORS):
        raise WritePlanRejected("approved_input_invalid")
    if command.purpose is Purpose.CREATE:
        if (not isinstance(command.target, CreateTarget) or baseline.page_url != CREATE_PAGE
                or baseline.target_url is not None or baseline.body_has_elements
                or values != {CATEGORY: "", REGION: UNSPECIFIED_REGION, TITLE: "", BODY: "", PRICE: None, WEBSITE: ""}):
            raise WritePlanRejected("approved_input_invalid")
    else:
        if (not isinstance(command.target, LinkedDetail) or baseline.target_url != command.target.url
                or not exact_lesson_url(command.target.url)
                or baseline.page_url != EDIT_TEMPLATE.replace("{postId}", post_identity(command.target.url)[1])):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
    seen = set()
    changes = []
    for item in command.inputs:
        if not isinstance(item, dict):
            raise WritePlanRejected("approved_input_invalid")
        field, value = item.get("field_id"), item.get("value")
        if (not isinstance(field, str) or field not in LOCATORS or field in seen
                or item.get("binding") != {"page_url": CREATE_PAGE, "locator_kind": "fixed", "locator": LOCATORS[field]}):
            raise WritePlanRejected("approved_input_reference_mismatch")
        seen.add(field)
        previous = values[field]
        _validated_value(field, value, actions[field])
        if command.purpose is Purpose.UPDATE:
            if "expected_previous" not in item or type(item["expected_previous"]) is not type(previous) or item["expected_previous"] != previous:
                raise WritePlanRejected("approved_input_invalid")
            if field == BODY and baseline.body_has_elements:
                # Text alone cannot prove that markup/media will survive edit.
                raise WritePlanRejected("approved_input_invalid")
        if value != previous:
            changes.append((field, previous, value))
    if command.purpose is Purpose.CREATE and not CORE <= seen:
        raise WritePlanRejected("required_create_input_missing")
    if not changes:
        raise WritePlanRejected("approved_input_invalid")
    return MuleFormCandidate(command.purpose, baseline.target_url, command.reference_version, tuple(changes))


def require_mule_effect_execution(candidate):
    """Explicit fail-closed boundary; no browser or HTTP submission here."""
    raise WritePlanRejected("purpose_not_writable")
