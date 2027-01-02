"""W04 validates owned acceptance and terminal evidence without changing application state."""
from datetime import timedelta
import re
from urllib.parse import urlsplit,parse_qs

from app.ports.external import ObservationStatus
from app.ports.types import JsonObject, OperationRow, OperationType
from app.ports.uow import UnitOfWork, UnitOfWorkFactory
from app.services.container import Services
from app.services.errors import NotFound, ServiceUnavailable
from app.services.external import aggregate_read, element_is_safe
from app.services.operations.registry import EFFECT_TASK_ACTIONS
from app.services.operations.retry import valid_recorded_proof
from app.services.operations.outcomes import Outcome, aggregate, write_goal_outcome
from app.services.operations.digest import canonical_digest
from app.services.operations.writer import RECORD_VERSION, OperationWriter
from app.services.read_work import work_rows
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_runtime import WORK_DEADLINE

_ACTIONS = {"W02": {"READ"}, "S06": {"READ"}, "W03": {"CREATE", "UPDATE", "DELETE"}, "I01": {"IMPORT"}}


def accepted(uow: UnitOfWork, account_id: int, work_id: int) -> tuple[OperationRow, OperationRow]:
    request = uow.operations.get(work_id)
    if (request is None or request.account_id != account_id or request.type is not OperationType.REQUEST
            or request.action not in _ACTIONS):
        raise NotFound()
    operation = request.data.get("operation")
    if (request.version != RECORD_VERSION or operation not in _ACTIONS[request.action]
            or not isinstance(request.data.get("targets"), list)):
        raise ServiceUnavailable()
    responses = work_rows(uow, request, OperationType.RESPONSE)
    tasks = work_rows(uow, request, OperationType.TASK, "EXTERNAL_WORK")
    if (len(responses) != 1 or responses[0].data.get("http_status") != 202
            or responses[0].data.get("result") != {"accepted": True, "work_id": work_id}
            or len(tasks) != 1 or tasks[0].data != {"operation": operation, "work_id": work_id}):
        raise ServiceUnavailable()
    return request, tasks[0]


def _goal_result(operation: str, goal: JsonObject, entry: JsonObject) -> bool:
    schema = "ReadResult" if operation == "READ" else "ImportResult" if operation == "IMPORT" else "WriteResult"
    if not element_is_safe(schema, entry) or entry["platform_id"] != goal["platform_id"]:
        return False
    if operation in ("CREATE","UPDATE","DELETE") and entry.get("update_fields") != goal.get("update_fields"):
        return False
    if operation == "IMPORT":
        return (entry["url"] == goal["url"] and
                (entry["lesson_id"] is not None if entry["result"] == "confirmed" and goal["lesson_id"] is None
                 else entry["lesson_id"] == goal["lesson_id"]))
    if entry.get("prompie_membership") != goal.get("prompie_membership"):
        return False
    if entry.get("lesson_id") != goal.get("lesson_id"):
        return False
    if operation == "READ":
        return not goal.get("url") or all(item["url"] == goal["url"] and item.get("lesson_id") == goal["lesson_id"]
                                         for item in entry["items"])
    return "url" not in entry or "url" not in goal or entry["url"] == goal["url"]


def _goal_outcome(operation: str, data: JsonObject, wire: JsonObject) -> Outcome:
    if operation == "READ":
        status = ObservationStatus(data["read_status"])
        if status in (ObservationStatus.CONFIRMED, ObservationStatus.NOT_FOUND):
            return Outcome.SUCCESS
        return (Outcome.UNKNOWN if status in (ObservationStatus.PARTIAL, ObservationStatus.UNKNOWN)
                else Outcome.FAILED)
    if operation == "IMPORT":
        return {"confirmed": Outcome.SUCCESS, "unknown": Outcome.UNKNOWN, "failed": Outcome.FAILED,
                "not_reached": Outcome.FAILED}[wire["result"]]
    return write_goal_outcome(wire["external_effect"], wire["applied_update"])


def _goal_tasks(uow: UnitOfWork, request: OperationRow) -> dict[int, OperationRow]:
    targets = request.data["targets"]
    operation = request.data["operation"]
    goals = {}
    for task in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL"):
        index = task.data.get("goal_index")
        if (type(index) is not int or not 0 <= index < len(targets) or index in goals
                or task.data.get("target") != targets[index] or task.data.get("operation") != operation
                or task.record_refs[:1] != (request.id,)):
            raise ServiceUnavailable()
        goals[index] = task
    return goals


