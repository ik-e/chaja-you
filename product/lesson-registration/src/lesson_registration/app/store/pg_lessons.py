"""RB-03 stage 3: lesson read/save/commit/discard on PostgreSQL (A07, A09-A13, A15).

Internal shape of ``lessons.copies`` (R03 choice, the DDL only pins the keys):
  DRAFT  = {"edit_id": uuid, "base_revision": int, "content": LessonContent}
  LATEST = {"content": LessonContent}; its revision is ``lessons.latest_change_no``.
Every write goes through ``PostgresStore.execute_command`` so the data change and
its historical receipt commit together. Rejections roll back and consume nothing.
OG-D1: a replay returns the stored receipt; the current draft is a separate read.
OG-D2: committing LATEST never closes the draft; discarding the draft never
touches LATEST.
"""
import base64
import json
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError

_MAX = 9007199254740991
_SPACE = "\t\n\v\f\r \x85\xa0         " \
         "       　"


def _uuid(value, what="id"):
    try:
        return UUID(str(value))
    except (ValueError, TypeError, AttributeError):
        raise AppError("INVALID_REQUEST", f"{what} 형식을 확인해 주세요.") from None


def _int(value, low=0):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= _MAX:
        raise AppError("INVALID_REQUEST", "숫자 값을 확인해 주세요.")
    return value


def _content(value):
    if (not isinstance(value, dict) or value.get("schema_version") != "v2"
            or not isinstance(value.get("common"), dict) or not isinstance(value.get("overrides"), dict)
            or set(value) - {"schema_version", "common", "overrides"}):
        raise AppError("VALIDATION_FAILED", "레슨 내용 형식을 확인해 주세요.")
    return value


def _key(value, limit):
    if (not isinstance(value, str) or not 1 <= len(value) <= limit or "\x00" in value
            or not value.strip(_SPACE)):
        raise AppError("INVALID_REQUEST", "명령 키를 확인해 주세요.")
    return value


def _title(content):
    field = content["common"].get("lesson.title")
    return field["value"] if isinstance(field, dict) and field.get("presence") == "VALUE" else None


def _only(body, allowed):
    if not isinstance(body, dict) or set(body) - allowed:
        raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
    return body


class DraftBasisConflict(AppError):
    """409 DRAFT_BASIS_CONFLICT: the exact current basis of an owned ACTIVE lesson (v0.3 DraftBasisConflict)."""

    status = 409  # not in the legacy H1-H9 status table, which stays pinned

    def __init__(self, *, has_open_draft, edit_id, generation, latest):
        message = "저장 기준이 바뀌었습니다. 다시 확인해 주세요."
        Exception.__init__(self, f"DRAFT_BASIS_CONFLICT: {message}")
        self.code, self.message, self.issues = "DRAFT_BASIS_CONFLICT", message, None
        self.view = {"code": self.code, "message": self.message, "has_open_draft": has_open_draft,
                     "draft_generation": generation, "current_latest_revision": latest,
                     "edit_id": edit_id}
        self.current_revision = latest

    def to_view(self):
        return dict(self.view)


def _stale(current, *, has_open_draft, edit_id=None, generation=None, latest=None):
    return DraftBasisConflict(has_open_draft=has_open_draft, edit_id=edit_id,
                              generation=generation, latest=latest)


