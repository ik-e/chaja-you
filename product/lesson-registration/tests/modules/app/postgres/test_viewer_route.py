"""R03's side of R05's Viewer routes: what it hands to ``viewer_router`` (owner resolution, access ownership, the one
screen origin) and the access-owner check itself. R05's real router is exercised in the joint check, not here; a
stand-in router that only reports what it was given is used so every R03 rule is visible.
Needs: --group app, psycopg[binary]==3.2.10."""
import json
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import test_foundation  # noqa: E402  (module import: its tests are not re-run here)
from test_exec import NATIVE, Runtime  # noqa: E402
from test_lessons import content  # noqa: E402
from test_accept import Registry, Preparer, goal  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402
from fastapi import APIRouter, WebSocket  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

ORIGIN = "http://127.0.0.1:5173"


def stand_in(seen):
    """A viewer router with R05's signature that only reports what R03 gave it."""
    def factory(*, allowed_origin, resolve_owner, authorize_access):
        seen["allowed_origin"] = allowed_origin
        router = APIRouter()

        @router.websocket("/remote/viewer/ws")
        async def socket(websocket: WebSocket):
            if websocket.headers.get("origin") != allowed_origin:
                await websocket.close(code=1008)
                return
            owner = await resolve_owner(websocket)
            if not owner:
                await websocket.close(code=1008)
                return
            await websocket.accept()
            asked = json.loads(await websocket.receive_text())
            await websocket.send_json({"owner": owner, "authorized": authorize_access(
                owner, asked["access_id"], asked["generation"])})

        return router
    return factory


class ViewerRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_foundation.FoundationTests.setUpClass.__func__(cls)
        cls.seen = {}
        cls.services = build_services(cls.dsn, runtime=Runtime(), viewer_router=stand_in(cls.seen))
        cls.services["works"].registry, cls.services["works"].preparer = Registry(), Preparer()
        cls.app = build_app(cls.services, (ORIGIN,))
        cls.client = TestClient(cls.app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def user(self):
        owner, account = uuid4(), uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (owner, str(owner)))
            conn.execute(
                "INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                "VALUES (%s,%s,'PL02','MOCK','ns',%s,'LINKED',%s)", (account, owner, NATIVE + str(account), uuid4()))
        return owner, account

    def access_of(self, owner, account):
        lessons, works, auth = PgLessons(self.store), self.services["works"], self.services["auth"]
        lesson = str(uuid4())
        lessons.commit_latest(owner, lesson, {"mode": "CREATE", "request_key": "l1", "content": content(1)})
        view, _ = works.create_work(owner, {"environment": "MOCK", "lesson_id": lesson, "request_key": "w1",
                                            "goals": [{**goal(), "external_account_id": str(account)}]})
        body, _ = auth.authenticate(owner, {"action": "OPEN", "request_key": "o1", "scope": {
            "purpose": "WORK_GOAL", "work_id": view["receipt"]["work_id"],
            "goal_id": view["current_work"]["goals"][0]["item"]["goal_id"], "expected_selection_change_no": 1}})
        return body["receipt"]

    def ask(self, owner, access_id, generation, *, origin=ORIGIN, client=None):
        headers = {"origin": origin}
        if owner is not None:
            headers["x-mock-owner"] = owner
        http = client or self.client
        with http.websocket_connect("/remote/viewer/ws", headers=headers) as ws:
            ws.send_text(json.dumps({"access_id": access_id, "generation": generation}))
            return ws.receive_json()

    # ---- what R03 hands the router ----
    def test_the_router_gets_exactly_the_one_screen_origin(self):
        self.assertEqual(self.seen["allowed_origin"], ORIGIN)

    def test_the_owner_comes_from_the_mock_header_and_only_the_owners_own_access_passes(self):
        owner, account = self.user()
        access = self.access_of(owner, account)
        other, _ = self.user()
        self.assertEqual(self.ask(str(owner), access["access_id"], access["generation"]),
                         {"owner": str(owner), "authorized": True})
        self.assertEqual(self.ask(str(other), access["access_id"], access["generation"])["authorized"], False)
        self.assertEqual(self.ask(str(owner), access["access_id"], access["generation"] + 1)["authorized"], False)
        self.assertEqual(self.ask(str(owner), str(uuid4()), 1)["authorized"], False)

    def test_no_owner_without_a_valid_loopback_header(self):
        owner, account = self.user()
        access = self.access_of(owner, account)
        for bad in (None, "", "not-a-uuid", "1" * 40):
            with self.assertRaises(WebSocketDisconnect):
                self.ask(bad, access["access_id"], access["generation"])
        remote = TestClient(self.app, base_url="http://127.0.0.1", client=("10.1.2.3", 50000))
        with self.assertRaises(WebSocketDisconnect):  # the mock header is for loopback clients only
            self.ask(str(owner), access["access_id"], access["generation"], client=remote)

    def test_another_origin_is_refused(self):
        owner, account = self.user()
        access = self.access_of(owner, account)
        for origin in ("http://127.0.0.1:5174", "http://evil.example", "null"):
            with self.assertRaises(WebSocketDisconnect):
                self.ask(str(owner), access["access_id"], access["generation"], origin=origin)

    # ---- configuration ----
    def test_the_viewer_needs_exactly_one_origin(self):
        for origins in ((), (ORIGIN, "http://localhost:5173")):
            with self.assertRaises(ValueError):
                build_app(self.services, origins)

    def test_without_a_viewer_router_no_viewer_route_exists(self):
        plain = build_app(build_services(self.dsn), ())
        with TestClient(plain, base_url="http://127.0.0.1", client=("127.0.0.1", 50000)) as http:
            self.assertEqual(http.get("/remote/viewer.js").status_code, 404)
            with self.assertRaises(Exception):
                with http.websocket_connect("/remote/viewer/ws"):
                    pass

    # ---- the access-owner check ----
    def test_owns_access_never_raises_and_needs_an_active_owner(self):
        auth = self.services["auth"]
        owner, account = self.user()
        access = self.access_of(owner, account)
        self.assertTrue(auth.owns_access(owner, access["access_id"], access["generation"]))
        for args in ((owner, "x", 1), (owner, access["access_id"], 0), (owner, access["access_id"], True),
                     ("nope", access["access_id"], 1), (None, None, None), (uuid4(), access["access_id"], 1)):
            self.assertFalse(auth.owns_access(*args), args)
        with self.store.transaction() as conn:
            conn.execute("UPDATE accounts SET lifecycle='DELETING' WHERE account_id=%s", (owner,))
        self.assertFalse(auth.owns_access(owner, access["access_id"], access["generation"]))


if __name__ == "__main__":
    unittest.main()
