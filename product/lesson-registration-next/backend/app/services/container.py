"""Port implementations handed to the app (R05 adapters in production, fakes in tests)."""
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from app.ports.external import (
    AttemptEvidence, WriteCommand,
    ExternalAccessProbe,
    ExternalCommands,
    ProfileStore,
    RemoteViewer,
)
from app.ports.google_proof import GoogleProofVerifier
from app.ports.model_provider import ModelProvider
from app.ports.storage import ObjectStorage
from app.ports.types import Purpose, Target
from app.ports.uow import UnitOfWork, UnitOfWorkFactory
from app.services.grant_budget import GrantBudget
from app.services.import_projection import ImportProjector
from app.services.incident import IncidentNotifier
from app.services.work_runtime import LiveWork
from app.services.operations.retry import NoEffectProof

if TYPE_CHECKING:
    from app.services.write_projection import LessonTextMapping


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass
class Services:
    uow_factory: UnitOfWorkFactory
    google_verifier: GoogleProofVerifier
    model_provider: ModelProvider | None = None
    ai_runtime: Any = None
    ai_cost_budget: Any = None
    clock: Callable[[], datetime] = field(default=_utc_now)
    storage: ObjectStorage | None = None
    converter: Any = None        # app.services.preparation.conversion.Converter; default fails closed
    support_policy: Any = None   # app.services.reference.service.SupportPolicy; default unverified
    external_access: ExternalAccessProbe | None = None
    external_commands: ExternalCommands | None = None
    external_profiles: ProfileStore | None = None
    external_viewer: RemoteViewer | None = None
    # True only for adapters reached through the separately sandboxed browser worker contract.
    browser_isolated: bool = False
    # Local-only workbench: READ is enabled without admitting external writes.
    browser_read_only_workbench: bool = False
    browser_worker_client: Any = None
    # Local-only development escape hatch for the same-origin viewer on loopback HTTP.
    allow_local_http_viewer: bool = False
    # Local diagnostics may keep the live login page open briefly after a work ends.
    viewer_diagnostic_hold_seconds: int = 0
    incident_notifier: IncidentNotifier | None = None
    live_work: LiveWork = field(default_factory=LiveWork)
    import_projector: ImportProjector | None = None
    import_image: Callable[[int, str], str] | None = None
    observed_image_checksum: Callable[[str], str] | None = None
    observed_video_checksum: Callable[[str], str] | None = None
    write_text_mappings: tuple["LessonTextMapping", ...] = ()
    # Runtime projection consumes the exact persisted Reference pin. The static tuple is
    # retained for injected mock adapters with an explicit mapping contract.
    write_mapping_resolver: Callable[[Any, int], tuple["LessonTextMapping", ...]] | None = None
    # S04 inventory of accepted works without a representative END, as (account_id, work_id).
    # Not part of the agreed repository ports; None until an adapter provides it (sweep is then a no-op).
    unresolved_work: Callable[[], Iterable[tuple[int, int]]] | None = None
    grant_budget: GrantBudget = field(default_factory=GrantBudget)
    write_admission: Callable[[UnitOfWork, Target, Purpose], bool] | None = None
    # Accountless partial S01 inspection. Not a complete semantic attestation.
    reference_inspection: Callable | None = None
    # Trusted read-only recovery adapter; not composed until an independent evidence producer exists.
    write_retry_proof: Callable[[WriteCommand, AttemptEvidence, dict], NoEffectProof | None] | None = None
    # Trusted second-attempt executor using a validated recovery plan. No blind replay fallback.
    write_retry_executor: Callable[[WriteCommand, dict], AttemptEvidence] | None = None
    materials_base_url: str | None = None
