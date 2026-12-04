"""RB-03 stage 7: results, partial effects, confirmed (applied) values and recovery on PostgreSQL.

R05/R02 plug in through one injected, pure port (I5, MOCK here):
  evaluator.evaluate({"work_id", "goal_id", "intent", "frozen", "state", "prior_verdict"})
      -> {"verdict": "CONFIRMED"|"FAILED"|"UNKNOWN"|"NOT_REACHED",
          "effects": [{"effect_id", "verdict": "CONFIRMED"|"PROVEN_ABSENT"|"NOT_ATTEMPTED"|"UNKNOWN"|"DISPUTED",
                       "proof_refs": [uuid], "reason_code": str|None}],
          "read": {"attempt", "outcome"} | None,
          "applied": [{"effect_id", "target_id", "facts": [ConfirmedFact without confirmed_at]}]}
The evaluator only PROPOSES. R03 recomputes the goal verdict from the per-effect verdicts, rejects
contradictory proposals (no definitive result without proof, no NOT_REACHED without a positive non-attempt
record) and is the only writer. OG-D3: confirmed values are stored per target AND per field with their own
anchor and evidence; one product or one field never overwrites another, and a partial confirmation never
claims that other fields were confirmed. A goal ended UNKNOWN may only be re-judged (UNKNOWN-only); an
interrupted claim becomes an UNKNOWN attempt and is never executed again. Lock order: lesson, then work.
"""
import base64
from hashlib import sha256
import json
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from .pg_retire import settle_lesson
from .pg_works import _owner_uuid, _shape, _uuid, write_history

_RESULT = {"CONFIRMED": "CONFIRMED", "PROVEN_ABSENT": "FAILED", "NOT_ATTEMPTED": "NOT_REACHED",
           "UNKNOWN": "UNKNOWN", "DISPUTED": "UNKNOWN"}
_SOURCE = {"kind": "INTERNAL_RECORD", "environment": "INTERNAL", "revision": "r03-stage7"}
_RUNNING = ("ACCEPTED", "EXECUTING", "VERIFYING")
_TARGET_KINDS = ("PRODUCT", "CLASS", "SERVICE_RELATION", "FIELD_RELATION", "PROFILE", "POST", "CHILD_ITEM")
_ERROR_POLICY = "EP01"  # provisional: the error-policy mapping for interrupted workers is not fixed by R01 yet


def derive_verdict(effect_verdicts):
    results = [_RESULT[v] for v in effect_verdicts]
    if "UNKNOWN" in results:
        return "UNKNOWN"
    if all(r == "CONFIRMED" for r in results):
        return "CONFIRMED"
    if all(r == "NOT_REACHED" for r in results):
        return "NOT_REACHED"
    return "FAILED"  # some effects happened, some did not: a partial failure keeps its confirmed effects


class _Skip(Exception):
    """Judging is recorded but the applied copy is left untouched, for a stated reason."""