def _effect_claims(uow: UnitOfWork, request: OperationRow,
                   goals: dict[int, OperationRow]) -> dict[int, OperationRow]:
    history: dict[int, dict[int, OperationRow]] = {}
    operation = request.data["operation"]
    for row in work_rows(uow, request, OperationType.TASK):
        if row.action not in EFFECT_TASK_ACTIONS:
            continue
        index = row.data.get("goal_index")
        attempt_no = row.data.get("attempt_no", 1)
        if (type(index) is not int or index not in goals
                or row.action != operation + "_EXTERNAL" or row.data.get("execution_claim") is not True
                or type(attempt_no) is not int or attempt_no not in (1, 2)
                or row.account_id != request.account_id or row.version != request.version
                or row.data.get("goal_task_ref") != goals[index].id
                or row.record_refs[:3] != (request.id, goals[index].id, request.data.get("preparation_id"))):
            raise ServiceUnavailable()
        attempts = history.setdefault(index, {})
        if attempt_no in attempts or len(row.record_refs) != (3 if attempt_no == 1 else 5):
            raise ServiceUnavailable()
        attempts[attempt_no] = row
    claims = {}
    for index, attempts in history.items():
        first = attempts.get(1)
        if first is None:
            raise ServiceUnavailable()
        second = attempts.get(2)
        if second is not None:
            ends = work_rows(uow, first, OperationType.END)
            if (len(ends) != 1 or ends[0].account_id != first.account_id or ends[0].version != first.version
                    or second.record_refs != (*first.record_refs, first.id, ends[0].id)
                    or {k:v for k,v in first.data.items() if k != "attempt_no"} != {k:v for k,v in second.data.items() if k != "attempt_no"}
                    or ends[0].record_refs != (first.id,) or ends[0].data.get("outcome") != Outcome.FAILED.value
                    or ends[0].data.get("result", {}).get("external_effect") != "not_reached"
                    or not valid_recorded_proof(ends[0].data.get("result", {}).get("no_effect_proof"), first.id)):
                raise ServiceUnavailable()
        claims[index] = second or first
    return claims


def version_after_applied_goals(uow: UnitOfWork, request: OperationRow, before_index: int,
                                lesson_id: str, approved_version: int) -> int | None:
    """Follow committed version transitions made by earlier goals of this same approval."""
    earlier = [(index, goal) for index, goal in enumerate(request.data["targets"][:before_index])
               if goal.get("lesson_id") == lesson_id]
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
        if (claim is None or end.record_refs != (task.id, claim.id) or end.data.get("outcome") != Outcome.SUCCESS.value
                or wire["external_effect"] != "confirmed"):
            raise ServiceUnavailable()
        effects = work_rows(uow, claim, OperationType.END)
        if len(effects) != 1 or effects[0].data.get("outcome") != Outcome.SUCCESS.value:
            raise ServiceUnavailable()
        facts = effects[0].data.get("result", {})
        versions = facts.get("applied_lesson_versions")
        if versions is None:
            # Older completed goals lack a version transition. They cannot advance a new claim.
            return None
        if (facts.get("external_effect") != "confirmed" or not isinstance(versions, dict)
                or type(claim.data.get("lesson_version")) is not int or claim.data["lesson_version"] != version
                or type(versions.get("before")) is not int or versions["before"] != version
                or type(versions.get("after")) is not int or versions["after"] <= version):
            raise ServiceUnavailable()
        version = versions["after"]
    return version


