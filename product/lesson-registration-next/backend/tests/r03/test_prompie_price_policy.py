"""Prompie single private curriculum fee has no VAT or group selection."""

from copy import deepcopy

import pytest

from app.services.preparation.engine import (
    ConversionEngine,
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


@pytest.mark.parametrize("participants", [{"min": 1, "max": 2}, {}, {"min": True, "max": 1}])
def test_group_or_unverified_size_still_blocks_fee(participants):
    with pytest.raises(UnresolvedMapping):
        _prompie_single_price([[{"participants": participants, "pricing": {"amount": 65000, "price_time_unit": "PER_CLASS"}}]])


@pytest.mark.parametrize("extra", [{"tax_included": "false"}, {"price_group_scope": "UNSUPPORTED"}])
def test_invalid_explicit_optional_type_still_blocks_fee(extra):
    with pytest.raises(TransformError):
        _prompie_single_price([[{"participants": {"min": 1, "max": 1}, "pricing": {"amount": 65000, "price_time_unit": "PER_CLASS", **extra}}]])