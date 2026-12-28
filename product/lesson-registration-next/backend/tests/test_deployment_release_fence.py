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


def test_native_viewer_get_without_release_header_still_checks_session_owner():
    from app.adapters.browser.viewer_http import worker_viewer_routes

    viewer_id = "a" * 43
    calls = []

    class Worker:
        def viewer_page(self, session_id, account_id):
            calls.append((session_id, account_id))
            return "<html>viewer</html>" if (session_id, account_id) == (viewer_id, 1) else None

    app = create_app(Settings())
    app.router.routes.extend(worker_viewer_routes(Worker(), {"owner": 1, "other": 2}.get, ("https://testserver",)))
    _install_release_fence(app, "release-new")
    path = f"/viewer/{viewer_id}"
    with TestClient(app) as client:
        assert client.get(path).status_code == 404
        assert calls == []
        client.cookies.set("session", "other")
        assert client.get(path).status_code == 404
        client.cookies.set("session", "owner")
        result = client.get(path)
        assert result.status_code == 200
        assert result.text == "<html>viewer</html>"
        assert result.headers["cache-control"] == "no-store"
        assert result.headers["X-Deployment-Release"] == "release-new"
        assert client.post(path).status_code == 409
        assert client.get(path + "/unknown").status_code == 409
        assert client.get("/platforms").status_code == 409
