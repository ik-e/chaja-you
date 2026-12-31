"""Read-only, owner-bound reconciliation of deletion outside Chaja-you.

The old approved-DELETE/UNKNOWN reconciliation remains independent. This path
never asserts a historical write effect or creates another external record.
"""
from datetime import datetime, timedelta
import re
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

from app.ports.external import ObservationStatus
from app.ports.types import OperationType
from app.services.errors import ServiceError, ServiceUnavailable
from app.services.lesson.materials import remove_applied_link
from app.services.lesson.reconciliation import ACTION, confirmed_absence
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.safety import assert_safe_payload, UnsafePayload
from app.services.operations.writer import OperationWriter
from app.services.reference.service import ReferenceService, group_platforms
from app.services.transaction import Lock, run_transaction


ABSENCE_REASONS = frozenset({'exact_http_not_found','owner_inventory_exact_absence'})
MAX_AGE=timedelta(minutes=5)


def _fresh(at,now):
    return isinstance(at,datetime) and at.tzinfo is not None and timedelta(0)<=now-at<=MAX_AGE


def _same_identity(left,right):
    if left==right:return True
    try:a,b=urlsplit(left),urlsplit(right)
    except (ValueError,TypeError):return True  # malformed identity cannot prove absence
    if (a.scheme,a.netloc,a.path.rstrip('/'))!=(b.scheme,b.netloc,b.path.rstrip('/')):return False
    # Board links can append observed presentation parameters. Never regard
    # matching board+post ID as absent just because its query has changed.
    if a.netloc=='hiphopplaya.com' and a.path=='/g2/bbs/board.php':
        x,y=parse_qs(a.query),parse_qs(b.query)
        return x.get('bo_table')==y.get('bo_table') and x.get('wr_id')==y.get('wr_id')
    return True  # conservative same path, differing query is not absence proof


def absence_proof(detail,inventory,target,now):
    if (detail.status is not ObservationStatus.NOT_FOUND or detail.reason_code not in ABSENCE_REASONS
            or inventory.status is not ObservationStatus.CONFIRMED or inventory.reason_code!='owner_list_complete'
            or not _fresh(detail.observed_at,now) or not _fresh(inventory.observed_at,now)
            or inventory.observed_at<detail.observed_at):
        return None
    urls=[item['url'] for item in inventory.items]
    if any(_same_identity(url,target.url) or item.get('error') or item.get('lesson_id')==str(target.lesson_id)
           for url,item in zip(urls,inventory.items)):
        return None
    if len(urls)!=len(set(urls)):
        return None
    return {'detail_reason':detail.reason_code,'detail_observed_at':detail.observed_at.isoformat(),
            'owner_list_observed_at':inventory.observed_at.isoformat(),'owner_list_count':len(urls),
            'owner_list_digest':canonical_digest(sorted(urls)),'exact_target_absent':True}


def current_applied(uow,account_id,goal):
    """Unique owner and linkage, independently of any external read."""
    groups=group_platforms(uow.platforms.list_all())
    anchors={r.id:g.anchor_id for g in groups for r in g.rows}
    lid=UUID(goal['lesson_id']);pid=goal['platform_id'];url=goal['url']
    lesson=uow.lessons.get(lid,account_id)
    if lesson is None or lesson.retired_at is not None:return None
    positions=[i for i,a in enumerate(lesson.applied or []) if anchors.get(a['platform_id'])==pid]
    if len(positions)!=1 or lesson.applied[positions[0]]['url']!=url:return None
    matches=[l.id for l in uow.lessons.list_active(account_id) for a in l.applied or []
             if anchors.get(a['platform_id'])==pid and _same_identity(a['url'],url)]
    if matches!=[lid]:return None
    return lesson,positions[0],lesson.applied[positions[0]]


