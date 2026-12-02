"""Stage 7 results, partial effects, applied values, history and recovery on PostgreSQL (MOCK I5 evaluator).
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import json
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import AppError  # noqa: E402
from test_http import StubCoordinator  # noqa: E402
from test_exec import ExecTests as _E  # noqa: E402
from test_accept import goal  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult, derive_verdict  # noqa: E402

from starlette.testclient import TestClient  # noqa: E402


class Evaluator:
    """Builds a proposal from the stored effects; tests choose the per-effect verdicts."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.verdicts, self.applied, self.override, self.read = None, None, None, None
        self.calls = []

    def evaluate(self, request):
        self.calls.append(request)
        if self.override is not None:
            return self.override
        state = request["state"]
        if "read_execution" in state:
            return {"verdict": "CONFIRMED", "read": self.read or {"attempt": "ATTEMPTED", "outcome": "RETURNED"}}
        verdicts = self.verdicts or ["CONFIRMED"] * len(state["effects"])
        effects = [{"effect_id": e["effect_id"], "verdict": v,
                    "proof_refs": [] if v in ("UNKNOWN", "DISPUTED") else [str(uuid4())],
                    "reason_code": "NO_OBSERVATION" if v in ("UNKNOWN", "DISPUTED") else None}
                   for e, v in zip(state["effects"], verdicts)]
        proposal = {"verdict": derive_verdict(verdicts), "effects": effects}
        if self.applied:
            proposal["applied"] = [{**a, "effect_id": effects[a.pop("effect_index", 0)]["effect_id"]}
                                   for a in (dict(x) for x in self.applied)]
        return proposal


def fact(key="obs.title", value="Piano", anchor=None):
    return {"path": "/title", "field_key": key, "verdict": "PRESENT", "value": value,
            "anchor_ref": anchor or str(uuid4()),
            "source": {"kind": "MOCK", "environment": "MOCK", "revision": "m1"}}


