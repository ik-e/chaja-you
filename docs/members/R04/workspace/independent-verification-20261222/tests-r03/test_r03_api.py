"""인증·CSRF·동의·입력 경계·파일·가용성."""
import json, threading, time, socket, uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import pytest
from common import *
from app.services.work_recovery import sweep_unresolved_work


def login(e, sub, c=None, **kw):
    c = c or e.anonymous(); c.cookies.set("g_csrf_token", "g")
    return c.post("/auth/google", data={"credential": MockGoogleProofVerifier.mint(sub, CLIENT), "g_csrf_token": kw.get("g", "g")}), c


def test_login_flow_retired_and_concurrent():
    e = Env()
    with ThreadPoolExecutor(8) as ex:
        rs = list(ex.map(lambda _: login(e, "same-sub")[0], range(8)))
    print([(r.status_code, r.headers["location"]) for r in rs])
    assert sql(e.db, "SELECT count(*) FROM accounts WHERE google_sub='same-sub'")[0][0] == 1
    assert all(r.status_code == 303 and r.headers["cache-control"] == "no-store" for r in rs)
    r, c = login(e, "same-sub"); assert c.get("/account").status_code == 200
    ck = r.headers.get_list("set-cookie"); assert any("HttpOnly" in x and "Secure" in x and x.startswith("session=") for x in ck)
    csrf = c.cookies["XSRF-TOKEN"]
    assert c.delete("/account", headers={"X-CSRF-Token": csrf, "Origin": ORIGIN}).status_code == 200
    r, c = login(e, "same-sub"); assert r.headers["location"] == "/login?error=ACCOUNT_RETIRED" and "session" not in r.cookies
    r, _ = login(e, "other", g="bad"); assert "LOGIN_CSRF_INVALID" in r.headers["location"]
    e.google.available = False; r, _ = login(e, "other"); assert "UNAVAILABLE" in r.headers["location"]


@pytest.mark.parametrize("mode,ok", [("lost", True), ("dropped", False), ("refused", False)])
def test_login_commit_unknown(mode, ok):
    e = Env(); e.factory.arm(**{mode: {1}}); r, _ = login(e, "zz")
    assert ("session" in r.cookies) is ok and sql(e.db, "SELECT count(*) FROM accounts")[0][0] == int(ok)


def test_csrf_origin_session():
    e = Env(); u, v = e.account(), e.account()
    body = {"snapshot_type": "draft", "content": {"lesson": {"title": "a"}}, "materials": []}
    f = lambda **h: u.c.post("/lessons", json=body, headers=h).status_code
    assert f(Origin=ORIGIN) == 403 and f(**{"X-CSRF-Token": u.csrf}) == 403
    assert f(Origin="https://evil.example", **{"X-CSRF-Token": u.csrf}) == 403
    assert f(Origin=ORIGIN, **{"X-CSRF-Token": v.csrf}) == 403
    u.c.cookies.set("XSRF-TOKEN", v.csrf); assert f(Origin=ORIGIN, **{"X-CSRF-Token": v.csrf}) == 403
    import jwt
    c = e.anonymous(); now = int(time.time())
    for tok in (jwt.encode({"sub": str(u.id), "iss": "chajayou", "aud": "chajayou-web", "iat": now, "exp": now + 9999999, "csrf_hash": "x"}, SECRET, "HS256"),
                jwt.encode({"sub": str(u.id), "iss": "chajayou", "aud": "chajayou-web", "iat": now, "exp": now + 100, "csrf_hash": "x"}, "y" * 40, "HS256"),
                jwt.encode({"sub": str(u.id)}, None, "none"), "junk"):
        c.cookies.set("session", tok); assert c.get("/account").status_code == 401
    e.clock_offset = timedelta(hours=25); assert u.c.get("/account").status_code == 401


def test_logout_closes_viewer_keeps_accepted_work():
    e = Env(); u = e.account(); l = u.lesson(); e.platform.login[u.id] = "login_required"
    p = u.prepare("CREATE", [l])["preparation_id"]; box = {}
    t = threading.Thread(target=lambda: box.update(r=u.execute(p, [l]))); t.start()
    t0 = time.time()
    while not e.viewer.open_grants and time.time() - t0 < 5: time.sleep(.02)
    wid = sql(e.db, "SELECT id FROM operations WHERE action='W03'")[0][0]
    s = u.work(wid).json()["data"]; assert s["status"] == "interaction_required" and s["interaction"]["url"].startswith("https://")
    v = e.account(); assert v.work(wid).status_code == 404
    assert u.req("DELETE", "/auth/session").status_code == 200
    t.join(5); assert not t.is_alive() and not e.viewer.open_grants and not e.world.effects
    w = e.account(); 
    u2 = User(e, u.id, u.sub); r = u2.work(wid).json()["data"]; assert r["results"][0]["error"]["code"] == "EXTERNAL_AUTH_REQUIRED"


