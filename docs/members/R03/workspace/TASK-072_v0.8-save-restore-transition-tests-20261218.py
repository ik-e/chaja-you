"""TASK-072 v0.8 저장·사용 시점 실패·복구 전이 원장 합성 시험 (R03, 2026-12-18).

대상: TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md 0절(2026-12-18 정책 변경)과 5절.
각 노드의 "관측 결과"는 시나리오가 주는 합성 값이고, 이 파일은 라우팅 규칙(전이 ID, 재시도·저장 한도,
통지, incident 열기·닫기, DB 쓰기 횟수)이 설계대로 동작하는지만 검증한다. 실제 DB·플랫폼·모델 호출은 없다.

실행: python -I TASK-072_v0.8-save-restore-transition-tests-20261218.py
"""
from __future__ import annotations

import unittest
from dataclasses import dataclass, field

STALE_RECOMPARE_LIMIT = 1   # STALE 재비교 1회
SAVE_UNKNOWN_RETRY_LIMIT = 1  # 저장 불명 → 미저장 확인 후 재시도 1회
INCIDENT_SAVE_LIMIT = 1     # 같은 incident·범위에서 R03 저장 1회


@dataclass(frozen=True)
class RecoveryCheck:
    scope: str
    checked_version: int
    current_version: int
    evidence_refs: tuple[str, ...]
    source: str = "NORMAL_PATH"


@dataclass
class Run:
    """한 번의 실행 문맥과 결과."""

    outcomes: dict              # 노드 → 결과 목록(호출될 때마다 앞에서부터 소비)
    context: str = "MONITOR"    # MONITOR / USE_FAILURE / SCOPED / OPERATOR_RESUME
    incident_open: bool = False
    incident_saves: int = 0
    affected_scope: str = "form:item:UPDATE"
    recovery_check: RecoveryCheck | None = None
    path: list = field(default_factory=list)
    edges: list = field(default_factory=list)
    writes: int = 0
    notices: list = field(default_factory=list)
    incident_events: list = field(default_factory=list)
    alerts: list = field(default_factory=list)
    final: str | None = None
    stale_recompare: int = 0
    save_retry: int = 0
    restoring: bool = False

    def take(self, node: str) -> str:
        queue = self.outcomes.get(node)
        if not queue:
            raise AssertionError(f"{node}: 시나리오에 결과가 없음 (path={self.path})")
        return queue.pop(0)


def _stale(run: Run, edge_retry: str, edge_end: str) -> str:
    if run.stale_recompare < STALE_RECOMPARE_LIMIT:
        run.stale_recompare += 1
        run.edges.append(edge_retry)
        return "M04"
    run.edges.append(edge_end)
    run.final = "STALE_BASE"
    return "MR"


def _after_save(run: Run) -> str:
    run.writes += 1
    if run.incident_open:
        run.incident_saves += 1
    return "M08C"


