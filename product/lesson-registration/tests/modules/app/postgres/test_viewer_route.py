"""R03's side of R05's Viewer routes: what it hands to ``viewer_router`` (owner resolution, access ownership, the one
screen origin) and the access-owner check itself. R05's real router is exercised in the joint check, not here; a
stand-in router that only reports what it was given is used so every R03 rule is visible.
Needs: --group app, psycopg[binary]==3.2.10."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import test_foundation  # noqa: E402  (module import: its tests are not re-run here)
from test_exec import NATIVE, Runtime  # noqa: E402
from test_lessons import content  # noqa: E402
from test_accept import Registry, Preparer, goal  # noqa: E402
from lesson_registration.app.pg_serve import OWNER_COOKIE, build_app, build_services, read_config  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402
from fastapi import APIRouter, WebSocket  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

ORIGIN = "http://127.0.0.1:5173"


def stand_in(seen):
    """A viewer router with R05's signature that only reports what R03 gave it."""
    def factory(*, allowed_origin, resolve_owner, authorize_access, resolve_access=None):
        seen["allowed_origin"] = allowed_origin
        seen["resolve_access"] = resolve_access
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

    def opened(self, owner, account):
        """The receipt and the one-use grant of a fresh OPEN."""
        lessons, works, auth = PgLessons(self.store), self.services["works"], self.services["auth"]
        lesson = str(uuid4())
        lessons.commit_latest(owner, lesson, {"mode": "CREATE", "request_key": "l1", "content": content(1)})
        view, _ = works.create_work(owner, {"environment": "MOCK", "lesson_id": lesson, "request_key": "w1",
                                            "goals": [{**goal(), "external_account_id": str(account)}]})
        body, _ = auth.authenticate(owner, {"action": "OPEN", "request_key": "o1", "scope": {
            "purpose": "WORK_GOAL", "work_id": view["receipt"]["work_id"],
            "goal_id": view["current_work"]["goals"][0]["item"]["goal_id"], "expected_selection_change_no": 1}})
        return body["receipt"], body["grant"]["viewer_grant"]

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

    # ---- the owner of a served page's Viewer socket: the mock session cookie ----
    def test_the_owner_can_come_from_the_mock_session_cookie_instead_of_a_header(self):
        owner = str(uuid4())
        with self.client.websocket_connect("/remote/viewer/ws", headers={
                "origin": ORIGIN, "cookie": f"{OWNER_COOKIE}={owner}"}) as ws:
            ws.send_text(json.dumps({"access_id": str(uuid4()), "generation": 1}))
            self.assertEqual(ws.receive_json()["owner"], owner)
        for bad in (f"{OWNER_COOKIE}=nope", f"{OWNER_COOKIE}=", "other=1"):  # a cookie that is not a UUID gives no owner
            with self.assertRaises(WebSocketDisconnect):
                with self.client.websocket_connect("/remote/viewer/ws", headers={"origin": ORIGIN, "cookie": bad}):
                    pass
        remote = TestClient(self.app, base_url="http://127.0.0.1", client=("10.1.2.3", 50000))
        with self.assertRaises(WebSocketDisconnect):  # the cookie is loopback-only, like the header
            with remote.websocket_connect("/remote/viewer/ws", headers={
                    "origin": ORIGIN, "cookie": f"{OWNER_COOKIE}={owner}"}):
                pass

    # ---- a grant names its access (ViewerGrant has no access id) ----
    def test_a_grant_finds_its_access_for_its_owner_only_and_looking_does_not_use_it_up(self):
        auth = self.services["auth"]
        owner, account = self.user()
        receipt, grant = self.opened(owner, account)
        other, _ = self.user()
        self.assertEqual(auth.access_for_grant(owner, grant, receipt["generation"]), receipt["access_id"])
        self.assertEqual(auth.access_for_grant(owner, grant, receipt["generation"]), receipt["access_id"])  # again
        self.assertIsNone(auth.access_for_grant(other, grant, receipt["generation"]))  # not another owner's
        self.assertIsNone(auth.access_for_grant(owner, grant, receipt["generation"] + 1))
        for bad in ("short", "x" * 40, None, 5, "", "y" * 300):
            self.assertIsNone(auth.access_for_grant(owner, bad, receipt["generation"]), bad)
        for bad in (0, True, "1", None):
            self.assertIsNone(auth.access_for_grant(owner, grant, bad), bad)
        auth.consume_viewer_grant(grant, receipt["access_id"], receipt["generation"])  # looking did not consume it
        self.assertIsNone(auth.access_for_grant(owner, grant, receipt["generation"]))  # a used grant names nothing

    def test_a_revoked_or_finished_access_names_no_access(self):
        auth = self.services["auth"]
        owner, account = self.user()
        receipt, grant = self.opened(owner, account)
        auth.revoke(owner, receipt["access_id"])
        self.assertIsNone(auth.access_for_grant(owner, grant, receipt["generation"]))

    def test_the_router_is_given_the_grant_lookup(self):
        self.assertTrue(callable(self.seen["resolve_access"]))
        owner, account = self.user()
        receipt, grant = self.opened(owner, account)
        self.assertEqual(self.seen["resolve_access"](str(owner), grant, receipt["generation"]), receipt["access_id"])

    # ---- the screen served on the same origin ----
    def screen(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name) / "web"
        (root / "js").mkdir(parents=True)
        (root / "index.html").write_text("<!doctype html><title>screen</title>", encoding="utf-8")
        (root / "js" / "main.js").write_text("export const x = 1;", encoding="utf-8")
        (Path(folder.name) / "secret.txt").write_text("outside", encoding="utf-8")
        return root

    def served(self, root, mock_owner=None):
        app = build_app(self.services, (ORIGIN,), str(root), mock_owner)
        return TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))

    def test_the_screen_is_served_on_the_same_origin_and_the_api_still_wins(self):
        with self.served(self.screen()) as http:
            page = http.get("/")
            self.assertEqual((page.status_code, "<title>screen</title>" in page.text), (200, True))
            self.assertEqual(http.get("/js/main.js").status_code, 200)
            self.assertEqual(http.get("/healthz").json()["status"], "ok")  # an API route is not shadowed
            self.assertEqual(http.get("/v1/lessons", params={"view": "LATEST"}, headers={"X-Mock-Owner": str(uuid4())}).status_code, 403)
            self.assertEqual(http.get("/no-such-file.js").status_code, 404)
            for escape in ("/../secret.txt", "/js/../../secret.txt", "/%2e%2e/secret.txt"):
                self.assertNotEqual(http.get(escape).text, "outside", escape)

    def test_the_page_sets_the_mock_owner_cookie_from_the_query_or_the_default(self):
        owner, default = str(uuid4()), str(uuid4())
        with self.served(self.screen(), default) as http:
            query = http.get("/", params={"owner": owner})
            cookie = query.headers["set-cookie"]
            self.assertIn(f"{OWNER_COOKIE}={owner}", cookie)
            self.assertIn("HttpOnly", cookie)
            self.assertIn("SameSite=strict", cookie)
            self.assertIn(f"{OWNER_COOKIE}={default}", http.get("/").headers["set-cookie"])
            self.assertIn(f"{OWNER_COOKIE}={default}", http.get("/", params={"owner": "not-a-uuid"}).headers["set-cookie"])
        with self.served(self.screen(), None) as http:
            self.assertNotIn("set-cookie", http.get("/").headers)  # no owner known: the viewer socket gets none either
            self.assertNotIn("set-cookie", http.get("/", params={"owner": "x"}).headers)

    def test_configuration_for_the_screen(self):
        base = {"LR_DATABASE_URL": "postgresql://u@h/d"}
        root = self.screen()
        got = read_config({**base, "LR_WEB_DIR": str(root), "LR_PORT": "8123"})
        self.assertEqual((got["web_dir"], got["origins"]), (str(root), ["http://127.0.0.1:8123"]))  # its own address
        got = read_config({**base, "LR_WEB_DIR": str(root), "LR_ALLOWED_ORIGINS": "http://127.0.0.1:5173"})
        self.assertEqual(got["origins"], ["http://127.0.0.1:5173"])  # an explicit origin is never replaced
        owner = str(uuid4())
        self.assertEqual(read_config({**base, "LR_MOCK_OWNER": owner.upper()})["mock_owner"], owner)
        for bad in ({"LR_WEB_DIR": str(root / "nope")}, {"LR_WEB_DIR": str(root / "js")}, {"LR_MOCK_OWNER": "nope"}):
            with self.assertRaises(ValueError):
                read_config({**base, **bad})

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
