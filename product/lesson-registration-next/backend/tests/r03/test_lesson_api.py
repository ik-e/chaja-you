"""L01–L07 against OpenAPI 17.5, SERVICE-API-DETAILED 레슨, MODULE-INTERFACES L1–L7, Operations V03 mutation evidence."""
from dataclasses import replace
from uuid import UUID, uuid4

import pytest
from app.ports.types import OperationType
from app.services.operations.digest import canonical_digest
from tests.r03.support import Harness, conforms, mutate

U1, U2 = "https://cdn.example/1.png", "https://cdn.example/2.png"
DRAFT = {"lesson": {"title": "초안 제목"}}
LATEST = {"lesson": {"title": "확정 제목"}, "profile": {"headline": "강사"}}


@pytest.fixture
def h():
    return Harness()


@pytest.fixture
def user(h):
    return h.sign_in()


def create(h, user, snapshot="draft", content=None, materials=None):
    client, csrf, _ = user
    body = {"snapshot_type": snapshot, "content": DRAFT if content is None else content, "materials": materials or []}
    return mutate(client, "POST", "/lessons", csrf, json=body)


def lesson_id(r):
    return r.json()["data"]["lesson_id"]


def records(h, type=None, action=None):
    return [r for r in h.db.state.operations if (type is None or r.type == type) and (action is None or r.action == action)]


# ---------------- L01 ----------------

def test_l01_creates_draft_lesson(h, user):
    r = create(h, user)
    assert r.status_code == 201
    conforms("L01", r)
    lid = lesson_id(r)
    assert r.headers["location"] == f"/lessons/{lid}"
    row = h.db.state.lessons[UUID(lid)]
    assert (row.draft, row.latest, row.applied, row.materials, row.account_id) == (DRAFT, None, None, [], user[2])


def test_common_public_video_reference_save_without_external_access(h,user):
    from app.services.lesson.materials import partition_optional_materials
    urls=["https://video.example.com/watch/abc","https://player.vimeo.com/video/123456"]
    materials=[{"url":urls[0],"targets":["/latest/lesson"],"purpose":"intro_video"}]
    r=create(h,user,"latest",LATEST,materials)
    assert r.status_code==201, r.text
    lid=lesson_id(r)
    client, csrf, _=user
    materials.append({"url":urls[1],"targets":["/latest/lesson"],"purpose":"intro_video"})
    r=mutate(client,"PUT",f"/lessons/{lid}/latest",csrf,json={"content":LATEST,"materials":materials})
    assert r.status_code==200, r.text
    assert [m["url"] for m in h.db.state.lessons[UUID(lid)].materials]==urls
    for homepage in ("https://kmong.com","https://soomgo.com","https://prompie.com","https://hiphopplaya.com"):
        selected, omitted=partition_optional_materials(materials,homepage)
        assert selected==[] and [m["url"] for m in omitted]==urls
    for bad in ("https://video.example.com/watch/abc?token=secret","https://127.0.0.1/a","https://u:p@video.example.com/a","http://video.example.com/a"):
        assert create(h,user,"latest",LATEST,[{"url":bad,"targets":["/latest/lesson"],"purpose":"intro_video"}]).status_code in (400,422)

def test_l01_records_mutation_evidence_with_digest(h, user):
    lid = lesson_id(create(h, user))
    req = records(h, OperationType.REQUEST, "L01")[0]
    res = h.db.operations.find_by_first_ref(req.id, OperationType.RESPONSE)[0]
    assert req.data["input"] == {"snapshot_type": "draft"}
    assert res.data["result"] == {"lesson_id": lid, "mutation": "confirmed", "snapshot": "draft",
                                  "content_digest": canonical_digest(DRAFT), "materials_digest": canonical_digest([])}
    assert "초안 제목" not in repr(h.db.state.operations)


def test_l01_latest_requires_meaningful_value(h, user):
    r = create(h, user, "latest", {"lesson": {}})
    assert (r.status_code, r.json()["code"]) == (422, "UNPROCESSABLE")
    conforms("L01", r)
    assert create(h, user, "latest", LATEST).status_code == 201


def test_l01_structurally_invalid_content_is_400(h, user):
    r = create(h, user, "draft", {"lesson": {"unknown_field": "x"}})
    assert (r.status_code, r.json()["code"]) == (400, "BAD_REQUEST")


def test_l01_material_pointer_must_target_created_snapshot(h, user):
    r = create(h, user, "draft", DRAFT, [{"url": U1, "targets": ["/latest/lesson"]}])
    assert (r.status_code, r.json()["code"]) == (422, "UNPROCESSABLE")


def test_l01_material_pointer_must_resolve(h, user):
    r = create(h, user, "draft", DRAFT, [{"url": U1, "targets": ["/draft/profile"]}])
    assert r.status_code == 422
    assert create(h, user, "draft", DRAFT, [{"url": U1, "targets": ["/draft/lesson"]}]).status_code == 201


