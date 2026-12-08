"""R01 supporting H1 probe against the current product writer and pinned PG14 DDL.

This is not an official product acceptance test. It checks whether the existing
writer already satisfies the redesign's UUID CREATE/UPDATE and copy isolation
rules, and reports database-level gaps without changing the pinned schema.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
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

from run_pg14_tests import prepare_test_module, require_disposable_dsn  # noqa: E402


def lesson_content(title: str) -> dict:
    return {"schema_version": "v2", "common": {"lesson.title": {"presence": "VALUE", "value": title}},
            "overrides": {}}


def save_body(mode: str, token: str, title: str, *, base=0, generation=0, edit_id=None) -> dict:
    return {"mode": mode, "trigger": "EXPLICIT", "base_revision": base,
            "draft_generation": generation, "edit_id": edit_id, "save_token": token,
            "content": lesson_content(title)}


class H1WriterProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.foundation = prepare_test_module(require_disposable_dsn(), "test_foundation", False)
        cls.foundation.FoundationTests.setUpClass.__func__(cls)
        from lesson_registration.app.store.pg_lessons import PgLessons
        cls.lessons = PgLessons(cls.store)

    @classmethod
    def tearDownClass(cls):
        tmp = getattr(cls, "tmp", None)
        if tmp is not None:
            tmp.cleanup()

    def setUp(self):
        from uuid import uuid4
        self.owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (self.owner, str(self.owner)))

    def test_duplicate_uuid_create_does_not_overwrite_or_consume_failed_receipt(self):
        lesson_id = uuid4()
        first, _ = self.lessons.save_draft(self.owner, lesson_id,
                                           save_body("CREATE", "h1-create-a", "first"))
        with self.assertRaises(self.foundation.AppError) as caught:
            self.lessons.save_draft(self.owner, lesson_id,
                                    save_body("CREATE", "h1-create-b", "overwrite"))
        self.assertEqual(caught.exception.code, "INVALID_PHASE")
        self.assertEqual(self.lessons.read_draft(self.owner, lesson_id)["content"], lesson_content("first"))
        with self.assertRaises(self.foundation.AppError) as missing:
            self.lessons.command_result(self.owner, "DRAFT_SAVE", "h1-create-b")
        self.assertEqual(missing.exception.code, "NOT_FOUND")
        self.assertEqual(first["receipt"]["state"], "COMMITTED")

    def test_different_uuids_with_identical_initial_content_are_independent(self):
        first_id, second_id = uuid4(), uuid4()
        first, _ = self.lessons.save_draft(self.owner, first_id,
                                           save_body("CREATE", "h1-copy-a", "same"))
        second, _ = self.lessons.save_draft(self.owner, second_id,
                                            save_body("CREATE", "h1-copy-b", "same"))
        self.lessons.commit_latest(self.owner, first_id, {
            "mode": "FROM_DRAFT", "request_key": "h1-commit-a", "base_revision": 0,
            "draft_generation": 1, "edit_id": first["receipt"]["edit_id"]})
        self.lessons.save_draft(self.owner, second_id, save_body(
            "UPDATE", "h1-copy-b-update", "changed", base=0, generation=1,
            edit_id=second["receipt"]["edit_id"]))
        self.assertEqual(self.lessons.read_draft(self.owner, first_id)["content"], lesson_content("same"))
        self.assertEqual(self.lessons.get_lesson(self.owner, first_id, include_latest=True)["latest"]["content"],
                         lesson_content("same"))
        self.assertEqual(self.lessons.read_draft(self.owner, second_id)["content"], lesson_content("changed"))

    def test_concurrent_create_same_uuid_has_one_winner(self):
        lesson_id = uuid4()

        def create(index):
            try:
                result, _ = self.lessons.save_draft(
                    self.owner, lesson_id, save_body("CREATE", f"h1-race-{index}", f"candidate-{index}"))
                return ("created", result["receipt"]["edit_id"])
            except self.foundation.AppError as exc:
                return (exc.code, None)

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(create, range(8)))
        self.assertEqual(sum(kind == "created" for kind, _ in outcomes), 1, outcomes)
        self.assertEqual(sum(kind == "INVALID_PHASE" for kind, _ in outcomes), 7, outcomes)
        view = self.lessons.get_lesson(self.owner, lesson_id)
        self.assertEqual(view["copies"], {"latest": False, "draft": True, "applied": False})
        saved = self.lessons.read_draft(self.owner, lesson_id)
        self.assertEqual(saved["draft_generation"], 1)
        self.assertTrue(saved["content"]["common"]["lesson.title"]["value"].startswith("candidate-"))

    def test_discarding_the_only_draft_retires_and_preserves_copy(self):
        lesson_id = uuid4()
        created, _ = self.lessons.save_draft(self.owner, lesson_id,
            save_body("CREATE", "h1-last-copy-create", "only-copy"))
        receipt, _ = self.lessons.discard_draft(self.owner, lesson_id, {
            "draft_generation": 1, "edit_id": created["receipt"]["edit_id"],
            "request_key": "h1-last-copy-discard"})
        with self.store.transaction() as conn:
            row = conn.execute("SELECT lifecycle,copies FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                               (self.owner, lesson_id)).fetchone()
        self.assertEqual((receipt["draft_removed"], receipt["lesson_retired"]), (False, True))
        self.assertEqual(row["lifecycle"], "DELETED")
        self.assertEqual(row["copies"]["DRAFT"]["edit_id"], created["receipt"]["edit_id"])


def empty_copy_constraint_observation() -> dict:
    import psycopg
    dsn = require_disposable_dsn()
    owner = uuid4()
    lesson = uuid4()
    with psycopg.connect(dsn) as conn:
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                     "VALUES (%s,'mock',%s,'ACTIVE')", (owner, str(owner)))
        try:
            with conn.transaction():
                conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) "
                             "VALUES (%s,%s,'ACTIVE')", (lesson, owner))
        except psycopg.errors.CheckViolation:
            return {"verdict": "pass", "observed": "empty_copy_row_rejected"}
        else:
            return {"verdict": "gap", "observed": "empty_copy_row_allowed",
                    "requirement": "new lesson rows must contain at least one of DRAFT/LATEST/APPLIED"}


def main() -> int:
    if os.environ.get("LR_ENVIRONMENT", "mock").lower() != "mock":
        raise SystemExit("LR_ENVIRONMENT must be mock")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(H1WriterProbe)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    empty_guard = empty_copy_constraint_observation()
    last_copy = {
        "verdict": "pass" if result.wasSuccessful() else "fail",
        "observed": "last_draft_copy_preserved_and_lesson_retired_atomically" if result.wasSuccessful()
                    else "last_draft_copy_behavior_failed",
        "requirement": "last-copy deletion preserves the last copy and retires atomically; active lesson cannot have zero copies",
    }
    candidate = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                        text=True).strip()
    report = {
        "id": "R01-H1-PG14-WRITER-PROBE-20261208-01",
        "candidate": candidate,
        "environment": "MOCK on disposable loopback PostgreSQL 14",
        "writer_cases": {"passed": result.testsRun - len(result.failures) - len(result.errors),
                         "failed": len(result.failures) + len(result.errors)},
        "ddl_empty_copy_guard": empty_guard,
        "last_copy_discard": last_copy,
        "scope": "supporting MOCK evidence only; pinned DDL and official product acceptance were not changed",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
