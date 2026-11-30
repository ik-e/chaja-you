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
CMD = "INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,state,created_at) VALUES "
CLEANUP = ("UPDATE commands SET state='expired', request_digest=NULL, receipt_ref=NULL, scope_json=NULL,"
           " lesson_id=NULL WHERE state IN ('committed','rejected') AND expires_at <= ?")


def rejected(db, sql, args=()):
    try:
        db.execute(sql, args)
    except sqlite3.IntegrityError:
        return True
    except sqlite3.DatabaseError as exc:  # trigger RAISE(ABORT)
        return 'lesson' in str(exc)
    return False


def main():
    checks = {}
    with TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp) / "s.sqlite3", isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(PRODUCT_SCHEMA.read_text(encoding="utf-8"))
        db.execute("ALTER TABLE registrations ADD COLUMN lesson_id TEXT")  # one-time migration in the draft
        db.execute("ALTER TABLE registrations ADD COLUMN lesson_revision INTEGER")
        db.executescript(DRAFT_SCHEMA.read_text(encoding="utf-8"))
        db.executescript(DRAFT_SCHEMA.read_text(encoding="utf-8"))  # idempotent re-apply
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"sources", "jobs", "commands", "lessons", "lesson_edits", "lesson_revisions"} <= tables

        # First draft save issues the lesson id; no committed revision yet (NULL, API 0).
        checks["latest_revision 0 rejected (none = NULL)"] = rejected(
            db, "INSERT INTO lessons(lesson_id,owner_ref,latest_revision,created_at,updated_at) VALUES ('LX','A',0,?,?)", (T0, T0))
        db.execute("INSERT INTO lessons(lesson_id,owner_ref,created_at,updated_at) VALUES ('L1','A',?,?)", (T0, T0))
        db.execute(CMD + "('C1','A','lesson.commit','K','d1','reserved',?)", (T0,))
        checks["same (owner, kind, key) rejected"] = rejected(db, CMD + "('C2','A','lesson.commit','K','d2','reserved',?)", (T0,))
        checks["unknown kind rejected"] = rejected(db, CMD + "('C2','A','lesson.other','K2','d2','reserved',?)", (T0,))
        checks["unknown state rejected"] = rejected(db, "UPDATE commands SET state='done' WHERE command_id='C1'")
        checks["reserved with confirmed_at rejected"] = rejected(
            db, "UPDATE commands SET confirmed_at=? WHERE command_id='C1'", (T0,))
        checks["committed without confirmed_at/expires_at rejected"] = rejected(
            db, "UPDATE commands SET state='committed', receipt_ref='{}' WHERE command_id='C1'")
        checks["committed without receipt_ref rejected"] = rejected(
            db, "UPDATE commands SET state='committed', confirmed_at=?, expires_at=? WHERE command_id='C1'", (T0, T30))
        checks["live command without digest rejected"] = rejected(
            db, "UPDATE commands SET request_digest=NULL WHERE command_id='C1'")

        db.execute("INSERT INTO lesson_edits VALUES ('E1','L1','A',NULL,1,'{}','open',NULL,?)", (T0,))
        checks["second open edit for the lesson rejected"] = rejected(
            db, "INSERT INTO lesson_edits VALUES ('E2','L1','A',NULL,2,'{}','open',NULL,?)", (T0,))
        checks["edit base_revision 0 rejected (none = NULL)"] = rejected(
            db, "INSERT INTO lesson_edits VALUES ('E2','L1','A',0,2,'{}','discarded',NULL,?)", (T0,))
        checks["saved edit without revision rejected"] = rejected(
            db, "UPDATE lesson_edits SET state='saved' WHERE edit_id='E1'")

        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO lesson_revisions VALUES ('L1',1,'{}',NULL,'C1',?)", (T0,))
        db.execute("UPDATE lessons SET latest_revision=1, last_generation=1, management_state='managed' WHERE lesson_id='L1'")
        db.execute("UPDATE lesson_edits SET state='saved', committed_revision=1 WHERE edit_id='E1'")
        db.execute("UPDATE commands SET state='committed', receipt_ref='{\"revision\":1}', lesson_id='L1',"
                   " confirmed_at=?, expires_at=? WHERE command_id='C1'", (T0, T30))
        db.execute("COMMIT")
        checks["revision 0 rejected (starts at 1)"] = rejected(
            db, "UPDATE lesson_revisions SET revision=0 WHERE lesson_id='L1'")
        checks["second latest row for the lesson rejected"] = rejected(
            db, "INSERT INTO lesson_revisions VALUES ('L1',2,'{}',NULL,'C1',?)", (T0,))
        checks["new open edit on revision 1 allowed after commit"] = not rejected(
            db, "INSERT INTO lesson_edits VALUES ('E3','L1','A',1,2,'{}','open',NULL,?)", (T0,))
        checks["reused generation rejected"] = rejected(
            db, "INSERT INTO lesson_edits VALUES ('E4','L1','A',1,2,'{}','discarded',NULL,?)", (T0,))
        checks["expired keeping receipt/digest/lesson rejected"] = rejected(
            db, "UPDATE commands SET state='expired' WHERE command_id='C1'")

        db.execute(CMD + "('C9','A','lesson.draft','R','d9','reserved',?)", (T0,))
        cleaned = db.execute(CLEANUP, (T30,)).rowcount
        rows = {r[0]: r[1:] for r in db.execute(
            "SELECT command_id, state, request_digest, receipt_ref, scope_json, lesson_id, expires_at FROM commands")}
        checks["cleanup expires committed only, keeps minimal row"] = (
            cleaned == 1 and rows["C1"] == ("expired", None, None, None, None, T30) and rows["C9"][0] == "reserved")
        checks["expired key still blocks a new row"] = rejected(db, CMD + "('C3','A','lesson.commit','K','d3','reserved',?)", (T30,))
        checks["revision row survives command cleanup"] = db.execute(
            "SELECT count(*) FROM lesson_revisions WHERE command_id='C1'").fetchone()[0] == 1

        # AX03 management state.
        checks["managed without revision rejected"] = rejected(
            db, "INSERT INTO lessons(lesson_id,owner_ref,management_state,created_at,updated_at) VALUES ('LY','A','managed',?,?)", (T0, T0))
        checks["retired without retired_at rejected"] = rejected(
            db, "UPDATE lessons SET management_state='retired' WHERE lesson_id='L1'")
        checks["lesson.retire command kind allowed"] = not rejected(db, CMD + "('CR','A','lesson.retire','RK','dr','reserved',?)", (T0,))

        # Registration -> lesson revision link (composite reference + owner, frozen after acceptance).
        db.execute("INSERT INTO sources VALUES ('S1','A',NULL,'raw',?,1)", (T0,))
        reg = ("INSERT INTO registrations(registration_id,owner_ref,source_id,selector,support,preparation_json,"
               "answers_json,revision,auth_json,created_at,updated_at,seq,lesson_id,lesson_revision)"
               " VALUES (?, ?, 'S1','kmong','supported','{}','[]',1,'{}',?,?,?,?,?)")
        checks["legacy registration without lesson link allowed"] = not rejected(db, reg, ("R0", "A", T0, T0, 1, None, None))
        checks["registration on own lesson revision allowed"] = not rejected(db, reg, ("R1", "A", T0, T0, 2, "L1", 1))
        checks["registration on missing revision rejected"] = rejected(db, reg, ("R2", "A", T0, T0, 3, "L1", 9))
        checks["registration on another owner's lesson rejected"] = rejected(db, reg, ("R3", "B", T0, T0, 4, "L1", 1))
        checks["half lesson link rejected"] = rejected(db, reg, ("R4", "A", T0, T0, 5, "L1", None))
        db.execute("UPDATE registrations SET job_state='active' WHERE registration_id='R1'")
        checks["lesson link frozen after acceptance"] = rejected(
            db, "UPDATE registrations SET lesson_id=NULL, lesson_revision=NULL WHERE registration_id='R1'")

        # Latest-only retention (11/30 team meeting): a commit replaces the single latest row.
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO lesson_revisions VALUES ('L1',2,'{\"v\":2}',NULL,'CR',?) ON CONFLICT(lesson_id) DO UPDATE"
                   " SET revision=excluded.revision, content_json=excluded.content_json, command_id=excluded.command_id,"
                   " committed_at=excluded.committed_at", (T0,))
        db.execute("UPDATE lessons SET latest_revision=2 WHERE lesson_id='L1'")
        db.execute("COMMIT")
        rows = db.execute("SELECT revision, content_json FROM lesson_revisions WHERE lesson_id='L1'").fetchall()
        checks["commit replaces the single latest row"] = rows == [(2, '{"v":2}')]
        checks["registration on an older revision rejected after new commit"] = rejected(db, reg, ("R5", "A", T0, T0, 6, "L1", 1))
        checks["registration on the new latest revision allowed"] = not rejected(db, reg, ("R6", "A", T0, T0, 7, "L1", 2))
        checks["accepted registration keeps its frozen revision"] = db.execute(
            "SELECT lesson_revision FROM registrations WHERE registration_id='R1'").fetchone()[0] == 1

        # Registered copy (등록본): one entry per lesson and external target, replaced on confirmation.
        regv = "INSERT INTO lesson_registered_values VALUES ('L1','kmong|acct|listing','kmong','listing',?,?,'{}',?)"
        checks["registered value for a target allowed"] = not rejected(db, regv, ("R1", 1, T0))
        checks["second registered value for the same target rejected"] = rejected(db, regv, ("R6", 2, T0))
        db.execute("UPDATE lesson_registered_values SET registration_id='R6', lesson_revision=2 WHERE lesson_id='L1'")
        checks["registered value replaced in place on new confirmation"] = db.execute(
            "SELECT count(*), max(lesson_revision) FROM lesson_registered_values WHERE lesson_id='L1'").fetchone() == (1, 2)

    failed = [name for name, ok in checks.items() if not ok]
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    if failed:
        raise SystemExit(f"{len(failed)} check(s) failed")
    print(f"PASS: draft applies on product schema; {len(checks)} constraint checks")


if __name__ == "__main__":
    main()
