"""RB-03 stage 4: work preparation on PostgreSQL (W01, W02, W05, W06).

Preparation only: no acceptance, no approval, no external effect. R02 plugs in through two ports,
both injected and both free of provider I/O:
  registry.resolve(platform_id, goal_key, operation) -> {"rule_ref": str, "information_required": bool}
      raises AppError("UNSUPPORTED_TARGET") for an unsupported goal.
  preparer.prepare({"intent", "rule", "latest", "answers", "prep_token", "alternative_ref"})
      -> {"review": ReviewView, "issues": [PreparationIssue], "answers_patch": InputFields | None}
Preparation runs outside the database lock; the transaction rechecks LATEST and the selection CAS.
Raw user answers are stored apart from the resolved result and are never dropped by a
preparation result; only an explicit inherit_fields removes a work-only answer.
"""
import base64
from hashlib import sha256
import json
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from ..r02_adapter import has_invalid_kmong_mock_title, has_unconfirmed_kmong_image_rights
from .pg_lessons import DraftBasisConflict  # noqa: F401  (shared typed conflict family)

_MAX = 9007199254740991
_OPS = {"REGISTER", "UPDATE", "DELETE", "READ"}
_PLATFORMS = {f"PL0{i}" for i in range(1, 8)}
_GOAL_KEYS = {"platform_id", "goal_key", "operation", "external_account_id", "target", "query"}


