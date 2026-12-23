"""Connection settings for the PostgreSQL adapter. No secrets are logged or embedded in messages."""
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

_SCHEMA = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


@dataclass(frozen=True)
class PostgresSettings:
    conninfo: str                         # libpq conninfo or URL; comes from the environment, never from code
    schema: str = "chajayou"              # DB_SCHEMA (R01 approval 2026-12-21)
    lock_timeout_ms: int = 5_000          # advisory lock wait; timeout -> RepositoryUnavailable (outcome stays UNKNOWN)
    idle_in_transaction_ms: int = 30_000  # releases locks of a hung client (R01: 30 s, per environment)
    statement_timeout_ms: int = 30_000
    connect_timeout_s: int = 5
    sslmode: str | None = None
    sslrootcert: str | None = None

    def __post_init__(self) -> None:
        if not _SCHEMA.fullmatch(self.schema):
            raise ValueError("DB_SCHEMA must be a lower-case SQL identifier")
        for name in ("lock_timeout_ms", "idle_in_transaction_ms", "statement_timeout_ms", "connect_timeout_s"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if self.sslmode not in (None, "verify-full"):
            raise ValueError("DB_SSLMODE must be verify-full when configured")
        if (self.sslmode == "verify-full") != bool(self.sslrootcert):
            raise ValueError("DB_SSLROOTCERT is required with DB_SSLMODE=verify-full")
        if self.sslrootcert and not Path(self.sslrootcert).is_absolute():
            raise ValueError("DB_SSLROOTCERT must be an absolute file path")

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> "PostgresSettings":
        """Per-environment settings (R01 2026-12-21: 30 s defaults, changeable per environment).

        DB_DSN (required), DB_SCHEMA, DB_LOCK_TIMEOUT_MS, DB_IDLE_IN_TRANSACTION_TIMEOUT_MS,
        DB_STATEMENT_TIMEOUT_MS, DB_CONNECT_TIMEOUT_S, DB_SSLMODE=verify-full and DB_SSLROOTCERT.
        TLS is opt-in for local development; deployments with RDS must configure both TLS settings.
        Values are never logged.
        """
        dsn = environ.get("DB_DSN")
        if not dsn:
            raise ValueError("DB_DSN is required")

        def number(name: str, default: int) -> int:
            raw = environ.get(name)
            if raw is None or raw == "":
                return default
            if not raw.isdigit():
                raise ValueError(f"{name} must be a positive integer")
            return int(raw)

        return cls(conninfo=dsn, schema=environ.get("DB_SCHEMA") or "chajayou",
                   lock_timeout_ms=number("DB_LOCK_TIMEOUT_MS", 5_000),
                   idle_in_transaction_ms=number("DB_IDLE_IN_TRANSACTION_TIMEOUT_MS", 30_000),
                   statement_timeout_ms=number("DB_STATEMENT_TIMEOUT_MS", 30_000),
                   connect_timeout_s=number("DB_CONNECT_TIMEOUT_S", 5),
                   sslmode=environ.get("DB_SSLMODE") or None,
                   sslrootcert=environ.get("DB_SSLROOTCERT") or None)

    def session_options(self) -> str:
        """libpq `options`: fixed per session so every transaction runs with the same guards."""
        return (f"-c search_path={self.schema},pg_catalog"
                f" -c lock_timeout={self.lock_timeout_ms}"
                f" -c idle_in_transaction_session_timeout={self.idle_in_transaction_ms}"
                f" -c statement_timeout={self.statement_timeout_ms}"
                " -c default_transaction_isolation=read\\ committed")
