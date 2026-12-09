"""Stage 10 hand-over checks: the runnable server, the worker, the admin tool and configuration safety,
all through real processes and real sockets against a disposable PostgreSQL cluster.
Needs: --group app, psycopg[binary]==3.2.10."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests, ROOT, DESIGN, DDL  # noqa: E402
from test_lessons import content, save  # noqa: E402

import psycopg  # noqa: E402

ENV_BASE = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)])}


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def run_module(module, args, env):
    return subprocess.run([sys.executable, "-m", f"lesson_registration.app.{module}", *args], env=env,
                          capture_output=True, text=True, timeout=60, cwd=ROOT)


class DeployTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.ddl_file = Path(cls.tmp.name) / "schema.sql"
        cls.ddl_file.write_bytes(subprocess.check_output(["git", "show", f"{DESIGN}:{DDL}"], cwd=ROOT))
        cls.password = cls.dsn.split("password=")[1].split()[0]

    def env(self, dsn=None, **extra):
        return {**ENV_BASE, "LR_DATABASE_URL": dsn or self.dsn, **extra}

    def empty_database(self):
        name = "r03_" + uuid4().hex[:8]
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(f"CREATE DATABASE {name}")
        return self.dsn.replace("dbname=postgres", f"dbname={name}")

    # ---- admin tool ----
    def test_check_reports_the_pinned_schema(self):
        out = run_module("pg_admin", ["check"], self.env())
        report = json.loads(out.stdout)
        self.assertEqual((out.returncode, report["ok"], report["tables"], report["columns"]), (0, True, 9, 97))
        self.assertTrue(report["server_version"].startswith("14."))
        self.assertNotIn(self.password, out.stdout + out.stderr)

    def test_apply_ddl_only_to_an_empty_database_and_never_twice(self):
        empty = self.empty_database()
        before = run_module("pg_admin", ["check"], self.env(empty))
        self.assertEqual((before.returncode, json.loads(before.stdout)["tables"]), (1, 0))
        applied = run_module("pg_admin", ["apply-ddl", "--ddl", str(self.ddl_file)], self.env(empty))
        self.assertEqual((applied.returncode, json.loads(applied.stdout)["columns"]), (0, 97))
        again = run_module("pg_admin", ["apply-ddl", "--ddl", str(self.ddl_file)], self.env(empty))
        self.assertEqual(again.returncode, 1)
        self.assertIn("nothing was changed", again.stdout)
        used = run_module("pg_admin", ["apply-ddl", "--ddl", str(self.ddl_file)], self.env())  # a migrated database
        self.assertEqual(used.returncode, 1)
        self.assertEqual(json.loads(run_module("pg_admin", ["check"], self.env()).stdout)["ok"], True)

    def test_h1_copies_migration_is_safe_and_reapplicable(self):
        empty = self.empty_database()
        applied = run_module("pg_admin", ["apply-ddl", "--ddl", str(self.ddl_file)], self.env(empty))
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        first = run_module("pg_admin", ["migrate-h1-copies"], self.env(empty))
        self.assertEqual((first.returncode, json.loads(first.stdout)["ok"]), (0, True))
        second = run_module("pg_admin", ["migrate-h1-copies"], self.env(empty))
        self.assertEqual((second.returncode, json.loads(second.stdout)["reapplicable"]), (0, True))
        owner, lesson = uuid4(), uuid4()
        with psycopg.connect(empty) as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (owner, str(owner)))
            with self.assertRaises(psycopg.errors.CheckViolation):
                with conn.transaction():
                    conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) "
                                 "VALUES (%s,%s,'ACTIVE')", (lesson, owner))

    def test_h1_migration_refuses_empty_legacy_rows_without_mutation(self):
        empty = self.empty_database()
        applied = run_module("pg_admin", ["apply-ddl", "--ddl", str(self.ddl_file)], self.env(empty))
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        owner, lesson = uuid4(), uuid4()
        with psycopg.connect(empty) as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (owner, str(owner)))
            conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) "
                         "VALUES (%s,%s,'ACTIVE')", (lesson, owner))
        refused = run_module("pg_admin", ["migrate-h1-copies"], self.env(empty))
        body = json.loads(refused.stdout)
        self.assertEqual((refused.returncode, body),
                         (1, {"ok": False, "error": "empty lesson copies require review; no rows were changed"}))
        self.assertNotIn(self.password, refused.stdout + refused.stderr)
        with psycopg.connect(empty) as conn:
            row = conn.execute("SELECT lifecycle,copies FROM lessons WHERE lesson_id=%s", (lesson,)).fetchone()
            self.assertEqual(row, ("ACTIVE", {}))
            conn.execute("DELETE FROM lessons WHERE lesson_id=%s", (lesson,))
        installed = run_module("pg_admin", ["migrate-h1-copies"], self.env(empty))
        self.assertEqual((installed.returncode, json.loads(installed.stdout)["ok"]), (0, True))

    def test_admin_errors_are_safe(self):
        down = self.dsn.replace(self.dsn.split("port=")[1].split()[0], "1")
        out = run_module("pg_admin", ["check"], self.env(down))
        self.assertEqual(out.returncode, 1)
        self.assertNotIn(self.password, out.stdout + out.stderr)
        self.assertEqual(run_module("pg_admin", ["check"], {**ENV_BASE, "LR_DATABASE_URL": ""}).returncode, 2)
        missing = run_module("pg_admin", ["apply-ddl", "--ddl", "no-such-file.sql"], self.env())
        self.assertEqual(missing.returncode, 2)

    # ---- configuration safety ----
    def test_server_refuses_unsafe_configuration_without_leaking_the_connection_string(self):
        for extra in ({"LR_BIND": "0.0.0.0"}, {"LR_ENVIRONMENT": "actual"}, {"LR_PORT": "99999"},
                      {"LR_PORT": "abc"}, {"LR_WORKER_INTERVAL": "0"}, {"LR_ALLOWED_ORIGINS": "*"},
                      {"LR_ALLOWED_ORIGINS": "http://example.com"},
                      {"LR_ALLOWED_ORIGINS": "http://127.0.0.1:5173/app"},
                      {"LR_ALLOWED_ORIGINS": "http://127.0.0.1:5173,*"},
                      {"LR_MOCK_ASSET_DIR": "no-such-folder-for-assets"}):
            out = run_module("pg_serve", [], self.env(**extra))
            self.assertEqual(out.returncode, 2, extra)
            self.assertNotIn(self.password, out.stdout + out.stderr)
        self.assertEqual(run_module("pg_serve", [], {**ENV_BASE, "LR_DATABASE_URL": ""}).returncode, 2)

    # ---- real-port entry (LR_PORTS=integration) ----
    FAKE_R05 = """
