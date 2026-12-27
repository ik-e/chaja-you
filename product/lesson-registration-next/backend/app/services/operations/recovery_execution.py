"""Compose admitted W03 recovery against the private isolated Worker.

A configured model alone does not enable an actual retry. A native platform
adapter must stage an independently fenced proof; the API commits attempt 2,
then this function checks the durable claim and current consent on every call.
"""

from dataclasses import replace
from uuid import uuid4

from app.ai.work_recovery import execute_recovery_attempt
from app.ports.external import AttemptEvidence, EffectState, WriteFailureStage
from app.ports.types import OperationType
from app.services.identity.ai_consent import transfer_allowed
from app.services.operations.digest import canonical_digest
from app.services.operations.retry import command_digest, valid_recorded_proof
from app.services.reference.service import group_platforms
from app.services.transaction import run_read


def compose_recovery_execution(services, settings):
    worker = services.browser_worker_client
    runtime = services.ai_runtime
    policy = settings.ai_transfer_policy_version
    if (
        not services.browser_isolated
        or worker is None
        or runtime is None
        or not policy
        or "w03-recovery-v1" not in runtime._profiles
    ):
        return

    def live(command):
        lease = services.live_work.current(
            command.account_id, command.work_record_id, services.clock()
        )
        return lease if lease is not None and not lease.cancelled.is_set() else None

    def recovery_allowed(command):
        if live(command) is None:
            return False
        try:
            return run_read(
                services.uow_factory,
                lambda u: transfer_allowed(u.accounts.get(command.account_id), policy),
            )
        except Exception:
            return False

    def proof(command, attempt, reference):
        if not recovery_allowed(command):
            return None
        return worker.recovery_proof(command, attempt, reference)

    worker.recovery_admission_allowed = recovery_allowed

    def admitted(command, reference):
        def read(u):
            if not transfer_allowed(u.accounts.get(command.account_id), policy):
                return None
            claim = u.operations.get(command.claim_record_id)
            if (
                claim is None
                or claim.account_id != command.account_id
                or claim.type is not OperationType.TASK
                or claim.action != f"{command.purpose.value}_EXTERNAL"
                or claim.data.get("attempt_no") != 2
                or len(claim.record_refs) != 5
                or claim.record_refs[0] != command.work_record_id
                or u.operations.find_by_first_ref(claim.id, OperationType.END)
            ):
                return None
            work, goal_id, prep, first_id, end_id = claim.record_refs
            if u.operations.find_by_first_ref(
                work, OperationType.END
            ) or u.operations.find_by_first_ref(goal_id, OperationType.END):
                return None
            first = u.operations.get(first_id)
            end = u.operations.get(end_id)
            goal = u.operations.get(goal_id)
            if (
                first is None
                or end is None
                or goal is None
                or first.account_id != command.account_id
                or goal.account_id != command.account_id
            ):
                return None
            stored = end.data.get("result", {}).get("no_effect_proof")
            if not valid_recorded_proof(stored, first_id) or stored.get(
                "command_digest"
            ) != command_digest(replace(command, claim_record_id=first_id)):
                return None
            pin = goal.data.get("reference_row_id")
            current = next(
                (
                    g.current
                    for g in group_platforms(u.platforms.list_all())
                    if g.anchor_id == command.target.platform_id
                ),
                None,
            )
            lesson = u.lessons.get(command.target.lesson_id, command.account_id)
            if (
                current is None
                or current.id != pin
                or current.reference != reference
                or reference.get("version") != command.reference_version
                or lesson is None
                or lesson.version != claim.data.get("lesson_version")
            ):
                return None
            return (first_id, goal_id, pin)

        if live(command) is None:
            return None
        try:
            return run_read(services.uow_factory, read)
        except Exception:
            return None

    def second(command, reference):
        basis = admitted(command, reference)
        if basis is None:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="precondition_failed",
                failure_stage=WriteFailureStage.BROWSER_CREATION,
            )
        first_id, goal_id, pin = basis
        invocation = "recovery:" + uuid4().hex

        def active():
            return admitted(command, reference) == basis

        try:
            broker = worker.promote_recovery(command, first_id, invocation, active, services.clock)
            lease = live(command)
            if lease is None:
                raise ValueError("expired work")
            broker.deadline = min(broker.deadline, lease.deadline)
            base = {
                "work_ref": f"work:{command.work_record_id}",
                "goal_ref": f"goal:{goal_id}",
                "operation": command.purpose.value,
                "target_ref": "target:"
                + canonical_digest([command.target.platform_id, str(command.target.lesson_id)])[
                    :24
                ],
                "error": {
                    "reason_code": "structure_changed",
                    "phase": "input_element_check",
                    "effect_state": "not_reached",
                },
                "reference": {
                    "row_ref": f"reference:{pin}",
                    "version": command.reference_version,
                    "digest": canonical_digest(reference),
                },
            }
            return execute_recovery_attempt(
                command,
                runtime,
                broker,
                base,
                min(16, broker.max_calls + 1),
                lambda cmd, *_: worker.finish_recovery(cmd, invocation),
                native_execute=(lambda cmd: worker.native_recovery(cmd, invocation))
                if getattr(broker, "native_continuation", False)
                else None,
            )
        except Exception:
            return AttemptEvidence(
                EffectState.UNKNOWN,
                command.claim_record_id,
                reason_code="response_lost",
                failure_stage=WriteFailureStage.UNKNOWN,
            )

    services.write_retry_proof = proof
    services.write_retry_executor = second
