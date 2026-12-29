"""The narrow native price guard must observe the old and new values exactly."""

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.adapters.browser import writer
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import WriteCommand
from app.ports.types import LinkedDetail, Purpose
from app.services.kmong_reconcile import PRICE, IDENTITY

URL = "https://kmong.com/gig/1011531"
VALUES = ["title", "category1", "category2", "category3", ["package"]]


def make():
    guard = {
        "fields": dict(zip(IDENTITY, VALUES, strict=True)),
        "price": [120000],
        "observed_at": "2026-12-29T00:00:00+00:00",
        "price_proof_version": 1,
    }
    row = {
        "field_id": PRICE,
        "value": [160000],
        "expected_previous": [120000],
        "kmong_price_guard": guard,
    }
    command = WriteCommand(
        7,
        3,
        1,
        LinkedDetail(3, UUID(int=1), URL),
        Purpose.UPDATE,
        14,
        inputs=(row,),
        expected_effects=("EXTERNAL_UPDATE",),
    )
    return guard, command


@pytest.mark.parametrize(
    "mode",
    [
        "before",
        "after",
        "old_mismatch",
        "new_mismatch",
        "incomplete",
        "different_package",
        "boolean_price",
    ],
)
def test_price_editor_rechecks_exact_package_before_and_after(monkeypatch, mode):
    guard, command = make()
    values = deepcopy(guard["fields"])
    after = mode in ("after", "new_mismatch")
    values[PRICE] = [160000] if after else [120000]
    if mode == "old_mismatch":
        values[PRICE] = [140000]
    if mode == "new_mismatch":
        values[PRICE] = [120000]
    if mode == "incomplete":
        values.pop(IDENTITY[-1])
    if mode == "different_package":
        values[IDENTITY[4]] = ["other"]
    if mode == "boolean_price":
        values[PRICE] = [True]
    form = {key: {"state": "present", "value": value} for key, value in values.items()}
    read = Mock(return_value=form)
    monkeypatch.setattr("app.adapters.browser.kmong_detail.read_kmong_price_form", read)
    executor = writer.ReferenceBrowserWriter(
        {}, None, SimpleNamespace(settle_timeout_ms=10)
    )
    expected = mode in ("before", "after")
    assert (
        executor._price_form_matches(Mock(), command, {}, guard, after=after)
        is expected
    )
    assert read.call_count == (2 if expected else 1)


@pytest.mark.parametrize(
    "status,title,categories,expected",
    [
        ("승인 전", "title", True, True),
        ("판매중", "title", True, False),
        ("승인 전", "different", True, False),
        ("승인 전", "title", False, False),
    ],
)
def test_price_owner_list_requires_draft_title_categories(
    monkeypatch, status, title, categories, expected
):
    guard, _ = make()
    row = Mock()
    row.locator.side_effect = lambda selector: selector
    profile = SimpleNamespace(
        list_status_selectors={"registration_status": "#status"},
        item_title_selector="#title",
    )
    monkeypatch.setattr(
        writer, "_value", lambda control: status if control == "#status" else title
    )
    monkeypatch.setattr(
        writer, "_read_kmong_categories", lambda *_: [] if categories else None
    )
    assert (
        writer.ReferenceBrowserWriter._owner_price_guard(row, profile, guard)
        is expected
    )


def test_price_capability_cannot_expand_into_unapproved_inputs_or_materials():
    from dataclasses import replace

    guard, command = make()
    assert writer.ReferenceBrowserWriter._price_guard(command) == guard
    for altered in (
        replace(
            command, inputs=(*command.inputs, {"field_id": "other", "value": "other"})
        ),
        replace(command, materials=({"file_id": "x"},)),
        replace(command, inputs=({**command.inputs[0], "value": [True]},)),
        replace(command, inputs=({**command.inputs[0], "expected_previous": [99999]},)),
        replace(command, purpose=Purpose.CREATE),
    ):
        with pytest.raises(WritePlanRejected):
            writer.ReferenceBrowserWriter._price_guard(altered)


@pytest.mark.parametrize(
    "mode", ["single", "disabled_placeholders", "active_placeholder", "filled_placeholder", "mode_mismatch", "multi", "no_price", "wrong_type", "unstable"]
)
def test_narrow_native_reader_uses_pinned_grade_controls_only(monkeypatch, mode):
    import json
    from pathlib import Path
    from app.adapters.browser import kmong_detail
    from app.adapters.browser.write_plan import execution_selector
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.services.kmong_reconcile import package_witness

    seed = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "app/adapters/platform_seed/references/kmong.json"
        ).read_text(encoding="utf8")
    )
    rules = {
        r.field_id: r
        for s in candidate_rule_sets()
        if s.platform_key == "https://kmong.com"
        for r in s.rules
    }
    name = IDENTITY[-1]
    locators = {}
    for key in (name, PRICE):
        for grade in range(3):
            selector = execution_selector(
                rules[key].binding["locator"].replace("{grade}", str(grade))
            )
            control = Mock()
            control.count.return_value = 1 if grade == 0 else 0
            control.is_visible.return_value = True
            control.is_enabled.return_value = True
            control.input_value.return_value = ""
            control.key = key
            if mode in ("disabled_placeholders", "active_placeholder", "filled_placeholder") and key == PRICE and grade > 0:
                control.count.return_value = 1
                control.is_enabled.return_value = mode == "active_placeholder"
                control.input_value.return_value = "1" if mode == "filled_placeholder" else ""
            if mode == "multi" and grade == 1:
                control.count.return_value = 1
            if mode == "no_price" and key == PRICE and grade == 0:
                control.count.return_value = 0
            locators[selector] = control
    switch = Mock()
    switch.count.return_value = 1
    switch.evaluate.return_value = mode == "mode_mismatch"
    locators["#package-type-switch"] = switch
    locators["css=#package-type-switch"] = switch
    page = Mock()
    page.locator.side_effect = lambda selector: locators[selector]
    seen = []

    def observed(control, kind, key):
        seen.append(key)
        if key == name:
            return "Package"
        if mode == "wrong_type":
            return "120000"
        if mode == "unstable":
            return 120000 + len(seen)
        return 120000

    monkeypatch.setattr(kmong_detail, "_control_value", observed)
    # Deterministic bounded simulated hydration clock, no external site.
    import time

    tick = iter(i / 1000 for i in range(1000))
    monkeypatch.setattr(time, "monotonic", lambda: next(tick))
    form = kmong_detail.read_kmong_price_form(
        page, seed["reference"], "Title", ["A", "B", "C"], 10
    )
    witness = package_witness(form)
    assert (witness is not None) == (mode in ("single", "disabled_placeholders"))
    if witness is not None:
        assert witness["price"] == [120000]
    assert set(seen) <= {name, PRICE}
    assert page.locator.call_count > 0
