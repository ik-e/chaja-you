"""W03 and I01 durable admission, with safe termination when execution prerequisites are absent."""

import logging
from copy import deepcopy
from dataclasses import replace
from datetime import datetime
from uuid import UUID

from app.ports.external import EffectState, WriteCommand
from app.ports.repositories import RepositoryRejected
from app.ports.types import (
    CreateTarget,
    JsonObject,
    LessonRow,
    LinkedDetail,
    OperationRow,
    OperationType,
    Purpose,
)
from app.ports.uow import UnitOfWork
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.container import Services
from app.services.errors import (
    Conflict,
    MutationUnknown,
    NotFound,
    ServiceError,
    ServiceUnavailable,
    Unprocessable,
)
from app.services.external import (
    AccessDecision,
    access_decision,
    adapter_failure,
    await_login,
    element_is_safe,
    verify_effect,
)
from app.services.file_cleanup import cleanup_fenced
from app.services.identity.service import IdentityService
from app.services.import_work import ImportWork, eligible_import_targets
from app.services.incident import IncidentClass, notify
from app.services.lesson.materials import (
    MaterialError,
    remove_applied_link,
    validate_material_targets,
)
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome, write_goal_outcome
from app.services.operations.safety import is_safe_business_url
from app.services.operations.writer import RECORD_VERSION, OperationWriter
from app.services.read_work import work_rows
from app.services.reference.service import NoEvidenceSupport, group_platforms
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_recovery import recover_expired_work, recover_owned_work
from app.services.work_resources import release_work_resources
from app.services.work_runtime import WORK_DEADLINE, WorkAlreadyStarted
from app.services.work_status import (
    accepted,
    finish_goals,
    terminal,
    version_after_applied_goals,
)
from app.services.write_projection import (
    TextPlan,
    approved_text_plan,
    text_confirmation,
)

logger = logging.getLogger(__name__)

# One guidance for both blocks the user can fix: a required input is missing or consent is not given.
REQUIRED_INPUT_OR_CONSENT = (
    "필수 입력 또는 동의가 필요합니다. 다시 확인해 보시기 바랍니다."
)


class _KnownEffectRecordUnavailable(ServiceUnavailable):
    """Do not replace a known external outcome with a synthesized recovery result."""


def _digest(value) -> str:
    return "sha256:" + canonical_digest(value)


def _selection(targets: list[JsonObject]) -> set[tuple[int, str | None, str | None]]:
    return {
        (item["platform_id"], item.get("lesson_id"), item.get("url"))
        for item in targets
    }


def _destination(target: JsonObject) -> tuple[int, str | None]:
    return target["platform_id"], target.get("lesson_id")


def _existing(
    uow: UnitOfWork,
    account_id: int,
    action: str,
    source: JsonObject,
    targets: list[JsonObject],
) -> int | None:
    matches = uow.operations.find_requests(account_id, action, source)
    submitted = _selection(targets)
    found = []
    for request in matches:
        if action == "W03":
            prior = {
                (p, lesson, None)
                for p, lesson, _ in _selection(request.data["targets"])
            }
        else:
            prior = _selection(request.data["targets"])
        if submitted == prior:
            found.append(request.id)
        elif action == "W03":
            raise Conflict(
                "이미 다른 대상으로 실행을 승인했습니다. 다시 준비해 주세요."
            )
    if len(found) > 1:
        raise ServiceUnavailable()
    if found:
        accepted(uow, account_id, found[0])
        return found[0]
    return None


def _store(
    uow: UnitOfWork,
    account_id: int,
    action: str,
    request_id: str,
    operation: str,
    source: JsonObject,
    goals: list[JsonObject],
    source_id: int,
) -> int:
    writer = OperationWriter(uow.operations)
    work = writer.request(
        account_id,
        action,
        {"request_id": request_id, "operation": operation, "targets": goals, **source},
    )
    writer.response(
        work,
        {"http_status": 202, "result": {"work_id": work, "accepted": True}},
        (source_id,),
    )
    writer.task(
        account_id, "EXTERNAL_WORK", (work,), {"operation": operation, "work_id": work}
    )
    return work


def _preparation(uow: UnitOfWork, account_id: int, preparation_id: int) -> JsonObject:
    response = uow.operations.get(preparation_id)
    if (
        response is None
        or response.account_id != account_id
        or response.type is not OperationType.RESPONSE
    ):
        raise NotFound()
    source = (
        uow.operations.get(response.record_refs[0]) if response.record_refs else None
    )
    if (
        source is None
        or source.account_id != account_id
        or source.action != "W01"
        or source.type is not OperationType.REQUEST
        or source.version != RECORD_VERSION
        or response.version != RECORD_VERSION
        or response.data.get("http_status") != 200
    ):
        raise NotFound()
    return response.data["result"]


