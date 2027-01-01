"""QA-only wire HTTP/real PostgreSQL fixture runner. No production adapter.

Copy into detached FINAL_SHA backend/devtools, run ONLY in Linux network-none
container with disposable PostgreSQL Unix socket. Actual Chromium, images,
real media byte transfer, real browser contexts, real AI and AWS load are out of scope for this starter.
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import math
import multiprocessing as mp
import os
import random
import secrets
import socket
import ssl
import threading
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

STAGES = {"SMOKE": 3, "20": 20, "100": 100, "300": 300, "1000": 1000}
ADMIN_DB = "allio_fixture_admin"
ADMIN_USER = "fixture"
SOCKET_HOST = "/var/run/postgresql"
FORBIDDEN_ENV = ("DB_DSN", "APP_DB_DSN", "OPENAI_API_KEY", "OPENAI_API_KEY_FILE",
                 "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                 "GOOGLE_CLIENT_ID", "BROWSER_WORKER_TOKEN", "BROWSER_WORKER_URL",
                 "S3_BUCKET", "SESSION_SECRET")
ORIGINS = ("https://fixture-a.invalid", "https://fixture-b.invalid", "https://fixture-c.invalid")


def require_fixture_isolation():
    import psycopg
    if os.environ.get("CHAJA_FIXTURE_LOAD_WIRE") != "1":
        raise RuntimeError("fixture opt-in required")
    if os.name != "posix" or {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("must use Linux --network none (only loopback)")
    if any(os.environ.get(k) for k in FORBIDDEN_ENV):
        raise RuntimeError("real service environment must not be inherited")
    dsn = os.environ.get("CHAJA_FIXTURE_DB_DSN", "")
    conn = psycopg.conninfo.conninfo_to_dict(dsn)
    if set(conn) - {"host", "port", "user", "password", "dbname", "connect_timeout"}:
        raise RuntimeError("unexpected fixture DSN option")
    if (conn.get("host"), conn.get("user"), conn.get("dbname")) != (SOCKET_HOST, ADMIN_USER, ADMIN_DB):
        raise RuntimeError("requires dedicated fixture database/socket")
    return dsn


def disposable_db(admin):
    import psycopg
    from app.adapters.postgres.migrate import _material_purpose_ddl, _material_filename_ddl
    from psycopg import sql
    name = "allio_wire_" + uuid4().hex[:12]
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    dsn = psycopg.conninfo.make_conninfo(admin, dbname=name)
    try:
        with psycopg.connect(dsn, autocommit=True) as conn:
            ddl = Path(__file__).resolve().parents[2] / "database/schema/001-baseline.sql"
            conn.execute(ddl.read_text(encoding="utf8"), prepare=False)
            conn.execute("SET search_path = chajayou, pg_catalog")
            with conn.transaction():
                conn.execute(_material_purpose_ddl(), prepare=False)
                conn.execute(_material_filename_ddl(), prepare=False)
    except BaseException:
        drop_db(admin, name)
        raise
    return name, dsn


def drop_db(admin, name):
    import psycopg
    from psycopg import sql
    if not name.startswith("allio_wire_"):
        raise RuntimeError("not disposable")
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name)))


def fixture_certificate(directory):
    """A self-generated short-lived CA/cert trusted explicitly by fixture client."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID
    from ipaddress import ip_address
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "allio-fixture")])
    now = datetime.now(UTC)
    cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=1)).not_valid_after(now + timedelta(hours=4))
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip_address("127.0.0.1"))]), critical=False)
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .sign(key, hashes.SHA256()))
    crt, pem = directory / "fixture.crt", directory / "fixture.key"
    crt.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    pem.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                      serialization.NoEncryption()))
    pem.chmod(0o600)
    return str(crt), str(pem)


