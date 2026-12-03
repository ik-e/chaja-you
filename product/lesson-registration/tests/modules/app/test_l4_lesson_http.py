"""L4 lesson HTTP routes (R03 design 12/02, option B: lesson routes answer with their own Problem shape).

Real loopback HTTP, synthetic owners, temporary SQLite. H1-H9 keep the common ``Error`` shape untouched.
Not a real-product acceptance result.
"""
import unittest
import uuid

from lesson_registration.app.coordinator import Coordinator
from lesson_registration.app.http import create_app
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, GatewayRuntime, SchemaPrep, temp_db
from test_s8_http import running

CONTENT = {"packages": [{"total_price_krw": 200000, "sessions": 4, "minutes_per_session": 60, "period": "month"}]}


class LessonHttpTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.drafts = LessonDrafts(Store(self.path), self.clock)
        rt = GatewayRuntime("kmong")
        self.co = Coordinator(Store(self.path), prep=SchemaPrep("kmong"), exec_port=rt)

    def app(self):
        return create_app(self.co, dev_owner_header=True, lessons=self.drafts)

    def put(self, client, lesson_id, generation=0, content=CONTENT, token="t-1", base=0):
        return client.put(f"/v1/lessons/{lesson_id}/draft",
                          json={"base_revision": base, "draft_generation": generation, "content": content,
                                "save_token": token})

    def test_put_saves_a_new_draft_and_get_returns_it(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            saved = self.put(client, lesson_id)
            self.assertEqual(saved.status_code, 200, saved.text)
            body = saved.json()
            self.assertEqual((body["lesson_id"], body["base_revision"], body["draft_generation"], body["save_token"]),
                             (lesson_id, 0, 1, "t-1"))
            self.assertEqual(body["content"], CONTENT)
            self.assertTrue(body["edit_id"])
            fetched = client.get(f"/v1/lessons/{lesson_id}/draft")
            self.assertEqual((fetched.status_code, fetched.json()), (200, body))

    def test_stale_put_answers_409_problem_with_conflicts_and_the_server_draft_stays(self):
        lesson_id = str(uuid.uuid4())
        first = {"packages": [{"total_price_krw": 200000}]}
        second = {"packages": [{"total_price_krw": 220000}]}
        with running(self.app()) as client:
            self.assertEqual(self.put(client, lesson_id, 0, first, "t-1").status_code, 200)  # screen A: 20만원
            late = self.put(client, lesson_id, 0, second, "t-2")  # screen B still holds generation 0: 22만원
            self.assertEqual(late.status_code, 409, late.text)
            body = late.json()
            self.assertEqual(body["code"], "STALE_REVISION")
            self.assertEqual(body["conflicts"], [{"field": "draft_generation", "expected": 0, "current": 1}])
            self.assertIs(body["has_open_draft"], True)
            self.assertEqual(set(body), {"code", "message", "conflicts", "has_open_draft"})
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}/draft").json()["content"], first)  # 20만원 stays

    def test_bad_input_is_400_and_writes_nothing(self):
        lesson_id = str(uuid.uuid4())
        bad_bodies = [{}, {"base_revision": 0, "draft_generation": 0}, {"base_revision": -1, "draft_generation": 0,
                      "content": {}}, {"base_revision": True, "draft_generation": 0, "content": {}},
                      {"base_revision": 0, "draft_generation": 0, "content": [], "save_token": "x"},
                      {"base_revision": 0, "draft_generation": 0, "content": {}, "save_token": "x" * 65},
                      {"base_revision": 0, "draft_generation": 0, "content": {}, "edit_id": "e-1"},
                      {"base_revision": 0, "draft_generation": 0, "content": {}},  # token is required
                      {"base_revision": 0, "draft_generation": 0, "content": {}, "save_token": ""}]
        with running(self.app()) as client:
            for body in bad_bodies:
                response = client.put(f"/v1/lessons/{lesson_id}/draft", json=body)
                self.assertEqual((response.status_code, response.json()["code"]), (400, "INVALID_REQUEST"), body)
            self.assertEqual(client.put("/v1/lessons/not-a-uuid/draft", json={"base_revision": 0,
                             "draft_generation": 0, "content": {}}).status_code, 400)
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}/draft").status_code, 404)  # nothing was created

    def test_missing_identity_is_401_and_another_owner_sees_404(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.assertEqual(self.put(client, lesson_id).status_code, 200)
            anonymous = client.get(f"/v1/lessons/{lesson_id}/draft", headers={"X-Mock-Owner": ""})
            self.assertEqual((anonymous.status_code, anonymous.json()["code"]), (401, "UNAUTHENTICATED"))
            foreign = client.get(f"/v1/lessons/{lesson_id}/draft", headers={"X-Mock-Owner": "owner-b"})
            self.assertEqual((foreign.status_code, foreign.json()["code"]), (404, "NOT_FOUND"))
            foreign_put = client.put(f"/v1/lessons/{lesson_id}/draft", headers={"X-Mock-Owner": "owner-b"},
                                     json={"base_revision": 0, "draft_generation": 1, "content": {},
                                           "save_token": "t-x"})
            self.assertEqual(foreign_put.status_code, 404)

    def post(self, client, lesson_id, key="save-1", base=0, generation=1):
        return client.post(f"/v1/lessons/{lesson_id}/revisions",
                           json={"request_key": key, "base_revision": base, "draft_generation": generation})

    def test_confirm_is_201_then_200_on_resend_and_the_latest_copy_and_command_are_readable(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.put(client, lesson_id)
            created = self.post(client, lesson_id)
            self.assertEqual(created.status_code, 201, created.text)
            receipt = created.json()
            self.assertEqual((receipt["state"], receipt["lesson_id"], receipt["revision"]),
                             ("committed", lesson_id, 1))
            self.assertEqual(set(receipt), {"command_id", "state", "lesson_id", "revision", "confirmed_at"})
            self.assertEqual(receipt["confirmed_at"], "2026-11-25T00:00:00Z")
            self.clock.value = "2026-11-25T00:09:00Z"  # a later resend still shows the first confirmation time
            again = self.post(client, lesson_id)
            self.assertEqual((again.status_code, again.json()), (200, receipt))
            latest = client.get(f"/v1/lessons/{lesson_id}")
            self.assertEqual((latest.status_code, latest.json()["revision"], latest.json()["content"]), (200, 1, CONTENT))
            command = client.get("/v1/commands/lesson.commit/save-1")
            self.assertEqual((command.status_code, command.json()), (200, receipt))
            self.assertEqual(client.get("/v1/commands/lesson.commit/unknown-key").status_code, 404)

    def test_same_key_with_another_request_is_409_idempotency_conflict(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.put(client, lesson_id)
            self.assertEqual(self.post(client, lesson_id).status_code, 201)
            clash = self.post(client, lesson_id, generation=2)
            self.assertEqual((clash.status_code, clash.json()["code"]), (409, "IDEMPOTENCY_CONFLICT"))

    def test_stale_confirm_is_409_with_every_conflicting_field_and_no_change_is_422_with_a_reason(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.put(client, lesson_id)
            self.assertEqual(self.post(client, lesson_id).status_code, 201)
            self.put(client, lesson_id, generation=1, base=1, token="t-2",
                     content={"packages": [{"total_price_krw": 180000}]})
            stale = self.post(client, lesson_id, key="save-2", base=0, generation=1)
            self.assertEqual(stale.status_code, 409, stale.text)
            self.assertEqual(stale.json()["conflicts"], [{"field": "base_revision", "expected": 0, "current": 1},
                                                          {"field": "draft_generation", "expected": 1, "current": 2}])
            self.put(client, lesson_id, generation=2, base=1, token="t-3", content=CONTENT)  # back to the latest copy
            unchanged = self.post(client, lesson_id, key="save-3", base=1, generation=3)
            self.assertEqual((unchanged.status_code, unchanged.json()["code"], unchanged.json()["reason"]),
                             (422, "VALIDATION_FAILED", "no_change"))

    def test_a_held_reservation_answers_202_and_an_old_receipt_answers_410_without_a_lesson_id(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.put(client, lesson_id)
            held = self.drafts.reserve_confirm("owner-a", lesson_id, request_key="save-1", base_revision=0,
                                               draft_generation=1)  # a worker that reserved and stopped
            pending = self.post(client, lesson_id)
            self.assertEqual((pending.status_code, pending.json()),
                             (202, {"command_id": held["command_id"], "state": "reserved"}))
            self.assertEqual(client.get("/v1/commands/lesson.commit/save-1").status_code, 202)
            self.clock.value = "2026-11-25T00:02:00Z"
            self.assertEqual(self.post(client, lesson_id).status_code, 201)  # the lease ended: taken over
            self.clock.value = "2026-12-25T00:02:00Z"  # exactly 30 days after the confirm (00:02:00)
            for response in (self.post(client, lesson_id), client.get("/v1/commands/lesson.commit/save-1")):
                self.assertEqual(response.status_code, 410, response.text)
                self.assertEqual(response.json(), {
                    "code": "COMMAND_RECEIPT_EXPIRED", "message": response.json()["message"],
                    "kind": "lesson.commit", "expires_at": "2026-12-25T00:02:00Z"})
                self.assertTrue(response.json()["message"])

    def test_a_stale_save_on_a_closed_draft_answers_has_open_draft_false(self):
        lesson_id = str(uuid.uuid4())
        with running(self.app()) as client:
            self.put(client, lesson_id)  # one window saves generation 1
            self.assertEqual(self.post(client, lesson_id).status_code, 201)  # and confirms: the draft closes
            old_window = self.put(client, lesson_id, generation=0, token="t-2",
                                  content={"packages": [{"total_price_krw": 220000}]})
            self.assertEqual(old_window.status_code, 409, old_window.text)
            self.assertIs(old_window.json()["has_open_draft"], False)  # nothing for the teacher to reopen
            self.assertEqual(old_window.json()["conflicts"],
                             [{"field": "draft_generation", "expected": 0, "current": 1}])


if __name__ == "__main__":
    unittest.main()
