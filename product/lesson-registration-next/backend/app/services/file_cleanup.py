"""S03 cleanup for expired FILE-01 staging and unreferenced immutable final objects."""
import logging
from datetime import datetime, timedelta
from uuid import UUID

from app.ports.outcome import CommitOutcome
from app.ports.types import OperationType
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import ServiceUnavailable
from app.services.incident import IncidentClass, notify
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.transaction import Lock, run_read, run_transaction
from app.services.work_status import accepted, terminal

logger = logging.getLogger(__name__)
_UNCONFIRMED = {"code": "FILE_CLEANUP_UNCONFIRMED", "message": "자료 정리 결과를 확인하지 못했습니다."}


def cleanup_fenced(uow: UnitOfWork, account_id: int, file_id: UUID, resource: str = "final") -> bool:
    """Fence only the named storage object; staging cleanup cannot invalidate the final object."""
    requests = uow.operations.find_requests(account_id, "S03", {"resource_id": str(file_id), "resource": resource})
    fenced = False
    for request in requests:
        tasks = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "CLEANUP_RESOURCES")
        for task in tasks:
            ends = uow.operations.find_by_first_ref(task.id, OperationType.END)
            if len(ends) != 1:
                fenced = True
            elif ends[0].data.get("outcome") in (Outcome.SUCCESS.value, Outcome.UNKNOWN.value):
                fenced = True
    return fenced


def _cleanup_may_retry(uow: UnitOfWork, account_id: int, file_id: UUID, resource: str) -> bool:
    """Unknown deletion is held from users but may be retried idempotently by the S03 sweeper."""
    requests = uow.operations.find_requests(account_id, "S03", {"resource_id": str(file_id), "resource": resource})
    saw_unknown = False
    for request in requests:
        tasks = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "CLEANUP_RESOURCES")
        for task in tasks:
            ends = uow.operations.find_by_first_ref(task.id, OperationType.END)
            if not ends:
                return False
            if len(ends) != 1:
                return False
            outcome = ends[0].data.get("outcome")
            if outcome == Outcome.SUCCESS.value:
                return False
            saw_unknown = saw_unknown or outcome == Outcome.UNKNOWN.value
    return saw_unknown or bool(requests)


def _held(uow: UnitOfWork, account_id: int, file_id: UUID, url: str, now: datetime) -> bool:
    if uow.lessons.list_referencing_material(account_id, url):
        return True  # Includes retired snapshots under the existing retention policy.

    # W01 keeps the exact material identity until preparation expiry. W03 copies it into its durable
    # accepted target and holds it until terminal reconciliation, even when the preparation expires.
    for request in uow.operations.find_requests(account_id, "W01", {}):
        for response in uow.operations.find_by_first_ref(request.id, OperationType.RESPONSE):
            result = response.data.get("result", {})
            if result.get("expires_at", "") <= "":
                continue
            try:
                live = datetime.fromisoformat(result["expires_at"]) > now
            except (TypeError, ValueError):
                return True
            if live and any(file.get("file_id") == str(file_id)
                            for target in result.get("targets", [])
                            for file in target.get("material_files", [])):
                return True

    for request in uow.operations.find_requests(account_id, "W03", {}):
        try:
            _, representative = accepted(uow, account_id, request.id)
            ended = terminal(uow, request, representative)
            if ended is not None:
                if any(item.get("external_effect") == "unknown" for item in ended.get("results", [])):
                    return True
                continue
        except Exception:
            return True
        if any(file.get("file_id") == str(file_id)
               for target in request.data.get("targets", []) for file in target.get("materials", [])):
            return True
    return False


