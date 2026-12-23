"""R01 integration tests for the first Reference-bound W01 candidate rules."""

import json
from collections import Counter
from pathlib import Path
from uuid import uuid4

from app.ai.runtime import InvocationResult
from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot, SupportFacts

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "app" / "adapters" / "platform_seed" / "references"
REPO = ROOT.parents[2]


def _seed(platform: str):
    return json.loads((SEEDS / f"{platform}.json").read_text(encoding="utf-8"))


def _request(seed, *, reference=None, latest=None):
    ref = seed["reference"] if reference is None else reference
    snapshot = ReferenceSnapshot(
        platform_id=1,
        row_id=1,
        version=ref["version"],
        digest="fixture",
        reference=ref,
        homepage_url=seed["homepage_url"],
    )
    return ConversionRequest(
        account_id=7,
        lesson_id=uuid4(),
        purpose=Purpose.CREATE,
        latest=latest
        or {"lesson": {"title": "파이썬 기초 입문 과정 소개"}, "profile": {}},
        materials=[],
        snapshot=snapshot,
        support=SupportFacts("supported", None),
    )


def test_candidate_title_rules_are_bound_to_seed_input_and_reference_constraints():
    seeds = {name: _seed(name) for name in ("kmong", "mule", "hiphopplaya", "hiphople")}
    by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}

    for seed in seeds.values():
        result = ConversionEngine(StaticRules([by_key[seed["homepage_url"]]])).convert(
            _request(seed)
        )
        mapped = [item for item in result.items if item["field_name"] == "제목"]

        assert len(mapped) == 1
        assert mapped[0]["value"] == "파이썬 기초 입문 과정 소개"
        assert mapped[0]["status"] == "READY"
        assert mapped[0]["constraint_results"]
        assert all(item["result"] == "PASS" for item in mapped[0]["constraint_results"])
        assert result.readiness in {"PREVIEW_ONLY", "NOT_READY"}
        assert any(item["reason_code"] == "HOLD_RULE" for item in result.unresolved)


def test_candidate_profile_copy_rules_are_bound_and_use_explicit_profile_paths():
    seeds = {name: _seed(name) for name in ("soomgo", "prompie")}
    by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}
    facts = {
        "soomgo": {
            "profile": {"activity_name": "피아노 강사", "summary": "성인 피아노 레슨"},
            "expected": {
                "SOOMGO-P06.1-F01": "피아노 강사",
                "SOOMGO-P06.1-F02": "성인 피아노 레슨",
            },
        },
        "prompie": {
            "profile": {
                "description": "초보부터 성인까지 개인별 진도에 맞춰 진행하는 온라인 피아노 레슨 안내입니다. "
                * 3
            },
            "expected": {
                "PROMPIE-P13-F01": "초보부터 성인까지 개인별 진도에 맞춰 진행하는 온라인 피아노 레슨 안내입니다. "
                * 3
            },
        },
    }

    for name, seed in seeds.items():
        result = ConversionEngine(StaticRules([by_key[seed["homepage_url"]]])).convert(
            _request(seed, latest={"lesson": {}, **facts[name]})
        )

        mapped = {
            item["field_id"]: item
            for item in result.items
            if item["field_id"] in facts[name]["expected"]
        }
        assert mapped.keys() == facts[name]["expected"].keys()
        assert all(
            mapped[field_id]["status"] == "READY" and mapped[field_id]["value"] == value
            for field_id, value in facts[name]["expected"].items()
        )
        if name == "prompie":
            category = next(
                item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
            )
            assert category["status"] == "NEEDS_INPUT"
            assert result.readiness == "NOT_READY"
        else:
            assert result.readiness == "PREVIEW_ONLY"


def test_reference_input_added_after_candidate_mapping_keeps_w01_preview_only():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://kmong.com/my-gigs/new"
    )
    page["items"].append(
        {
            "locator": {"fixed": "css=#new-required-field"},
            "actions": [
                {
                    "type": "INPUT",
                    "value_type": "string",
                    "constraints": [{"kind": "value_required", "value": True}],
                }
            ],
        }
    )

    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, reference=reference)
    )

    assert result.readiness in {"PREVIEW_ONLY", "NOT_READY"}
    assert any(
        unresolved.get("target", "").startswith("UNMAPPED_INPUT:")
        for unresolved in result.unresolved
    )


