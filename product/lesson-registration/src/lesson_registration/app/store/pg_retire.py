"""RB-03 stage 8: lesson retirement (A26 impact, A27 retirement) and access revocation (A30) on PostgreSQL.

Logical retirement only. Nothing is physically purged and nothing external is deleted: the stored copies,
bindings, accepted-work evidence and results stay as they are; the parent lesson just stops being usable
for ordinary management. ACTIVE -> DELETED directly, or ACTIVE -> DELETING only while accepted work of the
lesson is still unfinished; DELETING becomes DELETED as soon as that work has ended (see ``settle_lesson``).
Accepted work is an affected reference, never a blocker, and is never cancelled. Unaccepted preparation of
the lesson is ended and its not yet accepted authentication is blocked. Lock order is the shared one:
accounts, command, lesson, works. A30 is a safety fence and deliberately takes no lesson lock.
"""
from hashlib import sha256
import json
from uuid import uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from .pg_lessons import _int, _key as _bounded_key
from .pg_works import _owner_uuid, _shape, _uuid

_RUNNING = ("ACCEPTED", "EXECUTING", "VERIFYING")


def _key(value):
    return _bounded_key(value, 256)


def unfinished_accepted(conn, owner, lesson_id):
    """True while any accepted goal of the lesson has not ended."""
    for row in conn.execute("SELECT current_state FROM works WHERE owner_id=%s AND lesson_id=%s AND "
                            "accepted_at IS NOT NULL", (owner, lesson_id)).fetchall():
        if any(s["phase"] in _RUNNING for s in row["current_state"].values()):
            return True
    return False


