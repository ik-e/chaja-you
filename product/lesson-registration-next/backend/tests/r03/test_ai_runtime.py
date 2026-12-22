"""AI runtime common gate (AI-RUNTIME-GUARDRAILS-V01 G01–G08 and its test table)."""
from datetime import UTC, datetime, timedelta

import pytest

from app.ai.runtime import AgentProfile, AIRuntime, Invocation
from app.ports.model_provider import ModelProvider, ModelResult, ModelStatus

T0 = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
IN_SCHEMA = {"type": "object", "properties": {"tasks": {"type": "array"}}, "required": ["tasks"], "additionalProperties": False}
OUT_SCHEMA = {"type": "object", "properties": {"results": {"type": "array"}}, "required": ["results"], "additionalProperties": False}


class Clock:
    def __init__(self):
        self.now = T0

    def __call__(self):
        return self.now


class FakeProvider:
    def __init__(self, result=None, advance=None, clock=None):
        self.result = result or ModelResult(ModelStatus.OK, {"results": []}, 10, 5)
        self.calls = []
        self.advance, self.clock = advance, clock

    def generate(self, request):
        self.calls.append(request)
        if self.advance:
            self.clock.now += self.advance
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def profile(**kw):
    base = dict(agent="A2", callers=frozenset({"preparation.D2"}), input_schema=IN_SCHEMA, output_schema=OUT_SCHEMA,
                instructions="classify", max_input_tokens=3000, max_output_tokens=600)
    base.update(kw)
    return AgentProfile(**base)


def runtime(provider, clock, **kw):
    return AIRuntime(provider, {"a2-v0": profile()}, clock, **kw)


def inv(clock, **kw):
    base = dict(invocation_id="inv-1", caller="preparation.D2", agent="A2", profile_ref="a2-v0", account_id=7,
                payload={"tasks": [{"task_id": "t1"}]}, deadline=clock.now + timedelta(seconds=30),
                prerequisite_ok=True, correlation={"request_id": "r1"})
    base.update(kw)
    return Invocation(**base)


@pytest.fixture
def clock():
    return Clock()


def test_fake_provider_satisfies_port():
    assert isinstance(FakeProvider(), ModelProvider)


def test_ok_returns_candidate_with_usage(clock):
    p = FakeProvider(ModelResult(ModelStatus.OK, {"results": [{"task_id": "t1"}]}, 12, 4))
    r = runtime(p, clock).invoke(inv(clock))
    assert (r.status, r.result, r.usage_input, r.usage_output, r.invocation_id) == ("ok", {"results": [{"task_id": "t1"}]}, 12, 4, "inv-1")
    assert p.calls[0].max_output_tokens == 600 and p.calls[0].timeout_seconds == pytest.approx(30)


@pytest.mark.parametrize("kw", [{"caller": "someone.else"}, {"agent": "MA"}, {"profile_ref": "unknown"}])
def test_g01_unauthorized_caller_agent_or_profile(clock, kw):
    p = FakeProvider()
    assert runtime(p, clock).invoke(inv(clock, **kw)).status == "policy_denied" and p.calls == []


def test_g02_missing_prerequisite(clock):
    p = FakeProvider()
    assert runtime(p, clock).invoke(inv(clock, prerequisite_ok=False)).status == "policy_denied" and p.calls == []


@pytest.mark.parametrize("payload", [{"tasks": [], "session_cookie": "x"}, {"tasks": [{"credential": "abc"}]}, {"other": 1}])
def test_g03_unsafe_or_invalid_payload(clock, payload, caplog):
    p = FakeProvider()
    r = runtime(p, clock).invoke(inv(clock, payload=payload))
    assert r.status == "policy_denied" and p.calls == []
    assert "abc" not in caplog.text


def test_g03_oversized_payload(clock):
    p = FakeProvider()
    big = {"tasks": [{"text": "가" * 20000}]}
    assert runtime(p, clock).invoke(inv(clock, payload=big)).status == "policy_denied"


def test_g04_capacity_exceeded_without_provider_call(clock):
    p = FakeProvider()
    rt = runtime(p, clock, token_pool=1000)  # less than one reservation (3000 + 600)
    assert rt.invoke(inv(clock)).status == "capacity_exceeded" and p.calls == []


def test_g04_per_account_concurrency(clock):
    rt = runtime(FakeProvider(), clock, per_account_limit=1)
    rt._admit(7, 1)  # another call of account 7 in flight
    assert rt.invoke(inv(clock)).status == "capacity_exceeded"


