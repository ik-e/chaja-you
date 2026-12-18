"""TASK-072 v0.8 표현 규칙이 DB V11 Reference 스키마와 맞는지 검사 (R03, 2026-12-18).

검사 대상(v0.8에서 정한 표현):
- 조건부 필수 = INPUT action `value_required` + `when`(Reference_expectation)
- OPTIONAL = `value_required: false`
- 프람피 FAQ 문항 템플릿(펼침 CLICK, 선행 조건 requires, 15~1000자 INPUT, 저장 CLICK effect, 결과 READ)
- 순서 필드·item 종류 속성·revision_id 같은 추가 속성은 V11이 거부해야 함
- V10식 루트 배열은 거부해야 함
- 프롬프트 v0.2의 value_type 목록 = V11 enum
- page_url 중복은 JSON Schema가 아니라 SQL 규칙(valid_platform_reference)에서만 걸리므로 U1은 두 규칙을 모두 적용

V11 스키마는 git에서 읽는다(R01 브랜치). 필요: jsonschema 4.x
실행: python -I TASK-072_v0.8-v11-representation-check-20261218.py
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import unittest
from pathlib import Path

V11_REF = "origin/r01/db-reference-minimal-20261216"
V11_PATH = ("docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/"
            "db-integration-20261212/db-review-v11/json-values.schema.json")
HERE = Path(__file__).resolve().parent
PROMPT = HERE / "TASK-072_MA-prompt-draft-v0.2-20261217.md"


def load_schema():
    out = subprocess.run(["git", "show", f"{V11_REF}:{V11_PATH}"], cwd=HERE, capture_output=True, check=True)
    return json.loads(out.stdout.decode("utf-8"))


try:
    from jsonschema import Draft202012Validator
    SCHEMA = load_schema()
    VALIDATOR = Draft202012Validator(
        {"$schema": SCHEMA["$schema"], "$defs": SCHEMA["$defs"], "$ref": "#/$defs/PlatformReference"})
    SKIP = None
except Exception as exc:  # jsonschema 없음 또는 브랜치 미조회
    SCHEMA = VALIDATOR = None
    SKIP = f"V11 schema unavailable: {exc}"


def sql_valid_platform_reference(v) -> bool:
    """schema.sql valid_platform_reference의 런타임 재현."""
    if not isinstance(v, dict) or set(v) != {"version", "pages"}:
        return False
    if not isinstance(v["version"], int) or isinstance(v["version"], bool) or v["version"] < 1:
        return False
    if not isinstance(v["pages"], list) or not v["pages"]:
        return False
    seen = set()
    for p in v["pages"]:
        if not isinstance(p, dict) or not {"page_url", "items"} <= set(p) or set(p) - {"page_url", "items", "access"}:
            return False
        if not re.match(r"^https?://\S+$", str(p["page_url"])) or p["page_url"] in seen:
            return False
        seen.add(p["page_url"])
    return True


BASE = {"version": 3, "pages": [
    {"page_url": "https://kmong.com/my-gigs/new", "access": ["LOGIN", "SELLER"], "items": [
        {"locator": {"fixed": "css=[data-testid='example-mode']"},
         "actions": [{"type": "INPUT", "value_type": "string", "constraints": [
             {"kind": "value_choices", "value": {"values": [{"label": "온라인"}, {"label": "오프라인"}]}}]}]},
        {"locator": {"fixed": "css=[data-testid='example-region']"},
         "actions": [{"type": "INPUT", "value_type": "string", "constraints": [
             {"kind": "value_required", "value": True,
              "when": [{"target": {"locator": "css=[data-testid='example-mode']", "property": "value"},
                        "expected": "오프라인"}]}]}]}]},
    {"page_url": "https://prompie.com/partners/profile/me/faq/", "items": [
        {"locator": {"fixed": "css=#faqBtn10"},
         "actions": [{"type": "CLICK", "changes": [
             {"target": {"locator": "css=#faqWrite10", "property": "visible"}, "expected": True}]}]},
        {"locator": {"fixed": "css=#faqText10"},
         "requires": [{"target": {"locator": "css=#faqWrite10", "property": "visible"}, "expected": True}],
         "actions": [{"type": "INPUT", "value_type": "string", "constraints": [
             {"kind": "string_length", "value": {"min": 15, "max": 1000}}]}]},
        {"locator": {"fixed": "css=button.save-btn[data-faq-id='10']"},
         "actions": [{"type": "CLICK", "effect": {"operation": "UPDATE", "target": "faq_answer_10"}}]},
        {"locator": {"fixed": "text=저장 되었습니다."}, "actions": [{"type": "READ", "property": "visible"}]}]}]}


def mutate(fn):
    d = copy.deepcopy(BASE)
    fn(d)
    return d


@unittest.skipIf(SKIP, SKIP or "")
class V11Representation(unittest.TestCase):
    def assertValid(self, doc):
        errs = sorted(VALIDATOR.iter_errors(doc), key=lambda e: e.path)
        self.assertEqual(errs, [], errs[0].message if errs else "")

    def assertInvalid(self, doc):
        self.assertFalse(VALIDATOR.is_valid(doc))

    def test_V1_conditional_required_and_faq_template_valid(self):
        self.assertValid(BASE)
        self.assertTrue(sql_valid_platform_reference(BASE))

    def test_V2_optional_is_value_required_false(self):
        def f(d):
            d["pages"][0]["items"][1]["actions"][0]["constraints"] = [{"kind": "value_required", "value": False}]
        self.assertValid(mutate(f))

    def test_V3_order_field_rejected(self):
        self.assertInvalid(mutate(lambda d: d["pages"][0]["items"][1].__setitem__("observed_ordinal", 2)))

    def test_V4_item_kind_rejected(self):
        self.assertInvalid(mutate(lambda d: d["pages"][0]["items"][1].__setitem__("kind", "INPUT")))

    def test_V5_condition_ref_string_rejected(self):
        def f(d):
            d["pages"][0]["items"][1]["actions"][0]["constraints"][0]["when"] = ["EXAMPLE-F02=오프라인"]
        self.assertInvalid(mutate(f))

    def test_V6_revision_id_rejected(self):
        self.assertInvalid(mutate(lambda d: d.__setitem__("revision_id", "r1")))
        self.assertFalse(sql_valid_platform_reference(mutate(lambda d: d.__setitem__("revision_id", "r1"))))

    def test_V7_v10_root_array_rejected(self):
        self.assertInvalid(copy.deepcopy(BASE["pages"]))
        self.assertFalse(sql_valid_platform_reference(copy.deepcopy(BASE["pages"])))

    def test_V8_prompt_value_types_match_v11(self):
        enum = None
        for o in SCHEMA["$defs"]["Reference_action"]["oneOf"]:
            if o["properties"]["type"].get("const") == "INPUT":
                enum = o["properties"]["value_type"]["anyOf"][0]["enum"]
        m = re.search(r"allowed_value_types: (.+)", PROMPT.read_text(encoding="utf-8"))
        self.assertEqual([x.strip() for x in m.group(1).split(",")], enum)

    def test_V9_duplicate_page_url_only_sql_rule_catches(self):
        d = mutate(lambda d: d["pages"].append(copy.deepcopy(d["pages"][0])))
        self.assertTrue(VALIDATOR.is_valid(d), "JSON Schema는 중복 page_url을 허용")
        self.assertFalse(sql_valid_platform_reference(d), "SQL 규칙은 중복 page_url을 거부")

    def test_V10_restore_copy_keeps_pages_changes_version_only(self):
        restored = {"version": 5, "pages": copy.deepcopy(BASE["pages"])}
        self.assertValid(restored)
        self.assertEqual(restored["pages"], BASE["pages"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