def terminal(uow: UnitOfWork, request: OperationRow, representative: OperationRow) -> JsonObject | None:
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
            goal_end, = work_rows(uow, task, OperationType.END)
            data = goal_end.data["result"]
            wire = data["result"]
            if data["goal_index"] != index or not _goal_result(operation, goal, wire):
                raise ValueError
            outcome = _goal_outcome(operation, data, wire)
            if goal_end.data["outcome"] != outcome.value or (outcome is not Outcome.SUCCESS and not goal_end.data.get("errors")):
                raise ValueError
            if operation in ("CREATE", "UPDATE", "DELETE"):
                claim = claim_by_index.get(index)
                if claim is None:
                    if wire["external_effect"] != "not_reached":
                        raise ValueError
                else:
                    claim_end, = work_rows(uow, claim, OperationType.END)
                    if (goal_end.record_refs != (task.id, claim.id)
                            or claim_end.data.get("result", {}).get("external_effect") != wire["external_effect"]):
                        raise ValueError
            if operation == "READ":
                read_statuses.append(ObservationStatus(data["read_status"]))
            outcomes.append(outcome)
            refs.append(goal_end.id)
            results.append(wire)
        total = aggregate(outcomes) if outcomes else Outcome.SUCCESS
        result = end.data["result"]
        if (result["goal_end_refs"] != refs or end.record_refs != (representative.id, *refs)
                or result["operation"] != operation or result["aggregate_outcome"] != total.value
                or end.data["outcome"] != total.value or (total is not Outcome.SUCCESS and not end.data.get("errors"))
                or (operation == "READ" and result.get("read_status") != aggregate_read(read_statuses).value)):
            raise ValueError
        wire = {"operation": operation, "status": "ended", "results": results}
        if not element_is_safe("Work", wire):
            raise ValueError
        return wire
    except (TypeError, ValueError, KeyError, AttributeError):
        raise ServiceUnavailable() from None


def _current_checks(uow, account_id, request, representative, final):
    if final["operation"] not in ("CREATE", "UPDATE", "DELETE"):
        return []
    from app.services.lesson.observations import _read_results
    from app.services.lesson.reconciliation import ACTION, confirmed_absence
    work_end, = work_rows(uow, representative, OperationType.END)
    checks = {}
    keys = {(r["lesson_id"], r["platform_id"], r["url"]) for r in final["results"] if r.get("url")}
    if not keys:
        return []
    for goal, wire, end in _read_results(uow, account_id):
        key = (goal.get("lesson_id"), goal["platform_id"], goal.get("url"))
        if key not in keys or end.id <= work_end.id:
            continue
        # A READ accepted before the write ended is no evidence of subsequent state.
        task = uow.operations.get(end.record_refs[0])
        if task is None or not task.record_refs or task.record_refs[0] <= work_end.id:
            continue
        status=end.data.get("result", {}).get("read_status")
        mark = ("not_found" if status == "not_found" and confirmed_absence(goal, wire) else
                "present" if status == "confirmed" and len(wire.get("items", [])) == 1 and wire["items"][0].get("url") == goal["url"] else "unknown")
        if key in checks and checks[key]["read_end_id"] > end.id:
            continue
        reconciliation = any(
            any(e.data.get("outcome") == "SUCCESS" and e.data.get("result", {}).get("applied_update") == "confirmed"
                for e in work_rows(uow, t, OperationType.END))
            for t in work_rows(uow, end, OperationType.TASK, ACTION)
        )
        checks[key] = {"lesson_id": key[0], "platform_id": key[1], "url": key[2], "presence": mark,
                       "observed_at": end.created_at.isoformat(), "read_end_id": end.id,
                       "reconciled": reconciliation}
    return list(checks.values())


def _progress(uow, request, tasks, claims, lease):
    rows=[]
    for index, goal in enumerate(request.data["targets"]):
        state="pending"
        task=tasks.get(index)
        if task is not None:
            ends=work_rows(uow,task,OperationType.END)
            if len(ends)>1:
                raise ServiceUnavailable()
            if ends:
                data=ends[0].data["result"]
                wire=data["result"]
                if not _goal_result(request.data["operation"],goal,wire) or _goal_outcome(request.data["operation"],data,wire).value!=ends[0].data.get("outcome"):
                    raise ServiceUnavailable()
                row={"goal_index":index,"lesson_id":goal.get("lesson_id"),"platform_id":goal["platform_id"],"state":"ended"}
                if request.data["operation"] == "READ":
                    # The status is only a summary of a committed, owned goal.
                    # Do not expose items or imply the whole W02 has completed.
                    row["read_status"]=data["read_status"]
                    if wire.get("read_status") != row["read_status"]:
                        raise ServiceUnavailable()
                else:
                    row.update(external_effect=wire["external_effect"],applied_update=wire["applied_update"])
                    if isinstance(wire.get("execution_diagnostic"),dict):
                        row["execution_diagnostic"]=wire["execution_diagnostic"]
                rows.append(row)
                continue
            state="running"
            if (lease and lease.interaction and index not in claims and
                    goal["platform_id"]==lease.interaction.platform_id and
                    goal.get("url",lease.interaction.target_url)==lease.interaction.target_url):
                state="login_required"
        rows.append({"goal_index":index,"lesson_id":goal.get("lesson_id"),"platform_id":goal["platform_id"],"state":state})
    return rows


