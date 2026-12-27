import base64
import hashlib
import json
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

import pytest
from playwright.sync_api import Error as PlaywrightError
from app.adapters.browser.write_plan import PlannedInput, WritePlanRejected, compile_write_plan, resolve_kmong_edit_url
from app.adapters.browser.writer import (
    ReferenceBrowserWriter, _apply_input, _pinned_file_payload, _template_matches,
    kmong_create_list_readback, _verify_saved_input,
)
from app.ports.external import EffectState, WriteCommand
from app.ports.types import CreateTarget, ExternalDetail, LinkedDetail, Purpose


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


def test_kmong_linked_update_only_selects_temporary_save():
    seed = Path(__file__).parents[2] / "app/adapters/platform_seed/references/kmong.json"
    reference = json.loads(seed.read_text(encoding="utf-8"))["reference"]
    command = WriteCommand(
        41, 9, 3,
        LinkedDetail(7, UUID("11111111-1111-4111-8111-111111111111"), "https://kmong.com/gig/123"),
        Purpose.UPDATE, reference["version"], expected_effects=("EXTERNAL_UPDATE",),
    )
    with pytest.raises(WritePlanRejected, match="reference_page_url_parameter_unresolved"):
        compile_write_plan(command, reference)

    for page in reference["pages"]:
        page["items"] = [
            item for item in page["items"]
            if item["locator"].get("fixed") != "text=임시 저장하기"
        ]
    with pytest.raises(WritePlanRejected, match="reference_operation_missing"):
        compile_write_plan(command, reference)


def test_kmong_edit_url_is_bound_to_linked_gig_and_unique_category_path():
    linked = "https://kmong.com/gig/123"
    valid = "https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702"
    assert resolve_kmong_edit_url(linked, [
        valid.replace("/123?", "/124?"), valid.replace("kmong.com/", "example.test/"), valid,
    ]) == valid
    for bad in ([valid.replace("/123?", "/124?")], [valid, valid.replace("150702", "150703")]):
        with pytest.raises(WritePlanRejected):
            resolve_kmong_edit_url(linked, bad)


def test_kmong_category_readback_requires_current_own_list_reference():
    seed = Path(__file__).parents[2] / "app/adapters/platform_seed/references/kmong.json"
    reference = json.loads(seed.read_text(encoding="utf-8"))["reference"]
    fields = {f"KMONG-P07-F0{n}" for n in range(1, 5)}
    assert kmong_create_list_readback(reference, fields)
    reference["pages"] = [page for page in reference["pages"] if page["page_url"] != "https://kmong.com/my-gigs"]
    assert not kmong_create_list_readback(reference, fields)


def test_upload_uses_bytes_verified_against_approved_material():
    file_id = UUID("11111111-1111-4111-8111-111111111111")
    approved = b"fixture"
    digest = base64.b64encode(hashlib.sha256(approved).digest()).decode()
    command = WriteCommand(41, 9, 3, ExternalDetail(7, "https://kmong.com/gig/123"),
                           Purpose.UPDATE, 3, materials=({"file_id": str(file_id), "sha256": digest},))
    url = f"https://example.test/materials/{file_id}"

    class Upload:
        def count(self):
            return 1

        def is_enabled(self):
            return True

        def evaluate(self, script):
            return len(self.files) if "files.length" in script else True

        def set_input_files(self, files):
            self.files = files

    upload = Upload()

    class Page:
        def locator(self, selector):
            return upload

    def fetch(owner, requested_file):
        assert (owner, requested_file) == (3, file_id)
        return {"name": "fixture.jpg", "mimeType": "image/jpeg", "buffer": approved}

    field = PlannedInput("css=input[type=file]", (url,), "upload", kind="file[]")
    assert _apply_input(Page(), field, lambda ref: _pinned_file_payload(command, ref, fetch))
    assert upload.files[0]["buffer"] == approved
    with pytest.raises(ValueError, match="differ"):
        _pinned_file_payload(command, url, lambda *_: {"buffer": b"changed"})


