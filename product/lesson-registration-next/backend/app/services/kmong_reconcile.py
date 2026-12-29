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
    "KMONG-P08.3.1-F03",
    "KMONG-P08.3.1-F05",
    "KMONG-P08.3.1-F06",
    "KMONG-P08.3.1-F07",
    "KMONG-P08.3.1-F08",
    "KMONG-P08.3.1-F10",
)
TTL = timedelta(minutes=15)


def price_values(value):
    return (
        isinstance(value, list)
        and len(value) == 1
        and type(value[0]) is int
        and value[0] > 0
    )


def package_witness(form):
    """Exactly one complete package; never infer price or identity from status alone."""

    def get(key):
        row = form.get(key)
        return (
            row.get("value")
            if isinstance(row, dict) and row.get("state") == "present"
            else None
        )

    if not isinstance(form, dict):
        return None
    values = {key: get(key) for key in IDENTITY}
    price = get(PRICE)
    if not price_values(price):
        return None
    for key in IDENTITY[:4]:
        if not isinstance(values[key], str) or not values[key].strip():
            return None
    for key in IDENTITY[4:]:
        row = values[key]
        if not isinstance(row, list) or len(row) != 1:
            return None
        value = row[0]
        expected = (
            str
            if key.endswith(("F02", "F03"))
            else bool
            if key.endswith("F10")
            else int
        )
        if type(value) is not expected or (expected is str and not value.strip()):
            return None
    return {"fields": values, "price": price}


def verified_witness(target, evidence):
    if (
        not isinstance(target, LinkedDetail)
        or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+", target.url)
        or evidence.target != target
        or evidence.status is not ObservationStatus.CONFIRMED
    ):
        return None

    def fact(key):
        rows = [f for f in evidence.fields if f.field_id == key]
        if (
            len(rows) == 1
            and rows[0].state is FieldState.PRESENT
            and isinstance(rows[0].evidence_ref, str)
            and rows[0].evidence_ref.strip()
        ):
            return rows[0].value

    if (
        fact("registration_status") != "승인 전"
        or fact("kmong_owner_draft") != target.url
    ):
        return None
    result = package_witness(fact("kmong_form"))
    if (
        result is None
        or len(evidence.items) != 1
        or evidence.items[0].get("url") != target.url
        or evidence.items[0].get("title") != result["fields"]["KMONG-P07-F01"]
    ):
        return None
    return {**result, "observed_at": evidence.observed_at.isoformat()}


def _plan_by_id(items):
    if not isinstance(items, list) or any(not isinstance(i, dict) for i in items):
        return None
    rows = {i.get("field_id"): i for i in items}
    return rows if len(rows) == len(items) and PRICE in rows else None


def independent_update_basis(uow, account_id, platform_id, lesson_id, url, now):
    """Fresh evidence releases only a new price change, never an old claim/outcome."""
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
    old_ends, prior = [], []
    try:
        # An unresolved CREATE uses the lesson/account scope rather than the
        # resulting URL. It must still block a fresh reconciliation UPDATE.
        create_scope = external_write_scope(account_id, platform_id, lesson_id)
        if any(
            _claim_blocks(uow, c)
            for c in uow.operations.list_claims_by_scope(create_scope)
        ):
            return None
        blocking = [
            c
            for c in uow.operations.list_claims_by_scope(scope)
            if _claim_blocks(uow, c)
        ]
        if not blocking:
            return None
        for claim in blocking:
            if (
                claim.account_id != account_id
                or claim.action != "UPDATE_EXTERNAL"
                or len(claim.record_refs) not in (3, 5)
            ):
                return None
            ends = work_rows(uow, claim, OperationType.END)
            if (
                len(ends) != 1
                or ends[0].data.get("outcome") != "UNKNOWN"
                or ends[0].data.get("result", {}).get("external_effect") != "unknown"
            ):
                return None
            request, representative = accepted(uow, account_id, claim.record_refs[0])
            index = claim.data.get("goal_index")
            if (
                request.data.get("operation") != "UPDATE"
                or type(index) is not int
                or not 0 <= index < len(request.data["targets"])
                or any(
                    request.data["targets"][index].get(k) != v
                    for k, v in target.items()
                )
            ):
                return None
            result = terminal(uow, request, representative)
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
            (rep_end,) = work_rows(uow, representative, OperationType.END)
            preparation_id = request.data.get("preparation_id")
            if (
                claim.record_refs[2] != preparation_id
                or claim.data.get("preparation_id") != preparation_id
            ):
                return None
            source = uow.operations.get(preparation_id)
            if (
                source is None
                or source.account_id != account_id
                or source.type is not OperationType.RESPONSE
            ):
                return None
            prep_request = uow.operations.get(source.record_refs[0])
            if (
                prep_request is None
                or prep_request.account_id != account_id
                or prep_request.action != "W01"
                or source.data.get("http_status") != 200
            ):
                return None
            bases = [
                b
                for b in source.data["result"]["targets"]
                if b.get("platform_id") == platform_id
                and b.get("lesson_id") == str(lesson_id)
                and b.get("target_url") == url
                and b.get("executable") is True
            ]
            if len(bases) != 1:
                return None
            base = bases[0]
            if claim.data.get("platforms_version") != base["pins"]["reference_version"]:
                return None
            full = (
                base.get("pins", {})
                .get("independent_update_guard", {})
                .get("plan_items", base.get("plan_items"))
            )
            rows = _plan_by_id(full)
            if rows is None or not price_values(rows[PRICE].get("value")):
                return None
            old_ends.append(rep_end.id)
            prior.append(
                {
                    "claim_id": claim.id,
                    "claim_end_id": ends[0].id,
                    "representative_end_id": rep_end.id,
                    "claim_end_digest": canonical_digest(ends[0].data),
                    "representative_end_digest": canonical_digest(rep_end.data),
                    "price": rows[PRICE]["value"],
                    "other_digest": canonical_digest(
                        {k: v for k, v in rows.items() if k != PRICE}
                    ),
                    "reference_digest": base["pins"]["reference_digest"],
                    "reference_version": base["pins"]["reference_version"],
                    "reference_row_id": base["pins"]["reference_row_id"],
                    "material_digest": canonical_digest(
                        base["pins"]
                        .get("independent_update_guard", {})
                        .get("material_files", base.get("material_files", []))
                    ),
                }
            )
        requests = uow.operations.find_requests(
            account_id, "W02", {"targets": [target]}
        )
        if not requests:
            return None
        read, representative = accepted(uow, account_id, requests[-1].id)
        if read.id <= max(old_ends) or not timedelta(0) <= now - read.created_at <= TTL:
            return None
        result = terminal(uow, read, representative)
        if result is None:
            return None
        indices = [i for i, g in enumerate(read.data["targets"]) if g == target]
        if len(indices) != 1:
            return None
        i = indices[0]
        goal = _goal_tasks(uow, read)[i]
        (end,) = work_rows(uow, goal, OperationType.END)
        if any(
            goal.data.get("reference_version") != p["reference_version"]
            or goal.data.get("reference_row_id") != p["reference_row_id"]
            for p in prior
        ):
            return None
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
            or not price_values(witness.get("price"))
            or not isinstance(witness.get("fields"), dict)
            or set(witness["fields"]) != set(IDENTITY)
        ):
            return None
        at = datetime.fromisoformat(witness["observed_at"])
        if not read.created_at <= at <= now or now - at > TTL:
            return None
        return {
            "prior": prior,
            "read_work_id": read.id,
            "read_goal_end_id": end.id,
            "read_end_digest": canonical_digest(end.data),
            "witness": witness,
        }
    except (ServiceError, ValueError, TypeError, KeyError, IndexError):
        return None