def serve(dsn, account_count, cert, key, target_sec, pipe, stop, artifact_dir):
    """Separate API process; injected ports only. Pass synthetic tokens via pipe, never artifacts."""
    import psycopg
    from psycopg.types.json import Jsonb
    import uvicorn
    from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
    from app.config import load_settings
    from app.main import create_app
    from app.ports.external import (AccessObservation, AttemptEvidence, EffectState, FieldState,
                                    ObservationEvidence, ObservationStatus, ObservedField, Tri)
    from app.ports.types import LessonRow, Purpose
    from app.services.container import Services
    from app.services.identity.service import IdentityService
    from app.services.write_projection import LessonTextMapping
    from tests.test_backend_user_flow import TITLE, ApprovedFixtureConverter

    from tests.r03.test_external_read import ReadSupport
    from tests.r03.fakes import FakeStorage
    from tests.r03.test_files_api import BASE, PNG, sha

    force_guard = require_fixture_isolation()
    if not force_guard:
        raise RuntimeError("not isolated")
    factory = PostgresUnitOfWorkFactory(PostgresSettings(conninfo=dsn))
    with psycopg.connect(dsn, autocommit=True) as conn:
        # The V12 schema functions resolve same-schema helpers via search_path.
        conn.execute("SET search_path = chajayou, pg_catalog")
        assert conn.execute("SELECT current_schema()").fetchone()[0] == "chajayou"
        assert conn.execute("SELECT to_regprocedure('valid_session_policy(jsonb)') IS NOT NULL").fetchone()[0]
        ids = [conn.execute(
            "INSERT INTO chajayou.platforms(version,name,is_supported,homepage_url,reference) "
            "VALUES (1,%s,true,%s,%s) RETURNING id",
            (f"Fixture{i}", origin, Jsonb({"version":1,"pages":[{"page_url":origin+"/lessons","items":[]}]}))
        ).fetchone()[0] for i, origin in enumerate(ORIGINS)]
    from dataclasses import replace
    lock = threading.Lock()
    attempts = {}
    owned = {}
    confirmed_effects = []
    unknown_account = [-1]

    class Browser:
        def observe_access(self, owner, target, purpose, work):
            return AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.YES, datetime.now(UTC))
        observe_access_existing = observe_access

        def observe(self, owner, target, scope, ref, work):
            with lock:
                rows = list(owned.get((owner, target.platform_id), {}).items())
            now = datetime.now(UTC)
            items = [{
                "url": url,
                "title": title,
                "observation": {
                    "registration_status": {"state":"present", "value":"active", "observed_at":now.isoformat()},
                    "exposure_status": {"state":"present", "value":"visible", "observed_at":now.isoformat()},
                    "review": {"state":"unsupported", "observed_at":now.isoformat()},
                    "student_requests": {"state":"unsupported", "observed_at":now.isoformat()},
                }
            } for url, title in rows]
            return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, items=items, observed_at=now)
        observe_existing = observe

        def execute(self, command, reference):
            claim = command.claim_record_id
            with lock:
                attempts[claim] = attempts.get(claim, 0) + 1
            time.sleep(target_sec)
            if command.account_id == unknown_account[0]:
                return AttemptEvidence(EffectState.UNKNOWN, claim, reason_code="response_lost")
            with lock:
                inventory = owned.setdefault((command.account_id, command.target.platform_id), {})
                if command.purpose is Purpose.CREATE:
                    url = ORIGINS[ids.index(command.target.platform_id)] + "/lessons/" + str(claim)
                    assert url not in inventory
                else:
                    url = command.target.url
                    assert url in inventory, "exact fixture target missing"
                if command.purpose is Purpose.DELETE:
                    del inventory[url]
                    observed = ()
                else:
                    title, = [i["value"] for i in command.inputs if i["field_id"] == "title"]
                    if command.purpose is Purpose.UPDATE:
                        assert inventory[url] != title, "unchanged fixture update"
                    inventory[url] = title
                    observed = (ObservedField("title",FieldState.PRESENT,title,"fixture:title"),)
                confirmed_effects.append(command.purpose.value)
            return AttemptEvidence(EffectState.CONFIRMED, claim, url, command.expected_effects, observed)

    class Converter(ApprovedFixtureConverter):
        def convert(self, request):
            base = super().convert(replace(request,purpose=Purpose.CREATE))
            title = request.latest["lesson"]["title"]
            item = {**base.items[0],"value":title}
            if request.purpose is Purpose.UPDATE:
                old = request.applied["content"]["lesson"]["title"]
                item.update(applied_diff="CHANGED" if old != title else "UNCHANGED", applied_value=old)
            return replace(base,items=[item],resolved_target_url=request.target_url)
    from devtools.fixture_browser_port import FixtureBrowserPort
    browser=FixtureBrowserPort(ids,ORIGINS,target_sec,artifact_dir,unknown_account)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    origin = f"https://127.0.0.1:{sock.getsockname()[1]}"
    settings = load_settings({
        "TRUSTED_ORIGINS":origin,"SESSION_SECRET":secrets.token_hex(48),
        "GOOGLE_CLIENT_ID":"fixture-only","CONSENT_POLICY_VERSION":"fixture-only",
        "EXTERNAL_EXECUTION_ENABLED":"true","MATERIALS_BASE_URL":BASE,
        "METRICS_BEARER_TOKEN":secrets.token_hex(48),
    })
    class FixtureStorage(FakeStorage):
        def issue_upload_grant(self, account_id, file_id, size_bytes, media_type, sha256, ttl_seconds):
            assert (size_bytes,media_type,sha256)==(len(PNG),"image/png",sha(PNG))
            grant=super().issue_upload_grant(account_id,file_id,size_bytes,media_type,sha256,ttl_seconds)
            # Simulate the storage PUT, not network transfer or real S3.
            self.put_staging(account_id,file_id,PNG,"image/png")
            return grant
    services = Services(
        uow_factory=factory,google_verifier=None,storage=FixtureStorage(),
        external_access=browser,external_commands=browser,support_policy=ReadSupport(),
        converter=Converter(),write_admission=lambda *a: True,
        write_text_mappings=tuple(LessonTextMapping(i,1,"sha256:fixture-rules","title") for i in ids),
    )
    if services.model_provider or services.ai_runtime or services.browser_worker_client or services.external_viewer:
        raise RuntimeError("only in-process deterministic fixture ports allowed")
    sessions = []
    codec = IdentityService(services, settings).codec
    for _ in range(account_count + 1):
        with factory() as uow:
            acct = uow.accounts.create("fixture-"+uuid4().hex)
            assert acct is not None
            now = datetime.now(UTC)
            lid = uuid4()
            uow.lessons.insert(LessonRow(lid,1,acct.id,None,{"lesson":{"title":TITLE}},
                                        None,[],now,now,None))
            assert uow.commit().value == "committed"
        token, csrf = codec.issue(acct.id, now)
        sessions.append((acct.id, str(lid), token, csrf))
    unknown_account[0] = sessions[-1][0]
    app = create_app(settings,services)
    # QA-only exception observer: safe static source locations; no exception
    # message, locals, raw URL, headers, IDs, body, or user data. Original handlers
    # remain authoritative. The path is passed by the isolated fixture process.
    from app.services.errors import ServiceUnavailable, MutationUnknown, ServiceInternalError
    import inspect
    from starlette.concurrency import run_in_threadpool
    from functools import wraps
    diag_file=Path(artifact_dir)/"server-error-diagnostics.jsonl"
    diag_count=0
    def observe_handler(handler):
        @wraps(handler)
        async def wrapped(request,exc):
            nonlocal diag_count
            if diag_count<100:
                diag_count+=1
                frames=[]
                tb=exc.__traceback__
                while tb:
                    mod=tb.tb_frame.f_globals.get("__name__","")
                    if mod.startswith(("app.services.","app.adapters.postgres.","app.api.")):
                        frames.append({"module":mod,"function":tb.tb_frame.f_code.co_name,"line":tb.tb_lineno})
                    tb=tb.tb_next
                rt=getattr(request.scope.get("route"),"path",None)
                route="W04" if rt in ("/works/{work_id}","/works/{work_id:int}") else "OTHER"
                row={"epoch_s":time.time(),"route":route,"exception_class":type(exc).__name__,"frames":frames[-12:]}
                with diag_file.open("a",encoding="utf8") as f:
                    f.write(json.dumps(row,separators=(",",":"))+"\n")
            if inspect.iscoroutinefunction(handler):
                return await handler(request,exc)
            return await run_in_threadpool(handler,request,exc)
        return wrapped
    for cls in (ServiceUnavailable,MutationUnknown,ServiceInternalError):
        if cls in app.exception_handlers:
            app.add_exception_handler(cls,observe_handler(app.exception_handlers[cls]))
    diag_file.touch()
    server = uvicorn.Server(uvicorn.Config(app, ssl_certfile=cert, ssl_keyfile=key,
                                            log_level="warning", access_log=False))
    def watch():
        stop.wait()
        server.should_exit = True
    threading.Thread(target=watch,daemon=True).start()
    pipe.send((origin, ids, sessions, settings.metrics_bearer_token))
    try:
        server.run(sockets=[sock])
    finally:
        pipe.send(browser.counts())
        pipe.close()


def percentile(values, quantile):
    return sorted(values)[max(0, math.ceil(len(values)*quantile)-1)] if values else None