def reconcile_outside_absence(services,read_request,goal,read_end_id):
    from app.services.change_work import _goal_conflict
    from app.services.identity.service import IdentityService
    from app.services.lesson.observations import _read_results
    from app.services.read_work import work_rows
    from app.services.work_status import active_external_write_scope,external_write_scope

    account=read_request.account_id;pid=goal['platform_id'];lid=UUID(goal['lesson_id']);url=goal['url']
    exact=external_write_scope(account,pid,lid,url);destination=external_write_scope(account,pid,lid)
    def prior(uow):
        tasks=uow.operations.find_by_first_ref(read_end_id,OperationType.TASK,ACTION)
        if not tasks:return None
        if len(tasks)!=1 or tasks[0].account_id!=account:raise ServiceUnavailable()
        ends=work_rows(uow,tasks[0],OperationType.END)
        if len(ends)!=1 or ends[0].data.get('outcome')!='SUCCESS':raise ServiceUnavailable()
        return ends[0].id
    def store(uow):
        exists=prior(uow)
        if exists is not None:return exists
        IdentityService._active(uow,account)
        end=uow.operations.get(read_end_id)
        if end is None or end.account_id!=account or end.type is not OperationType.END:return 0
        data=end.data.get('result',{});proof=data.get('outside_absence')
        if (data.get('read_status')!='not_found' or not confirmed_absence(goal,data.get('result',{}))
                or not isinstance(proof,dict) or proof.get('detail_reason') not in ABSENCE_REASONS
                or proof.get('exact_target_absent') is not True
                or type(proof.get('owner_list_count')) is not int or proof['owner_list_count']<0
                or not re.fullmatch(r'[0-9a-f]{64}',str(proof.get('owner_list_digest')))):return 0
        task=uow.operations.get(end.record_refs[0])
        if (task is None or task.account_id!=account or task.action!='EXTERNAL_GOAL'
                or task.record_refs!=(read_request.id,) or task.data.get('target')!=goal
                or task.data.get('operation')!='READ'):return 0
        try:
            now=services.clock()
            detail_at,inventory_at=(datetime.fromisoformat(proof[k]) for k in ('detail_observed_at','owner_list_observed_at'))
            if not _fresh(detail_at,now) or not _fresh(inventory_at,now) or inventory_at<detail_at:return 0
            group=next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id==pid),None)
            snapshot=ReferenceService._snapshot_group(group) if group is not None else None
        except (ValueError,TypeError,KeyError,ServiceError):return 0
        if (snapshot is None or task.data.get('reference_row_id')!=snapshot.row_id
                or task.data.get('reference_version')!=snapshot.version
                or task.data.get('reference_digest')!=snapshot.digest):return 0
        for sibling in work_rows(uow,read_request,OperationType.TASK,'EXTERNAL_GOAL'):
            if sibling.data.get('target')!={'platform_id':pid}:continue
            ends=work_rows(uow,sibling,OperationType.END)
            if len(ends)!=1:return 0
            seen=ends[0].data.get('result',{})
            if (seen.get('read_status')!='confirmed' or any(_same_identity(i['url'],url)
                    for i in seen.get('result',{}).get('items',[]))):return 0
        if any(other.id>end.id and g==goal for g,_,other in _read_results(uow,account)):return 0
        # No accepted/in-flight or unresolved effect in either scope; an old
        # uncertain write is never cleared by this general read-only path.
        if active_external_write_scope(uow,exact) or active_external_write_scope(uow,destination):return 0
        try:_goal_conflict(uow,account,[goal])
        except ServiceError:return 0
        if any(c.id>=read_request.id for scope in (exact,destination) for c in uow.operations.list_claims_by_scope(scope)):return 0
        current=current_applied(uow,account,goal)
        if current is None:return 0
        lesson,index,applied=current
        if task.data.get('outside_applied_digest')!=canonical_digest(applied):return 0
        # No source => keep the last applied-only lesson and its media intact.
        if lesson.latest is None and lesson.draft is None:return 0
        # A separately owned public profile is not a deletable lesson object.
        if snapshot.homepage_url=='https://soomgo.com' and urlsplit(url).path.startswith('/profile/users/'):return 0
        history={'previous_applied':applied,'previous_material_targets':[
            {'url':m['url'],'targets':[p for p in m['targets'] if p==f'/applied/{index}' or p.startswith(f'/applied/{index}/')]}
            for m in lesson.materials if any(p==f'/applied/{index}' or p.startswith(f'/applied/{index}/') for p in m['targets'])]}
        try:assert_safe_payload(history)
        except UnsafePayload:return 0
        updated=remove_applied_link(lesson,index,now)
        if updated.retired_at is not None:return 0
        writer=OperationWriter(uow.operations)
        record=writer.task(account,ACTION,(end.id,),{**goal,'read_work_id':read_request.id,
            'source':'external_absence','observed_presence':'not_found',**history})
        stored=uow.lessons.update(updated,lesson.version)
        if stored is None or stored.version<=lesson.version:raise ServiceUnavailable()
        return writer.end(record,Outcome.SUCCESS,{'current_presence':'not_found','applied_update':'confirmed',
            'lesson_version_before':lesson.version,'lesson_version_after':stored.version})
    return run_transaction(services.uow_factory,store,locks=[Lock.account(account),Lock.scope(exact),Lock.scope(destination)],reconcile=prior)
