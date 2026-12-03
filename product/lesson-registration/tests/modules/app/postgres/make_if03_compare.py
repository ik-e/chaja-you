"""Generate tests/modules/app/IF-03-COMPARE.json: what R03 sends to R02's preparation module and what comes back,
for the same synthetic inputs, so R02 and R03 can compare the full conversion by eye and by diff.

    uv run --locked --python 3.12 --group app \
        python product/lesson-registration/tests/modules/app/postgres/make_if03_compare.py

Uses R02's PreparationProvider exactly as it is in this tree (fixed fake extractor, no model call). Every case is
fully synthetic. Nothing here is a decision: it is the evidence for the IF-03 comparison R02 asked for.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
from lesson_registration.app import contract  # noqa: E402
from lesson_registration.app.knowledge import Knowledge  # noqa: E402
from lesson_registration.app.r02_adapter import R02PreparationAdapter  # noqa: E402
from lesson_registration.preparation.provider import PreparationProvider  # noqa: E402

import dev  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "IF-03-COMPARE.json"
LATEST = {"lesson_id": "00000000-0000-4000-8000-000000000001", "revision": 1, "content": {
    "schema_version": "v2", "overrides": {}, "common": {
        "lesson.title": {"presence": "VALUE", "value": "합성 피아노 레슨"},
        "lesson.price": {"presence": "VALUE", "value": 200000},
        "lesson.summary": {"presence": "CLEAR"}}}}


class NoModel:
    def extract(self, source_text, fields):
        return []


class Spy:
    """Wraps R02's module to record the exact request R03 sends and the raw result R02 returns."""

    def __init__(self, provider):
        self.provider, self.request, self.result = provider, None, None

    def prepare(self, request):
        self.request = copy.deepcopy(request)
        self.result = copy.deepcopy(self.provider.prepare(request))
        return self.result


def answers_from(values):
    return {"platform." + key: {"presence": "VALUE", "value": value} for key, value in values.items()}


def case(name, description, values):
    spy = Spy(PreparationProvider(contract.catalog(), NoModel()))
    adapter = R02PreparationAdapter(spy, Knowledge(), clock=lambda: "2026-12-03T00:00:00Z")
    work_answers = answers_from(values)
    out = adapter.prepare({"intent": {"platform_id": "PL01", "goal_key": "kmong.product", "operation": "REGISTER"},
                           "rule": {"information_required": True, "rule_ref": "mock-rule-kmong.product"},
                           "latest": LATEST, "answers": work_answers, "prep_generation": 1})
    request = copy.deepcopy(spy.request)
    request["profile"] = {"ref": request["profile"]["ref"], "fields": [f["key"] for f in request["profile"]["fields"]],
                          "note": "full profile omitted here; it is R02's pinned profile"}
    return {"case": name, "description": description,
            "r03_input": {"lesson_latest": LATEST["content"]["common"], "work_answers": work_answers},
            "r03_sends_to_r02": request, "r02_returns": spy.result,
            "r03_maps_to": {"ready": out["review"]["ready"], "issues": out["issues"],
                            "has_latest_basis": "latest_basis" in out["review"],
                            "prepared_values_equal_r02_values": out["prepared_values"] == spy.result["values"]}}


def main():
    valid = dev.fixtures()["kmong"]["cases"]["I2"]["output"]["values"]
    allowed = next(e for k, e in Knowledge()._entries.items() if k[0] == "kmong")["fixture_rules"]["minutes"]
    bad = next(m for m in (50, 20, 555, 7) if m not in allowed)  # a session time this profile does not allow
    minutes, sixty = copy.deepcopy(valid), copy.deepcopy(valid)
    minutes["packages"][0]["minutes_per_session"] = bad
    sixty["packages"][0]["minutes_per_session"] = 60
    missing = {k: v for k, v in valid.items() if k not in ("packages", "region")}
    cases = [case("valid", "R02의 합성 정상 값 전체를 사용자 답변으로 입력", valid),
             case("session_time_not_allowed", f"회당 {bad}분: 현재 프로필의 허용 목록에 없는 값(회당 시간 칸을 짚는 오류 사례, ACK 46c731a7)", minutes),
             case("session_time_60", "회당 60분: 실제 크몽에서는 정상 값. 현재 프로필이 허용하는지는 결과(ready, issues)로 확인", sixty),
             case("missing_packages", "요금제(packages)와 지역(region) 답변이 없음", missing)]
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    OUT.write_text(json.dumps({
        "purpose": "IF-03 대조 자료: 같은 합성 입력에서 R03→R02 요청, R02 결과, R03 매핑 출력을 나란히 보여 줌",
        "r03_commit": head, "synthetic_only": True, "cases": cases}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("wrote", OUT, [(c["case"], c["r03_maps_to"]["ready"], [i["field_path"] for i in c["r03_maps_to"]["issues"]])
                         for c in cases])


if __name__ == "__main__":
    main()