def route(run: Run, node: str) -> str:
    """노드 하나를 처리하고 다음 노드를 돌려준다. 전이 ID는 원장 문서의 MV-xx."""
    r = run.take(node) if node not in ("M04", "MI_STOP") else None

    if node == "M04":  # 새 기준으로 재비교 후 저장 시점 검증부터 다시
        return "M07V"
    if node == "M07V":
        if r == "VALID_FOR_SAVE":
            run.edges.append("MV-01"); return "M07A"
        if r == "INVALID":
            run.edges.append("MV-02"); run.final = "INVALID"; return "MR"
        run.edges.append("MV-03"); run.final = r; return "MR"  # INSUFFICIENT_EVIDENCE / PARTIAL
    if node == "M07A":
        if run.incident_open and run.incident_saves >= INCIDENT_SAVE_LIMIT:
            run.edges.append("MV-30"); run.final = "INCIDENT_SAVE_LIMIT"; run.alerts.append("OPERATOR"); return "MR"
        if r == "FRESH":
            run.edges.append("MV-04"); return "M07B"
        return _stale(run, "MV-05", "MV-06")
    if node == "M07B":
        if r == "SAVED":
            run.edges.append("MV-07"); return _after_save(run)
        if r == "UNIQUE_CONFLICT":
            return _stale(run, "MV-08", "MV-09")
        if r == "SAVE_FAILED":
            run.edges.append("MV-10"); run.final = "SAVE_FAILED"; return "MR"
        run.edges.append("MV-11"); return "M07C"  # SAVE_UNKNOWN
    if node == "M07C":
        if r == "FOUND_SAME_DIGEST":
            run.edges.append("MV-12"); return _after_save(run)
        if r == "FOUND_OTHER_DIGEST":
            return _stale(run, "MV-13", "MV-14")
        if r == "NOT_FOUND" and run.save_retry < SAVE_UNKNOWN_RETRY_LIMIT:
            run.save_retry += 1; run.edges.append("MV-15"); return "M07B"
        run.edges.append("MV-16"); run.final = "SAVE_UNKNOWN"; run.alerts.append("OPERATOR"); return "MR"
    if node == "M08C":
        if r == "CONFIRMED":
            run.edges.append("MV-17")
            run.notices.append("RESTORE" if run.restoring else "UPDATE")
            run.final = "RESTORED" if run.restoring else "NEW_ACTIVE"
            return "MR"
        if r == "SUPERSEDED":
            run.edges.append("MV-18"); run.final = "SUPERSEDED"; return "MR"
        run.edges.append("MV-19"); run.final = "READBACK_MISMATCH"; run.alerts.append("OPERATOR"); return "MR"
    if node == "M09":
        if r == "INCIDENT_OPEN_SAME_SCOPE":
            run.edges.append("MV-23"); run.final = "ATTACHED_TO_INCIDENT"; return "MR"
        if r == "CURRENT_MAX":
            run.edges.append("MV-20"); return "M08E"
        if r == "OLD_VERSION":
            run.edges.append("MV-21"); run.final = "OLD_VERSION_RECORDED"; return "MR"
        run.edges.append("MV-22"); run.final = "FEEDBACK_INVALID"; return "MR"
    if node == "M08E":
        if r == "PREV_USABLE":
            run.edges.append("MV-24"); run.restoring = True; return "M08D"
        if r in ("PREV_FAILED", "NO_PREVIOUS"):
            run.edges.append("MV-25"); return "MI"
        run.edges.append("MV-26"); run.final = "PREVIOUS_UNKNOWN"; run.alerts.append("OPERATOR"); return "MR"
    if node == "M08D":  # 복구 버전 저장(5.1 절차와 같은 저장 규칙)
        if r == "RESTORED":
            run.edges.append("MV-27"); return _after_save(run)
        if r == "ALREADY_RESTORED":
            run.edges.append("MV-28"); run.final = "ALREADY_RESTORED"; return "MR"
        run.edges.append("MV-29"); run.final = "RECOVERY_" + r; run.alerts.append("OPERATOR"); return "MR"
    if node == "MI":
        run.alerts.append("OPERATOR_URGENT")
        if r == "INCIDENT_RECORDED":
            run.edges.append("MV-31"); run.incident_open = True; run.incident_events.append("OPENED")
            return "SCOPED_RUN"
        run.edges.append("MV-32"); run.final = "INCIDENT_RECORD_UNKNOWN"; return "MR"
    if node == "SCOPED_RUN":  # 대상 범위 즉시 관측 run (M01~M04 요약)
        if r == "CHANGED":
            run.edges.append("MV-33"); run.restoring = False; return "M07V"
        check = run.recovery_check
        if (r == "CURRENT_USABLE" and run.incident_open and check is not None
                and check.scope == run.affected_scope
                and check.checked_version == check.current_version
                and check.evidence_refs and check.source == "NORMAL_PATH"):
            run.edges.append("MV-35")
            run.incident_open = False
            run.incident_events.append("CLOSED")
            run.final = "INCIDENT_CLOSED_NO_SAVE"
            return "MR"
        run.edges.append("MV-34")
        run.final = "INCIDENT_REMAINS_OPEN" if run.incident_open else r
        return "MR"  # 변경 없음, 실패, 미확인 또는 종료 근거 불일치
    raise AssertionError(f"알 수 없는 노드 {node}")


def execute(start: str, outcomes: dict, **kw) -> Run:
    run = Run(outcomes={k: list(v) for k, v in outcomes.items()}, **kw)
    node = start
    for _ in range(40):
        run.path.append(node)
        if node == "MR":
            if run.final is None:
                raise AssertionError(f"종료 결과 없음: {run.path}")
            return run
        node = route(run, node)
    raise AssertionError(f"종료되지 않음: {run.path}")


