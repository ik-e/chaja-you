"""Isolated SQLite model for the R03 commit and receipt-expiry contract."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def snapshot(path):
    with closing(sqlite3.connect(path)) as reader:
        return (
            reader.execute("SELECT latest, draft FROM lessons").fetchone(),
            reader.execute("SELECT count(*) FROM revisions WHERE revision=4").fetchone()[0],
            reader.execute("SELECT state, receipt FROM commands").fetchone(),
        )


def submit(db, now, fail_after=0):
    db.execute("BEGIN IMMEDIATE")
    with db:
        return submit_locked(db, now, fail_after)


def submit_locked(db, now, fail_after=0):
    state, deadline, receipt = db.execute(
        "SELECT state, expires_at, receipt FROM commands "
        "WHERE owner='A' AND kind='save' AND request_key='K'"
    ).fetchone()
    if state == "expired" or (deadline is not None and now >= deadline):
        return 410, None
    if state == "committed":
        return 200, receipt
    # The reserved command's worker owns this transaction.
    statements = [
        "INSERT INTO revisions VALUES (4)",
        "UPDATE lessons SET latest=4",
        "UPDATE lessons SET draft=NULL",
        "UPDATE commands SET state='committed', receipt=4, expires_at=30",
    ]
    for index, sql in enumerate(statements, 1):
        db.execute(sql)
        if index == fail_after:
            raise InterruptedError("injected before commit")
    return 201, 4



def cleanup_locked(db):
    return db.execute(
        "UPDATE commands SET state='expired', receipt=NULL "
        "WHERE state='committed' AND expires_at<=30"
    ).rowcount


def probe_contention(path, cleanup_first):
    # timeout=0 makes the competing writer's lock failure directly observable.
    with closing(sqlite3.connect(path)) as first, closing(sqlite3.connect(path, timeout=0)) as second:
        with first:
            first.execute("BEGIN IMMEDIATE")
            if cleanup_first:
                assert cleanup_locked(first) == 1
            else:
                assert submit_locked(first, 30) == (410, None)
            try:
                second.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY, str(exc)
            else:
                raise AssertionError("competing writer acquired lock before first commit")
        with second:
            second.execute("BEGIN IMMEDIATE")
            if cleanup_first:
                assert submit_locked(second, 30) == (410, None)
            else:
                assert cleanup_locked(second) == 1
        assert snapshot(path) == ((4, None), 1, ("expired", None))
        assert second.execute("SELECT count(*) FROM commands").fetchone() == (1,)
        assert second.execute("SELECT count(*) FROM revisions").fetchone() == (2,)


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "model.sqlite"
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""
                CREATE TABLE lessons(latest INTEGER, draft INTEGER);
                CREATE TABLE revisions(revision INTEGER PRIMARY KEY);
                CREATE TABLE commands(owner TEXT, kind TEXT, request_key TEXT,
                    state TEXT, expires_at INTEGER, receipt INTEGER,
                    UNIQUE(owner, kind, request_key));
                INSERT INTO lessons VALUES (3,7);
                INSERT INTO revisions VALUES (3);
                INSERT INTO commands VALUES ('A','save','K','reserved',NULL,NULL);
            """)
            for step in range(1, 5):
                try:
                    submit(db, 0, step)
                except InterruptedError:
                    pass
                else:
                    raise AssertionError("failure injection missed")
                assert snapshot(path) == ((3, 7), 0, ("reserved", None))
            submit(db, 0)  # Caller loses first response.
            assert submit(db, 29) == (200, 4)
            assert snapshot(path) == ((4, None), 1, ("committed", 4))
            for cleanup_first in (True, False):
                # Each ordering starts from a separate copy of the same committed fixture.
                race_path = Path(directory) / f"race-{cleanup_first}.sqlite"
                with closing(sqlite3.connect(race_path)) as copy:
                    db.backup(copy)
                probe_contention(race_path, cleanup_first)
            assert submit(db, 30) == (410, None)
            with db:
                db.execute("UPDATE commands SET state='expired', receipt=NULL WHERE expires_at<=30")
            assert submit(db, 31) == (410, None)
            assert snapshot(path) == ((4, None), 1, ("expired", None))
    print("PASS: four rollback points, committed replay, expiry before and after cleanup, both lock orders")


if __name__ == "__main__":
    main()
