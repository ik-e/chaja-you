import pytest

from app.config import load_settings


def test_external_execution_disabled_by_default():
    assert load_settings({}).external_execution_enabled is False


def test_external_execution_enabled_only_by_explicit_true():
    assert load_settings({"EXTERNAL_EXECUTION_ENABLED": "true"}).external_execution_enabled is True
    assert load_settings({"EXTERNAL_EXECUTION_ENABLED": "false"}).external_execution_enabled is False


@pytest.mark.parametrize("value", ["1", "yes", "TRUE ", "on", ""])
def test_ambiguous_external_execution_value_is_rejected(value):
    with pytest.raises(ValueError):
        load_settings({"EXTERNAL_EXECUTION_ENABLED": value})


def test_trusted_origins_parsed_from_comma_list():
    settings = load_settings({"TRUSTED_ORIGINS": "https://app.example, http://localhost:15173"})
    assert settings.trusted_origins == ("https://app.example", "http://localhost:15173")


def test_trusted_origins_default_empty():
    assert load_settings({}).trusted_origins == ()


def test_remote_viewer_session_limit_defaults_to_one_and_can_be_overridden():
    assert load_settings({}).remote_viewer_max_sessions == 1
    assert load_settings({"REMOTE_VIEWER_MAX_SESSIONS": "3"}).remote_viewer_max_sessions == 3
    with pytest.raises(ValueError):
        load_settings({"REMOTE_VIEWER_MAX_SESSIONS": "0"})


@pytest.mark.parametrize("value", ["https://app.example/path", "ftp://x.example", "app.example", "https://a.example,"])
def test_invalid_trusted_origin_is_rejected(value):
    with pytest.raises(ValueError):
        load_settings({"TRUSTED_ORIGINS": value})


def test_openai_model_can_be_selected_without_enabling_live_calls():
    settings = load_settings({"OPENAI_MODEL": "candidate-model"})
    assert settings.openai_model == "candidate-model"
    assert settings.openai_api_key is None


def test_openai_secret_and_model_are_required_together_for_live_calls():
    with pytest.raises(ValueError):
        load_settings({"OPENAI_API_KEY": "secret"})
    with pytest.raises(ValueError):
        load_settings({"OPENAI_API_KEY": "secret", "OPENAI_MODEL": " "})
    assert load_settings({"OPENAI_API_KEY": "secret", "OPENAI_MODEL": "candidate"}).openai_api_key == "secret"


def test_openai_secret_can_be_read_from_a_file(tmp_path):
    key_file = tmp_path / "openai-key"
    key_file.write_text("secret-from-file\n", encoding="utf-8")
    settings = load_settings({"OPENAI_API_KEY_FILE": str(key_file), "OPENAI_MODEL": "candidate"})
    assert settings.openai_api_key == "secret-from-file"


def test_openai_secret_sources_are_exclusive():
    with pytest.raises(ValueError):
        load_settings({"OPENAI_API_KEY": "one", "OPENAI_API_KEY_FILE": "two", "OPENAI_MODEL": "candidate"})


def test_a2_profile_limits_must_be_paired_positive_values():
    with pytest.raises(ValueError, match="both A2_MAX"):
        load_settings({"A2_MAX_INPUT_TOKENS": "4096"})
    with pytest.raises(ValueError):
        load_settings({"A2_MAX_INPUT_TOKENS": "0", "A2_MAX_OUTPUT_TOKENS": "512"})
    settings = load_settings({"A2_MAX_INPUT_TOKENS": "4096", "A2_MAX_OUTPUT_TOKENS": "1024"})
    assert (settings.a2_max_input_tokens, settings.a2_max_output_tokens) == (4096, 1024)


def test_ai_token_pool_is_configurable_and_fits_one_call():
    assert load_settings({}).ai_token_pool == 100_000
    assert load_settings({"AI_TOKEN_POOL": "450000"}).ai_token_pool == 450_000
    with pytest.raises(ValueError, match="AI_TOKEN_POOL"):
        load_settings({"AI_TOKEN_POOL": "0"})
    limits = {"A2_MAX_INPUT_TOKENS": "3000", "A2_MAX_OUTPUT_TOKENS": "600"}
    assert load_settings({**limits, "AI_TOKEN_POOL": "3600"}).ai_token_pool == 3600
    with pytest.raises(ValueError, match="AI_TOKEN_POOL"):
        load_settings({**limits, "AI_TOKEN_POOL": "3599"})