def _uuid(value, what):
    try:
        return str(UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        raise AppError("INVALID_REQUEST", f"{what} 형식을 확인해 주세요.") from None


def _owner_uuid(owner):
    try:
        return UUID(str(owner))
    except (ValueError, TypeError, AttributeError):
        raise AppError("UNAUTHENTICATED", "사용자 인증을 확인해 주세요.") from None


def write_history(conn, owner, kind, work_id, goal_id, view, proofs=(), correlation=None, detail=None, record_id=None):
    """Append one typed, safe history record. ``view`` holds exactly the HistoryItem fields A25 may show.

    ``correlation`` ties the record to an access and attempt; ``detail`` is stored beside the view and never shown.
    ``record_id`` lets a record name itself (an observation is its own evidence)."""
    record_id = record_id or uuid4()
    conn.execute(
        "INSERT INTO history(record_id,scope_kind,owner_ref,record_kind,source,scope,correlation,facts,proof_ids,"
        "retention_class,retention_policy_ref) VALUES (%s,'OWNER',%s,%s,%s,%s,%s,%s,%s::uuid[],'WORK_EVIDENCE',"
        "'R03-MOCK-WORK-EVIDENCE')",
        (record_id, owner, kind, Jsonb({"environment": "INTERNAL"}),
         Jsonb({"work_id": work_id, **({"goal_id": goal_id} if goal_id else {})}),
         Jsonb(correlation or {}), Jsonb({"view": view, **(detail or {})}), [str(p) for p in proofs]))
    return str(record_id)


def _shape(body, allowed, required=()):
    if not isinstance(body, dict) or set(body) - allowed or any(k not in body for k in required):
        raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
    return body


def _key(value):
    from .pg_lessons import _key
    return _key(value, 256)


def _intent(raw):
    raw = _shape(raw, _GOAL_KEYS, ("platform_id", "goal_key", "operation"))
    if raw["platform_id"] not in _PLATFORMS or raw["operation"] not in _OPS:
        raise AppError("INVALID_REQUEST", "플랫폼과 작업 종류를 확인해 주세요.")
    if not isinstance(raw["goal_key"], str) or not raw["goal_key"]:
        raise AppError("INVALID_REQUEST", "목표 키를 확인해 주세요.")
    if raw["operation"] == "READ":
        if "query" not in raw:
            raise AppError("INVALID_REQUEST", "조회 조건을 확인해 주세요.")
    elif "target" not in raw or "query" in raw:
        raise AppError("INVALID_REQUEST", "대상을 확인해 주세요.")
    out = dict(raw)
    if "external_account_id" in out:
        out["external_account_id"] = _uuid(out["external_account_id"], "external_account_id")
    return out


def _digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def scope_digest(work_id, environment, goal):
    """Exact server-derived scope digest: actor scope, goal, effects, impact, rule and consent requirements."""
    review = goal["prep"]["review"]
    return _digest({"work_id": work_id, "environment": environment, "goal_id": goal["goal_id"],
                    "intent": goal["intent"], "rule_ref": goal["prep"]["rule_ref"],
                    "effects": review["effects"], "shared_impact": review["shared_impact"],
                    "consents": review["consents"]})


def info_digest(goal):
    """Exact final typed information: user answers, planned values and the LATEST revision they came from."""
    return _digest({"answers": goal["prep"]["answers"], "values": goal["prep"]["review"]["values"],
                    "prepared": goal["prep"].get("prepared"),
                    "latest_revision": goal["prep"]["latest_revision"]})


def _with_basis(work_id, environment, goal):
    """Attach the approval basis only to a ready, eligible, approval-requiring review (v0.3 ReviewView)."""
    review = dict(goal["prep"]["review"])
    review.pop("basis", None)
    if review["scope_approval_required"] and review["ready"] and review["eligible"]:
        basis = {"scope_digest": scope_digest(work_id, environment, goal)}
        if review["information_required"]:
            basis.update(info_digest=info_digest(goal), prep_token=goal["prep"]["prep_token"])
        review["basis"] = basis
    goal["prep"]["review"] = review
    return goal


def _stored_answers(old, patch):
    merged = dict(old)
    for field, value in (patch or {}).items():
        if not isinstance(value, dict) or value.get("presence") not in ("VALUE", "CLEAR"):
            raise AppError("VALIDATION_FAILED", "입력값 형식을 확인해 주세요.",
                           issues=[{"code": "INVALID_ANSWER", "field_key": field}])
        merged[field] = value
    return merged


class PgWorks:
    def __init__(self, store, registry, preparer, environment="MOCK"):
        self.store, self.registry, self.preparer, self.environment = store, registry, preparer, environment

    # ---- preparation (outside any lock) --------------------------------
    def _prepare(self, goal, latest, answers, prep_token=None, alternative_ref=None, generation=1):
        rule = self.registry.resolve(goal["intent"]["platform_id"], goal["intent"]["goal_key"],
                                     goal["intent"]["operation"])
        issues = []
        if rule["information_required"] and latest is None:
            issues.append({"code": "LATEST_REQUIRED", "field_path": "/lesson_id", "blocking": True,
                           "gate": "INFORMATION"})
            result = {"review": self._blocked_review(rule, True), "issues": issues, "answers_patch": None}
        else:
            result = self.preparer.prepare({"intent": goal["intent"], "rule": rule, "latest": latest,
                                            "answers": answers, "prep_token": prep_token,
                                            "alternative_ref": alternative_ref, "prep_generation": generation})
        if not isinstance(result, dict) or "review" not in result or "issues" not in result:
            raise AppError("RUNTIME_ERROR", "정보 준비 결과를 확인할 수 없습니다.")
        return {"rule": rule, "review": result["review"], "issues": result["issues"],
                "answers_patch": result.get("answers_patch"),
                "prepared_values": result.get("prepared_values"), "generation": generation,
                "latest_revision": None if latest is None else latest["revision"]}

    @staticmethod
    def _blocked_review(rule, information_required):
        return {"information_required": information_required, "scope_approval_required": True,
                "ready": False, "eligible": False, "values": [], "effects": [], "shared_impact": [],
                "consents": [], "preview_kind": "EXPECTED", "rule_ref": rule["rule_ref"]}

    def _latest(self, conn, owner, lesson_id):
        if lesson_id is None:
            return None
        row = conn.execute("SELECT * FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                           (owner, lesson_id)).fetchone()
        if row is None or row["lifecycle"] != "ACTIVE":
            raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
        latest = row["copies"].get("LATEST")
        return None if latest is None else {"lesson_id": str(lesson_id), "revision": row["latest_change_no"],
                                            "content": latest["content"]}

    def _read_latest(self, owner, lesson_id):
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            return self._latest(conn, owner, lesson_id)

    def _check_account(self, conn, owner, intent):
        account = intent.get("external_account_id")
        if account is None:
            return
        row = conn.execute("SELECT link_state,environment,platform_id FROM external_accounts "
                           "WHERE owner_id=%s AND external_account_id=%s", (owner, account)).fetchone()
        if row is None:
            raise AppError("NOT_FOUND", "연결된 계정을 찾을 수 없습니다.")
        if (row["link_state"] != "LINKED" or row["environment"] != self.environment
                or row["platform_id"] != intent["platform_id"]):
            raise AppError("ACCOUNT_MISMATCH", "선택한 계정은 이 목표에 사용할 수 없습니다.")

    def _goal(self, work_id, intent, prepared, answers, disposition="SELECTED"):
        goal = {"goal_id": str(uuid4()), "intent": intent, "phase": "PREPARING", "disposition": disposition,
                "prep": {"prep_token": str(uuid4()), "answers": answers, "review": prepared["review"],
                         "issues": prepared["issues"], "latest_revision": prepared["latest_revision"],
                         "rule_ref": prepared["rule"]["rule_ref"], "generation": prepared.get("generation", 1),
                         "prepared": prepared.get("prepared_values")}}
        return _with_basis(work_id, self.environment, goal)

    def _outcome(self, outcome, owner, created=200):
        receipt = outcome["receipt"]
        if outcome["state"] == "reserved":
            return {"receipt": {"command_id": str(outcome["command_id"]), "state": "RESERVED"}}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        view = {"receipt": receipt}
        try:
            view["current_work"] = self.get_work(owner, receipt["work_id"])
        except AppError:
            view["projection_unavailable"] = "CURRENT_WORK_UNAVAILABLE"
        return view, (200 if outcome["replayed"] else created)

    def _replayed(self, owner, kind, key):
        try:
            self.store.command_result(owner, kind, key)
            return True
        except AppError as exc:
            if exc.code != "NOT_FOUND":
                raise
            return False

    # ---- W01 -----------------------------------------------------------
    def create_work(self, owner, body):
        body = _shape(body, {"environment", "lesson_id", "goals", "request_key"},
                      ("environment", "goals", "request_key"))
        if body["environment"] != self.environment:
            raise AppError("INVALID_REQUEST", "이 환경에서는 사용할 수 없는 실행 환경입니다.")
        goals_in = body["goals"]
        if not isinstance(goals_in, list) or not goals_in:
            raise AppError("INVALID_REQUEST", "목표를 하나 이상 선택해 주세요.")
        key = _key(body["request_key"])
        lesson_id = _uuid(body["lesson_id"], "lesson_id") if "lesson_id" in body else None
        intents = [_intent(g) for g in goals_in]
        owner = _owner_uuid(owner)
        prepared, latest_seen = None, None
        if not self._replayed(owner, "WORK_CREATE", key):
            latest_seen = self._read_latest(owner, lesson_id)
            prepared = [self._prepare({"intent": i}, latest_seen, {}) for i in intents]
        work_id = str(uuid4())

        def operation(conn):
            self._check_lesson(conn, owner, lesson_id, latest_seen)
            goals = []
            for intent, prep in zip(intents, prepared):
                self._check_account(conn, owner, intent)
                goals.append(self._goal(work_id, intent, prep, {}))
            conn.execute(
                "INSERT INTO works(work_id,owner_id,lesson_id,environment,selection_change_no,selection,"
                "preparation) VALUES (%s,%s,%s,%s,1,%s,'{}'::jsonb)",
                (work_id, owner, lesson_id, self.environment, Jsonb({"goals": goals})))
            return {"work_id": work_id, "selection_change_no": 1}

        outcome = self.store.execute_command(
            owner, "WORK_CREATE", key, {**body, "goals": intents},
            {"lesson_id": lesson_id} if lesson_id else {}, operation, stamp=True)
        return self._outcome(outcome, owner, created=201)

    def _check_lesson(self, conn, owner, lesson_id, latest_seen):
        if lesson_id is None:
            return
        row = self.store.require_lesson(conn, owner, lesson_id)
        if row["lifecycle"] != "ACTIVE":
            raise AppError("INVALID_PHASE", "관리가 종료된 레슨에는 새 업무를 만들 수 없습니다.")
        seen = None if latest_seen is None else latest_seen["revision"]
        if (row["latest_change_no"] if "LATEST" in row["copies"] else None) != seen:
            raise AppError("STALE_REVISION", "레슨 최신본이 바뀌었습니다. 다시 준비해 주세요.",
                           current_revision=row["latest_change_no"])

    # ---- W02 -----------------------------------------------------------
    def edit_work(self, owner, work_id, body):
        work_id = _uuid(work_id, "work_id")
        body = _shape(body, {"expected_selection_change_no", "edits", "request_key"},
                      ("expected_selection_change_no", "edits", "request_key"))
        expected = body["expected_selection_change_no"]
        if isinstance(expected, bool) or not isinstance(expected, int) or not 0 <= expected <= _MAX:
            raise AppError("INVALID_REQUEST", "선택 기준 번호를 확인해 주세요.")
        edits = body["edits"]
        if not isinstance(edits, list) or not edits:
            raise AppError("INVALID_REQUEST", "수정 내용을 확인해 주세요.")
        key = _key(body["request_key"])
        edits = [self._edit(e) for e in edits]
        owner = _owner_uuid(owner)
        work, prepared, latest_seen = None, {}, None
        if not self._replayed(owner, "WORK_EDIT", key):
            with self.store.transaction() as conn:
                self.store.require_owner(conn, owner)
                work = self._load(conn, owner, work_id)
            if work["selection_change_no"] != expected:
                raise AppError("STALE_REVISION", "선택 내용이 바뀌었습니다.",
                               current_revision=work["selection_change_no"])
            latest_seen = self._read_latest(owner, None if work["lesson_id"] is None else str(work["lesson_id"]))
            prepared = self._prepare_edits(work, edits, latest_seen)

        def operation(conn):
            row = self._lock_work(conn, owner, work_id, latest_seen)
            if row["selection_change_no"] != expected:
                raise AppError("STALE_REVISION", "선택 내용이 바뀌었습니다.",
                               current_revision=row["selection_change_no"])
            if row["accepted_at"] is not None:
                raise AppError("INVALID_PHASE", "수락된 업무의 준비 내용은 바꿀 수 없습니다.")
            goals = self._apply(conn, owner, work_id, row["selection"]["goals"], edits, prepared)
            conn.execute("UPDATE works SET selection=%s,selection_change_no=%s,updated_at=CURRENT_TIMESTAMP "
                         "WHERE work_id=%s", (Jsonb({"goals": goals}), expected + 1, work_id))
            return {"work_id": work_id, "selection_change_no": expected + 1}

        outcome = self.store.execute_command(owner, "WORK_EDIT", key, {**body, "edits": edits},
                                             {"work_id": work_id}, operation, stamp=True)
        return self._outcome(outcome, owner)

    def _lock_work(self, conn, owner, work_id, latest_seen=None, check_latest=True):
        """Lock order: lesson, then work (accounts were locked by the command). Same order for every writer."""
        head = conn.execute("SELECT lesson_id FROM works WHERE owner_id=%s AND work_id=%s",
                            (owner, work_id)).fetchone()
        if head is None:
            raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
        if head["lesson_id"] is not None:
            if check_latest:
                self._check_lesson(conn, owner, str(head["lesson_id"]), latest_seen)
            else:
                lesson = self.store.require_lesson(conn, owner, head["lesson_id"])
                if lesson["lifecycle"] != "ACTIVE":
                    raise AppError("INVALID_PHASE", "관리가 종료된 레슨의 업무는 수락할 수 없습니다.")
        return conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                            (owner, work_id)).fetchone()

    @staticmethod
    def _edit(raw):
        action = raw.get("action") if isinstance(raw, dict) else None
        if action == "ADD":
            _shape(raw, {"action", "intent"}, ("action", "intent"))
            return {"action": "ADD", "intent": _intent(raw["intent"])}
        if action == "CHANGE":
            _shape(raw, {"action", "goal_id", "intent", "answers", "prep_token", "inherit_fields",
                         "alternative_ref"}, ("action", "goal_id"))
            if not any(k in raw for k in ("intent", "answers", "inherit_fields", "alternative_ref")):
                raise AppError("INVALID_REQUEST", "수정 내용을 확인해 주세요.")
            if any(k in raw for k in ("answers", "inherit_fields", "alternative_ref")) and "prep_token" not in raw:
                raise AppError("INVALID_REQUEST", "준비 기준 토큰이 필요합니다.")
            out = {**raw, "goal_id": _uuid(raw["goal_id"], "goal_id")}
            if "intent" in raw:
                out["intent"] = _intent(raw["intent"])
            if "prep_token" in raw:
                out["prep_token"] = _uuid(raw["prep_token"], "prep_token")
            if "answers" in raw and (not isinstance(raw["answers"], dict) or not raw["answers"]):
                raise AppError("INVALID_REQUEST", "입력값을 확인해 주세요.")
            inherit = raw.get("inherit_fields", [])
            if (not isinstance(inherit, list) or len(set(inherit)) != len(inherit)
                    or set(inherit) & set(raw.get("answers", {}))):
                raise AppError("INVALID_REQUEST", "상속 항목을 확인해 주세요.")
            if "alternative_ref" in raw and any(k in raw for k in ("answers", "inherit_fields")):
                raise AppError("INVALID_REQUEST", "대안과 직접 입력은 함께 쓸 수 없습니다.")
            return out
        if action == "DISPOSITION":
            _shape(raw, {"action", "goal_id", "disposition", "prep_token"}, ("action", "goal_id", "disposition"))
            if raw["disposition"] not in ("SELECTED", "EXCLUDED"):
                raise AppError("INVALID_REQUEST", "선택 상태를 확인해 주세요.")
            return {**raw, "goal_id": _uuid(raw["goal_id"], "goal_id")}
        if action in ("REPREPARE", "END_PREPARATION"):
            _shape(raw, {"action", "goal_id", "prep_token"}, ("action", "goal_id"))
            return {**raw, "goal_id": _uuid(raw["goal_id"], "goal_id")}
        raise AppError("INVALID_REQUEST", "수정 방식을 확인해 주세요.")

    def _load(self, conn, owner, work_id):
        row = conn.execute("SELECT * FROM works WHERE owner_id=%s AND work_id=%s", (owner, work_id)).fetchone()
        if row is None:
            raise AppError("NOT_FOUND", "업무를 찾을 수 없습니다.")
        return row

    def _live(self, goals, goal_id, prep_token=None):
        goal = next((g for g in goals if g["goal_id"] == goal_id), None)
        if goal is None:
            raise AppError("NOT_FOUND", "목표를 찾을 수 없습니다.")
        if goal["phase"] != "PREPARING":
            raise AppError("INVALID_PHASE", "이미 끝난 목표는 바꿀 수 없습니다.")
        if prep_token is not None and prep_token != goal["prep"]["prep_token"]:
            raise AppError("STALE_REVISION", "준비 내용이 바뀌었습니다. 다시 확인해 주세요.")
        return goal

    def _prepare_edits(self, work, edits, latest):
        goals = work["selection"]["goals"]
        results = {}
        for index, edit in enumerate(edits):
            action = edit["action"]
            if action == "ADD":
                results[index] = self._prepare({"intent": edit["intent"]}, latest, {})
            elif action in ("CHANGE", "REPREPARE"):
                goal = self._live(goals, edit["goal_id"], edit.get("prep_token"))
                answers = _stored_answers(goal["prep"]["answers"], edit.get("answers"))
                for field in edit.get("inherit_fields", []):
                    answers.pop(field, None)
                intent = edit.get("intent", goal["intent"])
                results[index] = self._prepare({"intent": intent}, latest, answers,
                                               goal["prep"]["prep_token"], edit.get("alternative_ref"),
                                               goal["prep"].get("generation", 1) + 1)
                results[index]["answers"] = _stored_answers(answers, results[index]["answers_patch"])
        return results

    def _apply(self, conn, owner, work_id, goals, edits, prepared):
        goals = json.loads(json.dumps(goals))
        for index, edit in enumerate(edits):
            action = edit["action"]
            if action == "ADD":
                self._check_account(conn, owner, edit["intent"])
                goals.append(self._goal(work_id, edit["intent"], prepared[index], {}))
                continue
            goal = self._live(goals, edit["goal_id"], edit.get("prep_token"))
            if action in ("CHANGE", "REPREPARE"):
                if "intent" in edit:
                    self._check_account(conn, owner, edit["intent"])
                    goal["intent"] = edit["intent"]
                prep = prepared[index]
                goal["prep"] = {"prep_token": str(uuid4()), "answers": prep["answers"],
                                "review": prep["review"], "issues": prep["issues"],
                                "latest_revision": prep["latest_revision"], "rule_ref": prep["rule"]["rule_ref"],
                                "generation": prep.get("generation", 1),
                                "prepared": prep.get("prepared_values")}
                _with_basis(work_id, self.environment, goal)
            elif action == "DISPOSITION":
                goal["disposition"] = edit["disposition"]
            else:  # END_PREPARATION: final, reason kept, no live preparation basis
                goal["phase"], goal["disposition"] = "ENDED", "EXCLUDED"
                goal["prep"] = {"answers": goal["prep"]["answers"], "ended": True}
        return goals

    # ---- W05 / W06 -----------------------------------------------------
    def _goal_view(self, work_id, goal, frozen=False, state=None):
        ended = goal["phase"] == "ENDED"
        intent = goal["intent"]
        phase = (state or {}).get("phase", goal["phase"])
        accepted = state is not None
        view = {"item": {"work_id": work_id, "goal_id": goal["goal_id"], "phase": phase,
                         "accepted": accepted},
                "intent": intent, "disposition": goal["disposition"],
                "access": {"availability": "UNVERIFIED" if "external_account_id" in intent else "NOT_REQUIRED"}}
        if accepted:
            view["item"]["result"] = state.get("result", "UNDETERMINED")
            for key in ("effects", "read_execution"):
                if key in (state or {}):
                    view[key] = state[key]
            if (state or {}).get("held_reason"):
                view["next_action"] = state["held_reason"]
            return view
        if goal["disposition"] == "EXCLUDED":
            view["reason_code"] = "PREPARATION_ENDED" if ended else "USER_EXCLUDED"
        prep = goal["prep"]
        if ended:
            view["next_action"] = "NO_ACTION"
            return view
        if frozen:  # accepted set is closed: the remainder has no live basis or token
            review = {k: v for k, v in prep["review"].items() if k != "basis"}
            view["review"] = {**review, "eligible": False}
            view["issues"] = prep["issues"]
            view["next_action"] = "NEW_WORK_REQUIRED"
            return view
        view["prep_token"] = prep["prep_token"]
        view["review"] = prep["review"]
        view["issues"] = prep["issues"]
        return view

    def get_work(self, owner, work_id, goal_id=None):
        work_id = _uuid(work_id, "work_id")
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            row = self._load(conn, owner, work_id)
        frozen = row["accepted_at"] is not None
        goals = [self._goal_view(work_id, g, frozen, row["current_state"].get(g["goal_id"])) for g in row["selection"]["goals"]
                 if goal_id is None or g["goal_id"] == goal_id]
        view = {"work_id": work_id, "environment": row["environment"],
                "selection_change_no": row["selection_change_no"], "goals": goals}
        if row["lesson_id"] is not None:
            view["lesson_id"] = str(row["lesson_id"])
        return view

    def list_works(self, owner, query):
        query = _shape(query, {"limit", "cursor", "lesson_id", "phase"})
        limit = query.get("limit", 50)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
        lesson_id = _uuid(query["lesson_id"], "lesson_id") if "lesson_id" in query else None
        phase = query.get("phase")
        if phase not in (None, "PREPARING", "ACCEPTED", "EXECUTING", "VERIFYING", "ENDED"):
            raise AppError("INVALID_REQUEST", "진행 단계를 확인해 주세요.")
        after = None
        if "cursor" in query:
            try:
                data = json.loads(base64.urlsafe_b64decode(query["cursor"].encode("ascii")))
                after = (data["t"], str(UUID(data["w"])), data.get("l"), data.get("p"))
                if (after[2], after[3]) != (lesson_id, phase):
                    raise ValueError
            except (ValueError, KeyError, TypeError, AttributeError):
                raise AppError("INVALID_REQUEST", "목록 위치를 확인해 주세요.") from None
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            rows = conn.execute(
                "SELECT *, created_at::text AS created_text FROM works WHERE owner_id=%s "
                "AND (%s::uuid IS NULL OR lesson_id=%s::uuid) "
                "AND (%s::timestamptz IS NULL OR (created_at, work_id) < (%s::timestamptz, %s::uuid)) "
                "ORDER BY created_at DESC, work_id DESC",
                (owner, lesson_id, lesson_id, after and after[0], after and after[0], after and after[1])
            ).fetchall()
        items = []
        for row in rows:
            goals = row["selection"]["goals"]
            if phase is not None and not any(g["phase"] == phase for g in goals):
                continue
            item = {"work_id": str(row["work_id"]), "environment": row["environment"],
                    "created_at": row["created_at"].isoformat().replace("+00:00", "Z"),
                    "summary": {"accepted_count": 0, "running_count": 0, "terminal_count": 0,
                                "not_accepted_count": len(goals), "all_accepted_terminal": False,
                                "verdict_counts": {"confirmed": 0, "failed": 0, "unknown": 0,
                                                   "not_reached": 0}}}
            if row["lesson_id"] is not None:
                item["lesson_id"] = str(row["lesson_id"])
            items.append((row["created_text"], item))
            if len(items) > limit:
                break
        page = {"items": [i for _, i in items[:limit]]}
        if len(items) > limit:
            last = items[limit - 1]
            raw = json.dumps({"t": last[0], "w": last[1]["work_id"], "l": lesson_id, "p": phase})
            page["next_cursor"] = base64.urlsafe_b64encode(raw.encode("ascii")).decode("ascii")
        return page

    # ---- W04 -----------------------------------------------------------
    def accept_work(self, owner, work_id, body):
        work_id = _uuid(work_id, "work_id")
        body = _shape(body, {"expected_selection_change_no", "goals", "request_key"},
                      ("expected_selection_change_no", "goals", "request_key"))
        expected = body["expected_selection_change_no"]
        if isinstance(expected, bool) or not isinstance(expected, int) or not 0 <= expected <= _MAX:
            raise AppError("INVALID_REQUEST", "선택 기준 번호를 확인해 주세요.")
        key = _key(body["request_key"])
        requested = [self._accept_goal(g) for g in self._goal_list(body["goals"])]
        owner = _owner_uuid(owner)

        def operation(conn):
            row = self._lock_work(conn, owner, work_id, check_latest=False)
            if row["selection_change_no"] != expected:
                raise AppError("STALE_REVISION", "선택 내용이 바뀌었습니다.",
                               current_revision=row["selection_change_no"])
            if row["accepted_at"] is not None:
                raise AppError("INVALID_PHASE", "이미 수락된 업무입니다. 새 업무로 요청해 주세요.")
            lesson = None
            if row["lesson_id"] is not None:
                lesson = self.store.require_lesson(conn, owner, row["lesson_id"])
            goals = json.loads(json.dumps(row["selection"]["goals"]))
            by_id = {g["goal_id"]: g for g in goals}
            accepted, not_accepted = [], []
            for item in requested:
                goal = by_id.get(item["goal_id"])
                if goal is None:
                    raise AppError("NOT_FOUND", "목표를 찾을 수 없습니다.")
                reason = self._admission_reason(conn, owner, work_id, row, goal, item, lesson)
                if reason is None:
                    accepted.append(goal)
                else:
                    not_accepted.append({"goal_id": goal["goal_id"], "reason_code": reason})
            receipt = {"work_id": work_id, "accepted_goal_ids": [g["goal_id"] for g in accepted],
                       "not_accepted": not_accepted, "selection_change_no": row["selection_change_no"]}
            if not accepted:  # well-formed zero admission: nothing is frozen
                return receipt
            frozen, state = {}, {}
            for goal in accepted:
                prep = goal["prep"]
                frozen[goal["goal_id"]] = {
                    "intent": goal["intent"], "rule_ref": prep["rule_ref"], "answers": prep["answers"],
                    "values": prep["review"]["values"], "effects": prep["review"]["effects"],
                    **({"provenance": prep["review"]["provenance"]} if "provenance" in prep["review"] else {}),
                    "prepared_values": prep.get("prepared"),
                    "consents": prep["review"]["consents"], "latest_revision": prep["latest_revision"],
                    "scope_digest": scope_digest(work_id, row["environment"], goal),
                    **({"info_digest": info_digest(goal)} if prep["review"]["information_required"] else {})}
                state[goal["goal_id"]] = {"phase": "ACCEPTED", "result": "UNDETERMINED"}
                if goal["intent"]["operation"] == "READ":
                    state[goal["goal_id"]]["read_execution"] = {"attempt": "NOT_ATTEMPTED",
                                                                "outcome": "UNDETERMINED"}
                else:  # one durable effect per planned effect, at least one; nothing is dispatched here
                    state[goal["goal_id"]]["effects"] = [
                        {"effect_id": str(uuid4()), "attempt": "NOT_ATTEMPTED", "result": "UNDETERMINED"}
                        for _ in prep["review"]["effects"] or [None]]
                goal["phase"], goal["disposition"] = "ACCEPTED", "ACCEPTED"
                goal["prep"] = {"answers": prep["answers"], "frozen": True}
                write_history(conn, owner, "ACCEPTANCE", work_id, goal["goal_id"], {
                    "source": {"kind": "INTERNAL_RECORD", "environment": "INTERNAL", "revision": "r03-stage5"},
                    "acceptance_event": {"decisions": [{"goal_id": goal["goal_id"], "decision": "ACCEPTED"}]}})
            receipt["selection_change_no"] = row["selection_change_no"] + 1
            conn.execute(
                "UPDATE works SET selection=%s,selection_change_no=%s,accepted_at=CURRENT_TIMESTAMP,"
                "accepted_inputs=%s,current_state=%s,updated_at=CURRENT_TIMESTAMP WHERE work_id=%s",
                (Jsonb({"goals": goals}), receipt["selection_change_no"], Jsonb(frozen), Jsonb(state), work_id))
            return receipt

        outcome = self.store.execute_command(owner, "WORK_ACCEPT", key, body, {"work_id": work_id},
                                             operation, stamp=True)
        if outcome["state"] == "reserved":
            return {"command_id": str(outcome["command_id"]), "state": "RESERVED"}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        return outcome["receipt"], 200

    @staticmethod
    def _goal_list(goals):
        if not isinstance(goals, list) or not goals:
            raise AppError("INVALID_REQUEST", "수락할 목표를 선택해 주세요.")
        ids = [g.get("goal_id") if isinstance(g, dict) else None for g in goals]
        if len(set(map(str, ids))) != len(ids):
            raise AppError("INVALID_REQUEST", "같은 목표를 두 번 선택할 수 없습니다.")
        return goals

    @staticmethod
    def _accept_goal(raw):
        if not isinstance(raw, dict):
            raise AppError("INVALID_REQUEST", "수락 요청 형식을 확인해 주세요.")
        goal_id = _uuid(raw.get("goal_id"), "goal_id")
        if raw.get("intent") == "READ_REQUEST":
            _shape(raw, {"goal_id", "intent"}, ("goal_id", "intent"))
            return {"goal_id": goal_id, "intent": "READ_REQUEST"}
        if raw.get("intent") != "MUTATION_APPROVAL":
            raise AppError("INVALID_REQUEST", "수락 종류를 확인해 주세요.")
        _shape(raw, {"goal_id", "intent", "approve_scope", "review_scope_digest", "approve_information",
                     "review_info_digest", "prep_token", "consents"},
               ("goal_id", "intent", "approve_scope", "review_scope_digest", "consents"))
        has_info = "approve_information" in raw
        if (raw["approve_scope"] is not True or (has_info and raw["approve_information"] is not True)
                or has_info != ("review_info_digest" in raw) or has_info != ("prep_token" in raw)
                or not isinstance(raw["consents"], list)):
            raise AppError("INVALID_REQUEST", "승인 내용을 확인해 주세요.")
        consents = []
        for c in raw["consents"]:
            _shape(c, {"kind", "policy_ref", "scope_digest", "approved"},
                   ("kind", "policy_ref", "scope_digest", "approved"))
            if c["approved"] is not True:
                raise AppError("INVALID_REQUEST", "동의 내용을 확인해 주세요.")
            consents.append({k: c[k] for k in ("kind", "policy_ref", "scope_digest")})
        out = {"goal_id": goal_id, "intent": "MUTATION_APPROVAL", "scope": raw["review_scope_digest"],
               "consents": sorted(consents, key=json.dumps)}
        if has_info:
            out.update(info=raw["review_info_digest"], prep_token=_uuid(raw["prep_token"], "prep_token"))
        return out

    def _admission_reason(self, conn, owner, work_id, row, goal, item, lesson):
        """None when the goal can be admitted now, else a safe reason code. Affects this goal only."""
        if goal["phase"] != "PREPARING" or goal["disposition"] != "SELECTED":
            return "GOAL_NOT_SELECTED"
        prep, review = goal["prep"], goal["prep"]["review"]
        read = goal["intent"]["operation"] == "READ"
        if read != (item["intent"] == "READ_REQUEST"):
            return "APPROVAL_KIND_MISMATCH"
        if (not review["ready"] or any(i["blocking"] for i in prep["issues"])
                or has_unconfirmed_kmong_image_rights(goal["intent"], prep.get("prepared"))
                or has_invalid_kmong_mock_title(goal["intent"], prep.get("prepared"), row["environment"])):
            return "NOT_READY"
        if not review["eligible"]:
            return "NOT_ELIGIBLE"
        if review["information_required"]:
            current = None if lesson is None or "LATEST" not in lesson["copies"] else lesson["latest_change_no"]
            if current is None or current != prep["latest_revision"]:
                return "LATEST_CHANGED"
        account = goal["intent"].get("external_account_id")
        if account is not None:
            linked = conn.execute("SELECT link_state FROM external_accounts WHERE owner_id=%s AND "
                                  "external_account_id=%s FOR SHARE", (owner, account)).fetchone()
            if linked is None or linked["link_state"] != "LINKED":
                return "ACCOUNT_UNAVAILABLE"
        if read:
            return None
        basis = review.get("basis")
        if basis is None:
            return "NOT_APPROVABLE"
        if item["scope"] != basis["scope_digest"] or item["scope"] != scope_digest(
                work_id, row["environment"], goal):
            return "REVIEW_CHANGED"
        if review["information_required"]:
            if (item.get("info") != basis["info_digest"] or item.get("prep_token") != basis["prep_token"]
                    or basis["prep_token"] != prep["prep_token"]):
                return "REVIEW_CHANGED"
        elif "info" in item:
            return "REVIEW_CHANGED"
        required = sorted(({k: c[k] for k in ("kind", "policy_ref", "scope_digest")} for c in review["consents"]),
                          key=json.dumps)
        if required != item["consents"]:
            return "CONSENT_MISMATCH"
        return None
