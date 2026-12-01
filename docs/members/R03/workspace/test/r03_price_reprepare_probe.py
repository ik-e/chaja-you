"""TASK-061 design probe: two tab connections, commit failure and Kmong I2 review."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from r03_sqlite_schema_check import PRODUCT_SCHEMA, DRAFT_SCHEMA, T0, T30
from lesson_registration.app import contract
from lesson_registration.app.knowledge import Knowledge
from lesson_registration.preparation.provider import PreparationProvider


class EmptyExtractor:
    def extract(self, source_text, fields):
        return []  # This scenario uses the instructor's explicit package inputs.


def lesson(amount):
    return json.dumps(dict(total=amount, sessions=4, minutes=60, period="month"))


def current(db):
    revision, value = db.execute(
        "SELECT revision, content_json FROM lesson_revisions WHERE lesson_id='L1'"
    ).fetchone()
    return revision, json.loads(value)


def save_edit(db, generation, value):
    with db:
        written = db.execute(
            "UPDATE lesson_edits SET generation=generation+1, content_json=? "
            "WHERE edit_id='E' AND generation=? AND state='open'", (value, generation)
        ).rowcount
        if written:
            db.execute("UPDATE lessons SET last_generation=last_generation+1 WHERE lesson_id='L1'")
        return written


def commit(db, interrupt):
    with db:
        db.execute("BEGIN IMMEDIATE")
        updated = db.execute(
            "UPDATE lesson_revisions SET revision=4, content_json=(SELECT content_json "
            "FROM lesson_edits WHERE edit_id='E' AND state='open' AND generation=8 "
            "AND base_revision=3), command_id='C4' WHERE lesson_id='L1' AND revision=3"
        ).rowcount
        assert updated == 1
        db.execute("UPDATE lessons SET latest_revision=4 WHERE lesson_id='L1'")
        db.execute("UPDATE lesson_edits SET state='saved', committed_revision=4 WHERE edit_id='E'")
        db.execute("UPDATE commands SET state='committed', receipt_ref=?, confirmed_at=?, "
                   "expires_at=? WHERE command_id='C4'", ('{"revision":4}', T0, T30))
        if interrupt:
            raise InterruptedError("before commit")


def main():
    replay = PRODUCT_SCHEMA.parents[4] / "fixtures/shared/replay.json"
    with TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp)/"db")) as a, closing(
        sqlite3.connect(Path(tmp)/"db")
    ) as b:
        for conn in (a, b):
            conn.execute("PRAGMA foreign_keys=ON")
        a.executescript(PRODUCT_SCHEMA.read_text(encoding="utf8"))
        a.executescript("ALTER TABLE registrations ADD COLUMN lesson_id TEXT;"
                        "ALTER TABLE registrations ADD COLUMN lesson_revision INTEGER;")
        a.executescript(DRAFT_SCHEMA.read_text(encoding="utf8"))
        with a:
            a.execute("INSERT INTO lessons VALUES ('L1','A',3,7,'managed',NULL,?,?)",(T0,T0))
            for cid, key in (("C3","old"),("C4","new")):
                a.execute("INSERT INTO commands(command_id,owner_ref,kind,request_key,request_digest,"
                          "state,created_at) VALUES (?,'A','lesson.commit',?,'digest','reserved',?)",(cid,key,T0))
            a.execute("UPDATE commands SET state='committed',receipt_ref=?, confirmed_at=?, expires_at=? "
                      "WHERE command_id='C3'", ('{"revision":3}',T0,T30))
            a.execute("INSERT INTO lesson_revisions VALUES ('L1',3,?,NULL,'C3',?)",(lesson(240000),T0))
            a.execute("INSERT INTO lesson_edits VALUES ('E','L1','A',3,7,?,'open',NULL,?)",(lesson(240000),T0))
        query = "SELECT generation,content_json,state FROM lesson_edits WHERE edit_id='E'"
        first_generation = a.execute(query).fetchone()[0]
        second_generation = b.execute(query).fetchone()[0]
        assert save_edit(a, first_generation, lesson(200000)) == 1
        assert save_edit(b, second_generation, lesson(220000)) == 0
        assert b.execute(query).fetchone() == (8, lesson(200000), "open")
        print("1 PASS: A=200000 persisted; stale B=220000 changed 0 rows")
        try:
            commit(a, True)
        except InterruptedError:
            pass
        assert current(b) == (3, json.loads(lesson(240000)))
        assert b.execute(query).fetchone() == (8, lesson(200000), "open")
        lookup = ("SELECT receipt_ref FROM commands WHERE owner_ref='A' AND kind='lesson.commit' "
                  "AND request_key='new' AND state='committed'")
        assert b.execute(lookup).fetchall() == []
        print("2 PASS: rollback kept r3=240000 and open draft=200000, receipts=0")
        commit(a, False)  # Deliberately do not return a receipt to the caller.
        assert b.execute(lookup).fetchall() == [('{"revision":4}',)]
        assert b.execute("SELECT count(*) FROM lesson_revisions WHERE lesson_id='L1'").fetchone()==(1,)
        revision, saved = current(b)
        assert (revision, saved["total"]) == (4, 200000)
        print("3 PASS: recovery by original key returned r4; latest rows=1, receipts=1")
        case = json.loads(replay.read_text(encoding="utf8"))["platforms"]["kmong"]["cases"]["I2"]
        request = case["input"]
        request["profile"] = Knowledge().resolve("kmong")["profile"]
        values = case["output"]["values"]  # Other fields are synthetic instructor answers.
        values["packages"][0].update(amount_vat_included_krw=saved["total"], sessions=saved["sessions"],
                                     minutes_per_session=saved["minutes"], period=saved["period"])
        request["answers"] = [dict(answer_id="answer-"+k, field="/"+k, value=v) for k,v in values.items()]
        result = PreparationProvider(contract.catalog(), EmptyExtractor()).prepare(request)
        contract.catalog().named("Preparation",result)
        package = result["values"]["packages"][0]
        assert (revision,package["amount_vat_included_krw"],package["sessions"],
                package["minutes_per_session"],package["period"]) == (4,200000,4,60,"month")
        print("4 values PASS: DB r4 -> STANDARD total=200000/month, 4x60 min")
        if not result["ready"]:
            print("4 review readiness FAIL:", result["issues"])
            # Diagnostic control only; preserve the original 60-minute verdict.
            for answer in request["answers"]:
                if answer["field"] == "/packages":
                    answer["value"][0]["minutes_per_session"] = 90
            control = PreparationProvider(contract.catalog(), EmptyExtractor()).prepare(request)
            print("90-minute control ready:", control["ready"])
            raise SystemExit(1)
        print("4 review readiness PASS")


if __name__ == "__main__":
    main()
