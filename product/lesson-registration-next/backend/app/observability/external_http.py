"""Bounded external browser HTTP observation; never retain URLs, headers, or bodies.

Request events count browser attempts (including guard rejections); response events
count observed HTTP response headers, not TCP packets or guaranteed origin hits.
Reference route.fetch is observed explicitly since it bypasses browser events.
"""
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from threading import Lock
from urllib.parse import urlsplit

from app.observability.external_http_trace import (
    ExternalHttpTrace, METHODS, ROUTE_CLASSES, GUARDS, GUARD_REASONS, TRACE_TYPES, safe_method, safe_route,
)

PLATFORMS = {
    "https://kmong.com": "kmong", "https://soomgo.com": "soomgo",
    "https://prompie.com": "prompie", "https://www.mule.co.kr": "mule",
    "https://hiphopplaya.com": "hiphopplaya", "https://hiphople.com": "hiphople",
}
LABELS = frozenset(PLATFORMS.values()) | {"other"}
SOURCES = frozenset({"browser", "reference", "direct", "recovery"})
KINDS = frozenset({"document", "subresource"})
DESTINATIONS = frozenset({"primary", "dependency", "login_only", "other"})
FAILURES = frozenset({"blocked_by_client", "other"})
REQUEST = "browser_external_http_requests_total"
RESPONSE = "browser_external_http_responses_total"
FAILURE = "browser_external_http_request_failures_total"
ERROR = "browser_external_http_observation_errors_total"
METHOD = "browser_external_http_methods_total"
GUARD = "browser_external_http_guard_decisions_total"
DROPPED = "browser_external_http_trace_dropped_total"


def _base_labels(platform, destination, kind, source):
    return (("platform", platform), ("destination", destination), ("resource", kind), ("source", source))


class ExternalHttpMetrics:
    def __init__(self, roles, additional_hosts=None):
        self.lock = Lock()
        self.hosts = {}
        self.counters = Counter()
        self.errors = 0
        self.trace = ExternalHttpTrace()
        for origin, platform in PLATFORMS.items():
            self.hosts[urlsplit(origin).hostname] = (platform, "primary")
            role = roles.get(origin, {})
            login_hosts = frozenset(role.get("login_hosts") or ())
            for host in (*(role.get("extra_hosts") or ()), *login_hosts):
                if host in self.hosts and self.hosts[host][0] != platform:
                    self.hosts[host] = ("other", "other")
                else:
                    self.hosts.setdefault(host, (platform, "login_only" if host in login_hosts else "dependency"))
        for host, platform in (additional_hosts or {}).items():
            if platform in LABELS and host not in self.hosts:
                self.hosts[host] = (platform, "dependency")
        # Seed the site-level series before the first request to make 403/429
        # increases observable even when the first scrape follows an error.
        for source in SOURCES:
            for kind in KINDS:
                for platform in LABELS:
                    destinations = ("other",) if platform == "other" else frozenset(dest for owner, dest in self.hosts.values() if owner == platform)
                    for destination in destinations:
                        group = (platform, destination, kind, source)
                        self.counters[(REQUEST, *group, "")] = 0
                        if source == "browser":
                            for method in METHODS:
                                self.counters[(METHOD, *group, method)] = 0
                            for method in ("GET", "POST"):
                                for reason in ("method_not_read", "host_outside_scope", "allowed"):
                                    self.counters[(GUARD, *group, f"{method}|read_only|{reason}|auth_candidate")] = 0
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

    def _metadata(self, url, resource, method, source):
        parts = urlsplit(url)
        if parts.scheme not in {"http", "https"}:
            return None
        host = parts.hostname
        platform, destination = self.hosts.get(host, ("other", "other"))
        path, category = safe_route(url, resource)
        if destination == "login_only":
            category = "auth_candidate"
        if resource not in TRACE_TYPES and category != "auth_candidate":
            return None  # all subresources still contribute aggregate counters
        return {"platform": platform, "destination": destination, "host": host if host in self.hosts else "other",
                "method": safe_method(method), "path_template": path, "route_class": category,
                "resource": resource if resource in TRACE_TYPES else "other", "source": source}

    def _event(self, name, request, source, detail="", retry_after_seconds=None):
        try:
            url, resource = request.url, request.resource_type
            self._record(name, url, resource, source, detail)
            method = safe_method(getattr(request, "method", None))
            metadata = self._metadata(url, resource, method, source)
            key = source, id(request)
            if name == REQUEST:
                self._record(METHOD, url, resource, source, method)
                self.trace.begin(key, metadata)
            elif name == RESPONSE and type(detail) is int and 100 <= detail <= 599:
                details = {"status": detail}
                if detail == 429 and retry_after_seconds is not None:
                    details["retry_after_seconds"] = retry_after_seconds
                self.trace.event(key, metadata, "response", **details)
                if source != "browser":
                    self.trace.finish(key)
            elif name == FAILURE:
                reason = "blocked_by_client" if detail == "net::ERR_BLOCKED_BY_CLIENT" else "other"
                self.trace.event(key, metadata, "failed", reason=reason)
        except Exception:
            with self.lock:
                self.errors += 1

    def guard(self, request, guard, reason):
        """Record a decision, not proof of request transmission or authentication."""
        try:
            if guard not in GUARDS or reason not in GUARD_REASONS:
                raise ValueError("guard decision")
            method = safe_method(request.method)
            _, category = safe_route(request.url, request.resource_type)
            if self.hosts.get(urlsplit(request.url).hostname, ("other", "other"))[1] == "login_only":
                category = "auth_candidate"
            self._record(GUARD, request.url, request.resource_type, "browser", f"{method}|{guard}|{reason}|{category}")
            metadata = self._metadata(request.url, request.resource_type, method, "browser")
            key = "browser", id(request)
            self.trace.begin(key, metadata)
            self.trace.event(key, metadata, "guard", guard=guard, decision="allowed" if reason == "allowed" else "blocked", reason=reason)
        except Exception:
            with self.lock:
                self.errors += 1

    def request(self, request, source="browser"):
        self._event(REQUEST, request, source)

    def response(self, request, status, source="browser", retry_after_seconds=None):
        self._event(RESPONSE, request, source, status, retry_after_seconds)

    def _browser_response(self, response):
        status = response.status
        retry_after = None
        # This is the only response header inspected for telemetry. Its raw
        # value is never stored, and no request is made to retrieve it.
        if status == 429:
            try:
                retry_after = safe_retry_after(response.header_value("retry-after"))
            except Exception:
                pass
        self.response(response.request, status, retry_after_seconds=retry_after)

    def failure(self, request, reason, source="browser"):
        self._event(FAILURE, request, source, reason)

    def direct_request(self, url, resource_type, source="direct"):
        self._record(REQUEST, url, resource_type, source)
        self._record(METHOD, url, resource_type, source, "GET")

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
            context.on("response", safe(self._browser_response))
            context.on("requestfailed", safe(lambda request: self.failure(request, request.failure)))
            context.on("requestfinished", safe(lambda request: self.trace.finish(("browser", id(request)))))
        except Exception:
            with self.lock:
                self.errors += 1

    def snapshot(self):
        with self.lock:
            return {"rows": [list(key) + [count] for key, count in sorted(self.counters.items())], "errors": self.errors, "trace_dropped": self.trace.dropped_count()}


