"""R02 preparation module behind R03's port (IF-03 candidate), on PostgreSQL. Needs R02's ACK to be final.

Real code: R02 PreparationProvider + Knowledge profile (extractor is a fixed fake, no model call). Needs:
--group app, psycopg[binary]==3.2.10, jsonschema.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN, AppError  # noqa: E402
from test_http import EXCHANGE  # noqa: E402
from test_lessons import save  # noqa: E402
from test_accept import approve  # noqa: E402
from lesson_registration.app import contract  # noqa: E402
from lesson_registration.app.knowledge import Knowledge  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402
from lesson_registration.app.mock_ports import MockRegistry  # noqa: E402
from lesson_registration.app.pg_integration import build_preparer  # noqa: E402
from lesson_registration.app.r02_adapter import R02PreparationAdapter  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402
from lesson_registration.preparation.provider import PreparationProvider  # noqa: E402
from contracts.interfaces import PortFailure  # noqa: E402

import dev  # noqa: E402
import jsonschema  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


def bad_minutes():
    """A session time the current profile does not allow, whichever list R02's profile carries today."""
    entry = next(e for k, e in Knowledge()._entries.items() if k[0] == "kmong")
    allowed = entry["fixture_rules"]["minutes"]
    return next(m for m in (50, 20, 555, 7) if m not in allowed)


class NoModel:
    """Fixed fake extractor: no model call, no extracted candidates. Every value comes from the instructor."""

    def extract(self, source_text, fields):
        return []


class StubProvider:
    """Returns exactly the issue shape of R02 PR #79 for a 60 minute package, whatever the input."""

    def __init__(self, result=None, failure=None):
        self.result, self.failure, self.requests = result, failure, []

    def prepare(self, request):
        self.requests.append(request)
        if self.failure:
            raise self.failure
        return self.result


def answers_from(values):
    return {"platform." + key: {"presence": "VALUE", "value": value} for key, value in values.items()}


LATEST = {"schema_version": "v2", "overrides": {}, "common": {
    "lesson.title": {"presence": "VALUE", "value": "피아노 레슨"},
    "lesson.price": {"presence": "VALUE", "value": 200000},
    "lesson.summary": {"presence": "CLEAR"}}}


