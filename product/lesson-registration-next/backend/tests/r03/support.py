"""Shared helpers for R03 API tests: app with fakes, sign-in, CSRF mutations, contract checks."""

from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import create_app
from app.ports.google_proof import GoogleProofResult, ProofStatus
from app.schemas.contract import CONTRACT
from app.services.container import Services
from tests.r03.fakes import InMemoryDatabase

ORIGIN = "https://testserver"
NOW = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
ENV = {
    "TRUSTED_ORIGINS": ORIGIN,
    "SESSION_SECRET": "k" * 48,
    "GOOGLE_CLIENT_ID": "client-123.apps.googleusercontent.com",
    "CONSENT_POLICY_VERSION": "bg-2026-12",
}


class FakeGoogle:
    def __init__(self):
        self.sub = "google-sub-1"

    def verify(self, credential, audience, nonce=None):
        return GoogleProofResult(ProofStatus.VALID, self.sub)


class Clock:
    def __init__(self):
        self.now = NOW

    def __call__(self):
        return self.now


class Harness:
    def __init__(self, env=None, **services):
        self.clock = Clock()
        self.db = InMemoryDatabase(clock=self.clock)
        self.google = FakeGoogle()
        self.app = create_app(
            load_settings({**ENV, **(env or {})}),
            Services(
                uow_factory=self.db, google_verifier=self.google, clock=self.clock, **services
            ),
        )
        self.client = self.new_client()

    def new_client(self) -> TestClient:
        return TestClient(
            self.app,
            base_url="https://testserver",
            raise_server_exceptions=False,
            follow_redirects=False,
        )

    def sign_in(
        self, client: TestClient | None = None, sub: str = "google-sub-1"
    ) -> tuple[TestClient, str, int]:
        client = client or self.client
        self.google.sub = sub
        client.cookies.set("g_csrf_token", "gtok", domain="testserver.local")
        r = client.post("/auth/google", data={"credential": "proof", "g_csrf_token": "gtok"})
        assert r.status_code == 303 and r.headers["location"] == "/", r.headers.get("location")
        account = self.db.accounts.get_by_google_sub(sub)
        return client, client.cookies.get("XSRF-TOKEN"), account.id


def mutate(
    client: TestClient, method: str, path: str, csrf: str | None, origin: str | None = ORIGIN, **kw
):
    headers = dict(kw.pop("headers", {}))
    if csrf:
        headers["X-CSRF-Token"] = csrf
    if origin:
        headers["Origin"] = origin
    return client.request(method, path, headers=headers, **kw)


def conforms(op: str, response) -> None:
    CONTRACT.validate_response(op, response.status_code, response.json())