def test_consent_withdrawal_during_login_wait_fences():
    e = Env(); u = e.account(); l = u.lesson(); e.platform.login[u.id] = "login_required"
    p = u.prepare("CREATE", [l])["preparation_id"]
    t = threading.Thread(target=lambda: u.execute(p, [l])); t.start(); t0 = time.time()
    while not e.viewer.open_grants and time.time() - t0 < 5: time.sleep(.02)
    r = User(e, u.id, u.sub).req("PATCH", "/account/settings", {"background_access": False}); assert r.status_code == 200
    print("철회 직후 열린 뷰어 수:", len(e.viewer.open_grants))
    e.platform.login[u.id] = "ok"; t.join(6)
    assert not e.world.effects
    wid = sql(e.db, "SELECT id FROM operations WHERE action='W03'")[0][0]
    assert u.work(wid).json()["data"]["results"][0]["error"]["code"] == "CONSENT_REQUIRED"


@pytest.mark.parametrize("mode", ["lost", "dropped", "refused"])
def test_consent_unknown_commit(mode):
    e = Env(); u = e.account(); e.factory.arm(**{mode: {1}})
    r = u.req("PATCH", "/account/settings", {"background_access": False}); e.factory.arm()
    stored = sql(e.db, "SELECT settings->'background_access' FROM accounts WHERE id=%s", (u.id,))[0][0]
    assert (r.status_code, stored) == ((200, False) if mode == "lost" else (503, True))
    n = sql(e.db, "SELECT count(*) FROM operations WHERE action='CLEANUP_RESOURCES'")[0][0]; assert n == (1 if mode == "lost" else 0)


def test_withdrawal_purges_and_retries():
    from app.ports.external import Tri
    from app.services.profile_purge import purge_obsolete_profiles
    e = Env(); u = e.account(); gen = sql(e.db, "INSERT INTO operations(account_id,version,type,action,data) VALUES(%s,3,'REQUEST','W03','{}') RETURNING id", (u.id,))[0][0]
    e.profiles.add(u.id, e.pid, gen); real = e.profiles.purge; e.profiles.purge = lambda *a: Tri.UNKNOWN
    assert u.req("PATCH", "/account/settings", {"background_access": False}).status_code == 200
    assert e.profiles.profiles and any(i.event_class.value == "profile_purge_unconfirmed" for i in e.incidents)
    e.profiles.purge = real; purge_obsolete_profiles(e.services); assert not e.profiles.profiles


BAD = {
    "nul": '{"snapshot_type":"draft","content":{"lesson":{"title":"a\\u0000b"}},"materials":[]}',
    "surrogate": '{"snapshot_type":"draft","content":{"lesson":{"title":"\\ud800"}},"materials":[]}',
    "deep": '{"snapshot_type":"draft","content":' + '{"a":' * 60000 + '1' + '}' * 60000 + ',"materials":[]}',
    "bigint": '{"snapshot_type":"draft","content":{"lesson":{"title":"a"}},"materials":[],"x":' + '9' * 5000 + '}',
    "dupkey": '{"snapshot_type":"draft","snapshot_type":"draft","content":{},"materials":[]}',
    "nan": '{"snapshot_type":"draft","content":{"lesson":{"title":NaN}},"materials":[]}',
    "ipv6": '{"snapshot_type":"draft","content":{"lesson":{"title":"a"}},"materials":[{"url":"http://[x/","targets":[]}]}',
    "ptr_index": '{"snapshot_type":"draft","content":{"lesson":{"curriculum":[{"title":"a"}]}},"materials":[{"url":"https://a.example/","targets":["/draft/lesson/curriculum/99999999999"]}]}',
    "utf16": None, "notjson": "{",
    "nul_url": '{"snapshot_type":"draft","content":{"lesson":{"title":"a"}},"materials":[{"url":"https://a.example/\\u0000","targets":[]}]}',
}


