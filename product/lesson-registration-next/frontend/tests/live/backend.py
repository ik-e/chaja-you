"""화면 연동 시험용으로 실제 백엔드를 켠다. 제품 구성이 아니며 이미지에 들어가지 않는다.

실제: R03의 API와 업무 처리, R05의 PostgreSQL 저장소. 대역: Google 확인, 파일 저장소, 외부 플랫폼, 로그인 화면(R05의 mock 어댑터).
변환 규칙과 지원 판단은 아직 제품에 없어(app/services/container.py의 기본값) 제목 하나만 옮기는 시험용 규칙을 넣는다.
환경 변수: LIVE_ORIGIN(화면 주소, https), LIVE_DSN, LIVE_PORT
"""

import base64
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "backend"))

import uvicorn  # noqa: E402
from fastapi import Request  # noqa: E402

from app.adapters.mock.external import (  # noqa: E402
    FakePlatform,
    FakePlatformWorld,
    MockAccessProbe,
    MockExternalCommands,
    MockProfileStore,
    MockRemoteViewer,
    operations_claim_verifier,
)
from app.adapters.mock.services import MockObjectStorage  # noqa: E402
from app.adapters.postgres import (  # noqa: E402
    PostgresSettings,
    PostgresUnitOfWorkFactory,
    unresolved_work_inventory,
)
from app.config import load_settings  # noqa: E402
from app.main import create_app  # noqa: E402
from app.ports.google_proof import GoogleProofResult, ProofStatus  # noqa: E402
from app.services.container import Services  # noqa: E402
from app.services.import_projection import ImportProjection  # noqa: E402
from app.services.preparation.conversion import ConversionResult  # noqa: E402
from app.services.reference.service import SupportFacts, SupportPolicy  # noqa: E402
from app.services.write_projection import LessonTextMapping  # noqa: E402

ORIGIN = os.environ["LIVE_ORIGIN"]
NAMES = ("크몽", "프람피", "숨고")
RULES = "sha256:live-test"
state = {"sub": "live", "supported": True, "held": False, "executing": False}


class Google:
    def verify(self, credential, audience, nonce=None):
        ok = credential == "mock-credential"
        return GoogleProofResult(
            ProofStatus.VALID if ok else ProofStatus.INVALID, state["sub"] if ok else None
        )


class Support(SupportPolicy):
    def facts(self, anchor, row, purpose, target=None):
        return (
            SupportFacts("supported", None)
            if state["supported"]
            else SupportFacts("unverified", "live_test")
        )


class TitleOnly:
    """레슨 제목 하나만 옮긴다. 제목이 없으면 사용자가 채울 항목으로 돌려준다."""

    def convert(self, request):
        # This fixture supports only a title. Unlike the production converter,
        # it cannot project media; explicitly return an unsupported-media result.
        if request.materials:
            return ConversionResult(
                "FAILED", "NOT_READY", [], [], None,
                error={"code": "MATERIALS_NOT_SUPPORTED", "retryable": False},
            )
        title = (request.latest.get("lesson") or {}).get("title")
        if not title:
            return ConversionResult(
                "NEEDS_USER",
                "NOT_READY",
                [],
                [
                    {
                        "target": "title",
                        "field_name": "서비스 제목",
                        "reason_code": "MISSING_FACT",
                        "owner": "USER",
                        "lesson_path": "/latest/lesson/title",
                    }
                ],
                None,
            )
        before = ((request.applied or {}).get("content", {}).get("lesson") or {}).get("title")
        diff = (
            "NOT_APPLICABLE"
            if request.applied is None
            else "UNCHANGED"
            if before == title
            else "CHANGED"
        )
        item = {
            "field_id": "title",
            "field_name": "서비스 제목",
            "mode": "CODE",
            "executor": "CODE",
            "value": title,
            "value_type": "string",
            "status": "READY",
            "produced_by": "CODE",
            "sources": [{"pointer": "/latest/lesson/title"}],
            "constraint_results": [],
            "binding": {"field": "title"},
            "requires": [],
            "when_runtime_checks": [],
            "applied_diff": diff,
        }
        if diff == "CHANGED":
            item["applied_value"] = before
        return ConversionResult(
            "COMPLETED", "READY_FOR_APPROVAL", [item], [], {"rules_blob": RULES}
        )


