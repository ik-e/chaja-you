"""W02 acceptance and execution. GET projections read Operations independently of this worker."""
import logging
from datetime import date
from datetime import datetime
from uuid import UUID

from app.observability.service_metrics import domain
from app.ports.types import JsonObject, LinkedDetail, OperationRow, OperationType, PlatformList, Purpose
from app.ports.external import ObservationStatus
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import AccountRetired, Conflict, MutationUnknown, ServiceError, ServiceUnavailable, Unprocessable
from app.services.external import ReadObservation, aggregate_read, element_is_safe, observe_read
from app.services.incident import IncidentClass, notify
from app.services.identity.service import IdentityService
from app.services.operations.outcomes import Outcome, aggregate
from app.services.operations.safety import is_safe_business_url
from app.services.operations.writer import RECORD_VERSION, OperationWriter
from app.services.reference.service import ReferenceMissing, ReferenceService, group_platforms
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_resources import release_work_resources
from app.services.work_runtime import WORK_DEADLINE, WorkAlreadyStarted

logger = logging.getLogger(__name__)


def work_rows(uow: UnitOfWork, parent: OperationRow, kind: OperationType,
              action: str | None = None) -> list[OperationRow]:
    rows = uow.operations.find_by_first_ref(parent.id, kind, action)
    if any(r.account_id != parent.account_id or r.version != parent.version for r in rows):
        raise ServiceUnavailable()
    return list(rows)


def _links(lessons, anchors, platform_id: int) -> dict[str, str | None]:
    linked = {}
    for lesson in lessons:
        for applied in lesson.applied or []:
            if anchors.get(applied["platform_id"]) != platform_id:
                continue
            url = applied["url"]
            if url in linked and linked[url] != str(lesson.id):
                linked[url] = None
            else:
                linked[url] = str(lesson.id)
    return linked


def _goals(uow: UnitOfWork, account_id: int, targets: list[tuple[int, UUID | None]]) -> list[JsonObject]:
    groups = group_platforms(uow.platforms.list_all())
    anchors = {row.id: g.anchor_id for g in groups for row in g.rows}
    public_ids = {g.anchor_id for g in groups}
    if len(set(targets)) != len(targets):
        raise Unprocessable("조회 대상이 중복됩니다.")

    goals = []
    for platform_id, lesson_id in targets:
        if platform_id not in public_ids:
            raise Unprocessable("알 수 없는 플랫폼입니다.")
        goal = {"platform_id": platform_id}
        if lesson_id is not None:
            lesson = uow.lessons.get(lesson_id, account_id)
            if lesson is None or lesson.retired_at is not None:
                raise Unprocessable("조회할 레슨 연결을 찾을 수 없습니다.")
            links = [a["url"] for a in lesson.applied or [] if anchors.get(a["platform_id"]) == platform_id]
            if len(links) > 1 or (links and not is_safe_business_url(links[0])):
                raise Unprocessable("정확한 외부 연결을 확인할 수 없습니다.")
            goal["lesson_id"] = str(lesson_id)
            if links:
                goal["url"] = links[0]
        goals.append(goal)
    return goals


def _exact_target(goal: JsonObject) -> PlatformList | LinkedDetail | None:
    platform_id = goal["platform_id"]
    if "lesson_id" not in goal:
        return PlatformList(platform_id)
    if "url" in goal:
        return LinkedDetail(platform_id, UUID(goal["lesson_id"]), goal["url"])
    return None


def _representative(uow: UnitOfWork, request: OperationRow) -> OperationRow:
    rows = work_rows(uow, request, OperationType.TASK, "EXTERNAL_WORK")
    if len(rows) != 1 or rows[0].data != {"operation": "READ", "work_id": request.id}:
        raise ServiceUnavailable()
    return rows[0]


