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


def _request(seed, *, reference=None, latest=None, materials=None):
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
        materials=[] if materials is None else materials,
        snapshot=snapshot,
        support=SupportFacts("supported", None),
    )


def test_every_initial_candidate_binding_matches_a_current_seed_input():
    """An observed reference revision must not strand an earlier conversion locator."""
    seed_names = ("kmong", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople")
    seed_by_key = {_seed(name)["homepage_url"]: _seed(name) for name in seed_names}

    for ruleset in candidate_rule_sets():
        seed = seed_by_key.get(ruleset.platform_key)
        if seed is None:
            continue  # Taling does not yet have an adopted seed.
        input_keys = {
            (page["page_url"], locator_kind, locator_value)
            for page in seed["reference"]["pages"]
            for item in page["items"]
            for action in item.get("actions", [])
            if action["type"] == "INPUT"
            for locator_kind, locator_value in item["locator"].items()
        }
        for rule in ruleset.rules:
            if rule.binding is None:
                continue
            key = (
                rule.binding["page_url"],
                rule.binding["locator_kind"],
                rule.binding["locator"],
            )
            assert key in input_keys, (
                ruleset.platform_key,
                rule.field_id,
                key,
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


def test_mule_phone_uses_only_one_explicitly_public_profile_phone():
    seed = _seed("mule")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    converter = ConversionEngine(StaticRules([rules]))
    visible = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {"title": "기타 레슨"},
                "profile": {
                    "contacts": [
                        {"type": "PHONE", "value": "010-1234-5678", "public": True},
                        {"type": "FAX", "value": "02-123-4567", "public": True},
                    ]
                },
            },
        )
    )
    phone = next(item for item in visible.items if item["field_id"] == "MULE-P04-F05")
    assert phone["value"] == "010-1234-5678"
    assert phone["status"] == "READY"

    private = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {"title": "기타 레슨"},
                "profile": {
                    "contacts": [
                        {"type": "PHONE", "value": "010-1234-5678", "public": False}
                    ]
                },
            },
        )
    )
    phone = next(item for item in private.items if item["field_id"] == "MULE-P04-F05")
    assert phone["status"] == "NEEDS_INPUT"
    assert phone["value"] is None


def test_platform_required_categories_and_public_visibility_are_reference_bound():
    rules_by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}
    hiphopplaya = _seed("hiphopplaya")
    result = ConversionEngine(
        StaticRules([rules_by_key[hiphopplaya["homepage_url"]]])
    ).convert(
        _request(
            hiphopplaya,
            latest={
                "lesson": {
                    "title": "피아노 레슨",
                    "description": "성인 음악 레슨",
                    "keywords": ["피아노"],
                },
                "profile": {},
            },
        )
    )
    category = next(
        item for item in result.items if item["field_id"] == "HIPHOPPLAYA-P05-F01"
    )
    assert category["value"] == "음악홍보"
    assert category["status"] == "READY"

    hiphople = _seed("hiphople")
    result = ConversionEngine(
        StaticRules([rules_by_key[hiphople["homepage_url"]]])
    ).convert(_request(hiphople))
    category = next(
        item for item in result.items if item["field_id"] == "HIPHOPLE-P05.2-F01"
    )
    visibility = next(
        item for item in result.items if item["field_id"] == "HIPHOPLE-P05-F07"
    )
    assert category["value"] == "27718911"
    assert category["status"] == "READY"
    assert visibility["value"] == "PUBLIC"
    assert visibility["status"] == "READY"


def test_kmong_faq_answers_copy_in_source_row_order_without_rewriting_text():
    seed = _seed("kmong")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    latest = {
        "lesson": {
            "faq": [
                {
                    "question": "수업 장소는 어디인가요?",
                    "answer": "서울에서 진행합니다.",
                },
                {"question": "준비물이 있나요?", "answer": "악보를 준비해 주세요."},
            ]
        },
        "profile": {},
    }

    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, latest=latest)
    )
    item = next(item for item in result.items if item["field_id"] == "KMONG-P08.4-F03")

    assert item["value"] == ["서울에서 진행합니다.", "악보를 준비해 주세요."]
    assert item["status"] == "READY"
    assert [source["pointer"] for source in item["sources"]] == [
        "/latest/lesson/faq/0/answer",
        "/latest/lesson/faq/1/answer",
    ]


