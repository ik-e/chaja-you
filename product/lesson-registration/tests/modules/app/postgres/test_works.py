"""Stage 4 work preparation (W01, W02, W05, W06) on PostgreSQL with a MOCK R02 preparer.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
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
from starlette.testclient import TestClient  # noqa: E402

CATEGORY = {"presence": "VALUE", "value": "music"}
PACKAGES = {"presence": "VALUE", "value": "60min"}


class MockRegistry:
    def resolve(self, platform_id, goal_key, operation):
        if goal_key == "kmong.product":
            return {"rule_ref": "rule-kmong-1", "information_required": True}
        if goal_key == "soomgo.list":
            return {"rule_ref": "rule-soomgo-1", "information_required": False}
        raise AppError("UNSUPPORTED_TARGET", "지원하지 않는 목표입니다.")


class MockPreparer:
    """Stands in for R02. A missing category is a field-level blocking issue."""

    def __init__(self):
        self.calls = []

    def prepare(self, request):
        self.calls.append(request)
        answers = request["answers"]
        issues = []
        if request["rule"]["information_required"] and "platform.category" not in answers:
            issues.append({"code": "FIELD_REQUIRED", "field_key": "platform.category",
                           "field_path": "/answers/platform.category", "blocking": True, "gate": "INFORMATION"})
        ready = not issues
        review = {"information_required": False, "scope_approval_required": False, "ready": ready,
                  "eligible": ready, "values": [], "effects": [], "shared_impact": [], "consents": [],
                  "preview_kind": "EXPECTED", "rule_ref": request["rule"]["rule_ref"]}
        return {"review": review, "issues": issues, "answers_patch": None}


def goal(goal_key="kmong.product", platform="PL01", **extra):
    return {"platform_id": platform, "goal_key": goal_key, "operation": "REGISTER",
            "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}, **extra}


class WorkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.lessons = PgLessons(cls.store)
        cls.preparer = MockPreparer()
        cls.works = PgWorks(cls.store, MockRegistry(), cls.preparer)
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=cls.lessons, works_v03=cls.works)
        cls.client = TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def new_owner(self):
        owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (owner, str(owner)))
        return owner

    def setUp(self):
        self.owner = self.new_owner()
        self.lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, self.lesson,
                                   {"mode": "CREATE", "request_key": "l1", "content": content(200000)})
        self.preparer.calls.clear()

    def create(self, key="w1", goals=None, lesson=True):
        body = {"environment": "MOCK", "goals": goals or [goal()], "request_key": key}
        if lesson:
            body["lesson_id"] = self.lesson
        return self.works.create_work(self.owner, body)

    def test_create_and_replay_does_not_prepare_again(self):
        view, status = self.create()
        self.assertEqual(status, 201)
        self.assertEqual((view["receipt"]["kind"], view["receipt"]["selection_change_no"]), ("WORK_CREATE", 1))
        self.check("WorkCommandView", view)
        work = view["current_work"]
        self.assertEqual(work["goals"][0]["item"]["phase"], "PREPARING")
        self.assertEqual(work["goals"][0]["issues"][0]["code"], "FIELD_REQUIRED")
        self.assertEqual(len(self.preparer.calls), 1)
        again, status = self.create()
        self.assertEqual((status, again["receipt"]["command_id"]), (200, view["receipt"]["command_id"]))
        self.assertEqual(len(self.preparer.calls), 1)
        with self.assertRaises(AppError) as ctx:
            self.create(goals=[goal("soomgo.list", "PL02")])
        self.assertEqual(ctx.exception.code, "IDEMPOTENCY_CONFLICT")

    def test_information_goal_without_lesson_is_blocked_not_failed(self):
        view, _ = self.create("w2", lesson=False)
        issue = view["current_work"]["goals"][0]["issues"][0]
        self.assertEqual((issue["code"], issue["gate"], issue["blocking"]), ("LATEST_REQUIRED", "INFORMATION", True))
        self.assertEqual(self.preparer.calls, [])

    def test_unsupported_goal_and_bad_lesson_create_nothing(self):
        before = self.count_works()
        with self.assertRaises(AppError) as ctx:
            self.create("w3", goals=[goal("unknown.goal")])
        self.assertEqual(ctx.exception.code, "UNSUPPORTED_TARGET")
        with self.assertRaises(AppError) as ctx:
            self.works.create_work(self.owner, {"environment": "MOCK", "goals": [goal()],
                                                "request_key": "w4", "lesson_id": str(uuid4())})
        self.assertEqual(ctx.exception.code, "NOT_FOUND")
        with self.assertRaises(AppError):
            self.works.create_work(self.owner, {"environment": "ACTUAL", "goals": [goal()], "request_key": "w5"})
        self.assertEqual(self.count_works(), before)

    def count_works(self):
        with self.store.transaction() as conn:
            return conn.execute("SELECT count(*) AS n FROM works WHERE owner_id=%s", (self.owner,)).fetchone()["n"]

    def test_user_answers_are_preserved_across_edits(self):
        view, _ = self.create()
        work_id = view["receipt"]["work_id"]
        goal_view = view["current_work"]["goals"][0]
        edit = {"action": "CHANGE", "goal_id": goal_view["item"]["goal_id"], "prep_token": goal_view["prep_token"],
                "answers": {"platform.category": CATEGORY}}
        first, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 1, "edits": [edit], "request_key": "e1"})
        self.check("WorkCommandView", first)
        goal_view = first["current_work"]["goals"][0]
        self.assertEqual(goal_view["issues"], [])
        self.assertTrue(goal_view["review"]["ready"])
        second, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": "e2", "edits": [
                {"action": "CHANGE", "goal_id": goal_view["item"]["goal_id"],
                 "prep_token": goal_view["prep_token"], "answers": {"platform.packages": PACKAGES}}]})
        self.assertEqual(second["receipt"]["selection_change_no"], 3)
        sent = self.preparer.calls[-1]["answers"]  # earlier answer still reaches the preparer
        self.assertEqual(sent, {"platform.category": CATEGORY, "platform.packages": PACKAGES})
        last = second["current_work"]["goals"][0]
        third, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 3, "request_key": "e3", "edits": [
                {"action": "CHANGE", "goal_id": last["item"]["goal_id"], "prep_token": last["prep_token"],
                 "inherit_fields": ["platform.packages"]}]})
        self.assertEqual(self.preparer.calls[-1]["answers"], {"platform.category": CATEGORY})
        self.assertEqual(third["receipt"]["selection_change_no"], 4)

    def test_cas_stale_token_and_replay(self):
        view, _ = self.create()
        work_id = view["receipt"]["work_id"]
        g = view["current_work"]["goals"][0]
        edit = {"action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
                "answers": {"platform.category": CATEGORY}}
        body = {"expected_selection_change_no": 1, "edits": [edit], "request_key": "e1"}
        first, _ = self.works.edit_work(self.owner, work_id, body)
        replay, status = self.works.edit_work(self.owner, work_id, body)  # prior receipt before the stale check
        self.assertEqual((status, replay["receipt"]["command_id"]), (200, first["receipt"]["command_id"]))
        with self.assertRaises(AppError) as ctx:
            self.works.edit_work(self.owner, work_id, {**body, "request_key": "e2"})
        self.assertEqual((ctx.exception.code, ctx.exception.current_revision), ("STALE_REVISION", 2))
        with self.assertRaises(AppError) as ctx:  # old prep token after the goal was re-prepared
            self.works.edit_work(self.owner, work_id, {**body, "expected_selection_change_no": 2,
                                                       "request_key": "e3"})
        self.assertEqual(ctx.exception.code, "STALE_REVISION")

    def test_disposition_end_and_ended_is_final(self):
        view, _ = self.create(goals=[goal(), goal("soomgo.list", "PL02")])
        work_id = view["receipt"]["work_id"]
        first, second = [g["item"]["goal_id"] for g in view["current_work"]["goals"]]
        out, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 1, "request_key": "e1", "edits": [
                {"action": "DISPOSITION", "goal_id": first, "disposition": "EXCLUDED"},
                {"action": "END_PREPARATION", "goal_id": second}]})
        self.check("WorkCommandView", out)
        goals = out["current_work"]["goals"]
        self.assertEqual((goals[0]["disposition"], goals[0]["reason_code"]), ("EXCLUDED", "USER_EXCLUDED"))
        self.assertEqual((goals[1]["item"]["phase"], goals[1]["reason_code"]), ("ENDED", "PREPARATION_ENDED"))
        self.assertNotIn("prep_token", goals[1])
        with self.assertRaises(AppError) as ctx:
            self.works.edit_work(self.owner, work_id, {
                "expected_selection_change_no": 2, "request_key": "e2",
                "edits": [{"action": "REPREPARE", "goal_id": second}]})
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")

    def test_add_goal_and_isolation(self):
        view, _ = self.create()
        work_id = view["receipt"]["work_id"]
        out, _ = self.works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 1, "request_key": "e1",
            "edits": [{"action": "ADD", "intent": goal("soomgo.list", "PL02")}]})
        self.assertEqual(len(out["current_work"]["goals"]), 2)
        other = self.new_owner()
        for call in (lambda: self.works.get_work(other, work_id),
                     lambda: self.works.edit_work(other, work_id, {
                         "expected_selection_change_no": 2, "request_key": "x",
                         "edits": [{"action": "REPREPARE", "goal_id": str(uuid4())}]})):
            with self.assertRaises(AppError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_retired_lesson_blocks_new_work(self):
        with self.store.transaction() as conn:
            conn.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        with self.assertRaises(AppError) as ctx:
            self.create("w9")
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_concurrent_same_create_writes_once(self):
        before = self.count_works()
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda _: self.create("race"), range(6)))
        self.assertEqual(len({r[0]["receipt"]["work_id"] for r in results}), 1)
        self.assertEqual(self.count_works(), before + 1)

    def test_list_pages_by_newest_first(self):
        ids = [self.create(f"k{i}")[0]["receipt"]["work_id"] for i in range(3)]
        page = self.works.list_works(self.owner, {"limit": 2})
        self.check("WorkPage", page)
        self.assertEqual([i["work_id"] for i in page["items"]], ids[::-1][:2])
        rest = self.works.list_works(self.owner, {"limit": 2, "cursor": page["next_cursor"]})
        self.assertEqual([i["work_id"] for i in rest["items"]], ids[:1])
        self.assertNotIn("next_cursor", rest)

    def test_http_round_trip_matches_schema(self):
        headers = {"X-Mock-Owner": str(self.owner)}
        r = self.client.post("/v1/works", headers=headers, json={
            "environment": "MOCK", "lesson_id": self.lesson, "goals": [goal()], "request_key": "h1"})
        self.assertEqual(r.status_code, 201, r.text)
        self.check("WorkCommandView", r.json())
        work_id = r.json()["receipt"]["work_id"]
        g = r.json()["current_work"]["goals"][0]
        r = self.client.patch(f"/v1/works/{work_id}", headers=headers, json={
            "expected_selection_change_no": 1, "request_key": "h2", "edits": [
                {"action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
                 "answers": {"platform.category": CATEGORY}}]})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("WorkCommandView", r.json())
        r = self.client.get(f"/v1/works/{work_id}", headers=headers)
        self.check("WorkView", r.json())
        r = self.client.get("/v1/works?limit=5", headers=headers)
        self.check("WorkPage", r.json())
        stale = self.client.patch(f"/v1/works/{work_id}", headers=headers, json={
            "expected_selection_change_no": 1, "request_key": "h3", "edits": [
                {"action": "REPREPARE", "goal_id": g["item"]["goal_id"]}]})
        self.assertEqual((stale.status_code, stale.json()["code"]), (409, "STALE_REVISION"))
        self.check("Problem", {k: v for k, v in stale.json().items() if k != "current_revision"})
        self.assertEqual(self.client.get(f"/v1/works/{work_id}").status_code, 401)


if __name__ == "__main__":
    unittest.main()
