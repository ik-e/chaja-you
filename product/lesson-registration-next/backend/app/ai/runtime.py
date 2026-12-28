"""AI runtime common call boundary (AI-RUNTIME-GUARDRAILS-V01, AI-RUNTIME-CONTRACTS-V01).

G01 caller/agent/profile allowlist · G02 domain prerequisite · G03 minimised, credential-free, schema-valid input ·
G04 atomic admission and token reservation (no waiting) · G05 provider call with no tools, bounded output and the
remaining deadline, no retries · G06 reject late, malformed, out-of-schema or sensitive output · G07 candidate only ·
G08 release admission on termination; unknown usage keeps its reservation until reconciled.
Logs carry invocation id, agent, status, duration and known usage only — never prompts, payloads or outputs.
"""
import json
import logging
import re
import threading
from time import monotonic
from app.observability.service_metrics import METRICS
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from jsonschema import Draft202012Validator

from app.ports.model_provider import ModelProvider, ModelRequest, ModelStatus
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url

logger = logging.getLogger(__name__)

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
    """Conservative UTF-8 byte bound for the serialized application-controlled input."""
    return len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


_SECRET_TEXT = re.compile(
    r"(?i)\b(?:access[_-]?token|refresh[_-]?token|id[_-]?token|token|password|passwd|cookie|api[_-]?key|secret)\s*[:=]\s*[^\s,;]{4,}|"
    r"\bauthorization\s*:\s*bearer\s+[^\s,;]{4,}|\bBearer\s+[A-Za-z0-9._-]{12,}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}|"
    r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"
)
_EMBEDDED_URL = re.compile(r"https?://[^\s<>\"']+")



_DIRECT_IDENTIFIER = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.-]+|"
    r"(?<![A-Za-z0-9])(?:\+82[ .-]?10|01[016789])[ .-]?\d{3,4}[ .-]?\d{4}(?![A-Za-z0-9])|"
    r"(?<![A-Za-z0-9])\d{6}[- ]?[1-8]\d{6}(?![A-Za-z0-9])"
)


def contains_direct_identifier(text: str) -> bool:
    """Detect high-risk common free-text identifiers; not a general PII classifier."""
    return bool(_DIRECT_IDENTIFIER.search(text))

def _secret_text_present(data: Any) -> bool:
    if isinstance(data, dict):
        return any(_secret_text_present(v) for v in data.values())
    if isinstance(data, list):
        return any(_secret_text_present(v) for v in data)
    if isinstance(data, str):
        return bool(_SECRET_TEXT.search(data)) or contains_direct_identifier(data) or any(
            not is_safe_business_url(url) for url in _EMBEDDED_URL.findall(data))
    return False


def _measured_tokens(value: Any) -> int | None:
    """Only an explicit non-negative integer is measured usage; zero is valid."""
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


