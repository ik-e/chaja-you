"""Persist browser cleanup failures separately from work outcomes."""

from app.ports.external import Tri
from app.ports.types import OperationRow
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import ServiceError
from app.services.external import adapter_failure
from app.services.incident import IncidentClass, notify
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.transaction import Lock, run_transaction


def release_work_resources(services: Services, request: OperationRow) -> None:
    profiles = services.external_profiles
    if profiles is None:
        return
    try:
        released = profiles.release_work_resources(request.id)
    except Exception as exc:
        adapter_failure(exc)
        released = Tri.UNKNOWN
    if released is Tri.YES:
        return

    def store(uow: UnitOfWork) -> int:
        writer = OperationWriter(uow.operations)
        task = writer.task(
            request.account_id, "CLEANUP_RESOURCES", (request.id,), {"work_id": request.id}
        )
        outcome = Outcome.FAILED if released is Tri.NO else Outcome.UNKNOWN
        return writer.end(
            task,
            outcome,
            {"released": released.value},
            [
                {
                    "code": "CLEANUP_UNCONFIRMED",
                    "message": "브라우저 자원 반환을 확인하지 못했습니다.",
                }
            ],
        )

    try:
        record_id = run_transaction(
            services.uow_factory, store, locks=[Lock.scope(f"work:{request.id}")]
        )
    except ServiceError:
        record_id = None
    notify(services, IncidentClass.BROWSER_RELEASE_UNKNOWN, work_id=request.id, record_id=record_id)
