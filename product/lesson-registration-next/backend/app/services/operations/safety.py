"""Payload safety guard for Operations records.

Denies credential-like keys and secret-bearing URLs recursively. This is the minimum guard; per-action
recursive allowlists (OPERATIONS-DATA-CONTRACT-V02 safeProjection) are added with each action's projection.
Error messages carry the JSON location only, never the offending value.
"""

import re
from typing import Any
from urllib.parse import parse_qsl, urlsplit

_FORBIDDEN_KEY_PARTS = (
    "credential",
    "cookie",
    "token",
    "password",
    "secret",
    "authorization",
    "googleproof",
    "presign",
    "signature",
    "viewer_url",
    "grant",
)
# Exact parameter names (after lowercasing and '-'->'_') plus signed-URL vendor prefixes.
# Exact matching avoids rejecting legitimate business URLs such as ?keyword= or ?author=.
_SECRET_QUERY_NAMES = frozenset(
    {
        "signature",
        "sig",
        "token",
        "access_token",
        "id_token",
        "refresh_token",
        "auth",
        "authorization",
        "password",
        "passwd",
        "secret",
        "client_secret",
        "credential",
        "credentials",
        "key",
        "api_key",
        "apikey",
        "session",
        "sessionid",
        "jwt",
        "code",
    }
)
_SECRET_QUERY_PREFIXES = ("x_amz_", "x_goog_", "x_ms_")
_URL_START = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")


class UnsafePayload(ValueError):
    def __init__(self, location: str, reason: str):
        super().__init__(f"unsafe payload at '{location}': {reason}")
        self.location = location


def is_safe_business_url(url: str) -> bool:
    """HTTP(S), no userinfo, no fragment, no whitespace, no secret/signed/auth query parameters."""
    if not isinstance(url, str) or any(c.isspace() for c in url) or "\\" in url:
        return False
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    if parts.username is not None or parts.password is not None or "@" in parts.netloc:
        return False
    if parts.fragment or url.endswith("#"):
        return False
    for name, _ in parse_qsl(parts.query, keep_blank_values=True):
        normalized = name.lower().replace("-", "_")
        if normalized in _SECRET_QUERY_NAMES or normalized.startswith(_SECRET_QUERY_PREFIXES):
            return False
    return True


def _key_forbidden(key: str) -> bool:
    normalized = key.lower().replace("-", "_")
    return any(
        part in normalized.replace("_", "") or part in normalized for part in _FORBIDDEN_KEY_PARTS
    )


def assert_safe_payload(data: Any, location: str = "") -> None:
    if isinstance(data, dict):
        for key, value in data.items():
            child = f"{location}/{key}" if location else str(key)
            if _key_forbidden(str(key)):
                raise UnsafePayload(child, "forbidden key")
            assert_safe_payload(value, child)
    elif isinstance(data, list):
        for index, value in enumerate(data):
            assert_safe_payload(value, f"{location}/{index}" if location else str(index))
    elif isinstance(data, str) and _URL_START.match(data) and not is_safe_business_url(data):
        raise UnsafePayload(location, "unsafe url")
