"""Explicitly authorized live-model service fixture; never run from default pytest.

Actual model gets only synthetic observations. The service/Worker/browser/DB are
isolated test fixtures and never contact or change any real external platform.
"""

import argparse
import json
import tempfile
import time
from copy import deepcopy
from pathlib import Path

import pytest
from app.adapters.openai_model import OpenAIResponsesProvider, _http_transport
from app.ports.model_provider import ModelResult, ModelStatus
from tests.r03.test_reference_revision_flow import (
    base_seed,
    test_verified_reference_change_live_service_without_restart,
)
from tests.r05.test_recovery_worker_session import (
    test_w03_api_second_claim_model_worker_and_independent_readback,
)

from devtools.ai_campaign_budget import BudgetDenied
from devtools.ai_contract_workbench import campaign_budget, live_settings


class RecordedProvider:
    def __init__(self, config, budget, max_calls):
        self.budget = budget
        self.max_calls = max_calls
        self.records = []
        self.provider = OpenAIResponsesProvider(
            config.openai_api_key, config.openai_model, transport=self.transport
        )

    def transport(self, url, headers, payload, timeout):
        record = self.records[-1]
        try:
            return self.budget.request(_http_transport, url, headers, payload, timeout, record)
        except BudgetDenied as exc:
            record["budget_denial"] = str(exc)
            return 429, None

    def generate(self, request):
        if len(self.records) >= self.max_calls:
            return ModelResult(ModelStatus.UNAVAILABLE)
        record = {"input": deepcopy(request.input), "agent": request.agent}
        self.records.append(record)
        started = time.monotonic()
        result = self.provider.generate(request)
        record.update(
            status=result.status.value,
            output=result.output if result.status is ModelStatus.OK else None,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            elapsed_seconds=round(time.monotonic() - started, 3),
        )
        return result


def run_service(case):
    budget = campaign_budget()
    config = live_settings()
    provider = RecordedProvider(config, budget, 1 if case.startswith("MA") else 3)
    started = time.monotonic()
    error = None
    with (
        tempfile.TemporaryDirectory(prefix="chaja-live-synthetic-") as temp,
        pytest.MonkeyPatch.context() as mp,
    ):
        try:
            if case.startswith("MA"):
                test_verified_reference_change_live_service_without_restart(
                    base_seed.__wrapped__(),
                    mp,
                    True,
                    case == "MA-locator",
                    provider_override=provider,
                )
            else:
                mode = {"W03-confirmed": "native_confirmed", "W03-lost-reply": "native_lost_reply"}[
                    case
                ]
                test_w03_api_second_claim_model_worker_and_independent_readback(
                    Path(temp), mp, mode, provider_override=provider
                )
        except AssertionError as exc:
            # The fixture contains only synthetic data; report exact case result.
            error = str(exc)[:1000] or "fixture assertion failed"
    return {
        "case": case,
        "pass": error is None,
        "error": error,
        "provider_calls": len(provider.records),
        "records": provider.records,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "budget": budget.snapshot(),
        "real_external_writes": 0,
        "production_db_writes": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "case", choices=["MA-constraint", "MA-locator", "W03-confirmed", "W03-lost-reply"]
    )
    parser.add_argument("--confirm-live", action="store_true")
    args = parser.parse_args()
    if not args.confirm_live:
        parser.error("Explicit confirmation required; paid model call with synthetic fixture.")
    result = run_service(args.case)
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result["pass"] else 1)