@pytest.mark.parametrize("name", list(BAD))
def test_bad_input_is_4xx(name):
    e = Env(); u = e.account(); raw = BAD[name]
    raw = b"\xff\xfe{\x00" if raw is None else raw.encode()
    r = u.c.post("/lessons", content=raw, headers={**u.h, "Content-Type": "application/json"})
    print(name, r.status_code, r.text[:120]); assert 400 <= r.status_code < 500


def test_bad_path_and_ids():
    e = Env(); u = e.account()
    for p in ("/works/0", "/works/abc", "/works/99999999999999999999", "/lessons/x", "/materials/x"):
        assert u.c.get(p).status_code == 400, p
    assert u.c.get("/nope").status_code == 404
    r = u.req("POST", "/executions", {"preparation_id": 10**30, "targets": []}); assert r.status_code == 400
    r = u.c.patch("/lessons"); print(r.status_code, r.json())


def test_concurrent_saves_keep_both_snapshots():
    e = Env(); u = e.account(); l = u.lesson()
    def save(i): return u.req("PUT", f"/lessons/{l}/{'draft' if i % 2 else 'latest'}", {"content": {"lesson": {"title": f"t{i}"}}, "materials": []}).status_code
    with ThreadPoolExecutor(6) as ex: rs = list(ex.map(save, range(12)))
    d = u.c.get(f"/lessons/{l}").json()["data"]; assert set(rs) == {200} and d["draft"] and d["latest"]


# ---- 파일 ----
def upload(e, u, data=None, mt="image/png", put=None):
    data = data or png(); r = u.req("POST", "/materials/uploads", {"size_bytes": len(data), "media_type": mt, "sha256": sha(data)})
    assert r.status_code == 201, r.text
    d = r.json()["data"]
    if put is not False: assert e.storage.upload(u.id, uuid.UUID(d["file_id"]), data, mt, sha(data))
    return d


def mat(url): return [{"url": url, "targets": ["/latest/lesson"]}]


def test_file_flow_isolation_and_faults(caplog):
    e = Env(); u, v = e.account(), e.account(); d = upload(e, u)
    assert u.c.get(f"/materials/{d['file_id']}").status_code == 404
    e.storage.fault = "lose_response"
    body = {"snapshot_type": "latest", "content": {"lesson": {"title": "a"}}, "materials": mat(d["url"])}
    r = u.req("POST", "/lessons", body); assert r.status_code == 503 and r.json()["code"] == "MUTATION_UNKNOWN"
    r = u.req("POST", "/lessons", body); assert r.status_code == 201, r.text
    lid = r.json()["data"]["lesson_id"]
    r = u.c.get(f"/materials/{d['file_id']}"); assert r.status_code == 303 and r.headers["cache-control"] == "no-store"
    assert v.c.get(f"/materials/{d['file_id']}").status_code == 404
    assert v.req("POST", "/lessons", body).status_code == 409            # 타인 URL은 자기 소유로 볼 수 없음
    first = dict(e.storage.final); u.req("DELETE", f"/lessons/{lid}"); assert u.c.get(f"/materials/{d['file_id']}").status_code == 404
    assert "storage.invalid" not in json.dumps([x[0] for x in sql(e.db, "SELECT data FROM operations")]) and "storage.invalid" not in caplog.text


def test_file_wrong_content_rejected():
    e = Env(); u = e.account()
    for data, mt in ((b"not an image", "image/png"), (png(), "image/jpeg")):
        d = upload(e, u, data, mt); r = u.req("POST", "/lessons", {"snapshot_type": "latest", "content": {"lesson": {"title": "a"}}, "materials": mat(d["url"])})
        assert r.status_code == 422 and not e.storage.final
    d = upload(e, u, put=False); assert u.req("POST", "/lessons", {"snapshot_type": "latest", "content": {"lesson": {"title": "a"}}, "materials": mat(d["url"])}).status_code == 409


ALIASES = {"port443": lambda i: f"https://app.example:443/api/materials/{i}", "http": lambda i: f"http://app.example/api/materials/{i}",
           "dotdot": lambda i: f"https://app.example/x/../api/materials/{i}", "dslash": lambda i: f"https://app.example//api/materials/{i}",
           "pct": lambda i: f"https://app.example/api/%6daterials/{i}", "upper": lambda i: f"https://APP.example/api/materials/{i.upper()}",
           "query": lambda i: f"https://app.example/api/materials/{i}?a=1", "trailingdot": lambda i: f"https://app.example./api/materials/{i}",
           "dot": lambda i: f"https://app.example/api/./materials/{i}"}


