"""AI runtime common gate (AI-RUNTIME-GUARDRAILS-V01 G01–G08 and its test table)."""
import threading
from concurrent.futures import ThreadPoolExecutor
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


# G08: response presence is not evidence that both token counts are known.
@pytest.mark.parametrize("input_tokens,output_tokens", [(None, None), (10, None), (None, 5), (0, None), (None, 0)])
def test_g08_partial_or_missing_usage_retains_reservation(clock, input_tokens, output_tokens):
    provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, input_tokens, output_tokens))
    rt = runtime(provider, clock, token_pool=3600)
    result = rt.invoke(inv(clock))
    assert result.status == "ok"
    assert (result.usage_input, result.usage_output) == (input_tokens, output_tokens)
    assert rt.retained == {"inv-1": 3600}
    assert rt.invoke(inv(clock, invocation_id="inv-2", account_id=8)).status == "capacity_exceeded"
    assert len(provider.calls) == 1


@pytest.mark.parametrize("input_tokens,output_tokens", [(0, 0), (0, 5), (10, 0), (3000, 600)])
def test_g08_measured_usage_including_zero_releases_reservation(clock, input_tokens, output_tokens):
    provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, input_tokens, output_tokens))
    rt = runtime(provider, clock, token_pool=3600)
    result = rt.invoke(inv(clock))
    assert (result.status, result.usage_input, result.usage_output) == ("ok", input_tokens, output_tokens)
    assert rt.retained == {}
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "ok"
    assert len(provider.calls) == 2


@pytest.mark.parametrize("status,expected", [(ModelStatus.REFUSED, "policy_denied"),
                                             (ModelStatus.TIMEOUT, "timeout"),
                                             (ModelStatus.UNAVAILABLE, "provider_failure"),
                                             (ModelStatus.INVALID_OUTPUT, "invalid_output")])
def test_g08_non_ok_result_with_unknown_usage_retains_reservation(clock, status, expected):
    rt = runtime(FakeProvider(ModelResult(status, input_tokens=None, output_tokens=None)), clock)
    result = rt.invoke(inv(clock))
    assert (result.status, result.result, result.usage_input, result.usage_output) == (expected, None, None, None)
    assert rt.retained == {"inv-1": 3600}


@pytest.mark.parametrize("known", [True, False])
def test_g08_late_response_settles_only_known_usage(clock, known):
    count = 5 if known else None
    provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, 10, count),
                            advance=timedelta(seconds=31), clock=clock)
    rt = runtime(provider, clock)
    result = rt.invoke(inv(clock))
    assert (result.status, result.result, result.usage_input, result.usage_output) == ("timeout", None, 10, count)
    assert rt.retained == ({} if known else {"inv-1": 3600})


@pytest.mark.parametrize("output", [{"wrong": []}, {"results": [{"password": "x"}]}])
def test_g08_rejected_output_does_not_release_unknown_usage(clock, output):
    rt = runtime(FakeProvider(ModelResult(ModelStatus.OK, output, None, 8)), clock)
    result = rt.invoke(inv(clock))
    assert result.status in {"invalid_output", "policy_denied"} and result.result is None
    assert rt.retained == {"inv-1": 3600}


@pytest.mark.parametrize("bad_count", [-1, True, "5", 1.5])
def test_g08_invalid_usage_is_unknown_not_measured(clock, bad_count):
    rt = runtime(FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, bad_count, 5)), clock)
    result = rt.invoke(inv(clock))
    assert (result.status, result.usage_input, result.usage_output) == ("ok", None, 5)
    assert rt.retained == {"inv-1": 3600}


@pytest.mark.parametrize("bad_count", [None, -1, True, "5", 1.5])
def test_g08_invalid_reconciliation_cannot_release_reservation(clock, bad_count):
    provider = FakeProvider(RuntimeError("lost"))
    rt = runtime(provider, clock, token_pool=3600)
    rt.invoke(inv(clock))
    with pytest.raises(ValueError):
        rt.reconcile("inv-1", used_tokens=bad_count)
    assert rt.retained == {"inv-1": 3600}
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "capacity_exceeded"


def test_g08_reconciliation_is_idempotent_and_scoped(clock, caplog):
    import logging
    caplog.set_level(logging.INFO)
    provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": []}, None, None))
    rt = runtime(provider, clock, token_pool=7200)
    assert rt.invoke(inv(clock)).status == "ok"
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "ok"  # account slot released
    assert rt.retained == {"inv-1": 3600, "inv-2": 3600}
    rt.reconcile("unknown-id", used_tokens=99)
    rt.reconcile("inv-1", used_tokens=0)
    rt.reconcile("inv-1", used_tokens=99)
    assert rt.retained == {"inv-2": 3600}
    assert "reconciled" in caplog.text and "total_tokens=0" in caplog.text
    assert "total_tokens=99" not in caplog.text
    assert rt.invoke(inv(clock, invocation_id="inv-3")).status == "ok"
    assert rt.invoke(inv(clock, invocation_id="inv-4")).status == "capacity_exceeded"
    rt.reconcile("inv-2", used_tokens=10)
    assert rt.retained == {"inv-3": 3600}


