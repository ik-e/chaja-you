"""I2 실패 JSON → 같은 범위 관측 → M09/M08E 복구·보류 합성 시험.

R05 전송, R03 관측, 저장 응답은 테스트 데이터다. 전이 원장의 라우팅을 재사용한다.
실행: python -I -X utf8 TASK-072_v0.8-r05-feedback-handoff-tests-20261218.py
"""
from dataclasses import dataclass, replace
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import sys
import unittest


HERE = Path(__file__).resolve().parent
LEDGER_TEST = HERE / "TASK-072_v0.8-save-restore-transition-tests-20261218.py"
spec = spec_from_file_location("task072_transitions", LEDGER_TEST)
transitions = module_from_spec(spec)
sys.modules[spec.name] = transitions
spec.loader.exec_module(transitions)


def example_payload():
    contract = (HERE / "TASK-072_R03-module-contract-summary-20261218.md").read_text(encoding="utf-8")
    section = contract.split("### 2.4 ", 1)[1].split("\n## 3.", 1)[0]
    return re.search(r"```json\n(.*?)\n```", section, re.S).group(1)


@dataclass(frozen=True)
class Scope:
    page_url: str
    operation: str
    action: str
    target_ref: str
    role: str
    region: str
    active_tab: str | None
    open_dialog: str | None


def requested_scope(feedback):
    step, scope = feedback["failed_step"], feedback["observation_scope"]
    return Scope(step["page_url"], step["operation"], step["action_type"], scope["target_ref"],
                 scope["role"], scope["region"], scope.get("active_tab"), scope.get("open_dialog"))


@dataclass(frozen=True)
class Observation:
    scope: Scope
    previous_row: int
    matches: int
    behavior_verified: bool | None
    evidence_refs: tuple[str, ...]
    complete: bool = True


class ReadOnlyAdapter:
    def __init__(self, observed):
        self.observed = observed
        self.reads = []

    def read(self, scope, previous_row):
        self.reads.append((scope, previous_row))
        return self.observed


@dataclass
class Result:
    outcome: str
    run: transitions.Run | None = None