class R02AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.knowledge = Knowledge()
        cls.values = dev.fixtures()["kmong"]["cases"]["I2"]["output"]["values"]
        cls.lessons = PgLessons(cls.store)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def setUp(self):
        self.owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
        self.lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, self.lesson, {"mode": "CREATE", "request_key": "l1",
                                                             "content": LATEST})
        self.n = 0

    def works(self, provider):
        self.adapter = R02PreparationAdapter(provider, self.knowledge, clock=lambda: "2026-12-03T00:00:00Z")
        return PgWorks(self.store, MockRegistry(), self.adapter)

    def key(self):
        self.n += 1
        return f"k{self.n}"

    def create(self, works, platform="PL01"):
        goal = {"platform_id": platform, "goal_key": "kmong.product", "operation": "REGISTER",
                "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}
        view, _ = works.create_work(self.owner, {"environment": "MOCK", "lesson_id": self.lesson,
                                                 "goals": [goal], "request_key": self.key()})
        return view["receipt"]["work_id"], view["current_work"]["goals"][0]

    def answer(self, works, work_id, goal, values, expected=1):
        view, _ = works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": expected, "request_key": self.key(), "edits": [
                {"action": "CHANGE", "goal_id": goal["item"]["goal_id"], "prep_token": goal["prep_token"],
                 "answers": answers_from(values)}]})
        return view["current_work"]["goals"][0]

    def test_http_preparation_exact_approval_and_worker_result(self):
        """One persisted v1 flow from R02 preparation through the isolated MOCK worker."""
        class CountingMockExecutor:
            def __init__(self):
                from lesson_registration.app.mock_ports import MockExecutor
                self.inner, self.calls = MockExecutor(), 0

            def execute(self, request):
                self.calls += 1
                return self.inner.execute(request)

        executor = CountingMockExecutor()
        services = build_services(self.dsn, preparer=build_preparer(), executor=executor)
        client = TestClient(build_app(services), base_url="http://127.0.0.1",
                            client=("127.0.0.1", 50000))
        headers = {"X-Mock-Owner": str(self.owner)}
        goal_intent = {"platform_id": "PL01", "goal_key": "kmong.product", "operation": "REGISTER",
                       "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}
        with client:
            created = client.post("/v1/works", headers=headers, json={
                "environment": "MOCK", "lesson_id": str(self.lesson), "goals": [goal_intent],
                "request_key": "r3-http-create"})
            self.assertEqual(created.status_code, 201, created.text)
            work_id = created.json()["receipt"]["work_id"]
            first_goal = created.json()["current_work"]["goals"][0]
            self.assertFalse(first_goal["review"]["ready"])

            edited = client.patch(f"/v1/works/{work_id}", headers=headers, json={
                "expected_selection_change_no": 1, "request_key": "r3-http-reprepare", "edits": [{
                    "action": "CHANGE", "goal_id": first_goal["item"]["goal_id"],
                    "prep_token": first_goal["prep_token"], "answers": answers_from(self.values)}]})
            self.assertEqual(edited.status_code, 200, edited.text)
            prepared_goal = edited.json()["current_work"]["goals"][0]
            self.assertTrue(prepared_goal["review"]["ready"], prepared_goal["issues"])
            self.check("WorkView", client.get(f"/v1/works/{work_id}", headers=headers).json())
            basis = prepared_goal["review"]["basis"]
            approval = approve(prepared_goal, approve_information=True,
                               review_info_digest=basis["info_digest"], prep_token=basis["prep_token"])
            accepted_body = {"expected_selection_change_no": 2, "request_key": "r3-http-accept",
                             "goals": [approval]}
            accepted = client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=accepted_body)
            self.assertEqual(accepted.status_code, 200, accepted.text)
            self.assertEqual(accepted.json()["accepted_goal_ids"], [prepared_goal["item"]["goal_id"]])
            replay = client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=accepted_body)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), accepted.json())

            wrong_owner = {"X-Mock-Owner": str(uuid4())}
            self.assertIn(client.get(f"/v1/works/{work_id}", headers=wrong_owner).status_code, (403, 404))
            self.assertEqual(services["worker"].tick(), 1)
            self.assertEqual(services["worker"].tick(), 0)
            self.assertEqual(executor.calls, 1)
            final = client.get(f"/v1/works/{work_id}", headers=headers)
            self.assertEqual(final.status_code, 200)
            final_goal = final.json()["goals"][0]
            self.assertEqual(final_goal["item"]["result"], "CONFIRMED")
            self.assertEqual(final_goal["effects"][0]["result"], "CONFIRMED")

    # ---- what R03 sends to R02 ----
    def test_request_carries_only_saved_content_and_instructor_answers(self):
        stub = StubProvider({"ready": False, "values": {}, "issues": [], "facts": [], "provenance": []})
        works = self.works(stub)
        work_id, goal = self.create(works)
        self.answer(works, work_id, goal, {"category_path": ["음악", "피아노"], "unknown_key": 1})
        request = stub.requests[-1]
        self.assertEqual(request["source"]["raw_text"], "lesson.price: 200000\nlesson.title: 피아노 레슨")
        self.assertNotIn("lesson.summary", request["source"]["raw_text"])  # CLEAR is not content
        self.assertEqual(request["answers"], [{"answer_id": "answer-category_path", "field": "/category_path",
                                               "value": ["음악", "피아노"]}])  # unknown keys are not R02 answers
        self.assertEqual(request["profile"]["ref"]["platform"], "kmong")
        self.assertEqual(request["source"]["asset_refs"], [])

    def test_render_without_latest_invents_nothing(self):
        self.assertEqual(R02PreparationAdapter.render(None), "입력 원본 없음")
        self.assertEqual(R02PreparationAdapter.render({"content": {"common": {"a": {"presence": "CLEAR"}}}}),
                         "입력 원본 없음")

    # ---- what comes back ----
    def test_issue_field_path_and_value_survive_unchanged_through_http_shape(self):
        issue = {"issue_id": "i1", "field": "/packages/0/minutes_per_session", "code": "invalid",
                 "message": "회당 수업 시간을 확인해 주세요.", "blocking": True}
        values = copy.deepcopy(self.values)
        values["packages"][0]["minutes_per_session"] = 60
        stub = StubProvider({"ready": False, "values": values, "issues": [issue], "facts": [], "provenance": []})
        works = self.works(stub)
        work_id, goal = self.create(works)
        goal = self.answer(works, work_id, goal, values)
        got = goal["issues"][0]
        self.assertEqual(got, {"code": "invalid", "field_path": "/packages/0/minutes_per_session",
                               "field_key": "platform.packages", "blocking": True, "gate": "INFORMATION"})
        self.assertNotIn("message", got)  # PreparationIssue is closed: the screen words it from (code, field_path)
        view = works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        self.assertFalse(view["goals"][0]["review"]["ready"])
        self.assertEqual(view["goals"][0]["review"]["values"], [])
        with self.store.transaction() as conn:  # the instructor's 60 is kept, never replaced or dropped
            row = conn.execute("SELECT selection FROM works WHERE work_id=%s", (work_id,)).fetchone()
        prep = row["selection"]["goals"][0]["prep"]
        self.assertEqual(prep["prepared"]["packages"][0]["minutes_per_session"], 60)
        self.assertEqual(prep["answers"]["platform.packages"]["value"][0]["minutes_per_session"], 60)

    def test_real_provider_blocks_an_unlisted_session_time_and_keeps_the_value(self):
        bad = bad_minutes()  # 60 while the old profile is in force, 50 once R02's 15-minute list is applied
        values = copy.deepcopy(self.values)
        values["packages"][0]["minutes_per_session"] = bad
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        goal = self.answer(works, work_id, goal, values)
        paths = [i["field_path"] for i in goal["issues"]]
        self.assertTrue(paths and all(p.startswith("/packages") for p in paths), paths)
        self.assertTrue(all(i["blocking"] and i["gate"] == "INFORMATION" for i in goal["issues"]))
        self.assertFalse(goal["review"]["ready"])
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(), "goals": [approve(goal)]})
        self.assertEqual((receipt["accepted_goal_ids"], receipt["not_accepted"][0]["reason_code"]),
                         ([], "NOT_READY"))  # blocked before approval
        with self.store.transaction() as conn:
            row = conn.execute("SELECT selection FROM works WHERE work_id=%s", (work_id,)).fetchone()
        self.assertEqual(row["selection"]["goals"][0]["prep"]["prepared"]["packages"][0]["minutes_per_session"], bad)

    def test_mock_title_character_rejected_during_preparation_and_correctable(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        values = copy.deepcopy(self.values)
        values["title"] = "처음 시작하는 합성 보컬 레슨!"
        goal = self.answer(works, work_id, goal, values)
        self.assertFalse(goal["review"]["ready"])
        self.assertNotIn("basis", goal["review"])
        self.assertIn({"code": "invalid", "field_path": "/title", "field_key": "lesson.title",
                       "blocking": True, "gate": "INFORMATION"}, goal["issues"])
        self.check("WorkView", works.get_work(self.owner, work_id))
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(), "goals": [approve(goal)]})
        self.assertEqual(receipt["accepted_goal_ids"], [])
        self.assertEqual(receipt["not_accepted"][0]["reason_code"], "NOT_READY")
        with self.store.transaction() as conn:
            row = conn.execute("SELECT accepted_inputs,current_state,selection FROM works WHERE work_id=%s",
                               (work_id,)).fetchone()
            self.assertFalse(row["accepted_inputs"])
            self.assertFalse(row["current_state"])
            self.assertEqual(row["selection"]["goals"][0]["prep"]["prepared"]["title"], values["title"])
        # Colon is allowed by the current fixture, not asserted to be allowed LIVE.
        goal = self.answer(works, work_id, goal, {"title": "처음 시작하는 합성 1:1 보컬 레슨"}, expected=2)
        self.assertTrue(goal["review"]["ready"], goal["issues"])
        self.assertIn("basis", goal["review"])

    def test_previously_ready_invalid_mock_title_cannot_be_accepted(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        values = copy.deepcopy(self.values)
        values["title"] = "처음 시작하는 합성 보컬 레슨!"
        with patch("lesson_registration.app.r02_adapter.has_invalid_kmong_mock_title", return_value=False):
            goal = self.answer(works, work_id, goal, values)
        self.assertTrue(goal["review"]["ready"])
        basis = goal["review"]["basis"]
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(),
            "goals": [approve(goal, approve_information=True, review_info_digest=basis["info_digest"],
                              prep_token=basis["prep_token"])]})
        self.assertEqual(receipt["accepted_goal_ids"], [])
        self.assertEqual(receipt["not_accepted"][0]["reason_code"], "NOT_READY")

    def test_unconfirmed_image_rights_block_acceptance_until_reprepared(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        values = copy.deepcopy(self.values)
        values["main_images"][0]["rights_confirmed"] = False
        goal = self.answer(works, work_id, goal, values)
        self.assertFalse(goal["review"]["ready"])
        self.assertNotIn("basis", goal["review"])
        self.assertIn({"code": "rights_unknown", "field_path": "/main_images",
                       "blocking": True, "gate": "INFORMATION"}, goal["issues"])
        self.check("WorkView", works.get_work(self.owner, work_id))
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(), "goals": [approve(goal)]})
        self.assertEqual(receipt["accepted_goal_ids"], [])
        self.assertEqual(receipt["not_accepted"][0]["reason_code"], "NOT_READY")
        with self.store.transaction() as conn:
            row = conn.execute("SELECT selection, accepted_inputs, current_state FROM works WHERE work_id=%s",
                               (work_id,)).fetchone()
            history = conn.execute(
                "SELECT 1 FROM history WHERE scope->>'work_id'=%s AND record_kind IN ('ACCEPTANCE','ATTEMPT')",
                (work_id,)).fetchall()
        self.assertEqual(history, [])
        self.assertFalse(row["accepted_inputs"])
        self.assertFalse(row["current_state"])
        self.assertEqual(row["selection"]["goals"][0]["prep"]["prepared"]["main_images"], values["main_images"])

        goal = self.answer(works, work_id, goal, {"main_images": self.values["main_images"]}, expected=2)
        self.assertTrue(goal["review"]["ready"])
        basis = goal["review"]["basis"]
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 3, "request_key": self.key(),
            "goals": [approve(goal, approve_information=True, review_info_digest=basis["info_digest"],
                              prep_token=basis["prep_token"])]})
        self.assertEqual(receipt["accepted_goal_ids"], [goal["item"]["goal_id"]])

    def test_previously_ready_image_with_unconfirmed_rights_cannot_be_accepted(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        values = copy.deepcopy(self.values)
        values["main_images"][0]["rights_confirmed"] = False
        with patch("lesson_registration.app.r02_adapter.has_unconfirmed_kmong_image_rights", return_value=False):
            goal = self.answer(works, work_id, goal, values)
        self.assertTrue(goal["review"]["ready"])  # simulate a review stored before the preparation guard
        basis = goal["review"]["basis"]
        receipt, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(),
            "goals": [approve(goal, approve_information=True, review_info_digest=basis["info_digest"],
                              prep_token=basis["prep_token"])]})
        self.assertEqual(receipt["accepted_goal_ids"], [])
        self.assertEqual(receipt["not_accepted"][0]["reason_code"], "NOT_READY")

    def test_ready_values_bind_into_the_approval_and_are_frozen(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))
        work_id, goal = self.create(works)
        values = copy.deepcopy(self.values)
        values["packages"].reverse()
        goal = self.answer(works, work_id, goal, values)
        self.assertEqual(goal["issues"], [])
        review = goal["review"]
        self.assertTrue(review["ready"] and review["eligible"])
        self.assertEqual(review["latest_basis"]["lesson_id"], self.lesson)
        self.assertEqual(review["latest_basis"]["profile_ref"]["platform_id"], "PL01")
        self.assertEqual(review["latest_basis"]["prep_generation"], 2)  # a re-preparation is a new generation
        requirements = {r["field_key"]: r for r in review["field_requirements"]}
        self.assertEqual(requirements["platform.packages"]["path"], "/packages")
        self.assertEqual(list(requirements), ["platform.packages"])
        package_review = next(v for v in review["values"] if v["field_key"] == "platform.packages")
        self.assertEqual(review["provenance"]["platform.packages"],
                         [{"source": "WORK", "source_path": "/platform.packages"}])
        self.assertEqual((package_review["field_key"], package_review["path"], package_review["presence"]),
                         ("platform.packages", "/packages", "VALUE"))
        self.assertEqual([p["key"] for p in package_review["value"]], [p["tier"] for p in values["packages"]])
        for source, preview in zip(values["packages"], package_review["value"], strict=True):
            self.assertEqual(preview, {
                "key": source["tier"], "title": source["title"], "description": source["description"],
                "price": {"amount": source["amount_vat_included_krw"], "currency": "KRW", "basis": "PACKAGE",
                          "tax": "INCLUDED", "sessions": source["sessions"],
                          "minutes_per_session": source["minutes_per_session"]},
                "work_days": source["work_days"], "revision_count": source["revision_count"],
            })
        self.check("WorkView", works.get_work(self.owner, work_id))
        basis = review["basis"]
        # changing one reviewed value changes the information digest: the old approval no longer applies
        changed = copy.deepcopy(values)
        changed["title"] = "검토 뒤 수정한 합성 보컬 레슨"
        changed["packages"][0]["amount_vat_included_krw"] += 10000
        regen, _ = works.edit_work(self.owner, work_id, {
            "expected_selection_change_no": 2, "request_key": self.key(), "edits": [
                {"action": "CHANGE", "goal_id": goal["item"]["goal_id"], "prep_token": goal["prep_token"],
                 "answers": answers_from({"title": changed["title"], "packages": changed["packages"]})}]})
        newer = regen["current_work"]["goals"][0]
        self.assertNotEqual(newer["review"]["basis"]["info_digest"], basis["info_digest"])
        self.assertEqual(next(v["value"] for v in newer["review"]["values"] if v["field_key"] == "lesson.title"),
                         changed["title"])
        stale = approve(goal, approve_information=True, review_info_digest=basis["info_digest"],
                        prep_token=basis["prep_token"])
        out, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 3, "request_key": self.key(), "goals": [stale]})
        self.assertEqual(out["not_accepted"][0]["reason_code"], "REVIEW_CHANGED")
        fresh = newer["review"]["basis"]
        accepted, _ = works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 3, "request_key": self.key(),
            "goals": [approve(newer, approve_information=True, review_info_digest=fresh["info_digest"],
                              prep_token=fresh["prep_token"])]})
        self.assertEqual(len(accepted["accepted_goal_ids"]), 1)
        with self.store.transaction() as conn:
            frozen = conn.execute("SELECT accepted_inputs FROM works WHERE work_id=%s", (work_id,)
                                  ).fetchone()["accepted_inputs"][goal["item"]["goal_id"]]
        self.assertEqual(frozen["prepared_values"], changed)
        self.assertEqual(frozen["values"], newer["review"]["values"])
        self.assertEqual(frozen["provenance"], newer["review"]["provenance"])

    def test_r02_preview_values_use_prepared_input_and_fit_the_pinned_contract(self):
        works = self.works(PreparationProvider(contract.catalog(), NoModel()))

        def planned(key, path, value):
            return {"field_key": key, "path": path, "presence": "VALUE", "value": value}

        for mode in ("online", "offline"):
            with self.subTest(mode=mode):
                inputs = copy.deepcopy(self.values)
                inputs.pop("region", None)
                inputs["delivery"] = mode
                if mode == "offline":
                    inputs["region"] = {"region_key": "mock_region", "district_key": "mock_district",
                                        "detail_address": "합성 연습실", "public_scope_confirmed": True}
                work_id, goal = self.create(works)
                goal = self.answer(works, work_id, goal, inputs)
                self.assertTrue(goal["review"]["ready"], goal["issues"])
                with self.store.transaction() as conn:
                    row = conn.execute("SELECT selection FROM works WHERE work_id=%s", (work_id,)).fetchone()
                values = row["selection"]["goals"][0]["prep"]["prepared"]
                self.assertEqual(values, inputs)

                expected = [
                    (planned("lesson.title", "/title", values["title"]), ("title",)),
                    (planned("lesson.description", "/description", values["description"]), ("description",)),
                    (planned("platform.category", "/category_path", values["category_path"]), ("category_path",)),
                    (planned("lesson.delivery", "/delivery", {"mode": values["delivery"],
                             "recruitment": values["recruitment"]}), ("delivery", "recruitment")),
                    (planned("lesson.procedure", "/process", [values["process"]]), ("process",)),
                    (planned("lesson.client_preparation", "/preparation", [values["preparation"]]), ("preparation",)),
                ]
                review = goal["review"]
                package = next(v for v in review["values"] if v["field_key"] == "platform.packages")
                self.assertEqual(review["values"], [candidate for candidate, _ in expected] + [package])
                self.assertEqual(review["provenance"], {
                    candidate["field_key"]: [{"source": "WORK", "source_path": "/platform." + field}
                                             for field in fields]
                    for candidate, fields in (*expected, (package, ("packages",)))
                })
                self.check("WorkView", works.get_work(self.owner, work_id))

                package = copy.deepcopy(package)
                package["value"][0]["period"] = values["packages"][0]["period"]
                with self.assertRaises(jsonschema.ValidationError):
                    self.check("PlannedValue", package)
                images = [{"material_id": asset["asset_id"], "role": "LISTING_MAIN", "position": index}
                          for index, asset in enumerate(values["main_images"])]
                with self.assertRaises(jsonschema.ValidationError):
                    self.check("PlannedValue", planned("lesson.materials", "/main_images", images))
                if mode == "offline":
                    with self.assertRaises(jsonschema.ValidationError):
                        self.check("PlannedValue", planned("lesson.locations", "/region", [values["region"]]))

    def test_provider_cannot_rewrite_address_or_authorized_image_reference(self):
        for field in ("region", "main_images"):
            with self.subTest(field=field):
                inputs = copy.deepcopy(self.values)
                if field == "region":
                    inputs[field] = {"region_key": "mock_region", "district_key": "mock_district",
                                     "detail_address": "합성 연습실", "public_scope_confirmed": True}

                class RewritingProvider:
                    def prepare(inner, request):
                        result = {"ready": True, "values": copy.deepcopy(inputs), "issues": [], "facts": [],
                                  "provenance": []}
                        if field == "region":
                            result["values"][field]["detail_address"] = "바뀐 합성 주소"
                        else:
                            result["values"][field][0]["digest"] = "0" * 64
                        return result

                works = self.works(RewritingProvider())
                work_id, goal = self.create(works)
                with self.assertRaises(AppError) as caught:
                    self.answer(works, work_id, goal, inputs)
                # Changed provider output cannot become a review or approval basis.
                self.assertEqual(caught.exception.code, "VALIDATION_FAILED")

    def test_field_key_follows_the_top_level_field_and_detail_stays_in_field_path(self):
        """R02 (IF-03 compare) asked for /region -> platform.region, but v0.3's closed field_key enum has no such key:
        it is withheld (field_path only) until R01's catalog adds it. /packages/0/... -> platform.packages stays."""
        adapter = R02PreparationAdapter(PreparationProvider(contract.catalog(), NoModel()), self.knowledge)
        profile = self.knowledge.resolve("kmong")["profile"]
        key_map = adapter._key_map(profile)
        pick = lambda field: adapter._issue({"code": "missing", "field": field, "blocking": True}, key_map)
        self.assertEqual(pick("/region"), {"code": "missing", "field_path": "/region", "blocking": True,
                                           "gate": "INFORMATION"})
        wider = R02PreparationAdapter(PreparationProvider(contract.catalog(), NoModel()), self.knowledge,
                                      issue_field_keys={"platform.packages", "platform.region"})
        self.assertEqual(wider._issue({"code": "missing", "field": "/region", "blocking": True},
                                      wider._key_map(profile))["field_key"], "platform.region")  # once R01 adds it
        self.assertEqual(pick("/packages/0/minutes_per_session")["field_key"], "platform.packages")
        self.assertEqual(pick("/packages/0/minutes_per_session")["field_path"], "/packages/0/minutes_per_session")
        self.assertNotIn("field_key", pick("/unknown_field"))
        self.assertNotIn("field_key", pick("/regionality"))  # a longer name is not the region field

    # ---- the scope R02 acknowledged for IF-03 (R02 PR #79, commit 46c731a7) ----
    def test_acked_pricing_error_scope_reaches_the_http_response(self):
        """R02 ACK: field_key platform.packages; field_path as the module returns it (/packages or
        /packages/{n}/minutes_per_session); blocking=true, gate=INFORMATION; the instructor's input is kept."""
        bad = bad_minutes()
        values = copy.deepcopy(self.values)
        values["packages"][0]["minutes_per_session"] = bad
        services = build_services(self.dsn, preparer=R02PreparationAdapter(
            PreparationProvider(contract.catalog(), NoModel()), self.knowledge), registry=MockRegistry())
        client = TestClient(build_app(services), base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        headers = {"X-Mock-Owner": str(self.owner)}
        with client:
            goal = {"platform_id": "PL01", "goal_key": "kmong.product", "operation": "REGISTER",
                    "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}
            r = client.post("/v1/works", headers=headers, json={"environment": "MOCK", "lesson_id": self.lesson,
                                                                "goals": [goal], "request_key": "ack-1"})
            self.assertEqual(r.status_code, 201, r.text)
            work_id, g = r.json()["receipt"]["work_id"], r.json()["current_work"]["goals"][0]
            r = client.patch(f"/v1/works/{work_id}", headers=headers, json={
                "expected_selection_change_no": 1, "request_key": "ack-2", "edits": [{
                    "action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
                    "answers": answers_from(values)}]})
            self.assertEqual(r.status_code, 200, r.text)
            self.check("WorkCommandView", {"receipt": r.json()["receipt"], "projection_unavailable":
                                           "CURRENT_WORK_UNAVAILABLE"})
            got = client.get(f"/v1/works/{work_id}", headers=headers)
        self.check("WorkView", got.json())
        goal_view = got.json()["goals"][0]
        issues = goal_view["issues"]
        self.assertEqual(len(issues), 1)
        issue = issues[0]
        self.assertTrue(issue["field_path"].startswith("/packages"), issue)
        if issue["field_path"] == "/packages":
            self.skipTest("this tree has R02's provider without PR #79 (46c731a7): the scope below is checked "
                          "when R02's change is merged or applied")
        self.assertEqual(issue, {"code": "invalid", "field_path": "/packages/0/minutes_per_session",
                                 "field_key": "platform.packages", "blocking": True, "gate": "INFORMATION"})
        self.assertFalse(goal_view["review"]["ready"])
        with self.store.transaction() as conn:  # the instructor's input is kept as typed
            row = conn.execute("SELECT selection FROM works WHERE work_id=%s", (work_id,)).fetchone()
        prep = row["selection"]["goals"][0]["prep"]
        self.assertEqual(prep["answers"]["platform.packages"]["value"][0]["minutes_per_session"], bad)
        self.assertEqual(prep["prepared"]["packages"][0]["minutes_per_session"], bad)

    # ---- failures and limits ----
    def test_module_failures_become_typed_errors_and_create_nothing(self):
        for code, expected in (("MODEL_UNAVAILABLE", "MODEL_UNAVAILABLE"), ("RUNTIME_ERROR", "RUNTIME_ERROR"),
                               ("INVALID_REQUEST", "RUNTIME_ERROR")):
            works = self.works(StubProvider(failure=PortFailure({"code": code, "message": "x"})))
            with self.assertRaises(AppError) as ctx:
                self.create(works)
            self.assertEqual(ctx.exception.code, expected)
        with self.store.transaction() as conn:
            self.assertEqual(conn.execute("SELECT count(*) AS n FROM works WHERE owner_id=%s", (self.owner,)
                                          ).fetchone()["n"], 0)

    def test_only_kmong_is_connected(self):
        works = self.works(StubProvider({"ready": True, "values": {}, "issues": [], "facts": [], "provenance": []}))
        with self.assertRaises(AppError) as ctx:
            self.create(works, platform="PL02")
        self.assertEqual(ctx.exception.code, "UNSUPPORTED_TARGET")


if __name__ == "__main__":
    unittest.main()
