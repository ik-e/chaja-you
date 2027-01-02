"""Compile one bounded browser write plan from the pinned platform Reference.

This module only validates and compiles data. It does not open a browser, click, type,
or make a network request. The worker's external write gate remains closed separately.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

from app.adapters.browser.reference_profile import ReferenceMismatch, to_selector
from app.ports.external import WriteCommand
from app.ports.types import CreateTarget, JsonObject, LinkedDetail, Purpose


class WritePlanRejected(ValueError):
    """A Reference/input combination cannot safely describe exactly one write path."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class PlannedInput:
    selector: str
    value: str | bool | int | tuple[str, ...]
    field_id: str
    destination: str | None = None
    kind: str = "string"
    add_selector: str | None = None
    max_length: int | None = None
    row_index: int | None = None
    row_description: str | None = None


@dataclass(frozen=True)
class ReferenceWritePlan:
    operation: str
    page_url: str
    effect_selector: str
    result_url: str | None
    inputs: tuple[PlannedInput, ...]
    saved_selector: str | None = None


def _selector(locator: object) -> str:
    if not isinstance(locator, dict):
        raise WritePlanRejected("reference_locator_invalid")
    # W03 executes only fixed selectors today. Pattern locators need a pinned parameter
    # contract before they can be expanded without guessing.
    fixed = locator.get("fixed")
    if not isinstance(fixed, str) or not fixed or "=" not in fixed:
        raise WritePlanRejected("reference_locator_unresolved")
    kind, value = fixed.split("=", 1)
    if (
        kind not in {"css", "xpath", "text", "label", "placeholder", "role", "dialog"}
        or not value
    ):
        raise WritePlanRejected("reference_locator_invalid")
    return fixed


def execution_selector(locator: str) -> str:
    """Translate only after matching the raw, approved Reference binding."""
    if locator.startswith("dialog="):
        return locator  # the writer explicitly rejects unresolved browser dialogs
    try:
        return to_selector(locator)
    except ReferenceMismatch as exc:
        raise WritePlanRejected("reference_locator_invalid") from exc


def _pages(reference: JsonObject) -> list[dict]:
    pages = reference.get("pages")
    if not isinstance(pages, list) or not pages:
        raise WritePlanRejected("reference_pages_missing")
    return pages



def text_length_limits(actions: list[dict]) -> tuple[int, int | None]:
    """Unconditional scalar string limits from the exact Reference input action.

    Context-dependent constraints remain checked in preparation against its pinned
    field values; this boundary independently rechecks unconditional bounds.
    """
    low, high = 0, None
    for action in actions:
        if action.get("type") != "INPUT" or action.get("value_type") != "string":
            continue
        for constraint in action.get("constraints") or []:
            if constraint.get("kind") != "string_length" or constraint.get("when"):
                continue
            spec = constraint.get("value")
            if not isinstance(spec, dict):
                raise WritePlanRejected("approved_input_reference_mismatch")
            if "min" in spec:
                if type(spec["min"]) is not int or spec["min"] < 0:
                    raise WritePlanRejected("approved_input_reference_mismatch")
                low = max(low, spec["min"])
            if "max" in spec:
                if type(spec["max"]) is not int or spec["max"] < 0:
                    raise WritePlanRejected("approved_input_reference_mismatch")
                high = spec["max"] if high is None else min(high, spec["max"])
    if high is not None and high < low:
        raise WritePlanRejected("approved_input_reference_mismatch")
    return low, high


def validate_text_length(value: str, actions: list[dict]) -> int | None:
    low, high = text_length_limits(actions)
    if not isinstance(value, str) or len(value) < low or (high is not None and len(value) > high):
        raise WritePlanRejected("approved_input_invalid")
    return high

