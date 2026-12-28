"""Regression for login-complete detection when the Soomgo SPA leaves its old form visible."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.adapters.browser import BrowserSettings, ReadProfile
from app.adapters.browser import viewer
from app.ports.external import AccessObservation, Tri


def response(url="https://api.soomgo.com/api2/auth/login", method="POST", status=200):
    return SimpleNamespace(url=url, request=SimpleNamespace(method=method), status=status)


@pytest.mark.parametrize(("value", "expected"), [
    (response(), True),
    (response(status=401), False),
    (response(method="GET"), False),
    (response("https://other.test/api2/auth/login"), False),
    (response("https://api.soomgo.com/api2/auth/login-other"), False),
    (response("http://api.soomgo.com/api2/auth/login"), False),
])
def test_login_response_only_uses_observed_endpoint(value, expected):
    assert viewer._soomgo_login_response(value) is expected


def test_visible_stale_login_form_uses_only_bounded_independent_probe(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(viewer.time, "monotonic", lambda: now[0])
    profile = ReadProfile(2, "https://soomgo.com", "/profile/services", "#logged-in", "#login-form")
    session = viewer.LoginSession(1, 604, profile, datetime.now(UTC) + timedelta(seconds=60),
                                  None, BrowserSettings(), viewer.ViewerSettings("https://test.example"))
    session._input_open.set()
    session._has_logged_in_marker = lambda: False
    session._has_visible_login_control = lambda: True
    context = Mock()
    authenticated = AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.YES, datetime.now(UTC))
    rejected = AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, datetime.now(UTC), "login_required")
    read = Mock(side_effect=[rejected, authenticated])
    # No external access checks while a user is entering credentials.
    for _ in range(10):
        assert session._probe(context, read).login_required is Tri.YES
    read.assert_not_called()
    session._observe_login_response(response(status=401))
    assert session._probe(context, read).login_required is Tri.YES
    read.assert_not_called()
    session._observe_login_response(response())
    # A 200 response is not a login verdict. Wait, then independently verify.
    assert session._probe(context, read).login_required is Tri.YES
    read.assert_not_called()
    now[0] += 1.1
    assert session._probe(context, read).login_required is Tri.YES
    assert session._input_open.is_set()
    assert read.call_count == 1
    for _ in range(5):
        assert session._probe(context, read).login_required is Tri.YES
    assert read.call_count == 1
    now[0] += 5
    assert session._probe(context, read) == authenticated
    assert not session._input_open.is_set()
    assert read.call_count == 2
    assert context.new_page.return_value.close.call_count == 2


def test_stale_form_probe_expires_and_does_not_cross_platform(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(viewer.time, "monotonic", lambda: now[0])
    profile = ReadProfile(2, "https://soomgo.com", "/profile/services", "#logged-in", "#login-form")
    session = viewer.LoginSession(1, 604, profile, datetime.now(UTC) + timedelta(seconds=60),
                                  None, BrowserSettings(), viewer.ViewerSettings("https://test.example"))
    session._input_open.set()
    session._has_logged_in_marker = lambda: False
    session._has_visible_login_control = lambda: True
    read = Mock()
    session._observe_login_response(response())
    now[0] += 21
    assert session._probe(Mock(), read).login_required is Tri.YES
    read.assert_not_called()
    session._automation_only = True
    session._thread = Mock()
    session._thread.is_alive.return_value = True
    from dataclasses import replace
    assert session.claim(605, replace(profile, origin="https://kmong.com", platform_id=1))
    assert session._login_probe_until == 0
    session._automation_only = False
    session._observe_login_response(response())
    assert session._probe(Mock(), read).login_required is Tri.YES
    read.assert_not_called()
