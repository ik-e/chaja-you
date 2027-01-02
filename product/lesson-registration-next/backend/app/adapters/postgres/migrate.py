"""Apply the one approved empty-database baseline, then fail closed on drift."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

from app.adapters.postgres.settings import PostgresSettings

SCHEMA_VERSION = 12
SCHEMA_FILE = Path(__file__).with_name("schema_v12.sql")
SCHEMA_SHA256 = "9be988bf0cce2c91f2324407ce45488cfee6d8649aba45bbd1882ebf481c7137"
MATERIAL_PURPOSE_VERSION = 13
MATERIAL_PURPOSE_FILE = Path(__file__).with_name("schema_v13_material_purpose.sql")
MATERIAL_PURPOSE_SHA256 = "60ac6c8ca4a32b788b73e74fcfee7d3165a4c7edd2a378cb6a62ab8bc4dc90b3"
MATERIAL_FILENAME_VERSION = 14
MATERIAL_FILENAME_FILE = Path(__file__).with_name("schema_v14_material_filename.sql")
MATERIAL_FILENAME_SHA256 = "afc16138e36710bdbfbfce752f2afab29cd779d8912744fa8784c27fc40bae9a"
CURRICULUM_STAGE_VERSION = 15
CURRICULUM_STAGE_FILE = Path(__file__).with_name("schema_v15_curriculum_stage.sql")
CURRICULUM_STAGE_SHA256 = "c7f486f20eb6fb6b321fbc2bce88bba69f4961e98f880dfcb6ed1f6b420e6c04"
SCHEMA_NAME = "chajayou"
_ROLE = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


def _ddl() -> str:
    raw = SCHEMA_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SCHEMA_SHA256:
        raise RuntimeError("pinned V12 schema digest does not match")
    sql = raw.decode("utf-8")
    sql = re.sub(r"\A\s*BEGIN\s*;", "", sql, count=1, flags=re.IGNORECASE)
    sql = re.sub(r"COMMIT\s*;\s*\Z", "", sql, count=1, flags=re.IGNORECASE)
    return sql


def _material_purpose_ddl() -> str:
    raw = MATERIAL_PURPOSE_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MATERIAL_PURPOSE_SHA256:
        raise RuntimeError("pinned material purpose migration digest does not match")
    return raw.decode("utf-8")


def _material_filename_ddl() -> str:
    raw = MATERIAL_FILENAME_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MATERIAL_FILENAME_SHA256:
        raise RuntimeError("pinned material filename migration digest does not match")
    return raw.decode("utf-8")


def _curriculum_stage_ddl() -> str:
    raw=CURRICULUM_STAGE_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=CURRICULUM_STAGE_SHA256:
        raise RuntimeError("pinned curriculum stage migration digest does not match")
    return raw.decode("utf-8")


def _ensure_app_role(settings: PostgresSettings, app_dsn: str) -> None:
    credentials = conninfo_to_dict(app_dsn)
    app_role = credentials.get("user", "")
    app_password = credentials.get("password", "")
    migration_user = conninfo_to_dict(settings.conninfo).get("user", "")
    if (not _ROLE.fullmatch(app_role) or not app_password or app_role == migration_user
            or credentials.get("dbname") != conninfo_to_dict(settings.conninfo).get("dbname")):
        raise RuntimeError("application and migration database identities must be separate")
    tls = ({"sslmode": settings.sslmode, "sslrootcert": settings.sslrootcert}
           if settings.sslmode else {})
    with psycopg.connect(settings.conninfo, connect_timeout=settings.connect_timeout_s,
                         autocommit=False, **tls) as conn:
        with conn.transaction():
            row = conn.execute(
                "SELECT rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit,rolcanlogin FROM pg_roles WHERE rolname=%s",
                (app_role,),
            ).fetchone()
            if row is not None:
                memberships = conn.execute(
                    "SELECT EXISTS(SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname=%s))",
                    (app_role,),
                ).fetchone()[0]
                if any(row[:6]) or not row[6] or memberships:
                    raise RuntimeError("existing application role has elevated or inherited privileges or cannot log in")
                # RDS PostgreSQL's administrative role is not a true superuser.
                # Even specifying NOSUPERUSER on an existing non-superuser is
                # rejected. Verify all fixed predicates above, then change only
                # its password (same configured credential on repeated deploy).
                conn.execute(sql.SQL(
                    "ALTER ROLE {} PASSWORD {}"
                ).format(sql.Identifier(app_role), sql.Literal(app_password)))
            else:
                conn.execute(sql.SQL(
                    "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD {}"
                ).format(sql.Identifier(app_role), sql.Literal(app_password)))
            conn.execute("REVOKE ALL ON SCHEMA chajayou FROM PUBLIC")
            conn.execute(sql.SQL("GRANT USAGE ON SCHEMA chajayou TO {}")
                         .format(sql.Identifier(app_role)))
            for table, privileges in (
                ("accounts", "SELECT,INSERT,UPDATE"),
                ("lessons", "SELECT,INSERT,UPDATE"),
                ("platforms", "SELECT,INSERT,UPDATE"),
                ("operations", "SELECT,INSERT"),
            ):
                conn.execute(sql.SQL("GRANT " + privileges + " ON TABLE chajayou.{} TO {}")
                             .format(sql.Identifier(table), sql.Identifier(app_role)))
            conn.execute(sql.SQL("GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA chajayou TO {}")
                         .format(sql.Identifier(app_role)))


def apply_baseline(settings: PostgresSettings, app_dsn: str) -> str:
    """Return applied/already-current. Never adopts an untracked or partially existing schema."""
    tls = ({"sslmode": settings.sslmode, "sslrootcert": settings.sslrootcert}
           if settings.sslmode else {})
    with psycopg.connect(settings.conninfo, connect_timeout=settings.connect_timeout_s,
                         autocommit=False, **tls) as conn:
        with conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                         ("chajayou:deployment:schema-baseline",))
            row = conn.execute(
                "SELECT to_regclass(%s)", (f"{SCHEMA_NAME}.schema_migrations",)
            ).fetchone()
            if row and row[0] is not None:
                conn.execute(f"SET LOCAL search_path={SCHEMA_NAME},pg_catalog")
                versions = conn.execute(
                    "SELECT version,sha256 FROM schema_migrations ORDER BY version"
                ).fetchall()
                baseline = [(SCHEMA_VERSION, SCHEMA_SHA256)]
                current = baseline + [(MATERIAL_PURPOSE_VERSION, MATERIAL_PURPOSE_SHA256)]
                previous = current + [(MATERIAL_FILENAME_VERSION, MATERIAL_FILENAME_SHA256)]
                latest = previous + [(CURRICULUM_STAGE_VERSION,CURRICULUM_STAGE_SHA256)]
                if versions not in (baseline, current, previous, latest):
                    raise RuntimeError("database migration history differs from the pinned migration sequence")
                result = ("already-current" if versions == latest else
                          "upgrade-curriculum-stage" if versions == previous else
                          "upgrade-material-filename" if versions == current else "upgrade-material-purpose")
            else:
                result = None

            if result is None:
                exists = conn.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname=%s)",
                    (SCHEMA_NAME,),
                ).fetchone()[0]
                if exists:
                    raise RuntimeError("untracked chajayou schema exists; refusing implicit adoption")

                conn.execute(_ddl(), prepare=False)
                conn.execute(
                    "CREATE TABLE chajayou.schema_migrations ("
                    "version integer PRIMARY KEY, sha256 text NOT NULL CHECK (sha256 ~ '^[a-f0-9]{64}$'), "
                    "applied_at timestamptz NOT NULL DEFAULT clock_timestamp())"
                )
                conn.execute(
                    "INSERT INTO chajayou.schema_migrations(version,sha256) VALUES (%s,%s)",
                    (SCHEMA_VERSION, SCHEMA_SHA256),
                )
                result = "applied"
            if result in ("applied", "upgrade-material-purpose"):
                conn.execute(f"SET LOCAL search_path={SCHEMA_NAME},pg_catalog")
                conn.execute(_material_purpose_ddl(), prepare=False)
                conn.execute(
                    "INSERT INTO chajayou.schema_migrations(version,sha256) VALUES (%s,%s)",
                    (MATERIAL_PURPOSE_VERSION, MATERIAL_PURPOSE_SHA256),
                )
            if result in ("applied","upgrade-material-purpose","upgrade-material-filename"):
                conn.execute(f"SET LOCAL search_path={SCHEMA_NAME},pg_catalog")
                conn.execute(_material_filename_ddl(), prepare=False)
                conn.execute(
                    "INSERT INTO chajayou.schema_migrations(version,sha256) VALUES (%s,%s)",
                    (MATERIAL_FILENAME_VERSION, MATERIAL_FILENAME_SHA256),
                )
            if result != "already-current":
                conn.execute(f"SET LOCAL search_path={SCHEMA_NAME},pg_catalog")
                conn.execute(_curriculum_stage_ddl(),prepare=False)
                conn.execute("INSERT INTO chajayou.schema_migrations(version,sha256) VALUES (%s,%s)",(CURRICULUM_STAGE_VERSION,CURRICULUM_STAGE_SHA256))
    _ensure_app_role(settings, app_dsn)
    return result


def main() -> int:
    import os

    settings = PostgresSettings.from_env(os.environ)
    app_dsn = os.environ.get("APP_DB_DSN")
    if not app_dsn:
        raise RuntimeError("APP_DB_DSN is required for the restricted runtime role")
    print(apply_baseline(settings, app_dsn))
    # Preserve canonical anchor ordering on a fresh database. This is the
    # operator-invoked release migration entry point, not ordinary seed_all().
    # Existing host Compose then runs the unchanged default seed CLI safely.
    from app.adapters.platform_seed import seed_all
    from app.adapters.platform_seed.release_references import append_reviewed_release_references
    from app.adapters.postgres import PostgresUnitOfWorkFactory

    factory = PostgresUnitOfWorkFactory(settings)
    initial = seed_all(factory)
    if {"not_committed", "unknown"} & set(initial.values()):
        raise RuntimeError("initial reference seed commit not confirmed")
    for key, outcome in append_reviewed_release_references(factory).items():
        print(f"reviewed reference {key}: {outcome}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
