#!/usr/bin/env python3
"""TASK-072 v0.7 B5: SQLite crash/restart simulation (POSIX, standard library).

v0.8에서 `TASK-072_v0.8-v11-postgres-restart-tests-20261218.py`로 대체.

Run: python3 TASK-072_reference-restart-recovery-tests-v0.1-20261217.py
A worker kills itself with SIGKILL at a selected transaction boundary. A
separate process opens the same temporary database and reads durable state.
The SQLite schema is a fixture for the logical contract. Production storage,
external delivery, and R01/R04/R05 integration are outside this simulation.
"""
import json
import os
import signal
import sqlite3
import subprocess
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript("""
            CREATE TABLE snapshot (revision TEXT PRIMARY KEY, digest TEXT NOT NULL);
            CREATE TABLE active (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                revision TEXT NOT NULL, generation INTEGER NOT NULL, gate TEXT NOT NULL
            );
            CREATE TABLE attempt (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, revision TEXT NOT NULL,
                generation INTEGER
            );
            INSERT INTO snapshot VALUES ('v1', 'd1');
            INSERT INTO active VALUES (1, 'v1', 1, 'OPEN');
        """)


def connect_existing(path):
    return sqlite3.connect(f"{path.as_uri()}?mode=rw", uri=True, timeout=5)


def stop_at(boundary, expected_boundary):
    if boundary == expected_boundary:
        os.kill(os.getpid(), signal.SIGKILL)


def apply(path, kind, attempt_id, revision, expected_revision, generation, boundary):
    with closing(connect_existing(path)) as db:
        db.execute("PRAGMA synchronous=FULL")
        with db:
            db.execute("BEGIN IMMEDIATE")
            if kind == "SAVE":
                db.execute("INSERT INTO snapshot VALUES (?, ?)", (revision, "d2"))
                committed_generation = None
            else:
                result = db.execute("""
                    UPDATE active
                    SET revision = ?, generation = generation + 1, gate = 'CHECKING'
                    WHERE id = 1 AND revision = ? AND generation = ?
                      AND EXISTS (SELECT 1 FROM snapshot WHERE revision = ?)
                """, (revision, expected_revision, generation, revision))
                if result.rowcount != 1:
                    raise ValueError("Active reference changed or snapshot is missing")
                committed_generation = generation + 1
            db.execute(
                "INSERT INTO attempt VALUES (?, ?, ?, ?)",
                (attempt_id, kind, revision, committed_generation),
            )
            stop_at(boundary, "before_commit")
        stop_at(boundary, "after_commit")


