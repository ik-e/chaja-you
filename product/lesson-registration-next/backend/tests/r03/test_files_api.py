"""FILE-01: F01 upload grant, F02 authorized read, finalization inside L01/L04/L05 saves."""
import base64
import hashlib
from io import BytesIO
from uuid import UUID, uuid4

import pytest
from app.ports.outcome import CommitOutcome
from app.ports.storage import ObjectStorage
from app.ports.types import OperationType
from PIL import Image
from tests.r03.fakes import FakeStorage
from tests.r03.support import Harness, conforms, mutate

BASE = "https://app.example/api"


def image_bytes(fmt, size=(2, 2)):
    output = BytesIO()
    Image.new("RGB", size).save(output, format=fmt)
    return output.getvalue()


PNG = image_bytes("PNG")
JPEG = image_bytes("JPEG")
MP4 = (24).to_bytes(4, "big") + b"ftypisom" + b"\x00\x00\x02\x00isomiso2"


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "GIF", "WEBP"])
def test_decodes_all_supported_formats(h, user, storage, fmt):
    url, _ = uploaded(h, user, storage, image_bytes(fmt), "image/" + fmt.lower())
    assert create_with(user, url).status_code == 201


def test_pixel_limit_applies_before_promotion(storage):
    h = Harness(env={"MATERIALS_BASE_URL": BASE, "UPLOAD_MAX_PIXELS": "3"}, storage=storage)
    user = h.sign_in()
    url, _ = uploaded(h, user, storage)
    assert create_with(user, url).status_code == 422
    assert not storage.final


def test_mp4_is_accepted_and_finalized_with_video_size_limit(storage):
    h = Harness(env={"MATERIALS_BASE_URL": BASE, "UPLOAD_MAX_VIDEO_BYTES": "64"}, storage=storage)
    user = h.sign_in()
    url, file_id = uploaded(h, user, storage, MP4, "video/mp4")
    assert create_with(user, url).status_code == 201
    assert (user[2], file_id) in storage.final


def test_mp4_over_video_limit_is_rejected_before_grant(storage):
    h = Harness(env={"MATERIALS_BASE_URL": BASE, "UPLOAD_MAX_VIDEO_BYTES": "23"}, storage=storage)
    user = h.sign_in()
    r = grant(user, len(MP4), "video/mp4", sha(MP4))
    assert (r.status_code, r.json()["code"]) == (413, "PAYLOAD_TOO_LARGE")


def test_invalid_mp4_ftyp_box_fails_finalization(h, user, storage):
    invalid = (999).to_bytes(4, "big") + b"ftypisom"
    r = grant(user, len(invalid), "video/mp4", sha(invalid))
    file_id = UUID(r.json()["data"]["file_id"])
    storage.put_staging(user[2], file_id, invalid, "video/mp4")
    result = create_with(user, r.json()["data"]["url"])
    assert (result.status_code, result.json()["code"]) == (422, "FILE_INTEGRITY_FAILED")


def sha(data: bytes) -> str:
    return base64.b64encode(hashlib.sha256(data).digest()).decode()


@pytest.fixture
def storage():
    return FakeStorage()


@pytest.fixture
def h(storage):
    return Harness(env={"MATERIALS_BASE_URL": BASE, "UPLOAD_MAX_BYTES": "1000", "UPLOAD_MAX_VIDEO_BYTES": "500000"}, storage=storage)


@pytest.fixture
def user(h):
    return h.sign_in()


def grant(user, size=len(PNG), media_type="image/png", digest=None):
    client, csrf, _ = user
    return mutate(client, "POST", "/materials/uploads", csrf,
                  json={"size_bytes": size, "media_type": media_type, "sha256": digest or sha(PNG)})


def uploaded(h, user, storage, data=PNG, media_type="image/png"):
    r = grant(user, len(data), media_type, sha(data))
    assert r.status_code == 201, r.text
    file_id = UUID(r.json()["data"]["file_id"])
    storage.put_staging(user[2], file_id, data, media_type)
    return r.json()["data"]["url"], file_id