def test_browser_material_grant_is_bound_to_claim_owner_and_lifetime():
    from types import SimpleNamespace
    from fastapi import HTTPException
    from app.adapters.browser.file_transfer import MaterialTransfer

    file_id = UUID("11111111-1111-4111-8111-111111111111")
    digest = base64.b64encode(hashlib.sha256(b"photo").digest()).decode()
    requests = []

    class Storage:
        def stat_final(self, owner, requested):
            assert (owner, requested) == (3, file_id)
            return SimpleNamespace(sha256=digest, size_bytes=5, media_type="image/jpeg", version_id="v1")

        def read_final_bytes(self, owner, requested, version, limit):
            requests.append((owner, requested, version, limit))
            return b"photo"

    command = WriteCommand(41, 9, 3, ExternalDetail(7, "https://kmong.com/gig/123"),
                           Purpose.UPDATE, 3, materials=({"file_id": str(file_id), "sha256": digest},))
    token = "fixture-token-that-is-long-enough"
    transfer = MaterialTransfer(Storage(), token)
    with transfer.open(command) as ticket:
        with pytest.raises(HTTPException):
            transfer.respond(f"Bearer {token}", ticket, 42, file_id)
        with pytest.raises(HTTPException):
            transfer.respond("Bearer wrong", ticket, 41, file_id)
        assert transfer.respond(f"Bearer {token}", ticket, 41, file_id).body == b"photo"
    with pytest.raises(HTTPException):
        transfer.respond(f"Bearer {token}", ticket, 41, file_id)
    assert requests == [(3, file_id, "v1", 5)]


def test_saved_attachment_readback_requires_exact_names_and_count():
    class Controls:
        def __init__(self, values):
            self.values = values

        def count(self):
            return len(self.values)

        def nth(self, index):
            return Controls([self.values[index]])

        def is_visible(self):
            return True

        def evaluate(self, expression):
            return "span" if "tagName" in expression else False

        def get_attribute(self, _):
            return None

        def inner_text(self):
            return self.values[0]

    class Page:
        def __init__(self, values):
            self.values = values

        def locator(self, _):
            return Controls(self.values)

    assets = {"asset-a": "one.jpg", "asset-b": "two.jpg"}
    assert _verify_saved_input(Page(["one.jpg", "two.jpg"]), "css=.name", list(assets), assets)
    assert not _verify_saved_input(Page(["one.jpg"]), "css=.name", list(assets), assets)
    assert not _verify_saved_input(Page(["two.jpg", "one.jpg"]), "css=.name", list(assets), assets)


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
    assert plan.inputs[0].selector == 'css=[placeholder="title"]'
    assert all_inputs[0]["binding"]["locator"] == "placeholder=title"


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


@pytest.mark.parametrize(("http_status", "expected_reason"), [
    (200, None), (401, "auth_required"), (403, "access_unavailable"),
    (404, "page_unavailable"), (410, "page_unavailable"),
    (429, "access_unavailable"), (500, "platform_unreachable"), (503, "platform_unreachable"),
])
def test_kmong_create_uses_existing_context_and_confirms_own_list_readback(http_status, expected_reason):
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
    reference["write_verification"] = {
        "CREATE": {
            "fields": {
                ("title" if index == 0 else f"category-{index}"): {"fixed": selector}
                for index, selector in enumerate(fields)
            }
        }
    }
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

    fields[0] = 'css=[placeholder="title"]'

    class Response:
        status = http_status

    class Locator:
        def __init__(self, selector, page):
            assert not selector.startswith("placeholder=")
            self.selector, self.page = selector, page

        def count(self):
            if self.selector == fields[2] and fields[1] not in self.page.values:
                return 0
            if self.selector == fields[3] and fields[2] not in self.page.values:
                return 0
            return 1

        def wait_for(self, state="visible", timeout=None):
            if state == "visible" and self.count() != 1:
                raise PlaywrightError("dependent category control not visible yet")

        def nth(self, _):
            return self

        def is_visible(self):
            return self.count() == 1

        def is_enabled(self):
            if self.selector == fields[2]:
                return fields[1] in self.page.values
            if self.selector == fields[3]:
                return fields[2] in self.page.values
            if self.selector == 'role=button[name="다음"]':
                return len(self.page.values) == 4
            return True

        def evaluate(self, _):
            if "tiptap.ProseMirror" in _:
                return False
            if "closest('button" in _:
                return self.selector in fields[1:]
            if self.selector == fields[0]:
                return "input"
            if self.selector in fields[1:]:
                return "button"
            return "button" if self.selector == 'role=button[name="다음"]' else "h3"

        def fill(self, value):
            self.page.values[self.selector] = value

        def get_attribute(self, _):
            return None

        def input_value(self):
            return self.page.values.get(self.selector, '')

        def inner_text(self):
            return self.page.values.get(self.selector, "피아노 레슨 안내")

        def click(self):
            if self.selector == 'role=button[name="다음"]':
                self.page.url = result_url
            else:
                self.page.open_selector = self.selector

        def get_by_role(self, role, name, exact=False):
            return self.page.option_locator(role, name, exact)

        def locator(self, selector):
            if selector.startswith("xpath=ancestor-or-self"):
                return self
            return Locator(selector, self.page)

        def get_by_text(self, value, exact=False):
            class Selected:
                def wait_for(inner, **_):
                    assert inner.count() == 1

                def count(inner):
                    return int(exact and self.page.values.get(self.selector) == value)

                def is_visible(inner):
                    return inner.count() == 1

            return Selected()

        def evaluate_all(self, _):
            return ["https://kmong.com/gig/123"]

    class Page:
        def __init__(self):
            self.url = ""
            self.values = {}
            self.open_selector = None

        def goto(self, url, **_):
            self.url = url
            return Response()

        def locator(self, selector):
            return Locator(selector, self)

        def get_by_role(self, role, name, exact=False):
            return self.option_locator(role, name, exact)

        def option_locator(self, role, name, exact=False):
            class Option:
                def count(inner):
                    return int(role == "button" and self.open_selector is not None)

                def wait_for(inner, **_):
                    assert inner.count() == 1

                def is_visible(inner):
                    return inner.count() == 1

                def is_enabled(inner):
                    return inner.count() == 1

                def click(inner):
                    self.values[self.open_selector] = name
                    self.open_selector = None

                def inner_text(inner):
                    return name

            return Option()

        def wait_for_timeout(self, _):
            pass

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
        type("Settings", (), {"navigation_timeout_ms": 1000, "settle_timeout_ms": 1000})(),
        enabled=True,
    ).execute(command, reference)

    if expected_reason is not None:
        assert result.effect is EffectState.NOT_REACHED
        assert result.reason_code == expected_reason
        assert result.failure_stage.value == "page_access"
        assert not result.effects and not result.observed
        return

    assert result.effect is EffectState.CONFIRMED
    assert result.url == "https://kmong.com/gig/123"
    assert [field.field_id for field in result.observed] == [
        "title", "category-1", "category-2", "category-3"
    ]
    assert [field.value for field in result.observed] == [
        "피아노 레슨 안내", "choice-1", "choice-2", "choice-3"
    ]