def test_l01_requires_session_and_csrf(h, user):
    client, _, _ = user
    r = mutate(client, "POST", "/lessons", None, json={"snapshot_type": "draft", "content": {}, "materials": []})
    assert r.status_code == 403
    anon = h.new_client()
    assert mutate(anon, "POST", "/lessons", "x", json={"snapshot_type": "draft", "content": {}, "materials": []}).status_code == 401


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 201), (["unknown_lost"], 503), (["not_committed"], 503)])
def test_l01_commit_outcomes(h, user, script, status):
    h.db.commit_script = script
    r = create(h, user)
    assert r.status_code == status
    assert (len(h.db.state.lessons) == 1) is (status == 201)


# ---------------- L02 / L03 ----------------

def test_l02_lists_own_active_lessons_with_title_rule(h, user):
    client, csrf, _ = user
    a = lesson_id(create(h, user, "draft", DRAFT))
    b = lesson_id(create(h, user, "latest", LATEST))
    mutate(client, "PUT", f"/lessons/{b}/draft", csrf, json={"content": DRAFT, "materials": []})
    r = client.get("/lessons")
    assert r.status_code == 200
    conforms("L02", r)
    items = {i["lesson_id"]: i for i in r.json()["data"]}
    assert items[a] == {"lesson_id": a, "title": "초안 제목", "snapshots": ["draft"], "observations": []}
    assert items[b]["title"] == "확정 제목" and items[b]["snapshots"] == ["draft", "latest"]


def test_l02_hides_other_accounts_and_retired(h, user):
    mine = lesson_id(create(h, user))
    other = h.sign_in(h.new_client(), sub="google-sub-2")
    lesson_id(create(h, other))
    client, csrf, _ = user
    gone = lesson_id(create(h, user))
    mutate(client, "DELETE", f"/lessons/{gone}", csrf)
    assert [i["lesson_id"] for i in client.get("/lessons").json()["data"]] == [mine]


def test_l02_empty_list(h, user):
    r = user[0].get("/lessons")
    assert r.json()["data"] == []


def test_l03_returns_all_snapshots_without_record_id(h, user):
    client, _, account_id = user
    lid = UUID(lesson_id(create(h, user, "latest", LATEST)))
    row = h.db.state.lessons[lid]
    h.db.state.lessons[lid] = replace(row, applied=[{"platform_id": 2, "url": "https://x.example/9", "record_id": 77,
                                                      "content": LATEST}])
    r = client.get(f"/lessons/{lid}")
    assert r.status_code == 200
    conforms("L03", r)
    data = r.json()["data"]
    assert data["applied"] == [{"platform_id": 2, "url": "https://x.example/9", "content": LATEST}]
    assert (data["draft"], data["latest"], data["materials"], data["observations"]) == (None, LATEST, [], [])
    assert "record_id" not in r.text


def test_l03_foreign_missing_or_retired_is_404(h, user):
    other = h.sign_in(h.new_client(), sub="google-sub-2")
    foreign = lesson_id(create(h, other))
    client, csrf, _ = user
    assert client.get(f"/lessons/{foreign}").status_code == 404
    assert client.get(f"/lessons/{uuid4()}").status_code == 404
    lid = lesson_id(create(h, user))
    mutate(client, "DELETE", f"/lessons/{lid}", csrf)
    r = client.get(f"/lessons/{lid}")
    assert (r.status_code, r.json()["code"]) == (404, "NOT_FOUND")
    conforms("L03", r)


def test_l03_invalid_uuid_is_400(h, user):
    assert user[0].get("/lessons/not-a-uuid").status_code == 400


# ---------------- L04 / L05 ----------------

def test_l04_replaces_draft_and_only_draft_pointers(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user, "latest", LATEST, [{"url": U1, "targets": ["/latest/lesson"]}]))
    mutate(client, "PUT", f"/lessons/{lid}/draft", csrf,
           json={"content": DRAFT, "materials": [{"url": U1, "targets": ["/draft/lesson"]}, {"url": U2, "targets": []}]})
    r = mutate(client, "PUT", f"/lessons/{lid}/draft", csrf,
               json={"content": {"lesson": {"title": "새 초안"}}, "materials": []})
    assert r.status_code == 200 and r.json()["data"] is None
    conforms("L04", r)
    row = h.db.state.lessons[UUID(lid)]
    assert row.draft == {"lesson": {"title": "새 초안"}} and row.latest == LATEST
    assert row.materials == [{"url": U1, "targets": ["/latest/lesson"]}, {"url": U2, "targets": []}]


def test_l04_records_prior_digest(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    mutate(client, "PUT", f"/lessons/{lid}/draft", csrf, json={"content": {"lesson": {"title": "v2"}}, "materials": []})
    res = records(h, OperationType.RESPONSE)[-1]
    assert res.data["result"]["prior_content_digest"] == canonical_digest(DRAFT)
    assert res.data["result"]["content_digest"] == canonical_digest({"lesson": {"title": "v2"}})


def test_l04_foreign_lesson_is_404(h, user):
    other = h.sign_in(h.new_client(), sub="google-sub-2")
    foreign = lesson_id(create(h, other))
    client, csrf, _ = user
    r = mutate(client, "PUT", f"/lessons/{foreign}/draft", csrf, json={"content": DRAFT, "materials": []})
    assert r.status_code == 404


def test_l05_requires_meaningful_latest(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    r = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf, json={"content": {"lesson": {}}, "materials": []})
    assert (r.status_code, r.json()["code"]) == (422, "UNPROCESSABLE")
    conforms("L05", r)
    ok = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf, json={"content": LATEST, "materials": []})
    assert ok.status_code == 200
    assert h.db.state.lessons[UUID(lid)].latest == LATEST and h.db.state.lessons[UUID(lid)].draft == DRAFT


