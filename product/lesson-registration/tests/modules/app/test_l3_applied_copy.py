"""L3 applied copy (R03 design 12/02): draft, latest copy and applied copy change independently.

The applied copy holds only what an independent observation confirmed on the platform, per target.
Service/Store layer, synthetic data, temporary SQLite. Not a real-product acceptance result.
"""
import threading
import unittest
import uuid

from lesson_registration.app.errors import AppError
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, temp_db

OWNER = "owner-a"
TARGET = dict(platform="kmong", object_kind="service_listing", registration_id="reg-1",
              target_id="kmong-product-1", account_ref="account-1")


class AppliedCopyTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.drafts = LessonDrafts(Store(self.path), self.clock)

    def confirmed_lesson(self, total=240000):
        lesson_id = str(uuid.uuid4())
        self.drafts.save_draft(OWNER, lesson_id, base_revision=0, draft_generation=0,
                               content={"total": total}, save_token="t-1")
        self.drafts.confirm(OWNER, lesson_id, request_key=f"save-{lesson_id}", base_revision=0, draft_generation=1)
        return lesson_id

    def test_latest_copy_and_applied_copy_show_two_prices_after_a_new_confirm(self):
        lesson_id = self.confirmed_lesson(240000)  # revision 1
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"total": 240000},
                                   complete=True, **TARGET)  # the platform shows 24만원
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-2")
        self.drafts.confirm(OWNER, lesson_id, request_key="save-2", base_revision=1, draft_generation=2)  # 20만원
        self.assertEqual(self.drafts.get_lesson(OWNER, lesson_id)["content"], {"total": 200000})
        applied = self.drafts.get_applied(OWNER, lesson_id)
        self.assertEqual(len(applied), 1)
        self.assertEqual((applied[0]["lesson_revision"], applied[0]["values"]), (1, {"total": 240000}))

    def test_a_partial_confirmation_updates_only_confirmed_fields_and_keeps_the_applied_revision(self):
        lesson_id = self.confirmed_lesson(240000)
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1,
                                   confirmed_values={"total": 240000, "status": "draft"}, complete=True, **TARGET)
        # revision 2 (20만원) was submitted, but only the submission is confirmed, not the price
        partial = self.drafts.record_applied(OWNER, lesson_id, lesson_revision=2,
                                             confirmed_values={"status": "submitted"}, complete=False, **TARGET)
        self.assertEqual(partial["values"], {"total": 240000, "status": "submitted"})
        self.assertEqual(partial["lesson_revision"], 1)  # the price still belongs to revision 1
        stored = self.drafts.get_applied(OWNER, lesson_id)
        self.assertEqual(len(stored), 1)
        self.assertEqual((stored[0]["lesson_revision"], stored[0]["values"]),
                         (1, {"total": 240000, "status": "submitted"}))
        full = self.drafts.record_applied(OWNER, lesson_id, lesson_revision=2,
                                          confirmed_values={"total": 200000, "status": "published"},
                                          complete=True, **TARGET)
        self.assertEqual((full["lesson_revision"], full["values"]),
                         (2, {"total": 200000, "status": "published"}))  # now every prepared field is confirmed

    def test_applied_copy_is_hidden_from_other_owners_and_missing_lessons(self):
        lesson_id = self.confirmed_lesson()
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"total": 240000},
                                   complete=True, **TARGET)
        for owner, target in (("owner-b", lesson_id), (OWNER, str(uuid.uuid4()))):
            with self.assertRaises(AppError) as caught:
                self.drafts.record_applied(owner, target, lesson_revision=1, confirmed_values={"total": 1},
                                           complete=True, **TARGET)
            self.assertEqual(caught.exception.code, "NOT_FOUND")
            with self.assertRaises(AppError) as caught:
                self.drafts.get_applied(owner, target)
            self.assertEqual(caught.exception.code, "NOT_FOUND")
        self.assertEqual(self.drafts.get_applied(OWNER, lesson_id)[0]["values"], {"total": 240000})
        self.assertEqual(self.drafts.get_applied(OWNER, self.confirmed_lesson()), [])  # none recorded yet

    def test_draft_saves_and_applied_updates_running_at_once_never_overwrite_each_other(self):
        lesson_id = self.confirmed_lesson(240000)  # latest copy: revision 1, 24만원
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1,
                                   confirmed_values={"total": 240000, "status": "draft"}, complete=True, **TARGET)
        self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=1,
                               content={"total": 200000}, save_token="t-0")  # editing 20만원, generation 2
        rounds, errors = 20, []

        def keep_editing():
            try:
                for i in range(rounds):
                    self.drafts.save_draft(OWNER, lesson_id, base_revision=1, draft_generation=2 + i,
                                           content={"total": 200000 + i}, save_token=f"e-{i}")
            except Exception as exc:  # noqa: BLE001 - surfaced through the assertion below
                errors.append(exc)

        def keep_observing():
            try:
                for i in range(rounds):
                    self.drafts.record_applied(OWNER, lesson_id, lesson_revision=2,
                                               confirmed_values={"status": f"s-{i}"}, complete=False, **TARGET)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=keep_editing), threading.Thread(target=keep_observing)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertEqual(errors, [])
        draft = self.drafts.get_draft(OWNER, lesson_id)  # the editing draft kept every one of its own saves
        self.assertEqual((draft["draft_generation"], draft["content"]), (2 + rounds, {"total": 200000 + rounds - 1}))
        latest = self.drafts.get_lesson(OWNER, lesson_id)  # the confirmed copy was not touched by either
        self.assertEqual((latest["revision"], latest["content"]), (1, {"total": 240000}))
        applied = self.drafts.get_applied(OWNER, lesson_id)[0]  # the platform copy kept its confirmed price
        self.assertEqual((applied["lesson_revision"], applied["values"]),
                         (1, {"total": 240000, "status": f"s-{rounds - 1}"}))

    def test_two_products_of_the_same_kind_keep_separate_applied_values(self):
        lesson_id = self.confirmed_lesson(240000)
        second = {**TARGET, "target_id": "kmong-product-2", "registration_id": "reg-2"}
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1,
                                   confirmed_values={"total": 240000, "status": "draft"}, complete=True, **TARGET)
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1,
                                   confirmed_values={"total": 150000, "status": "draft"}, complete=True, **second)
        # only the second product is confirmed to be submitted
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"status": "submitted"},
                                   complete=False, **second)
        applied = {row["target_id"]: row for row in self.drafts.get_applied(OWNER, lesson_id)}
        self.assertEqual(set(applied), {"kmong-product-1", "kmong-product-2"})
        self.assertEqual(applied["kmong-product-1"]["values"], {"total": 240000, "status": "draft"})
        self.assertEqual(applied["kmong-product-2"]["values"], {"total": 150000, "status": "submitted"})
        self.assertEqual(applied["kmong-product-2"]["account_ref"], "account-1")

    def test_the_same_product_under_another_account_is_refused(self):
        lesson_id = self.confirmed_lesson()
        self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"total": 240000},
                                   complete=True, **TARGET)
        with self.assertRaises(AppError) as caught:
            self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"total": 1},
                                       complete=True, **{**TARGET, "account_ref": "account-2"})
        self.assertEqual(caught.exception.code, "ACCOUNT_MISMATCH")
        self.assertEqual(self.drafts.get_applied(OWNER, lesson_id)[0]["values"], {"total": 240000})
        for field in ("target_id", "account_ref"):  # an exact product and account are required
            with self.assertRaises(AppError) as caught:
                self.drafts.record_applied(OWNER, lesson_id, lesson_revision=1, confirmed_values={"x": 1},
                                           complete=True, **{**TARGET, field: ""})
            self.assertEqual(caught.exception.code, "INVALID_REQUEST")


if __name__ == "__main__":
    unittest.main()
