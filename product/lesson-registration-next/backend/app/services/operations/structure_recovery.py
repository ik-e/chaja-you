"""Durable accountless single-flight for reference-pinned native-save drift."""
from dataclasses import dataclass
import re
from time import monotonic, sleep

from app.ports.types import OperationType
from app.services.operations.digest import canonical_digest
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.transaction import Lock, run_read, run_transaction

ACTION = "W03_STRUCTURE_RECOVERY"
TASK = "RECOVER_STRUCTURE"


@dataclass(frozen=True)
class Admission:
    status: str  # leader | pending | verified | hold
    task_id: int | None = None


def change_key(platform_id, reference_row_id, reference_version, reference_digest, purpose, observed_digest):
    if (type(platform_id) is not int or platform_id < 1 or type(reference_row_id) is not int
            or reference_row_id < 1 or type(reference_version) is not int or reference_version < 1
            or purpose not in {"CREATE", "UPDATE", "DELETE"}
            or not isinstance(reference_digest, str) or not re.fullmatch(r"[a-f0-9]{64}", reference_digest)
            or not isinstance(observed_digest, str) or not re.fullmatch(r"[a-f0-9]{64}", observed_digest)):
        return None
    return canonical_digest(["native-save-drift-v1", platform_id, reference_row_id,
                             reference_version, reference_digest, purpose, observed_digest])


def _key(key):
    if not isinstance(key, str) or not re.fullmatch(r"[a-f0-9]{64}", key):
        raise ValueError("invalid generic change key")


def _existing(uow, key):
    rows = uow.operations.find_requests(None, ACTION, {"change_key": key})
    if not rows:
        return None
    if len(rows) != 1 or rows[0].data != {"change_key": key}:
        return Admission("hold")
    tasks = uow.operations.find_by_first_ref(rows[0].id, OperationType.TASK, TASK)
    if (len(tasks) != 1 or tasks[0].data != {"change_key": key} or tasks[0].account_id is not None
            or tasks[0].record_refs != (rows[0].id,)):
        return Admission("hold")
    responses = uow.operations.find_by_first_ref(rows[0].id, OperationType.RESPONSE)
    if (len(responses) != 1 or responses[0].account_id is not None
            or responses[0].data != {"result_ref": tasks[0].id}
            or responses[0].record_refs != (rows[0].id, tasks[0].id)):
        return Admission("hold")
    ends = uow.operations.find_by_first_ref(tasks[0].id, OperationType.END)
    if not ends:
        return Admission("pending", tasks[0].id)
    if len(ends) == 1 and ends[0].account_id is None and ends[0].record_refs == (tasks[0].id,) and ends[0].data == {"outcome": "SUCCESS", "result": {"verified": True}}:
        return Admission("verified", tasks[0].id)
    return Admission("hold", tasks[0].id)


def admit(factory, key):
    _key(key)

    def store(uow):
        previous = _existing(uow, key)
        if previous is not None:
            return previous
        writer = OperationWriter(uow.operations)
        req = writer.request(None, ACTION, {"change_key": key})
        task = writer.task(None, TASK, (req,), {"change_key": key})
        writer.response(req, {"result_ref": task}, (task,))
        return Admission("leader", task)

    # Unknown admission cannot dispatch. If committed, unclosed record holds.
    return run_transaction(factory, store, locks=[Lock.scope("structure-recovery:" + key)])


def finish(factory, key, task_id, *, verified, unknown=False):
    _key(key)

    def store(uow):
        previous = _existing(uow, key)
        if previous is None or previous.task_id != task_id or previous.status != "pending":
            return False
        if uow.operations.find_by_first_ref(task_id, OperationType.END):
            return False
        writer = OperationWriter(uow.operations)
        if verified is True and not unknown:
            writer.end(task_id, Outcome.SUCCESS, {"verified": True})
        else:
            writer.end(task_id, Outcome.UNKNOWN if unknown else Outcome.FAILED,
                       {"verified": False}, [{"code": "STRUCTURE_RECOVERY_UNCONFIRMED"}])
        return True

    return run_transaction(factory, store, locks=[Lock.scope("structure-recovery:" + key)])


def wait_for_resolution(factory, key, active, *, seconds=5.0):
    """Short read-only wait; cap fan-out waiting and never elect a new owner."""
    _key(key)
    until = monotonic() + min(5.0, max(0.0, seconds))
    interval = .2
    while active() and monotonic() < until:
        try:
            existing = run_read(factory, lambda uow: _existing(uow, key))
        except Exception:
            return Admission("hold")
        if existing is None or existing.status == "hold":
            return Admission("hold")
        if existing.status == "verified":
            return existing
        remaining = max(0.0, until - monotonic())
        # Short failed/verified markers retain a fast first observation.
        # Pending fan-out is bounded; reserve a final observation near deadline.
        sleep(remaining if remaining <= .05 else min(interval, remaining - .05))
        interval = min(.5, interval * 1.5)
    return Admission("hold")