def test_hiphople_tags_join_keywords_in_order_without_changing_source():
    seed = _seed("hiphople")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    keywords = ["재즈", "피아노", "입문"]
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, latest={"lesson": {"keywords": keywords}, "profile": {}})
    )
    item = next(item for item in result.items if item["field_id"] == "HIPHOPLE-P05-F04")

    assert item["value"] == "재즈,피아노,입문"
    assert item["status"] == "READY"
    assert keywords == ["재즈", "피아노", "입문"]


def test_prompie_title_copies_a_unique_package_title_and_keeps_unknown_when_ambiguous():
    seed = _seed("prompie")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    converter = ConversionEngine(StaticRules([rules]))
    one_package = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "title": "전체 레슨",
                    "packages": [{"title": "기초 피아노"}],
                },
                "profile": {},
            },
        )
    )
    title = next(
        item for item in one_package.items if item["field_id"] == "PROMPIE-P18-F01"
    )
    assert title["value"] == "기초 피아노" and title["status"] == "READY"

    ambiguous = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "title": "전체 레슨",
                    "packages": [{"title": "기초 피아노"}, {"title": "고급 피아노"}],
                },
                "profile": {},
            },
        )
    )
    title = next(
        item for item in ambiguous.items if item["field_id"] == "PROMPIE-P18-F01"
    )
    assert title["value"] is None and title["status"] == "NEEDS_INPUT"
    assert any(
        entry["target"] == "PROMPIE-P18-F01"
        and entry["reason_code"] == "MAPPING_UNCONFIRMED"
        for entry in ambiguous.unresolved
    )


def test_prompie_period_copies_only_explicit_class_count():
    seed = _seed("prompie")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {"packages": [{"pricing": {"class_count": 4}}]},
                "profile": {},
            },
        )
    )
    period = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P18-F05"
    )
    assert period["value"] == "총 4회" and period["status"] == "READY"


def test_prompie_participant_category_requires_exact_non_widening_range():
    seed = _seed("prompie")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    converter = ConversionEngine(StaticRules([rules]))
    exact_private = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {"packages": [{"participants": {"min": 1, "max": 1}}]},
                "profile": {},
            },
        )
    )
    item = next(
        item for item in exact_private.items if item["field_id"] == "PROMPIE-P18-F06"
    )
    assert item["value"] == "private" and item["status"] == "READY"

    narrower_group = converter.convert(
        _request(
            seed,
            latest={
                "lesson": {"packages": [{"participants": {"min": 3, "max": 4}}]},
                "profile": {},
            },
        )
    )
    item = next(
        item for item in narrower_group.items if item["field_id"] == "PROMPIE-P18-F06"
    )
    assert item["value"] is None and item["status"] == "NEEDS_INPUT"
    assert any(
        entry["target"] == "PROMPIE-P18-F06"
        and entry["reason_code"] == "MAPPING_UNCONFIRMED"
        for entry in narrower_group.unresolved
    )


def test_prompie_location_uses_public_mode_and_region_or_meeting_place_only():
    seed = _seed("prompie")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "packages": [
                        {
                            "schedule": [
                                {
                                    "location": {
                                        "mode": "IN_PERSON",
                                        "region": "서울 마포구",
                                        "address": "비공개 상세 주소",
                                        "address_visibility": "REGION_ONLY",
                                    }
                                }
                            ]
                        }
                    ]
                },
                "profile": {},
            },
        )
    )
    location = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P18-F04"
    )

    assert location["value"] == "대면 · 서울 마포구"
    assert "비공개 상세 주소" not in location["value"]
    assert location["status"] == "READY"


