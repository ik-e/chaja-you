from fastapi.testclient import TestClient

from app.browser_worker import create_browser_worker_app


def test_worker_requires_private_token_and_keeps_profiles_account_scoped(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    with TestClient(app) as client:
        denied = client.get("/internal/v1/health")
        assert denied.status_code == 404
        ready = client.get(
            "/internal/v1/health", headers={"Authorization": f"Bearer {token}"}
        )
        assert ready.json() == {"ready": True, "read_only": True}
        for account_id in (10, 11):
            response = client.post(
                "/internal/v1/profile/exists",
                headers={"Authorization": f"Bearer {token}"},
                json={"account_id": account_id, "platform_id": 7},
            )
            assert response.json() == {"exists": False}


def test_worker_rejects_unknown_internal_request_fields(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    with TestClient(app) as client:
        response = client.post(
            "/internal/v1/viewer/revoke",
            headers={"Authorization": f"Bearer {token}"},
            json={"account_id": 1, "unexpected": "value"},
        )
        assert response.status_code == 422


def test_worker_external_write_endpoint_stays_disabled_by_default(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    body = {
        "claim_record_id": 91,
        "account_id": 10,
        "platform_id": 7,
        "profile": {
            "platform_id": 7,
            "origin": "https://kmong.com",
            "account_path": "/my-gigs",
            "login_form_selector": "css=.login",
            "logged_in_selector": "css=.account",
        },
        "work_record_id": 53,
        "keep_profile": True,
        "target": {
            "kind": "create",
            "platform_id": 7,
            "lesson_id": "11111111-1111-4111-8111-111111111111",
        },
        "purpose": "CREATE",
        "reference_version": 2,
        "expected_effects": ["EXTERNAL_CREATE"],
        "reference": {"version": 2, "pages": []},
    }
    with TestClient(app) as client:
        response = client.post(
            "/internal/v1/execute",
            headers={"Authorization": f"Bearer {token}"},
            json=body,
        )
    assert response.status_code == 200
    assert response.json()["effect"] == "not_reached"
    assert response.json()["reason_code"] == "browser_write_disabled"
