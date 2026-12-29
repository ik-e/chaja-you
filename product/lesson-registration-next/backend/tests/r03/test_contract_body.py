"""Request bodies are checked against OpenAPI first, then parsed into typed models."""

from uuid import UUID

from fastapi import Depends
from fastapi.testclient import TestClient

from app.api.contract_body import contract_body
from app.api.envelope import success
from app.config import load_settings
from app.main import create_app
from app.schemas.requests import W02Request

LESSON = "550e8400-e29b-41d4-a716-446655440000"


def build_client():
    app = create_app(load_settings({}))

    @app.post("/_probe/observe")
    def observe(body: W02Request = Depends(contract_body("W02", W02Request))):
        t = body.targets[0]
        return success(
            {"platform_id": t.platform_id, "lesson_is_uuid": isinstance(t.lesson_id, UUID)}, "ok"
        )

    return TestClient(app, raise_server_exceptions=False)


def test_valid_body_is_parsed_into_typed_model():
    r = build_client().post(
        "/_probe/observe", json={"targets": [{"platform_id": 3, "lesson_id": LESSON}]}
    )
    assert r.status_code == 200
    assert r.json()["data"] == {"platform_id": 3, "lesson_is_uuid": True}


def test_contract_violation_is_400_bad_request():
    r = build_client().post("/_probe/observe", json={"targets": []})
    assert r.status_code == 400
    assert r.json() == {"code": "BAD_REQUEST", "message": r.json()["message"], "data": None}


def test_non_json_content_type_is_400():
    r = build_client().post(
        "/_probe/observe", content=b"targets=1", headers={"Content-Type": "text/plain"}
    )
    assert r.status_code == 400
    assert r.json()["code"] == "BAD_REQUEST"


def test_malformed_json_is_400():
    r = build_client().post(
        "/_probe/observe", content=b"{", headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 400


def test_duplicate_json_keys_are_rejected():
    raw = b'{"targets":[{"platform_id":1}],"targets":[{"platform_id":2}]}'
    r = build_client().post(
        "/_probe/observe", content=raw, headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 400
