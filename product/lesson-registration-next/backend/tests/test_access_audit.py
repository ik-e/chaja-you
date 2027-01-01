"""Audit contract: actual app entry, simulated accounts only, no network."""
import json
import logging

from fastapi.testclient import TestClient
from app.main import _install_release_fence
from tests.r03.test_identity_api import client, db, google, clock, login


def events(caplog):
    return [json.loads(r.getMessage().split("http_access ", 1)[1])
            for r in caplog.records if r.getMessage().startswith("http_access ")]


def test_safe_access_full_entrypoint(client, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    _install_release_fence(client.app, "audit-release")
    headers = {"X-Client-Release": "audit-release", "Authorization": "sensitive-bearer",
               "X-Forwarded-For": "spoofed-address", "X-Request-ID": "spoofed-id",
               "X-Viewer-Account": "999999"}
    denied = client.get("/account?name=secret-query", headers=headers)
    assert denied.status_code == 401
    assert events(caplog)[-1]["account_id"] is None
    assert events(caplog)[-1]["denial_reason"] == "authentication_required"
    assert events(caplog)[-1]["request_id"] == denied.headers["x-request-id"]
    logged_in = login(client)
    assert logged_in.status_code == 303
    account = events(caplog)[-1]["account_id"]
    assert type(account) is int and account > 0
    assert client.get("/account", headers=headers).status_code == 200
    assert events(caplog)[-1]["account_id"] == account
    assert client.patch("/account/settings", headers=headers, json={"secret-field": "sensitive-body"}).status_code == 403
    assert events(caplog)[-1]["denial_reason"] == "csrf_invalid"
    assert events(caplog)[-1]["account_id"] == account
    blocked = client.get("/lessons/SECRET-ID?token=SECRET-TOKEN")
    assert blocked.status_code == 409
    assert events(caplog)[-1]["denial_reason"] == "release_mismatch"
    assert events(caplog)[-1]["route_category"] == "lessons"
    assert events(caplog)[-1]["request_id"] == blocked.headers["x-request-id"]
    assert events(caplog)[-1]["account_id"] is None
    missing = client.get("/PRIVATE-GRANT?secret=PRIVATE-QUERY", headers=headers)
    assert missing.status_code == 404
    assert events(caplog)[-1]["route_category"] == "unmatched"
    serialized = json.dumps(events(caplog))
    for secret in ("sensitive-bearer", "spoofed-address", "spoofed-id", "999999",
                   "secret-query", "proof-jwt", "gtok", "google-sub-1",
                   "SECRET-ID", "SECRET-TOKEN", "PRIVATE-GRANT", "PRIVATE-QUERY",
                   "sensitive-body", client.cookies.get("session")):
        assert secret not in serialized


def test_rejected_login_is_classified_without_body(client, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    response = client.post("/auth/google", data={"credential": "SENSITIVE-PROOF", "g_csrf_token": "secret-csrf"})
    assert response.status_code == 303
    event = events(caplog)[-1]
    assert event["denial_reason"] == "login_csrf_invalid"
    assert event["account_id"] is None
    assert "SENSITIVE-PROOF" not in json.dumps(event)


def test_websocket_denial_does_not_log_grant_or_query(client, caplog):
    import pytest
    from starlette.websockets import WebSocketDisconnect
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/viewer/PRIVATE-GRANT/stream?token=SECRET-QUERY"):
            pass
    event = events(caplog)[-1]
    assert event["layer"] == "api_websocket"
    assert event["status"] == 403
    assert event["route_category"] == "viewer"
    assert "PRIVATE-GRANT" not in json.dumps(event)
    assert "SECRET-QUERY" not in json.dumps(event)


def test_verified_logout_correlates_account_without_token(client, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    login(client)
    account = events(caplog)[-1]["account_id"]
    session = client.cookies.get("session")
    csrf = client.cookies.get("XSRF-TOKEN")
    response = client.delete("/auth/session", headers={"Origin": "https://testserver", "X-CSRF-Token": csrf})
    assert response.status_code == 200
    event = events(caplog)[-1]
    assert event["account_id"] == account
    assert session not in json.dumps(event) and csrf not in json.dumps(event)
