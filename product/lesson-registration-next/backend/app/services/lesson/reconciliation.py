"""Reconcile an explicitly approved unknown DELETE using later exact W02 absence.
No history rewrite, no external effect claim, no inferred CREATE or UPDATE.
"""
from uuid import UUID
from app.ports.types import OperationType
from app.services.errors import ServiceUnavailable, ServiceError
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.lesson.materials import remove_applied_link
from app.services.reference.service import group_platforms
from app.services.transaction import Lock, run_transaction


ACTION = "RECONCILE_APPLIED_DELETE"


def confirmed_absence(goal, wire):
    items = wire.get("items", [])
    return (goal.get("lesson_id") and goal.get("url") and
            wire.get("error", {}).get("code") == "TARGET_NOT_FOUND" and
            wire.get("lesson_id") == goal["lesson_id"] and wire.get("platform_id") == goal["platform_id"] and
            len(items) == 1 and items[0].get("url") == goal["url"] and
            items[0].get("lesson_id") == goal["lesson_id"])


def reconcile_deleted_link(services, read_request, goal, read_end_id):
    from app.services.work_status import accepted, terminal, external_write_scope
    from app.services.read_work import work_rows
    from app.services.change_work import _preparation, _goal_conflict
    account_id = read_request.account_id
    lid, pid, url = UUID(goal["lesson_id"]), goal["platform_id"], goal["url"]
    scope = external_write_scope(account_id, pid, lid, url)
    def prior(uow):
        rows = uow.operations.find_by_first_ref(read_end_id, OperationType.TASK, ACTION)
        if not rows:
            return None
        if len(rows) != 1 or rows[0].account_id != account_id:
            raise ServiceUnavailable()
        ends = work_rows(uow, rows[0], OperationType.END)
        if len(ends) != 1 or ends[0].data.get("outcome") != "SUCCESS":
            raise ServiceUnavailable()
        return ends[0].id
    def store(uow):
        existing = prior(uow)
        if existing is not None:
            return existing
        read_end = uow.operations.get(read_end_id)
        if read_end is None or read_end.account_id != account_id or read_end.type is not OperationType.END:
            return 0
        read_data = read_end.data.get("result", {})
        if read_data.get("read_status") != "not_found" or not confirmed_absence(goal, read_data.get("result", {})):
            return 0
        read_task = uow.operations.get(read_end.record_refs[0])
        if (read_task is None or read_task.account_id != account_id or
                read_task.action != "EXTERNAL_GOAL" or read_task.record_refs != (read_request.id,) or
                read_task.data.get("target") != goal or read_task.data.get("operation") != "READ"):
            return 0
        # Only W02 accepted after an ended, user-approved DELETE may reconcile.
        # Any later claim, scope conflict, different link or source ownership blocks it.
        claims = uow.operations.list_claims_by_scope(scope)
        if not claims:
            return 0
        claim = max(claims, key=lambda row: row.id)
        if (claim.account_id != account_id or claim.action != "DELETE_EXTERNAL" or
                claim.id >= read_request.id or claim.data.get("execution_claim") is not True):
            return 0
        ends = work_rows(uow, claim, OperationType.END)
        if len(ends) != 1 or ends[0].id >= read_request.id or ends[0].data.get("result", {}).get("external_effect") != "unknown":
            return 0
        request, representative = accepted(uow, account_id, claim.record_refs[0])
        result = terminal(uow, request, representative)
        index = claim.data.get("goal_index")
        if (result is None or request.action != "W03" or request.data.get("operation") != "DELETE" or
                type(index) is not int or index < 0 or index >= len(result["results"])):
            return 0
        previous = result["results"][index]
        expected = {"lesson_id": str(lid), "platform_id": pid, "url": url}
        if request.data["targets"][index] != expected or previous.get("external_effect") != "unknown":
            return 0
        work_end, = work_rows(uow, representative, OperationType.END)
        if work_end.id >= read_request.id:
            return 0
        # Conflicting same-work owner-list presence is not a safe deletion basis.
        for t in work_rows(uow, read_request, OperationType.TASK, "EXTERNAL_GOAL"):
            if t.data.get("target") != {"platform_id": pid}:
                continue
            list_ends = work_rows(uow, t, OperationType.END)
            if len(list_ends) != 1:
                return 0
            listed = list_ends[0].data.get("result", {})
            if listed.get("read_status") != "confirmed" or any(i.get("url") == url for i in listed.get("result", {}).get("items", [])):
                return 0
        # No newer completed observation of the same exact ID can be ignored.
        from app.services.lesson.observations import _read_results
        if any(end.id > read_end.id and g == goal for g, _, end in _read_results(uow, account_id)):
            return 0
        basis = _preparation(uow, account_id, request.data["preparation_id"])
        matches = [target for target in basis["targets"] if target.get("lesson_id") == str(lid)
                   and target.get("platform_id") == pid and target.get("target_url") == url and target.get("executable") is True]
        if len(matches) != 1:
            return 0
        b = matches[0]
        lesson = uow.lessons.get(lid, account_id)
        if lesson is None or lesson.retired_at is not None:
            return 0
        anchors = {r.id: g.anchor_id for g in group_platforms(uow.platforms.list_all()) for r in g.rows}
        positions = [i for i, a in enumerate(lesson.applied or []) if anchors.get(a["platform_id"]) == pid and a["url"] == url]
        if len(positions) != 1:
            return 0
        position = positions[0]
        if "sha256:" + canonical_digest(lesson.applied[position]) != b["pins"].get("applied_digest"):
            return 0
        try:
            _goal_conflict(uow, account_id, [expected])
        except ServiceError:
            return 0
        # Preserve source/draft. Retirement only if it was independently approved.
        updated = remove_applied_link(lesson, position, services.clock())
        if bool(updated.retired_at) != ("LESSON_RETIRE" in b["effects"]):
            return 0
        writer = OperationWriter(uow.operations)
        task = writer.task(account_id, ACTION, (read_end.id, claim.id, work_end.id),
                           {**expected, "read_work_id": read_request.id,
                            "delete_work_id": request.id, "prior_effect": "unknown",
                            "observed_presence": "not_found"})
        stored = uow.lessons.update(updated, lesson.version)
        if stored is None or stored.version <= lesson.version:
            raise ServiceUnavailable()
        return writer.end(task, Outcome.SUCCESS,
                          {"current_presence": "not_found", "applied_update": "confirmed",
                           "lesson_version_before": lesson.version, "lesson_version_after": stored.version})
    return run_transaction(services.uow_factory, store, locks=[Lock.account(account_id), Lock.scope(scope)], reconcile=prior)