def test_changed_or_missing_reference_binding_is_held():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://kmong.com/my-gigs/new"
    )
    page["items"][0]["locator"]["fixed"] = "css=#different-title"

    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, reference=reference)
    )

    assert result.readiness in {"PREVIEW_ONLY", "NOT_READY"}
    assert result.items[0]["status"] == "HOLD"
    assert result.unresolved[0]["reason_code"] == "REFERENCE_BINDING_MISSING"


def test_pinned_reference_constraint_change_is_applied_to_candidate():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://kmong.com/my-gigs/new"
    )
    page["items"][0]["actions"][0]["constraints"] = [
        {"kind": "string_length", "value": {"max": 5}},
    ]

    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, reference=reference)
    )

    assert result.items[0]["status"] == "CONFLICT"
    assert result.items[0]["constraint_results"] == [
        {"kind": "string_length", "result": "FAIL"}
    ]
    assert result.readiness == "NOT_READY"


def test_existing_conversion_catalog_executor_assignments_match_all_six_references():
    catalog_path = (
        REPO
        / "docs/artifacts/planning/lesson-registration-20261130/R01"
        / "design-integration-20261208/db-integration-20261212/db-review-v10/conversion-rules.json"
    )
    executor_path = (
        REPO
        / "docs/members/R04/workspace"
        / "2026-12-17_R04_TASK-073_변환규칙별_실행주체_v0.4.json"
    )
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))["rules"]
    executor_rows = json.loads(executor_path.read_text(encoding="utf-8"))["rules"]
    executor_by_id = {row["field_id"]: row for row in executor_rows}
    platform_keys = {
        name: _seed(name)
        for name in ("kmong", "mule", "hiphopplaya", "soomgo", "prompie", "hiphople")
    }
    catalog_by_id = {
        row["field_id"]: row for row in catalog if row["platform"] in platform_keys
    }

    assert len(catalog_by_id) == 169
    assert set(catalog_by_id) == {
        row["field_id"] for row in executor_rows if row["platform"] in platform_keys
    }
    assert all(
        executor_by_id[field_id]["executor"]
        in {"CODE", "AI_ASSIST", "USER", "ACTION", "HOLD"}
        for field_id in catalog_by_id
    )

    openapi = json.loads(
        (ROOT / "app" / "schemas" / "openapi-v17.5.json").read_text(encoding="utf-8")
    )
    components = openapi["components"]["schemas"]

    def dereference(schema):
        while "$ref" in schema:
            schema = components[schema["$ref"].rsplit("/", 1)[-1]]
        return schema

    def v12_path_exists(path):
        current = dereference(components["DB_Lesson_Content"])
        for segment in path.split("."):
            is_array = segment.endswith("[]")
            key = segment[:-2] if is_array else segment
            current = dereference(current)
            if key not in current.get("properties", {}):
                return False
            current = current["properties"][key]
            if is_array:
                current = dereference(current)
                if current.get("type") != "array":
                    return False
                current = current.get("items", {})
        return True

    assert all(
        v12_path_exists(path)
        for row in catalog_by_id.values()
        for path in row.get("lesson_paths", [])
    )

    bound = [
        row
        for row in catalog_by_id.values()
        if (row.get("reference") or {}).get("binding")
    ]
    assert len(bound) == 50
    assert Counter(executor_by_id[row["field_id"]]["executor"] for row in bound) == {
        "CODE": 27,
        "AI_ASSIST": 4,
        "USER": 17,
        "HOLD": 1,
        "ACTION": 1,
    }
    for row in bound:
        binding = row["reference"]["binding"]
        seed = platform_keys[row["platform"]]
        location = binding["locator_kind"]
        actions = [
            action
            for page in seed["reference"]["pages"]
            if page["page_url"] == binding["page_url"]
            for item in page["items"]
            if item.get("locator", {}).get(location) == binding["locator"]
            for action in item.get("actions", [])
            if action.get("type") == "INPUT"
        ]
        assert len(actions) == 1, row["field_id"]

    runtime = {
        rule.field_id: rule for rules in candidate_rule_sets() for rule in rules.rules
    }
    assert set(runtime) == {
        "KMONG-P07-F01",
        "KMONG-P08.4-F01",
        "KMONG-P08.5-F04",
        "MULE-P04-F01",
        "MULE-P04-F05",
        "MULE-P04-F10",
        "HIPHOPPLAYA-P05-F02",
        "HIPHOPPLAYA-P05.1-F01",
        "HIPHOPPLAYA-P05.1-F02",
        "HIPHOPPLAYA-P05.1-F03",
        "HIPHOPPLAYA-P05.1-F04",
        "HIPHOPPLAYA-P05.1-F05",
        "HIPHOPPLAYA-P05.1-F07",
        "HIPHOPPLAYA-P05.1-F08",
        "HIPHOPPLAYA-P05.1-F09",
        "HIPHOPPLAYA-P05.1-F10",
        "HIPHOPPLAYA-P05.1-F11",
        "SOOMGO-P06.1-F01",
        "SOOMGO-P06.1-F02",
        "PROMPIE-P13-F01",
        "PROMPIE-P15-F01",
        "HIPHOPLE-P05-F01",
        "HIPHOPLE-P05-F05",
        "HIPHOPLE-P05-F06",
    }
    assert all(
        runtime[field_id].executor
        == {"AI_ASSIST": "AI", "USER": "USER", "CODE": "CODE"}[
            executor_by_id[field_id]["executor"]
        ]
        for field_id in runtime
    )


