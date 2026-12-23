"""AI runtime common call boundary (AI-RUNTIME-GUARDRAILS-V01, AI-RUNTIME-CONTRACTS-V01).

G01 caller/agent/profile allowlist · G02 domain prerequisite · G03 minimised, credential-free, schema-valid input ·
G04 atomic admission and token reservation (no waiting) · G05 provider call with no tools, bounded output and the
remaining deadline, no retries · G06 reject late, malformed, out-of-schema or sensitive output · G07 candidate only ·
G08 release admission on termination; unknown usage keeps its reservation until it is measured or, 10 minutes later,
estimated once at the reserved maximum. A later measured value corrects an estimate once.
Logs carry invocation id, agent, status, duration and known usage only — never prompts, payloads or outputs.
"""
import json
import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from jsonschema import Draft202012Validator

from app.ports.model_provider import ModelProvider, ModelRequest, ModelStatus
from app.services.operations.safety import UnsafePayload, assert_safe_payload

logger = logging.getLogger(__name__)
UNKNOWN_USAGE_HOLD = timedelta(minutes=10)

_STATUS_MAP = {ModelStatus.REFUSED: "policy_denied", ModelStatus.TIMEOUT: "timeout",
               ModelStatus.UNAVAILABLE: "provider_failure", ModelStatus.INVALID_OUTPUT: "invalid_output"}


@dataclass(frozen=True)
class AgentProfile:
    agent: str                      # MA | A2 | S04
    callers: frozenset[str]         # trusted runtime identities allowed to invoke
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    instructions: str
    max_input_tokens: int
    max_output_tokens: int


@dataclass(frozen=True)
class Invocation:
    invocation_id: str
    caller: str                     # set by trusted code, never taken from a payload
    agent: str
    profile_ref: str
    account_id: int | None
    payload: dict[str, Any]
    deadline: datetime
    prerequisite_ok: bool           # G02: the domain caller proved its prerequisite and scope
    correlation: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class InvocationResult:
    invocation_id: str
    status: str                     # ok | capacity_exceeded | timeout | provider_failure | invalid_output | policy_denied | unknown
    result: dict[str, Any] | None = None
    usage_input: int | None = None  # None = unknown (distinct from zero)
    usage_output: int | None = None
    reason_code: str | None = None


def _estimate_tokens(payload: dict[str, Any]) -> int:
    """Conservative upper bound: one token per character of the canonical JSON."""
    return len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))


def _measured_tokens(value: Any) -> int | None:
    """Only an explicit non-negative integer is measured usage; zero is valid."""
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


