"""A01–A05 against OpenAPI 17.5, AUTH-DETAILED, SESSION-LIFECYCLE and Operations V03 (fakes for R05 ports)."""
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import create_app
from app.ports.google_proof import GoogleProofResult, ProofStatus
from app.ports.types import LessonRow, OperationType
from app.schemas.contract import CONTRACT
from app.services.container import Services
from tests.r03.fakes import InMemoryDatabase, RepositoryUnavailable

ORIGIN = "https://testserver"
NOW = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
ENV = {
    "TRUSTED_ORIGINS": ORIGIN,
    "SESSION_SECRET": "k" * 48,
    "SESSION_ISSUER": "chajayou",
    "SESSION_AUDIENCE": "chajayou-web",
    "GOOGLE_CLIENT_ID": "client-123.apps.googleusercontent.com",
    "CONSENT_POLICY_VERSION": "bg-2026-12",
}


class FakeGoogle:
    def __init__(self):
        self.result = GoogleProofResult(ProofStatus.VALID, "google-sub-1")
        self.calls = []

    def verify(self, credential, audience, nonce=None):
        self.calls.append((credential, audience))
        return self.result


class Clock:
    def __init__(self):
        self.now = NOW

    def __call__(self):
        return self.now


@pytest.fixture
def db():
    return InMemoryDatabase()


@pytest.fixture
def google():
    return FakeGoogle()


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def client(db, google, clock):
    app = create_app(load_settings(ENV), Services(uow_factory=db, google_verifier=google, clock=clock))
    return TestClient(app, base_url="https://testserver", raise_server_exceptions=False, follow_redirects=False)


def login(client, sub_cookie="gtok", form_token="gtok", extra=None):
    body = {"credential": "proof-jwt", "g_csrf_token": form_token}
    body.update(extra or {})
    client.cookies.set("g_csrf_token", sub_cookie, domain="testserver.local")
    return client.post("/auth/google", data=body)


def signed_in(client):
    r = login(client)
    assert r.status_code == 303 and r.headers["location"] == "/"
    return client.cookies.get("XSRF-TOKEN")


def mutate(client, method, path, csrf, origin=ORIGIN, **kw):
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    if origin:
        headers["Origin"] = origin
    return client.request(method, path, headers=headers, **kw)


def conforms(op, r):
    CONTRACT.validate_response(op, r.status_code, r.json())


def cookie_attrs(r, name):
    return next(h for h in r.headers.get_list("set-cookie") if h.startswith(f"{name}="))


def records(db, type=None, action=None):
    return [r for r in db.state.operations if (type is None or r.type == type) and (action is None or r.action == action)]


# ---------------- A01 ----------------

def test_a01_creates_account_and_issues_session_cookies(client, db, google):
    r = login(client)
    assert r.status_code == 303 and r.headers["location"] == "/"
    session, xsrf = cookie_attrs(r, "session").lower(), cookie_attrs(r, "XSRF-TOKEN").lower()
    for attrs in (session, xsrf):
        assert "secure" in attrs and "samesite=lax" in attrs and "path=/" in attrs and "max-age=86400" in attrs
        assert "domain=" not in attrs
    assert "httponly" in session and "httponly" not in xsrf
    assert db.accounts.get_by_google_sub("google-sub-1") is not None
    assert google.calls == [("proof-jwt", ENV["GOOGLE_CLIENT_ID"])]


def test_a01_records_verified_login_without_proof(client, db):
    login(client)
    req = records(db, OperationType.REQUEST, "A01")
    res = records(db, OperationType.RESPONSE)
    assert len(req) == 1 and len(res) == 1 and res[0].record_refs == (req[0].id,)
    assert res[0].data["result"]["created"] is True
    assert "proof-jwt" not in repr(db.state.operations) and "gtok" not in repr(db.state.operations)


def test_a01_existing_account_is_reused(client, db):
    login(client)
    client.cookies.clear()
    login(client)
    assert len(db.state.accounts) == 1
    assert records(db, OperationType.RESPONSE)[-1].data["result"]["created"] is False


@pytest.mark.parametrize("cookie,form", [(None, "gtok"), ("gtok", "other")])
def test_a01_login_csrf_mismatch(client, cookie, form):
    if cookie is None:
        r = client.post("/auth/google", data={"credential": "p", "g_csrf_token": form})
    else:
        r = login(client, sub_cookie=cookie, form_token=form)
    assert r.headers["location"] == "/login?error=LOGIN_CSRF_INVALID"
    assert "session=" not in " ".join(r.headers.get_list("set-cookie"))


