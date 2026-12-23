"""OpenAPI 17.5 is the single public wire authority (IMPLEMENTATION-BASELINE precedence)."""

from pathlib import Path

import pytest

from app.schemas.contract import CONTRACT, SPEC_PATH, ContractViolation

OPERATIONS = {
    "A01",
    "A02",
    "A03",
    "A04",
    "A05",
    "L01",
    "L02",
    "L03",
    "L04",
    "L05",
    "L06",
    "L07",
    "P01",
    "W01",
    "W02",
    "W03",
    "W04",
    "I01",
    "F01",
    "F02",
}
UUID = "550e8400-e29b-41d4-a716-446655440000"
SHA = "47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU="


def _design_spec() -> Path:
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "docs" / "design" / "api" / "openapi-v17.5.json"
        if candidate.exists():
            return candidate
    raise AssertionError("pinned docs/design/api/openapi-v17.5.json not found")


def test_vendored_spec_is_byte_identical_to_pinned_baseline():
    assert SPEC_PATH.read_bytes() == _design_spec().read_bytes()


def test_contract_exposes_exactly_20_operations():
    assert CONTRACT.operation_ids() == OPERATIONS


def test_every_local_ref_resolves():
    assert CONTRACT.unresolved_refs() == []


# --- requests: examples from SERVICE-API-DETAILED-CONTRACT must pass ---


@pytest.mark.parametrize(
    "op,body",
    [
        ("L01", {"snapshot_type": "draft", "content": {}, "materials": []}),
        ("L04", {"content": {}, "materials": []}),
        ("W01", {"operation": "CREATE", "targets": [{"lesson_id": UUID, "platform_id": 1}]}),
        ("W02", {"targets": [{"platform_id": 1}]}),
        ("W03", {"preparation_id": 101, "targets": [{"lesson_id": UUID, "platform_id": 1}]}),
        (
            "I01",
            {
                "work_id": 301,
                "targets": [
                    {
                        "platform_id": 1,
                        "url": "https://example.invalid/lesson/123",
                        "lesson_id": None,
                    }
                ],
            },
        ),
        ("A05", {"background_access": True}),
        ("F01", {"size_bytes": 10, "media_type": "image/png", "sha256": SHA}),
    ],
)
def test_contract_examples_are_valid_requests(op, body):
    CONTRACT.validate_request(op, body)


@pytest.mark.parametrize(
    "op,body,why",
    [
        ("W02", {"targets": [{"platform_id": 1}], "x": 1}, "undefined field"),
        ("W02", {"targets": []}, "empty array"),
        ("W02", {"targets": [{"platform_id": 1}, {"platform_id": 1}]}, "duplicate items"),
        ("W02", {"targets": [{"platform_id": 9007199254740992}]}, "beyond JS-safe integer"),
        ("W01", {"operation": "READ", "targets": [{"lesson_id": UUID, "platform_id": 1}]}, "enum"),
        (
            "W01",
            {"operation": "CREATE", "targets": [{"lesson_id": "not-a-uuid", "platform_id": 1}]},
            "uuid format",
        ),
        ("L05", {"content": {}, "materials": []}, "latest must hold a meaningful value"),
        (
            "L01",
            {"snapshot_type": "latest", "content": {}, "materials": []},
            "latest create must hold a value",
        ),
        ("A05", {}, "required boolean"),
        ("F01", {"size_bytes": 0, "media_type": "image/png", "sha256": SHA}, "positive size"),
        (
            "F01",
            {"size_bytes": 1, "media_type": "image/png", "sha256": "abc"},
            "sha256 base64 length",
        ),
    ],
)
def test_invalid_requests_are_rejected(op, body, why):
    with pytest.raises(ContractViolation):
        CONTRACT.validate_request(op, body)


def test_violation_reports_location_without_echoing_values():
    with pytest.raises(ContractViolation) as e:
        CONTRACT.validate_request("W02", {"targets": [{"platform_id": "secret-value"}]})
    assert e.value.locations == ["targets/0/platform_id"]
    assert "secret-value" not in str(e.value)


def test_operation_without_json_body_has_no_request_schema():
    with pytest.raises(KeyError):
        CONTRACT.validate_request("L02", {})


# --- responses ---


def test_success_response_conforms():
    CONTRACT.validate_response(
        "A02",
        200,
        {
            "code": "SUCCESS",
            "message": "인증되었습니다.",
            "data": {"settings": {"background_access": False}},
        },
    )


def test_error_response_requires_null_data():
    CONTRACT.validate_response(
        "A02", 401, {"code": "AUTH_REQUIRED", "message": "다시 로그인해 주세요.", "data": None}
    )
    with pytest.raises(ContractViolation):
        CONTRACT.validate_response(
            "A02", 401, {"code": "AUTH_REQUIRED", "message": "x", "data": {}}
        )


def test_response_with_undefined_field_is_rejected():
    with pytest.raises(ContractViolation):
        CONTRACT.validate_response(
            "A02",
            200,
            {
                "code": "SUCCESS",
                "message": "m",
                "data": {"settings": {"background_access": False}, "id": 1},
            },
        )


def test_undeclared_status_is_rejected():
    with pytest.raises(ContractViolation):
        CONTRACT.validate_response("A02", 418, {"code": "X", "message": "m", "data": None})