def test_soomgo_social_link_fields_copy_only_explicit_role_matched_https_urls():
    seed = _seed("soomgo")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    description = (
        "홈페이지: https://teacher.example.com, "
        "Facebook: https://facebook.com/teacher, "
        "X: https://x.com/teacher, "
        "Instagram: https://instagram.com/teacher, "
        "블로그: https://blog.naver.com/teacher, "
        "카카오스토리: https://story.kakao.com/teacher"
    )
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, latest={"lesson": {}, "profile": {"description": description}})
    )
    expected = {
        "SOOMGO-P06.1-F06": "https://teacher.example.com",
        "SOOMGO-P06.1-F07": "https://facebook.com/teacher",
        "SOOMGO-P06.1-F08": "https://x.com/teacher",
        "SOOMGO-P06.1-F09": "https://instagram.com/teacher",
        "SOOMGO-P06.1-F10": "https://blog.naver.com/teacher",
        "SOOMGO-P06.1-F11": "https://story.kakao.com/teacher",
    }
    mapped = {
        item["field_id"]: item for item in result.items if item["field_id"] in expected
    }

    assert mapped.keys() == expected.keys()
    assert all(mapped[field_id]["value"] == url for field_id, url in expected.items())
    assert all(mapped[field_id]["status"] == "READY" for field_id in expected)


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
            if item.get("locator", {}).get(location) == (
                'css=select[id^="category_"]'
                if row["field_id"] == "PROMPIE-P15-F01"
                and binding["locator"] == "css=select.service-select"
                else binding["locator"]
            )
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
        "KMONG-P08.4-F03",
        "KMONG-P08.3.1-F01",
        "KMONG-P08.5-F04",
        "MULE-P04-F01",
        "MULE-P04-F05",
        "MULE-P04-F10",
        "MULE-P04-F08",
        "HIPHOPPLAYA-P05-F02",
        "HIPHOPPLAYA-P05-F01",
        "HIPHOPPLAYA-P05.1-F01",
        "HIPHOPPLAYA-P05.1-F02",
        "HIPHOPPLAYA-P05.1-F03",
        "HIPHOPPLAYA-P05.1-F04",
        "HIPHOPPLAYA-P05.1-F05",
        "HIPHOPPLAYA-P05.1-F06",
        "HIPHOPPLAYA-P05.1-F07",
        "HIPHOPPLAYA-P05.1-F08",
        "HIPHOPPLAYA-P05.1-F09",
        "HIPHOPPLAYA-P05.1-F10",
        "HIPHOPPLAYA-P05.1-F11",
        "SOOMGO-P06.1-F01",
        "SOOMGO-P06.1-F02",
        "SOOMGO-P06.1-F06",
        "SOOMGO-P06.1-F07",
        "SOOMGO-P06.1-F08",
        "SOOMGO-P06.1-F09",
        "SOOMGO-P06.1-F10",
        "SOOMGO-P06.1-F11",
        "PROMPIE-P13-F01",
        "PROMPIE-P15-F01",
        "PROMPIE-P18-F02",
        "PROMPIE-P18-F03",
        "PROMPIE-P18-F01",
        "PROMPIE-P18-F05",
        "PROMPIE-P18-F06",
        "PROMPIE-P18-F04",
        "PROMPIE-P16-F01",
        "PROMPIE-P18-F10",
        "HIPHOPLE-P05-F01",
        "HIPHOPLE-P05-F04",
        "HIPHOPLE-P05-F03",
        "HIPHOPLE-P05.2-F02",
        "HIPHOPLE-P05-F05",
        "HIPHOPLE-P05-F06",
        "HIPHOPLE-P05-F07",
        "HIPHOPLE-P05.2-F01",
    }
    assert all(
        runtime[field_id].executor
        == {"AI_ASSIST": "CODE", "USER": "USER", "CODE": "CODE"}[
            executor_by_id[field_id]["executor"]
        ]
        for field_id in runtime
        if field_id
        not in {
            "MULE-P04-F05",
            "HIPHOPPLAYA-P05-F01",
            "HIPHOPLE-P05-F07",
            "HIPHOPLE-P05.2-F01",
        }
    )
    assert runtime["MULE-P04-F05"].executor == "CODE"
    assert runtime["HIPHOPPLAYA-P05-F01"].executor == "CODE"
    assert runtime["HIPHOPLE-P05-F07"].executor == "CODE"
    assert runtime["HIPHOPLE-P05.2-F01"].executor == "CODE"


