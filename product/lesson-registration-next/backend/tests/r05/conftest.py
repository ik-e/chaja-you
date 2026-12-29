"""R05 adapter tests against a real PostgreSQL server.

CHAJA_DB_TEST_DSN: libpq conninfo of a server where databases may be created (e.g. "host=localhost user=postgres").
Each test session creates one throwaway database, applies database/schema/001-baseline.sql and drops it.
Without the DSN the tests are skipped, unless CHAJA_DB_REQUIRED=1 (CI), which makes them fail.
"""

import os
import uuid
from pathlib import Path

import psycopg
import pytest

from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory

SCHEMA_SQL = Path(__file__).resolve().parents[3] / "database" / "schema" / "001-baseline.sql"
DSN = os.environ.get("CHAJA_DB_TEST_DSN")


def _with_db(conninfo: str, dbname: str) -> str:
    return psycopg.conninfo.make_conninfo(conninfo, dbname=dbname)


@pytest.fixture(scope="session")
def pg_conninfo():
    if not DSN:
        if os.environ.get("CHAJA_DB_REQUIRED") == "1":
            pytest.fail("CHAJA_DB_REQUIRED=1 but CHAJA_DB_TEST_DSN is not set")
        pytest.skip("set CHAJA_DB_TEST_DSN to run R05 PostgreSQL adapter tests")
    name = f"chaja_r05_adapter_{uuid.uuid4().hex[:12]}"
    with psycopg.connect(DSN, autocommit=True) as admin:
        admin.execute(psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(name)))
    conninfo = _with_db(DSN, name)
    try:
        with psycopg.connect(conninfo, autocommit=True) as conn:
            conn.execute(SCHEMA_SQL.read_text(encoding="utf-8"))
            conn.execute("""
                CREATE SCHEMA lab;
                CREATE FUNCTION lab.fail_at_commit() RETURNS trigger LANGUAGE plpgsql AS
                  $$ BEGIN RAISE EXCEPTION 'lab deferred failure'; END $$;
                CREATE FUNCTION lab.slow_commit() RETURNS trigger LANGUAGE plpgsql AS
                  $$ BEGIN PERFORM pg_sleep(3); RETURN NULL; END $$;
                CREATE TABLE lab.fail_on_commit(x int);
                CREATE TABLE lab.slow_on_commit(x int);
                CREATE CONSTRAINT TRIGGER fail AFTER INSERT ON lab.fail_on_commit
                  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION lab.fail_at_commit();
                CREATE CONSTRAINT TRIGGER slow AFTER INSERT ON lab.slow_on_commit
                  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION lab.slow_commit();
            """)
        yield conninfo
    finally:
        with psycopg.connect(DSN, autocommit=True) as admin:
            admin.execute(
                psycopg.sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                    psycopg.sql.Identifier(name)
                )
            )


@pytest.fixture
def settings(pg_conninfo):
    return PostgresSettings(conninfo=pg_conninfo, lock_timeout_ms=1_000)


@pytest.fixture
def factory(settings):
    return PostgresUnitOfWorkFactory(settings)


@pytest.fixture
def raw(pg_conninfo):
    """Independent autocommit connection to observe committed state."""
    with psycopg.connect(pg_conninfo, autocommit=True) as conn:
        conn.execute("SET search_path = chajayou, pg_catalog")
        yield conn


@pytest.fixture
def account(factory):
    """A committed account; returns its id."""
    with factory() as uow:
        row = uow.accounts.create(f"sub-{uuid.uuid4().hex[:12]}")
        assert uow.commit().value == "committed"
    return row.id
