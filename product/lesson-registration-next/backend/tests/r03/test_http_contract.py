"""Common HTTP contract: envelope, error mapping, request id (SERVICE-API-DETAILED / AUTH-DETAILED 공통)."""

from fastapi.testclient import TestClient

from app.api.envelope import success
from app.api.errors import ApiError
from app.config import load_settings
from app.main import create_app
from app.schemas.base import StrictModel


class Probe(StrictModel):
    name: str


def build_client():
    app = create_app(load_settings({}))

    @app.get("/_probe/ok")
    def ok():
        return success({"x": 1}, "확인되었습니다.")

    @app.get("/_probe/conflict")
    def conflict():
        raise ApiError(409, "CONFLICT", "현재 기준으로 다시 준비해 주세요.")

    @app.post("/_probe/strict")
    def strict(body: Probe):
        return success(None, "저장되었습니다.")

    @app.get("/_probe/crash")
    def crash():
        raise RuntimeError("secret-db-password=hunter2")

    return TestClient(app, raise_server_exceptions=False)


def test_success_envelope():
    r = build_client().get("/_probe/ok")
    assert r.status_code == 200
    assert r.json() == {"code": "SUCCESS", "message": "확인되었습니다.", "data": {"x": 1}}


def test_api_error_envelope_has_null_data():
    r = build_client().get("/_probe/conflict")
    assert r.status_code == 409
    assert r.json() == {
        "code": "CONFLICT",
        "message": "현재 기준으로 다시 준비해 주세요.",
        "data": None,
    }


def test_unknown_request_field_is_400_bad_request():
    r = build_client().post("/_probe/strict", json={"name": "a", "extra": 1})
    assert r.status_code == 400
    body = r.json()
    assert body["code"] == "BAD_REQUEST" and body["data"] is None


def test_malformed_json_is_400_bad_request():
    r = build_client().post(
        "/_probe/strict", content=b"{", headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 400
    assert r.json()["code"] == "BAD_REQUEST"


def test_unhandled_exception_is_500_without_leaking_detail():
    r = build_client().get("/_probe/crash")
    assert r.status_code == 500
    assert r.json()["code"] == "INTERNAL_ERROR"
    assert r.json()["data"] is None
    assert "hunter2" not in r.text


def test_unknown_route_is_404_envelope():
    r = build_client().get("/_probe/missing")
    assert r.status_code == 404
    assert r.json() == {"code": "NOT_FOUND", "message": r.json()["message"], "data": None}


def test_wrong_method_is_405_envelope():
    r = build_client().delete("/_probe/ok")
    assert r.status_code == 405
    assert r.json()["data"] is None


def test_every_response_has_server_generated_request_id():
    client = build_client()
    a = client.get("/_probe/ok", headers={"X-Request-ID": "client-chosen"})
    b = client.get("/_probe/conflict")
    c = client.get("/_probe/crash")
    ids = [x.headers.get("X-Request-ID") for x in (a, b, c)]
    assert all(ids)
    assert "client-chosen" not in ids
    assert len(set(ids)) == 3


def test_health_reports_external_disabled():
    r = TestClient(create_app(load_settings({}))).get("/health")
    assert r.json()["external"] == "disabled"