class PgResult:
    def __init__(self, store, evaluator, environment="MOCK", *, strict_proofs=False):
        self.store, self.evaluator, self.environment = store, evaluator, environment
        self.strict_proofs = strict_proofs

    # ---- judging -------------------------------------------------------
    def judge(self, owner, work_id, goal_id=None, *, rejudge=False):
        """Evaluate every goal waiting in VERIFYING (or, with rejudge, one goal ended UNKNOWN)."""
        owner, work_id = _owner_uuid(owner), _uuid(work_id, "work_id")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s", (owner, work_id)).fetchone()
        if row is None:
            raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
        wanted = _uuid(goal_id, "goal_id") if goal_id else None
        out = []
        for gid, state in row["current_state"].items():
            if wanted is not None and gid != wanted:
                continue
            ready = (state["phase"] == "ENDED" and state["result"] == "UNKNOWN") if rejudge else (
                state["phase"] == "VERIFYING")
            if not ready:
                continue
            goal = next(g for g in row["selection"]["goals"] if g["goal_id"] == gid)
            with self.store.transaction() as conn:
                attempts = [str(r["record_id"]) for r in conn.execute(
                    "SELECT record_id FROM history WHERE owner_ref=%s AND record_kind='ATTEMPT' AND "
                    "scope->>'work_id'=%s AND scope->>'goal_id'=%s ORDER BY recorded_at, record_id",
                    (owner, work_id, gid)).fetchall()]
            proposal = self.evaluator.evaluate({
                "work_id": work_id, "goal_id": gid, "intent": goal["intent"], "state": state,
                "frozen": row["accepted_inputs"][gid], "attempt_records": attempts,
                "prior_verdict": "UNKNOWN" if rejudge else "UNDETERMINED"})
            out.append(self._commit(owner, work_id, gid, state, proposal, rejudge))
        if rejudge and not out:
            raise AppError("INVALID_PHASE", "결과 불명으로 끝난 목표만 다시 판정할 수 있습니다.")
        return out

    def rejudge(self, owner, work_id, goal_id):
        return self.judge(owner, work_id, goal_id, rejudge=True)

    def _commit(self, owner, work_id, goal_id, seen, proposal, rejudge):
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            head = conn.execute("SELECT lesson_id FROM works WHERE owner_id=%s AND work_id=%s",
                                (owner, work_id)).fetchone()
            lesson = None
            if head["lesson_id"] is not None:  # lesson first, then work
                lesson = self.store.require_lesson(conn, owner, head["lesson_id"])
            work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                (owner, work_id)).fetchone()
            state = dict(work["current_state"])
            current = state[goal_id]
            if current != seen:  # someone else judged or the goal moved on since the proposal was requested
                return {"goal_id": goal_id, "status": "SKIPPED"}
            now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]
            if "read_execution" in current:
                new, evidence = self._judge_read(current, proposal), []
            else:
                new, evidence = self._judge_effects(conn, owner, work_id, goal_id, current, proposal)
            ended = current.get("ended_at") or now.isoformat().replace("+00:00", "Z")
            new.update(phase="ENDED", ended_at=ended, judgments=current.get("judgments", 0) + 1)
            skipped = None
            if proposal.get("applied") and new["result"] != "NOT_REACHED":
                skipped = self._apply(conn, owner, work_id, goal_id, work, lesson, new, proposal["applied"], now)
            state[goal_id] = new
            conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                         (Jsonb(state), work_id))
            if lesson is not None:
                settle_lesson(conn, owner, lesson["lesson_id"])  # DELETING -> DELETED when nothing is unfinished
            judgment = {"verdict": new["result"]}
            if rejudge:
                judgment["prior_verdict"] = "UNKNOWN"
            cause = next((e["assessment"]["reason_code"] for e in new.get("effects", [])
                          if e["assessment"].get("reason_code")), None)  # why it is not a confirmation, if known
            write_history(conn, owner, "JUDGMENT", work_id, goal_id,
                          {"source": _SOURCE, "judgment": judgment, **({"reason_code": cause} if cause else {})},
                          proofs=evidence)
            for eff in new.get("effects", []):
                if eff["result"] == "UNKNOWN" or rejudge:
                    write_history(conn, owner, "EFFECT", work_id, goal_id, {
                        "source": _SOURCE, "effect_id": eff["effect_id"], "effect_event": {
                            "transition": "REJUDGED" if rejudge else "UNRESOLVED", "verdict": eff["result"]}},
                                  proofs=eff["assessment"]["proof_refs"])
            return {"goal_id": goal_id, "status": "JUDGED", "verdict": new["result"],
                    **({"applied_skipped": skipped} if skipped else {})}

    @staticmethod
    def _proofs(items):
        refs = items or []
        if not isinstance(refs, list):
            raise AppError("RUNTIME_ERROR", "판정 근거 형식을 확인할 수 없습니다.")
        return [str(_uuid(r, "proof")) for r in refs]

    def _recorded(self, conn, owner, work_id, goal_id, current, refs):
        """With strict proofs, a confirming or absence proof must be an OBSERVATION record R03 stored for this very
        attempt of this goal. Format alone is not enough: a UUID that points at nothing proves nothing."""
        found = {str(r["record_id"]) for r in conn.execute(
            "SELECT record_id FROM history WHERE owner_ref=%s AND record_kind='OBSERVATION' AND "
            "scope->>'work_id'=%s AND scope->>'goal_id'=%s AND correlation->>'attempt_id'=%s AND record_id = ANY(%s::uuid[])",
            (owner, str(work_id), goal_id, str(current.get("claim_id")), refs)).fetchall()}
        return all(r in found for r in refs)

    def _judge_effects(self, conn, owner, work_id, goal_id, current, proposal):
        stored = {e["effect_id"]: e for e in current["effects"]}
        got = {}
        for item in proposal.get("effects", []):
            got[item["effect_id"]] = item
        if set(got) != set(stored) or len(proposal.get("effects", [])) != len(stored):
            raise AppError("RUNTIME_ERROR", "판정이 모든 효과를 정확히 한 번씩 다뤄야 합니다.")
        effects, proofs, downgraded = [], [], False
        for effect_id, old in stored.items():
            item = got[effect_id]
            verdict = item.get("verdict")
            if verdict not in _RESULT:
                raise AppError("RUNTIME_ERROR", "효과 판정 값을 확인할 수 없습니다.")
            refs = self._proofs(item.get("proof_refs"))
            if verdict in ("CONFIRMED", "PROVEN_ABSENT", "NOT_ATTEMPTED") and not refs:
                raise AppError("RUNTIME_ERROR", "확정 판정에는 근거가 필요합니다.")
            reason = item.get("reason_code")
            if (self.strict_proofs and verdict in ("CONFIRMED", "PROVEN_ABSENT")
                    and not self._recorded(conn, owner, work_id, goal_id, current, refs)):
                verdict, refs, reason, downgraded = "UNKNOWN", [], "PROOF_NOT_RECORDED", True  # never confirm on it
            if verdict in ("UNKNOWN", "DISPUTED") and not reason:
                raise AppError("RUNTIME_ERROR", "불명 판정에는 사유가 필요합니다.")
            if verdict == "NOT_ATTEMPTED" and old["attempt"] != "NOT_ATTEMPTED":
                raise AppError("RUNTIME_ERROR", "실행 미도달은 시도하지 않았다는 기록이 있어야 합니다.")
            attempt = {"CONFIRMED": "ATTEMPTED", "PROVEN_ABSENT": "ATTEMPTED", "NOT_ATTEMPTED": "NOT_ATTEMPTED"}.get(
                verdict, old["attempt"])
            if verdict == "PROVEN_ABSENT" and old["attempt"] == "NOT_ATTEMPTED":
                raise AppError("RUNTIME_ERROR", "시도하지 않은 효과를 실패로 판정할 수 없습니다.")
            assessment = {"prior_effect": {"kind": "CANONICAL", "work_id": work_id, "goal_id": goal_id,
                                           "effect_id": effect_id}, "verdict": verdict, "proof_refs": refs}
            if reason:
                assessment["reason_code"] = reason
            effects.append({"effect_id": effect_id, "attempt": attempt, "result": _RESULT[verdict],
                            "assessment": assessment})
            proofs.extend(refs)
        derived = derive_verdict([e["assessment"]["verdict"] for e in effects])
        if proposal.get("verdict") != derived and not downgraded:
            raise AppError("RUNTIME_ERROR", "목표 판정이 효과별 판정과 맞지 않습니다.")
        return {**{k: v for k, v in current.items() if k not in ("held_reason",)}, "result": derived,
                "effects": effects}, proofs

    @staticmethod
    def _judge_read(current, proposal):
        read, verdict = proposal.get("read") or {}, proposal.get("verdict")
        attempt, outcome = read.get("attempt"), read.get("outcome")
        valid = {("ATTEMPTED", "RETURNED"): "CONFIRMED", ("ATTEMPTED", "ERROR"): "FAILED",
                 ("ATTEMPTED", "BLOCKED"): "FAILED", ("NOT_ATTEMPTED", "NOT_REACHED"): "NOT_REACHED"}
        expected = valid.get((attempt, outcome), "UNKNOWN")
        if verdict != expected:
            raise AppError("RUNTIME_ERROR", "조회 판정이 시도·결과 기록과 맞지 않습니다.")
        if expected == "NOT_REACHED" and current["read_execution"]["attempt"] != "NOT_ATTEMPTED":
            raise AppError("RUNTIME_ERROR", "실행 미도달은 시도하지 않았다는 기록이 있어야 합니다.")
        return {**{k: v for k, v in current.items() if k != "held_reason"}, "result": expected,
                "read_execution": {"attempt": attempt or current["read_execution"]["attempt"],
                                   "outcome": outcome or "UNKNOWN"}}

    # ---- confirmed (applied) values, per target and per field -----------
    def _apply(self, conn, owner, work_id, goal_id, work, lesson, new, applied, now):
        if lesson is None or lesson["lifecycle"] != "ACTIVE":
            return "LESSON_NOT_ACTIVE"  # a retired lesson never gets an active applied copy again
        confirmed = {e["effect_id"] for e in new.get("effects", []) if e["result"] == "CONFIRMED"}
        proofs = {e["effect_id"]: e["assessment"]["proof_refs"][0] for e in new.get("effects", [])
                  if e["result"] == "CONFIRMED"}
        copies = json.loads(json.dumps(lesson["copies"]))
        targets = copies.setdefault("APPLIED", {}).setdefault("targets", {})
        intent = next(g for g in work["selection"]["goals"] if g["goal_id"] == goal_id)["intent"]
        account = intent.get("external_account_id")
        try:
            with conn.transaction():  # a skipped entry must not leave a half-established target behind
                self._apply_entries(conn, owner, work_id, goal_id, work, lesson, applied, confirmed, proofs, intent,
                                    account, copies, targets, now)
        except _Skip as skip:
            return str(skip)
        conn.execute("UPDATE lessons SET copies=%s,updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                     (Jsonb(copies), lesson["lesson_id"]))
        return None

    def _establish_target(self, conn, owner, lesson, account, intent, native, evidence_id):
        """Identity-only: record which exact product was observed, bound to this lesson alone. No link to another
        lesson, no shared scope and no applied value is implied by it. An existing row is reused only when it already
        belongs to this lesson exclusively; anything else is a conflict, never a silent rebind."""
        if account is None:
            raise _Skip("NO_ACCOUNT")
        kind, key = native.get("kind", "PRODUCT"), native.get("native_object_key")
        namespace = native.get("identity_namespace") or intent["platform_id"]
        if kind not in _TARGET_KINDS or not isinstance(key, str) or not key.strip() or not isinstance(
                namespace, str) or not namespace.strip():
            raise AppError("RUNTIME_ERROR", "관측한 대상 식별 정보를 확인할 수 없습니다.")
        row = conn.execute(
            "INSERT INTO external_targets(target_id,owner_id,external_account_id,kind,identity_namespace,"
            "native_object_key,management_scope,lesson_id,binding_token,identity_evidence_id) "
            "VALUES (%s,%s,%s,%s,%s,%s,'LESSON_EXCLUSIVE',%s,%s,%s) ON CONFLICT DO NOTHING RETURNING target_id",
            (uuid4(), owner, account, kind, namespace, key, lesson["lesson_id"], uuid4(),
             _uuid(evidence_id, "evidence"))).fetchone()
        if row is not None:
            return str(row["target_id"])
        existing = conn.execute(
            "SELECT * FROM external_targets WHERE external_account_id=%s AND kind=%s AND identity_namespace=%s "
            "AND native_object_key=%s FOR SHARE", (account, kind, namespace, key)).fetchone()
        if (existing is not None and str(existing["owner_id"]) == str(owner)
                and existing["management_scope"] == "LESSON_EXCLUSIVE"
                and str(existing["lesson_id"]) == str(lesson["lesson_id"])):
            return str(existing["target_id"])
        raise _Skip("TARGET_CONFLICT")

    def _apply_entries(self, conn, owner, work_id, goal_id, work, lesson, applied, confirmed, proofs, intent, account,
                       copies, targets, now):
        for entry in applied:
            effect_id = entry.get("effect_id")
            if effect_id not in confirmed:
                raise AppError("RUNTIME_ERROR", "확정되지 않은 효과의 값은 반영할 수 없습니다.")
            if entry.get("target_id") is None and isinstance(entry.get("native_target"), dict):
                target_id = self._establish_target(conn, owner, lesson, account, intent, entry["native_target"],
                                                   proofs[effect_id])
            else:
                target_id = str(_uuid(entry.get("target_id"), "target_id"))
            target = conn.execute("SELECT * FROM external_targets WHERE owner_id=%s AND target_id=%s FOR SHARE",
                                  (owner, target_id)).fetchone()
            if target is None or (account is not None and str(target["external_account_id"]) != str(account)):
                raise AppError("ACCOUNT_MISMATCH", "반영 대상이 선택한 계정의 대상이 아닙니다.")
            exclusive = target["management_scope"] == "LESSON_EXCLUSIVE"
            if (exclusive and str(target["lesson_id"]) != str(lesson["lesson_id"])) or (
                    not exclusive and target_id not in lesson["shared_target_links"]):
                raise AppError("TARGET_AMBIGUOUS", "이 레슨에 연결된 대상이 아닙니다.")
            slot = targets.setdefault(target_id, {"facts": {}})["facts"]
            for fact in entry.get("facts", []):
                key = fact.get("field_key")
                if not isinstance(key, str) or not key.startswith("obs.") or fact.get("verdict") not in (
                        "PRESENT", "ABSENT") or not isinstance(fact.get("path"), str) or (
                        fact["verdict"] == "PRESENT" and "value" not in fact):
                    raise AppError("RUNTIME_ERROR", "확인된 값 형식을 확인할 수 없습니다.")
                slot[key] = {"path": fact["path"], "field_key": key, "verdict": fact["verdict"],
                             "confirmed_at": now.isoformat().replace("+00:00", "Z"),
                             "anchor_ref": str(_uuid(fact.get("anchor_ref"), "anchor_ref")),
                             "source": fact.get("source", _SOURCE), "work_id": work_id, "goal_id": goal_id,
                             "lesson_revision": work["accepted_inputs"][goal_id]["latest_revision"],
                             **({"value": fact["value"]} if fact["verdict"] == "PRESENT" else {})}

    def applied(self, owner, lesson_id, query=None):
        """A18: current bindings of one ACTIVE lesson with the last independently confirmed facts."""
        lesson_id = _uuid(lesson_id, "lesson_id")
        _shape(query or {}, {"include_evidence"})
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            lesson = conn.execute("SELECT * FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                                  (owner, lesson_id)).fetchone()
            if lesson is None or lesson["lifecycle"] != "ACTIVE":
                raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
            rows = conn.execute(
                "SELECT t.*, a.environment AS env, a.platform_id AS platform, a.link_state AS link FROM "
                "external_targets t JOIN external_accounts a ON a.owner_id=t.owner_id AND "
                "a.external_account_id=t.external_account_id WHERE t.owner_id=%s AND (t.lesson_id=%s OR "
                "t.target_id::text = ANY(%s)) ORDER BY t.target_id", (owner, lesson_id,
                                                                     list(lesson["shared_target_links"]))).fetchall()
        stored = lesson["copies"].get("APPLIED", {}).get("targets", {})
        targets = []
        for row in rows:
            facts = [{k: v for k, v in f.items() if k in ("path", "field_key", "verdict", "value", "confirmed_at",
                                                          "anchor_ref", "source")}
                     for f in stored.get(str(row["target_id"]), {"facts": {}})["facts"].values()]
            targets.append({"target_id": str(row["target_id"]), "platform_id": row["platform"],
                            "environment": row["env"], "kind": row["kind"], "facts": facts,
                            "binding_token": str(row["binding_token"]),
                            "external_account_id": str(row["external_account_id"]),
                            "account_link_state": row["link"], "management_scope": row["management_scope"],
                            "scope_path": "/" + row["kind"].lower()})
        return {"lesson_id": str(lesson_id), "latest_revision": lesson["latest_change_no"], "targets": targets,
                "has_applied": "APPLIED" in lesson["copies"]}

    # ---- ending a held goal ----------------------------------------------
    def end_held(self, owner, work_id, goal_id, reason_code):
        """End an accepted goal that was never claimed (held for authentication or permission) as NOT_REACHED.

        Used when the instructor submits directly or gives up. Nothing was ever sent, so the goal's attempt is
        NOT_ATTEMPTED; the recorded choice is the proof. A goal that has been claimed can never be ended here.
        """
        if reason_code not in ("DIRECT_SUBMISSION_CHOSEN", "USER_GAVE_UP"):
            raise AppError("INVALID_REQUEST", "종료 사유를 확인해 주세요.")
        owner, work_id, goal_id = _owner_uuid(owner), _uuid(work_id, "work_id"), str(_uuid(goal_id, "goal_id"))
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            head = conn.execute("SELECT lesson_id FROM works WHERE owner_id=%s AND work_id=%s",
                                (owner, work_id)).fetchone()
            if head is None:
                raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
            if head["lesson_id"] is not None:  # lesson first, then work
                self.store.require_lesson(conn, owner, head["lesson_id"])
            work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                (owner, work_id)).fetchone()
            state = dict(work["current_state"])
            current = state.get(goal_id)
            if current is None:
                raise AppError("NOT_FOUND", "수락된 목표를 찾을 수 없습니다.")
            if current["phase"] != "ACCEPTED" or "claim_id" in current:
                raise AppError("INVALID_PHASE", "이미 실행이 시작됐거나 끝난 목표는 이렇게 끝낼 수 없습니다.")
            action = write_history(conn, owner, "ACTION", work_id, goal_id, {
                "source": _SOURCE, "action_event": {"action_code": reason_code, "verdict": "DONE"}})
            now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]
            new = {k: v for k, v in current.items() if k != "held_reason"}
            if "read_execution" in current:
                new["read_execution"] = {"attempt": "NOT_ATTEMPTED", "outcome": "NOT_REACHED"}
            else:
                new["effects"] = [{"effect_id": e["effect_id"], "attempt": "NOT_ATTEMPTED", "result": "NOT_REACHED",
                                   "assessment": {"prior_effect": {"kind": "CANONICAL", "work_id": work_id,
                                                                   "goal_id": goal_id, "effect_id": e["effect_id"]},
                                                  "verdict": "NOT_ATTEMPTED", "proof_refs": [action],
                                                  "reason_code": reason_code}} for e in current["effects"]]
            new.update(phase="ENDED", result="NOT_REACHED", judgments=1,
                       ended_at=now.isoformat().replace("+00:00", "Z"))
            state[goal_id] = new
            conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                         (Jsonb(state), work_id))
            write_history(conn, owner, "JUDGMENT", work_id, goal_id,
                          {"source": _SOURCE, "reason_code": reason_code,
                           "judgment": {"verdict": "NOT_REACHED"}}, proofs=[action])
            if head["lesson_id"] is not None:
                settle_lesson(conn, owner, head["lesson_id"])
            return {"goal_id": goal_id, "status": "ENDED", "verdict": "NOT_REACHED"}

    # ---- recovery -------------------------------------------------------
    def recover_interrupted(self, owner, work_id, older_than_seconds=300):
        """A claimed goal whose worker stopped before recording becomes an UNKNOWN attempt (never re-executed)."""
        owner, work_id = _owner_uuid(owner), _uuid(work_id, "work_id")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                (owner, work_id)).fetchone()
            if work is None:
                raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
            now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]
            state, recovered = dict(work["current_state"]), []
            for goal_id, cur in work["current_state"].items():
                claimed = cur.get("claimed_at")
                if cur["phase"] != "EXECUTING" or claimed is None:
                    continue
                age = (now - __import__("datetime").datetime.fromisoformat(claimed.replace("Z", "+00:00"))
                       ).total_seconds()
                if age < older_than_seconds:
                    continue
                state[goal_id] = {**cur, "phase": "VERIFYING",
                                  "report": {"outcome": "UNKNOWN", "evidence_ref": None,
                                             "reason": "WORKER_INTERRUPTED"}}
                write_history(conn, owner, "ERROR", work_id, goal_id, {
                    "source": _SOURCE, "reason_code": "WORKER_INTERRUPTED", "error_event": {
                        "error_code": "WORKER_INTERRUPTED", "cause_certainty": "UNKNOWN", "stage": "EXECUTION",
                        "affected_goal_ids": [], "possible_goal_ids": [goal_id],
                        "policy_refs": [_ERROR_POLICY]}})
                recovered.append(goal_id)
            if recovered:
                conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                             (Jsonb(state), work_id))
            return recovered

    # ---- reads ------------------------------------------------------------
    def work_summary(self, owner, lesson_id, query=None):
        """A17: aggregate over the complete declared accepted population of one lesson and environment."""
        lesson_id = _uuid(lesson_id, "lesson_id")
        query = _shape(query or {}, {"limit", "cursor"})
        limit = query.get("limit", 50)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            lesson = conn.execute("SELECT lifecycle FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                                  (owner, lesson_id)).fetchone()
            if lesson is None:  # retained results of a retired (even DELETED) lesson stay readable to its owner
                raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
            works = conn.execute("SELECT work_id,selection,current_state FROM works WHERE owner_id=%s AND "
                                 "lesson_id=%s AND environment=%s ORDER BY work_id",
                                 (owner, lesson_id, self.environment)).fetchall()
        counts = {"confirmed": 0, "failed": 0, "unknown": 0, "not_reached": 0}
        population, not_accepted, running = [], 0, 0
        for work in works:
            for goal in work["selection"]["goals"]:
                state = work["current_state"].get(goal["goal_id"])
                if state is None:
                    not_accepted += 1  # unaccepted goals are never an outcome
                    continue
                item = {"work_id": str(work["work_id"]), "goal_id": goal["goal_id"], "phase": state["phase"],
                        "accepted": True, "result": state.get("result", "UNDETERMINED")}
                population.append(item)
                if state["phase"] in _RUNNING:
                    running += 1
                else:
                    counts[state["result"].lower()] += 1
        population.sort(key=lambda i: (i["work_id"], i["goal_id"]))
        terminal = sum(counts.values())
        scope = sha256(json.dumps([lesson_id, self.environment, [(i["work_id"], i["goal_id"]) for i in population]]
                                  ).encode()).hexdigest()
        after = None
        if "cursor" in query:
            try:
                data = json.loads(base64.urlsafe_b64decode(query["cursor"].encode("ascii")))
                if data["s"] != scope:
                    raise ValueError
                after = tuple(data["a"])
            except (ValueError, KeyError, TypeError, AttributeError):
                raise AppError("INVALID_REQUEST", "목록 위치를 확인해 주세요.") from None
        page = [i for i in population if after is None or (i["work_id"], i["goal_id"]) > after]
        result = {"accepted_count": len(population), "running_count": running, "terminal_count": terminal,
                  "not_accepted_count": not_accepted, "all_accepted_terminal": bool(population) and running == 0,
                  "verdict_counts": counts, "items": page[:limit], "scope_ref": scope,
                  "environment": self.environment}
        if len(page) > limit:
            last = page[limit - 1]
            raw = json.dumps({"s": scope, "a": [last["work_id"], last["goal_id"]]})
            result["next_cursor"] = base64.urlsafe_b64encode(raw.encode("ascii")).decode("ascii")
        return result

    def history(self, owner, work_id, query=None):
        """A25: stored, typed, safe history of one work; never raw payloads or secrets."""
        work_id = _uuid(work_id, "work_id")
        query = _shape(query or {}, {"limit", "cursor", "goal_id", "effect_id"})
        if "effect_id" in query and "goal_id" not in query:
            raise AppError("INVALID_REQUEST", "효과를 조회하려면 목표가 필요합니다.")
        limit = query.get("limit", 50)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
        goal_id = str(_uuid(query["goal_id"], "goal_id")) if "goal_id" in query else None
        effect_id = str(_uuid(query["effect_id"], "effect_id")) if "effect_id" in query else None
        filt = [work_id, goal_id, effect_id]
        after = None
        if "cursor" in query:
            try:
                data = json.loads(base64.urlsafe_b64decode(query["cursor"].encode("ascii")))
                if data["f"] != filt:
                    raise ValueError
                after = (data["t"], str(UUID(data["r"])))
            except (ValueError, KeyError, TypeError, AttributeError):
                raise AppError("INVALID_REQUEST", "목록 위치를 확인해 주세요.") from None
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            work = conn.execute("SELECT current_state FROM works WHERE owner_id=%s AND work_id=%s",
                                (owner, work_id)).fetchone()
            if work is None:
                raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
            if goal_id is not None and goal_id not in work["current_state"] and not self._known_goal(
                    conn, owner, work_id, goal_id):
                raise AppError("NOT_FOUND", "목표를 찾을 수 없습니다.")
            rows = conn.execute(
                "SELECT *, recorded_at::text AS rec_text FROM history WHERE owner_ref=%s AND scope->>'work_id'=%s "
                "AND (%s::text IS NULL OR scope->>'goal_id'=%s) "
                "AND (%s::text IS NULL OR facts->'view'->>'effect_id'=%s) "
                "AND (%s::timestamptz IS NULL OR (recorded_at, record_id) < (%s::timestamptz, %s::uuid)) "
                "ORDER BY recorded_at DESC, record_id DESC LIMIT %s",
                (owner, work_id, goal_id, goal_id, effect_id, effect_id, after and after[0], after and after[0],
                 after and after[1], limit + 1)).fetchall()
        items = []
        for row in rows[:limit]:
            item = {"record_id": str(row["record_id"]), "record_kind": row["record_kind"],
                    "recorded_at": row["recorded_at"].isoformat().replace("+00:00", "Z"),
                    "evidence_refs": [str(p) for p in row["proof_ids"]]}
            if row["scope"].get("goal_id"):
                item["goal_id"] = row["scope"]["goal_id"]
            for key, value in row["facts"].get("view", {}).items():
                if value is not None:
                    item[key] = value
            items.append(item)
        view = {"items": items, "coverage": "RETAINED_ONLY"}
        if len(rows) > limit:
            last = rows[limit - 1]
            raw = json.dumps({"f": filt, "t": last["rec_text"], "r": str(last["record_id"])})
            view["next_cursor"] = base64.urlsafe_b64encode(raw.encode("ascii")).decode("ascii")
        return view

    @staticmethod
    def _known_goal(conn, owner, work_id, goal_id):
        work = conn.execute("SELECT selection FROM works WHERE owner_id=%s AND work_id=%s", (owner, work_id)).fetchone()
        return any(g["goal_id"] == goal_id for g in work["selection"]["goals"])
