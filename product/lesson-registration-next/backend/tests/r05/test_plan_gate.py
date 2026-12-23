"""R05 code gate for exception plans: a valid one-step locator replacement passes; each broken condition is caught."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from app.adapters.plan_gate import (
    ExceptionPlan,
    GateContext,
    PlanRejection,
    PlanStep,
    ReferenceStep,
    check_exception_plan,
)

NOW = datetime(2026, 12, 21, 17, 0, tzinfo=timezone.utc)
EDIT = "https://seller.example.invalid/lessons/42/edit"
REFERENCE = (
    ReferenceStep(EDIT, "label=제목", "INPUT", value_ref="VAL-TITLE"),
    ReferenceStep(EDIT, "label=가격", "INPUT", value_ref="VAL-PRICE"),
    ReferenceStep(EDIT, "css=#save", "CLICK"),  # failed: button not found
    ReferenceStep(EDIT, "text=저장되었습니다", "READ"),
)
CTX = GateContext(
    request_id=7,
    incident_ref="INC-1042",
    work_id=31,
    goal_index=0,
    reference_row_id=81,
    reference_version=8,
    failed_step_index=2,
    reference_steps=REFERENCE,
    approved_value_refs=frozenset({"VAL-TITLE", "VAL-PRICE"}),
    allowed_hosts=frozenset({"example.invalid"}),
    known_evidence_ids=frozenset({"EVD-1", "EVD-2"}),
    now=NOW,
)


def _steps():
    out = [
        PlanStep(
            i,
            r.page_url,
            r.locator,
            r.action,
            replaced=False,
            value_ref=r.value_ref,
            key=r.key,
            evidence_ids=("EVD-1",),
        )
        for i, r in enumerate(REFERENCE)
    ]
    out[2] = replace(
        out[2], locator="role=button[name='저장하기']", replaced=True, evidence_ids=("EVD-2",)
    )
    return out


def _plan(steps=None, **changes):
    plan = ExceptionPlan(
        proposal_id="P-1",
        request_id=7,
        incident_ref="INC-1042",
        work_id=31,
        goal_index=0,
        reference_row_id=81,
        reference_version=8,
        steps=tuple(steps or _steps()),
        result_check=("text=저장되었습니다",),
        unresolved=(),
        valid_until=NOW + timedelta(seconds=30),
    )
    return replace(plan, **changes)


def _with_step(index, **changes):
    steps = _steps()
    steps[index] = replace(steps[index], **changes)
    return _plan(steps)


def test_valid_plan_passes():
    verdict = check_exception_plan(_plan(), CTX)
    assert verdict.passed, verdict.rejections


@pytest.mark.parametrize(
    "plan, expected",
    [
        (_plan(work_id=99), PlanRejection.PROPOSAL_MISMATCH),
        (_plan(incident_ref="INC-OTHER"), PlanRejection.PROPOSAL_MISMATCH),
        (_plan(reference_version=7), PlanRejection.REFERENCE_VERSION_MISMATCH),
        (_plan(valid_until=NOW), PlanRejection.EXPIRED),
        (_plan(unresolved=("자동 저장 여부 불명",)), PlanRejection.UNRESOLVED_ITEMS),
        (_plan(result_check=()), PlanRejection.RESULT_CHECK_MISSING),
        (_plan(_steps()[:3]), PlanRejection.STEP_COUNT_CHANGED),
        (
            _plan([replace(s, step_index=i) for i, s in enumerate(reversed(_steps()))]),
            PlanRejection.UNREPLACED_STEP_CHANGED,
        ),
        (_with_step(1, replaced=True, locator="css=#price2"), PlanRejection.REPLACED_STEP_COUNT),
        (_plan([replace(s, replaced=False) for s in _steps()]), PlanRejection.REPLACED_STEP_COUNT),
        (
            _plan(
                [
                    replace(
                        s,
                        replaced=(i == 1),
                        locator={1: "css=#price2", 2: "css=#save"}.get(i, s.locator),
                    )
                    for i, s in enumerate(_steps())
                ]
            ),
            PlanRejection.WRONG_STEP_REPLACED,
        ),
        (_with_step(0, locator="label=부제목"), PlanRejection.UNREPLACED_STEP_CHANGED),
        (_with_step(0, value_ref="VAL-OTHER"), PlanRejection.VALUE_NOT_APPROVED),
        (_with_step(2, locator="css=#save"), PlanRejection.LOCATOR_UNCHANGED),
        (_with_step(2, action_type="PRESS", key="Enter"), PlanRejection.ACTION_CHANGED),
        (_with_step(2, action_type="SCRIPT"), PlanRejection.ACTION_NOT_ALLOWED),
        (_with_step(2, value_ref="VAL-TITLE"), PlanRejection.VALUE_ON_NON_INPUT),
        (_with_step(2, key="Enter"), PlanRejection.KEY_NOT_ALLOWED),
        (
            _with_step(2, page_url="https://seller.example.invalid/lessons/42/delete"),
            PlanRejection.URL_CHANGED,
        ),
        (
            _with_step(2, page_url="https://evil.test/lessons/42/edit"),
            PlanRejection.URL_OUTSIDE_PLATFORM,
        ),
        (
            _with_step(2, page_url="https://user:pw@seller.example.invalid/x"),
            PlanRejection.URL_OUTSIDE_PLATFORM,
        ),
        (
            _with_step(2, page_url="http://seller.example.invalid/lessons/42/edit"),
            PlanRejection.URL_OUTSIDE_PLATFORM,
        ),
        (
            _with_step(2, page_url="https://example.invalid.evil.test/"),
            PlanRejection.URL_OUTSIDE_PLATFORM,
        ),
        (_with_step(2, locator="javascript:alert(1)"), PlanRejection.LOCATOR_INVALID),
        (_with_step(2, locator="css=" + "a" * 600), PlanRejection.LOCATOR_INVALID),
        (_with_step(2, locator="text=레슨 삭제"), PlanRejection.RISKY_LABEL),
        (_with_step(2, locator="role=button[name='Checkout']"), PlanRejection.RISKY_LABEL),
        (_with_step(2, evidence_ids=()), PlanRejection.EVIDENCE_MISSING),
        (_with_step(2, evidence_ids=("EVD-UNKNOWN",)), PlanRejection.EVIDENCE_MISSING),
    ],
    ids=lambda v: v.value if isinstance(v, PlanRejection) else "",
)
def test_each_broken_condition_is_rejected(plan, expected):
    verdict = check_exception_plan(plan, CTX)
    assert not verdict.passed and expected in verdict.rejections, verdict.rejections


def test_input_value_must_be_approved_even_when_reference_had_it():
    ctx = replace(CTX, approved_value_refs=frozenset({"VAL-TITLE"}))  # price approval withdrawn
    assert PlanRejection.VALUE_NOT_APPROVED in check_exception_plan(_plan(), ctx).rejections


def test_replaced_input_step_keeps_its_approved_value():
    ctx = replace(CTX, failed_step_index=1)
    steps = _steps()
    steps[2] = replace(steps[2], locator="css=#save", replaced=False, evidence_ids=("EVD-1",))
    steps[1] = replace(steps[1], locator="placeholder=가격을 입력", replaced=True)
    assert check_exception_plan(_plan(steps), ctx).passed
    steps[1] = replace(steps[1], value_ref="VAL-TITLE")  # approved, but not this field's value
    assert PlanRejection.VALUE_NOT_APPROVED in check_exception_plan(_plan(steps), ctx).rejections


def test_press_step_key_is_closed_and_kept():
    ref = REFERENCE[:2] + (ReferenceStep(EDIT, "label=가격", "PRESS", key="Enter"), REFERENCE[3])
    ctx = replace(CTX, reference_steps=ref)
    steps = _steps()
    steps[2] = replace(steps[2], action_type="PRESS", key="Enter", locator="placeholder=가격")
    assert check_exception_plan(_plan(steps), ctx).passed
    for bad in ("Control+a", "F12"):
        steps[2] = replace(steps[2], key=bad)
        assert PlanRejection.KEY_NOT_ALLOWED in check_exception_plan(_plan(steps), ctx).rejections


def test_risky_word_allowed_when_reference_step_already_was_that_control():
    ref = REFERENCE[:2] + (
        ReferenceStep(EDIT, "text=레슨 삭제", "CLICK"),
        REFERENCE[3],
    )  # approved DELETE goal
    steps = _steps()
    steps[2] = replace(steps[2], locator="role=button[name='삭제']")
    assert check_exception_plan(_plan(steps), replace(CTX, reference_steps=ref)).passed


def test_all_rejections_are_reported_together():
    verdict = check_exception_plan(_plan(work_id=1, valid_until=NOW, unresolved=("x",)), CTX)
    assert {
        PlanRejection.PROPOSAL_MISMATCH,
        PlanRejection.EXPIRED,
        PlanRejection.UNRESOLVED_ITEMS,
    } <= set(verdict.rejections)


def test_press_key_checked_against_closed_list_and_reference_separately():
    steps = _steps()
    steps[2] = replace(steps[2], action_type="PRESS", key="Tab", locator="placeholder=가격")
    ref_enter = REFERENCE[:2] + (
        ReferenceStep(EDIT, "label=가격", "PRESS", key="Enter"),
        REFERENCE[3],
    )
    # allowed key, but not the Reference's key
    assert (
        PlanRejection.KEY_NOT_ALLOWED
        in check_exception_plan(_plan(steps), replace(CTX, reference_steps=ref_enter)).rejections
    )
    # same key as the Reference, but the Reference itself carries a key outside the closed list
    ref_f12 = REFERENCE[:2] + (ReferenceStep(EDIT, "label=가격", "PRESS", key="F12"), REFERENCE[3])
    steps[2] = replace(steps[2], key="F12")
    assert (
        PlanRejection.KEY_NOT_ALLOWED
        in check_exception_plan(_plan(steps), replace(CTX, reference_steps=ref_f12)).rejections
    )