def test_reference_bound_user_fields_are_explicitly_non_ready_and_never_ai_filled():
    user_fields = {
        "MULE-P04-F05",
        "HIPHOPPLAYA-P05.1-F01",
        "HIPHOPPLAYA-P05.1-F02",
        "HIPHOPPLAYA-P05.1-F03",
        "HIPHOPPLAYA-P05.1-F04",
        "HIPHOPPLAYA-P05.1-F05",
        "HIPHOPPLAYA-P05.1-F07",
        "HIPHOPPLAYA-P05.1-F08",
        "HIPHOPPLAYA-P05.1-F09",
        "HIPHOPPLAYA-P05.1-F10",
        "HIPHOPPLAYA-P05.1-F11",
        "HIPHOPLE-P05-F05",
        "HIPHOPLE-P05-F06",
    }
    seeds = {name: _seed(name) for name in ("mule", "hiphopplaya", "hiphople")}
    rules_by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}

    for seed in seeds.values():
        result = ConversionEngine(
            StaticRules([rules_by_key[seed["homepage_url"]]])
        ).convert(
            _request(
                seed,
                latest={
                    "lesson": {"title": "레슨", "description": "소개"},
                    "profile": {},
                },
            )
        )
        for item in result.items:
            if item["field_id"] not in user_fields:
                continue
            assert item["status"] in {"NOT_CONVERTED", "HOLD"}
            if item["status"] == "NOT_CONVERTED":
                assert any(
                    unresolved["target"] == item["field_id"]
                    and unresolved["owner"] == "USER"
                    for unresolved in result.unresolved
                )
            else:
                assert any(
                    unresolved["target"] == item["field_id"]
                    and unresolved["owner"] == "R03"
                    for unresolved in result.unresolved
                )


def test_kmong_keywords_preserve_each_keyword_for_the_repeated_reference_input():
    seed = _seed("kmong")
    rules = {rules.platform_key: rules for rules in candidate_rule_sets()}[
        seed["homepage_url"]
    ]
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "title": "파이썬 기초 입문 과정 소개",
                    "keywords": ["파이썬", "기초 레슨"],
                },
                "profile": {},
            },
        )
    )

    item = next(item for item in result.items if item["field_id"] == "KMONG-P08.4-F01")
    assert item["status"] == "READY"
    assert item["value"] == ["파이썬", "기초 레슨"]
    assert item["value_type"] == "string"
    assert item["repeated"] is True
    assert item["binding"]["locator_kind"] == "fixed"
    assert item["constraint_results"]
    assert all(
        constraint["result"] == "PASS" for constraint in item["constraint_results"]
    )