def _may_be_required(action: dict) -> bool:
    """Fail closed on required or conditional-required fields and positive repeated minima."""
    for constraint in action.get("constraints") or []:
        if not isinstance(constraint, dict):
            continue
        kind, value = constraint.get("kind"), constraint.get("value")
        if kind == "value_required" and value is True:
            return True
        if kind == "array_count" and isinstance(value, dict):
            minimum = value.get("min", 0)
            if (
                isinstance(minimum, int)
                and not isinstance(minimum, bool)
                and minimum > 0
            ):
                return True
    return False


_KMONG_EDIT_QUERY = ("rootCategoryId", "subCategoryId", "thirdCategoryId")


def _kmong_id(url: str, path: str) -> str | None:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "kmong.com" or parts.fragment:
        return None
    match = re.fullmatch(re.escape(path) + r"([0-9]+)", parts.path)
    return match[1] if match else None


def resolve_kmong_edit_url(linked_url: str, own_list_links: list[str]) -> str:
    """Use a unique edit link from the authenticated own-list for the linked gig."""
    gig_id = _kmong_id(linked_url, "/gig/")
    matches = set()
    if gig_id is not None:
        for url in own_list_links:
            if _kmong_id(url, "/my-gigs/edit/") != gig_id:
                continue
            pairs = parse_qsl(urlsplit(url).query, keep_blank_values=True)
            values = dict(pairs)
            if (
                len(pairs) != len(_KMONG_EDIT_QUERY)
                or set(values) != set(_KMONG_EDIT_QUERY)
                or any(not re.fullmatch(r"[0-9]+", v) for v in values.values())
            ):
                continue
            query = urlencode([(key, values[key]) for key in _KMONG_EDIT_QUERY])
            matches.add(f"https://kmong.com/my-gigs/edit/{gig_id}?{query}")
    if len(matches) != 1:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return matches.pop()


def resolve_kmong_read_edit_url(linked_url: str, own_list_links: list[str]) -> str:
    """Read-only owner editor may omit category parameters for published gigs."""
    gig_id = _kmong_id(linked_url, "/gig/")
    if gig_id is None:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    plain = f"https://kmong.com/my-gigs/edit/{gig_id}"
    candidates = set()
    for url in own_list_links:
        if url == plain:
            candidates.add(url)
        else:
            try:
                candidates.add(resolve_kmong_edit_url(linked_url, [url]))
            except WritePlanRejected:
                continue
    if len(candidates) != 1:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return candidates.pop()


