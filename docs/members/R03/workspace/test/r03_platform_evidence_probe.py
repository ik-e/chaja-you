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
 ("연결 안 된 증거로 confirmed(거부돼야 함)", snap("published", "confirmed", False, "hhp_old"), False),
 ("정의되지 않은 효과 종류(거부돼야 함)", snap("deleted", "confirmed", source="x"), False),
]
bad = 0
for name, inst, ok in CASES:
    errs = list(V(schema).iter_errors(inst))
    good = (not errs) == ok
    bad += not good
    print("PASS" if good else "FAIL", name)
sys.exit(1 if bad else 0)
