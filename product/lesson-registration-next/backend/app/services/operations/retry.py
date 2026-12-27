"""Bounded second-attempt policy. Only trusted code, never model output, verifies no-effect evidence."""
from dataclasses import dataclass
import re

from app.ports.external import AttemptEvidence, EffectState, WriteCommand, WriteFailureStage
from app.services.operations.digest import canonical_digest


@dataclass(frozen=True)
class NoEffectProof:
    """Independent exact-target readback plus an authoritative, unopened effect gate.

    Both digests must cover the same complete target/scope; an equal partial
    observation alone is insufficient. This value is produced by the trusted
    recovery adapter, not by the model or a client request.
    """
    claim_record_id: int
    command_digest: str
    before_digest: str
    after_digest: str
    scope_complete: bool
    effect_gate_never_opened: bool
    effect_dispatches: int


def command_digest(command: WriteCommand) -> str:
    return canonical_digest({
        "claim": command.claim_record_id, "work": command.work_record_id, "owner": command.account_id,
        "platform": command.target.platform_id, "lesson": str(command.target.lesson_id),
        "url": getattr(command.target, "url", None), "purpose": command.purpose.value,
        "reference_version": command.reference_version, "inputs": list(command.inputs),
        "materials": list(command.materials), "expected_effects": list(command.expected_effects),
    })


def retry_candidate(command: WriteCommand, attempt: AttemptEvidence) -> bool:
    return (isinstance(attempt, AttemptEvidence) and attempt.claim_record_id == command.claim_record_id
            and attempt.effect is EffectState.NOT_REACHED and not attempt.effects
            and attempt.reason_code == "structure_changed"
            and attempt.failure_stage is WriteFailureStage.INPUT_ELEMENT_CHECK)


def valid_proof(command: WriteCommand, attempt: AttemptEvidence, proof: NoEffectProof | None) -> bool:
    if not retry_candidate(command, attempt) or not isinstance(proof, NoEffectProof):
        return False
    return (proof.claim_record_id == command.claim_record_id
            and proof.command_digest == command_digest(command)
            and proof.scope_complete is True and proof.effect_gate_never_opened is True
            and type(proof.effect_dispatches) is int and proof.effect_dispatches == 0
            and isinstance(proof.before_digest, str) and re.fullmatch(r"[a-f0-9]{64}", proof.before_digest) is not None
            and proof.before_digest == proof.after_digest)


def valid_recorded_proof(proof: object, first_claim_id: int) -> bool:
    """Validate stored proof shape (the trusted in-flight gate verifies command and attempt)."""
    if not isinstance(proof, dict):
        return False
    expected = set(NoEffectProof.__dataclass_fields__)
    return (set(proof) == expected and type(proof["claim_record_id"]) is int
            and proof["claim_record_id"] == first_claim_id
            and proof["scope_complete"] is True and proof["effect_gate_never_opened"] is True
            and type(proof["effect_dispatches"]) is int and proof["effect_dispatches"] == 0
            and all(isinstance(proof[k], str) and re.fullmatch(r"[a-f0-9]{64}", proof[k]) is not None
                    for k in ("command_digest", "before_digest", "after_digest"))
            and proof["before_digest"] == proof["after_digest"])
