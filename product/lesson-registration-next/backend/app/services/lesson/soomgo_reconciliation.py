"""Record a fresh owned profile baseline without rewriting a historical UNKNOWN.

Only an ended scoped single-summary or V7 single-education save_unconfirmed with every previously observed
public field restored qualifies. No external effect, retry or lesson mutation.
A subsequent change requires a new preparation and approval; the native writer
still validates private settings plus editor and public readback.
"""
import re
from uuid import UUID

from app.ports.types import OperationType
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.reference.service import group_platforms
from app.services.transaction import Lock, run_transaction
from app.services.errors import ServiceError, ServiceUnavailable

ACTION = "RECONCILE_PROFILE_BASELINE"
SUMMARY = "SOOMGO-P06.1-F02"
NAME = "SOOMGO-P06.1-F01"


def _digest(value):
    return "sha256:" + canonical_digest(value)


def baseline_matches(values, pins, plan):
    prior = pins.get("external_observation", {})
    old = prior.get("fields")
    from app.services.lesson.soomgo_education_candidate import EDUCATION_RECORDS_FIELD, single_education_delta
    if isinstance(plan, list) and len(plan) == 1 and plan[0].get("field_id") == EDUCATION_RECORDS_FIELD:
        from app.adapters.browser.soomgo_education_write_candidate import BINDING, VALUE_TYPE
        row = plan[0]
        if (pins.get("reference_version") != 7 or not isinstance(values, dict) or not isinstance(old, dict)
                or row.get("binding") != BINDING or row.get("value_type") != VALUE_TYPE
                or row.get("status") != "READY" or row.get("expected_previous") != old.get(EDUCATION_RECORDS_FIELD)
                or prior.get("fields_digest") != _digest(old) or _digest(values) != _digest(old)):
            return False
        try:
            _, before, after = single_education_delta(row["expected_previous"], row["value"])
            return not before.ongoing and not after.ongoing
        except (KeyError, TypeError, ValueError):
            return False
    return (isinstance(values, dict) and isinstance(old, dict)
            and type(old.get(NAME)) is str and bool(old[NAME].strip())
            and type(old.get(SUMMARY)) is str and bool(old[SUMMARY].strip())
            and isinstance(plan, list) and len(plan) == 1
            and plan[0].get("field_id") == SUMMARY
            and plan[0].get("expected_previous") == old[SUMMARY]
            and type(plan[0].get("value")) is str and plan[0]["value"] != old[SUMMARY]
            and prior.get("fields_digest") == _digest(old)
            and _digest(values) == _digest(old))


def baseline_released(uow, claim):
    if claim.action != "UPDATE_EXTERNAL":
        return False
    rows = uow.operations.find_by_first_ref(claim.id, OperationType.TASK, ACTION)
    if len(rows) != 1:
        return False
    row = rows[0]
    if (row.account_id != claim.account_id or row.version != claim.version
            or len(row.record_refs) != 3 or row.record_refs[0] != claim.id
            or row.data.get("prior_effect") != "unknown"
            or row.data.get("scope_key") != claim.data.get("scope_key")):
        return False
    ends = uow.operations.find_by_first_ref(row.id, OperationType.END)
    return (len(ends) == 1 and ends[0].account_id == claim.account_id
            and ends[0].version == claim.version
            and ends[0].data.get("outcome") == "SUCCESS"
            and ends[0].data.get("result") == {"current_baseline": "confirmed", "prior_effect": "unknown"})