class AIRuntime:
    def __init__(self, provider: ModelProvider, profiles: dict[str, AgentProfile], clock: Callable[[], datetime], *,
                 global_limit: int = 4, per_account_limit: int = 1, token_pool: int = 100_000,
                 on_estimated: Callable[[], object] | None = None):
        self._provider = provider
        self._profiles = profiles
        self._clock = clock
        self._global_limit = global_limit
        self._per_account_limit = per_account_limit
        self._token_pool = token_pool
        self._on_estimated = on_estimated
        self._lock = threading.Lock()
        self._in_flight = 0
        self._per_account: dict[int | None, int] = {}
        self._reserved = 0
        # In memory only: a restart forgets both. Every key is a unique invocation id.
        self.retained: dict[str, int] = {}  # usage unknown, still reserved
        self._retained_at: dict[str, datetime] = {}
        self.estimated: dict[str, int] = {}  # settled at the reserved maximum, not measured
        self._validators: dict[tuple[str, str], Draft202012Validator] = {}

    # ---------- admission (G04/G08) ----------
    def _admit(self, account_id: int | None, tokens: int) -> bool:
        with self._lock:
            if self._in_flight >= self._global_limit:
                return False
            if self._per_account.get(account_id, 0) >= self._per_account_limit:
                return False
            if self._reserved + tokens > self._token_pool:
                return False
            self._in_flight += 1
            self._per_account[account_id] = self._per_account.get(account_id, 0) + 1
            self._reserved += tokens
            return True

    def _release(self, account_id: int | None, tokens: int, invocation_id: str, usage_known: bool) -> None:
        with self._lock:
            self._in_flight -= 1
            self._per_account[account_id] -= 1
            if usage_known:
                self._reserved -= tokens
            else:
                self.retained[invocation_id] = tokens
                self._retained_at[invocation_id] = self._clock()

    def reconcile(self, invocation_id: str, used_tokens: int) -> None:
        """Record actual total usage once: settle a retained reservation, or correct an earlier estimate (G08)."""
        measured = _measured_tokens(used_tokens)
        if measured is None:
            raise ValueError("used_tokens must be a non-negative integer")
        with self._lock:
            tokens = self.retained.pop(invocation_id, None)
            estimate = None
            if tokens is not None:
                del self._retained_at[invocation_id]
                self._reserved -= tokens
            else:
                estimate = self.estimated.pop(invocation_id, None)  # its reservation is already released
                if estimate is None:
                    return
        if estimate is not None:
            logger.info("ai usage corrected id=%s total_tokens=%d estimated_tokens=%d difference=%d",
                        invocation_id, measured, estimate, measured - estimate)
            return
        # The pool bounds in-flight/unknown reservations, not cumulative spend.
        # Report actual reconciliation once, without prompts or provider content.
        logger.info("ai usage reconciled id=%s total_tokens=%d", invocation_id, measured)

    def _estimate_overdue(self) -> None:
        """Settle usage that stayed unknown for the hold time at its reserved maximum, with one alert per sweep."""
        with self._lock:
            now = self._clock()
            overdue = {key: self.retained.pop(key) for key, since in self._retained_at.items()
                       if now - since >= UNKNOWN_USAGE_HOLD}
            for key in overdue:
                del self._retained_at[key]
            total = sum(overdue.values())
            self._reserved -= total
            self.estimated.update(overdue)
        if not overdue:
            return
        logger.warning("ai usage estimated count=%d total_tokens=%d", len(overdue), total)
        if self._on_estimated is not None:
            try:
                self._on_estimated()
            except Exception as exc:
                logger.warning("ai usage alert failed: %s", type(exc).__name__)

    # ---------- validation ----------
    def _valid(self, profile_ref: str, kind: str, schema: dict[str, Any], instance: Any) -> bool:
        key = (profile_ref, kind)
        if key not in self._validators:
            self._validators[key] = Draft202012Validator(schema)
        return self._validators[key].is_valid(instance)

    @staticmethod
    def _safe(data: Any) -> bool:
        try:
            assert_safe_payload(data)
            return True
        except UnsafePayload:
            return False

    # ---------- entry ----------
    def invoke(self, inv: Invocation) -> InvocationResult:
        started = self._clock()
        result = self._invoke(inv)
        duration = (self._clock() - started).total_seconds()
        logger.info("ai invocation id=%s agent=%s status=%s duration=%.3f input=%s output=%s",
                    inv.invocation_id, inv.agent, result.status, duration, result.usage_input, result.usage_output)
        return result

    def _invoke(self, inv: Invocation) -> InvocationResult:
        def done(status: str, reason: str | None = None, **kw: Any) -> InvocationResult:
            return InvocationResult(inv.invocation_id, status, reason_code=reason, **kw)

        profile = self._profiles.get(inv.profile_ref)
        if profile is None or profile.agent != inv.agent or inv.caller not in profile.callers:      # G01
            return done("policy_denied", "caller_not_allowed")
        if not inv.prerequisite_ok:                                                                    # G02
            return done("policy_denied", "prerequisite_missing")
        if (not self._safe(inv.payload) or not self._valid(inv.profile_ref, "in", profile.input_schema, inv.payload)
                or _estimate_tokens(inv.payload) > profile.max_input_tokens):                          # G03
            return done("policy_denied", "input_rejected")
        reservation = profile.max_input_tokens + profile.max_output_tokens
        self._estimate_overdue()
        remaining = (inv.deadline - self._clock()).total_seconds()
        if remaining <= 0:
            return done("timeout", "deadline_elapsed")
        if not self._admit(inv.account_id, reservation):                                             # G04
            return done("capacity_exceeded", "no_capacity")

        usage_known = False
        try:
            try:                                                                                       # G05
                model = self._provider.generate(ModelRequest(
                    agent=inv.agent, instructions=profile.instructions, input=inv.payload,
                    output_schema=profile.output_schema, max_output_tokens=profile.max_output_tokens,
                    timeout_seconds=remaining))
            except TimeoutError:
                return done("timeout", "provider_timeout")
            except ConnectionError:
                return done("provider_failure", "provider_unreachable")
            except Exception:
                return done("unknown", "provider_response_lost")
            usage_input = _measured_tokens(model.input_tokens)
            usage_output = _measured_tokens(model.output_tokens)
            usage_known = usage_input is not None and usage_output is not None
            usage = {"usage_input": usage_input, "usage_output": usage_output}
            if self._clock() > inv.deadline:                                                           # G06
                return done("timeout", "late_response", **usage)
            if model.status is not ModelStatus.OK:
                return done(_STATUS_MAP.get(model.status, "unknown"), model.status.value, **usage)
            if model.output is None or not self._valid(inv.profile_ref, "out", profile.output_schema, model.output):
                return done("invalid_output", "schema_invalid", **usage)
            if not self._safe(model.output):
                return done("policy_denied", "sensitive_output", **usage)
            return done("ok", None, result=model.output, **usage)                                     # G07
        finally:
            self._release(inv.account_id, reservation, inv.invocation_id, usage_known)                # G08
