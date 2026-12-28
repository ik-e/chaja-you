"""Process-local work ownership. Durable Operations remain authoritative for terminal state."""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Event, Lock
from time import monotonic
from app.observability.service_metrics import METRICS

from app.ports.external import ViewerGrant
from app.services.errors import ServiceUnavailable

WORK_DEADLINE = timedelta(minutes=10)


class WorkAlreadyStarted(ServiceUnavailable):
    """The work has an unfinished durable goal this dispatch did not create."""


@dataclass
class Lease:
    account_id: int
    deadline: datetime
    cancelled: Event
    interaction: ViewerGrant | None = None


class LiveWork:
    def __init__(self):
        self._guard = Lock()
        self._leases: dict[int, Lease] = {}

    @contextmanager
    def claim(self, account_id: int, work_id: int, deadline: datetime):
        with self._guard:
            owned = work_id not in self._leases
            if owned:
                self._leases[work_id] = Lease(account_id, deadline, Event())
        try:
            yield owned
        finally:
            if owned:
                with self._guard:
                    del self._leases[work_id]

    def metric_snapshot(self):
        with self._guard:
            return {"work_running": len(self._leases),
                    "work_waiting_login": sum(lease.interaction is not None for lease in self._leases.values())}

    def current(self, account_id: int, work_id: int, now: datetime) -> Lease | None:
        with self._guard:
            lease = self._leases.get(work_id)
            if lease is None or lease.account_id != account_id or lease.deadline <= now:
                return None
            return Lease(lease.account_id, lease.deadline, lease.cancelled, lease.interaction)

    def publish(self, work_id: int, grant: ViewerGrant | None) -> bool:
        with self._guard:
            lease = self._leases.get(work_id)
            if lease is None or (grant is not None and lease.cancelled.is_set()):
                return False
            lease.interaction = grant
            return True

    def cancel_login(self, account_id: int, work_id: int, now: datetime) -> bool:
        """Cancel only this owned interactive wait, never the retained profile."""
        with self._guard:
            lease = self._leases.get(work_id)
            if lease is None or lease.account_id != account_id or lease.deadline <= now:
                return False
            if lease.cancelled.is_set():
                return True
            if lease.interaction is None:
                return False
            lease.cancelled.set()
            lease.interaction = None
            return True

    def cancel_interactions(self, account_id: int) -> None:
        with self._guard:
            for lease in self._leases.values():
                if lease.account_id == account_id:
                    lease.cancelled.set()
                    lease.interaction = None
