"""N1 notification boundary and local structured evidence of the delivery result."""
import json
import logging
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum
from time import monotonic_ns
from typing import TYPE_CHECKING, Protocol
from app.observability.service_metrics import METRICS

if TYPE_CHECKING:
    from app.services.container import Services

logger = logging.getLogger(__name__)
request_trace_id: ContextVar[str | None] = ContextVar("request_trace_id", default=None)
_notifying: ContextVar[bool] = ContextVar("incident_notifying", default=False)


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
    PROFILE_PURGE_UNCONFIRMED = "profile_purge_unconfirmed"
    FILE_CLEANUP_UNCONFIRMED = "file_cleanup_unconfirmed"


# Initialize before the first incident; labels are fixed enum values only.
for _event_class in IncidentClass:
    METRICS.count("service_incidents_total", (("event", _event_class.value),), value=0)


@dataclass(frozen=True)
class Incident:
    event_class: IncidentClass
    occurred_at: datetime
    work_id: int | None
    record_id: int | None
    request_id: str | None = None


class IncidentNotifier(Protocol):
    def __call__(self, incident: Incident) -> Delivery:
        """Return FAILED only when non-delivery is known. A lost response is UNKNOWN."""
        ...


def _log_delivery(event: Incident, delivery: Delivery, started: int) -> None:
    level = logging.INFO if delivery is Delivery.CONFIRMED else logging.WARNING
    payload = {
        "timestamp": event.occurred_at.astimezone(UTC).isoformat().replace("+00:00", "Z"),
        "severity": logging.getLevelName(level),
        "service": "lesson-registration-backend",
        "event": event.event_class.value,
        "outcome": delivery.value,
        "duration_ms": (monotonic_ns() - started) // 1_000_000,
    }
    if delivery is not Delivery.CONFIRMED:
        payload["safe_error_code"] = "N1_DELIVERY_" + delivery.name
    for key, value in (("request_id", event.request_id), ("work_ref", event.work_id), ("record_ref", event.record_id)):
        if value is not None:
            payload[key] = value
    try:
        logger.log(level, "%s", json.dumps(payload))
    except Exception:
        # A faulty logging handler must not affect the operation or reenter N1.
        pass


def notify(services: "Services", event_class: IncidentClass, *, work_id: int | None = None,
           record_id: int | None = None) -> Delivery:
    if _notifying.get():
        return Delivery.UNKNOWN
    scope = _notifying.set(True)
    try:
        event = Incident(event_class, services.clock(), work_id, record_id, request_trace_id.get())
        started = monotonic_ns()
        METRICS.count("service_incidents_total", (("event", event_class.value),))
        delivery = Delivery.UNKNOWN
        notifier = services.incident_notifier
        if notifier is not None:
            try:
                result = notifier(event)
                if isinstance(result, Delivery):
                    delivery = result
            except Exception:
                # A transport exception alone does not prove what the receiver observed.
                pass
        _log_delivery(event, delivery, started)
        return delivery
    finally:
        _notifying.reset(scope)
