from pathlib import Path
from types import SimpleNamespace

import pytest

from app.adapters.platform_seed import load_seeds
from app.config import load_settings
from app.main import compose_browser_services, compose_model_provider, create_app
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


def test_a2_runtime_requires_explicit_profile_limits_and_composes_converter():
    services = _services_with_seeded_references()
    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "candidate-model"})
    compose_model_provider(services, settings)
    assert services.ai_runtime is None
    assert services.converter is not None
    assert set(services.converter._rules._by_key) == {
        "https://kmong.com", "https://www.mule.co.kr", "https://hiphopplaya.com",
        "https://soomgo.com", "https://prompie.com", "https://hiphople.com",
    }

    settings = load_settings({"OPENAI_API_KEY": "test-secret", "OPENAI_MODEL": "candidate-model",
                              "A2_MAX_INPUT_TOKENS": "4096", "A2_MAX_OUTPUT_TOKENS": "1024"})
    compose_model_provider(services, settings)
    assert services.ai_runtime is not None
    assert services.converter is not None
    assert services.converter.convert
    assert set(services.converter._rules._by_key) == {
        "https://kmong.com", "https://www.mule.co.kr", "https://hiphopplaya.com",
        "https://soomgo.com", "https://prompie.com", "https://hiphople.com",
    }
    profile = services.ai_runtime._profiles["a2-v0"]
    assert (profile.agent, profile.callers, profile.max_input_tokens, profile.max_output_tokens) == (
        "A2", frozenset({"preparation.D2"}), 4096, 1024)
    assert profile.input_schema["properties"]["tasks"]["items"]["properties"]["type"]["enum"] == [
        "CHOICE_SELECT", "SPAN_QUOTE"]
