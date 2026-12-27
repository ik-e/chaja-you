from types import SimpleNamespace
from app.adapters.browser.viewer import _playa_login_response, _playa_login_dialog_reason

def test_playa_login_diagnostics_only_classify_observed_post_and_status():
    r = SimpleNamespace(url="https://hiphopplaya.com/g2/bbs/login_check.php?private=redacted", request=SimpleNamespace(method="POST"), status=302)
    assert _playa_login_response(r) == ("login_check", 302)
    r.request.method = "GET"
    assert _playa_login_response(r) is None
    r.request.method = "POST"
    r.url = "https://example.com/g2/bbs/login_check.php"
    assert _playa_login_response(r) is None

def test_playa_login_dialog_does_not_return_message():
    assert _playa_login_dialog_reason("invalid credential PRIVATE") == "credential_rejected"
    assert _playa_login_dialog_reason("CAPTCHA PRIVATE") == "verification_required"
    assert _playa_login_dialog_reason("unknown secret") == "platform_dialog"

def test_playa_page_kind_never_logs_a_user_url():
    from app.adapters.browser.viewer import _playa_page_kind
    assert _playa_page_kind("https://hiphopplaya.com/g2/bbs/login.php?private=redacted") == "login_form"
    assert _playa_page_kind("https://hiphopplaya.com/private-user-path") == "other_platform_page"
    assert _playa_page_kind("https://example.com/private-path") == "other_origin"

def test_headed_requires_both_flags_and_loopback_origins():
    from app.browser_worker import _playa_headed_local
    settings = {"CHAJAYOU_TEST_PREVIEW_ENABLED": "true", "CHAJAYOU_TEST_PLAYA_WORKBENCH_ENABLED": "true"}
    assert not _playa_headed_local(settings)
    settings["TRUSTED_ORIGINS"] = "http://127.0.0.1:15173"
    assert _playa_headed_local(settings)
    assert not _playa_headed_local({**settings, "TRUSTED_ORIGINS": "https://production.example"})
    assert not _playa_headed_local({**settings, "CHAJAYOU_TEST_PLAYA_WORKBENCH_ENABLED": "false"})
    assert not _playa_headed_local({**settings, "CHAJAYOU_TEST_PREVIEW_ENABLED": "false"})