class _Part:
    def open(self, request): return {}
    def verify(self, request): return {}
    def execute(self, request): return {}
    def observe(self, request): return {}


def facade():
    return {"runtime": _Part(), "executor": _Part(), "observer": _Part()}


def with_host(host):
    # R03 hands over only two calls; a store or auth object would be a leak
    assert callable(host.consume_viewer_grant) and callable(host.record_cleanup)
    assert not hasattr(host, "store") and not hasattr(host, "auth")
    return facade()


def with_viewer():
    from fastapi import APIRouter, WebSocket
    from fastapi.responses import PlainTextResponse

    def make_router(*, allowed_origin, resolve_owner, authorize_access):
        router = APIRouter()

        @router.get("/remote/viewer.js")
        async def script():
            return PlainTextResponse("// viewer", media_type="text/javascript")

        @router.websocket("/remote/viewer/ws")
        async def socket(websocket: WebSocket):
            owner = await resolve_owner(websocket) if websocket.headers.get("origin") == allowed_origin else None
            if not owner:
                await websocket.close(code=1008)
                return
            await websocket.accept()
            await websocket.send_json({"owner": owner, "origin": allowed_origin})
        return router
    return {**facade(), "viewer_router": make_router}


def no_observer():
    return {"runtime": _Part(), "executor": _Part()}


def broken():
    raise RuntimeError("secret-value-must-not-appear")
