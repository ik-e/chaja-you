"""독립 검증 공용 도구. 환경 변수만 쓴다.
IV_PG_PORT : 시험 전용 PostgreSQL(127.0.0.1) 포트, IV_PG_USER : 접속 사용자, IV_TARGET : 대상 폴더(target)
PYTHONPATH : target/backend 와 의존 패키지
"""
import base64, hashlib, io, itertools, json, os, threading, time, uuid
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

import psycopg
from fastapi.testclient import TestClient

from app.adapters.mock.external import (FakePlatform, FakePlatformWorld, MockAccessProbe, MockExternalCommands,
                                        MockProfileStore, MockRemoteViewer, operations_claim_verifier)
from app.adapters.mock.services import MockGoogleProofVerifier, MockObjectStorage
from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory, unresolved_work_inventory
from app.config import Settings
from app.main import create_app
from app.ports.outcome import CommitOutcome
from app.services.container import Services
from app.services.identity.session import SessionCodec
from app.services.incident import Delivery
from app.services.preparation.conversion import ConversionResult
from app.services.reference.service import SupportFacts, SupportPolicy
from app.services.write_projection import LessonTextMapping

PORT, USER = os.environ["IV_PG_PORT"], os.environ.get("IV_PG_USER", "tester")
TARGET = Path(os.environ["IV_TARGET"])
ORIGIN, SECRET, CLIENT = "https://app.example", "x" * 40, "client-1"
BASE = "https://app.example/api"


def dsn(db):
    return f"host=127.0.0.1 port={PORT} user={USER} dbname={db}"


def fresh_db(prefix="iv"):
    name = f"{prefix}_{uuid.uuid4().hex[:10]}"
    with psycopg.connect(dsn("postgres"), autocommit=True) as c:
        c.execute(f"CREATE DATABASE {name}")
    with psycopg.connect(dsn(name), autocommit=True) as c:
        c.execute((TARGET / "database/schema/001-baseline.sql").read_text())
    return name


def sql(db, query, params=()):
    with psycopg.connect(dsn(db), options="-c search_path=chajayou,pg_catalog", autocommit=True) as c:
        cur = c.execute(query, params)
        return cur.fetchall() if cur.description else cur.rowcount


class Supported(SupportPolicy):
    def facts(self, anchor, row, purpose, target=None):
        return SupportFacts("supported", None)


class TitleConverter:
    """승인할 제목 하나만 내는 변환기 대역."""
    def convert(self, r):
        v = r.latest["lesson"]["title"]
        return ConversionResult("COMPLETED", "READY_FOR_APPROVAL", [{
            "field_id": "title", "field_name": "제목", "binding": {"kind": "field"}, "value": v, "value_type": "string",
            "produced_by": "CODE", "sources": [], "status": "READY", "when_runtime_checks": []}], [], {"rules_blob": "rb"})


class FaultyFactory:
    """실제 PostgreSQL UoW를 감싸 n번째 '쓰기 커밋'의 결과를 바꾼다. mode: lost(커밋됨·응답 유실) / dropped(커밋 안 됨·유실)."""
    def __init__(self, inner):
        self.inner, self.plan, self.commits, self.lock = inner, {}, 0, threading.Lock()

    def arm(self, **at):          # arm(lost={3}, dropped={4}) 지금부터 세는 커밋 번호
        self.commits, self.plan = 0, {n: m for m, ns in at.items() for n in ns}

    def __call__(self):
        outer, uow = self, self.inner()
        real = uow.commit

        def commit():
            with outer.lock:
                outer.commits += 1
                mode = outer.plan.get(outer.commits)
            if mode == "lost":
                assert real() is CommitOutcome.COMMITTED
                return CommitOutcome.UNKNOWN
            if mode == "dropped":
                uow._conn.rollback(); uow._finished = True
                return CommitOutcome.UNKNOWN
            if mode == "refused":
                uow._conn.rollback(); uow._finished = True
                return CommitOutcome.NOT_COMMITTED
            return real()
        uow.commit = commit
        return uow


