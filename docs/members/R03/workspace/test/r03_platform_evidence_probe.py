"""R05 증거 표(12/01)의 플랫폼별 사례를 OpenAPI Snapshot 스키마로 판정한다. 독립 검증이며 실제 플랫폼을 호출하지 않는다."""
import json, sys
from jsonschema import Draft202012Validator as V

d = json.load(open("2026-11-30_R03_openapi.json", encoding="utf-8"))
schema = {"components": d["components"], "$ref": "#/components/schemas/Snapshot"}
ACC = {"session_generation": 3, "account_check": "matched", "work_permission": "granted",
       "access_block": "not_blocked", "session_revoke": "not_started"}

def ev(source, linked=True):
    return {"observation_ref": "o-" + source, "account_ref": "A1", "target_id": "T1",
            "attempt_linked": linked, "source": source, "observed_at": "2026-12-01T10:00:00Z"}

def snap(kind, effect, linked=True, source="x", reason=None):
    return {"target_id": "T1", "last_observed_at": None, "effect": effect,
            "observation_refs": ["o-" + source] if linked or effect == "unknown" else [],
            "effect_kind": kind, "unknown_reason": reason,
            "evidence": [ev(source, linked)] if effect != "not_attempted" else [],
            "access": ACC, "fenced": effect == "unknown"}

# (설명, 인스턴스, 합격이어야 하는가)
CASES = [
 ("크몽 접수 알림 연결 → submitted confirmed", snap("submitted", "confirmed", source="kmong_notice"), True),
 ("크몽 승인 전 목록만 → submitted unknown", snap("submitted", "unknown", False, "kmong_list", "evidence_insufficient"), True),
 ("탈잉 이번 접수 이력 → submitted confirmed", snap("submitted", "confirmed", source="taling_history"), True),
 ("숨고 서비스 추가(전후 목록 대조) → added confirmed", snap("added", "confirmed", source="soomgo_list_diff"), True),
 ("숨고 세부 설정 저장 → saved confirmed", snap("saved", "confirmed", source="soomgo_settings"), True),
 ("프람피 분야 추가 → added confirmed", snap("added", "confirmed", source="prompie_field"), True),
 ("프람피 단계 이동만 → saved unknown", snap("saved", "unknown", False, "prompie_step", "evidence_insufficient"), True),
 ("뮬 신규 게시(게시물 ID) → published confirmed", snap("published", "confirmed", source="mule_post"), True),
 ("뮬 최신글 올리기 → refreshed confirmed", snap("refreshed", "confirmed", source="mule_bump"), True),
 ("힙합플레이야 기존 유사 글 → published unknown", snap("published", "unknown", False, "hhp_old", "evidence_insufficient"), True),
 ("크몽 심사 승인 알림 → approved confirmed", snap("approved", "confirmed", source="kmong_review_notice"), True),
 ("탈잉 심사 이력만 보이고 승인 근거 없음 → approved unknown", snap("approved", "unknown", False, "taling_history", "evidence_insufficient"), True),
 ("탈잉 신청 가능 상태 확인 → activated confirmed", snap("activated", "confirmed", source="taling_bookable"), True),
 ("탈잉 일정 등록 → added confirmed", snap("added", "confirmed", source="taling_schedule"), True),
 ("연결 안 된 증거로 confirmed(거부돼야 함)", snap("published", "confirmed", False, "hhp_old"), False),
 ("정의되지 않은 효과 종류(거부돼야 함)", snap("deleted", "confirmed", source="x"), False),
]
def goal_verdict(effects):
    """R03 rule (12/02): a goal is confirmed only when every requested effect is confirmed.
    Any requested effect proven absent after an attempt makes it failed; nothing attempted is not_reached;
    anything else (missing evidence, response lost) stays unknown and is never promoted."""
    states = list(effects.values())
    if all(state == "confirmed" for state in states):
        return "confirmed"
    if all(state == "not_attempted" for state in states):
        return "not_reached"
    if any(state == "none_confirmed" for state in states):
        return "failed"
    return "unknown"

ROLLUPS = [
 ("크몽 접수·승인·공개 모두 확인 → 목표 확인됨", {"submitted": "confirmed", "approved": "confirmed", "published": "confirmed"}, "confirmed"),
 ("크몽 접수만 확인, 승인은 근거 부족 → 목표 불명(완료 아님)", {"submitted": "confirmed", "approved": "unknown"}, "unknown"),
 ("숨고 추가만 확인, 설정 저장은 불명 → 전체 완료 아님", {"added": "confirmed", "saved": "unknown"}, "unknown"),
 ("프람피 분야 추가 확인, 승인 항목 저장은 미발생 입증 → 실패", {"added": "confirmed", "saved": "none_confirmed"}, "failed"),
 ("탈잉 접수 후 신청 가능 여부 미확인 → 불명", {"submitted": "confirmed", "activated": "unknown"}, "unknown"),
 ("아무 효과도 시도하지 않음 → 미도달", {"submitted": "not_attempted", "approved": "not_attempted"}, "not_reached"),
]
bad = 0
for name, effects, expected in ROLLUPS:
    good = goal_verdict(effects) == expected
    bad += not good
    print("PASS" if good else "FAIL", name)
for name, inst, ok in CASES:
    errs = list(V(schema).iter_errors(inst))
    good = (not errs) == ok
    bad += not good
    print("PASS" if good else "FAIL", name)
sys.exit(1 if bad else 0)
