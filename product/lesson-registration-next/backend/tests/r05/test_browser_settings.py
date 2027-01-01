import pytest

from app.adapters.browser.session import settings_from_env


def test_browser_settings_select_binary_and_controlled_proxy():
    settings = settings_from_env(
        {
            "BROWSER_CHANNEL": "chrome",
            "BROWSER_EXECUTABLE": "C:/Chrome/chrome.exe",
            "BROWSER_UPSTREAM_PROXY": "egress.internal:3128",
        }
    )
    assert settings.channel == "chrome"
    assert settings.executable_path == "C:/Chrome/chrome.exe"
    assert settings.upstream_proxy == "egress.internal:3128"


def test_browser_settings_headed_mode_is_explicit_and_keeps_the_same_egress():
    settings = settings_from_env({"BROWSER_RENDER_MODE": "headed", "BROWSER_UPSTREAM_PROXY": "egress-proxy:3128"})
    assert not settings.headless and settings.virtual_display
    assert settings.upstream_proxy == "egress-proxy:3128"
    assert not settings.kmong_auth_renewal


@pytest.mark.parametrize("mode", ["", "auto", "test", "HEADLESS"])
def test_browser_settings_rejects_ambiguous_render_mode(mode):
    with pytest.raises(ValueError, match="BROWSER_RENDER_MODE"):
        settings_from_env({"BROWSER_RENDER_MODE": mode})


def test_browser_settings_default_to_headless_shell_and_direct_allowed_host_route():
    settings = settings_from_env({})
    assert (
        settings.channel is None
        and settings.executable_path is None
        and settings.upstream_proxy is None
        and settings.headless
        and not settings.virtual_display
    )


@pytest.mark.parametrize(
    "proxy",
    [
        "https://proxy.internal:3128",
        "user:pass@proxy.internal:3128",
        "proxy.internal",
        "proxy.internal:0",
        "proxy.internal:65536",
        "proxy:bad",
    ],
)
def test_browser_settings_rejects_unsafe_or_ambiguous_proxy_values(proxy):
    with pytest.raises(ValueError, match="BROWSER_UPSTREAM_PROXY"):
        settings_from_env({"BROWSER_UPSTREAM_PROXY": proxy})
