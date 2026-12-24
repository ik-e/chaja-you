import json
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

import pytest

from app.adapters.browser.write_plan import WritePlanRejected, compile_write_plan
from app.adapters.browser.writer import ReferenceBrowserWriter, _template_matches
from app.ports.external import EffectState, WriteCommand
from app.ports.types import CreateTarget, ExternalDetail, Purpose


def _command(purpose, inputs=(), version=1):
    return WriteCommand(
        41,
        9,
        3,
        ExternalDetail(7, "https://example.test/listing/123"),
        purpose,
        version,
        inputs=inputs,
        expected_effects=(f"EXTERNAL_{purpose.value}",),
    )


def _reference(items, version=1):
    return {
        "version": version,
        "pages": [{"page_url": "https://example.test/edit/123", "items": items}],
    }


def _item(locator, *actions):
    return {"locator": {"fixed": locator}, "actions": list(actions)}


def test_compile_maps_approved_input_and_effect_to_reference():
    reference = _reference(
        [
            _item('css=input[name="title"]', {"type": "INPUT", "value_type": "string"}),
            _item(
                "css=button.save",
                {
                    "type": "CLICK",
                    "to": "https://example.test/listing/123",
                    "effect": {"operation": "UPDATE"},
                },
            ),
        ]
    )
    command = _command(
        Purpose.UPDATE,
        (
            {
                "field_id": "title",
                "value": "Piano lesson",
                "binding": {
                    "page_url": "https://example.test/edit/123",
                    "locator_kind": "fixed",
                    "locator": 'css=input[name="title"]',
                },
            },
        ),
    )

    plan = compile_write_plan(command, reference)

    assert (plan.operation, plan.page_url, plan.effect_selector) == (
        "UPDATE",
        "https://example.test/edit/123",
        "css=button.save",
    )
    assert [(row.selector, row.value, row.field_id) for row in plan.inputs] == [
        ('css=input[name="title"]', "Piano lesson", "title")
    ]


@pytest.mark.parametrize(
    "reference,reason",
    [
        (
            _reference(
                [
                    _item(
                        "css=button.save",
                        {"type": "CLICK", "effect": {"operation": "UPDATE"}},
                    )
                ],
                2,
            ),
            "reference_version_mismatch",
        ),
        (
            _reference(
                [
                    _item(
                        "css=button.save",
                        {"type": "CLICK", "effect": {"operation": "DELETE"}},
                    )
                ]
            ),
            "reference_operation_missing",
        ),
    ],
)
def test_compile_rejects_stale_or_missing_operation(reference, reason):
    with pytest.raises(WritePlanRejected) as error:
        compile_write_plan(_command(Purpose.UPDATE), reference)
    assert error.value.reason == reason


def test_compile_rejects_ambiguous_reference_paths_without_field_route():
    reference = _reference(
        [
            _item(
                "css=button.save-a",
                {"type": "CLICK", "effect": {"operation": "CREATE"}},
            ),
            _item(
                "css=button.save-b",
                {"type": "CLICK", "effect": {"operation": "CREATE"}},
            ),
        ]
    )
    with pytest.raises(WritePlanRejected, match="reference_operation_ambiguous"):
        compile_write_plan(_command(Purpose.CREATE), reference)


@pytest.mark.parametrize(("minimum", "required"), [(0, False), (1, True)])
def test_create_array_count_minimum_distinguishes_optional_and_required(
    minimum, required
):
    reference = _reference(
        [
            _item(
                "css=input[type=file]",
                {
                    "type": "INPUT",
                    "value_type": "file[]",
                    "constraints": [
                        {"kind": "array_count", "value": {"min": minimum, "max": 4}}
                    ],
                },
            ),
            _item(
                "css=button.save",
                {
                    "type": "CLICK",
                    "to": "https://example.test/listing/123",
                    "effect": {"operation": "CREATE"},
                },
            ),
        ]
    )
    if required:
        with pytest.raises(WritePlanRejected, match="required_create_input_missing"):
            compile_write_plan(_command(Purpose.CREATE), reference)
    else:
        assert compile_write_plan(_command(Purpose.CREATE), reference).inputs == ()


def test_compile_does_not_guess_platform_record_id_for_reference_url_template():
    reference = _reference(
        [
            _item(
                "css=button.save",
                {
                    "type": "CLICK",
                    "to": "https://example.test/item/{id}",
                    "effect": {"operation": "UPDATE"},
                },
            ),
        ]
    )
    reference["pages"][0]["page_url"] = "https://example.test/edit/{id}"
    with pytest.raises(
        WritePlanRejected, match="reference_page_url_parameter_unresolved"
    ):
        compile_write_plan(_command(Purpose.UPDATE), reference)


def test_kmong_create_requires_title_and_all_three_reference_categories():
    page_url = "https://kmong.com/my-gigs/new"
    fields = [
        "placeholder=title",
        "text=1차 카테고리",
        "text=2차 카테고리",
        "text=3차 카테고리",
    ]
    items = [
        _item(
            selector,
            {
                "type": "INPUT",
                "value_type": "string",
                "constraints": [{"kind": "value_required", "value": True}],
            },
        )
        for selector in fields
    ]
    items.append(
        _item(
            'role=button[name="다음"]',
            {
                "type": "CLICK",
                "to": "https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}",
                "effect": {"operation": "CREATE"},
            },
        )
    )
    reference = _reference(items)
    reference["pages"][0]["page_url"] = page_url
    title_only = (
        {
            "field_id": "title",
            "value": "피아노 레슨 안내",
            "binding": {
                "page_url": page_url,
                "locator_kind": "fixed",
                "locator": fields[0],
            },
        },
    )
    with pytest.raises(WritePlanRejected, match="required_create_input_missing"):
        compile_write_plan(_command(Purpose.CREATE, title_only), reference)

    all_inputs = tuple(
        {
            "field_id": f"field-{index}",
            "value": f"choice-{index}",
            "binding": {
                "page_url": page_url,
                "locator_kind": "fixed",
                "locator": selector,
            },
        }
        for index, selector in enumerate(fields)
    )
    plan = compile_write_plan(_command(Purpose.CREATE, all_inputs), reference)
    assert plan.result_url and "{gigId}" in plan.result_url


