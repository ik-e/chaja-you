"""R03-side decisions taken for the R05 (IF-06) and R02 (IF-03/04/07) agreements, on PostgreSQL:
cleanup reporting, the pre-send permit check, ending held goals, and the deterministic lock order.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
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
from test_result import Evaluator  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult  # noqa: E402
from lesson_registration.app.store.pg_retire import PgRetire  # noqa: E402

import psycopg  # noqa: E402


class AgreementTests(unittest.TestCase):
    key, work, open, exact, verified_work, accept, state, check = (
        _E.key, _E.work, _E.open, _E.exact, _E.verified_work, _E.accept, _E.state, _E.check)
    setUp = _E.setUp

    @classmethod
    def setUpClass(cls):
        _E.setUpClass.__func__(cls)
        cls.evaluator = Evaluator()
        cls.result = PgResult(cls.store, cls.evaluator)
        cls.retire = PgRetire(cls.store, cls.auth)

    def accepted(self, permission="GRANTED", g=None):
        self.runtime.result = {**self.runtime.result, "permission": permission}
        self.addCleanup(lambda: self.runtime.result.update(permission="GRANTED"))
        self.evaluator.reset()
        work_id, goal_view, access = self.verified_work(g)
        self.accept(work_id, goal_view)
        return work_id, goal_view["item"]["goal_id"], access

    def status(self, access):
        view = self.auth.status(self.owner, access["access_id"], access["generation"])
        self.check("AuthResponse", view)
        return view["current"]["access"]

    # ---- cleanup reporting (R05) ----
    def test_cleanup_report_never_reopens_a_blocked_access(self):
        work_id, goal_id, access = self.accepted()
        self.auth.revoke(self.owner, access["access_id"])
        args = (self.owner, access["access_id"], access["generation"])
        failed = self.auth.record_cleanup(*args, "FAILED")
        self.check("AuthResponse", {"action": "STATUS", "current": failed})
        self.assertEqual((failed["access"]["cleanup"], failed["access"]["cleanup_issue"],
                          failed["access"]["availability"]), ("PENDING", "FAILED", "UNUSABLE"))
        self.assertEqual(self.exec.dispatch(self.owner, work_id)[0]["reason"], "AUTH_REQUIRED")
        unknown = self.auth.record_cleanup(*args, "UNKNOWN")
        self.assertEqual(unknown["access"]["cleanup_issue"], "UNKNOWN")
        pending = self.auth.record_cleanup(*args, "PENDING")
        self.assertNotIn("cleanup_issue", pending["access"])
        proof = str(uuid4())
        done = self.auth.record_cleanup(*args, "DISPOSED", proof)
        self.assertEqual((done["access"]["cleanup"], done["access"]["availability"], done["access"]["access_block"]),
                         ("DISPOSED", "UNUSABLE", "BLOCKED"))
        self.check("AuthResponse", {"action": "STATUS", "current": done})
        self.assertEqual(self.auth.record_cleanup(*args, "DISPOSED", proof)["access"]["cleanup"], "DISPOSED")
        for outcome, evidence in (("PENDING", None), ("FAILED", None), ("DISPOSED", str(uuid4()))):
            with self.assertRaises(AppError) as ctx:  # disposal is final
                self.auth.record_cleanup(*args, outcome, evidence)
            self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        self.assertEqual(self.executor.calls, [])

    def test_cleanup_report_validation_and_scope(self):
        work_id, goal_id, access = self.accepted()
        args = (self.owner, access["access_id"], access["generation"])
        with self.assertRaises(AppError) as ctx:  # an access that is still usable has no cleanup to report
            self.auth.record_cleanup(*args, "PENDING")
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        self.auth.revoke(self.owner, access["access_id"])
        for outcome, evidence in (("DISPOSED", None), ("FAILED", str(uuid4())), ("DONE", None)):
            with self.assertRaises(AppError) as ctx:
                self.auth.record_cleanup(*args, outcome, evidence)
            self.assertEqual(ctx.exception.code, "INVALID_REQUEST")
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        with self.assertRaises(AppError) as ctx:
            self.auth.record_cleanup(other, access["access_id"], access["generation"], "FAILED")
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    # ---- closing a screen is not a revocation (R05) ----
    def test_closing_the_screen_does_not_stop_accepted_work_but_revoking_does(self):
        work_id, goal_id, access = self.accepted()
        for _ in range(2):  # the screen-close request, even repeated, is refused for an accepted goal
            with self.assertRaises(AppError) as ctx:
                self.exact("CLOSE", access)
            self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        self.assertEqual(self.status(access)["availability"], "USABLE")  # nothing changed
        self.executor.gate = threading.Event()
        self.addCleanup(lambda: setattr(self.executor, "gate", None))
        worker = threading.Thread(target=lambda: self.exec.dispatch(self.owner, work_id))
        worker.start()
        for _ in range(100):
            if self.executor.calls:
                break
            threading.Event().wait(0.05)
        # while it runs the instructor is away: the state is readable whenever they come back
        mid = self.works.get_work(self.owner, work_id)["goals"][0]
        self.assertEqual((mid["item"]["phase"], mid["effects"][0]["attempt"]), ("EXECUTING", "UNKNOWN"))
        self.assertEqual(self.result.work_summary(self.owner, self.lesson)["running_count"], 1)
        self.executor.gate.set()
        worker.join(10)
        self.assertEqual(self.works.get_work(self.owner, work_id)["goals"][0]["item"]["phase"], "VERIFYING")

    def test_unaccepted_authentication_can_still_be_closed(self):
        work_id, g, access = self.verified_work()  # authenticated, not accepted: this is the pre-start case
        closed, _ = self.exact("CLOSE", access)
        self.assertEqual(closed["current"]["state"], "CLOSED")

    def test_revocation_stops_further_goals_but_not_the_one_already_sent(self):
        second = {**__import__("test_accept").goal("soomgo.list", "PL02"), "external_account_id": str(self.account)}
        self.runtime.result = {**self.runtime.result}
        self.evaluator.reset()
        work_id, first, access = self.verified_work()
        other_id, other_goal, other_access = self.verified_work(second)
        self.accept(work_id, first)
        self.accept(other_id, other_goal)
        started = threading.Event()
        release = threading.Event()

        def slow(request):
            started.set()
            release.wait(10)
            return {"attempted": True, "outcome": "RETURNED"}

        self.executor.execute = slow
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        worker = threading.Thread(target=lambda: self.exec.dispatch(self.owner, work_id))
        worker.start()
        started.wait(5)
        self.retire.revoke(self.owner, access["access_id"], {"generation": access["generation"],
                                                            "request_key": "rv"})  # revoke the first access mid-run
        release.set()
        worker.join(10)
        self.assertEqual(self.works.get_work(self.owner, work_id)["goals"][0]["effects"][0]["attempt"], "ATTEMPTED")
        self.assertEqual(self.works.get_work(self.owner, work_id)["goals"][0]["item"]["result"], "UNDETERMINED")
        self.executor.__dict__.pop("execute", None)
        self.executor.calls.clear()
        # the revoked access starts nothing new, while another goal with its own access still runs
        self.assertEqual(self.exec.dispatch(self.owner, other_id)[0]["status"], "EXECUTED")
        held_work, held_goal, held_access = self.verified_work()
        self.accept(held_work, held_goal)
        self.retire.revoke(self.owner, held_access["access_id"], {"generation": held_access["generation"],
                                                                  "request_key": "rv2"})
        self.assertEqual(self.exec.dispatch(self.owner, held_work)[0]["reason"], "AUTH_REQUIRED")

    # ---- pre-send permit check (R05) ----
    def test_permit_check_before_sending(self):
        work_id, goal_id, access = self.accepted()
        seen = {}

        def sends_after_check(request):
            seen["check"] = request["permit_check"]()  # R05 asks right before egress
            return {"attempted": True, "outcome": "RETURNED"}

        self.executor.execute = sends_after_check
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        out = self.exec.dispatch(self.owner, work_id)
        self.assertEqual(out[0]["outcome"], "RETURNED")
        self.assertEqual(seen["check"]["permitted"], True)

    def test_access_revoked_after_the_claim_but_before_sending_is_not_reached(self):
        work_id, goal_id, access = self.accepted()

        def revoked_then_checked(request):
            self.auth.revoke(self.owner, access["access_id"])  # the instructor revokes after the claim
            try:
                request["permit_check"]()
            except AppError as exc:  # R05 refuses to send: nothing crossed
                return {"attempted": False, "outcome": "NOT_REACHED", "reason": exc.code}
            return {"attempted": True, "outcome": "RETURNED"}

        self.executor.execute = revoked_then_checked
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        self.assertEqual(self.exec.dispatch(self.owner, work_id)[0]["outcome"], "NOT_REACHED")
        effect = self.state(work_id)[goal_id]["effects"][0]
        self.assertEqual(effect["attempt"], "NOT_ATTEMPTED")  # a positive record that nothing was sent
        self.evaluator.verdicts = ["NOT_ATTEMPTED"]
        self.assertEqual(self.result.judge(self.owner, work_id)[0]["verdict"], "NOT_REACHED")
        self.assertEqual(self.works.get_work(self.owner, work_id)["goals"][0]["item"]["result"], "NOT_REACHED")

    def test_permit_check_rejects_unusable_or_unpermitted_access(self):
        work_id, goal_id, access = self.accepted()
        self.assertTrue(self.auth.verify_permit(self.owner, access["access_id"], access["generation"],
                                                effect=True)["permitted"])
        self.auth.revoke(self.owner, access["access_id"])
        with self.assertRaises(AppError) as ctx:
            self.auth.verify_permit(self.owner, access["access_id"], access["generation"], effect=True)
        self.assertEqual(ctx.exception.code, "AUTH_REQUIRED")
        unpermitted = self.accepted(permission="UNVERIFIED")[2]
        with self.assertRaises(AppError) as ctx:
            self.auth.verify_permit(self.owner, unpermitted["access_id"], unpermitted["generation"], effect=True)
        self.assertEqual(ctx.exception.code, "PERMISSION_DENIED")
        with self.assertRaises(AppError) as ctx:
            self.auth.verify_permit(self.owner, str(uuid4()), 1, effect=True)
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    # ---- ending a held goal (direct submission) ----
    def test_held_goal_ends_as_not_reached_when_the_instructor_submits_directly(self):
        work_id, goal_id, access = self.accepted(permission="UNVERIFIED")
        self.assertEqual(self.exec.dispatch(self.owner, work_id)[0]["reason"], "PERMISSION_DENIED")
        self.assertEqual(self.executor.calls, [])
        out = self.result.end_held(self.owner, work_id, goal_id, "DIRECT_SUBMISSION_CHOSEN")
        self.assertEqual((out["status"], out["verdict"]), ("ENDED", "NOT_REACHED"))
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        goal = view["goals"][0]
        self.assertEqual((goal["item"]["phase"], goal["item"]["result"], goal["effects"][0]["attempt"],
                          goal["effects"][0]["assessment"]["verdict"]), ("ENDED", "NOT_REACHED", "NOT_ATTEMPTED",
                                                                         "NOT_ATTEMPTED"))
        history = self.result.history(self.owner, work_id)
        self.check("HistoryView", history)
        kinds = {i["record_kind"]: i for i in history["items"]}
        action, judgment = kinds["ACTION"], kinds["JUDGMENT"]
        self.assertEqual(judgment["judgment"], {"verdict": "NOT_REACHED"})
        self.assertEqual(judgment["reason_code"], "DIRECT_SUBMISSION_CHOSEN")
        self.assertEqual(judgment["evidence_refs"], [action["record_id"]])  # the recorded choice is the proof
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])
        with self.assertRaises(AppError) as ctx:  # an ended goal never ends twice
            self.result.end_held(self.owner, work_id, goal_id, "USER_GAVE_UP")
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        summary = self.result.work_summary(self.owner, self.lesson)
        self.assertEqual((summary["verdict_counts"]["not_reached"], summary["all_accepted_terminal"]), (1, True))

    def test_a_claimed_goal_can_never_be_ended_as_not_reached(self):
        work_id, goal_id, access = self.accepted()
        self.exec.dispatch(self.owner, work_id)  # claimed and sent
        with self.assertRaises(AppError) as ctx:
            self.result.end_held(self.owner, work_id, goal_id, "USER_GAVE_UP")
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        with self.assertRaises(AppError) as ctx:
            self.result.end_held(self.owner, work_id, goal_id, "BECAUSE")
        self.assertEqual(ctx.exception.code, "INVALID_REQUEST")
        with self.assertRaises(AppError) as ctx:
            self.result.end_held(self.owner, work_id, str(uuid4()), "USER_GAVE_UP")
        self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_ending_the_last_held_goal_settles_a_retiring_lesson(self):
        work_id, goal_id, access = self.accepted(permission="UNVERIFIED")
        impact = self.retire.deletion_impact(self.owner, self.lesson)
        self.retire.retire(self.owner, self.lesson, {"request_key": "r1", "impact_ref": impact["impact_ref"],
                                                     "approved": True, "base_revision": 1})
        self.assertEqual(self.retire.deletion_impact(self.owner, self.lesson)["lifecycle"], "DELETING")
        self.result.end_held(self.owner, work_id, goal_id, "USER_GAVE_UP")
        self.assertEqual(self.retire.deletion_impact(self.owner, self.lesson), {"lesson_id": self.lesson,
                                                                                "lifecycle": "DELETED"})
        history = self.result.history(self.owner, work_id, {"goal_id": goal_id})
        self.check("HistoryView", history)
        judgment, = [item for item in history["items"] if item["record_kind"] == "JUDGMENT"]
        self.assertEqual(judgment["reason_code"], "USER_GAVE_UP")

    def test_interrupted_claim_error_record_matches_the_history_schema(self):
        work_id, goal_id, access = self.accepted()
        self.assertEqual(self.exec._claim(self.owner, work_id, goal_id)["status"], "CLAIMED")
        with self.store.transaction() as conn:
            state = self.state(work_id)
            state[goal_id]["claimed_at"] = "2020-01-01T00:00:00Z"
            conn.execute("UPDATE works SET current_state=%s WHERE work_id=%s",
                         (psycopg.types.json.Jsonb(state), work_id))
        self.assertEqual(self.result.recover_interrupted(self.owner, work_id), [goal_id])
        self.check("HistoryView", self.result.history(self.owner, work_id))

    # ---- deterministic lock order (R02) ----
    def test_opposite_order_requests_do_not_deadlock(self):
        """Many writers touching the same lesson, its works and an access through different routes finish."""
        work_id, goal_id, access = self.accepted()
        errors, done = [], []

        def run(call):
            try:
                call()
                done.append(1)
            except AppError as exc:
                done.append(exc.code)
            except Exception as exc:  # a deadlock would surface here as a database error
                errors.append(repr(exc))

        calls = [lambda: self.retire.revoke(self.owner, access["access_id"], {"generation": access["generation"],
                                                                              "request_key": "d1"}),
                 lambda: self.exec.dispatch(self.owner, work_id),
                 lambda: self.retire.deletion_impact(self.owner, self.lesson),
                 lambda: self.lessons.save_draft(self.owner, self.lesson, {
                     "mode": "UPDATE", "base_revision": 1, "draft_generation": 0, "edit_id": None,
                     "save_token": "dd", "trigger": "EXPLICIT", "content": {"schema_version": "v2",
                                                                            "common": {}, "overrides": {}}}),
                 lambda: self.result.judge(self.owner, work_id),
                 lambda: self.auth.authenticate(self.owner, {"action": "STATUS", "access_id": access["access_id"],
                                                             "generation": access["generation"]})]
        threads = [threading.Thread(target=run, args=(c,)) for c in calls * 3]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertFalse(any(t.is_alive() for t in threads), "a request hung")
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
