"""RB-03 stage 6b: executing accepted work through the MOCK executor port (I4) on PostgreSQL.

Internal worker service, not a client route. Per accepted goal:
  1. claim (own transaction): re-check exact current access and permission, then durably consume the goal
     (phase EXECUTING, attempt UNKNOWN, claim_id) BEFORE anything is sent;
  2. call the executor outside any lock or transaction;
  3. record (own transaction): VERIFYING with the report, only for the exact claim_id.
A goal is claimed at most once. A crash after the claim leaves attempt UNKNOWN and is never re-executed here;
final judgement (confirmed, failed, unknown, partial) belongs to stage 7. Reads and external changes use
different request kinds; a change needs the frozen scope digest and a verified GRANTED permission.
  executor.execute({"kind": "READ"|"EFFECT", "environment", "platform_id", "goal_key", "operation",
                    "attempt_id", "frozen": {...}, "access": {"access_id", "generation"} | None})
      -> {"attempted": bool, "outcome": "RETURNED"|"NOT_REACHED"|"ERROR"|"UNKNOWN", "evidence_ref": str|None}
"""
import logging
import re
from uuid import uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from .pg_works import _owner_uuid, _uuid, write_history

_SOURCE = {"kind": "INTERNAL_RECORD", "environment": "INTERNAL", "revision": "r03-stage6"}

_OUTCOMES = {"RETURNED", "NOT_REACHED", "ERROR", "UNKNOWN"}
_REASON = re.compile(r"^[A-Z][A-Z0-9_]{1,63}$")  # an executor's reason is a short code, never free text or a value


