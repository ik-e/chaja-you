"""Narrow, fresh-owner-observed, independent Kmong price UPDATE authority."""

from copy import deepcopy
from datetime import datetime, timedelta
import re

from app.ports.external import FieldState, ObservationStatus
from app.ports.types import LinkedDetail, OperationType
from app.services.operations.digest import canonical_digest

PRICE = "KMONG-P08.3.1-F04"
IDENTITY = (
    "KMONG-P07-F01",
    "KMONG-P07-F02",
    "KMONG-P07-F03",
    "KMONG-P07-F04",
    "KMONG-P08.3.1-F02",
)
SUPPORTED_UPDATE_FIELDS = [PRICE]
TTL = timedelta(minutes=15)


def price_values(value):
    return (
        isinstance(value, list)
        and len(value) == 1
        and type(value[0]) is int
        and value[0] > 0
    )


def _diagnostic(reason_code, field_id=None):
    """Closed reason/field labels only; never store raw observed values."""
    return {"reason_code": reason_code, **({"field_id": field_id} if field_id else {})}


def package_witness_diagnostic(form):
    """The same strict single-package proof with a bounded failure diagnostic."""
    if not isinstance(form, dict):
        return None, _diagnostic("form_unavailable", "kmong_price_form")
    values = {}
    for key in (PRICE, *IDENTITY):
        row = form.get(key)
        if not isinstance(row, dict) or row.get("state") != "present":
            return None, _diagnostic("field_not_observed", key)
        value = row.get("value")
        if key == PRICE:
            if not price_values(value):
                return None, _diagnostic("price_shape_invalid", key)
        elif key in IDENTITY[:4]:
            if not isinstance(value, str) or not value.strip():
                return None, _diagnostic("field_value_invalid", key)
        else:
            if not isinstance(value, list) or len(value) != 1:
                return None, _diagnostic("package_count_or_shape_invalid", key)
            item = value[0]
            expected = (
                str
                if key.endswith(("F02", "F03"))
                else bool
                if key.endswith("F10")
                else int
            )
            if type(item) is not expected or (expected is str and not item.strip()):
                return None, _diagnostic("field_type_invalid", key)
        values[key] = value
    price = values.pop(PRICE)
    return {"fields": values, "price": price}, None


def package_witness(form):
    """Exactly one complete package; never infer price or identity from status alone."""
    return package_witness_diagnostic(form)[0]


_OWNER_READ_REASONS = frozenset(
    {
        "editor_link_unresolved",
        "editor_navigation_failed",
        "editor_form_unavailable",
        "editor_form_error",
    }
)


def verified_witness_diagnostic(target, evidence):
    if not isinstance(target, LinkedDetail) or not re.fullmatch(
        r"https://kmong\.com/gig/[0-9]+", target.url
    ):
        return None, None
    if evidence.target != target or evidence.status is not ObservationStatus.CONFIRMED:
        return None, _diagnostic("observation_scope_unconfirmed")

    def fact(key):
        rows = [f for f in evidence.fields if f.field_id == key]
        if (
            len(rows) == 1
            and rows[0].state is FieldState.PRESENT
            and isinstance(rows[0].evidence_ref, str)
            and rows[0].evidence_ref.strip()
        ):
            return rows[0].value

    if fact("registration_status") != "승인 전":
        return None, _diagnostic("draft_status_unconfirmed", "registration_status")
    if fact("kmong_owner_draft") != target.url:
        reason = fact("kmong_owner_draft_diagnostic")
        if isinstance(reason, str) and reason in _OWNER_READ_REASONS:
            return None, _diagnostic(reason, "kmong_price_form")
        return None, _diagnostic("owner_editor_unconfirmed", "kmong_owner_draft")
    result, diagnostic = package_witness_diagnostic(fact("kmong_price_form"))
    if result is None:
        return None, diagnostic
    if (
        len(evidence.items) != 1
        or evidence.items[0].get("url") != target.url
        or evidence.items[0].get("title") != result["fields"]["KMONG-P07-F01"]
    ):
        return None, _diagnostic("item_identity_mismatch", "KMONG-P07-F01")
    return {
        **result,
        "observed_at": evidence.observed_at.isoformat(),
        "price_proof_version": 1,
    }, None


def verified_witness(target, evidence):
    return verified_witness_diagnostic(target, evidence)[0]


def _plan_by_id(items):
    if not isinstance(items, list) or any(not isinstance(i, dict) for i in items):
        return None
    rows = {i.get("field_id"): i for i in items}
    return rows if len(rows) == len(items) and PRICE in rows else None