class Storage(MockObjectStorage):
    """올리기와 읽기 주소만 시험용 주소로 바꾼다. 크기와 해시 확인은 R05의 규칙 그대로다."""

    def issue_upload_grant(self, *args):
        grant = super().issue_upload_grant(*args)
        return type(grant)(
            url=f"{ORIGIN}/__storage/upload", fields=grant.fields, expires_at=grant.expires_at
        )

    def issue_read_url(self, account_id, file_id, ttl_seconds):
        return f"{ORIGIN}/__live/file/{account_id}/{file_id}"


class HeldCommands(MockExternalCommands):
    """held면 외부 반영을 붙잡아 둔다. 서버는 실행 중일 때만 레슨 변경을 거절하므로 그 순간을 만든다."""

    def execute(self, command, reference):
        state["executing"] = True
        try:
            until = time.monotonic() + 15
            while state["held"] and time.monotonic() < until:
                time.sleep(0.02)
            return super().execute(command, reference)
        finally:
            state["executing"] = False


def seed(factory):
    """플랫폼 세 개의 시험용 기준. 실제 플랫폼 주소가 아니다."""
    with factory() as uow:
        rows = {r.name: r for r in uow.platforms.list_all()}
        for name in NAMES:
            if name not in rows:
                uow.platforms.insert_reference_version(
                    0,
                    f"https://live-{NAMES.index(name)}.invalid",
                    name,
                    {
                        "version": 1,
                        "pages": [{"page_url": "https://live.invalid/new", "items": []}],
                    },
                )
        uow.commit()
    with factory() as uow:
        return {r.name: r.id for r in uow.platforms.list_all() if r.name in NAMES}


factory = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=os.environ["LIVE_DSN"]))
ids = seed(factory)
world = FakePlatformWorld(*(FakePlatform(i) for i in ids.values()))
storage = Storage()
services = Services(
    uow_factory=factory,
    google_verifier=Google(),
    storage=storage,
    converter=TitleOnly(),
    support_policy=Support(),
    external_access=MockAccessProbe(world),
    external_commands=HeldCommands(world, operations_claim_verifier(factory)),
    external_profiles=MockProfileStore(),
    external_viewer=MockRemoteViewer(f"{ORIGIN}/viewer"),
    import_projector=lambda target, fields, snapshot: ImportProjection(
        {"lesson": {"title": fields[0].value}}
    ),
    write_text_mappings=tuple(LessonTextMapping(i, 1, RULES, "title") for i in ids.values()),
    unresolved_work=unresolved_work_inventory(factory),
    write_admission=lambda uow, target, purpose: True,
)
app = create_app(
    load_settings(
        {
            "TRUSTED_ORIGINS": ORIGIN,
            "SESSION_SECRET": base64.b64encode(os.urandom(48)).decode(),
            "GOOGLE_CLIENT_ID": "mock-client",
            "CONSENT_POLICY_VERSION": "live-test",
            "AI_TRANSFER_POLICY_VERSION": "ai-test-v1",
            "EXTERNAL_EXECUTION_ENABLED": "true",
            "MATERIALS_BASE_URL": ORIGIN,
            "UPLOAD_GRANT_BUDGET_BYTES": "20000000",
        }
    ),
    services,
)


def account_id():
    with factory() as uow:
        row = uow.accounts.get_by_google_sub(state["sub"])
        return row.id if row else None


@app.post("/__live/set")
async def live_set(request: Request):
    """장면을 정한다. sub, supported, held(외부 반영 붙잡기), login: {이름: 상태}, fault: {이름: 장애}, listing: [이름, 제목]"""
    body = await request.json()
    state.update({k: body[k] for k in ("sub", "supported", "held") if k in body})
    me = account_id()
    for name, value in body.get("login", {}).items():
        world.get(ids[name]).login[me] = value
    for name, value in body.get("fault", {}).items():
        world.get(ids[name]).fault = value
    if "listing" in body:
        name, title = body["listing"]
        world.get(ids[name]).new_listing(me, {"title": title, "review": "승인"})
    return {
        "ids": ids,
        "executing": state["executing"],
        "effects": [list(e[1:]) for e in world.effects],
    }


@app.post("/__live/upload")
async def live_upload(request: Request):
    _, account, file_id = request.headers["x-key"].split("/")
    from uuid import UUID

    key = (int(account), UUID(file_id))
    size, media_type, sha256, _ = storage.grants[key]
    return {"ok": storage.upload(*key, await request.body(), media_type, sha256)}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ["LIVE_PORT"]), log_level="warning")