# G08 settlement of unknown usage (R01 approval 2026-12-23, R05 ai-usage-20261223 README section 5).
HOLD = timedelta(minutes=10)
LOST = ModelResult(ModelStatus.UNAVAILABLE)


def settling_runtime(clock, result=LOST, **kw):
    alerts = []
    provider = FakeProvider(result)
    return runtime(provider, clock, on_estimated=lambda: alerts.append(clock.now), **kw), provider, alerts


def recover(provider):
    provider.result = ModelResult(ModelStatus.OK, {"results": []}, 1, 1)


def test_g08_unknown_usage_is_kept_until_ten_minutes_then_estimated(clock, caplog):
    caplog.set_level("INFO")
    rt, provider, alerts = settling_runtime(clock, token_pool=3600)
    rt.invoke(inv(clock))
    recover(provider)
    clock.now += HOLD - timedelta(seconds=1)
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "capacity_exceeded"
    assert rt.retained == {"inv-1": 3600} and rt.estimated == {} and alerts == []
    clock.now += timedelta(seconds=1)
    assert rt.invoke(inv(clock, invocation_id="inv-3")).status == "ok"
    assert rt.retained == {} and rt.estimated == {"inv-1": 3600} and len(alerts) == 1
    assert "ai usage estimated count=1 total_tokens=3600" in caplog.text


def test_g08_hold_starts_when_the_call_ends(clock):
    provider = FakeProvider(LOST, advance=timedelta(seconds=20), clock=clock)
    rt = runtime(provider, clock, token_pool=3600)
    rt.invoke(inv(clock))
    provider.advance = None
    clock.now += HOLD - timedelta(seconds=1)
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "capacity_exceeded"


def test_g08_estimate_happens_once(clock):
    rt, provider, alerts = settling_runtime(clock)
    rt.invoke(inv(clock))
    recover(provider)
    clock.now += HOLD
    for n in range(3):
        assert rt.invoke(inv(clock, invocation_id=f"later-{n}")).status == "ok"
    assert len(alerts) == 1 and rt._reserved == 0


def test_g08_measured_value_corrects_an_estimate_once_without_touching_the_pool(clock, caplog):
    caplog.set_level("INFO")
    rt, provider, _ = settling_runtime(clock)
    rt.invoke(inv(clock))
    recover(provider)
    clock.now += HOLD
    rt.invoke(inv(clock, invocation_id="inv-2"))
    provider.result = LOST
    rt.invoke(inv(clock, invocation_id="inv-3"))
    assert rt._reserved == 3600
    rt.reconcile("inv-1", used_tokens=100)
    rt.reconcile("inv-1", used_tokens=200)
    assert rt._reserved == 3600 and rt.retained == {"inv-3": 3600} and rt.estimated == {}
    corrections = [r.getMessage() for r in caplog.records if "corrected" in r.getMessage()]
    assert corrections == ["ai usage corrected id=inv-1 total_tokens=100 estimated_tokens=3600 difference=-3500"]


def test_g08_reservation_settled_by_measurement_is_never_estimated(clock):
    rt, provider, alerts = settling_runtime(clock)
    rt.invoke(inv(clock))
    rt.reconcile("inv-1", used_tokens=100)
    recover(provider)
    clock.now += HOLD
    rt.invoke(inv(clock, invocation_id="inv-2"))
    assert rt.estimated == {} and alerts == [] and rt._reserved == 0


def test_g08_one_alert_for_many_overdue_reservations(clock, caplog):
    caplog.set_level("INFO")
    rt, provider, alerts = settling_runtime(clock)
    for n in range(27):
        assert rt.invoke(inv(clock, invocation_id=f"lost-{n}")).status == "provider_failure"
    assert rt.invoke(inv(clock, invocation_id="blocked")).status == "capacity_exceeded"
    recover(provider)
    clock.now += HOLD
    assert rt.invoke(inv(clock, invocation_id="after")).status == "ok"
    assert len(alerts) == 1 and len(rt.estimated) == 27
    assert "ai usage estimated count=27 total_tokens=97200" in caplog.text


def test_g08_failed_alert_does_not_stop_the_call(clock, caplog):
    def broken():
        raise RuntimeError("secret detail")

    provider = FakeProvider(LOST)
    rt = runtime(provider, clock, token_pool=3600, on_estimated=broken)
    rt.invoke(inv(clock))
    recover(provider)
    clock.now += HOLD
    assert rt.invoke(inv(clock, invocation_id="inv-2")).status == "ok"
    assert rt.estimated == {"inv-1": 3600} and "secret detail" not in caplog.text


def test_g08_concurrent_calls_settle_once(clock):
    rt, provider, alerts = settling_runtime(clock)
    for n in range(20):
        rt.invoke(inv(clock, invocation_id=f"lost-{n}"))
    recover(provider)
    clock.now += HOLD
    together = threading.Barrier(4)

    def call(n):
        together.wait(5)
        return rt.invoke(inv(clock, invocation_id=f"after-{n}", account_id=n)).status

    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(call, range(4))) == ["ok"] * 4
    assert len(alerts) == 1 and len(rt.estimated) == 20 and rt._reserved == 0
