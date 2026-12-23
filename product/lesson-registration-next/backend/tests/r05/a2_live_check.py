"""Paid check of the A2 call with invented lessons: 13 calls at most. Not collected by pytest.

    uv run --locked python -m tests.r05.a2_live_check           # no network: shows what would be sent
    uv run --locked python -m tests.r05.a2_live_check --run     # real calls; key from OPENAI_API_KEY(_FILE)

It uses the product path (rules, ConversionEngine, AIRuntime, OpenAI adapter). Only the output format is changed in
memory for calls 2-13. The report has numbers and verdicts only: no key, prompt or answer.
"""

import json
import os
import sys
from dataclasses import replace
from datetime import UTC, datetime
from time import monotonic
from types import SimpleNamespace

from app.adapters.openai_model import _http_transport
from app.config import load_settings
from app.main import compose_model_provider
from tests.test_backend_candidate_conversion import _request, _seed

MODEL, MAX_INPUT, MAX_OUTPUT = "gpt-6-luna", 12_000, 2_000
RATES = (0.10, 0.50)  # USD per 1M input / output tokens, standard, 2026-12-23
STOP_USD = 0.05
FIELD, EXPECTED = "PROMPIE-P15-F01", "음악"
LINES = (
    "성인과 청소년에게 보컬을 가르치는 가상의 강사입니다.",
    "첫 시간에는 목소리와 호흡 상태를 확인하고 연습 계획을 함께 정합니다.",
    "발성, 음정, 리듬을 기초부터 다루고 녹음한 결과를 들으며 고칠 점을 정리합니다.",
    "수업은 1:1로 60분 동안 진행하고 온라인 수업도 가능합니다.",
    "축가를 준비하는 분은 곡 선정부터 도와드립니다.",
)


def description(length: int) -> str:
    text = " ".join(LINES) + " "
    return (text * (length // len(text) + 1))[:length]


def plan():
    yield "형식 확인(oneOf, 현재 코드)", 100, "oneOf"
    for length in (100, 1_000, 5_000, 10_000):
        for turn in (1, 2, 3):
            yield f"설명 {length:,}자 {turn}회차", length, "anyOf"


def call(length: int, shape: str, key: str, transport) -> dict:
    seen: dict = {}

    def watch(url, headers, payload, timeout):
        seen["bytes"] = len(json.dumps(payload, ensure_ascii=False).encode())
        status, body = transport(url, headers, payload, timeout)
        usage = body.get("usage", {}) if isinstance(body, dict) else {}
        seen.update(http=status, state=body.get("status") if isinstance(body, dict) else None,
                    input=usage.get("input_tokens"), output=usage.get("output_tokens"),
                    reasoning=(usage.get("output_tokens_details") or {}).get("reasoning_tokens"))
        return status, body

    services = SimpleNamespace(clock=lambda: datetime.now(UTC))
    compose_model_provider(services, load_settings({
        "OPENAI_API_KEY": key, "OPENAI_MODEL": MODEL,
        "A2_MAX_INPUT_TOKENS": str(MAX_INPUT), "A2_MAX_OUTPUT_TOKENS": str(MAX_OUTPUT)}))
    services.model_provider._transport = watch
    if shape == "anyOf":
        profiles = services.ai_runtime._profiles
        schema = json.loads(json.dumps(profiles["a2-v0"].output_schema).replace('"oneOf"', '"anyOf"'))
        profiles["a2-v0"] = replace(profiles["a2-v0"], output_schema=schema)
    lesson = {"keywords": ["보컬", "발성", "취미"], "title": "가상 보컬 1:1 레슨", "description": description(length)}
    started = monotonic()
    result = services.converter.convert(_request(_seed("prompie"), latest={"lesson": lesson, "profile": {}}))
    item = next(i for i in result.items if i["field_id"] == FIELD)
    seen.update(seconds=round(monotonic() - started, 1), result=item["status"],
                correct=item["status"] == "NEEDS_CONFIRM" and item["value"] == EXPECTED)
    return seen


def pretend(url, headers, payload, timeout):
    """Stands in for OpenAI: refuses oneOf, otherwise answers correctly. Its token numbers mean nothing."""
    if '"oneOf"' in json.dumps(payload["text"]):
        return 400, None
    task = json.loads(payload["input"])["tasks"][0]["task_id"]
    text = json.dumps({"results": [{"task_id": task, "selected_label": EXPECTED, "evidence_quote": "보컬"}]})
    return 200, {"status": "completed", "usage": {"input_tokens": 0, "output_tokens": 0},
                 "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}]}


def main(arguments: list[str]) -> int:
    live = arguments == ["--run"]
    key = "dry-run"
    if live:
        key = load_settings({**os.environ, "OPENAI_MODEL": MODEL}).openai_api_key
        if key is None:
            print("OPENAI_API_KEY 또는 OPENAI_API_KEY_FILE이 필요합니다.")
            return 2
    spent, rows = 0.0, []
    for number, (name, length, shape) in enumerate(plan(), 1):
        row = {"no": number, "name": name, "format": shape,
               **call(length, shape, key, _http_transport if live else pretend)}
        spent += ((row.get("input") or 0) * RATES[0] + (row.get("output") or 0) * RATES[1]) / 1_000_000
        rows.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
        if row.get("http") != 200 and not (number == 1 and row.get("http") == 400):
            print("중단: 예상하지 못한 응답")
            break
        if spent >= STOP_USD:
            print("중단: 비용 한도")
            break
    print(json.dumps({"live": live, "calls": len(rows), "estimated_usd": round(spent, 5)}))
    return 0 if len(rows) == 13 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
