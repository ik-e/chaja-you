"""Runtime settings. External execution stays off unless explicitly enabled (separate approval).

Secret values (SESSION_SECRET) come only from the environment and are never logged or defaulted.
Identity endpoints answer 503 while SESSION_SECRET / GOOGLE_CLIENT_ID are not configured.
"""
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

_ORIGIN = re.compile(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$")


@dataclass(frozen=True)
class Settings:
    external_execution_enabled: bool = False
    reference_observation_enabled: bool = False
    reference_public_pages: tuple[str, ...] = ()
    trusted_origins: tuple[str, ...] = ()
    session_secret: str | None = field(default=None, repr=False)
    session_issuer: str = "chajayou"
    session_audience: str = "chajayou-web"
    google_client_id: str | None = None
    openai_api_key: str | None = field(default=None, repr=False)
    openai_model: str | None = None
    w03_max_input_tokens: int | None = None
    w03_max_output_tokens: int | None = None
    ma_max_input_tokens: int | None = None
    ma_max_output_tokens: int | None = None
    metrics_bearer_token: str | None = field(default=None, repr=False)
    consent_policy_version: str | None = None
    ai_transfer_policy_version: str | None = None
    cookie_secure: bool = True
    materials_base_url: str | None = None
    upload_grant_budget_bytes: int | None = None
    upload_max_pixels: int = 20_000_000
    upload_max_bytes: int = 10 * 1024 * 1024
    upload_max_video_bytes: int = 500 * 1024 * 1024
    upload_allowed_types: tuple[str, ...] = ("image/png", "image/jpeg", "image/gif", "image/webp", "video/mp4")
    upload_grant_ttl_seconds: int = 300
    file_cleanup_grace_seconds: int = 3600
    read_url_ttl_seconds: int = 60
    preparation_ttl_seconds: int = 1800
    work_recovery_sweep_seconds: int = 60
    remote_viewer_max_sessions: int = 1

    def __post_init__(self) -> None:
        if self.ai_transfer_policy_version is not None and not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", self.ai_transfer_policy_version):
            raise ValueError("AI_TRANSFER_POLICY_VERSION must be a safe notice version")
        if self.file_cleanup_grace_seconds <= self.upload_grant_ttl_seconds:
            raise ValueError("FILE_CLEANUP_GRACE_SECONDS must exceed UPLOAD_GRANT_TTL_SECONDS")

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


_BASE_URL = re.compile(r"^https://[A-Za-z0-9.-]+(:\d{1,5})?(/[A-Za-z0-9._~-]+)*$")


def _parse_positive(name: str, raw: str | None, default: int) -> int:
    if raw is None:
        return default
    if not raw.isdigit() or int(raw) < 1:
        raise ValueError(f"{name} must be a positive integer")
    return int(raw)


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    secret = _optional(env, "SESSION_SECRET")
    if secret is not None and len(secret.encode("utf-8")) < 32:
        raise ValueError("SESSION_SECRET must be at least 32 bytes")
    base_url = _optional(env, "MATERIALS_BASE_URL")
    if base_url is not None and not _BASE_URL.match(base_url):
        raise ValueError("MATERIALS_BASE_URL must be an https URL without trailing slash, query or fragment")
    types = _optional(env, "UPLOAD_ALLOWED_TYPES")
    metrics_token = _optional(env, "METRICS_BEARER_TOKEN")
    metrics_token_file = _optional(env, "METRICS_BEARER_TOKEN_FILE")
    if metrics_token is not None and metrics_token_file is not None:
        raise ValueError("configure only one metrics bearer token source")
    if metrics_token_file is not None:
        try:
            metrics_token = Path(metrics_token_file).read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            raise ValueError("METRICS_BEARER_TOKEN_FILE cannot be read") from None
        if not metrics_token:
            raise ValueError("METRICS_BEARER_TOKEN_FILE must not be empty")
    if metrics_token is not None and len(metrics_token.encode("utf-8")) < 32:
        raise ValueError("METRICS_BEARER_TOKEN must be at least 32 bytes")
    openai_key = _optional(env, "OPENAI_API_KEY")
    openai_key_file = _optional(env, "OPENAI_API_KEY_FILE")
    if openai_key is not None and openai_key_file is not None:
        raise ValueError("configure only one OpenAI API key source")
    if openai_key_file is not None:
        try:
            openai_key = Path(openai_key_file).read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            raise ValueError("OPENAI_API_KEY_FILE cannot be read") from None
        if not openai_key:
            raise ValueError("OPENAI_API_KEY_FILE must not be empty")
    openai_model = _optional(env, "OPENAI_MODEL")
    if openai_key is not None and openai_model is None:
        raise ValueError("OPENAI_MODEL is required when an OpenAI API key is configured")
    def profile_limits(agent):
        input_name, output_name = f"{agent}_MAX_INPUT_TOKENS", f"{agent}_MAX_OUTPUT_TOKENS"
        # Blank compose values are disabled, never silently assigned a budget.
        inp, out = env.get(input_name) or None, env.get(output_name) or None
        if (inp is None) != (out is None):
            raise ValueError(f"configure both {input_name} and {output_name}")
        return ((_parse_positive(input_name, inp, 1), _parse_positive(output_name, out, 1))
                if inp is not None else (None, None))
    w03_limits, ma_limits = (profile_limits(agent) for agent in ("W03", "MA"))
    return Settings(
        materials_base_url=base_url,
        upload_grant_budget_bytes=(_parse_positive("UPLOAD_GRANT_BUDGET_BYTES", env["UPLOAD_GRANT_BUDGET_BYTES"], 1)
                                   if "UPLOAD_GRANT_BUDGET_BYTES" in env else None),
        upload_max_pixels=_parse_positive("UPLOAD_MAX_PIXELS", env.get("UPLOAD_MAX_PIXELS"), Settings.upload_max_pixels),
        upload_max_bytes=_parse_positive("UPLOAD_MAX_BYTES", env.get("UPLOAD_MAX_BYTES"), 10 * 1024 * 1024),
        upload_max_video_bytes=_parse_positive(
            "UPLOAD_MAX_VIDEO_BYTES", env.get("UPLOAD_MAX_VIDEO_BYTES"), 500 * 1024 * 1024),
        upload_allowed_types=tuple(t.strip() for t in types.split(",")) if types else Settings.upload_allowed_types,
        upload_grant_ttl_seconds=_parse_positive("UPLOAD_GRANT_TTL_SECONDS", env.get("UPLOAD_GRANT_TTL_SECONDS"), 300),
        file_cleanup_grace_seconds=_parse_positive("FILE_CLEANUP_GRACE_SECONDS", env.get("FILE_CLEANUP_GRACE_SECONDS"), 3600),
        read_url_ttl_seconds=_parse_positive("READ_URL_TTL_SECONDS", env.get("READ_URL_TTL_SECONDS"), 60),
        preparation_ttl_seconds=_parse_positive("PREPARATION_TTL_SECONDS", env.get("PREPARATION_TTL_SECONDS"), 1800),
        work_recovery_sweep_seconds=_parse_positive(
            "WORK_RECOVERY_SWEEP_SECONDS", env.get("WORK_RECOVERY_SWEEP_SECONDS"), 60),
        remote_viewer_max_sessions=_parse_positive(
            "REMOTE_VIEWER_MAX_SESSIONS", env.get("REMOTE_VIEWER_MAX_SESSIONS"), 1),
        external_execution_enabled=_parse_bool("EXTERNAL_EXECUTION_ENABLED", env.get("EXTERNAL_EXECUTION_ENABLED")),
        reference_observation_enabled=_parse_bool("REFERENCE_OBSERVATION_ENABLED", env.get("REFERENCE_OBSERVATION_ENABLED")),
        reference_public_pages=tuple(x.strip() for x in env.get("BROWSER_REFERENCE_PUBLIC_PAGES", "").split(",") if x.strip()),
        trusted_origins=_parse_origins(env.get("TRUSTED_ORIGINS")),
        session_secret=secret,
        session_issuer=_optional(env, "SESSION_ISSUER") or "chajayou",
        session_audience=_optional(env, "SESSION_AUDIENCE") or "chajayou-web",
        google_client_id=_optional(env, "GOOGLE_CLIENT_ID"),
        openai_api_key=openai_key,
        openai_model=openai_model,
        w03_max_input_tokens=w03_limits[0],
        w03_max_output_tokens=w03_limits[1],
        ma_max_input_tokens=ma_limits[0],
        ma_max_output_tokens=ma_limits[1],
        metrics_bearer_token=metrics_token,
        consent_policy_version=_optional(env, "CONSENT_POLICY_VERSION"),
        ai_transfer_policy_version=env.get("AI_TRANSFER_POLICY_VERSION") or None,
        cookie_secure=_parse_bool("COOKIE_SECURE", env.get("COOKIE_SECURE"), default=True),
    )
