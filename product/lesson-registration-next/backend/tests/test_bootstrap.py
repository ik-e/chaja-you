from fastapi.testclient import TestClient

from app.main import app


def test_bootstrap():
    assert TestClient(app).get("/health").json() == {"status": "bootstrap", "external": "disabled"}
