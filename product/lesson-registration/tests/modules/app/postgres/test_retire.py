"""Stage 8 lesson retirement (A26, A27), access revocation (A30) and their races on PostgreSQL.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import json
from pathlib import Path
import sys
import threading
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import AppError  # noqa: E402
from test_http import StubCoordinator  # noqa: E402
from test_exec import ExecTests as _E  # noqa: E402
from test_lessons import content  # noqa: E402
from test_result import Evaluator, fact  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult  # noqa: E402
from lesson_registration.app.store.pg_retire import PgRetire  # noqa: E402

import psycopg  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


class RetireTests(unittest.TestCase):
    key, work, open, exact, verified_work, accept, state, check = (
        _E.key, _E.work, _E.open, _E.exact, _E.verified_work, _E.accept, _E.state, _E.check)
    setUp = _E.setUp

    @classmethod
    def setUpClass(cls):
        _E.setUpClass.__func__(cls)
        cls.evaluator = Evaluator()
        cls.result = PgResult(cls.store, cls.evaluator)
        cls.retire = PgRetire(cls.store, cls.auth)
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=cls.lessons, works_v03=cls.works,
                         auth_v03=cls.auth, result_v03=cls.result, retire_v03=cls.retire)
        cls.client = TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    # ---- helpers ----
    def impact(self, lesson=None):
        return self.retire.deletion_impact(self.owner, lesson or self.lesson)

    def do_retire(self, impact=None, base=1, key=None, lesson=None):
        impact = impact or self.impact(lesson)
        return self.retire.retire(self.owner, lesson or self.lesson, {
            "request_key": key or self.key(), "impact_ref": impact["impact_ref"], "approved": True,
            "base_revision": base})

    def lifecycle(self, lesson=None):
        with self.store.transaction() as conn:
            return conn.execute("SELECT lifecycle FROM lessons WHERE lesson_id=%s", (lesson or self.lesson,)
                                ).fetchone()["lifecycle"]

    def running_work(self):
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work()
        self.accept(work_id, goal_view)
        self.exec.dispatch(self.owner, work_id)
        return work_id, goal_view["item"]["goal_id"]

    # ---- impact ----
    def test_impact_lists_everything_affected_and_blocks_nothing(self):
        self.lessons.save_draft(self.owner, self.lesson, {
            "mode": "UPDATE", "base_revision": 1, "draft_generation": 0, "edit_id": None, "save_token": "t1",
            "trigger": "EXPLICIT", "content": content(2)})
        work_id, goal_id = self.running_work()
        impact = self.impact()
        self.check("ImpactView", impact)
        kinds = [r["kind"] for r in impact["affected_refs"]]
        for kind in ("LATEST", "DRAFT", "WORK", "GOAL", "EFFECT", "ACCESS"):
            self.assertIn(kind, kinds)
        self.assertEqual((impact["blockers"], impact["operation"]), ([], "LESSON_RETIRE"))
        self.assertEqual(impact["subject"], {"kind": "LESSON", "ref": self.lesson})
        self.assertEqual(self.impact()["impact_ref"], impact["impact_ref"])  # stable until something changes
        self.assertEqual(self.lifecycle(), "ACTIVE")  # GET never starts anything

    # ---- retirement ----
    def test_idle_lesson_is_deleted_directly_and_stays_blocked(self):
        work_id, g = self.work()
        auth, _ = self.open(work_id, g["item"]["goal_id"])
        receipt, status = self.do_retire(key="r1")
        self.assertEqual(status, 200)
        self.check("LessonRetireResult", receipt)
        self.assertEqual((receipt["kind"], receipt["lesson_id"], self.lifecycle()), ("LESSON_RETIRE", self.lesson,
                                                                                   "DELETED"))
        status_view = self.retire.deletion_impact(self.owner, self.lesson)
        self.check("LessonDeletionView", status_view)
        self.assertEqual(status_view, {"lesson_id": self.lesson, "lifecycle": "DELETED"})
        # ordinary use is blocked everywhere
        for call in (lambda: self.lessons.get_lesson(self.owner, self.lesson),
                     lambda: self.lessons.read_draft(self.owner, self.lesson),
                     lambda: self.works.create_work(self.owner, {"environment": "MOCK", "lesson_id": self.lesson,
                                                                 "goals": [{"platform_id": "PL02",
                                                                            "goal_key": "soomgo.list",
                                                                            "operation": "REGISTER",
                                                                            "target": {"kind": "NEW",
                                                                                       "new_slot": "m",
                                                                                       "path": "/p"}}],
                                                                 "request_key": "late"}),
                     lambda: self.lessons.commit_latest(self.owner, self.lesson, {
                         "mode": "UPDATE_CONTENT", "request_key": "late", "base_revision": 1,
                         "content": content(9)})):
            with self.assertRaises(AppError):
                call()
        # unaccepted preparation ended and its authentication is blocked, not deleted
        goal = self.works.get_work(self.owner, work_id)["goals"][0]
        self.assertEqual((goal["item"]["phase"], goal["reason_code"]), ("ENDED", "PREPARATION_ENDED"))
        access = self.auth.status(self.owner, auth["receipt"]["access_id"], 1)["current"]
        self.assertEqual((access["state"], access["access"]["availability"]), ("BLOCKED", "UNUSABLE"))
        with self.store.transaction() as conn:  # logical retirement only: nothing is purged
            row = conn.execute("SELECT copies FROM lessons WHERE lesson_id=%s", (self.lesson,)).fetchone()
        self.assertIn("LATEST", row["copies"])
        # replay returns the original receipt, a new key on a closed lesson is rejected, A15 finds it
        with self.assertRaises(AppError) as ctx:
            self.do_retire(impact={"impact_ref": "x"}, key="r2")
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        looked, code = self.lessons.command_result(self.owner, "LESSON_RETIRE", "r1")
        self.assertEqual((code, looked["command_id"]), (200, receipt["command_id"]))

    def test_replay_returns_the_original_receipt(self):
        impact = self.impact()
        first, _ = self.do_retire(impact=impact, key="r1")
        replay, status = self.do_retire(impact=impact, key="r1")
        self.assertEqual((status, replay["command_id"]), (200, first["command_id"]))
        with self.assertRaises(AppError) as ctx:  # same key, different request
            self.do_retire(impact={"impact_ref": "other"}, key="r1")
        self.assertEqual(ctx.exception.code, "IDEMPOTENCY_CONFLICT")

    def test_accepted_work_keeps_running_and_lesson_settles_when_it_ends(self):
        work_id, goal_id = self.running_work()
        receipt, _ = self.do_retire(key="r1")
        self.assertEqual(self.lifecycle(), "DELETING")
        status = self.retire.deletion_impact(self.owner, self.lesson)
        self.check("LessonDeletionView", status)
        self.assertEqual(status["reason_code"], "ACCEPTED_WORK_IN_PROGRESS")
        # the accepted work is not cancelled: its result is judged and its evidence stays
        self.evaluator.verdicts = ["CONFIRMED"]
        out = self.result.judge(self.owner, work_id)
        self.assertEqual(out[0]["verdict"], "CONFIRMED")
        self.assertEqual(self.lifecycle(), "DELETED")  # settled once nothing is unfinished
        summary = self.result.work_summary(self.owner, self.lesson)
        self.assertEqual((summary["verdict_counts"]["confirmed"], summary["all_accepted_terminal"]), (1, True))
        self.assertGreaterEqual(len(self.result.history(self.owner, work_id)["items"]), 3)
        self.check("WorkView", self.works.get_work(self.owner, work_id))

    def test_accepted_work_can_still_be_dispatched_while_deleting(self):
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work()
        self.accept(work_id, goal_view)
        self.do_retire(key="r1")  # accepted but not yet executed
        self.assertEqual(self.lifecycle(), "DELETING")
        out = self.exec.dispatch(self.owner, work_id)  # frozen accepted scope continues
        self.assertEqual(out[0]["status"], "EXECUTED")

    def test_stale_impact_and_bad_requests_change_nothing(self):
        impact = self.impact()
        self.running_work()  # a new accepted work changes the affected scope after the impact was shown
        with self.assertRaises(AppError) as ctx:
            self.do_retire(impact=impact, key="r1")
        self.assertEqual(ctx.exception.code, "APPROVAL_INVALID")
        with self.assertRaises(AppError) as ctx:
            self.do_retire(base=7, key="r2")
        self.assertEqual((ctx.exception.code, ctx.exception.current_revision), ("STALE_REVISION", 1))
        for bad in ({"request_key": "r3", "impact_ref": "x", "approved": False, "base_revision": 1},
                    {"request_key": "r3", "impact_ref": "x", "base_revision": 1}):
            with self.assertRaises(AppError) as ctx:
                self.retire.retire(self.owner, self.lesson, bad)
            self.assertEqual(ctx.exception.code, "INVALID_REQUEST")
        self.assertEqual(self.lifecycle(), "ACTIVE")
        with self.assertRaises(AppError) as ctx:  # rejected commands consume no key
            self.lessons.command_result(self.owner, "LESSON_RETIRE", "r1")
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_shared_data_and_other_lessons_are_protected(self):
        other_lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, other_lesson, {"mode": "CREATE", "request_key": "o1",
                                                              "content": content(5)})
        shared, exclusive = uuid4(), uuid4()
        with self.store.transaction() as conn:
            for target, scope, lesson in ((shared, "ACCOUNT_SHARED", None), (exclusive, "LESSON_EXCLUSIVE",
                                                                              self.lesson)):
                conn.execute(
                    "INSERT INTO external_targets(target_id,owner_id,external_account_id,kind,identity_namespace,"
                    "native_object_key,management_scope,lesson_id,binding_token,identity_evidence_id) "
                    "VALUES (%s,%s,%s,'PRODUCT','ns',%s,%s,%s,%s,%s)",
                    (target, self.owner, self.account, str(target), scope, lesson, uuid4(), uuid4()))
            conn.execute("UPDATE lessons SET shared_target_links=%s WHERE lesson_id=%s",
                         (psycopg.types.json.Jsonb({str(shared): {}}), other_lesson))
        before_other = self.lessons.get_lesson(self.owner, other_lesson, include_latest=True)
        impact = self.impact()
        self.assertIn(("BINDING", str(exclusive)), [(r["kind"], r.get("target_id")) for r in
                                                     impact["affected_refs"] if r["kind"] == "BINDING"])
        self.assertNotIn(str(shared), json.dumps(impact))  # a shared target of another lesson is not touched
        self.do_retire(impact=impact, key="r1")
        self.assertEqual(self.lessons.get_lesson(self.owner, other_lesson, include_latest=True), before_other)
        with self.store.transaction() as conn:
            count = conn.execute("SELECT count(*) AS n FROM external_targets WHERE owner_id=%s", (self.owner,)
                                 ).fetchone()["n"]
        self.assertEqual(count, 2)  # bindings are not deleted by a logical retirement
        other_impact = self.impact(other_lesson)
        self.assertEqual(other_impact["operation"], "LESSON_RETIRE")

    def test_other_owner_cannot_see_or_retire(self):
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        impact = self.impact()
        for call in (lambda: self.retire.deletion_impact(other, self.lesson),
                     lambda: self.retire.retire(other, self.lesson, {
                         "request_key": "x", "impact_ref": impact["impact_ref"], "approved": True,
                         "base_revision": 1})):
            with self.assertRaises(AppError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "NOT_FOUND")
        self.assertEqual(self.lifecycle(), "ACTIVE")

    # ---- races ----
    def test_acceptance_and_retirement_race_has_one_consistent_winner(self):
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work()
        impact = self.impact()
        holder = psycopg.connect(self.dsn)  # block both until they are queued on the lesson lock
        holder.execute("SELECT 1 FROM lessons WHERE lesson_id=%s FOR UPDATE", (self.lesson,))
        out = {}

        def retire():
            try:
                out["retire"] = self.do_retire(impact=impact, key="race-r")[0]["kind"]
            except AppError as exc:
                out["retire"] = exc.code

        def accept():
            try:
                out["accept"] = self.accept(work_id, goal_view)["kind"]
            except AppError as exc:
                out["accept"] = exc.code

        threads = [threading.Thread(target=retire), threading.Thread(target=accept)]
        for t in threads:
            t.start()
        threads[0].join(0.5)
        holder.rollback()
        holder.close()
        for t in threads:
            t.join(15)
        outcomes = (out["accept"], out["retire"])
        self.assertIn(outcomes, [("WORK_ACCEPT", "APPROVAL_INVALID"), ("INVALID_PHASE", "LESSON_RETIRE"),
                                 ("INVALID_PHASE", "LESSON_RETIRE")], outcomes)
        if out["retire"] == "LESSON_RETIRE":
            with self.store.transaction() as conn:  # nothing was admitted after the retirement
                accepted = conn.execute("SELECT accepted_at FROM works WHERE work_id=%s", (work_id,)).fetchone()
            self.assertIsNone(accepted["accepted_at"])
            self.assertEqual(self.lifecycle(), "DELETED")
        else:
            self.assertEqual(self.lifecycle(), "ACTIVE")

    # ---- A30 ----
    def test_revocation_blocks_at_once_without_waiting_for_the_lesson(self):
        work_id, g, access = self.verified_work()
        self.accept(work_id, g)
        holder = psycopg.connect(self.dsn)  # a retirement holding the lesson lock must not delay a safety fence
        holder.execute("SELECT 1 FROM lessons WHERE lesson_id=%s FOR UPDATE", (self.lesson,))
        done = {}
        thread = threading.Thread(target=lambda: done.update(r=self.retire.revoke(self.owner, access["access_id"], {
            "generation": access["generation"], "request_key": "v1"})))
        thread.start()
        thread.join(5)
        self.assertFalse(thread.is_alive(), "revocation must not wait for the lesson lock")
        holder.rollback()
        holder.close()
        receipt, status = done["r"]
        self.assertEqual((status, receipt["kind"], receipt["generation"]), (200, "ACCESS_REVOKE", access["generation"]))
        self.check("RevokeResult", receipt)
        view = self.auth.status(self.owner, access["access_id"], access["generation"])["current"]
        self.assertEqual((view["access"]["availability"], view["access"]["access_block"], view["access"]["cleanup"]),
                         ("UNUSABLE", "BLOCKED", "PENDING"))
        self.assertEqual(self.exec.dispatch(self.owner, work_id)[0]["reason"], "AUTH_REQUIRED")  # no effect after
        replay, _ = self.retire.revoke(self.owner, access["access_id"], {"generation": access["generation"],
                                                                         "request_key": "v1"})
        self.assertEqual(replay["command_id"], receipt["command_id"])
        with self.assertRaises(AppError) as ctx:
            self.retire.revoke(self.owner, access["access_id"], {"generation": 99, "request_key": "v2"})
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_http_round_trip(self):
        headers = {"X-Mock-Owner": str(self.owner)}
        r = self.client.get(f"/v1/lessons/{self.lesson}/deletion-impact", headers=headers)
        self.assertEqual(r.status_code, 200, r.text)
        self.check("LessonDeletionView", r.json())
        r2 = self.client.post(f"/v1/lessons/{self.lesson}/retirement", headers=headers, json={
            "request_key": "h1", "impact_ref": r.json()["impact_ref"], "approved": True, "base_revision": 1})
        self.assertEqual(r2.status_code, 200, r2.text)
        self.check("LessonRetireResult", r2.json())
        r3 = self.client.get(f"/v1/lessons/{self.lesson}/deletion-impact", headers=headers)
        self.assertEqual(r3.json(), {"lesson_id": self.lesson, "lifecycle": "DELETED"})
        r4 = self.client.get("/v1/commands/LESSON_RETIRE?request_key=h1", headers=headers)
        self.assertEqual(r4.status_code, 200)
        self.check("CommandResult", r4.json())
        bad = self.client.post(f"/v1/lessons/{self.lesson}/retirement", headers=headers, json={
            "request_key": "h2", "impact_ref": "x", "approved": True, "base_revision": 1})
        self.assertEqual((bad.status_code, bad.json()["code"]), (409, "INVALID_PHASE"))
        self.check("Problem", bad.json())
        self.assertEqual(self.client.post(f"/v1/lessons/{self.lesson}/retirement", json={}).status_code, 401)


if __name__ == "__main__":
    unittest.main()