def test_kmong_create_stops_before_navigation_when_result_readback_is_not_grounded():
    page_url = "https://kmong.com/my-gigs/new"
    reference = _reference(
        [
            _item(
                "placeholder=title",
                {"type": "INPUT", "value_type": "string"},
            ),
            _item(
                'role=button[name="다음"]',
                {
                    "type": "CLICK",
                    "to": "https://kmong.com/my-gigs/edit/{gigId}",
                    "effect": {"operation": "CREATE"},
                },
            ),
        ]
    )
    reference["pages"][0]["page_url"] = page_url
    command = WriteCommand(
        41,
        9,
        3,
        CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")),
        Purpose.CREATE,
        1,
        inputs=(
            {
                "field_id": "title",
                "value": "피아노 레슨 안내",
                "binding": {
                    "page_url": page_url,
                    "locator_kind": "fixed",
                    "locator": "placeholder=title",
                },
            },
        ),
        expected_effects=("EXTERNAL_CREATE",),
    )

    class Opener:
        def __call__(self, *_):
            raise AssertionError("unverified create must stop before opening a browser")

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
        type("Settings", (), {"navigation_timeout_ms": 1000, "settle_timeout_ms": 1000})(),
        enabled=True,
    ).execute(command, reference)
    assert result.effect is EffectState.NOT_REACHED
    assert result.reason_code == "reference_result_readback_missing"
    assert result.failure_stage.value == "browser_creation"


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


def test_kmong_read_editor_accepts_exact_plain_owner_url_but_writer_does_not():
    from app.adapters.browser.write_plan import resolve_kmong_read_edit_url

    linked = "https://kmong.com/gig/123"
    editor = "https://kmong.com/my-gigs/edit/123"
    assert resolve_kmong_read_edit_url(linked, [editor]) == editor
    with pytest.raises(WritePlanRejected):
        resolve_kmong_edit_url(linked, [editor])
    for bad in (editor.replace("/123", "/124"), editor + "?unexpected=1",
                editor.replace("kmong.com", "example.test")):
        with pytest.raises(WritePlanRejected):
            resolve_kmong_read_edit_url(linked, [bad])


