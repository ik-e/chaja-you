"""Reconcile a verified current Kmong media baseline; historical UNKNOWN is immutable."""
from dataclasses import replace
import re
from uuid import UUID

from app.ports.types import OperationType
from app.services.errors import ServiceError, ServiceUnavailable
from app.services.kmong_media_delta import FIELD, CURRICULUM_FIELD, VIDEO_FIELD, valid_media_guard, media_routes_match, confirmed_media_replacement
from app.services.lesson.materials import media_reference, validate_material_targets
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.reference.service import group_platforms
from app.services.transaction import Lock, run_read, run_transaction

ACTION = "RECONCILE_KMONG_COVER_BASELINE"
UNCHANGED_ACTION = "RECONCILE_KMONG_MEDIA_UNCHANGED"
UNCHANGED = "unchanged_curriculum"

def _digest(value):
    return "sha256:" + canonical_digest(value)

def observed_replacement(values, guard):
    if not valid_media_guard(guard) or guard["field"]!=FIELD:
        return None
    if values.get("KMONG-OWNER-REGISTRATION-STATUS") != "\uc2b9\uc778 \uc804":
        return None
    context = {k:v for k,v in values.items() if k not in {FIELD,"KMONG-OWNER-REGISTRATION-STATUS"}}
    if context != guard["context"]:
        return None
    rows = values.get(FIELD)
    if not isinstance(rows, list) or len(rows)!=1 or not isinstance(rows[0], dict) or set(rows[0])!={"file_name","url"}:
        return None
    item=rows[0]
    name,url=item["file_name"],item["url"]
    if (not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.(?:png|jpe?g)",name,re.I)
            or not isinstance(url,str) or media_reference(url,"image")!=url
            or url!="https://static.cdn.kmong.com/gigs/"+name or rows==guard["before"]):
        return None
    return url

def cover_baseline_released(uow, claim):
    if claim.action!="UPDATE_EXTERNAL":
        return False
    rows=[m for action in (ACTION,UNCHANGED_ACTION) for m in uow.operations.find_by_first_ref(claim.id,OperationType.TASK,action)]
    if len(rows)!=1:
        return False
    marker=rows[0]
    if (marker.account_id!=claim.account_id or marker.version!=claim.version
            or len(marker.record_refs)!=3 or marker.record_refs[0]!=claim.id
            or marker.data.get("scope_key")!=claim.data.get("scope_key")
            or marker.data.get("prior_effect")!="unknown"):
        return False
    ends=uow.operations.find_by_first_ref(marker.id,OperationType.END)
    return (len(ends)==1 and ends[0].account_id==claim.account_id and ends[0].version==claim.version
            and ends[0].data.get("outcome")=="SUCCESS"
            and ends[0].data.get("result")=={"current_baseline":"confirmed","prior_effect":"unknown","applied_update":"not_required" if marker.action==UNCHANGED_ACTION else "confirmed"})

