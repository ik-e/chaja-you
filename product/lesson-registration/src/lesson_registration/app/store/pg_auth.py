"""RB-03 stage 6a: access contexts and authentication on PostgreSQL (W03: OPEN, FINISH, REFRESH, CLOSE, STATUS).

R05 plugs in through an injected, MOCK-only runtime port (I3). Provider/runtime calls happen outside the
database transaction; the transaction only records the outcome under the exact access_id and generation.
  runtime.open(request)   -> {} (starts a human viewer session for the exact scope; no credentials)
  runtime.verify(request) -> {"outcome": "VERIFIED"|"BLOCKED"|"UNKNOWN", "native_account_key": str|None,
                              "identity_evidence_id": uuid, "account_hint": str|None,
                              "session_usage": "USABLE"|"UNUSABLE", "permission": "GRANTED"|"DENIED"|
                              "NOT_APPLICABLE", "reason_code": str|None}
Viewer grants are one-use, opaque and memory-only: only a SHA-256 of the grant is stored, the plain value is
returned once by a fresh OPEN/REFRESH and never appears in a receipt, history or log.
Lock order matches the rest of R03: accounts, command, lesson, work, then the access row.
"""
from datetime import datetime
import hmac
import json
import secrets
from hashlib import sha256
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from .pg_works import _owner_uuid, _shape, _uuid
from .pg_lessons import _int
from .pg_lessons import _key as _bounded_key


def _key(value):
    return _bounded_key(value, 256)

SESSION_MINUTES = 15
GRANT_MINUTES = 5


def _ts(value):
    return value.isoformat().replace("+00:00", "Z")