def test_g05_deadline_already_elapsed(clock):
    p = FakeProvider()
    assert runtime(p, clock).invoke(inv(clock, deadline=clock.now)).status == "timeout" and p.calls == []


@pytest.mark.parametrize("raised,status", [(TimeoutError(), "timeout"), (ConnectionError(), "provider_failure"),
                                           (RuntimeError("lost"), "unknown")])
def test_g05_provider_exceptions(clock, raised, status):
    assert runtime(FakeProvider(raised), clock).invoke(inv(clock)).status == status


@pytest.mark.parametrize("model_status,status", [(ModelStatus.REFUSED, "policy_denied"), (ModelStatus.TIMEOUT, "timeout"),
                                                 (ModelStatus.UNAVAILABLE, "provider_failure"),
                                                 (ModelStatus.INVALID_OUTPUT, "invalid_output")])
def test_g05_provider_status_mapping(clock, model_status, status):
    assert runtime(FakeProvider(ModelResult(model_status)), clock).invoke(inv(clock)).status == status


def test_no_automatic_retry(clock):
    p = FakeProvider(ConnectionError())
    runtime(p, clock).invoke(inv(clock))
    assert len(p.calls) == 1


def test_g06_late_response_is_discarded(clock):
    p = FakeProvider(advance=timedelta(seconds=31), clock=clock)
    r = runtime(p, clock).invoke(inv(clock))
    assert r.status == "timeout" and r.result is None


@pytest.mark.parametrize("output,status", [({"results": "x"}, "invalid_output"), ({"wrong": []}, "invalid_output"),
                                           ({"results": [{"password": "x"}]}, "policy_denied")])
def test_g06_output_validation(clock, output, status):
    assert runtime(FakeProvider(ModelResult(ModelStatus.OK, output, 1, 1)), clock).invoke(inv(clock)).status == status


def test_g08_admission_released_after_termination(clock):
    rt = runtime(FakeProvider(ConnectionError()), clock, per_account_limit=1)
    rt.invoke(inv(clock))
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status != "capacity_exceeded"


def test_g08_unknown_usage_retains_reservation_until_reconciled(clock):
    provider = FakeProvider(RuntimeError("lost"))
    rt = runtime(provider, clock, token_pool=4000)
    assert rt.invoke(inv(clock)).status == "unknown"
    assert rt.retained == {"inv-1": 3600}
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "capacity_exceeded"
    rt.reconcile("inv-1", used_tokens=100)
    assert rt.retained == {}
    provider.result = ModelResult(ModelStatus.OK, {"results": []}, 1, 1)
    assert rt.invoke(inv(clock, invocation_id="inv-3")).status == "ok"


def test_known_usage_is_distinct_from_unknown(clock):
    r = runtime(FakeProvider(TimeoutError()), clock).invoke(inv(clock))
    assert r.usage_input is None and r.usage_output is None


@pytest.mark.parametrize("usage", [(None, None), (10, None), (None, 5)])
def test_g08_unreported_usage_in_response_retains_reservation(clock, usage):
    rt = runtime(FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, *usage)), clock, token_pool=4000)
    r = rt.invoke(inv(clock))
    assert r.status == "ok" and (r.usage_input, r.usage_output) == usage
    assert rt.retained == {"inv-1": 3600}
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "capacity_exceeded"


def test_g08_reported_zero_usage_is_known(clock):
    rt = runtime(FakeProvider(ModelResult(ModelStatus.UNAVAILABLE, None, 0, 0)), clock, token_pool=4000)
    r = rt.invoke(inv(clock))
    assert (r.usage_input, r.usage_output) == (0, 0) and rt.retained == {}


def test_g08_provider_result_defaults_to_unknown_usage():
    assert ModelResult(ModelStatus.REFUSED).input_tokens is None
    assert ModelResult(ModelStatus.REFUSED).output_tokens is None


def test_logs_carry_no_content(clock, caplog):
    import logging
    caplog.set_level(logging.INFO)
    runtime(FakeProvider(ModelResult(ModelStatus.OK, {"results": [{"secret_text": "민감한내용"}]}, 1, 1)), clock).invoke(
        inv(clock, payload={"tasks": [{"text": "원문내용"}]}))
    assert "원문내용" not in caplog.text and "민감한내용" not in caplog.text and "inv-1" in caplog.text