class PgExecution:
    def __init__(self, store, auth, executor, environment="MOCK"):
        self.store, self.auth, self.executor, self.environment = store, auth, executor, environment

    def dispatch(self, owner, work_id):
        """Run every accepted, not yet claimed goal of one work. Returns one outcome row per goal."""
        owner, work_id = _owner_uuid(owner), _uuid(work_id, "work_id")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = conn.execute("SELECT accepted_at,current_state FROM works WHERE owner_id=%s AND work_id=%s",
                               (owner, work_id)).fetchone()
        if row is None:
            raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
        if row["accepted_at"] is None:
            raise AppError("INVALID_PHASE", "수락된 업무만 실행할 수 있습니다.")
        results = []
        for goal_id, state in row["current_state"].items():
            if state["phase"] == "ACCEPTED":
                results.append(self._run_goal(owner, work_id, goal_id))
        return results

    def live_browser_attempt(self, owner, work_id):
        """Resolve one owner-scoped active Kmong MOCK attempt for screen-only observation."""
        owner, work_id = _owner_uuid(owner), _uuid(work_id, "work_id")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = conn.execute("SELECT environment,selection,current_state FROM works "
                               "WHERE owner_id=%s AND work_id=%s", (owner, work_id)).fetchone()
        if row is None or row["environment"] != "MOCK":
            raise AppError("AUTH_REQUIRED", "실행 화면을 사용할 수 없습니다.")
        goals = {goal["goal_id"]: goal for goal in row["selection"].get("goals", [])}
        attempts = []
        for goal_id, current in row["current_state"].items():
            goal = goals.get(goal_id, {})
            intent = goal.get("intent", {})
            access = current.get("access") or {}
            if (intent.get("platform_id") == "PL01" and intent.get("operation") == "REGISTER"
                    and current.get("phase") in ("EXECUTING", "VERIFYING")
                    and current.get("claim_id") and access.get("access_id")
                    and type(access.get("generation")) is int):
                attempts.append({"access_id": str(access["access_id"]),
                                 "generation": access["generation"],
                                 "attempt_id": str(current["claim_id"])})
        if len(attempts) != 1:
            raise AppError("AUTH_REQUIRED", "실행 화면을 사용할 수 없습니다.")
        return attempts[0]

    def _run_goal(self, owner, work_id, goal_id):
        claim = self._claim(owner, work_id, goal_id)
        if claim["status"] != "CLAIMED":
            return {"goal_id": goal_id, **claim}
        try:
            report = self.executor.execute(claim["request"])
            if not isinstance(report, dict) or report.get("outcome") not in _OUTCOMES:
                report = {"attempted": False, "outcome": "UNKNOWN"}
        except Exception as exc:  # the attempt may have reached the platform: never assume it did not
            # Provider exception messages can contain request values or credentials.
            logging.getLogger(__name__).warning("goal %s: executor raised %s", goal_id, type(exc).__name__)
            report = {"attempted": False, "outcome": "UNKNOWN"}
        self._record(owner, work_id, goal_id, claim["request"]["attempt_id"], report)
        return {"goal_id": goal_id, "status": "EXECUTED", "outcome": report["outcome"]}

    def _claim(self, owner, work_id, goal_id):
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                (owner, work_id)).fetchone()
            state = dict(work["current_state"])
            current = state.get(goal_id)
            if current is None or current["phase"] != "ACCEPTED":
                return {"status": "SKIPPED", "reason": "ALREADY_CLAIMED"}  # no second attempt, ever
            goal = next(g for g in work["selection"]["goals"] if g["goal_id"] == goal_id)
            intent, frozen = goal["intent"], work["accepted_inputs"][goal_id]
            read = intent["operation"] == "READ"
            access = None
            if intent.get("external_account_id") is not None:
                try:
                    row = self.auth.require_usable(conn, owner, intent["platform_id"],
                                                   f"work:{work_id}:{goal_id}", effect=not read)
                    if row["verified_account_id"] is None or str(row["verified_account_id"]) != str(
                            intent["external_account_id"]):
                        raise AppError("ACCOUNT_MISMATCH", "인증된 계정이 선택한 계정과 다릅니다.")
                    access = {"access_id": str(row["access_id"]), "generation": row["generation"]}
                except AppError as exc:  # held, not failed: nothing was sent and the goal stays acceptable
                    if current.get("held_reason") != exc.code:  # a worker retries every tick: write only a change
                        state[goal_id] = {**current, "held_reason": exc.code}
                        conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP "
                                     "WHERE work_id=%s", (Jsonb(state), work_id))
                    return {"status": "HELD", "reason": exc.code}
            attempt_id = str(uuid4())
            now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]
            new = {**{k: v for k, v in current.items() if k != "held_reason"},
                   "phase": "EXECUTING", "claim_id": attempt_id,
                   "claimed_at": now.isoformat().replace("+00:00", "Z"),
                   **({"access": access} if access is not None else {})}  # kept so a later read can use the same login
            if read:
                new["read_execution"] = {"attempt": "UNKNOWN", "outcome": "UNDETERMINED"}
            else:
                new["effects"] = [{**e, "attempt": "UNKNOWN"} for e in current["effects"]]
            state[goal_id] = new
            conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                         (Jsonb(state), work_id))
            write_history(conn, owner, "ATTEMPT", work_id, goal_id, {
                "source": _SOURCE, "attempt_event": {"kind": "READ" if read else "WRITE", "stage": "STARTED",
                                                     "attempt_verdict": "UNKNOWN"}})
            check = None
            if access is not None:
                def check(owner=owner, access=access, effect=not read):
                    return self.auth.verify_permit(owner, access["access_id"], access["generation"], effect=effect)
            request = {"kind": "READ" if read else "EFFECT", "environment": work["environment"],
                       "platform_id": intent["platform_id"], "goal_key": intent["goal_key"],
                       "operation": intent["operation"], "attempt_id": attempt_id, "access": access,
                       "frozen": {"intent": intent, "scope_digest": frozen["scope_digest"],
                                  "values": frozen["values"], "effects": frozen["effects"],
                                  "prepared_values": frozen.get("prepared_values"),
                                  "answers": frozen["answers"]}, "permit_check": check}
            return {"status": "CLAIMED", "request": request}

    def _record(self, owner, work_id, goal_id, attempt_id, report):
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                (owner, work_id)).fetchone()
            state = dict(work["current_state"])
            current = state[goal_id]
            if current["phase"] != "EXECUTING" or current.get("claim_id") != attempt_id:
                return  # only the exact claim may record, and only once
            attempted = bool(report.get("attempted"))
            reason = report.get("reason_code")
            reason = reason if isinstance(reason, str) and _REASON.fullmatch(reason) else None
            new = {**current, "phase": "VERIFYING",
                   "report": {"outcome": report["outcome"], "evidence_ref": report.get("evidence_ref"),
                              **({"reason_code": reason} if reason else {})}}
            if "read_execution" in current:
                new["read_execution"] = {"attempt": "ATTEMPTED" if attempted else (
                    "NOT_ATTEMPTED" if report["outcome"] == "NOT_REACHED" else "UNKNOWN"),
                    "outcome": "RETURNED" if attempted and report["outcome"] == "RETURNED" else "UNDETERMINED"}
            else:
                attempt = "ATTEMPTED" if attempted else (
                    "NOT_ATTEMPTED" if report["outcome"] == "NOT_REACHED" else "UNKNOWN")
                new["effects"] = [{**e, "attempt": attempt} for e in current["effects"]]
            state[goal_id] = new
            conn.execute("UPDATE works SET current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                         (Jsonb(state), work_id))
            write_history(conn, owner, "ATTEMPT", work_id, goal_id, {
                "source": _SOURCE, **({"reason_code": reason} if reason else {}), "attempt_event": {
                    "kind": "READ" if "read_execution" in current else "WRITE",
                    "stage": "ENDED" if attempted else "UNKNOWN",
                    "attempt_verdict": "ATTEMPTED" if attempted else (
                        "NOT_ATTEMPTED" if report["outcome"] == "NOT_REACHED" else "UNKNOWN")}})
