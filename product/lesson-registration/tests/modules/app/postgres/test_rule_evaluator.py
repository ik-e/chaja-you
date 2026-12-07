"""R03's observation-based result judgement and identity-only target establishment, on PostgreSQL.
The observation (R05's read-only port) is a controllable fake here. Needs: --group app, psycopg[binary]==3.2.10,
jsonschema."""
import copy
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import AppError  # noqa: E402
from test_exec import ExecTests as _E  # noqa: E402
from test_accept import goal  # noqa: E402
from lesson_registration.app.rule_evaluator import RuleEvaluator  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult  # noqa: E402

import psycopg  # noqa: E402

SOURCE = {"kind": "MOCK", "environment": "MOCK", "revision": "t1"}


def observation(key="prod-1", title="합성 상품", submission="SUBMITTED", evidence=True, native=True, extra=None):
    facts = [{"field_key": "obs.submission", "path": "/submission", "verdict": "PRESENT", "value": submission},
             {"field_key": "obs.title", "path": "/title", "verdict": "PRESENT", "value": title},
             {"field_key": "obs.native_id", "path": "/native_id", "verdict": "PRESENT", "value": key}]
    facts += extra or []
    return {"query_outcome": "RETURNED",
            "native_target": {"kind": "PRODUCT", "native_object_key": key} if native else None,
            "facts": [{**f, "anchor_ref": str(uuid4()), "source": SOURCE} for f in facts],
            "evidence_refs": [str(uuid4())] if evidence else []}


class Observer:
    def __init__(self):
        self.calls, self.reply = [], None

    def observe(self, request):
        self.calls.append(request)
        reply = self.reply() if callable(self.reply) else self.reply
        if isinstance(reply, Exception):
            raise reply
        return reply if reply is not None else observation()