def safe_retry_after(value, now=None):
    """Return bounded Retry-After seconds, never the raw header or arbitrary text."""
    if not isinstance(value, str) or not value or len(value) > 80:
        return None
    raw = value.strip()
    try:
        if raw.isascii() and raw.isdigit():
            seconds = int(raw)
        else:
            date = parsedate_to_datetime(raw)
            if date.tzinfo is None:
                return None
            seconds = max(0, round((date - (now or datetime.now(timezone.utc))).total_seconds()))
        return seconds if 0 <= seconds <= 31 * 86400 else None
    except (ValueError, TypeError, OverflowError):
        return None


def context_metrics(context):
    """Optional collector for explicit network calls that do not emit browser events."""
    try:
        value = getattr(context, "_external_http_observer", None)
        return value if isinstance(value, ExternalHttpMetrics) else None
    except Exception:
        return None


def validated_counters(snapshot):
    """Validate the private worker response without ever accepting new labels."""
    if not isinstance(snapshot, dict) or set(snapshot) != {"rows", "errors", "trace_dropped"}:
        return None
    rows, errors, dropped = snapshot["rows"], snapshot["errors"], snapshot["trace_dropped"]
    if not isinstance(rows, list) or not rows or len(rows) > 60000 or type(errors) is not int or errors < 0 or type(dropped) is not int or dropped < 0:
        return None
    output = {(ERROR, ()): errors, (DROPPED, ()): dropped}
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
        elif name == METHOD:
            if detail not in METHODS:
                return None
            labels += (("method", detail),)
        elif name == GUARD:
            parts = detail.split("|")
            if len(parts) != 4 or source != "browser":
                return None
            method, guard, reason, category = parts
            if method not in METHODS or guard not in GUARDS or reason not in GUARD_REASONS or category not in ROUTE_CLASSES:
                return None
            labels += (("method", method), ("guard", guard), ("reason", reason), ("route_class", category),
                       ("decision", "allowed" if reason == "allowed" else "blocked"))
        elif name != REQUEST or detail:
            return None
        key = name, labels
        if key in output:
            return None
        output[key] = count
    return output