def _compile_kmong_inputs(
    row: JsonObject, selector: str, locator_kind: str, actions: list[dict], *, enter: bool, add_selector: str | None
) -> list[PlannedInput]:
    field_id, value = row["field_id"], row.get("value")
    destination = row.get("destination")
    kinds = {a.get("value_type") for a in actions}
    if len(kinds) != 1:
        raise WritePlanRejected("approved_input_reference_mismatch")
    kind = kinds.pop()
    if kind == "file[]":
        from app.adapters.browser.kmong_curriculum_image import FIELD, INPUT
        if field_id == FIELD:
            rows = row.get("row_bindings")
            if (selector != INPUT or locator_kind != "pattern" or not isinstance(rows,list)
                    or not isinstance(value,list) or not value or len(rows)!=len(value)
                    or len(set(value))!=len(value) or any(not isinstance(x,str) or not x for x in value)):
                raise WritePlanRejected("approved_input_invalid")
            indices = []
            for binding,url in zip(rows,value,strict=True):
                if (not isinstance(binding,dict) or set(binding)!={"row_index","url","source_target"}
                        or binding["url"]!=url or type(binding["row_index"]) is not int
                        or not 0<=binding["row_index"]<50 or not isinstance(binding["source_target"],str)
                        or not re.fullmatch(r"/latest/lesson/packages/\d+/curriculum(?:/items/\d+|/classes/\d+/stages/\d+)?",binding["source_target"])):
                    raise WritePlanRejected("approved_input_invalid")
                indices.append(binding["row_index"])
            if indices != sorted(set(indices)):
                raise WritePlanRejected("approved_input_invalid")
            return [PlannedInput(selector.replace("{index}",str(index)),(url,),field_id,destination,"file[]",row_index=index) for index,url in zip(indices,value,strict=True)]
        if (
            locator_kind != "fixed" or not isinstance(value, list) or not value
            or not all(isinstance(url, str) and url for url in value)
            or len(set(value)) != len(value)
        ):
            raise WritePlanRejected("approved_input_invalid")
        if field_id==KMONG_VIDEO_FIELD:
            # The reviewed input accepts video/mp4. On an existing gallery a
            # separate thumbnail file input shares the generic type=file.
            formats=[c.get("value") for a in actions for c in a.get("constraints",[]) if c.get("kind")=="file_formats"]
            if selector!='css=#VIDEO_GALLERY input[type="file"]' or formats!=[["video/mp4"]]:
                raise WritePlanRejected("approved_input_reference_mismatch")
            selector+='[accept="video/mp4"]'
        return [PlannedInput(selector, tuple(value), field_id, destination, "file[]")]
    primitive = {"string": str, "string[]": str, "boolean": bool, "integer": int}.get(kind)
    values = value if isinstance(value, list) else [value]
    if not values or primitive is None or any(
        type(entry) is not primitive or (primitive is str and not entry.strip()
            and not (field_id == "KMONG-P08.2.1-ONLINE-PLACE" and entry == ""))
        for entry in values
    ):
        raise WritePlanRejected("approved_input_invalid")
    if locator_kind == "pattern":
        slots = set(re.findall(r"\{([^{}]+)\}", selector))
        if slots not in ({"grade"}, {"index"}):
            raise WritePlanRejected("approved_input_binding_unresolved")
        slot = slots.pop()
        if slot == "grade" and len(values) not in {1, 3}:
            raise WritePlanRejected("approved_input_invalid")
        if slot == "index" and len(values) > 50:
            raise WritePlanRejected("approved_input_invalid")
        if slot == "index" and selector.startswith("xpath="):
            first_index = 1  # XPath positions are one-based.
        else:
            first_index = 0
        expanded = []
        for index, entry in enumerate(values, start=first_index):
            concrete = selector.replace("{" + slot + "}", str(index))
            # The pinned XPath uses {grade}+1 to address the 0-based grade.
            expanded.append(PlannedInput(concrete, entry, field_id, destination, primitive.__name__, add_selector))
        return expanded
    if isinstance(value, list):
        if kind == "string" and enter and len(values) <= 50:
            return [PlannedInput(selector, tuple(values), field_id, destination, "tags")]
        if kind != "string[]" or len(values) > 50:
            raise WritePlanRejected("approved_input_invalid")
        # An explicit collection carries both the binding and approved order.
        return [PlannedInput(selector, tuple(values), field_id, destination, "string[]", add_selector)]
    if kind == "boolean" and any("value" in action for action in actions):
        if not any(action.get("value") is value for action in actions):
            raise WritePlanRejected("approved_input_reference_mismatch")
    maximum = validate_text_length(value, actions) if field_id == "KMONG-EDIT-TITLE" and kind == "string" else None
    return [PlannedInput(selector, value, field_id, destination, primitive.__name__, max_length=maximum)]


def _kmong_add_selector(page: JsonObject, selector: str) -> str | None:
    sections = {
        'css=#FAQ input[type="text"]': "FAQ",
        'css=#GIG_INSTRUCTION input[type="text"][maxlength="255"]': "GIG_INSTRUCTION",
        'css=#SUMMARY_RECOMMEND input[type="text"]': "SUMMARY_RECOMMEND",
        'css=#SUMMARY_ACQUIRE input[type="text"]': "SUMMARY_ACQUIRE",
        'css=#SUMMARY_READY input[type="text"]': "SUMMARY_READY",
        'css=[name="CURRICULUM.valueData.curriculums.{index}.description"]': "CURRICULUM",
    }
    section = sections.get(selector)
    # Only the day control creates its row. Dependent time controls must
    # appear in that exact existing row; never add another row to find them.
    if selector.startswith('xpath=(//*[@id="TIMETABLE"]') and '"요일"' in selector and "/following::" not in selector:
        section = "TIMETABLE"
    if not section:
        return None
    add = f'css=#{section} button:has-text("추가")'
    matches = [
        action
        for item in page.get("items", [])
        if item.get("locator", {}).get("fixed") == add
        for action in item.get("actions", [])
        if action.get("type") == "CLICK" and "effect" not in action and "to" not in action
    ]
    return add if len(matches) == 1 else None


