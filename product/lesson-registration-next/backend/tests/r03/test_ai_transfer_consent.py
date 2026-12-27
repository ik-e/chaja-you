"""External model transfer requires separate, current, trusted authorization."""
from datetime import UTC, datetime, timedelta

from app.ai.runtime import AIRuntime, AgentProfile, Invocation
from app.ports.model_provider import ModelResult, ModelStatus

NOW = datetime(2026, 12, 27, tzinfo=UTC)


class Provider:
    def __init__(self):
        self.calls = []

    def generate(self, request):
        self.calls.append(request)
        return ModelResult(ModelStatus.OK, {"result": "ok"}, 3, 3)


def setup(**kwargs):
    provider = Provider()
    profile = AgentProfile("A2", frozenset({"preparation.D2"}), {"type": "object"},
                           {"type": "object"}, "fixture", 200, 200)
    runtime = AIRuntime(provider, {"a2": profile}, lambda: NOW, **kwargs)
    return provider, runtime


def invocation(n):
    return Invocation(f"fixture-{n}", "preparation.D2", "A2", "a2", 7, {"value": "public fixture"},
                      NOW + timedelta(seconds=10), True)


def test_default_does_not_transfer_even_with_domain_prerequisite():
    provider, runtime = setup()
    denied = runtime.invoke(invocation(1))
    assert denied.status == "policy_denied"
    assert denied.reason_code == "transfer_not_authorized"
    assert not provider.calls


def test_each_call_rechecks_current_consent_after_withdrawal():
    approved = {7}
    provider, runtime = setup(transfer_authorized=lambda inv: inv.account_id in approved)
    assert runtime.invoke(invocation(1)).status == "ok"
    approved.clear()
    assert runtime.invoke(invocation(2)).reason_code == "transfer_not_authorized"
    assert len(provider.calls) == 1


def test_consent_store_failure_is_fail_closed():
    def broken(_):
        raise RuntimeError("fixture DB unavailable")

    provider, runtime = setup(transfer_authorized=broken)
    assert runtime.invoke(invocation(1)).reason_code == "transfer_not_authorized"
    assert not provider.calls