def narrow_price_plan(basis, recovery, applied):
    """Keep all prior approval/authority checks; dispatch only a distinct new price."""
    from app.services.external import element_is_safe

    rows = _plan_by_id(basis.get("plan_items"))
    if rows is None:
        return None
    price = rows[PRICE].get("value")
    old = recovery["witness"]["price"]
    if (
        not price_values(price)
        or price == old
        or any(price == p["price"] for p in recovery["prior"])
    ):
        return None
    others = canonical_digest({k: v for k, v in rows.items() if k != PRICE})
    if any(
        p["other_digest"] != others
        or p["reference_digest"] != basis["pins"]["reference_digest"]
        or p["reference_version"] != basis["pins"]["reference_version"]
        or p["reference_row_id"] != basis["pins"]["reference_row_id"]
        or p["material_digest"] != canonical_digest(basis.get("material_files", []))
        for p in recovery["prior"]
    ):
        return None
    if any(
        rows.get(k, {}).get("value") != v
        for k, v in recovery["witness"]["fields"].items()
    ):
        return None
    packages = deepcopy(applied.get("content", {}).get("lesson", {}).get("packages"))
    if not isinstance(packages, list) or len(packages) != 1:
        return None
    pricing = packages[0].get("pricing", {})
    if (
        pricing.get("price_time_unit") != "TOTAL"
        or type(pricing.get("amount")) is not int
        or pricing["amount"] != old[0]
        or pricing.get("tax_included") is not True
    ):
        return None
    package = packages[0]
    options = package.get("platform_options", {}).get("kmong", {})
    identity = recovery["witness"]["fields"]
    applied_identity = {
        "F02": package.get("title"),
        "F03": package.get("description"),
        "F05": options.get("work_days"),
        "F06": options.get("revision_count"),
        "F07": pricing.get("minutes_per_class"),
        "F08": pricing.get("class_count"),
        "F10": pricing.get("classroom_included"),
    }
    if any(
        [v] != identity["KMONG-P08.3.1-" + k]
        or type(v) is not type(identity["KMONG-P08.3.1-" + k][0])
        for k, v in applied_identity.items()
    ):
        return None
    pricing["amount"] = price[0]
    if not element_is_safe("Content", {"lesson": {"packages": packages}}):
        return None
    narrowed = deepcopy(basis)
    narrowed["pins"]["independent_update_basis"] = recovery
    narrowed["pins"]["independent_update_guard"] = {
        "plan_items": basis["plan_items"],
        "material_files": basis.get("material_files", []),
        "packages": packages,
    }
    narrowed["plan_items"] = [
        {
            **rows[PRICE],
            "expected_previous": old,
            "kmong_price_guard": recovery["witness"],
        }
    ]
    narrowed["material_files"] = []
    narrowed["changes"] = [
        {
            "field_id": PRICE,
            "label": rows[PRICE]["label"],
            "before": old,
            "after": price,
        }
    ]
    return narrowed


def full_authority_basis(basis):
    guard = basis.get("pins", {}).get("independent_update_guard")
    if guard is None:
        return basis
    return {
        **basis,
        "plan_items": guard["plan_items"],
        "material_files": guard["material_files"],
    }


def recheck_price_basis(
    uow, account_id, platform_id, lesson_id, url, now, basis, applied
):
    recovery = independent_update_basis(
        uow, account_id, platform_id, lesson_id, url, now
    )
    if recovery is None or recovery != basis.get("pins", {}).get(
        "independent_update_basis"
    ):
        return False
    full = full_authority_basis(basis)
    candidate = narrow_price_plan(full, recovery, applied)
    return candidate == basis if candidate is not None else False