@pytest.mark.parametrize("name", list(ALIASES))
def test_internal_alias_rejected(name):
    e = Env(); u, v = e.account(), e.account(); d = upload(e, v)            # 남의 파일 주소의 별칭
    url = ALIASES[name](d["file_id"])
    r = u.req("POST", "/lessons", {"snapshot_type": "latest", "content": {"lesson": {"title": "a"}}, "materials": mat(url)})
    print(name, url.replace(d["file_id"], "{id}"), r.status_code); assert r.status_code in (400, 422)


# ---- 가용성 ----
def test_slow_google_does_not_block_others():
    import asyncio, uvicorn, httpx
    e = Env(); real = e.google.verify
    e.google.verify = lambda *a, **k: (time.sleep(2), real(*a, **k))[1]
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = uvicorn.Server(uvicorn.Config(e.app, host="127.0.0.1", port=port, log_level="error")); th = threading.Thread(target=srv.run, daemon=True); th.start()
    while not srv.started: time.sleep(.02)
    b = f"http://127.0.0.1:{port}"
    base = time.time(); httpx.get(b + "/health"); base = time.time() - base
    t = threading.Thread(target=lambda: httpx.post(b + "/auth/google", data={"credential": MockGoogleProofVerifier.mint("q", CLIENT), "g_csrf_token": "g"}, cookies={"g_csrf_token": "g"})); t.start(); time.sleep(.2)
    t0 = time.time(); httpx.get(b + "/health", timeout=10); dt = time.time() - t0; t.join(); srv.should_exit = True; th.join(5)
    print(f"평소 {base:.3f}s, 로그인 검증 2초 지연 중 {dt:.3f}s"); assert dt < 0.5


def test_no_secret_in_errors(caplog):
    e = Env(); u = e.account(); e.google.verify = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("cred-SECRET"))
    r, _ = login(e, "a"); assert "UNAVAILABLE" in r.headers["location"]
    class Bad:
        def __call__(self): raise RuntimeError("password=hunter2")
    e.services.uow_factory = Bad(); r = u.c.get("/lessons"); print(r.status_code, r.text)
    assert "hunter2" not in r.text + caplog.text and "SECRET" not in caplog.text and r.headers["x-request-id"]


def test_runtime_defaults_closed():
    from app.main import create_runtime_app
    a = create_runtime_app({"DB_DSN": dsn("postgres"), "SESSION_SECRET": SECRET, "GOOGLE_CLIENT_ID": CLIENT, "TRUSTED_ORIGINS": ORIGIN})
    s = a.state.services; print([(k, getattr(s, k) is not None) for k in ("external_access", "external_commands", "external_viewer", "external_profiles", "storage", "write_admission", "converter", "support_policy", "incident_notifier", "import_projector")])
    assert not a.state.settings.external_execution_enabled and s.external_commands is None and s.write_admission is None and s.external_profiles is None
    c = TestClient(a, raise_server_exceptions=False); print("health", c.get("/health").json(), "viewer 경로", c.get("/viewer/x").status_code)


def test_runtime_with_bucket_opens_upload_without_cleanup():
    """버킷을 설정하면 업로드가 열리지만 미참조 파일을 지우는 호출부가 있는지. S3에는 접속하지 않는다(서명만)."""
    import re
    from app.main import create_runtime_app
    env = {"DB_DSN": dsn("postgres"), "SESSION_SECRET": SECRET, "GOOGLE_CLIENT_ID": CLIENT, "TRUSTED_ORIGINS": ORIGIN,
           "S3_BUCKET": "test-bucket", "AWS_REGION": "ap-northeast-2", "MATERIALS_BASE_URL": BASE, "UPLOAD_GRANT_BUDGET_BYTES": "1000000"}
    a = create_runtime_app(env); print("저장소 연결:", a.state.services.storage is not None, "예산:", a.state.settings.upload_grant_budget_bytes)
    callers = [str(p.relative_to(TARGET)) for p in (TARGET / "backend/app/services").rglob("*.py") if re.search(r"delete_staging|delete_final|list_expired_staging|list_final", p.read_text())]
    print("정리 호출부:", callers); assert a.state.services.storage is None or callers
