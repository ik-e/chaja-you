"""Bounded external browser HTTP observation; never retain URLs, headers, or bodies.

Request events count browser attempts (including guard rejections); response events
count observed HTTP response headers, not TCP packets or guaranteed origin hits.
Reference route.fetch is observed explicitly since it bypasses browser events.
"""
from collections import Counter
from threading import Lock
from urllib.parse import urlsplit

PLATFORMS = {
    "https://kmong.com": "kmong", "https://soomgo.com": "soomgo",
    "https://prompie.com": "prompie", "https://www.mule.co.kr": "mule",
    "https://hiphopplaya.com": "hiphopplaya", "https://hiphople.com": "hiphople",
}
LABELS = frozenset(PLATFORMS.values()) | {"other"}
SOURCES = frozenset({"browser", "reference", "direct", "recovery"})
KINDS = frozenset({"document", "subresource"})
DESTINATIONS = frozenset({"primary", "dependency", "other"})
FAILURES = frozenset({"blocked_by_client", "other"})
REQUEST = "browser_external_http_requests_total"
RESPONSE = "browser_external_http_responses_total"
FAILURE = "browser_external_http_request_failures_total"
ERROR = "browser_external_http_observation_errors_total"


def _base_labels(platform, destination, kind, source):
    return (("platform", platform), ("destination", destination), ("resource", kind), ("source", source))


class ExternalHttpMetrics:
    def __init__(self, roles, additional_hosts=None):
        self.lock = Lock()
        self.hosts = {}
        self.counters = Counter()
        self.errors = 0
        for origin, platform in PLATFORMS.items():
            self.hosts[urlsplit(origin).hostname] = (platform, "primary")
            role = roles.get(origin, {})
            for host in (*(role.get("extra_hosts") or ()), *(role.get("login_hosts") or ())):
                if host in self.hosts and self.hosts[host][0] != platform:
                    self.hosts[host] = ("other", "other")
                else:
                    self.hosts.setdefault(host, (platform, "dependency"))
        for host, platform in (additional_hosts or {}).items():
            if platform in LABELS and host not in self.hosts:
                self.hosts[host] = (platform, "dependency")
        # Seed the site-level series before the first request to make 403/429
        # increases observable even when the first scrape follows an error.
        for source in SOURCES:
            for kind in KINDS:
                for platform in LABELS:
                    destinations = ("other",) if platform == "other" else ("primary", "dependency")
                    for destination in destinations:
                        group = (platform, destination, kind, source)
                        self.counters[(REQUEST, *group, "")] = 0
                        for code in ("403", "429"):
                            self.counters[(RESPONSE, *group, code)] = 0
                        for reason in FAILURES:
                            self.counters[(FAILURE, *group, reason)] = 0

    def _record(self, name, url, resource_type, source, value=""):
        try:
            parts = urlsplit(url)
            if parts.scheme not in {"http", "https"}:
                return
            platform, destination = self.hosts.get(parts.hostname, ("other", "other"))
            kind = "document" if resource_type == "document" else "subresource"
            if source not in SOURCES:
                raise ValueError("source")
            if name == RESPONSE and (type(value) is not int or not 100 <= value <= 599):
                raise ValueError("status")
            if name == FAILURE:
                value = "blocked_by_client" if value == "net::ERR_BLOCKED_BY_CLIENT" else "other"
            with self.lock:
                self.counters[(name, platform, destination, kind, source, str(value))] += 1
        except Exception:
            with self.lock:
                self.errors += 1

    def _event(self, name, request, source, detail=""):
        try:
            self._record(name, request.url, request.resource_type, source, detail)
        except Exception:
            with self.lock:
                self.errors += 1

    def request(self, request, source="browser"):
        self._event(REQUEST, request, source)

    def response(self, request, status, source="browser"):
        self._event(RESPONSE, request, source, status)

    def failure(self, request, reason, source="browser"):
        self._event(FAILURE, request, source, reason)

    def direct_request(self, url, resource_type, source="direct"):
        self._record(REQUEST, url, resource_type, source)

    def direct_response(self, url, resource_type, status, source="direct"):
        self._record(RESPONSE, url, resource_type, source, status)

    def direct_failure(self, url, resource_type, reason="other", source="direct"):
        self._record(FAILURE, url, resource_type, source, reason)

    def install(self, context):
        """Attach once immediately after each worker context is opened; no network changes."""
        # Event payload attributes can be unavailable on a closed context. Neither
        # measurement nor registration must change browser behavior.
        def safe(fn):
            def callback(event):
                try:
                    fn(event)
                except Exception:
                    with self.lock:
                        self.errors += 1
            return callback
        try:
            if getattr(context, "_external_http_observer", None) is self:
                return
            context._external_http_observer = self
            context.on("request", safe(self.request))
            context.on("response", safe(lambda response: self.response(response.request, response.status)))
            context.on("requestfailed", safe(lambda request: self.failure(request, request.failure)))
        except Exception:
            with self.lock:
                self.errors += 1

    def snapshot(self):
        with self.lock:
            return {"rows": [list(key) + [count] for key, count in sorted(self.counters.items())], "errors": self.errors}


def context_metrics(context):
    """Optional collector for explicit network calls that do not emit browser events."""
    try:
        value = getattr(context, "_external_http_observer", None)
        return value if isinstance(value, ExternalHttpMetrics) else None
    except Exception:
        return None


def validated_counters(snapshot):
    """Validate the private worker response without ever accepting new labels."""
    if not isinstance(snapshot, dict) or set(snapshot) != {"rows", "errors"}:
        return None
    rows, errors = snapshot["rows"], snapshot["errors"]
    if not isinstance(rows, list) or not rows or len(rows) > 60000 or type(errors) is not int or errors < 0:
        return None
    output = {(ERROR, ()): errors}
    for row in rows:
        if not isinstance(row, list) or len(row) != 7:
            return None
        name, platform, destination, kind, source, detail, count = row
        if (not all(isinstance(v, str) for v in row[:-1]) or platform not in LABELS
                or destination not in DESTINATIONS or kind not in KINDS or source not in SOURCES
                or (platform == "other") != (destination == "other")
                or type(count) is not int or count < 0):
            return None
        labels = _base_labels(platform, destination, kind, source)
        if name == RESPONSE:
            if len(detail) != 3 or not detail.isascii() or not detail.isdigit() or not 100 <= int(detail) <= 599:
                return None
            labels += (("status_code", detail),)
        elif name == FAILURE:
            if detail not in FAILURES:
                return None
            labels += (("reason", detail),)
        elif name != REQUEST or detail:
            return None
        key = name, labels
        if key in output:
            return None
        output[key] = count
    return output
