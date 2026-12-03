"""Command receipt expiry (A15 410 and expired keys on write routes) on PostgreSQL.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN  # noqa: E402
from test_http import EXCHANGE  # noqa: E402
from test_lessons import content, save  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402

import jsonschema  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


class ExpiryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.services = build_services(cls.dsn)
        cls.client = TestClient(build_app(cls.services), base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def setUp(self):
        self.owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
        self.headers = {"X-Mock-Owner": str(self.owner)}
        self.lesson = str(uuid4())
        r = self.client.post(f"/v1/lessons/{self.lesson}/latest", headers=self.headers, json={
            "mode": "CREATE", "request_key": "c1", "content": content(1)})
        self.assertEqual(r.status_code, 200, r.text)
        self.command_id = r.json()["command_id"]

    def age(self, kind="LATEST_COMMIT", key="c1", days_ago=1):
        """Move one receipt's expiry into the past (confirmed earlier, as the table requires)."""
        with self.store.transaction() as conn:
            conn.execute("UPDATE command_records SET confirmed_at=CURRENT_TIMESTAMP - make_interval(days => %s),"
                         "expires_at=CURRENT_TIMESTAMP - make_interval(days => %s) "
                         "WHERE owner_id=%s AND command_kind=%s AND request_key=%s",
                         (days_ago + 1, days_ago, self.owner, kind, key))

    def row(self, kind="LATEST_COMMIT", key="c1"):
        with self.store.transaction() as conn:
            return conn.execute("SELECT * FROM command_records WHERE owner_id=%s AND command_kind=%s AND "
                                "request_key=%s", (self.owner, kind, key)).fetchone()

    def lookup(self, kind="LATEST_COMMIT", key="c1", headers=None):
        return self.client.get(f"/v1/commands/{kind}", headers=headers or self.headers, params={"request_key": key})

    def test_a_receipt_is_served_until_it_expires_and_410_after_even_before_any_cleanup(self):
        fresh = self.lookup()
        self.assertEqual((fresh.status_code, fresh.json()["command_id"]), (200, self.command_id))
        self.assertGreater(self.row()["expires_at"], self.row()["confirmed_at"])  # a real expiry was set
        self.age()
        gone = self.lookup()  # the cleanup job has not run: time alone decides
        self.assertEqual((gone.status_code, gone.json()), (410, {"state": "EXPIRED", "code": "COMMAND_RECEIPT_EXPIRED"}))
        self.check("CommandResult", gone.json())
        self.assertEqual(self.row()["state"], "committed")  # still stored, no longer served

    def test_cleanup_keeps_only_the_used_key_and_the_answer_is_unchanged(self):
        self.age()
        self.assertGreaterEqual(self.services["store"].expire_receipts(), 1)
        row = self.row()
        self.assertEqual((row["state"], row["receipt"], row["request_digest"], row["target_scope"]),
                         ("expired", None, None, None))
        self.assertEqual(self.lookup().status_code, 410)
        self.assertEqual(self.services["store"].expire_receipts(), 0)  # nothing left to shrink

    def test_an_expired_key_never_executes_again_whatever_the_content(self):
        self.age()
        for body in ({"mode": "CREATE", "request_key": "c1", "content": content(1)},  # the same request
                     {"mode": "CREATE", "request_key": "c1", "content": content(99)}):  # a different one
            r = self.client.post(f"/v1/lessons/{self.lesson}/latest", headers=self.headers, json=body)
            self.assertEqual((r.status_code, r.json()["code"]), (410, "COMMAND_RECEIPT_EXPIRED"))
            self.check("Problem", r.json())
            self.assertNotIn(self.lesson, r.text)  # an expired answer shows no resource id
        detail = self.client.get(f"/v1/lessons/{self.lesson}", headers=self.headers, params={"include_latest": "true"})
        self.assertEqual(detail.json()["latest"]["revision"], 1)  # nothing was written
        with self.store.transaction() as conn:
            count = conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s", (self.owner,)
                                 ).fetchone()["n"]
        self.assertEqual(count, 1)  # no new reservation either

    def test_an_expired_draft_save_token_is_also_not_reusable(self):
        lesson = str(uuid4())
        first = self.client.put(f"/v1/lessons/{lesson}/draft", headers=self.headers, json=save("CREATE", token="t1"))
        self.assertEqual(first.status_code, 200, first.text)
        self.age("DRAFT_SAVE", "t1")
        again = self.client.put(f"/v1/lessons/{lesson}/draft", headers=self.headers, json=save("CREATE", token="t1"))
        self.assertEqual((again.status_code, again.json()["code"]), (410, "COMMAND_RECEIPT_EXPIRED"))
        self.assertEqual(self.lookup("DRAFT_SAVE", "t1").status_code, 410)
        current = self.client.get(f"/v1/lessons/{lesson}/draft", headers=self.headers)
        self.assertEqual(current.json()["draft_generation"], 1)  # the draft itself is untouched

    def test_other_receipts_and_other_owners_are_unaffected(self):
        second = self.client.post(f"/v1/lessons/{self.lesson}/latest", headers=self.headers, json={
            "mode": "UPDATE_CONTENT", "request_key": "c2", "base_revision": 1, "content": content(2)})
        self.assertEqual(second.status_code, 200, second.text)
        self.age(key="c1")
        self.assertEqual(self.lookup(key="c1").status_code, 410)
        self.assertEqual(self.lookup(key="c2").status_code, 200)  # a different key is still served
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        theirs = self.lookup(key="c1", headers={"X-Mock-Owner": str(other)})
        self.assertEqual(theirs.status_code, 404)  # the key is recognised for its owner only

    def test_retired_lesson_receipts_expire_like_any_other(self):
        impact = self.client.get(f"/v1/lessons/{self.lesson}/deletion-impact", headers=self.headers).json()
        r = self.client.post(f"/v1/lessons/{self.lesson}/retirement", headers=self.headers, json={
            "request_key": "x1", "impact_ref": impact["impact_ref"], "approved": True, "base_revision": 1})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.lookup("LESSON_RETIRE", "x1").status_code, 200)  # served after retirement
        self.age("LESSON_RETIRE", "x1")
        gone = self.lookup("LESSON_RETIRE", "x1")
        self.assertEqual((gone.status_code, gone.json()["code"]), (410, "COMMAND_RECEIPT_EXPIRED"))
        self.assertNotIn("lesson_id", gone.json())  # no lesson id once the receipt expired

    def test_the_worker_runs_the_cleanup(self):
        self.age()
        self.services["worker"].tick()
        self.assertEqual(self.row()["state"], "expired")


if __name__ == "__main__":
    unittest.main()
