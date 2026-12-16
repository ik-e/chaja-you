#!/usr/bin/env python3
"""TASK-072 v0.7 / B4–B6: local SQLite concurrency simulation.

Run: python3 TASK-072_reference-concurrency-tests-v0.1-20261217.py
Each worker uses an independent connection to a temporary SQLite file.
The schema and transaction boundaries are test fixtures for the logical
contract. The suite does not exercise production storage, R04/R05, or live CRUD.
"""
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


class ReferenceStore:
    def __init__(self, path):
        self.path = path
        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE snapshot (revision TEXT PRIMARY KEY, digest TEXT NOT NULL);
                CREATE TABLE active (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    revision TEXT NOT NULL, generation INTEGER NOT NULL,
                    gate TEXT NOT NULL
                );
                CREATE TABLE attempt (
                    id TEXT PRIMARY KEY, digest TEXT NOT NULL, revision TEXT NOT NULL
                );
                INSERT INTO snapshot VALUES ('v1', 'd1'), ('v2', 'd2'), ('v3', 'd3');
                INSERT INTO active VALUES (1, 'v1', 1, 'OPEN');
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def save(self, attempt_id, digest):
        with self.transaction() as db:
            previous = db.execute(
                "SELECT digest, revision FROM attempt WHERE id = ?", (attempt_id,)
            ).fetchone()
            if previous:
                saved_digest, revision = previous
                if saved_digest == digest:
                    return "REUSED", revision
                return "CONFLICT", None
            revision = f"saved-{attempt_id}"
            db.execute("INSERT INTO snapshot VALUES (?, ?)", (revision, digest))
            db.execute("INSERT INTO attempt VALUES (?, ?, ?)", (attempt_id, digest, revision))
            return "SAVED", revision

    def switch(self, expected_revision, expected_generation, target):
        # Activation and rollback both use the same active pointer and CAS.
        with self.transaction() as db:
            result = db.execute("""
                UPDATE active
                SET revision = ?, generation = generation + 1, gate = 'CHECKING'
                WHERE id = 1 AND revision = ? AND generation = ?
                  AND EXISTS (SELECT 1 FROM snapshot WHERE revision = ?)
            """, (target, expected_revision, expected_generation, target))
            return "SWITCHED" if result.rowcount else "STALE_BASE"

    def confirm_consumer(self, evidence, health):
        if health != "PASS":
            return "HOLD"
        with self.transaction() as db:
            result = db.execute("""
                UPDATE active SET gate = 'OPEN'
                WHERE id = 1 AND revision = ? AND generation = ? AND gate = 'CHECKING'
                  AND EXISTS (SELECT 1 FROM snapshot
                              WHERE revision = active.revision AND digest = ?)
            """, evidence)
            return "OPEN" if result.rowcount else "HOLD"

    def snapshot_digest(self, revision):
        with self.transaction() as db:
            return db.execute(
                "SELECT digest FROM snapshot WHERE revision = ?", (revision,)
            ).fetchone()[0]

    def state(self):
        with self.transaction() as db:
            active = db.execute("SELECT revision, generation, gate FROM active").fetchone()
            snapshots = db.execute("SELECT COUNT(*) FROM snapshot").fetchone()[0]
            attempts = db.execute("SELECT COUNT(*) FROM attempt").fetchone()[0]
            return active, snapshots, attempts


class ConcurrencyTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = ReferenceStore(Path(directory.name) / "reference.sqlite3")

    def race(self, *requests):
        start = Barrier(len(requests), timeout=5)

        def run(request):
            start.wait()
            return request()

        with ThreadPoolExecutor(max_workers=len(requests)) as executor:
            return list(executor.map(run, requests))

    def test_competing_activations_increment_generation_once(self):
        results = self.race(
            lambda: self.store.switch("v1", 1, "v2"),
            lambda: self.store.switch("v1", 1, "v3"),
        )
        self.assertCountEqual(results, ["SWITCHED", "STALE_BASE"])
        winner = ("v2", "v3")[results.index("SWITCHED")]
        self.assertEqual(self.store.state(), ((winner, 2, "CHECKING"), 3, 0))

    def test_identical_activation_replay_does_not_switch_twice(self):
        results = self.race(*[lambda: self.store.switch("v1", 1, "v2")] * 4)
        self.assertCountEqual(results, ["SWITCHED", "STALE_BASE", "STALE_BASE", "STALE_BASE"])
        self.assertEqual(self.store.state(), (("v2", 2, "CHECKING"), 3, 0))

    def test_identical_save_attempts_return_one_snapshot(self):
        results = self.race(*[lambda: self.store.save("request", "d4")] * 4)
        self.assertCountEqual([status for status, _ in results], ["SAVED", "REUSED", "REUSED", "REUSED"])
        self.assertEqual({revision for _, revision in results}, {"saved-request"})
        self.assertEqual(self.store.state(), (("v1", 1, "OPEN"), 4, 1))

    def test_save_attempt_with_conflicting_payload_does_not_overwrite(self):
        digests = ("d4", "d5")
        results = self.race(
            lambda: self.store.save("request", digests[0]),
            lambda: self.store.save("request", digests[1]),
        )
        self.assertCountEqual(results, [("SAVED", "saved-request"), ("CONFLICT", None)])
        winner = results.index(("SAVED", "saved-request"))
        self.assertEqual(self.store.snapshot_digest("saved-request"), digests[winner])
        self.assertEqual(self.store.save("request", digests[winner]), ("REUSED", "saved-request"))
        self.assertEqual(self.store.save("request", digests[1 - winner]), ("CONFLICT", None))
        self.assertEqual(self.store.state(), (("v1", 1, "OPEN"), 4, 1))

    def test_rollback_and_new_activation_cannot_both_win(self):
        self.assertEqual(self.store.switch("v1", 1, "v2"), "SWITCHED")
        rollback, activation = self.race(
            lambda: self.store.switch("v2", 2, "v1"),
            lambda: self.store.switch("v2", 2, "v3"),
        )
        self.assertCountEqual([rollback, activation], ["SWITCHED", "STALE_BASE"])
        winner = "v1" if rollback == "SWITCHED" else "v3"
        self.assertEqual(self.store.switch("v2", 2, "v1"), "STALE_BASE")
        self.assertEqual(self.store.state(), ((winner, 3, "CHECKING"), 3, 0))

    def test_old_base_and_consumer_evidence_rejected_after_revision_returns(self):
        self.assertEqual(self.store.switch("v1", 1, "v2"), "SWITCHED")
        self.assertEqual(self.store.switch("v2", 2, "v1"), "SWITCHED")
        stale_write, stale_confirmation = self.race(
            lambda: self.store.switch("v1", 1, "v3"),
            lambda: self.store.confirm_consumer(("v1", 1, "d1"), "PASS"),
        )
        self.assertEqual((stale_write, stale_confirmation), ("STALE_BASE", "HOLD"))
        self.assertEqual(self.store.state(), (("v1", 3, "CHECKING"), 3, 0))

    def test_current_consumer_evidence_opens_gate_once(self):
        self.assertEqual(self.store.switch("v1", 1, "v2"), "SWITCHED")
        self.assertEqual(self.store.confirm_consumer(("v2", 2, "d2"), "UNKNOWN"), "HOLD")
        self.assertEqual(self.store.confirm_consumer(("v2", 2, "wrong"), "PASS"), "HOLD")
        self.assertEqual(self.store.state(), (("v2", 2, "CHECKING"), 3, 0))
        results = self.race(*[lambda: self.store.confirm_consumer(("v2", 2, "d2"), "PASS")] * 2)
        self.assertCountEqual(results, ["OPEN", "HOLD"])
        self.assertEqual(self.store.state(), (("v2", 2, "OPEN"), 3, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
