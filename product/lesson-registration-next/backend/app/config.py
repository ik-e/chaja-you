"""Runtime settings. External execution stays off unless explicitly enabled (separate approval).

Secret values (SESSION_SECRET) come only from the environment and are never logged or defaulted.
Identity endpoints answer 503 while SESSION_SECRET / GOOGLE_CLIENT_ID are not configured.
"""
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field

_ORIGIN = re.compile(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$")


@dataclass(frozen=True)
class Settings:
    external_execution_enabled: bool = False
    trusted_origins: tuple[str, ...] = ()
    session_secret: str | None = field(default=None, repr=False)
    session_issuer: str = "chajayou"
    session_audience: str = "chajayou-web"
    google_client_id: str | None = None
    consent_policy_version: str | None = None
    cookie_secure: bool = True

    @property
    def identity_configured(self) -> bool:
        return bool(self.session_secret and self.google_client_id)


def _parse_bool(name: str, raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    if raw == "true":
        return True
    if raw == "false":
        return False
    raise ValueError(f"{name} must be exactly 'true' or 'false'")


def _parse_origins(raw: str | None) -> tuple[str, ...]:
    if raw is None:
        return ()
    origins = tuple(part.strip() for part in raw.split(","))
    for origin in origins:
        if not _ORIGIN.match(origin):
            raise ValueError(f"invalid trusted origin: {origin!r}")
    return origins


def _optional(env: Mapping[str, str], name: str) -> str | None:
    value = env.get(name)
    if value is None:
        return None
    if not value.strip():
        raise ValueError(f"{name} must not be blank")
    return value


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    secret = _optional(env, "SESSION_SECRET")
    if secret is not None and len(secret.encode("utf-8")) < 32:
        raise ValueError("SESSION_SECRET must be at least 32 bytes")
    return Settings(
        external_execution_enabled=_parse_bool("EXTERNAL_EXECUTION_ENABLED", env.get("EXTERNAL_EXECUTION_ENABLED")),
        trusted_origins=_parse_origins(env.get("TRUSTED_ORIGINS")),
        session_secret=secret,
        session_issuer=_optional(env, "SESSION_ISSUER") or "chajayou",
        session_audience=_optional(env, "SESSION_AUDIENCE") or "chajayou-web",
        google_client_id=_optional(env, "GOOGLE_CLIENT_ID"),
        consent_policy_version=_optional(env, "CONSENT_POLICY_VERSION"),
        cookie_secure=_parse_bool("COOKIE_SECURE", env.get("COOKIE_SECURE"), default=True),
    )
