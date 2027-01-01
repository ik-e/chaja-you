"""Bounded, fail-open process-local domain telemetry. No payloads or identifiers."""
from collections import defaultdict
from contextlib import contextmanager
from functools import wraps
from threading import Lock
from time import monotonic
from math import isfinite

from app.observability.metrics import HTTP_METRICS, _BUCKETS, _escape


class ServiceMetrics:
    def __init__(self):
        self.lock = Lock()
        self.counters = defaultdict(float)
        self.histograms = defaultdict(lambda: [0] * (len(_BUCKETS) + 2))
        self.gauges = {}
        self._pending_dispatches = {}

    def count(self, name, labels=(), value=1):
        try:
            if not isfinite(value) or value < 0:
                raise ValueError("invalid counter increment")
            with self.lock:
                self.counters[name, labels] += value
        except Exception:
            HTTP_METRICS.failure()

    def duration(self, name, labels, seconds):
        try:
            with self.lock:
                values = self.histograms[name, labels]
                for i, bucket in enumerate(_BUCKETS):
                    if seconds <= bucket:
                        values[i] += 1
                values[-2] += 1
                values[-1] += max(seconds, 0)
        except Exception:
            HTTP_METRICS.failure()

    def gauge_delta(self, name, labels, delta):
        try:
            with self.lock:
                self.gauges[name, labels] = self.gauges.get((name, labels), 0) + delta
        except Exception:
            HTTP_METRICS.failure()

    def dispatch_queued(self):
        """Queue tokens stay local; only count and oldest age are exported."""
        try:
            token = object()
            with self.lock:
                self._pending_dispatches[token] = monotonic()
            return token
        except Exception:
            HTTP_METRICS.failure()
            return None

    def dispatch_finished(self, token, *, measure):
        try:
            with self.lock:
                started = self._pending_dispatches.pop(token, None)
            if started is not None and measure:
                self.duration("work_wait_seconds", (("service", "backend"),), monotonic() - started)
        except Exception:
            HTTP_METRICS.failure()

    def exposition(self, gauges=(), external_counters=()):
        def labels_text(labels):
            return "{" + ",".join(f'{k}="{_escape(v)}"' for k, v in labels) + "}" if labels else ""
        with self.lock:
            counters = {**self.counters, **dict(external_counters)}
            histograms = {k: list(v) for k, v in self.histograms.items()}
            current = {**self.gauges, **dict(gauges)}
            current["work_pending_oldest_seconds", (("service", "backend"),)] = (
                max(0.0, monotonic() - min(self._pending_dispatches.values()))
                if self._pending_dispatches else 0.0)

        lines = []
        for name in sorted({k[0] for k in counters}):
            lines.append(f"# TYPE {name} counter")
            for (metric, labels), value in sorted(counters.items()):
                if metric == name:
                    lines.append(f"{name}{labels_text(labels)} {value:g}")
        for name in sorted({k[0] for k in histograms}):
            lines.append(f"# TYPE {name} histogram")
            for (metric, labels), values in sorted(histograms.items()):
                if metric != name:
                    continue
                for bucket, count in zip((*map(str, _BUCKETS), "+Inf"), values[:-1], strict=True):
                    lines.append(f"{name}_bucket{labels_text((*labels, ('le', bucket)))} {count}")
                lines.append(f"{name}_count{labels_text(labels)} {values[-2]}")
                lines.append(f"{name}_sum{labels_text(labels)} {values[-1]:g}")
        for name in sorted({k[0] for k in current}):
            lines.append(f"# TYPE {name} gauge")
            for (metric, labels), value in sorted(current.items()):
                if metric == name and value is not None:
                    lines.append(f"{name}{labels_text(labels)} {value:g}")
        return "\n".join(lines) + "\n" if lines else ""


METRICS = ServiceMetrics()


@contextmanager
def timed(counter, histogram, labels, *, success="returned"):
    started = monotonic()
    outcome = success
    try:
        yield
    except BaseException:
        outcome = "raised"
        raise
    finally:
        tagged = (*labels, ("outcome", outcome))
        if counter:
            METRICS.count(counter, tagged)
        METRICS.duration(histogram, tagged, monotonic() - started)


def domain(module, operation):
    """Outcome denotes service return/exception, not business effect confirmation."""
    def decorate(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            with timed("domain_calls_total", "domain_duration_seconds", (("module", module), ("operation", operation))):
                return fn(*args, **kwargs)
        return wrapped
    return decorate


@contextmanager
def db_query(operation):
    started = monotonic()
    try:
        yield
    except Exception:
        METRICS.count("db_errors_total", (("operation_class", operation),))
        raise
    finally:
        METRICS.duration("db_query_duration_seconds", (("operation_class", operation),), monotonic() - started)


def sql_class(query):
    word = query.lstrip().partition(" ")[0].upper()
    return word.lower() if word in {"SELECT", "INSERT", "UPDATE", "DELETE", "WITH"} else "other"
