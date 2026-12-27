import json
from datetime import UTC, datetime

import pytest

from app.adapters.openai_model import OpenAIResponsesProvider
from app.ai.runtime import AIRuntime, AgentProfile, Invocation
from app.ports.model_provider import ModelRequest, ModelStatus


SCHEMA = {
    "type": "object",
    "properties": {"results": {"type": "array", "items": {"type": "string"}}},
    "required": ["results"],
    "additionalProperties": False,
}


def request(timeout=8.0):
    return ModelRequest("MA", "Return the required JSON only.", {"lesson": "piano"}, SCHEMA, 120, timeout)


def response(text, *, status="completed", usage=None):
    return {
        "status": status,
        "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}],
        "usage": usage or {"input_tokens": 19, "output_tokens": 7},
    }


def test_openai_responses_adapter_sends_strict_json_request_and_maps_usage():
    seen = {}

    def transport(url, headers, payload, timeout):
        seen.update(url=url, headers=headers, payload=payload, timeout=timeout)
        return 200, response('{"results":["ok"]}')

    provider = OpenAIResponsesProvider("secret", "model-under-test", transport=transport)
    result = provider.generate(request())

    assert result.status is ModelStatus.OK
    assert result.output == {"results": ["ok"]}
    assert (result.input_tokens, result.output_tokens) == (19, 7)
    assert seen["url"] == "https://api.openai.com/v1/responses"
    assert seen["headers"]["Authorization"] == "Bearer secret"
    assert seen["payload"]["model"] == "model-under-test"
    assert seen["payload"]["store"] is False
    assert "tools" not in seen["payload"]
    assert seen["payload"]["text"]["format"] == {
        "type": "json_schema", "name": "agent_ma", "strict": True, "schema": SCHEMA,
    }
    assert json.loads(seen["payload"]["input"]) == {"lesson": "piano"}
    assert seen["timeout"] == 8.0


def test_openai_refusal_is_distinct_and_preserves_reported_usage():
    def transport(*args):
        body = response("I cannot help with that.")
        body["output"] = [{"type": "message", "content": [{"type": "refusal", "refusal": "blocked"}]}]
        return 200, body

    result = OpenAIResponsesProvider("secret", "model", transport=transport).generate(request())
    assert result.status is ModelStatus.REFUSED
    assert (result.input_tokens, result.output_tokens) == (19, 7)


@pytest.mark.parametrize("exc, expected", [
    (TimeoutError(), ModelStatus.TIMEOUT),
    (ConnectionError(), ModelStatus.UNAVAILABLE),
])
def test_openai_transport_errors_are_mapped_without_retry(exc, expected):
    calls = []

    def transport(*args):
        calls.append(1)
        raise exc

    result = OpenAIResponsesProvider("secret", "model", transport=transport).generate(request())
    assert result.status is expected
    assert result.input_tokens is None and result.output_tokens is None
    assert calls == [1]


@pytest.mark.parametrize("body", [
    {},
    {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}, "usage": {}},
    response("not json"),
])
def test_openai_malformed_or_incomplete_response_is_invalid_output(body):
    result = OpenAIResponsesProvider("secret", "model", transport=lambda *args: (200, body)).generate(request())
    assert result.status is ModelStatus.INVALID_OUTPUT


@pytest.mark.parametrize("status", [401, 403, 429, 500, 503])
def test_openai_http_failure_is_unavailable_without_body_leak(status):
    result = OpenAIResponsesProvider("secret", "model", transport=lambda *args: (status, {})).generate(request())
    assert result.status is ModelStatus.UNAVAILABLE
    assert result.output is None


def test_openai_provider_refuses_blank_secret_or_model():
    for secret, model in (("", "model"), ("secret", ""), ("secret", "  ")):
        with pytest.raises(ValueError):
            OpenAIResponsesProvider(secret, model, transport=lambda *args: (200, {}))


def test_openai_provider_flows_through_ai_runtime_schema_and_usage_gates():
    now = datetime(2026, 12, 23, tzinfo=UTC)
    provider = OpenAIResponsesProvider(
        "secret", "candidate-model",
        transport=lambda *args: (200, response('{"results":["ok"]}')),
    )
    profile = AgentProfile("A2", frozenset({"preparation.D2"}), {"type": "object"}, SCHEMA,
                           "instructions", 1000, 120)
    runtime = AIRuntime(provider, {"a2-v0": profile}, clock=lambda: now, transfer_authorized=lambda _: True)
    result = runtime.invoke(Invocation("i1", "preparation.D2", "A2", "a2-v0", 8,
                                       {"lesson": "piano"}, now.replace(second=10), True))
    assert (result.status, result.result, result.usage_input, result.usage_output) == ("ok", {"results": ["ok"]}, 19, 7)

