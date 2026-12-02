"""Stage 3 HTTP round trip on PostgreSQL, with every success/error body checked against
the pinned RB-03 exchange schema. Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import quote
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN  # noqa: E402
from test_lessons import content, save  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402

import jsonschema  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

EXCHANGE = ("docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/"
            "exchange-v03.json")


class StubCoordinator:
    on_accepted = None

    def recover(self):
        pass


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=PgLessons(cls.store))
        cls.client = TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def setUp(self):
        self.owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (self.owner, str(self.owner)))
        self.headers = {"X-Mock-Owner": str(self.owner)}
        self.lesson = str(uuid4())

    def put(self, body):
        return self.client.put(f"/v1/lessons/{self.lesson}/draft", json=body, headers=self.headers)

    def test_full_flow_matches_schema(self):
        r = self.put(save("CREATE", token="t1", price=200000))
        self.assertEqual(r.status_code, 200, r.text)
        self.check("DraftSaveResult", r.json())
        edit = r.json()["receipt"]["edit_id"]

        r = self.client.get(f"/v1/lessons/{self.lesson}/draft", headers=self.headers)
        self.assertEqual(r.status_code, 200)
        self.check("DraftRead", r.json())

        r = self.client.post(f"/v1/lessons/{self.lesson}/latest", headers=self.headers, json={
            "mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0, "draft_generation": 1,
            "edit_id": edit})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("LatestCommitResult", r.json())

        r = self.client.get(f"/v1/lessons/{self.lesson}?include_latest=true", headers=self.headers)
        self.check("LessonDetail", r.json())
        self.assertEqual(r.json()["latest"]["revision"], 1)

        r = self.client.get("/v1/lessons?view=ALL&limit=10", headers=self.headers)
        self.check("LessonListV10", r.json())

        r = self.client.delete(f"/v1/lessons/{self.lesson}/draft", headers=self.headers, params={
            "draft_generation": 1, "edit_id": edit, "request_key": "d1"})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("DraftDiscardResult", r.json())

        r = self.client.get("/v1/commands/LATEST_COMMIT?request_key=c1", headers=self.headers)
        self.assertEqual(r.status_code, 200)
        self.check("CommandResult", r.json())

    def test_lost_response_then_other_window(self):
        r = self.put(save("CREATE", token="t1", price=200000))
        edit = r.json()["receipt"]["edit_id"]
        self.put(save(gen=1, edit=edit, token="t2", price=220000))
        replay = self.put(save("CREATE", token="t1", price=200000))
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.json()["receipt"]["command_id"], r.json()["receipt"]["command_id"])
        self.assertEqual(replay.json()["receipt"]["draft_generation"], 1)
        current = self.client.get(f"/v1/lessons/{self.lesson}/draft", headers=self.headers).json()
        self.assertEqual(current["content"], content(220000))

    def test_errors_use_typed_shapes(self):
        r = self.put(save("CREATE", token="t1"))
        edit = r.json()["receipt"]["edit_id"]
        stale = self.put(save(gen=9, edit=edit, token="t7"))
        self.assertEqual(stale.status_code, 409)
        self.check("DraftSaveError", stale.json())
        self.assertEqual(stale.json()["code"], "DRAFT_BASIS_CONFLICT")
        conflict = self.put(save("CREATE", token="t1", price=1))
        self.assertEqual((conflict.status_code, conflict.json()["code"]), (409, "IDEMPOTENCY_CONFLICT"))
        self.check("Problem", conflict.json())
        self.assertEqual(self.client.get(f"/v1/lessons/{self.lesson}").status_code, 401)
        other = {"X-Mock-Owner": str(uuid4())}
        self.assertIn(self.client.get(f"/v1/lessons/{self.lesson}/draft", headers=other).status_code, (403, 404))
        bad = self.client.get("/v1/commands/DRAFT_SAVE?request_key=a&request_key=b", headers=self.headers)
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.client.get("/v1/commands/DRAFT_SAVE", headers=self.headers).status_code, 400)
        missing = self.client.get("/v1/commands/DRAFT_SAVE?request_key=" + quote("없는키+%"), headers=self.headers)
        self.assertEqual(missing.status_code, 404)


if __name__ == "__main__":
    unittest.main()