_KMONG_TIMETABLE_FIELDS = frozenset({"KMONG-P08.5-F05", "KMONG-P08.5-F06", "KMONG-P08.5-F07"})


def _kmong_edit_order(item: PlannedInput) -> tuple:
    """Observed editor order, not the insertion order of conversion rules.

    Each pinned identity stays intact. Timetable rows are applied day/start/end
    together, after all preceding detail, price, sales and additional fields.
    """
    match = re.fullmatch(r"KMONG-P08\.(\d+)(?:\.(\d+))?-F(\d+)(.*)", item.field_id)
    if not match:
        return (99, 0, 0, 0, 0, "")
    section, subsection, field, suffix = match.groups()
    if item.field_id in _KMONG_TIMETABLE_FIELDS:
        row = re.search(r"\)\[(\d+)\](?:/following::|$)", item.selector)
        if row is None:
            raise WritePlanRejected("approved_input_binding_unresolved")
        return (5, 0, 5, int(row.group(1)), int(field) - 5, suffix)
    return (int(section), int(subsection or 0), int(field), 0, 0, suffix)


def compile_write_plan(
    command: WriteCommand, reference: JsonObject, *, own_list_links: list[str] | None = None
) -> ReferenceWritePlan:
    """Match command inputs to Reference INPUT actions and select one CRUD effect path.

    The compiler rejects ambiguity, missing selectors, and invalid URLs. It never infers
    field meanings or invents values. The executing worker must independently enforce its
    write gate and inspect live locator uniqueness before any effect-capable action.
    """
    operation = command.purpose.value
    if operation not in {
        Purpose.CREATE.value,
        Purpose.UPDATE.value,
        Purpose.DELETE.value,
    }:
        raise WritePlanRejected("purpose_not_writable")
    if tuple(command.expected_effects) != (f"EXTERNAL_{operation}",):
        raise WritePlanRejected("approved_effect_mismatch")
    if (
        not isinstance(reference.get("version"), int)
        or reference["version"] != command.reference_version
    ):
        raise WritePlanRejected("reference_version_mismatch")
    pages = _pages(reference)
    kmong_draft_update = (
        operation == Purpose.UPDATE.value
        and isinstance(command.target, LinkedDetail)
        and urlsplit(command.target.url).hostname == "kmong.com"
    )

    candidates: list[tuple[dict, dict, str, str | None]] = []
    for page in pages:
        page_url = page.get("page_url")
        if not isinstance(page_url, str):
            continue
        for item in page.get("items", []):
            try:
                locator = _selector(item.get("locator"))
            except WritePlanRejected:
                continue
            for action in item.get("actions", []):
                effect = action.get("effect")
                if (
                    action.get("type") == "CLICK"
                    and isinstance(effect, dict)
                    and effect.get("operation") == operation
                ):
                    if kmong_draft_update and (
                        urlsplit(page_url).hostname != "kmong.com"
                        or not urlsplit(page_url).path.startswith("/my-gigs/edit/")
                        or locator != "text=임시 저장하기"
                        or effect.get("target") != "existing TEMP lesson listing"
                    ):
                        continue
                    candidates.append((page, item, locator, action.get("to")))
    if not candidates:
        raise WritePlanRejected("reference_operation_missing")

    # Prefer the route named by the already-approved field bindings. Never pick among
    # multiple create/update/delete paths arbitrarily.
    input_pages = {
        row.get("binding", {}).get("page_url")
        for row in command.inputs
        if isinstance(row.get("binding"), dict)
    }
    routed = [
        candidate
        for candidate in candidates
        if candidate[0].get("page_url") in input_pages
    ]
    if len(routed) == 1:
        candidates = routed
    elif len(candidates) != 1:
        raise WritePlanRejected("reference_operation_ambiguous")

    page, effect_item, effect_selector, result_url = candidates[0]
    page_url = page["page_url"]
    binding_page_url = page_url
    if "{" in page_url or "}" in page_url:
        if not kmong_draft_update or own_list_links is None:
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        expected = "https://kmong.com/my-gigs/edit/{gigId}?" + "&".join(
            f"{key}={{{key}}}" for key in _KMONG_EDIT_QUERY
        )
        if page_url != expected:
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        page_url = resolve_kmong_edit_url(command.target.url, own_list_links)
    parts = urlsplit(page_url)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username
        or parts.password
    ):
        raise WritePlanRejected("reference_page_url_invalid")
    if result_url is not None:
        out = urlsplit(result_url)
        if (
            out.scheme != "https"
            or out.hostname != parts.hostname
            or out.username
            or out.password
        ):
            raise WritePlanRejected("reference_result_url_invalid")

    planned: list[PlannedInput] = []
    seen_fields: set[str] = set()
    for row in command.inputs:
        binding = row.get("binding")
        if not isinstance(binding, dict) or binding.get("page_url") != binding_page_url:
            raise WritePlanRejected("approved_inputs_not_on_effect_page")
        field_id, value = row.get("field_id"), row.get("value")
        if not isinstance(field_id, str) or not field_id or field_id in seen_fields:
            raise WritePlanRejected("approved_input_invalid")
        selector = binding.get("locator")
        locator_kind = binding.get("locator_kind")
        if not isinstance(selector, str) or (
            locator_kind != "fixed" and not (kmong_draft_update and locator_kind == "pattern")
        ):
            raise WritePlanRejected("approved_input_binding_unresolved")
        matches = [
            item
            for item in page.get("items", [])
            if item is not effect_item and item.get("locator", {}).get(locator_kind) == selector
            and any(a.get("type") == "INPUT" for a in item.get("actions", []))
        ]
        if len(matches) != 1:
            raise WritePlanRejected("approved_input_reference_mismatch")
        actions = matches[0].get("actions", [])
        inputs = [action for action in actions if action.get("type") == "INPUT"]
        if not inputs:
            raise WritePlanRejected("approved_input_reference_mismatch")
        destination = row.get("destination")
        if destination is not None and not isinstance(destination, str):
            raise WritePlanRejected("approved_input_invalid")
        if kmong_draft_update:
            planned.extend(_compile_kmong_inputs(
                row, selector, locator_kind, inputs,
                enter=any(a.get("type") == "PRESS" and a.get("key") == "Enter" for a in actions),
                add_selector=(None if row.get("field_id") in {"KMONG-P08.5-F01", "KMONG-P08.5-F02", "KMONG-P08.5-F03", "KMONG-P08.5-F04", *_KMONG_TIMETABLE_FIELDS} and row.get("kmong_delta_guard") else _kmong_add_selector(page, selector)),
            ))
        else:
            _selector({"fixed": selector})
            if not isinstance(value, str) or not value.strip():
                raise WritePlanRejected("approved_input_invalid")
            maximum = validate_text_length(value, inputs) if field_id == "KMONG-P07-F01" else None
            planned.append(PlannedInput(selector, value, field_id, destination, max_length=maximum))
        seen_fields.add(field_id)

    from app.adapters.browser.kmong_curriculum_image import FIELD, curriculum_reference
    if any(item.field_id == FIELD for item in planned):
        descriptions = next((row.get("value") for row in command.inputs if row.get("field_id")=="KMONG-P08.5-F04"),None)
        if descriptions is None and kmong_draft_update and len(command.inputs)==1:
            from app.services.kmong_media_delta import valid_media_guard, supports_gallery_replacement
            guard=command.inputs[0].get("kmong_delta_guard")
            if (valid_media_guard(guard) and guard["field"]==FIELD
                    and command.inputs[0].get("row_bindings")==[guard["row_binding"]]
                    and supports_gallery_replacement(reference,FIELD)):
                descriptions=guard["context"].get("KMONG-P08.5-F04")
        if not curriculum_reference(reference) or not isinstance(descriptions,list) or any(
                item.row_index is None or item.row_index>=len(descriptions) or not isinstance(descriptions[item.row_index],str)
                for item in planned if item.field_id==FIELD):
            raise WritePlanRejected("approved_input_reference_mismatch")
        planned=[replace(item,row_description=descriptions[item.row_index]) if item.field_id==FIELD else item for item in planned]
    if command.inputs and not planned:
        raise WritePlanRejected("approved_inputs_not_on_effect_page")
    if operation == Purpose.CREATE.value:
        planned_selectors = {row.selector for row in planned}
        for item in page.get("items", []):
            try:
                selector = _selector(item.get("locator"))
            except WritePlanRejected:
                continue
            required = any(
                action.get("type") == "INPUT" and _may_be_required(action)
                for action in item.get("actions", [])
            )
            if required and selector not in planned_selectors:
                raise WritePlanRejected("required_create_input_missing")
    saved_selector = None
    if kmong_draft_update:
        signals = [
            change["target"]["locator"]
            for action in effect_item.get("actions", [])
            if action.get("type") == "CLICK" and action.get("effect", {}).get("operation") == "UPDATE"
            for change in action.get("changes", [])
            if change.get("expected") is True
            and change.get("target", {}).get("property") == "visible"
            and isinstance(change.get("target", {}).get("locator"), str)
        ]
        if len(signals) != 1:
            raise WritePlanRejected("reference_result_check_missing")
        saved_selector = _selector({"fixed": signals[0]})
        result_url = page_url
        # Observed V16: distinct offline row followed by online row.
        # Add a second row only when both mode values have been approved.
        offline = "KMONG-P08.2.1-F01"
        online = "KMONG-P08.2.1-F01-ONLINE"
        location_modes = {item.field_id: item for item in planned if item.field_id in {offline, online}}
        if set(location_modes) == {offline, online} and all(item.value is True for item in location_modes.values()):
            add = 'css=#GIG_PLACE button:has-text("추가")'
            pinned = [a for item in page.get("items", []) if item.get("locator", {}).get("fixed") == add
                      for a in item.get("actions", []) if a.get("type") == "CLICK" and not a.get("effect")
                      and any(c.get("target", {}).get("property") == "count" and c.get("expected") == 1
                              and c.get("op") == "delta" for c in a.get("changes", []))]
            if reference.get("version", 0) < 17 or len(pinned) != 1:
                raise WritePlanRejected("mixed_location_reference_unverified")
            item = location_modes[online]
            if not item.selector.endswith(")[1]"):
                raise WritePlanRejected("mixed_location_binding_unresolved")
            planned = [replace(it, selector=it.selector[:-3] + "[2]", add_selector=add)
                       if it is item else it for it in planned]
        planned.sort(key=_kmong_edit_order)
    return ReferenceWritePlan(
        operation,
        page_url,
        execution_selector(effect_selector),
        result_url,
        tuple(
            replace(
                item,
                selector=execution_selector(item.selector),
                add_selector=execution_selector(item.add_selector) if item.add_selector else None,
            )
            for item in planned
        ),
        execution_selector(saved_selector) if saved_selector else None,
    )


