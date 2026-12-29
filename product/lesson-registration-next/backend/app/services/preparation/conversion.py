"""D2 conversion boundary (R04 v0.8 §12.3 A2 independent I/O contract, MODULE-INTERFACES D2).

The W01 orchestrator calls a Converter once per (lesson x platform) for CREATE/UPDATE. The result mirrors the
§12.3 output bundle so the engine (TASK-076 step 8b: rules blob, code executors, AI executor with guardrails)
can be swapped in without changing W01. Until conversion rules are adopted against V12 and the pinned
Reference, the default converter fails closed with CONV_RULES_MISSING (§12.3 E06).
Items may carry an optional `applied_value` (verified comparable applied value) used only for Change.before.
"""
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable
from uuid import UUID

from app.ports.types import Purpose

Json = dict[str, Any]


@dataclass(frozen=True)
class ConversionRequest:
    account_id: int
    lesson_id: UUID
    purpose: Purpose
    latest: Json
    materials: list[Json]
    snapshot: Any                 # ReferenceSnapshot (pinned generation row/version/digest)
    support: Any                  # SupportFacts for the same generation and purpose
    target_url: str | None = None  # UPDATE: exact applied URL
    applied: Json | None = None    # UPDATE: the single applied entry of the platform group
    supplement: Json = field(default_factory=dict)  # Explicit W01-only values; not part of lesson latest
    observed_fields: Json | None = None  # Independently confirmed W02 detail fields for this exact applied target


@dataclass(frozen=True)
class FormConversionInput:
    """Business inputs are latest and platform_id; resolved evidence is context, not a work operation."""
    latest: Json
    platform_id: int
    snapshot: Any
    materials: list[Json] = field(default_factory=list)
    profile_only: bool = False  # internal diagnostic scope; not a business input
    supplement: Json = field(default_factory=dict)
    # Server-derived observed values for an unchanged, exact linked Prompie UPDATE.
    preserved_form: Json = field(default_factory=dict)


@dataclass(frozen=True)
class ConversionResult:
    run_status: str                       # COMPLETED | NEEDS_USER | STALE | FAILED
    readiness: str | None                 # PREVIEW_ONLY | NOT_READY | READY_FOR_APPROVAL | None
    items: list[Json]
    unresolved: list[Json]
    pins: Json | None
    resolved_target_url: str | None = None
    target_candidates: list[str] = field(default_factory=list)
    reference_signals: list[Json] = field(default_factory=list)
    use_failure_feedback: list[Json] = field(default_factory=list)
    error: Json | None = None


@runtime_checkable
class Converter(Protocol):
    def convert(self, request: ConversionRequest) -> ConversionResult: ...


class RulesMissingConverter:
    """Fail closed until the conversion engine and adopted rules exist."""

    def convert(self, request: ConversionRequest) -> ConversionResult:
        return ConversionResult(run_status="FAILED", readiness=None, items=[], unresolved=[], pins=None,
                                error={"code": "CONV_RULES_MISSING", "retryable": False})
