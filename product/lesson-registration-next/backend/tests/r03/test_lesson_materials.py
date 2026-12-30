"""L7 scoped material merge and pointer resolution (SERVICE-API-DETAILED L04/L05 자료 범위, DB V12 valid_material_targets)."""
import pytest

from app.services.lesson.materials import (
    MaterialError, merge_snapshot_materials, pointer_resolves, remove_snapshot_pointers, validate_material_targets,
)

U1, U2, U3 = "https://cdn.example/1.png", "https://cdn.example/2.png", "https://cdn.example/3.png"
ROW = {
    "draft": {"lesson": {"packages": [{"name": "a"}], "title": "t"}, "profile": {}},
    "latest": {"lesson": {}, "a/b": {}},
    "applied": [{"platform_id": 1, "url": "https://x.example/1", "record_id": 3, "content": {"lesson": {}}}],
}


@pytest.mark.parametrize("pointer,ok", [
    ("/draft/lesson", True),
    ("/draft/profile", True),
    ("/draft/lesson/packages/0", True),
    ("/draft/lesson/title", False),          # string, not object
    ("/draft/lesson/packages/1", False),     # out of range
    ("/draft/lesson/packages/01", False),    # leading zero
    ("/latest/profile", False),              # missing
    ("/applied/0/content/lesson", True),
    ("/applied/1/content/lesson", False),
])
def test_pointer_resolves_to_existing_object(pointer, ok):
    assert pointer_resolves(ROW, pointer) is ok


def test_pointer_escapes_are_decoded():
    row = {"draft": {"lesson": {"a/b": {}, "c~d": {}}}, "latest": None, "applied": None}
    assert pointer_resolves(row, "/draft/lesson/a~1b") and pointer_resolves(row, "/draft/lesson/c~0d")


def test_merge_replaces_only_the_saved_snapshot_pointers():
    existing = [{"url": U1, "targets": ["/draft/lesson", "/latest/lesson"]}, {"url": U2, "targets": []}]
    merged = merge_snapshot_materials(existing, [{"url": U3, "targets": ["/draft/profile"]}], "draft")
    assert merged == [{"url": U1, "targets": ["/latest/lesson"]}, {"url": U2, "targets": []},
                      {"url": U3, "targets": ["/draft/profile"]}]


def test_merge_adds_pointers_to_existing_url_entry():
    existing = [{"url": U1, "targets": ["/latest/lesson"]}]
    merged = merge_snapshot_materials(existing, [{"url": U1, "targets": ["/draft/lesson"]}], "draft")
    assert merged == [{"url": U1, "targets": ["/latest/lesson", "/draft/lesson"]}]


def test_merge_allows_new_unlinked_material():
    assert merge_snapshot_materials([], [{"url": U1, "targets": []}], "latest") == [{"url": U1, "targets": []}]


def test_merge_preserves_applied_pointers():
    existing = [{"url": U1, "targets": ["/applied/0/content/lesson", "/latest/lesson"]}]
    assert merge_snapshot_materials(existing, [], "latest") == [{"url": U1, "targets": ["/applied/0/content/lesson"]}]


@pytest.mark.parametrize("requested", [
    [{"url": U1, "targets": ["/latest/lesson"]}],               # other snapshot
    [{"url": U1, "targets": ["/applied/0/content/lesson"]}],    # applied is never client-editable
    [{"url": U1, "targets": []}, {"url": U1, "targets": ["/draft/lesson"]}],  # duplicate url
])
def test_merge_rejects_out_of_scope_requests(requested):
    with pytest.raises(MaterialError):
        merge_snapshot_materials([], requested, "draft")


def test_remove_snapshot_pointers_keeps_entries():
    existing = [{"url": U1, "targets": ["/draft/lesson", "/latest/lesson"]}, {"url": U2, "targets": ["/draft/profile"]}]
    assert remove_snapshot_pointers(existing, "draft") == [{"url": U1, "targets": ["/latest/lesson"]},
                                                          {"url": U2, "targets": []}]


def test_validate_targets_rejects_dangling_pointer():
    with pytest.raises(MaterialError):
        validate_material_targets([{"url": U1, "targets": ["/latest/profile"]}], ROW)
    validate_material_targets([{"url": U1, "targets": ["/draft/lesson", "/applied/0/content/lesson"]}], ROW)


def test_confirmed_kmong_create_records_only_transferred_cover_and_detail_images():
    from app.services.lesson.materials import confirmed_kmong_create_materials
    from app.services.kmong_delta import unchanged_media
    materials = [
        {"url": U1, "purpose": "cover_image", "targets": ["/latest/lesson"]},
        {"url": U2, "purpose": "detail_image", "targets": ["/latest/lesson"]},
        {"url": U3, "purpose": "intro_video", "targets": ["/draft/lesson"]},
    ]
    basis = {"material_files": [{"url": U1}, {"url": U2}], "plan_items": [
        {"field_id": "KMONG-P08.2-F03", "binding": {"locator": 'css=#MAIN_GALLERY input[type="file"]'}, "value": [U1]},
        {"field_id": "KMONG-P08.2-F04", "binding": {"locator": 'css=#IMAGE_GALLERY input[type="file"]'}, "value": [U2]},
    ]}
    result = confirmed_kmong_create_materials(materials, basis, 0)
    assert unchanged_media(result, 0)
    assert all('/applied/0/content/lesson' in entry['targets'] for entry in result[:2])
    assert result[2] == materials[2] and len(materials[0]['targets']) == 1
    basis['material_files'] = [{"url": U1}]
    result = confirmed_kmong_create_materials(materials, basis, 0)
    assert not unchanged_media(result, 0) and result[1] == materials[1]
