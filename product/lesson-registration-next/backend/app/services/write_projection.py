"""W03 exact, pinned mappings for scalar lesson text. No inferred platform bindings."""

from dataclasses import dataclass

from app.ports.external import AttemptEvidence, FieldState
from app.ports.types import JsonObject
from app.services.external import element_is_safe


@dataclass(frozen=True)
class LessonTextMapping:
    platform_id: int
    reference_version: int
    rules_blob: str
    field_id: str
    destination: str = "title"


@dataclass(frozen=True)
class TextPlan:
    inputs: tuple[JsonObject, ...]
    values: dict[str, str]
    destinations: dict[str, str]


def approved_text_plan(
    basis: JsonObject, mappings: tuple[LessonTextMapping, ...]
) -> TextPlan | None:
    pins = basis["pins"]
    items = basis["plan_items"]
    values = {}
    destinations = {}
    seen = set()
    for item in items:
        key = item["field_id"]
        matches = [
            m
            for m in mappings
            if (
                m.platform_id == basis["platform_id"]
                and m.reference_version == pins["reference_version"]
                and m.rules_blob == pins.get("rules_blob")
                and m.field_id == key
            )
        ]
        if len(matches) != 1 or key in seen:
            return None
        dest = matches[0].destination
        value = item["value"]
        if (
            dest not in {"title", "description", "summary", "notice"}
            or dest in values
            or item["status"] not in ("READY", "NEEDS_CONFIRM")
            or not isinstance(item["binding"], dict)
            or not item["binding"]
            or item["value_type"] != "string"
            or item["when_runtime_checks"]
            or not isinstance(value, str)
            or not value.strip()
        ):
            return None
        seen.add(key)
        values[dest] = value
        destinations[key] = dest
    if not values or not element_is_safe("Content", {"lesson": values}):
        return None
    return TextPlan(tuple(items), values, destinations)


def title_confirmation(approved: JsonObject, attempt: AttemptEvidence) -> str:
    """Single-field readback used by R05 and by each input of a multi-field plan."""
    matches = [
        field for field in attempt.observed if field.field_id == approved["field_id"]
    ]
    if len(matches) != 1:
        return "unknown"
    field = matches[0]
    if (
        field.state is not FieldState.PRESENT
        or not isinstance(field.value, str)
        or not isinstance(field.evidence_ref, str)
        or not field.evidence_ref.strip()
    ):
        return "unknown"
    return "confirmed" if field.value == approved["value"] else "failed"


def text_confirmation(plan: TextPlan, attempt: AttemptEvidence) -> str:
    results = {title_confirmation(item, attempt) for item in plan.inputs}
    if "failed" in results:
        return "failed"
    return "confirmed" if results == {"confirmed"} else "unknown"
