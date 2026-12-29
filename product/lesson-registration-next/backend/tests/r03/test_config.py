import pytest

from app.config import load_settings


def test_external_execution_disabled_by_default():
    assert load_settings({}).external_execution_enabled is False


def test_external_execution_enabled_only_by_explicit_true():
    assert load_settings({"EXTERNAL_EXECUTION_ENABLED": "true"}).external_execution_enabled is True
    assert (
        load_settings({"EXTERNAL_EXECUTION_ENABLED": "false"}).external_execution_enabled is False
    )


@pytest.mark.parametrize("value", ["1", "yes", "TRUE ", "on", ""])
def test_ambiguous_external_execution_value_is_rejected(value):
    with pytest.raises(ValueError):
        load_settings({"EXTERNAL_EXECUTION_ENABLED": value})


def test_trusted_origins_parsed_from_comma_list():
    settings = load_settings({"TRUSTED_ORIGINS": "https://app.example, http://localhost:15173"})
    assert settings.trusted_origins == ("https://app.example", "http://localhost:15173")


def test_trusted_origins_default_empty():
    assert load_settings({}).trusted_origins == ()


@pytest.mark.parametrize(
    "value", ["https://app.example/path", "ftp://x.example", "app.example", "https://a.example,"]
)
def test_invalid_trusted_origin_is_rejected(value):
    with pytest.raises(ValueError):
        load_settings({"TRUSTED_ORIGINS": value})
