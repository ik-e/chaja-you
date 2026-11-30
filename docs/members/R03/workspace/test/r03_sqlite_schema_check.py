"""Apply the R03 SQLite schema draft on top of the current product schema and check its constraints.

Run from the repository root: python docs/members/R03/workspace/test/r03_sqlite_schema_check.py
Uses a temporary database only; product code and data are not touched.
"""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PRODUCT_SCHEMA = ROOT / "product/lesson-registration/src/lesson_registration/app/store/schema.sql"
DRAFT_SCHEMA = HERE / "2026-11-30_R03_sqlite_schema_draft.sql"

T0, T30 = "2026-11-30T00:00:00Z", "2026-12-30T00:00:00Z"


def rejected(db, sql, args=()):
    try:
        db.execute(sql, args)
    except sqlite3.IntegrityError:
        return True
    return False


def main():
    with TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp) / "s.sqlite3", isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(PRODUCT_SCHEMA.read_text(encoding="utf-8"))
        db.executescript(DRAFT_SCHEMA.read_text(encoding="utf-8"))
        db.executescript(DRAFT_SCHEMA.read_text(encoding="utf-8"))  # idempotent re-apply
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"sources", "jobs", "commands", "lessons", "lesson_edits", "lesson_revisions"} <= tables

        db.execute("INSERT INTO lessons VALUES ('L1','A',0,0,?,?)", (T0, T0))
        db.execute("INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,state,lesson_id,created_at)"
                   " VALUES ('C1','A','lesson.commit','K','d1','reserved','L1',?)", (T0,))
        checks = {
            "same (owner, kind, key) rejected":
                rejected(db, "INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,state,created_at)"
                             " VALUES ('C2','A','lesson.commit','K','d2','reserved',?)", (T0,)),
            "unknown state rejected":
                rejected(db, "UPDATE commands SET state='done' WHERE command_id='C1'"),
            "committed without confirmed_at/expires_at rejected":
                rejected(db, "UPDATE commands SET state='committed' WHERE command_id='C1'"),
            "expired with receipt kept rejected":
                rejected(db, "UPDATE commands SET state='expired', receipt_ref='{}', confirmed_at=?, expires_at=?"
                             " WHERE command_id='C1'", (T0, T30)),
            "live command without digest rejected":
                rejected(db, "UPDATE commands SET request_digest=NULL WHERE command_id='C1'"),
        }
        db.execute("INSERT INTO lesson_edits VALUES ('E1','L1','A',0,1,'{}','open',NULL,?)", (T0,))
        checks["second open edit for the lesson rejected"] = rejected(
            db, "INSERT INTO lesson_edits VALUES ('E2','L1','A',0,2,'{}','open',NULL,?)", (T0,))
        checks["committed edit without revision rejected"] = rejected(
            db, "UPDATE lesson_edits SET state='committed' WHERE edit_id='E1'")

        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO lesson_revisions VALUES ('L1',1,'{}',NULL,'C1',?)", (T0,))
        db.execute("UPDATE lessons SET latest_revision=1, last_generation=1 WHERE lesson_id='L1'")
        db.execute("UPDATE lesson_edits SET state='committed', committed_revision=1 WHERE edit_id='E1'")
        db.execute("UPDATE commands SET state='committed', receipt_ref='{\"revision\":1}', confirmed_at=?, expires_at=?"
                   " WHERE command_id='C1'", (T0, T30))
        db.execute("COMMIT")
        checks["duplicate (lesson_id, revision) rejected"] = rejected(
            db, "INSERT INTO lesson_revisions VALUES ('L1',1,'{}',NULL,'C1',?)", (T0,))
        checks["new open edit allowed after commit"] = not rejected(
            db, "INSERT INTO lesson_edits VALUES ('E3','L1','A',1,2,'{}','open',NULL,?)", (T0,))
        checks["reused generation rejected"] = rejected(
            db, "INSERT INTO lesson_edits VALUES ('E4','L1','A',1,2,'{}','discarded',NULL,?)", (T0,))

        db.execute("INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,state,created_at)"
                   " VALUES ('C9','A','lesson.draft','R','d9','reserved',?)", (T0,))
        cleaned = db.execute("UPDATE commands SET state='expired', receipt_ref=NULL, request_digest=NULL, scope_json=NULL"
                             " WHERE state IN ('committed','rejected') AND expires_at <= ?", (T30,)).rowcount
        rows = dict(db.execute("SELECT command_id, state FROM commands").fetchall())
        checks["cleanup expires committed only, keeps row"] = cleaned == 1 and rows == {"C1": "expired", "C9": "reserved"}
        checks["expired key still blocks a new row"] = rejected(
            db, "INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,state,created_at)"
                " VALUES ('C3','A','lesson.commit','K','d3','reserved',?)", (T30,))

    failed = [name for name, ok in checks.items() if not ok]
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    if failed:
        raise SystemExit(f"{len(failed)} check(s) failed")
    print(f"PASS: draft applies on product schema; {len(checks)} constraint checks")


if __name__ == "__main__":
    main()
