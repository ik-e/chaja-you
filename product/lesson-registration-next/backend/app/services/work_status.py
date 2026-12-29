"""W04 validates owned acceptance and terminal evidence without changing application state."""

from app.ports.external import ObservationStatus
from app.ports.types import JsonObject, OperationRow, OperationType
from app.ports.uow import UnitOfWork, UnitOfWorkFactory
from app.services.container import Services
from app.services.errors import NotFound, ServiceUnavailable
from app.services.external import aggregate_read, element_is_safe
from app.services.operations.outcomes import Outcome, aggregate, write_goal_outcome
from app.services.operations.registry import EFFECT_TASK_ACTIONS
from app.services.operations.writer import RECORD_VERSION, OperationWriter
from app.services.read_work import work_rows
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_runtime import WORK_DEADLINE

_ACTIONS = {"W02": {"READ"}, "W03": {"CREATE", "UPDATE", "DELETE"}, "I01": {"IMPORT"}}


def accepted(uow: UnitOfWork, account_id: int, work_id: int) -> tuple[OperationRow, OperationRow]:
    request = uow.operations.get(work_id)
    if (
        request is None
        or request.account_id != account_id
        or request.type is not OperationType.REQUEST
        or request.action not in _ACTIONS
    ):
        raise NotFound()
    operation = request.data.get("operation")
    if (
        request.version != RECORD_VERSION
        or operation not in _ACTIONS[request.action]
        or not isinstance(request.data.get("targets"), list)
    ):
        raise ServiceUnavailable()
    responses = work_rows(uow, request, OperationType.RESPONSE)
    tasks = work_rows(uow, request, OperationType.TASK, "EXTERNAL_WORK")
    if (
        len(responses) != 1
        or responses[0].data.get("http_status") != 202
        or responses[0].data.get("result") != {"accepted": True, "work_id": work_id}
        or len(tasks) != 1
        or tasks[0].data != {"operation": operation, "work_id": work_id}
    ):
        raise ServiceUnavailable()
    return request, tasks[0]


def _goal_result(operation: str, goal: JsonObject, entry: JsonObject) -> bool:
    schema = (
        "ReadResult"
        if operation == "READ"
        else "ImportResult"
        if operation == "IMPORT"
        else "WriteResult"
    )
    if not element_is_safe(schema, entry) or entry["platform_id"] != goal["platform_id"]:
        return False
    if operation == "IMPORT":
        return entry["url"] == goal["url"] and (
            entry["lesson_id"] is not None
            if entry["result"] == "confirmed" and goal["lesson_id"] is None
            else entry["lesson_id"] == goal["lesson_id"]
        )
    if entry.get("lesson_id") != goal.get("lesson_id"):
        return False
    if operation == "READ":
        return not goal.get("url") or all(
            item["url"] == goal["url"] and item.get("lesson_id") == goal["lesson_id"]
            for item in entry["items"]
        )
    return "url" not in entry or "url" not in goal or entry["url"] == goal["url"]


def _goal_outcome(operation: str, data: JsonObject, wire: JsonObject) -> Outcome:
    if operation == "READ":
        status = ObservationStatus(data["read_status"])
        if status in (ObservationStatus.CONFIRMED, ObservationStatus.NOT_FOUND):
            return Outcome.SUCCESS
        return (
            Outcome.UNKNOWN
            if status in (ObservationStatus.PARTIAL, ObservationStatus.UNKNOWN)
            else Outcome.FAILED
        )
    if operation == "IMPORT":
        return {
            "confirmed": Outcome.SUCCESS,
            "unknown": Outcome.UNKNOWN,
            "failed": Outcome.FAILED,
            "not_reached": Outcome.FAILED,
        }[wire["result"]]
    return write_goal_outcome(wire["external_effect"], wire["applied_update"])


def _goal_tasks(uow: UnitOfWork, request: OperationRow) -> dict[int, OperationRow]:
    targets = request.data["targets"]
    operation = request.data["operation"]
    goals = {}
    for task in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL"):
        index = task.data.get("goal_index")
        if (
            type(index) is not int
            or not 0 <= index < len(targets)
            or index in goals
            or task.data.get("target") != targets[index]
            or task.data.get("operation") != operation
            or task.record_refs[:1] != (request.id,)
        ):
            raise ServiceUnavailable()
        goals[index] = task
    return goals


