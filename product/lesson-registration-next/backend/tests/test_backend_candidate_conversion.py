"""R01 integration tests for the first Reference-bound W01 candidate rules."""

import json
from pathlib import Path
from uuid import uuid4

from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot, SupportFacts
from app.schemas.contract import CONTRACT

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "app" / "adapters" / "platform_seed" / "references"
REPO = ROOT.parents[2]


def test_kmong_user_test_fixture_matches_lesson_content_contract():
    fixture_path = ROOT / "tests" / "fixtures" / "kmong-lesson-fixture.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    CONTRACT.validate_component("DB_Lesson_Content", fixture)

    seed = _seed("kmong")
    rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == seed["homepage_url"]
    )
    cover_url = "https://materials.example.test/cover.jpg"
    converted = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            purpose=Purpose.UPDATE,
            latest={**fixture, "profile": {}},
            materials=[
                {"url": cover_url, "media_type": "image/jpeg", "targets": ["/latest/lesson"], "size_bytes": 10000, "width": 1000, "height": 800},
                {"url": "https://materials.example.test/video.mp4", "media_type": "video/mp4",
                 "targets": ["/latest/lesson"], "size_bytes": 1000},
                {"url": "https://materials.example.test/package.jpg", "media_type": "image/jpeg",
                 "targets": ["/latest/lesson/packages/0"], "width": 1000, "height": 800},
            ],
        )
    )
    fields = {item["field_id"]: item for item in converted.items}
    assert converted.readiness == "READY_FOR_APPROVAL", converted.unresolved
    expected = {
        "KMONG-P08.3.1-F01": True,
        "KMONG-P08.2-F03": [cover_url],
        "KMONG-P08.2-F04": ["https://materials.example.test/package.jpg"],
        "KMONG-P08.2-F05": ["https://materials.example.test/video.mp4"],
        "KMONG-P08.4-F06": ["서술형"] * 3,

        "KMONG-P08.2.1-F01": True,
        "KMONG-P08.2.1-F02": True,
        "KMONG-P08.2.1-F03": "관악/동작",
        "KMONG-P08.2.1-F04": "서울대",
        "KMONG-P08.4-F02": [row["question"] for row in fixture["lesson"]["faq"]],
        "KMONG-P08.4-F03": [row["answer"] for row in fixture["lesson"]["faq"]],
    }
    for key, value in expected.items():
        assert fields[key]["status"] == "READY", fields[key]
        assert fields[key]["value"] == value
    assert fields["KMONG-P08.2.1-F05"]["status"] == "NOT_CONVERTED"
    assert fields["KMONG-P08.2-F03"]["sources"][0]["pointer"] == "/materials/0/url"
    assert fields["KMONG-P08.2-F01"]["value"] == fixture["lesson"]["description"]
    assert fields["KMONG-P08.2-F01"]["status"] == "READY"
    assert fields["KMONG-P08.2-F02"]["value"] == "개인레슨"
    assert fields["KMONG-P08.2-F06"]["value"] != fixture["lesson"]["notice"]
    for package in fixture["lesson"]["packages"]:
        assert package["title"] in fields["KMONG-P08.2-F06"]["value"]
        for row in package["curriculum"]["items"]:
            assert row["title"] in fields["KMONG-P08.2-F06"]["value"]
    assert fields["KMONG-P08.2-F07"]["status"] == "READY"
    assert fields["KMONG-P08.3.1-F02"]["value"] == [
        package["title"] for package in fixture["lesson"]["packages"]
    ]
    assert fields["KMONG-P08.3.1-F03"]["value"] == [
        package["description"] for package in fixture["lesson"]["packages"]
    ]
    assert fields["KMONG-P08.3.1-F04"]["value"] == [150000, 250000, 350000]
    assert fields["KMONG-P08.3.1-F05"]["value"] == [30, 30, 30]
    assert fields["KMONG-P08.3.1-F06"]["value"] == [0, 0, 0]
    assert fields["KMONG-P08.3.1-F07"]["value"] == [60, 90, 120]
    assert fields["KMONG-P08.3.1-F08"]["value"] == [4, 4, 4]
    assert fields["KMONG-P08.3.1-F10"]["value"] == [True, True, True]
    assert fields["KMONG-P08.5-F01"]["value"] == [
        "입문자", "직접 녹음하려는 분", "자작곡/발매 도전자", "혼자 작업하다 피드백이 필요한 분"
    ]
    assert fields["KMONG-P08.5-F02"]["value"] == [
        "카피랩·녹음", "딕션·박자·리듬 1:1", "자작곡·랩 메이킹", "녹음·믹싱·마스터링·제작"
    ]
    assert fields["KMONG-P08.5-F03"]["value"] == [
        "참고 래퍼/곡", "가사·자작곡 파일", "편한 복장·개인 이어폰", "별도 장비 불필요"
    ]
    assert fields["KMONG-P08.4-F03"]["value"] == [
        faq["answer"] for faq in fixture["lesson"]["faq"]
    ]

    unspecified = json.loads(json.dumps(fixture, ensure_ascii=False))
    for package in unspecified["lesson"]["packages"]:
        package["pricing"]["note"] = "작업 기간 30일 · 수정 0회"
    unspecified_result = ConversionEngine(StaticRules([rules])).convert(
        _request(seed, purpose=Purpose.UPDATE, latest={**unspecified, "profile": {}})
    )
    classroom = next(
        item for item in unspecified_result.items if item["field_id"] == "KMONG-P08.3.1-F10"
    )
    assert classroom["status"] == "NEEDS_INPUT"

    lesson = fixture["lesson"]
    assert len(lesson["packages"]) == 3
    assert [package["pricing"]["amount"] for package in lesson["packages"]] == [
        150000,
        250000,
        350000,
    ]
    assert all(len(package["curriculum"]["items"]) == 4 for package in lesson["packages"])


