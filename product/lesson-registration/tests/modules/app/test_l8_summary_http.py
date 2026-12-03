"""L8 goal summary over HTTP. Real loopback HTTP, synthetic owner, temporary SQLite. Not a real-product result."""
import unittest
import uuid

from lesson_registration.app.coordinator import Coordinator
from lesson_registration.app.http import create_app
from lesson_registration.app.lessons import LessonDrafts
from lesson_registration.app.store import Store
from support import FixedClock, GatewayRuntime, SchemaPrep, temp_db
from test_l7_registration_summary import goal
from test_s8_http import running


class SummaryHttpTests(unittest.TestCase):
    def setUp(self):
        self.path = temp_db(self)
        self.goals = []
        self.drafts = LessonDrafts(Store(self.path), FixedClock(),
                                   registration_items=lambda owner, lesson_id: [dict(g) for g in self.goals])
        self.co = Coordinator(Store(self.path), prep=SchemaPrep("kmong"), exec_port=GatewayRuntime("kmong"))

    def lesson(self, client):
        lesson_id = str(uuid.uuid4())
        client.put(f"/v1/lessons/{lesson_id}/draft", json={"base_revision": 0, "draft_generation": 0,
                                                           "content": {"total": 1}, "save_token": "t-1"})
        client.post(f"/v1/lessons/{lesson_id}/revisions", json={"request_key": "save-1", "base_revision": 0,
                                                                "draft_generation": 1})
        return lesson_id

    def test_summary_is_200_with_counts_and_items_and_hides_the_lesson_from_others(self):
        self.goals = [goal("A", True, "done", "confirmed"), goal("B", False, hold="missing", field="/p")]
        with running(create_app(self.co, dev_owner_header=True, lessons=self.drafts)) as client:
            lesson_id = self.lesson(client)
            response = client.get(f"/v1/lessons/{lesson_id}/registration-summary")
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            self.assertEqual((body["lesson_id"], body["latest_revision"]), (lesson_id, 1))
            self.assertEqual(body["summary"]["verdict_counts"], {"confirmed": 1, "unknown": 0, "not_reached": 0, "failed": 0})
            self.assertTrue(body["summary"]["all_accepted_terminal"])
            self.assertEqual([g["registration_id"] for g in body["items"]], ["A", "B"])
            other = client.get(f"/v1/lessons/{lesson_id}/registration-summary", headers={"X-Mock-Owner": "owner-b"})
            self.assertEqual((other.status_code, other.json()["code"]), (404, "NOT_FOUND"))
            self.assertEqual(client.get("/v1/lessons/not-a-uuid/registration-summary").status_code, 400)
            self.assertEqual(client.get(f"/v1/lessons/{lesson_id}/registration-summary",
                                        headers={"X-Mock-Owner": ""}).status_code, 401)

    def test_an_inconsistent_goal_record_is_a_503_problem_not_a_wrong_summary(self):
        self.goals = [goal("A", True, "done")]  # finished without a verdict: a server-side defect
        with running(create_app(self.co, dev_owner_header=True, lessons=self.drafts)) as client:
            lesson_id = self.lesson(client)
            response = client.get(f"/v1/lessons/{lesson_id}/registration-summary")
            self.assertEqual((response.status_code, response.json()["code"]), (503, "RUNTIME_ERROR"))
            self.assertNotIn("summary", response.json())


if __name__ == "__main__":
    unittest.main()
