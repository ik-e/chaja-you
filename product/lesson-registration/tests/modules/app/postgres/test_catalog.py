"""A16 platform and goal catalog on PostgreSQL. Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN, AppError  # noqa: E402
from test_http import EXCHANGE  # noqa: E402
from test_lessons import content  # noqa: E402
from lesson_registration.app.mock_ports import MockRegistry  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402

import jsonschema  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


class CatalogTests(unittest.TestCase):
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

    def get(self, path="/v1/platforms", **kw):
        return self.client.get(path, headers=kw.pop("headers", self.headers), **kw)

    def test_catalog_lists_goals_with_support_allowance_and_permission_apart(self):
        r = self.get()
        self.assertEqual(r.status_code, 200, r.text)
        self.check("CapabilityList", r.json())
        goals = {g["goal_key"]: g for g in r.json()}
        self.assertEqual(sorted(goals), ["kmong.product", "soomgo.list", "soomgo.read"])
        kmong = goals["kmong.product"]
        self.assertEqual((kmong["platform_id"], kmong["operation"], kmong["support"]), ("PL01", "REGISTER", "SUPPORTED"))
        for goal in goals.values():  # nothing real is allowed or permitted, and nothing is claimed as verified
            self.assertEqual((goal["allowance"], goal["permission"], goal["function_evidence"]),
                             ("HOLD", "HOLD", "UNVERIFIED"))
            self.assertEqual(goal["reason_code"], "ACTUAL_EXECUTION_HOLD")
        self.assertNotIn("guide", kmong)  # no guide is shown unless it is verified

    def test_filter_by_platform_and_bad_queries(self):
        self.assertEqual([g["goal_key"] for g in self.get(params={"platform_id": "PL01"}).json()], ["kmong.product"])
        self.assertEqual(len(self.get(params={"platform_id": "PL02"}).json()), 2)
        self.assertEqual(self.get(params={"platform_id": "PL03"}).json(), [])  # a known platform with no goal yet
        for query in ("platform_id=PL09", "platform_id=PL01&platform_id=PL02", "other=1", "platform_id="):
            r = self.get(f"/v1/platforms?{query}")
            self.assertEqual(r.status_code, 400, query)
            self.check("Problem", r.json())

    def test_requires_a_known_active_owner(self):
        self.assertEqual(self.client.get("/v1/platforms").status_code, 401)
        r = self.client.get("/v1/platforms", headers={"X-Mock-Owner": str(uuid4())})
        self.assertEqual((r.status_code, r.json()["code"]), (403, "PERMISSION_DENIED"))

    def test_every_listed_goal_is_accepted_by_the_registry_and_nothing_else_is(self):
        registry = MockRegistry()
        for goal in self.get().json():
            rule = registry.resolve(goal["platform_id"], goal["goal_key"], goal["operation"])
            self.assertEqual(rule["rule_ref"], goal["rule_ref"])
        for platform, operation in (("PL02", "REGISTER"), ("PL01", "UPDATE"), ("PL01", "DELETE")):
            with self.assertRaises(AppError) as ctx:
                registry.resolve(platform, "kmong.product", operation)
            self.assertEqual(ctx.exception.code, "UNSUPPORTED_TARGET")

    def test_a_listed_goal_can_be_used_to_create_work(self):
        kmong = self.get(params={"platform_id": "PL01"}).json()[0]
        lesson = str(uuid4())
        self.services["lessons"].commit_latest(self.owner, lesson, {
            "mode": "CREATE", "request_key": "c1", "content": {"schema_version": "v2", "overrides": {},
                                                               "common": {}}})
        r = self.client.post("/v1/works", headers=self.headers, json={
            "environment": "MOCK", "lesson_id": lesson, "request_key": "w1", "goals": [{
                "platform_id": kmong["platform_id"], "goal_key": kmong["goal_key"], "operation": kmong["operation"],
                "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}]})
        self.assertEqual(r.status_code, 201, r.text)
        unsupported = self.client.post("/v1/works", headers=self.headers, json={
            "environment": "MOCK", "lesson_id": lesson, "request_key": "w2", "goals": [{
                "platform_id": "PL02", "goal_key": "kmong.product", "operation": "REGISTER",
                "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}]})
        self.assertEqual((unsupported.status_code, unsupported.json()["code"]), (422, "UNSUPPORTED_TARGET"))


if __name__ == "__main__":
    unittest.main()