async def driver(args, manifest, cert, dsn):
    import httpx
    import psycopg
    origin, ids, sessions, metrics_token = manifest
    unknown_session = sessions.pop()
    context = ssl.create_default_context(cafile=cert)
    async with httpx.AsyncClient(base_url=origin,verify=context,trust_env=False,timeout=5.0) as health:
        for _ in range(100):
            try:
                if (await health.get("/health")).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            await asyncio.sleep(.1)
        else:
            raise RuntimeError("fixture API startup failed")
    now = time.monotonic
    started = now()
    driver_started_epoch_s=time.time()
    request_rows, session_rows, resources, security, effect_times, queue_times = [], [], [], [], [], []
    inventories = {session[0]: [] for session in sessions}
    stopped = asyncio.Event()
    reasons = []
    active = 0
    active_peak = 0
    expected_claims = 0
    expected_confirmed = 0
    attempts_scheduled = 0
    drops = 0
    tasks = set()
    pools={name:asyncio.Queue() for name in ("read","edit","agency")}
    if args.stage=="SMOKE":
        for name,session in zip(pools,sessions):
            pools[name].put_nowait(session)
        agency_sessions=[]
    else:
        # 50% capacity reserve + two identities per role; no simultaneous reuse.
        n=STAGES[args.stage]; offset=0; agency_sessions=[]
        for name,share in (("read",.7),("edit",.2),("agency",.1)):
            count=math.ceil(n*share*1.5)+2
            selected=sessions[offset:offset+count]
            assert len(selected)==count
            for session in selected:
                pools[name].put_nowait(session)
            if name=="agency":
                agency_sessions=selected
            offset+=count

    def stop(reason):
        if reason not in reasons:
            reasons.append(reason)
        stopped.set()

    client_diag=args.artifact_dir/"client-error-diagnostics.jsonl"
    client_diag.touch()
    def diagnostic(route,method,status,expected,ms,security,operation,prior,error_code):
        # Only explicitly allowlisted envelope codes; no raw response or IDs.
        allowed={"BAD_REQUEST","AUTH_REQUIRED","NOT_FOUND","METHOD_NOT_ALLOWED","INTERNAL_ERROR","UNAVAILABLE","ACCOUNT_RETIRED","CSRF_INVALID","CONFLICT","UNPROCESSABLE","MUTATION_UNKNOWN","TRANSPORT"}
        safe_code=error_code if isinstance(error_code,str) and error_code in allowed else "OTHER"
        row={"epoch_s":time.time(),"offset_s":round(now()-started,3),"route":route,
             "method":method,"status":status,"expected":expected,"ms":round(ms,3),
             "security":security,"poll_operation":operation,"prior_poll_status":prior,"error_code":safe_code}
        with client_diag.open("a",encoding="utf8") as f:
            f.write(json.dumps(row,separators=(",",":"))+"\n")

    class User:
        def __init__(self, session):
            self.account, self.lesson, self.token, self.csrf = session
            self.poll_operation="not_poll"
            self.poll_status="not_poll"
            self.client = httpx.AsyncClient(base_url=origin,verify=context,trust_env=False,
                    timeout=httpx.Timeout(5.0),headers={"Origin":origin,"X-CSRF-Token":self.csrf,
                    "Cookie":f"session={self.token}; XSRF-TOKEN={self.csrf}"})

        async def request(self, method,path,route,expected,payload=None,headers=None,security_case=False):
            if not path.startswith("/") or path.startswith("//"):
                raise RuntimeError("not same origin path")
            sent = now()
            try:
                kwargs = {"json": payload} if payload is not None else {}
                if headers is not None:
                    kwargs["headers"] = headers
                resp = await self.client.request(method,path,**kwargs)
                ok = resp.status_code == expected
                ms = (now()-sent)*1000
                row = {"offset_s":round(sent-started,3),"route":route,"status":resp.status_code,
                       "expected":expected,"ms":round(ms,3),"ok":ok,"security":security_case,
                       "request_body_bytes":len(resp.request.content),"response_body_bytes":len(resp.content)}
                request_rows.append(row)
                if not ok:
                    try:
                        error_code=resp.json().get("code")
                    except (ValueError,AttributeError):
                        error_code=None
                    diagnostic(route,method,resp.status_code,expected,ms,security_case,self.poll_operation,self.poll_status,error_code)
                    raise AssertionError(f"unexpected status {route}")
                return resp
            except httpx.HTTPError:
                diagnostic(route,method,0,expected,(now()-sent)*1000,security_case,self.poll_operation,self.poll_status,"TRANSPORT")
                request_rows.append({"offset_s":round(sent-started,3),"route":route,"status":0,
                     "expected":expected,"ms":round((now()-sent)*1000,3),"ok":False,"security":security_case,
                     "request_body_bytes":0,"response_body_bytes":0})
                raise

        async def poll(self, location, operation="other"):
            self.poll_operation=operation
            self.poll_status="first"
            t = now()
            if not location.startswith("/works/"):
                raise AssertionError("invalid work location")
            first = True
            while now()-t <= args.work_timeout_sec:
                result = (await self.request("GET",location,"W04",200)).json()["data"]
                status = result.get("status")
                self.poll_status=status if status in ("accepted","running","interaction_required","ended") else "other"
                if first and status != "accepted":
                    queue_times.append({"offset_s":t-started,"upper_s":now()-t})
                    first=False
                if first and now()-t > 60:
                    stop("queue_age_above_60_seconds")
                    raise AssertionError("queue age")
                if status == "ended":
                    self.poll_operation="not_poll"
                    self.poll_status="not_poll"
                    return result,now()-t
                await asyncio.sleep(.6)
            raise AssertionError("work timeout")

        async def observe(self, platforms):
            r = await self.request("POST","/external-targets/observe","W02",202,
                     {"targets":[{"platform_id":i} for i in platforms],"allow_login":False})
            result,_ = await self.poll(r.headers["location"], "READ")
            assert len(result["results"]) == len(platforms)
            assert all(x["read_status"] == "confirmed" for x in result["results"])
            return result

        async def read(self):
            await self.request("GET","/account","A02",200)
            await self.request("GET","/lessons","L02",200)
            await self.request("GET",f"/lessons/{self.lesson}","L03",200)
            await self.request("GET","/platforms","P01",200)
            await self.observe([ids[0]])

        async def edit(self):
            from tests.r03.test_files_api import PNG, sha
            generated=(await self.request("POST","/materials/uploads","F01-grant",201,
                      {"size_bytes":len(PNG),"media_type":"image/png","sha256":sha(PNG)})).json()["data"]
            uploaded=[{"url":generated["url"],"targets":["/draft/lesson"]}]
            created = await self.request("POST","/lessons","L01",201,
                {"snapshot_type":"draft","content":{"lesson":{"title":"fixture draft"}},"materials":uploaded})
            lid=created.json()["data"]["lesson_id"]
            await self.request("GET",f'/materials/{generated["file_id"]}',"F02-owner-grant",303)
            await self.request("PUT",f"/lessons/{lid}/latest","L05",200,
                {"content":{"lesson":{"title":"fixture saved"}},"materials":[]})
            result=(await self.request("GET",f"/lessons/{lid}","L03",200)).json()["data"]
            assert result["latest"]["lesson"]["title"]=="fixture saved"

        async def agency(self, unknown=False, chain=None, record=None, phase="measured"):
            nonlocal expected_claims, expected_confirmed
            chain = chain or (("CREATE",) if unknown else ("CREATE","UPDATE","DELETE"))
            await self.request("PATCH","/account/settings","A05",200,{"background_access":True})
            if chain[0]=="CREATE":
                unique_title = "Fixture " + uuid4().hex[:10]
                created=await self.request("POST","/lessons","L01",201,
                        {"snapshot_type":"latest","content":{"lesson":{"title":unique_title}},"materials":[]})
                lid=created.json()["data"]["lesson_id"]
                exact_urls=set()
            else:
                assert record is not None
                lid,unique_title,old_urls=record
                exact_urls=set(old_urls)
            targets=[{"lesson_id":lid,"platform_id":i} for i in ids]
            first_location=None
            work_s=0.0
            for operation in chain:
                if operation=="UPDATE":
                    unique_title = "Fixture " + uuid4().hex[:10] + " updated"
                    await self.request("PUT",f"/lessons/{lid}/latest","L05",200,
                         {"content":{"lesson":{"title":unique_title}},"materials":[]})
                r=(await self.request("POST","/preparations","W01",200,
                  {"operation":operation,"targets":targets})).json()["data"]
                assert len(r["targets"])==len(ids) and all(x["executable"] for x in r["targets"])
                body={"preparation_id":r["preparation_id"],"targets":targets}
                t=now()
                submitted=await self.request("POST","/executions","W03-wire-202",202,body)
                if first_location is None:
                    first_location=submitted.headers["location"]
                expected_claims+=len(ids)
                if not unknown:
                    expected_confirmed+=len(ids)
                outcome, _ = await self.poll(submitted.headers["location"], operation)
                work_s += now()-t
                effect_times.append({"offset_s": t-started,"operation":operation,"duration_s":now()-t,"security":unknown,"phase":phase})
                assert len(outcome["results"])==len(ids)
                wanted="unknown" if unknown else "confirmed"
                assert all(i["external_effect"]==wanted for i in outcome["results"]), operation
                repeated=await self.request("POST","/executions","W03-repeat",202,body,security_case=True)
                assert repeated.json()==submitted.json()
                detail=(await self.request("GET",f"/lessons/{lid}","L03",200)).json()["data"]
                if unknown:
                    assert not detail["applied"]
                    continue
                lookup=await self.observe(ids)
                seen={i["url"]:i["title"] for r in lookup["results"] for i in r["items"]}
                applied=detail.get("applied") or []
                if operation=="CREATE":
                    exact_urls={i["url"] for i in applied}
                    assert len(exact_urls)==len(ids)
                if operation=="DELETE":
                    assert not applied and exact_urls.isdisjoint(seen)
                    assert detail["latest"]["lesson"]["title"]==unique_title
                else:
                    assert {i["url"] for i in applied}==exact_urls
                    assert exact_urls <= seen.keys()
                    assert all(seen[url]==unique_title for url in exact_urls)
                    assert all(i["content"]["lesson"]["title"]==unique_title for i in applied)
            retained=None if unknown or chain[-1]=="DELETE" else (lid,unique_title,tuple(exact_urls))
            return work_s, first_location, retained

    # Negative probes do not share a real account. All account/lesson values are synthetic.
    user=User(sessions[0])
    try:
        await user.request("GET",f"/lessons/{sessions[1][1]}","foreign-L03",404,security_case=True)
        await user.request("PATCH","/account/settings","bad-CSRF",403,{"background_access":True},
                           headers={"X-CSRF-Token":"fixture-mismatch"},security_case=True)
        security.extend(["foreign-L03-denied","CSRF-denied"])
    finally:
        await user.client.aclose()

    fault=User(unknown_session)
    try:
        _, fault_location, _ = await fault.agency(unknown=True,phase="security")
        foreign=User(sessions[0])
        try:
            await foreign.request("GET",fault_location,"foreign-W04",404,security_case=True)
            security.append("foreign-W04-denied")
        finally:
            await foreign.client.aclose()
        security.append("UNKNOWN-three-targets-no-blind-retry")
    finally:
        await fault.client.aclose()

    # Dedicated 20-at-once API waves, before mixed-session load. Each wave
    # submits exactly one route on distinct synthetic users; dependencies are
    # established by prior wave and excluded from that route's metric.
    probe_stats={}
    async def api_waves():
        nonlocal expected_claims,expected_confirmed
        from tests.r03.test_files_api import PNG,sha
        n=100 if args.readiness_only and args.stage=="100" else 20
        users=[User(session) for session in sessions[:n]]
        assert len(users)==n
        async def metrics_snapshot():
            import re
            async with httpx.AsyncClient(base_url=origin,verify=context,trust_env=False,timeout=3) as probe:
                response=await probe.get("/_internal/metrics",headers={"Authorization":"Bearer "+metrics_token})
                assert response.status_code==200
            results={}
            for line in response.text.splitlines():
                match=re.fullmatch(r'(domain_duration_seconds|work_wait_seconds|db_query_duration_seconds)_bucket\{([^}]+)\}\s+([0-9.eE+\-]+)',line)
                if not match: continue
                metric,label_text,count=match.groups()
                labels=dict(re.findall(r'([a-z_]+)="([^"]*)"',label_text)); bucket=labels.pop("le")
                key=metric+"/"+"/".join(v for k,v in sorted(labels.items()))
                results.setdefault(key,{})[float("inf") if bucket=="+Inf" else float(bucket)]=float(count)
            return results
        def resource_snapshot():
            cpu={k:int(v) for k,v in (line.split() for line in Path("/sys/fs/cgroup/cpu.stat").read_text().splitlines())}
            return {"usage_usec":cpu.get("usage_usec"),"throttled_usec":cpu.get("throttled_usec"),
                    "memory_current_bytes":int(Path("/sys/fs/cgroup/memory.current").read_text())}
        async def wave(route,call):
            before=await metrics_snapshot(); resource_before=resource_snapshot()
            begin=len(request_rows); t=now()
            values=await asyncio.gather(*(call(u,i) for i,u in enumerate(users)),return_exceptions=True)
            rows=[x for x in request_rows[begin:] if x["route"]==route]
            durations=[x["ms"] for x in rows]
            probe_stats[route]={"concurrency":len(users),"count":len(rows),"success":sum(x["ok"] for x in rows),
                "p50_ms":percentile(durations,.50),"p95_ms":percentile(durations,.95),"p99_ms":percentile(durations,.99),"elapsed_s":now()-t}
            after=await metrics_snapshot(); resource_after=resource_snapshot()
            metrics={}
            for key,end in after.items():
                first=before.get(key,{})
                delta={b:n-first.get(b,0) for b,n in end.items()}
                count=delta.get(float("inf"),0)
                if count<=0: continue
                bound=next((b for b,v in sorted(delta.items()) if v>=math.ceil(.95*count)),float("inf"))
                metrics[key]={"calls":int(count),"p95_upper_s":bound if math.isfinite(bound) else None}
            probe_stats[route]["module_sql_histograms"]=metrics
            probe_stats[route]["cpu_usage_usec_delta"]=resource_after["usage_usec"]-resource_before["usage_usec"]
            probe_stats[route]["cpu_throttled_usec_delta"]=resource_after["throttled_usec"]-resource_before["throttled_usec"]
            probe_stats[route]["memory_current_bytes_after"]=resource_after["memory_current_bytes"]
            assert len(rows)>=len(users) and all(x["ok"] for x in rows), route
            assert not any(isinstance(x,BaseException) for x in values), route
            assert probe_stats[route]["p95_ms"]<=2000 and probe_stats[route]["p99_ms"]<=5000, route
            return values
        try:
            await wave("A02",lambda u,i:u.request("GET","/account","A02",200))
            await wave("L02",lambda u,i:u.request("GET","/lessons","L02",200))
            await wave("L03",lambda u,i:u.request("GET",f"/lessons/{u.lesson}","L03",200))
            await wave("P01",lambda u,i:u.request("GET","/platforms","P01",200))
            if args.readiness_only and args.stage=="100":
                return  # light read burst only; heavy endpoint readiness stays 20
            await wave("A05",lambda u,i:u.request("PATCH","/account/settings","A05",200,{"background_access":True}))
            grants=await wave("F01-grant",lambda u,i:u.request("POST","/materials/uploads","F01-grant",201,
                         {"size_bytes":len(PNG),"media_type":"image/png","sha256":sha(PNG)}))
            files=[r.json()["data"] for r in grants]
            titles=["Probe "+uuid4().hex[:10] for _ in users]
            created=await wave("L01",lambda u,i:u.request("POST","/lessons","L01",201,
                         {"snapshot_type":"draft","content":{"lesson":{"title":titles[i]}},
                          "materials":[{"url":files[i]["url"],"targets":["/draft/lesson"]}]}))
            lids=[r.json()["data"]["lesson_id"] for r in created]
            await wave("F02-owner-grant",lambda u,i:u.request("GET",f'/materials/{files[i]["file_id"]}',"F02-owner-grant",303))
            await wave("L05",lambda u,i:u.request("PUT",f"/lessons/{lids[i]}/latest","L05",200,
                        {"content":{"lesson":{"title":titles[i]}},"materials":[]}))
            targets=[[{"lesson_id":lid,"platform_id":p} for p in ids] for lid in lids]
            prep=await wave("W01",lambda u,i:u.request("POST","/preparations","W01",200,
                        {"operation":"CREATE","targets":targets[i]}))
            prepared=[r.json()["data"] for r in prep]
            assert all(len(x["targets"])==3 and all(t["executable"] for t in x["targets"]) for x in prepared)
            await wave("W02",lambda u,i:u.observe(ids))
            submitted=await wave("W03-wire-202",lambda u,i:u.request("POST","/executions","W03-wire-202",202,
                        {"preparation_id":prepared[i]["preparation_id"],"targets":targets[i]}))
            expected_claims+=len(users)*len(ids)
            outcomes=await wave("W04",lambda u,i:u.poll(submitted[i].headers["location"]))
            assert all(len(result["results"])==3 and all(t["external_effect"]=="confirmed" for t in result["results"])
                       for result,_ in outcomes)
            expected_confirmed+=len(users)*len(ids)
            # Verify each exact post via internal and external reads, then remove.
            for i,u in enumerate(users):
                detail=(await u.request("GET",f"/lessons/{lids[i]}","L03",200)).json()["data"]
                applied=detail["applied"]
                urls=tuple(x["url"] for x in applied)
                assert len(urls)==3 and all(x["content"]["lesson"]["title"]==titles[i] for x in applied)
                observed=await u.observe(ids)
                seen={x["url"]:x["title"] for result in observed["results"] for x in result["items"]}
                assert all(seen[url]==titles[i] for url in urls)
                await u.agency(chain=("DELETE",),record=(lids[i],titles[i],urls),phase="api-probe-cleanup")
        finally:
            await asyncio.gather(*(u.client.aclose() for u in users))
    if args.readiness_only:
        try:
            await api_waves()
        except Exception as exc:
            stop("api_probe_failure:"+type(exc).__name__)

    if args.readiness_only:
        # Explicit short endpoint readiness, not a 600-second active-session capacity pass.
        required={"A02","L02","L03","P01"} if args.stage=="100" else {"A02","L02","L03","P01","A05","F01-grant","F02-owner-grant","L01","L05","W01","W02","W03-wire-202","W04"}
        if set(probe_stats)!=required or (args.artifact_dir/"resource-stop.txt").exists():
            stop("readiness_coverage_or_resource_gate")
        with (args.artifact_dir/"requests.csv").open("w",encoding="utf8",newline="") as out:
            writer=csv.DictWriter(out,fieldnames=["offset_s","route","status","expected","ms","ok","security","request_body_bytes","response_body_bytes"])
            writer.writeheader(); writer.writerows(request_rows)
        return {"stage":args.stage,"scope":"short endpoint waves only, NOT sustained concurrent sessions",
                "seed":args.seed,"readiness_only":True,"isolated_api_probe":probe_stats,
                "expected_claims":expected_claims,"expected_confirmed":expected_confirmed,"stop_reasons":reasons,
                "security":security,"actual_external_calls":0,"actual_model_calls":0,"drops":0,
                "elapsed_s":now()-started,"driver_started_epoch_s":driver_started_epoch_s}

    # Stage20: seed one owned linked lesson per account before ramp; no measured setup traffic.
    # Real application W01/W03/W04 and independent reads; all external data synthetic.
    if args.stage!="SMOKE" and not reasons:
        for session in agency_sessions:
            user=User(session)
            try:
                _,_,record=await user.agency(chain=("CREATE",),phase="setup")
                inventories[session[0]].append(record)
            finally:
                await user.client.aclose()

    # Exclude warm-up/preflight requests from SLO samples; retain raw rows.
    measured_start = now() + (0 if args.stage=="SMOKE" else args.ramp_sec+args.warm_up_sec)
    measured_end = measured_start + (30 if args.stage=="SMOKE" else args.measure_sec)
    launch_start=now()
    end=measured_end
    rng = random.Random(args.seed)
    sample_finished = asyncio.Event()

    def db_sample():
        with psycopg.connect(dsn,connect_timeout=3,autocommit=True) as conn:
            conn.execute("SET statement_timeout = '2s'")
            ceiling=conn.execute("SHOW max_connections").fetchone()[0]
            count=conn.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database()").fetchone()[0]
            waits=dict(conn.execute("SELECT coalesce(wait_event_type, 'none'),count(*) FROM pg_stat_activity WHERE datname=current_database() GROUP BY 1").fetchall())
            return int(ceiling),count,waits

    async def sample():
        last_cpu=None
        async with httpx.AsyncClient(base_url=origin,verify=context,trust_env=False,timeout=3) as probe:
            while not sample_finished.is_set():
                if (args.artifact_dir/"resource-stop.txt").exists():
                    stop("browser_or_database_resource_guard")
                pids=int(Path("/sys/fs/cgroup/pids.current").read_text())
                pids_max=int(Path("/sys/fs/cgroup/pids.max").read_text())
                if pids/pids_max>=.8:
                    stop("cgroup_pids_80_percent")
                try:
                    cap=Path("/sys/fs/cgroup/memory.max").read_text().strip()
                    used=int(Path("/sys/fs/cgroup/memory.current").read_text())
                    limit=int(cap) if cap!="max" else None
                    cpu={k:int(v) for k,v in (line.split() for line in Path("/sys/fs/cgroup/cpu.stat").read_text().splitlines())}
                    quota=Path("/sys/fs/cgroup/cpu.max").read_text().split()
                    cpu_limit=int(quota[0])/int(quota[1]) if quota[0]!="max" else None
                    tm=now()
                    cpu_pct=None if last_cpu is None or cpu_limit is None else (cpu["usage_usec"]-last_cpu[1])/1e6/(tm-last_cpu[0])/cpu_limit*100
                    last_cpu=(tm,cpu["usage_usec"])
                    stats=os.statvfs(args.artifact_dir)
                    disc=100*(stats.f_bavail/stats.f_blocks)
                    db_limit,db_connections,db_waits=await asyncio.to_thread(db_sample)
                    m=await probe.get("/_internal/metrics",headers={"Authorization":"Bearer "+metrics_token})
                    assert m.status_code==200
                    pending=[float(line.rsplit(" ",1)[-1]) for line in m.text.splitlines()
                             if line.startswith("work_pending{")]
                    memfree=(1-used/limit)*100 if limit else None
                    lo=next(line.split(":",1)[1].split() for line in Path("/proc/net/dev").read_text().splitlines() if line.strip().startswith("lo:"))
                    resources.append({"offset_s":round(tm-started,3),"active":active,"memory_free_pct":memfree,
                                     "loopback_rx_bytes":int(lo[0]),"loopback_tx_bytes":int(lo[8]),
                                     "cpu_pct":cpu_pct,"disk_free_pct":disc,"db_connections":db_connections,
                                     "db_max_connections":db_limit,"db_wait_event_types":db_waits,"work_pending":sum(pending),
                                     "cpu_quota_cpus":cpu_limit,"cpu_throttle_count":cpu.get("nr_throttled"),"cpu_throttled_usec":cpu.get("throttled_usec"),
                                     "raw_metrics":m.text})
                    if limit is None or cpu_limit is None:
                        stop("missing_container_resource_limits")
                    if len(resources)>=2:
                        prev=resources[-2:]
                        if all(x["cpu_pct"] is not None and x["cpu_pct"]>90 for x in prev):
                            stop("cpu_90_percent")
                        if all(x["memory_free_pct"] is not None and x["memory_free_pct"]<10 for x in prev):
                            stop("memory_below_10_percent")
                        if all(x["disk_free_pct"]<15 for x in prev):
                            stop("disk_below_15_percent")
                        if all(x["db_connections"]/x["db_max_connections"]>.9 for x in prev):
                            stop("db_connections_above_90_percent")
                    recent=[r for r in request_rows if r["offset_s"]>=tm-started-120 and not r["security"]]
                    if tm-launch_start>=120 and len(recent)>20 and sum(not r["ok"] for r in recent)/len(recent)>.02:
                        stop("http_error_rate_above_2_percent")
                except Exception as exc:
                    stop("lost_telemetry:"+type(exc).__name__)
                try:
                    await asyncio.wait_for(sample_finished.wait(),timeout=10)
                except asyncio.TimeoutError:
                    pass

    async def session_work(session, group, idx, desired, dwell_s):
        nonlocal active, active_peak
        began=now()
        active+=1
        active_peak=max(active_peak,active)
        user=User(session)
        ok=False
        work_s=None
        error=None
        try:
            if group=="read":
                await user.read()
            elif group=="edit":
                await user.edit()
            else:
                if args.stage=="SMOKE":
                    work_s,_,_=await user.agency()
                else:
                    # 40% create / 40% update / 20% delete in successive agency sessions.
                    # A selected owner can only modify/delete their own independently seeded record.
                    op=("CREATE","UPDATE","CREATE","UPDATE","DELETE")[(idx//10)%5]
                    owned= inventories[session[0]]
                    record=owned[0] if op!="CREATE" and owned else None
                    if op!="CREATE" and record is None:
                        stop("fixture_inventory_exhausted")
                        raise AssertionError("missing owned fixture")
                    work_s,_,retained=await user.agency(chain=(op,),record=record)
                    if op!="CREATE":
                        owned.pop(0)
                    if retained is not None:
                        owned.append(retained)
            # A roughly 4 minute active session with randomized dwell; this is
            # not a claim of observed real-user behavior.
            await asyncio.sleep(max(0,dwell_s-(now()-began)))
            ok=True
        except Exception as exc:
            error=type(exc).__name__
            stop("session_failed:"+error)
        finally:
            active-=1
            await user.client.aclose()
            pools[group].put_nowait(session)
            session_rows.append({"index":idx,"group":group,"start_s":round(began-started,3),
                      "arrival_lag_ms":round((began-desired)*1000,3),"duration_s":round(now()-began,3),
                      "ok":ok,"work_s":work_s,"error":error})

    sampler=asyncio.create_task(sample())
    try:
        i=0
        due=launch_start
        rate=STAGES[args.stage]/240.0
        while not stopped.is_set() and due<end:
            if args.stage=="SMOKE" and i>=3:
                break
            delay=max(0,due-now())
            try:
                await asyncio.wait_for(stopped.wait(),timeout=delay)
            except asyncio.TimeoutError:
                pass
            if stopped.is_set():
                break
            attempts_scheduled+=1
            group=("read","edit","agency")[i] if args.stage=="SMOKE" else (
                "read" if i%10<7 else "edit" if i%10<9 else "agency")
            try:
                session=pools[group].get_nowait()
                if group=="agency" and args.stage!="SMOKE" and ("CREATE","UPDATE","CREATE","UPDATE","DELETE")[(i//10)%5]!="CREATE":
                    available=pools[group].qsize()+1
                    while not inventories[session[0]] and available>0:
                        pools[group].put_nowait(session)
                        session=pools[group].get_nowait()
                        available-=1
                    if not inventories[session[0]]:
                        pools[group].put_nowait(session)
                        raise asyncio.QueueEmpty
            except asyncio.QueueEmpty:
                drops+=1
                if drops>0:
                    stop("arrival_unadmitted")
            else:
                dwell=.01 if args.stage=="SMOKE" else rng.uniform(192,288)
                task=asyncio.create_task(session_work(session,group,i,due,dwell))
                tasks.add(task)
                task.add_done_callback(tasks.discard)
            i+=1
            if args.stage=="SMOKE":
                due=now()
            else:
                # Invert the cumulative linear arrival ramp, then constant open arrivals.
                # Start at 5% of target rate and ramp to 100% over ramp_sec.
                ramp_total=rate*args.ramp_sec*.525
                if i<=ramp_total:
                    offset=args.ramp_sec*(-.05+math.sqrt(.05**2+2*.95*i/(rate*args.ramp_sec)))/.95
                else:
                    offset=args.ramp_sec+(i-ramp_total)/rate
                due=launch_start+offset
                if now()-due>1:
                    stop("arrival_scheduler_lag_above_1_second")
        if tasks:
            _, unfinished=await asyncio.wait(set(tasks),timeout=args.drain_sec)
            if unfinished:
                stop("unfinished_sessions_after_drain")
                for task in unfinished:
                    task.cancel()
                await asyncio.gather(*unfinished,return_exceptions=True)
    finally:
        sample_finished.set()
        await sampler
    # Capture measured SLO window before teardown; strip all remaining synthetic items.
    # Cleanup is isolated, excluded from measured intervals and never retries unknown effects.
    if args.stage!="SMOKE" and not reasons:
        for session in sessions:
            user=User(session)
            try:
                for record in list(inventories[session[0]]):
                    await user.agency(chain=("DELETE",),record=record,phase="cleanup")
                    inventories[session[0]].remove(record)
            except Exception as exc:
                stop("cleanup_failed:"+type(exc).__name__)
                break
            finally:
                await user.client.aclose()
    measured=[r for r in request_rows if not r["security"]
              and measured_start-started<=r["offset_s"]<=measured_end-started]
    route_stats={}
    for route in sorted({r["route"] for r in measured}):
        xs=[r for r in measured if r["route"]==route]
        route_stats[route]={"count":len(xs),"success_rate":sum(x["ok"] for x in xs)/len(xs),
            "p50_ms":percentile([x["ms"] for x in xs],.5),
            "p95_ms":percentile([x["ms"] for x in xs],.95),
            "p99_ms":percentile([x["ms"] for x in xs],.99),
            "request_body_bytes":sum(x["request_body_bytes"] for x in xs),"response_body_bytes":sum(x["response_body_bytes"] for x in xs)}
    if not route_stats or not all(x["p95_ms"]<=2000 and x["p99_ms"]<=5000 and x["success_rate"]>=.99
                                 for x in route_stats.values()):
        stop("latency_or_success_gate")
    # Bounded Prometheus histogram deltas from actual app instrumented modules.
    # Highest finite bucket is 10s; +Inf at p95 is deliberately a failed/unbounded result.
    import re
    def histograms(sample):
        result={}
        for line in sample["raw_metrics"].splitlines():
            match=re.fullmatch(r'(domain_duration_seconds|work_wait_seconds|db_query_duration_seconds)_bucket\{([^}]+)\}\s+([0-9.eE+\-]+)',line)
            if not match:
                continue
            metric,label_text,count=match.groups()
            labels=dict(re.findall(r'([a-z_]+)="([^"]*)"',label_text))
            bucket=labels.pop("le")
            key=(metric,tuple(sorted(labels.items())))
            result.setdefault(key,{})[float("inf") if bucket=="+Inf" else float(bucket)]=float(count)
        return result
    module_stats={}
    measured_samples=[x for x in resources if measured_start-started<=x["offset_s"]<=measured_end-started]
    if len(measured_samples)>=2:
        first_hist,last_hist=histograms(measured_samples[0]),histograms(measured_samples[-1])
        for (metric,labels),end_hist in last_hist.items():
            begin_hist=first_hist.get((metric,labels),{})
            delta={b:n-begin_hist.get(b,0) for b,n in end_hist.items()}
            count=delta.get(float("inf"),0)
            if count<=0:
                continue
            bound=next((b for b,n in sorted(delta.items()) if n>=math.ceil(.95*count)),float("inf"))
            label="/".join([metric]+[v for k,v in labels])
            module_stats[label]={"count":int(count),"p95_upper_s":bound if math.isfinite(bound) else None}
    if args.stage!="SMOKE" and (not module_stats or not any(k.startswith("work_wait_seconds") for k in module_stats) or not any(k.startswith("db_query_duration_seconds") for k in module_stats)):
        stop("missing_module_queue_histogram")
    if args.stage!="SMOKE" and any(v["p95_upper_s"] is None or v["p95_upper_s"]>30 for k,v in module_stats.items() if k.startswith("work_wait_seconds")):
        stop("backend_queue_p95_gate")
    measured_active=[r["active"] for r in resources
                  if measured_start-started<=r["offset_s"]<=measured_end-started]
    if args.stage!="SMOKE" and (not measured_active or abs(sum(measured_active)/len(measured_active)-STAGES[args.stage])>STAGES[args.stage]*.1):
        stop("target_active_sessions_not_achieved")
    measured_effects=[x for x in effect_times if not x["security"] and measured_start-started<=x["offset_s"]<=measured_end-started]
    effect_p95=percentile([x["duration_s"] for x in measured_effects],.95)
    queue_p95=percentile([x["upper_s"] for x in queue_times if measured_start-started<=x["offset_s"]<=measured_end-started],.95)
    if queue_p95 is None or queue_p95>30:
        stop("queue_observed_upper_p95_gate")
    measured_mix={op:sum(x["operation"]==op for x in measured_effects) for op in ("CREATE","UPDATE","DELETE")}
    if args.stage!="SMOKE" and (not all(measured_mix.values()) or any(abs(measured_mix[op]/sum(measured_mix.values())-share)>.15 for op,share in (("CREATE",.4),("UPDATE",.4),("DELETE",.2)))):
        stop("agency_mix_gate")
    if effect_p95 is None or effect_p95>300:
        stop("effect_terminal_duration_gate")
    if not resources:
        stop("no_resource_samples")
    if not session_rows or sum(r["ok"] for r in session_rows)/len(session_rows)<.99:
        stop("session_completion_gate")
    if args.stage!="SMOKE" and not all(r["memory_free_pct"]>=20 and r["disk_free_pct"]>=20 and r["db_connections"]/r["db_max_connections"]<.7 for r in resources):
        stop("resource_headroom_gate")
    if args.stage!="SMOKE" and any(r["cpu_pct"] is not None and r["cpu_pct"]>=80 for r in resources):
        stop("cpu_headroom_gate")
    args.artifact_dir.mkdir(parents=True,exist_ok=True)
    with (args.artifact_dir/"requests.csv").open("w",encoding="utf8",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=["offset_s","route","status","expected","ms","ok","security","request_body_bytes","response_body_bytes"])
        writer.writeheader()
        writer.writerows(request_rows)
    (args.artifact_dir/"sessions.json").write_text(json.dumps(session_rows,indent=2),encoding="utf8")
    (args.artifact_dir/"resources.json").write_text(json.dumps(resources,indent=2),encoding="utf8")
    (args.artifact_dir/"effect-times.json").write_text(json.dumps(effect_times,indent=2),encoding="utf8")
    return {"stage":args.stage,"scope":"wire HTTPS + real disposable PostgreSQL + actual headed Chromium synthetic local DOM port; no actual platform or production RPC/WSS",
            "seed":args.seed,"isolated_api_probe":probe_stats,"routes":route_stats,"effect_terminal_p95_s":effect_p95,"queue_observed_upper_p95_s":queue_p95,"measured_agency_mix":measured_mix,"module_histogram_p95":module_stats,"active_peak":active_peak,"measured_active":measured_active,
            "scheduled_arrivals":attempts_scheduled,"drops":drops,"sessions":len(session_rows),
            "completed":sum(r["ok"] for r in session_rows),"expected_claims":expected_claims,
            "expected_confirmed":expected_confirmed,"security":security,"stop_reasons":reasons,
            "actual_external_calls":0,"actual_model_calls":0,"target_sec":args.fixture_target_sec,
            "driver_started_epoch_s":driver_started_epoch_s,"started_offset_s":0,"measured_start_s":measured_start-started,"measured_end_s":measured_end-started}


def main():
    import tempfile
    parser=argparse.ArgumentParser()
    parser.add_argument("--stage",choices=STAGES,required=True)
    parser.add_argument("--seed",type=int,default=20270101)
    parser.add_argument("--ramp-sec",type=int,default=120)
    parser.add_argument("--warm-up-sec",type=int,default=240)
    parser.add_argument("--measure-sec",type=int,default=600)
    parser.add_argument("--drain-sec",type=int,default=360)
    parser.add_argument("--work-timeout-sec",type=int,default=300)
    parser.add_argument("--fixture-target-sec",type=float,default=.05)
    parser.add_argument("--artifact-dir",type=Path,required=True)
    parser.add_argument("--previous-summary",type=Path)
    parser.add_argument("--readiness-only",action="store_true")
    args=parser.parse_args()
    if args.readiness_only and args.stage not in ("20","100"):
        raise SystemExit("readiness-only valid for stages 20 and 100")
    if args.stage not in ("SMOKE","20"):
        # Only the dedicated QA workflow may supply the previous immutable gate.
        # Capacity verdict is limited to synthetic API+DB, never external browser contexts.
        prev={"100":"20","300":"100","1000":"300"}[args.stage]
        if not args.previous_summary:
            raise SystemExit("preceding stage PASS summary required")
        evidence=json.loads(args.previous_summary.read_text(encoding="utf8"))
        expected_verdict=f"PASS_READINESS{prev}" if args.stage in ("100","300") else f"PASS_STAGE{prev}_FIXTURE"
        if evidence.get("stage")!=prev or evidence.get("stop_reasons") or evidence.get("verdict")!=expected_verdict:
            raise SystemExit("preceding stage did not pass")
        if evidence.get("candidate_sha")!=os.environ.get("CHAJA_FIXTURE_CANDIDATE_SHA"):
            raise SystemExit("preceding candidate differs")
    sha=os.environ.get("CHAJA_FIXTURE_CANDIDATE_SHA","")
    if len(sha)!=40 or any(c not in "0123456789abcdef" for c in sha):
        raise SystemExit("fixed candidate SHA required")
    if not (0<=args.fixture_target_sec<=120 and args.ramp_sec>0 and args.warm_up_sec>=0
        and args.measure_sec>0 and args.drain_sec>0 and args.work_timeout_sec>0):
        raise SystemExit("invalid fixture parameters")
    admin=require_fixture_isolation()
    args.artifact_dir.mkdir(parents=True,exist_ok=True)
    name,dsn=disposable_db(admin)
    child=None
    stop=None
    summary=None
    try:
        with tempfile.TemporaryDirectory(prefix="allio-fixture-tls-") as tmp:
            cert,key=fixture_certificate(Path(tmp))
            ctx=mp.get_context("spawn")
            receiver,sender=ctx.Pipe(duplex=False)
            stop=ctx.Event()
            child=ctx.Process(target=serve,args=(dsn,max(3,sum(math.ceil(STAGES[args.stage]*share*1.5)+2 for share in (.7,.2,.1))),
                                                  cert,key,args.fixture_target_sec,sender,stop,args.artifact_dir))
            child.start()
            sender.close()
            if not receiver.poll(900):
                raise RuntimeError("fixture server setup timed out")
            manifest=receiver.recv()
            summary=asyncio.run(driver(args,manifest,cert,dsn))
            stop.set()
            child.join(60)
            if child.is_alive():
                summary["stop_reasons"].append("server_drain_timeout")
                child.terminate()
                child.join(10)
            if receiver.poll(5):
                counts=receiver.recv()
                summary.update(counts)
                if (counts["duplicate_claims"] or counts["mock_write_claims"]!=summary["expected_claims"]
                        or counts["mock_confirmed"]!=summary["expected_confirmed"] or counts["mock_remaining"]
                    or not counts["profile_cleanup"] or counts["residual_browser_processes"] or counts["peak_browser_contexts"]>2):
                    summary["stop_reasons"].append("effect_claim_count_mismatch")
            else:
                summary["stop_reasons"].append("missing_effect_counts")
            receiver.close()
    except Exception as exc:
        summary={"stage":args.stage,"stop_reasons":["runner_exception:"+type(exc).__name__]}
        print("Fixture runner failed:",type(exc).__name__)
    finally:
        if stop is not None:
            stop.set()
        if child is not None and child.is_alive():
            child.terminate()
            child.join(10)
        drop_db(admin,name)
    summary["candidate_sha"]=sha
    passed="PASS_STARTER" if args.stage=="SMOKE" else f"PASS_READINESS{args.stage}" if args.readiness_only else f"PASS_STAGE{args.stage}_FIXTURE"
    summary["verdict"]="FAIL" if summary["stop_reasons"] else passed
    (args.artifact_dir/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
    print("Wire fixture",summary["verdict"])
    return 0 if summary["verdict"]==passed else 1


if __name__=="__main__":
    raise SystemExit(main())

