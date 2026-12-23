"""S3(가짜 클라이언트), Google 증명(로컬 키), 프로필 저장소, 계획 검사기, 동의 철회와 보관 프로필의 연결."""
import base64, io, json, os, threading, time, uuid
from datetime import UTC, datetime, timedelta
import jwt, pytest
from botocore.exceptions import ClientError, ReadTimeoutError
from cryptography.hazmat.primitives.asymmetric import rsa
from common import *
from app.adapters.google import GoogleIdTokenVerifier
from app.adapters.profile_store import FileSystemProfileStore, ProfileBusy
from app.adapters.s3 import S3ObjectStorage, S3Settings
from app.ports.external import Tri
from app.ports.google_proof import ProofStatus as PS

# ---- S3 ----
class S3:
    """버전 관리 버킷 대역. If-None-Match 조건과 오류 주입."""
    def __init__(self): self.o, self.n, self.fail, self.calls = {}, 0, None, []
    def put(self, k, b, meta=None, sha256=None, ct="image/png"):
        self.n += 1; self.o.setdefault(k, []).append(dict(VersionId=f"v{self.n}", b=b, Metadata=meta or {}, ContentType=ct, LastModified=datetime.now(UTC), ContentLength=len(b), **({"ChecksumSHA256": sha256} if sha256 else {}))); return f"v{self.n}"
    def err(self, code, st): return ClientError({"Error": {"Code": code}, "ResponseMetadata": {"HTTPStatusCode": st}}, "x")
    def head_object(self, Bucket, Key, VersionId=None, **k):
        v = [x for x in self.o.get(Key, []) if VersionId in (None, x["VersionId"])]
        if not v: raise self.err("404", 404)
        return v[-1]
    def copy_object(self, Bucket, Key, CopySource, IfNoneMatch=None, **k):
        self.calls.append(k); f, self.fail = self.fail, None
        if f == "before": raise ReadTimeoutError(endpoint_url="x")
        if f == "403": raise self.err("AccessDenied", 403)
        if f == "409": raise self.err("ConditionalRequestConflict", 409)
        if IfNoneMatch == "*" and self.o.get(Key): raise self.err("PreconditionFailed", 412)
        s = self.head_object(Bucket, CopySource["Key"], CopySource["VersionId"]); self.put(Key, s["b"], s["Metadata"], s.get("ChecksumSHA256"))
        if f == "after": raise ReadTimeoutError(endpoint_url="x")


def test_s3_promotion_semantics():
    c = S3(); s = S3ObjectStorage(c, S3Settings("b")); f = uuid.uuid4(); sk, fk = f"staging/7/{f}", f"final/7/{f}"
    v = c.put(sk, b"A", sha256="hA")
    c.fail = "before"; assert s.promote_final(7, f, v).outcome is CommitOutcome.UNKNOWN and fk not in c.o
    c.fail = "403"; assert s.promote_final(7, f, v).outcome is CommitOutcome.NOT_COMMITTED
    c.fail = "409"; assert s.promote_final(7, f, v).outcome is CommitOutcome.UNKNOWN
    c.fail = "after"; assert s.promote_final(7, f, v).outcome is CommitOutcome.UNKNOWN and len(c.o[fk]) == 1
    assert s.promote_final(7, f, v).outcome is CommitOutcome.COMMITTED and len(c.o[fk]) == 1
    v2 = c.put(sk, b"B", sha256="hB"); assert s.promote_final(7, f, v2).outcome is CommitOutcome.NOT_COMMITTED and c.o[fk][0]["b"] == b"A"
    assert s.promote_final(8, f, v).outcome is CommitOutcome.NOT_COMMITTED         # 다른 계정 키에는 없음
    assert s.promote_final(7, uuid.uuid4(), "none").outcome is CommitOutcome.NOT_COMMITTED


def test_s3_grant_policy_binds_everything_and_no_secret():
    import boto3
    c = boto3.client("s3", region_name="ap-northeast-2", aws_access_key_id="AKIDTEST", aws_secret_access_key="SEKRET", endpoint_url="http://127.0.0.1:9")
    s = S3ObjectStorage(c, S3Settings("b")); f = uuid.uuid4(); g = s.issue_upload_grant(7, f, 10, "image/png", "hh", 60)
    pol = json.loads(base64.b64decode(g.fields["policy"])); conds = pol["conditions"]
    for need in ({"Content-Type": "image/png"}, {"x-amz-checksum-sha256": "hh"}, ["content-length-range", 10, 10], {"key": f"staging/7/{f}"}): assert need in conds, need
    assert "SEKRET" not in json.dumps(g.fields) and "SEKRET" not in s.issue_read_url(7, f, 30)


