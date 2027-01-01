"""Dependency-free Prometheus exposition for bounded HTTP runtime metrics."""
from collections import defaultdict
from threading import Lock
from time import monotonic

_BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0)
_INF = "+Inf"


class HttpMetrics:
    def __init__(self) -> None:
        self._lock = Lock()
        self._requests: dict[tuple[str, str, str], int] = defaultdict(int)
        self._durations: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0] * (len(_BUCKETS) + 1))
        self._duration_sum: dict[tuple[str, str], float] = defaultdict(float)
        self._security_responses = defaultdict(int)
        self._inflight = 0
        self._telemetry_failures = 0

    def start(self) -> None:
        with self._lock:
            self._inflight += 1

    def finish(self, route: str, method: str, status: int, duration: float) -> None:
        # Route is always a framework route template or the bounded literal `unmatched`.
        if route == "/_internal/metrics":
            with self._lock:
                self._inflight = max(0, self._inflight - 1)
            return
        route = route if route.startswith("/") and len(route) <= 160 else "unmatched"
        method = method if method in {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"} else "OTHER"
        status_class = f"{status // 100}xx" if 100 <= status <= 599 else "5xx"
        try:
            with self._lock:
                self._inflight = max(0, self._inflight - 1)
                self._requests[(route, method, status_class)] += 1
                if status in {401, 403, 429}:
                    self._security_responses[(route, str(status))] += 1
                key = (route, method)
                for index, bucket in enumerate(_BUCKETS):
                    if duration <= bucket:
                        self._durations[key][index] += 1
                self._durations[key][-1] += 1
                self._duration_sum[key] += max(0.0, duration)
        except Exception:
            self.failure()

    def failure(self) -> None:
        try:
            with self._lock:
                self._telemetry_failures += 1
        except Exception:
            pass

    def exposition(self) -> str:
        with self._lock:
            requests = dict(self._requests)
            security = dict(self._security_responses)
            durations = {key: list(value) for key, value in self._durations.items()}
            sums = dict(self._duration_sum)
            inflight = self._inflight
            failures = self._telemetry_failures
        lines = [
            "# HELP http_requests_total Completed HTTP requests.",
            "# TYPE http_requests_total counter",
        ]
        for (route, method, status), value in sorted(requests.items()):
            lines.append(f'http_requests_total{{route="{_escape(route)}",method="{method}",status_class="{status}"}} {value}')
        lines += ["# HELP http_security_responses_total HTTP 401/403/429 responses (not security incidents).",
                  "# TYPE http_security_responses_total counter"]
        for (route, code), value in sorted(security.items()):
            lines.append(f'http_security_responses_total{{route="{_escape(route)}",status_code="{code}"}} {value}')
        lines += ["# HELP http_request_duration_seconds HTTP request duration in seconds.",
                  "# TYPE http_request_duration_seconds histogram"]
        for (route, method), values in sorted(durations.items()):
            for index, bucket in enumerate(_BUCKETS):
                lines.append(f'http_request_duration_seconds_bucket{{route="{_escape(route)}",method="{method}",le="{bucket:g}"}} {values[index]}')
            lines.append(f'http_request_duration_seconds_bucket{{route="{_escape(route)}",method="{method}",le="{_INF}"}} {values[-1]}')
            lines.append(f'http_request_duration_seconds_sum{{route="{_escape(route)}",method="{method}"}} {sums[(route, method)]:.9g}')
            lines.append(f'http_request_duration_seconds_count{{route="{_escape(route)}",method="{method}"}} {values[-1]}')
        lines += ["# HELP http_inflight_requests Requests currently being handled.",
                  "# TYPE http_inflight_requests gauge", f"http_inflight_requests{{service=\"backend\"}} {inflight}",
                  "# HELP telemetry_failures_total Failures while recording telemetry.",
                  "# TYPE telemetry_failures_total counter", f"telemetry_failures_total {failures}"]
        return "\n".join(lines) + "\n"


def _escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace('"', '\\"')


HTTP_METRICS = HttpMetrics()