class SaveFlow(unittest.TestCase):
    def test_T01_normal_save(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVED"], "M08C": ["CONFIRMED"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-07", "MV-17"])
        self.assertEqual((r.final, r.writes, r.notices), ("NEW_ACTIVE", 1, ["UPDATE"]))

    def test_T02_invalid_not_saved(self):
        r = execute("M07V", {"M07V": ["INVALID"]})
        self.assertEqual((r.edges, r.final, r.writes), (["MV-02"], "INVALID", 0))

    def test_T03_insufficient_evidence_not_saved(self):
        r = execute("M07V", {"M07V": ["INSUFFICIENT_EVIDENCE"]})
        self.assertEqual((r.edges, r.writes), (["MV-03"], 0))

    def test_T04_lost_race_then_recompare_succeeds(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE", "VALID_FOR_SAVE"], "M07A": ["FRESH", "FRESH"],
                             "M07B": ["UNIQUE_CONFLICT", "SAVED"], "M08C": ["CONFIRMED"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-08", "MV-01", "MV-04", "MV-07", "MV-17"])
        self.assertEqual((r.final, r.writes), ("NEW_ACTIVE", 1))

    def test_T05_lost_race_twice_stops(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE", "VALID_FOR_SAVE"], "M07A": ["STALE", "STALE"]})
        self.assertEqual(r.edges, ["MV-01", "MV-05", "MV-01", "MV-06"])
        self.assertEqual((r.final, r.writes), ("STALE_BASE", 0))

    def test_T06_save_unknown_found_same(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVE_UNKNOWN"],
                             "M07C": ["FOUND_SAME_DIGEST"], "M08C": ["CONFIRMED"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-11", "MV-12", "MV-17"])
        self.assertEqual(r.writes, 1)

    def test_T07_save_unknown_not_found_retry_once(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVE_UNKNOWN", "SAVED"],
                             "M07C": ["NOT_FOUND"], "M08C": ["CONFIRMED"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-11", "MV-15", "MV-07", "MV-17"])
        self.assertEqual(r.writes, 1)

    def test_T08_save_unknown_other_writer(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE", "INSUFFICIENT_EVIDENCE"], "M07A": ["FRESH"],
                             "M07B": ["SAVE_UNKNOWN"], "M07C": ["FOUND_OTHER_DIGEST"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-11", "MV-13", "MV-03"])
        self.assertEqual(r.writes, 0)

    def test_T09_save_unknown_twice_no_blind_rewrite(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVE_UNKNOWN", "SAVE_UNKNOWN"],
                             "M07C": ["NOT_FOUND", "LOOKUP_FAILED"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-11", "MV-15", "MV-11", "MV-16"])
        self.assertEqual((r.final, r.writes, r.alerts), ("SAVE_UNKNOWN", 0, ["OPERATOR"]))

    def test_T10_readback_mismatch_alerts(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVED"], "M08C": ["MISMATCH"]})
        self.assertEqual((r.edges[-1], r.final, r.alerts), ("MV-19", "READBACK_MISMATCH", ["OPERATOR"]))

    def test_T11_superseded_after_save(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVED"], "M08C": ["SUPERSEDED"]})
        self.assertEqual((r.edges[-1], r.final, r.notices), ("MV-18", "SUPERSEDED", []))


class UseTimeFailure(unittest.TestCase):
    def test_T12_previous_usable_restore(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["PREV_USABLE"], "M08D": ["RESTORED"], "M08C": ["CONFIRMED"]},
                    context="USE_FAILURE")
        self.assertEqual(r.edges, ["MV-20", "MV-24", "MV-27", "MV-17"])
        self.assertEqual((r.final, r.writes, r.notices, r.incident_events), ("RESTORED", 1, ["RESTORE"], []))

    def test_T13_both_fail_incident_then_scoped_run_saves_and_keeps_open(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["PREV_FAILED"], "MI": ["INCIDENT_RECORDED"],
                            "SCOPED_RUN": ["CHANGED"], "M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"],
                            "M07B": ["SAVED"], "M08C": ["CONFIRMED"]}, context="USE_FAILURE")
        self.assertEqual(r.edges, ["MV-20", "MV-25", "MV-31", "MV-33", "MV-01", "MV-04", "MV-07", "MV-17"])
        self.assertEqual(r.incident_events, ["OPENED"])
        self.assertTrue(r.incident_open)
        self.assertEqual((r.notices, r.writes), (["UPDATE"], 1))
        self.assertIn("OPERATOR_URGENT", r.alerts)

    def test_T14_first_version_fails_no_previous(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["NO_PREVIOUS"], "MI": ["INCIDENT_RECORDED"],
                            "SCOPED_RUN": ["NO_CHANGE"]}, context="USE_FAILURE")
        self.assertEqual(r.edges, ["MV-20", "MV-25", "MV-31", "MV-34"])
        self.assertTrue(r.incident_open)
        self.assertEqual((r.final, r.writes), ("INCIDENT_REMAINS_OPEN", 0))

    def test_T15_feedback_on_old_version_recorded_only(self):
        r = execute("M09", {"M09": ["OLD_VERSION"]})
        self.assertEqual((r.edges, r.writes), (["MV-21"], 0))

    def test_T16_duplicate_feedback_attaches_to_open_incident(self):
        r = execute("M09", {"M09": ["INCIDENT_OPEN_SAME_SCOPE"]}, incident_open=True)
        self.assertEqual((r.edges, r.final, r.writes), (["MV-23"], "ATTACHED_TO_INCIDENT", 0))

    def test_T17_restore_already_done_by_other(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["PREV_USABLE"], "M08D": ["ALREADY_RESTORED"]})
        self.assertEqual((r.edges, r.writes, r.notices), (["MV-20", "MV-24", "MV-28"], 0, []))

    def test_T18_restore_superseded_stops(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["PREV_USABLE"], "M08D": ["SUPERSEDED"]})
        self.assertEqual((r.edges[-1], r.final, r.writes), ("MV-29", "RECOVERY_SUPERSEDED", 0))

    def test_T19_previous_unknown_holds(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["UNKNOWN"]})
        self.assertEqual((r.edges, r.final, r.incident_events), (["MV-20", "MV-26"], "PREVIOUS_UNKNOWN", []))

    def test_T20_incident_save_limit_blocks_second_save(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"]}, context="SCOPED",
                    incident_open=True, incident_saves=1)
        self.assertEqual((r.edges, r.final, r.writes), (["MV-01", "MV-30"], "INCIDENT_SAVE_LIMIT", 0))
        self.assertTrue(r.incident_open)

    def test_T21_operator_resume_current_usable_closes_incident(self):
        r = execute("SCOPED_RUN", {"SCOPED_RUN": ["CURRENT_USABLE"]}, context="OPERATOR_RESUME",
                    incident_open=True, recovery_check=RecoveryCheck("form:item:UPDATE", 2, 2, ("E1",)))
        self.assertEqual((r.edges, r.incident_events, r.writes), (["MV-35"], ["CLOSED"], 0))
        self.assertFalse(r.incident_open)

    def test_T22_incident_record_failure_still_alerts(self):
        r = execute("M09", {"M09": ["CURRENT_MAX"], "M08E": ["PREV_FAILED"], "MI": ["RECORD_FAILED"]})
        self.assertEqual((r.edges[-1], r.final), ("MV-32", "INCIDENT_RECORD_UNKNOWN"))
        self.assertIn("OPERATOR_URGENT", r.alerts)


    def test_T27_confirmed_restore_keeps_open_incident(self):
        run = execute("M08D", {"M08D": ["RESTORED"], "M08C": ["CONFIRMED"]},
                      restoring=True, incident_open=True)
        self.assertEqual((run.edges, run.notices, run.writes), (["MV-27", "MV-17"], ["RESTORE"], 1))
        self.assertTrue(run.incident_open)
        self.assertFalse(run.incident_events)

    def test_T28_same_scope_current_version_recheck_closes_after_update(self):
        run = execute("SCOPED_RUN", {"SCOPED_RUN": ["CURRENT_USABLE"]}, context="SCOPED",
                      incident_open=True, incident_saves=1,
                      recovery_check=RecoveryCheck("form:item:UPDATE", 3, 3, ("E1",)))
        self.assertEqual((run.edges, run.incident_events, run.writes), (["MV-35"], ["CLOSED"], 0))
        self.assertFalse(run.incident_open)
        self.assertEqual(run.final, "INCIDENT_CLOSED_NO_SAVE")

    def test_T29_unresolved_or_mismatched_recheck_keeps_incident_open(self):
        valid = RecoveryCheck("form:item:UPDATE", 3, 3, ("E1",))
        cases = [
            ("FAILED", valid),
            ("UNVERIFIED", valid),
            ("CURRENT_USABLE", None),
            ("CURRENT_USABLE", RecoveryCheck("other:item:UPDATE", 3, 3, ("E1",))),
            ("CURRENT_USABLE", RecoveryCheck("form:item:UPDATE", 2, 3, ("E1",))),
            ("CURRENT_USABLE", RecoveryCheck("form:item:UPDATE", 3, 3, ())),
            ("CURRENT_USABLE", RecoveryCheck("form:item:UPDATE", 3, 3, ("E1",), "ALTERNATIVE_PATH")),
        ]
        cases.append(("NO_CHANGE", None))
        for outcome, check in cases:
            for start in ("SCOPED_RUN", "MI"):
                with self.subTest(start=start, outcome=outcome, check=check):
                    opened_here = start == "MI"
                    run = execute(start, {"SCOPED_RUN": [outcome], "MI": ["INCIDENT_RECORDED"]},
                                  incident_open=not opened_here, recovery_check=check)
                    self.assertEqual(run.edges, ["MV-31", "MV-34"] if opened_here else ["MV-34"])
                    self.assertEqual(run.incident_events, ["OPENED"] if opened_here else [])
                    self.assertEqual((run.writes, run.notices), (0, []))
                    self.assertTrue(run.incident_open)
                    self.assertEqual(run.final, "INCIDENT_REMAINS_OPEN")


class EdgeCoverage(unittest.TestCase):
    def test_T23_unique_conflict_twice_stops(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE", "VALID_FOR_SAVE"], "M07A": ["FRESH", "FRESH"],
                             "M07B": ["UNIQUE_CONFLICT", "UNIQUE_CONFLICT"]})
        self.assertEqual(r.edges, ["MV-01", "MV-04", "MV-08", "MV-01", "MV-04", "MV-09"])
        self.assertEqual((r.final, r.writes), ("STALE_BASE", 0))

    def test_T24_save_failed_confirmed(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE"], "M07A": ["FRESH"], "M07B": ["SAVE_FAILED"]})
        self.assertEqual((r.edges[-1], r.final, r.writes, r.notices), ("MV-10", "SAVE_FAILED", 0, []))

    def test_T25_other_writer_after_recompare_stops(self):
        r = execute("M07V", {"M07V": ["VALID_FOR_SAVE", "VALID_FOR_SAVE"], "M07A": ["STALE", "FRESH"],
                             "M07B": ["SAVE_UNKNOWN"], "M07C": ["FOUND_OTHER_DIGEST"]})
        self.assertEqual(r.edges, ["MV-01", "MV-05", "MV-01", "MV-04", "MV-11", "MV-14"])
        self.assertEqual((r.final, r.writes), ("STALE_BASE", 0))

    def test_T26_invalid_feedback(self):
        r = execute("M09", {"M09": ["MISSING_SCOPE_OR_EVIDENCE"]})
        self.assertEqual((r.edges, r.final), (["MV-22"], "FEEDBACK_INVALID"))


class Invariants(unittest.TestCase):
    """모든 시나리오에 공통으로 걸리는 불변 조건."""

    def test_scenario_count(self):
        loader = unittest.TestLoader()
        names = [n for c in (SaveFlow, UseTimeFailure, EdgeCoverage) for n in loader.getTestCaseNames(c)]
        self.assertEqual(len(names), 29)

    def test_every_edge_id_is_in_ledger(self):
        ledger = {f"MV-{i:02d}" for i in range(1, 36)}
        seen = set()
        for cls in (SaveFlow, UseTimeFailure, EdgeCoverage):
            for name in unittest.TestLoader().getTestCaseNames(cls):
                case = cls(name)
                original = execute

                def spy(*a, **k):
                    run = original(*a, **k)
                    seen.update(run.edges)
                    self.assertLessEqual(run.writes, 1, f"{name}: DB 쓰기 1회 초과")
                    return run

                globals()["execute"] = spy
                try:
                    getattr(case, name)()
                finally:
                    globals()["execute"] = original
        self.assertTrue(seen <= ledger, seen - ledger)
        self.assertEqual(ledger - seen, set(), f"시험되지 않은 전이: {sorted(ledger - seen)}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
