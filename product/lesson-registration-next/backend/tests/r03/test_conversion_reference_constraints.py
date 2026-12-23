from uuid import uuid4

from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules, load_rule_set
from app.services.reference.service import ReferenceSnapshot, SupportFacts


def convert(value, constraint):
    binding = {
        "page_url": "https://example.test/new",
        "locator": "css=#title",
        "locator_kind": "fixed",
        "review_status": "confirmed",
    }
    rule_set = load_rule_set(
        {
            "format": "r03-conversion-rules/v0",
            "platform_key": "https://example.test",
            "rules": [
                {
                    "field_id": "title",
                    "field_name": "제목",
                    "executor": "CODE",
                    "lesson_paths": ["/lesson/title"],
                    "binding": binding,
                    "required": True,
                    "value_type": "string",
                    "constraints": [constraint],
                    "transform": "copy",
                }
            ],
        }
    )
    reference = {"version": 1, "pages": []}
    snapshot = ReferenceSnapshot(1, 1, 1, "digest", reference, "https://example.test")
    request = ConversionRequest(
        account_id=1,
        lesson_id=uuid4(),
        purpose=Purpose.CREATE,
        latest={"lesson": {"title": value}},
        materials=[],
        snapshot=snapshot,
        support=SupportFacts("supported", None),
    )
    return ConversionEngine(StaticRules([rule_set])).convert(request)


def test_string_allowed_punctuation_scope_passes_text_and_allowed_punctuation():
    result = convert(
        "보컬+랩 입문",
        {
            "kind": "string_allowed",
            "value": {"scope": "punctuation", "values": ["+", "-"]},
        },
    )
    item = result.items[0]
    assert item["status"] == "READY"
    assert item["constraint_results"] == [{"kind": "string_allowed", "result": "PASS"}]


def test_string_allowed_punctuation_scope_rejects_unobserved_punctuation():
    result = convert(
        "보컬?랩",
        {
            "kind": "string_allowed",
            "value": {"scope": "punctuation", "values": ["+", "-"]},
        },
    )
    item = result.items[0]
    assert item["status"] == "CONFLICT"
    assert item["constraint_results"] == [{"kind": "string_allowed", "result": "FAIL"}]
    assert result.unresolved[0]["reason_code"] == "CHARACTER_NOT_ALLOWED"


def test_string_allowed_all_characters_scope_checks_every_codepoint():
    constraint = {
        "kind": "string_allowed",
        "value": {"scope": "all_characters", "values": ["1", "2"]},
    }
    assert convert("12", constraint).items[0]["status"] == "READY"
    rejected = convert("13", constraint)
    assert rejected.items[0]["status"] == "CONFLICT"
    assert rejected.unresolved[0]["reason_code"] == "CHARACTER_NOT_ALLOWED"