def reconcile_profile_baseline(services, read_request, goal, read_end_id):
    from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN
    from app.services.work_status import accepted, terminal, external_write_scope, _claim_blocks
    from app.services.read_work import work_rows
    from app.services.change_work import _preparation, _goal_conflict
    from app.services.preparation.observed_update import exact_observed_values, ObservationInvalid
    from app.services.lesson.observations import _read_results
    url = goal.get("url")
    if (not isinstance(url, str) or re.fullmatch(PUBLIC_PROFILE_PATTERN, url) is None
            or not goal.get("lesson_id")):
        return 0
    account_id = read_request.account_id
    lid, pid = UUID(goal["lesson_id"]), goal["platform_id"]
    scope = external_write_scope(account_id, pid, lid, url)
    target = {"lesson_id": str(lid), "platform_id": pid, "url": url}

    def store(uow):
        claims = sorted(uow.operations.list_claims_by_scope(scope), key=lambda c: c.id)
        if not claims or any(c.account_id != account_id for c in claims):
            return 0
        claim = claims[-1]
        if (baseline_released(uow, claim) or claim.action != "UPDATE_EXTERNAL"
                or claim.data.get("execution_claim") is not True
                or any(_claim_blocks(uow, c) for c in claims[:-1])):
            return 0
        ends = work_rows(uow, claim, OperationType.END)
        if (len(ends) != 1 or ends[0].id >= read_request.id
                or ends[0].data.get("outcome") != "UNKNOWN"
                or ends[0].data.get("result", {}).get("external_effect") != "unknown"):
            return 0
        request, rep = accepted(uow, account_id, claim.record_refs[0])
        final = terminal(uow, request, rep)
        idx = claim.data.get("goal_index")
        if (final is None or request.action != "W03" or request.data.get("operation") != "UPDATE"
                or type(idx) is not int or not 0 <= idx < len(request.data["targets"])
                or request.data["targets"][idx] != target):
            return 0
        wire = final["results"][idx]
        if (wire.get("external_effect") != "unknown" or wire.get("applied_update") != "not_required"
                or wire.get("execution_diagnostic") != {"stage": "save", "reason_code": "save_unconfirmed"}):
            return 0
        work_end, = work_rows(uow, rep, OperationType.END)
        if work_end.id >= read_request.id:
            return 0
        basis = _preparation(uow, account_id, request.data["preparation_id"])
        matches = [b for b in basis["targets"] if b.get("lesson_id") == str(lid)
                   and b.get("platform_id") == pid and b.get("target_url") == url
                   and b.get("executable") is True and not b.get("material_files")]
        if len(matches) != 1:
            return 0
        b = matches[0]; pins = b["pins"]
        end = uow.operations.get(read_end_id)
        if (end is None or end.account_id != account_id or end.type is not OperationType.END
                or end.data.get("outcome") != "SUCCESS" or end.data.get("result", {}).get("read_status") != "confirmed"):
            return 0
        task = uow.operations.get(end.record_refs[0])
        if (task is None or task.account_id != account_id or task.action != "EXTERNAL_GOAL"
                or task.record_refs != (read_request.id,) or task.data.get("target") != target
                or task.data.get("operation") != "READ"
                or task.data.get("reference_row_id") != pins.get("reference_row_id")
                or task.data.get("reference_version") != pins.get("reference_version")
                or "sha256:" + str(task.data.get("reference_digest")) != pins.get("reference_digest")):
            return 0
        current_wire = end.data["result"]["result"]
        try:
            values, _ = exact_observed_values({"operation": "READ", "status": "ended", "results": [current_wire]},
                                               pid, lid, url, services.clock())
        except ObservationInvalid:
            return 0
        if not baseline_matches(values, pins, b.get("plan_items")):
            return 0
        if any(g == goal and other.id > end.id for g, _, other in _read_results(uow, account_id)):
            return 0
        lesson = uow.lessons.get(lid, account_id)
        groups = group_platforms(uow.platforms.list_all())
        group = next((g for g in groups if g.anchor_id == pid), None)
        if (lesson is None or lesson.retired_at is not None or group is None or group.current is None
                or group.current.homepage_url != "https://soomgo.com"
                or group.current.id != pins.get("reference_row_id")
                or _digest(group.current.reference) != pins.get("reference_digest")):
            return 0
        ids = {r.id for r in group.rows}
        links = [a for a in lesson.applied or [] if a["platform_id"] in ids and a["url"] == url]
        if len(links) != 1 or _digest(links[0]) != pins.get("applied_digest"):
            return 0
        try:
            _goal_conflict(uow, account_id, [target])
            if any(_claim_blocks(uow, c) for c in uow.operations.list_claims_by_scope(external_write_scope(account_id, pid, lid))):
                return 0
        except ServiceError:
            return 0
        writer = OperationWriter(uow.operations)
        marker = writer.task(account_id, ACTION, (claim.id, end.id, work_end.id),
                             {**target, "scope_key": scope, "prior_effect": "unknown",
                              "read_work_id": read_request.id, "fields_digest": _digest(values)})
        return writer.end(marker, Outcome.SUCCESS, {"current_baseline": "confirmed", "prior_effect": "unknown"})

    def reconcile(uow):
        claims = uow.operations.list_claims_by_scope(scope)
        for claim in claims:
            if baseline_released(uow, claim):
                marker, = uow.operations.find_by_first_ref(claim.id, OperationType.TASK, ACTION)
                if marker.record_refs[1] == read_end_id:
                    end, = uow.operations.find_by_first_ref(marker.id, OperationType.END)
                    return end.id
        return None
    return run_transaction(services.uow_factory, store, locks=[Lock.account(account_id), Lock.scope(scope)], reconcile=reconcile)