def _effect_claims(
    uow: UnitOfWork, request: OperationRow, goals: dict[int, OperationRow]
) -> dict[int, OperationRow]:
    claims = {}
    operation = request.data["operation"]
    for row in work_rows(uow, request, OperationType.TASK):
        if row.action not in EFFECT_TASK_ACTIONS:
            continue
        index = row.data.get("goal_index")
        if (
            type(index) is not int
            or index not in goals
            or index in claims
            or row.action != operation + "_EXTERNAL"
            or row.data.get("execution_claim") is not True
            or row.data.get("goal_task_ref") != goals[index].id
            or row.record_refs != (request.id, goals[index].id, request.data.get("preparation_id"))
        ):
            raise ServiceUnavailable()
        claims[index] = row
    return claims


def version_after_applied_goals(
    uow: UnitOfWork, request: OperationRow, before_index: int, lesson_id: str, approved_version: int
) -> int | None:
    """Follow committed version transitions made by earlier goals of this same approval."""
    earlier = [
        (index, goal)
        for index, goal in enumerate(request.data["targets"][:before_index])
        if goal.get("lesson_id") == lesson_id
    ]
    if not earlier:
        return approved_version
    tasks = _goal_tasks(uow, request)
    claims = _effect_claims(uow, request, tasks)
    operation = request.data["operation"]
    version = approved_version
    for index, goal in earlier:
        if index not in tasks:
            raise ServiceUnavailable()
        task = tasks[index]
        ends = work_rows(uow, task, OperationType.END)
        if len(ends) != 1:
            raise ServiceUnavailable()
        end = ends[0]
        data = end.data.get("result", {})
        wire = data.get("result", {})
        if data.get("goal_index") != index or not _goal_result(operation, goal, wire):
            raise ServiceUnavailable()
        if wire["applied_update"] != "confirmed":
            continue
        claim = claims.get(index)
        if (
            claim is None
            or end.record_refs != (task.id, claim.id)
            or end.data.get("outcome") != Outcome.SUCCESS.value
            or wire["external_effect"] != "confirmed"
        ):
            raise ServiceUnavailable()
        effects = work_rows(uow, claim, OperationType.END)
        if len(effects) != 1 or effects[0].data.get("outcome") != Outcome.SUCCESS.value:
            raise ServiceUnavailable()
        facts = effects[0].data.get("result", {})
        versions = facts.get("applied_lesson_versions")
        if versions is None:
            # Older completed goals lack a version transition. They cannot advance a new claim.
            return None
        if (
            facts.get("external_effect") != "confirmed"
            or not isinstance(versions, dict)
            or type(claim.data.get("lesson_version")) is not int
            or claim.data["lesson_version"] != version
            or type(versions.get("before")) is not int
            or versions["before"] != version
            or type(versions.get("after")) is not int
            or versions["after"] <= version
        ):
            raise ServiceUnavailable()
        version = versions["after"]
    return version


