"""R03 deterministic mapping boundary. Production has no adopted I01 mapping yet."""
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from app.ports.external import FieldState, ObservedField
from app.ports.types import ExternalDetail, JsonObject
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url

if TYPE_CHECKING:
    from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class ImportProjection:
    content: JsonObject


class VerifiedDetailImportProjector:
    """Map verified title and description observations into the corresponding lesson fields."""

    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: "ReferenceSnapshot") -> ImportProjection | None:
        reference = snapshot.reference
        if (snapshot.platform_id != target.platform_id or snapshot.version < 1
                or not isinstance(reference, dict) or reference.get("version") != snapshot.version
                or canonical_digest(reference) != snapshot.digest or not is_safe_business_url(target.url)):
            return None
        titles = [field for field in fields if field.field_id == "title"]
        descriptions = [field for field in fields if field.field_id == "description"]
        if len(titles) != 1 or len(descriptions) > 1:
            return None
        lesson = {"title": titles[0].value}
        if descriptions:
            lesson["description"] = descriptions[0].value
        content = {"lesson": lesson}
        if any(field.state is not FieldState.PRESENT or not isinstance(field.value, str) or not field.value.strip()
               or not isinstance(field.evidence_ref, str) or not field.evidence_ref.strip()
               for field in (*titles, *descriptions)):
            return None
        try:
            CONTRACT.validate_component("Content", content)
            assert_safe_payload(content)
        except (ContractViolation, UnsafePayload):
            return None
        return ImportProjection(content)


class ImportProjector(Protocol):
    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: "ReferenceSnapshot") -> ImportProjection | None:
        """Return validated candidate content, or None if mapping evidence is insufficient."""
        ...
