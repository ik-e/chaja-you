"""Loopback-only interactive backend demo. All state and external effects are in memory."""
from __future__ import annotations

import uvicorn
import secrets
from uuid import UUID
from fastapi import Depends, Request
from fastapi.responses import HTMLResponse
from starlette.responses import Response

from app.api.errors import ApiError
from app.api.identity import csrf_guard
from app.adapters.mock import (
    FakePlatform,
    FakePlatformWorld,
    MockAccessProbe,
    MockExternalCommands,
    MockGoogleProofVerifier,
    MockObjectStorage,
    operations_claim_verifier,
)
from app.adapters.mock.in_memory import InMemoryDatabase
from app.config import load_settings
from app.main import create_app
from app.ports.external import FieldState, ObservedField
from app.ports.types import ExternalDetail
from app.ports.storage import UploadGrant
from app.services.import_projection import ImportProjection
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import is_safe_business_url
from app.services.reference.service import ReferenceSnapshot
from app.services.container import Services
from app.services.identity.service import AuthContext
from app.services.preparation.conversion import ConversionResult
from app.services.reference.service import SupportFacts, SupportPolicy
from app.services.write_projection import LessonTextMapping

CLIENT_ID = "local-mock-client"
CSRF = "local-demo-csrf"
PORT = 18001


class DemoObjectStorage(MockObjectStorage):
    """Mock storage with a same-origin URL for the local F01 direct-upload step."""

    def issue_upload_grant(self, account_id, file_id, size_bytes, media_type, sha256, ttl_seconds):
        grant = super().issue_upload_grant(account_id, file_id, size_bytes, media_type, sha256, ttl_seconds)
        return UploadGrant(url=f"http://127.0.0.1:{PORT}/__dev/upload/{file_id}",
                           fields={"Content-Type": media_type}, expires_at=grant.expires_at)


class DemoSupport(SupportPolicy):
    """Synthetic support evidence for the fake platform only."""

    def facts(self, anchor, row, purpose, target=None):
        return SupportFacts("supported", "local_fake_platform")


class DemoConverter:
    """Copies the lesson title into a fake platform field; this is not a real platform rule."""

    def convert(self, request):
        lesson = request.latest.get("lesson", request.latest)
        title = lesson.get("title") if isinstance(lesson, dict) else None
        if not isinstance(title, str) or not title.strip():
            return ConversionResult("NEEDS_USER", "NOT_READY", [], [{
                "target": "title", "field_name": "제목", "owner": "USER", "reason_code": "MISSING_FACT",
            }], {"rules_blob": "sha256:local-demo-rules"})
        return ConversionResult("COMPLETED", "READY_FOR_APPROVAL", [{
            "field_id": "title", "field_name": "제목", "value": title,
            "value_type": "string", "status": "READY", "produced_by": "CODE",
            "sources": [{"pointer": "/latest/lesson/title"}],
            "constraint_results": [], "binding": {"field": "demo_title"},
            "requires": [], "when_runtime_checks": [], "applied_diff": "NOT_APPLICABLE",
        }], [], {"rules_blob": "sha256:local-demo-rules"})


class DemoImportProjector:
    """Synthetic I01 mapping for the local fake platform only; never production policy."""

    _homepage = "https://fake-platform.invalid"

    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: ReferenceSnapshot) -> ImportProjection | None:
        if (target.platform_id != 1 or snapshot.platform_id != 1 or snapshot.version != 1
                or snapshot.homepage_url != self._homepage
                or snapshot.reference != {"version": 1, "pages": []}
                or canonical_digest(snapshot.reference) != snapshot.digest
                or not is_safe_business_url(target.url)
                or target.url.split("/", 3)[:3] != ["https:", "", "fake-platform.invalid"]):
            return None
        titles = [field for field in fields if field.field_id == "title"]
        if (len(titles) != 1 or titles[0].state is not FieldState.PRESENT
                or not isinstance(titles[0].value, str) or not titles[0].value.strip()
                or not isinstance(titles[0].evidence_ref, str) or not titles[0].evidence_ref.strip()):
            return None
        return ImportProjection({"lesson": {"title": titles[0].value.strip()}})