KMONG_VIDEO_FIELD = "KMONG-P08.2-F05"
KMONG_VIDEO_READBACK = 'css=#VIDEO_GALLERY'


def kmong_file_readback(reference, field_id):
    from app.adapters.browser.kmong_curriculum_image import FIELD, READ, curriculum_reference
    if field_id == FIELD:
        return READ if curriculum_reference(reference) else None
    galleries = {
        "KMONG-P08.2-F03": "css=#MAIN_GALLERY button > img[alt][src]",
        "KMONG-P08.2-F04": "css=#IMAGE_GALLERY button > img[alt][src]",
        KMONG_VIDEO_FIELD: KMONG_VIDEO_READBACK,
    }
    selector = galleries.get(field_id)
    if selector is None:
        return None
    def matches(action):
        return action.get("type") == "READ" and (
            action.get("property") == "text" if field_id == KMONG_VIDEO_FIELD
            else action.get("property") == "attribute" and action.get("attribute") == "alt"
        )
    if any(
        page.get("page_url", "").startswith("https://kmong.com/my-gigs/edit/")
        and any(item.get("locator", {}).get("fixed") == selector
                and any(matches(a) for a in item.get("actions", []))
                for item in page.get("items", []))
        for page in reference.get("pages", [])
    ):
        return selector
    return None