def test_kmong_repeated_keyword_constraints_apply_to_every_value():
    seed = _seed("kmong")
    rules = {rules.platform_key: rules for rules in candidate_rule_sets()}[
        seed["homepage_url"]
    ]
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "title": "파이썬 기초 입문 과정 소개",
                    "keywords": ["정상", "x" * 21],
                },
                "profile": {},
            },
        )
    )

    item = next(item for item in result.items if item["field_id"] == "KMONG-P08.4-F01")
    assert item["status"] == "CONFLICT"
    assert item["value"] == ["정상", "x" * 21]
    assert item["constraint_results"] == [
        {"kind": "string_length", "result": "FAIL"},
        {"kind": "string_forbidden", "result": "PASS"},
    ]
    assert any(
        unresolved["target"] == item["field_id"]
        and unresolved["reason_code"] == "LENGTH_EXCEEDED"
        for unresolved in result.unresolved
    )


def test_kmong_curriculum_expands_package_items_to_the_reference_pattern_input():
    seed = _seed("kmong")
    rules = {rules.platform_key: rules for rules in candidate_rule_sets()}[
        seed["homepage_url"]
    ]
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "title": "파이썬 기초 입문 과정 소개",
                    "packages": [
                        {
                            "curriculum": {
                                "items": [
                                    {
                                        "title": "기본문법",
                                        "description": "변수와 자료형을 익히고 간단한 연산을 직접 연습합니다.",
                                    },
                                    {
                                        "title": "실전응용",
                                        "description": "조건문과 반복문을 활용해 작은 프로그램을 완성합니다.",
                                    },
                                ],
                                "stages": [
                                    {"title": "기초", "item_indices": [0]},
                                    {"title": "응용", "item_indices": [1]},
                                ],
                            }
                        }
                    ],
                },
                "profile": {},
            },
        )
    )

    item = next(item for item in result.items if item["field_id"] == "KMONG-P08.5-F04")
    assert item["status"] == "READY"
    assert item["value"] == [
        "기초 · 기본문법 · 변수와 자료형을 익히고 간단한 연산을 직접 연습합니다.",
        "응용 · 실전응용 · 조건문과 반복문을 활용해 작은 프로그램을 완성합니다.",
    ]
    assert item["repeated"] is True
    assert item["binding"]["locator_kind"] == "pattern"
    assert all(
        constraint["result"] == "PASS" for constraint in item["constraint_results"]
    )


def test_prompie_category_ai_uses_pinned_reference_choices_and_keyword_evidence():
    seed = _seed("prompie")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://prompie.com/partners/profile/me/services/"
    )
    item = next(
        item
        for item in page["items"]
        if item["locator"]["fixed"] == "css=select.service-select"
    )
    item["actions"][0]["constraints"][0]["value"]["values"].append({"label": "새 분류"})

    class FakeAI:
        def __init__(self):
            self.calls = []

        def invoke(self, invocation):
            self.calls.append(invocation)
            task = invocation.payload["tasks"][0]
            return InvocationResult(
                invocation.invocation_id,
                "ok",
                {
                    "results": [
                        {
                            "task_id": task["task_id"],
                            "selected_label": "새 분류",
                            "evidence_quote": "재즈 피아노",
                        }
                    ]
                },
                20,
                5,
            )

    ai = FakeAI()
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules]), ai_runtime=ai).convert(
        _request(
            seed,
            reference=reference,
            latest={
                "lesson": {
                    "keywords": ["재즈 피아노"],
                    "title": "재즈 레슨",
                    "description": "성인 대상",
                },
                "profile": {},
            },
        )
    )

    assert len(ai.calls) == 1
    assert ai.calls[0].payload["tasks"] == [
        {
            "task_id": "PROMPIE-P15-F01",
            "type": "CHOICE_SELECT",
            "source_refs": ["s0", "s1", "s2"],
            "options": [
                "외국어",
                "스포츠·댄스",
                "음악",
                "예술·요리",
                "실무교육",
                "교과목",
                "새 분류",
            ],
        }
    ]
    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["value"] == "새 분류" and mapped["status"] == "NEEDS_CONFIRM"


