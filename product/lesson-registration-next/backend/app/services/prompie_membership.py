"""Account-scoped Prompie service-set mutation. Never creates an applied lesson link."""
from datetime import timedelta

from app.adapters.browser.prompie_service_catalog import _OBSERVED_LABELS, verify_service_groups
from app.adapters.browser.prompie_service_membership import plan_from_wire, validate_membership_reference, verify_membership_effect, SERVICES
from app.ports.types import PlatformList, Purpose, OperationType
from app.ports.external import FieldState
from app.services.errors import Conflict, ServiceUnavailable
from app.services.identity.service import IdentityService
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import assert_safe_payload
from app.services.operations.writer import OperationWriter
from app.services.reference.service import group_platforms
from app.services.transaction import Lock, run_transaction
from app.services.work_status import accepted, terminal, active_external_write_scope


def membership_scope(account_id, platform_id):
    return "external:" + canonical_digest({"account_id":account_id,"platform_id":platform_id,"scope":"prompie_membership"})


def _reference(uow, services, platform_id):
    group=next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id==platform_id),None)
    if (group is None or group.homepage_url!="https://prompie.com" or group.current is None
            or group.current.reference.get("version")!=4
            or services.support_policy.facts(platform_id,group.current,Purpose.UPDATE,PlatformList(platform_id)).availability!="supported"):
        raise Conflict("프람피 서비스 관리가 지원되는 레퍼런스가 아닙니다.")
    return group


def _check_removal(uow, account_id, group, plan):
    if plan.action not in ("REMOVE","CLEANUP"):
        return
    if plan.action=="REMOVE" and len(plan.before)<2:
        raise Conflict("마지막 서비스 삭제는 검증되지 않았습니다.")
    ids={r.id for r in group.rows}
    if any(a.get("platform_id") in ids and a.get("url") in plan.expected_affected_curricula
           for lesson in uow.lessons.list_active(account_id) for a in lesson.applied or []):
        raise Conflict("연결된 커리큘럼이 있습니다. 먼저 연결된 레슨을 확인해 주세요.")


def _owned_groups(uow, account_id, platform_id, observation_id, now):
    req, representative=accepted(uow,account_id,observation_id)
    if (req.action!="W02" or not timedelta(0)<=now-req.created_at<=timedelta(minutes=5)):
        raise Conflict("프람피를 다시 조회해 주세요.")
    work=terminal(uow,req,representative)
    matches=[] if work is None else [r for r in work["results"] if r.get("platform_id")==platform_id and r.get("lesson_id") is None]
    if len(matches)!=1 or matches[0].get("read_status")!="confirmed" or matches[0].get("error"):
        raise Conflict("프람피 서비스 조회 결과를 확인할 수 없습니다.")
    try:
        return list(verify_service_groups(matches[0]["prompie_services"],{i["url"] for i in matches[0]["items"]}))
    except (KeyError,TypeError,ValueError):
        raise Conflict("프람피 서비스와 커리큘럼 목록이 불완전합니다.") from None


def pending_cleanup_for_service(uow,account_id,platform_id,service,groups):
    """Only a recorded, confirmed service ADD can identify automatic children.

    A refreshed browser or interrupted client must not register a second curriculum
    while a known generated child is still present.
    """
    for req in sorted(uow.operations.list_for_account(account_id,OperationType.REQUEST,"W03"),key=lambda r:r.id,reverse=True):
        goals=[g for g in req.data.get("targets",[]) if g.get("platform_id")==platform_id and (g.get("prompie_membership") or {}).get("label")==service["label"] and (g.get("prompie_membership") or {}).get("action") in ("ADD","REMOVE")]
        if not goals:continue
        if len(goals)!=1 or goals[0]["prompie_membership"]["action"]!="ADD":return None
        accepted_row,representative=accepted(uow,account_id,req.id)
        work=terminal(uow,accepted_row,representative)
        if work is None:return None
        matches=[r for r in work["results"] if r.get("platform_id")==platform_id and r.get("prompie_membership")=={"action":"ADD","label":service["label"]} and r.get("external_effect")=="confirmed"]
        if len(matches)!=1:return None
        proof=matches[0].get("prompie_membership_result") or {}
        group=next((g for g in groups if g["label"]==service["label"] and g["code"]==service["code"]),None)
        original=next((g for g in proof.get("groups",[]) if g["label"]==service["label"] and g["code"]==service["code"]),None)
        if group is None or original is None:return None
        pending=sorted(set(group["curriculum_urls"]) & set(proof.get("created_children",[])))
        return {"label":service["label"],"source_work_id":req.id,"clone_urls":pending} if pending else None
    return None


