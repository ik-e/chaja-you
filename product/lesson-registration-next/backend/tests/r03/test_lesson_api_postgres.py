"""L01-L07 HTTP integration against disposable PostgreSQL databases."""
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
import psycopg
from fastapi.testclient import TestClient

from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.config import load_settings
from app.main import create_app
from app.ports.types import LessonRow
from app.services.container import Services
from app.services.identity.service import IdentityService
from tests.r05.conftest import pg_conninfo

ORIGIN = "https://testserver"
ENV = {
    "TRUSTED_ORIGINS": ORIGIN,
    "SESSION_SECRET": "postgres-lesson-test-session-secret-48-bytes",
    "GOOGLE_CLIENT_ID": "test-client",
    "CONSENT_POLICY_VERSION": "postgres-test-policy",
}
DRAFT = {"lesson": {"title": "draft-v1"}}
LATEST = {"lesson": {"title": "latest-v1"}}


@pytest.fixture
def lesson_api(pg_conninfo):
    settings = load_settings(ENV)
    factory = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=pg_conninfo))
    services = Services(uow_factory=factory, google_verifier=None)
    with factory() as uow:
        account = uow.accounts.create(f"lesson-api-{uuid4().hex}")
        assert account is not None and uow.commit().value == "committed"
    token, csrf = IdentityService(services, settings).codec.issue(account.id, datetime.now(UTC))
    app = create_app(settings, services)
    with TestClient(app, base_url=ORIGIN, raise_server_exceptions=False) as client:
        client.cookies.set("session", token, domain="testserver.local", path="/")
        client.cookies.set("XSRF-TOKEN", csrf, domain="testserver.local", path="/")
        yield client, factory, services, settings, account.id, token, csrf


def mutate(client, method, path, csrf, **kwargs):
    headers = {"Origin": ORIGIN}
    if csrf is not None:
        headers["X-CSRF-Token"] = csrf
    return client.request(method, path, headers=headers, **kwargs)


def make_user(factory, services, settings):
    with factory() as uow:
        account = uow.accounts.create(f"lesson-foreign-{uuid4().hex}")
        assert account is not None and uow.commit().value == "committed"
    token, csrf = IdentityService(services, settings).codec.issue(account.id, datetime.now(UTC))
    client = TestClient(services_app(services, settings), base_url=ORIGIN, raise_server_exceptions=False)
    client.cookies.set("session", token, domain="testserver.local", path="/")
    client.cookies.set("XSRF-TOKEN", csrf, domain="testserver.local", path="/")
    return client, account.id, csrf


def services_app(services, settings):
    return create_app(settings, services)


def create_lesson(client, csrf, snapshot="draft", content=None):
    return mutate(client, "POST", "/lessons", csrf,
                  json={"snapshot_type": snapshot, "content": content or DRAFT, "materials": []})


def test_l01_l07_round_trip_persists_each_lesson_transition_in_postgres(lesson_api):
    client, factory, _, _, account_id, _, csrf = lesson_api

    created = create_lesson(client, csrf)
    assert created.status_code == 201
    lesson_id = UUID(created.json()["data"]["lesson_id"])
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.draft == DRAFT and row.latest is None and row.retired_at is None

    assert client.get("/lessons").json()["data"][0]["lesson_id"] == str(lesson_id)
    assert client.get(f"/lessons/{lesson_id}").json()["data"]["draft"] == DRAFT

    draft_v2 = {"lesson": {"title": "draft-v2"}}
    assert mutate(client, "PUT", f"/lessons/{lesson_id}/draft", csrf,
                  json={"content": draft_v2, "materials": []}).status_code == 200
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.draft == draft_v2 and row.latest is None

    latest_v2 = {"lesson": {"title": "latest-v2"}}
    assert mutate(client, "PUT", f"/lessons/{lesson_id}/latest", csrf,
                  json={"content": latest_v2, "materials": []}).status_code == 200
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.draft == draft_v2 and row.latest == latest_v2
    detail = client.get(f"/lessons/{lesson_id}").json()["data"]
    assert detail["draft"] == draft_v2 and detail["latest"] == latest_v2

    assert mutate(client, "DELETE", f"/lessons/{lesson_id}/draft", csrf).status_code == 200
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.draft is None and row.latest == latest_v2

    assert mutate(client, "DELETE", f"/lessons/{lesson_id}", csrf).status_code == 200
    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.retired_at is not None and row.latest == latest_v2
    assert client.get("/lessons").json()["data"] == []
    assert client.get(f"/lessons/{lesson_id}").status_code == 404


def test_l01_l04_l05_l06_l07_validation_errors_leave_postgres_state_unchanged(lesson_api):
    client, factory, _, _, account_id, _, csrf = lesson_api

    invalid_create = create_lesson(client, csrf, content={"lesson": {"unknown_field": "x"}})
    assert invalid_create.status_code == 400
    invalid_latest_create = create_lesson(client, csrf, snapshot="latest", content={"lesson": {}})
    assert invalid_latest_create.status_code == 422
    created = create_lesson(client, csrf)
    lesson_id = UUID(created.json()["data"]["lesson_id"])

    assert mutate(client, "PUT", f"/lessons/{lesson_id}/latest", csrf,
                  json={"content": {"lesson": {}}, "materials": []}).status_code == 422
    assert mutate(client, "PUT", f"/lessons/{uuid4()}/draft", csrf,
                  json={"content": DRAFT, "materials": []}).status_code == 404
    assert mutate(client, "DELETE", f"/lessons/{lesson_id}/draft", csrf).status_code == 409
    assert mutate(client, "DELETE", f"/lessons/{uuid4()}", csrf).status_code == 404
    assert mutate(client, "PUT", f"/lessons/{lesson_id}/draft", None,
                  json={"content": DRAFT, "materials": []}).status_code == 403

    with factory() as uow:
        row = uow.lessons.get(lesson_id, account_id)
        assert row.draft == DRAFT and row.latest is None and row.retired_at is None
        assert len(uow.lessons.list_active(account_id)) == 1


