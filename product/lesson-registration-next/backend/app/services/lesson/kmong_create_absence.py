"""Release a known Kmong trial CREATE scope only after confirmed owner-list removal.

A historical UNKNOWN remains immutable. The marker permits only a separately
prepared and approved new operation; it never replays a claim.
"""
import re
from uuid import UUID

from app.ports.types import OperationType
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.reference.service import group_platforms
from app.services.transaction import Lock, run_read, run_transaction
from app.services.errors import ServiceError

ACTION = "RECONCILE_CREATE_ABSENCE"


def complete_absent(wire, marker, url, title):
    if marker is not True or wire.get("read_status") != "confirmed" or wire.get("lesson_id") is not None:
        return False
    items = wire.get("items")
    if not isinstance(items, list) or any(not isinstance(i, dict) or i.get("error") or not isinstance(i.get("url"), str) for i in items):
        return False
    return (len({i["url"] for i in items}) == len(items)
            and not any(i["url"] == url or i.get("title") == title for i in items))


def creation_absence_released(uow, claim):
    if claim.action != "CREATE_EXTERNAL":
        return False
    rows = uow.operations.find_by_first_ref(claim.id, OperationType.TASK, ACTION)
    if len(rows) != 1:
        return False
    row = rows[0]
    if (row.account_id != claim.account_id or row.version != claim.version or len(row.record_refs) != 4
            or row.data.get("scope_key") != claim.data.get("scope_key") or row.data.get("prior_effect") != "unknown"):
        return False
    ends = uow.operations.find_by_first_ref(row.id, OperationType.END)
    return (len(ends) == 1 and ends[0].account_id == claim.account_id and ends[0].version == claim.version
            and ends[0].data.get("outcome") == "SUCCESS"
            and ends[0].data.get("result") == {"current_baseline":"confirmed_absent","prior_effect":"unknown"})


def reconcile_created_absence(services, read_request, goal, read_end_id):
    """Qualify one witnessed, identified, unlinked UNKNOWN create only."""
    from app.services.work_status import accepted, terminal, external_write_scope, _claim_blocks, work_rows
    from app.services.change_work import _preparation
    from app.services.lesson.observations import _read_results
    from app.services.identity.service import IdentityService

    if set(goal) != {"platform_id"}:
        return 0
    owner = read_request.account_id
    pid = goal["platform_id"]
    def inventory(uow):
        group = next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id == pid), None)
        if group is None or group.current is None or group.current.homepage_url != "https://kmong.com":
            return []
        return [l.id for l in uow.lessons.list_active(owner)]

    count = 0
    for lesson_id in run_read(services.uow_factory, inventory):
        scope = external_write_scope(owner,pid,lesson_id)
        exact_target = {"platform_id":pid,"lesson_id":str(lesson_id)}
        def store(uow):
            IdentityService._active(uow,owner)
            claims = sorted(uow.operations.list_claims_by_scope(scope),key=lambda c:c.id)
            if not claims or any(c.account_id != owner for c in claims):
                return 0
            claim = claims[-1]
            if (claim.action != "CREATE_EXTERNAL" or claim.data.get("execution_claim") is not True
                    or creation_absence_released(uow,claim) or any(_claim_blocks(uow,c) for c in claims[:-1])):
                return 0
            ends=work_rows(uow,claim,OperationType.END)
            if len(ends)!=1 or ends[0].data.get("outcome")!="UNKNOWN" or ends[0].id>=read_request.id:
                return 0
            req,rep=accepted(uow,owner,claim.record_refs[0])
            final=terminal(uow,req,rep)
            idx=claim.data.get("goal_index")
            if (final is None or req.action!="W03" or req.data.get("operation")!="CREATE"
                    or type(idx) is not int or not 0<=idx<len(req.data["targets"])
                    or any(req.data["targets"][idx].get(k)!=v for k,v in exact_target.items())
                    or req.data["targets"][idx].get("url") is not None):
                return 0
            wire=final["results"][idx]
            url=wire.get("url")
            if (wire.get("external_effect")!="unknown" or wire.get("applied_update")!="not_required"
                    or wire.get("execution_diagnostic") not in ({"stage":"input","reason_code":"response_lost"},{"stage":"page_access","reason_code":"page_unavailable"},{"stage":"input","reason_code":"input_unavailable"})
                    or not isinstance(url,str) or re.fullmatch(r"https://kmong\.com/gig/[0-9]+",url) is None):
                return 0
            rep_end,=work_rows(uow,rep,OperationType.END)
            if rep_end.id>=read_request.id:
                return 0
            prepared=_preparation(uow,owner,req.data["preparation_id"])
            targets=[t for t in prepared["targets"] if t.get("platform_id")==pid and t.get("lesson_id")==str(lesson_id) and t.get("executable") is True]
            if len(targets)!=1:return 0
            titles=[i.get("value") for i in targets[0].get("plan_items",[]) if i.get("field_id")=="KMONG-P07-F01"]
            if len(titles)!=1 or not isinstance(titles[0],str) or not titles[0].strip():
                return 0
            title=titles[0]
            group=next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id==pid),None)
            if group is None or group.current is None or group.current.homepage_url!="https://kmong.com":
                return 0
            active=uow.lessons.get(lesson_id,owner)
            ids={r.id for r in group.rows}
            if active is None or active.retired_at is not None or any(a["platform_id"] in ids for a in active.applied or []):
                return 0
            if any(a["platform_id"] in ids and a["url"]==url for l in uow.lessons.list_active(owner) for a in l.applied or []):
                return 0
            readings=[(g,w,e) for g,w,e in _read_results(uow,owner) if g==goal and e.id>rep_end.id]
            if not readings:return 0
            _,latest,end=max(readings,key=lambda x:x[2].id)
            if end.id!=read_end_id or end.account_id!=owner or end.data.get("outcome")!="SUCCESS":
                return 0
            task=uow.operations.get(end.record_refs[0])
            if (task is None or task.record_refs!=(read_request.id,) or task.data.get("reference_row_id")!=group.current.id
                    or not complete_absent(latest,end.data.get("result",{}).get("owner_list_complete"),url,title)):
                return 0
            witnesses=[e for _,w,e in readings if e.id<end.id and e.data.get("outcome")=="SUCCESS" and w.get("read_status")=="confirmed"
                       and any(i.get("url")==url and i.get("title")==title
                               and i.get("observation",{}).get("registration_status",{}).get("value")=="승인 전"
                               for i in w.get("items",[]))]
            if not witnesses:return 0
            present=max(witnesses,key=lambda e:e.id)
            writer=OperationWriter(uow.operations)
            marker=writer.task(owner,ACTION,(claim.id,present.id,end.id,rep_end.id),
                               {**exact_target,"url":url,"scope_key":scope,"prior_effect":"unknown","read_work_id":read_request.id})
            writer.end(marker,Outcome.SUCCESS,{"current_baseline":"confirmed_absent","prior_effect":"unknown"})
            return 1
        try:
            count+=run_transaction(services.uow_factory,store,locks=[Lock.account(owner),Lock.scope(scope)])
        except ServiceError:
            continue
    return count