def _cleanup_source(uow,account_id,platform_id,member,before,now):
    source_id=member.get("source_work_id")
    clone=member.get("clone_url")
    if type(source_id) is not int or source_id<1:
        raise Conflict("서비스 등록 결과를 확인할 수 없습니다.")
    request, representative=accepted(uow,account_id,source_id)
    if request.action!="W03" or not timedelta(0)<=now-request.created_at<=timedelta(minutes=5):
        raise Conflict("서비스 등록 결과가 만료되었습니다.")
    result=terminal(uow,request,representative)
    matches=[] if result is None else [r for r in result["results"] if r.get("platform_id")==platform_id and r.get("lesson_id") is None and r.get("external_effect")=="confirmed" and r.get("prompie_membership")=={"action":"ADD","label":member["label"]}]
    if len(matches)!=1:
        raise Conflict("서비스 등록 결과가 확인되지 않았습니다.")
    proof=matches[0].get("prompie_membership_result") or {}
    created=proof.get("created_children") or []
    if clone not in created or len(created)!=len(set(created)):
        raise Conflict("이번 서비스 등록으로 생성된 대상이 아닙니다.")
    # A later membership mutation could reuse a previously observed native ID.
    # Only other cleanups of this exact ADD may intervene.
    for row in uow.operations.list_for_account(account_id,OperationType.REQUEST,"W03"):
        if row.id<=source_id:continue
        for goal in row.data.get("targets",[]):
            if goal.get("platform_id")!=platform_id:continue
            x=goal.get("prompie_membership") or {}
            if x.get("action")=="CLEANUP" and x.get("source_work_id")==source_id:continue
            raise Conflict("서비스 등록 뒤 새로운 업무가 발생했습니다. 자동 정리를 중단합니다.")
    try:
        original={g["label"]:g for g in verify_service_groups(proof["groups"],{u for g in proof["groups"] for u in g["curriculum_urls"]})}
        current={g["label"]:g for g in before}
        label=member["label"]
        if set(original)!=set(current) or label not in current or set(original[label]["curriculum_urls"])!=set(created) or clone not in current[label]["curriculum_urls"]:
            raise ValueError("scope mismatch")
        for key,old in original.items():
            new=current[key]
            if {k:v for k,v in old.items() if k!="curriculum_urls"}!={k:v for k,v in new.items() if k!="curriculum_urls"}:
                raise ValueError("service changed")
            if key==label:
                if not set(new["curriculum_urls"]).issubset(created):raise ValueError("unrelated curriculum")
            elif set(old["curriculum_urls"])!=set(new["curriculum_urls"]):raise ValueError("unrelated curriculum")
    except (ValueError,KeyError,TypeError):
        raise Conflict("서비스 또는 등록물 상태가 변경되었습니다. 자동 정리를 중단합니다.") from None