def create_with(user, url, snapshot="draft"):
    client, csrf, _ = user
    content = {"lesson": {"title": "t"}}
    return mutate(client, "POST", "/lessons", csrf, json={
        "snapshot_type": snapshot, "content": content, "materials": [{"url": url, "targets": [f"/{snapshot}/lesson"]}]})


def test_fake_storage_satisfies_port(storage):
    assert isinstance(storage, ObjectStorage)


# ---------------- F01 ----------------

def test_f01_issues_owner_scoped_grant_with_stable_url(h, user, storage):
    r = grant(user)
    assert r.status_code == 201
    conforms("F01", r)
    data = r.json()["data"]
    assert data["url"] == f"{BASE}/materials/{data['file_id']}"
    assert storage.grants == [(user[2], UUID(data["file_id"]), len(PNG), "image/png", sha(PNG), 300)]
    assert h.db.state.operations[-1].action != "F01"  # telemetry only: no business record
    assert not [o for o in h.db.state.operations if o.action in ("F01", "F02")]


@pytest.mark.parametrize("kw,status,code", [
    ({"media_type": "application/x-msdownload"}, 415, "UNSUPPORTED_MEDIA_TYPE"),
    ({"size": 1001}, 413, "PAYLOAD_TOO_LARGE"),
    ({"digest": "abc"}, 400, "BAD_REQUEST"),
])
def test_f01_rejections(h, user, kw, status, code):
    r = grant(user, **kw)
    assert (r.status_code, r.json()["code"]) == (status, code)
    conforms("F01", r)


def test_f01_requires_csrf(h, user):
    client, _, _ = user
    r = mutate(client, "POST", "/materials/uploads", None, json={"size_bytes": 1, "media_type": "image/png", "sha256": sha(PNG)})
    assert r.status_code == 403


def test_f01_storage_failure_is_503(h, user, storage):
    storage.unavailable = True
    assert grant(user).status_code == 503


def test_f01_without_storage_is_503():
    h = Harness(env={"MATERIALS_BASE_URL": BASE})
    assert grant(h.sign_in()).status_code == 503


# ---------------- finalization in saves ----------------

