"""I01 detail verification, deterministic projection and atomic applied-only persistence."""

from dataclasses import replace
from datetime import datetime
from uuid import UUID, uuid4

from app.ports.types import (
    ExternalDetail,
    JsonObject,
    LessonRow,
    OperationRow,
    OperationType,
    Purpose,
)
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import MutationUnknown, ServiceInternalError, ServiceUnavailable
from app.services.external import FIELDS, element_is_safe, observe_import_detail
from app.services.import_projection import ImportProjection
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.read_work import work_rows
from app.services.reference.service import (
    NoEvidenceSupport,
    ReferenceMissing,
    ReferenceService,
    ReferenceSnapshot,
    group_platforms,
)
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_resources import release_work_resources
from app.services.work_runtime import WorkAlreadyStarted
from app.services.work_status import finish_goals, terminal


def eligible_import_targets(work: JsonObject) -> set[tuple[int, str]]:
    return {
        (scope["platform_id"], item["url"])
        for scope in work["results"]
        for item in scope["items"]
        if "lesson_id" in item
        and item["lesson_id"] is None
        and not item.get("error")
        and scope.get("error", {}).get("code") != "TARGET_NOT_FOUND"
        and "error" not in item["observation"]
        and all(item["observation"][name]["state"] != "unknown" for name in FIELDS)
    }


