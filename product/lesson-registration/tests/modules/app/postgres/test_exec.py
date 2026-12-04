"""Stage 6 authentication (W03) and execution of accepted work on PostgreSQL with MOCK R05 ports.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN, AppError  # noqa: E402
from test_http import EXCHANGE, StubCoordinator  # noqa: E402
from test_lessons import content  # noqa: E402
from test_accept import Registry, Preparer, goal, approve  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_auth import PgAuth  # noqa: E402
from lesson_registration.app.store.pg_exec import PgExecution  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402

import jsonschema  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

NATIVE = "native-key-1"


class Runtime:
    def __init__(self):
        self.opened, self.verified = 0, 0
        self.result = {"outcome": "VERIFIED", "native_account_key": NATIVE, "identity_evidence_id": str(uuid4()),
                       "account_hint": "te***@example", "session_usage": "USABLE", "permission": "GRANTED"}

    def open(self, request):
        self.opened += 1
        return {}

    def verify(self, request):
        self.verified += 1
        return dict(self.result)


class Executor:
    def __init__(self):
        self.calls, self.fail, self.gate = [], False, None

    def execute(self, request):
        self.calls.append(request)
        if self.gate is not None:
            self.gate.wait(5)
        if self.fail:
            raise RuntimeError("provider failed with synthetic-grant-and-input")
        return {"attempted": True, "outcome": "RETURNED", "evidence_ref": "ev-1"}


class ExecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.runtime, cls.executor = Runtime(), Executor()
        cls.lessons = PgLessons(cls.store)
        cls.works = PgWorks(cls.store, Registry(), Preparer())
        cls.auth = PgAuth(cls.store, cls.runtime)
        cls.exec = PgExecution(cls.store, cls.auth, cls.executor)
        app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=cls.lessons, works_v03=cls.works,
                         auth_v03=cls.auth)
        cls.client = TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def setUp(self):
        self.owner = uuid4()
        self.account = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
            conn.execute(
                "INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                "VALUES (%s,%s,'PL02','MOCK','ns',%s,'LINKED',%s)",
                (self.account, self.owner, NATIVE + str(self.account), uuid4()))
        self.runtime.result["native_account_key"] = NATIVE + str(self.account)
        self.lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, self.lesson,
                                   {"mode": "CREATE", "request_key": "l1", "content": content(1)})
        self.executor.calls.clear()
        self.executor.fail, self.executor.gate = False, None
        self.n = 0

    # ---- helpers ----
    def key(self):
        self.n += 1
        return f"k{self.n}"

    def work(self, g=None):
        g = g or {**goal(), "external_account_id": str(self.account)}
        view, _ = self.works.create_work(self.owner, {"environment": "MOCK", "lesson_id": self.lesson,
                                                      "goals": [g], "request_key": self.key()})
        return view["receipt"]["work_id"], view["current_work"]["goals"][0]

    def open(self, work_id, goal_id, no=1):
        return self.auth.authenticate(self.owner, {"action": "OPEN", "request_key": self.key(), "scope": {
            "purpose": "WORK_GOAL", "work_id": work_id, "goal_id": goal_id, "expected_selection_change_no": no}})

    def exact(self, action, access, key=None):
        return self.auth.authenticate(self.owner, {"action": action, "access_id": access["access_id"],
                                                   "generation": access["generation"],
                                                   "request_key": key or self.key()})

    def verified_work(self, g=None):
        work_id, goal_view = self.work(g)
        body, _ = self.open(work_id, goal_view["item"]["goal_id"])
        self.exact("FINISH", body["receipt"])
        return work_id, goal_view, body["receipt"]

    def accept(self, work_id, goal_view, read=False):
        item = ({"goal_id": goal_view["item"]["goal_id"], "intent": "READ_REQUEST"} if read
                else approve(goal_view))
        return self.works.accept_work(self.owner, work_id, {
            "expected_selection_change_no": 1, "goals": [item], "request_key": self.key()})[0]

    def state(self, work_id):
        with self.store.transaction() as conn:
            return conn.execute("SELECT current_state FROM works WHERE work_id=%s", (work_id,)).fetchone()[
                "current_state"]

    # ---- authentication ----
    def test_open_refresh_finish_status(self):
        work_id, g = self.work()
        body, status = self.open(work_id, g["item"]["goal_id"])
        self.assertEqual(status, 200)
        self.check("AuthResponse", body)
        self.assertEqual((body["receipt"]["kind"], body["receipt"]["generation"], body["current"]["state"]),
                         ("AUTH_OPEN", 1, "HUMAN"))
        first_grant = body["grant"]["viewer_grant"]
        with self.store.transaction() as conn:  # the plain grant is never stored
            raw = json.dumps(conn.execute("SELECT scope FROM access_contexts WHERE access_id=%s",
                                           (body["receipt"]["access_id"],)).fetchone()["scope"])
            receipts = json.dumps([r["receipt"] for r in conn.execute(
                "SELECT receipt FROM command_records WHERE owner_id=%s", (self.owner,)).fetchall()])
        self.assertNotIn(first_grant, raw + receipts)
        refreshed, _ = self.exact("REFRESH", body["receipt"], "r1")
        self.check("AuthResponse", refreshed)
        self.assertNotEqual(refreshed["grant"]["viewer_grant"], first_grant)
        replay, _ = self.exact("REFRESH", body["receipt"], "r1")
        self.assertNotIn("grant", replay)  # replay never reissues a consumed grant
        done, _ = self.exact("FINISH", body["receipt"])
        self.check("AuthResponse", done)
        access = done["current"]["access"]
        self.assertEqual((done["current"]["state"], access["availability"], access["permission"],
                          access["account_check"]), ("VERIFIED", "USABLE", "GRANTED", "MATCHED"))
        before = self.runtime.verified
        status_view, _ = self.auth.authenticate(self.owner, {"action": "STATUS", "access_id": body["receipt"][
            "access_id"], "generation": 1})
        self.check("AuthResponse", status_view)
        self.assertEqual(self.runtime.verified, before)  # STATUS is stored-only
        self.assertNotIn("grant", status_view)

    def test_wrong_account_blocks(self):
        self.runtime.result = {**self.runtime.result, "native_account_key": "someone-else"}
        work_id, g = self.work()
        body, _ = self.open(work_id, g["item"]["goal_id"])
        done, _ = self.exact("FINISH", body["receipt"])
        self.check("AuthResponse", done)
        self.assertEqual((done["current"]["state"], done["current"]["reason_code"],
                          done["current"]["access"]["availability"]), ("BLOCKED", "ACCOUNT_MISMATCH", "UNUSABLE"))

    def test_close_then_new_generation_blocks_the_old_one(self):
        work_id, g = self.work()
        first, _ = self.open(work_id, g["item"]["goal_id"])
        closed, _ = self.exact("CLOSE", first["receipt"])
        self.check("AuthResponse", closed)
        self.assertEqual(closed["current"]["state"], "CLOSED")
        for action in ("FINISH", "REFRESH", "CLOSE"):
            with self.assertRaises(AppError) as ctx:
                self.exact(action, first["receipt"])
            self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        second, _ = self.open(work_id, g["item"]["goal_id"])
        self.assertEqual(second["receipt"]["generation"], 2)
        old = self.auth.status(self.owner, first["receipt"]["access_id"], 1)["current"]
        self.assertEqual(old["access"]["availability"], "UNUSABLE")

    def test_expired_context_cannot_finish(self):
        work_id, g = self.work()
        body, _ = self.open(work_id, g["item"]["goal_id"])
        with self.store.transaction() as conn:
            conn.execute("UPDATE access_contexts SET expires_at=CURRENT_TIMESTAMP - interval '1 minute' "
                         "WHERE access_id=%s", (body["receipt"]["access_id"],))
        with self.assertRaises(AppError) as ctx:
            self.exact("FINISH", body["receipt"])
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        view = self.auth.status(self.owner, body["receipt"]["access_id"], 1)["current"]
        self.assertEqual(view["access"]["availability"], "UNUSABLE")

    def test_open_scope_rules(self):
        work_id, g = self.work()
        with self.assertRaises(AppError) as ctx:
            self.open(work_id, g["item"]["goal_id"], no=9)
        self.assertEqual(ctx.exception.code, "STALE_REVISION")
        plain_work, plain = self.work(goal())
        with self.assertRaises(AppError) as ctx:
            self.open(plain_work, plain["item"]["goal_id"])
        self.assertEqual(ctx.exception.issues, [{"code": "AUTH_NOT_REQUIRED"}])
        link, _ = self.auth.authenticate(self.owner, {"action": "OPEN", "request_key": self.key(), "scope": {
            "purpose": "ACCOUNT_LINK", "platform_id": "PL02", "environment": "MOCK"}})
        self.check("AuthResponse", link)
        done, _ = self.exact("FINISH", link["receipt"])
        access = done["current"]["access"]  # auth-only: restricted, never an effect permission
        self.assertEqual((access["account_check"], access["permission"], access["availability"]),
                         ("NOT_SPECIFIED", "NOT_APPLICABLE", "USABLE"))
        self.accept(work_id, g)  # accepted work cannot open new work-goal auth
        with self.assertRaises(AppError) as ctx:
            self.open(work_id, g["item"]["goal_id"], no=2)
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")

    def test_retiring_lesson_blocks_new_open_but_not_close(self):
        work_id, g = self.work()
        body, _ = self.open(work_id, g["item"]["goal_id"])
        with self.store.transaction() as conn:
            conn.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        with self.assertRaises(AppError) as ctx:
            self.exact("FINISH", body["receipt"])
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        with self.assertRaises(AppError) as ctx:
            self.open(work_id, g["item"]["goal_id"])
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        closed, _ = self.exact("CLOSE", body["receipt"])
        self.assertEqual(closed["current"]["state"], "CLOSED")

    # ---- execution ----
    def test_accepted_goal_runs_once_through_the_executor(self):
        work_id, g, access = self.verified_work()
        self.accept(work_id, g)
        out = self.exec.dispatch(self.owner, work_id)
        self.assertEqual([(o["status"], o["outcome"]) for o in out], [("EXECUTED", "RETURNED")])
        call = self.executor.calls[0]
        self.assertEqual((call["kind"], call["access"]["access_id"], len(self.executor.calls)),
                         ("EFFECT", access["access_id"], 1))
        state = self.state(work_id)[g["item"]["goal_id"]]
        self.assertEqual((state["phase"], state["effects"][0]["attempt"], state["effects"][0]["result"]),
                         ("VERIFYING", "ATTEMPTED", "UNDETERMINED"))
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])
        self.assertEqual(len(self.executor.calls), 1)
        view = self.works.get_work(self.owner, work_id)
        self.check("WorkView", view)
        self.assertEqual(view["goals"][0]["item"]["phase"], "VERIFYING")

    def test_not_accepted_or_unauthenticated_work_does_not_run(self):
        work_id, g = self.work()
        with self.assertRaises(AppError) as ctx:
            self.exec.dispatch(self.owner, work_id)
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        self.accept(work_id, g)
        out = self.exec.dispatch(self.owner, work_id)  # accepted but never authenticated
        self.assertEqual((out[0]["status"], out[0]["reason"]), ("HELD", "AUTH_REQUIRED"))
        self.assertEqual(self.executor.calls, [])
        self.assertEqual(self.state(work_id)[g["item"]["goal_id"]]["phase"], "ACCEPTED")

    def test_revoked_or_expired_or_unpermitted_access_holds_the_goal(self):
        work_id, g, access = self.verified_work()
        self.accept(work_id, g)
        self.auth.revoke(self.owner, access["access_id"])
        self.assertEqual(self.exec.dispatch(self.owner, work_id)[0]["reason"], "AUTH_REQUIRED")
        self.assertEqual(self.executor.calls, [])
        self.assertEqual(self.works.get_work(self.owner, work_id)["goals"][0]["next_action"], "AUTH_REQUIRED")
        # a later fresh authentication releases the hold: the held goal was never consumed
        self.runtime.result = {**self.runtime.result, "permission": "DENIED"}
        denied_work, dg, _ = self.verified_work()
        self.accept(denied_work, dg)
        self.assertEqual(self.exec.dispatch(self.owner, denied_work)[0]["reason"], "PERMISSION_DENIED")
        self.runtime.result = {**self.runtime.result, "permission": "GRANTED"}
        exp_work, eg, exp = self.verified_work()
        self.accept(exp_work, eg)
        with self.store.transaction() as conn:
            conn.execute("UPDATE access_contexts SET expires_at=CURRENT_TIMESTAMP - interval '1 second' "
                         "WHERE access_id=%s", (exp["access_id"],))
        self.assertEqual(self.exec.dispatch(self.owner, exp_work)[0]["reason"], "AUTH_REQUIRED")
        self.assertEqual(self.executor.calls, [])

    def test_read_goal_uses_read_kind_without_effect_permission(self):
        self.runtime.result = {**self.runtime.result, "permission": "NOT_APPLICABLE"}
        read = {**goal("soomgo.read", "PL02", "READ"), "external_account_id": str(self.account)}
        work_id, g, _ = self.verified_work(read)
        self.accept(work_id, g, read=True)
        out = self.exec.dispatch(self.owner, work_id)
        self.assertEqual(out[0]["status"], "EXECUTED")
        self.assertEqual(self.executor.calls[0]["kind"], "READ")
        state = self.state(work_id)[g["item"]["goal_id"]]
        self.assertEqual(state["read_execution"], {"attempt": "ATTEMPTED", "outcome": "RETURNED"})
        self.check("WorkView", self.works.get_work(self.owner, work_id))

    def test_concurrent_dispatch_claims_once(self):
        work_id, g, _ = self.verified_work()
        self.accept(work_id, g)
        self.executor.gate = threading.Event()
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            futures = [pool.submit(self.exec.dispatch, self.owner, work_id) for _ in range(4)]
            threading.Timer(0.5, self.executor.gate.set).start()
            results = [f.result() for f in futures]
        self.assertEqual(len(self.executor.calls), 1)
        self.assertEqual(sum(1 for r in results for o in r if o["status"] == "EXECUTED"), 1)

    def test_executor_failure_leaves_unknown_and_is_never_retried(self):
        work_id, g, _ = self.verified_work()
        self.accept(work_id, g)
        self.executor.fail = True
        with self.assertLogs("lesson_registration.app.store.pg_exec", level="WARNING") as logs:
            out = self.exec.dispatch(self.owner, work_id)
        self.assertEqual(logs.output, [
            f"WARNING:lesson_registration.app.store.pg_exec:goal {g['item']['goal_id']}: executor raised RuntimeError"
        ])
        self.assertEqual(out[0]["outcome"], "UNKNOWN")
        state = self.state(work_id)[g["item"]["goal_id"]]
        self.assertEqual((state["phase"], state["effects"][0]["attempt"], state["effects"][0]["result"]),
                         ("VERIFYING", "UNKNOWN", "UNDETERMINED"))
        self.executor.fail = False
        self.assertEqual(self.exec.dispatch(self.owner, work_id), [])
        self.assertEqual(len(self.executor.calls), 1)

    def test_isolation_between_owners(self):
        work_id, g = self.work()
        body, _ = self.open(work_id, g["item"]["goal_id"])
        other = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (other, str(other)))
        for call in (lambda: self.auth.status(other, body["receipt"]["access_id"], 1),
                     lambda: self.auth.authenticate(other, {"action": "CLOSE", "request_key": "x",
                                                            "access_id": body["receipt"]["access_id"],
                                                            "generation": 1}),
                     lambda: self.exec.dispatch(other, work_id)):
            with self.assertRaises(AppError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_http_authentication_round_trip(self):
        headers = {"X-Mock-Owner": str(self.owner)}
        work_id, g = self.work()
        r = self.client.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "OPEN", "request_key": "h1", "scope": {
                "purpose": "WORK_GOAL", "work_id": work_id, "goal_id": g["item"]["goal_id"],
                "expected_selection_change_no": 1}})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("AuthResponse", r.json())
        receipt = r.json()["receipt"]
        r = self.client.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "STATUS", "access_id": receipt["access_id"], "generation": receipt["generation"]})
        self.assertEqual(r.status_code, 200)
        self.check("AuthResponse", r.json())
        bad = self.client.post("/v1/access-contexts/authentication", headers=headers, json={"action": "NOPE"})
        self.assertEqual(bad.status_code, 400)
        self.check("Problem", bad.json())
        self.assertEqual(self.client.post("/v1/access-contexts/authentication", json={}).status_code, 401)


if __name__ == "__main__":
    unittest.main()