def terminal(
    uow: UnitOfWork, request: OperationRow, representative: OperationRow
) -> JsonObject | None:
    ends = work_rows(uow, representative, OperationType.END)
    if not ends:
        return None
    if len(ends) != 1:
        raise ServiceUnavailable()
    end = ends[0]
    targets = request.data["targets"]
    operation = request.data["operation"]
    by_index = _goal_tasks(uow, request)
    claim_by_index = _effect_claims(uow, request, by_index)
    try:
        if len(by_index) != len(targets):
            raise ValueError
        refs, results, outcomes, read_statuses = [], [], [], []
        for index, goal in enumerate(targets):
            task = by_index[index]
            (goal_end,) = work_rows(uow, task, OperationType.END)
            data = goal_end.data["result"]
            wire = data["result"]
            if data["goal_index"] != index or not _goal_result(operation, goal, wire):
                raise ValueError
            outcome = _goal_outcome(operation, data, wire)
            if goal_end.data["outcome"] != outcome.value or (
                outcome is not Outcome.SUCCESS and not goal_end.data.get("errors")
            ):
                raise ValueError
            if operation in ("CREATE", "UPDATE", "DELETE"):
                claim = claim_by_index.get(index)
                if claim is None:
                    if wire["external_effect"] != "not_reached":
                        raise ValueError
                else:
                    (claim_end,) = work_rows(uow, claim, OperationType.END)
                    if (
                        goal_end.record_refs != (task.id, claim.id)
                        or claim_end.data.get("result", {}).get("external_effect")
                        != wire["external_effect"]
                    ):
                        raise ValueError
            if operation == "READ":
                read_statuses.append(ObservationStatus(data["read_status"]))
            outcomes.append(outcome)
            refs.append(goal_end.id)
            results.append(wire)
        total = aggregate(outcomes) if outcomes else Outcome.SUCCESS
        result = end.data["result"]
        if (
            result["goal_end_refs"] != refs
            or end.record_refs != (representative.id, *refs)
            or result["operation"] != operation
            or result["aggregate_outcome"] != total.value
            or end.data["outcome"] != total.value
            or (total is not Outcome.SUCCESS and not end.data.get("errors"))
            or (
                operation == "READ"
                and result.get("read_status") != aggregate_read(read_statuses).value
            )
        ):
            raise ValueError
        wire = {"operation": operation, "status": "ended", "results": results}
        if not element_is_safe("Work", wire):
            raise ValueError
        return wire
    except (TypeError, ValueError, KeyError, AttributeError):
        raise ServiceUnavailable() from None


def work_status(services: Services, account_id: int, work_id: int) -> JsonObject:
    def read(uow: UnitOfWork) -> JsonObject:
        request, representative = accepted(uow, account_id, work_id)
        final = terminal(uow, request, representative)
        if final is not None:
            return final
        now = services.clock()
        lease = services.live_work.current(account_id, work_id, now)
        tasks = _goal_tasks(uow, request)
        claims = _effect_claims(uow, request, tasks)
        if now >= request.created_at + WORK_DEADLINE or (tasks and lease is None):
            raise ServiceUnavailable()
        result = {
            "operation": request.data["operation"],
            "status": "running" if tasks else "accepted",
        }
        if lease and lease.interaction:
            grant = lease.interaction
            waiting = any(
                index not in claims
                and not work_rows(uow, task, OperationType.END)
                and task.data["target"]["platform_id"] == grant.platform_id
                and task.data["target"].get("url", grant.target_url) == grant.target_url
                for index, task in tasks.items()
            )
            if not waiting or grant.expires_at <= now:
                raise ServiceUnavailable()
            result.update(
                status="interaction_required",
                interaction={
                    "platform_id": lease.interaction.platform_id,
                    "url": lease.interaction.viewer_url,
                    "expires_at": lease.interaction.expires_at.isoformat(),
                },
            )
        return result

    return run_read(services.uow_factory, read)


def finish_goals(
    factory: UnitOfWorkFactory,
    request: OperationRow,
    representative: OperationRow,
    scope_lock: Lock,
) -> None:
    """Commit the representative END after every change goal has its own durable END."""

    def finish(uow: UnitOfWork) -> bool:
        if terminal(uow, request, representative) is not None:
            return True
        tasks = _goal_tasks(uow, request)
        if len(tasks) != len(request.data["targets"]):
            raise ServiceUnavailable()
        ends = []
        for index in sorted(tasks):
            task = tasks[index]
            found = work_rows(uow, task, OperationType.END)
            if len(found) != 1:
                raise ServiceUnavailable()
            ends.append(found[0])
        refs = [end.id for end in ends]
        total = aggregate(Outcome(end.data["outcome"]) for end in ends)
        errors = (
            None
            if total is Outcome.SUCCESS
            else [
                {
                    "code": "EXECUTION_NOT_CONFIRMED",
                    "message": "일부 외부 작업을 완료하지 못했습니다.",
                }
            ]
        )
        OperationWriter(uow.operations).end(
            representative.id,
            total,
            {
                "operation": request.data["operation"],
                "goal_end_refs": refs,
                "aggregate_outcome": total.value,
            },
            errors,
            refs,
        )
        return True

    def reconcile(uow: UnitOfWork) -> bool | None:
        return True if terminal(uow, request, representative) is not None else None

    run_transaction(factory, finish, locks=[scope_lock], reconcile=reconcile)