def build_app():
    env = {
        "SESSION_SECRET": secrets.token_urlsafe(48),
        "GOOGLE_CLIENT_ID": CLIENT_ID,
        "CONSENT_POLICY_VERSION": "local-mock-v1",
        "MATERIALS_BASE_URL": "https://local.mock",
        "UPLOAD_GRANT_BUDGET_BYTES": "10485760",
        "UPLOAD_MAX_BYTES": "1048576",
        "TRUSTED_ORIGINS": f"http://127.0.0.1:{PORT}",
        "COOKIE_SECURE": "false",
        "EXTERNAL_EXECUTION_ENABLED": "true",
    }
    settings = load_settings(env)
    db = InMemoryDatabase()
    db.platforms.seed("Local fake platform", "https://fake-platform.invalid",
                      {"version": 1, "pages": []}, is_supported=True)
    world = FakePlatformWorld(FakePlatform(1, login={1: "ok"}))
    google = MockGoogleProofVerifier(CLIENT_ID)
    storage = DemoObjectStorage()
    services = Services(
        uow_factory=db,
        google_verifier=google,
        storage=storage,
        converter=DemoConverter(),
        support_policy=DemoSupport(),
        external_access=MockAccessProbe(world),
        external_commands=MockExternalCommands(world, operations_claim_verifier(db)),
        import_projector=DemoImportProjector(),
        write_text_mappings=(LessonTextMapping(1, 1, "sha256:local-demo-rules", "title"),),
        write_admission=lambda uow, target, purpose: True,
    )
    app = create_app(settings, services)
    credential = MockGoogleProofVerifier.mint("local-demo-user", CLIENT_ID)

    @app.get("/__dev", response_class=HTMLResponse, include_in_schema=False)
    def demo_login():
        response = HTMLResponse(f"""<!doctype html><meta charset="utf-8"><title>Local backend demo</title>
<h1>로컬 백엔드 모의 실험</h1>
<p>Google, PostgreSQL, S3, AI, 실제 플랫폼에 연결하지 않습니다. 저장 내용과 가짜 플랫폼 효과는 서버를 종료하면 사라집니다.</p>
<form method="post" action="/auth/google">
<input type="hidden" name="credential" value="{credential}">
<input type="hidden" name="g_csrf_token" value="{CSRF}">
<button>모의 계정으로 로그인</button></form>
<p><a href="/docs">API 실험 화면 열기</a></p>""")
        response.set_cookie("g_csrf_token", CSRF, httponly=False, samesite="lax")
        return response

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home():
        return HTMLResponse("<h1>로컬 백엔드 모의 서버</h1><a href='/docs'>API 실험 화면</a>")

    @app.post("/__dev/upload/{file_id}", include_in_schema=False)
    async def local_upload(file_id: UUID, request: Request, ctx: AuthContext = Depends(csrf_guard)):
        declared_length = request.headers.get("content-length")
        if declared_length and declared_length.isdigit() and int(declared_length) > settings.upload_max_bytes:
            raise ApiError(413, "PAYLOAD_TOO_LARGE", "파일이 허용 크기를 넘습니다.")
        data = bytearray()
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data) > settings.upload_max_bytes:
                raise ApiError(413, "PAYLOAD_TOO_LARGE", "파일이 허용 크기를 넘습니다.")
        media_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if not storage.accept_granted_upload(ctx.account.id, file_id, bytes(data), media_type):
            raise ApiError(409, "UPLOAD_REJECTED", "모의 업로드가 발급된 권한과 일치하지 않습니다.")
        return Response(status_code=204)

    return app


if __name__ == "__main__":
    uvicorn.run(build_app(), host="127.0.0.1", port=PORT, log_level="info")
