"""L1 lesson draft save/read (R03 design 12/02: draft generation, no receipt, replay on generation+1).

Service/Store layer only. HTTP wiring and the closed common ``Error`` shape are a later slice.
Synthetic data in a temporary SQLite file; this is not a real-product acceptance result.
"""
import threading
import unittest
import uuid

from lesson_registration.app.errors import AppError
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, temp_db

OWNER = "owner-a"


def new_lesson_id() -> str:
    return str(uuid.uuid4())


class LessonDraftTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.drafts = LessonDrafts(Store(self.path), self.clock)

    def test_first_save_creates_draft_generation_1(self):
        lesson_id = new_lesson_id()
        saved = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                       content={"total": 240000}, save_token="t-1")
        self.assertEqual(saved["lesson_id"], lesson_id)
        self.assertEqual((saved["base_revision"], saved["draft_generation"]), (0, 1))
        self.assertEqual(saved["content"], {"total": 240000})
        self.assertEqual(saved["save_token"], "t-1")
        self.assertTrue(saved["edit_id"])  # server-issued

    def test_next_save_with_current_generation_advances_and_keeps_edit_id(self):
        lesson_id = new_lesson_id()
        first = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                       content={"total": 240000}, save_token="t-1")
        second = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                                        content={"total": 200000}, save_token="t-2")
        self.assertEqual(second["draft_generation"], 2)
        self.assertEqual(second["content"], {"total": 200000})
        self.assertEqual(second["save_token"], "t-2")
        self.assertEqual(second["edit_id"], first["edit_id"])

    def stored(self, lesson_id):
        with self.drafts.store.connect() as conn:
            row = conn.execute("SELECT draft_generation, content_json FROM lesson_drafts WHERE lesson_id=?",
                               (lesson_id,)).fetchone()
        return row["draft_generation"], row["content_json"]

    def test_stale_generation_is_rejected_with_conflicts_and_server_draft_is_unchanged(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-1")
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")  # other screen saved 20만원 first
        before = self.stored(lesson_id)
        with self.assertRaises(AppError) as caught:
            self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                                   content={"total": 220000}, save_token="t-3")  # stale screen, 22만원
        err = caught.exception
        self.assertEqual(err.code, "STALE_REVISION")
        self.assertEqual(err.conflicts, [{"field": "draft_generation", "expected": 1, "current": 2}])
        self.assertTrue(err.has_open_draft)
        self.assertEqual(self.stored(lesson_id), before)  # 22만원 never written

    def updated_at(self, lesson_id):
        with self.drafts.store.connect() as conn:
            return conn.execute("SELECT updated_at FROM lesson_drafts WHERE lesson_id=?",
                                (lesson_id,)).fetchone()["updated_at"]

    def test_lost_response_resend_returns_current_draft_without_another_write(self):
        lesson_id = new_lesson_id()
        first = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                       content={"total": 200000}, save_token="t-1")  # caller never saw this response
        written_at = self.updated_at(lesson_id)
        self.clock.value = "2026-11-25T00:05:00Z"
        again = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                       content={"total": 200000}, save_token="t-1")
        self.assertEqual(again, first)  # generation 1 stays; no generation 2
        self.assertEqual(self.updated_at(lesson_id), written_at)  # nothing was written

    def test_resend_with_different_content_after_loss_is_still_stale(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 200000}, save_token="t-1")
        with self.assertRaises(AppError) as caught:
            self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                   content={"total": 220000}, save_token="t-2")
        self.assertEqual(caught.exception.conflicts, [{"field": "draft_generation", "expected": 0, "current": 1}])

    def test_other_owners_lesson_id_is_not_found_and_stays_unchanged(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 200000}, save_token="t-1")
        before = self.stored(lesson_id)
        for generation in (0, 1):  # a new-lesson attempt and a current-generation attempt
            with self.assertRaises(AppError) as caught:
                self.drafts.save_draft("owner-b", lesson_id, base_revision=0, draft_generation=generation,
                                       content={"total": 1}, save_token="x")
            self.assertEqual(caught.exception.code, "NOT_FOUND")
        self.assertEqual(self.stored(lesson_id), before)

    def test_get_returns_saved_draft_with_token_and_hides_missing_or_foreign(self):
        lesson_id = new_lesson_id()
        saved = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                       content={"total": 200000}, save_token="t-1")
        self.assertEqual(self.drafts.get_draft(OWNER, lesson_id), saved)
        for owner, target in ((OWNER, new_lesson_id()), ("owner-b", lesson_id)):
            with self.assertRaises(AppError) as caught:
                self.drafts.get_draft(owner, target)
            self.assertEqual(caught.exception.code, "NOT_FOUND")

    def test_two_screens_saving_at_once_leave_exactly_one_winner(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-0")
        barrier = threading.Barrier(2)
        outcomes = {}

        def save(name, total):
            barrier.wait()
            try:
                outcomes[name] = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                                                        content={"total": total}, save_token=name)
            except AppError as exc:
                outcomes[name] = exc

        threads = [threading.Thread(target=save, args=("A", 200000)),
                   threading.Thread(target=save, args=("B", 220000))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(10)
        winners = [k for k, v in outcomes.items() if isinstance(v, dict)]
        losers = [k for k, v in outcomes.items() if isinstance(v, AppError)]
        self.assertEqual((len(winners), len(losers)), (1, 1))
        self.assertEqual(outcomes[losers[0]].code, "STALE_REVISION")
        saved = self.drafts.get_draft(OWNER, lesson_id)
        self.assertEqual(saved["draft_generation"], 2)  # only one write happened
        self.assertEqual(saved["save_token"], winners[0])
        self.assertEqual(saved["content"], {"total": 200000 if winners[0] == "A" else 220000})

    def test_sixty_minutes_per_session_survives_save_reopen_and_confirm_unchanged(self):
        lesson = {"title": "보컬 레슨", "packages": [{"total_price_krw": 200000, "sessions": 4,
                                                      "minutes_per_session": 60, "period": "month"}]}
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0, content=lesson, save_token="t-1")
        reopened = LessonDrafts(Store(self.path), self.clock)  # a fresh service over the same file, like a new visit
        draft = reopened.get_draft(OWNER, lesson_id)
        self.assertEqual(draft["content"], lesson)
        self.assertEqual(draft["content"]["packages"][0]["minutes_per_session"], 60)  # kept as typed, not rounded to 90
        reopened.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)
        again = LessonDrafts(Store(self.path), self.clock).get_lesson(OWNER, lesson_id)
        self.assertEqual(again["content"], lesson)

    def test_a_new_save_requires_a_token_of_1_to_64_characters(self):
        for bad in (None, "", "x" * 65, 7):
            with self.assertRaises(AppError) as caught:
                self.drafts.save_draft(OWNER, new_lesson_id(), base_revision=0, draft_generation=0,
                                       content={"total": 1}, save_token=bad)
            self.assertEqual(caught.exception.code, "INVALID_REQUEST", bad)
        lesson_id = new_lesson_id()  # nothing was written by the refused attempts
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0, content={"total": 1},
                               save_token="x" * 64)

    def test_a_draft_saved_before_tokens_were_required_stays_readable_and_gets_one_on_the_next_save(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-1")
        with self.drafts.store.connect() as conn:  # an older record without the token
            conn.execute("UPDATE lesson_drafts SET save_token=NULL WHERE lesson_id=?", (lesson_id,))
        self.assertIsNone(self.drafts.get_draft(OWNER, lesson_id)["save_token"])  # still opens
        nxt = self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=1,
                                     content={"total": 200000}, save_token="t-2")
        self.assertEqual((nxt["draft_generation"], nxt["save_token"]), (2, "t-2"))

    def test_a_stale_save_on_a_closed_draft_reports_that_no_draft_is_open(self):
        lesson_id = new_lesson_id()
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": 240000}, save_token="t-1")
        self.drafts.confirm(OWNER, lesson_id, request_key="save-1", base_revision=0, draft_generation=1)  # closes it
        with self.assertRaises(AppError) as caught:  # an old window still holds generation 0
            self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                                   content={"total": 220000}, save_token="t-3")
        self.assertEqual(caught.exception.code, "STALE_REVISION")
        self.assertEqual(caught.exception.conflicts, [{"field": "draft_generation", "expected": 0, "current": 1}])
        self.assertIs(caught.exception.has_open_draft, False)  # nothing for the teacher to restore


if __name__ == "__main__":
    unittest.main()
