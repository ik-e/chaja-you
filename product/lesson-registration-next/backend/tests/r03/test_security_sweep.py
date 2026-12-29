"""Route-wide guards: every protected route rejects the same way, and storage faults never leak detail."""

import hashlib
import uuid

import pytest

from app.ports.repositories import RepositoryUnavailable
from tests.r03.support import ORIGIN, mutate
from tests.r03.test_external_read import accept, database_clock, setup  # noqa: F401 (autouse fixture)
from tests.r03.test_work_admission import prepped

LESSON = str(uuid.uuid4())
CONTENT = {"lesson": {"title": "x"}}
ROUTES = [
    ("GET", "/account", None),
    ("DELETE", "/account", None),
    ("PATCH", "/account/settings", {"background_access": True}),
    ("GET", "/lessons", None),
    ("POST", "/lessons", {"snapshot_type": "draft", "content": CONTENT, "materials": []}),
    ("GET", f"/lessons/{LESSON}", None),
    ("DELETE", f"/lessons/{LESSON}", None),
    ("PUT", f"/lessons/{LESSON}/draft", {"content": CONTENT, "materials": []}),
    ("DELETE", f"/lessons/{LESSON}/draft", None),
    ("PUT", f"/lessons/{LESSON}/latest", {"content": CONTENT, "materials": []}),
    (
        "POST",
        "/materials/uploads",
        {"size_bytes": 1, "media_type": "image/png", "sha256": hashlib.sha256(b"x").hexdigest()},
    ),
    ("GET", f"/materials/{LESSON}", None),
    ("GET", "/platforms", None),
    (
        "POST",
        "/preparations",
        {"operation": "DELETE", "targets": [{"platform_id": 1, "lesson_id": LESSON}]},
    ),
    ("POST", "/external-targets/observe", {"targets": [{"platform_id": 1}]}),
    ("GET", "/works/1", None),
    (
        "POST",
        "/executions",
        {"preparation_id": 1, "targets": [{"platform_id": 1, "lesson_id": LESSON}]},
    ),
    (
        "POST",
        "/imports",
        {
            "work_id": 1,
            "targets": [{"platform_id": 1, "url": "https://platform.invalid/x", "lesson_id": None}],
        },
    ),
]
MUTATING = [route for route in ROUTES if route[0] != "GET"]


def call(client, method, path, body, csrf=None, origin=ORIGIN):
    return mutate(client, method, path, csrf, origin=origin, json=body)


@pytest.mark.parametrize(("method", "path", "body"), ROUTES)
def test_every_protected_route_requires_a_session(method, path, body):
    harness, *_ = setup()
    response = call(harness.new_client(), method, path, body)
    assert (response.status_code, response.json()["code"], response.json()["data"]) == (
        401,
        "AUTH_REQUIRED",
        None,
    )


@pytest.mark.parametrize(("method", "path", "body"), MUTATING)
@pytest.mark.parametrize("origin", [ORIGIN, "https://evil.example", None])
def test_every_mutating_route_requires_csrf_and_a_trusted_origin(method, path, body, origin):
    harness, client, csrf, account, browser = setup()
    token = None if origin == ORIGIN else csrf
    response = call(client, method, path, body, csrf=token, origin=origin)
    assert (response.status_code, response.json()["code"]) == (403, "CSRF_INVALID")


@pytest.mark.parametrize(("method", "path", "body"), ROUTES)
def test_storage_outage_is_503_without_internal_detail(method, path, body):
    harness, client, csrf, account, browser = setup()
    harness.db.fail_on_enter = RepositoryUnavailable("host=10.0.0.5 password=hunter2")
    response = call(client, method, path, body, csrf=csrf)
    assert (response.status_code, response.json()["code"]) == (503, "UNAVAILABLE")
    assert "10.0.0.5" not in response.text and "hunter2" not in response.text


def test_another_accounts_resources_are_indistinguishable_from_missing_ones():
    harness, owner, owner_csrf, owner_id, browser = setup()
    lesson_id, prepared = prepped(harness, owner, owner_csrf, owner_id)
    work_id = accept(owner, owner_csrf).json()["data"]["work_id"]
    other, csrf, _ = harness.sign_in(harness.new_client(), sub="google-sub-2")
    missing_lesson, missing_work = str(uuid.uuid4()), 999_999

    def probes(lesson, work, preparation):
        return [
            other.get(f"/lessons/{lesson}"),
            mutate(
                other,
                "PUT",
                f"/lessons/{lesson}/draft",
                csrf,
                json={"content": CONTENT, "materials": []},
            ),
            mutate(
                other,
                "PUT",
                f"/lessons/{lesson}/latest",
                csrf,
                json={"content": CONTENT, "materials": []},
            ),
            mutate(other, "DELETE", f"/lessons/{lesson}/draft", csrf),
            mutate(other, "DELETE", f"/lessons/{lesson}", csrf),
            other.get(f"/works/{work}"),
            mutate(
                other,
                "POST",
                "/executions",
                csrf,
                json={
                    "preparation_id": preparation,
                    "targets": [{"platform_id": 1, "lesson_id": lesson}],
                },
            ),
            mutate(
                other,
                "POST",
                "/imports",
                csrf,
                json={
                    "work_id": work,
                    "targets": [
                        {"platform_id": 1, "url": "https://platform.invalid/x", "lesson_id": None}
                    ],
                },
            ),
            mutate(
                other,
                "POST",
                "/external-targets/observe",
                csrf,
                json={"targets": [{"platform_id": 1, "lesson_id": lesson}]},
            ),
        ]

    def shape(response):
        body = response.json()
        return response.status_code, body["code"], body["message"]

    foreign = probes(str(lesson_id), work_id, prepared["preparation_id"])
    absent = probes(missing_lesson, missing_work, 999_999)
    assert [shape(r) for r in foreign] == [shape(r) for r in absent]
    assert all(r.status_code in (404, 422) for r in foreign)
    assert owner.get(f"/lessons/{lesson_id}").status_code == 200
