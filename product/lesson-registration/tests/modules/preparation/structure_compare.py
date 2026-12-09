"""Measure the preparation structures (plan alternatives A and B) on fixed synthetic cases, with no model call.

    uv run --locked --python 3.12 python tests/modules/preparation/structure_compare.py

Both structures run over the same scripted extractor outputs, so the numbers compare the structures, not a model:

- A: PreparationProvider over the extractor (the current product shape).
- B: A, plus BoundedReflectionExtractor, which may ask a corrector once to remap unsupported field names. It can
  never change, add or drop a quoted value.

Reported per case:

- ``facts``: values found in the source and grounded in a quote, which the instructor confirms instead of typing.
- ``confirm``: fields asking for confirmation of such a value (``rule_unverified``).
- ``type_in``: fields the instructor must fill from nothing (``missing``), the work AI is meant to remove.
- ``unsupported``: candidates the structure could not place on a known field.
- ``extraction_calls`` / ``correction_calls``: model-shaped calls each structure makes.

C (single agent) and D (multi-agent) have no implementation, so they are not run; the plan compares them by analysis.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT), str(ROOT / "src")]

from lesson_registration.app import contract  # noqa: E402
from lesson_registration.preparation.provider import PreparationProvider  # noqa: E402
from lesson_registration.preparation.reflection import BoundedReflectionExtractor  # noqa: E402
from test_provider import request  # noqa: E402

TEXT = ("합성 보컬 레슨 안내입니다. 제목은 합성 음악 레슨 안내 제목이고 회당 60분 수업을 월 4회 진행합니다. "
        "수강료는 부가세 포함 180,000원입니다.")

# Scripted extractor outputs. Each is a plausible model behaviour we want the structures to handle.
CASES = [
    {"name": "정상 후보", "candidates": [
        {"field": "/title", "value": "합성 음악 레슨 안내 제목", "quote": "제목은 합성 음악 레슨 안내 제목이고"},
        {"field": "/packages/0/minutes_per_session", "value": 60, "quote": "회당 60분 수업을"},
        {"field": "/packages/0/sessions", "value": 4, "quote": "월 4회 진행합니다"},
        {"field": "/packages/0/amount_vat_included_krw", "value": 180000, "quote": "부가세 포함 180,000원입니다"}]},
    {"name": "필드 이름만 다름(변환 가능)", "candidates": [
        {"field": "/service_title", "value": "합성 음악 레슨 안내 제목", "quote": "제목은 합성 음악 레슨 안내 제목이고"},
        {"field": "/packages/0/minutes_per_session", "value": 60, "quote": "회당 60분 수업을"}],
     "remap": {"/service_title": "/title"}},
    {"name": "근거 없는 값", "candidates": [
        {"field": "/title", "value": "원문에 없는 제목", "quote": "원문에 없는 인용"}]},
    {"name": "같은 필드 충돌", "candidates": [
        {"field": "/packages/0/amount_vat_included_krw", "value": 180000, "quote": "부가세 포함 180,000원입니다"},
        {"field": "/packages/0/amount_vat_included_krw", "value": 190000, "quote": "부가세 포함 180,000원입니다"}]},
    {"name": "후보 없음", "candidates": []},
]


class ScriptedExtractor:
    def __init__(self, candidates):
        self.candidates, self.calls = candidates, 0

    def extract(self, source_text, fields):
        self.calls += 1
        return [dict(c) for c in self.candidates]


class RemapCorrector:
    """A corrector that only renames fields, which is all structure B is allowed to accept."""

    def __init__(self, remap):
        self.remap, self.calls = remap or {}, 0

    def correct(self, source_text, fields, candidates, diagnostics):
        self.calls += 1
        return [{**c, "field": self.remap.get(c["field"], c["field"])} for c in candidates]


def measure(case, structure):
    extractor = ScriptedExtractor(case["candidates"])
    corrector = RemapCorrector(case.get("remap"))
    source = extractor if structure == "A" else BoundedReflectionExtractor(extractor, corrector)
    provider = PreparationProvider(contract.catalog(), source)
    result = provider.prepare(request("kmong", TEXT))
    contract.catalog().named("Preparation", result)  # the structure must still satisfy the contract
    codes = [i["code"] for i in result["issues"] if i["blocking"]]
    ungrounded = [f for f in result["facts"] if f["origin"]["locator"] not in TEXT]
    return {"structure": structure, "case": case["name"],
            "facts": len(result["facts"]), "confirm": codes.count("rule_unverified"),
            "type_in": codes.count("missing"), "unsupported": codes.count("unsupported"),
            "ungrounded_facts": len(ungrounded),
            "extraction_calls": extractor.calls, "correction_calls": corrector.calls}


def main():
    rows = [measure(case, structure) for case in CASES for structure in ("A", "B")]
    for row in rows:
        print(json.dumps(row, ensure_ascii=False), flush=True)
    for structure in ("A", "B"):
        mine = [r for r in rows if r["structure"] == structure]
        print(json.dumps({"structure": structure, "cases": len(mine),
                          **{key: sum(r[key] for r in mine) for key in
                             ("facts", "confirm", "type_in", "unsupported", "ungrounded_facts",
                              "extraction_calls", "correction_calls")}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
