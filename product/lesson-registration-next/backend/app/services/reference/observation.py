"""S01 decision path; observer and semantic assessment are exclusively trusted code.

Passive structural inspection alone is PARTIAL and must never supply a complete
assessment. Automatic scheduling remains separate from this callable service.
"""

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Callable

from app.ai.reference_mapping import propose_mapping, save_verified_mapping
from app.ai.runtime import AIRuntime
from app.services.errors import Conflict, MutationUnknown, ServiceError, Unprocessable
from app.services.reference.change import Observation, ReferenceChangeService
from app.services.reference.rebinding import LocatorRebinding, validate_rebindings
from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class Assessment:
    coverage: str  # complete | partial | unknown | failed
    resolution: str  # resolved | unresolved | rejected
    normalized: Observation | None = None
    ma_payload: dict | None = None


@dataclass(frozen=True)
class ReferenceRunResult:
    status: str  # NO_CHANGE | CHANGED | PARTIAL | UNKNOWN | FAILED | HOLD
    saved: ReferenceSnapshot | None = None
    evidence_refs: tuple[str, ...] = ()
    rebindings: tuple[LocatorRebinding, ...] = ()


def run_reference_observation(
    base: ReferenceSnapshot,
    observe: Callable[[ReferenceSnapshot], Assessment],
    change_service: ReferenceChangeService,
    *,
    runtime: AIRuntime | None = None,
    invocation_id: str,
    account_id: int | None,
    deadline: datetime,
    verify_mapping: Callable | None = None,
    normalize_mapping: Callable | None = None,
):
    try:
        assessment = observe(base)
    except Exception:
        return ReferenceRunResult("FAILED")
    if not isinstance(assessment, Assessment):
        return ReferenceRunResult("HOLD")
    if assessment.coverage != "complete":
        return ReferenceRunResult(
            {"partial": "PARTIAL", "unknown": "UNKNOWN", "failed": "FAILED"}.get(
                assessment.coverage, "HOLD"
            )
        )
    if assessment.resolution == "resolved" and assessment.normalized is not None:
        result = change_service.compare(base, assessment.normalized)
        if result.status == "CHANGED":
            try:
                return ReferenceRunResult(
                    "CHANGED", change_service.save(base, assessment.normalized),
                    tuple(dict.fromkeys(ref for refs in assessment.normalized.evidence.values() for ref in refs)),
                    assessment.normalized.rebindings,
                )
            except MutationUnknown:
                return ReferenceRunResult("UNKNOWN")
            except (Conflict, Unprocessable):
                return ReferenceRunResult("HOLD")
            except ServiceError:
                return ReferenceRunResult("FAILED")
        return ReferenceRunResult(result.status)
    if (
        assessment.resolution != "unresolved"
        or runtime is None
        or not isinstance(assessment.ma_payload, dict)
        or verify_mapping is None
        or normalize_mapping is None
    ):
        return ReferenceRunResult("HOLD")
    # Enforce exact basis before spending any tokens, not just at P4.
    if assessment.ma_payload.get("reference") != {
        "row_ref": f"reference:{base.row_id}",
        "version": base.version,
        "digest": base.digest,
    }:
        return ReferenceRunResult("HOLD")
    proposal = propose_mapping(
        runtime,
        invocation_id=invocation_id,
        account_id=account_id,
        deadline=deadline,
        payload=assessment.ma_payload,
        code_unresolved=True,
        verify=verify_mapping,
    )
    if proposal.status != "verified_candidate":
        return ReferenceRunResult("HOLD")
    normalized = None
    def normalize_with_evidence(b, candidate):
        nonlocal normalized
        normalized = normalize_mapping(b, candidate)
        return normalized
    try:
        saved = save_verified_mapping(proposal, base, change_service, normalize_with_evidence)
    except MutationUnknown:
        return ReferenceRunResult("UNKNOWN")
    except (Conflict, Unprocessable):
        return ReferenceRunResult("HOLD")
    except ServiceError:
        return ReferenceRunResult("FAILED")
    return (ReferenceRunResult("CHANGED", saved,
            tuple(dict.fromkeys((*proposal.candidate["evidence_ids"], *(ref for refs in normalized.evidence.values() for ref in refs)))),
            normalized.rebindings)
            if saved is not None and proposal.candidate is not None and isinstance(normalized, Observation) else ReferenceRunResult("HOLD"))


