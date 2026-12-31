"""Mule V6 common-port candidate review, without live I/O or permission.

Rendered DOM can supply safe display facts, not authenticated independent read
proof. The caller's account-bound evidence and actual runtime admission remain
separate. These helpers make that distinction explicit without adding API/UI.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from app.adapters.browser.mule_form import CATEGORY, PRICE, TITLE, pinned_mule_wire_observation
from app.adapters.browser.mule_native_contract import (
    MuleOwnedDOM, MuleDetailDOM, prepare_native_mule, compare_mule_native_dom,
)
from app.adapters.browser.mule_read import exact_lesson_url
from app.adapters.browser.mule_wire_contract import review_mule_wire
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import (
    AttemptEvidence, EffectState, FieldState, ObservationEvidence, ObservationScope,
    ObservationStatus, ObservedField, WriteCommand,
)
from app.ports.types import ExternalDetail, LinkedDetail, PlatformList, Purpose
from app.services.external import verify_read
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import UnsafePayload, assert_safe_payload


def _aware(value):
    return isinstance(value, datetime) and value.tzinfo is not None


def _owned_rows(owned):
    if not isinstance(owned, MuleOwnedDOM):
        raise WritePlanRejected("reference_result_readback_missing")
    rows = owned.posts
    if (any(not exact_lesson_url(u) or not isinstance(t, str) or not t.strip() for u, t in rows)
            or len({u for u, _ in rows}) != len(rows)):
        raise WritePlanRejected("reference_result_readback_missing")
    try:
        assert_safe_payload([{"url": u, "title": t} for u, t in rows])
    except UnsafePayload as exc:
        raise WritePlanRejected("approved_input_invalid") from exc
    return rows


def candidate_mule_read(reference, target, scope, owned, *, detail=None, observed_at=None):
    """Translate already-rendered candidate facts into the regular D1 shape.

    Result is always PARTIAL (or UNKNOWN on unsupported/absent target). It can
    be displayed by W04's usual projection, but cannot establish registration,
    independent authenticated effect, owner-list completeness, or deletion.
    """
    if not pinned_mule_wire_observation(reference):
        raise WritePlanRejected("reference_version_mismatch")
    now = observed_at or datetime.now(timezone.utc)
    if not _aware(now):
        raise WritePlanRejected("approved_input_invalid")
    rows = _owned_rows(owned)
    unsupported = ("exposure_status", "review", "student_requests")
    if isinstance(target, PlatformList) and scope is ObservationScope.LIST and detail is None:
        items = tuple({"url": url, "title": title, "observation": {
            "registration_status": {"state": "unknown", "observed_at": now.isoformat()},
            **{key: {"state": "unsupported", "observed_at": now.isoformat()} for key in unsupported},
        }} for url, title in rows)
        return ObservationEvidence(target, scope, ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN,
                                   items=items, observed_at=now, reason_code="structure_changed")
    if (isinstance(target, (ExternalDetail, LinkedDetail)) and scope is ObservationScope.DETAIL
            and isinstance(detail, MuleDetailDOM) and owned.total_nonempty_rows_verified
            and exact_lesson_url(target.url) and detail.target_url == target.url
            and dict(rows).get(target.url) == detail.title):
        return ObservationEvidence(target, scope, ObservationStatus.PARTIAL,
            items=({"url": target.url, "title": detail.title},),
            fields=tuple(ObservedField(key, FieldState.UNSUPPORTED) for key in unsupported),
            observed_at=now, reason_code="structure_changed")
    return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN,
                               observed_at=now, reason_code="ownership_unconfirmed")


@dataclass(frozen=True)
class MuleCandidateContext:
    """Account/work scope supplied by the common caller, not derived from DOM."""
    account_id: int
    work_record_id: int
    platform_id: int
    owned: MuleOwnedDOM
    evidence: ObservationEvidence


def _bound_owner(context, command, now):
    if (not isinstance(context, MuleCandidateContext)
            or any(type(v) is not int or v <= 0 for v in
                   (context.account_id, context.work_record_id, context.platform_id))
            or (context.account_id, context.work_record_id, context.platform_id) !=
                (command.account_id, command.work_record_id, command.target.platform_id)
            or not _aware(now) or not isinstance(context.evidence, ObservationEvidence)
            or not _aware(context.evidence.observed_at)
            or not timedelta(0) <= now - context.evidence.observed_at <= timedelta(minutes=5)):
        raise WritePlanRejected("reference_result_readback_missing")
    target = PlatformList(context.platform_id)
    evidence = context.evidence
    projected = verify_read(target, ObservationScope.LIST, evidence, {})
    rows = _owned_rows(context.owned)
    if (not context.owned.total_nonempty_rows_verified or not rows
            or projected.status is not ObservationStatus.CONFIRMED
            or evidence.status is not ObservationStatus.CONFIRMED or evidence.reason_code is not None
            or len(projected.items) != len(evidence.items)
            or sorted((i["url"], i["title"]) for i in projected.items) != sorted(rows)
            or any(i["observation"]["registration_status"]["state"] != "present" for i in projected.items)):
        raise WritePlanRejected("reference_result_readback_missing")
    return evidence


def prepare_mule_v6_candidate(command, reference, baseline, context, *, recommendations=None, now=None):
    """Common W01 command shape with exact account-scoped independent list prerequisite."""
    if not isinstance(command, WriteCommand) or not pinned_mule_wire_observation(reference):
        raise WritePlanRejected("reference_version_mismatch")
    now = now or datetime.now(timezone.utc)
    evidence = _bound_owner(context, command, now)
    return prepare_native_mule(command, reference, baseline, evidence,
                               recommendations=recommendations, now=now)


@dataclass(frozen=True)
class MuleCandidateReceipt:
    request_match: bool
    response_match: bool
    scalar_match: bool
    owned_id_set_match: bool
    point_match: bool | None
    observations_match: bool
    reason: str
    external_effect_confirmed: bool = field(default=False, init=False)
    execution_admitted: bool = field(default=False, init=False)
    retry_allowed: bool = field(default=False, init=False)


def review_mule_v6_receipt(command, reference, plan, before, after, *, before_form, recommendations=None, wire=None,
                           target_url=None, before_points=None, after_points=None,
                           after_form=None, now=None):
    """Compare claim-bound wire and separately observed facts without granting W03 success.

    Both context snapshots must bind the same account, work and platform. This
    does not establish the source authentication of raw historical wire/DOM
    evidence. Even a full match remains UNVERIFIED, not a live receipt.
    """
    now = now or datetime.now(timezone.utc)
    if not isinstance(command, WriteCommand) or not pinned_mule_wire_observation(reference):
        raise WritePlanRejected("reference_version_mismatch")
    from app.adapters.browser.mule_native_contract import MuleNativePlan
    if (not isinstance(plan, MuleNativePlan)
            or (plan.claim_record_id, plan.account_id, plan.work_record_id, plan.purpose,
                plan.target_url, plan.reference_pin) !=
                (command.claim_record_id, command.account_id, command.work_record_id, command.purpose,
                 getattr(command.target, "url", None), canonical_digest(reference))
            or command.reference_version != reference["version"]):
        raise WritePlanRejected("approved_effect_mismatch")
    rebuilt = prepare_mule_v6_candidate(command, reference, before_form, before,
        recommendations=recommendations, now=now)
    if rebuilt != plan:
        raise WritePlanRejected("approved_effect_mismatch")
    prior = _bound_owner(before, command, now)
    subsequent = _bound_owner(after, command, now)
    if subsequent.observed_at <= prior.observed_at or tuple(sorted(u for u, _ in before.owned.posts)) != plan.owned_before:
        raise WritePlanRejected("reference_result_readback_missing")
    comparison = compare_mule_native_dom(plan, after.owned, target_url=target_url,
        after_form=after_form, before_points=before_points, after_points=after_points)
    wire_result = None
    if isinstance(wire, dict):
        from app.adapters.browser.mule_wire_contract import MuleWireReview
        baseline = wire.get("baseline_bbs")
        visible = dict(before_form.values)
        # A matching replay of a different native baseline is not a receipt.
        # Compare only established exact scalar identities; never normalize raw DTO.
        if (command.purpose is not Purpose.CREATE and (not isinstance(baseline, dict)
                or baseline.get("title") != visible[TITLE] or baseline.get("category") != visible[CATEGORY]
                or type(baseline.get("price")) is not type(visible[PRICE]) or baseline.get("price") != visible[PRICE])):
            wire_result = MuleWireReview(False, False, "native_baseline_form_mismatch")
        else:
            try:
                wire_result = review_mule_wire(reference, plan, **wire)
            except TypeError:
                wire_result = MuleWireReview(False, False, "wire_contract_invalid")
    wire_ok = wire_result is not None and wire_result.request_match and wire_result.response_match
    observations_match = comparison.scalar_match and comparison.exact_owned_id_set_match and comparison.point_match is True
    return MuleCandidateReceipt(
        bool(wire_result and wire_result.request_match), bool(wire_result and wire_result.response_match),
        comparison.scalar_match, comparison.exact_owned_id_set_match, comparison.point_match, observations_match,
        "candidate_checks_match_no_live_effect" if wire_ok and observations_match else
        wire_result.reason if wire_result is not None and not wire_ok else "independent_result_unverified",
    )


def unadmitted_receipt_attempt(command, receipt):
    """A hypothetical receipt cannot become CONFIRMED, nor prove a failed attempt."""
    if not isinstance(command, WriteCommand) or not isinstance(receipt, MuleCandidateReceipt):
        raise WritePlanRejected("approved_input_invalid")
    return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, reason_code="save_unconfirmed")