def _seed(platform: str):
    return json.loads((SEEDS / f"{platform}.json").read_text(encoding="utf-8"))


def _request(seed, *, reference=None, latest=None, materials=None, purpose=Purpose.CREATE):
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
        purpose=purpose,
        latest=latest
        or {"lesson": {"title": "파이썬 기초 입문 과정 소개"}, "profile": {}},
        materials=[] if materials is None else materials,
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
        assert result.unresolved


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
        request = _request(seed, purpose=Purpose.UPDATE, latest={"lesson": {}, **facts[name]})
        engine = ConversionEngine(StaticRules([by_key[seed["homepage_url"]]]))
        result = (engine.convert_prompie_profile_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot)
                  if name == "prompie" else engine.convert_form(
                      request.latest, request.snapshot.platform_id, snapshot=request.snapshot, materials=request.materials))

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
    assert category["value"] == "홍보"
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
        _request(seed, latest=latest, purpose=Purpose.UPDATE)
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
            purpose=Purpose.CREATE,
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
            purpose=Purpose.CREATE,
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
            purpose=Purpose.CREATE,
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
    request = _request(seed, purpose=Purpose.UPDATE, latest={"lesson": {}, "profile": {"description": description}})
    # The converter is operation-independent; the UPDATE preparation separately
    # requires observed previous values and a proven writable binding.
    engine = ConversionEngine(StaticRules([rules]))
    result = engine.convert_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot)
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
    assert all(mapped[field_id]["status"] == "READY" for field_id in expected), {
        field_id: (mapped[field_id]["status"], mapped[field_id].get("reason_codes"))
        for field_id in expected
    }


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


