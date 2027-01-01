"""Per worker, launch-to-teardown FIFO admission. No write retries."""
from collections import deque
from contextlib import contextmanager
from threading import Condition
from time import monotonic


class AdmissionDeferred(RuntimeError):
    """No browser or external action began for the requested slot."""


class BrowserAdmission:
    def __init__(self, capacity: int = 2, wait_seconds: float = 15, max_waiters: int = 8):
        if capacity < 1 or wait_seconds < 0 or max_waiters < 0:
            raise ValueError("invalid browser admission policy")
        self.capacity = capacity
        self.wait_seconds = wait_seconds
        self.max_waiters = max_waiters
        self._lock = Condition()
        self._active = {}
        self._queue = deque()
        self._deferred = 0
        self._peak = 0
        self.on_pressure = None

    @contextmanager
    def slot(self, profile_key=None, *, cancelled=None):
        # A unique token avoids conflating anonymous reference inspection or
        # releasing a newer slot from a stale cleanup path.
        token = object()
        deadline = monotonic() + self.wait_seconds
        with self._lock:
            if cancelled is not None and cancelled.is_set():
                raise AdmissionDeferred("browser_admission_cancelled")
            if profile_key is not None and (
                profile_key in self._active.values()
                or any(key == profile_key for _, key in self._queue)
            ):
                self._deferred += 1
                raise AdmissionDeferred("profile_busy")
            if len(self._active) < self.capacity and not self._queue:
                self._active[token] = profile_key
            else:
                if len(self._queue) >= self.max_waiters:
                    self._deferred += 1
                    raise AdmissionDeferred("browser_capacity_deferred")
                self._queue.append((token, profile_key))
        if token not in self._active:
            try:
                # Never wait for a browser to close while holding admission lock.
                if self.on_pressure is not None:
                    self.on_pressure()
                with self._lock:
                    while (self._queue and self._queue[0][0] is not token) or len(self._active) >= self.capacity:
                        if cancelled is not None and cancelled.is_set():
                            raise AdmissionDeferred("browser_admission_cancelled")
                        remaining = deadline - monotonic()
                        if remaining <= 0:
                            self._deferred += 1
                            raise AdmissionDeferred("browser_capacity_deferred")
                        self._lock.wait(min(remaining, .25) if cancelled is not None else remaining)
                    if cancelled is not None and cancelled.is_set():
                        raise AdmissionDeferred("browser_admission_cancelled")
                    if monotonic() > deadline:
                        self._deferred += 1
                        raise AdmissionDeferred("browser_capacity_deferred")
                    self._queue.popleft()
                    self._active[token] = profile_key
                    self._lock.notify_all()
            finally:
                with self._lock:
                    self._queue = deque((t,k) for t,k in self._queue if t is not token)
                    self._lock.notify_all()
        with self._lock:
            self._peak = max(self._peak, len(self._active))
        try:
            if cancelled is not None and cancelled.is_set():
                raise AdmissionDeferred("browser_admission_cancelled")
            yield
        finally:
            with self._lock:
                self._active.pop(token, None)
                self._lock.notify_all()

    def snapshot(self):
        with self._lock:
            return {
                "browser_active": len(self._active),
                "browser_capacity": self.capacity,
                "browser_capacity_configured": 1,
                "browser_waiting": len(self._queue),
                "browser_admission_deferred": self._deferred,
                "browser_peak_active": self._peak,
            }
