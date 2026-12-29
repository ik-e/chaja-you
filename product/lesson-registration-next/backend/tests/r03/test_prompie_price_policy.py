"""Prompie single private curriculum fee has no VAT or group selection."""

from copy import deepcopy

import pytest

from app.services.preparation.engine import (
    ConversionEngine,
    FormConversionInput,
    StaticRules,
    TransformError,
    UnresolvedMapping,
    _prompie_single_price,
)
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.r03.test_platform_full_form_preview import _normal_package
from tests.test_backend_candidate_conversion import _request, _seed


@pytest.mark.parametrize("extra", [
    {},
    {"tax_included": False},
    {"tax_included": True, "price_group_scope": "PER_PERSON"},
    {"price_group_scope": "PER_GROUP"},
])
def test_private_fee_same_amount_without_tax_or_group_gate(extra):
    package = _normal_package()
    package["pricing"] = {
        "amount": 65000,
        "price_time_unit": "PER_CLASS",
        "minutes_per_class": 90,
        "class_count": 4,
        **extra,
    }
    original = deepcopy(package)
    latest = {"lesson": {"title": "Fixture", "description": package["description"], "packages": [package]}}
    req = _request(_seed("prompie"), latest=latest)
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    result = engine.convert_form(latest, req.snapshot.platform_id, snapshot=req.snapshot)
    by_id = {item["field_id"]: item for item in result.items}
    assert by_id["PROMPIE-P18-F08"]["status"] == "READY"
    assert by_id["PROMPIE-P18-F08"]["value"] == "65000"
    assert by_id["PROMPIE-P18-F07"]["value"] == "90\ubd84"
    assert package == original


def test_unbounded_participant_range_does_not_block_independent_total_price_math():
    package = {
        "participants": {"min": 1, "max": None},
        "pricing": {"amount": 150000, "price_time_unit": "TOTAL", "class_count": 4,
                    "minutes_per_class": 90, "price_group_scope": "PER_PERSON"},
    }
    assert _prompie_single_price([[package]]) == "37500"
    with pytest.raises(UnresolvedMapping, match="participant range"):
        from app.services.preparation.engine import _participant_category
        _participant_category([[package["participants"]]])


def test_w01_recruitment_supplement_uses_pinned_choice_independently_of_price():
    seed = _seed("prompie")
    package = _normal_package()
    package["participants"] = {"min": 1, "max": None}
    package["pricing"] = {"amount": 150000, "price_time_unit": "TOTAL", "class_count": 4,
                          "minutes_per_class": 90, "price_group_scope": "PER_PERSON"}
    latest = {"lesson": {"title": "Fixture", "description": package["description"], "packages": [package]}}
    request = _request(seed, latest=latest)
    rules = next(r for r in candidate_rule_sets() if r.platform_key == seed["homepage_url"])
    engine = ConversionEngine(StaticRules([rules]))
    before = engine.convert_form(latest, request.snapshot.platform_id, snapshot=request.snapshot)
    assert any(u["target"] == "PROMPIE-P18-F06" for u in before.unresolved)
    assert any(i["field_id"] == "PROMPIE-P18-F08" and i["value"] == "37500" for i in before.items)
    after = engine.convert_form(latest, request.snapshot.platform_id, snapshot=request.snapshot,
                                supplement={"PROMPIE-P18-F06": "private"})
    assert not any(u["target"] == "PROMPIE-P18-F06" for u in after.unresolved)
    category = next(i for i in after.items if i["field_id"] == "PROMPIE-P18-F06")
    assert category["value"] == "private" and category["produced_by"] == "USER"


@pytest.mark.parametrize("participants", [{"min": 1, "max": 2}, {}, {"min": True, "max": 1}])
def test_participant_range_does_not_change_price_calculation(participants):
    assert _prompie_single_price([[{"participants": participants,
        "pricing": {"amount": 65000, "price_time_unit": "PER_CLASS"}}]]) == "65000"


@pytest.mark.parametrize("extra", [{"tax_included": "false"}, {"price_group_scope": "UNSUPPORTED"}])
def test_invalid_explicit_optional_type_still_blocks_fee(extra):
    with pytest.raises(TransformError):
        _prompie_single_price([[{"participants": {"min": 1, "max": 1}, "pricing": {"amount": 65000, "price_time_unit": "PER_CLASS", **extra}}]])


def test_unchanged_preserved_f10_skips_rechecking_but_changed_private_text_stays_blocked():
    seed = _seed("prompie")
    rules = next(r for r in candidate_rule_sets() if r.platform_key == seed["homepage_url"])
    package = _normal_package()
    sensitive = "연락은 teacher@example.com으로 주세요"
    package["description"] = sensitive
    latest = {"lesson": {"title": "Fixture", "description": sensitive, "packages": [package]}}
    engine = ConversionEngine(StaticRules([rules]))
    latest["lesson"]["platform_source"]={"prompie":{"PROMPIE-P18-F10":sensitive}}
    request = FormConversionInput(latest, 2, _request(seed).snapshot,
                                  preserved_form={"PROMPIE-P18-F10": sensitive})
    kept = next(i for i in engine._convert(request).items if i["field_id"] == "PROMPIE-P18-F10")
    assert kept["status"] in ("READY", "NEEDS_CONFIRM") and kept["value"] == sensitive
    changed_latest = {"lesson": {"title": "Fixture", "description": sensitive, "packages": [package]}}
    changed_result=engine._convert(FormConversionInput(changed_latest, 2, request.snapshot))
    changed = next(i for i in changed_result.items if i["field_id"] == "PROMPIE-P18-F10")
    assert changed["status"] == "NEEDS_INPUT"
    assert any(u["target"]=="PROMPIE-P18-F10" and u["reason_code"]=="PRIVATE_INFO_BLOCKED"
               for u in changed_result.unresolved), changed_result.unresolved