def handoff(raw_feedback, active, previous_row, adapter):
    """논리 I2 경계 시뮬레이션. 요청 형식의 전체 API 검증은 여기서 다루지 않는다."""
    try:
        feedback = json.loads(raw_feedback)
        scope = requested_scope(feedback)
        applied = feedback["applied_reference"]
        send_phase = feedback["send_phase"]
        required = (
            feedback["feedback_id"], feedback["platform_key"], feedback["expected"],
            feedback["observed"], feedback["observed_at"], feedback["evidence_refs"],
        )
        # 탭과 모달은 존재할 때만 동일성 비교에 사용한다.
        has_scope = all((scope.page_url, scope.operation, scope.action, scope.target_ref,
                         scope.role, scope.region, feedback["failed_step"]["item_locator"]))
        if not all(required) or not has_scope:
            raise ValueError("실패 또는 관측 범위 근거 누락")
    except (KeyError, TypeError, ValueError):
        run = transitions.execute("M09", {"M09": ["MISSING_SCOPE_OR_EVIDENCE"]})
        return Result(run.final, run)

    if send_phase in ("SENT", "UNKNOWN"):
        return Result("READBACK_ONLY")
    if send_phase != "NOT_SENT" or not feedback.get("send_evidence_refs"):
        return Result("HOLD_SEND_EVIDENCE")

    version = applied.get("reference_version") if isinstance(applied, dict) else None
    active_reference = active["applied_reference"]
    if (type(version) is not int or version < 1
            or feedback["platform_key"] != active["platform_key"]):
        run = transitions.execute("M09", {"M09": ["MISSING_SCOPE_OR_EVIDENCE"]})
        return Result(run.final, run)
    if version < active_reference["reference_version"]:
        run = transitions.execute("M09", {"M09": ["OLD_VERSION"]})
        return Result(run.final, run)
    if applied != active_reference:
        run = transitions.execute("M09", {"M09": ["MISSING_SCOPE_OR_EVIDENCE"]})
        return Result(run.final, run)

    observed = adapter.read(scope, previous_row)
    if (not observed or observed.scope != scope or observed.previous_row != previous_row
            or not observed.complete or not observed.evidence_refs
            or (observed.matches == 1 and observed.behavior_verified is None)):
        run = transitions.execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["UNKNOWN"]})
    elif observed.matches == 1 and observed.behavior_verified:
        run = transitions.execute("M09", {
            "M09": ["CURRENT_MAX"], "M08E": ["PREV_USABLE"],
            "M08D": ["RESTORED"], "M08C": ["CONFIRMED"],
        })
    else:
        run = transitions.execute("M09", {
            "M09": ["CURRENT_MAX"], "M08E": ["PREV_FAILED"],
            "MI": ["INCIDENT_RECORDED"], "SCOPED_RUN": ["NO_CHANGE"],
        })
    return Result(run.final, run)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.raw_feedback = example_payload()
        self.feedback = json.loads(self.raw_feedback)
        self.active = {
            "platform_key": self.feedback["platform_key"],
            "applied_reference": self.feedback["applied_reference"].copy(),
        }
        self.scope = requested_scope(self.feedback)
        self.previous_row = 73
        self.observed = Observation(self.scope, self.previous_row, 1, True, ("r03-evidence-1",))

    def run_handoff(self, observed):
        adapter = ReadOnlyAdapter(observed)
        result = handoff(self.raw_feedback, self.active, self.previous_row, adapter)
        return result, adapter.reads

    def assert_observed_hold(self, observed):
        result, reads = self.run_handoff(observed)
        self.assertEqual(reads, [(self.scope, self.previous_row)])
        self.assertEqual(result.outcome, "PREVIOUS_UNKNOWN")
        self.assertEqual(result.run.edges, ["MV-20", "MV-26"])
        self.assertEqual((result.run.writes, result.run.notices), (0, []))

    def test_H01_same_scope_evidence_routes_to_restore(self):
        result, reads = self.run_handoff(self.observed)
        self.assertEqual(reads, [(self.scope, self.previous_row)])
        self.assertEqual(result.outcome, "RESTORED")
        self.assertEqual(result.run.edges, ["MV-20", "MV-24", "MV-27", "MV-17"])
        self.assertEqual((result.run.writes, result.run.notices), (1, ["RESTORE"]))

    def test_H02_unreproducible_screen_or_partial_observation_holds(self):
        for observed in (None, replace(self.observed, complete=False)):
            with self.subTest(observed=observed):
                self.assert_observed_hold(observed)

    def test_H03_scope_mismatch_holds(self):
        for change in ({"target_ref": "other-target"}, {"role": "BUYER"}, {"region": "other-form"},
                       {"active_tab": "other-tab"}, {"open_dialog": "unexpected-dialog"},
                       {"page_url": "https://example.invalid/other"}, {"operation": "DELETE"}):
            with self.subTest(change=change):
                self.assert_observed_hold(replace(self.observed, scope=replace(self.scope, **change)))

    def test_H04_locator_match_without_behavior_evidence_holds(self):
        self.assert_observed_hold(replace(self.observed, behavior_verified=None))
        self.assert_observed_hold(replace(self.observed, evidence_refs=()))

    def test_H05_evidence_for_different_restore_source_holds(self):
        self.assert_observed_hold(replace(self.observed, previous_row=72))

    def test_H06_confirmed_previous_rule_failure_keeps_scope_stopped(self):
        for change in ({"matches": 0}, {"matches": 2}, {"behavior_verified": False}):
            with self.subTest(change=change):
                result, reads = self.run_handoff(replace(self.observed, **change))
                self.assertEqual(reads, [(self.scope, self.previous_row)])
                self.assertEqual(result.outcome, "INCIDENT_REMAINS_OPEN")
                self.assertEqual(result.run.edges, ["MV-20", "MV-25", "MV-31", "MV-34"])
                self.assertTrue(result.run.incident_open)
                self.assertEqual((result.run.writes, result.run.notices), (0, []))

    def test_H07_old_version_gets_record_only_and_no_observation(self):
        self.active["applied_reference"]["reference_version"] += 1
        result, reads = self.run_handoff(self.observed)
        self.assertEqual(reads, [])
        self.assertEqual(result.outcome, "OLD_VERSION_RECORDED")
        self.assertEqual(result.run.writes, 0)

    def test_H08_missing_evidence_or_inconsistent_reference_is_rejected(self):
        for updates in (
            {"evidence_refs": []},
            {"platform_key": "https://other.invalid"},
            {"applied_reference": {
                **self.active["applied_reference"], "reference_digest": "sha256:" + "0" * 64
            }},
        ):
            with self.subTest(updates=updates):
                self.raw_feedback = json.dumps({**self.feedback, **updates}, ensure_ascii=False)
                result, reads = self.run_handoff(self.observed)
                self.assertEqual(reads, [])
                self.assertEqual(result.outcome, "FEEDBACK_INVALID")
                self.assertEqual(result.run.writes, 0)

    def test_H09_sent_or_unknown_returns_readback_only(self):
        for send_phase in ("SENT", "UNKNOWN"):
            with self.subTest(send_phase=send_phase):
                self.raw_feedback = json.dumps({**self.feedback, "send_phase": send_phase})
                result, reads = self.run_handoff(self.observed)
                self.assertEqual((result.outcome, reads, result.run), ("READBACK_ONLY", [], None))

    def test_H10_missing_not_sent_evidence_holds(self):
        self.raw_feedback = json.dumps({**self.feedback, "send_evidence_refs": []})
        result, reads = self.run_handoff(self.observed)
        self.assertEqual((result.outcome, reads, result.run), ("HOLD_SEND_EVIDENCE", [], None))


if __name__ == "__main__":
    unittest.main(verbosity=2)
