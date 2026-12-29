"""Diagnostics expose bounded field/reason codes without loosening proof."""

from copy import deepcopy
from uuid import UUID
import pytest

from app.ports.external import (
    FieldState,
    ObservedField,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
)
from app.ports.types import LinkedDetail
from app.services.external import verify_read
from app.services.kmong_reconcile import PRICE, IDENTITY, package_witness_diagnostic
from tests.r03.support import NOW

URL = "https://kmong.com/gig/1011531"
VALUES = ["title", "category1", "category2", "category3", ["package"]]
FORM = {
    key: {"state": "present", "value": val}
    for key, val in zip(IDENTITY, VALUES, strict=True)
}
FORM[PRICE] = {"state": "present", "value": [120000]}


@pytest.mark.parametrize(
    "key, value, reason",
    [
        (PRICE, {"state": "unknown"}, "field_not_observed"),
        (PRICE, {"state": "present", "value": [True]}, "price_shape_invalid"),
        (IDENTITY[-1], {"state": "present", "value": [1]}, "field_type_invalid"),
        (
            IDENTITY[-1],
            {"state": "present", "value": []},
            "package_count_or_shape_invalid",
        ),
        (IDENTITY[0], {"state": "present", "value": ""}, "field_value_invalid"),
    ],
)
def test_diagnostic_not_value(key, value, reason):
    form = deepcopy(FORM)
    form[key] = value
    witness, diagnostic = package_witness_diagnostic(form)
    assert witness is None
    assert diagnostic == {"reason_code": reason, "field_id": key}


@pytest.mark.parametrize(
    "mode, reason",
    [
        ("valid", None),
        ("unknown_form", "editor_form_unavailable"),
        ("untrusted_reason", "owner_editor_unconfirmed"),
        ("unsafe_form", "unsafe_witness_payload"),
    ],
)
def test_verified_w02_sanitized_diagnostic(mode, reason):
    target = LinkedDetail(1, UUID(int=1), URL)
    form = deepcopy(FORM)
    if mode == "unsafe_form":
        form[IDENTITY[-1]]["value"] = [
            "https://example.invalid/?token=synthetic_not_secret"
        ]
    fields = [
        ObservedField(
            "registration_status", FieldState.PRESENT, "승인 전", "fixture:status"
        ),
        *[
            ObservedField(k, FieldState.UNSUPPORTED, None, None)
            for k in ("exposure_status", "review", "student_requests")
        ],
    ]
    if mode in ("unknown_form", "untrusted_reason"):
        fields.append(
            ObservedField("kmong_price_form", FieldState.UNKNOWN, None, "fixture:form")
        )
        fields.append(
            ObservedField(
                "kmong_owner_draft_diagnostic",
                FieldState.PRESENT,
                "editor_form_unavailable"
                if mode == "unknown_form"
                else "UNTRUSTED_RAW_VALUE",
                "fixture:diagnostic",
            )
        )
    else:
        fields.extend(
            [
                ObservedField(
                    "kmong_owner_draft", FieldState.PRESENT, URL, "fixture:owner"
                ),
                ObservedField(
                    "kmong_price_form", FieldState.PRESENT, form, "fixture:form"
                ),
            ]
        )
    evidence = ObservationEvidence(
        target,
        ObservationScope.DETAIL,
        ObservationStatus.CONFIRMED,
        fields=tuple(fields),
        items=({"url": URL, "title": "title"},),
        observed_at=NOW,
    )
    result = verify_read(
        target, ObservationScope.DETAIL, evidence, {URL: str(target.lesson_id)}
    )
    assert result.status is ObservationStatus.CONFIRMED
    assert (result.kmong_update_observation is not None) == (mode == "valid")
    if reason:
        assert result.kmong_update_diagnostic["reason_code"] == reason
        assert "UNTRUSTED_RAW_VALUE" not in repr(result.kmong_update_diagnostic)
        assert "synthetic_not_secret" not in repr(result.kmong_update_diagnostic)
    else:
        assert result.kmong_update_diagnostic is None


def test_missing_supplement_is_a_separate_conversion_conflict():
    """Pure converter; prior approved platform-specific supplement is not inferred from DB."""
    import json
    from pathlib import Path
    from app.services.preparation.engine import ConversionEngine, StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from tests.test_backend_candidate_conversion import _request, _seed

    latest = json.loads(
        (
            Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json"
        ).read_text(encoding="utf8")
    )
    latest["lesson"]["packages"] = latest["lesson"]["packages"][:1]
    latest["lesson"]["summary"] = "제공 방식: 개인레슨"
    latest["lesson"]["packages"][0]["preparations"] = ["가" * 500]
    field = "KMONG-P08.5-F03"
    req = _request(_seed("kmong"), latest=latest)
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    initial = engine.convert_form(latest, 1, snapshot=req.snapshot)
    original = next(i for i in initial.items if i["field_id"] == field)
    assert original["status"] == "CONFLICT"
    assert any(
        e["reason_code"] == "LENGTH_EXCEEDED" and e["target"] == field
        for e in initial.unresolved
    )
    supplement = ["준비물 안내", "연습용 가사"]
    approved = engine.convert_form(
        latest, 1, snapshot=req.snapshot, supplement={field: supplement}
    )
    supplied = next(i for i in approved.items if i["field_id"] == field)
    assert supplied["status"] == "NEEDS_CONFIRM" and supplied["value"] == supplement
    # Repreparation without explicit supplement repeats the conflict, not an inferred or replayed value.
    again = engine.convert_form(latest, 1, snapshot=req.snapshot)
    assert (
        next(i for i in again.items if i["field_id"] == field)["status"] == "CONFLICT"
    )
