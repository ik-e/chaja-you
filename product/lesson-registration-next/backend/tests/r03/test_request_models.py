"""Typed request models must mirror OpenAPI 17.5 request bodies field-for-field."""

import pytest

from app.schemas.contract import CONTRACT
from app.schemas.requests import REQUEST_MODELS


def test_every_operation_with_a_body_has_a_model():
    assert set(REQUEST_MODELS) == CONTRACT.operations_with_body()


@pytest.mark.parametrize("op", sorted(REQUEST_MODELS))
def test_model_fields_and_required_match_contract(op):
    model = REQUEST_MODELS[op]
    properties, required = CONTRACT.request_fields(op)
    assert set(model.model_fields) == properties
    assert {name for name, f in model.model_fields.items() if f.is_required()} == required


@pytest.mark.parametrize("op", sorted(REQUEST_MODELS))
def test_models_reject_undefined_fields(op):
    assert REQUEST_MODELS[op].model_config.get("extra") == "forbid"