def _admit(services: Services, account_id: int, file_id: UUID, resource: str, reason: str) -> int | None:
    base = services.materials_base_url
    if not base:
        return None
    url = f"{base}/materials/{file_id}"

    def store(uow: UnitOfWork) -> int | None:
        if resource == "final" and _held(uow, account_id, file_id, url, services.clock()):
            return None
        requests = uow.operations.find_requests(account_id, "S03", {"resource_id": str(file_id), "resource": resource})
        for prior in requests:
            tasks = uow.operations.find_by_first_ref(prior.id, OperationType.TASK, "CLEANUP_RESOURCES")
            for task in tasks:
                ends = uow.operations.find_by_first_ref(task.id, OperationType.END)
                if not ends:
                    return task.id  # retry an unfinished durable obligation after process restart
                if len(ends) != 1:
                    return None
                if ends[0].data.get("outcome") == Outcome.SUCCESS.value:
                    return None
        if cleanup_fenced(uow, account_id, file_id, resource) and not _cleanup_may_retry(uow, account_id, file_id, resource):
            return None
        writer = OperationWriter(uow.operations)
        request = writer.request(account_id, "S03", {
            "resource": resource, "resource_id": str(file_id), "reason": reason,
        })
        return writer.task(account_id, "CLEANUP_RESOURCES", (request,), {
            "resource": resource, "resource_id": str(file_id), "reason": reason,
        })

    return run_transaction(services.uow_factory, store, locks=[Lock.account(account_id), Lock.file(account_id, file_id)])


def _finish(services: Services, account_id: int, file_id: UUID, task_id: int, result) -> bool:
    if result.outcome is CommitOutcome.COMMITTED:
        outcome, error = Outcome.SUCCESS, None
    elif result.outcome is CommitOutcome.NOT_COMMITTED:
        outcome, error = Outcome.FAILED, [{"code": "FILE_CLEANUP_NOT_COMMITTED", "message": "자료 정리를 완료하지 못했습니다."}]
    else:
        outcome, error = Outcome.UNKNOWN, [_UNCONFIRMED]

    def store(uow: UnitOfWork) -> None:
        writer = OperationWriter(uow.operations)
        writer.end(task_id, outcome, {"resource_id": str(file_id), "released": outcome is Outcome.SUCCESS}, error)

    try:
        run_transaction(services.uow_factory, store, locks=[Lock.account(account_id), Lock.file(account_id, file_id)])
    except Exception as exc:
        logger.warning("file cleanup result not recorded (%s)", type(exc).__name__)
        notify(services, IncidentClass.FILE_CLEANUP_UNCONFIRMED, record_id=task_id)
        return False
    if outcome is Outcome.UNKNOWN:
        notify(services, IncidentClass.FILE_CLEANUP_UNCONFIRMED, record_id=task_id)
    return outcome is Outcome.SUCCESS


def sweep_file_objects(services: Services, grace_seconds: int) -> tuple[int, int]:
    """Retryable, owner/file-fenced S03 pass. Storage calls happen outside database transactions."""
    storage, base = services.storage, services.materials_base_url
    if storage is None or not base:
        return 0, 0
    cutoff = services.clock() - timedelta(seconds=grace_seconds)
    removed = held = 0
    try:
        staging = list(storage.list_expired_staging(cutoff))
        finals = list(storage.list_expired_final(None, cutoff))
    except Exception as exc:
        logger.warning("file cleanup inventory unavailable (%s)", type(exc).__name__)
        notify(services, IncidentClass.FILE_CLEANUP_UNCONFIRMED)
        return 0, 0

    for resource, candidates in (("staging", staging), ("final", finals)):
        for account_id, file_id in candidates:
            try:
                task = _admit(services, account_id, file_id, resource, "expired_staging" if resource == "staging" else "unreferenced_final")
                if task is None:
                    held += 1
                    continue
                result = (storage.delete_staging if resource == "staging" else storage.delete_final)(account_id, file_id)
                if _finish(services, account_id, file_id, task, result):
                    removed += 1
                else:
                    held += 1
            except Exception as exc:
                logger.warning("file cleanup attempt held (%s)", type(exc).__name__)
                notify(services, IncidentClass.FILE_CLEANUP_UNCONFIRMED)
                held += 1
    return removed, held

