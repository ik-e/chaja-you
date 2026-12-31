"""Privacy-safe, bounded request/response metadata for external HTTP diagnosis.

No query, raw URL/path, headers, body, cookies, tokens, account/work IDs or
arbitrary exception/provider strings. The identifier is generated for the
observed HTTP event only. Auth classification is a hint, not a proof of refresh.
"""
from collections import OrderedDict
import json
import logging
from threading import Lock
from time import monotonic
from urllib.parse import urlsplit
from uuid import uuid4

METHODS = frozenset({"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "OTHER"})
AUTH_SEGMENTS = frozenset({"auth", "authentication", "authorize", "oauth", "oauth2", "oidc", "token", "tokens", "refresh", "refresh-token", "refresh_token", "refreshtoken", "refresh-access-token", "token-refresh", "session-refresh", "reauth", "renewal", "authenticate", "access-token", "access_token", "accesstoken", "web-token", "web_token", "reissue", "renew", "session", "sessions", "login", "logout", "signin", "sign-in", "sso", "passkeys", "jwt", "login_security", "loginguard", "login_check.php"})
SAFE_SEGMENTS = AUTH_SEGMENTS | frozenset({"api", "api2", "api3", "accounts", "account", "users", "user", "begin", "complete", "status", "check", "callback", "email", "web-socket", "websocket", "v1", "v2", "v3", "v4", "g2", "bbs", "me", "info", "verify", "validate", "service", "services", "profile", "profiles", "my-gigs"})
ROUTE_CLASSES = frozenset({"auth_candidate", "api", "document", "other"})
TRACE_TYPES = frozenset({"document", "xhr", "fetch"})
GUARDS = frozenset({"read_only", "viewer", "write"})
GUARD_REASONS = frozenset({"allowed", "method_not_read", "host_outside_scope", "media_omitted", "editor_scope_denied"})


def safe_method(value):
    method = value.upper() if isinstance(value, str) else "OTHER"
    return method if method in METHODS else "OTHER"


def safe_route(url, resource):
    """Preserve only fixed reviewed vocabulary, mask every other path segment.

    No percent-decoding or query processing: encoded identifiers remain masked.
    """
    parts = urlsplit(url)
    raw_path = parts.path[:2048]
    segments = [s.lower() for s in raw_path.split("/") if s]
    if len(parts.path) > len(raw_path):
        segments.append(":redacted")
    known = [s if s in SAFE_SEGMENTS else ":redacted" for s in segments[:12]]
    # Exact, observed native quote routes only. Never reveal individual IDs,
    # arbitrary host paths, queries or response content.
    if parts.hostname=="api.soomgo.com" and segments[:3]==["v2","quote","bookmarks"]:
        known[1:3]=["quote","bookmarks"]
    if parts.hostname=="soomgo.com" and segments==["mypage","quote-template"]:
        known=["mypage","quote-template"]
    if len(segments) > 12:
        known.append(":redacted")
    category = ("auth_candidate" if any(s in AUTH_SEGMENTS for s in segments)
                else "api" if resource in {"xhr", "fetch"} or any(s in {"api", "api2", "api3"} for s in segments)
                else "document" if resource == "document" else "other")
    return "/" + "/".join(known), category


class ExternalHttpTrace:
    MAX_ACTIVE = 2048
    MAX_EVENTS_PER_MINUTE = 1800

    def __init__(self, clock=monotonic):
        self.clock = clock
        self.lock = Lock()
        self.active = OrderedDict()
        self.interval = int(clock() // 60)
        self.emitted = 0
        self.dropped = 0

    def begin(self, key, metadata):
        if metadata is None:
            return None
        entry = {**metadata, "request_id": uuid4().hex[:20], "started": self.clock()}
        with self.lock:
            if key in self.active:
                return self.active[key]
            if len(self.active) >= self.MAX_ACTIVE:
                self.active.popitem(last=False)
                self.dropped += 1
            self.active[key] = entry
        self._emit(entry, "request")
        return entry

    def event(self, key, metadata, kind, **details):
        if metadata is None:
            return
        with self.lock:
            entry = self.active.get(key)
            if entry is None:
                self.dropped += 1
            if kind == "failed":
                self.active.pop(key, None)
        if entry is None:
            # Direct fetch or unusual event ordering may not have a browser
            # request event. Never fabricate a correlated earlier request.
            entry = {**metadata, "request_id": uuid4().hex[:20], "started": self.clock(), "correlation_missing": True}
        self._emit(entry, kind, **details)

    def finish(self, key):
        with self.lock:
            self.active.pop(key, None)

    def _emit(self, entry, kind, **details):
        now = self.clock()
        with self.lock:
            interval = int(now // 60)
            if interval != self.interval:
                self.interval, self.emitted = interval, 0
            if self.emitted >= self.MAX_EVENTS_PER_MINUTE:
                self.dropped += 1
                return
            self.emitted += 1
        record = {k: v for k, v in entry.items() if k != "started"}
        record.update(event=kind, elapsed_ms=round(max(0, now - entry["started"]) * 1000), **details)
        logging.getLogger("uvicorn.error").info("external_http_event %s", json.dumps(record, separators=(",", ":"), sort_keys=True))

    def dropped_count(self):
        with self.lock:
            return self.dropped