def test_l01_finalizes_uploaded_material(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    r = create_with(user, url)
    assert r.status_code == 201
    assert (user[2], file_id) in storage.final
    lesson = h.db.state.lessons[UUID(r.json()["data"]["lesson_id"])]
    assert lesson.materials == [{"url": url, "targets": ["/draft/lesson"]}]
    assert h.db.lock_log[-1][:2] == [("account", user[2]), ("file", user[2], file_id)]


def test_not_uploaded_material_is_conflict(h, user, storage):
    r = grant(user)
    r2 = create_with(user, r.json()["data"]["url"])
    assert (r2.status_code, r2.json()["code"]) == (409, "CONFLICT")
    assert h.db.state.lessons == {}


@pytest.mark.parametrize("data,declared_type,declared_sha", [
    (JPEG[:-12], "image/jpeg", None),
    (PNG[:8], "image/png", None),
    (PNG, "image/png", sha(b"other")),        # checksum mismatch
    (JPEG, "image/png", None),                # decoded type differs from declared
    (PNG + b"x" * 2000, "image/png", None),   # beyond configured size limit
])
def test_integrity_failures_are_422(h, user, storage, data, declared_type, declared_sha):
    r = grant(user)
    file_id = UUID(r.json()["data"]["file_id"])
    storage.put_staging(user[2], file_id, data, declared_type, declared_sha)
    r2 = create_with(user, r.json()["data"]["url"])
    assert (r2.status_code, r2.json()["code"]) == (422, "FILE_INTEGRITY_FAILED")
    assert (user[2], file_id) not in storage.final and h.db.state.lessons == {}


def test_existing_different_final_is_integrity_failure(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    storage.promote_outcome = CommitOutcome.NOT_COMMITTED
    assert create_with(user, url).json()["code"] == "FILE_INTEGRITY_FAILED"


def test_unknown_promotion_is_mutation_unknown_and_saves_nothing(h, user, storage):
    url, _ = uploaded(h, user, storage)
    storage.promote_outcome = CommitOutcome.UNKNOWN
    r = create_with(user, url)
    assert (r.status_code, r.json()["code"]) == (503, "MUTATION_UNKNOWN")
    assert h.db.state.lessons == {}


def test_retry_reuses_existing_final(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    storage.final[(user[2], file_id)] = storage.staging[(user[2], file_id)]
    assert create_with(user, url).status_code == 201
    assert storage.promotions == []


def test_already_attached_material_is_not_refinalized(h, user, storage):
    url, _ = uploaded(h, user, storage)
    lid = create_with(user, url).json()["data"]["lesson_id"]
    storage.promotions.clear()
    client, csrf, _ = user
    r = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf,
               json={"content": {"lesson": {"title": "x"}}, "materials": [{"url": url, "targets": ["/latest/lesson"]}]})
    assert r.status_code == 200 and storage.promotions == []


@pytest.mark.parametrize("suffix", ["not-a-uuid", "550E8400-E29B-41D4-A716-446655440000", "550e8400-e29b-41d4-a716-446655440000/x",
                                    "550e8400-e29b-41d4-a716-446655440000?v=1"])
def test_malformed_or_alias_internal_url_is_rejected(h, user, suffix):
    r = create_with(user, f"{BASE}/materials/{suffix}")
    assert (r.status_code, r.json()["code"]) == (422, "UNPROCESSABLE")


def test_foreign_owned_file_is_not_attachable(h, user, storage):
    other = h.sign_in(h.new_client(), sub="google-sub-2")
    url, _ = uploaded(h, other, storage)
    assert create_with(user, url).status_code == 409


def test_external_url_needs_no_storage(h, user, storage):
    assert create_with(user, "https://cdn.example/a.png").status_code == 201
    assert storage.promotions == []


# ---------------- F02 ----------------

def test_f02_redirects_owner_to_short_lived_url(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    create_with(user, url)
    r = user[0].get(f"/materials/{file_id}")
    assert r.status_code == 303
    assert r.headers["location"].startswith("https://downloads.example/") and r.headers["cache-control"] == "no-store"


def test_f02_unattached_upload_is_404(h, user, storage):
    _, file_id = uploaded(h, user, storage)
    r = user[0].get(f"/materials/{file_id}")
    assert (r.status_code, r.json()["code"]) == (404, "NOT_FOUND")
    conforms("F02", r)


def test_f02_reference_only_in_retired_lesson_is_404(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    lid = create_with(user, url).json()["data"]["lesson_id"]
    client, csrf, _ = user
    mutate(client, "DELETE", f"/lessons/{lid}", csrf)
    assert client.get(f"/materials/{file_id}").status_code == 404


def test_f02_other_account_is_404(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    create_with(user, url)
    other_client, _, _ = h.sign_in(h.new_client(), sub="google-sub-2")
    assert other_client.get(f"/materials/{file_id}").status_code == 404


def test_f02_missing_final_object_is_404(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    create_with(user, url)
    storage.final.clear()
    assert user[0].get(f"/materials/{file_id}").status_code == 404


def test_f02_storage_failure_is_503(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    create_with(user, url)
    storage.unavailable = True
    assert user[0].get(f"/materials/{file_id}").status_code == 503


def test_f02_does_not_log_signed_url_into_operations(h, user, storage):
    url, file_id = uploaded(h, user, storage)
    create_with(user, url)
    user[0].get(f"/materials/{file_id}")
    assert "downloads.example" not in repr(h.db.state.operations)
    assert not [o for o in h.db.state.operations if o.type == OperationType.REQUEST and o.action == "F02"]


def test_f02_requires_session(h):
    assert h.client.get(f"/materials/{uuid4()}").status_code == 401


def test_account_grant_budget_429_is_scoped_and_expires(storage):
    from datetime import timedelta
    h = Harness(env={"MATERIALS_BASE_URL": BASE, "UPLOAD_GRANT_BUDGET_BYTES": "100"}, storage=storage)
    user = h.sign_in()
    other = h.sign_in(h.new_client(), sub="other")
    assert grant(user, 100).status_code == 201
    rejected = grant(user, 1)
    assert rejected.status_code == 429
    conforms("F01", rejected)
    assert len(storage.grants) == 1
    assert grant(other, 100).status_code == 201
    h.clock.now += timedelta(seconds=300)
    assert grant(user, 100).status_code == 201


def test_f02_native_media_read_bypasses_only_release_header_not_authorization(storage):
    from app.main import _install_release_fence

    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _install_release_fence(h.app, "release-new")
    user = h.sign_in()
    user[0].headers["X-Client-Release"] = "release-new"
    url, file_id = uploaded(h, user, storage)
    assert create_with(user, url).status_code == 201
    del user[0].headers["X-Client-Release"]
    path = f"/materials/{file_id}"
    result = user[0].get(path)
    assert result.status_code == 303
    assert result.headers["cache-control"] == "no-store"
    assert result.headers["location"].startswith("https://downloads.example/")
    assert h.new_client().get(path).status_code == 401
    other, _, _ = h.sign_in(h.new_client(), sub="other-qa-account")
    assert other.get(path).status_code == 404
    assert user[0].post("/materials/uploads").status_code == 409
    assert user[0].delete(path).status_code == 409

def test_original_filename_survives_upload_save_reopen_and_snapshot_edits(h, user, storage):
    client, csrf, account_id = user
    cover, file_id = uploaded(h, user, storage)
    detail, _ = uploaded(h, user, storage, JPEG, "image/jpeg")
    video, _ = uploaded(h, user, storage, MP4, "video/mp4")
    draft = {"lesson": {"title": "t"}}
    assets = [
        {"url": cover, "targets": ["/draft/lesson"], "purpose": "cover_image", "original_filename": "poster_updated.png"},
        {"url": detail, "targets": ["/draft/lesson"], "purpose": "detail_image"},
        {"url": video, "targets": ["/draft/lesson"], "purpose": "intro_video", "original_filename": "Dokdo.mp4"},
    ]
    result = mutate(client, "POST", "/lessons", csrf, json={"snapshot_type": "draft", "content": draft, "materials": assets})
    assert result.status_code == 201, result.text
    lesson_id = result.json()["data"]["lesson_id"]
    assert (account_id, file_id) in storage.final
    read = client.get(f"/lessons/{lesson_id}")
    conforms("L03", read)
    assert read.json()["data"]["materials"] == assets
    latest = [{**m, "targets": ["/latest/lesson"]} for m in assets]
    save = mutate(client, "PUT", f"/lessons/{lesson_id}/latest", csrf, json={"content": draft, "materials": latest})
    assert save.status_code == 200, save.text
    # A legacy client omits the metadata during a later save; do not erase the known name.
    old_payload = [{k: v for k, v in m.items() if k != "original_filename"} for m in latest]
    save = mutate(client, "PUT", f"/lessons/{lesson_id}/latest", csrf, json={"content": draft, "materials": old_payload})
    assert save.status_code == 200, save.text
    actual = client.get(f"/lessons/{lesson_id}").json()["data"]["materials"]
    assert actual == [{**m, "targets": ["/draft/lesson", "/latest/lesson"]} for m in assets]
    other = h.sign_in(h.new_client(), sub="other-name-test")
    assert other[0].get(f"/lessons/{lesson_id}").status_code == 404


@pytest.mark.parametrize("bad_name", ["../poster.png", r"C:\fakepath\poster.png", "poster\n.png", ".", "..", "", "x"*256])
def test_invalid_original_filename_is_rejected_before_save(h, user, storage, bad_name):
    client, csrf, _ = user
    url, _ = uploaded(h, user, storage)
    material = {"url": url, "targets": ["/draft/lesson"], "purpose": "cover_image", "original_filename": bad_name}
    r = mutate(client, "POST", "/lessons", csrf, json={"snapshot_type": "draft", "content": {"lesson": {"title": "t"}}, "materials": [material]})
    assert r.status_code == 400, r.text
    assert not storage.final


def test_original_filename_cannot_be_asserted_for_an_external_url(h, user, storage):
    client, csrf, _ = user
    material = {"url": "https://cdn.example/remote.png", "targets": ["/draft/lesson"], "original_filename": "guessed.png"}
    r = mutate(client, "POST", "/lessons", csrf, json={"snapshot_type": "draft", "content": {"lesson": {"title": "t"}}, "materials": [material]})
    assert r.status_code == 422, r.text