# ---- Google ----
K1, K2 = (rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(2))
def jwk(k, kid): return {**json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(k.public_key())), "kid": kid}
def tok(k=K1, kid="a", alg="RS256", **o):
    n = int(time.time()); return jwt.encode({"iss": "https://accounts.google.com", "aud": "c", "sub": "123", "iat": n, "exp": n + 300, **o}, k, alg, headers={"kid": kid})


def test_google_claims():
    v = GoogleIdTokenVerifier(("c",), lambda: ({"keys": [jwk(K1, "a")]}, 300)); st = lambda t, **k: v.verify(t, "c", **k).status
    assert v.verify(tok(), "c").sub == "123"
    for t in (tok(K2), tok(iss="https://evil"), tok(aud="d"), tok(exp=int(time.time()) - 100), tok(sub=""), tok(sub=5), "x", tok(iat=int(time.time()) + 9999),
              jwt.encode({"sub": "1"}, "s" * 40, "HS256", headers={"kid": "a"})): assert st(t) is PS.INVALID
    assert st(tok(nonce="n"), nonce="n") is PS.VALID and st(tok(), nonce="n") is PS.INVALID and v.verify(tok(), "d").status is PS.INVALID


def test_google_outage_and_rotation():
    now = [1000.0]; state = {"keys": [jwk(K1, "a")], "up": False, "n": 0}
    def fetch():
        state["n"] += 1
        if not state["up"]: raise OSError("down")
        return {"keys": state["keys"]}, 300
    v = GoogleIdTokenVerifier(("c",), fetch, clock=lambda: now[0]); assert v.verify(tok(), "c").status is PS.UNAVAILABLE
    state["up"] = True; assert v.verify(tok(), "c").status is PS.VALID
    state["keys"] = [jwk(K2, "b")]; now[0] += 61; assert v.verify(tok(K2, "b"), "c").status is PS.VALID
    state["up"] = False; now[0] += 86400 * 30
    r = v.verify(tok(K2, "b"), "c").status; print("키 만료 30일 뒤, 조회 실패 상태의 판정:", r)
    assert r is PS.UNAVAILABLE


def test_google_outage_latency():
    now = [0.0]; ok = [True]
    def fetch():
        if ok[0]: return {"keys": [jwk(K1, "a")]}, 1
        time.sleep(.5); raise OSError
    v = GoogleIdTokenVerifier(("c",), fetch, clock=lambda: now[0]); t = tok(); v.verify(t, "c"); ok[0] = False; now[0] = 100
    t0 = time.time(); ts = [threading.Thread(target=v.verify, args=(t, "c")) for _ in range(6)]; [x.start() for x in ts]; [x.join() for x in ts]
    dt = time.time() - t0; print(f"조회 1회 0.5초 실패, 동시 로그인 6건 전체 {dt:.2f}s"); assert dt < 1.2


# ---- 프로필 ----
def test_profile_isolation_generation_busy(tmp_path):
    s = FileSystemProfileStore(tmp_path / "r", lock_wait_s=.3); a, b = s.profile_dir(1, 2, 10), s.profile_dir(11, 2, 20)
    assert a != b and oct(a.stat().st_mode)[-3:] == "700"; (a / "Cookies").write_text("c")
    assert s.purge(1, None, 99) is Tri.YES and s.exists(1, 2)
    with s.using(1, 2):
        with pytest.raises(ProfileBusy): s.purge(1, 2, 10)
    assert s.purge(1, 2, 10) is Tri.YES and not s.exists(1, 2) and s.exists(11, 2)
    out = tmp_path / "outside"; out.mkdir(); (out / "keep").write_text("x"); os.symlink(out, tmp_path / "r/profiles/a5-p5"); s.purge(5, None, None); assert (out / "keep").exists()


def test_purge_generation_checked_before_lock(tmp_path):
    """세대 확인이 잠금 밖이라, 기다리는 사이 새 세대가 생기면 새 프로필을 지우는지(N07)."""
    s = FileSystemProfileStore(tmp_path / "r", lock_wait_s=5); s.profile_dir(1, 2, 10); res = {}
    lock = s.using(1, 2); lock.__enter__()
    t = threading.Thread(target=lambda: res.update(r=s.purge(1, 2, 10))); t.start(); time.sleep(.3)
    import shutil; shutil.rmtree(tmp_path / "r/profiles/a1-p2"); (tmp_path / "r/profiles/a1-p2.json").unlink(); s.profile_dir(1, 2, 500)   # 다른 정리와 재생성
    lock.__exit__(None, None, None); t.join(); print("새 세대 500 남음:", s.exists(1, 2)); assert s.exists(1, 2)