def test_l02_l03_l04_l05_l06_and_l07_enforce_account_ownership_in_postgres(lesson_api):
    client, factory, services, settings, account_id, _, csrf = lesson_api
    foreign_client, foreign_id, foreign_csrf = make_user(factory, services, settings)
    created = create_lesson(foreign_client, foreign_csrf)
    foreign_lesson_id = UUID(created.json()["data"]["lesson_id"])

    assert client.get("/lessons").json()["data"] == []
    assert client.get(f"/lessons/{foreign_lesson_id}").status_code == 404
    assert mutate(client, "PUT", f"/lessons/{foreign_lesson_id}/draft", csrf,
                  json={"content": DRAFT, "materials": []}).status_code == 404
    assert mutate(client, "PUT", f"/lessons/{foreign_lesson_id}/latest", csrf,
                  json={"content": LATEST, "materials": []}).status_code == 404
    assert mutate(client, "DELETE", f"/lessons/{foreign_lesson_id}/draft", csrf).status_code == 404
    assert mutate(client, "DELETE", f"/lessons/{foreign_lesson_id}", csrf).status_code == 404

    with factory() as uow:
        row = uow.lessons.get(foreign_lesson_id, foreign_id)
        assert row.draft == DRAFT and row.latest is None and row.retired_at is None
        assert uow.lessons.list_active(account_id) == []


def test_l01_postgres_commit_failure_leaves_no_lesson_or_operation(lesson_api):
    client, factory, _, _, account_id, _, csrf = lesson_api
    with psycopg.connect(factory.settings.conninfo, autocommit=True) as connection:
        connection.execute("""
            CREATE CONSTRAINT TRIGGER lesson_api_fail_insert
            AFTER INSERT ON chajayou.lessons DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION lab.fail_at_commit()
        """)
    try:
        response = create_lesson(client, csrf)
        assert response.status_code == 503
        with factory() as uow:
            assert uow.lessons.list_active(account_id) == []
            assert uow.operations.find_requests(account_id, "L01", {}) == []
    finally:
        with psycopg.connect(factory.settings.conninfo, autocommit=True) as connection:
            connection.execute("DROP TRIGGER IF EXISTS lesson_api_fail_insert ON chajayou.lessons")


def test_l04_postgres_commit_failure_preserves_existing_snapshot(lesson_api):
    client, factory, _, _, account_id, _, csrf = lesson_api
    created = create_lesson(client, csrf)
    lesson_id = UUID(created.json()["data"]["lesson_id"])
    with psycopg.connect(factory.settings.conninfo, autocommit=True) as connection:
        connection.execute("""
            CREATE CONSTRAINT TRIGGER lesson_api_fail_update
            AFTER UPDATE ON chajayou.lessons DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION lab.fail_at_commit()
        """)
    try:
        response = mutate(client, "PUT", f"/lessons/{lesson_id}/draft", csrf,
                          json={"content": {"lesson": {"title": "uncommitted"}}, "materials": []})
        assert response.status_code == 503
        with factory() as uow:
            row = uow.lessons.get(lesson_id, account_id)
            assert row.draft == DRAFT and row.latest is None
            assert uow.operations.find_requests(account_id, "L04", {}) == []
    finally:
        with psycopg.connect(factory.settings.conninfo, autocommit=True) as connection:
            connection.execute("DROP TRIGGER IF EXISTS lesson_api_fail_update ON chajayou.lessons")


def test_material_filename_migration_accepts_existing_and_named_records_only(pg_conninfo):
    from psycopg.types.json import Jsonb
    from app.adapters.postgres import migrate

    # Disposable DB fixture, transaction rolled back so other V12 tests remain independent.
    with psycopg.connect(pg_conninfo, autocommit=False) as conn:
        conn.execute("SET LOCAL search_path=chajayou,pg_catalog")
        conn.execute(migrate._material_purpose_ddl(), prepare=False)
        row = {"draft": {"lesson": {}}, "latest": None, "applied": None}
        old = {"url": "https://app.example/materials/1", "targets": ["/draft/lesson"], "purpose": "cover_image"}
        def check(m):
            return conn.execute('SELECT valid_material_targets(%s,%s)', (Jsonb([m]), Jsonb(row))).fetchone()[0]
        assert check(old) is True
        conn.execute(migrate._material_filename_ddl(), prepare=False)
        assert check(old) is True
        assert check({**old, "original_filename": "poster_updated.png"}) is True
        for bad in ["", ".", "..", "../poster.png", r"C:\fakepath\poster.png", "poster\n.png", "x"*256]:
            assert check({**old, "original_filename": bad}) is False
        assert check({**old, "original_filename": "poster.png", "targets": ["/latest/lesson"]}) is False
        conn.rollback()
