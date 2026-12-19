"""L2 lesson confirm (R03 design 12/02: one latest copy per lesson, command receipt, atomic commit).

Service/Store layer only, synthetic data in a temporary SQLite file. Not a real-product acceptance result.
"""
import threading
import unittest
import uuid

from lesson_registration.app.errors import AppError
from lesson_registration.app.lessons import LessonDrafts, ReceiptExpired
from lesson_registration.app.store import Store
from support import FixedClock, temp_db

OWNER = "owner-a"


class LessonConfirmTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.drafts = LessonDrafts(Store(self.path), self.clock)

    def draft(self, total=200000, token="t-1"):
        lesson_id = str(uuid.uuid4())
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": total}, save_token=token)
        return lesson_id

    def test_confirm_returns_receipt_and_replaces_latest_copy(self):
        lesson_id = self.draft()
        receipt = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual((receipt["state"], receipt["lesson_id"], receipt["revision"]),
                         ("committed", lesson_id, 1))
        self.assertEqual(receipt["confirmed_at"], "2026-11-25T00:00:00Z")
        self.assertTrue(receipt["command_id"])
        latest = self.drafts.get_lesson(OWNER, lesson_id)
        self.assertEqual((latest["revision"], latest["content"]), (1, {"total": 200000}))

    def test_confirm_closes_open_draft_and_next_edit_never_reuses_a_generation(self):
        lesson_id = self.draft()
        first_edit = self.drafts.get_draft(OWNER, lesson_id)["edit_id"]
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        basis = self.drafts.get_draft(OWNER, lesson_id)  # no open draft: editing basis, edit_id is null
        self.assertEqual((basis["edit_id"], basis["base_revision"], basis["draft_generation"], basis["save_token"]),
                         (None, 1, 1, None))
        self.assertEqual(basis["content"], {"total": 200000})
        nxt = self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                                     content={"total": 180000}, save_token="t-2")
        self.assertEqual((nxt["base_revision"], nxt["draft_generation"]), (1, 2))  # 1 is never issued again
        self.assertNotEqual(nxt["edit_id"], first_edit)  # a new edit context

    def count(self, table, lesson_id=None):
        with self.drafts.store.connect() as conn:
            if lesson_id is None:
                return conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]
            return conn.execute(f"SELECT COUNT(*) AS n FROM {table} WHERE lesson_id=?", (lesson_id,)).fetchone()["n"]

    def test_second_confirm_replaces_the_single_latest_copy(self):
        lesson_id = self.draft(total=240000)
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")
        receipt = self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=1, draft_generation=2)
        self.assertEqual(receipt["revision"], 2)
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["content"], {"total": 200000})
        self.assertEqual(self.count("lesson_revisions", lesson_id), 1)  # old body is not kept

    def test_same_key_same_request_returns_the_same_receipt_without_a_new_revision(self):
        lesson_id = self.draft()
        first = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        again = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual(again, first)
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)
        self.assertEqual(self.count("commands"), 1)

    def test_same_key_with_a_different_request_is_an_idempotency_conflict(self):
        lesson_id = self.draft()
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        other = self.draft(total=150000, token="t-9")
        with self.assertRaises(AppError) as caught:
            self.drafts.confirm(OWNER, other, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual(caught.exception.code, "IDEMPOTENCY_CONFLICT")
        with self.assertRaises(AppError):  # the other lesson was not confirmed
            self.drafts.get_lesson(OWNER, other)
        self.assertEqual(self.count("commands"), 1)

    def test_stale_confirm_reports_every_mismatching_field_and_writes_nothing(self):
        lesson_id = self.draft(total=240000)
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")  # open draft is now generation 2
        commands_before = self.count("commands")
        with self.assertRaises(AppError) as caught:  # this screen still holds base 0 / generation 1
            self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=0, draft_generation=1)
        err = caught.exception
        self.assertEqual(err.code, "STALE_REVISION")
        self.assertEqual(err.conflicts, [{"field": "base_revision", "expected": 0, "current": 1},
                                         {"field": "draft_generation", "expected": 1, "current": 2}])
        self.assertTrue(err.has_open_draft)
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)
        self.assertEqual(self.drafts.get_draft(OWNER, lesson_id)["draft_generation"], 2)
        self.assertEqual(self.count("commands"), commands_before)

    def test_only_the_generation_mismatch_is_reported_when_the_revision_matches(self):
        lesson_id = self.draft()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                               content={"total": 190000}, save_token="t-2")
        with self.assertRaises(AppError) as caught:
            self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual(caught.exception.conflicts, [{"field": "draft_generation", "expected": 1, "current": 2}])

    FAIL_POINTS = {
        "latest copy write": "CREATE TRIGGER boom BEFORE UPDATE ON lesson_revisions BEGIN SELECT RAISE(ABORT, 'boom'); END",
        "open draft close": "CREATE TRIGGER boom BEFORE UPDATE OF is_open ON lesson_drafts BEGIN SELECT RAISE(ABORT, 'boom'); END",
        "reservation write": "CREATE TRIGGER boom BEFORE INSERT ON commands BEGIN SELECT RAISE(ABORT, 'boom'); END",
        "receipt write": "CREATE TRIGGER boom BEFORE UPDATE ON commands BEGIN SELECT RAISE(ABORT, 'boom'); END",
    }

    def test_failure_before_commit_leaves_the_latest_copy_and_open_draft_and_allows_the_same_key_retry(self):
        for point, trigger in self.FAIL_POINTS.items():
            with self.subTest(point):
                lesson_id = self.draft(total=240000)
                self.drafts.confirm(OWNER, lesson_id, request_key=f"first-{point}", base_revision=0, draft_generation=1)
                self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                                       content={"total": 200000}, save_token="t-2")
                commands_before = self.count("commands")
                with self.drafts.store.connect() as conn:
                    conn.execute(trigger)
                with self.assertRaises(Exception):
                    self.drafts.confirm(OWNER, lesson_id, request_key=f"second-{point}", base_revision=1,
                                        draft_generation=2)
                # separate connection: nothing is half applied
                self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["content"], {"total": 240000})
                self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)
                draft = self.drafts.get_draft(OWNER, lesson_id)
                self.assertEqual((draft["draft_generation"], draft["content"]), (2, {"total": 200000}))
                self.assertIsNotNone(draft["edit_id"])  # the draft is still open and recoverable
                self.assertEqual(self.count("commands"), commands_before)
                with self.drafts.store.connect() as conn:
                    conn.execute("DROP TRIGGER boom")
                retried = self.drafts.confirm(OWNER, lesson_id, request_key=f"second-{point}", base_revision=1,
                                              draft_generation=2)
                self.assertEqual(retried["revision"], 2)

    def test_receipt_expires_exactly_thirty_days_after_confirmation_with_or_without_cleanup(self):
        lesson_id = self.draft()  # confirmed at the FixedClock start: 2026-11-25T00:00:00Z
        receipt = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.clock.value = "2026-12-24T23:59:59Z"  # one second before day 30
        self.assertEqual(self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0,
                                             draft_generation=1), receipt)
        self.assertEqual(self.drafts.command_result(OWNER, "lesson.commit", "save-1"), receipt)
        revisions_before, commands_before = self.count("lesson_revisions"), self.count("commands")
        self.clock.value = "2026-12-25T00:00:00Z"  # day 30 boundary, cleanup has not run
        for call in (lambda: self.drafts.command_result(OWNER, "lesson.commit", "save-1"),
                     lambda: self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0,
                                                 draft_generation=1)):
            with self.assertRaises(ReceiptExpired) as caught:
                call()
            self.assertEqual(caught.exception.code, "COMMAND_RECEIPT_EXPIRED")
            self.assertEqual(caught.exception.status, 410)
            self.assertEqual((caught.exception.kind, caught.exception.expires_at),
                             ("lesson.commit", "2026-12-25T00:00:00Z"))
        self.drafts.expire_receipts()  # cleanup runs afterwards: still 410, the used key is still recognised
        self.clock.value = "2026-12-26T00:00:00Z"
        with self.assertRaises(ReceiptExpired):
            self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=1, draft_generation=9)
        self.assertEqual((self.count("lesson_revisions"), self.count("commands")), (revisions_before, commands_before))
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)  # nothing was written again

    def test_confirm_without_an_open_draft_is_a_validation_failure(self):
        lesson_id = self.draft()
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        with self.assertRaises(AppError) as caught:  # the draft was closed by the first confirm
            self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=1, draft_generation=1)
        self.assertEqual(caught.exception.code, "VALIDATION_FAILED")
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)

    def test_same_content_as_the_latest_copy_creates_no_new_revision(self):
        lesson_id = self.draft(total=200000)
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")  # edited back to the same content
        commands_before = self.count("commands")
        with self.assertRaises(AppError) as caught:
            self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=1, draft_generation=2)
        self.assertEqual(caught.exception.code, "VALIDATION_FAILED")
        self.assertEqual(caught.exception.reason, "no_change")
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)
        self.assertEqual(self.count("commands"), commands_before)
        self.assertEqual(self.drafts.get_draft(OWNER, lesson_id)["draft_generation"], 2)  # draft stays open

    def test_simultaneous_confirms_with_one_key_create_one_revision_and_one_receipt(self):
        lesson_id = self.draft()
        barrier, results = threading.Barrier(2), []

        def confirm():
            barrier.wait()
            results.append(self.drafts.confirm_with_status(OWNER, lesson_id, request_key="save-1", base_revision=0,
                                                           draft_generation=1))

        threads = [threading.Thread(target=confirm) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(10)
        self.assertEqual(len(results), 2)
        # A concurrent caller may see the durable reservation (202) before the
        # holder commits. Both outcomes must identify the same command; after
        # the holder finishes, the single stored receipt is committed and queryable.
        self.assertTrue(all(state in {"created", "replayed", "pending"} for state, _ in results))
        command_ids = {result["command_id"] for _, result in results}
        self.assertEqual(len(command_ids), 1)
        receipt = self.drafts.command_result(OWNER, "lesson.commit", "save-1")
        self.assertEqual(receipt["state"], "committed")
        for state, result in results:
            if state == "pending":
                self.assertEqual(result["state"], "reserved")
            else:
                self.assertEqual(result, receipt)
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)
        self.assertEqual(self.count("commands"), 1)

    # --- 202 reserved: the reservation is committed first, the version is written in a second transaction ---

    def crashed_holder(self, lesson_id, key="save-1", base=0, generation=1):
        """A worker that reserved the command and died before committing the version."""
        return self.drafts.reserve_confirm(OWNER, lesson_id, request_key=key, base_revision=base,
                                           draft_generation=generation)

    def test_same_key_while_a_reservation_is_held_answers_pending_and_writes_nothing(self):
        lesson_id = self.draft()
        held = self.crashed_holder(lesson_id)
        self.assertEqual(held["outcome"], "reserved")
        pending = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual((pending["state"], pending["command_id"]), ("reserved", held["command_id"]))
        self.assertEqual(self.drafts.command_result(OWNER, "lesson.commit", "save-1")["state"], "reserved")
        with self.assertRaises(AppError):  # no version exists yet
            self.drafts.get_lesson(OWNER, lesson_id)
        self.assertEqual(self.count("commands"), 1)

    def test_after_the_lease_the_same_key_takes_over_and_commits_once(self):
        lesson_id = self.draft()
        self.crashed_holder(lesson_id)
        self.clock.value = "2026-11-25T00:02:00Z"  # past the 60 second lease
        receipt = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual((receipt["state"], receipt["revision"]), ("committed", 1))
        self.assertEqual(self.count("commands"), 1)

    def test_a_slow_holder_that_commits_after_a_takeover_gets_the_same_receipt(self):
        lesson_id = self.draft()
        slow = self.crashed_holder(lesson_id)
        self.clock.value = "2026-11-25T00:02:00Z"
        taken = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        late = self.drafts.commit_confirm(slow)
        self.assertEqual(late, taken)
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["revision"], 1)  # no second version
        self.assertEqual(self.count("commands"), 1)

    def test_a_different_request_on_a_reserved_key_is_an_idempotency_conflict(self):
        lesson_id = self.draft()
        self.crashed_holder(lesson_id)
        with self.assertRaises(AppError) as caught:
            self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=2)
        self.assertEqual(caught.exception.code, "IDEMPOTENCY_CONFLICT")

    def test_an_unfinished_reservation_is_kept_far_beyond_the_receipt_period(self):
        lesson_id = self.draft()
        held = self.crashed_holder(lesson_id)
        self.clock.value = "2027-03-01T00:00:00Z"  # months later
        self.assertEqual(self.drafts.expire_receipts(), 0)
        self.assertEqual(self.drafts.command_result(OWNER, "lesson.commit", "save-1")["command_id"], held["command_id"])
        receipt = self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.assertEqual(receipt["revision"], 1)  # an unresolved reservation never answers 410

    def test_commit_failure_that_cannot_even_release_the_reservation_recovers_after_the_lease(self):
        lesson_id = self.draft()
        with self.drafts.store.connect() as conn:  # the commit fails, and so does the release (a crashed worker)
            conn.execute("CREATE TRIGGER boom BEFORE UPDATE ON commands BEGIN SELECT RAISE(ABORT, 'boom'); END")
            conn.execute("CREATE TRIGGER boom2 BEFORE DELETE ON commands BEGIN SELECT RAISE(ABORT, 'boom'); END")
        with self.assertRaises(Exception):
            self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        with self.drafts.store.connect() as conn:
            conn.execute("DROP TRIGGER boom")
            conn.execute("DROP TRIGGER boom2")
        self.assertEqual(self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0,
                                             draft_generation=1)["state"], "reserved")  # still within the lease
        with self.assertRaises(AppError):
            self.drafts.get_lesson(OWNER, lesson_id)  # nothing was half applied
        self.clock.value = "2026-11-25T00:02:00Z"
        self.assertEqual(self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0,
                                             draft_generation=1)["revision"], 1)


if __name__ == "__main__":
    unittest.main()
