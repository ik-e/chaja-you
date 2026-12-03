"""Stage 9 integration: one server, every R03 route, full user flow, concurrency and fault cases on PostgreSQL.

R02 (preparation), R05 (runtime, executor) and the result evaluator are MOCK ports until their real modules
exist; R04 screens are not exercised here. Needs: --group app, psycopg[binary]==3.2.10, jsonschema.
"""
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
from test_lessons import content, save  # noqa: E402
from test_accept import Registry, Preparer, goal, approve  # noqa: E402
from test_exec import Executor  # noqa: E402
from test_result import Evaluator, fact  # noqa: E402
from lesson_registration.app.http import create_app  # noqa: E402
from lesson_registration.app.store.pg_auth import PgAuth  # noqa: E402
from lesson_registration.app.store.pg_exec import PgExecution  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult  # noqa: E402
from lesson_registration.app.store.pg_retire import PgRetire  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402
from lesson_registration.app.store.postgres import PostgresStore  # noqa: E402

import jsonschema  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


class MappedRuntime:
    """R05 MOCK: the verified native account is whatever the test registered for the platform."""

    def __init__(self):
        self.keys, self.permission, self.calls = {}, "GRANTED", []

    def open(self, request):
        self.calls.append("open")
        return {}

    def verify(self, request):
        self.calls.append("verify")
        return {"outcome": "VERIFIED", "native_account_key": self.keys[request["platform_id"]],
                "identity_evidence_id": str(uuid4()), "account_hint": "te***", "session_usage": "USABLE",
                "permission": self.permission}