def prepare_membership(svc,account_id,request_id,platform_id,observation_id,member):
    if (set(member)-{"description","source_work_id","clone_url"}!={"action","label"} or member["action"] not in ("ADD","REMOVE","INTRO","CLEANUP")
            or member["label"] not in _OBSERVED_LABELS):
        raise Conflict("지원되는 음악 서비스만 선택할 수 있습니다.")
    services=svc._s
    def prepare(uow):
        IdentityService._active(uow,account_id)
        group=_reference(uow,services,platform_id)
        before=_owned_groups(uow,account_id,platform_id,observation_id,services.clock())
        affected=next((g["curriculum_urls"] for g in before if g["label"]==member["label"]),[]) if member["action"]=="REMOVE" else []
        if member["action"]=="CLEANUP":
            _cleanup_source(uow,account_id,platform_id,member,before,services.clock())
            affected=[member["clone_url"]]
        raw={**member,"before":before,"expected_affected_curricula":affected}
        try:
            plan=plan_from_wire(raw)
            validate_membership_reference(group.current.reference,plan)
        except (KeyError,TypeError,ValueError):
            raise Conflict("서비스 변경 대상과 현재 등록 상태가 일치하지 않습니다.") from None
        _check_removal(uow,account_id,group,plan)
        if active_external_write_scope(uow,membership_scope(account_id,platform_id)):
            raise Conflict("이전 서비스 변경의 결과 확인이 필요합니다.")
        from app.services.change_work import _goal_conflict
        _goal_conflict(uow,account_id,[{"platform_id":platform_id,"lesson_id":None,"prompie_membership":member}])
        changes=[{"field_id":"PROMPIE-SERVICE-INTRO","label":"서비스 소개","before":next(g["description"] for g in before if g["label"]==plan.label),"after":plan.description}] if plan.action=="INTRO" else [{"field_id":"PROMPIE-SERVICE-SET","label":"제공 서비스","before":[g["label"] for g in before],"after":sorted(({g["label"] for g in before}|{plan.label}) if plan.action=="ADD" else ({g["label"] for g in before}-{plan.label}))}]
        if plan.action=="CLEANUP":
            changes=[{"field_id":"PROMPIE-SERVICE-CLEANUP","label":"서비스 등록 정리","before":plan.clone_url,"after":None}]
        public={"lesson_id":None,"platform_id":platform_id,"prompie_membership":member,"affected_curricula":affected,
            "executable":True,"inputs":[],"missing":[],"errors":[],"effects":["EXTERNAL_UPDATE"],
            "changes":changes}
        pins={"operation":"UPDATE","reference_row_id":group.current.id,"reference_version":4,
              "reference_digest":"sha256:"+canonical_digest(group.current.reference),"observation_work_id":observation_id,
              "prompie_membership":raw}
        target={**public,"pins":pins,"material_files":[]}
        basis={"operation":"UPDATE","targets":[target],"executable":[0],
               "expires_at":(services.clock()+timedelta(seconds=svc._ttl)).isoformat()}
        assert_safe_payload(basis)
        writer=OperationWriter(uow.operations)
        req=writer.request(account_id,"W01",{"request_id":request_id,"input":{"operation":"UPDATE","targets":[{"lesson_id":None,
            "platform_id":platform_id,"prompie_membership":member,"observation_work_id":observation_id}]}})
        response=writer.response(req,{"http_status":200,"result":basis})
        return {"targets":[public],"preparation_id":response}
    return run_transaction(services.uow_factory,prepare,locks=[Lock.account(account_id)])


def recheck_membership(uow,services,account_id,purpose,basis):
    if purpose is not Purpose.UPDATE or basis.get("lesson_id") is not None:
        raise Conflict("Invalid service scope.")
    pins=basis["pins"]
    group=_reference(uow,services,basis["platform_id"])
    if (group.current.id!=pins["reference_row_id"] or "sha256:"+canonical_digest(group.current.reference)!=pins["reference_digest"]):
        raise Conflict("프람피 레퍼런스가 변경되었습니다.")
    try:
        plan=plan_from_wire(pins["prompie_membership"])
        validate_membership_reference(group.current.reference,plan)
    except (ValueError,KeyError,TypeError):
        raise Conflict("서비스 변경 승인 범위가 잘못되었습니다.") from None
    if basis["prompie_membership"]!={"action":plan.action,"label":plan.label,**({"description":plan.description} if plan.action=="INTRO" else {"source_work_id":plan.source_work_id,"clone_url":plan.clone_url} if plan.action=="CLEANUP" else {})} or basis["effects"]!=["EXTERNAL_UPDATE"]:
        raise Conflict("서비스 변경 승인 범위가 달라졌습니다.")
    if plan.action=="CLEANUP":
        _cleanup_source(uow,account_id,basis["platform_id"],basis["prompie_membership"],plan.before,services.clock())
    _check_removal(uow,account_id,group,plan)
    return {"lesson_id":None,"platform_id":basis["platform_id"],"prompie_membership":basis["prompie_membership"]}


def confirmed_membership(command,attempt):
    plan=plan_from_wire(command.prompie_membership)
    expected_url=next(g["url"] for g in plan.before if g["label"]==plan.label) if plan.action=="INTRO" else SERVICES
    if attempt.url!=expected_url:
        raise ValueError("unexpected service result route")
    fields=[f for f in attempt.observed if f.field_id=="prompie_membership_result" and f.state is FieldState.PRESENT]
    if len(fields)!=1 or not isinstance(fields[0].value,dict):
        raise ValueError("missing independent service result")
    raw=fields[0].value
    after=raw["groups"]
    groups=verify_service_groups(after,{u for g in after for u in g["curriculum_urls"]})
    result=verify_membership_effect(plan_from_wire(command.prompie_membership),groups)
    expected={"groups":list(groups),"created_children":list(result.created_children),"removed_children":list(result.removed_children)}
    if raw!=expected:
        raise ValueError("service result disagrees with observed scope")
    assert_safe_payload(expected)
    return expected