class Env:
    def __init__(self, *, enabled=True, live=True, settings=None, **over):
        self.db = fresh_db()
        self.factory = FaultyFactory(PostgresUnitOfWorkFactory(PostgresSettings(dsn(self.db), lock_timeout_ms=4000)))
        self.homepage = "https://fake-platform.invalid"
        ref = {"version": 1, "pages": [{"page_url": self.homepage + "/", "items": []}]}
        self.pid = sql(self.db, "INSERT INTO platforms(version,name,homepage_url,reference) VALUES(1,'가짜',%s,%s) RETURNING id",
                       (self.homepage, json.dumps(ref)))[0][0]
        self.platform = FakePlatform(self.pid)
        self.world = FakePlatformWorld(self.platform)
        self.clock_offset = timedelta(0)
        self.incidents = []
        self.google = MockGoogleProofVerifier(CLIENT)
        self.storage = MockObjectStorage()
        self.viewer, self.profiles = MockRemoteViewer(), MockProfileStore()
        self.commands = MockExternalCommands(self.world, operations_claim_verifier(self.factory))
        kw = dict(uow_factory=self.factory, google_verifier=self.google, clock=self.clock, storage=self.storage,
                  unresolved_work=unresolved_work_inventory(self.factory),
                  incident_notifier=lambda i: (self.incidents.append(i), Delivery.CONFIRMED)[1])
        if live:
            kw.update(converter=TitleConverter(), support_policy=Supported(), external_access=MockAccessProbe(self.world),
                      external_commands=self.commands, external_profiles=self.profiles, external_viewer=self.viewer,
                      write_text_mappings=(LessonTextMapping(self.pid, 1, "rb", "title"),), write_admission=lambda u, t, p: True)
        kw.update(over)
        self.services = Services(**kw)
        self.settings = Settings(**{**dict(external_execution_enabled=enabled, trusted_origins=(ORIGIN,), session_secret=SECRET,
                                           google_client_id=CLIENT, consent_policy_version="p1", materials_base_url=BASE,
                                           upload_grant_budget_bytes=10**8), **(settings or {})})
        self.app = create_app(self.settings, self.services)
        self.codec = SessionCodec(SECRET, "chajayou", "chajayou-web")

    def clock(self):
        return datetime.now(UTC) + self.clock_offset

    def account(self, sub=None, consent=True):
        sub = sub or "s" + uuid.uuid4().hex[:12]
        aid = sql(self.db, "INSERT INTO accounts(version,google_sub,settings) VALUES(1,%s,%s) RETURNING id",
                  (sub, json.dumps({"background_access": consent})))[0][0]
        self.platform.login[aid] = "ok"
        return User(self, aid, sub)

    def anonymous(self):
        return TestClient(self.app, base_url="https://app.example", follow_redirects=False, raise_server_exceptions=False)


class User:
    def __init__(self, env, aid, sub):
        self.env, self.id, self.sub = env, aid, sub
        token, csrf = env.codec.issue(aid, datetime.now(UTC))
        self.c = env.anonymous()
        self.c.cookies.set("session", token); self.c.cookies.set("XSRF-TOKEN", csrf)
        self.token, self.csrf, self.h = token, csrf, {"X-CSRF-Token": csrf, "Origin": ORIGIN}

    def req(self, method, path, body=None, **kw):
        if body is not None:
            kw["json"] = body
        return self.c.request(method, path, headers={**self.h, **kw.pop("headers", {})}, **kw)

    def lesson(self, title="피아노", snap="latest", materials=()):
        r = self.req("POST", "/lessons", {"snapshot_type": snap, "content": {"lesson": {"title": title}}, "materials": list(materials)})
        assert r.status_code == 201, r.text
        return r.json()["data"]["lesson_id"]

    def prepare(self, op, lessons):
        r = self.req("POST", "/preparations", {"operation": op, "targets": [{"lesson_id": l, "platform_id": self.env.pid} for l in lessons]})
        assert r.status_code == 200, r.text
        return r.json()["data"]

    def execute(self, prep, lessons):
        return self.req("POST", "/executions", {"preparation_id": prep, "targets": [{"lesson_id": l, "platform_id": self.env.pid} for l in lessons]})

    def register(self, title="피아노"):
        lid = self.lesson(title)
        r = self.execute(self.prepare("CREATE", [lid])["preparation_id"], [lid])
        assert r.status_code == 202, r.text
        w = self.work(r.json()["data"]["work_id"]).json()["data"]
        assert w["results"][0]["applied_update"] == "confirmed", w
        return lid, w["results"][0]["url"]

    def work(self, wid):
        return self.c.get(f"/works/{wid}")


PNG = None
def png(color=(1, 2, 3)):
    from PIL import Image
    b = io.BytesIO(); Image.new("RGB", (4, 4), color).save(b, "PNG"); return b.getvalue()


def sha(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode()
