"""Stage 5 work acceptance (W04) on PostgreSQL with MOCK R02 ports.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN, AppError  # noqa: E402
from test_http import EXCHANGE, StubCoordinator  # noqa: E402
from test_lessons import content  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402

import jsonschema  # noqa: E402
import psycopg  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

CATEGORY = {"presence": "VALUE", "value": "music"}
TERMS = {"kind": "PLATFORM_TERMS", "policy_ref": "terms-1", "scope_digest": "a" * 64}


class Registry:
    RULES = {"kmong.product": True, "soomgo.list": False, "soomgo.consent": False, "soomgo.read": False}

    def resolve(self, platform_id, goal_key, operation):
        if goal_key not in self.RULES:
            raise AppError("UNSUPPORTED_TARGET", "지원하지 않는 목표입니다.")
        return {"rule_ref": "rule-" + goal_key, "information_required": self.RULES[goal_key]}


class Preparer:
    def prepare(self, request):
        key, answers = request["intent"]["goal_key"], request["answers"]
        info = request["rule"]["information_required"]
        issues = []
        if info and "platform.category" not in answers:
            issues.append({"code": "FIELD_REQUIRED", "field_key": "platform.category", "blocking": True,
                           "gate": "INFORMATION"})
        ready = not issues
        read = request["intent"]["operation"] == "READ"
        return {"issues": issues, "answers_patch": None, "review": {
            "information_required": info, "scope_approval_required": not read, "ready": ready,
            "eligible": ready, "values": [], "effects": [], "shared_impact": [],
            "consents": [TERMS] if key == "soomgo.consent" else [], "preview_kind": "EXPECTED",
            "rule_ref": request["rule"]["rule_ref"]}}


def goal(goal_key="soomgo.list", platform="PL02", operation="REGISTER"):
    base = {"platform_id": platform, "goal_key": goal_key, "operation": operation}
    if operation == "READ":
        return {**base, "query": {"purpose": "STATUS", "route": "PUBLIC", "paths": ["/x"],
                                  "locator": "https://example.invalid/x"}}
    return {**base, "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}


def approve(g, **extra):
    basis = g["review"].get("basis", {"scope_digest": "0" * 64})
    body = {"goal_id": g["item"]["goal_id"], "intent": "MUTATION_APPROVAL", "approve_scope": True,
            "review_scope_digest": basis["scope_digest"], "consents": [], **extra}
    return body


class AcceptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.lessons = PgLessons(cls.store)
        cls.works = PgWorks(cls.store, Registry(), Preparer())
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=cls.lessons, works_v03=cls.works)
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
        self.lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, self.lesson,
                                   {"mode": "CREATE", "request_key": "l1", "content": content(1)})
        self.n = 0

    def create(self, goals, lesson=True):
        self.n += 1
        body = {"environment": "MOCK", "goals": goals, "request_key": f"w{self.n}"}
        if lesson:
            body["lesson_id"] = self.lesson
        view, _ = self.works.create_work(self.owner, body)
        return view["receipt"]["work_id"], view["current_work"]["goals"]

    def accept(self, work_id, goals, expected=1, key="a1"):
        return self.works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": expected, "goals": goals, "request_key": key})

    def row(self, work_id):
        with self.store.transaction() as conn:
            return conn.execute("SELECT * FROM works WHERE work_id=%s", (work_id,)).fetchone()

    def test_full_acceptance_freezes_inputs_and_matches_schema(self):
        work_id, goals = self.create([goal()])
        receipt, status = self.accept(work_id, [approve(goals[0])])
        self.assertEqual(status, 200)
        self.check("AcceptanceResult", receipt)
        self.assertEqual((receipt["kind"], receipt["accepted_goal_ids"], receipt["not_accepted"]),
                         ("WORK_ACCEPT", [goals[0]["item"]["goal_id"]], []))
        row = self.row(work_id)
        self.assertIsNotNone(row["accepted_at"])
        frozen = row["accepted_inputs"][goals[0]["item"]["goal_id"]]
        self.assertEqual(frozen["scope_digest"], goals[0]["review"]["basis"]["scope_digest"])
        state = row["current_state"][goals[0]["item"]["goal_id"]]
        self.assertEqual((state["effects"][0]["attempt"], state["effects"][0]["result"]),
                         ("NOT_ATTEMPTED", "UNDETERMINED"))
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        self.assertEqual((view["goals"][0]["item"]["phase"], view["goals"][0]["disposition"]),
                         ("ACCEPTED", "ACCEPTED"))
        with self.store.transaction() as conn:
            count = conn.execute("SELECT count(*) AS n FROM history WHERE owner_ref=%s AND record_kind="
                                 "'ACCEPTANCE'", (self.owner,)).fetchone()["n"]
        self.assertEqual(count, 1)

    def test_replay_before_stale_and_no_second_acceptance(self):
        work_id, goals = self.create([goal()])
        first, _ = self.accept(work_id, [approve(goals[0])])
        replay, status = self.accept(work_id, [approve(goals[0])])  # expected number is now stale
        self.assertEqual((status, replay["command_id"]), (200, first["command_id"]))
        with self.assertRaises(AppError) as ctx:
            self.accept(work_id, [approve(goals[0])], expected=2, key="a2")
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        with self.assertRaises(AppError) as ctx:
            self.works.edit_work(self.owner, work_id, {"expected_selection_change_no": 2, "request_key": "e1",
                                                       "edits": [{"action": "ADD", "intent": goal()}]})
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")  # accepted set is never enlarged

    def test_partial_acceptance_leaves_remainder_without_live_basis(self):
        work_id, goals = self.create([goal(), goal("soomgo.consent")])
        bad = approve(goals[1], review_scope_digest="f" * 64)
        receipt, _ = self.accept(work_id, [approve(goals[0]), bad])
        self.assertEqual(receipt["accepted_goal_ids"], [goals[0]["item"]["goal_id"]])
        self.assertEqual(receipt["not_accepted"], [{"goal_id": goals[1]["item"]["goal_id"],
                                                    "reason_code": "REVIEW_CHANGED"}])
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        rest = view["goals"][1]
        self.assertEqual((rest["next_action"], rest["review"]["eligible"]), ("NEW_WORK_REQUIRED", False))
        self.assertNotIn("prep_token", rest)

    def test_zero_acceptance_is_committed_and_freezes_nothing(self):
        work_id, goals = self.create([goal("soomgo.consent")])
        wrong = approve(goals[0], consents=[])  # required terms consent missing
        receipt, _ = self.accept(work_id, [wrong])
        self.assertEqual((receipt["accepted_goal_ids"], receipt["not_accepted"][0]["reason_code"]),
                         ([], "CONSENT_MISMATCH"))
        self.check("AcceptanceResult", receipt)
        row = self.row(work_id)
        self.assertIsNone(row["accepted_at"])
        self.assertIsNone(row["accepted_inputs"])
        ok, _ = self.accept(work_id, [approve(goals[0], consents=[{**TERMS, "approved": True}])], key="a2")
        self.assertEqual(len(ok["accepted_goal_ids"]), 1)

    def test_information_goal_needs_info_digest_and_current_latest(self):
        work_id, goals = self.create([goal("kmong.product", "PL01")])
        self.assertEqual(self.accept(work_id, [approve(goals[0])])[0]["not_accepted"][0]["reason_code"],
                         "NOT_READY")
        edit, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 1, "request_key": "e1", "edits": [
                {"action": "CHANGE", "goal_id": goals[0]["item"]["goal_id"],
                 "prep_token": goals[0]["prep_token"], "answers": {"platform.category": CATEGORY}}]})
        g = edit["current_work"]["goals"][0]
        basis = g["review"]["basis"]
        self.assertEqual(set(basis), {"scope_digest", "info_digest", "prep_token"})
        missing_info = self.accept(work_id, [approve(g)], expected=2, key="a2")[0]
        self.assertEqual(missing_info["not_accepted"][0]["reason_code"], "REVIEW_CHANGED")
        self.lessons.commit_latest(self.owner, self.lesson, {  # LATEST moves on after review
            "mode": "UPDATE_CONTENT", "request_key": "l2", "base_revision": 1, "content": content(2)})
        full = approve(g, approve_information=True, review_info_digest=basis["info_digest"],
                       prep_token=basis["prep_token"])
        stale = self.accept(work_id, [full], expected=2, key="a3")[0]
        self.assertEqual(stale["not_accepted"][0]["reason_code"], "LATEST_CHANGED")
        self.assertIsNone(self.row(work_id)["accepted_at"])

    def test_read_request_and_kind_mismatch(self):
        work_id, goals = self.create([goal("soomgo.read", "PL02", "READ"), goal()])
        read, mutation = goals
        out, _ = self.accept(work_id, [{"goal_id": read["item"]["goal_id"], "intent": "READ_REQUEST"},
                                       {"goal_id": mutation["item"]["goal_id"], "intent": "READ_REQUEST"}])
        self.assertEqual(out["accepted_goal_ids"], [read["item"]["goal_id"]])
        self.assertEqual(out["not_accepted"][0]["reason_code"], "APPROVAL_KIND_MISMATCH")

    def test_request_validation_and_isolation(self):
        work_id, goals = self.create([goal()])
        dup = approve(goals[0])
        for bad in ([], [dup, dup], [{"goal_id": dup["goal_id"], "intent": "MUTATION_APPROVAL"}],
                    [approve(goals[0], approve_scope=False)]):
            with self.assertRaises(AppError) as ctx:
                self.accept(work_id, bad, key="bad")
            self.assertEqual(ctx.exception.code, "INVALID_REQUEST")
        with self.assertRaises(AppError) as ctx:
            self.accept(work_id, [approve(goals[0])], expected=9, key="stale")
        self.assertEqual((ctx.exception.code, ctx.exception.current_revision), ("STALE_REVISION", 1))
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        with self.assertRaises(AppError) as ctx:
            self.works.accept_work(other, work_id, {"expected_selection_change_no": 1, "request_key": "x",
                                                    "goals": [approve(goals[0])]})
        self.assertEqual(ctx.exception.code, "NOT_FOUND")
        self.assertIsNone(self.row(work_id)["accepted_at"])

    def test_concurrent_duplicate_accepts_admit_once(self):
        work_id, goals = self.create([goal()])
        body = [approve(goals[0])]
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda _: self.accept(work_id, body, key="same"), range(6)))
        self.assertEqual(len({r[0]["command_id"] for r in results}), 1)
        with self.store.transaction() as conn:
            count = conn.execute("SELECT count(*) AS n FROM history WHERE owner_ref=%s AND record_kind="
                                 "'ACCEPTANCE'", (self.owner,)).fetchone()["n"]
        self.assertEqual(count, 1)

    def test_different_keys_race_only_one_admits(self):
        work_id, goals = self.create([goal()])
        body = [approve(goals[0])]

        def attempt(i):
            try:
                return self.accept(work_id, body, key=f"k{i}")[0]
            except AppError as exc:
                return exc.code

        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            results = list(pool.map(attempt, range(4)))
        self.assertEqual(sum(1 for r in results if isinstance(r, dict) and r["accepted_goal_ids"]), 1)
        self.assertTrue(all(r == "INVALID_PHASE" or r == "STALE_REVISION" or isinstance(r, dict)
                            for r in results))

    def test_acceptance_racing_a_lesson_retirement(self):
        work_id, goals = self.create([goal()])
        body = [approve(goals[0])]
        holder = psycopg.connect(self.dsn)  # a retirement that has locked the lesson but not committed
        holder.execute("SELECT 1 FROM lessons WHERE lesson_id=%s FOR UPDATE", (self.lesson,))
        holder.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        outcome = {}

        def attempt():
            try:
                outcome["value"] = self.accept(work_id, body)
            except AppError as exc:
                outcome["error"] = exc.code

        thread = threading.Thread(target=attempt)
        thread.start()
        thread.join(1.0)
        self.assertTrue(thread.is_alive(), "acceptance must wait for the lesson lock")
        holder.commit()
        holder.close()
        thread.join(10)
        self.assertEqual(outcome.get("error"), "INVALID_PHASE")
        self.assertIsNone(self.row(work_id)["accepted_at"])

    def test_http_acceptance_round_trip(self):
        headers = {"X-Mock-Owner": str(self.owner)}
        r = self.client.post("/v1/works", headers=headers, json={
            "environment": "MOCK", "lesson_id": self.lesson, "goals": [goal()], "request_key": "h1"})
        work_id = r.json()["receipt"]["work_id"]
        g = r.json()["current_work"]["goals"][0]
        r = self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json={
            "expected_selection_change_no": 1, "request_key": "h2", "goals": [approve(g)]})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("AcceptanceResult", r.json())
        again = self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json={
            "expected_selection_change_no": 1, "request_key": "h2", "goals": [approve(g)]})
        self.assertEqual(again.json()["command_id"], r.json()["command_id"])
        looked = self.client.get("/v1/commands/WORK_ACCEPT?request_key=h2", headers=headers)
        self.assertEqual(looked.status_code, 200)  # A15 serves the immutable WORK_ACCEPT receipt
        self.assertEqual(looked.json()["command_id"], r.json()["command_id"])
        self.check("CommandResult", looked.json())
        bad = self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json={
            "expected_selection_change_no": 2, "request_key": "h3", "goals": [approve(g)]})
        self.assertEqual((bad.status_code, bad.json()["code"]), (409, "INVALID_PHASE"))
        self.check("Problem", bad.json())


if __name__ == "__main__":
    unittest.main()
