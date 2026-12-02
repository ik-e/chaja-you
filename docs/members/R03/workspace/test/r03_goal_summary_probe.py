"""수락 목표 0개와 일부 수락 사례의 묶음 요약을 계산하고 OpenAPI LessonRegistrationSummary로 판정하는 독립 모형.
실행기 호출 횟수는 모형의 대역으로 센다. 제품 코드·실제 플랫폼은 호출하지 않는다."""
import json
from jsonschema import Draft202012Validator as V

d = json.load(open("2026-11-30_R03_openapi.json", encoding="utf-8"))
SCHEMA = {"components": d["components"], "$ref": "#/components/schemas/LessonRegistrationSummary"}
TERMINAL = ("done", "stopped")


def item(rid, accepted, job_state=None, verdict=None, hold=None, field=None):
    return {"registration_id": rid, "lesson_revision": 4, "platform": "kmong", "object_kind": "service_listing",
            "acceptance_state": "accepted" if accepted else "not_accepted",
            "hold_reason_code": hold, "job_state": job_state, "goal_verdict": verdict,
            "last_observed_at": None, "can_check_observation": False, "hold_reason_field": field}


def summarize(items):
    acc = [i for i in items if i["acceptance_state"] == "accepted"]
    term = [i for i in acc if i["job_state"] in TERMINAL]
    counts = {"confirmed": 0, "unknown": 0, "not_reached": 0, "failed": 0}
    for i in term:
        counts[i["goal_verdict"]] += 1  # 종료된 수락 목표만 센다.
    return {"accepted_count": len(acc),
            "running_count": sum(1 for i in acc if i["job_state"] in ("active", "stopping")),
            "terminal_count": len(term),
            "not_accepted_count": len(items) - len(acc),
            "all_accepted_terminal": len(acc) >= 1 and len(term) == len(acc),
            "verdict_counts": counts}


def doc(items, summary=None):
    return {"lesson_id": "L1", "latest_revision": 4, "summary": summary or summarize(items), "items": items}


def invariants(body):
    s, items = body["summary"], body["items"]
    acc = [i for i in items if i["acceptance_state"] == "accepted"]
    ok = s["accepted_count"] == len(acc) and s["not_accepted_count"] == len(items) - len(acc)
    ok &= s["all_accepted_terminal"] == (len(acc) >= 1 and s["terminal_count"] == len(acc))
    ok &= sum(s["verdict_counts"].values()) == s["terminal_count"]
    for verdict in ("confirmed", "unknown", "not_reached", "failed"):  # 판정별 수가 종료된 수락 목표의 실제 판정과 같아야 한다.
        ok &= s["verdict_counts"][verdict] == sum(1 for i in acc if i["job_state"] in TERMINAL and i["goal_verdict"] == verdict)
    ok &= all(i["job_state"] is None and i["goal_verdict"] is None for i in items if i["acceptance_state"] == "not_accepted")
    ok &= all(i["hold_reason_code"] for i in items if i["acceptance_state"] == "not_accepted")
    return ok


def check(name, body, expect_valid=True):
    schema_ok = not list(V(SCHEMA).iter_errors(body))
    good = (schema_ok and invariants(body)) == expect_valid
    print("PASS" if good else "FAIL", name)
    return good


def executor_calls(items):
    """실행기는 수락된 목표에만 호출된다."""
    return sum(1 for i in items if i["acceptance_state"] == "accepted" and i["job_state"] is not None)


ok = True
# 1) A·B 모두 입력 보완 중: 수락 0개
items = [item("A", False, hold="missing", field="/packages/0/period"),
         item("B", False, hold="missing", field="/packages/1/minutes")]
b = doc(items)
ok &= check("1 수락 0개: 준비 중, 종료 표시 없음", b)
s = b["summary"]
assert (s["accepted_count"], s["terminal_count"], s["all_accepted_terminal"], s["not_accepted_count"]) == (0, 0, False, 2)
assert executor_calls(items) == 0 and all(i["hold_reason_field"] for i in items)

# 2) A만 수락·실행 중, B는 가격 단위 누락으로 보류: 아직 종료 전
items = [item("A", True, "active", None), item("B", False, hold="missing", field="/packages/0/period")]
b = doc(items); ok &= check("2 A 실행 중·B 보류: 종료 전", b)
assert b["summary"]["all_accepted_terminal"] is False and b["summary"]["running_count"] == 1

# 3) A 종료·확인, B 보류: 수락 1개 종료. B는 어떤 판정 수에도 들어가지 않고 실행 0회
items = [item("A", True, "done", "confirmed"), item("B", False, hold="missing", field="/packages/0/period")]
b = doc(items); ok &= check("3 A만 수락·종료, B 보류", b)
s = b["summary"]
assert (s["accepted_count"], s["terminal_count"], s["all_accepted_terminal"]) == (1, 1, True)
assert s["verdict_counts"] == {"confirmed": 1, "unknown": 0, "not_reached": 0, "failed": 0} and s["not_accepted_count"] == 1
assert executor_calls(items) == 1

# 4) A 종료·불명, B 보류: 종료지만 성공 표시 아님
items = [item("A", True, "stopped", "unknown"), item("B", False, hold="missing", field="/packages/0/period")]
b = doc(items); ok &= check("4 A 종료·불명, B 보류", b)
assert b["summary"]["verdict_counts"]["unknown"] == 1 and b["summary"]["verdict_counts"]["confirmed"] == 0

# 5) 둘 다 수락, 하나만 종료: 묶음은 종료 아님
items = [item("A", True, "done", "confirmed"), item("B", True, "active", None)]
b = doc(items); ok &= check("5 둘 다 수락·하나만 종료", b)
assert b["summary"]["all_accepted_terminal"] is False

# 5-1) 시도했고 미달성이 입증된 목표는 failed로 따로 센다(불명·미도달과 합치지 않는다)
items = [item("A", True, "stopped", "failed"), item("B", True, "stopped", "unknown"), item("C", True, "stopped", "not_reached")]
b = doc(items); ok &= check("5-1 failed·unknown·not_reached 분리 집계", b)
assert b["summary"]["verdict_counts"] == {"confirmed": 0, "unknown": 1, "not_reached": 1, "failed": 1}
assert b["summary"]["all_accepted_terminal"] is True

# 거부돼야 하는 요약
bad = doc([item("A", False, hold="missing", field="/x")], summarize([item("A", True, "done", "confirmed")]))
ok &= check("6 수락 0개인데 종료·성공으로 표시(거부)", bad, expect_valid=False)
bad = doc([item("A", True, "done", "confirmed"), item("B", False, hold="missing", field="/x")])
bad["summary"]["verdict_counts"]["not_reached"] = 1
ok &= check("7 보류 목표를 판정 수에 포함(거부)", bad, expect_valid=False)
bad = doc([item("A", False, "active", None, hold="missing", field="/x")])
ok &= check("8 미수락 목표에 실행 상태(거부)", bad, expect_valid=False)
bad = doc([item("A", True, "stopped", "failed")])
bad["summary"]["verdict_counts"]["failed"] = 0
bad["summary"]["verdict_counts"]["unknown"] = 1
ok &= check("9 failed를 unknown으로 집계(거부)", bad, expect_valid=False)
raise SystemExit(0 if ok else 1)