def independent_update_basis(
    uow, account_id, platform_id, lesson_id, url, now, *, excluding_work=None
):
    """Pin one recent owner observation; old ended UPDATE UNKNOWN is immutable.

    No other active/unresolved claim is relieved. Known ended writes are used as
    a freshness floor, not as a value source.
    """
    from app.services.work_status import (
        _claim_blocks,
        external_write_scope,
        accepted,
        terminal,
        _goal_tasks,
    )
    from app.services.read_work import work_rows
    from app.services.errors import ServiceError

    if not isinstance(url, str) or not re.fullmatch(
        r"https://kmong\.com/gig/[0-9]+", url
    ):
        return None
    target = {"platform_id": platform_id, "lesson_id": str(lesson_id), "url": url}
    scope = external_write_scope(account_id, platform_id, lesson_id, url)
    ends_after, prior = [], []
    try:
        # Before dispatch, an accepted but not yet claimed same-target work also
        # counts as in-flight. At admission exclude only the exact current work.
        for request in uow.operations.find_requests(account_id, "W03", {}):
            if request.id == excluding_work:
                continue
            if not any(
                t.get("platform_id") == platform_id
                and (t.get("url") == url or t.get("lesson_id") == str(lesson_id))
                for t in request.data.get("targets", [])
            ):
                continue
            req, rep = accepted(uow, account_id, request.id)
            if terminal(uow, req, rep) is None:
                return None
        create_scope = external_write_scope(account_id, platform_id, lesson_id)
        for claim in uow.operations.list_claims_by_scope(create_scope):
            if _claim_blocks(uow, claim):
                return None
            completed = work_rows(uow, claim, OperationType.END)
            if len(completed) != 1:
                return None
            ends_after.append(completed[0].id)
        for claim in uow.operations.list_claims_by_scope(scope):
            if claim.account_id != account_id:
                return None
            blocked = _claim_blocks(uow, claim)
            completed = work_rows(uow, claim, OperationType.END)
            if len(completed) != 1:
                return None
            if not blocked:
                ends_after.append(completed[0].id)
                continue
            if (
                claim.account_id != account_id
                or claim.action != "UPDATE_EXTERNAL"
                or len(claim.record_refs) not in (3, 5)
                or completed[0].data.get("outcome") != "UNKNOWN"
                or completed[0].data.get("result", {}).get("external_effect")
                != "unknown"
            ):
                return None
            req, rep = accepted(uow, account_id, claim.record_refs[0])
            index = claim.data.get("goal_index")
            if (
                req.data.get("operation") != "UPDATE"
                or type(index) is not int
                or not 0 <= index < len(req.data["targets"])
                or any(
                    req.data["targets"][index].get(k) != v for k, v in target.items()
                )
            ):
                return None
            result = terminal(uow, req, rep)
            if result is None:
                return None
            wire = result["results"][index]
            diag = wire.get("execution_diagnostic", {})
            if (
                wire.get("external_effect") != "unknown"
                or wire.get("applied_update") != "not_required"
                or diag.get("stage") not in ("input", "input_element_check", "save")
                or diag.get("reason_code")
                not in (
                    "response_lost",
                    "input_unavailable",
                    "current_values_match_effect_unknown",
                    "save_unconfirmed",
                )
            ):
                return None
            (rep_end,) = work_rows(uow, rep, OperationType.END)
            ends_after.append(rep_end.id)
            prior.append(
                {
                    "claim_id": claim.id,
                    "claim_end_id": completed[0].id,
                    "claim_end_digest": canonical_digest(completed[0].data),
                    "representative_end_id": rep_end.id,
                    "representative_end_digest": canonical_digest(rep_end.data),
                }
            )
        requests = uow.operations.find_requests(
            account_id, "W02", {"targets": [target]}
        )
        if not requests:
            return None
        req, rep = accepted(uow, account_id, requests[-1].id)
        if (
            req.id <= max(ends_after, default=0)
            or not timedelta(0) <= now - req.created_at <= TTL
        ):
            return None
        result = terminal(uow, req, rep)
        if result is None:
            return None
        indices = [i for i, g in enumerate(req.data["targets"]) if g == target]
        if len(indices) != 1:
            return None
        i = indices[0]
        goal = _goal_tasks(uow, req)[i]
        (end,) = work_rows(uow, goal, OperationType.END)
        record = end.data.get("result", {})
        items = result["results"][i].get("items", [])
        witness = record.get("kmong_update_observation")
        if (
            record.get("read_status") != "confirmed"
            or len(items) != 1
            or items[0].get("url") != url
            or items[0].get("lesson_id") != str(lesson_id)
            or items[0]
            .get("observation", {})
            .get("registration_status", {})
            .get("value")
            != "승인 전"
            or not isinstance(witness, dict)
            or type(witness.get("price_proof_version")) is not int
            or witness["price_proof_version"] != 1
            or not price_values(witness.get("price"))
            or not isinstance(witness.get("fields"), dict)
        ):
            return None
        # Require the dedicated price proof version; old full form evidence
        # alone is insufficient to attest unique package controls.
        fields = {k: witness["fields"].get(k) for k in IDENTITY}
        expected = package_witness(
            {
                **{k: {"state": "present", "value": v} for k, v in fields.items()},
                PRICE: {"state": "present", "value": witness["price"]},
            }
        )
        if expected is None:
            return None
        at = datetime.fromisoformat(witness["observed_at"])
        if not req.created_at <= at <= now or now - at > TTL:
            return None
        return {
            "prior": prior,
            "read_work_id": req.id,
            "read_goal_end_id": end.id,
            "read_end_digest": canonical_digest(end.data),
            "reference_row_id": goal.data.get("reference_row_id"),
            "reference_version": goal.data.get("reference_version"),
            "witness": {
                **expected,
                "observed_at": witness["observed_at"],
                "price_proof_version": 1,
            },
        }
    except (ServiceError, ValueError, TypeError, KeyError, IndexError):
        return None


