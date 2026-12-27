"""Offline failures at the write executor boundary must not permit a second effect."""
from contextlib import contextmanager
from types import SimpleNamespace
from uuid import UUID

import pytest

from app.adapters.browser import board, soomgo_services
from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.ports.external import EffectState, WriteCommand
from app.ports.types import LinkedDetail, Purpose


@pytest.mark.parametrize("origin, module, compiler, executor", [
    ("https://hiphopplaya.com", board, "compile_board_plan", "execute_board_page"),
    ("https://soomgo.com", soomgo_services, "compile_soomgo_update", "execute_soomgo_update"),
])
@pytest.mark.parametrize("entered", [False, True])
def test_wrapper_exception_is_unknown_after_possible_effect(monkeypatch, origin, module, compiler, executor, entered):
    calls = []
    monkeypatch.setattr(module, compiler, lambda *args: object())

    def execute(*args):
        calls.append("effect-capable executor entered")
        raise RuntimeError("fixture failure after possible effect")

    monkeypatch.setattr(module, executor, execute)
    profile = ReadProfile(7, origin, "/", None, "css=.login")
    command = WriteCommand(41, 9, 3, LinkedDetail(7, UUID("11111111-1111-4111-8111-111111111111"), origin + "/test"),
                           Purpose.UPDATE, 1, expected_effects=("EXTERNAL_UPDATE",))
    writer = ReferenceBrowserWriter({7: profile}, None, SimpleNamespace(), enabled=True)

    @contextmanager
    def browser_context(*args):
        if not entered:
            raise RuntimeError("fixture unavailable before execution")
        yield SimpleNamespace(new_page=lambda: object())

    monkeypatch.setattr(writer, "_browser_context", browser_context)
    monkeypatch.setattr(writer, "_write_guard", lambda *args, **kwargs: None)
    evidence = writer.execute(command, {})
    assert len(calls) == int(entered)
    assert evidence.effect is (EffectState.UNKNOWN if entered else EffectState.NOT_REACHED)
    if entered:
        assert evidence.reason_code == "response_lost"


@pytest.mark.parametrize(("status", "exact", "reason"), [
    (200, True, None), (200, False, "page_unavailable"),
    (401, True, "auth_required"), (403, True, "access_unavailable"),
    (404, True, "page_unavailable"), (410, True, "page_unavailable"),
    (429, True, "access_unavailable"), (500, True, "platform_unreachable"),
    (None, False, "platform_unreachable"), (204, True, "page_unavailable"),
])
def test_page_access_diagnostic_is_never_structure_change(status, exact, reason):
    from app.adapters.browser.navigation import page_access_failure
    from app.ports.external import SAFE_WRITE_FAILURE_CODES

    verdict = page_access_failure(status, exact_page=exact)
    assert verdict == reason
    assert verdict is None or verdict in SAFE_WRITE_FAILURE_CODES


@pytest.mark.parametrize("origin, module, compiler, executor", [
    ("https://hiphopplaya.com", board, "compile_board_plan", "execute_board_page"),
    ("https://soomgo.com", soomgo_services, "compile_soomgo_update", "execute_soomgo_update"),
])
def test_context_cleanup_failure_preserves_already_observed_effect(monkeypatch, origin, module, compiler, executor):
    from app.ports.external import AttemptEvidence

    expected = AttemptEvidence(EffectState.CONFIRMED, 41, origin + "/test", ("EXTERNAL_UPDATE",))
    monkeypatch.setattr(module, compiler, lambda *args: object())
    monkeypatch.setattr(module, executor, lambda *args: expected)
    profile = ReadProfile(7, origin, "/", None, "css=.login")
    command = WriteCommand(41, 9, 3, LinkedDetail(7, UUID("11111111-1111-4111-8111-111111111111"), origin + "/test"),
                           Purpose.UPDATE, 1, expected_effects=("EXTERNAL_UPDATE",))
    writer = ReferenceBrowserWriter({7: profile}, None, SimpleNamespace(), enabled=True)

    @contextmanager
    def browser_context(*args):
        yield SimpleNamespace(new_page=lambda: object())
        raise RuntimeError("fixture cleanup failure")

    monkeypatch.setattr(writer, "_browser_context", browser_context)
    monkeypatch.setattr(writer, "_write_guard", lambda *args, **kwargs: None)
    assert writer.execute(command, {}) == expected