def settle_lesson(conn, owner, lesson_id):
    """DELETING -> DELETED once no accepted goal is unfinished. The caller holds the lesson lock."""
    row = conn.execute("SELECT lifecycle FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                       (owner, lesson_id)).fetchone()
    if row and row["lifecycle"] == "DELETING" and not unfinished_accepted(conn, owner, lesson_id):
        conn.execute("UPDATE lessons SET lifecycle='DELETED',updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                     (lesson_id,))
        return True
    return False


class PgRetire:
    def __init__(self, store, auth, environment="MOCK"):
        self.store, self.auth, self.environment = store, auth, environment

    # ---- impact ----------------------------------------------------------
    @staticmethod
    def _impact(conn, owner, lesson):
        lesson_id = str(lesson["lesson_id"])
        refs = []
        copies = lesson["copies"]
        if "LATEST" in copies:
            refs.append({"kind": "LATEST", "ref": lesson_id, "revision": lesson["latest_change_no"]})
        if "DRAFT" in copies:
            refs.append({"kind": "DRAFT", "ref": copies["DRAFT"]["edit_id"], "lesson_id": lesson_id,
                         "generation": lesson["draft_generation"]})
        if "APPLIED" in copies:
            refs.append({"kind": "APPLIED", "ref": lesson_id})
        for work in conn.execute("SELECT work_id,accepted_at,selection,current_state FROM works WHERE "
                                 "owner_id=%s AND lesson_id=%s ORDER BY work_id", (owner, lesson["lesson_id"])
                                 ).fetchall():
            work_id = str(work["work_id"])
            refs.append({"kind": "WORK", "ref": work_id})
            for goal_id, state in sorted(work["current_state"].items()):
                refs.append({"kind": "GOAL", "ref": goal_id, "work_id": work_id})
                for effect in state.get("effects", []):
                    if effect["result"] in ("UNDETERMINED", "UNKNOWN"):
                        refs.append({"kind": "EFFECT", "ref": effect["effect_id"], "work_id": work_id,
                                     "goal_id": goal_id})
            for access in conn.execute(
                    "SELECT access_id,generation FROM access_contexts WHERE owner_id=%s AND blocked_at IS NULL "
                    "AND context_key LIKE %s ORDER BY access_id, generation",
                    (owner, f"work:{work_id}:%")).fetchall():
                refs.append({"kind": "ACCESS", "ref": str(access["access_id"]), "generation": access["generation"]})
        for target in conn.execute("SELECT target_id,binding_token,kind FROM external_targets WHERE owner_id=%s AND "
                                   "lesson_id=%s ORDER BY target_id", (owner, lesson["lesson_id"])).fetchall():
            refs.append({"kind": "BINDING", "ref": str(target["binding_token"]), "lesson_id": lesson_id,
                         "target_id": str(target["target_id"]), "scope_path": "/" + target["kind"].lower()})
        refs.sort(key=lambda r: json.dumps(r, sort_keys=True))
        token = sha256(json.dumps({"owner": str(owner), "op": "LESSON_RETIRE", "lesson": lesson_id,
                                   "refs": refs}, sort_keys=True).encode()).hexdigest()
        return {"impact_ref": token, "affected_refs": refs, "blockers": [], "operation": "LESSON_RETIRE",
                "subject": {"kind": "LESSON", "ref": lesson_id}}

    def deletion_impact(self, owner, lesson_id):
        """A26: stored-only, read-only. Active lesson -> impact; DELETING/DELETED -> minimal status."""
        lesson_id = _uuid(lesson_id, "lesson_id")
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            lesson = conn.execute("SELECT * FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                                  (owner, lesson_id)).fetchone()
            if lesson is None:
                raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
            if lesson["lifecycle"] == "ACTIVE":
                return self._impact(conn, owner, lesson)
            status = {"lesson_id": lesson_id, "lifecycle": lesson["lifecycle"]}
            if lesson["lifecycle"] == "DELETING":
                status["reason_code"] = "ACCEPTED_WORK_IN_PROGRESS"
            return status

    # ---- A27 ---------------------------------------------------------------
    def retire(self, owner, lesson_id, body):
        lesson_id = _uuid(lesson_id, "lesson_id")
        body = _shape(body, {"request_key", "impact_ref", "approved", "base_revision"},
                      ("request_key", "impact_ref", "approved", "base_revision"))
        key, base = _key(body["request_key"]), _int(body["base_revision"])
        if body["approved"] is not True or not isinstance(body["impact_ref"], str) or not body["impact_ref"]:
            raise AppError("INVALID_REQUEST", "관리 종료 승인 내용을 확인해 주세요.")
        owner = _owner_uuid(owner)

        def operation(conn):
            lesson = self.store.require_lesson(conn, owner, lesson_id)  # lesson first, shared order
            if lesson["lifecycle"] != "ACTIVE":
                raise AppError("INVALID_PHASE", "이미 관리가 종료된 레슨입니다.")
            if lesson["latest_change_no"] != base:
                raise AppError("STALE_REVISION", "레슨 최신본이 바뀌었습니다.",
                               current_revision=lesson["latest_change_no"])
            if self._impact(conn, owner, lesson)["impact_ref"] != body["impact_ref"]:
                raise AppError("APPROVAL_INVALID", "영향 범위가 바뀌었습니다. 다시 확인해 주세요.")
            self._end_unaccepted(conn, owner, lesson_id)
            lifecycle = "DELETING" if unfinished_accepted(conn, owner, lesson_id) else "DELETED"
            conn.execute("UPDATE lessons SET lifecycle=%s,updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                         (lifecycle, lesson_id))
            return {"lesson_id": lesson_id}

        outcome = self.store.execute_command(owner, "LESSON_RETIRE", key, body, {"lesson_id": lesson_id},
                                             operation, stamp=True)
        if outcome["state"] == "reserved":
            return {"command_id": str(outcome["command_id"]), "state": "RESERVED"}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        return outcome["receipt"], 200

    @staticmethod
    def _end_unaccepted(conn, owner, lesson_id):
        """Unaccepted preparation ends and its work-scoped authentication is blocked; accepted work is untouched."""
        for work in conn.execute("SELECT * FROM works WHERE owner_id=%s AND lesson_id=%s AND accepted_at IS NULL "
                                 "ORDER BY work_id FOR UPDATE", (owner, lesson_id)).fetchall():
            goals, changed = json.loads(json.dumps(work["selection"]["goals"])), False
            for goal in goals:
                if goal["phase"] == "PREPARING":
                    goal["phase"], goal["disposition"] = "ENDED", "EXCLUDED"
                    goal["prep"] = {"answers": goal["prep"]["answers"], "ended": True}
                    changed = True
            if changed:
                conn.execute("UPDATE works SET selection=%s,selection_change_no=%s,updated_at=CURRENT_TIMESTAMP "
                             "WHERE work_id=%s", (Jsonb({"goals": goals}), work["selection_change_no"] + 1,
                                                  work["work_id"]))
            conn.execute(
                "UPDATE access_contexts SET blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,cleanup_state="
                "COALESCE(cleanup_state,'PENDING'),scope=scope||'{\"auth_phase\":\"BLOCKED\","
                "\"reason_code\":\"LESSON_RETIRED\"}'::jsonb WHERE owner_id=%s AND blocked_at IS NULL "
                "AND context_key LIKE %s", (owner, f"work:{work['work_id']}:%"))

    # ---- A30 ---------------------------------------------------------------
    def revoke(self, owner, access_id, body):
        """Safety fence: blocks the exact access generation at once; no lesson lock, no deletion gate."""
        access_id = _uuid(access_id, "access_id")
        body = _shape(body, {"generation", "request_key"}, ("generation", "request_key"))
        generation, key = _int(body["generation"], 1), _key(body["request_key"])
        owner = _owner_uuid(owner)

        def operation(conn):
            row = conn.execute("SELECT * FROM access_contexts WHERE owner_id=%s AND access_id=%s AND "
                               "generation=%s FOR UPDATE", (owner, access_id, generation)).fetchone()
            if row is None:
                raise AppError("NOT_FOUND", "접근 정보를 찾을 수 없습니다.")
            if row["blocked_at"] is None:
                scope = {**row["scope"], "auth_phase": "BLOCKED", "reason_code": "ACCESS_REVOKED",
                         "grant_hash": None}
                conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,"
                             "cleanup_state=COALESCE(cleanup_state,'PENDING') WHERE access_id=%s",
                             (Jsonb(scope), access_id))
            return {"access_id": str(access_id), "generation": generation}

        outcome = self.store.execute_command(owner, "ACCESS_REVOKE", key, body, {"access_id": str(access_id)},
                                             operation, stamp=True)
        if outcome["state"] == "reserved":
            return {"command_id": str(outcome["command_id"]), "state": "RESERVED"}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        self.auth.revoke_retained_auth_state(owner, access_id, generation)
        return outcome["receipt"], 200
