"""A02-A05 account API integration against disposable PostgreSQL databases."""
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.config import load_settings
from app.main import create_app
from app.ports.types import LessonRow, OperationType
from app.services.container import Services
from app.services.identity.service import IdentityService
from tests.r05.conftest import pg_conninfo

ORIGIN = "https://testserver"
ENV = {
    "TRUSTED_ORIGINS": ORIGIN,
    "SESSION_SECRET": "postgres-test-session-secret-48-bytes-long",
    "GOOGLE_CLIENT_ID": "test-client",
    "CONSENT_POLICY_VERSION": "postgres-test-policy",
}


@pytest.fixture
def account_api(pg_conninfo):
    settings = load_settings(ENV)
    factory = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=pg_conninfo))
    services = Services(uow_factory=factory, google_verifier=None)
    with factory() as uow:
        account = uow.accounts.create(f"account-api-{uuid4().hex}")
        assert account is not None and uow.commit().value == "committed"
    token, csrf = IdentityService(services, settings).codec.issue(account.id, datetime.now(UTC))
    app = create_app(settings, services)
    with TestClient(app, base_url=ORIGIN, raise_server_exceptions=False) as client:
        client.cookies.set("session", token, domain="testserver.local", path="/")
        client.cookies.set("XSRF-TOKEN", csrf, domain="testserver.local", path="/")
        yield client, factory, account.id, token, csrf


def mutate(client, method, path, csrf, **kwargs):
    return client.request(method, path, headers={"Origin": ORIGIN, "X-CSRF-Token": csrf}, **kwargs)


def test_a02_account_read_uses_postgres_and_rejects_missing_session(account_api):
    client, _, _, _, _ = account_api

    response = client.get("/account")

    assert response.status_code == 200
    assert response.json()["data"]["settings"] == {"background_access": False}
    anonymous = TestClient(client.app, base_url=ORIGIN, raise_server_exceptions=False)
    assert anonymous.get("/account").status_code == 401


def test_a05_consent_grant_and_withdrawal_are_persisted_in_postgres(account_api):
    client, factory, account_id, _, csrf = account_api

    granted = mutate(client, "PATCH", "/account/settings", csrf,
                     json={"background_access": True})
    assert granted.status_code == 200
    assert granted.json()["data"]["settings"]["background_access"] is True
    with factory() as uow:
        account = uow.accounts.get(account_id)
        assert account.settings["background_access"] is True
        request, = uow.operations.find_requests(account_id, "A05", {"input": {"background_access": True}})
        consent, = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "RECORD_CONSENT")
        assert consent.data["policy_version"] == "postgres-test-policy"

    withdrawn = mutate(client, "PATCH", "/account/settings", csrf,
                       json={"background_access": False})
    assert withdrawn.status_code == 200
    with factory() as uow:
        account = uow.accounts.get(account_id)
        assert account.settings["background_access"] is False
        request, = uow.operations.find_requests(account_id, "A05", {"input": {"background_access": False}})
        cleanup, = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "CLEANUP_RESOURCES")
        assert cleanup.data["reason"] == "consent_withdrawn"


def test_a04_logout_clears_cookies_and_records_in_postgres(account_api):
    client, factory, account_id, _, csrf = account_api

    response = mutate(client, "DELETE", "/auth/session", csrf)

    assert response.status_code == 200
    assert any(header.startswith("session=") and "max-age=0" in header.lower()
               for header in response.headers.get_list("set-cookie"))
    with factory() as uow:
        request, = uow.operations.find_requests(account_id, "A04", {})
        response_row, = uow.operations.find_by_first_ref(request.id, OperationType.RESPONSE)
        assert response_row.data["result"]["logout"] == "response_issued"


def test_a03_account_retirement_and_cleanup_obligation_are_atomic_in_postgres(account_api):
    client, factory, account_id, token, csrf = account_api
    with factory() as uow:
        now = datetime.now(UTC)
        lesson = LessonRow(uuid4(), 1, account_id, {"lesson": {"title": "retire"}}, None, None, [],
                           now, now, None)
        assert uow.lessons.insert(lesson)
        assert uow.commit().value == "committed"

    response = mutate(client, "DELETE", "/account", csrf)

    assert response.status_code == 200
    with factory() as uow:
        account = uow.accounts.get(account_id)
        lesson_after = uow.lessons.get(lesson.id, account_id)
        assert account.retired_at is not None and account.settings["background_access"] is False
        assert lesson_after.retired_at is not None
        request, = uow.operations.find_requests(account_id, "A03", {})
        cleanup, = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "CLEANUP_RESOURCES")
        assert cleanup.data["reason"] == "account_retired"
    client.cookies.set("session", token, domain="testserver.local", path="/")
    assert client.get("/account").status_code == 403
