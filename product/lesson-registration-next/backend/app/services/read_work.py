"""W02 acceptance and execution. GET projections read Operations independently of this worker."""

import logging
from datetime import datetime
from uuid import UUID

from app.ports.external import ObservationStatus
from app.ports.types import (
    JsonObject,
    LinkedDetail,
    OperationRow,
    OperationType,
    PlatformList,
    Purpose,
)
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import (
    AccountRetired,
    MutationUnknown,
    ServiceError,
    ServiceUnavailable,
    Unprocessable,
)
from app.services.external import ReadObservation, aggregate_read, element_is_safe, observe_read
from app.services.identity.service import IdentityService
from app.services.incident import IncidentClass, notify
from app.services.operations.outcomes import Outcome, aggregate
from app.services.operations.safety import is_safe_business_url
from app.services.operations.writer import RECORD_VERSION, OperationWriter
from app.services.reference.service import ReferenceMissing, ReferenceService, group_platforms
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_resources import release_work_resources
from app.services.work_runtime import WORK_DEADLINE, WorkAlreadyStarted

logger = logging.getLogger(__name__)


def work_rows(
    uow: UnitOfWork, parent: OperationRow, kind: OperationType, action: str | None = None
) -> list[OperationRow]:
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


def _goals(
    uow: UnitOfWork, account_id: int, targets: list[tuple[int, UUID | None]]
) -> list[JsonObject]:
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
            links = [
                a["url"]
                for a in lesson.applied or []
                if anchors.get(a["platform_id"]) == platform_id
            ]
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
    def __init__(self, services: Services, external_enabled: bool):
        self._s = services
        self._enabled = external_enabled
        self._factory = services.uow_factory

    def accept(
        self, account_id: int, request_id: str, targets: list[tuple[int, UUID | None]]
    ) -> int:
        def store(uow: UnitOfWork) -> int:
            IdentityService._active(uow, account_id)
            goals = _goals(uow, account_id, targets)
            writer = OperationWriter(uow.operations)
            work = writer.request(
                account_id, "W02", {"request_id": request_id, "targets": goals, "operation": "READ"}
            )
            writer.response(
                work, {"http_status": 202, "result": {"work_id": work, "accepted": True}}
            )
            writer.task(
                account_id, "EXTERNAL_WORK", (work,), {"operation": "READ", "work_id": work}
            )
            return work

        def reconcile(uow: UnitOfWork) -> int | None:
            rows = uow.operations.find_requests(account_id, "W02", {"request_id": request_id})
            if not rows:
                return None
            if len(rows) != 1:
                raise MutationUnknown()
            request = rows[0]
            responses = work_rows(uow, request, OperationType.RESPONSE)
            if (
                request.version != RECORD_VERSION
                or len(responses) != 1
                or responses[0].data
                != {"http_status": 202, "result": {"work_id": request.id, "accepted": True}}
            ):
                raise MutationUnknown()
            try:
                _representative(uow, request)
            except ServiceUnavailable:
                raise MutationUnknown() from None
            return request.id

        return run_transaction(
            self._factory, store, locks=[Lock.account(account_id)], reconcile=reconcile
        )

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
            if (
                request is None
                or request.account_id != account_id
                or request.type is not OperationType.REQUEST
                or request.version != RECORD_VERSION
                or request.action != "W02"
            ):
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
                self._finish(request, locks)
            except WorkAlreadyStarted:
                return
            except ServiceError:
                recover_owned_work(self._s, account_id, work_id)
            finally:
                if self._enabled and self._s.external_profiles is not None:
                    release_work_resources(self._s, request)

    def _run_goal(
        self,
        request: OperationRow,
        index: int,
        goal: JsonObject,
        locks: list[Lock],
        deadline: datetime,
    ) -> None:
        target = _exact_target(goal)

        def context(uow: UnitOfWork):
            IdentityService._active(uow, request.account_id)
            lessons = uow.lessons.list_active(request.account_id)
            anchors = {
                r.id: g.anchor_id for g in group_platforms(uow.platforms.list_all()) for r in g.rows
            }
            return _links(lessons, anchors, goal["platform_id"])

        snapshot = None
        if self._enabled and target is not None:
            try:
                links = run_read(self._factory, context)
                if not isinstance(target, LinkedDetail) or links.get(target.url) == str(
                    target.lesson_id
                ):
                    reference = ReferenceService(self._factory, self._s.support_policy)
                    candidate, support = reference.snapshot(
                        goal["platform_id"], Purpose.READ, target
                    )
                    if support.availability == "supported":
                        snapshot = candidate
            except (AccountRetired, ReferenceMissing):
                pass

        task_data = {"goal_index": index, "operation": "READ", "target": goal}
        if snapshot is not None:
            task_data.update(reference_row_id=snapshot.row_id, reference_version=snapshot.version)

        def existing(uow: UnitOfWork) -> OperationRow | None:
            matching = [
                row
                for row in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
                if row.data.get("goal_index") == index
            ]
            if len(matching) > 1 or (matching and matching[0].data.get("target") != goal):
                raise ServiceUnavailable()
            return matching[0] if matching else None

        def start(uow: UnitOfWork) -> int:
            prior = existing(uow)
            if prior is not None:
                if not work_rows(uow, prior, OperationType.END):
                    raise WorkAlreadyStarted()
                return 0
            return OperationWriter(uow.operations).task(
                request.account_id, "EXTERNAL_GOAL", (request.id,), task_data
            )

        def reconcile(uow: UnitOfWork) -> int | None:
            row = existing(uow)
            return row.id if row is not None and row.data == task_data else None

        task_id = run_transaction(self._factory, start, locks=locks, reconcile=reconcile)
        if not task_id:
            return
        observation = ReadObservation(ObservationStatus.BLOCKED)
        if snapshot is not None:
            observation = observe_read(
                self._s, request.account_id, request.id, target, snapshot, links, deadline
            )
        wire = {key: goal[key] for key in ("platform_id", "lesson_id") if key in goal}
        wire["items"] = list(observation.items)
        if not element_is_safe("ReadResult", wire):
            observation = ReadObservation(ObservationStatus.UNKNOWN)
            wire["items"] = []
        error = observation.error
        if error:
            wire["error"] = error
        elif observation.status is ObservationStatus.NOT_FOUND:
            wire["error"] = {
                "code": "TARGET_NOT_FOUND",
                "message": "외부 등록물이 존재하지 않습니다.",
            }
        outcome = {
            ObservationStatus.CONFIRMED: Outcome.SUCCESS,
            ObservationStatus.NOT_FOUND: Outcome.SUCCESS,
            ObservationStatus.BLOCKED: Outcome.FAILED,
            ObservationStatus.AUTH_REQUIRED: Outcome.FAILED,
            ObservationStatus.PARTIAL: Outcome.UNKNOWN,
            ObservationStatus.UNKNOWN: Outcome.UNKNOWN,
        }[observation.status]
        data = {"goal_index": index, "read_status": observation.status.value, "result": wire}
        self._end(task_id, outcome, data, [error] if error else None, locks)

    def _end(
        self,
        task_id: int,
        outcome: Outcome,
        result: JsonObject,
        errors: list | None,
        locks: list[Lock],
        refs=(),
    ) -> None:
        def reconcile(uow: UnitOfWork) -> int | None:
            task = uow.operations.get(task_id)
            ends = work_rows(uow, task, OperationType.END)
            if not ends:
                return None
            if (
                len(ends) != 1
                or ends[0].data.get("result") != result
                or ends[0].data.get("outcome") != outcome.value
            ):
                raise MutationUnknown()
            return ends[0].id

        def store(uow: UnitOfWork) -> int:
            prior = reconcile(uow)
            if prior is not None:
                return prior
            return OperationWriter(uow.operations).end(task_id, outcome, result, errors, refs)

        run_transaction(self._factory, store, locks=locks, reconcile=reconcile)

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
        status = aggregate_read(
            ObservationStatus(end.data["result"]["read_status"]) for end in ends
        )
        outcome = (
            aggregate(Outcome(end.data["outcome"]) for end in ends) if ends else Outcome.SUCCESS
        )
        refs = tuple(end.id for end in ends)
        result = {
            "operation": "READ",
            "goal_end_refs": list(refs),
            "read_status": status.value,
            "aggregate_outcome": outcome.value,
        }
        errors = [ReadObservation(status).error] if outcome is not Outcome.SUCCESS else None
        self._end(representative.id, outcome, result, errors, locks, refs)
