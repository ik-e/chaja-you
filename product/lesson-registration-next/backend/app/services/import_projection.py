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


class VerifiedTitleImportProjector:
    """Map the one currently admitted, Reference-bound import field into lesson content."""

    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: "ReferenceSnapshot") -> ImportProjection | None:
        reference = snapshot.reference
        if (snapshot.platform_id != target.platform_id or snapshot.version < 1
                or not isinstance(reference, dict) or reference.get("version") != snapshot.version
                or canonical_digest(reference) != snapshot.digest or not is_safe_business_url(target.url)):
            return None
        titles = [field for field in fields if field.field_id == "title"]
        if len(titles) != 1:
            return None
        title = titles[0]
        if (title.state is not FieldState.PRESENT or not isinstance(title.value, str) or not title.value.strip()
                or not isinstance(title.evidence_ref, str) or not title.evidence_ref.strip()):
            return None
        content = {"lesson": {"title": title.value}}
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
