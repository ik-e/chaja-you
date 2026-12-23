"""R05 code gate for exception plans (TASK-074 XG1/XG2 and the code half of XG3).

An exception plan is R03's PlanProposal (TASK-072 alternative-path proposal 4.3): the normal-path Reference
steps with exactly one step, the failed one, given a new locator. R05 checks it independently of R03 and of
the model, against the Reference steps the failed attempt actually used:

- identity: same request/incident/work/goal, same Reference row and version, not expired, no unresolved items,
  evidence present and known (XG1);
- only the failed step is replaced, and only its locator changes: page, action, approved value and key stay
  as the Reference had them, so the external effect stays the Reference's effect (XG2; one replaced step as in
  R03's path validation, TASK-072 alternative path section 5);
- every step stays inside the closed vocabularies (codes.ExecutorAction, PRESS_KEYS), on the platform's
  hosts, with a well-formed locator, and the new locator does not point at a risky control (XG3, code part).

Passing this gate is NOT permission to execute. Still required before any send: locator uniqueness on the
live page (XG3, at run time) and XG4 (the separately enabled operator path, approval, duplicate and
not-sent evidence). How XG4 is recorded and wired to the executor is not decided yet; nothing here calls the
executor. Writes stay disabled (browser_write_disabled) until R01 approves.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from urllib.parse import urlsplit

from app.adapters.codes import PRESS_KEYS, ExecutorAction

LOCATOR_PATTERN = re.compile(
    r"^(css|xpath|text|label|placeholder|role|dialog)=.+$", re.S
)  # OpenAPI 17.5
MAX_LOCATOR_LENGTH = 500
# Words that mark a control whose effect differs from an approved create/update (delete, payment, account exit).
RISKY_WORDS = (
    "삭제",
    "탈퇴",
    "해지",
    "결제",
    "구매",
    "환불",
    "취소",
    "delete",
    "remove",
    "withdraw",
    "unsubscribe",
    "pay",
    "purchase",
    "checkout",
    "refund",
    "cancel",
)


class PlanRejection(str, Enum):
    PROPOSAL_MISMATCH = (
        "proposal_mismatch"  # request/incident/work/goal differ from the failed attempt
    )
    REFERENCE_VERSION_MISMATCH = "reference_version_mismatch"
    EXPIRED = "expired"
    UNRESOLVED_ITEMS = "unresolved_items"
    EVIDENCE_MISSING = "evidence_missing"
    RESULT_CHECK_MISSING = "result_check_missing"
    STEP_COUNT_CHANGED = "step_count_changed"
    STEP_ORDER_CHANGED = "step_order_changed"
    REPLACED_STEP_COUNT = "replaced_step_count"  # must be exactly one
    WRONG_STEP_REPLACED = "wrong_step_replaced"  # the replaced step is not the failed step
    UNREPLACED_STEP_CHANGED = "unreplaced_step_changed"
    LOCATOR_UNCHANGED = "locator_unchanged"  # the replaced step keeps the failing locator
    ACTION_NOT_ALLOWED = "action_not_allowed"
    ACTION_CHANGED = "action_changed"
    VALUE_NOT_APPROVED = "value_not_approved"
    VALUE_ON_NON_INPUT = "value_on_non_input"
    KEY_NOT_ALLOWED = "key_not_allowed"
    URL_OUTSIDE_PLATFORM = "url_outside_platform"
    URL_CHANGED = "url_changed"
    LOCATOR_INVALID = "locator_invalid"
    RISKY_LABEL = "risky_label"


@dataclass(frozen=True)
class ReferenceStep:
    """One normal-path Reference step as the failed attempt used it."""

    page_url: str
    locator: str
    action: str
    value_ref: str | None = (
        None  # INPUT only: reference to the approved value, never the value itself
    )
    key: str | None = None  # PRESS only


@dataclass(frozen=True)
class PlanStep:
    step_index: int
    page_url: str
    locator: str
    action_type: str
    replaced: bool
    value_ref: str | None = None
    key: str | None = None
    expected_result: str | None = None
    evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class ExceptionPlan:
    """R05's view of R03 PlanProposal 4.3 (wire format follows the ports type once R03 defines it)."""

    proposal_id: str
    request_id: int
    incident_ref: str
    work_id: int
    goal_index: int
    reference_row_id: int
    reference_version: int
    steps: tuple[PlanStep, ...]
    result_check: tuple[str, ...]
    unresolved: tuple[str, ...]
    valid_until: datetime


@dataclass(frozen=True)
class GateContext:
    """What R05 itself knows about the failed attempt; nothing here comes from the proposal."""

    request_id: int
    incident_ref: str
    work_id: int
    goal_index: int
    reference_row_id: int
    reference_version: int
    failed_step_index: int
    reference_steps: tuple[ReferenceStep, ...]
    approved_value_refs: frozenset[str]
    allowed_hosts: frozenset[str]
    known_evidence_ids: frozenset[str]
    now: datetime