class ReadWorkService:
    def __init__(self, services: Services, external_enabled: bool, action: str = "W02"):
        if action not in {"W02", "S06"}:
            raise ValueError("read worker supports only W02 and S06")
        self._s = services
        self._enabled = external_enabled
        self._action = action
        self._factory = services.uow_factory

    @domain("read_work", "accept")
    def accept(self, account_id: int, request_id: str, targets: list[tuple[int, UUID | None]],
               *, allow_login: bool = True) -> int:
        def store(uow: UnitOfWork) -> int:
            IdentityService._active(uow, account_id)
            goals = _goals(uow, account_id, targets)
            writer = OperationWriter(uow.operations)
            work = writer.request(account_id, "W02", {"request_id": request_id, "targets": goals,
                                                     "operation": "READ",
                                                     **({"allow_login": False} if not allow_login else {})})
            writer.response(work, {"http_status": 202, "result": {"work_id": work, "accepted": True}})
            writer.task(account_id, "EXTERNAL_WORK", (work,), {"operation": "READ", "work_id": work})
            return work

        def reconcile(uow: UnitOfWork) -> int | None:
            rows = uow.operations.find_requests(account_id, "W02", {"request_id": request_id})
            if not rows:
                return None
            if len(rows) != 1:
                raise MutationUnknown()
            request = rows[0]
            responses = work_rows(uow, request, OperationType.RESPONSE)
            if (request.version != RECORD_VERSION or len(responses) != 1
                    or responses[0].data != {
                        "http_status": 202, "result": {"work_id": request.id, "accepted": True}
                    }):
                raise MutationUnknown()
            try:
                _representative(uow, request)
            except ServiceUnavailable:
                raise MutationUnknown() from None
            return request.id

        return run_transaction(self._factory, store, locks=[Lock.account(account_id)], reconcile=reconcile)

    @domain("read_work", "accept_scheduled")
    def accept_scheduled(self, account_id: int, local_date: str, platform_id: int,
                         targets: list[tuple[int, UUID | None]]) -> tuple[int, bool]:
        """Accept one S06 occurrence for an account/platform/Korea-local day.

        The lock and unique logical key use fields already present in Operations V03.
        An existing occurrence is never dispatched a second time.
        """
        if self._action != "S06":
            raise ValueError("scheduled acceptance requires an S06 worker")
        try:
            parsed_date = date.fromisoformat(local_date)
        except (TypeError, ValueError):
            raise Unprocessable("정기 조회 날짜가 올바르지 않습니다.") from None
        if parsed_date.isoformat() != local_date or type(platform_id) is not int or platform_id < 1:
            raise Unprocessable("정기 조회 대상이 올바르지 않습니다.")
        if not targets or any(type(target_platform) is not int or target_platform != platform_id
                              for target_platform, _ in targets):
            raise Unprocessable("정기 조회 대상이 올바르지 않습니다.")
        occurrence = {"local_date": local_date, "platform": platform_id}

        def existing(uow: UnitOfWork):
            rows = uow.operations.find_requests(account_id, "S06", occurrence)
            if not rows:
                return None
            if len(rows) != 1:
                raise MutationUnknown()
            request = rows[0]
            if (request.version != RECORD_VERSION or request.data.get("operation") != "READ"
                    or request.data.get("local_date") != local_date or request.data.get("platform") != platform_id):
                raise MutationUnknown()
            _representative(uow, request)
            return request.id

        def store(uow: UnitOfWork) -> tuple[int, bool]:
            account = IdentityService._active(uow, account_id)
            previous = existing(uow)
            if previous is not None:
                return previous, False
            if account.settings.get("background_access") is not True:
                raise Conflict("background observation consent is not active")
            group = next((item for item in group_platforms(uow.platforms.list_all())
                          if item.anchor_id == platform_id), None)
            policy = None if group is None or group.current is None else (group.current.reference or {}).get("session_policy")
            if (not isinstance(policy, dict) or policy.get("automation_permission") != "allowed"
                    or not isinstance(policy.get("evidence"), list) or not policy["evidence"]
                    or any(not isinstance(ref, str) or not ref.strip() for ref in policy["evidence"])):
                raise Conflict("background observation policy is not admitted")
            goals = _goals(uow, account_id, targets)
            writer = OperationWriter(uow.operations)
            work = writer.request(account_id, "S06", {**occurrence, "targets": goals, "operation": "READ"})
            writer.response(work, {"http_status": 202, "result": {"work_id": work, "accepted": True}})
            writer.task(account_id, "EXTERNAL_WORK", (work,), {"operation": "READ", "work_id": work})
            return work, True

        def reconcile(uow: UnitOfWork) -> tuple[int, bool] | None:
            previous = existing(uow)
            return None if previous is None else (previous, False)

        return run_transaction(self._factory, store,
                               locks=[Lock.account(account_id), Lock.scope(f"S06:{account_id}:{local_date}:{platform_id}")],
                               reconcile=reconcile)

    @domain("read_work", "run")
    def run(self, account_id: int, work_id: int) -> None:
        """One dispatch per accepted request. Each goal starts only after its durable TASK."""
        try:
            self._run(account_id, work_id)
        except ServiceError as exc:
            # The response has already been sent. Recovery owns incomplete accepted work.
            logger.warning("READ work %d left for recovery (%s)", work_id, type(exc).__name__)
            notify(self._s, IncidentClass.WORK_RECORD_UNCONFIRMED, work_id=work_id)

    def _run(self, account_id: int, work_id: int) -> None:
        from app.services.work_recovery import recover_expired_work, recover_owned_work

        def load(uow: UnitOfWork) -> OperationRow:
            request = uow.operations.get(work_id)
            if (request is None or request.account_id != account_id or request.type is not OperationType.REQUEST
                    or request.version != RECORD_VERSION or request.action != self._action):
                raise ServiceUnavailable()
            _representative(uow, request)
            return request

        request = run_read(self._factory, load)
        # Durable acceptance time bounds the worker's remaining time.
        deadline = request.created_at + WORK_DEADLINE
        if self._s.clock() >= deadline:
            recover_expired_work(self._s, account_id, work_id)
            return
        goals = request.data["targets"]
        locks = [Lock.scope(f"work:{work_id}")]
        with self._s.live_work.claim(account_id, work_id, deadline) as owned:
            if not owned:
                return
            try:
                for index, goal in enumerate(goals):
                    self._run_goal(request, index, goal, locks, deadline)
                if self._action=="W02":
                    from app.services.lesson.outside_absence import reconcile_outside_absence
                    # All explicit sibling reads must finish before local
                    # reconciliation; a later list goal may contradict absence.
                    def candidates(uow):
                        return [(t.data.get("target"),e.id) for t in work_rows(uow,request,OperationType.TASK,"EXTERNAL_GOAL")
                                for e in work_rows(uow,t,OperationType.END)
                                if e.data.get("result",{}).get("outside_absence") is not None]
                    for target_goal,end_id in run_read(self._factory,candidates):
                        try:reconcile_outside_absence(self._s,request,target_goal,end_id)
                        except ServiceError:logger.warning("External absence reconciliation pending (work %d)",request.id)
                self._finish(request, locks)
                if self._action == "W02":
                    from app.services.lesson.kmong_create_absence import reconcile_created_absence
                    def complete_lists(uow):
                        return [(t.data.get("target"),e.id) for t in work_rows(uow,request,OperationType.TASK,"EXTERNAL_GOAL")
                                for e in work_rows(uow,t,OperationType.END)
                                if e.data.get("result",{}).get("owner_list_complete") is True]
                    for target_goal,end_id in run_read(self._factory,complete_lists):
                        try: reconcile_created_absence(self._s,request,target_goal,end_id)
                        except ServiceError: logger.warning("Known create absence reconciliation pending (work %d)",request.id)
            except WorkAlreadyStarted:
                return
            except ServiceError:
                recover_owned_work(self._s, account_id, work_id)
            finally:
                if self._enabled and self._s.external_profiles is not None:
                    release_work_resources(self._s, request)

    def _run_goal(self, request: OperationRow, index: int, goal: JsonObject, locks: list[Lock], deadline: datetime) -> None:
        target = _exact_target(goal)
        from app.services.lesson.outside_absence import ABSENCE_REASONS, absence_proof, current_applied
        from app.services.operations.digest import canonical_digest

        def context(uow: UnitOfWork):
            account = IdentityService._active(uow, request.account_id)
            lessons = uow.lessons.list_active(request.account_id)
            groups = group_platforms(uow.platforms.list_all())
            anchors = {r.id: g.anchor_id for g in groups for r in g.rows}
            allowed = True
            if self._action == "S06":
                group = next((g for g in groups if g.anchor_id == goal["platform_id"]), None)
                policy = None if group is None or group.current is None else (group.current.reference or {}).get(
                    "session_policy")
                allowed = (account.settings.get("background_access") is True and isinstance(policy, dict)
                           and policy.get("automation_permission") == "allowed"
                           and isinstance(policy.get("evidence"), list) and bool(policy["evidence"])
                           and all(isinstance(ref, str) and ref.strip() for ref in policy["evidence"]))
            current=current_applied(uow,request.account_id,goal) if isinstance(target,LinkedDetail) else None
            digest=canonical_digest(current[2]) if current is not None else None
            return _links(lessons, anchors, goal["platform_id"]), allowed, digest

        snapshot = None
        blocked_reason = None
        if self._enabled and target is not None:
            try:
                links, background_allowed, applied_digest = run_read(self._factory, context)
                if self._action == "S06" and (self._s.external_profiles is None
                                                or self._s.external_profiles.exists(
                                                    request.account_id, goal["platform_id"]) is not True):
                    background_allowed = False
                if background_allowed and (not isinstance(target, LinkedDetail)
                                           or links.get(target.url) == str(target.lesson_id)):
                    reference = ReferenceService(self._factory, self._s.support_policy)
                    candidate, support = reference.snapshot(goal["platform_id"], Purpose.READ, target)
                    if support.availability == "supported":
                        snapshot = candidate
                    else:
                        blocked_reason = ("read_support_unverified" if support.availability == "unverified"
                                          else "read_support_unsupported")
            except (AccountRetired, ReferenceMissing):
                pass

        task_data = {"goal_index": index, "operation": "READ", "target": goal}
        if snapshot is not None:
            task_data.update(reference_row_id=snapshot.row_id, reference_version=snapshot.version)
            if applied_digest is not None and self._action=="W02":
                task_data.update(outside_applied_digest=applied_digest,reference_digest=snapshot.digest)

        def existing(uow: UnitOfWork) -> OperationRow | None:
            matching = [row for row in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
                        if row.data.get("goal_index") == index]
            if len(matching) > 1 or (matching and matching[0].data.get("target") != goal):
                raise ServiceUnavailable()
            return matching[0] if matching else None

        def start(uow: UnitOfWork) -> int:
            prior = existing(uow)
            if prior is not None:
                if not work_rows(uow, prior, OperationType.END):
                    raise WorkAlreadyStarted()
                return 0
            return OperationWriter(uow.operations).task(request.account_id, "EXTERNAL_GOAL", (request.id,), task_data)

        def reconcile(uow: UnitOfWork) -> int | None:
            row = existing(uow)
            return row.id if row is not None and row.data == task_data else None

        task_id = run_transaction(self._factory, start, locks=locks, reconcile=reconcile)
        if not task_id:
            return
        observation = ReadObservation(ObservationStatus.BLOCKED, reason_code=blocked_reason)
        if snapshot is None and blocked_reason:
            logger.warning("external read admission work=%s platform=%s reason=%s",
                           request.id, goal["platform_id"], blocked_reason)
        if snapshot is not None:
            observation = observe_read(self._s, request.account_id, request.id, target, snapshot, links, deadline,
                                      existing_profile_only=self._action == "S06",
                                      **({"allow_login": False} if request.data.get("allow_login", True) is False else {}))
        outside=None
        if (self._action=="W02" and isinstance(target,LinkedDetail) and snapshot is not None
                and observation.status is ObservationStatus.NOT_FOUND and observation.reason_code in ABSENCE_REASONS):
            # Only a positive exact-ID absence triggers a second read, not a
            # missing list row, login failure, redirect, or ownership mismatch.
            try:
                list_target=PlatformList(goal["platform_id"])
                inventory_snapshot,support=ReferenceService(self._factory,self._s.support_policy).snapshot(goal["platform_id"],Purpose.READ,list_target)
                if (support.availability=="supported" and applied_digest is not None
                        and (inventory_snapshot.row_id,inventory_snapshot.version,inventory_snapshot.digest)==(snapshot.row_id,snapshot.version,snapshot.digest)):
                    inventory=observe_read(self._s,request.account_id,request.id,list_target,inventory_snapshot,links,deadline,allow_login=False)
                    outside=absence_proof(observation,inventory,target,self._s.clock())
            except (AccountRetired,ReferenceMissing):
                pass
            if outside is None:
                observation=ReadObservation(ObservationStatus.UNKNOWN,reason_code="absence_unconfirmed")
        wire = {key: goal[key] for key in ("platform_id", "lesson_id") if key in goal}
        wire["read_status"] = observation.status.value
        wire["items"] = list(observation.items)
        if observation.prompie_services is not None:
            wire["prompie_services"] = list(observation.prompie_services)
        if not element_is_safe("ReadResult", wire):
            wire.pop("prompie_services", None)
            observation = ReadObservation(ObservationStatus.UNKNOWN)
            wire["items"] = []
        error = observation.error
        if error:
            wire["error"] = error
        elif observation.status is ObservationStatus.NOT_FOUND:
            wire["error"] = {"code": "TARGET_NOT_FOUND", "message": "외부 등록물이 존재하지 않습니다."}
        outcome = {
            ObservationStatus.CONFIRMED: Outcome.SUCCESS, ObservationStatus.NOT_FOUND: Outcome.SUCCESS,
            ObservationStatus.BLOCKED: Outcome.FAILED, ObservationStatus.AUTH_REQUIRED: Outcome.FAILED,
            ObservationStatus.PARTIAL: Outcome.UNKNOWN, ObservationStatus.UNKNOWN: Outcome.UNKNOWN,
        }[observation.status]
        data = {"goal_index": index, "read_status": observation.status.value, "result": wire}
        if (self._action == "W02" and isinstance(target, PlatformList) and observation.status is ObservationStatus.CONFIRMED
                and observation.reason_code == "owner_list_complete"):
            data["owner_list_complete"] = True
        if outside is not None and observation.status is ObservationStatus.NOT_FOUND:
            data["outside_absence"]=outside
        if self._action == "W02" and observation.kmong_update_observation is not None:
            data["kmong_update_observation"] = observation.kmong_update_observation
        if self._action == "W02" and observation.kmong_update_diagnostic is not None:
            data["kmong_update_diagnostic"] = observation.kmong_update_diagnostic
            logger.info("Kmong W02 witness unavailable work=%s reason=%s field=%s",
                        request.id, observation.kmong_update_diagnostic["reason_code"],
                        observation.kmong_update_diagnostic.get("field_id", "none"))
        end_id = self._end(task_id, outcome, data, [error] if error else None, locks)
        if self._action == "W02" and observation.status is ObservationStatus.CONFIRMED and goal.get("lesson_id") and goal.get("url"):
            from app.services.lesson.soomgo_reconciliation import reconcile_profile_baseline
            try:
                reconcile_profile_baseline(self._s, request, goal, end_id)
            except ServiceError:
                logger.warning("Profile baseline reconciliation pending (work %d)", request.id)
            from app.services.lesson.kmong_cover_reconciliation import reconcile_cover_baseline
            try:
                reconcile_cover_baseline(self._s, request, goal, end_id)
            except ServiceError:
                logger.warning("Cover baseline reconciliation pending (work %d)", request.id)
        if self._action == "W02" and observation.status is ObservationStatus.NOT_FOUND and goal.get("lesson_id") and goal.get("url"):
            from app.services.lesson.reconciliation import confirmed_absence, reconcile_deleted_link
            if confirmed_absence(goal, wire):
                try:
                    reconcile_deleted_link(self._s, request, goal, end_id)
                except ServiceError:
                    logger.warning("Exact absence recorded, applied link reconciliation pending (work %d)", request.id)

    def _end(self, task_id: int, outcome: Outcome, result: JsonObject, errors: list | None,
             locks: list[Lock], refs=()) -> int:
        def reconcile(uow: UnitOfWork) -> int | None:
            task = uow.operations.get(task_id)
            ends = work_rows(uow, task, OperationType.END)
            if not ends:
                return None
            if len(ends) != 1 or ends[0].data.get("result") != result or ends[0].data.get("outcome") != outcome.value:
                raise MutationUnknown()
            return ends[0].id

        def store(uow: UnitOfWork) -> int:
            prior = reconcile(uow)
            if prior is not None:
                return prior
            return OperationWriter(uow.operations).end(task_id, outcome, result, errors, refs)

        return run_transaction(self._factory, store, locks=locks, reconcile=reconcile)

    def _finish(self, request: OperationRow, locks: list[Lock]) -> None:
        def read(uow: UnitOfWork):
            tasks = work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
            expected = request.data["targets"]
            by_index = {task.data.get("goal_index"): task for task in tasks}
            if len(tasks) != len(expected) or set(by_index) != set(range(len(expected))):
                raise ServiceUnavailable()
            ends = []
            for index, target in enumerate(expected):
                task = by_index[index]
                found = work_rows(uow, task, OperationType.END)
                if task.data.get("target") != target or len(found) != 1:
                    raise ServiceUnavailable()
                ends.append(found[0])
            return _representative(uow, request), ends

        representative, ends = run_read(self._factory, read)
        status = aggregate_read(ObservationStatus(end.data["result"]["read_status"]) for end in ends)
        outcome = aggregate(Outcome(end.data["outcome"]) for end in ends) if ends else Outcome.SUCCESS
        refs = tuple(end.id for end in ends)
        result = {"operation": "READ", "goal_end_refs": list(refs), "read_status": status.value,
                  "aggregate_outcome": outcome.value}
        errors = [ReadObservation(status).error] if outcome is not Outcome.SUCCESS else None
        self._end(representative.id, outcome, result, errors, locks, refs)
