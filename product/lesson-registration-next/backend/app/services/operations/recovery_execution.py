"""Compose admitted W03 recovery against the private isolated Worker.

A configured model alone does not enable an actual retry. A native platform
adapter must stage an independently fenced proof; the API commits attempt 2,
then this function checks the durable claim and current consent on every call.
"""

from dataclasses import replace
from uuid import uuid4

from app.ai.work_recovery import execute_recovery_attempt
from app.observability.service_metrics import METRICS
from app.ports.external import AttemptEvidence, EffectState, WriteFailureStage
from app.ports.types import OperationType
from app.services.identity.ai_consent import transfer_allowed
from app.services.external import verify_effect
from app.services.operations.digest import canonical_digest
from app.services.operations.retry import command_digest, valid_recorded_proof
from app.services.operations import structure_recovery
from app.services.reference.service import group_platforms
from app.services.transaction import run_read


def _bind_verified_native(broker):
    if (not broker.is_active() or broker.scope.actions != {"native-save": "form"}
            or broker.scope.observation_scopes != {"form": frozenset({"save-control"})}
            or broker.scope.fields or broker.scope.pages != frozenset({"form"})):
        return False
    observation = broker.handle({
        "tool_call_id": "shared-observe",
        "tool_name": "observe",
        "arguments": {"page_ref": "form", "scope_ref": "save-control"},
    })
    if observation.get("execution_status") != "completed" or broker.unknown:
        return False
    elements = list(broker.observations.values())
    if len(elements) != 1:
        return False
    element = elements[0]
    if element.page_ref != "form" or not element.visible or element.role != "button":
        return False
    binding = broker.handle({
        "tool_call_id": "shared-binding",
        "tool_name": "propose_runtime_binding",
        "arguments": {"semantic_ref": "native-save", "observed_element_ref": element.element_ref,
                      "evidence_refs": [element.evidence_ref]},
    })
    return (binding.get("execution_status") == "completed" and not broker.unknown
            and not broker.partial_effect and broker.is_active()
            and bool(binding.get("bounded_projection", {}).get("runtime_binding_ref")))


def _singleflight_native(factory, key, command, broker, lead, hold, execute):
    def unknown():
        return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id,
            reason_code="response_lost", failure_stage=WriteFailureStage.UNKNOWN)

    def signal(event):
        METRICS.count("structure_recovery_events_total", (("event", event),))

    try:
        admission = structure_recovery.admit(factory, key)
    except Exception:
        signal("admission_error")
        return hold()
    signal({"leader": "leader", "pending": "follower_wait", "verified": "verified_reuse",
            "hold": "admission_hold"}.get(admission.status, "admission_error"))
    if admission.status == "pending":
        # Bounded read-only wait. Preserve a margin for independent own-worker
        # readback. Never elect a replacement after timeout or owner failure.
        remaining = 5.0
        if hasattr(broker, "deadline") and hasattr(broker, "clock"):
            remaining = min(remaining, max(0.0, (broker.deadline - broker.clock()).total_seconds() - 1))
        admission = structure_recovery.wait_for_resolution(factory, key, broker.is_active, seconds=remaining)
        signal("follower_verified" if admission.status == "verified" else "follower_hold")
    if admission.status == "hold":
        return hold()
    if admission.status == "verified":
        if _bind_verified_native(broker):
            signal("reuse_own_binding_verified")
            return execute()
        signal("reuse_own_binding_unknown" if broker.unknown else "reuse_own_binding_hold")
        return unknown() if broker.unknown else hold()
    try:
        evidence = lead()
        effect = verify_effect(command, evidence)
    except Exception:
        evidence, effect = unknown(), EffectState.UNKNOWN
    try:
        committed = structure_recovery.finish(factory, key, admission.task_id,
            verified=effect is EffectState.CONFIRMED, unknown=effect is EffectState.UNKNOWN)
        signal(("leader_verified" if effect is EffectState.CONFIRMED else
                "leader_unknown" if effect is EffectState.UNKNOWN else "leader_unconfirmed")
               if committed else "leader_record_unclosed")
    except Exception:
        # Unclosed admitted record blocks repeat generation; do not retry commit.
        signal("leader_record_unclosed")
    return evidence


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
            native = getattr(broker, "native_continuation", False)
            if not native:
                # Existing non-native fixture/tool-only path has no generic
                # native save identity. Production registers native continuations.
                return execute_recovery_attempt(
                    command, runtime, broker, base, min(16, broker.max_calls + 1),
                    lambda cmd, *_: worker.finish_recovery(cmd, invocation),
                )
            key = structure_recovery.change_key(
                command.target.platform_id, pin, command.reference_version,
                canonical_digest(reference), command.purpose.value,
                getattr(broker, "generic_recovery_digest", None),
            )
            if key is None:
                # Ambiguous identity: never start an independent paid recovery.
                return worker.finish_recovery(command, invocation)
            return _singleflight_native(
                services.uow_factory, key, command, broker,
                lambda: execute_recovery_attempt(
                    command, runtime, broker, base, min(16, broker.max_calls + 1),
                    lambda cmd, *_: worker.finish_recovery(cmd, invocation),
                    native_execute=lambda cmd: worker.native_recovery(cmd, invocation),
                ),
                lambda: worker.finish_recovery(command, invocation),
                lambda: worker.native_recovery(command, invocation),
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
