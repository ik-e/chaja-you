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
VALUES = [
    "title",
    "category1",
    "category2",
    "category3",
    ["package"],
    ["details"],
    [30],
    [0],
    [60],
    [4],
    [True],
]


def make():
    guard = {
        "fields": dict(zip(IDENTITY, VALUES, strict=True)),
        "price": [120000],
        "observed_at": "2026-12-29T00:00:00+00:00",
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
    monkeypatch.setattr("app.adapters.browser.kmong_detail.read_kmong_form", read)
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