def test_mule_category_is_explicitly_held_when_reference_value_type_is_unknown():
    seed = _seed("mule")

    class NoCallAI:
        def __init__(self):
            self.calls = []

        def invoke(self, invocation):
            self.calls.append(invocation)

    ai = NoCallAI()
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules]), ai_runtime=ai).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "keywords": ["재즈"],
                    "title": "재즈 피아노",
                    "description": "성인 레슨",
                },
                "profile": {},
            },
        )
    )

    category = next(item for item in result.items if item["field_id"] == "MULE-P04-F01")
    assert category["status"] == "HOLD"
    assert any(
        item["target"] == "MULE-P04-F01"
        and item["reason_code"] == "REFERENCE_CONTRACT_MISMATCH"
        for item in result.unresolved
    )
    assert ai.calls == []


def test_mule_category_ai_uses_only_pinned_reference_choice_labels():
    seed = _seed("mule")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://www.mule.co.kr/bbs/info/lesson?v=w"
    )
    item = next(
        item
        for item in page["items"]
        if item["locator"].get("fixed") == "css=#input-category"
    )
    item["actions"][0]["value_type"] = (
        "string"  # synthetic contract-complete fixture; never persisted to the seed
    )

    class FakeAI:
        def __init__(self):
            self.calls = []

        def invoke(self, invocation):
            self.calls.append(invocation)
            task = invocation.payload["tasks"][0]
            label = task["options"][0]
            return InvocationResult(
                invocation.invocation_id,
                "ok",
                {
                    "results": [
                        {
                            "task_id": task["task_id"],
                            "selected_label": label,
                            "evidence_quote": "재즈 피아노",
                        }
                    ]
                },
                12,
                4,
            )

    ai = FakeAI()
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules]), ai_runtime=ai).convert(
        _request(
            seed,
            reference=reference,
            latest={
                "lesson": {
                    "keywords": ["재즈"],
                    "title": "재즈 피아노",
                    "description": "성인 레슨",
                },
                "profile": {},
            },
        )
    )

    category = next(item for item in result.items if item["field_id"] == "MULE-P04-F01")
    assert category["value"] == "기타레슨"
    assert category["status"] == "NEEDS_CONFIRM"
    assert ai.calls[0].payload["tasks"][0]["options"]
    assert category["sources"][0]["quote"] == "재즈 피아노"


def test_prompie_category_ai_holds_when_pinned_reference_has_no_choices():
    seed = _seed("prompie")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://prompie.com/partners/profile/me/services/"
    )
    item = next(
        item
        for item in page["items"]
        if item["locator"]["fixed"] == "css=select.service-select"
    )
    item["actions"][0]["constraints"] = []

    class FakeAI:
        def invoke(self, invocation):
            raise AssertionError("AI must not run without Reference choices")

    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules]), ai_runtime=FakeAI()).convert(
        _request(
            seed,
            reference=reference,
            latest={
                "lesson": {"title": "음악", "description": "피아노"},
                "profile": {},
            },
        )
    )

    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["status"] == "NEEDS_INPUT"
    assert any(
        unresolved["reason_code"] == "CONSTRAINT_UNKNOWN"
        for unresolved in result.unresolved
    )


def test_prompie_category_ai_does_not_run_after_reference_binding_drift():
    seed = _seed("prompie")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(
        page
        for page in reference["pages"]
        if page["page_url"] == "https://prompie.com/partners/profile/me/services/"
    )
    item = next(
        item
        for item in page["items"]
        if item["locator"]["fixed"] == "css=select.service-select"
    )
    item["locator"]["fixed"] = "css=#changed-category"

    class FakeAI:
        def invoke(self, invocation):
            raise AssertionError("AI must not run after a Reference binding mismatch")

    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules]), ai_runtime=FakeAI()).convert(
        _request(
            seed,
            reference=reference,
            latest={
                "lesson": {
                    "keywords": ["피아노"],
                    "title": "피아노",
                    "description": "레슨",
                },
                "profile": {},
            },
        )
    )

    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["status"] == "HOLD"
    assert [
        unresolved["reason_code"]
        for unresolved in result.unresolved
        if unresolved["target"] == "PROMPIE-P15-F01"
    ] == ["REFERENCE_BINDING_MISSING"]
