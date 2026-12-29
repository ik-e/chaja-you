"""Shared account-locked fence for lesson/account mutation and a committed external claim."""

from app.ports.types import OperationType
from app.ports.uow import UnitOfWork
from app.services.errors import Conflict, ServiceUnavailable
from app.services.operations.registry import EFFECT_TASK_ACTIONS


def ensure_no_active_effect(uow: UnitOfWork, account_id: int, lesson_id: str | None = None) -> None:
    for request in uow.operations.find_requests(account_id, "W03", {}):
        for task in uow.operations.find_by_first_ref(request.id, OperationType.TASK):
            if (
                task.action not in EFFECT_TASK_ACTIONS
                or task.data.get("execution_claim") is not True
            ):
                continue
            if task.account_id != account_id or task.version != request.version:
                raise ServiceUnavailable()
            if lesson_id is not None:
                targets = request.data.get("targets", [])
                index = task.data.get("goal_index")
                if type(index) is not int or not 0 <= index < len(targets):
                    raise ServiceUnavailable()
                if targets[index].get("lesson_id") != lesson_id:
                    continue
            ends = uow.operations.find_by_first_ref(task.id, OperationType.END)
            if not ends:
                raise Conflict("실행 중인 외부 작업이 끝난 다음 변경해 주세요.")
            if (
                len(ends) != 1
                or ends[0].account_id != account_id
                or ends[0].version != task.version
            ):
                raise ServiceUnavailable()
