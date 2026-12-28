from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

import pytest

from app.ai.openai_budget import (
    COUNT_URL,
    MODEL_PRICES,
    RESPONSES_URL,
    BudgetDenied,
    OpenAICostBudget,
    USD_NANODOLLARS,
)


def payload(output=2048):
    return {"model": "gpt-6-luna", "instructions": "synthetic", "input": "private fixture text",
            "max_output_tokens": output, "store": False,
            "text": {"format": {"type": "json_schema", "name": "safe", "strict": True,
                                "schema": {"type": "object", "properties": {}, "additionalProperties": False}}}}


def budget(tmp_path, **kwargs):
    return OpenAICostBudget(tmp_path / "isolated-ai" / "spend.sqlite3", **kwargs)


def test_reserved_request_counts_then_generates_and_never_persists_prompt(tmp_path):
    ledger = budget(tmp_path, model="gpt-6-luna")
    calls = []

    def inner(url, headers, body, timeout):
        calls.append((url, dict(headers), body, timeout))
        if url == COUNT_URL:
            return 200, {"input_tokens": 1000}
        return 200, {"status": "completed", "model": "gpt-6-luna", "service_tier": "default",
                     "usage": {"input_tokens": 1100, "output_tokens": 120}, "output": []}

    status, _ = ledger.transport(inner)(RESPONSES_URL, {"Authorization": "Bearer secret"}, payload(), 10)
    assert status == 200
    assert [call[0] for call in calls] == [COUNT_URL, RESPONSES_URL]
    assert calls[1][2]["service_tier"] == "default"
    prices = MODEL_PRICES["gpt-6-luna"]
    assert ledger.snapshot()["committed_or_reserved_usd"] == (1000 + 1100) * prices[0] / USD_NANODOLLARS + 120 * prices[1] / USD_NANODOLLARS
    assert ledger.snapshot()["unknown_or_inflight_usd"] == 0
    assert "private fixture text" not in ledger.path.read_bytes().decode("latin-1")
    assert "secret" not in ledger.path.read_bytes().decode("latin-1")
    if __import__("os").name != "nt":
        assert ledger.path.stat().st_mode & 0o777 == 0o600


def test_admission_stops_at_18_before_transport(tmp_path):
    ledger = budget(tmp_path, model="gpt-6-luna")
    ref, month, reserve = ledger._reserve(2048)
    with sqlite3.connect(ledger.path) as db:
        db.execute(
            "UPDATE ai_spends SET amount=?,state='settled',counted_input=1,input_tokens=1,output_tokens=1 WHERE id=?",
            (18 * USD_NANODOLLARS, ref),
        )
    called = []
    with pytest.raises(BudgetDenied, match="development_ai_cutoff"):
        ledger.transport(lambda *args: called.append(args))(RESPONSES_URL, {}, payload(), 10)
    assert called == []
    assert ledger.snapshot(month)["blocked"]


def test_unknown_or_unpriced_provider_result_keeps_reservation_and_blocks_month(tmp_path):
    ledger = budget(tmp_path, model="gpt-6-luna")

    def transport(url, headers, body, timeout):
        if url == COUNT_URL:
            return 200, {"input_tokens": 200}
        raise TimeoutError

    with pytest.raises(TimeoutError):
        ledger.transport(transport)(RESPONSES_URL, {}, payload(), 10)
    snapshot = ledger.snapshot()
    assert snapshot["blocked"] and snapshot["unknown_or_inflight_usd"] > 0
    with pytest.raises(BudgetDenied, match="cost_reconciliation_required"):
        ledger.transport(transport)(RESPONSES_URL, {}, payload(), 10)


def test_budget_parameters_are_locked_and_month_rollover_is_separate(tmp_path):
    january = budget(tmp_path, model="gpt-6-luna", now=lambda: datetime(2027, 1, 1, tzinfo=UTC))
    january._reserve(2048)
    february = budget(tmp_path, model="gpt-6-luna", now=lambda: datetime(2027, 2, 1, tzinfo=UTC))
    assert january.snapshot()["month"] == "2027-01"
    assert february.snapshot()["month"] == "2027-02"
    with pytest.raises(ValueError):
        budget(tmp_path, model="other")
    with pytest.raises(ValueError):
        budget(tmp_path, model="gpt-6-luna", monthly_budget_usd=21)


def test_unknown_reservation_blocks_calls_after_month_rollover(tmp_path):
    january = budget(tmp_path, model="gpt-6-luna", now=lambda: datetime(2027, 1, 31, 23, 59, tzinfo=UTC))
    january._reserve(2048)
    february = budget(tmp_path, model="gpt-6-luna", now=lambda: datetime(2027, 2, 1, 0, 1, tzinfo=UTC))
    with pytest.raises(BudgetDenied, match="cost_reconciliation_required"):
        february._reserve(2048)