def work_status(services: Services, account_id: int, work_id: int) -> JsonObject:
    def read(uow: UnitOfWork) -> JsonObject:
        request, representative = accepted(uow, account_id, work_id)
        final = terminal(uow, request, representative)
        if final is not None:
            checks = _current_checks(uow, account_id, request, representative, final)
            return {**final, **({"current_checks": checks} if checks else {})}
        now = services.clock()
        lease = services.live_work.current(account_id, work_id, now)
        tasks = _goal_tasks(uow, request)
        claims = _effect_claims(uow, request, tasks)
        if now >= request.created_at + WORK_DEADLINE or (tasks and lease is None):
            # READ COMMITTED: a worker can commit its representative END after
            # the first terminal read and release the process-local lease before
            # current(). Reread durable, owned evidence once before failing closed.
            # No writes, dispatch, or replay; genuinely absent/malformed evidence
            # still raises ServiceUnavailable.
            final = terminal(uow, request, representative)
            if final is not None:
                checks = _current_checks(uow, account_id, request, representative, final)
                return {**final, **({"current_checks": checks} if checks else {})}
            raise ServiceUnavailable()
        result = {"operation": request.data["operation"], "status": "running" if tasks else "accepted"}
        if lease and lease.interaction:
            grant = lease.interaction
            waiting = any(index not in claims and not work_rows(uow, task, OperationType.END)
                          and task.data["target"]["platform_id"] == grant.platform_id
                          and task.data["target"].get("url", grant.target_url) == grant.target_url
                          for index, task in tasks.items())
            if not waiting or grant.expires_at <= now:
                raise ServiceUnavailable()
            result.update(status="interaction_required", interaction={
                "platform_id": lease.interaction.platform_id, "url": lease.interaction.viewer_url,
                "expires_at": lease.interaction.expires_at.isoformat(),
            })
        if request.data["operation"] in ("READ", "CREATE", "UPDATE", "DELETE"):
            result["target_progress"]=_progress(uow, request, tasks, claims, lease)
        return result

    return run_read(services.uow_factory, read)


def finish_goals(factory: UnitOfWorkFactory, request: OperationRow, representative: OperationRow,
                 scope_lock: Lock) -> None:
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
        errors = None if total is Outcome.SUCCESS else [
            {"code": "EXECUTION_NOT_CONFIRMED", "message": "일부 외부 작업을 완료하지 못했습니다."}
        ]
        OperationWriter(uow.operations).end(representative.id, total, {
            "operation": request.data["operation"], "goal_end_refs": refs, "aggregate_outcome": total.value,
        }, errors, refs)
        return True

    def reconcile(uow: UnitOfWork) -> bool | None:
        return True if terminal(uow, request, representative) is not None else None

    run_transaction(factory, finish, locks=[scope_lock], reconcile=reconcile)


def external_write_scope(account_id, platform_id, lesson_id, url=None):
    identity = {"platform_id": platform_id, "url": url} if url else {"platform_id": platform_id, "lesson_id": str(lesson_id), "account_id": account_id}
    return "external:" + canonical_digest(identity)


def _claim_blocks(uow: UnitOfWork, claim: OperationRow) -> bool:
    ends = work_rows(uow, claim, OperationType.END)
    if len(ends) != 1:
        return True
    if ends[0].data.get("outcome") == Outcome.UNKNOWN.value:
        from app.services.lesson.soomgo_reconciliation import baseline_released
        from app.services.lesson.kmong_create_absence import creation_absence_released
        from app.services.lesson.kmong_cover_reconciliation import cover_baseline_released
        return not (baseline_released(uow, claim) or creation_absence_released(uow, claim) or cover_baseline_released(uow, claim))
    if ends[0].data.get("outcome") == Outcome.SUCCESS.value:
        task_id = claim.data.get("goal_task_ref")
        if type(task_id) is not int:
            return True
        task = uow.operations.get(task_id)
        if (task is None or task.account_id != claim.account_id or task.version != claim.version):
            return True
        goal_ends = work_rows(uow, task, OperationType.END)
        if len(goal_ends) != 1:
            return True
        applied = goal_ends[0].data.get("result", {}).get("result", {}).get("applied_update")
        if applied not in ("confirmed", "not_required"):
            return True
    return False


