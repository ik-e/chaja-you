"""Runtime settings. External execution stays off unless explicitly enabled (separate approval)."""
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass

_ORIGIN = re.compile(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$")


@dataclass(frozen=True)
class Settings:
    external_execution_enabled: bool = False
    trusted_origins: tuple[str, ...] = ()


def _parse_bool(name: str, raw: str | None) -> bool:
    if raw is None:
        return False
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


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    return Settings(
        external_execution_enabled=_parse_bool("EXTERNAL_EXECUTION_ENABLED", env.get("EXTERNAL_EXECUTION_ENABLED")),
        trusted_origins=_parse_origins(env.get("TRUSTED_ORIGINS")),
    )