def _patched_packages(applied, fields, price):
    """Do not reconstruct broad applied content from an uncertain old write."""
    from app.services.external import element_is_safe

    lesson = applied.get("content", {}).get("lesson", {})
    packages = deepcopy(lesson.get("packages"))
    if (
        not isinstance(packages, list)
        or len(packages) != 1
        or lesson.get("title") != fields["KMONG-P07-F01"]
        or packages[0].get("title") != fields["KMONG-P08.3.1-F02"][0]
    ):
        return None
    # External snapshot's categories must also identify this exact package.
    from app.services.preparation.engine import _kmong_category_level, UnresolvedMapping

    try:
        if any(
            _kmong_category_level(i)([lesson.get("keywords")])
            != fields[f"KMONG-P07-F0{i + 2}"]
            for i in range(3)
        ):
            return None
    except (UnresolvedMapping, ValueError, TypeError):
        return None
    pricing = packages[0].get("pricing", {})
    if (
        pricing.get("price_time_unit") != "TOTAL"
        or type(pricing.get("amount")) is not int
        or pricing.get("tax_included") is not True
    ):
        return None
    pricing["amount"] = price[0]
    return (
        packages
        if element_is_safe("Content", {"lesson": {"packages": packages}})
        else None
    )


def narrow_price_plan(basis, recovery, applied):
    """Explicit compare/SET one price field. No full-plan or supplement replay."""
    rows = _plan_by_id(basis.get("plan_items"))
    if rows is None or set(rows) != {PRICE}:
        return None
    row = rows[PRICE]
    price = row.get("value")
    witness = recovery["witness"]
    old = witness["price"]
    pins = basis["pins"]
    if (
        not price_values(price)
        or price == old
        or recovery["reference_row_id"] != pins["reference_row_id"]
        or recovery["reference_version"] != pins["reference_version"]
    ):
        return None
    fields = pins.get("desired_identity")
    if fields != witness["fields"]:
        return None
    packages = _patched_packages(applied, fields, price)
    if packages is None:
        return None
    narrowed = deepcopy(basis)
    narrowed["update_fields"] = SUPPORTED_UPDATE_FIELDS
    narrowed["pins"]["independent_update_basis"] = recovery
    narrowed["pins"]["independent_update_guard"] = {"packages": packages}
    narrowed["plan_items"] = [
        {**row, "expected_previous": old, "kmong_price_guard": witness}
    ]
    narrowed["material_files"] = []
    narrowed["changes"] = [
        {"field_id": PRICE, "label": row["label"], "before": old, "after": price}
    ]
    return narrowed


def full_authority_basis(basis):
    # Compatibility only for previously approved preparations; newly scoped
    # commands have no material authority or unrelated inputs.
    guard = basis.get("pins", {}).get("independent_update_guard")
    if not guard or "plan_items" not in guard:
        return basis
    return {
        **basis,
        "plan_items": guard["plan_items"],
        "material_files": guard["material_files"],
    }


def recheck_price_basis(
    uow,
    account_id,
    platform_id,
    lesson_id,
    url,
    now,
    basis,
    applied,
    *,
    excluding_work=None,
):
    recovery = independent_update_basis(
        uow, account_id, platform_id, lesson_id, url, now, excluding_work=excluding_work
    )
    if recovery is None or recovery != basis.get("pins", {}).get(
        "independent_update_basis"
    ):
        return False
    candidate = narrow_price_plan(basis, recovery, applied)
    return candidate == basis if candidate is not None else False