def test_optional_platform_preferences_are_skipped_without_blocking_conversion():
    user_fields = {
        "HIPHOPPLAYA-P05.1-F01",
        "HIPHOPPLAYA-P05.1-F02",
        "HIPHOPPLAYA-P05.1-F03",
        "HIPHOPPLAYA-P05.1-F04",
        "HIPHOPPLAYA-P05.1-F05",
        "HIPHOPPLAYA-P05.1-F06",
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
            assert item["status"] == "NOT_CONVERTED"
            assert not any(
                unresolved["target"] == item["field_id"]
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
        if item["locator"]["fixed"] == 'css=select[id^="category_"]'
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

    assert ai.calls == []
    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["value"] == "음악" and mapped["status"] == "READY"


def test_mule_category_code_uses_reference_choices_despite_null_scalar_type():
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
    assert category["status"] == "READY"
    assert category["value"] == "건반/피아노"
    assert ai.calls == []


def test_mule_category_code_uses_only_pinned_reference_choice_labels():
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
    assert category["value"] == "건반/피아노"
    assert category["status"] == "READY"
    assert ai.calls == []
    assert {source["pointer"] for source in category["sources"]} == {
        "/latest/lesson/keywords/0",
        "/latest/lesson/title",
        "/latest/lesson/description",
    }


def test_prompie_category_code_holds_when_pinned_reference_has_no_choices():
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
        if item["locator"]["fixed"] == 'css=select[id^="category_"]'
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


def test_prompie_purpose_and_level_use_only_explicit_package_keywords():
    seed = _seed("prompie")
    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    request = _request(
        seed,
        latest={
            "lesson": {
                "packages": [
                    {
                        "description": "취미로 시작하는 피아노 레슨",
                        "participants": {"description": "초급 학습자"},
                    }
                ]
            },
            "profile": {},
        },
    )
    result = ConversionEngine(StaticRules([rules])).convert(request)
    mapped = {item["field_id"]: item for item in result.items}

    assert mapped["PROMPIE-P18-F02"]["value"] == "취미"
    assert mapped["PROMPIE-P18-F02"]["status"] == "READY"
    assert mapped["PROMPIE-P18-F03"]["value"] == "초급"
    assert mapped["PROMPIE-P18-F03"]["status"] == "READY"

    ambiguous = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "packages": [{"description": "취미와 입시를 위한 피아노 레슨"}]
                },
                "profile": {},
            },
        )
    )
    ambiguous_item = next(
        item for item in ambiguous.items if item["field_id"] == "PROMPIE-P18-F02"
    )
    assert ambiguous_item["status"] == "NEEDS_INPUT"