@pytest.mark.parametrize("body", [{"g_csrf_token": "gtok"}, {"credential": "p"}, {"credential": "", "g_csrf_token": "gtok"}])
def test_a01_malformed_form(client, body):
    client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
    r = client.post("/auth/google", data=body)
    assert r.status_code == 303 and r.headers["location"] == "/login?error=BAD_REQUEST"


def test_a01_accepts_real_google_form_fields(client, google):
    r = login(client, extra={"clientId": "cid", "client_id": "cid", "select_by": "btn"})
    assert r.status_code == 303 and r.headers["location"] == "/"
    assert google.calls == [("proof-jwt", ENV["GOOGLE_CLIENT_ID"])]


def test_a01_ignores_unknown_form_fields(client):
    client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
    r = client.post("/auth/google", content=b"credential=p&g_csrf_token=gtok&future=1&future=2",
                    headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 303 and r.headers["location"] == "/"


@pytest.mark.parametrize("raw", [b"credential=a&credential=b&g_csrf_token=gtok",
                                 b"credential=a&g_csrf_token=gtok&g_csrf_token=gtok",
                                 b"credential=a&g_csrf_token=gtok&client_id=x&client_id=y"])
def test_a01_duplicate_form_field_is_bad_request(client, raw):
    client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
    r = client.post("/auth/google", content=raw, headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.headers["location"] == "/login?error=BAD_REQUEST"


@pytest.mark.parametrize("status,code", [(ProofStatus.INVALID, "INVALID_GOOGLE_PROOF"), (ProofStatus.UNAVAILABLE, "UNAVAILABLE")])
def test_a01_proof_failures(client, db, google, status, code):
    google.result = GoogleProofResult(status)
    r = login(client)
    assert r.headers["location"] == f"/login?error={code}"
    assert db.state.accounts == {} and db.state.operations == []


def test_a01_retired_account_is_not_restored(client, db):
    signed_in(client)
    account = db.accounts.get_by_google_sub("google-sub-1")
    db.accounts.retire(account.id, account.version)
    client.cookies.clear()
    r = login(client)
    assert r.headers["location"] == "/login?error=ACCOUNT_RETIRED"
    assert "session=" not in " ".join(r.headers.get_list("set-cookie"))
    assert len(db.state.accounts) == 1 and db.accounts.get(account.id).retired_at is not None


@pytest.mark.parametrize("script,location", [
    (["not_committed"], "/login?error=UNAVAILABLE"),
    (["unknown_lost"], "/login?error=UNAVAILABLE"),
    (["unknown_applied"], "/"),
])
def test_a01_commit_outcomes(client, db, script, location):
    db.commit_script = script
    r = login(client)
    assert r.headers["location"] == location
    assert ("session=" in " ".join(r.headers.get_list("set-cookie"))) is (location == "/")


def test_a01_database_down_is_unavailable(client, db):
    db.fail_on_enter = RepositoryUnavailable()
    assert login(client).headers["location"] == "/login?error=UNAVAILABLE"


# ---------------- A02 ----------------

def test_a02_returns_settings(client):
    signed_in(client)
    r = client.get("/account")
    assert r.status_code == 200 and r.json()["data"] == {"settings": {"background_access": False}}
    conforms("A02", r)


def test_a02_without_session_is_401(client):
    r = client.get("/account")
    assert (r.status_code, r.json()["code"]) == (401, "AUTH_REQUIRED")
    conforms("A02", r)


def test_a02_tampered_session_is_401(client):
    signed_in(client)
    client.cookies.set("session", client.cookies.get("session")[:-2] + "xx", domain="testserver.local")
    assert client.get("/account").status_code == 401


def test_a02_expired_session_is_401(client, clock):
    signed_in(client)
    clock.now = NOW + timedelta(hours=24)
    assert client.get("/account").status_code == 401


def test_a02_retired_account_is_403(client, db):
    signed_in(client)
    account = db.accounts.get_by_google_sub("google-sub-1")
    db.accounts.retire(account.id, account.version)
    r = client.get("/account")
    assert (r.status_code, r.json()["code"]) == (403, "ACCOUNT_RETIRED")
    conforms("A02", r)


def test_a02_database_down_is_503(client, db):
    signed_in(client)
    db.fail_on_enter = RepositoryUnavailable()
    r = client.get("/account")
    assert (r.status_code, r.json()["code"]) == (503, "UNAVAILABLE")


# ---------------- A05 ----------------

def test_a05_grants_background_access_with_consent_evidence(client, db):
    csrf = signed_in(client)
    r = mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    assert r.status_code == 200 and r.json()["data"] == {"settings": {"background_access": True}}
    conforms("A05", r)
    assert db.accounts.get_by_google_sub("google-sub-1").settings == {"background_access": True}
    consent = records(db, OperationType.TASK, "RECORD_CONSENT")
    assert len(consent) == 1
    assert consent[0].data["background_access"] is True and consent[0].data["policy_version"] == "bg-2026-12"
    end = db.operations.find_by_first_ref(consent[0].id, OperationType.END)
    assert end and end[0].data["outcome"] == "SUCCESS"


def test_a05_same_value_creates_no_new_consent_generation(client, db):
    csrf = signed_in(client)
    r = mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": False})
    assert r.status_code == 200
    assert r.json()["data"]["settings"] == {"background_access": False, "background_access_decided": True}
    assert client.get("/account").json()["data"]["settings"] == {"background_access": False, "background_access_decided": True}
    conforms("A05", r)
    assert records(db, OperationType.TASK, "RECORD_CONSENT") == []
    signed_in(client)
    assert client.get("/account").json()["data"]["settings"]["background_access_decided"] is True


def test_a05_withdrawal_records_purge_obligation(client, db):
    csrf = signed_in(client)
    mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": False})
    cleanup = records(db, OperationType.TASK, "CLEANUP_RESOURCES")
    assert len(cleanup) == 1 and cleanup[0].data["reason"] == "consent_withdrawn"
    assert db.accounts.get_by_google_sub("google-sub-1").settings == {"background_access": False}


@pytest.mark.parametrize("csrf_mode,origin", [("missing", ORIGIN), ("wrong", ORIGIN), ("ok", "https://evil.example"), ("ok", None)])
def test_a05_requires_csrf_and_trusted_origin(client, db, csrf_mode, origin):
    csrf = signed_in(client)
    token = {"missing": None, "wrong": "nope", "ok": csrf}[csrf_mode]
    r = mutate(client, "PATCH", "/account/settings", token, origin=origin, json={"background_access": True})
    assert (r.status_code, r.json()["code"]) == (403, "CSRF_INVALID")
    assert db.accounts.get_by_google_sub("google-sub-1").settings == {"background_access": False}


@pytest.mark.parametrize("body", [{}, {"background_access": "true"}, {"background_access": True, "x": 1}])
def test_a05_body_must_match_contract(client, body):
    csrf = signed_in(client)
    r = mutate(client, "PATCH", "/account/settings", csrf, json=body)
    assert (r.status_code, r.json()["code"]) == (400, "BAD_REQUEST")


@pytest.mark.parametrize("script,status,code", [
    (["unknown_applied"], 200, "SUCCESS"),
    (["unknown_lost"], 503, "UNAVAILABLE"),
    (["not_committed"], 503, "UNAVAILABLE"),
])
def test_a05_commit_outcomes(client, db, script, status, code):
    csrf = signed_in(client)
    db.commit_script = script
    r = mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    assert (r.status_code, r.json()["code"]) == (status, code)


def test_a05_unknown_commit_without_proof_is_mutation_unknown(client, db):
    csrf = signed_in(client)
    db.commit_script = ["unknown_applied"]
    db.enters = 0
    db.fail_from_enter = 3  # 1 auth read, 2 write (commit unknown), 3 reread fails
    r = mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    assert (r.status_code, r.json()["code"]) == (503, "MUTATION_UNKNOWN")


# ---------------- A04 ----------------

def test_a04_logout_clears_cookies_and_records(client, db):
    csrf = signed_in(client)
    r = mutate(client, "DELETE", "/auth/session", csrf)
    assert r.status_code == 200 and r.json() == {"code": "SUCCESS", "message": r.json()["message"], "data": None}
    conforms("A04", r)
    for name in ("session", "XSRF-TOKEN"):
        attrs = cookie_attrs(r, name).lower()
        assert "max-age=0" in attrs and "secure" in attrs and "path=/" in attrs
    assert len(records(db, OperationType.REQUEST, "A04")) == 1


def test_a04_valid_session_wrong_csrf_is_403_without_cookie_change(client):
    signed_in(client)
    r = mutate(client, "DELETE", "/auth/session", "nope")
    assert (r.status_code, r.json()["code"]) == (403, "CSRF_INVALID")
    assert r.headers.get_list("set-cookie") == []


def test_a04_missing_session_from_trusted_origin_still_clears(client, db):
    r = mutate(client, "DELETE", "/auth/session", None)
    assert r.status_code == 200 and "max-age=0" in cookie_attrs(r, "session").lower()
    assert records(db) == []


def test_a04_untrusted_origin_is_403(client):
    r = mutate(client, "DELETE", "/auth/session", None, origin="https://evil.example")
    assert (r.status_code, r.json()["code"]) == (403, "CSRF_INVALID")


def test_a04_logout_succeeds_even_if_recording_fails(client, db):
    csrf = signed_in(client)
    db.fail_on_enter = RepositoryUnavailable()
    r = mutate(client, "DELETE", "/auth/session", csrf)
    assert r.status_code == 200 and "max-age=0" in cookie_attrs(r, "session").lower()


# ---------------- A03 ----------------

def _seed_lesson(db, account_id):
    lesson = LessonRow(id=uuid4(), version=1, account_id=account_id, draft={"lesson": {}}, latest=None, applied=None,
                       materials=[], created_at=NOW, updated_at=NOW, retired_at=None)
    db.state.lessons[lesson.id] = lesson
    return lesson.id


def test_a03_retires_account_lessons_and_background_access_atomically(client, db):
    csrf = signed_in(client)
    mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    account = db.accounts.get_by_google_sub("google-sub-1")
    lesson_id = _seed_lesson(db, account.id)
    r = mutate(client, "DELETE", "/account", csrf)
    assert r.status_code == 200 and r.json()["data"] is None
    conforms("A03", r)
    assert "max-age=0" in cookie_attrs(r, "session").lower()
    retired = db.accounts.get(account.id)
    assert retired.retired_at is not None and retired.settings == {"background_access": False}
    assert db.state.lessons[lesson_id].retired_at is not None
    cleanup = [t for t in records(db, OperationType.TASK, "CLEANUP_RESOURCES") if t.data["reason"] == "account_retired"]
    assert len(cleanup) == 1
    res = records(db, OperationType.RESPONSE)[-1]
    assert res.data["result"]["retired"] is True and res.data["result"]["lesson_ids"] == [str(lesson_id)]


def test_a03_then_a02_is_403(client):
    csrf = signed_in(client)
    mutate(client, "DELETE", "/account", csrf)
    assert client.get("/account").status_code in (401, 403)


@pytest.mark.parametrize("script,status", [(["unknown_applied"], 200), (["unknown_lost"], 503), (["not_committed"], 503)])
def test_a03_commit_outcomes(client, db, script, status):
    csrf = signed_in(client)
    db.commit_script = script
    r = mutate(client, "DELETE", "/account", csrf)
    assert r.status_code == status
    if status == 503:
        assert r.headers.get_list("set-cookie") == []


@pytest.mark.parametrize("stage", ["lesson_retirement", "cleanup_obligation"])
def test_a03_stage_failure_rolls_back_account_lessons_and_operations(client, db, stage):
    csrf = signed_in(client)
    mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True})
    account = db.accounts.get_by_google_sub("google-sub-1")
    lesson_id = _seed_lesson(db, account.id)
    original_factory = db

    class FailingFactory:
        def __call__(self):
            uow = original_factory()
            enter = uow.__enter__

            def enter_with_fault():
                entered = enter()
                if stage == "lesson_retirement":
                    entered.lessons.retire_all_for_account = lambda account_id: (_ for _ in ()).throw(
                        RepositoryUnavailable())
                else:
                    append = entered.operations.append

                    def fail_cleanup_task(record):
                        if record.type is OperationType.TASK and record.action == "CLEANUP_RESOURCES":
                            raise RepositoryUnavailable()
                        return append(record)

                    entered.operations.append = fail_cleanup_task
                return entered

            uow.__enter__ = enter_with_fault
            return uow

    client.app.state.services.uow_factory = FailingFactory()
    response = mutate(client, "DELETE", "/account", csrf)
    assert response.status_code == 503
    assert response.headers.get_list("set-cookie") == []
    assert db.accounts.get(account.id).retired_at is None
    assert db.accounts.get(account.id).settings["background_access"] is True
    assert db.state.lessons[lesson_id].retired_at is None
    assert records(db, OperationType.REQUEST, "A03") == []


def test_a03_requires_csrf(client, db):
    signed_in(client)
    r = mutate(client, "DELETE", "/account", None)
    assert r.status_code == 403
    assert db.accounts.get_by_google_sub("google-sub-1").retired_at is None


# ---------------- wiring ----------------

def test_identity_routes_without_services_are_unavailable():
    client = TestClient(create_app(load_settings(ENV)), base_url="https://testserver", raise_server_exceptions=False)
    r = client.get("/account")
    assert (r.status_code, r.json()["code"]) == (503, "UNAVAILABLE")