def build(store, runtime, executor, evaluator):
    lessons, auth = PgLessons(store), PgAuth(store, runtime)
    works = PgWorks(store, Registry(), Preparer())
    result, retire = PgResult(store, evaluator), PgRetire(store, auth)
    execution = PgExecution(store, auth, executor)
    app = create_app(StubCoordinator(), dev_owner_header=True, lessons_v03=lessons, works_v03=works,
                     auth_v03=auth, result_v03=result, retire_v03=retire)
    return {"lessons": lessons, "auth": auth, "works": works, "result": result, "retire": retire,
            "exec": execution, "app": app}


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
        cls.runtime, cls.executor, cls.evaluator = MappedRuntime(), Executor(), Evaluator()
        cls.s = build(cls.store, cls.runtime, cls.executor, cls.evaluator)
        cls.client = TestClient(cls.s["app"], base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)

    def check(self, name, value):
        jsonschema.validate(value, {"$ref": f"#/$defs/{name}", "$defs": self.exchange["$defs"]})

    def new_user(self):
        owner = uuid4()
        accounts = {}
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (owner, str(owner)))
            for platform in ("PL01", "PL02"):
                account = uuid4()
                accounts[platform] = str(account)
                conn.execute(
                    "INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                    "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                    "VALUES (%s,%s,%s,'MOCK','ns',%s,'LINKED',%s)",
                    (account, owner, platform, f"{platform}-{account}", uuid4()))
        return owner, accounts

    def auth_goal(self, c, headers, work_id, goal_view, no):
        r = c.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "OPEN", "request_key": f"o-{goal_view['item']['goal_id']}", "scope": {
                "purpose": "WORK_GOAL", "work_id": work_id, "goal_id": goal_view["item"]["goal_id"],
                "expected_selection_change_no": no}})
        assert r.status_code == 200, r.text
        receipt = r.json()["receipt"]
        r = c.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "FINISH", "request_key": f"f-{goal_view['item']['goal_id']}",
            "access_id": receipt["access_id"], "generation": receipt["generation"]})
        assert r.status_code == 200, r.text
        return r.json()

    # ---- the whole user flow over HTTP ----
    def test_full_user_flow_over_http(self):
        owner, accounts = self.new_user()
        self.runtime.keys = {p: f"{p}-{a}" for p, a in accounts.items()}
        self.evaluator.reset()
        self.executor.calls.clear()
        c, h, lesson = self.client, {"X-Mock-Owner": str(owner)}, str(uuid4())
        # 1. the instructor enters a lesson: autosave, explicit save, confirm the latest copy
        r = c.put(f"/v1/lessons/{lesson}/draft", headers=h, json=save("CREATE", token="t1", price=200000))
        self.assertEqual(r.status_code, 200, r.text)
        self.check("DraftSaveResult", r.json())
        edit = r.json()["receipt"]["edit_id"]
        r = c.put(f"/v1/lessons/{lesson}/draft", headers=h, json=save(gen=1, edit=edit, token="t2", price=210000))
        self.assertEqual(r.json()["receipt"]["draft_generation"], 2)
        r = c.post(f"/v1/lessons/{lesson}/latest", headers=h, json={
            "mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0, "draft_generation": 2, "edit_id": edit})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("LatestCommitResult", r.json())
        detail = c.get(f"/v1/lessons/{lesson}?include_latest=true", headers=h).json()
        self.check("LessonDetail", detail)
        self.assertEqual(detail["latest"]["revision"], 1)
        self.assertEqual(len(c.get("/v1/lessons?view=LATEST", headers=h).json()["items"]), 1)
        # 2. choose platforms: one information-free goal (PL02) and one that needs the latest copy (PL01)
        goals = [{**goal("soomgo.list", "PL02"), "external_account_id": accounts["PL02"]},
                 {**goal("kmong.product", "PL01"), "external_account_id": accounts["PL01"]}]
        r = c.post("/v1/works", headers=h, json={"environment": "MOCK", "lesson_id": lesson, "goals": goals,
                                                 "request_key": "w1"})
        self.assertEqual(r.status_code, 201, r.text)
        work_id = r.json()["receipt"]["work_id"]
        by_key = {g["intent"]["goal_key"]: g for g in r.json()["current_work"]["goals"]}
        info_goal = by_key["kmong.product"]
        self.assertEqual(info_goal["issues"][0]["code"], "FIELD_REQUIRED")  # field-level error, input kept
        # 3. fill the missing field; the preparer is told the earlier state is still there
        r = c.patch(f"/v1/works/{work_id}", headers=h, json={
            "expected_selection_change_no": 1, "request_key": "e1", "edits": [
                {"action": "CHANGE", "goal_id": info_goal["item"]["goal_id"], "prep_token": info_goal["prep_token"],
                 "answers": {"platform.category": {"presence": "VALUE", "value": "music"}}}]})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("WorkCommandView", r.json()["receipt"] and {"receipt": r.json()["receipt"],
                                                              "projection_unavailable": "CURRENT_WORK_UNAVAILABLE"})
        by_key = {g["intent"]["goal_key"]: g for g in r.json()["current_work"]["goals"]}
        # 4. authenticate each goal's account (viewer grant once), then approve and accept both
        for g in by_key.values():
            done = self.auth_goal(c, h, work_id, g, 2)
            self.assertEqual(done["current"]["access"]["availability"], "USABLE")
        plain, info = by_key["soomgo.list"], by_key["kmong.product"]
        basis = info["review"]["basis"]
        accept_body = {"expected_selection_change_no": 2, "request_key": "a1", "goals": [
            approve(plain), approve(info, approve_information=True, review_info_digest=basis["info_digest"],
                                    prep_token=basis["prep_token"])]}
        r = c.post(f"/v1/works/{work_id}/acceptance", headers=h, json=accept_body)
        self.assertEqual(r.status_code, 200, r.text)
        self.check("AcceptanceResult", r.json())
        self.assertEqual(len(r.json()["accepted_goal_ids"]), 2)
        # 5. the response is lost and the client repeats: same receipt, no second acceptance
        again = c.post(f"/v1/works/{work_id}/acceptance", headers=h, json=accept_body)
        self.assertEqual(again.json()["command_id"], r.json()["command_id"])
        # 6. internal worker runs the accepted goals; one succeeds, one is judged unknown
        out = self.s["exec"].dispatch(owner, work_id)
        self.assertEqual(sorted(o["status"] for o in out), ["EXECUTED", "EXECUTED"])
        self.assertEqual(len(self.executor.calls), 2)
        self.assertEqual(self.s["exec"].dispatch(owner, work_id), [])
        self.evaluator.verdicts = None
        real = self.evaluator.evaluate

        def evaluate(request):
            plain_goal = request["intent"]["goal_key"] == "soomgo.list"
            self.evaluator.verdicts = ["CONFIRMED" if plain_goal else "UNKNOWN"]
            return real(request)

        self.evaluator.evaluate = evaluate
        self.addCleanup(lambda: self.evaluator.__dict__.pop("evaluate", None))
        self.s["result"].judge(owner, work_id)
        summary = c.get(f"/v1/lessons/{lesson}/work-summary", headers=h).json()
        self.check("GoalSummary", summary)
        self.assertEqual((summary["verdict_counts"]["confirmed"], summary["verdict_counts"]["unknown"],
                          summary["all_accepted_terminal"]), (1, 1, True))
        history = c.get(f"/v1/works/{work_id}/history", headers=h).json()
        self.check("HistoryView", history)
        self.assertGreaterEqual(len(history["items"]), 6)
        # 7. the unknown goal is never re-run; a later independent finding settles it (UNKNOWN-only rejudgment)
        self.assertEqual(self.s["exec"].dispatch(owner, work_id), [])
        info_id = info["item"]["goal_id"]
        self.evaluator.__dict__.pop("evaluate", None)
        self.evaluator.verdicts = ["CONFIRMED"]
        self.s["result"].rejudge(owner, work_id, info_id)
        summary = c.get(f"/v1/lessons/{lesson}/work-summary", headers=h).json()
        self.assertEqual((summary["verdict_counts"]["confirmed"], summary["verdict_counts"]["unknown"]), (2, 0))
        # 8. retire the lesson: results stay readable, ordinary use stops, nothing is purged
        impact = c.get(f"/v1/lessons/{lesson}/deletion-impact", headers=h).json()
        self.check("LessonDeletionView", impact)
        r = c.post(f"/v1/lessons/{lesson}/retirement", headers=h, json={
            "request_key": "x1", "impact_ref": impact["impact_ref"], "approved": True, "base_revision": 1})
        self.assertEqual(r.status_code, 200, r.text)
        self.check("LessonRetireResult", r.json())
        self.assertEqual(c.get(f"/v1/lessons/{lesson}/deletion-impact", headers=h).json()["lifecycle"], "DELETED")
        self.assertEqual(c.get(f"/v1/lessons/{lesson}", headers=h).status_code, 404)
        self.assertEqual(c.put(f"/v1/lessons/{lesson}/draft", headers=h, json=save(
            gen=2, edit=None, token="late", price=1)).status_code, 404)  # DELETED: not disclosed
        self.assertEqual(c.get(f"/v1/lessons/{lesson}/work-summary", headers=h).status_code, 200)
        # 9. every command can be looked up afterwards, by exact owner, kind and key
        for kind, key in (("LATEST_COMMIT", "c1"), ("DRAFT_SAVE", "t1"), ("WORK_CREATE", "w1"),
                          ("WORK_EDIT", "e1"), ("WORK_ACCEPT", "a1"), ("LESSON_RETIRE", "x1")):
            r = c.get(f"/v1/commands/{kind}", headers=h, params={"request_key": key})
            self.assertEqual(r.status_code, 200, (kind, r.text))
            self.check("CommandResult", r.json())
        # 10. another owner sees none of it
        other, _ = self.new_user()
        oh = {"X-Mock-Owner": str(other)}
        for path in (f"/v1/lessons/{lesson}/work-summary", f"/v1/works/{work_id}", f"/v1/works/{work_id}/history",
                     f"/v1/lessons/{lesson}/deletion-impact", "/v1/commands/WORK_ACCEPT?request_key=a1"):
            self.assertEqual(c.get(path, headers=oh).status_code, 404, path)

    # ---- A15 keys through an HTTP path ----
    def test_special_command_keys_round_trip_exactly(self):
        owner, _ = self.new_user()
        h = {"X-Mock-Owner": str(owner)}
        keys = ["..", ".", "a+b", "100%", "a b", " lead", "trail ", "한글키", "a/b", "q?x=1&y=2", "%2F", "x" * 256]
        ids = {}
        for index, key in enumerate(keys):
            lesson = str(uuid4())
            r = self.client.post(f"/v1/lessons/{lesson}/latest", headers=h, json={
                "mode": "CREATE", "request_key": key, "content": content(index)})
            self.assertEqual(r.status_code, 200, (key, r.text))
            ids[key] = r.json()["command_id"]
        for key, command_id in ids.items():
            r = self.client.get("/v1/commands/LATEST_COMMIT", headers=h, params={"request_key": key})
            self.assertEqual((r.status_code, r.json().get("command_id")), (200, command_id), key)
        # no trimming, case folding or normalisation: a near miss is a different key
        self.assertEqual(self.client.get("/v1/commands/LATEST_COMMIT", headers=h,
                                         params={"request_key": "lead"}).status_code, 404)
        self.assertEqual(self.client.get("/v1/commands/LATEST_COMMIT?request_key=a&request_key=b",
                                         headers=h).status_code, 400)

    # ---- concurrency ----
    def test_parallel_users_run_the_whole_flow_without_crossing(self):
        count = 8
        users = [self.new_user() for _ in range(count)]
        self.runtime.keys = {}
        for _, accounts in users:
            for platform, account in accounts.items():
                self.runtime.keys[platform] = None
        self.evaluator.reset()
        self.executor.calls.clear()
        lock = threading.Lock()

        def flow(index):
            owner, accounts = users[index]
            lesson = str(uuid4())
            s = self.s
            s["lessons"].commit_latest(owner, lesson, {"mode": "CREATE", "request_key": "c1",
                                                       "content": content(index)})
            view, _ = s["works"].create_work(owner, {"environment": "MOCK", "lesson_id": lesson, "request_key": "w1",
                                                     "goals": [{**goal(), "external_account_id": accounts["PL02"]}]})
            work_id, g = view["receipt"]["work_id"], view["current_work"]["goals"][0]
            opened, _ = s["auth"].authenticate(owner, {"action": "OPEN", "request_key": "o1", "scope": {
                "purpose": "WORK_GOAL", "work_id": work_id, "goal_id": g["item"]["goal_id"],
                "expected_selection_change_no": 1}})
            with lock:  # the mock runtime reports the account of whoever finishes
                self.runtime.keys["PL02"] = f"PL02-{accounts['PL02']}"
                s["auth"].authenticate(owner, {"action": "FINISH", "request_key": "f1",
                                               "access_id": opened["receipt"]["access_id"],
                                               "generation": opened["receipt"]["generation"]})
            s["works"].accept_work(owner, work_id, {"expected_selection_change_no": 1, "request_key": "a1",
                                                    "goals": [approve(g)]})
            s["exec"].dispatch(owner, work_id)
            return owner, lesson, work_id

        with concurrent.futures.ThreadPoolExecutor(count) as pool:
            done = list(pool.map(flow, range(count)))
        self.assertEqual(len(self.executor.calls), count)
        self.assertEqual(len({c["attempt_id"] for c in self.executor.calls}), count)
        with self.store.transaction() as conn:
            for owner, lesson, work_id in done:
                rows = conn.execute("SELECT work_id,lesson_id,accepted_at FROM works WHERE owner_id=%s", (owner,)
                                    ).fetchall()
                self.assertEqual([(str(r["work_id"]), str(r["lesson_id"])) for r in rows], [(work_id, lesson)])
                self.assertIsNotNone(rows[0]["accepted_at"])
        for owner, lesson, work_id in done:  # each owner sees exactly its own running goal
            summary = self.s["result"].work_summary(owner, lesson)
            self.assertEqual((summary["accepted_count"], summary["running_count"]), (1, 1))
            with self.assertRaises(AppError):
                self.s["result"].work_summary(done[0][0] if owner != done[0][0] else done[1][0], lesson)

    def test_many_writers_one_lesson_keep_the_generation_counter_consistent(self):
        owner, _ = self.new_user()
        lesson = str(uuid4())
        first = self.s["lessons"].save_draft(owner, lesson, save("CREATE", token="s0"))[0]["receipt"]
        edit = first["edit_id"]
        wins, stale = [], []

        def writer(i):
            try:
                body, _ = self.s["lessons"].save_draft(owner, lesson, save(gen=1, edit=edit, token=f"w{i}",
                                                                           price=1000 + i))
                wins.append(body["receipt"]["draft_generation"])
            except AppError as exc:
                stale.append(exc.code)

        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(writer, range(8)))
        self.assertEqual((len(wins), set(wins)), (1, {2}))  # exactly one writer moves generation 1 -> 2
        self.assertEqual(stale, ["DRAFT_BASIS_CONFLICT"] * 7)
        self.assertEqual(self.s["lessons"].read_draft(owner, lesson)["draft_generation"], 2)

    # ---- fault cases ----
    def test_a_failing_operation_rolls_back_data_and_reservation(self):
        owner, _ = self.new_user()
        lesson = uuid4()

        def boom(conn):
            conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) VALUES (%s,%s,'ACTIVE')", (lesson, owner))
            raise RuntimeError("fault after the data write")

        with self.assertRaises(RuntimeError):
            self.store.execute_command(owner, "LATEST_COMMIT", "k1", {"x": 1}, {"lesson_id": str(lesson)}, boom)
        with self.store.transaction() as conn:
            self.assertEqual(conn.execute("SELECT count(*) AS n FROM lessons WHERE lesson_id=%s", (lesson,)
                                          ).fetchone()["n"], 0)
        with self.assertRaises(AppError) as ctx:  # the reservation went with it: the key is still unused
            self.s["lessons"].command_result(owner, "LATEST_COMMIT", "k1")
        self.assertEqual(ctx.exception.code, "NOT_FOUND")
        body, _ = self.s["lessons"].commit_latest(owner, str(lesson), {"mode": "CREATE", "request_key": "k1",
                                                                       "content": content(1)})
        self.assertEqual(body["latest_change_no"], 1)

    def test_database_outage_is_a_safe_error_not_a_crash(self):
        dead = PostgresStore("host=127.0.0.1 port=1 user=x password=y dbname=postgres connect_timeout=1")
        s = build(dead, MappedRuntime(), Executor(), Evaluator())
        client = TestClient(s["app"], base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        owner = uuid4()
        with client:
            for method, path, body in (("get", "/v1/lessons?view=ALL", None),
                                       ("put", f"/v1/lessons/{uuid4()}/draft", save("CREATE")),
                                       ("post", "/v1/works", {"environment": "MOCK", "request_key": "k",
                                                              "goals": [goal()]})):
                r = getattr(client, method)(path, headers={"X-Mock-Owner": str(owner)},
                                            **({"json": body} if body else {}))
                self.assertEqual((r.status_code, r.json()["code"]), (503, "RUNTIME_ERROR"), path)
                self.check("Problem", r.json())
                self.assertNotIn("password", r.text)

    def test_state_survives_a_new_server_instance(self):
        owner, accounts = self.new_user()
        h = {"X-Mock-Owner": str(owner)}
        lesson = str(uuid4())
        self.client.post(f"/v1/lessons/{lesson}/latest", headers=h, json={
            "mode": "CREATE", "request_key": "c1", "content": content(1)})
        r = self.client.post("/v1/works", headers=h, json={"environment": "MOCK", "lesson_id": lesson,
                                                           "goals": [goal()], "request_key": "w1"})
        work_id = r.json()["receipt"]["work_id"]
        second = build(self.store, MappedRuntime(), Executor(), Evaluator())  # a restart: nothing in memory
        client = TestClient(second["app"], base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
        with client:
            self.assertEqual(client.get(f"/v1/works/{work_id}", headers=h).json()["work_id"], work_id)
            replay = client.post("/v1/works", headers=h, json={"environment": "MOCK", "lesson_id": lesson,
                                                               "goals": [goal()], "request_key": "w1"})
            self.assertEqual((replay.status_code, replay.json()["receipt"]["command_id"]),
                             (200, r.json()["receipt"]["command_id"]))

    # ---- R05 conditions that can already be checked ----
    def _accepted(self, permission="GRANTED"):
        owner, accounts = self.new_user()
        self.runtime.keys = {p: f"{p}-{a}" for p, a in accounts.items()}
        self.runtime.permission = permission
        self.addCleanup(lambda: setattr(self.runtime, "permission", "GRANTED"))
        h = {"X-Mock-Owner": str(owner)}
        lesson = str(uuid4())
        self.s["lessons"].commit_latest(owner, lesson, {"mode": "CREATE", "request_key": "c", "content": content(1)})
        view, _ = self.s["works"].create_work(owner, {"environment": "MOCK", "lesson_id": lesson, "request_key": "w",
                                                      "goals": [{**goal(), "external_account_id": accounts["PL02"]}]})
        work_id, g = view["receipt"]["work_id"], view["current_work"]["goals"][0]
        done = self.auth_goal(self.client, h, work_id, g, 1)
        self.s["works"].accept_work(owner, work_id, {"expected_selection_change_no": 1, "request_key": "a",
                                                     "goals": [approve(g)]})
        return owner, work_id, g, done["receipt"]

    def test_account_matched_but_permission_unverified_holds_without_calling_the_executor(self):
        self.executor.calls.clear()
        owner, work_id, g, receipt = self._accepted(permission="UNVERIFIED")
        view = self.s["auth"].status(owner, receipt["access_id"], receipt["generation"])["current"]
        self.assertEqual((view["access"]["account_check"], view["access"]["permission"],
                          view["access"]["availability"]), ("MATCHED", "UNVERIFIED", "UNVERIFIED"))
        out = self.s["exec"].dispatch(owner, work_id)
        self.assertEqual((out[0]["status"], out[0]["reason"]), ("HELD", "PERMISSION_DENIED"))
        self.assertEqual(self.executor.calls, [])
        self.assertEqual(self.s["works"].get_work(owner, work_id)["goals"][0]["item"]["phase"], "ACCEPTED")

    def test_blocked_access_stays_blocked_while_cleanup_is_pending(self):
        self.executor.calls.clear()
        owner, work_id, g, receipt = self._accepted()
        self.s["retire"].revoke(owner, receipt["access_id"], {"generation": receipt["generation"],
                                                              "request_key": "v1"})
        for _ in range(2):  # cleanup is still PENDING; repeated attempts never reopen the access
            self.assertEqual(self.s["exec"].dispatch(owner, work_id)[0]["reason"], "AUTH_REQUIRED")
        view = self.s["auth"].status(owner, receipt["access_id"], receipt["generation"])["current"]
        self.assertEqual((view["access"]["cleanup"], view["access"]["access_block"]), ("PENDING", "BLOCKED"))
        self.assertEqual(self.executor.calls, [])
        with self.assertRaises(AppError):  # the old generation cannot be finished or refreshed again
            self.s["auth"].authenticate(owner, {"action": "REFRESH", "request_key": "r9",
                                                "access_id": receipt["access_id"],
                                                "generation": receipt["generation"]})

    def test_revocation_during_an_in_flight_effect_leaves_the_attempt_unknown(self):
        self.executor.calls.clear()
        owner, work_id, g, receipt = self._accepted()
        self.executor.gate = threading.Event()
        self.addCleanup(lambda: setattr(self.executor, "gate", None))
        worker = threading.Thread(target=lambda: self.s["exec"].dispatch(owner, work_id))
        worker.start()
        for _ in range(100):  # wait until the goal is claimed and the executor is running
            if self.executor.calls:
                break
            threading.Event().wait(0.05)
        self.s["retire"].revoke(owner, receipt["access_id"], {"generation": receipt["generation"],
                                                              "request_key": "v1"})
        state = self.s["works"].get_work(owner, work_id)["goals"][0]
        self.assertEqual((state["item"]["phase"], state["effects"][0]["attempt"]), ("EXECUTING", "UNKNOWN"))
        self.executor.gate.set()
        worker.join(10)
        self.evaluator.reset()
        self.evaluator.verdicts = ["UNKNOWN"]  # crossed effect: never forced to NOT_REACHED
        self.s["result"].judge(owner, work_id)
        self.assertEqual(self.s["works"].get_work(owner, work_id)["goals"][0]["item"]["result"], "UNKNOWN")
        with self.assertRaises(AppError):  # not-attempted proof cannot be claimed after the attempt began
            self.evaluator.verdicts = ["NOT_ATTEMPTED"]
            self.s["result"].rejudge(owner, work_id, g["item"]["goal_id"])


if __name__ == "__main__":
    unittest.main()