def test_material_assignments_preserve_input_order_and_use_targets():
    materials = [
        {
            "url": "https://files.test/manual.pdf",
            "targets": ["/latest/lesson"],
            "media_type": "application/pdf",
            "size_bytes": 100,
        },
        {
            "url": "https://files.test/cover.png",
            "targets": ["/latest/lesson/packages/0"],
            "media_type": "image/png",
            "size_bytes": 1000,
        },
        {
            "url": "https://files.test/extra.webp",
            "targets": ["/latest/lesson"],
            "media_type": "image/webp",
            "size_bytes": 2000,
        },
        {
            "url": "https://files.test/profile.png",
            "targets": ["/latest/profile"],
            "media_type": "image/png",
            "size_bytes": 1000,
        },
    ]
    mule = _seed("mule")
    mule_rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == mule["homepage_url"]
    )
    mule_result = ConversionEngine(StaticRules([mule_rules])).convert(
        _request(mule, materials=materials)
    )
    main_image = next(
        item for item in mule_result.items if item["field_id"] == "MULE-P04-F08"
    )
    assert main_image["value"] == "https://files.test/cover.png"
    assert main_image["sources"] == [
        {"pointer": "/materials/1/url", "quote": "https://files.test/cover.png"}
    ]

    hiphople = _seed("hiphople")
    hiphople_rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == hiphople["homepage_url"]
    )
    hiphople_result = ConversionEngine(StaticRules([hiphople_rules])).convert(
        _request(hiphople, materials=materials)
    )
    attachments = next(
        item for item in hiphople_result.items if item["field_id"] == "HIPHOPLE-P05-F03"
    )
    assert attachments["value"] == [
        "https://files.test/manual.pdf",
        "https://files.test/cover.png",
        "https://files.test/extra.webp",
    ]


def test_price_and_prompie_composition_use_one_package_without_guessing():
    package = {
        "description": "초급 기타 레슨",
        "curriculum": {"items": [{"title": "기초 코드", "description": "메이저 코드"}]},
        "participants": {"description": "초급 학습자"},
        "schedule": [],
        "preparations": ["기타"],
        "pricing": {
            "amount": 30000,
            "price_time_unit": "PER_CLASS",
            "minutes_per_class": 60,
            "class_count": 4,
            "tax_included": True,
        },
    }
    hiphople = _seed("hiphople")
    hiphople_rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == hiphople["homepage_url"]
    )
    price_result = ConversionEngine(StaticRules([hiphople_rules])).convert(
        _request(hiphople, latest={"lesson": {"packages": [package]}, "profile": {}})
    )
    price = next(
        item for item in price_result.items if item["field_id"] == "HIPHOPLE-P05.2-F02"
    )
    assert price["value"] == "회당 30,000원 · 회당 60분 · 총 4회 · 부가세 포함"

    prompie = _seed("prompie")
    prompie_rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == prompie["homepage_url"]
    )
    composed = ConversionEngine(StaticRules([prompie_rules])).convert(
        _request(
            prompie,
            latest={
                "lesson": {
                    "description": "개인 맞춤 레슨으로 기초 코드부터 실전 연주까지 단계별로 배우는 과정입니다.",
                    "packages": [package],
                },
                "profile": {},
            },
        )
    )
    intro = next(
        item for item in composed.items if item["field_id"] == "PROMPIE-P16-F01"
    )
    details = next(
        item for item in composed.items if item["field_id"] == "PROMPIE-P18-F10"
    )
    assert (
        "레슨 소개: 개인 맞춤 레슨으로 기초 코드부터 실전 연주까지 단계별로 배우는 과정입니다."
        in intro["value"]
    )
    assert "준비물:" not in intro["value"]
    assert "가격: 회당 30,000원" in details["value"]
    assert "준비물: 기타" in details["value"]


def test_kmong_package_setting_uses_only_the_observed_conditional_off_action():
    seed = _seed("kmong")
    rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == seed["homepage_url"]
    )
    one = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed, latest={"lesson": {"packages": [{"title": "기본"}]}, "profile": {}}
        )
    )
    setting = next(
        item for item in one.items if item["field_id"] == "KMONG-P08.3.1-F01"
    )
    assert setting["value"] is False
    assert setting["requires"] == [
        {
            "target": {"locator": "css=#package-type-switch", "property": "checked"},
            "expected": True,
        }
    ]
    assert setting["status"] == "READY"

    multiple = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            latest={
                "lesson": {
                    "packages": [{"title": "A"}, {"title": "B"}, {"title": "C"}]
                },
                "profile": {},
            },
        )
    )
    held = next(
        item for item in multiple.items if item["field_id"] == "KMONG-P08.3.1-F01"
    )
    assert held["status"] == "NEEDS_INPUT"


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
        if item["locator"]["fixed"] == 'css=select[id^="category_"]'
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
