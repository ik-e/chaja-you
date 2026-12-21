"""Connection settings for the PostgreSQL adapter. No secrets are logged or embedded in messages."""
import re
from dataclasses import dataclass

_SCHEMA = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


@dataclass(frozen=True)
class PostgresSettings:
    conninfo: str                         # libpq conninfo or URL; comes from the environment, never from code
    schema: str = "chajayou"              # DB_SCHEMA (R01 approval 2026-12-21)
    lock_timeout_ms: int = 5_000          # advisory lock wait; timeout -> RepositoryUnavailable (outcome stays UNKNOWN)
    idle_in_transaction_ms: int = 30_000  # releases locks of a hung client; final value: R01 infra
    statement_timeout_ms: int = 30_000
    connect_timeout_s: int = 5

    def __post_init__(self) -> None:
        if not _SCHEMA.fullmatch(self.schema):
            raise ValueError("DB_SCHEMA must be a lower-case SQL identifier")
        for name in ("lock_timeout_ms", "idle_in_transaction_ms", "statement_timeout_ms", "connect_timeout_s"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")

    def session_options(self) -> str:
        """libpq `options`: fixed per session so every transaction runs with the same guards."""
        return (f"-c search_path={self.schema},pg_catalog"
                f" -c lock_timeout={self.lock_timeout_ms}"
                f" -c idle_in_transaction_session_timeout={self.idle_in_transaction_ms}"
                f" -c statement_timeout={self.statement_timeout_ms}"
                " -c default_transaction_isolation=read\\ committed")
