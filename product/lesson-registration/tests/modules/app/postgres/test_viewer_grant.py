"""The viewer-grant check R05 calls (PgAuth.consume_viewer_grant), the cleanup report without an owner, and the
narrow ``host`` handed to R05's factory. The grant is a capability, so every failure must look the same and change
nothing, and a success must be usable exactly once.
Needs: --group app, psycopg[binary]==3.2.10."""
import concurrent.futures
from pathlib import Path
import sys
import types
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import test_foundation  # noqa: E402  (module import: its tests are not re-run here)
from test_exec import NATIVE, Runtime  # noqa: E402
from test_lessons import content  # noqa: E402
from test_accept import Registry, Preparer, goal  # noqa: E402
from lesson_registration.app.errors import AppError  # noqa: E402
from lesson_registration.app.pg_integration import PortHost, load_r05  # noqa: E402
from lesson_registration.app.store.pg_auth import PgAuth  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402


class ViewerGrantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_foundation.FoundationTests.setUpClass.__func__(cls)
        cls.runtime = Runtime()
        cls.lessons = PgLessons(cls.store)
        cls.works = PgWorks(cls.store, Registry(), Preparer())
        cls.auth = PgAuth(cls.store, cls.runtime)

    def setUp(self):
        self.owner, self.account = uuid4(), uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
            conn.execute(
                "INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                "VALUES (%s,%s,'PL02','MOCK','ns',%s,'LINKED',%s)",
                (self.account, self.owner, NATIVE + str(self.account), uuid4()))
        self.runtime.result["native_account_key"] = NATIVE + str(self.account)
        self.lesson, self.n = str(uuid4()), 0
        self.lessons.commit_latest(self.owner, self.lesson, {"mode": "CREATE", "request_key": "l1",
                                                             "content": content(1)})
        view, _ = self.works.create_work(self.owner, {
            "environment": "MOCK", "lesson_id": self.lesson, "request_key": self.key(),
            "goals": [{**goal(), "external_account_id": str(self.account)}]})
        self.work_id, self.goal_id = view["receipt"]["work_id"], view["current_work"]["goals"][0]["item"]["goal_id"]

    def key(self):
        self.n += 1
        return f"k{self.n}"

    def opened(self):
        body, _ = self.auth.authenticate(self.owner, {"action": "OPEN", "request_key": self.key(), "scope": {
            "purpose": "WORK_GOAL", "work_id": self.work_id, "goal_id": self.goal_id,
            "expected_selection_change_no": 1}})
        return body["receipt"], body["grant"]["viewer_grant"]

    def exact(self, action, access):
        return self.auth.authenticate(self.owner, {"action": action, "access_id": access["access_id"],
                                                   "generation": access["generation"],
                                                   "request_key": self.key()})[0]

    def denied(self, grant, access_id, generation):
        with self.assertRaises(AppError) as caught:
            self.auth.consume_viewer_grant(grant, access_id, generation)
        return caught.exception

    def stored_hash(self, access):
        with self.store.transaction() as conn:
            return conn.execute("SELECT scope->>'grant_hash' AS h FROM access_contexts WHERE access_id=%s",
                                (access["access_id"],)).fetchone()["h"]

    # ---- success: once ----
    def test_a_fresh_grant_passes_once_and_names_only_what_the_viewer_needs(self):
        access, grant = self.opened()
        got = self.auth.consume_viewer_grant(grant, access["access_id"], access["generation"])
        self.assertEqual((got["access_id"], got["generation"], got["platform_id"], got["environment"]),
                         (access["access_id"], 1, "PL02", "MOCK"))
        self.assertEqual(got["scope"], {"purpose": "WORK_GOAL", "work_id": self.work_id, "goal_id": self.goal_id})
        self.assertNotIn(grant, repr(got))
        self.assertNotIn("grant_hash", repr(got))
        self.assertIsNone(self.stored_hash(access))
        self.denied(grant, access["access_id"], access["generation"])  # a second presentation

    def test_every_failure_looks_the_same_and_changes_nothing(self):
        access, grant = self.opened()
        before = self.stored_hash(access)
        other, other_grant = self.opened()  # a newer access for the same account blocks the first one
        attempts = [("wrong-" + "x" * 40, access["access_id"], 1), (grant, str(uuid4()), 1),
                    (grant, access["access_id"], 2), (grant, "not-a-uuid", 1), (grant, access["access_id"], 0),
                    (None, access["access_id"], 1), ("", access["access_id"], 1), (12345, access["access_id"], 1),
                    ("x" * 400, access["access_id"], 1), (other_grant, access["access_id"], 1)]
        errors = {(e.code, e.message) for e in (self.denied(*a) for a in attempts)}
        self.assertEqual(errors, {("AUTH_REQUIRED", "접속 확인에 실패했습니다.")})
        self.assertEqual(self.stored_hash(access), before)  # nothing consumed or changed by a bad try
        self.auth.consume_viewer_grant(other_grant, other["access_id"], other["generation"])  # the real one works

    # ---- the situations that must fail ----
    def test_refresh_replaces_the_grant(self):
        access, old = self.opened()
        fresh = self.exact("REFRESH", access)["grant"]["viewer_grant"]
        self.assertNotEqual(old, fresh)
        self.denied(old, access["access_id"], access["generation"])
        self.auth.consume_viewer_grant(fresh, access["access_id"], access["generation"])

    def test_a_finished_closed_or_revoked_access_refuses_the_grant(self):
        access, grant = self.opened()
        self.exact("FINISH", access)  # login done: the viewer has no business any more
        self.denied(grant, access["access_id"], access["generation"])
        access, grant = self.opened()
        self.exact("CLOSE", access)
        self.denied(grant, access["access_id"], access["generation"])
        access, grant = self.opened()
        self.auth.revoke(self.owner, access["access_id"])
        self.denied(grant, access["access_id"], access["generation"])

    def test_time_limits(self):
        access, grant = self.opened()
        with self.store.transaction() as conn:  # the grant's own five minutes are over
            conn.execute("UPDATE access_contexts SET scope=scope||jsonb_build_object('grant_expires_at', "
                         "to_char((now() - interval '1 second') AT TIME ZONE 'UTC','YYYY-MM-DD\"T\"HH24:MI:SS.US\"+00:00\"')) "
                         "WHERE access_id=%s", (access["access_id"],))
        self.denied(grant, access["access_id"], access["generation"])
        access, grant = self.opened()
        with self.store.transaction() as conn:  # the access session is over
            conn.execute("UPDATE access_contexts SET expires_at=now() - interval '1 second' WHERE access_id=%s",
                         (access["access_id"],))
        self.denied(grant, access["access_id"], access["generation"])

    def test_an_account_that_is_not_active_refuses_the_grant(self):
        access, grant = self.opened()
        with self.store.transaction() as conn:
            conn.execute("UPDATE accounts SET lifecycle='DELETING' WHERE account_id=%s", (self.owner,))
        self.denied(grant, access["access_id"], access["generation"])

    def test_concurrent_presentations_let_exactly_one_through(self):
        access, grant = self.opened()

        def attempt(_):
            try:
                self.auth.consume_viewer_grant(grant, access["access_id"], access["generation"])
                return "ok"
            except AppError as exc:
                return exc.code
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            results = list(pool.map(attempt, range(8)))
        self.assertEqual((results.count("ok"), results.count("AUTH_REQUIRED")), (1, 7), results)

    # ---- cleanup report without the owner ----
    def test_cleanup_report_finds_the_owner_from_the_access(self):
        access, _ = self.opened()
        with self.assertRaises(AppError) as caught:  # an access that is not blocked cannot report cleanup
            self.auth.report_cleanup(access["access_id"], access["generation"], "PENDING")
        self.assertEqual(caught.exception.code, "INVALID_PHASE")
        self.auth.revoke(self.owner, access["access_id"])
        view = self.auth.report_cleanup(access["access_id"], access["generation"], "FAILED")
        self.assertEqual((view["access"]["cleanup"], view["access"]["cleanup_issue"]), ("PENDING", "FAILED"))
        with self.assertRaises(AppError):  # disposed needs its proof
            self.auth.report_cleanup(access["access_id"], access["generation"], "DISPOSED")
        view = self.auth.report_cleanup(access["access_id"], access["generation"], "DISPOSED", str(uuid4()))
        self.assertEqual(view["access"]["cleanup"], "DISPOSED")
        self.assertEqual(view["access"]["access_block"], "BLOCKED")  # a report never lifts the block
        with self.assertRaises(AppError) as unknown:
            self.auth.report_cleanup(str(uuid4()), 1, "PENDING")
        self.assertEqual(unknown.exception.code, "NOT_FOUND")

    def test_retained_auth_consent_private_locator_projection_and_revoke(self):
        class RetentionRuntime(Runtime):
            def __init__(self):
                super().__init__()
                self.retained, self.revoked = [], []

            def retain_state(self, request):
                self.retained.append(dict(request))
                return "authref:synthetic-private-locator"

            def revoke_state(self, request):
                self.revoked.append(dict(request))
                return True

        runtime = RetentionRuntime()
        auth = PgAuth(self.store, runtime)
        self.runtime.result["permission"] = "GRANTED"
        access, _ = self.opened()
        self.exact("FINISH", access)
        with self.assertRaises(AppError) as no_consent:
            auth.retain_auth_state(self.owner, access["access_id"], {"generation": 1, "consent": "NO"})
        self.assertEqual(no_consent.exception.code, "INVALID_REQUEST")
        retained, status = auth.retain_auth_state(self.owner, access["access_id"], {
            "generation": 1, "consent": "RETAIN_SYNTHETIC_AUTH"})
        self.assertEqual((status, retained["retained"]), (200, True))
        self.assertNotIn("state_ref", retained)
        self.assertNotIn("authref:synthetic-private-locator", repr(auth.status(self.owner,
            access["access_id"], 1)))
        self.assertEqual(runtime.retained[0]["owner_id"], str(self.owner))
        self.assertEqual(runtime.retained[0]["runtime_owner_ref"], access["access_id"])
        binding = auth.retained_auth_binding(access["access_id"], 1)
        self.assertEqual(binding["state_ref"], "authref:synthetic-private-locator")
        with self.assertRaises(AppError) as foreign:
            auth.retained_auth_status(uuid4(), access["access_id"], 1)
        self.assertEqual(foreign.exception.code, "PERMISSION_DENIED")
        self.assertTrue(auth.revoke_retained_auth_state(self.owner, access["access_id"], 1))
        self.assertEqual(runtime.revoked[0]["state_ref"], "authref:synthetic-private-locator")
        self.assertFalse(auth.retained_auth_status(self.owner, access["access_id"], 1)["retained"])
        self.assertEqual(auth.status(self.owner, access["access_id"], 1)["current"]["state"], "BLOCKED")
        with self.store.transaction() as conn:
            scope = conn.execute("SELECT scope FROM access_contexts WHERE access_id=%s", (access["access_id"],)).fetchone()["scope"]
        self.assertNotIn("retained_auth_state_ref", scope)

    # ---- the host R05's factory receives ----
    def test_host_exposes_two_calls_and_no_store(self):
        host = PortHost()
        self.assertEqual({n for n in dir(host) if not n.startswith("_")},
                         {"bind", "consume_viewer_grant", "record_cleanup", "read_approved_asset",
                          "record_observation", "read_observation", "save", "restore", "revoke",
                          "retained_auth_binding", "verify_retained_auth_permission"})  # no raw store or auth object
        access, grant = self.opened()
        with self.assertRaises(RuntimeError):
            host.consume_viewer_grant(grant, access["access_id"], access["generation"])  # before the server exists
        host.bind({"auth": self.auth, "host": None})
        self.assertEqual(host.consume_viewer_grant(grant, access["access_id"], access["generation"])["generation"], 1)
        self.auth.revoke(self.owner, access["access_id"])
        self.assertEqual(host.record_cleanup(access["access_id"], 1, "UNKNOWN")["access"]["cleanup_issue"],
                         "UNKNOWN")

    def test_a_factory_with_an_argument_gets_the_host_and_one_without_still_works(self):
        class Part:
            def open(self, r): return {}
            verify = execute = observe = open
        seen = []
        module = types.ModuleType("fake_r05_host")
        module.takes_host = lambda host: seen.append(host) or {"runtime": Part(), "executor": Part(),
                                                               "observer": Part()}
        module.no_args = lambda: {"runtime": Part(), "executor": Part(), "observer": Part()}
        sys.modules["fake_r05_host"] = module
        self.addCleanup(sys.modules.pop, "fake_r05_host", None)
        host = PortHost()
        load_r05("fake_r05_host:takes_host", host)
        self.assertEqual(seen, [host])
        parts = load_r05("fake_r05_host:no_args", host)
        self.assertEqual(set(parts), {"runtime", "executor", "observer", "viewer_router"})
        self.assertIsNone(parts["viewer_router"])  # the viewer routes are optional
        self.assertEqual(seen, [host])  # the argument-free factory was not given anything


if __name__ == "__main__":
    unittest.main()
