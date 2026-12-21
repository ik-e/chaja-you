"""N1: deliver safe operational facts, independently of work outcome and persistence."""
import logging
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from app.services.container import Services

logger = logging.getLogger(__name__)


class Delivery(Enum):
    CONFIRMED = "confirmed"
    FAILED = "failed"
    UNKNOWN = "unknown"


class IncidentClass(Enum):
    EXTERNAL_EFFECT_UNKNOWN = "external_effect_unknown"
    APPLIED_UPDATE_FAILED = "applied_update_failed"
    WORK_RECORD_UNCONFIRMED = "work_record_unconfirmed"
    BROWSER_RELEASE_UNKNOWN = "browser_release_unknown"
    VIEWER_RELEASE_UNKNOWN = "viewer_release_unknown"


@dataclass(frozen=True)
class Incident:
    event_class: IncidentClass
    occurred_at: datetime
    work_id: int | None
    record_id: int | None


class IncidentNotifier(Protocol):
    def __call__(self, incident: Incident) -> Delivery: ...


def notify(services: "Services", event_class: IncidentClass, *, work_id: int | None = None,
           record_id: int | None = None) -> Delivery:
    event = Incident(event_class, services.clock(), work_id, record_id)
    delivery = Delivery.UNKNOWN
    if services.incident_notifier is not None:
        try:
            result = services.incident_notifier(event)
            if isinstance(result, Delivery):
                delivery = result
        except ConnectionError:
            delivery = Delivery.FAILED
        except Exception:
            # Provider details may contain a delivery URL or authentication material.
            pass
    if delivery is not Delivery.CONFIRMED:
        logger.warning("Operational incident %s work=%s record=%s delivery=%s",
                       event.event_class.value, event.work_id, event.record_id, delivery.value)
    return delivery