def _group_links(lesson, anchors, platform_id):
    return [
        a for a in lesson.applied or [] if anchors.get(a["platform_id"]) == platform_id
    ]


def _goal_conflict(uow, account_id: int, goals: list[JsonObject]) -> None:
    destinations = {_destination(i) for i in goals if i.get("lesson_id")}
    urls = {(i["platform_id"], i["url"]) for i in goals if i.get("url")}
    for active_action in ("W03", "I01"):
        for request in uow.operations.find_requests(account_id, active_action, {}):
            _, representative = accepted(uow, account_id, request.id)
            if terminal(uow, request, representative) is not None:
                continue
            for item in request.data["targets"]:
                if (item.get("lesson_id") and _destination(item) in destinations) or (
                    item.get("url") and (item["platform_id"], item["url"]) in urls
                ):
                    raise Conflict(
                        "같은 외부 대상 또는 레슨 연결의 작업이 진행 중입니다."
                    )


class ChangeWorkService:
    def __init__(self, services: Services, external_enabled: bool):
        self._s = services
        self._factory = services.uow_factory
        self._enabled = external_enabled

    def accept_execution(
        self,
        account_id: int,
        request_id: str,
        preparation_id: int,
        targets: list[tuple[UUID, int]],
    ) -> tuple[int, bool]:
        chosen = [
            {"lesson_id": str(lesson), "platform_id": platform}
            for lesson, platform in targets
        ]
        if len(_selection(chosen)) != len(chosen):
            raise Unprocessable("실행 대상이 중복됩니다.")
        source = {"preparation_id": preparation_id}

        def store(uow: UnitOfWork) -> tuple[int, bool]:
            IdentityService._active(uow, account_id)
            basis = _preparation(uow, account_id, preparation_id)
            prior = _existing(uow, account_id, "W03", source, chosen)
            if prior:
                return prior, False
            if datetime.fromisoformat(basis["expires_at"]) <= self._s.clock():
                raise Conflict("준비가 만료되었습니다. 다시 준비해 주세요.")
            candidates = {
                _destination(item): item
                for index, item in enumerate(basis["targets"])
                if index in basis["executable"] and item["executable"] is True
            }
            if any(_destination(item) not in candidates for item in chosen):
                raise Unprocessable(REQUIRED_INPUT_OR_CONSENT)
            operation = basis["operation"]
            goals = [
                self._recheck_basis(
                    uow, account_id, Purpose(operation), candidates[_destination(item)]
                )
                for item in chosen
            ]
            _goal_conflict(uow, account_id, goals)
            return _store(
                uow,
                account_id,
                "W03",
                request_id,
                operation,
                source,
                goals,
                preparation_id,
            ), True

        return self._accept(store, account_id, "W03", source, chosen, request_id)

    def _recheck_basis(
        self,
        uow: UnitOfWork,
        account_id: int,
        purpose: Purpose,
        basis: JsonObject,
        *,
        expected_version: int | None = None,
    ) -> JsonObject:
        stale = Conflict(
            "준비 이후 레슨 또는 플랫폼 기준이 변경되었습니다. 다시 준비해 주세요."
        )
        pins = basis["pins"]
        lesson_id, platform_id = UUID(basis["lesson_id"]), basis["platform_id"]
        lesson = uow.lessons.get(lesson_id, account_id)
        version = (
            pins["lesson_version"] if expected_version is None else expected_version
        )
        if lesson is None or lesson.retired_at is not None or lesson.version != version:
            raise stale
        groups = group_platforms(uow.platforms.list_all())
        anchors = {row.id: group.anchor_id for group in groups for row in group.rows}
        current = next(
            (group.current for group in groups if group.anchor_id == platform_id), None
        )
        if (
            current is None
            or current.id != pins["reference_row_id"]
            or current.reference["version"] != pins["reference_version"]
            or _digest(current.reference) != pins["reference_digest"]
        ):
            raise stale
        applied = _group_links(lesson, anchors, platform_id)
        goal = {"platform_id": platform_id, "lesson_id": str(lesson_id)}
        if purpose is Purpose.CREATE:
            if applied:
                raise stale
            target = CreateTarget(platform_id, lesson_id)
        else:
            url = basis.get("target_url")
            if (
                len(applied) != 1
                or not is_safe_business_url(url)
                or applied[0]["url"] != url
                or _digest(applied[0]) != pins.get("applied_digest")
            ):
                raise stale
            goal["url"] = url
            target = LinkedDetail(platform_id, lesson_id, url)

        policy = self._s.support_policy or NoEvidenceSupport()
        if (
            policy.facts(platform_id, current, purpose, target).availability
            != "supported"
        ):
            raise stale
        material_files = basis.get("material_files", [])
        if not isinstance(material_files, list):
            raise ServiceUnavailable()
        for material in material_files:
            try:
                file_id = UUID(material["file_id"])
            except (KeyError, TypeError, ValueError):
                raise ServiceUnavailable() from None
            if cleanup_fenced(uow, account_id, file_id):
                raise Conflict(
                    "자료 정리 중인 파일은 실행할 수 없습니다. 다시 준비해 주세요."
                )
        if material_files:
            goal["materials"] = [
                {"file_id": material["file_id"], "sha256": material["sha256"]}
                for material in material_files
            ]
        if purpose is Purpose.DELETE:
            effects = ["EXTERNAL_DELETE"]
            if (
                lesson.draft is None
                and lesson.latest is None
                and len(lesson.applied or []) == 1
            ):
                effects.append("LESSON_RETIRE")
            if effects != basis["effects"]:
                raise stale
        elif (
            lesson.latest is None
            or _digest(lesson.latest) != pins.get("latest_digest")
            or _digest(lesson.materials) != pins.get("materials_digest")
            or not basis.get("plan_items")
        ):
            raise stale
        return goal

    def accept_import(
        self,
        account_id: int,
        request_id: str,
        source_work_id: int,
        targets: list[tuple[int, str, UUID | None]],
    ) -> tuple[int, bool]:
        chosen = [
            {
                "platform_id": platform,
                "url": url,
                "lesson_id": str(lesson) if lesson else None,
            }
            for platform, url, lesson in targets
        ]
        external = {(i["platform_id"], i["url"]) for i in chosen}
        existing = [_destination(i) for i in chosen if i["lesson_id"] is not None]
        if (
            len(external) != len(chosen)
            or len(set(existing)) != len(existing)
            or any(not is_safe_business_url(i["url"]) for i in chosen)
        ):
            raise Unprocessable("불러오기 대상이 중복되거나 주소가 안전하지 않습니다.")
        source = {"source_work_id": source_work_id}

        def store(uow: UnitOfWork) -> tuple[int, bool]:
            IdentityService._active(uow, account_id)
            read_request, representative = accepted(uow, account_id, source_work_id)
            if read_request.action != "W02":
                raise NotFound()
            prior = _existing(uow, account_id, "I01", source, chosen)
            if prior:
                return prior, False
            final = terminal(uow, read_request, representative)
            if final is None:
                raise Conflict("외부 조회가 끝난 다음 불러올 수 있습니다.")
            if not external <= eligible_import_targets(final):
                raise Unprocessable("확인된 미연결 외부 등록물만 선택할 수 있습니다.")
            groups = group_platforms(uow.platforms.list_all())
            anchors = {
                row.id: group.anchor_id for group in groups for row in group.rows
            }
            active = {
                str(lesson.id): lesson for lesson in uow.lessons.list_active(account_id)
            }
            linked = {
                (anchors.get(item["platform_id"]), item["url"])
                for lesson in active.values()
                for item in lesson.applied or []
            }
            if external & linked:
                raise Conflict("이미 연결된 외부 등록물입니다.")
            for platform_id, lesson_id in existing:
                if lesson_id not in active:
                    raise NotFound()
                if _group_links(active[lesson_id], anchors, platform_id):
                    raise Conflict("이 레슨에 같은 플랫폼 연결이 이미 있습니다.")
            _goal_conflict(uow, account_id, chosen)
            return _store(
                uow,
                account_id,
                "I01",
                request_id,
                "IMPORT",
                source,
                chosen,
                source_work_id,
            ), True

        return self._accept(store, account_id, "I01", source, chosen, request_id)

    def _accept(
        self,
        store,
        account_id: int,
        action: str,
        source: JsonObject,
        chosen: list[JsonObject],
        request_id: str,
    ) -> tuple[int, bool]:
        def reconcile(uow: UnitOfWork) -> tuple[int, bool] | None:
            try:
                recovered = _existing(uow, account_id, action, source, chosen)
                if recovered is None:
                    return None
                stored = uow.operations.get(recovered)
                return recovered, stored.data["request_id"] == request_id
            except ServiceError:
                raise MutationUnknown() from None

        locks = [Lock.account(account_id)]
        if action == "W03":
            locks.append(Lock.scope(f"preparation:{source['preparation_id']}"))
            basis = run_read(
                self._factory,
                lambda uow: _preparation(uow, account_id, source["preparation_id"]),
            )
            locks.extend(
                Lock.file(account_id, UUID(material["file_id"]))
                for target in basis.get("targets", [])
                for material in target.get("material_files", [])
            )
        return run_transaction(self._factory, store, locks=locks, reconcile=reconcile)

    def run(self, account_id: int, work_id: int) -> None:
        try:
            request, representative = run_read(
                self._factory, lambda uow: accepted(uow, account_id, work_id)
            )
            deadline = request.created_at + WORK_DEADLINE
            if self._s.clock() >= deadline:
                recover_expired_work(self._s, account_id, work_id)
                return
            with self._s.live_work.claim(account_id, work_id, deadline) as owned:
                if not owned:
                    return
                try:
                    if (
                        request.action == "W03"
                        and self._enabled
                        and (
                            request.data["operation"] == "DELETE"
                            or self._s.write_text_mappings
                        )
                        and self._s.write_admission is not None
                        and self._s.external_access is not None
                        and self._s.external_commands is not None
                    ):
                        self._execute(request, representative, deadline)
                    elif (
                        request.action == "I01"
                        and self._enabled
                        and self._s.import_projector is not None
                        and self._s.external_access is not None
                        and self._s.external_commands is not None
                    ):
                        ImportWork(self._s).run(request, representative, deadline)
                    else:
                        self.terminate_without_effect(account_id, work_id)
                except WorkAlreadyStarted:
                    return
                except _KnownEffectRecordUnavailable:
                    raise
                except ServiceError:
                    recover_owned_work(self._s, account_id, work_id)
        except ServiceError as exc:
            logger.warning(
                "Work %d left for recovery (%s)", work_id, type(exc).__name__
            )
            notify(self._s, IncidentClass.WORK_RECORD_UNCONFIRMED, work_id=work_id)

    def _execute(
        self, request: OperationRow, representative: OperationRow, deadline: datetime
    ) -> None:
        account_id = request.account_id
        scope_lock = Lock.scope(f"work:{request.id}")
        finished = run_read(
            self._factory, lambda uow: terminal(uow, request, representative)
        )
        if finished is not None:
            return
        basis = run_read(
            self._factory,
            lambda uow: _preparation(uow, account_id, request.data["preparation_id"]),
        )
        by_target = {_destination(t): t for t in basis["targets"]}
        for index, goal in enumerate(request.data["targets"]):
            self._execute_goal(
                request,
                index,
                goal,
                by_target[_destination(goal)],
                deadline,
                scope_lock,
            )

        finish_goals(self._factory, request, representative, scope_lock)

    def _execute_goal(
        self,
        request: OperationRow,
        index: int,
        goal: JsonObject,
        basis: JsonObject,
        deadline: datetime,
        work_lock: Lock,
    ) -> None:
        account_id = request.account_id
        purpose = Purpose(request.data["operation"])
        effect_name = f"EXTERNAL_{purpose.value}"
        claim_action = f"{purpose.value}_EXTERNAL"
        platform_id, lesson_id = goal["platform_id"], UUID(goal["lesson_id"])
        if purpose is Purpose.CREATE:
            target = CreateTarget(platform_id, lesson_id)
            identity = {
                "platform_id": platform_id,
                "lesson_id": str(lesson_id),
                "account_id": account_id,
            }
        else:
            target = LinkedDetail(platform_id, lesson_id, goal["url"])
            identity = {"platform_id": platform_id, "url": target.url}
        scope = "external:" + canonical_digest(identity)
        plan = (
            approved_text_plan(basis, self._s.write_text_mappings)
            if purpose is not Purpose.DELETE
            else None
        )
        locks = [Lock.account(account_id), work_lock, Lock.scope(scope)]
        goal_data = {
            "goal_index": index,
            "operation": purpose.value,
            "target": goal,
            "reference_row_id": basis["pins"]["reference_row_id"],
            "reference_version": basis["pins"]["reference_version"],
        }

        def evidence(uow: UnitOfWork):
            tasks = [
                t
                for t in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
                if t.data.get("goal_index") == index
            ]
            claims = [
                t
                for t in work_rows(uow, request, OperationType.TASK, claim_action)
                if t.data.get("goal_index") == index
            ]
            if len(tasks) > 1 or len(claims) > 1 or (claims and not tasks):
                raise ServiceUnavailable()
            if not tasks:
                return None
            task = tasks[0]
            if task.data != goal_data:
                raise ServiceUnavailable()
            return task, claims[0] if claims else None

        def executable_version(uow: UnitOfWork) -> int | None:
            if self._s.clock() >= deadline:
                return None
            account = uow.accounts.get(account_id)
            if account is None or account.retired_at is not None:
                return None
            # R01 D-1 (2026-12-22): retention consent is optional. Without it the browser uses a temporary profile
            # (runtime_browser.consent_opener); consent does not gate CREATE/UPDATE.
            version = version_after_applied_goals(
                uow, request, index, goal["lesson_id"], basis["pins"]["lesson_version"]
            )
            if version is None:
                return None
            try:
                current_goal = self._recheck_basis(
                    uow, account_id, purpose, basis, expected_version=version
                )
            except Conflict:
                return None
            if (
                current_goal != goal
                or not self._s.write_admission(uow, target, purpose)
                or self._active_scope(uow, scope)
            ):
                return None
            if purpose is not Purpose.DELETE:
                lesson = uow.lessons.get(lesson_id, account_id)
                if (
                    plan is None
                    or plan != approved_text_plan(basis, self._s.write_text_mappings)
                    or lesson is None
                    or any(
                        pointer.startswith("/latest/")
                        and material["url"]
                        not in {
                            file.get("url") for file in basis.get("material_files", [])
                        }
                        for material in lesson.materials
                        for pointer in material["targets"]
                    )
                ):
                    return None
            return version

        appended_task = None

        def start(uow: UnitOfWork) -> int:
            nonlocal appended_task
            previous = evidence(uow)
            if previous is not None:
                task, _ = previous
                if not work_rows(uow, task, OperationType.END):
                    raise WorkAlreadyStarted()
                return 0
            appended_task = OperationWriter(uow.operations).task(
                account_id, "EXTERNAL_GOAL", (request.id,), goal_data
            )
            return appended_task

        def reconcile_start(uow: UnitOfWork) -> int | None:
            existing = evidence(uow)
            if existing is None:
                return None
            task, claim = existing
            if task.id != appended_task or claim is not None:
                raise MutationUnknown()
            return task.id

        task = run_transaction(
            self._factory, start, locks=[work_lock], reconcile=reconcile_start
        )
        if not task:
            return

        appended_claim = None
        admitted_version = None

        def admit(uow: UnitOfWork) -> tuple[int | None, JsonObject | None, int | None]:
            nonlocal appended_claim, admitted_version
            existing = evidence(uow)
            if (
                existing is None
                or existing[0].id != task
                or existing[1] is not None
                or work_rows(uow, existing[0], OperationType.END)
            ):
                raise ServiceUnavailable()
            if interaction_lease is not None and interaction_lease.cancelled.is_set():
                return None, None, None
            admitted_version = executable_version(uow)
            if admitted_version is None:
                return None, None, None
            appended_claim = OperationWriter(uow.operations).task(
                account_id,
                claim_action,
                (request.id, task, request.data["preparation_id"]),
                {
                    "goal_index": index,
                    "scope_key": scope,
                    "platforms_version": basis["pins"]["reference_version"],
                    "execution_claim": True,
                    "goal_task_ref": task,
                    "preparation_id": request.data["preparation_id"],
                    "lesson_version": admitted_version,
                },
            )
            reference = next(
                row.reference
                for row in uow.platforms.list_all()
                if row.id == basis["pins"]["reference_row_id"]
            )
            return appended_claim, reference, admitted_version

        def reconcile_claim(
            uow: UnitOfWork,
        ) -> tuple[int | None, JsonObject | None, int | None] | None:
            existing = evidence(uow)
            if existing is None or existing[0].id != task:
                raise MutationUnknown()
            _, claim = existing
            if claim is None:
                return (None, None, None) if appended_claim is None else None
            if (
                claim.id != appended_claim
                or claim.record_refs
                != (request.id, task, request.data["preparation_id"])
                or claim.data.get("scope_key") != scope
                or claim.data.get("execution_claim") is not True
                or claim.data.get("lesson_version") != admitted_version
            ):
                raise MutationUnknown()
            reference = next(
                (
                    row.reference
                    for row in uow.platforms.list_all()
                    if row.id == basis["pins"]["reference_row_id"]
                ),
                None,
            )
            if (
                reference is None
                or _digest(reference) != basis["pins"]["reference_digest"]
            ):
                raise MutationUnknown()
            return claim.id, reference, admitted_version

        probed = False
        interaction_lease = None
        decision = AccessDecision.UNKNOWN
        try:
            if run_read(self._factory, executable_version) is not None:
                probed = True
                try:
                    facts = self._s.external_access.observe_access(
                        account_id, target, purpose, request.id
                    )
                    decision = access_decision(facts)
                    if decision is AccessDecision.INTERACTION_REQUIRED:
                        interaction_lease = self._s.live_work.current(
                            account_id, request.id, self._s.clock()
                        )
                        viewer_target = goal.get("url")
                        if viewer_target is None:
                            viewer_target = run_read(
                                self._factory,
                                lambda uow: next(
                                    (
                                        row.homepage_url
                                        for row in uow.platforms.list_all()
                                        if row.id == basis["pins"]["reference_row_id"]
                                    ),
                                    None,
                                ),
                            )
                        decision = await_login(
                            self._s,
                            account_id,
                            request.id,
                            target,
                            purpose,
                            viewer_target,
                            deadline,
                        )
                except ServiceError:
                    raise
                except Exception as exc:
                    adapter_failure(exc)
                    decision = AccessDecision.UNKNOWN

            claim = None
            claim_version = None
            effect = EffectState.NOT_REACHED
            result_url = goal.get("url")
            confirmation = "unknown"
            if decision is AccessDecision.AVAILABLE:
                claim, reference, claim_version = run_transaction(
                    self._factory, admit, locks=locks, reconcile=reconcile_claim
                )
                if claim is not None and self._s.clock() < deadline:
                    command = WriteCommand(
                        claim,
                        request.id,
                        account_id,
                        target,
                        purpose,
                        basis["pins"]["reference_version"],
                        inputs=tuple(
                            {
                                **deepcopy(item),
                                "destination": plan.destinations[item["field_id"]],
                            }
                            for item in plan.inputs
                        )
                        if plan
                        else (),
                        materials=tuple(deepcopy(goal.get("materials", []))),
                        expected_effects=(effect_name,),
                    )
                    try:
                        attempt = self._s.external_commands.execute(command, reference)
                        effect = verify_effect(command, attempt)
                        if effect is EffectState.CONFIRMED and plan is not None:
                            result_url = attempt.url
                            confirmation = text_confirmation(plan, attempt)
                    except (
                        Exception
                    ) as exc:  # after the claim, any failure leaves the effect unknown
                        adapter_failure(exc)
                        effect = EffectState.UNKNOWN
            try:
                self._record_effect(
                    request,
                    goal,
                    basis,
                    index,
                    task,
                    claim,
                    effect,
                    decision,
                    locks,
                    result_url,
                    confirmation,
                    plan,
                    claim_version,
                    None,
                )
            except ServiceError as exc:
                if claim is not None and effect is not EffectState.UNKNOWN:
                    raise _KnownEffectRecordUnavailable() from exc
                raise
            if effect is EffectState.UNKNOWN:
                notify(
                    self._s,
                    IncidentClass.EXTERNAL_EFFECT_UNKNOWN,
                    work_id=request.id,
                    record_id=claim,
                )
        finally:
            if probed:
                release_work_resources(self._s, request)

    @staticmethod
    def _active_scope(uow: UnitOfWork, scope: str) -> bool:
        for claim in uow.operations.list_claims_by_scope(scope):
            ends = work_rows(uow, claim, OperationType.END)
            if len(ends) != 1 or ends[0].data.get("outcome") == Outcome.UNKNOWN.value:
                return True
            if ends[0].data.get("outcome") == Outcome.SUCCESS.value:
                task_id = claim.data.get("goal_task_ref")
                if type(task_id) is not int:
                    return True
                task = uow.operations.get(task_id)
                if (
                    task is None
                    or task.account_id != claim.account_id
                    or task.version != claim.version
                ):
                    return True
                goal_ends = work_rows(uow, task, OperationType.END)
                if len(goal_ends) != 1:
                    return True
                applied = (
                    goal_ends[0]
                    .data.get("result", {})
                    .get("result", {})
                    .get("applied_update")
                )
                if applied not in ("confirmed", "not_required"):
                    return True
        return False

    def _record_effect(
        self,
        request: OperationRow,
        goal: JsonObject,
        basis: JsonObject,
        index: int,
        task: int,
        claim: int | None,
        effect: EffectState,
        access: AccessDecision,
        locks: list[Lock],
        result_url: str | None,
        confirmation: str,
        plan: TextPlan | None,
        claim_version: int | None,
        blocked_error: JsonObject | None = None,
    ) -> None:
        purpose = Purpose(request.data["operation"])
        effect_name = f"EXTERNAL_{purpose.value}"

        def saved(uow: UnitOfWork) -> bool | None:
            goal_task = uow.operations.get(task)
            ends = work_rows(uow, goal_task, OperationType.END)
            if not ends:
                return None
            if (
                len(ends) != 1
                or ends[0].data["result"]["result"]["external_effect"] != effect.value
            ):
                raise MutationUnknown()
            return True

        def finish(uow: UnitOfWork, apply: bool) -> bool:
            if saved(uow):
                return True
            writer = OperationWriter(uow.operations)
            if effect is EffectState.NOT_REACHED and blocked_error is not None:
                effect_error = blocked_error
            elif (
                effect is EffectState.NOT_REACHED
                and access is AccessDecision.INTERACTION_REQUIRED
            ):
                effect_error = {
                    "code": "EXTERNAL_AUTH_REQUIRED",
                    "message": "외부 플랫폼 로그인이 완료되지 않았습니다.",
                }
            else:
                effect_error = {
                    "code": "EXTERNAL_EFFECT_" + effect.value.upper(),
                    "message": (
                        "외부 작업을 시작하기 위한 조건이 충족되지 않았습니다."
                        if effect is EffectState.NOT_REACHED
                        else "외부 작업 효과를 확인하지 못했습니다."
                    ),
                }
            applied, effects, error = "not_required", [], effect_error
            updated = None
            lesson = None
            if effect is EffectState.CONFIRMED:
                effects = [effect_name]
                if not apply:
                    applied = "failed"
                    error = {
                        "code": "APPLIED_UPDATE_FAILED",
                        "message": "외부 효과는 확인했지만 서비스 저장본에 반영하지 못했습니다.",
                    }
                elif purpose is Purpose.DELETE or confirmation == "confirmed":
                    lesson = uow.lessons.get(
                        UUID(goal["lesson_id"]), request.account_id
                    )
                    if (
                        lesson is None
                        or lesson.retired_at is not None
                        or lesson.version != claim_version
                    ):
                        raise MaterialError("approved lesson version changed")
                    if purpose is Purpose.DELETE:
                        link_at = next(
                            (
                                i
                                for i, row in enumerate(lesson.applied or [])
                                if row["url"] == goal["url"]
                                and _digest(row) == basis["pins"]["applied_digest"]
                            ),
                            None,
                        )
                        if link_at is None:
                            raise MaterialError("applied target changed")
                        updated = remove_applied_link(lesson, link_at, self._s.clock())
                        if bool(updated.retired_at) != (
                            "LESSON_RETIRE" in basis["effects"]
                        ):
                            raise MaterialError("approved retirement scope changed")
                        if updated.retired_at is not None:
                            effects.append("LESSON_RETIRE")
                    applied, error = "confirmed", None
                else:
                    applied = confirmation
                    error = (
                        {
                            "code": "APPLIED_VALUE_MISMATCH",
                            "message": "외부 효과는 확인했지만 적용된 값이 승인한 값과 다릅니다.",
                        }
                        if confirmation == "failed"
                        else {
                            "code": "APPLIED_VALUE_UNCONFIRMED",
                            "message": "외부 효과는 확인했지만 승인한 값의 적용 여부를 확인하지 못했습니다.",
                        }
                    )

            wire = {
                **goal,
                "external_effect": effect.value,
                "applied_update": applied,
                "effects": effects,
            }
            if result_url is not None:
                wire["url"] = result_url
            if error:
                wire["error"] = error
            if not element_is_safe("WriteResult", wire):
                raise ServiceUnavailable()
            end_id = writer.end(
                task,
                write_goal_outcome(effect.value, applied),
                {"goal_index": index, "result": wire},
                [error] if error else None,
                (claim,) if claim else (),
            )
            if applied == "confirmed":
                if updated is None:
                    updated = self._apply_text(
                        uow,
                        lesson,
                        goal,
                        basis,
                        purpose,
                        result_url,
                        plan.values,
                        end_id,
                    )
                try:
                    saved_row = uow.lessons.update(updated, lesson.version)
                except RepositoryRejected:
                    raise MaterialError("applied update rejected") from None
                if saved_row is None or saved_row.version <= lesson.version:
                    raise MaterialError("applied update rejected")
            if claim is not None:
                claim_outcome = write_goal_outcome(effect.value, "not_required")
                facts = {"external_effect": effect.value}
                if applied == "confirmed":
                    facts["applied_lesson_versions"] = {
                        "before": lesson.version,
                        "after": saved_row.version,
                    }
                writer.end(
                    claim,
                    claim_outcome,
                    facts,
                    None if claim_outcome is Outcome.SUCCESS else [effect_error],
                )
            return True

        def apply_confirmed(uow: UnitOfWork) -> bool:
            return finish(uow, True)

        try:
            try:
                run_transaction(
                    self._factory, apply_confirmed, locks=locks, reconcile=saved
                )
            except ServiceUnavailable:
                # The same-lock read proved the first commit absent. Retry only this internal transaction.
                run_transaction(
                    self._factory, apply_confirmed, locks=locks, reconcile=saved
                )
        except MaterialError:
            run_transaction(
                self._factory,
                lambda uow: finish(uow, False),
                locks=locks,
                reconcile=saved,
            )
            notify(
                self._s,
                IncidentClass.APPLIED_UPDATE_FAILED,
                work_id=request.id,
                record_id=task,
            )

    @staticmethod
    def _apply_text(
        uow: UnitOfWork,
        lesson: LessonRow,
        goal: JsonObject,
        basis: JsonObject,
        purpose: Purpose,
        url: str,
        values: dict[str, str],
        end_id: int,
    ) -> LessonRow:
        if not is_safe_business_url(url):
            raise MaterialError("approved write URL is invalid")
        platform_id = goal["platform_id"]
        group = next(
            (
                g
                for g in group_platforms(uow.platforms.list_all())
                if g.anchor_id == platform_id
            ),
            None,
        )
        if group is None:
            raise MaterialError("applied platform missing")
        anchor_ids = {row.id for row in group.rows}
        applied = list(lesson.applied or [])
        if purpose is Purpose.CREATE:
            if any(row["platform_id"] in anchor_ids for row in applied):
                raise MaterialError("lesson already linked to platform")
            for other in uow.lessons.list_active(lesson.account_id):
                if any(
                    row["platform_id"] in anchor_ids and row["url"] == url
                    for row in other.applied or []
                ):
                    raise MaterialError("external listing already linked")
            applied.append(
                {
                    "platform_id": platform_id,
                    "url": url,
                    "record_id": end_id,
                    "content": {"lesson": values},
                }
            )
        else:
            position = next(
                (
                    i
                    for i, row in enumerate(applied)
                    if row["platform_id"] in anchor_ids
                    and row["url"] == url
                    and _digest(row) == basis["pins"]["applied_digest"]
                ),
                None,
            )
            if position is None:
                raise MaterialError("approved update target changed")
            prior = applied[position]
            content = prior["content"]
            existing_lesson = content.get("lesson", {})
            if not isinstance(existing_lesson, dict):
                raise MaterialError("applied content is invalid")
            updated_content = {**content, "lesson": {**existing_lesson, **values}}
            try:
                CONTRACT.validate_component("Content", updated_content)
            except ContractViolation:
                raise MaterialError("updated applied content is invalid") from None
            applied[position] = {
                **prior,
                "record_id": end_id,
                "content": updated_content,
            }

        validate_material_targets(
            lesson.materials,
            {"draft": lesson.draft, "latest": lesson.latest, "applied": applied},
        )
        return replace(lesson, applied=applied)

    def terminate_without_effect(self, account_id: int, work_id: int) -> None:
        """Missing write/apply or reverse-mapping evidence: no command or domain mutation is attempted."""

        def store(uow: UnitOfWork) -> None:
            request, representative = accepted(uow, account_id, work_id)
            if work_rows(uow, representative, OperationType.END):
                return
            if work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL"):
                raise ServiceUnavailable()
            writer = OperationWriter(uow.operations)
            operation = request.data["operation"]
            if operation == "IMPORT":
                error = {
                    "code": "IMPORT_MAPPING_UNAVAILABLE",
                    "message": "확인된 불러오기 매핑이 없습니다.",
                }
            elif self._enabled:
                error = {
                    "code": "EXECUTION_EVIDENCE_UNAVAILABLE",
                    "message": "실행과 내부 반영 기준을 확인할 수 없습니다.",
                }
            else:
                error = {
                    "code": "EXTERNAL_EXECUTION_DISABLED",
                    "message": "외부 실행이 비활성화되어 있습니다.",
                }
            refs = []
            for index, target in enumerate(request.data["targets"]):
                task = writer.task(
                    account_id,
                    "EXTERNAL_GOAL",
                    (work_id,),
                    {
                        "goal_index": index,
                        "operation": operation,
                        "target": target,
                    },
                )
                wire = {**target, "error": error}
                if operation == "IMPORT":
                    schema = "ImportResult"
                    wire["result"] = "not_reached"
                else:
                    schema = "WriteResult"
                    wire.update(
                        external_effect="not_reached",
                        applied_update="not_required",
                        effects=[],
                    )
                if not element_is_safe(schema, wire):
                    raise ServiceUnavailable()
                refs.append(
                    writer.end(
                        task,
                        Outcome.FAILED,
                        {
                            "goal_index": index,
                            "result": wire,
                        },
                        [error],
                    )
                )
            writer.end(
                representative.id,
                Outcome.FAILED,
                {
                    "operation": operation,
                    "goal_end_refs": refs,
                    "aggregate_outcome": Outcome.FAILED.value,
                },
                [error],
                refs,
            )

        def reconcile(uow: UnitOfWork) -> bool | None:
            request, representative = accepted(uow, account_id, work_id)
            return True if terminal(uow, request, representative) is not None else None

        run_transaction(
            self._factory,
            store,
            locks=[Lock.scope(f"work:{work_id}")],
            reconcile=reconcile,
        )
