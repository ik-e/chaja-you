"""R03 deterministic mapping boundary. Production has no adopted I01 mapping yet."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from app.ports.external import ObservedField
from app.ports.types import ExternalDetail, JsonObject

if TYPE_CHECKING:
    from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class ImportProjection:
    content: JsonObject


class ImportProjector(Protocol):
    def __call__(
        self,
        target: ExternalDetail,
        fields: tuple[ObservedField, ...],
        snapshot: "ReferenceSnapshot",
    ) -> ImportProjection | None:
        """Return validated candidate content, or None if mapping evidence is insufficient."""
        ...
