"""The first W03 content projection accepts only a pinned, exact title mapping."""
from dataclasses import dataclass

from app.ports.external import AttemptEvidence, FieldState
from app.ports.types import JsonObject
from app.services.external import element_is_safe


@dataclass(frozen=True)
class TitleWriteMapping:
    platform_id: int
    reference_version: int
    rules_blob: str
    field_id: str


def approved_title_input(basis: JsonObject, mappings: tuple[TitleWriteMapping, ...]) -> JsonObject | None:
    items = basis["plan_items"]
    if len(items) != 1:
        return None
    item = items[0]
    pins = basis["pins"]
    matches = [mapping for mapping in mappings if (
        mapping.platform_id == basis["platform_id"] and mapping.reference_version == pins["reference_version"]
        and mapping.rules_blob == pins.get("rules_blob") and mapping.field_id == item["field_id"]
    )]
    title = item["value"]
    if (len(matches) != 1 or item["status"] not in ("READY", "NEEDS_CONFIRM")
            or not isinstance(item["binding"], dict) or not item["binding"]
            or item["value_type"] != "string" or item["when_runtime_checks"]
            or not isinstance(title, str) or not title.strip()
            or not element_is_safe("Content", {"lesson": {"title": title}})):
        return None
    return item


def title_confirmation(approved: JsonObject, attempt: AttemptEvidence) -> str:
    matches = [field for field in attempt.observed if field.field_id == approved["field_id"]]
    if len(matches) != 1:
        return "unknown"
    field = matches[0]
    if (field.state is not FieldState.PRESENT or not isinstance(field.value, str)
            or not isinstance(field.evidence_ref, str) or not field.evidence_ref.strip()):
        return "unknown"
    return "confirmed" if field.value == approved["value"] else "failed"
