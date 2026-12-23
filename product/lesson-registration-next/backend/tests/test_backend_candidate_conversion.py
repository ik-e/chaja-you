"""R01 integration tests for the first Reference-bound W01 candidate rules."""
import json
from pathlib import Path
from uuid import uuid4

from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot, SupportFacts

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "app" / "adapters" / "platform_seed" / "references"


def _seed(platform: str):
    return json.loads((SEEDS / f"{platform}.json").read_text(encoding="utf-8"))


def _request(seed, *, reference=None, latest=None):
    ref = seed["reference"] if reference is None else reference
    snapshot = ReferenceSnapshot(
        platform_id=1, row_id=1, version=ref["version"], digest="fixture", reference=ref,
        homepage_url=seed["homepage_url"],
    )
    return ConversionRequest(
        account_id=7, lesson_id=uuid4(), purpose=Purpose.CREATE,
        latest=latest or {"lesson": {"title": "파이썬 기초 입문 과정 소개"}, "profile": {}}, materials=[],
        snapshot=snapshot, support=SupportFacts("supported", None),
    )


def test_candidate_title_rules_are_bound_to_seed_input_and_reference_constraints():
    seeds = {name: _seed(name) for name in ("kmong", "mule", "hiphopplaya", "hiphople")}
    by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}

    for seed in seeds.values():
        result = ConversionEngine(StaticRules([by_key[seed["homepage_url"]]])).convert(_request(seed))
        mapped = [item for item in result.items if item["field_name"] == "제목"]

        assert len(mapped) == 1
        assert mapped[0]["value"] == "파이썬 기초 입문 과정 소개"
        assert mapped[0]["status"] == "READY"
        assert mapped[0]["constraint_results"]
        assert all(item["result"] == "PASS" for item in mapped[0]["constraint_results"])
        assert result.readiness == "PREVIEW_ONLY"
        assert any(item["reason_code"] == "HOLD_RULE" for item in result.unresolved)


def test_candidate_profile_copy_rules_are_bound_and_use_explicit_profile_paths():
    seeds = {name: _seed(name) for name in ("soomgo", "prompie")}
    by_key = {rules.platform_key: rules for rules in candidate_rule_sets()}
    facts = {
        "soomgo": {
            "profile": {"activity_name": "피아노 강사", "summary": "성인 피아노 레슨"},
            "expected": {"SOOMGO-P06.1-F01": "피아노 강사", "SOOMGO-P06.1-F02": "성인 피아노 레슨"},
        },
        "prompie": {
            "profile": {"description": "초보부터 성인까지 개인별 진도에 맞춰 진행하는 온라인 피아노 레슨 안내입니다. " * 3},
            "expected": {"PROMPIE-P13-F01": "초보부터 성인까지 개인별 진도에 맞춰 진행하는 온라인 피아노 레슨 안내입니다. " * 3},
        },
    }

    for name, seed in seeds.items():
        result = ConversionEngine(StaticRules([by_key[seed["homepage_url"]]])).convert(
            _request(seed, latest={"lesson": {}, **facts[name]}))

        mapped = {item["field_id"]: item for item in result.items
                  if item["field_id"] in facts[name]["expected"]}
        assert mapped.keys() == facts[name]["expected"].keys()
        assert all(mapped[field_id]["status"] == "READY"
                   and mapped[field_id]["value"] == value
                   for field_id, value in facts[name]["expected"].items())
        assert result.readiness == ("READY_FOR_APPROVAL" if name == "prompie" else "PREVIEW_ONLY")


def test_reference_input_added_after_candidate_mapping_keeps_w01_preview_only():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(page for page in reference["pages"] if page["page_url"] == "https://kmong.com/my-gigs/new")
    page["items"].append({
        "locator": {"fixed": "css=#new-required-field"},
        "actions": [{"type": "INPUT", "value_type": "string", "constraints": [{"kind": "value_required", "value": True}]}],
    })

    rules = next(rule_set for rule_set in candidate_rule_sets() if rule_set.platform_key == seed["homepage_url"])
    result = ConversionEngine(StaticRules([rules])).convert(_request(seed, reference=reference))

    assert result.readiness == "PREVIEW_ONLY"
    assert any(unresolved.get("target", "").startswith("UNMAPPED_INPUT:") for unresolved in result.unresolved)


def test_changed_or_missing_reference_binding_is_held():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(page for page in reference["pages"] if page["page_url"] == "https://kmong.com/my-gigs/new")
    page["items"][0]["locator"]["fixed"] = "css=#different-title"

    rules = next(rule_set for rule_set in candidate_rule_sets() if rule_set.platform_key == seed["homepage_url"])
    result = ConversionEngine(StaticRules([rules])).convert(_request(seed, reference=reference))

    assert result.readiness == "PREVIEW_ONLY"
    assert result.items[0]["status"] == "HOLD"
    assert result.unresolved[0]["reason_code"] == "REFERENCE_BINDING_MISSING"


def test_pinned_reference_constraint_change_is_applied_to_candidate():
    seed = _seed("kmong")
    reference = json.loads(json.dumps(seed["reference"], ensure_ascii=False))
    page = next(page for page in reference["pages"] if page["page_url"] == "https://kmong.com/my-gigs/new")
    page["items"][0]["actions"][0]["constraints"] = [
        {"kind": "string_length", "value": {"max": 5}},
    ]

    rules = next(rule_set for rule_set in candidate_rule_sets() if rule_set.platform_key == seed["homepage_url"])
    result = ConversionEngine(StaticRules([rules])).convert(_request(seed, reference=reference))

    assert result.items[0]["status"] == "CONFLICT"
    assert result.items[0]["constraint_results"] == [{"kind": "string_length", "result": "FAIL"}]
    assert result.readiness == "NOT_READY"

