"""Auto-healing checks R02 asked to see on R03's real HTTP flow (docs/step4 Auto-Healing, AH-01/03/04), MOCK ports.

  AH-04  the response to an accept is lost and the client sends the same request again (6 times, also 6 at once):
         one acceptance, the approved lesson and prepared values stay as first approved, the mock external effect
         is sent once.
  AH-01  the connection drops while the result is being read and is opened again: only stored results are read;
         the effect count and the judgement count are the same before and after.
  AH-03  the preparation module is unavailable: the edit is refused as a whole (503 MODEL_UNAVAILABLE), what was
         stored before stays exactly as it was, nothing from the failed attempt is mixed in, and the same request
         sent again once the module is back prepares the same input. The typed input is kept by the screen.
Needs: --group app, psycopg[binary]==3.2.10, jsonschema."""
import concurrent.futures
import json
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import test_foundation  # noqa: E402  (module import: its tests are not re-run here)
from test_integration import MappedRuntime, build  # noqa: E402
from test_lessons import save  # noqa: E402
from test_accept import goal, approve, Preparer  # noqa: E402
from test_exec import Executor  # noqa: E402
from test_result import Evaluator  # noqa: E402
from lesson_registration.app.errors import AppError  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402


class FlakyPreparer(Preparer):
    """The preparation module is down for as many calls as ``down`` says, then answers normally."""

    def __init__(self):
        super().__init__()
        self.down = 0

    def prepare(self, request):
        if self.down > 0:
            self.down -= 1
            raise AppError("MODEL_UNAVAILABLE", "정보 준비에 실패했습니다.")
        return super().prepare(request)


class AutoHealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_foundation.FoundationTests.setUpClass.__func__(cls)
        cls.runtime, cls.executor, cls.evaluator = MappedRuntime(), Executor(), Evaluator()
        cls.preparer = FlakyPreparer()
        cls.s = build(cls.store, cls.runtime, cls.executor, cls.evaluator)
        cls.s["works"].preparer = cls.preparer  # the same running server, with a preparation module that can fail
        cls.client = TestClient(cls.s["app"], base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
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
                "VALUES (%s,%s,'PL01','MOCK','ns',%s,'LINKED',%s)", (account, owner, f"PL01-{account}", uuid4()))
        self.runtime.keys = {"PL01": f"PL01-{account}"}
        return owner, str(account), {"X-Mock-Owner": str(owner)}

    def lesson_and_work(self, headers, account):
        c, lesson = self.client, str(uuid4())
        r = c.put(f"/v1/lessons/{lesson}/draft", headers=headers, json=save("CREATE", token="t1", price=200000))
        edit = r.json()["receipt"]["edit_id"]
        c.post(f"/v1/lessons/{lesson}/latest", headers=headers, json={
            "mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0, "draft_generation": 1, "edit_id": edit})
        r = c.post("/v1/works", headers=headers, json={
            "environment": "MOCK", "lesson_id": lesson, "request_key": "w1",
            "goals": [{**goal("kmong.product", "PL01"), "external_account_id": account}]})
        self.assertEqual(r.status_code, 201, r.text)
        return lesson, r.json()["receipt"]["work_id"], r.json()["current_work"]["goals"][0]

    def answer(self, headers, work_id, g, key="e1", no=1):
        return self.client.patch(f"/v1/works/{work_id}", headers=headers, json={
            "expected_selection_change_no": no, "request_key": key, "edits": [{
                "action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
                "answers": {"platform.category": {"presence": "VALUE", "value": "music"}}}]})

    def login(self, headers, work_id, g, no):
        c = self.client
        r = c.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "OPEN", "request_key": "o1", "scope": {"purpose": "WORK_GOAL", "work_id": work_id,
                                                              "goal_id": g["item"]["goal_id"],
                                                              "expected_selection_change_no": no}})
        receipt = r.json()["receipt"]
        c.post("/v1/access-contexts/authentication", headers=headers, json={
            "action": "FINISH", "request_key": "f1", "access_id": receipt["access_id"],
            "generation": receipt["generation"]})

    def ready_work(self):
        owner, account, headers = self.user()
        lesson, work_id, g = self.lesson_and_work(headers, account)
        r = self.answer(headers, work_id, g)
        g = r.json()["current_work"]["goals"][0]
        self.login(headers, work_id, g, 2)
        view = self.client.get(f"/v1/works/{work_id}", headers=headers).json()
        g = view["goals"][0]
        basis = g["review"]["basis"]
        body = {"expected_selection_change_no": 2, "request_key": "a1", "goals": [
            approve(g, approve_information=True, review_info_digest=basis["info_digest"],
                    prep_token=basis["prep_token"])]}
        return owner, headers, lesson, work_id, body

    def frozen(self, work_id):
        with self.store.transaction() as conn:
            return conn.execute("SELECT accepted_inputs FROM works WHERE work_id=%s", (work_id,)).fetchone()[
                "accepted_inputs"]

    # ---- AH-04 ----
    def test_ah04_lost_accept_response_and_repeats_send_the_effect_once(self):
        owner, headers, lesson, work_id, body = self.ready_work()
        self.executor.calls.clear()
        first = self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=body)
        self.assertEqual(first.status_code, 200, first.text)
        stored = self.frozen(work_id)  # what was approved, read back after the "lost" response
        self.assertTrue(stored)
        replies = [self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=body) for _ in range(5)]
        self.assertEqual({r.status_code for r in replies}, {200})
        self.assertEqual({r.json()["command_id"] for r in replies}, {first.json()["command_id"]})
        self.assertEqual(self.frozen(work_id), stored)  # the approved lesson and values did not move
        with self.store.transaction() as conn:
            accepted = conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s AND command_kind="
                                    "'WORK_ACCEPT'", (owner,)).fetchone()["n"]
        self.assertEqual(accepted, 1)  # one acceptance record for six requests
        for _ in range(3):
            self.s["exec"].dispatch(owner, work_id)
        self.assertEqual(len(self.executor.calls), 1)  # the mock external effect was sent once

    def test_ah04_six_requests_at_once_send_the_effect_once(self):
        owner, headers, lesson, work_id, body = self.ready_work()
        self.executor.calls.clear()

        def post(_):
            return self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=body)
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            replies = list(pool.map(post, range(6)))
        self.assertTrue(all(r.status_code in (200, 202) for r in replies), [r.status_code for r in replies])
        done = [r.json() for r in replies if r.status_code == 200]
        self.assertEqual(len({d["command_id"] for d in done}), 1)
        with self.store.transaction() as conn:
            accepted = conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s AND command_kind="
                                    "'WORK_ACCEPT'", (owner,)).fetchone()["n"]
        self.assertEqual(accepted, 1)
        for _ in range(3):
            self.s["exec"].dispatch(owner, work_id)
        self.assertEqual(len(self.executor.calls), 1)

    # ---- AH-01 ----
    def test_ah01_rereading_the_result_changes_nothing(self):
        owner, headers, lesson, work_id, body = self.ready_work()
        self.client.post(f"/v1/works/{work_id}/acceptance", headers=headers, json=body)
        self.s["exec"].dispatch(owner, work_id)
        self.evaluator.reset()
        self.s["result"].judge(owner, work_id)
        effects, judged, opened = len(self.executor.calls), len(self.evaluator.calls), len(self.runtime.calls)
        paths = [f"/v1/lessons/{lesson}/work-summary", f"/v1/works/{work_id}/history", f"/v1/works/{work_id}"]
        before = {p: self.client.get(p, headers=headers).json() for p in paths}
        for _ in range(5):  # the connection drops and is opened again, over and over
            for p in paths:
                self.assertEqual(self.client.get(p, headers=headers).status_code, 200)
        after = {p: self.client.get(p, headers=headers).json() for p in paths}
        self.assertEqual(after[paths[0]], before[paths[0]])
        self.assertEqual(after[paths[1]], before[paths[1]])
        self.assertEqual((len(self.executor.calls), len(self.evaluator.calls), len(self.runtime.calls)),
                         (effects, judged, opened))  # nothing was sent, judged or logged in again
        self.assertEqual(self.s["exec"].dispatch(owner, work_id), [])

    # ---- AH-03 ----
    def stored_work(self, work_id):
        with self.store.transaction() as conn:
            return conn.execute("SELECT selection, selection_change_no FROM works WHERE work_id=%s",
                                (work_id,)).fetchone()

    def test_ah03_preparation_down_refuses_the_edit_whole_and_the_same_request_works_later(self):
        owner, account, headers = self.user()
        lesson, work_id, g = self.lesson_and_work(headers, account)
        before = self.stored_work(work_id)
        self.preparer.down = 1
        bad = self.answer(headers, work_id, g)
        self.assertEqual((bad.status_code, bad.json()["code"]), (503, "MODEL_UNAVAILABLE"))  # shown, not hidden
        self.assertNotIn("Traceback", bad.text)
        after = self.stored_work(work_id)
        self.assertEqual(after, before)  # nothing from the failed attempt was stored or moved forward
        self.assertEqual(after["selection"]["goals"][0]["prep"]["answers"], {})
        view = self.client.get(f"/v1/works/{work_id}", headers=headers).json()
        self.assertFalse(view["goals"][0]["review"]["ready"])  # nothing is approvable on a failed preparation
        again = self.answer(headers, work_id, g)  # the screen sends the same input with the same key
        self.assertEqual(again.status_code, 200, again.text)
        done = self.stored_work(work_id)
        self.assertEqual(done["selection"]["goals"][0]["prep"]["answers"]["platform.category"]["value"], "music")
        self.assertTrue(again.json()["current_work"]["goals"][0]["review"]["ready"])


if __name__ == "__main__":
    unittest.main()