def active_external_write_scope(uow: UnitOfWork, scope: str, *, excluding_claim: int | None = None) -> bool:
    return any(_claim_blocks(uow, claim) for claim in uow.operations.list_claims_by_scope(scope)
               if claim.id != excluding_claim)


def independent_delete_basis(uow, account_id, platform_id, lesson_id, url, now):
    """New DELETE only, not reconciliation of a prior UNKNOWN UPDATE.

    A completed worker result and a later successful exact-target W02 permit a
    separate, independently approved removal. No old END changes, no replay,
    no relief for a missing worker, unknown CREATE/DELETE, or other owner.
    The browser still verifies the native owner-delete control before effect.
    """
    if not isinstance(url,str):
        return None
    parts=urlsplit(url); query=parse_qs(parts.query,keep_blank_values=True)
    playa_target = (
        (parts.scheme, parts.netloc, parts.path, parts.fragment)
        == ("https", "hiphopplaya.com", "/g2/bbs/board.php", "")
        and set(query) == {"bo_table", "wr_id"} and query.get("bo_table") == ["advertise"]
        and len(query.get("wr_id", [])) == 1 and query["wr_id"][0].isascii()
        and query["wr_id"][0].isdigit()
    )
    prompie_target = (
        (parts.scheme, parts.netloc, parts.query, parts.fragment) == ("https", "prompie.com", "", "")
        and re.fullmatch(r"/partners/profile/me/lesson/[A-Za-z0-9_-]{1,80}/", parts.path) is not None
    )
    if not (playa_target or prompie_target):
        return None
    target={"platform_id":platform_id,"lesson_id":str(lesson_id),"url":url}
    scope=external_write_scope(account_id,platform_id,lesson_id,url)
    blocking=[c for c in uow.operations.list_claims_by_scope(scope) if _claim_blocks(uow,c)]
    if not blocking:
        return None
    terminal_ids=[]
    for claim in blocking:
        if claim.account_id!=account_id or claim.action!="UPDATE_EXTERNAL" or len(claim.record_refs) not in (3, 5):
            return None
        ends=work_rows(uow,claim,OperationType.END)
        if len(ends)!=1 or ends[0].data.get("outcome")!=Outcome.UNKNOWN.value:
            return None
        request,representative=accepted(uow,account_id,claim.record_refs[0])
        if request.data.get("operation")!="UPDATE":
            return None
        index=claim.data.get("goal_index")
        if type(index) is not int or not 0<=index<len(request.data["targets"]) or request.data["targets"][index]!=target:
            return None
        result=terminal(uow,request,representative)
        if result is None:
            return None
        wire=result["results"][index]
        if (wire.get("external_effect")!="unknown" or wire.get("applied_update")!="not_required"
                or wire.get("execution_diagnostic")!={"stage":"save","reason_code":"response_lost"}):
            return None
        representative_end,=work_rows(uow,representative,OperationType.END)
        terminal_ids.append(representative_end.id)
    # The most recent exact-target observation must itself be confirmed and
    # completed after all old work; a failed/newer observation invalidates it.
    requests=uow.operations.find_requests(account_id,"W02",{"targets":[target]})
    if not requests:
        return None
    read,representative=accepted(uow,account_id,requests[-1].id)
    if read.id<=max(terminal_ids) or now-read.created_at>timedelta(minutes=15) or read.created_at>now:
        return None
    observed=terminal(uow,read,representative)
    if observed is None:
        return None
    indices=[i for i,g in enumerate(read.data["targets"]) if g==target]
    if len(indices)!=1:
        return None
    index=indices[0]
    goal_task=_goal_tasks(uow,read)[index]
    end,=work_rows(uow,goal_task,OperationType.END)
    wire=observed["results"][index]
    items=wire.get("items",[])
    if (end.data.get("result",{}).get("read_status")!="confirmed" or len(items)!=1
            or items[0].get("url")!=url or items[0].get("lesson_id")!=str(lesson_id)
            or not items[0].get("title")):
        return None
    return {"prior_update_claim_ids":[c.id for c in blocking],"read_work_id":read.id,"read_goal_end_id":end.id}
