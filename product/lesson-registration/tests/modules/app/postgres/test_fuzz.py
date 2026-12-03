"""Hostile and malformed input against every R03 route on PostgreSQL (KM-T10).

Expectation for every request: never a 5xx (a deliberate 503 is only for a database outage), always a JSON answer, no
stack trace, file path or connection detail in the body, and a rejected request leaves nothing behind in the database.
Needs: --group app, psycopg[binary]==3.2.10.
"""
import json
from pathlib import Path
import re
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402

from starlette.testclient import TestClient  # noqa: E402

LEAKS = ("Traceback", "psycopg", "File \"", "C:\\", "/usr/", "password", "site-packages", "SELECT ", "INSERT ")
PATH_VALUES = ["abc", "..", "%00", "a" * 600, "한글", "00000000-0000-0000-0000-000000000000", "../../etc/passwd",
               "%2e%2e", " ", "1;DROP TABLE accounts", "{}", "null"]
QUERIES = ["", "limit=0", "limit=101", "limit=-1", "limit=1e3", "limit=%D9%A1%D9%A2", "limit=" + "9" * 400,
           "cursor=%%%", "cursor=" + "A" * 5000, "cursor=e30=", "view=ALL&view=LATEST", "view=ZZZ", "unknown=1",
           "request_key=", "request_key=a&request_key=b", "request_key=%00", "request_key=" + "k" * 1000,
           "include_latest=maybe", "platform_id=PL99", "goal_id=notauuid", "effect_id=notauuid",
           "draft_generation=-5&edit_id=x&request_key=y", "draft_generation=99999999999999999999&edit_id=x"]
BODIES = [("empty", b"", "application/json"), ("not json", b"{nope", "application/json"),
          ("array", b"[1,2,3]", "application/json"), ("scalar", b"42", "application/json"),
          ("null", b"null", "application/json"), ("string", b'"x"', "application/json"),
          ("deep", b"[" * 100000 + b"]" * 100000, "application/json"),
          ("deep object", (b'{"a":' * 5000) + b"1" + (b"}" * 5000), "application/json"),
          ("text", b"hello", "text/plain"), ("form", b"a=1&b=2", "application/x-www-form-urlencoded"),
          ("empty object", b"{}", "application/json"), ("nan", b'{"base_revision": NaN}', "application/json"),
          ("big number", b'{"base_revision": 1e999}', "application/json"),
          ("wrong types", json.dumps({"base_revision": "1", "draft_generation": True, "content": [], "save_token": 5,
                                      "edit_id": 7, "mode": [], "trigger": {}, "request_key": 1,
                                      "expected_selection_change_no": "x", "goals": "no", "edits": 3,
                                      "environment": 9, "lesson_id": 1, "scope": 4, "action": 5}).encode(),
           "application/json"),
          ("unknown fields", b'{"zzz": 1, "__proto__": {"x": 1}, "constructor": 2}', "application/json"),
          ("nul in text", json.dumps({"request_key": "a\u0000b", "save_token": "a\u0000b", "mode": "CREATE",
                                      "content": {"schema_version": "v2", "common": {"x": "\u0000"},
                                                  "overrides": {}}}).encode(), "application/json"),
          ("lone surrogate", b'{"request_key": "\\ud800", "save_token": "\\ud800", "mode": "CREATE"}',
           "application/json"),
          ("long key", json.dumps({"request_key": "k" * 5000, "save_token": "k" * 5000, "mode": "CREATE",
                                   "content": {"schema_version": "v2", "common": {}, "overrides": {}}}).encode(),
           "application/json"),
          ("huge string", json.dumps({"request_key": "k", "mode": "CREATE", "content": {
              "schema_version": "v2", "common": {"lesson.title": {"presence": "VALUE", "value": "x" * 3_000_000}},
              "overrides": {}}}).encode(), "application/json"),
          ("duplicate keys", b'{"mode": "CREATE", "mode": "UPDATE", "request_key": "a", "request_key": "b"}',
           "application/json"),
          ("bom", b"\xef\xbb\xbf{}", "application/json"), ("bad utf8", b'{"a": "\xff\xfe"}', "application/json")]
HEADERS = [{}, {"X-Mock-Owner": ""}, {"X-Mock-Owner": "x" * 300}, {"X-Mock-Owner": "not-a-uuid"},
           {"X-Mock-Owner": "00000000-0000-0000-0000-000000000000"}, {"X-Mock-Owner": "a\tb"}]


class FuzzTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.services = build_services(cls.dsn)
        cls.app = build_app(cls.services)
        cls.client = TestClient(cls.app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000),
                                raise_server_exceptions=False)
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)
        cls.routes = sorted({(m, r.path) for r in cls.app.routes if hasattr(r, "methods")
                             and r.path.startswith("/v1") for m in r.methods if m not in ("HEAD", "OPTIONS")})

    def setUp(self):
        self.owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
        self.good = {"X-Mock-Owner": str(self.owner)}

    def counts(self):
        with self.store.transaction() as conn:
            return {t: conn.execute(f"SELECT count(*) AS n FROM {t} WHERE {col}=%s", (self.owner,)).fetchone()["n"]
                    for t, col in (("lessons", "owner_id"), ("works", "owner_id"), ("command_records", "owner_id"),
                                   ("access_contexts", "owner_id"), ("history", "owner_ref"))}

    def judge(self, label, response, failures):
        body = response.text
        if response.status_code >= 500 and response.status_code != 503:
            failures.append((label, response.status_code, body[:160]))
        elif response.status_code == 503:
            failures.append((label, "503 without an outage", body[:160]))
        if any(leak in body for leak in LEAKS):
            failures.append((label, "leaks internals", body[:160]))
        if response.status_code != 204 and body:
            try:
                json.loads(body)
            except ValueError:
                failures.append((label, "not JSON", body[:80]))

    def fill(self, template, value):
        return re.sub(r"\{[^}]+\}", value, template)

    def test_every_route_survives_hostile_paths_queries_and_headers(self):
        failures = []
        for method, template in self.routes:
            for value in PATH_VALUES:
                path = self.fill(template, value.replace("/", "%2F"))
                for query in ("", QUERIES[2], QUERIES[8], QUERIES[10]):
                    url = path + ("?" + query if query else "")
                    r = self.client.request(method, url, headers=self.good, json={} if method in
                                            ("POST", "PUT", "PATCH") else None)
                    self.judge((method, template, value[:12], query[:20]), r, failures)
        for method, template in self.routes:
            for headers in HEADERS:
                r = self.client.request(method, self.fill(template, str(uuid4())), headers=headers,
                                        json={} if method in ("POST", "PUT", "PATCH") else None)
                self.judge((method, template, "header", str(headers)[:40]), r, failures)
        self.assertEqual(failures, [])

    def test_every_route_survives_every_query_string(self):
        failures = []
        for method, template in self.routes:
            if method != "GET" and method != "DELETE":
                continue
            for query in QUERIES:
                url = self.fill(template, str(uuid4())) + ("?" + query if query else "")
                self.judge((method, template, query[:30]), self.client.request(method, url, headers=self.good),
                           failures)
        self.assertEqual(failures, [])

    def test_every_writing_route_survives_every_body(self):
        failures = []
        for method, template in self.routes:
            if method not in ("POST", "PUT", "PATCH"):
                continue
            for name, body, content_type in BODIES:
                url = self.fill(template, str(uuid4()))
                r = self.client.request(method, url, headers={**self.good, "Content-Type": content_type},
                                        content=body)
                self.judge((method, template, name), r, failures)
        self.assertEqual(failures, [])

    def test_oversized_body_is_refused_quickly_and_cleanly(self):
        r = self.client.post("/v1/works", headers={**self.good, "Content-Type": "application/json"},
                             content=b'{"x":"' + b"a" * (17 * 1024 * 1024) + b'"}')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "INVALID_REQUEST")

    def test_rejected_requests_leave_nothing_behind_and_the_server_still_works(self):
        before = self.counts()
        self.test_every_writing_route_survives_every_body()
        self.test_every_route_survives_every_query_string()
        after = self.counts()
        # a few bodies are legal creations (for example an empty-content lesson); nothing may be half written
        for table in ("access_contexts", "history"):
            self.assertEqual(after[table], before[table], table)
        with self.store.transaction() as conn:  # no command is left reserved
            stuck = conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s AND state='reserved'",
                                 (self.owner,)).fetchone()["n"]
        self.assertEqual(stuck, 0)
        r = self.client.put(f"/v1/lessons/{uuid4()}/draft", headers=self.good, json={
            "mode": "CREATE", "base_revision": 0, "draft_generation": 0, "edit_id": None, "save_token": "ok-1",
            "trigger": "EXPLICIT", "content": {"schema_version": "v2", "common": {}, "overrides": {}}})
        self.assertEqual(r.status_code, 200, r.text)  # and a normal request still works afterwards

    def test_error_bodies_are_always_a_problem_shape_for_application_errors(self):
        for query in ("limit=0", "view=ZZZ", "cursor=%%%"):
            r = self.client.get("/v1/lessons?" + query, headers=self.good)
            self.assertEqual(r.status_code, 400)
            self.assertEqual(set(r.json()) - {"issues", "current_revision"}, {"code", "message"})


if __name__ == "__main__":
    unittest.main()