def preflight_kmong_full_form(command: WriteCommand, reference: JsonObject) -> None:
    """Static W01 compilation of the same two paths used by W03, without browser access."""
    new = tuple(row for row in command.inputs if row.get("binding", {}).get("page_url") == "https://kmong.com/my-gigs/new")
    edit = tuple(row for row in command.inputs if str(row.get("binding", {}).get("page_url", "")).startswith("https://kmong.com/my-gigs/edit/"))
    if len(new) + len(edit) != len(command.inputs) or {row.get("field_id") for row in new} != {"KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04"}:
        raise WritePlanRejected("approved_inputs_not_on_effect_page")
    initial = replace(command, target=CreateTarget(command.target.platform_id, command.target.lesson_id), purpose=Purpose.CREATE, inputs=new, expected_effects=("EXTERNAL_CREATE",))
    compile_write_plan(initial, reference)
    title = next(row["value"] for row in new if row["field_id"] == "KMONG-P07-F01")
    if any(row["field_id"] == "KMONG-EDIT-TITLE" and row["value"] != title for row in edit):
        raise WritePlanRejected("approved_input_reference_mismatch")
    detail = replace(command, target=LinkedDetail(command.target.platform_id, command.target.lesson_id, "https://kmong.com/gig/1"), purpose=Purpose.UPDATE, inputs=tuple(row for row in edit if row["field_id"] != "KMONG-EDIT-TITLE"), expected_effects=("EXTERNAL_UPDATE",))
    plan = compile_write_plan(detail, reference, own_list_links=["https://kmong.com/my-gigs/edit/1?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
    if not plan.saved_selector or not plan.inputs or any(item.selector.startswith("dialog=") for item in plan.inputs):
        raise WritePlanRejected("reference_result_readback_missing")
    for item in plan.inputs:
        if item.kind != "file[]":
            continue
        if kmong_file_readback(reference, item.field_id) is None:
            raise WritePlanRejected("reference_result_readback_missing")


def kmong_title_delta_supported(reference: JsonObject, title: str) -> bool:
    """The title dialog must be a pinned single TEMP-update route."""
    opener = 'css=button:text-is("편집")'
    control = 'css=[role="dialog"] input[placeholder="제목을 입력해 주세요"]'
    confirm = 'css=[role="dialog"] button:has-text("변경하기")'
    by_selector = {}
    for page in reference.get("pages", []):
        if not page.get("page_url", "").startswith("https://kmong.com/my-gigs/edit/"):
            continue
        for item in page.get("items", []):
            key = item.get("locator", {}).get("fixed")
            if key in (opener, control, confirm):
                if key in by_selector:
                    return False
                by_selector[key] = item.get("actions", [])
    if not (any(a.get("type") == "CLICK" and not a.get("effect") for a in by_selector.get(opener, []))
            and any(a.get("type") == "INPUT" for a in by_selector.get(control, []))
            and any(a.get("type") == "CLICK" and a.get("effect", {}).get("operation") == "UPDATE"
                    and a["effect"].get("target") == "existing TEMP lesson listing"
                    for a in by_selector.get(confirm, []))):
        return False
    try:
        return validate_text_length(title, by_selector[control]) is not None
    except WritePlanRejected:
        return False
