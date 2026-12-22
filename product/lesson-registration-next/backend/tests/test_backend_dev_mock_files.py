import base64
import hashlib
import re
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from devtools.mock_server import CSRF, build_app


ORIGIN = "http://127.0.0.1:18001"


def _png_bytes():
    output = BytesIO()
    Image.new("RGB", (1, 1), color=(40, 80, 120)).save(output, format="PNG")
    return output.getvalue()


PNG = _png_bytes()


def _signed_in_client():
    client = TestClient(build_app(), base_url=ORIGIN)
    page = client.get("/__dev")
    credential = re.search(r'name="credential" value="([^"]+)"', page.text).group(1)
    response = client.post("/auth/google", data={"credential": credential, "g_csrf_token": CSRF},
                           headers={"origin": ORIGIN}, follow_redirects=False)
    assert response.status_code == 303
    csrf = client.cookies.get("XSRF-TOKEN")
    assert csrf
    return client, {"origin": ORIGIN, "X-CSRF-Token": csrf}


def test_dev_http_f01_upload_l01_attach_and_f02_read_redirect():
    client, headers = _signed_in_client()
    digest = base64.b64encode(hashlib.sha256(PNG).digest()).decode()

    grant = client.post("/materials/uploads", json={
        "size_bytes": len(PNG), "media_type": "image/png", "sha256": digest,
    }, headers=headers)
    assert grant.status_code == 201
    file = grant.json()["data"]

    uploaded = client.post(f"/__dev/upload/{file['file_id']}", content=PNG,
                           headers={**headers, "content-type": "image/png"})
    assert uploaded.status_code == 204

    lesson = client.post("/lessons", json={
        "snapshot_type": "latest",
        "content": {"lesson": {"title": "모의 업로드 레슨"}},
        "materials": [{"url": file["url"], "targets": ["/latest/lesson"]}],
    }, headers=headers)
    assert lesson.status_code == 201

    read = client.get(f"/materials/{file['file_id']}", follow_redirects=False)
    assert read.status_code == 303
    assert read.headers["location"].startswith("https://storage.invalid/final/")


def test_dev_http_material_upload_requires_session_and_rejects_bytes_not_matching_grant():
    client = TestClient(build_app(), base_url=ORIGIN)
    assert client.post("/__dev/upload/00000000-0000-0000-0000-000000000001", content=PNG).status_code == 401

    signed, headers = _signed_in_client()
    digest = base64.b64encode(hashlib.sha256(PNG).digest()).decode()
    grant = signed.post("/materials/uploads", json={
        "size_bytes": len(PNG), "media_type": "image/png", "sha256": digest,
    }, headers=headers).json()["data"]
    missing_csrf = signed.post(f"/__dev/upload/{grant['file_id']}", content=PNG,
                               headers={"origin": ORIGIN, "content-type": "image/png"})
    assert missing_csrf.status_code == 403
    response = signed.post(f"/__dev/upload/{grant['file_id']}", content=b"not the granted bytes",
                           headers={**headers, "content-type": "image/png"})
    assert response.status_code == 409
    assert response.json()["code"] == "UPLOAD_REJECTED"


def test_dev_http_material_upload_enforces_local_body_limit():
    client, headers = _signed_in_client()
    response = client.post("/__dev/upload/00000000-0000-0000-0000-000000000001",
                           content=b"x" * (1024 * 1024 + 1),
                           headers={**headers, "content-type": "image/png"})
    assert response.status_code == 413
    assert response.json()["code"] == "PAYLOAD_TOO_LARGE"


def test_dev_http_f01_still_requires_authentication():
    client = TestClient(build_app(), base_url=ORIGIN)
    response = client.post("/materials/uploads", json={
        "size_bytes": len(PNG), "media_type": "image/png",
        "sha256": base64.b64encode(hashlib.sha256(PNG).digest()).decode(),
    })
    assert response.status_code == 401
