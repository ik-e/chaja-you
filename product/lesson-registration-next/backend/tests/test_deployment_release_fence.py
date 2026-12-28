from fastapi.testclient import TestClient

from app.config import Settings
from app.main import _install_release_fence, create_app


def test_release_fence_rejects_mismatched_api_clients_and_keeps_oauth_post_available():
    app = _install_release_fence(create_app(Settings()), "release-new")
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.headers["X-Deployment-Release"] == "release-new"
        mismatch = client.get("/platforms")
        assert mismatch.status_code == 409
        assert mismatch.json()["code"] == "RELEASE_MISMATCH"
        matched = client.get("/platforms", headers={"X-Client-Release": "release-new"})
        assert matched.status_code != 409
        oauth = client.post("/auth/google", data={"credential": "synthetic", "g_csrf_token": "synthetic", "client_id": "synthetic"}, follow_redirects=False)
        assert oauth.status_code != 409
        internal_material = client.get("/internal/v1/browser-materials/1/11111111-1111-4111-8111-111111111111")
        assert internal_material.status_code != 409
        assert client.get("/_internal/metrics").status_code == 404


def test_release_id_is_validated_before_server_start():
    app = create_app(Settings())
    try:
        _install_release_fence(app, "bad release")
    except ValueError as exc:
        assert "APP_RELEASE_ID" in str(exc)
    else:
        raise AssertionError("invalid release id was accepted")

def test_internal_metrics_use_their_bearer_instead_of_client_release():
    from app.config import load_settings
    token = "test-private-metrics-" + "x" * 40
    app = _install_release_fence(create_app(load_settings({"METRICS_BEARER_TOKEN": token})), "release-new")
    with TestClient(app) as client:
        assert client.get("/_internal/metrics", headers={"Authorization": "Bearer wrong"}).status_code == 404
        assert client.get("/_internal/metrics", headers={"Authorization": "Bearer " + token}).status_code == 200