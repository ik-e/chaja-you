"""Durable spend reservation for the isolated synthetic AI test campaign.

Limits use integer nanodollars. Count and generation share one reservation;
unknown usage never releases it. This is not a production billing system.
"""

import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from uuid import uuid4

USD = 1_000_000_000
CAMPAIGN_CAP = 20 * USD
HARD_LOCAL_CAP = 18 * USD
INITIAL_CAP = 6 * USD
INPUT_CAP = 20_000
OUTPUT_CAP = 4_000
# 12-hour cache-write rates as conservative upper estimates, no discounts.
# Values per token in nanodollars: input, output, max generation calls.
PRICES = {"gpt-6-luna": (250, 500, 180), "gpt-6.1-terra": (2500, 5000, 60)}
RESPONSES = "https://api.openai.com/v1/responses"
COUNTER = RESPONSES + "/input_tokens"


class BudgetDenied(Exception):
    pass


class CampaignBudget:
    def __init__(self, path: Path, *, limit: int = INITIAL_CAP):
        if type(limit) is not int or not 0 < limit <= HARD_LOCAL_CAP:
            raise ValueError("invalid local campaign limit")
        self.path = path
        self.limit = limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS spends (
                id TEXT PRIMARY KEY, model TEXT NOT NULL, reserved INTEGER NOT NULL,
                amount INTEGER NOT NULL, state TEXT NOT NULL,
                input_tokens INTEGER, output_tokens INTEGER
            )""")
            db.execute(
                "CREATE TABLE IF NOT EXISTS stop_flag (id INTEGER PRIMARY KEY CHECK(id=1), reason TEXT NOT NULL)"
            )
            db.commit()

    def _connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def snapshot(self):
        with closing(self._connect()) as db:
            total, unknown = db.execute(
                "SELECT COALESCE(SUM(amount),0), COALESCE(SUM(CASE WHEN state='reserved' THEN amount ELSE 0 END),0) FROM spends"
            ).fetchone()
            calls = dict(db.execute("SELECT model,COUNT(*) FROM spends GROUP BY model").fetchall())
            stopped = bool(db.execute("SELECT 1 FROM stop_flag").fetchone())
        return {
            "campaign_cap_usd": CAMPAIGN_CAP / USD,
            "local_hard_cap_usd": HARD_LOCAL_CAP / USD,
            "active_limit_usd": self.limit / USD,
            "committed_or_reserved_usd": total / USD,
            "unknown_or_inflight_usd": unknown / USD,
            "generation_reservations": calls,
            "blocked": stopped or total >= self.limit,
        }

    def reserve(self, model, output_cap):
        if model not in PRICES or type(output_cap) is not int or not 0 < output_cap <= OUTPUT_CAP:
            raise BudgetDenied("model_or_output_cap_not_allowed")
        input_price, output_price, max_calls = PRICES[model]
        # Count preflight is reserved conservatively as if billed at the same
        # input price, even when vendor bills no generation on that endpoint.
        reserve = 2 * INPUT_CAP * input_price + output_cap * output_price
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM stop_flag").fetchone():
                raise BudgetDenied("cost_reconciliation_required")
            total = db.execute("SELECT COALESCE(SUM(amount),0) FROM spends").fetchone()[0]
            count = db.execute("SELECT COUNT(*) FROM spends WHERE model=?", (model,)).fetchone()[0]
            if total + reserve > self.limit or count >= max_calls:
                raise BudgetDenied("campaign_budget_or_call_limit")
            invocation = uuid4().hex
            db.execute(
                "INSERT INTO spends VALUES (?,?,?,?,?,NULL,NULL)",
                (invocation, model, reserve, reserve, "reserved"),
            )
            db.commit()
        return invocation

    def stop(self, reason):
        with closing(self._connect()) as db:
            db.execute("INSERT OR IGNORE INTO stop_flag VALUES (1,?)", (reason,))
            db.commit()

    def settle(self, invocation, counted, usage, *, output_cap):
        # Unknown usage includes incomplete/missing response; keep reservation.
        if type(counted) is not int or counted < 0 or not isinstance(usage, dict):
            return False
        i, o = usage.get("input_tokens"), usage.get("output_tokens")
        if type(i) is not int or type(o) is not int or i < 0 or o < 0:
            return False
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT model,reserved,state FROM spends WHERE id=?", (invocation,)
            ).fetchone()
            if not row or row[2] != "reserved":
                return False
            model, reserved, _ = row
            ip, op, _ = PRICES[model]
            amount = (counted + i) * ip + o * op
            if counted > INPUT_CAP or i > INPUT_CAP or o > output_cap or amount > reserved:
                # Never make another call after evidence that pricing or the
                # input/output contract exceeded the reservation assumptions.
                db.execute(
                    "INSERT OR IGNORE INTO stop_flag VALUES (1,'reservation_underestimated')"
                )
                amount = max(amount, reserved)
            db.execute(
                "UPDATE spends SET amount=?,state='settled_upper',input_tokens=?,output_tokens=? WHERE id=?",
                (amount, i, o, invocation),
            )
            db.commit()
        return True

    def request(self, transport, url, headers, payload, timeout, record):
        """Reserve before any network transmission; count then generate at most once."""
        if url != RESPONSES or payload.get("store") is not False or "tools" in payload:
            raise BudgetDenied("unsupported_request")
        if set(payload) - {"model", "instructions", "input", "max_output_tokens", "store", "text"}:
            raise BudgetDenied("unexpected_request_parameter")
        model, output = payload.get("model"), payload.get("max_output_tokens")
        # A local byte check limits the counting request too. 4K is a conservative
        # framing allowance; the actual provider count gates generation.
        count_payload = {k: payload[k] for k in ("model", "instructions", "input", "text")}
        count_payload["reasoning"] = {"effort": "medium"}
        if len(json.dumps(count_payload, ensure_ascii=False).encode("utf-8")) + 4096 > INPUT_CAP:
            raise BudgetDenied("request_size_limit")
        invocation = self.reserve(model, output)
        record["budget_reservation_id"] = invocation
        deadline = time.monotonic() + timeout
        code, count = transport(COUNTER, headers, count_payload, timeout)
        record["count_http_status"] = code
        counted = count.get("input_tokens") if isinstance(count, dict) else None
        record["counted_input_tokens"] = counted
        if type(counted) is int and counted > INPUT_CAP:
            self.stop("observed_count_exceeds_reservation")
        if code != 200 or type(counted) is not int or not 0 <= counted <= INPUT_CAP:
            raise BudgetDenied("input_count_failed_or_exceeded")
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise BudgetDenied("count_deadline")
        generation = {**payload, "reasoning": {"effort": "medium"}, "service_tier": "default"}
        code, body = transport(url, headers, generation, remaining)
        record["http_status"] = code
        if code == 200 and isinstance(body, dict):
            actual_model = body.get("model")
            record["response_model"] = actual_model
            tier = body.get("service_tier")
            if (
                not isinstance(actual_model, str)
                or (actual_model != model and not actual_model.startswith(model + "-"))
            ) or tier not in (None, "default", "standard"):
                self.stop("provider_model_or_tier_mismatch")
                raise BudgetDenied("provider_model_or_tier_mismatch")
            self.settle(invocation, counted, body.get("usage"), output_cap=output)
        return code, body