class PgAuth:
    def __init__(self, store, runtime, environment="MOCK", *, demo_retention=False):
        self.store, self.runtime, self.environment = store, runtime, environment
        self.demo_retention = demo_retention and environment == "MOCK"

    # ---- projection ----------------------------------------------------
    def _view(self, row, now):
        scope = row["scope"]
        phase = scope["auth_phase"]
        blocked = row["blocked_at"] is not None or phase in ("CLOSED", "BLOCKED")
        expired = row["expires_at"] <= now
        permission = scope.get("permission", "UNVERIFIED")
        check = scope.get("account_check", "UNVERIFIED")
        usable = (phase == "VERIFIED" and row["session_usage"] == "USABLE" and not blocked and not expired
                  and permission in ("GRANTED", "NOT_APPLICABLE") and check in ("MATCHED", "NOT_SPECIFIED"))
        access = {"availability": "USABLE" if usable else ("UNUSABLE" if blocked or expired else "UNVERIFIED"),
                  "access_id": str(row["access_id"]), "generation": row["generation"],
                  "account_check": check, "permission": permission,
                  "access_block": "BLOCKED" if blocked else "UNBLOCKED",
                  "cleanup": row["cleanup_state"] or "NOT_STARTED",
                  "session_usage": "UNUSABLE" if expired and row["session_usage"] == "USABLE" else row["session_usage"]}
        if row["cleanup_state"] == "PENDING" and scope.get("cleanup_issue") in ("FAILED", "UNKNOWN"):
            access["cleanup_issue"] = scope["cleanup_issue"]
        view = {"access_id": str(row["access_id"]), "generation": row["generation"], "state": phase,
                "access": access}
        if row["verified_account_id"] is not None:
            view["verified_account_id"] = str(row["verified_account_id"])
        for key in ("reason_code", "identity_evidence_id", "account_hint"):
            if scope.get(key):
                view[key] = scope[key]
        return view

    def _now(self, conn):
        return conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]

    def _row(self, conn, owner, access_id, generation=None, lock=False):
        row = conn.execute("SELECT * FROM access_contexts WHERE owner_id=%s AND access_id=%s"
                           + (" FOR UPDATE" if lock else ""), (owner, access_id)).fetchone()
        if row is None or (generation is not None and row["generation"] != generation):
            raise AppError("NOT_FOUND", "접근 정보를 찾을 수 없습니다.")
        return row

    def _lock_lesson_of(self, conn, owner, scope):
        """Lesson first (shared order). Returns the lesson lifecycle, or None for a lesson-free scope."""
        if scope.get("work_id") is None:
            return None
        head = conn.execute("SELECT lesson_id FROM works WHERE owner_id=%s AND work_id=%s",
                            (owner, scope["work_id"])).fetchone()
        if head is None or head["lesson_id"] is None:
            return None
        return self.store.require_lesson(conn, owner, head["lesson_id"])["lifecycle"]

    # ---- W03 -----------------------------------------------------------
    def authenticate(self, owner, body):
        action = body.get("action") if isinstance(body, dict) else None
        if action == "STATUS":
            _shape(body, {"action", "access_id", "generation"}, ("action", "access_id", "generation"))
            return self.status(owner, body["access_id"], body["generation"]), 200
        if action == "OPEN":
            _shape(body, {"action", "scope", "request_key"}, ("action", "scope", "request_key"))
            return self._open(owner, body)
        if action in ("FINISH", "REFRESH", "CLOSE"):
            _shape(body, {"action", "access_id", "generation", "request_key"},
                   ("action", "access_id", "generation", "request_key"))
            return self._exact(owner, body, action)
        raise AppError("INVALID_REQUEST", "인증 동작을 확인해 주세요.")

    def status(self, owner, access_id, generation):
        access_id, generation = _uuid(access_id, "access_id"), _int(generation, 1)
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation)
            return {"action": "STATUS", "current": self._current_view(conn, row)}

    def _current_view(self, conn, row):
        current = self._view(row, self._now(conn))
        if current["access"]["availability"] == "USABLE":
            try:
                self._require_reuse_source(conn, row)
            except AppError:
                current["access"].update(availability="UNUSABLE", session_usage="UNUSABLE")
        return current

    @staticmethod
    def _retention_view(row, now):
        return {"access_id": str(row["access_id"]), "generation": row["generation"],
                "retained": row["scope"].get("retained_auth_status") == "RETAINED"
                and row["expires_at"] > now and row["blocked_at"] is None,
                "expires_at": _ts(row["expires_at"])}

    def retain_auth_state(self, owner, access_id, body):
        """Explicit v2 consent; private locator publication uses the existing access scope JSON."""
        _shape(body, {"generation", "consent"}, ("generation", "consent"))
        if body["consent"] != "RETAIN_SYNTHETIC_AUTH":
            raise AppError("INVALID_REQUEST", "합성 인증 정보 보존 동의를 확인해 주세요.")
        owner, access_id = _owner_uuid(owner), _uuid(access_id, "access_id")
        generation = _int(body["generation"], 1)
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation)
            now = self._now(conn)
            if row["scope"].get("retained_auth_status") == "RETAINED":
                return self._retention_view(row, now), 200
            access = self._view(row, now)["access"]
            if (row["scope"].get("auth_phase") != "VERIFIED" or row["blocked_at"] is not None
                    or row["expires_at"] <= now or access["availability"] != "USABLE"
                    or not row["scope"].get("verified_native_account_key")
                    or row["scope"].get("retained_auth_source")):
                raise AppError("AUTH_REQUIRED", "현재 인증된 합성 계정만 보존할 수 있습니다.")
            if row["environment"] != "MOCK" or row["scope"].get("purpose") != "WORK_GOAL":
                raise AppError("PERMISSION_DENIED", "이 합성 작업 범위는 인증 보존을 지원하지 않습니다.")
            request = {"access_id": str(access_id), "generation": generation,
                       "owner_id": str(owner), "runtime_owner_ref": str(access_id),
                       "platform_id": row["platform_id"], "environment": row["environment"],
                       "account_ref": row["scope"]["verified_native_account_key"],
                       "consent_ref": str(uuid4()), "consented": True,
                       "ttl_seconds": max(1, min(900, int((row["expires_at"] - now).total_seconds())))}
        retain = getattr(self.runtime, "retain_state", None)
        if not callable(retain):
            raise AppError("RUNTIME_ERROR", "현재 실행기는 인증 보존을 지원하지 않습니다.")
        state_ref = retain(request)
        try:
            discard_new = False
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                row = self._row(conn, owner, access_id, generation, lock=True)
                now = self._now(conn)
                if (row["blocked_at"] is not None or row["expires_at"] <= now
                        or row["scope"].get("auth_phase") != "VERIFIED"
                        or row["scope"].get("verified_native_account_key") != request["account_ref"]):
                    raise AppError("AUTH_REQUIRED", "보존 중 인증 범위가 변경됐습니다.")
                if row["scope"].get("retained_auth_status") == "RETAINED":
                    existing = self._retention_view(row, now)
                    discard_new = True
                else:
                    scope = {**row["scope"], "retained_auth_status": "RETAINED",
                             "retained_auth_state_ref": state_ref,
                             "retained_auth_consent_ref": request["consent_ref"],
                             "retained_auth_at": _ts(now)}
                    conn.execute("UPDATE access_contexts SET scope=%s WHERE access_id=%s",
                                 (Jsonb(scope), access_id))
                    row = self._row(conn, owner, access_id, generation)
                    existing = self._retention_view(row, now)
            if discard_new:
                cleanup = getattr(self.runtime, "revoke_state", None)
                if callable(cleanup):
                    cleanup({"state_ref": state_ref, "owner_id": str(owner),
                             "runtime_owner_ref": str(access_id)})
            return existing, 200
        except Exception:
            try:
                cleanup = getattr(self.runtime, "revoke_state", None)
                if callable(cleanup):
                    cleanup({"state_ref": state_ref, "owner_id": str(owner),
                             "runtime_owner_ref": str(access_id)})
            except Exception:
                pass
            raise

    def retained_auth_status(self, owner, access_id, generation):
        access_id, generation = _uuid(access_id, "access_id"), _int(generation, 1)
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation)
            return self._retention_view(row, self._now(conn))

    def retained_auth_binding(self, access_id, generation, *, effect=True):
        """Trusted R05-only read of private locator; never used by a public response projection."""
        access_id, generation = _uuid(access_id, "access_id"), _int(generation, 1)
        with self.store.transaction() as conn:
            head = conn.execute("SELECT owner_id FROM access_contexts WHERE access_id=%s AND generation=%s",
                                (access_id, generation)).fetchone()
            if head is None:
                raise AppError("NOT_FOUND", "접근 정보를 찾을 수 없습니다.")
            owner = self.store.require_owner(conn, head["owner_id"])
        self.verify_permit(owner, access_id, generation, effect=effect)
        with self.store.transaction() as conn:
            row = self._row(conn, owner, access_id, generation)
            scope = row["scope"]
            if (scope.get("retained_auth_status") != "RETAINED"
                    or not scope.get("retained_auth_state_ref")
                    or not scope.get("verified_native_account_key")):
                raise AppError("AUTH_REQUIRED", "보존된 합성 인증을 찾을 수 없습니다.")
            return {"owner_id": str(owner), "access_id": str(access_id), "generation": generation,
                    "platform_id": row["platform_id"], "environment": row["environment"],
                    "account_ref": scope["verified_native_account_key"],
                    "state_ref": scope["retained_auth_state_ref"]}

    def revoke_retained_auth_state(self, owner, access_id, generation):
        owner, access_id = _owner_uuid(owner), _uuid(access_id, "access_id")
        generation = _int(generation, 1)
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation, lock=True)
            state_ref = row["scope"].get("retained_auth_state_ref")
            if not state_ref:
                return False
        revoke = getattr(self.runtime, "revoke_state", None)
        if not callable(revoke):
            raise AppError("RUNTIME_ERROR", "현재 실행기는 인증 보존 철회를 지원하지 않습니다.")
        revoke({"state_ref": state_ref, "owner_id": str(owner), "runtime_owner_ref": str(access_id)})
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation, lock=True)
            scope = dict(row["scope"])
            scope.pop("retained_auth_state_ref", None)
            scope.pop("retained_auth_consent_ref", None)
            scope.update(retained_auth_status="REVOKED", auth_phase="BLOCKED", grant_hash=None,
                         reason_code="AUTH_RETENTION_REVOKED")
            conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=COALESCE(blocked_at,CURRENT_TIMESTAMP),"
                         "session_usage=NULL,cleanup_state=COALESCE(cleanup_state,'PENDING') WHERE access_id=%s",
                         (Jsonb(scope), access_id))
        return True

    def _respond(self, outcome, action, owner, access_id=None, generation=None, grant=None):
        if outcome["state"] == "reserved":
            return {"action": action, "receipt": {"command_id": str(outcome["command_id"]),
                                                  "state": "RESERVED"}}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        receipt = outcome["receipt"]
        view = {"action": action, "receipt": receipt}
        try:
            with self.store.transaction() as conn:
                owner = self.store.require_owner(conn, owner)
                row = self._row(conn, owner, receipt["access_id"], receipt["generation"])
                view["current"] = self._current_view(conn, row)
        except AppError:
            pass  # the immutable receipt stands without a current projection
        if (grant is not None and not outcome["replayed"]
                and view.get("current", {}).get("state") == "HUMAN"):
            view["grant"] = grant
        return view, 200

    def _replayed(self, owner, kind, key):
        try:
            self.store.command_result(owner, kind, key)
            return True
        except AppError as exc:
            if exc.code != "NOT_FOUND":
                raise
            return False

    def _scope_checks(self, conn, owner, scope):
        """Validate an OPEN scope under the lesson and work locks. Returns row data for the new context."""
        purpose = scope.get("purpose")
        if purpose == "ACCOUNT_LINK":
            _shape(scope, {"purpose", "platform_id", "environment", "expected_account_id"},
                   ("purpose", "platform_id", "environment"))
            if scope["environment"] != self.environment:
                raise AppError("INVALID_REQUEST", "이 환경에서는 사용할 수 없는 실행 환경입니다.")
            expected = scope.get("expected_account_id")
            if expected is not None:
                expected = _uuid(expected, "expected_account_id")
                account = conn.execute("SELECT platform_id,link_state,environment FROM external_accounts WHERE "
                                       "owner_id=%s AND external_account_id=%s FOR SHARE",
                                       (owner, expected)).fetchone()
                if account is None:
                    raise AppError("NOT_FOUND", "연결된 계정을 찾을 수 없습니다.")
                if (account["platform_id"] != scope["platform_id"] or account["link_state"] != "LINKED"
                        or account["environment"] != self.environment):
                    raise AppError("ACCOUNT_MISMATCH", "선택한 계정은 이 플랫폼에 사용할 수 없습니다.")
            key = f"link:{scope['platform_id']}:{expected or '-'}"
            return {"platform_id": scope["platform_id"], "context_key": key, "expected": expected,
                    "scope": {"purpose": purpose}}
        if purpose != "WORK_GOAL":
            raise AppError("INVALID_REQUEST", "인증 범위를 확인해 주세요.")
        _shape(scope, {"purpose", "work_id", "goal_id", "expected_selection_change_no", "prep_token"},
               ("purpose", "work_id", "goal_id", "expected_selection_change_no"))
        work_id, goal_id = _uuid(scope["work_id"], "work_id"), _uuid(scope["goal_id"], "goal_id")
        expected_no = _int(scope["expected_selection_change_no"])
        head = conn.execute("SELECT lesson_id FROM works WHERE owner_id=%s AND work_id=%s",
                            (owner, work_id)).fetchone()
        if head is None:
            raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
        if head["lesson_id"] is not None:
            lesson = self.store.require_lesson(conn, owner, head["lesson_id"])
            if lesson["lifecycle"] != "ACTIVE":
                raise AppError("INVALID_PHASE", "관리가 종료된 레슨에는 새 인증을 열 수 없습니다.")
        work = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR SHARE",
                            (owner, work_id)).fetchone()
        if work["accepted_at"] is not None:
            raise AppError("INVALID_PHASE", "수락된 업무의 인증은 이 경로로 새로 열 수 없습니다.")
        if work["selection_change_no"] != expected_no:
            raise AppError("STALE_REVISION", "선택 내용이 바뀌었습니다.", current_revision=work["selection_change_no"])
        goal = next((g for g in work["selection"]["goals"] if g["goal_id"] == goal_id), None)
        if goal is None:
            raise AppError("NOT_FOUND", "목표를 찾을 수 없습니다.")
        if goal["phase"] != "PREPARING" or goal["disposition"] != "SELECTED":
            raise AppError("INVALID_PHASE", "선택된 준비 중 목표만 인증할 수 있습니다.")
        if "prep_token" in scope and _uuid(scope["prep_token"], "prep_token") != goal["prep"]["prep_token"]:
            raise AppError("STALE_REVISION", "준비 내용이 바뀌었습니다. 다시 확인해 주세요.")
        account = goal["intent"].get("external_account_id")
        if account is None:
            raise AppError("VALIDATION_FAILED", "이 목표는 인증이 필요하지 않습니다.",
                           issues=[{"code": "AUTH_NOT_REQUIRED"}])
        return {"platform_id": goal["intent"]["platform_id"], "context_key": f"work:{work_id}:{goal_id}",
                "expected": account, "scope": {"purpose": purpose, "work_id": work_id, "goal_id": goal_id,
                                               "selection_change_no": expected_no,
                                               "operation": goal["intent"]["operation"]}}

    def _open(self, owner, body):
        key = _key(body["request_key"])
        scope = body["scope"]
        if not isinstance(scope, dict):
            raise AppError("INVALID_REQUEST", "인증 범위를 확인해 주세요.")
        owner = _owner_uuid(owner)
        if not self._replayed(owner, "AUTH_OPEN", key):
            self.runtime.open({"scope": scope})  # viewer session only; no credentials, outside any lock
        issued = {}

        def operation(conn):
            info = self._scope_checks(conn, owner, scope)
            conn.execute(
                "UPDATE access_contexts SET blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,cleanup_state="
                "COALESCE(cleanup_state,'PENDING'),scope=scope||'{\"auth_phase\":\"CLOSED\"}'::jsonb "
                "WHERE owner_id=%s AND environment=%s AND platform_id=%s AND context_key=%s "
                "AND blocked_at IS NULL", (owner, self.environment, info["platform_id"], info["context_key"]))
            generation = conn.execute(
                "SELECT COALESCE(MAX(generation),0)+1 AS g FROM access_contexts WHERE owner_id=%s AND "
                "environment=%s AND platform_id=%s AND context_key=%s",
                (owner, self.environment, info["platform_id"], info["context_key"])).fetchone()["g"]
            access_id = uuid4()
            grant = self._new_grant(conn, generation)
            issued.update(grant["public"])
            stored = {**info["scope"], "auth_phase": "HUMAN", "permission": "UNVERIFIED",
                      "account_check": "NOT_SPECIFIED" if info["expected"] is None else "UNVERIFIED",
                      "grant_hash": grant["hash"], "grant_expires_at": grant["public"]["expires_at"]}
            conn.execute(
                "INSERT INTO access_contexts(access_id,owner_id,platform_id,environment,context_key,generation,"
                "expected_account_id,scope,expires_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,"
                "CURRENT_TIMESTAMP + make_interval(mins => %s))",
                (access_id, owner, info["platform_id"], self.environment, info["context_key"], generation,
                 info["expected"], Jsonb(stored), SESSION_MINUTES))
            return {"access_id": str(access_id), "generation": generation}

        outcome = self.store.execute_command(owner, "AUTH_OPEN", key, {"action": "OPEN", "scope": scope},
                                             {"scope": scope}, operation, stamp=True)
        if issued and self.demo_retention and self._try_reuse(owner, scope, outcome["receipt"]):
            issued.clear()
        return self._respond(outcome, "OPEN", owner, grant=issued or None)

    def _retained_source(self, conn, target, *, source_id=None):
        """Find consent for the exact linked MOCK account, separate from the new work access."""
        rows = conn.execute(
            "SELECT a.* FROM access_contexts a JOIN external_accounts e "
            "ON e.owner_id=a.owner_id AND e.external_account_id=a.verified_account_id "
            "WHERE a.owner_id=%s AND a.platform_id='PL01' AND a.environment='MOCK' "
            "AND a.verified_account_id=%s AND a.access_id<>%s "
            "AND e.platform_id=a.platform_id AND e.environment=a.environment AND e.link_state='LINKED' "
            "AND e.native_account_key=a.scope->>'verified_native_account_key' "
            "AND a.blocked_at IS NULL AND a.expires_at>CURRENT_TIMESTAMP "
            "AND a.scope->>'retained_auth_status'='RETAINED' "
            "AND a.scope->>'auth_phase'='VERIFIED' AND a.scope->>'permission'='GRANTED' "
            "AND a.scope->>'operation'='REGISTER' AND a.scope->>'retained_auth_state_ref' IS NOT NULL "
            "AND (%s::uuid IS NULL OR a.access_id=%s::uuid) "
            "ORDER BY a.scope->>'retained_auth_at' DESC, a.access_id LIMIT 1 FOR SHARE OF a,e",
            (target["owner_id"], target["expected_account_id"], target["access_id"], source_id, source_id))
        return rows.fetchone()

    def _try_reuse(self, owner, scope, receipt):
        restore = getattr(self.runtime, "restore_for_work", None)
        if not callable(restore) or scope.get("purpose") != "WORK_GOAL":
            return False
        access_id, generation = receipt["access_id"], receipt["generation"]
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation)
            if row["platform_id"] != "PL01" or row["scope"].get("operation") != "REGISTER":
                return False
            source = self._retained_source(conn, row)
            if source is None:
                return False
            grant_hash = row["scope"]["grant_hash"]
            request = {"access_id": access_id, "generation": generation, "owner_id": str(owner),
                       "expected_account_id": str(row["expected_account_id"]),
                       "account_ref": source["scope"]["verified_native_account_key"],
                       "state_ref": source["scope"]["retained_auth_state_ref"]}
        try:
            verified = restore(request)
        except AppError:
            return False  # A missing or invalid synthetic session follows the existing human login path.
        keep = False
        try:
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                self._scope_checks(conn, owner, scope)
                row = self._row(conn, owner, access_id, generation, lock=True)
                now = self._now(conn)
                current = self._retained_source(conn, row, source_id=source["access_id"])
                if (row["blocked_at"] is not None or row["expires_at"] <= now
                        or row["scope"]["auth_phase"] != "HUMAN" or row["scope"].get("grant_hash") != grant_hash
                        or current is None or current["scope"]["retained_auth_state_ref"] != request["state_ref"]):
                    return False
                self._finish(conn, owner, row, {**row["scope"],
                             "retained_auth_source": str(source["access_id"])}, verified)
                conn.execute("UPDATE access_contexts SET expires_at=LEAST(expires_at,%s) WHERE access_id=%s",
                             (current["expires_at"], access_id))
            keep = True
            return True
        except AppError:
            return False
        finally:
            if not keep:
                self.runtime.discard_session(access_id, generation)

    def _require_reuse_source(self, conn, row):
        source_id = row["scope"].get("retained_auth_source")
        if source_id and self._retained_source(conn, row, source_id=source_id) is None:
            raise AppError("AUTH_REQUIRED", "보존된 합성 인증이 만료됐거나 철회됐습니다.")

    def dispose_demo_work(self, owner, work_id, goal_ids):
        """Dispose the live browser after judgement, preserving only explicitly retained encrypted state."""
        dispose = getattr(self.runtime, "discard_session", None)
        if not self.demo_retention or not callable(dispose) or not goal_ids:
            return
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            state = conn.execute("SELECT current_state FROM works WHERE owner_id=%s AND work_id=%s",
                                 (owner, work_id)).fetchone()["current_state"]
        for goal_id in goal_ids:
            goal = state.get(goal_id, {})
            access = goal.get("access")
            if goal.get("phase") != "ENDED" or not access:
                continue
            access_id, generation = access["access_id"], access["generation"]
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                row = self._row(conn, owner, access_id, generation, lock=True)
                retained = row["scope"].get("retained_auth_status") == "RETAINED"
                disposed = row["cleanup_state"] == "DISPOSED"
                if not retained and not disposed and row["blocked_at"] is None:
                    scope = {**row["scope"], "auth_phase": "CLOSED", "grant_hash": None}
                    conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=CURRENT_TIMESTAMP,"
                                 "session_usage=NULL,cleanup_state='PENDING' WHERE access_id=%s",
                                 (Jsonb(scope), access_id))
            if disposed:
                continue
            try:
                dispose(access_id, generation)
            except Exception:
                if not retained:
                    self.record_cleanup(owner, access_id, generation, "FAILED")
                raise
            if not retained:
                self.record_cleanup(owner, access_id, generation, "DISPOSED", str(uuid4()))

    def _new_grant(self, conn, generation):
        plain = secrets.token_urlsafe(32)
        expires = conn.execute("SELECT CURRENT_TIMESTAMP + make_interval(mins => %s) AS t",
                               (GRANT_MINUTES,)).fetchone()["t"]
        return {"hash": sha256(plain.encode()).hexdigest(),
                "public": {"viewer_grant": plain, "generation": generation, "expires_at": _ts(expires)}}

    def _exact(self, owner, body, action):
        access_id, generation = _uuid(body["access_id"], "access_id"), _int(body["generation"], 1)
        key = _key(body["request_key"])
        kind = f"AUTH_{action}"
        owner = _owner_uuid(owner)
        verified = None
        if action == "FINISH" and not self._replayed(owner, kind, key):
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                row = self._row(conn, owner, access_id, generation)
                if row["scope"]["auth_phase"] != "HUMAN":
                    raise AppError("INVALID_PHASE", "사용자 인증 단계가 아닙니다.")
                request = {"access_id": str(access_id), "generation": generation,
                           "platform_id": row["platform_id"], "environment": row["environment"],
                           "expected_account_id": None if row["expected_account_id"] is None else str(
                               row["expected_account_id"]),
                           "scope": {k: v for k, v in row["scope"].items() if k != "grant_hash"}}
            verified = self.runtime.verify(request)  # identity/session/permission check, outside any lock
            if verified.get("outcome") not in ("VERIFIED", "BLOCKED", "UNKNOWN"):
                raise AppError("RUNTIME_ERROR", "인증 확인 결과를 확인할 수 없습니다.")
        issued = {}

        def operation(conn):
            head = self._row(conn, owner, access_id, generation)
            lifecycle = self._lock_lesson_of(conn, owner, head["scope"])
            row = self._row(conn, owner, access_id, generation, lock=True)
            if action != "CLOSE" and lifecycle not in (None, "ACTIVE"):
                raise AppError("INVALID_PHASE", "관리가 종료된 레슨의 인증은 계속할 수 없습니다.")
            now = self._now(conn)
            scope, phase = dict(row["scope"]), row["scope"]["auth_phase"]
            if action == "CLOSE":
                if phase in ("CLOSED", "BLOCKED") or row["blocked_at"] is not None:
                    raise AppError("INVALID_PHASE", "이미 닫힌 인증입니다.")
                if self._used_by_accepted_goal(conn, owner, row["scope"]):
                    # closing a screen is not a revocation: accepted work keeps its access until A30 revokes it
                    raise AppError("INVALID_PHASE", "수락된 업무의 접근은 닫을 수 없습니다. 중단하려면 접근을 철회해 주세요.")
                scope.update(auth_phase="CLOSED", grant_hash=None)
                conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,"
                             "cleanup_state='PENDING' WHERE access_id=%s", (Jsonb(scope), access_id))
            else:
                if phase != "HUMAN" or row["blocked_at"] is not None or row["expires_at"] <= now:
                    raise AppError("INVALID_PHASE", "사용자 인증 단계가 아니거나 만료됐습니다.")
                if action == "REFRESH":  # rotate the one-use grant; the session is not extended
                    grant = self._new_grant(conn, generation)
                    issued.update(grant["public"])
                    scope.update(grant_hash=grant["hash"], grant_expires_at=grant["public"]["expires_at"])
                    conn.execute("UPDATE access_contexts SET scope=%s WHERE access_id=%s",
                                 (Jsonb(scope), access_id))
                else:
                    self._finish(conn, owner, row, scope, verified)
            return {"access_id": str(access_id), "generation": generation}

        outcome = self.store.execute_command(owner, kind, key, body, {"access_id": str(access_id)},
                                             operation, stamp=True)
        if action == "CLOSE" and outcome["state"] not in ("reserved", "expired"):
            self.revoke_retained_auth_state(owner, access_id, generation)
        return self._respond(outcome, action, owner, grant=issued or None)

    @staticmethod
    def _used_by_accepted_goal(conn, owner, scope):
        """True when the access belongs to a goal that has already been accepted (CLOSE is pre-start only)."""
        if scope.get("purpose") != "WORK_GOAL":
            return False
        work = conn.execute("SELECT current_state FROM works WHERE owner_id=%s AND work_id=%s",
                            (owner, scope["work_id"])).fetchone()
        return work is not None and scope["goal_id"] in work["current_state"]

    def _finish(self, conn, owner, row, scope, verified):
        """Record the independent verification: identity, session and goal permission are separate facts."""
        outcome = verified["outcome"]
        scope.update(grant_hash=None)  # human input is fenced before verification results apply
        account_id = None
        if outcome == "VERIFIED":
            check = "NOT_SPECIFIED"
            if row["expected_account_id"] is not None:
                expected = conn.execute("SELECT native_account_key FROM external_accounts WHERE owner_id=%s AND "
                                        "external_account_id=%s", (owner, row["expected_account_id"])).fetchone()
                if expected is not None and expected["native_account_key"] == verified.get("native_account_key"):
                    check, account_id = "MATCHED", row["expected_account_id"]
                else:
                    check, outcome = "MISMATCHED", "BLOCKED"
                    scope["reason_code"] = "ACCOUNT_MISMATCH"
            permission = verified.get("permission", "NOT_APPLICABLE")
            if row["scope"]["purpose"] != "WORK_GOAL":
                permission = "NOT_APPLICABLE"  # auth-only is never an effect permission
            elif row["scope"].get("operation") == "READ":
                permission = "GRANTED" if permission == "GRANTED" else (
                    "DENIED" if permission == "DENIED" else "NOT_APPLICABLE")
            elif permission != "GRANTED":
                permission = "DENIED" if permission == "DENIED" else "UNVERIFIED"
            scope.update(account_check=check, permission=permission,
                         identity_evidence_id=str(verified["identity_evidence_id"]))
            if verified.get("native_account_key"):
                scope["verified_native_account_key"] = str(verified["native_account_key"])
            if verified.get("account_hint"):
                scope["account_hint"] = verified["account_hint"][:200]
        if outcome == "VERIFIED":
            usage = verified.get("session_usage", "UNUSABLE")
            scope["auth_phase"] = "VERIFIED"
            conn.execute("UPDATE access_contexts SET scope=%s,session_usage=%s,verified_account_id=%s "
                         "WHERE access_id=%s", (Jsonb(scope), usage, account_id, row["access_id"]))
        else:
            scope.update(auth_phase="BLOCKED" if outcome == "BLOCKED" else "UNKNOWN")
            scope.setdefault("reason_code", verified.get("reason_code") or
                             ("AUTH_BLOCKED" if outcome == "BLOCKED" else "AUTH_UNKNOWN"))
            if outcome == "BLOCKED":
                conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,"
                             "cleanup_state='PENDING' WHERE access_id=%s", (Jsonb(scope), row["access_id"]))
            else:  # UNKNOWN is not usable and not blocked: nothing may use it until a new generation
                conn.execute("UPDATE access_contexts SET scope=%s,session_usage='UNUSABLE' WHERE access_id=%s",
                             (Jsonb(scope), row["access_id"]))

    # ---- protected use and revocation ----------------------------------
    def require_usable(self, conn, owner, platform_id, context_key, *, effect):
        """Return the exact current usable access row for a protected use, else raise a safe error.

        Newest generation of the context only; expired, blocked, unverified, wrong-account or (for an effect)
        not-permitted access never passes. Never extends or restores a session.
        """
        row = conn.execute(
            "SELECT * FROM access_contexts WHERE owner_id=%s AND environment=%s AND platform_id=%s "
            "AND context_key=%s ORDER BY generation DESC LIMIT 1 FOR SHARE",
            (owner, self.environment, platform_id, context_key)).fetchone()
        if row is None:
            raise AppError("AUTH_REQUIRED", "인증이 필요합니다.")
        view = self._view(row, self._now(conn))
        access = view["access"]
        live = (view["state"] == "VERIFIED" and access["session_usage"] == "USABLE"
                and access["access_block"] == "UNBLOCKED" and access["account_check"] in ("MATCHED", "NOT_SPECIFIED"))
        if live and effect and access["permission"] != "GRANTED":
            raise AppError("PERMISSION_DENIED", "이 작업을 실행할 권한이 확인되지 않았습니다.")
        if access["availability"] != "USABLE":
            raise AppError("AUTH_REQUIRED", "인증이 만료됐거나 사용할 수 없습니다.")
        self._require_reuse_source(conn, row)
        return row

    def record_cleanup(self, owner, access_id, generation, outcome, evidence_id=None):
        """R05 reports what became of the session cleanup of a BLOCKED access. Never changes the block.

        outcome DISPOSED needs a proof (evidence_id) and is final; PENDING, FAILED and UNKNOWN keep the cleanup
        open (FAILED and UNKNOWN are shown as ``cleanup_issue``). Reporting cleanup can never make a blocked or
        expired access usable again.
        """
        owner, access_id = _owner_uuid(owner), _uuid(access_id, "access_id")
        generation = _int(generation, 1)
        if outcome not in ("PENDING", "DISPOSED", "FAILED", "UNKNOWN"):
            raise AppError("INVALID_REQUEST", "정리 결과를 확인해 주세요.")
        proof = _uuid(evidence_id, "evidence_id") if evidence_id is not None else None
        if (outcome == "DISPOSED") != (proof is not None):
            raise AppError("INVALID_REQUEST", "정리 완료에는 근거가 필요하고, 다른 결과에는 근거를 둘 수 없습니다.")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, generation, lock=True)
            if row["blocked_at"] is None:
                raise AppError("INVALID_PHASE", "차단되지 않은 접근은 정리 결과를 기록할 수 없습니다.")
            if row["cleanup_state"] == "DISPOSED":
                if outcome == "DISPOSED" and str(row["cleanup_evidence_id"]) == proof:
                    return self._view(row, self._now(conn))  # same report again
                raise AppError("INVALID_PHASE", "이미 정리가 끝난 접근입니다.")
            scope = {k: v for k, v in row["scope"].items() if k != "cleanup_issue"}
            if outcome in ("FAILED", "UNKNOWN"):
                scope["cleanup_issue"] = outcome
            conn.execute("UPDATE access_contexts SET scope=%s,cleanup_state=%s,cleanup_evidence_id=%s "
                         "WHERE access_id=%s", (Jsonb(scope), "DISPOSED" if outcome == "DISPOSED" else "PENDING",
                                                proof, access_id))
            return self._view(self._row(conn, owner, access_id, generation), self._now(conn))

    def verify_permit(self, owner, access_id, generation, *, effect):
        """Read-only check R05 makes immediately before it sends. Raises when the access may no longer be used.

        Passing proves only that the access was usable at this instant; a revocation right after the check is
        an in-flight effect and stays UNKNOWN.
        """
        owner, access_id, generation = _owner_uuid(owner), _uuid(access_id, "access_id"), _int(generation, 1)
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = conn.execute("SELECT * FROM access_contexts WHERE owner_id=%s AND access_id=%s AND "
                               "generation=%s FOR SHARE", (owner, access_id, generation)).fetchone()
            if row is None:
                raise AppError("NOT_FOUND", "접근 정보를 찾을 수 없습니다.")
            access = self._view(row, self._now(conn))["access"]
            live = (row["scope"]["auth_phase"] == "VERIFIED" and access["session_usage"] == "USABLE"
                    and access["access_block"] == "UNBLOCKED"
                    and access["account_check"] in ("MATCHED", "NOT_SPECIFIED"))
            if live and effect and access["permission"] != "GRANTED":
                raise AppError("PERMISSION_DENIED", "이 작업을 실행할 권한이 확인되지 않았습니다.")
            if access["availability"] != "USABLE":
                raise AppError("AUTH_REQUIRED", "인증이 만료됐거나 사용할 수 없습니다.")
            self._require_reuse_source(conn, row)
            return {"permitted": True, "access_id": str(access_id), "generation": generation}

    def owns_access(self, owner, access_id, generation):
        """True only when this exact access (id and generation) belongs to this owner. Never raises.

        R05's viewer router asks it before it attaches a viewer for an owner the service already authenticated; an
        access of another owner, an unknown id or a different generation all answer False the same way."""
        try:
            owner, access_id, generation = _owner_uuid(owner), _uuid(access_id, "access_id"), _int(generation, 1)
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                return conn.execute("SELECT 1 FROM access_contexts WHERE owner_id=%s AND access_id=%s AND "
                                    "generation=%s", (owner, access_id, generation)).fetchone() is not None
        except AppError:
            return False

    def access_for_grant(self, owner, grant, generation):
        """The access this owner's viewer grant belongs to, or None. Never raises, never says why not.

        The contract binds a grant to its access on the server (ViewerGrant carries no access id), so the screen
        presents only the grant and its generation. Only a grant of this owner, in its human login phase, for this
        generation, not blocked and not expired matches; looking a grant up does not use it up (consume does)."""
        try:
            owner, generation = _owner_uuid(owner), _int(generation, 1)
            if not isinstance(grant, str) or not 16 <= len(grant) <= 256:
                return None
            digest = sha256(grant.encode()).hexdigest()
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                now = self._now(conn)
                rows = conn.execute(
                    "SELECT access_id, scope, expires_at FROM access_contexts WHERE owner_id=%s AND generation=%s "
                    "AND blocked_at IS NULL AND scope->>'auth_phase'='HUMAN' AND scope->>'grant_hash'=%s",
                    (owner, generation, digest)).fetchall()
                if len(rows) != 1 or rows[0]["expires_at"] <= now:
                    return None
                try:
                    if datetime.fromisoformat(rows[0]["scope"].get("grant_expires_at", "")) <= now:
                        return None
                except ValueError:
                    return None
                return str(rows[0]["access_id"])
        except AppError:
            return None

    def consume_viewer_grant(self, grant, access_id, generation):
        """R05's viewer asks whether the grant a screen presents is real. One use; every failure looks the same.

        The grant is a capability: the caller does not know the owner, so the access row names it. It passes only
        for the exact access_id and generation, while the access is still in its human login phase, not blocked,
        not past its session or grant time, and the grant matches the stored hash. Passing consumes it (a second
        presentation, a REFRESH-rotated older grant, a revoked or finished access all fail). The reason is never
        told to the caller, and nothing is changed on a failure.
        """
        def denied():
            return AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")
        try:
            access_id, generation = _uuid(access_id, "access_id"), _int(generation, 1)
        except AppError:
            raise denied() from None
        if not isinstance(grant, str) or not 16 <= len(grant) <= 256:
            raise denied()
        digest = sha256(grant.encode()).hexdigest()
        with self.store.transaction() as conn:
            head = conn.execute("SELECT owner_id FROM access_contexts WHERE access_id=%s AND generation=%s",
                                (access_id, generation)).fetchone()
            if head is None:
                raise denied()
            try:
                owner = self.store.require_owner(conn, head["owner_id"])  # accounts first: the shared lock order
            except AppError:
                raise denied() from None
            row = conn.execute("SELECT * FROM access_contexts WHERE owner_id=%s AND access_id=%s AND generation=%s "
                               "FOR UPDATE", (owner, access_id, generation)).fetchone()
            now = self._now(conn)
            scope = row["scope"] if row is not None else {}
            stored, until = scope.get("grant_hash"), scope.get("grant_expires_at")
            try:
                grant_open = until is not None and datetime.fromisoformat(until) > now
            except ValueError:
                grant_open = False
            if (row is None or row["blocked_at"] is not None or scope.get("auth_phase") != "HUMAN"
                    or row["expires_at"] <= now or not stored or not grant_open
                    or not hmac.compare_digest(stored, digest)):
                raise denied()
            conn.execute("UPDATE access_contexts SET scope=%s WHERE access_id=%s",
                         (Jsonb({**scope, "grant_hash": None}), access_id))
            return {"access_id": str(access_id), "generation": generation, "platform_id": row["platform_id"],
                    "environment": row["environment"],
                    "scope": {k: scope[k] for k in ("purpose", "work_id", "goal_id") if k in scope},
                    "session_expires_at": _ts(row["expires_at"])}

    def report_cleanup(self, access_id, generation, outcome, evidence_id=None):
        """R05's cleanup report without the owner: the access row names its owner (see record_cleanup)."""
        access_id = _uuid(access_id, "access_id")
        with self.store.transaction() as conn:
            head = conn.execute("SELECT owner_id FROM access_contexts WHERE access_id=%s", (access_id,)).fetchone()
        if head is None:
            raise AppError("NOT_FOUND", "접근 정보를 찾을 수 없습니다.")
        return self.record_cleanup(head["owner_id"], access_id, generation, outcome, evidence_id)

    def revoke(self, owner, access_id, reason_code="ACCESS_REVOKED"):
        """Immediate fence for lost rights, independent of any pending command. Idempotent."""
        owner, access_id = _owner_uuid(owner), _uuid(access_id, "access_id")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
            row = self._row(conn, owner, access_id, lock=True)
            if row["blocked_at"] is None:
                scope = {**row["scope"], "auth_phase": "BLOCKED", "reason_code": reason_code, "grant_hash": None}
                conn.execute("UPDATE access_contexts SET scope=%s,blocked_at=CURRENT_TIMESTAMP,session_usage=NULL,"
                             "cleanup_state=COALESCE(cleanup_state,'PENDING') WHERE access_id=%s",
                             (Jsonb(scope), access_id))
            return self._view(self._row(conn, owner, access_id), self._now(conn))
