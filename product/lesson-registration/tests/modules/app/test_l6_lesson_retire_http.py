"""L6 lesson deletion over HTTP (R03 design 12/02). Real loopback HTTP, synthetic owner, temporary SQLite.

Lesson routes answer with their own ``Problem`` shape; H1-H9 keep the common ``Error``. Not a real-product result.
"""
import unittest
import uuid

from lesson_registration.app.coordinator import Coordinator
from lesson_registration.app.http import create_app
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, GatewayRuntime, SchemaPrep, temp_db
from test_s8_http import running

CONTENT = {"packages": [{"total_price_krw": 200000, "minutes_per_session": 60}]}


class LessonRetireHttpTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.clock = FixedClock()
        self.active = ["reg-1"]  # a submission is still waiting for its result
        self.drafts = LessonDrafts(Store(self.path), self.clock, active_registrations=lambda owner, lesson: list(self.active))
        self.co = Coordinator(Store(self.path), prep=SchemaPrep("kmong"), exec_port=GatewayRuntime("kmong"))

    def app(self):
        return create_app(self.co, dev_owner_header=True, lessons=self.drafts)

    def confirmed_lesson(self, client):
        lesson_id = str(uuid.uuid4())
        client.put(f"/v1/lessons/{lesson_id}/draft", json={"base_revision": 0, "draft_generation": 0,
                                                           "content": CONTENT, "save_token": "t-1"})
        client.post(f"/v1/lessons/{lesson_id}/revisions", json={"request_key": "save-1", "base_revision": 0,
                                                                "draft_generation": 1})
        return lesson_id

    def retire(self, client, lesson_id, impact_ref, key="del-1", base=1, **extra):
        body = {"request_key": key, "base_revision": base, "impact_ref": impact_ref, "approved": True, **extra}
        return client.post(f"/v1/lessons/{lesson_id}/retirement", json=body)

    def test_impact_lists_work_in_progress_without_refusing_and_retirement_blocks_new_work(self):
        with running(self.app()) as client:
            lesson_id = self.confirmed_lesson(client)
            impact = client.get(f"/v1/lessons/{lesson_id}/deletion-impact")
            self.assertEqual(impact.status_code, 200, impact.text)
            body = impact.json()
            self.assertEqual(body["blockers"], [])
            self.assertEqual(body["affected_refs"], [{"kind": "active_registration", "ref": "reg-1"}])
            done = self.retire(client, lesson_id, body["impact_ref"])
            self.assertEqual(done.status_code, 200, done.text)
            receipt = done.json()
            self.assertEqual((receipt["lesson_id"], receipt["state"]), (lesson_id, "retired"))
            self.assertEqual(set(receipt), {"command_id", "lesson_id", "state"})
            self.assertEqual(self.retire(client, lesson_id, body["impact_ref"]).json(), receipt)  # resend: same receipt
            blocked = client.put(f"/v1/lessons/{lesson_id}/draft", json={"base_revision": 1, "draft_generation": 1,
                                                                         "content": {}, "save_token": "t-9"})
            self.assertEqual((blocked.status_code, blocked.json()["code"]), (409, "INVALID_PHASE"))
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}").status_code, 404)  # out of sight
            command = client.get("/v1/commands/lesson.retire/del-1")
            self.assertEqual((command.status_code, command.json()), (200, receipt))

    def test_bad_input_and_stale_state_are_refused_without_a_deletion(self):
        with running(self.app()) as client:
            lesson_id = self.confirmed_lesson(client)
            ref = client.get(f"/v1/lessons/{lesson_id}/deletion-impact").json()["impact_ref"]
            for body in ({}, {"request_key": "k", "base_revision": 1, "impact_ref": ref},
                         {"request_key": "k", "base_revision": 1, "impact_ref": ref, "approved": False},
                         {"request_key": "k", "base_revision": 1, "impact_ref": ref, "approved": "true"},
                         {"request_key": "k", "base_revision": 1, "impact_ref": "", "approved": True}):
                response = client.post(f"/v1/lessons/{lesson_id}/retirement", json=body)
                self.assertEqual((response.status_code, response.json()["code"]), (400, "INVALID_REQUEST"), body)
            self.active.append("reg-2")  # a new submission was accepted after the impact was shown
            changed = self.retire(client, lesson_id, ref)
            self.assertEqual((changed.status_code, changed.json()["code"]), (409, "APPROVAL_INVALID"))
            fresh = client.get(f"/v1/lessons/{lesson_id}/deletion-impact").json()["impact_ref"]
            stale = self.retire(client, lesson_id, fresh, key="del-2", base=0)
            self.assertEqual(stale.status_code, 409)
            self.assertEqual(stale.json()["conflicts"], [{"field": "base_revision", "expected": 0, "current": 1}])
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}").status_code, 200)  # the lesson is untouched

    def test_another_owner_gets_404_and_an_old_retirement_key_answers_410(self):
        with running(self.app()) as client:
            lesson_id = self.confirmed_lesson(client)
            ref = client.get(f"/v1/lessons/{lesson_id}/deletion-impact").json()["impact_ref"]
            other = {"X-Mock-Owner": "owner-b"}
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}/deletion-impact", headers=other).status_code, 404)
            self.assertEqual(client.post(f"/v1/lessons/{lesson_id}/retirement", headers=other, json={
                "request_key": "x", "base_revision": 1, "impact_ref": ref, "approved": True}).status_code, 404)
            self.assertEqual(self.retire(client, lesson_id, ref).status_code, 200)
            self.clock.value = "2026-12-25T00:00:00Z"  # day 30
            for response in (self.retire(client, lesson_id, ref), client.get("/v1/commands/lesson.retire/del-1")):
                self.assertEqual(response.status_code, 410, response.text)
                self.assertEqual(response.json(), {"code": "COMMAND_RECEIPT_EXPIRED", "message": response.json()["message"],
                                                   "kind": "lesson.retire", "expires_at": "2026-12-25T00:00:00Z"})


if __name__ == "__main__":
    unittest.main()