def test_kmong_video_upload_identity_is_response_path_not_original_name():
    from app.adapters.browser.writer import _video_filename, _video_names_match

    body = {"originalName": "clip.mp4", "path": "/uploads/abc123.mp4"}
    assert _video_filename(body, ["abc123.mp4"], []) == "abc123.mp4"
    assert _video_filename(body, ["other.mp4"], []) is None
    assert _video_filename({"fileName": "abc123.mp4"}, ["abc123.mp4"], []) is None
    assert _video_filename({**body, "path": "/uploads/abc.jpg"}, ["abc123.mp4"], []) is None
    assert _video_filename({"originalName": "stored.mp4", "path": "/uploads"}, ["stored.mp4"], []) == "stored.mp4"
    assert _video_filename(body, ["old.mp4", "abc123.mp4"], ["old.mp4"]) == "abc123.mp4"
    assert _video_filename(body, ["other.mp4", "abc123.mp4"], ["old.mp4"]) is None

    from app.adapters.browser.writer import _video_gallery_names

    class Gallery:
        def __init__(self, text, count=1):
            self.text = text
            self.n = count
        def locator(self, _): return self
        def count(self): return self.n
        def inner_text(self): return self.text

    assert _video_gallery_names(Gallery("Video\n(0/6)\nMP4"), "x") == []
    assert _video_names_match(Gallery("Video\n(1/6)\nMP4\n1\nabc123.mp4"), "x", ["abc123.mp4"])
    assert _video_names_match(Gallery("Video (2/6)\n1\nabc123.mp4\n2\nother.mp4"), "x", ["abc123.mp4", "other.mp4"])
    assert not _video_names_match(Gallery("Video (1/6)\nold.mp4"), "x", ["abc123.mp4"])
    assert not _video_names_match(Gallery("Video (1/6)\nabc123.mp4\nextra.mp4"), "x", ["abc123.mp4"])
    assert not _video_names_match(Gallery("Video (1/6)\nabc123.mp4", count=2), "x", ["abc123.mp4"])
    assert not _video_names_match(Gallery("Video (2/6)\nabc123.mp4\nabc123.mp4"), "x", ["abc123.mp4", "abc123.mp4"])
    assert not _video_names_match(Gallery("Video\nabc123.mp4"), "x", ["abc123.mp4"])


def test_kmong_single_video_upload_matches_native_response_and_gallery_without_drag_class():
    from contextlib import contextmanager
    from types import SimpleNamespace
    from app.adapters.browser.writer import _upload_kmong_video, _video_names_match
    from app.adapters.browser.write_plan import KMONG_VIDEO_READBACK

    class Page:
        def __init__(self, name="stored.mp4"):
            self.name = name
            self.uploaded = False
            self.calls = 0
        def locator(self, selector):
            assert selector in {KMONG_VIDEO_READBACK, "css=#VIDEO_GALLERY input[type=file]"}
            return self
        def count(self): return 1
        def scroll_into_view_if_needed(self, **_): pass
        def inner_text(self):
            return "Video\n(1/6)\nMP4\n1\n" + self.name if self.uploaded else "Video\n(0/6)\nMP4"
        def set_input_files(self, payload, **_):
            assert payload["mimeType"] == "video/mp4"
            self.calls += 1
            self.uploaded = True
        @contextmanager
        def expect_response(self, predicate, **_):
            response = SimpleNamespace(
                url="https://kmong.com/api/gig-module/v1/gig-modules/forms/VIDEO_GALLERY/files",
                request=SimpleNamespace(method="POST"), ok=True, status=200,
                json=lambda: {"originalName":"clip.mp4", "path":"/uploads/stored.mp4"},
            )
            assert predicate(response)
            yield SimpleNamespace(value=response)
        def wait_for_timeout(self, _): pass

    page = Page()
    item = SimpleNamespace(value=("material",), selector="css=#VIDEO_GALLERY input[type=file]")
    uploaded = {}
    assert _upload_kmong_video(page, item, KMONG_VIDEO_READBACK,
                               lambda _: {"name":"clip.mp4","mimeType":"video/mp4","buffer":b"fixture"},
                               uploaded, 500)
    assert uploaded == {"material":"stored.mp4"} and page.calls == 1
    assert _video_names_match(page, KMONG_VIDEO_READBACK, ["stored.mp4"])
    # Readback must reject an old article with the wrong saved identity.
    assert not _video_names_match(page, KMONG_VIDEO_READBACK, ["old.mp4"])
    # A pre-existing item is not implicitly replaced.
    assert not _upload_kmong_video(page, item, KMONG_VIDEO_READBACK,
                                   lambda _: {"mimeType":"video/mp4","buffer":b"fixture"},
                                   {}, 500)
    assert page.calls == 1
