from concurrent.futures import ThreadPoolExecutor

import pytest
from devtools.ai_campaign_budget import (
    COUNTER,
    INPUT_CAP,
    PRICES,
    RESPONSES,
    BudgetDenied,
    CampaignBudget,
)

MODEL = "gpt-6-luna"
MAX_OUT = 1500
RESERVE = 2 * INPUT_CAP * PRICES[MODEL][0] + MAX_OUT * PRICES[MODEL][1]


def payload():
    return {
        "model": MODEL,
        "instructions": "synthetic",
        "input": "fixture",
        "store": False,
        "max_output_tokens": MAX_OUT,
        "text": {
            "format": {
                "type": "json_schema",
                "name": "fixture",
                "strict": True,
                "schema": {"type": "object", "properties": {}, "additionalProperties": False},
            }
        },
    }


def test_budget_boundary_concurrency_and_restart(tmp_path):
    path = tmp_path / "campaign.sqlite"
    CampaignBudget(path, limit=RESERVE)

    def admit(_):
        try:
            return CampaignBudget(path, limit=RESERVE).reserve(MODEL, MAX_OUT)
        except BudgetDenied:
            return None

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(admit, range(8)))
    assert sum(v is not None for v in results) == 1
    reopened = CampaignBudget(path, limit=RESERVE)
    assert reopened.snapshot()["blocked"]
    assert reopened.snapshot()["unknown_or_inflight_usd"] == RESERVE / 1_000_000_000
    with pytest.raises(BudgetDenied):
        reopened.reserve(MODEL, MAX_OUT)


def test_count_and_generation_settle_no_double_charge(tmp_path):
    b = CampaignBudget(tmp_path / "db", limit=RESERVE)
    calls = []

    def transport(url, headers, body, timeout):
        calls.append((url, body))
        if url == COUNTER:
            assert body["model"] == MODEL and body["text"] == payload()["text"]
            return 200, {"input_tokens": 1000}
        assert body["reasoning"] == {"effort": "medium"} and body["service_tier"] == "default"
        return 200, {
            "usage": {"input_tokens": 1000, "output_tokens": 100},
            "status": "completed",
            "model": MODEL,
        }

    record = {}
    assert b.request(transport, RESPONSES, {}, payload(), 10, record)[0] == 200
    assert [x[0] for x in calls] == [COUNTER, RESPONSES]
    assert b.snapshot()["committed_or_reserved_usd"] == (2000 * 250 + 100 * 500) / 1_000_000_000
    assert b.snapshot()["unknown_or_inflight_usd"] == 0
    assert not b.settle(
        record["budget_reservation_id"],
        1000,
        {"input_tokens": 1, "output_tokens": 1},
        output_cap=MAX_OUT,
    )


@pytest.mark.parametrize("count", [None, INPUT_CAP + 1, True, -1])
def test_bad_count_stops_before_generation_preserves_reservation(tmp_path, count):
    b = CampaignBudget(tmp_path / "db", limit=RESERVE * 2)
    calls = []

    def transport(url, headers, body, timeout):
        calls.append(url)
        return 200, {"input_tokens": count}

    with pytest.raises(BudgetDenied):
        b.request(transport, RESPONSES, {}, payload(), 5, {})
    assert calls == [COUNTER]
    assert b.snapshot()["unknown_or_inflight_usd"] == RESERVE / 1_000_000_000
    if count == INPUT_CAP + 1:
        assert b.snapshot()["blocked"]


def test_unknown_response_usage_and_invalid_model_keep_budget_safe(tmp_path):
    b = CampaignBudget(tmp_path / "db", limit=RESERVE)
    calls = []

    def transport(url, headers, body, timeout):
        calls.append(url)
        return (
            (200, {"input_tokens": 100})
            if url == COUNTER
            else (200, {"status": "incomplete", "model": MODEL})
        )

    with pytest.raises(BudgetDenied):
        b.request(transport, RESPONSES, {}, dict(payload(), model="unknown"), 5, {})
    assert not calls
    b.request(transport, RESPONSES, {}, payload(), 5, {})
    assert b.snapshot()["blocked"]
    assert b.snapshot()["unknown_or_inflight_usd"] == RESERVE / 1_000_000_000
    with pytest.raises(BudgetDenied):
        b.request(transport, RESPONSES, {}, payload(), 5, {})
    assert calls == [COUNTER, RESPONSES]


def test_usage_above_reserve_stops_future_calls(tmp_path):
    b = CampaignBudget(tmp_path / "db", limit=RESERVE * 3)
    ref = b.reserve(MODEL, MAX_OUT)
    assert b.settle(
        ref, 100, {"input_tokens": INPUT_CAP + 1, "output_tokens": MAX_OUT}, output_cap=MAX_OUT
    )
    assert b.snapshot()["blocked"]
    with pytest.raises(BudgetDenied):
        b.reserve(MODEL, MAX_OUT)


@pytest.mark.parametrize("model,tier", [("other-model", "default"), (MODEL, "fast")])
def test_mismatched_provider_model_or_tier_stops_and_retains_reservation(tmp_path, model, tier):
    b = CampaignBudget(tmp_path / "db", limit=RESERVE * 2)

    def transport(url, headers, body, timeout):
        if url == COUNTER:
            return 200, {"input_tokens": 1000}
        return 200, {
            "model": model,
            "service_tier": tier,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }

    with pytest.raises(BudgetDenied):
        b.request(transport, RESPONSES, {}, payload(), 5, {})
    assert b.snapshot()["blocked"]
    assert b.snapshot()["unknown_or_inflight_usd"] == RESERVE / 1_000_000_000
