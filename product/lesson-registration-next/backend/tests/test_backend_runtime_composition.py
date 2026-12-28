from pathlib import Path

import pytest

from app.adapters.platform_seed import load_seeds
from app.config import load_settings
from app.main import compose_browser_services, compose_model_provider
from app.services.container import Services
from tests.r03.fakes import InMemoryDatabase
from tests.r03.support import FakeGoogle, ORIGIN


def _services_with_seeded_references() -> Services:
    database = InMemoryDatabase()
    for seed in load_seeds():
        database.platforms.seed(seed.name, seed.homepage_url, seed.reference)
    return Services(uow_factory=database, google_verifier=FakeGoogle())


def test_runtime_fails_closed_until_browser_worker_is_isolated(tmp_path: Path):
    settings = load_settings({"TRUSTED_ORIGINS": ORIGIN})
    services = _services_with_seeded_references()

    for env in (
        {"REMOTE_VIEWER_BASE_URL": ORIGIN},
        {"BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"), "REMOTE_VIEWER_BASE_URL": ORIGIN},
        {"BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"), "EXTERNAL_EXECUTION_ENABLED": "true"},
    ):
        active_settings = load_settings({**{"TRUSTED_ORIGINS": ORIGIN}, **env})
        with pytest.raises(ValueError, match="isolated browser worker"):
            compose_browser_services(services, env, active_settings)


def test_remote_viewer_requires_isolated_worker_before_profile_configuration():
    settings = load_settings({"TRUSTED_ORIGINS": ORIGIN})
    services = _services_with_seeded_references()

    with pytest.raises(ValueError, match="isolated browser worker"):
        compose_browser_services(services, {"REMOTE_VIEWER_BASE_URL": ORIGIN}, settings)


def test_remote_viewer_does_not_start_in_api_process_even_without_compatible_reference(tmp_path: Path):
    settings = load_settings({
        "TRUSTED_ORIGINS": ORIGIN,
        "SESSION_SECRET": "s" * 48,
        "GOOGLE_CLIENT_ID": "client-123.apps.googleusercontent.com",
    })
    services = Services(uow_factory=InMemoryDatabase(), google_verifier=FakeGoogle())

    with pytest.raises(ValueError, match="isolated browser worker"):
        compose_browser_services(services, {
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
            "REMOTE_VIEWER_BASE_URL": ORIGIN,
        }, settings)


def test_remote_viewer_does_not_start_in_api_process_even_with_untrusted_origin(tmp_path: Path):
    settings = load_settings({
        "TRUSTED_ORIGINS": "https://other.example",
        "SESSION_SECRET": "s" * 48,
        "GOOGLE_CLIENT_ID": "client-123.apps.googleusercontent.com",
    })
    services = _services_with_seeded_references()

    with pytest.raises(ValueError, match="isolated browser worker"):
        compose_browser_services(services, {
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
            "REMOTE_VIEWER_BASE_URL": ORIGIN,
        }, settings)


def test_openai_provider_is_attached_only_when_secret_and_model_are_configured():
    services = _services_with_seeded_references()
    compose_model_provider(services, load_settings({"OPENAI_MODEL": "candidate-model"}))
    assert services.model_provider is None

    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "candidate-model"})
    compose_model_provider(services, settings)
    assert services.model_provider is not None
    assert services.model_provider._model == "candidate-model"
    assert "test-secret" not in repr(settings)
    assert "test-secret" not in repr(services.model_provider)


def test_retired_a2_settings_cannot_enable_model_conversion():
    services = _services_with_seeded_references()
    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "candidate-model",
                              "A2_MAX_INPUT_TOKENS": "4096", "A2_MAX_OUTPUT_TOKENS": "1024"})
    compose_model_provider(services, settings)
    assert services.ai_runtime is None
    assert services.converter is not None
    assert set(services.converter._rules._by_key) == {
        "https://kmong.com", "https://www.mule.co.kr", "https://hiphopplaya.com",
        "https://soomgo.com", "https://prompie.com", "https://hiphople.com",
    }
    assert all(r.ai_task is None and r.executor != "AI"
               for rules in services.converter._rules._by_key.values() for r in rules.rules)


def test_w03_and_ma_profiles_compose_independently_without_activating_callers():
    services=_services_with_seeded_references()
    settings=load_settings({"OPENAI_API_KEY":"test-secret","OPENAI_MODEL":"candidate-model",
                            "W03_MAX_INPUT_TOKENS":"32768","W03_MAX_OUTPUT_TOKENS":"2048",
                            "MA_MAX_INPUT_TOKENS":"16384","MA_MAX_OUTPUT_TOKENS":"1024"})
    compose_model_provider(services,settings)
    assert set(services.ai_runtime._profiles)=={"w03-recovery-v1","ma-v1"}
    assert services.ai_runtime._profiles["w03-recovery-v1"].agent=="W03"
    assert services.ai_runtime._profiles["ma-v1"].agent=="MA"
    assert services.write_retry_executor is services.write_retry_proof is None


def test_dev_runtime_openai_requires_and_composes_the_sync_budget_gate(tmp_path, monkeypatch):
    from app.ai import openai_budget

    created = {}

    class FakeBudget:
        def __init__(self, path, **kwargs):
            created["path"] = path
            created["kwargs"] = kwargs

        @property
        def transport(self):
            return lambda inner: inner

    monkeypatch.setattr(openai_budget, "OpenAICostBudget", FakeBudget)
    services = _services_with_seeded_references()
    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "gpt-6-luna"})
    env = {
        "DEV_QA_AI_BUDGET_ENABLED": "true",
        "AI_BUDGET_LEDGER_PATH": "/var/lib/chaja-you-dev/ai-budget/spend.sqlite3",
        "AI_MONTHLY_BUDGET_USD": "20",
        "AI_STOP_AT_USD": "18",
    }
    compose_model_provider(services, settings, env)
    assert created["path"].as_posix() == env["AI_BUDGET_LEDGER_PATH"]
    assert created["kwargs"] == {"model": "gpt-6-luna", "monthly_budget_usd": 20, "stop_at_usd": 18,
                                  "max_input_tokens": 32768, "max_output_tokens": 2048}
    assert "test-secret" not in repr(services.model_provider)


def test_dev_ai_budget_rejects_changed_caps(tmp_path):
    services = _services_with_seeded_references()
    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "gpt-6-luna"})
    with pytest.raises(ValueError, match="cost gate"):
        compose_model_provider(services, settings, {
            "DEV_QA_AI_BUDGET_ENABLED": "true",
            "AI_BUDGET_LEDGER_PATH": "/tmp/not-the-dev-ledger.sqlite3",
            "AI_MONTHLY_BUDGET_USD": "20",
            "AI_STOP_AT_USD": "18",
        })
