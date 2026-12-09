"""PostgreSQL storage for the original H1-H9 routes and lesson compatibility routes."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import secrets

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
LEGACY_SCHEMA = "lesson_registration_legacy"


class Store:
    def __init__(self, dsn: str, *, schema: str = LEGACY_SCHEMA) -> None:
        if not dsn:
            raise ValueError("a PostgreSQL DSN is required")
        self.dsn, self.schema = dsn, schema
        with self.connect() as conn, tx(conn):
            self.execution_scope = (conn.info.hostaddr or conn.info.host, conn.info.port, conn.info.dbname, schema)
            conn.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(self.schema)))
            conn.execute(SCHEMA)
            conn.execute(
                "INSERT INTO meta(key, value) VALUES ('cursor_secret', %s) ON CONFLICT (key) DO NOTHING",
                (secrets.token_hex(32),),
            )

    @contextmanager
    def connect(self) -> Iterator[psycopg.Connection]:
        with psycopg.connect(self.dsn, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(self.schema)))
            yield conn

    def cursor_secret(self) -> bytes:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM meta WHERE key='cursor_secret'").fetchone()
            return bytes.fromhex(row["value"])


@contextmanager
def tx(conn: psycopg.Connection) -> Iterator[psycopg.Connection]:
    # The original storage serialized writes. Keep the lock scoped to the legacy schema
    # so read/check/write sequences and insertion ordering keep the same guarantees.
    with conn.transaction():
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(current_setting('search_path'), 0))")
        yield conn


def next_seq(conn: psycopg.Connection, table: str) -> int:
    """Monotonic insertion order for rows with the same timestamp."""
    if table not in {"sources", "registrations"}:
        raise ValueError(table)
    row = conn.execute(sql.SQL("SELECT COALESCE(MAX(seq), 0) + 1 AS n FROM {}").format(sql.Identifier(table))).fetchone()
    return int(row["n"])