def test_result_url_template_matches_only_concrete_path_values():
    template = "https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}"
    assert _template_matches(
        template,
        "https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507",
    )
    assert not _template_matches(
        template,
        "https://other.test/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507",
    )


def test_kmong_create_uses_existing_context_and_confirms_own_list_readback():
    page_url = "https://kmong.com/my-gigs/new"
    result_url = "https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702"
    fields = [
        "placeholder=title",
        "text=1차 카테고리",
        "text=2차 카테고리",
        "text=3차 카테고리",
    ]
    items = [
        _item(
            selector,
            {
                "type": "INPUT",
                "value_type": "string",
                "constraints": [{"kind": "value_required", "value": True}],
            },
        )
        for selector in fields
    ]
    items.append(
        _item(
            'role=button[name="다음"]',
            {
                "type": "CLICK",
                "to": "https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}",
                "effect": {"operation": "CREATE"},
            },
        )
    )
    reference = _reference(items)
    reference["pages"][0]["page_url"] = page_url
    inputs = tuple(
        {
            "field_id": "title" if index == 0 else f"category-{index}",
            "value": "피아노 레슨 안내" if index == 0 else f"choice-{index}",
            "destination": "title" if index == 0 else f"category-{index}",
            "binding": {
                "page_url": page_url,
                "locator_kind": "fixed",
                "locator": selector,
            },
        }
        for index, selector in enumerate(fields)
    )
    command = WriteCommand(
        41,
        9,
        3,
        CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")),
        Purpose.CREATE,
        1,
        inputs=inputs,
        expected_effects=("EXTERNAL_CREATE",),
    )

    class Response:
        status = 200

    class Locator:
        def __init__(self, selector, page):
            self.selector, self.page = selector, page

        def count(self):
            return 1

        def nth(self, _):
            return self

        def is_visible(self):
            return True

        def is_enabled(self):
            return True

        def evaluate(self, _):
            return "input" if self.selector in fields else "h3"

        def fill(self, value):
            self.page.values[self.selector] = value

        def input_value(self):
            return self.page.values[self.selector]

        def inner_text(self):
            return "피아노 레슨 안내"

        def click(self):
            self.page.url = result_url

        def locator(self, selector):
            return Locator(selector, self.page)

        def evaluate_all(self, _):
            return ["https://kmong.com/gig/123"]

    class Page:
        def __init__(self):
            self.url = ""
            self.values = {}

        def goto(self, url, **_):
            self.url = url
            return Response()

        def locator(self, selector):
            return Locator(selector, self)

        @contextmanager
        def expect_navigation(self, **_):
            yield

    class Context:
        def __init__(self):
            self.page = Page()

        def set_default_navigation_timeout(self, _):
            pass

        def set_default_timeout(self, _):
            pass

        def route(self, *_):
            pass

        def new_page(self):
            return self.page

        def close(self):
            pass

    class Opener:
        def __call__(self, *_):
            return Context()

    from app.adapters.browser.profile import ReadProfile

    profile = ReadProfile(
        7,
        "https://kmong.com",
        "/my-gigs",
        None,
        "css=.login",
        list_path="/my-gigs",
        list_item_selector="css=.listing",
        item_link_selector="css=a",
        item_title_selector="css=.title",
        item_url_template="https://kmong.com/gig/{gigId}",
    )
    result = ReferenceBrowserWriter(
        {7: profile},
        Opener(),
        type("Settings", (), {"navigation_timeout_ms": 1000})(),
        enabled=True,
    ).execute(command, reference)

    assert result.effect is EffectState.CONFIRMED
    assert result.url == "https://kmong.com/gig/123"
    assert result.observed[0].field_id == "title"


def test_all_seed_references_have_explicit_crud_effect_or_are_reported_absent():
    root = (
        Path(__file__).parents[2] / "app" / "adapters" / "platform_seed" / "references"
    )
    seen = set()
    for path in root.glob("*.json"):
        reference = json.loads(path.read_text(encoding="utf-8"))["reference"]
        operations = {
            action.get("effect", {}).get("operation")
            for page in reference["pages"]
            for item in page["items"]
            for action in item.get("actions", [])
            if isinstance(action.get("effect"), dict)
        }
        for operation in operations:
            if operation in {"CREATE", "UPDATE", "DELETE"}:
                # Compilation must select a path or explicitly reject ambiguity; it never silently
                # chooses a page for a platform with multiple forms.
                command = _command(Purpose(operation), version=reference["version"])
                try:
                    plan = compile_write_plan(command, reference)
                except WritePlanRejected as error:
                    assert error.reason in {
                        "reference_operation_ambiguous",
                        "reference_page_url_parameter_unresolved",
                        "reference_result_url_parameter_unresolved",
                        "required_create_input_missing",
                    }, (path.name, operation, error.reason)
                else:
                    assert plan.operation == operation
                seen.add((path.stem, operation))
    assert len(seen) >= 12
