"""L7 goal summary per lesson (R03 design: only terminal accepted goals are counted, unaccepted goals never are).

Service/Store layer. The product has no lesson-to-registration link yet, so the goal list is injected.
Synthetic data, temporary SQLite. Not a real-product acceptance result.
"""
import unittest
import uuid

from lesson_registration.app.errors import AppError
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, temp_db

OWNER = "owner-a"


def goal(rid, accepted, job_state=None, verdict=None, hold=None, field=None):
    return {"registration_id": rid, "lesson_revision": 1, "platform": "kmong", "object_kind": "service_listing",
            "acceptance_state": "accepted" if accepted else "not_accepted", "hold_reason_code": hold,
            "job_state": job_state, "goal_verdict": verdict, "last_observed_at": None,
            "can_check_observation": False, "hold_reason_field": field}


class RegistrationSummaryTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.goals = []
        self.drafts = LessonDrafts(Store(self.path), FixedClock(),
                                   registration_items=lambda owner, lesson_id: [dict(g) for g in self.goals])
        self.lesson_id = str(uuid.uuid4())
        self.drafts.save_draft(OWNER, self.lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-1")
        self.drafts.confirm(OWNER, self.lesson_id, request_key="save-1", base_revision=0, draft_generation=1)

    def summary(self):
        return self.drafts.registration_summary(OWNER, self.lesson_id)

    def test_no_accepted_goal_is_preparing_not_finished(self):
        self.goals = [goal("A", False, hold="missing", field="/packages/0/period"),
                      goal("B", False, hold="missing", field="/packages/1/minutes_per_session")]
        out = self.summary()
        self.assertEqual((out["lesson_id"], out["latest_revision"]), (self.lesson_id, 1))
        self.assertEqual(out["summary"], {"accepted_count": 0, "running_count": 0, "terminal_count": 0,
                                          "not_accepted_count": 2, "all_accepted_terminal": False,
                                          "verdict_counts": {"confirmed": 0, "unknown": 0, "not_reached": 0, "failed": 0}})
        self.assertEqual([g["registration_id"] for g in out["items"]], ["A", "B"])  # each goal keeps its hold reason
        self.assertEqual(out["items"][0]["hold_reason_field"], "/packages/0/period")

    def test_one_accepted_goal_finished_and_one_on_hold_counts_only_the_accepted_one(self):
        self.goals = [goal("A", True, "done", "confirmed"), goal("B", False, hold="missing", field="/p")]
        s = self.summary()["summary"]
        self.assertEqual((s["accepted_count"], s["terminal_count"], s["all_accepted_terminal"], s["not_accepted_count"]),
                         (1, 1, True, 1))
        self.assertEqual(s["verdict_counts"], {"confirmed": 1, "unknown": 0, "not_reached": 0, "failed": 0})

    def test_running_goal_keeps_the_bundle_open_and_each_verdict_is_counted_apart(self):
        self.goals = [goal("A", True, "active"), goal("B", True, "done", "confirmed")]
        s = self.summary()["summary"]
        self.assertEqual((s["running_count"], s["terminal_count"], s["all_accepted_terminal"]), (1, 1, False))
        self.goals = [goal("A", True, "stopped", "failed"), goal("B", True, "stopped", "unknown"),
                      goal("C", True, "stopped", "not_reached"), goal("D", True, "done", "confirmed")]
        s = self.summary()["summary"]
        self.assertTrue(s["all_accepted_terminal"])
        self.assertEqual(s["verdict_counts"], {"confirmed": 1, "unknown": 1, "not_reached": 1, "failed": 1})

    def test_inconsistent_goal_records_are_refused_instead_of_counted(self):
        broken = [goal("A", False, job_state="active", hold="missing", field="/p"),  # unaccepted but running
                  goal("A", False, verdict="confirmed", hold="missing", field="/p"),  # unaccepted but judged
                  goal("A", True, "done"),  # finished without a verdict
                  goal("A", True, "done", "nonsense"),
                  goal("A", True)]  # accepted without a run state
        for record in broken:
            self.goals = [record]
            with self.assertRaises(AppError) as caught:
                self.summary()
            self.assertEqual(caught.exception.code, "RUNTIME_ERROR", record)

    def test_another_owner_and_a_missing_lesson_are_not_found(self):
        self.goals = [goal("A", True, "done", "confirmed")]
        for owner, lesson in (("owner-b", self.lesson_id), (OWNER, str(uuid.uuid4()))):
            with self.assertRaises(AppError) as caught:
                self.drafts.registration_summary(owner, lesson)
            self.assertEqual(caught.exception.code, "NOT_FOUND")

    def test_the_summary_stays_visible_while_deleting_and_disappears_after_the_retention(self):
        self.goals = [goal("A", True, "stopped", "unknown")]
        impact = self.drafts.deletion_impact(OWNER, self.lesson_id)
        self.drafts.retire(OWNER, self.lesson_id, request_key="del-1", base_revision=1, impact_ref=impact["impact_ref"])
        self.assertEqual(self.summary()["summary"]["verdict_counts"]["unknown"], 1)  # the result can still be checked
        self.assertTrue(self.drafts.close_retention_wait(OWNER, self.lesson_id))
        self.drafts.clock.value = "2026-12-25T00:00:00Z"
        self.assertEqual(self.drafts.purge_retired(), 1)
        with self.assertRaises(AppError) as caught:
            self.summary()
        self.assertEqual(caught.exception.code, "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
