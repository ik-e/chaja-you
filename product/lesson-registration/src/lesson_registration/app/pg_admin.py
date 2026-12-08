"""Database checks and DDL application for the R03 PostgreSQL store.

    LR_DATABASE_URL=... python -m lesson_registration.app.pg_admin check
    LR_DATABASE_URL=... python -m lesson_registration.app.pg_admin apply-ddl --ddl PATH

The DDL files belong to R02 (the RB-03 native schema); R03 only applies them. ``apply-ddl`` refuses any database
that already has one of the nine tables, so it can never overwrite data; it is for an empty database only.
Exit codes: 0 ok, 1 check or apply failed, 2 usage or configuration error. The connection string is never printed.
"""
import argparse
import json
import os
from pathlib import Path
import sys

import psycopg

TABLES = ("accounts", "lessons", "materials", "external_accounts", "external_targets", "works",
          "access_contexts", "command_records", "history")
COLUMNS = 97


def _connect(autocommit=False):
    dsn = os.environ.get("LR_DATABASE_URL", "").strip()
    if not dsn:
        print("pg_admin: LR_DATABASE_URL is required", file=sys.stderr)
        raise SystemExit(2)
    return psycopg.connect(dsn, autocommit=autocommit, connect_timeout=5)


def inspect(conn):
    rows = conn.execute("SELECT table_name, count(*) FROM information_schema.columns WHERE table_schema='public' "
                        "AND table_name = ANY(%s) GROUP BY table_name", (list(TABLES),)).fetchall()
    found = {name: count for name, count in rows}
    return {"tables": len(found), "columns": sum(found.values()), "missing": sorted(set(TABLES) - set(found)),
            "server_version": conn.execute("SHOW server_version").fetchone()[0]}


def check():
    try:
        with _connect() as conn:
            report = inspect(conn)
    except psycopg.Error:
        print(json.dumps({"ok": False, "error": "database unreachable"}))
        return 1
    report["ok"] = report["tables"] == len(TABLES) and report["columns"] == COLUMNS
    print(json.dumps(report))
    return 0 if report["ok"] else 1


def apply_ddl(path):
    try:
        ddl = open(path, encoding="utf-8").read()
    except OSError:
        print("pg_admin: cannot read the DDL file", file=sys.stderr)
        return 2
    try:
        with _connect(autocommit=True) as conn:
            if inspect(conn)["tables"]:
                print(json.dumps({"ok": False, "error": "schema already present; nothing was changed"}))
                return 1
            conn.execute(ddl)
            report = inspect(conn)
    except psycopg.Error:
        print(json.dumps({"ok": False, "error": "apply failed; the database was left as the failed statement left it"}))
        return 1
    report["ok"] = report["tables"] == len(TABLES) and report["columns"] == COLUMNS
    print(json.dumps(report))
    return 0 if report["ok"] else 1


def apply_h1_copies_migration():
    """Install the R01 candidate constraint without changing existing lesson rows."""
    path = Path(__file__).resolve().parents[3] / "migrations/001_lesson_copies_nonempty.sql"
    try:
        migration = path.read_text(encoding="utf-8")
    except OSError:
        print("pg_admin: candidate migration file is unavailable", file=sys.stderr)
        return 2
    try:
        with _connect() as conn:
            conn.execute(migration)
    except psycopg.errors.CheckViolation as exc:
        if "R1_MIGRATION_BLOCKED_EMPTY_COPIES" in str(exc):
            print(json.dumps({"ok": False, "error": "empty lesson copies require review; no rows were changed"}))
            return 1
        print(json.dumps({"ok": False, "error": "migration constraint validation failed; transaction rolled back"}))
        return 1
    except psycopg.Error:
        print(json.dumps({"ok": False, "error": "migration failed; transaction rolled back"}))
        return 1
    print(json.dumps({"ok": True, "migration": "001_lesson_copies_nonempty", "reapplicable": True}))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pg_admin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    sub.add_parser("migrate-h1-copies",
                   help="apply the R01 candidate nonempty lesson-copies constraint; refuses to rewrite legacy rows")
    apply_parser = sub.add_parser("apply-ddl")
    apply_parser.add_argument("--ddl", required=True)
    args = parser.parse_args(argv)
    if args.command == "check":
        return check()
    if args.command == "migrate-h1-copies":
        return apply_h1_copies_migration()
    return apply_ddl(args.ddl)


if __name__ == "__main__":
    sys.exit(main())
