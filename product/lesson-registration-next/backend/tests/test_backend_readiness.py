"""Readiness is a sanitized deployment contract; health remains a shallow liveness check."""

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import compose_browser_services, create_app
from app.services.container import Services
from tests.r03.fakes import InMemoryDatabase, RepositoryUnavailable
from tests.r03.support import ENV, FakeGoogle


def _app(settings, database):
    return create_app(
        settings, Services(uow_factory=database, google_verifier=FakeGoogle())
    )


def test_ready_requires_runtime_and_database_but_not_disabled_browser():
    database = InMemoryDatabase()
    app = _app(load_settings(ENV), database)

    with TestClient(app, base_url="https://testserver") as client:
        ready = client.get("/ready")
        health = client.get("/health")

    assert ready.status_code == 200
    assert ready.json() == {
        "code": "SUCCESS",
        "message": "서비스를 사용할 수 있습니다.",
        "data": {"ready": True},
    }
    assert health.status_code == 200 and health.json()["status"] == "bootstrap"


def test_ready_masks_database_failure_in_existing_error_envelope():
    database = InMemoryDatabase()
    app = _app(load_settings(ENV), database)

    with TestClient(app, base_url="https://testserver") as client:
        database.fail_on_enter = RepositoryUnavailable("secret db detail")
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "code": "UNAVAILABLE",
        "message": "잠시 후 다시 시도해 주세요.",
        "data": None,
    }
    assert "secret db detail" not in response.text


def test_ready_does_not_require_browser_when_external_execution_is_disabled():
    database = InMemoryDatabase()
    settings = load_settings(ENV)
    assert settings.external_execution_enabled is False
    app = _app(settings, database)

    with TestClient(app, base_url="https://testserver") as client:
        response = client.get("/ready")

    assert response.status_code == 200


@pytest.mark.parametrize(
    ("worker_ready", "expected_status"), [(True, 200), (False, 503)]
)
def test_ready_checks_worker_when_browser_runtime_is_composed(
    worker_ready, expected_status
):
    database = InMemoryDatabase()
    services = Services(uow_factory=database, google_verifier=FakeGoogle())
    services.browser_worker_client = type(
        "Worker", (), {"check_ready": lambda self, require_writes=False: worker_ready}
    )()
    app = create_app(load_settings(ENV), services)

    with TestClient(app, base_url="https://testserver") as client:
        response = client.get("/ready")

    assert response.status_code == expected_status


def test_ready_fails_when_enabled_browser_runtime_is_not_composed():
    database = InMemoryDatabase()
    settings = load_settings({**ENV, "EXTERNAL_EXECUTION_ENABLED": "true"})
    app = _app(settings, database)

    with TestClient(app, base_url="https://testserver") as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["data"] is None


def test_browser_and_remote_viewer_activation_fail_closed_without_isolated_worker(
    tmp_path,
):
    database = InMemoryDatabase()
    settings = load_settings(ENV)
    services = Services(uow_factory=database, google_verifier=FakeGoogle())

    with pytest.raises(ValueError, match="isolated browser worker"):
        compose_browser_services(
            services,
            {
                "BROWSER_PROFILE_ROOT": str(tmp_path),
                "REMOTE_VIEWER_BASE_URL": "https://testserver",
            },
            settings,
        )
    with pytest.raises(ValueError, match="isolated browser worker"):
        compose_browser_services(
            services,
            {
                "BROWSER_PROFILE_ROOT": str(tmp_path),
                "EXTERNAL_EXECUTION_ENABLED": "true",
            },
            load_settings({**ENV, "EXTERNAL_EXECUTION_ENABLED": "true"}),
        )