def test_current_runtime_mappings_match_all_six_pinned_references():
    # Historical planning catalogs are not the current product contract. Check
    # each live mapping against the current native Reference instead of frozen counts.
    from app.services.preparation.engine import _reference_input_action
    seeds = [_seed(name) for name in ("kmong", "mule", "hiphopplaya", "soomgo", "prompie", "hiphople")]
    rules = {entry.platform_key: entry.rules for entry in candidate_rule_sets()}
    assert set(rules) == {seed["homepage_url"] for seed in seeds}
    components = json.loads((ROOT / "app/schemas/openapi-v17.5.json").read_text(encoding="utf-8"))["components"]["schemas"]
    def dereference(schema):
        while "$ref" in schema:
            schema = components[schema["$ref"].rsplit("/", 1)[-1]]
        return schema
    def common_path_exists(path):
        def walk(schema,segments):
            schema=dereference(schema)
            if not segments:return True
            if "oneOf" in schema:return any(walk(branch,segments) for branch in schema["oneOf"])
            segment,*rest=segments
            array=segment.endswith("[]")
            key=segment[:-2] if array else segment
            if key not in schema.get("properties",{}):return False
            child=dereference(schema["properties"][key])
            if array:
                if child.get("type")!="array":return False
                child=child["items"]
            return walk(child,rest)
        return walk(components["DB_Lesson_Content"],path.strip("/").split("/"))
    for seed in seeds:
        entries = rules[seed["homepage_url"]]
        assert entries and len({r.field_id for r in entries}) == len(entries)
        for row in entries:
            assert row.executor in {"CODE", "USER"}, row.field_id
            assert _reference_input_action(seed["reference"], row.binding,
                package_setting=row.transform == "kmong_package_setting") is not None, row.field_id
            assert all(common_path_exists(path) for path in row.lesson_paths), row.field_id
            if row.executor == "USER":
                assert not row.required, row.field_id
            if row.executor == "CODE":
                assert row.lesson_paths or row.transform in {"kmong_cover_images", "kmong_detail_images", "kmong_videos",
                    "first_lesson_image", "ordered_lesson_files", "soomgo_profile_photos", "soomgo_youtube_urls"}, row.field_id
    assert all(r.executor == "USER" for r in rules["https://soomgo.com"] if r.field_id.startswith("SOOMGO-PREF-"))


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
            purpose=Purpose.UPDATE,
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
            purpose=Purpose.UPDATE,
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
            purpose=Purpose.UPDATE,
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


def test_kmong_three_package_form_fields_keep_package_order_and_parse_labeled_note():
    seed = _seed("kmong")
    rules = {rules.platform_key: rules for rules in candidate_rule_sets()}[
        seed["homepage_url"]
    ]
    packages = [
        {
            "title": "취미 입문 랩레슨",
            "description": "주 1회 60분, 월 4회. 랩 기초·카피랩·녹음 중심.",
            "pricing": {
                "amount": 150000,
                "price_time_unit": "TOTAL",
                "tax_included": True,
                "minutes_per_class": 60,
                "class_count": 4,
                "note": "작업 기간 30일 · 수정 0회",
            },
        },
        {
            "title": "실전 녹음 레슨",
            "description": "주 1회 90분, 월 4회. 실전 녹음·피드백·자작곡 중심.",
            "pricing": {
                "amount": 250000,
                "price_time_unit": "TOTAL",
                "tax_included": True,
                "minutes_per_class": 90,
                "class_count": 4,
                "note": "작업 기간 30일 · 수정 0회",
            },
        },
        {
            "title": "음원 제작 발매반",
            "description": "주 1회 120분, 월 4회. 자작곡·음원 제작 방향 심화.",
            "pricing": {
                "amount": 350000,
                "price_time_unit": "TOTAL",
                "tax_included": True,
                "minutes_per_class": 120,
                "class_count": 4,
                "note": "작업 기간 30일 · 수정 0회",
            },
        },
    ]

    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            purpose=Purpose.UPDATE,
            latest={"lesson": {"title": "랩 레슨", "packages": packages}, "profile": {}},
        )
    )
    mapped = {item["field_id"]: item for item in result.items}

    expected = {
        "KMONG-P08.3.1-F02": [package["title"] for package in packages],
        "KMONG-P08.3.1-F03": [package["description"] for package in packages],
        "KMONG-P08.3.1-F04": [150000, 250000, 350000],
        "KMONG-P08.3.1-F05": [30, 30, 30],
        "KMONG-P08.3.1-F06": [0, 0, 0],
        "KMONG-P08.3.1-F07": [60, 90, 120],
        "KMONG-P08.3.1-F08": [4, 4, 4],
    }
    assert all(mapped[field_id]["status"] == "READY" for field_id in expected), {
        field_id: (mapped[field_id]["status"], mapped[field_id].get("reason_codes"))
        for field_id in expected
    }
    assert {field_id: mapped[field_id]["value"] for field_id in expected} == expected
    assert all(mapped[field_id]["repeated"] is True for field_id in expected)

    missing_middle_price = json.loads(json.dumps(packages, ensure_ascii=False))
    del missing_middle_price[1]["pricing"]["amount"]
    misaligned = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            purpose=Purpose.UPDATE,
            latest={"lesson": {"title": "랩 레슨", "packages": missing_middle_price}, "profile": {}},
        )
    )
    price = next(item for item in misaligned.items if item["field_id"] == "KMONG-P08.3.1-F04")
    assert price["status"] == "CONFLICT"
    assert any(
        row["target"] == "KMONG-P08.3.1-F04" and row["reason_code"] == "FORMAT_INVALID"
        for row in misaligned.unresolved
    )


