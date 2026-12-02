"""L5 lesson retirement (R03 design 12/02, accepted R02 agenda 2): DELETING blocks new work, results stay checkable.

Service/Store layer, synthetic data, temporary SQLite. Not a real-product acceptance result.
"""
import unittest
import uuid

from lesson_registration.app.errors import AppError
from lesson_registration.app.lessons import LessonDrafts, ReceiptExpired
from lesson_registration.app.store import Store
from support import FixedClock, temp_db

OWNER = "owner-a"
TARGET = dict(platform="kmong", object_kind="service_listing", registration_id="reg-1",
              target_id="kmong-product-1", account_ref="account-1")


class LessonRetireTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.active = []  # registration ids the app reports as accepted and not yet ended
        self.drafts = LessonDrafts(Store(self.path), self.clock, active_registrations=lambda owner, lesson: list(self.active))

    def lesson_with_pending_submission(self):
        """Confirmed r1, an open draft being edited, and a Kmong submission whose result is still unknown."""
        lesson_id = str(uuid.uuid4())
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-1")
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"status": "draft"},
                                   complete=False, **TARGET)
        self.active.append("reg-1")  # submitted, result not confirmed yet
        return lesson_id

    def retire(self, lesson_id, key="del-1", base=1):
        impact = self.drafts.deletion_impact(OWNER, lesson_id)
        return self.drafts.retire(OWNER, lesson_id, request_key=key, base_revision=base,
                                  impact_ref=impact["impact_ref"])

    def test_retire_accepts_while_work_is_in_progress_and_blocks_only_new_work(self):
        lesson_id = self.lesson_with_pending_submission()
        impact = self.drafts.deletion_impact(OWNER, lesson_id)
        self.assertEqual(impact["blockers"], [])  # in-progress work no longer refuses the request
        self.assertCountEqual(impact["affected_refs"], [
            {"kind": "active_registration", "ref": "reg-1"},
            {"kind": "open_draft", "ref": self.drafts.get_draft(OWNER, lesson_id)["edit_id"]},
            {"kind": "external_post", "ref": "kmong:service_listing:kmong-product-1"}])
        receipt = self.drafts.retire(OWNER, lesson_id, request_key="del-1", base_revision=1,
                                     impact_ref=impact["impact_ref"])
        self.assertEqual((receipt["state"], receipt["lesson_id"]), ("retired", lesson_id))
        # new work is refused at once
        for call in (lambda: self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=2,
                                                    content={"total": 1}, save_token="t-3"),
                     lambda: self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=1,
                                                 draft_generation=2)):
            with self.assertRaises(AppError) as caught:
                call()
            self.assertEqual(caught.exception.code, "INVALID_PHASE")
        # the lesson itself is out of sight, but the submission's result can still be checked and completed
        for read in (self.drafts.get_lesson, self.drafts.get_draft):
            with self.assertRaises(AppError) as caught:
                read(OWNER, lesson_id)
            self.assertEqual(caught.exception.code, "NOT_FOUND")
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"status": "submitted"},
                                   complete=False, **TARGET)  # a late observation is still recorded
        self.assertEqual(self.drafts.get_applied(OWNER, lesson_id)[0]["values"], {"status": "submitted"})
        self.assertEqual(self.drafts.command_result(OWNER, "lesson.commit", "save-1")["revision"], 1)

    def test_retire_resend_returns_the_receipt_a_different_request_conflicts_and_it_expires_at_day_30(self):
        lesson_id = self.lesson_with_pending_submission()
        impact_ref = self.drafts.deletion_impact(OWNER, lesson_id)["impact_ref"]
        first = self.drafts.retire(OWNER, lesson_id, request_key="del-1", base_revision=1, impact_ref=impact_ref)
        again = self.drafts.retire(OWNER, lesson_id, request_key="del-1", base_revision=1, impact_ref=impact_ref)
        self.assertEqual(again, first)  # same key, same request: the receipt, nothing written twice
        with self.assertRaises(AppError) as caught:
            self.drafts.retire(OWNER, lesson_id, request_key="del-1", base_revision=0, impact_ref=impact_ref)
        self.assertEqual(caught.exception.code, "IDEMPOTENCY_CONFLICT")
        self.assertEqual(self.drafts.command_result(OWNER, "lesson.retire", "del-1"), first)
        self.clock.value = "2026-12-25T00:00:00Z"  # day 30
        with self.assertRaises(ReceiptExpired) as expired:
            self.drafts.command_result(OWNER, "lesson.retire", "del-1")
        self.assertEqual((expired.exception.kind, expired.exception.expires_at),
                         ("lesson.retire", "2026-12-25T00:00:00Z"))
    def count(self, table, where="1=1"):
        with self.drafts.store.connect() as conn:
            return conn.execute(f"SELECT COUNT(*) AS n FROM {table} WHERE {where}").fetchone()["n"]

    def test_a_changed_impact_or_stale_revision_refuses_the_request_and_changes_nothing(self):
        lesson_id = self.lesson_with_pending_submission()
        impact_ref = self.drafts.deletion_impact(OWNER, lesson_id)["impact_ref"]
        self.active.append("reg-2")  # another submission was accepted after the teacher looked at the impact
        with self.assertRaises(AppError) as caught:
            self.drafts.retire(OWNER, lesson_id, request_key="del-1", base_revision=1, impact_ref=impact_ref)
        self.assertEqual(caught.exception.code, "APPROVAL_INVALID")
        fresh = self.drafts.deletion_impact(OWNER, lesson_id)["impact_ref"]
        with self.assertRaises(AppError) as caught:
            self.drafts.retire(OWNER, lesson_id, request_key="del-2", base_revision=0, impact_ref=fresh)
        self.assertEqual(caught.exception.conflicts, [{"field": "base_revision", "expected": 0, "current": 1}])
        self.assertEqual(self.count("lesson_lifecycle"), 0)  # still active
        self.assertEqual(self.drafts.get_draft(OWNER, lesson_id)["draft_generation"], 2)  # draft still open
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=2,
                               content={"total": 150000}, save_token="t-9")  # editing still works

    def test_a_confirm_reserved_before_the_request_cannot_commit_after_it(self):
        lesson_id = self.lesson_with_pending_submission()
        held = self.drafts.reserve_confirm(OWNER, lesson_id, request_key="save-2", base_revision=1,
                                           draft_generation=2)
        self.retire(lesson_id)
        with self.assertRaises(AppError) as caught:
            self.drafts.commit_confirm(held)
        self.assertEqual(caught.exception.code, "INVALID_PHASE")
        with self.drafts.store.connect() as conn:
            revision = conn.execute("SELECT revision FROM lesson_revisions WHERE lesson_id=?",
                                    (lesson_id,)).fetchone()["revision"]
        self.assertEqual(revision, 1)  # no version 2 appeared after the deletion request

    def test_another_owner_cannot_see_or_trigger_a_deletion(self):
        lesson_id = self.lesson_with_pending_submission()
        for call in (lambda: self.drafts.deletion_impact("owner-b", lesson_id),
                     lambda: self.drafts.retire("owner-b", lesson_id, request_key="x", base_revision=1,
                                                impact_ref="x")):
            with self.assertRaises(AppError) as caught:
                call()
            self.assertEqual(caught.exception.code, "NOT_FOUND")
        self.retire(lesson_id)
        with self.assertRaises(AppError) as caught:  # not "INVALID_PHASE": that would reveal the lesson exists
            self.drafts.save_draft("owner-b", lesson_id, base_revision=1, draft_generation=2,
                                   content={}, save_token="x")
        self.assertEqual(caught.exception.code, "NOT_FOUND")

    def test_retention_counts_30_days_from_the_end_of_all_accepted_work_and_never_while_a_result_is_open(self):
        lesson_id = self.lesson_with_pending_submission()
        self.retire(lesson_id)
        # the result is still unknown: the retention period does not start, nothing is purged even a year later
        self.clock.value = "2027-11-25T00:00:00Z"
        self.assertEqual(self.drafts.purge_retired(), 0)
        self.assertEqual(len(self.drafts.get_applied(OWNER, lesson_id)), 1)
        # the submission result is finally confirmed or handed back to the teacher: counting starts now
        self.assertFalse(self.drafts.close_retention_wait(OWNER, lesson_id))  # work is still open: not counting
        self.assertEqual(self.drafts.purge_retired(), 0)
        self.active.clear()  # all accepted work ended and no result is left open
        self.assertTrue(self.drafts.close_retention_wait(OWNER, lesson_id))
        self.clock.value = "2027-12-24T23:59:59Z"  # one second before day 30
        self.assertEqual(self.drafts.purge_retired(), 0)
        self.assertEqual(len(self.drafts.get_applied(OWNER, lesson_id)), 1)
        self.clock.value = "2027-12-25T00:00:00Z"  # day 30
        self.assertEqual(self.drafts.purge_retired(), 1)
        for table in ("lesson_drafts", "lesson_revisions", "lesson_applied"):
            self.assertEqual(self.count(table, f"lesson_id='{lesson_id}'"), 0, table)
        with self.assertRaises(AppError) as caught:
            self.drafts.get_applied(OWNER, lesson_id)
        self.assertEqual(caught.exception.code, "NOT_FOUND")
        with self.drafts.store.connect() as conn:
            state = conn.execute("SELECT state FROM lesson_lifecycle WHERE lesson_id=?", (lesson_id,)).fetchone()
        self.assertEqual(state["state"], "DELETED")
        self.assertEqual(self.count("commands", "request_key IN ('save-1','del-1')"), 2)  # used keys are kept


if __name__ == "__main__":
    unittest.main()
