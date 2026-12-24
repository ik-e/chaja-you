"""Compile one bounded browser write plan from the pinned platform Reference.

This module only validates and compiles data. It does not open a browser, click, type,
or make a network request. The worker's external write gate remains closed separately.
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit

from app.ports.external import WriteCommand
from app.ports.types import JsonObject, Purpose


class WritePlanRejected(ValueError):
    """A Reference/input combination cannot safely describe exactly one write path."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class PlannedInput:
    selector: str
    value: str
    field_id: str
    destination: str | None = None


@dataclass(frozen=True)
class ReferenceWritePlan:
    operation: str
    page_url: str
    effect_selector: str
    result_url: str | None
    inputs: tuple[PlannedInput, ...]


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


def _pages(reference: JsonObject) -> list[dict]:
    pages = reference.get("pages")
    if not isinstance(pages, list) or not pages:
        raise WritePlanRejected("reference_pages_missing")
    return pages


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


def _matches_input(row: JsonObject, page_url: str, selector: str) -> bool:
    binding = row.get("binding")
    if not isinstance(binding, dict) or binding.get("page_url") != page_url:
        return False
    return binding.get("locator") == selector


def compile_write_plan(
    command: WriteCommand, reference: JsonObject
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
    if "{" in page_url or "}" in page_url:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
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
        if not isinstance(binding, dict) or binding.get("page_url") != page_url:
            continue
        field_id, value = row.get("field_id"), row.get("value")
        if (
            not isinstance(field_id, str)
            or not field_id
            or field_id in seen_fields
            or not isinstance(value, str)
            or not value.strip()
        ):
            raise WritePlanRejected("approved_input_invalid")
        selector = binding.get("locator")
        if binding.get("locator_kind") != "fixed" or not isinstance(selector, str):
            raise WritePlanRejected("approved_input_binding_unresolved")
        matches = []
        for item in page.get("items", []):
            if item is effect_item:
                continue
            try:
                item_selector = _selector(item.get("locator"))
            except WritePlanRejected:
                continue
            if item_selector != selector:
                continue
            if any(action.get("type") == "INPUT" for action in item.get("actions", [])):
                matches.append(item)
        if len(matches) != 1:
            raise WritePlanRejected("approved_input_reference_mismatch")
        destination = row.get("destination")
        if destination is not None and not isinstance(destination, str):
            raise WritePlanRejected("approved_input_invalid")
        planned.append(PlannedInput(selector, value, field_id, destination))
        seen_fields.add(field_id)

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
    return ReferenceWritePlan(
        operation, page_url, effect_selector, result_url, tuple(planned)
    )