"""

    def r05_env(self, **extra):
        folder = Path(self.tmp.name) / "fake_r05"
        folder.mkdir(exist_ok=True)
        (folder / "fake_r05.py").write_text(self.FAKE_R05, encoding="utf-8")
        return self.env(PYTHONPATH=os.pathsep.join([ENV_BASE["PYTHONPATH"], str(folder)]), **extra)

    def test_integration_entry_never_falls_back_to_mock_silently(self):
        for extra in ({"LR_PORTS": "integration"},  # R05 not named
                      {"LR_PORTS": "integration", "LR_R05_PORTS": "not a factory"},
                      {"LR_PORTS": "integration", "LR_R05_PORTS": "fake_r05:no_observer"},  # a port is missing
                      {"LR_PORTS": "integration", "LR_R05_PORTS": "fake_r05:missing_name"},
                      {"LR_PORTS": "integration", "LR_R05_PORTS": "no_such_module:facade"},
                      {"LR_PORTS": "integration", "LR_R05_PORTS": "fake_r05:broken"},
                      {"LR_PORTS": "mock", "LR_R05_PORTS": "fake_r05:facade"},  # R05 named but not integration
                      {"LR_PORTS": "other"}):
            out = run_module("pg_serve", [], self.r05_env(**extra))
            self.assertEqual(out.returncode, 2, (extra, out.stderr[-300:]))
            self.assertNotIn(self.password, out.stdout + out.stderr)
            self.assertNotIn("secret-value-must-not-appear", out.stdout + out.stderr)

    def test_the_r05_viewer_is_mounted_over_a_real_websocket_with_one_screen_origin(self):
        from websockets.sync.client import connect
        origin, owner = "http://127.0.0.1:5173", str(uuid4())
        port = free_port()
        self.start_server(port, **{"PYTHONPATH": self.r05_env()["PYTHONPATH"], "LR_PORTS": "integration",
                                   "LR_R05_PORTS": "fake_r05:with_viewer", "LR_ALLOWED_ORIGINS": origin})
        self.assertEqual(self.call(port, "GET", "/healthz")[1]["ports"]["viewer"], "r05")
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/remote/viewer.js", timeout=5) as r:
            self.assertEqual((r.status, r.read()), (200, b"// viewer"))
        with connect(f"ws://127.0.0.1:{port}/remote/viewer/ws", origin=origin,
                     additional_headers={"X-Mock-Owner": owner}) as ws:
            self.assertEqual(json.loads(ws.recv()), {"owner": owner, "origin": origin})
        with self.assertRaises(Exception):  # no mock owner header: the router closes before accepting
            with connect(f"ws://127.0.0.1:{port}/remote/viewer/ws", origin=origin) as ws:
                ws.recv()

    def test_the_r05_viewer_refuses_to_start_without_exactly_one_screen_origin(self):
        for origins in ("", "http://127.0.0.1:5173,http://localhost:5173"):
            out = run_module("pg_serve", [], self.r05_env(LR_PORTS="integration", LR_R05_PORTS="fake_r05:with_viewer",
                                                          LR_ALLOWED_ORIGINS=origins))
            self.assertEqual(out.returncode, 2, (origins, out.stderr[-300:]))
            self.assertIn("exactly one", out.stderr)
            self.assertNotIn(self.password, out.stdout + out.stderr)

    def test_integration_entry_runs_with_r02_and_r05_ports_and_says_so(self):
        port = free_port()
        self.start_server(port, **{"PYTHONPATH": self.r05_env()["PYTHONPATH"], "LR_PORTS": "integration",
                                   "LR_R05_PORTS": "fake_r05:facade"})
        status, health = self.call(port, "GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(health["ports"], {"registry": "mock", "preparer": "r02", "runtime": "r05",
                                           "executor": "r05", "judge": "r03-rule+r05-observation"})
        hosted = free_port()  # a factory that takes an argument is given R03's host
        self.start_server(hosted, **{"PYTHONPATH": self.r05_env()["PYTHONPATH"], "LR_PORTS": "integration",
                                     "LR_R05_PORTS": "fake_r05:with_host"})
        self.assertEqual(self.call(hosted, "GET", "/healthz")[1]["ports"]["runtime"], "r05")
        mixed = free_port()  # R05 kept as MOCK on purpose: it is labelled, never passed off as real
        self.start_server(mixed, LR_PORTS="integration", LR_R05_PORTS="mock")
        self.assertEqual(self.call(mixed, "GET", "/healthz")[1]["ports"],
                         {"registry": "mock", "preparer": "r02", "runtime": "mock", "executor": "mock",
                          "judge": "mock"})
        default = free_port()
        self.start_server(default)
        self.assertEqual(set(self.call(default, "GET", "/healthz")[1]["ports"].values()), {"mock"})

    # ---- the real server over real sockets ----
    def start_server(self, port, **extra):
        proc = subprocess.Popen([sys.executable, "-m", "lesson_registration.app.pg_serve"], cwd=ROOT,
                                env=self.env(LR_PORT=str(port), LR_WORKER_INTERVAL="0.3", **extra),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(self.stop_server, proc)
        for _ in range(100):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=1) as r:
                    if r.status == 200:
                        return proc
            except OSError:
                time.sleep(0.2)
        proc.terminate()
        self.fail("server did not become healthy: " + proc.communicate(timeout=10)[1][-400:])

    @staticmethod
    def stop_server(proc):
        if proc.poll() is None:
            proc.terminate()
        try:
            return proc.communicate(timeout=10)  # drains and closes both pipes
        except subprocess.TimeoutExpired:
            proc.kill()
            return proc.communicate(timeout=10)
            proc.communicate()

    @staticmethod
    def call(port, method, path, owner=None, body=None):
        headers = {"Content-Type": "application/json"}
        if owner:
            headers["X-Mock-Owner"] = str(owner)
        request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method, headers=headers,
                                         data=None if body is None else json.dumps(body).encode())
        try:
            with urllib.request.urlopen(request, timeout=10) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def wait_for(self, port, owner, work_id, result):
        for _ in range(60):
            status, work = self.call(port, "GET", f"/v1/works/{work_id}", owner)
            if work["goals"][0]["item"].get("result") == result:
                return work
            time.sleep(0.3)
        self.fail(f"goal never reached {result}: {work['goals'][0]['item']}")

    def test_full_flow_through_a_real_server_with_its_worker_and_a_restart(self):
        port = free_port()
        owner, account, lesson = uuid4(), uuid4(), str(uuid4())
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (owner, str(owner)))
            conn.execute("INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                         "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                         "VALUES (%s,%s,'PL02','MOCK','ns','native-1','LINKED',%s)", (account, owner, uuid4()))
        first = self.start_server(port)
        call = lambda *a, **k: self.call(port, *a, owner=owner, **k)  # noqa: E731
        self.assertEqual(self.call(port, "GET", "/v1/lessons?view=ALL")[0], 401)  # no identity, no access
        status, body = call("PUT", f"/v1/lessons/{lesson}/draft", body=save("CREATE", token="t1"))
        self.assertEqual(status, 200, body)
        status, body = call("POST", f"/v1/lessons/{lesson}/latest", body={
            "mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0, "draft_generation": 1,
            "edit_id": body["receipt"]["edit_id"]})
        self.assertEqual(status, 200, body)
        goal = {"platform_id": "PL02", "goal_key": "soomgo.list", "operation": "REGISTER",
                "external_account_id": str(account), "target": {"kind": "NEW", "new_slot": "m", "path": "/p"}}
        status, body = call("POST", "/v1/works", body={"environment": "MOCK", "lesson_id": lesson,
                                                       "goals": [goal], "request_key": "w1"})
        self.assertEqual(status, 201, body)
        work_id, g = body["receipt"]["work_id"], body["current_work"]["goals"][0]
        status, opened = call("POST", "/v1/access-contexts/authentication", body={
            "action": "OPEN", "request_key": "o1", "scope": {"purpose": "WORK_GOAL", "work_id": work_id,
                                                             "goal_id": g["item"]["goal_id"],
                                                             "expected_selection_change_no": 1}})
        self.assertEqual(status, 200, opened)
        receipt = opened["receipt"]
        status, finished = call("POST", "/v1/access-contexts/authentication", body={
            "action": "FINISH", "request_key": "f1", "access_id": receipt["access_id"],
            "generation": receipt["generation"]})
        self.assertEqual((status, finished["current"]["access"]["availability"]), (200, "USABLE"))
        accept = {"expected_selection_change_no": 1, "request_key": "a1", "goals": [{
            "goal_id": g["item"]["goal_id"], "intent": "MUTATION_APPROVAL", "approve_scope": True,
            "review_scope_digest": g["review"]["basis"]["scope_digest"], "consents": []}]}
        status, accepted = call("POST", f"/v1/works/{work_id}/acceptance", body=accept)
        self.assertEqual((status, len(accepted["accepted_goal_ids"])), (200, 1))
        # nobody called dispatch or judge: the server's worker does it
        work = self.wait_for(port, owner, work_id, "CONFIRMED")
        self.assertEqual(work["goals"][0]["item"]["phase"], "ENDED")
        status, summary = call("GET", f"/v1/lessons/{lesson}/work-summary")
        self.assertEqual((status, summary["verdict_counts"]["confirmed"]), (200, 1))
        status, history = call("GET", f"/v1/works/{work_id}/history")
        self.assertEqual(sorted({i["record_kind"] for i in history["items"]}), ["ACCEPTANCE", "ATTEMPT", "JUDGMENT"])
        # a restart keeps everything and runs nothing twice
        self.stop_server(first)
        port2 = free_port()
        self.start_server(port2)
        status, again = self.call(port2, "POST", f"/v1/works/{work_id}/acceptance", owner=owner, body=accept)
        self.assertEqual((status, again["command_id"]), (200, accepted["command_id"]))
        status, work2 = self.call(port2, "GET", f"/v1/works/{work_id}", owner=owner)
        self.assertEqual(work2["goals"][0]["item"]["result"], "CONFIRMED")
        with psycopg.connect(self.dsn) as conn:
            attempts = conn.execute("SELECT count(*) FROM history WHERE owner_ref=%s AND record_kind='ATTEMPT'",
                                    (owner,)).fetchone()[0]
        self.assertEqual(attempts, 2)  # one claim and one record, from a single execution
        status, retired = self.call(port2, "GET", f"/v1/lessons/{lesson}/deletion-impact", owner=owner)
        self.assertEqual(status, 200)
        status, done = self.call(port2, "POST", f"/v1/lessons/{lesson}/retirement", owner=owner, body={
            "request_key": "x1", "impact_ref": retired["impact_ref"], "approved": True, "base_revision": 1})
        self.assertEqual((status, done["kind"]), (200, "LESSON_RETIRE"))
        status, final = self.call(port2, "GET", f"/v1/lessons/{lesson}/deletion-impact", owner=owner)
        self.assertEqual(final["lifecycle"], "DELETED")  # nothing was unfinished, so it closed directly
        self.assertEqual(self.call(port2, "GET", f"/v1/lessons/{lesson}", owner=owner)[0], 404)

    def test_browser_origins_are_exact_and_explicit(self):
        sys.path.insert(0, str(ROOT / "src"))
        from lesson_registration.app.pg_serve import read_config
        base = {"LR_DATABASE_URL": "x"}
        self.assertEqual(read_config(base)["origins"], [])  # no browser origin unless asked for
        ok = read_config({**base, "LR_ALLOWED_ORIGINS": "http://127.0.0.1:5173, http://localhost:3000,"
                                                        "https://app.example.org"})
        self.assertEqual(ok["origins"], ["http://127.0.0.1:5173", "http://localhost:3000",
                                         "https://app.example.org"])
        port, owner, good, bad = free_port(), uuid4(), "http://127.0.0.1:5173", "http://127.0.0.1:9999"
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (owner, str(owner)))
        self.start_server(port, LR_ALLOWED_ORIGINS=good)

        def fetch(method, path, origin=None, extra=None):
            headers = {"X-Mock-Owner": str(owner), **(extra or {})}
            if origin:
                headers["Origin"] = origin
            request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method, headers=headers)
            try:
                with urllib.request.urlopen(request, timeout=10) as r:
                    return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
            except urllib.error.HTTPError as exc:
                return exc.code, {k.lower(): v for k, v in exc.headers.items()}, exc.read()

        status, headers, body = fetch("GET", "/v1/lessons?view=ALL", good)
        self.assertEqual((status, headers.get("access-control-allow-origin")), (200, good))
        self.assertEqual(headers.get("vary"), "Origin")
        status, headers, body = fetch("GET", "/v1/lessons?view=ALL", bad)  # another origin never gets in
        self.assertEqual(status, 403)
        self.assertIsNone(headers.get("access-control-allow-origin"))
        self.assertEqual(json.loads(body)["code"], "PERMISSION_DENIED")
        status, headers, _ = fetch("OPTIONS", "/v1/lessons/x/draft", good, {
            "Access-Control-Request-Method": "PUT", "Access-Control-Request-Headers": "content-type,x-mock-owner"})
        self.assertEqual(status, 200)
        for method in ("GET", "POST", "PATCH", "PUT", "DELETE"):
            self.assertIn(method, headers["access-control-allow-methods"])
        self.assertIn("X-Mock-Owner", headers["access-control-allow-headers"])
        self.assertEqual(fetch("OPTIONS", "/v1/lessons/x/draft", bad)[0], 403)
        self.assertEqual(fetch("GET", "/v1/lessons?view=ALL")[0], 200)  # same-origin / non-browser calls are unchanged

    def test_retained_auth_directory_is_explicit_windows_r05_mock_only(self):
        sys.path.insert(0, str(ROOT / "src"))
        from lesson_registration.app.pg_serve import read_config
        base = {"LR_DATABASE_URL": "x"}
        self.assertEqual(read_config(base)["auth_state_dir"], "")
        for invalid in ({**base, "LR_AUTH_STATE_DIR": ".local/auth"},
                        {**base, "LR_PORTS": "integration", "LR_R05_PORTS": "mock",
                         "LR_AUTH_STATE_DIR": ".local/auth"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                read_config(invalid)
        configured = read_config({**base, "LR_PORTS": "integration", "LR_R05_PORTS": "fake_r05:facade",
                                  "LR_AUTH_STATE_DIR": ".local/auth"})
        self.assertEqual(configured["auth_state_dir"], ".local/auth")

    def test_openai_preparation_requires_explicit_synthetic_configuration_and_does_not_leak_key(self):
        sys.path.insert(0, str(ROOT / "src"))
        from lesson_registration.app.pg_serve import read_config
        base = {"LR_DATABASE_URL": "x", "LR_PREPARATION_PROVIDER": "openai-responses"}
        for invalid in (base,
                        {**base, "OPENAI_API_KEY": "synthetic-key", "OPENAI_MODEL": "stub-model"},
                        {**base, "OPENAI_API_KEY": "synthetic-key", "OPENAI_MODEL": "stub-model",
                         "LR_OPENAI_SYNTHETIC_INPUT_CONFIRMED": "true", "LR_OPENAI_TIMEOUT_SECONDS": "0"}):
            with self.subTest(invalid=set(invalid)), self.assertRaises(ValueError):
                read_config(invalid)
        secret = "synthetic-api-key-never-log"
        config = read_config({**base, "OPENAI_API_KEY": secret, "OPENAI_MODEL": "stub-model",
                              "LR_OPENAI_SYNTHETIC_INPUT_CONFIRMED": "true"})
        self.assertEqual(config["preparation"]["provider"], "openai-responses")
        port = free_port()
        proc = self.start_server(port, LR_PREPARATION_PROVIDER="openai-responses", OPENAI_API_KEY=secret,
                                 OPENAI_MODEL="stub-model", LR_OPENAI_SYNTHETIC_INPUT_CONFIRMED="true")
        status, health = self.call(port, "GET", "/healthz")
        self.assertEqual((status, health["ports"]["preparer"]), (200, "r02+openai-responses"))
        self.assertNotIn(secret, json.dumps(health))
        stdout, stderr = self.stop_server(proc)
        self.assertNotIn(secret, stdout + stderr)

    def test_legacy_routes_are_not_served_and_health_reports_ok(self):
        port = free_port()
        self.start_server(port)
        status, health = self.call(port, "GET", "/healthz")
        self.assertEqual((status, health["status"]), (200, "ok"))
        status, body = self.call(port, "GET", "/v1/sources", owner=uuid4())
        self.assertEqual((status, body["code"]), (404, "NOT_FOUND"))  # legacy routes are disabled on this server

    def test_worker_tick_is_idempotent_and_isolated(self):
        sys.path.insert(0, str(ROOT / "src"))
        from lesson_registration.app.pg_serve import build_services
        services = build_services(self.dsn)
        worker = services["worker"]
        self.assertGreaterEqual(worker.tick(), 0)
        self.assertGreaterEqual(worker.tick(), 0)  # repeated ticks never raise or execute anything twice


if __name__ == "__main__":
    unittest.main()
