"""Build and validate the R03 IF-03 (preparation <-> API) example from the shared replay fixture.

Run from the repository root: python docs/members/R03/workspace/test/r03_if03_example.py
Writes 2026-11-30_R03_IF-03_예시.json next to this file. Nothing is invented for the I2 payloads:
goal A is the kmong `I2` case (ready) and goal B is the kmong `I2-missing` case (blocking issue).
I2 input/output are validated against the pinned common contract (data-schema-v4.1), and the
API projection against the R03 OpenAPI draft.
"""

import copy
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REPLAY = ROOT / "product/lesson-registration/fixtures/shared/replay.json"
DATA_SCHEMA = ROOT / "docs/artifacts/design/lesson-registration-20261124/data-schema-v4.1.json"
OPENAPI = HERE / "2026-11-30_R03_openapi.json"
OUT = HERE / "2026-11-30_R03_IF-03_예시.json"

# Representative-reason order agreed with R02 (R04 decides display wording).
HOLD_ORDER = ["unsupported", "permission_denied", "rights_unknown", "missing", "invalid", "conflict",
              "rule_unverified", "model_unavailable"]


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()


def validator(schema_doc, pointer):
    resource = Resource.from_contents(schema_doc, default_specification=DRAFT202012)
    registry = Registry().with_resource("urn:doc", resource)
    return Draft202012Validator({"$ref": f"urn:doc#{pointer}"}, registry=registry)


def hold_reason(preparation):
    """Representative blocking issue; ties keep the profile field order the issues arrive in."""
    blocking = [i for i in preparation["issues"] if i["blocking"]]
    if not blocking:
        return None, None
    best = min(blocking, key=lambda i: HOLD_ORDER.index(i["code"]))
    return best["code"], best["field"]


def main():
    cases = json.loads(REPLAY.read_text(encoding="utf-8"))["platforms"]["kmong"]["cases"]
    data = json.loads(DATA_SCHEMA.read_text(encoding="utf-8"))
    api = json.loads(OPENAPI.read_text(encoding="utf-8"))
    common = {name: validator(data, f"/$defs/{name}") for name in ("PrepareInput", "Preparation")}
    item_schema = validator({"components": api["components"]}, "/components/schemas/LessonRegistrationItem")

    goals = []
    for goal, case_id, registration_id in (("A", "I2", "reg-a"), ("B", "I2-missing", "reg-b")):
        case = cases[case_id]
        prepare_input, preparation = copy.deepcopy(case["input"]), copy.deepcopy(case["output"])
        for name, value in (("PrepareInput", prepare_input), ("Preparation", preparation)):
            errors = [e.message for e in common[name].iter_errors(value)]
            if errors:
                raise SystemExit(f"goal {goal} {name} violates data-schema-v4.1: {errors[:3]}")
        code, field = hold_reason(preparation)
        basis = {  # recorded by the R03 Store on the registration row; not part of the I2 payload
            "registration_id": registration_id,
            "lesson_id": "0d6f6f0e-2c4b-4c43-9b1e-6a1f3a0c5e21",
            "lesson_revision": 4,
            "prep_generation": 1,
            "profile_ref": prepare_input["profile"]["ref"],
            "input_digest": canonical_digest(prepare_input),
        }
        item = {
            "registration_id": registration_id,
            "lesson_revision": basis["lesson_revision"],
            "platform": basis["profile_ref"]["platform"],
            "object_kind": basis["profile_ref"]["object_kind"],
            "acceptance_state": "not_accepted",
            "hold_reason_code": code,
            "hold_reason_field": field,
            "job_state": None,
            "goal_verdict": None,
            "last_observed_at": None,
            "can_check_observation": False,
        }
        errors = [e.message for e in item_schema.iter_errors(item)]
        if errors:
            raise SystemExit(f"goal {goal} LessonRegistrationItem violates OpenAPI: {errors[:3]}")
        goals.append({
            "goal": goal,
            "replay_case": f"kmong/{case_id}",
            "i2_input": {"source_id": prepare_input["source"]["source_id"], "profile_ref": basis["profile_ref"],
                         "answers": prepare_input["answers"], "note": "전체 PrepareInput은 replay fixture와 같다"},
            "i2_output": preparation,
            "store_basis": basis,
            "api_summary_item": item,
            "meaning": {
                "information_ready": preparation["ready"],
                "approval_review_possible": "ready=true이고 인증 verified·신규 대상·지원 대상이면 RegistrationView.review가 생긴다",
                "acceptance": "H7 수락 시 lesson_revision이 최신인지, review digest와 scope가 같은지 다시 확인한다",
            },
        })

    late = copy.deepcopy(goals[1]["store_basis"])
    late["prep_generation"] = 1
    example = {
        "id": "R03-IF03-EXAMPLE-20261130",
        "contract": "IF-03 정보 준비 ↔ API (provider R02, consumer R03)",
        "rules": [
            "I2 PrepareInput·Preparation은 공통 계약 data-schema-v4.1 그대로 쓴다(필드 추가 없음).",
            "어느 레슨 버전·프로필·준비 세대로 준비했는지는 R03 Store가 등록 행에 기록한다(store_basis).",
            "Preparation.ready는 '정보 준비 완료 = 승인 검토 가능'이다. 실행 승인 가능은 RegistrationView.review 존재로, 실제 실행 가능은 H7 수락 재검사로 따로 판단한다.",
            "늦게 도착한 I2 응답은 등록의 현재 prep_generation·input_digest와 다르면 버린다(ER-10).",
            "대표 보류 사유는 blocking issue 중 정해진 순서로 1개 고른다. 같은 코드면 프로필 필드 순서(도착 순서)를 따른다. 전체 issue는 i2_output에 남는다.",
            "Issue.field는 JSON 포인터(예: /title)다. 앞서 설명에 쓴 price.unit은 예시 표기였다.",
        ],
        "goals": goals,
        "stale_example": {
            "case": "B 보완 후 다시 준비(prep_generation 2) 중에 1세대 응답이 늦게 도착",
            "current": {"prep_generation": 2},
            "late_response_basis": late,
            "store_action": "폐기, 등록 상태 변경 없음",
        },
    }
    OUT.write_text(json.dumps(example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: goal A/B I2 input+output valid against data-schema-v4.1, summary items valid against OpenAPI; wrote {OUT.name}")


if __name__ == "__main__":
    main()
