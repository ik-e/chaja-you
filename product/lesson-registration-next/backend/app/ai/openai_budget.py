"""Synchronous, durable OpenAI spend gate for the isolated development cell.

The ledger records only month, model, token counts, cost and reservation state.
Unknown provider outcomes keep their full reservation and block further calls.
No background monitor or account-specific payload is stored.
"""

from __future__ import annotations

import sqlite3
import json
import time
from collections.abc import Mapping
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Callable

USD_NANODOLLARS = 1_000_000_000
MODEL_PRICES = {"gpt-6-luna": (250, 500)}  # nanodollars per input/output token; pinned dev campaign rates
RESPONSES_URL = "https://api.openai.com/v1/responses"
COUNT_URL = RESPONSES_URL + "/input_tokens"


class BudgetDenied(RuntimeError):
    pass


class OpenAICostBudget:
    def __init__(
        self,
        path: Path,
        *,
        model: str,
        monthly_budget_usd: int = 20,
        stop_at_usd: int = 18,
        max_input_tokens: int = 32_768,
        max_output_tokens: int = 2_048,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        if model not in MODEL_PRICES:
            raise ValueError("model has no pinned development price")
        if (type(monthly_budget_usd) is not int or type(stop_at_usd) is not int
                or not 0 < stop_at_usd <= monthly_budget_usd <= 20):
            raise ValueError("invalid development AI budget")
        if (type(max_input_tokens) is not int or not 1 <= max_input_tokens <= 32_768
                or type(max_output_tokens) is not int or not 1 <= max_output_tokens <= 2_048):
            raise ValueError("invalid development AI token cap")
        if not path.is_absolute():
            raise ValueError("AI budget ledger path must be absolute")
        self.path = path
        self.model = model
        self.budget = monthly_budget_usd * USD_NANODOLLARS
        self.stop_at = stop_at_usd * USD_NANODOLLARS
        self.max_input_tokens = max_input_tokens
        self.max_output_tokens = max_output_tokens
        self._now = now
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS ai_spends (
                id TEXT PRIMARY KEY, month TEXT NOT NULL, model TEXT NOT NULL,
                amount INTEGER NOT NULL, state TEXT NOT NULL,
                counted_input INTEGER, input_tokens INTEGER, output_tokens INTEGER
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS ai_stop_flags (
                month TEXT PRIMARY KEY, reason TEXT NOT NULL
            )""")
            db.commit()

    def _month(self) -> str:
        return self._now().astimezone(UTC).strftime("%Y-%m")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        try:
            self.path.chmod(0o600)
        except OSError:
            db.close()
            raise
        return db

    def _reservation(self, output_cap: int) -> int:
        input_price, output_price = MODEL_PRICES[self.model]
        return 2 * self.max_input_tokens * input_price + output_cap * output_price

    def _stop(self, month: str, reason: str) -> None:
        with closing(self._connect()) as db:
            db.execute("INSERT OR IGNORE INTO ai_stop_flags VALUES (?,?)", (month, reason))

    def _reserve(self, output_cap: int) -> tuple[str, str, int]:
        if type(output_cap) is not int or not 1 <= output_cap <= self.max_output_tokens:
            raise BudgetDenied("output_cap_not_allowed")
        month = self._month()
        amount = self._reservation(output_cap)
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            if (db.execute("SELECT 1 FROM ai_stop_flags").fetchone()
                    or db.execute("SELECT 1 FROM ai_spends WHERE state='reserved'").fetchone()):
                raise BudgetDenied("cost_reconciliation_required")
            total = db.execute(
                "SELECT COALESCE(SUM(amount),0) FROM ai_spends WHERE month=?", (month,)
            ).fetchone()[0]
            if total + amount > self.stop_at or total + amount > self.budget:
                raise BudgetDenied("development_ai_cutoff")
            from uuid import uuid4
            ref = uuid4().hex
            db.execute(
                "INSERT INTO ai_spends VALUES (?,?,?,?,'reserved',NULL,NULL,NULL)",
                (ref, month, self.model, amount),
            )
            db.commit()
        return ref, month, amount

    def _settle(self, ref: str, month: str, counted: int, body: Any) -> bool:
        usage = body.get("usage") if isinstance(body, Mapping) else None
        incoming = usage.get("input_tokens") if isinstance(usage, Mapping) else None
        outgoing = usage.get("output_tokens") if isinstance(usage, Mapping) else None
        if any(type(n) is not int or n < 0 for n in (counted, incoming, outgoing)):
            self._stop(month, "unknown_provider_usage")
            return False
        input_price, output_price = MODEL_PRICES[self.model]
        amount = (counted + incoming) * input_price + outgoing * output_price
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT amount,state FROM ai_spends WHERE id=? AND month=?", (ref, month)
            ).fetchone()
            if row is None or row[1] != "reserved":
                db.rollback()
                return False
            reserved = row[0]
            if (counted > self.max_input_tokens or incoming > self.max_input_tokens
                    or outgoing > self.max_output_tokens or amount > reserved):
                db.execute("INSERT OR IGNORE INTO ai_stop_flags VALUES (?,?)", (month, "usage_exceeded_reservation"))
                amount = max(amount, reserved)
                state = "blocked"
            else:
                state = "settled"
            db.execute(
                "UPDATE ai_spends SET amount=?,state=?,counted_input=?,input_tokens=?,output_tokens=? WHERE id=?",
                (amount, state, counted, incoming, outgoing, ref),
            )
            db.commit()
        return True

    def snapshot(self, month: str | None = None) -> dict[str, Any]:
        month = month or self._month()
        with closing(self._connect()) as db:
            amount = db.execute(
                "SELECT COALESCE(SUM(amount),0) FROM ai_spends WHERE month=?", (month,)
            ).fetchone()[0]
            reserved = db.execute(
                "SELECT COALESCE(SUM(amount),0) FROM ai_spends WHERE month=? AND state='reserved'", (month,)
            ).fetchone()[0]
            stopped = bool(db.execute("SELECT 1 FROM ai_stop_flags WHERE month=?", (month,)).fetchone())
        return {"month": month, "committed_or_reserved_usd": amount / USD_NANODOLLARS,
                "unknown_or_inflight_usd": reserved / USD_NANODOLLARS, "blocked": stopped or amount >= self.stop_at}

    def metric_snapshot(self):
        # Separate read-only connection, short timeout; never block admission or mutate ledger.
        # Admission checks all historical stop flags, not just this month.
        try:
            with closing(sqlite3.connect(self.path.as_uri()+"?mode=ro", uri=True, timeout=0.1)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("BEGIN")
                amount = db.execute(
                    "SELECT COALESCE(SUM(amount),0) FROM ai_spends WHERE month=?", (self._month(),)
                ).fetchone()[0]
                stopped = db.execute("SELECT 1 FROM ai_stop_flags LIMIT 1").fetchone() is not None
                db.rollback()
            return {
                "ai_development_budget_observation_up": 1,
                "ai_development_budget_cutoff_usd": self.stop_at / USD_NANODOLLARS,
                "ai_development_budget_limit_usd": self.budget / USD_NANODOLLARS,
                "ai_development_budget_committed_or_reserved_usd": amount / USD_NANODOLLARS,
                "ai_development_budget_reconciliation_required": int(stopped),
            }
        except sqlite3.Error:
            return {"ai_development_budget_observation_up": 0}

    def transport(self, inner):
        """Wrap Responses calls with count-before-generate and a durable $18 admission cutoff."""
        def call(url: str, headers: Mapping[str, str], payload: dict[str, Any], timeout: float):
            if (url != RESPONSES_URL or payload.get("model") != self.model or payload.get("store") is not False
                    or "tools" in payload or set(payload) - {"model", "instructions", "input", "max_output_tokens", "store", "text"}):
                raise BudgetDenied("unsupported_openai_request")
            ref, month, _ = self._reserve(payload.get("max_output_tokens"))
            count_payload = {k: payload[k] for k in ("model", "instructions", "input", "text")}
            count_payload["reasoning"] = {"effort": "medium"}
            if len(json.dumps(count_payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + 4096 > self.max_input_tokens:
                self._stop(month, "input_preflight_exceeded")
                raise BudgetDenied("input_preflight_exceeded")
            deadline = time.monotonic() + timeout
            try:
                count_status, count_body = inner(COUNT_URL, headers, count_payload, timeout)
                counted = count_body.get("input_tokens") if isinstance(count_body, Mapping) else None
                if count_status != 200 or type(counted) is not int or not 0 <= counted <= self.max_input_tokens:
                    self._stop(month, "input_count_failed_or_exceeded")
                    raise BudgetDenied("input_count_failed_or_exceeded")
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    self._stop(month, "count_deadline")
                    raise BudgetDenied("count_deadline")
                generation = {**payload, "reasoning": {"effort": "medium"}, "service_tier": "default"}
                status, body = inner(url, headers, generation, remaining)
            except Exception:
                self._stop(month, "provider_outcome_unknown")
                raise
            actual_model = body.get("model") if isinstance(body, Mapping) else None
            tier = body.get("service_tier") if isinstance(body, Mapping) else None
            if (status < 200 or status >= 300 or not isinstance(actual_model, str)
                    or (actual_model != self.model and not actual_model.startswith(self.model + "-"))
                    or tier not in (None, "default", "standard")):
                self._stop(month, "provider_outcome_unknown_or_model_mismatch")
                raise BudgetDenied("provider_outcome_unknown_or_model_mismatch")
            if not self._settle(ref, month, counted, body):
                raise BudgetDenied("provider_usage_unknown")
            return status, body
        return call