class ImportWork:
    def __init__(self, services: Services):
        self._services = services
        self._factory = services.uow_factory

    def run(self, request: OperationRow, representative: OperationRow, deadline: datetime) -> None:
        if run_read(self._factory, lambda uow: terminal(uow, request, representative)) is not None:
            return
        lock = Lock.scope(f"work:{request.id}")
        for index, goal in enumerate(request.data["targets"]):
            self._run_goal(request, index, goal, deadline, lock)
        finish_goals(self._factory, request, representative, lock)

    def _run_goal(
        self, request: OperationRow, index: int, goal: JsonObject, deadline: datetime, lock: Lock
    ) -> None:
        appended_task = None

        def existing(uow: UnitOfWork) -> OperationRow | None:
            matches = [
                row
                for row in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
                if row.data.get("goal_index") == index
            ]
            if len(matches) > 1 or (matches and matches[0].data.get("target") != goal):
                raise ServiceUnavailable()
            return matches[0] if matches else None

        def start(uow: UnitOfWork) -> int:
            nonlocal appended_task
            prior = existing(uow)
            if prior is not None:
                if not work_rows(uow, prior, OperationType.END):
                    raise WorkAlreadyStarted()
                return 0
            appended_task = OperationWriter(uow.operations).task(
                request.account_id,
                "EXTERNAL_GOAL",
                (request.id,),
                {"goal_index": index, "operation": "IMPORT", "target": goal},
            )
            return appended_task

        def reconcile(uow: UnitOfWork) -> int | None:
            prior = existing(uow)
            if prior is None:
                return None
            if prior.id != appended_task:
                raise MutationUnknown()
            return prior.id

        task_id = run_transaction(self._factory, start, locks=[lock], reconcile=reconcile)
        if not task_id:
            return
        target = ExternalDetail(goal["platform_id"], goal["url"])
        snapshot, candidate = self._prepare(request, target, deadline)
        self._commit(request, task_id, index, goal, lock, snapshot, candidate, deadline)

    def _prepare(
        self, request: OperationRow, target: ExternalDetail, deadline: datetime
    ) -> tuple[ReferenceSnapshot | None, ImportProjection | None]:
        services = self._services
        if services.clock() >= deadline:
            return None, None
        account = run_read(self._factory, lambda uow: uow.accounts.get(request.account_id))
        if account is None or account.retired_at is not None:
            return None, None
        try:
            snapshot, support = ReferenceService(self._factory, services.support_policy).snapshot(
                target.platform_id, Purpose.IMPORT, target
            )
        except ReferenceMissing:
            return None, None
        if support.availability != "supported":
            return None, None
        try:
            fields = observe_import_detail(
                services, request.account_id, request.id, target, snapshot, deadline
            )
        finally:
            release_work_resources(services, request)
        if not fields:
            return None, None
        candidate = services.import_projector(target, fields, snapshot)
        # Only the detail title currently crosses the verified content boundary.
        if candidate is None or candidate.content != {"lesson": {"title": fields[0].value}}:
            return None, None
        return snapshot, candidate

    def _commit(
        self,
        request: OperationRow,
        task_id: int,
        index: int,
        goal: JsonObject,
        lock: Lock,
        snapshot: ReferenceSnapshot | None,
        candidate: ImportProjection | None,
        deadline: datetime,
    ) -> None:
        account_id = request.account_id
        requested_lesson_id = UUID(goal["lesson_id"]) if goal["lesson_id"] else None
        lesson_id = requested_lesson_id or uuid4()

        def saved(uow: UnitOfWork) -> bool | None:
            task = uow.operations.get(task_id)
            ends = work_rows(uow, task, OperationType.END)
            if len(ends) > 1:
                raise MutationUnknown()
            return True if ends else None

        def finish(uow: UnitOfWork, *, write: bool) -> bool:
            if saved(uow):
                return True
            decision = "failed" if not write else "not_reached"
            changes = None
            if candidate is not None and write and self._services.clock() < deadline:
                changes = self._destination(uow, account_id, goal, requested_lesson_id, snapshot)
                if changes is not None:
                    decision = "confirmed"

            wire = {**goal, "result": decision}
            errors = None
            if decision == "confirmed":
                wire["lesson_id"] = str(lesson_id)
            else:
                wire["error"] = {
                    "code": "IMPORT_EVIDENCE_UNAVAILABLE"
                    if write
                    else "IMPORT_APPLIED_SAVE_FAILED",
                    "message": (
                        "불러오기 자료나 대상 기준을 확인하지 못했습니다."
                        if write
                        else "확인된 외부 내용을 레슨에 저장하지 못했습니다."
                    ),
                }
                errors = [wire["error"]]

            if not element_is_safe("ImportResult", wire):
                raise ServiceInternalError()
            result = {"goal_index": index, "result": wire}
            if changes is not None:
                result["basis"] = {
                    "source_work_id": request.data["source_work_id"],
                    "reference_row_id": snapshot.row_id,
                    "reference_digest": snapshot.digest,
                    "verified_fields": ["title"],
                }
            end_id = OperationWriter(uow.operations).end(
                task_id, Outcome.SUCCESS if changes is not None else Outcome.FAILED, result, errors
            )
            if changes is not None:
                row, now = changes
                applied = {
                    "platform_id": goal["platform_id"],
                    "url": goal["url"],
                    "record_id": end_id,
                    "content": candidate.content,
                }
                if row is None:
                    updated = uow.lessons.insert(
                        LessonRow(
                            lesson_id, 1, account_id, None, None, [applied], [], now, now, None
                        )
                    )
                else:
                    updated = uow.lessons.update(
                        replace(row, applied=[*(row.applied or []), applied]), row.version
                    )
                if not updated:
                    raise ServiceInternalError()
            return True

        locks = [Lock.account(account_id), lock]
        try:
            run_transaction(
                self._factory, lambda uow: finish(uow, write=True), locks=locks, reconcile=saved
            )
        except ServiceInternalError:
            run_transaction(
                self._factory, lambda uow: finish(uow, write=False), locks=locks, reconcile=saved
            )

    def _destination(
        self,
        uow: UnitOfWork,
        account_id: int,
        goal: JsonObject,
        lesson_id: UUID | None,
        snapshot: ReferenceSnapshot,
    ) -> tuple[LessonRow | None, datetime] | None:
        account = uow.accounts.get(account_id)
        if account is None or account.retired_at is not None:
            return None
        groups = group_platforms(uow.platforms.list_all())
        platform_id = goal["platform_id"]
        group = next((row for row in groups if row.anchor_id == platform_id), None)
        current = group.current if group else None
        if (
            current is None
            or current.id != snapshot.row_id
            or canonical_digest(current.reference) != snapshot.digest
        ):
            return None
        target = ExternalDetail(platform_id, goal["url"])
        policy = self._services.support_policy or NoEvidenceSupport()
        if policy.facts(platform_id, current, Purpose.IMPORT, target).availability != "supported":
            return None
        anchor_ids = {row.id for row in group.rows}
        for lesson in uow.lessons.list_active(account_id):
            for applied in lesson.applied or []:
                if applied["platform_id"] in anchor_ids and (
                    applied["url"] == target.url or lesson.id == lesson_id
                ):
                    return None
        row = uow.lessons.get(lesson_id, account_id) if lesson_id else None
        if lesson_id and (row is None or row.retired_at is not None):
            return None
        return row, self._services.clock()