class FakePw:
    class chromium:
        @staticmethod
        def launch_persistent_context(d, **k):
            from pathlib import Path
            (Path(d) / "Cookies").write_text("SQLite plain cookie=platform-login")
            class C:
                def on(self, ev, f): self.f = f
                def close(self): self.f(None)
            return C()


def opened(store, u, pid, work):
    from app.adapters.browser.session import BrowserSettings, profile_opener
    profile_opener(store, BrowserSettings())(FakePw, u, pid, work, frozenset()).close()


def test_no_retained_profile_without_consent(tmp_path):
    """동의한 적 없는 사용자의 조회가 디스크에 로그인 프로필을 남기고, 복구 점검도 지우지 않는지."""
    from app.services.profile_purge import purge_obsolete_profiles
    s = FileSystemProfileStore(tmp_path / "r"); e = Env(external_profiles=s); u = e.account(consent=False)
    probe = e.services.external_access.observe_access
    class P:
        def observe_access(self, a, t, p, w=None): opened(s, a, t.platform_id, w); return probe(a, t, p, w)
    e.services.external_access = P()
    r = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}); assert r.status_code == 202
    purge_obsolete_profiles(e.services); print("동의 없음, 조회 뒤 보관 프로필:", s.list_retained(u.id)); assert not s.exists(u.id, e.pid)


def test_withdrawn_user_read_recreates_profile(tmp_path):
    from app.services.profile_purge import purge_obsolete_profiles
    s = FileSystemProfileStore(tmp_path / "r"); e = Env(external_profiles=s); u = e.account(); opened(s, u.id, e.pid, 1)
    assert u.req("PATCH", "/account/settings", {"background_access": False}).status_code == 200 and not s.exists(u.id, e.pid)
    w = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}).json()["data"]["work_id"]; opened(s, u.id, e.pid, w)
    purge_obsolete_profiles(e.services); print("철회 뒤 조회로 다시 생긴 프로필:", s.list_retained(u.id)); assert not s.exists(u.id, e.pid)


def test_withdrawal_response_waits_for_busy_profile(tmp_path):
    s = FileSystemProfileStore(tmp_path / "r", lock_wait_s=3); e = Env(external_profiles=s); u = e.account(); s.profile_dir(u.id, e.pid, 1)
    with s.using(u.id, e.pid):
        t0 = time.time(); r = u.req("PATCH", "/account/settings", {"background_access": False}); dt = time.time() - t0
    print(f"잠금 대기 한도 3초(기본값은 60초)에서 A05 응답 {r.status_code}, {dt:.1f}s"); assert dt < 1.5


# ---- 계획 검사기 ----
def plan(**o):
    from app.adapters import plan_gate as g
    now = datetime.now(UTC); R = (g.ReferenceStep("https://p.example/a", "css=#t", "INPUT", "v1"), g.ReferenceStep("https://p.example/a", "css=#s", "CLICK"))
    ctx = g.GateContext(1, "i", 2, 0, 3, 1, 1, R, frozenset({"v1"}), frozenset({"p.example"}), frozenset({"e"}), now)
    st = [g.PlanStep(0, R[0].page_url, R[0].locator, "INPUT", False, "v1", None, None, ("e",)), g.PlanStep(1, R[1].page_url, o.pop("loc", "css=#save"), "CLICK", True, None, None, None, ("e",))]
    return g.check_exception_plan(g.ExceptionPlan(**{**dict(proposal_id="p", request_id=1, incident_ref="i", work_id=2, goal_index=0, reference_row_id=3, reference_version=1, steps=tuple(st), result_check=("r",), unresolved=(), valid_until=now + timedelta(minutes=1)), **o}), ctx)


def test_plan_gate():
    assert plan().passed
    for o in (dict(work_id=9), dict(reference_version=2), dict(unresolved=("x",)), dict(result_check=()), dict(steps=()), dict(loc="css=#s"), dict(loc="text=삭제"), dict(loc="bogus")): assert not plan(**o).passed, o


def test_plan_gate_never_raises_on_naive_datetime(): assert not plan(valid_until=datetime(2020, 1, 1)).passed


def test_write_disabled():
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget, Purpose
    def opener(*a): raise AssertionError("브라우저를 열면 안 됨")
    r = PlaywrightReadAdapter({}, opener).execute(WriteCommand(1, 1, 1, CreateTarget(1, uuid.uuid4()), Purpose.CREATE, 1), {}); assert r.effect.value == "not_reached"
