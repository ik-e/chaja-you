"""Supporting PG14 probe for the R01 candidate's nonempty lesson-copies migration.

Requires LR_PG14_TEST_DSN pointing at a disposable loopback database named lr_test_*.
The probe resets only that database's public schema, applies the pinned base DDL,
and then exercises migration preflight, enforcement, data preservation and replay.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evidence"))
sys.path.insert(0, str(ROOT / "tests/modules/app/postgres"))

from run_pg14_tests import require_disposable_dsn  # noqa: E402
from test_foundation import DESIGN, DDL  # noqa: E402
import psycopg  # noqa: E402
from psycopg.rows import dict_row  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402


def apply_base(conn):
    conn.execute("DROP SCHEMA IF EXISTS public CASCADE")
    conn.execute("CREATE SCHEMA public")
    conn.execute("GRANT ALL ON SCHEMA public TO CURRENT_USER")
    ddl = subprocess.check_output(["git", "show", f"{DESIGN}:{DDL}"], cwd=ROOT.parent.parent).decode("utf-8")
    conn.execute(ddl)


def main() -> int:
    if os.environ.get("LR_ENVIRONMENT", "mock").lower() != "mock":
        raise SystemExit("LR_ENVIRONMENT must be mock")
    dsn = require_disposable_dsn()
    migration = (ROOT / "migrations/001_lesson_copies_nonempty.sql").read_text(encoding="utf-8")
    out = {"id": "R01-H1-DB28-NONEMPTY-COPY-PG14-20261209-01",
           "environment": "MOCK on loopback disposable PostgreSQL 14", "cases": {},
           "scope": "candidate schema migration support probe; not official product acceptance"}
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        version = int(conn.execute("SHOW server_version_num").fetchone()["server_version_num"])
        if not 140000 <= version < 150000:
            raise SystemExit("PostgreSQL 14 is required")
        apply_base(conn)
        owner, empty_lesson = uuid4(), uuid4()
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                     (owner, str(owner)))
        conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) VALUES (%s,%s,'ACTIVE')",
                     (empty_lesson, owner))
        try:
            with conn.transaction():
                conn.execute(migration)
        except psycopg.errors.CheckViolation as exc:
            out["cases"]["legacy_preflight"] = {
                "verdict": "pass" if "R1_MIGRATION_BLOCKED_EMPTY_COPIES" in str(exc) else "fail",
                "observed": "migration_refused_without_mutating_empty_legacy_row"}
        else:
            out["cases"]["legacy_preflight"] = {"verdict": "fail", "observed": "empty_row_not_reported"}
        remains = conn.execute("SELECT lifecycle,copies FROM lessons WHERE lesson_id=%s", (empty_lesson,)).fetchone()
        if remains != {"lifecycle": "ACTIVE", "copies": {}}:
            out["cases"]["legacy_preflight"]["verdict"] = "fail"
        conn.execute("DELETE FROM lessons WHERE lesson_id=%s", (empty_lesson,))

        lesson, edit = uuid4(), uuid4()
        copies = {"DRAFT": {"edit_id": str(edit), "base_revision": 0,
                             "content": {"schema_version": "v2", "common": {}, "overrides": {}}}}
        conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle,copies,draft_generation) "
                     "VALUES (%s,%s,'ACTIVE',%s,1)", (lesson, owner, Jsonb(copies)))
        conn.execute(migration)
        saved = conn.execute("SELECT copies FROM lessons WHERE lesson_id=%s", (lesson,)).fetchone()["copies"]
        out["cases"]["preserve_existing_copy"] = {
            "verdict": "pass" if saved == copies else "fail", "observed": "existing_draft_unchanged"}
        try:
            with conn.transaction():
                conn.execute("UPDATE lessons SET copies='{}'::jsonb WHERE lesson_id=%s", (lesson,))
        except psycopg.errors.CheckViolation:
            out["cases"]["reject_empty_update"] = {"verdict": "pass", "observed": "empty_copy_update_rejected"}
        else:
            out["cases"]["reject_empty_update"] = {"verdict": "fail", "observed": "empty_copy_update_accepted"}
        final = conn.execute("SELECT copies FROM lessons WHERE lesson_id=%s", (lesson,)).fetchone()["copies"]
        out["cases"]["rollback"] = {
            "verdict": "pass" if final == copies else "fail", "observed": "rejected_update_kept_original_copy"}
        conn.execute(migration)
        out["cases"]["idempotent_reapply"] = {"verdict": "pass", "observed": "migration_reapplied_safely"}
        out["server_version"] = conn.execute("SHOW server_version").fetchone()["server_version"]
        out["candidate"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT.parent.parent,
                                                    text=True).strip()
    out["verdict"] = "pass" if all(case["verdict"] == "pass" for case in out["cases"].values()) else "fail"
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