class RuleEvaluatorTests(unittest.TestCase):
    key, work, open, exact, verified_work, accept, state, check = (
        _E.key, _E.work, _E.open, _E.exact, _E.verified_work, _E.accept, _E.state, _E.check)
    setUp = _E.setUp

    @classmethod
    def setUpClass(cls):
        _E.setUpClass.__func__(cls)
        cls.observer = Observer()
        cls.result = PgResult(cls.store, RuleEvaluator(cls.observer))

    def run_work(self, g=None, read=False):
        self.observer.calls.clear()
        self.observer.reply = None
        work_id, goal_view, _ = self.verified_work(g)
        self.accept(work_id, goal_view, read=read)
        self.exec.dispatch(self.owner, work_id)
        return work_id, goal_view["item"]["goal_id"]

    def goal_view(self, work_id):
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        return view["goals"][0]

    def targets(self):
        with self.store.transaction() as conn:
            return conn.execute("SELECT * FROM external_targets WHERE owner_id=%s ORDER BY native_object_key",
                                (self.owner,)).fetchall()

    def assert_unknown(self, reason, verdict="UNKNOWN"):
        work_id, _ = self.run_work()
        self.observer.reply = self.pending_reply
        out = self.result.judge(self.owner, work_id)
        g = self.goal_view(work_id)
        self.assertEqual((out[0]["verdict"], g["item"]["result"]), ("UNKNOWN", "UNKNOWN"))
        assessment = g["effects"][0]["assessment"]
        self.assertEqual((assessment["verdict"], assessment["reason_code"]), (verdict, reason))
        self.assertEqual(self.targets(), [])  # an unconfirmed goal establishes nothing and applies nothing
        self.assertFalse(self.result.applied(self.owner, self.lesson)["has_applied"])
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])  # and is never sent again
        return work_id

    # ---- confirmed ----
    def test_a_confirmed_submission_names_the_product_and_records_its_facts(self):
        work_id, goal_id = self.run_work()
        self.observer.reply = observation(key="prod-1", title="합성 상품")
        out = self.result.judge(self.owner, work_id)
        self.assertEqual(out[0]["verdict"], "CONFIRMED")
        g = self.goal_view(work_id)
        self.assertEqual((g["item"]["result"], g["effects"][0]["assessment"]["verdict"]), ("CONFIRMED", "CONFIRMED"))
        self.assertTrue(g["effects"][0]["assessment"]["proof_refs"])  # the observation's own evidence
        self.assertEqual(self.observer.calls[0]["expected"], {"prepared_values": None})
        access = self.observer.calls[0]["access"]  # the observation reads with the login the goal ran with
        self.assertEqual(set(access), {"access_id", "generation"})
        with self.store.transaction() as conn:
            row = conn.execute("SELECT current_state FROM works WHERE work_id=%s", (work_id,)).fetchone()
        self.assertEqual(row["current_state"][goal_id]["access"], access)
        (target,) = self.targets()
        self.assertEqual((target["kind"], target["native_object_key"], target["management_scope"],
                          str(target["lesson_id"]), str(target["external_account_id"])),
                         ("PRODUCT", "prod-1", "LESSON_EXCLUSIVE", self.lesson, str(self.account)))
        applied = self.result.applied(self.owner, self.lesson)
        self.check("AppliedProjectionV09", applied)
        self.assertEqual({f["field_key"]: f["value"] for f in applied["targets"][0]["facts"]},
                         {"obs.submission": "SUBMITTED", "obs.title": "합성 상품", "obs.native_id": "prod-1"})
        self.assertEqual(applied["targets"][0]["target_id"], str(target["target_id"]))

    def test_the_same_product_seen_again_is_reused_and_only_changed_fields_move(self):
        first, _ = self.run_work()
        self.observer.reply = observation(key="prod-1", title="처음 제목")
        self.result.judge(self.owner, first)
        second, _ = self.run_work()
        self.observer.reply = observation(key="prod-1", title="바뀐 제목", extra=[
            {"field_key": "obs.review", "path": "/review", "verdict": "PRESENT", "value": "PENDING"}])
        self.result.judge(self.owner, second)
        self.assertEqual(len(self.targets()), 1)  # one product, one binding
        facts = {f["field_key"]: f["value"] for f in self.result.applied(self.owner, self.lesson)["targets"][0]["facts"]}
        self.assertEqual(facts["obs.title"], "바뀐 제목")
        self.assertEqual(facts["obs.review"], "PENDING")  # review is a separate fact from the submission
        self.assertEqual(facts["obs.submission"], "SUBMITTED")

    def test_a_different_product_gets_its_own_target(self):
        first, _ = self.run_work()
        self.observer.reply = observation(key="prod-A")
        self.result.judge(self.owner, first)
        second, _ = self.run_work()
        self.observer.reply = observation(key="prod-B")
        self.result.judge(self.owner, second)
        self.assertEqual([t["native_object_key"] for t in self.targets()], ["prod-A", "prod-B"])

    # ---- never a guess ----
    def test_no_observation_is_unknown_not_failure(self):
        for reply, reason in ((RuntimeError("down"), "OBSERVATION_UNAVAILABLE"),
                              ({"query_outcome": "BLOCKED"}, "OBSERVATION_UNAVAILABLE"),
                              ({"query_outcome": "ERROR"}, "OBSERVATION_UNAVAILABLE"),
                              (None and 0, None)):
            if reason is None:
                continue
            self.pending_reply = reply
            self.assert_unknown(reason)

    def test_one_reading_without_the_submission_does_not_prove_it_never_happened(self):
        for reply in (observation(submission="NOT_SUBMITTED"),
                      {**observation(), "facts": [f for f in observation()["facts"]
                                                  if f["field_key"] != "obs.submission"]}):
            self.pending_reply = reply
            self.assert_unknown("NOT_OBSERVED")

    def test_missing_evidence_or_unnamed_product_stays_unknown(self):
        self.pending_reply = observation(evidence=False)
        self.assert_unknown("EVIDENCE_INSUFFICIENT")
        self.pending_reply = observation(native=False)
        self.assert_unknown("TARGET_NOT_IDENTIFIED")
        bad = observation()
        bad["facts"] = [{**f, "anchor_ref": "not-a-uuid"} for f in bad["facts"]]
        self.pending_reply = bad
        self.assert_unknown("EVIDENCE_INSUFFICIENT")

    def test_disputed_values_and_withdrawn_submissions_are_not_decided(self):
        work_id, goal_id = self.run_work()
        with self.store.transaction() as conn:  # what the instructor approved
            row = conn.execute("SELECT accepted_inputs FROM works WHERE work_id=%s", (work_id,)).fetchone()
            frozen = copy.deepcopy(row["accepted_inputs"])
            frozen[goal_id]["prepared_values"] = {"title": "승인한 제목"}
            conn.execute("UPDATE works SET accepted_inputs=%s WHERE work_id=%s",
                         (psycopg.types.json.Jsonb(frozen), work_id))
        self.observer.reply = observation(title="다른 제목")
        self.result.judge(self.owner, work_id)
        g = self.goal_view(work_id)
        self.assertEqual((g["item"]["result"], g["effects"][0]["assessment"]["verdict"],
                          g["effects"][0]["assessment"]["reason_code"]), ("UNKNOWN", "DISPUTED", "VALUE_MISMATCH"))
        self.assertEqual(self.targets(), [])
        self.pending_reply = observation(submission="WITHDRAWN")
        self.assert_unknown("SUBMISSION_STATE_DISPUTED", "DISPUTED")

    def test_unknown_can_be_settled_later_by_a_new_independent_observation(self):
        self.pending_reply = observation(submission="NOT_SUBMITTED")
        work_id = self.assert_unknown("NOT_OBSERVED")
        self.observer.reply = observation(key="late-1")
        out = self.result.rejudge(self.owner, work_id, self.goal_view(work_id)["item"]["goal_id"])
        self.assertEqual(out[0]["verdict"], "CONFIRMED")
        self.assertEqual([t["native_object_key"] for t in self.targets()], ["late-1"])
        self.assertTrue(self.result.applied(self.owner, self.lesson)["has_applied"])

    # ---- not sent / reads ----
    def test_a_goal_that_was_never_sent_is_not_reached_without_looking(self):
        self.executor.execute = lambda request: {"attempted": False, "outcome": "NOT_REACHED"}
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        work_id, goal_id = self.run_work()
        out = self.result.judge(self.owner, work_id)
        self.assertEqual(out[0]["verdict"], "NOT_REACHED")
        self.assertEqual(self.observer.calls, [])  # nothing to observe: it was never sent
        history = self.result.history(self.owner, work_id, {"goal_id": goal_id})["items"]
        attempts = {i["record_id"] for i in history if i["record_kind"] == "ATTEMPT"}
        judgment = next(i for i in history if i["record_kind"] == "JUDGMENT")
        self.assertTrue(attempts and set(judgment["evidence_refs"]) <= attempts)  # the executor's own record
        self.assertEqual(self.targets(), [])

    # ---- an explicit refusal: the platform said no, and its cause is shown ----
    def refused(self, reason="VALIDATION_FAILED"):
        self.executor.execute = lambda request: {"attempted": True, "outcome": "ERROR", "reason_code": reason}
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))

    def test_a_goal_stopped_before_sending_is_not_reached_and_says_why(self):
        self.executor.execute = lambda request: {"attempted": False, "outcome": "NOT_REACHED",
                                                  "reason_code": "VALIDATION_FAILED"}
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        work_id, goal_id = self.run_work()
        out = self.result.judge(self.owner, work_id)
        self.assertEqual(out[0]["verdict"], "NOT_REACHED")
        history = self.result.history(self.owner, work_id, {"goal_id": goal_id})
        self.check("HistoryView", history)
        judgment = next(i for i in history["items"] if i["record_kind"] == "JUDGMENT")
        self.assertEqual(judgment["reason_code"], "VALIDATION_FAILED")

    def test_an_explicit_refusal_with_an_independent_no_receipt_reading_is_a_proven_failure(self):
        self.refused()
        work_id, goal_id = self.run_work()
        self.observer.reply = observation(submission="NOT_SUBMITTED", native=False)
        out = self.result.judge(self.owner, work_id)
        g = self.goal_view(work_id)
        self.assertEqual((out[0]["verdict"], g["item"]["result"]), ("FAILED", "FAILED"))
        assessment = g["effects"][0]["assessment"]
        self.assertEqual((assessment["verdict"], assessment["reason_code"]), ("PROVEN_ABSENT", "VALIDATION_FAILED"))
        self.assertTrue(assessment["proof_refs"])
        self.assertEqual(self.targets(), [])  # a failed goal establishes and applies nothing
        self.assertFalse(self.result.applied(self.owner, self.lesson)["has_applied"])
        history = self.result.history(self.owner, work_id, {"goal_id": goal_id})
        self.check("HistoryView", history)
        judgment = next(i for i in history["items"] if i["record_kind"] == "JUDGMENT")
        self.assertEqual((judgment["judgment"]["verdict"], judgment["reason_code"]), ("FAILED", "VALIDATION_FAILED"))
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])  # and nothing is sent again

    def test_an_explicit_refusal_alone_never_proves_failure(self):
        self.refused()
        for reply in (None, Exception("unreachable"), observation(submission="NOT_SUBMITTED", evidence=False)):
            work_id, _ = self.run_work()
            self.observer.reply = reply if reply is not None else {"query_outcome": "UNKNOWN"}
            self.result.judge(self.owner, work_id)
            self.assertEqual(self.goal_view(work_id)["item"]["result"], "UNKNOWN")

    def test_a_refusal_and_a_receipt_together_are_never_confirmed(self):
        self.refused("DUPLICATE_RISK")
        work_id, _ = self.run_work()
        self.observer.reply = observation()  # a receipt exists although the platform said no to this attempt
        self.result.judge(self.owner, work_id)
        g = self.goal_view(work_id)
        self.assertEqual(g["item"]["result"], "UNKNOWN")
        self.assertEqual(g["effects"][0]["assessment"]["reason_code"], "REFUSAL_BUT_RECEIPT_SEEN")
        self.assertEqual(self.targets(), [])

    def test_an_executor_reason_must_be_a_short_code(self):
        for bad in ("lowercase", "has space", "X" * 80, "", 5, {"a": 1}, "저장된 값 노출"):
            self.executor.execute = lambda request, r=bad: {"attempted": True, "outcome": "ERROR", "reason_code": r}
            self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
            work_id, _ = self.run_work()
            with self.store.transaction() as conn:
                state = conn.execute("SELECT current_state FROM works WHERE work_id=%s", (work_id,)).fetchone()["current_state"]
            self.assertNotIn("reason_code", next(iter(state.values()))["report"], bad)

    def test_a_read_is_judged_from_its_own_query_record(self):
        self.runtime.result = {**self.runtime.result, "permission": "NOT_APPLICABLE"}
        self.addCleanup(lambda: self.runtime.result.update(permission="GRANTED"))
        read = {**goal("soomgo.read", "PL02", "READ"), "external_account_id": str(self.account)}
        work_id, _ = self.run_work(read, read=True)
        self.assertEqual(self.result.judge(self.owner, work_id)[0]["verdict"], "CONFIRMED")
        self.assertEqual(self.observer.calls, [])
        self.assertEqual(self.targets(), [])

    # ---- the product already belongs elsewhere ----
    def test_a_product_bound_to_another_lesson_is_never_rebound(self):
        other = str(uuid4())
        self.lessons.commit_latest(self.owner, other, {"mode": "CREATE", "request_key": "o1", "content": {
            "schema_version": "v2", "common": {}, "overrides": {}}})
        elsewhere = uuid4()
        with self.store.transaction() as conn:
            conn.execute(
                "INSERT INTO external_targets(target_id,owner_id,external_account_id,kind,identity_namespace,"
                "native_object_key,management_scope,lesson_id,binding_token,identity_evidence_id) "
                "VALUES (%s,%s,%s,'PRODUCT','PL02','taken-1','LESSON_EXCLUSIVE',%s,%s,%s)",
                (elsewhere, self.owner, self.account, other, uuid4(), uuid4()))
        work_id, _ = self.run_work()
        self.observer.reply = observation(key="taken-1")
        out = self.result.judge(self.owner, work_id)
        self.assertEqual((out[0]["verdict"], out[0]["applied_skipped"]), ("CONFIRMED", "TARGET_CONFLICT"))
        self.assertEqual(self.goal_view(work_id)["item"]["result"], "CONFIRMED")  # what happened is still recorded
        self.assertEqual([(str(t["target_id"]), str(t["lesson_id"])) for t in self.targets()],
                         [(str(elsewhere), other)])  # the other lesson keeps its binding, nothing new appears
        self.assertFalse(self.result.applied(self.owner, self.lesson)["has_applied"])

    def test_a_goal_without_an_account_confirms_but_cannot_bind_a_product(self):
        self.observer.calls.clear()
        work_id, goal_view = self.work(goal("soomgo.list", "PL02"))  # no account: nothing to authenticate
        self.accept(work_id, goal_view)
        self.exec.dispatch(self.owner, work_id)
        self.observer.reply = observation(key="no-account-1")
        out = self.result.judge(self.owner, work_id)
        self.assertEqual((out[0]["verdict"], out[0]["applied_skipped"]), ("CONFIRMED", "NO_ACCOUNT"))
        self.assertEqual(self.targets(), [])

    def test_a_retired_lesson_binds_nothing_new(self):
        work_id, _ = self.run_work()
        with self.store.transaction() as conn:
            conn.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        self.observer.reply = observation(key="late-2")
        out = self.result.judge(self.owner, work_id)
        self.assertEqual((out[0]["verdict"], out[0]["applied_skipped"]), ("CONFIRMED", "LESSON_NOT_ACTIVE"))
        self.assertEqual(self.targets(), [])


if __name__ == "__main__":
    unittest.main()