def run_s01(
    services,
    run_id: str,
    trigger: str,
    bases: tuple[ReferenceSnapshot, ...],
    observe_scope: Callable,
):
    """Durably admit a configured S01 run once, then record each scope and representative END.

    Overlap or an unclosed earlier run holds; do not repeat an unknown run. The
    scheduler or explicit internal trigger owns the configured scope inventory.
    Calls to the browser/model occur outside DB transactions.
    """
    import re

    from app.ports.types import OperationType
    from app.services.operations.digest import canonical_digest
    from app.services.operations.outcomes import Outcome, aggregate
    from app.services.operations.writer import OperationWriter
    from app.services.transaction import Lock, run_transaction

    if (
        not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", run_id)
        or trigger not in {"schedule", "incident", "manual"}
        or not bases
        or len({b.platform_id for b in bases}) != len(bases)
        or any(
            b.digest != canonical_digest(b.reference) or b.version != b.reference.get("version")
            for b in bases
        )
    ):
        raise ValueError("invalid Reference run inventory")
    inventory = [
        {
            "platform_id": b.platform_id,
            "scope": "reference_pages",
            "base_row_id": b.row_id,
            "base_version": b.version,
            "base_digest": b.digest,
        }
        for b in bases
    ]
    data = {"run_id": run_id, "trigger": trigger, "scope_inventory": inventory}
    locks = [Lock.scope("reference-run")]
    created = None

    def restore(uow):
        if created is None:
            return False  # duplicate/overlap was a no-op, never re-dispatch
        rows = uow.operations.find_requests(None, "S01", {"run_id": run_id})
        if len(rows) != 1 or rows[0].data != data:
            return None
        req = rows[0]
        tasks = uow.operations.find_by_first_ref(req.id, OperationType.TASK, "REFERENCE_RUN")
        if len(tasks) != 1:
            return None
        scopes = uow.operations.find_by_first_ref(
            tasks[0].id, OperationType.TASK, "OBSERVE_REFERENCE"
        )
        if len(scopes) != len(inventory) or [s.data.get("scope") for s in scopes] != inventory:
            return None
        restored = (req.id, tasks[0].id, tuple(s.id for s in scopes))
        return restored if restored == created else None

    def admit(uow):
        nonlocal created
        requests = uow.operations.find_requests(None, "S01", {})
        if any(r.data.get("run_id") == run_id for r in requests):
            return None
        for request in requests:
            runs = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "REFERENCE_RUN")
            if len(runs) != 1 or not uow.operations.find_by_first_ref(
                runs[0].id, OperationType.END
            ):
                return None
        writer = OperationWriter(uow.operations)
        req = writer.request(None, "S01", data)
        run = writer.task(None, "REFERENCE_RUN", (req,), data)
        scopes = tuple(
            writer.task(None, "OBSERVE_REFERENCE", (run, req), {"run_id": run_id, "scope": item})
            for item in inventory
        )
        writer.response(req, {"result": {"accepted": True}, "result_ref": run}, (run,))
        created = (req, run, scopes)
        return created

    admitted = run_transaction(services.uow_factory, admit, locks=locks, reconcile=restore)
    if not admitted:
        return {"status": "held"}
    req, run, scope_ids = admitted
    findings = []
    for base in bases:
        try:
            result = observe_scope(base)
            if not isinstance(result, ReferenceRunResult):
                raise ValueError("invalid scope result")
        except Exception:
            result = ReferenceRunResult("UNKNOWN")
        findings.append(result)

    def persist(uow):
        writer = OperationWriter(uow.operations)
        ends = []
        outcomes = []
        for scope, base, result in zip(scope_ids, bases, findings, strict=True):
            status = (
                result.status
                if result.status in {"CHANGED", "NO_CHANGE", "PARTIAL", "FAILED", "UNKNOWN", "HOLD"}
                else "UNKNOWN"
            )
            if status == "CHANGED" and (
                result.saved is None
                or result.saved.platform_id != base.platform_id
                or result.saved.version != base.version + 1
                or result.saved.digest != canonical_digest(result.saved.reference)
            ):
                status = "UNKNOWN"
            outcome = (
                Outcome.SUCCESS
                if status in {"CHANGED", "NO_CHANGE"}
                else Outcome.FAILED
                if status == "FAILED"
                else Outcome.UNKNOWN
            )
            refs = [
                r
                for r in result.evidence_refs
                if isinstance(r, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", r)
            ][:256]
            payload = {
                "coverage": "complete"
                if status in {"CHANGED", "NO_CHANGE"}
                else "partial"
                if status == "PARTIAL"
                else "unknown",
                "result_code": status,
                "evidence_refs": refs,
            }
            if status == "CHANGED" and result.saved is not None:
                payload.update(
                    new_row_id=result.saved.row_id,
                    new_version=result.saved.version,
                    new_digest=result.saved.digest,
                )
                if result.rebindings and validate_rebindings(base.reference, result.saved.reference, result.rebindings) and all(set(pair.evidence_refs) <= set(refs) for pair in result.rebindings):
                    payload["rebindings"] = [{**asdict(pair), "evidence_refs": list(pair.evidence_refs)} for pair in result.rebindings]

            errors = (
                None
                if outcome is Outcome.SUCCESS
                else [
                    {
                        "code": "REFERENCE_" + status,
                        "message": "Reference scope not fully confirmed",
                    }
                ]
            )
            ends.append(writer.end(scope, outcome, payload, errors))
            outcomes.append(outcome)
        overall = aggregate(outcomes)
        writer.end(
            run,
            overall,
            {"scope_end_refs": ends, "result_code": overall.value},
            None
            if overall is Outcome.SUCCESS
            else [
                {
                    "code": "REFERENCE_RUN_UNCONFIRMED",
                    "message": "Reference run not fully confirmed",
                }
            ],
            tuple(ends),
        )
        return {"status": overall.value, "run_id": run_id, "request_id": req, "run_record_id": run}

    def reconcile(uow):
        ended = uow.operations.find_by_first_ref(run, OperationType.END)
        if len(ended) != 1:
            return None
        return {
            "status": ended[0].data["outcome"],
            "run_id": run_id,
            "request_id": req,
            "run_record_id": run,
        }

    return run_transaction(services.uow_factory, persist, locks=locks, reconcile=reconcile)


def inspect_public_scope(services, base: ReferenceSnapshot):
    """Only partial structural facts; never creates a new Reference generation."""
    if services.reference_inspection is None:
        return ReferenceRunResult("HOLD")
    value = services.reference_inspection(base)
    refs = tuple(fact["evidence_ref"] for page in value["pages"] for fact in page["items"])
    return ReferenceRunResult("PARTIAL", evidence_refs=refs)
