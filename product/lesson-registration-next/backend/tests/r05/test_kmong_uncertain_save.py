"""Offline control fixtures for the Kmong one-shot save/readback boundary."""
from types import SimpleNamespace
from uuid import UUID
from unittest.mock import Mock

import pytest
from playwright.sync_api import Error
from app.adapters.browser import writer
from app.adapters.browser.write_plan import PlannedInput
from app.ports.external import EffectState, WriteCommand
from app.ports.types import LinkedDetail, Purpose
from app.services.external import verify_effect

URL = "https://kmong.com/gig/123"
EDIT = "https://kmong.com/my-gigs/edit/123?rootCategoryId=15"
LIST = "https://kmong.com/my-gigs"


def fixture():
    command = WriteCommand(
        41, 9, 3, LinkedDetail(1, UUID(int=1), URL), Purpose.UPDATE, 1,
        inputs=({"field_id": "price", "value": [140000, 250000]},),
        expected_effects=("EXTERNAL_UPDATE",),
    )
    profile = SimpleNamespace(origin="https://kmong.com", allowed_hosts=frozenset({"kmong.com"}),
                              list_path=LIST, logged_in_selector="#owner")
    settings = SimpleNamespace(navigation_timeout_ms=20, settle_timeout_ms=20)
    executor = writer.ReferenceBrowserWriter({}, None, settings)
    return command, profile, executor


@pytest.mark.parametrize("match,prior,click_ok,expected,reason", [
    (True, True, True, EffectState.CONFIRMED, None),
    (True, False, True, EffectState.UNKNOWN, "current_values_match_effect_unknown"),
    (True, True, False, EffectState.UNKNOWN, "current_values_match_effect_unknown"),
    (False, True, True, EffectState.UNKNOWN, "response_lost"),
])
def test_uncertain_click_uses_fresh_read_once_without_resubmitting(monkeypatch, match, prior, click_ok, expected, reason):
    command, profile, executor = fixture()
    effect, saved, context, plan = Mock(), Mock(), Mock(), Mock()
    if not click_ok:
        effect.click.side_effect = Error("lost click response")
    saved.wait_for.side_effect = Error("no toast")
    readback = Mock(return_value=match)
    monkeypatch.setattr(executor, "_kmong_independent_readback", readback)
    result = executor._save_edit_once(context, effect, saved, command, profile, {}, plan, ({}, {}), {}, prior)
    assert verify_effect(command, result) == expected
    assert result.reason_code == reason
    assert result.claim_record_id == 41 and result.url == URL
    assert effect.click.call_count == readback.call_count == 1
    assert bool(result.effects) == (expected is EffectState.CONFIRMED)
    assert bool(result.observed) == (expected is EffectState.CONFIRMED)


@pytest.mark.parametrize("mode,expected", [
    ("same", True), ("other_target", False), ("no_owner", False), ("value_mismatch", False),
])
def test_fallback_readback_requires_same_target_full_match_and_current_owner(monkeypatch, mode, expected):
    command, profile, executor = fixture()
    readback = Mock()
    page_urls = []
    def goto(url, **kwargs):
        page_urls.append(url)
        readback.url = EDIT.replace("/123", "/999") if url == EDIT and mode == "other_target" else url
        return SimpleNamespace(status=200)
    readback.goto.side_effect = goto
    if mode == "no_owner":
        readback.locator.return_value.wait_for.side_effect = Error("no owner")
    context = Mock()
    context.new_page.return_value = readback
    guard = Mock()
    monkeypatch.setattr(executor, "_read_guard", guard)
    monkeypatch.setattr(writer, "_open_kmong_edit_sections", Mock(return_value=True))
    monkeypatch.setattr(writer, "_wait_edit_fields", Mock(return_value=mode != "value_mismatch"))
    owns = Mock(return_value=object())
    monkeypatch.setattr(writer, "_own_list_row", owns)
    result = executor._kmong_independent_readback(context, command, profile, {}, SimpleNamespace(page_url=EDIT), ({}, {}), {})
    assert result is expected
    assert context.new_page.call_count == guard.call_count == readback.close.call_count == 1
    assert page_urls == ([EDIT] if mode in ("other_target", "value_mismatch") else [EDIT, LIST])
    if expected:
        owns.assert_called_once_with(readback, profile, URL, "123")


@pytest.mark.parametrize("initial,expected", [("120,000", True), ("140,000", False), (" ", False), ("not numeric", False)])
def test_positive_before_difference_reads_indexed_numeric_price(monkeypatch, initial, expected):
    command, _, _ = fixture()
    page = Mock()
    controls = {f"#price-{i}": Mock() for i in (0,1)}
    for control in controls.values():
        control.count.return_value = 1
        control.is_visible.return_value = True
        control.get_attribute.return_value = None
    page.locator.side_effect = controls.__getitem__
    values = {controls["#price-0"]: initial, controls["#price-1"]: "250000"}
    monkeypatch.setattr(writer, "_value", lambda control:values[control])
    plan = SimpleNamespace(inputs=(PlannedInput("#price-0", 140000, "price", "price", "int"),
                                   PlannedInput("#price-1", 250000, "price", "price", "int")))
    assert writer._kmong_observed_change(page, command, plan, ({}, {})) is expected