def reconcile_cover_baseline(services, read_request, goal, read_end_id):
    """Require exact later owner observation, approved immutable bytes and all other facts unchanged."""
    from app.services.work_status import accepted, terminal, external_write_scope, _claim_blocks
    from app.services.read_work import work_rows
    from app.services.change_work import _preparation, _goal_conflict
    from app.services.preparation.observed_update import exact_observed_values, ObservationInvalid
    from app.services.lesson.observations import _read_results
    from app.services.file_cleanup import cleanup_fenced
    url=goal.get("url")
    if (not isinstance(url,str) or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+",url)
            or not goal.get("lesson_id") or services.observed_image_checksum is None or services.storage is None):
        return 0
    account_id=read_request.account_id
    lid,pid=UUID(goal["lesson_id"]),goal["platform_id"]
    target={"lesson_id":str(lid),"platform_id":pid,"url":url}
    scope=external_write_scope(account_id,pid,lid,url)
    def candidate(uow):
        claims=sorted(uow.operations.list_claims_by_scope(scope),key=lambda c:c.id)
        if not claims or any(c.account_id!=account_id for c in claims):
            return None
        claim=claims[-1]
        if (cover_baseline_released(uow,claim) or claim.action!="UPDATE_EXTERNAL"
                or claim.data.get("execution_claim") is not True or any(_claim_blocks(uow,c) for c in claims[:-1])):
            return None
        ends=work_rows(uow,claim,OperationType.END)
        if len(ends)!=1 or ends[0].id>=read_request.id or ends[0].data.get("outcome")!="UNKNOWN" or ends[0].data.get("result",{}).get("external_effect")!="unknown":
            return None
        request,rep=accepted(uow,account_id,claim.record_refs[0])
        final=terminal(uow,request,rep); idx=claim.data.get("goal_index")
        if (final is None or request.action!="W03" or request.data.get("operation")!="UPDATE"
                or type(idx) is not int or not 0<=idx<len(request.data["targets"])
                or any(request.data["targets"][idx].get(k)!=v for k,v in target.items())):
            return None
        if final["results"][idx].get("external_effect")!="unknown" or final["results"][idx].get("applied_update")!="not_required":
            return None
        work_ends=work_rows(uow,rep,OperationType.END)
        if len(work_ends)!=1 or work_ends[0].id>=read_request.id:
            return None
        basis=_preparation(uow,account_id,request.data["preparation_id"])
        matches=[b for b in basis["targets"] if all(b.get(k)==v for k,v in {"lesson_id":str(lid),"platform_id":pid,"target_url":url,"executable":True}.items())]
        if len(matches)!=1:
            return None
        b=matches[0]; pins=b["pins"]; guard=pins.get("kmong_delta_guard")
        if not valid_media_guard(guard):
            return None
        end=uow.operations.get(read_end_id)
        if (end is None or end.account_id!=account_id or end.type is not OperationType.END
                or end.data.get("outcome")!="SUCCESS" or end.data.get("result",{}).get("read_status")!="confirmed"):
            return None
        task=uow.operations.get(end.record_refs[0])
        if (task is None or task.account_id!=account_id or task.action!="EXTERNAL_GOAL"
                or task.record_refs!=(read_request.id,) or task.data.get("target")!=target or task.data.get("operation")!="READ"
                or task.data.get("reference_row_id")!=pins.get("reference_row_id")
                or task.data.get("reference_version")!=pins.get("reference_version")
                or "sha256:"+str(task.data.get("reference_digest"))!=pins.get("reference_digest")):
            return None
        wire=end.data["result"]["result"]
        try:
            values,_=exact_observed_values({"operation":"READ","status":"ended","results":[wire]},pid,lid,url,services.clock(),kmong=True)
        except ObservationInvalid:
            return None
        observed=observed_replacement(values,guard)
        if observed is None and guard["field"]==VIDEO_FIELD:
            rows=values.get(VIDEO_FIELD)
            if (isinstance(rows,list) and len(rows)==1 and isinstance(rows[0],dict)
                and set(rows[0])=={"file_name"} and isinstance(rows[0]["file_name"],str)
                and re.fullmatch(r"[A-Za-z0-9_-]+[.]mp4",rows[0]["file_name"])
                and rows!=guard["before"]
                and values=={**guard["context"],VIDEO_FIELD:rows,"KMONG-OWNER-REGISTRATION-STATUS":"\uc2b9\uc778 \uc804"}):
                observed="https://static.cdn.kmong.com/gigs/video/"+rows[0]["file_name"]
        if observed is None and guard["field"]==CURRICULUM_FIELD and values=={**guard["context"],CURRICULUM_FIELD:guard["before"],"KMONG-OWNER-REGISTRATION-STATUS":"\uc2b9\uc778 \uc804"}:
            observed=UNCHANGED
        if observed is None or any(g==goal and other.id>end.id for g,_,other in _read_results(uow,account_id)):
            return None
        row=uow.lessons.get(lid,account_id)
        group=next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id==pid),None)
        if (row is None or row.retired_at is not None or row.version!=pins.get("lesson_version")
                or group is None or group.current is None or group.homepage_url!="https://kmong.com"
                or group.current.id!=pins.get("reference_row_id") or _digest(group.current.reference)!=pins.get("reference_digest")
                or not media_routes_match(row.materials,b)):
            return None
        if observed==UNCHANGED or guard["field"]==VIDEO_FIELD:
            from app.adapters.platform_seed.kmong_media_candidate import QA_URL, QA_LESSON, is_candidate
            if url!=QA_URL or str(lid)!=QA_LESSON or not is_candidate(group.current.reference):
                return None
        pos=guard["position"]
        applied=row.applied or []
        if not 0<=pos<len(applied) or applied[pos]["url"]!=url or applied[pos]["platform_id"] not in {r.id for r in group.rows} or _digest(applied[pos])!=pins.get("applied_digest"):
            return None
        material,=b["material_files"]
        try:
            fid=UUID(material["file_id"])
        except (KeyError,TypeError,ValueError):
            return None
        if material["url"]!=f"{services.materials_base_url}/materials/{fid}" or cleanup_fenced(uow,account_id,fid):
            return None
        try:
            _goal_conflict(uow,account_id,[target])
            if any(_claim_blocks(uow,c) for c in uow.operations.list_claims_by_scope(external_write_scope(account_id,pid,lid))):
                return None
        except ServiceError:
            return None
        return claim,work_ends[0],row,b,observed,fid,material.get("sha256")
    initial=run_read(services.uow_factory,candidate)
    if initial is None:
        return 0
    claim,work_end,row,b,observed,fid,sha=initial
    # Storage/CDN I/O outside DB locks. An unavailable provider leaves the old
    # historical fence intact and does not invalidate the completed W02 result.
    try:
        facts=services.storage.stat_final(account_id,fid)
        checksum=services.observed_video_checksum if b["pins"]["kmong_delta_guard"]["field"]==VIDEO_FIELD else services.observed_image_checksum
        if not sha or facts is None or facts.sha256!=sha or (observed!=UNCHANGED and (checksum is None or checksum(observed)!=sha)):
            return 0
    except Exception:
        import logging
        logging.getLogger(__name__).warning("Could not verify observed cover bytes")
        return 0
    action=UNCHANGED_ACTION if observed==UNCHANGED else ACTION
    def prior(uow):
        if not cover_baseline_released(uow,claim):
            return None
        marker,=uow.operations.find_by_first_ref(claim.id,OperationType.TASK,action)
        if marker.record_refs[1]!=read_end_id:
            return None
        end,=uow.operations.find_by_first_ref(marker.id,OperationType.END)
        return end.id
    def store(uow):
        existing=prior(uow)
        if existing is not None:
            return existing
        current=candidate(uow)
        if current is None or current!=initial:
            return 0
        if observed==UNCHANGED:
            writer=OperationWriter(uow.operations)
            marker=writer.task(account_id,action,(claim.id,read_end_id,work_end.id),{**target,"scope_key":scope,"prior_effect":"unknown","read_work_id":read_request.id})
            return writer.end(marker,Outcome.SUCCESS,{"current_baseline":"confirmed","prior_effect":"unknown","applied_update":"not_required"})
        materials=confirmed_media_replacement(row.materials,b,b["pins"]["kmong_delta_guard"]["position"])
        writer=OperationWriter(uow.operations)
        marker=writer.task(account_id,ACTION,(claim.id,read_end_id,work_end.id),{**target,"scope_key":scope,"prior_effect":"unknown","read_work_id":read_request.id,"checksum":sha})
        marker_end=writer.end(marker,Outcome.SUCCESS,{"current_baseline":"confirmed","prior_effect":"unknown","applied_update":"confirmed"})
        applied=list(row.applied)
        pos=b["pins"]["kmong_delta_guard"]["position"]
        applied[pos]={**applied[pos],"record_id":marker_end}
        validate_material_targets(materials,{"draft":row.draft,"latest":row.latest,"applied":applied})
        if not uow.lessons.update(replace(row,applied=applied,materials=materials),row.version):
            raise ServiceUnavailable()
        return marker_end
    return run_transaction(services.uow_factory,store,locks=[Lock.account(account_id),Lock.file(account_id,fid),Lock.scope(scope)],reconcile=prior)