class AIRuntime:
    def __init__(self, provider: ModelProvider, profiles: dict[str, AgentProfile], clock: Callable[[], datetime], *,
                 global_limit: int = 4, per_account_limit: int = 1, token_pool: int = 100_000,
                 transfer_authorized: Callable[[Invocation], bool] | None = None):
        self._provider = provider
        # D-08: domain admission or browser retention consent is not model-transfer consent.
        # Until the trusted current-consent reader is wired, external provider calls fail closed.
        self._transfer_authorized = transfer_authorized
        self._profiles = profiles
        self._clock = clock
        self._global_limit = global_limit
        self._per_account_limit = per_account_limit
        self._token_pool = token_pool
        self._lock = threading.Lock()
        self._in_flight = 0
        self._per_account: dict[int | None, int] = {}
        self._reserved = 0
        self.retained: dict[str, int] = {}
        self._seen_until: dict[str, datetime] = {}
        self._in_flight_ids: set[str] = set()
        self._validators: dict[tuple[str, str], Draft202012Validator] = {}

    # ---------- admission (G04/G08) ----------
    def _admit(self, account_id: int | None, tokens: int, invocation_id: str | None = None,
               deadline: datetime | None = None) -> str:
        with self._lock:
            now = self._clock()
            self._seen_until = {key: until for key, until in self._seen_until.items() if until > now}
            if invocation_id is not None and (invocation_id in self._seen_until or invocation_id in self._in_flight_ids
                                              or invocation_id in self.retained):
                return "duplicate_invocation"
            if (self._in_flight >= self._global_limit or self._per_account.get(account_id, 0) >= self._per_account_limit
                    or self._reserved + tokens > self._token_pool or len(self._seen_until) >= 100_000):
                return "no_capacity"
            self._in_flight += 1
            self._per_account[account_id] = self._per_account.get(account_id, 0) + 1
            self._reserved += tokens
            if invocation_id is not None:
                self._seen_until[invocation_id] = deadline
                self._in_flight_ids.add(invocation_id)
            return "admitted"

    def _release(self, account_id: int | None, tokens: int, invocation_id: str, usage_known: bool) -> None:
        with self._lock:
            self._in_flight -= 1
            self._per_account[account_id] -= 1
            if self._per_account[account_id] == 0:
                self._per_account.pop(account_id)
            self._in_flight_ids.discard(invocation_id)
            if usage_known:
                self._reserved -= tokens
            else:
                self.retained[invocation_id] = tokens

    def reconcile(self, invocation_id: str, used_tokens: int) -> None:
        """Settle a retained reservation once actual total usage is known (G08)."""
        measured = _measured_tokens(used_tokens)
        if measured is None:
            raise ValueError("used_tokens must be a non-negative integer")
        with self._lock:
            tokens = self.retained.pop(invocation_id, None)
            if tokens is None:
                return
            self._reserved -= tokens
        # The pool bounds in-flight/unknown reservations, not cumulative spend.
        # Report actual reconciliation once, without prompts or provider content.
        METRICS.count("ai_reconciled_reports_total")
        METRICS.count("ai_reconciled_tokens_total", value=measured)
        logger.info("ai usage reconciled id=%s total_tokens=%d", invocation_id, measured)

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
            return not _secret_text_present(data)
        except UnsafePayload:
            return False

    # ---------- entry ----------
    def metric_snapshot(self):
        with self._lock:
            return {"ai_inflight": self._in_flight, "ai_capacity": self._global_limit,
                    "ai_reserved_tokens": self._reserved, "ai_reservation_capacity_tokens": self._token_pool,
                    "ai_retained_reservations": len(self.retained), "ai_cost_pricing_configured": 0}

    def invoke(self, inv: Invocation) -> InvocationResult:
        started = self._clock()
        metric_started = monotonic()
        result = self._invoke(inv)
        # Profile label is derived only from the approved runtime agent, not caller-controlled profile_ref.
        key = inv.profile_ref if inv.profile_ref in {"ma-v1", "w03-recovery-v1"} and inv.profile_ref in self._profiles else "unrecognized"
        labels = (("model_profile", key), ("outcome", result.status))
        METRICS.count("ai_calls_total", labels)
        METRICS.duration("ai_duration_seconds", labels, monotonic() - metric_started)

        duration = (self._clock() - started).total_seconds()
        logger.info("ai invocation id=%s agent=%s status=%s duration=%.3f input=%s output=%s",
                    inv.invocation_id, inv.agent, result.status, duration, result.usage_input, result.usage_output)
        return result

    def _invoke(self, inv: Invocation) -> InvocationResult:
        dispatched = False

        def done(status: str, reason: str | None = None, **kw: Any) -> InvocationResult:
            if dispatched:
                profile_label = inv.profile_ref if inv.profile_ref in {"ma-v1", "w03-recovery-v1"} else "unrecognized"
                tags = (("model_profile", profile_label),)
                METRICS.count("ai_provider_calls_total", (*tags, ("outcome", status)))
                for name, direction in (("usage_input", "input"), ("usage_output", "output")):
                    value = kw.get(name)
                    token_tags = (*tags, ("direction", direction))
                    METRICS.count("ai_usage_reports_total", (*token_tags, ("coverage", "known" if value is not None else "unknown")))
                    if value is not None:
                        METRICS.count("ai_tokens_total", token_tags, value)
                # No configured model price schedule exists: never report guessed prices.
                METRICS.count("ai_cost_reports_total", (*tags, ("coverage", "unknown")))
            return InvocationResult(inv.invocation_id, status, reason_code=reason, **kw)

        profile = self._profiles.get(inv.profile_ref)
        if profile is None or profile.agent != inv.agent or inv.caller not in profile.callers:      # G01
            return done("policy_denied", "caller_not_allowed")
        if not inv.prerequisite_ok:                                                                    # G02
            return done("policy_denied", "prerequisite_missing")
        def transfer_is_allowed():
            try:
                return self._transfer_authorized is not None and self._transfer_authorized(inv) is True
            except Exception:
                return False
        if not transfer_is_allowed():
            return done("policy_denied", "transfer_not_authorized")
        if (not self._safe(inv.payload) or not self._valid(inv.profile_ref, "in", profile.input_schema, inv.payload)
                or _estimate_tokens({"input": inv.payload, "instructions": profile.instructions,
                                     "output_schema": profile.output_schema}) > profile.max_input_tokens):                          # G03
            return done("policy_denied", "input_rejected")
        reservation = profile.max_input_tokens + profile.max_output_tokens
        remaining = (inv.deadline - self._clock()).total_seconds()
        if remaining <= 0:
            return done("timeout", "deadline_elapsed")
        admission = self._admit(inv.account_id, reservation, inv.invocation_id, inv.deadline)        # G04
        if admission != "admitted":
            return done("policy_denied" if admission == "duplicate_invocation" else "capacity_exceeded", admission)

        usage_known = False
        try:
            # Recheck the trusted current consent immediately at the dispatch boundary.
            if not transfer_is_allowed():
                usage_known = True  # zero provider calls, reservation can be released
                return done("policy_denied", "transfer_not_authorized")
            remaining = (inv.deadline - self._clock()).total_seconds()
            if remaining <= 0:
                usage_known = True
                return done("timeout", "deadline_elapsed")
            try:                                                                                       # G05
                dispatched = True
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
