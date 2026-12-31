"""S04 reconciliation for interrupted or expired accepted work."""
import logging
from contextlib import contextmanager
from datetime import timedelta
from threading import Event, Thread

from app.ports.external import ObservationStatus
from app.ports.types import JsonObject, OperationRow, OperationType
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import ServiceError, ServiceUnavailable
from app.services.external import aggregate_read
from app.services.file_cleanup import sweep_file_objects
from app.services.incident import IncidentClass, notify
from app.services.operations.outcomes import Outcome, aggregate
from app.services.operations.writer import DuplicateRecord, OperationWriter
from app.services.profile_purge import purge_obsolete_profiles
from app.services.read_work import work_rows
from app.services.transaction import Lock, run_transaction
from app.services.work_runtime import WORK_DEADLINE
from app.services.work_status import _effect_claims, _goal_tasks, accepted, terminal

logger = logging.getLogger(__name__)

_INTERRUPTED = {"code": "WORK_INTERRUPTED", "message": "작업이 중단되어 결과 기록을 완료하지 못했습니다."}
_UNCONFIRMED = {"code": "EXTERNAL_EFFECT_UNKNOWN", "message": "외부 작업의 효과를 확인하지 못했습니다."}


# A worker re-checks WORK_DEADLINE right before an effect-capable call, so after the deadline no new
# effect starts. An unfinished claim is only taken over once an in-flight call has also had time to
# settle; the takeover records UNKNOWN and never replays the command (S04).
CLAIM_SETTLE_GRACE = timedelta(minutes=2)
# Shutdown never blocks on a sweep stuck in storage; the daemon thread is abandoned and its
# uncommitted transaction rolls back with the connection.
SWEEPER_STOP_TIMEOUT_SECONDS = 10.0


def sweep_unresolved_work(services: Services, reported: set | None = None) -> list[int]:
    """S04 startup / ownership-expiry trigger. Returns the work ids it closed.

    `reported` is kept by the periodic sweeper so a work that keeps failing alerts once, not every tick."""
    inventory = services.unresolved_work
    if inventory is None:
        return []
    closed = []
    try:
        candidates = list(inventory())
    except Exception:
        logger.warning("Unresolved work inventory unavailable")
        notify(services, IncidentClass.WORK_RECORD_UNCONFIRMED)
        return []
    for account_id, work_id in candidates:
        try:
            if recover_expired_work(services, account_id, work_id):
                closed.append(work_id)
        except Exception as exc:  # one work never blocks the rest of the sweep
            logger.warning("Work %d left for recovery (%s)", work_id, type(exc).__name__)
            if reported is None or ("work", work_id) not in reported:
                notify(services, IncidentClass.WORK_RECORD_UNCONFIRMED, work_id=work_id)
                if reported is not None:
                    reported.add(("work", work_id))
    return closed


