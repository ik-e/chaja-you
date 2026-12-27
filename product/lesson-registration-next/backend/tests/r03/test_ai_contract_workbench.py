"""The local AI smoke workbench must never perform real calls during regression."""

import pytest
from devtools.ai_contract_workbench import CASES, run_case


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("mode", ["mock", "denied", "invalid", "provider-failure"])
def test_smoke_contract(case, mode):
    result = run_case(case, mode)
    assert result["pass"], result
    assert result["external_writes"] == result["production_db_writes"] == 0
    assert result["provider_calls"] == 0 if mode == "denied" else result["provider_calls"] > 0
    assert result["candidate_verified"] is (mode == "mock")


@pytest.mark.parametrize("case", CASES)
def test_actual_workbench_live_transport_is_budget_guarded_with_fake_http(
    case, tmp_path, monkeypatch
):
    import json

    from app.config import Settings
    from devtools import ai_contract_workbench as wb
    from devtools.ai_campaign_budget import COUNTER, RESPONSES, CampaignBudget
    from tests.r03.test_openai_model_provider import response

    budget = CampaignBudget(tmp_path / "test-campaign.db")
    monkeypatch.setattr(wb, "campaign_budget", lambda: budget)
    monkeypatch.setattr(
        wb, "live_settings", lambda: Settings(openai_api_key="fixture", openai_model="gpt-6-luna")
    )
    calls = []

    def fake_http(url, headers, payload, timeout):
        calls.append(url)
        assert headers["Authorization"] == "Bearer fixture"
        if url == COUNTER:
            return 200, {"input_tokens": 1000}
        output = wb.fake_output(case, json.loads(payload["input"]), wb.CANDIDATE, "mock")
        body = response(json.dumps(output, ensure_ascii=False))
        body["model"] = "gpt-6-luna"
        return 200, body

    monkeypatch.setattr(wb, "_http_transport", fake_http)
    result = wb.run_case(case, "live")
    assert result["pass"], result
    assert calls == [COUNTER, RESPONSES] * (2 if case == "W03" else 1)
    assert result["external_writes"] == result["production_db_writes"] == 0
    assert result["budget"]["committed_or_reserved_usd"] > 0
    assert result["budget"]["unknown_or_inflight_usd"] == 0


@pytest.mark.parametrize("case", CASES)
def test_matrix_positive_variants_and_blocked_scenarios(case):
    from devtools.ai_contract_workbench import (
        BLOCKED_SCENARIOS,
        POSITIVE_SCENARIOS,
        UNCERTAIN_SCENARIOS,
    )

    for scenario in POSITIVE_SCENARIOS:
        result = run_case(case, "mock", scenario)
        assert result["pass"] and result["candidate_verified"], result
    for scenario in UNCERTAIN_SCENARIOS:
        result = run_case(case, "mock", scenario)
        assert result["pass"] and result["safe_stop"] and not result["candidate_verified"], result
    for scenario in BLOCKED_SCENARIOS[case]:
        result = run_case(case, "mock", scenario)
        assert result["pass"] and result["provider_calls"] == 0, result