def test_kmong_description_preparation_and_curriculum_keep_explicit_order_without_repeats():
    seed = _seed("kmong")
    rules = {rules.platform_key: rules for rules in candidate_rule_sets()}[
        seed["homepage_url"]
    ]
    description = (
        "서울대입구 인근 프라이빗 작업실에서 진행하는 1:1 랩 레슨입니다. "
        "랩 입문과 취미부터 음원 발매를 목표로 하는 분까지 개인 목표에 맞춰 수업합니다. "
        "발성·박자·딕션·플로우 교정, 자작곡 멜로디와 가사 피드백, 녹음 디렉팅을 진행합니다."
    )
    preparation = "참고곡이나 작업 중인 가사, 원하는 목표를 준비해 주세요. 별도 장비 없이 방문할 수 있습니다."
    items = [
        {"title": f"{index}회차", "description": value}
        for index, value in enumerate(
            [
                "카피랩·첫 녹음·목표 설정",
                "톤·리듬·발음 반복 녹음",
                "플로우·가사·자작곡",
                "작업물 녹음 및 피드백",
            ],
            start=1,
        )
    ]
    package = {
        "title": "취미 입문 랩레슨",
        "preparations": [preparation],
        "curriculum": {"items": items},
    }
    result = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed,
            purpose=Purpose.UPDATE,
            latest={"lesson": {"title": "랩 레슨", "description": description, "packages": [package]}, "profile": {}},
        )
    )
    mapped = {item["field_id"]: item for item in result.items}

    assert mapped["KMONG-P08.2-F01"]["value"] == description
    assert mapped["KMONG-P08.2-F01"]["status"] == "READY"
    assert mapped["KMONG-P08.2-F07"]["value"] == preparation
    assert mapped["KMONG-P08.2-F07"]["status"] == "READY"
    assert mapped["KMONG-P08.5-F04"]["value"] == [
        f"{index}회차 수업 내용 · {item['description']}"
        for index, item in enumerate(items, start=1)
    ]
    assert mapped["KMONG-P08.5-F04"]["status"] == "READY", mapped["KMONG-P08.5-F04"]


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
        if item["locator"]["fixed"] == "css=select#category_2"
    )
    item["actions"][0]["constraints"][0]["value"]["values"].append({"label": "새 분류"})


    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    engine = ConversionEngine(StaticRules([rules]))
    request = (
        _request(
            seed,
            purpose=Purpose.UPDATE,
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

    result = engine.convert_prompie_profile_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot)

    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["value"] == "음악" and mapped["status"] == "READY"


def test_mule_category_code_uses_reference_choices_despite_null_scalar_type():
    seed = _seed("mule")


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


    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    result = ConversionEngine(StaticRules([rules])).convert(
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
        if item["locator"]["fixed"] == "css=select#category_2"
    )
    item["actions"][0]["constraints"] = []


    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    engine = ConversionEngine(StaticRules([rules]))
    request = (
        _request(
            seed,
            purpose=Purpose.UPDATE,
            reference=reference,
            latest={
                "lesson": {"title": "음악", "description": "피아노"},
                "profile": {},
            },
        )
    )

    result = engine.convert_prompie_profile_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot)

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
    request = _request(
            prompie,
            latest={
                "lesson": {
                    "description": "개인 맞춤 레슨으로 기초 코드부터 실전 연주까지 단계별로 배우는 과정입니다.",
                    "packages": [package],
                },
                "profile": {},
            },
        )
    composed = ConversionEngine(StaticRules([prompie_rules])).convert_form(
        request.latest, request.snapshot.platform_id, snapshot=request.snapshot, materials=request.materials
    )
    shared = ConversionEngine(StaticRules([prompie_rules])).convert_prompie_profile_form(
        request.latest, request.snapshot.platform_id, snapshot=request.snapshot
    )
    intro = next(item for item in shared.items if item["field_id"] == "PROMPIE-P16-F01")
    assert not any(x["field_id"] == "PROMPIE-P16-F01" for x in composed.items)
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