@contextmanager
def recovery_sweeper(services: Services, interval_seconds: int, file_cleanup_grace_seconds: int = 3600):
    """Sweep once at startup, then every interval until the app stops: S04 ownership expiry and S03 purge retry."""
    if services.unresolved_work is None and services.external_profiles is None and services.storage is None:
        yield
        return

    reported: set = set()

    def sweep() -> None:
        try:
            sweep_unresolved_work(services, reported)
        except Exception:  # neither startup nor the sweeper may die on a single failure
            logger.exception("Work recovery sweep failed")
        purge_obsolete_profiles(services, reported=reported)
        sweep_file_objects(services, file_cleanup_grace_seconds)

    sweep()
    stop = Event()

    def loop() -> None:
        while not stop.wait(interval_seconds):
            sweep()

    thread = Thread(target=loop, name="work-recovery-sweeper", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(SWEEPER_STOP_TIMEOUT_SECONDS)
        if thread.is_alive():
            logger.warning("Work recovery sweep still running at shutdown")


def recover_owned_work(services: Services, account_id: int, work_id: int) -> None:
    """Called only inside the original worker's lease after its execution has stopped."""
    try:
        unknown_claims = _reconcile(services, account_id, work_id)
    except ServiceError as exc:
        logger.warning("Work %d left for recovery (%s)", work_id, type(exc).__name__)
        notify(services, IncidentClass.WORK_RECORD_UNCONFIRMED, work_id=work_id)
        return
    for claim_id in unknown_claims or ():
        notify(services, IncidentClass.EXTERNAL_EFFECT_UNKNOWN, work_id=work_id, record_id=claim_id)


def recover_expired_work(services: Services, account_id: int, work_id: int) -> bool:
    """Close a known expired acceptance when no unfinished effect claim can still be active."""
    with services.live_work.claim(account_id, work_id, services.clock()) as owned:
        if not owned:
            return False
        unknown_claims = _reconcile(services, account_id, work_id, expired=True)
    if unknown_claims is None:
        return False
    for claim_id in unknown_claims:
        notify(services, IncidentClass.EXTERNAL_EFFECT_UNKNOWN, work_id=work_id, record_id=claim_id)
    return True


def _reconcile(services: Services, account_id: int, work_id: int, *, expired: bool = False) -> tuple[int, ...] | None:
    new_unknown_claims: list[int] = []

    def store(uow: UnitOfWork) -> tuple[int, ...] | None:
        request, representative = accepted(uow, account_id, work_id)
        if terminal(uow, request, representative) is not None:
            return ()
        tasks = _goal_tasks(uow, request)
        claims = _effect_claims(uow, request, tasks)
        if expired:
            now, deadline = services.clock(), request.created_at + WORK_DEADLINE
            unfinished = any(not work_rows(uow, tasks[index], OperationType.END) for index in claims)
            if now < deadline or (unfinished and now < deadline + CLAIM_SETTLE_GRACE):
                return None
        writer = OperationWriter(uow.operations)
        operation = request.data["operation"]
        ends = []
        for index, target in enumerate(request.data["targets"]):
            task = tasks.get(index)
            existing = work_rows(uow, task, OperationType.END) if task is not None else []
            if len(existing) > 1:
                raise ServiceUnavailable()
            if existing:
                ends.append(existing[0])
                continue
            claim = claims.get(index)
            if claim is not None and work_rows(uow, claim, OperationType.END):
                # The original worker persists both ENDs atomically. Hold inconsistent history.
                raise ServiceUnavailable()
            if not isinstance(target, dict):
                raise ServiceUnavailable()
            end_id = _close_goal(writer, request, index, target, task, claim)
            end = uow.operations.get(end_id)
            if end is None:
                raise ServiceUnavailable()
            ends.append(end)
            if claim is not None:
                new_unknown_claims.append(claim.id)

        outcome = aggregate(Outcome(end.data["outcome"]) for end in ends) if ends else Outcome.SUCCESS
        refs = [end.id for end in ends]
        result = {"operation": operation, "goal_end_refs": refs, "aggregate_outcome": outcome.value}
        if operation == "READ":
            result["read_status"] = aggregate_read(
                ObservationStatus(end.data["result"]["read_status"]) for end in ends
            ).value
        writer.end(representative.id, outcome, result, None if outcome is Outcome.SUCCESS else [_INTERRUPTED], refs)
        # Validate the same result W04 will expose, before making any recovery records durable.
        terminal(uow, request, representative)
        return tuple(new_unknown_claims)

    def reread(uow: UnitOfWork) -> tuple[int, ...] | None:
        request, representative = accepted(uow, account_id, work_id)
        return tuple(new_unknown_claims) if terminal(uow, request, representative) is not None else None

    locks = [Lock.account(account_id), Lock.scope(f"work:{work_id}")]
    try:
        return run_transaction(services.uow_factory, store, locks=locks, reconcile=reread)
    except (KeyError, TypeError, ValueError, AttributeError, DuplicateRecord):
        raise ServiceUnavailable() from None


def _close_goal(writer: OperationWriter, request: OperationRow, index: int, target: JsonObject,
                task: OperationRow | None, claim: OperationRow | None) -> int:
    operation = request.data["operation"]
    data = {"goal_index": index}
    # Frozen request targets may also contain internal material pins. W04 and
    # recovery END carry only outcome identity, never execution input metadata.
    result = {key: target[key] for key in ("platform_id", "lesson_id", "url", "update_fields", "prompie_membership") if key in target}
    error = _INTERRUPTED
    outcome = Outcome.FAILED
    if operation == "READ":
        status = ObservationStatus.UNKNOWN if task is not None else ObservationStatus.BLOCKED
        data["read_status"] = status.value
        result.pop("url", None)
        result["items"] = []
        if status is ObservationStatus.UNKNOWN:
            outcome = Outcome.UNKNOWN
    elif operation == "IMPORT":
        # The import's goal END commits atomically with the internal lesson change.
        result["result"] = "not_reached"
    else:
        effect = "not_reached"
        if claim is not None:
            effect, outcome, error = "unknown", Outcome.UNKNOWN, _UNCONFIRMED
            writer.end(claim.id, outcome, {"external_effect": effect}, [error])
        result.update(external_effect=effect, applied_update="not_required", effects=[])
    result["error"] = error
    data["result"] = result
    task_id = task.id if task is not None else writer.task(
        request.account_id, "EXTERNAL_GOAL", (request.id,),
        {"goal_index": index, "operation": operation, "target": target},
    )
    return writer.end(task_id, outcome, data, [error], (claim.id,) if claim is not None else ())