class PgLessons:
    def __init__(self, store):
        self.store = store

    # ---- helpers -------------------------------------------------------
    def _active(self, conn, owner, lesson_id, *, lock=False):
        row = conn.execute("SELECT * FROM lessons WHERE owner_id=%s AND lesson_id=%s"
                           + (" FOR UPDATE" if lock else ""), (owner, lesson_id)).fetchone()
        if row is None or row["lifecycle"] == "DELETED":
            raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
        return row

    def _writable(self, conn, owner, lesson_id):
        row = self._active(conn, owner, lesson_id, lock=True)
        if row["lifecycle"] != "ACTIVE":
            raise AppError("INVALID_PHASE", "관리가 종료된 레슨에는 새로 저장할 수 없습니다.")
        return row

    @staticmethod
    def _draft_view(row):
        draft = row["copies"].get("DRAFT")
        if draft is None:
            return {"lesson_id": str(row["lesson_id"]), "base_revision": row["latest_change_no"],
                    "draft_generation": row["draft_generation"], "edit_id": None, "save_token": None,
                    "current_latest_revision": row["latest_change_no"]}
        return {"lesson_id": str(row["lesson_id"]), "base_revision": draft["base_revision"],
                "draft_generation": row["draft_generation"], "edit_id": draft["edit_id"],
                "save_token": row["last_save_token"], "content": draft["content"],
                "current_latest_revision": row["latest_change_no"]}

    def _new_lesson(self, conn, owner, lesson_id, copies, generation, token, change_no):
        inserted = conn.execute(
            "INSERT INTO lessons(lesson_id,owner_id,lifecycle,copies,draft_generation,last_save_token,"
            "latest_change_no) VALUES (%s,%s,'ACTIVE',%s,%s,%s,%s) ON CONFLICT DO NOTHING "
            "RETURNING lesson_id", (lesson_id, owner, Jsonb(copies), generation, token, change_no)).fetchone()
        if inserted is None:
            raise AppError("INVALID_PHASE", "이미 사용된 레슨 ID입니다.")

    def _finish(self, result, owner, lesson_id):
        """Attach a strict current_draft to a committed A11 result when it is readable."""
        receipt = result["receipt"]
        if receipt.get("state") == "COMMITTED":
            try:
                view = self.read_draft(owner, lesson_id)
                if view["edit_id"] is not None and view["save_token"] is not None:
                    result["current_draft"] = view
            except AppError:
                pass
        return result

    def _outcome(self, outcome):
        if outcome["state"] == "reserved":
            return {"receipt": {"command_id": str(outcome["command_id"]), "state": "RESERVED"}}, 202
        if outcome["state"] == "expired":
            raise AppError("NOT_FOUND", "결과 조회 기간이 끝났습니다.")
        return {"receipt": outcome["receipt"]}, 200

    # ---- reads ---------------------------------------------------------
    def list_lessons(self, owner, query):
        query = _only(query, {"view", "limit", "cursor"})
        view = query.get("view")
        if view not in ("ALL", "LATEST", "DRAFT"):
            raise AppError("INVALID_REQUEST", "목록 조건을 확인해 주세요.")
        limit = _int(query.get("limit", 50), 1)
        if limit > 100:
            raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
        after = None
        cursor = query.get("cursor")
        if cursor is not None:
            try:
                data = json.loads(base64.urlsafe_b64decode(cursor.encode("ascii")))
                if data.get("view") != view:
                    raise ValueError
                after = UUID(data["after"])
            except (ValueError, KeyError, TypeError, AttributeError):
                raise AppError("INVALID_REQUEST", "목록 위치를 확인해 주세요.") from None
        where = {"ALL": "TRUE", "LATEST": "copies ? 'LATEST'", "DRAFT": "copies ? 'DRAFT'"}[view]
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            rows = conn.execute(
                "SELECT * FROM lessons WHERE owner_id=%s AND lifecycle='ACTIVE' AND " + where
                + " AND (%s::uuid IS NULL OR lesson_id > %s::uuid) ORDER BY lesson_id LIMIT %s",
                (owner, after, after, limit + 1)).fetchall()
        items = []
        for row in rows[:limit]:
            copies = {"latest": "LATEST" in row["copies"], "draft": "DRAFT" in row["copies"],
                      "applied": "APPLIED" in row["copies"]}
            item = {"lesson_id": str(row["lesson_id"]),
                    "updated_at": row["updated_at"].isoformat().replace("+00:00", "Z"), "copies": copies}
            if copies["latest"]:
                item["latest"] = {"revision": row["latest_change_no"],
                                  "title": _title(row["copies"]["LATEST"]["content"])}
            if copies["draft"]:
                item["draft"] = {"draft_generation": row["draft_generation"],
                                 "edit_id": row["copies"]["DRAFT"]["edit_id"],
                                 "title": _title(row["copies"]["DRAFT"]["content"])}
            items.append(item)
        result = {"items": items}
        if len(rows) > limit:
            raw = json.dumps({"view": view, "after": items[-1]["lesson_id"]})
            result["next_cursor"] = base64.urlsafe_b64encode(raw.encode("ascii")).decode("ascii")
        return result

    def get_lesson(self, owner, lesson_id, include_latest=False):
        lesson_id = _uuid(lesson_id, "lesson_id")
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            row = self._active(conn, owner, lesson_id)
            if row["lifecycle"] != "ACTIVE":
                raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
        copies = {"latest": "LATEST" in row["copies"], "draft": "DRAFT" in row["copies"],
                  "applied": "APPLIED" in row["copies"]}
        view = {"lesson_id": str(lesson_id), "copies": copies}
        if include_latest and copies["latest"]:
            view["latest"] = {"revision": row["latest_change_no"],
                              "content": row["copies"]["LATEST"]["content"]}
        return view

    def read_draft(self, owner, lesson_id):
        lesson_id = _uuid(lesson_id, "lesson_id")
        with self.store.transaction() as conn:
            owner = self.store.require_owner(conn, owner)
            row = self._active(conn, owner, lesson_id)
            if row["lifecycle"] != "ACTIVE":
                raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
            return self._draft_view(row)

    def command_result(self, owner, kind, request_key):
        """A15: exact owner/kind/key receipt. Returns (body, http_status). No write, no replay."""
        kinds = {"LATEST_COMMIT", "DRAFT_SAVE", "DRAFT_DISCARD", "WORK_CREATE", "WORK_EDIT", "WORK_ACCEPT",
                 "AUTH_OPEN", "AUTH_FINISH", "AUTH_REFRESH", "AUTH_CLOSE", "LESSON_RETIRE", "ACCESS_REVOKE"}
        if kind not in kinds:
            raise AppError("INVALID_REQUEST", "명령 종류를 확인해 주세요.")
        _key(request_key, 64 if kind == "DRAFT_SAVE" else 256)
        try:
            row = self.store.command_result(owner, kind, request_key)
        except AppError as exc:
            if exc.code == "NOT_FOUND":
                raise AppError("NOT_FOUND", "명령 기록이 없습니다. 반영되지 않았다는 뜻은 아닙니다.") from None
            raise
        if row["state"] == "reserved":
            return {"command_id": str(row["command_id"]), "state": "RESERVED"}, 202
        if row["state"] == "expired" or row["past_expiry"]:
            return {"state": "EXPIRED", "code": "COMMAND_RECEIPT_EXPIRED"}, 410
        return row["receipt"], 200

    # ---- A11 -----------------------------------------------------------
    def save_draft(self, owner, lesson_id, body):
        lesson_id = _uuid(lesson_id, "lesson_id")
        body = _only(body, {"base_revision", "draft_generation", "content", "save_token",
                            "edit_id", "mode", "trigger", "rebase"})
        mode, trigger = body.get("mode"), body.get("trigger")
        if mode not in ("CREATE", "UPDATE") or trigger not in ("AUTO", "EXPLICIT"):
            raise AppError("INVALID_REQUEST", "저장 방식을 확인해 주세요.")
        base, generation = _int(body.get("base_revision")), _int(body.get("draft_generation"))
        content, token = _content(body.get("content")), _key(body.get("save_token"), 64)
        edit_id = body.get("edit_id")
        rebase = body.get("rebase", False)
        if not isinstance(rebase, bool) or "edit_id" not in body:
            raise AppError("INVALID_REQUEST", "저장 기준을 확인해 주세요.")
        if edit_id is not None:
            edit_id = str(_uuid(edit_id, "edit_id"))
        if mode == "CREATE" and (base or generation or edit_id is not None or rebase):
            raise AppError("INVALID_REQUEST", "새 레슨 저장 기준을 확인해 주세요.")
        if rebase and (mode != "UPDATE" or edit_id is None):
            raise AppError("INVALID_REQUEST", "기준 재설정 조건을 확인해 주세요.")

        def operation(conn):
            if mode == "CREATE":
                new_edit = str(uuid4())
                self._new_lesson(conn, owner_id, lesson_id,
                                 {"DRAFT": {"edit_id": new_edit, "base_revision": 0, "content": content}},
                                 1, token, 0)
                return {"lesson_id": str(lesson_id), "draft_generation": 1, "edit_id": new_edit,
                        "changed": True}
            row = self._writable(conn, owner_id, lesson_id)
            draft = row["copies"].get("DRAFT")
            latest = row["latest_change_no"]
            if draft is None:
                if edit_id is not None or generation != row["draft_generation"] or base != latest:
                    raise _stale(row, has_open_draft=False, generation=row["draft_generation"], latest=latest)
                new_edit, new_base = str(uuid4()), latest
            else:
                if edit_id != draft["edit_id"] or generation != row["draft_generation"]:
                    raise _stale(row, has_open_draft=True, edit_id=draft["edit_id"],
                                 generation=row["draft_generation"], latest=latest)
                if draft["base_revision"] != latest:
                    if not rebase or base != latest:
                        raise _stale(row, has_open_draft=True, edit_id=draft["edit_id"],
                                     generation=row["draft_generation"], latest=latest)
                elif base != draft["base_revision"]:
                    raise _stale(row, has_open_draft=True, edit_id=draft["edit_id"],
                                 generation=row["draft_generation"], latest=latest)
                new_edit, new_base = draft["edit_id"], base
                if (draft["content"] == content and draft["base_revision"] == new_base
                        and row["last_save_token"] is not None):
                    return {"lesson_id": str(lesson_id), "draft_generation": generation,
                            "edit_id": new_edit, "changed": False}
            copies = {**row["copies"], "DRAFT": {"edit_id": new_edit, "base_revision": new_base,
                                                 "content": content}}
            conn.execute("UPDATE lessons SET copies=%s,draft_generation=%s,last_save_token=%s,"
                         "updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                         (Jsonb(copies), generation + 1, token, lesson_id))
            return {"lesson_id": str(lesson_id), "draft_generation": generation + 1,
                    "edit_id": new_edit, "changed": True}

        scope = {"lesson_id": str(lesson_id)}
        payload = {**body, "rebase": rebase}
        owner_id = self._owner(owner)
        outcome = self.store.execute_command(owner_id, "DRAFT_SAVE", token, payload, scope,
                                             operation, stamp=True)
        result, status = self._outcome(outcome)
        return self._finish(result, owner_id, lesson_id), status

    def _owner(self, owner):
        try:
            return UUID(str(owner))
        except (ValueError, TypeError, AttributeError):
            raise AppError("UNAUTHENTICATED", "사용자 인증을 확인해 주세요.") from None

    # ---- A12 -----------------------------------------------------------
    def commit_latest(self, owner, lesson_id, body):
        lesson_id = _uuid(lesson_id, "lesson_id")
        mode = body.get("mode") if isinstance(body, dict) else None
        if not isinstance(mode, str):  # a list or object here is unhashable: refuse it as a bad request, not a crash
            raise AppError("INVALID_REQUEST", "확정 방식을 확인해 주세요.")
        allowed = {"FROM_DRAFT": {"request_key", "base_revision", "draft_generation", "edit_id", "mode"},
                   "CREATE": {"mode", "request_key", "content"},
                   "UPDATE_CONTENT": {"mode", "request_key", "base_revision", "content",
                                      "draft_generation", "edit_id", "rebase"}}.get(mode)
        if allowed is None:
            raise AppError("INVALID_REQUEST", "확정 방식을 확인해 주세요.")
        body = _only(body, allowed)
        key = _key(body.get("request_key"), 256)
        base = _int(body["base_revision"]) if "base_revision" in body else None
        pair = ("draft_generation" in body, "edit_id" in body)
        if mode == "FROM_DRAFT" and not (base is not None and all(pair)):
            raise AppError("INVALID_REQUEST", "확정 기준을 확인해 주세요.")
        if mode == "UPDATE_CONTENT" and (base is None or pair[0] != pair[1]
                                         or (body.get("rebase") is True and not all(pair))):
            raise AppError("INVALID_REQUEST", "확정 기준을 확인해 주세요.")
        if mode in ("FROM_DRAFT", "UPDATE_CONTENT") and "rebase" in body and not isinstance(body["rebase"], bool):
            raise AppError("INVALID_REQUEST", "확정 기준을 확인해 주세요.")
        generation = _int(body["draft_generation"], 1) if pair[0] else None
        edit_id = str(_uuid(body["edit_id"], "edit_id")) if pair[1] else None
        content = _content(body["content"]) if "content" in body else None
        rebase = body.get("rebase", False)

        def operation(conn):
            if mode == "CREATE":
                self._new_lesson(conn, owner_id, lesson_id, {"LATEST": {"content": content}}, 0, None, 1)
                return {"lesson_id": str(lesson_id), "latest_change_no": 1, "draft_generation": 0,
                        "changed": True}
            row = self._writable(conn, owner_id, lesson_id)
            draft = row["copies"].get("DRAFT")
            latest, current = row["latest_change_no"], row["copies"].get("LATEST")
            open_edit = None if draft is None else draft["edit_id"]
            if pair[0]:
                if draft is None or edit_id != open_edit or generation != row["draft_generation"]:
                    raise _stale(row, has_open_draft=draft is not None, edit_id=open_edit,
                                 generation=row["draft_generation"], latest=latest)
            selected = draft["content"] if mode == "FROM_DRAFT" else content
            if current is not None and current["content"] == selected:
                changed = False  # equal content needs no extra choice, even if the basis moved
            else:
                if base != latest:
                    raise _stale(row, has_open_draft=draft is not None, edit_id=open_edit,
                                 generation=row["draft_generation"], latest=latest)
                if pair[0] and draft["base_revision"] != latest and not rebase and mode == "UPDATE_CONTENT":
                    raise _stale(row, has_open_draft=True, edit_id=open_edit,
                                 generation=row["draft_generation"], latest=latest)
                changed = True
            if changed:
                latest += 1
                copies = {**row["copies"], "LATEST": {"content": selected}}
                conn.execute("UPDATE lessons SET copies=%s,latest_change_no=%s,"
                             "updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                             (Jsonb(copies), latest, lesson_id))
            return {"lesson_id": str(lesson_id), "latest_change_no": latest,
                    "draft_generation": row["draft_generation"], "changed": changed}

        owner_id = self._owner(owner)
        outcome = self.store.execute_command(owner_id, "LATEST_COMMIT", key, body,
                                             {"lesson_id": str(lesson_id)}, operation, stamp=True)
        result, status = self._outcome(outcome)
        return result["receipt"], status

    # ---- A13 -----------------------------------------------------------
    def discard_draft(self, owner, lesson_id, body):
        lesson_id = _uuid(lesson_id, "lesson_id")
        body = _only(body, {"draft_generation", "edit_id", "request_key", "impact_ref"})
        generation = _int(body.get("draft_generation"), 1)
        edit_id = str(_uuid(body.get("edit_id"), "edit_id"))
        key = _key(body.get("request_key"), 256)

        def operation(conn):
            row = self._writable(conn, owner_id, lesson_id)
            draft = row["copies"].get("DRAFT")
            if draft is None or draft["edit_id"] != edit_id or row["draft_generation"] != generation:
                raise _stale(row, has_open_draft=draft is not None,
                             edit_id=None if draft is None else draft["edit_id"],
                             generation=row["draft_generation"], latest=row["latest_change_no"])
            # A13: deleting the last copy retires the lesson and preserves that
            # final copy as evidence. Reuse A26/A27's protected-reference and
            # unfinished-accepted-work rules; do not leave an ACTIVE empty row.
            if len(row["copies"]) == 1:
                from .pg_retire import PgRetire, unfinished_accepted

                impact = PgRetire._impact(conn, owner_id, row)
                other_refs = [ref for ref in impact["affected_refs"]
                              if not (ref.get("kind") == "DRAFT" and ref.get("ref") == edit_id)]
                supplied_impact = body.get("impact_ref")
                if other_refs and supplied_impact != impact["impact_ref"]:
                    raise AppError("APPROVAL_INVALID", "영향 범위가 바뀌었습니다. 다시 확인해 주세요.")
                if supplied_impact is not None and supplied_impact != impact["impact_ref"]:
                    raise AppError("APPROVAL_INVALID", "영향 범위가 바뀌었습니다. 다시 확인해 주세요.")
                PgRetire._end_unaccepted(conn, owner_id, lesson_id)
                lifecycle = "DELETING" if unfinished_accepted(conn, owner_id, lesson_id) else "DELETED"
                retired = conn.execute(
                    "UPDATE lessons SET lifecycle=%s,updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s "
                    "RETURNING updated_at", (lifecycle, lesson_id)).fetchone()
                retired_at = retired["updated_at"].isoformat().replace("+00:00", "Z")
                return {"lesson_id": str(lesson_id), "draft_generation": generation,
                        "edit_id": edit_id, "changed": True, "draft_removed": False,
                        "lesson_retired": True, "lifecycle": lifecycle, "retired_at": retired_at}

            copies = {k: v for k, v in row["copies"].items() if k != "DRAFT"}
            conn.execute("UPDATE lessons SET copies=%s,draft_generation=%s,last_save_token=NULL,"
                         "updated_at=CURRENT_TIMESTAMP WHERE lesson_id=%s",
                         (Jsonb(copies), generation + 1, lesson_id))
            return {"lesson_id": str(lesson_id), "draft_generation": generation + 1,
                    "edit_id": edit_id, "changed": True}

        owner_id = self._owner(owner)
        outcome = self.store.execute_command(owner_id, "DRAFT_DISCARD", key, body,
                                             {"lesson_id": str(lesson_id)}, operation, stamp=True)
        result, status = self._outcome(outcome)
        return result["receipt"], status