@dataclass(frozen=True)
class GateVerdict:
    rejections: tuple[PlanRejection, ...] = field(default=())

    @property
    def passed(self) -> bool:
        return not self.rejections


def _host_allowed(url: str, allowed_hosts: frozenset[str]) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    host = (parts.hostname or "").lower()
    return (
        parts.scheme == "https"
        and not parts.username
        and not parts.password
        and host != ""
        and any(host == h or host.endswith("." + h) for h in allowed_hosts)
    )


def _risky(locator: str) -> bool:
    text = locator.lower()
    return any(word in text for word in RISKY_WORDS)


def check_exception_plan(plan: ExceptionPlan, ctx: GateContext) -> GateVerdict:
    """Return every rejection found (empty = the code gate passed); never raises on bad input."""
    found: list[PlanRejection] = []

    def reject(code: PlanRejection) -> None:
        if code not in found:
            found.append(code)

    # XG1: identity, freshness, evidence
    if (plan.request_id, plan.incident_ref, plan.work_id, plan.goal_index) != (
        ctx.request_id,
        ctx.incident_ref,
        ctx.work_id,
        ctx.goal_index,
    ):
        reject(PlanRejection.PROPOSAL_MISMATCH)
    if (plan.reference_row_id, plan.reference_version) != (
        ctx.reference_row_id,
        ctx.reference_version,
    ):
        reject(PlanRejection.REFERENCE_VERSION_MISMATCH)
    if plan.valid_until <= ctx.now:
        reject(PlanRejection.EXPIRED)
    if plan.unresolved:
        reject(PlanRejection.UNRESOLVED_ITEMS)
    if not plan.result_check:
        reject(PlanRejection.RESULT_CHECK_MISSING)

    # XG2: same steps, one replaced (the failed one), only its locator differs
    if len(plan.steps) != len(ctx.reference_steps):
        reject(PlanRejection.STEP_COUNT_CHANGED)
    if [s.step_index for s in plan.steps] != list(range(len(plan.steps))):
        reject(PlanRejection.STEP_ORDER_CHANGED)
    replaced = [s for s in plan.steps if s.replaced]
    if len(replaced) != 1:
        reject(PlanRejection.REPLACED_STEP_COUNT)
    elif replaced[0].step_index != ctx.failed_step_index:
        reject(PlanRejection.WRONG_STEP_REPLACED)

    for step in plan.steps:
        # closed vocabularies and form, for every step
        try:
            action = ExecutorAction(step.action_type)
        except ValueError:
            reject(PlanRejection.ACTION_NOT_ALLOWED)
            action = None
        if step.value_ref is not None and action is not ExecutorAction.INPUT:
            reject(PlanRejection.VALUE_ON_NON_INPUT)
        if action is ExecutorAction.INPUT and step.value_ref not in ctx.approved_value_refs:
            reject(PlanRejection.VALUE_NOT_APPROVED)
        if (action is ExecutorAction.PRESS) != (step.key is not None) or (
            step.key is not None and step.key not in PRESS_KEYS
        ):
            reject(PlanRejection.KEY_NOT_ALLOWED)
        if not _host_allowed(step.page_url, ctx.allowed_hosts):
            reject(PlanRejection.URL_OUTSIDE_PLATFORM)
        if len(step.locator) > MAX_LOCATOR_LENGTH or not LOCATOR_PATTERN.match(step.locator):
            reject(PlanRejection.LOCATOR_INVALID)
        if not step.evidence_ids or not set(step.evidence_ids) <= ctx.known_evidence_ids:
            reject(PlanRejection.EVIDENCE_MISSING)

        if not 0 <= step.step_index < len(ctx.reference_steps):
            continue
        ref = ctx.reference_steps[step.step_index]
        if not step.replaced:
            if (step.page_url, step.locator, step.action_type, step.value_ref, step.key) != (
                ref.page_url,
                ref.locator,
                ref.action,
                ref.value_ref,
                ref.key,
            ):
                reject(PlanRejection.UNREPLACED_STEP_CHANGED)
            continue
        # the replaced step: everything but the locator stays the Reference's
        if step.action_type != ref.action:
            reject(PlanRejection.ACTION_CHANGED)
        if step.value_ref != ref.value_ref:
            reject(PlanRejection.VALUE_NOT_APPROVED)
        if step.key != ref.key:
            reject(PlanRejection.KEY_NOT_ALLOWED)
        if step.page_url != ref.page_url:
            reject(PlanRejection.URL_CHANGED)
        if step.locator == ref.locator:
            reject(PlanRejection.LOCATOR_UNCHANGED)
        if _risky(step.locator) and not _risky(ref.locator):
            reject(PlanRejection.RISKY_LABEL)

    return GateVerdict(tuple(found))