def inspect_after_restart(path, attempt_id):
    try:
        with closing(connect_existing(path)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            active = db.execute("SELECT revision, generation, gate FROM active").fetchone()
            if active is None:
                return {"status": "UNKNOWN"}
            snapshots = db.execute("SELECT revision FROM snapshot ORDER BY revision").fetchall()
            attempt = db.execute(
                "SELECT kind, revision, generation FROM attempt WHERE id = ?", (attempt_id,)
            ).fetchone()
            count = db.execute("SELECT COUNT(*) FROM attempt").fetchone()[0]
    except sqlite3.Error:
        return {"status": "UNKNOWN"}

    if attempt is None:
        status = "NOT_FOUND_CONFIRMED"
    elif attempt[0] == "SAVE":
        status = "SAVE_CONFIRMED" if (attempt[1],) in snapshots else "UNKNOWN"
    elif attempt[1:3] == active[:2] and active[2] == "CHECKING":
        status = "COMMITTED_CHECKING"
    elif attempt[1:3] == active[:2] and active[2] == "OPEN":
        status = "COMMITTED_OPEN"
    else:
        status = "STALE_ATTEMPT"
    return {
        "status": status, "active": active, "attempt": attempt,
        "snapshots": [row[0] for row in snapshots], "attempt_count": count,
    }


@unittest.skipUnless(hasattr(signal, "SIGKILL"), "requires POSIX SIGKILL")
class RestartRecoveryTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "reference.sqlite3"
        initialize(self.path)

    def run_worker(self, *arguments, expected_exit=0):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), *arguments],
            capture_output=True, text=True, timeout=10, check=False,
        )
        self.assertEqual(result.returncode, expected_exit, result.stderr)
        return result.stdout

    def write(self, kind, attempt, revision, expected="-", generation=0, crash="none"):
        killer = -signal.SIGKILL if crash != "none" else 0
        output = self.run_worker(
            "write", str(self.path), kind, attempt, revision, expected, str(generation),
            crash, expected_exit=killer,
        )
        self.assertEqual(output, "")

    def recover(self, attempt, path=None):
        return json.loads(self.run_worker("recover", str(path or self.path), attempt))

    def assert_recovery(self, attempt, status, active, snapshots, count):
        result = self.recover(attempt)
        self.assertEqual(result["status"], status)
        self.assertEqual(result["active"], active)
        self.assertEqual(result["snapshots"], snapshots)
        self.assertEqual(result["attempt_count"], count)
        self.assertEqual(self.recover(attempt), result)
        return result["attempt"]

    def test_save_killed_before_commit(self):
        self.write("SAVE", "s", "v2", crash="before_commit")
        self.assertIsNone(self.assert_recovery(
            "s", "NOT_FOUND_CONFIRMED", ["v1", 1, "OPEN"], ["v1"], 0,
        ))

    def test_save_killed_after_commit_before_response(self):
        self.write("SAVE", "s", "v2", crash="after_commit")
        self.assertEqual(self.assert_recovery(
            "s", "SAVE_CONFIRMED", ["v1", 1, "OPEN"], ["v1", "v2"], 1,
        ), ["SAVE", "v2", None])

    def test_activation_killed_before_commit(self):
        self.write("SAVE", "s", "v2")
        self.write("ACTIVATE", "a", "v2", "v1", 1, "before_commit")
        self.assertIsNone(self.assert_recovery(
            "a", "NOT_FOUND_CONFIRMED", ["v1", 1, "OPEN"], ["v1", "v2"], 1,
        ))

    def test_activation_killed_after_commit_keeps_gate_checking(self):
        self.write("SAVE", "s", "v2")
        self.write("ACTIVATE", "a", "v2", "v1", 1, "after_commit")
        self.assertEqual(self.assert_recovery(
            "a", "COMMITTED_CHECKING", ["v2", 2, "CHECKING"], ["v1", "v2"], 2,
        ), ["ACTIVATE", "v2", 2])

    def test_rollback_killed_before_commit(self):
        self.write("SAVE", "s", "v2")
        self.write("ACTIVATE", "a", "v2", "v1", 1)
        self.write("ROLLBACK", "r", "v1", "v2", 2, "before_commit")
        self.assertIsNone(self.assert_recovery(
            "r", "NOT_FOUND_CONFIRMED", ["v2", 2, "CHECKING"], ["v1", "v2"], 2,
        ))

    def test_rollback_killed_after_commit_keeps_gate_checking(self):
        self.write("SAVE", "s", "v2")
        self.write("ACTIVATE", "a", "v2", "v1", 1)
        self.write("ROLLBACK", "r", "v1", "v2", 2, "after_commit")
        self.assertEqual(self.assert_recovery(
            "r", "COMMITTED_CHECKING", ["v1", 3, "CHECKING"], ["v1", "v2"], 3,
        ), ["ROLLBACK", "v1", 3])

    def test_old_attempt_stays_stale_when_same_revision_is_active_again(self):
        self.write("SAVE", "s", "v2")
        self.write("ACTIVATE", "a1", "v2", "v1", 1, "after_commit")
        self.write("ROLLBACK", "r", "v1", "v2", 2)
        self.write("ACTIVATE", "a2", "v2", "v1", 3)
        self.assertEqual(self.assert_recovery(
            "a1", "STALE_ATTEMPT", ["v2", 4, "CHECKING"], ["v1", "v2"], 4,
        ), ["ACTIVATE", "v2", 2])

    def test_unavailable_database_is_unknown_and_is_not_recreated(self):
        path = self.path.with_name("unavailable.sqlite3")
        self.assertEqual(self.recover("s", path), {"status": "UNKNOWN"})
        self.assertFalse(path.exists())


if __name__ == "__main__":
    if sys.argv[1:2] == ["write"]:
        _, _, filename, kind, attempt, target, base, generation, crash = sys.argv
        apply(Path(filename), kind, attempt, target, base, int(generation), crash)
    elif sys.argv[1:2] == ["recover"]:
        _, _, filename, attempt = sys.argv
        print(json.dumps(inspect_after_restart(Path(filename), attempt)))
    else:
        unittest.main(verbosity=2)
