"""Port implementations handed to the app (R05 adapters in production, fakes in tests)."""
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from app.ports.google_proof import GoogleProofVerifier
from app.ports.storage import ObjectStorage
from app.ports.uow import UnitOfWorkFactory


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass
class Services:
    uow_factory: UnitOfWorkFactory
    google_verifier: GoogleProofVerifier
    clock: Callable[[], datetime] = field(default=_utc_now)
    storage: ObjectStorage | None = None
    converter: Any = None        # app.services.preparation.conversion.Converter; default fails closed
    support_policy: Any = None   # app.services.reference.service.SupportPolicy; default unverified