class ResultTests(unittest.TestCase):
    key, work, open, exact, verified_work, accept, state, check = (
        _E.key, _E.work, _E.open, _E.exact, _E.verified_work, _E.accept, _E.state, _E.check)
    setUp = _E.setUp

    @classmethod
    def setUpClass(cls):
        _E.setUpClass.__func__(cls)
        cls.evaluator = Evaluator()
        cls.result = PgResult(cls.store, cls.evaluator)
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=cls.lessons, works_v03=cls.works,
                         result_v03=cls.result)
        cls.client = TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def run_work(self, g=None):
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work(g)
        self.accept(work_id, goal_view)
        self.exec.dispatch(self.owner, work_id)
        return work_id, goal_view["item"]["goal_id"]

    def target(self, scope="LESSON_EXCLUSIVE"):
        target_id = uuid4()
        with self.store.transaction() as conn:
            conn.execute(
                "INSERT INTO external_targets(target_id,owner_id,external_account_id,kind,identity_namespace,"
                "native_object_key,management_scope,lesson_id,binding_token,identity_evidence_id) "
                "VALUES (%s,%s,%s,'PRODUCT','ns',%s,%s,%s,%s,%s)",
                (target_id, self.owner, self.account, str(target_id), scope,
                 self.lesson if scope == "LESSON_EXCLUSIVE" else None, uuid4(), uuid4()))
        return str(target_id)

    def view(self, work_id):
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        return view["goals"][0]

    # ---- verdicts ----
    def test_confirmed_result_and_summary(self):
        work_id, goal_id = self.run_work()
        out = self.result.judge(self.owner, work_id)
        self.assertEqual((out[0]["status"], out[0]["verdict"]), ("JUDGED", "CONFIRMED"))
        g = self.view(work_id)
        self.assertEqual((g["item"]["phase"], g["item"]["result"], g["effects"][0]["attempt"]),
                         ("ENDED", "CONFIRMED", "ATTEMPTED"))
        self.assertEqual(g["effects"][0]["assessment"]["verdict"], "CONFIRMED")
        self.assertEqual(self.result.judge(self.owner, work_id), [])  # a definitive result is final
        summary = self.result.work_summary(self.owner, self.lesson)
        self.check("GoalSummary", summary)
        self.assertEqual((summary["accepted_count"], summary["terminal_count"], summary["all_accepted_terminal"],
                          summary["verdict_counts"]["confirmed"]), (1, 1, True, 1))
        self.assertEqual(summary["environment"], "MOCK")

    def test_failed_and_not_reached(self):
        work_id, _ = self.run_work()
        self.evaluator.verdicts = ["PROVEN_ABSENT"]
        self.result.judge(self.owner, work_id)
        self.assertEqual(self.view(work_id)["item"]["result"], "FAILED")
        # NOT_REACHED needs a positive "not attempted" record from the executor, not just a missing report
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work()
        self.accept(work_id, goal_view)
        self.executor.execute = lambda r: {"attempted": False, "outcome": "NOT_REACHED"}
        self.addCleanup(lambda: self.executor.__dict__.pop("execute", None))
        self.exec.dispatch(self.owner, work_id)
        self.evaluator.verdicts = ["NOT_ATTEMPTED"]
        self.result.judge(self.owner, work_id)
        self.assertEqual(self.view(work_id)["item"]["result"], "NOT_REACHED")

    def test_not_reached_rejected_without_a_non_attempt_record(self):
        self.executor.fail = True
        work_id, _ = self.run_work()  # executor error: attempt stays UNKNOWN
        self.evaluator.verdicts = ["NOT_ATTEMPTED"]
        with self.assertRaises(AppError) as ctx:
            self.result.judge(self.owner, work_id)
        self.assertEqual(ctx.exception.code, "RUNTIME_ERROR")
        self.assertEqual(self.state(work_id)[next(iter(self.state(work_id)))]["phase"], "VERIFYING")

    def test_partial_effects_keep_confirmed_values_and_fail_the_goal(self):
        work_id, goal_id = self.run_work()
        with self.store.transaction() as conn:  # a goal with two planned effects
            state = self.state(work_id)
            first = state[goal_id]["effects"][0]
            state[goal_id]["effects"].append({**first, "effect_id": str(uuid4())})
            conn.execute("UPDATE works SET current_state=%s WHERE work_id=%s",
                         (__import__("psycopg").types.json.Jsonb(state), work_id))
        target = self.target()
        self.evaluator.verdicts = ["CONFIRMED", "PROVEN_ABSENT"]
        self.evaluator.applied = [{"effect_index": 0, "target_id": target, "facts": [fact()]}]
        out = self.result.judge(self.owner, work_id)
        self.assertEqual(out[0]["verdict"], "FAILED")
        g = self.view(work_id)
        self.assertEqual([e["result"] for e in g["effects"]], ["CONFIRMED", "FAILED"])
        applied = self.result.applied(self.owner, self.lesson)
        self.assertEqual(applied["targets"][0]["facts"][0]["value"], "Piano")  # the confirmed part is kept
        self.assertEqual(self.result.work_summary(self.owner, self.lesson)["accepted_count"], 1)  # not extra goals

    def test_contradictory_proposals_are_rejected_and_nothing_is_written(self):
        work_id, goal_id = self.run_work()
        before = self.state(work_id)[goal_id]
        effect_id = before["effects"][0]["effect_id"]
        bad = [
            {"verdict": "CONFIRMED", "effects": [{"effect_id": effect_id, "verdict": "PROVEN_ABSENT",
                                                  "proof_refs": [str(uuid4())]}]},
            {"verdict": "CONFIRMED", "effects": [{"effect_id": effect_id, "verdict": "CONFIRMED",
                                                  "proof_refs": []}]},
            {"verdict": "UNKNOWN", "effects": [{"effect_id": effect_id, "verdict": "UNKNOWN", "proof_refs": []}]},
            {"verdict": "CONFIRMED", "effects": []},
            {"verdict": "CONFIRMED", "effects": [{"effect_id": str(uuid4()), "verdict": "CONFIRMED",
                                                  "proof_refs": [str(uuid4())]}]},
        ]
        for proposal in bad:
            self.evaluator.override = proposal
            with self.assertRaises(AppError) as ctx:
                self.result.judge(self.owner, work_id)
            self.assertEqual(ctx.exception.code, "RUNTIME_ERROR")
        self.assertEqual(self.state(work_id)[goal_id], before)

    # ---- unknown, recovery, no re-execution ----
    def test_unknown_blocks_rerun_and_allows_unknown_only_rejudgment(self):
        self.executor.fail = True
        work_id, goal_id = self.run_work()
        self.evaluator.verdicts = ["UNKNOWN"]
        self.result.judge(self.owner, work_id)
        g = self.view(work_id)
        self.assertEqual((g["item"]["result"], g["effects"][0]["attempt"]), ("UNKNOWN", "UNKNOWN"))
        ended = self.state(work_id)[goal_id]["ended_at"]
        calls = len(self.executor.calls)
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])  # never executed again automatically
        self.assertEqual(len(self.executor.calls), calls)
        self.assertEqual(self.result.judge(self.owner, work_id), [])  # ordinary judge ignores ENDED goals
        summary = self.result.work_summary(self.owner, self.lesson)
        self.assertEqual((summary["verdict_counts"]["unknown"], summary["all_accepted_terminal"]), (1, True))
        self.evaluator.verdicts = ["CONFIRMED"]
        self.result.rejudge(self.owner, work_id, goal_id)
        self.assertEqual(self.state(work_id)[goal_id]["ended_at"], ended)
        self.assertEqual(self.view(work_id)["item"]["result"], "CONFIRMED")
        with self.assertRaises(AppError) as ctx:  # a definitive result is never rejudged
            self.result.rejudge(self.owner, work_id, goal_id)
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        kinds = [(i["record_kind"], i.get("judgment")) for i in self.result.history(
            self.owner, work_id, {"goal_id": goal_id})["items"] if i["record_kind"] == "JUDGMENT"]
        self.assertEqual(kinds, [("JUDGMENT", {"verdict": "CONFIRMED", "prior_verdict": "UNKNOWN"}),
                                 ("JUDGMENT", {"verdict": "UNKNOWN"})])  # prior judgment is appended, not erased

    def test_interrupted_claim_becomes_unknown_and_is_not_rerun(self):
        self.evaluator.reset()
        work_id, goal_view, _ = self.verified_work()
        self.accept(work_id, goal_view)
        goal_id = goal_view["item"]["goal_id"]
        claim = self.exec._claim(self.owner, work_id, goal_id)  # the worker dies right after claiming
        self.assertEqual(claim["status"], "CLAIMED")
        self.assertEqual(self.result.recover_interrupted(self.owner, work_id), [])  # too fresh to judge
        with self.store.transaction() as conn:
            state = self.state(work_id)
            state[goal_id]["claimed_at"] = "2020-01-01T00:00:00Z"
            conn.execute("UPDATE works SET current_state=%s WHERE work_id=%s",
                         (__import__("psycopg").types.json.Jsonb(state), work_id))
        self.assertEqual(self.result.recover_interrupted(self.owner, work_id), [goal_id])
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])
        self.assertEqual(self.executor.calls, [])
        self.evaluator.verdicts = ["UNKNOWN"]
        self.result.judge(self.owner, work_id)
        self.assertEqual(self.view(work_id)["item"]["result"], "UNKNOWN")

    # ---- applied values (OG-D3) ----
    def test_applied_values_are_kept_per_target_and_per_field(self):
        work_id, _ = self.run_work()
        t1, t2 = self.target(), self.target()
        anchor = str(uuid4())
        self.evaluator.applied = [{"target_id": t1, "facts": [fact("obs.title", "Piano", anchor),
                                                              fact("obs.native_id", "n-1")]}]
        self.result.judge(self.owner, work_id)
        first = self.result.applied(self.owner, self.lesson)
        self.check("AppliedProjectionV09", first)
        by_target = {t["target_id"]: t for t in first["targets"]}
        self.assertEqual({f["field_key"] for f in by_target[t1]["facts"]}, {"obs.title", "obs.native_id"})
        self.assertEqual(by_target[t2]["facts"], [])  # a bound product with no confirmed facts is still listed
        second_work, _ = self.run_work()
        self.evaluator.applied = [{"target_id": t2, "facts": [fact("obs.title", "Guitar")]}]
        self.result.judge(self.owner, second_work)
        third_work, _ = self.run_work()
        self.evaluator.applied = [{"target_id": t1, "facts": [fact("obs.title", "Piano v2")]}]
        self.result.judge(self.owner, third_work)
        final = {t["target_id"]: {f["field_key"]: f for f in t["facts"]}
                 for t in self.result.applied(self.owner, self.lesson)["targets"]}
        self.assertEqual(final[t1]["obs.title"]["value"], "Piano v2")
        self.assertEqual(final[t1]["obs.native_id"]["value"], "n-1")  # the other field is untouched
        self.assertEqual(final[t2]["obs.title"]["value"], "Guitar")  # the other product is untouched

    def test_applied_rejects_foreign_targets_and_unconfirmed_effects(self):
        work_id, _ = self.run_work()
        other_account, foreign = uuid4(), uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                         "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                         "VALUES (%s,%s,'PL02','MOCK','ns',%s,'LINKED',%s)",
                         (other_account, self.owner, str(other_account), uuid4()))
            conn.execute("INSERT INTO external_targets(target_id,owner_id,external_account_id,kind,"
                         "identity_namespace,native_object_key,management_scope,lesson_id,binding_token,"
                         "identity_evidence_id) VALUES (%s,%s,%s,'PRODUCT','ns','x','LESSON_EXCLUSIVE',%s,%s,%s)",
                         (foreign, self.owner, other_account, self.lesson, uuid4(), uuid4()))
        self.evaluator.applied = [{"target_id": str(foreign), "facts": [fact()]}]
        with self.assertRaises(AppError) as ctx:
            self.result.judge(self.owner, work_id)
        self.assertEqual(ctx.exception.code, "ACCOUNT_MISMATCH")
        self.evaluator.applied = [{"target_id": str(uuid4()), "facts": [fact()]}]
        with self.assertRaises(AppError):
            self.result.judge(self.owner, work_id)
        self.assertEqual(self.result.applied(self.owner, self.lesson)["has_applied"], False)

    def test_retired_lesson_keeps_results_but_gets_no_applied_copy(self):
        work_id, _ = self.run_work()
        target = self.target()
        with self.store.transaction() as conn:
            conn.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        self.evaluator.applied = [{"target_id": target, "facts": [fact()]}]
        out = self.result.judge(self.owner, work_id)
        self.assertEqual((out[0]["verdict"], out[0]["applied_skipped"]), ("CONFIRMED", "LESSON_NOT_ACTIVE"))
        with self.assertRaises(AppError) as ctx:
            self.result.applied(self.owner, self.lesson)
        self.assertEqual(ctx.exception.code, "NOT_FOUND")
        summary = self.result.work_summary(self.owner, self.lesson)  # retained results stay readable
        self.assertEqual(summary["verdict_counts"]["confirmed"], 1)
        self.assertGreaterEqual(len(self.result.history(self.owner, work_id)["items"]), 3)

    # ---- reads ----
    def test_summary_counts_running_unaccepted_and_pages(self):
        done, _ = self.run_work()
        self.result.judge(self.owner, done)
        running, _ = self.run_work()  # dispatched, not judged: still running
        plain, _ = self.work()  # an unaccepted goal is never an outcome
        summary = self.result.work_summary(self.owner, self.lesson)
        self.check("GoalSummary", summary)
        self.assertEqual((summary["accepted_count"], summary["running_count"], summary["terminal_count"],
                          summary["not_accepted_count"], summary["all_accepted_terminal"]), (2, 1, 1, 1, False))
        page = self.result.work_summary(self.owner, self.lesson, {"limit": 1})
        rest = self.result.work_summary(self.owner, self.lesson, {"limit": 1, "cursor": page["next_cursor"]})
        self.assertEqual(len(page["items"]) + len(rest["items"]), 2)
        self.assertEqual(page["scope_ref"], rest["scope_ref"])
        empty = self.result.work_summary(self.owner, str(self.empty_lesson()))
        self.assertEqual((empty["accepted_count"], empty["all_accepted_terminal"]), (0, False))

    def empty_lesson(self):
        lesson = uuid4()
        self.lessons.commit_latest(self.owner, str(lesson), {"mode": "CREATE", "request_key": "e" + str(lesson),
                                                             "content": {"schema_version": "v2", "common": {},
                                                                         "overrides": {}}})
        return lesson

    def test_history_is_typed_ordered_scoped_and_paged(self):
        work_id, goal_id = self.run_work()
        self.result.judge(self.owner, work_id)
        history = self.result.history(self.owner, work_id)
        self.check("HistoryView", history)
        kinds = [i["record_kind"] for i in history["items"]]
        self.assertEqual(sorted(kinds), ["ACCEPTANCE", "ATTEMPT", "ATTEMPT", "JUDGMENT"])
        self.assertEqual(history["coverage"], "RETAINED_ONLY")
        text = json.dumps(history)
        self.assertNotIn("claim_id", text)
        page = self.result.history(self.owner, work_id, {"limit": 2})
        rest = self.result.history(self.owner, work_id, {"limit": 2, "cursor": page["next_cursor"]})
        ids = [i["record_id"] for i in page["items"] + rest["items"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 4)
        with self.assertRaises(AppError):  # a cursor never crosses scopes
            self.result.history(self.owner, work_id, {"limit": 2, "cursor": page["next_cursor"],
                                                      "goal_id": goal_id})
        with self.assertRaises(AppError):
            self.result.history(self.owner, work_id, {"effect_id": str(uuid4())})

    def test_isolation_between_owners(self):
        work_id, _ = self.run_work()
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        for call in (lambda: self.result.history(other, work_id), lambda: self.result.work_summary(
                other, self.lesson), lambda: self.result.applied(other, self.lesson),
                lambda: self.result.judge(other, work_id)):
            with self.assertRaises(AppError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_http_reads_match_schema(self):
        headers = {"X-Mock-Owner": str(self.owner)}
        work_id, _ = self.run_work()
        self.evaluator.applied = [{"target_id": self.target(), "facts": [fact()]}]
        self.result.judge(self.owner, work_id)
        r = self.client.get(f"/v1/lessons/{self.lesson}/work-summary?limit=5", headers=headers)
        self.assertEqual(r.status_code, 200, r.text)
        self.check("GoalSummary", r.json())
        r = self.client.get(f"/v1/lessons/{self.lesson}/applied", headers=headers)
        self.assertEqual(r.status_code, 200, r.text)
        self.check("AppliedProjectionV09", r.json())
        r = self.client.get(f"/v1/works/{work_id}/history?limit=10", headers=headers)
        self.assertEqual(r.status_code, 200, r.text)
        self.check("HistoryView", r.json())
        bad = self.client.get(f"/v1/works/{work_id}/history?effect_id={uuid4()}", headers=headers)
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.client.get(f"/v1/works/{work_id}/history").status_code, 401)


if __name__ == "__main__":
    unittest.main()