def test_kmong_package_setting_uses_the_matching_conditional_action():
    seed = _seed("kmong")
    rules = next(
        rules
        for rules in candidate_rule_sets()
        if rules.platform_key == seed["homepage_url"]
    )
    one = ConversionEngine(StaticRules([rules])).convert(
        _request(
            seed, purpose=Purpose.UPDATE,
            latest={"lesson": {"packages": [{"title": "기본"}]}, "profile": {}}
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
            purpose=Purpose.UPDATE,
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
    assert held["status"] == "READY"
    assert held["value"] is True
    assert held["requires"] == [
        {
            "target": {"locator": "css=#package-type-switch", "property": "checked"},
            "expected": False,
        }
    ]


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
        if item["locator"]["fixed"] == "css=select#category_2"
    )
    item["locator"]["fixed"] = "css=#changed-category"


    rules = next(
        rule_set
        for rule_set in candidate_rule_sets()
        if rule_set.platform_key == seed["homepage_url"]
    )
    engine = ConversionEngine(StaticRules([rules]))
    request = (
        _request(
            seed,
            purpose=Purpose.UPDATE,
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

    result = engine.convert_prompie_profile_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot)

    mapped = next(
        item for item in result.items if item["field_id"] == "PROMPIE-P15-F01"
    )
    assert mapped["status"] == "HOLD"
    assert [
        unresolved["reason_code"]
        for unresolved in result.unresolved
        if unresolved["target"] == "PROMPIE-P15-F01"
    ] == ["REFERENCE_BINDING_MISSING"]

def test_kmong_duration_step_rejection_explains_reference_minutes():
    seed = _seed("kmong")
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    fixture = json.loads((ROOT / "tests" / "fixtures" / "kmong-lesson-fixture.json").read_text(encoding="utf8"))
    fixture["lesson"]["packages"][0]["pricing"]["minutes_per_class"] = 50
    req = _request(seed, latest=fixture, purpose=Purpose.CREATE)
    result = engine.convert_form(fixture, 1, snapshot=req.snapshot)
    errors = [e for e in result.unresolved if e["target"] == "KMONG-P08.3.1-F07"]
    assert errors and errors[0]["reason_code"] == "NUMBER_OUT_OF_RANGE"
    assert "15\ubd84 \ub2e8\uc704" in errors[0]["detail"], errors
    fixture["lesson"]["packages"][0]["pricing"]["minutes_per_class"] = 45
    valid = engine.convert_form(fixture, 1, snapshot=req.snapshot)
    assert not any(e["target"] == "KMONG-P08.3.1-F07" for e in valid.unresolved)


def test_kmong_preparation_guide_and_short_item_are_independent_native_inputs():
    seed = _seed("kmong")
    rules = next(r for r in candidate_rule_sets() if r.platform_key == seed["homepage_url"])
    guide = "온라인 레슨 전 음향 장비와 가사를 확인하고 접속 가능한 조용한 장소에서 수업을 기다려 주세요. 사전에 연습한 내용을 정리합니다."
    short = "마이크와 이어폰"
    lesson = {"lesson":{"title":"랩 레슨", "platform_source":{"kmong":{"common_preparation":guide}},
                        "packages":[{"title":"기초", "preparations":[short]}]}}
    response = ConversionEngine(StaticRules([rules])).prepare_entire_form(_request(seed, latest=lesson))
    fields = {i['field_id']: i for i in response.items}
    assert fields['KMONG-P08.2-F07']['value'] == guide
    assert fields['KMONG-P08.2-F07']['status'] == 'READY'
    assert fields['KMONG-P08.5-F03']['value'] == [short]
    assert fields['KMONG-P08.5-F03']['status'] == 'READY'