def test_l05_rejects_pointer_into_draft(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    r = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf,
               json={"content": LATEST, "materials": [{"url": U1, "targets": ["/draft/lesson"]}]})
    assert r.status_code == 422


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 200), (["unknown_lost"], 503), (["not_committed"], 503)])
def test_l05_commit_outcomes_apply_to_latest_snapshot(h, user, script, status):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    h.db.commit_script = script
    content = {"lesson": {"title": "latest v2"}}
    response = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf,
                      json={"content": content, "materials": []})
    assert response.status_code == status
    assert (h.db.state.lessons[UUID(lid)].latest == content) is (status == 200)


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 200), (["unknown_lost"], 503)])
def test_l04_commit_outcomes(h, user, script, status):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    h.db.commit_script = script
    r = mutate(client, "PUT", f"/lessons/{lid}/draft", csrf, json={"content": {"lesson": {"title": "v2"}}, "materials": []})
    assert r.status_code == status


# ---------------- L06 ----------------

def test_l06_retires_and_preserves_snapshots(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    r = mutate(client, "DELETE", f"/lessons/{lid}", csrf)
    assert r.status_code == 200 and r.json()["data"] is None
    conforms("L06", r)
    row = h.db.state.lessons[UUID(lid)]
    assert row.retired_at is not None and row.draft == DRAFT
    assert mutate(client, "DELETE", f"/lessons/{lid}", csrf).status_code == 404


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 200), (["unknown_lost"], 503), (["not_committed"], 503)])
def test_l06_commit_outcomes_preserve_or_retire_lesson_atomically(h, user, script, status):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    h.db.commit_script = script
    response = mutate(client, "DELETE", f"/lessons/{lid}", csrf)
    assert response.status_code == status
    row = h.db.state.lessons[UUID(lid)]
    assert (row.retired_at is not None) is (status == 200)
    if status == 503:
        assert response.json()["code"] == "UNAVAILABLE"


# ---------------- L07 ----------------

def test_l07_removes_draft_and_its_pointers(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user, "latest", LATEST, [{"url": U1, "targets": ["/latest/lesson"]}]))
    mutate(client, "PUT", f"/lessons/{lid}/draft", csrf,
           json={"content": DRAFT, "materials": [{"url": U1, "targets": ["/draft/lesson"]}]})
    r = mutate(client, "DELETE", f"/lessons/{lid}/draft", csrf)
    assert r.status_code == 200
    conforms("L07", r)
    row = h.db.state.lessons[UUID(lid)]
    assert row.draft is None and row.materials == [{"url": U1, "targets": ["/latest/lesson"]}]


def test_l07_missing_draft_is_noop_success(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user, "latest", LATEST))
    r = mutate(client, "DELETE", f"/lessons/{lid}/draft", csrf)
    assert r.status_code == 200
    assert records(h, OperationType.RESPONSE)[-1].data["result"]["mutation"] == "no_op"


def test_l07_only_draft_is_conflict(h, user):
    client, csrf, _ = user
    lid = lesson_id(create(h, user))
    r = mutate(client, "DELETE", f"/lessons/{lid}/draft", csrf)
    assert (r.status_code, r.json()["code"]) == (409, "CONFLICT")
    conforms("L07", r)
    assert h.db.state.lessons[UUID(lid)].draft == DRAFT


def test_l07_missing_foreign_and_retired_lessons_are_not_found(h, user):
    client, csrf, _ = user
    missing = str(uuid4())
    assert mutate(client, "DELETE", f"/lessons/{missing}/draft", csrf).status_code == 404

    other = h.sign_in(h.new_client(), sub="google-sub-l07-foreign")
    foreign_id = lesson_id(create(h, other))
    assert mutate(client, "DELETE", f"/lessons/{foreign_id}/draft", csrf).status_code == 404

    retired_id = lesson_id(create(h, user))
    assert mutate(client, "DELETE", f"/lessons/{retired_id}", csrf).status_code == 200
    assert mutate(client, "DELETE", f"/lessons/{retired_id}/draft", csrf).status_code == 404


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 200), (["unknown_lost"], 503), (["not_committed"], 503)])
def test_l07_commit_outcomes_remove_draft_only_when_committed(h, user, script, status):
    client, csrf, _ = user
    lid = lesson_id(create(h, user, "latest", LATEST))
    mutate(client, "PUT", f"/lessons/{lid}/draft", csrf,
           json={"content": DRAFT, "materials": []})
    h.db.commit_script = script
    response = mutate(client, "DELETE", f"/lessons/{lid}/draft", csrf)
    assert response.status_code == status
    assert (h.db.state.lessons[UUID(lid)].draft is None) is (status == 200)
