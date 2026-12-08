"""What R03 does for R05 through ``host``: approved image bytes, stored observation evidence, and strict proofs.
Every check is bound to one exact attempt; failures look the same and change nothing. MOCK only, synthetic files.
Needs: --group app, psycopg[binary]==3.2.10."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import test_foundation  # noqa: E402  (module import: its tests are not re-run here)
from test_http import EXCHANGE  # noqa: E402
from test_exec import NATIVE, Runtime, Executor  # noqa: E402
from test_lessons import content  # noqa: E402
from test_accept import Registry, Preparer, goal, approve  # noqa: E402
from lesson_registration.app.errors import AppError  # noqa: E402
from lesson_registration.app.pg_integration import PortHost  # noqa: E402
from lesson_registration.app.store.pg_auth import PgAuth  # noqa: E402
from lesson_registration.app.store.pg_exec import PgExecution  # noqa: E402
from lesson_registration.app.store.pg_host import MockAssetSource, PgHost  # noqa: E402
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402
from lesson_registration.app.store.pg_result import PgResult  # noqa: E402
from lesson_registration.app.store.pg_works import PgWorks  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402
import jsonschema  # noqa: E402

IMAGE = b"\x89PNG synthetic image bytes " + bytes(range(60))
DIGEST = hashlib.sha256(IMAGE).hexdigest()


class Proposer:
    """A judge that proposes CONFIRMED with whatever proof refs the test hands it."""

    def __init__(self):
        self.proofs = []

    def evaluate(self, request):
        effects = request["state"]["effects"]
        return {"verdict": "CONFIRMED", "effects": [
            {"effect_id": e["effect_id"], "verdict": "CONFIRMED", "proof_refs": list(self.proofs)} for e in effects]}


class HostServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_foundation.FoundationTests.setUpClass.__func__(cls)
        cls.exchange = json.loads(subprocess.check_output(
            ["git", "show", f"{test_foundation.DESIGN}:{EXCHANGE}"], cwd=test_foundation.ROOT))
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        (Path(cls.folder.name) / "synthetic-image").write_bytes(IMAGE)
        cls.runtime, cls.executor = Runtime(), Executor()
        cls.lessons = PgLessons(cls.store)
        cls.works = PgWorks(cls.store, Registry(), Preparer())
        cls.auth = PgAuth(cls.store, cls.runtime)
        cls.exec = PgExecution(cls.store, cls.auth, cls.executor)
        cls.host = PgHost(cls.store, cls.auth, MockAssetSource(cls.folder.name))

    def setUp(self):
        self.owner, self.account, self.n = uuid4(), uuid4(), 0
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                         (self.owner, str(self.owner)))
            conn.execute(
                "INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                "VALUES (%s,%s,'PL02','MOCK','ns',%s,'LINKED',%s)",
                (self.account, self.owner, NATIVE + str(self.account), uuid4()))
        self.runtime.result["native_account_key"] = NATIVE + str(self.account)
        lesson = str(uuid4())
        self.lessons.commit_latest(self.owner, lesson, {"mode": "CREATE", "request_key": "l1", "content": content(1)})
        view, _ = self.works.create_work(self.owner, {
            "environment": "MOCK", "lesson_id": lesson, "request_key": self.key(),
            "goals": [{**goal(), "external_account_id": str(self.account)}]})
        self.work_id, g = view["receipt"]["work_id"], view["current_work"]["goals"][0]
        self.goal_id = g["item"]["goal_id"]
        body, _ = self.auth.authenticate(self.owner, {"action": "OPEN", "request_key": self.key(), "scope": {
            "purpose": "WORK_GOAL", "work_id": self.work_id, "goal_id": self.goal_id,
            "expected_selection_change_no": 1}})
        self.access = body["receipt"]
        self.auth.authenticate(self.owner, {"action": "FINISH", "request_key": self.key(),
                                            "access_id": self.access["access_id"],
                                            "generation": self.access["generation"]})
        self.works.accept_work(self.owner, self.work_id, {
            "expected_selection_change_no": 1, "goals": [approve(g)], "request_key": self.key()})
        with self.store.transaction() as conn:  # the approved prepared values that carry the main image reference
            frozen = conn.execute("SELECT accepted_inputs FROM works WHERE work_id=%s", (self.work_id,)).fetchone()[
                "accepted_inputs"]
            frozen[self.goal_id]["prepared_values"] = {"main_images": [{
                "asset_id": "synthetic-image", "digest": DIGEST, "mime": "image/png", "bytes": len(IMAGE),
                "width": 1, "height": 1, "rights_confirmed": True}]}
            conn.execute("UPDATE works SET accepted_inputs=%s WHERE work_id=%s", (Jsonb(frozen), self.work_id))

    def key(self):
        self.n += 1
        return f"k{self.n}"

    def claim(self):
        claimed = self.exec._claim(self.owner, self.work_id, self.goal_id)
        self.assertEqual(claimed["status"], "CLAIMED", claimed)
        return claimed["request"]["attempt_id"]

    def verifying(self):
        attempt = self.claim()
        self.exec._record(self.owner, self.work_id, self.goal_id, attempt, {"attempted": True, "outcome": "RETURNED"})
        return attempt

    def denied(self, fn, *args, code="AUTH_REQUIRED"):
        with self.assertRaises(AppError) as caught:
            fn(*args)
        self.assertEqual(caught.exception.code, code, caught.exception.message)
        return caught.exception

    # ---- approved image bytes ----
    def test_the_approved_image_is_read_for_the_executing_attempt_only(self):
        a, g = self.access["access_id"], self.access["generation"]
        attempt = self.claim()
        self.assertEqual(self.host.read_approved_asset(a, g, attempt, "synthetic-image"), IMAGE)
        self.denied(self.host.read_approved_asset, a, g, attempt, "other-image", code="PERMISSION_DENIED")
        self.denied(self.host.read_approved_asset, a, g, attempt, None, code="PERMISSION_DENIED")
        for args in ((a, g, str(uuid4())), (a, g + 1, attempt), (str(uuid4()), g, attempt), ("x", g, attempt),
                     (a, True, attempt), (a, g, "nope")):
            self.denied(self.host.read_approved_asset, *args, "synthetic-image")  # another attempt, access, form
        self.exec._record(self.owner, self.work_id, self.goal_id, attempt, {"attempted": True, "outcome": "RETURNED"})
        self.denied(self.host.read_approved_asset, a, g, attempt, "synthetic-image")  # no longer being executed

    def test_a_revoked_access_reads_nothing(self):
        attempt = self.claim()
        self.auth.revoke(self.owner, self.access["access_id"])
        self.denied(self.host.read_approved_asset, self.access["access_id"], self.access["generation"], attempt,
                    "synthetic-image")

    def test_content_must_match_the_approved_digest_and_size(self):
        attempt = self.claim()
        a, g = self.access["access_id"], self.access["generation"]
        (Path(self.folder.name) / "synthetic-image").write_bytes(IMAGE + b"!")
        self.addCleanup((Path(self.folder.name) / "synthetic-image").write_bytes, IMAGE)
        self.denied(self.host.read_approved_asset, a, g, attempt, "synthetic-image", code="RUNTIME_ERROR")
        missing = PgHost(self.store, self.auth, None)
        (Path(self.folder.name) / "synthetic-image").write_bytes(IMAGE)
        self.denied(missing.read_approved_asset, a, g, attempt, "synthetic-image", code="RUNTIME_ERROR")

    def test_the_mock_source_never_leaves_its_folder(self):
        source = MockAssetSource(self.folder.name)
        self.assertEqual(source.read("synthetic-image"), IMAGE)
        for bad in ("../x", "a/b", "..", ".", "", "C:/Windows/win.ini", "/etc/passwd", "a\\b", "x" * 80, 5, None):
            with self.assertRaises((ValueError, FileNotFoundError)):
                source.read(bad)
        with self.assertRaises(ValueError):
            MockAssetSource(str(Path(self.folder.name) / "nope"))

    # ---- observation evidence ----
    FACT = {"field_key": "obs.submission", "path": "/submission", "value": "SUBMITTED"}

    def observation(self, **facts):
        return {"source_revision": "kmong.mock.v2", "fact": dict(self.FACT),
                "facts": facts or {"product_id": "p-1", "receipt_state": "SUBMITTED"}}

    def test_an_observation_is_stored_for_the_verifying_attempt_and_read_back(self):
        a, g = self.access["access_id"], self.access["generation"]
        attempt = self.claim()
        self.denied(self.host.record_observation, a, g, attempt, self.observation())  # still executing
        self.exec._record(self.owner, self.work_id, self.goal_id, attempt, {"attempted": True, "outcome": "RETURNED"})
        record = self.host.record_observation(a, g, attempt, self.observation())
        self.assertEqual(self.host.read_observation(a, g, record)["facts"], {"product_id": "p-1",
                                                                            "receipt_state": "SUBMITTED"})
        self.assertEqual(self.host.read_observation(a, g, record)["correlation"],
                         {"access_id": a, "generation": g, "attempt_id": attempt})
        self.denied(self.host.read_observation, a, g + 1, record)  # another generation
        self.denied(self.host.read_observation, str(uuid4()), g, record)
        self.denied(self.host.read_observation, a, g, str(uuid4()))
        fact = dict(self.FACT)
        for bad in ({"source_revision": "r"}, {"source_revision": "", "facts": {}, "fact": fact},
                    {"source_revision": "r", "facts": "text", "fact": fact},
                    {"source_revision": "r", "facts": {"x": "y" * 70000}, "fact": fact}, "text", None,
                    {"source_revision": "r", "facts": {"n": float("nan")}, "fact": fact},
                    {"source_revision": "r", "facts": {}},  # the contract needs the one fact the history item shows
                    {"source_revision": "r", "facts": {}, "fact": {**fact, "field_key": "obs.nonsense"}},
                    {"source_revision": "r", "facts": {}, "fact": {**fact, "value": "APPROVED"}},
                    {"source_revision": "r", "facts": {}, "fact": {**fact, "path": "no-slash"}},
                    {"source_revision": "r", "facts": {}, "fact": {**fact, "extra": 1}}):
            self.denied(self.host.record_observation, a, g, attempt, bad, code="INVALID_REQUEST")

    def test_history_shows_the_observation_without_its_raw_facts(self):
        attempt = self.verifying()
        record = self.host.record_observation(self.access["access_id"], self.access["generation"], attempt,
                                              self.observation(secret_looking="not for the history view"))
        history = PgResult(self.store, Proposer()).history(self.owner, self.work_id)
        jsonschema.validate(history, {"$ref": "#/$defs/HistoryView", "$defs": self.exchange["$defs"]})  # whole contract
        item = next(i for i in history["items"] if i["record_id"] == record)
        self.assertEqual((item["record_kind"], item["goal_id"], item["source"]["kind"]),
                         ("OBSERVATION", self.goal_id, "MOCK"))
        self.assertEqual(item["observation"]["evidence_refs"], [record])  # an observation is its own evidence
        self.assertEqual(item["evidence_refs"], [record])
        self.assertEqual((item["observation"]["field_key"], item["observation"]["value"]),
                         ("obs.submission", "SUBMITTED"))
        self.assertNotIn("not for the history view", json.dumps(history))

    # ---- strict proofs ----
    def judged(self, proofs, strict=True):
        proposer = Proposer()
        proposer.proofs = proofs
        PgResult(self.store, proposer, strict_proofs=strict).judge(self.owner, self.work_id)
        with self.store.transaction() as conn:
            state = conn.execute("SELECT current_state FROM works WHERE work_id=%s", (self.work_id,)).fetchone()[
                "current_state"][self.goal_id]
        return state["result"], state["effects"][0]["assessment"]

    def test_strict_judging_confirms_only_on_a_record_of_this_attempt(self):
        attempt = self.verifying()
        record = self.host.record_observation(self.access["access_id"], self.access["generation"], attempt,
                                              self.observation())
        self.assertEqual(self.judged([record])[0], "CONFIRMED")

    def test_strict_judging_never_confirms_on_a_reference_that_points_at_nothing(self):
        self.verifying()
        result, assessment = self.judged([str(uuid4())])
        self.assertEqual((result, assessment["verdict"], assessment["reason_code"], assessment["proof_refs"]),
                         ("UNKNOWN", "UNKNOWN", "PROOF_NOT_RECORDED", []))

    def test_strict_judging_refuses_another_attempts_or_goals_record(self):
        first = self.verifying()
        other = self.host.record_observation(self.access["access_id"], self.access["generation"], first,
                                             self.observation())
        # a different goal's observation (same owner, other work) is not this goal's proof
        with self.store.transaction() as conn:
            conn.execute("UPDATE history SET correlation=correlation||%s WHERE record_id=%s",
                         (Jsonb({"attempt_id": str(uuid4())}), other))
        self.assertEqual(self.judged([other])[0], "UNKNOWN")

    def test_the_default_judge_still_takes_any_well_formed_reference(self):
        self.verifying()
        self.assertEqual(self.judged([str(uuid4())], strict=False)[0], "CONFIRMED")  # the MOCK ports keep working

    # ---- the host R05 receives ----
    def test_port_host_exposes_the_host_calls_and_none_work_before_the_server_exists(self):
        host = PortHost()
        calls = {"bind", "consume_viewer_grant", "record_cleanup", "read_approved_asset", "record_observation",
                 "read_observation", "save", "restore", "revoke", "retained_auth_binding",
                 "verify_retained_auth_permission"}
        self.assertEqual({n for n in dir(host) if not n.startswith("_")}, calls)
        a, g = self.access["access_id"], self.access["generation"]
        attempt = self.claim()
        for fn, args in ((host.read_approved_asset, (a, g, attempt, "synthetic-image")),
                         (host.record_observation, (a, g, attempt, self.observation())),
                         (host.read_observation, (a, g, str(uuid4())))):
            with self.assertRaises(RuntimeError):
                fn(*args)
        host.bind({"auth": self.auth, "host": self.host})
        self.assertEqual(host.read_approved_asset(a, g, attempt, "synthetic-image"), IMAGE)


if __name__ == "__main__":
    unittest.main()
