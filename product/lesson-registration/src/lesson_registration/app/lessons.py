"""Lesson draft save/read (R03 design 12/02). Own tables; the pinned H1-H9 store schema is untouched."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from .errors import AppError
from .ids import digest, new_id
from .ports import Clock
from .store.db import Store, tx

LESSON_SCHEMA = """
CREATE TABLE IF NOT EXISTS lesson_drafts (
    lesson_id        TEXT PRIMARY KEY,
    owner_ref        TEXT NOT NULL,
    base_revision    INTEGER NOT NULL,
    draft_generation INTEGER NOT NULL,
    content_json     TEXT NOT NULL,
    edit_id          TEXT NOT NULL,
    save_token       TEXT,
    is_open          INTEGER NOT NULL DEFAULT 1,
    updated_at       TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lesson_revisions (
    lesson_id    TEXT PRIMARY KEY,
    owner_ref    TEXT NOT NULL,
    revision     INTEGER NOT NULL,
    content_json TEXT NOT NULL,
    confirmed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lesson_applied (
    lesson_id       TEXT NOT NULL,
    owner_ref       TEXT NOT NULL,
    platform        TEXT NOT NULL,
    object_kind     TEXT NOT NULL,
    target_id       TEXT NOT NULL,
    account_ref     TEXT NOT NULL,
    registration_id TEXT NOT NULL,
    lesson_revision INTEGER NOT NULL,
    values_json     TEXT NOT NULL,
    confirmed_at    TEXT NOT NULL,
    PRIMARY KEY (lesson_id, platform, object_kind, target_id)
);
CREATE TABLE IF NOT EXISTS lesson_lifecycle (
    lesson_id            TEXT PRIMARY KEY,
    owner_ref            TEXT NOT NULL,
    state                TEXT NOT NULL,
    retire_requested_at  TEXT NOT NULL,
    retention_started_at TEXT,
    deleted_at           TEXT
);
CREATE TABLE IF NOT EXISTS commands (
    command_id     TEXT PRIMARY KEY,
    owner_ref      TEXT NOT NULL,
    kind           TEXT NOT NULL,
    request_key    TEXT NOT NULL,
    request_digest TEXT NOT NULL,
    state          TEXT NOT NULL,
    receipt_json   TEXT,
    created_at     TEXT NOT NULL,
    confirmed_at   TEXT,
    expires_at     TEXT,
    lease_until    TEXT,
    UNIQUE (owner_ref, kind, request_key)
);
"""


def _normalize(content: dict) -> str:
    return json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _view(row) -> dict:
    return {"lesson_id": row["lesson_id"], "base_revision": row["base_revision"],
            "draft_generation": row["draft_generation"], "content": json.loads(row["content_json"]),
            "edit_id": row["edit_id"], "save_token": row["save_token"]}


RECEIPT_DAYS = 30
RETIRE_KIND = "lesson.retire"
COMMIT_KIND = "lesson.commit"  # command kind of a confirm (matches the OpenAPI ExpiredReceipt.kind enum)
RESERVATION_LEASE_SECONDS = 60  # R03 provisional: how long a reservation is treated as in progress
_TIME = "%Y-%m-%dT%H:%M:%SZ"


def _expires_at(confirmed_at: str) -> str:
    moment = datetime.strptime(confirmed_at, _TIME).replace(tzinfo=timezone.utc)
    return (moment + timedelta(days=RECEIPT_DAYS)).strftime(_TIME)


def _after_seconds(moment: str, seconds: int) -> str:
    return (datetime.strptime(moment, _TIME).replace(tzinfo=timezone.utc) + timedelta(seconds=seconds)).strftime(_TIME)


class ReceiptExpired(Exception):
    """410 COMMAND_RECEIPT_EXPIRED: the used key is still recognised, the receipt is not served again.

    Deliberately carries no lesson_id or revision. Nothing is written when this is raised.
    """

    code = "COMMAND_RECEIPT_EXPIRED"
    status = 410
    message = "결과 조회 기간이 끝났습니다."

    def __init__(self, kind: str, expires_at: str) -> None:
        super().__init__(f"{self.code}: {kind}")
        self.kind = kind
        self.expires_at = expires_at


class ConfirmRejected(AppError):
    """422 VALIDATION_FAILED for a confirm that cannot create a version (``reason`` tells why)."""

    def __init__(self, message: str, reason: str | None = None) -> None:
        super().__init__("VALIDATION_FAILED", message)
        self.reason = reason


def _lifecycle(conn, lesson_id: str):
    return conn.execute("SELECT * FROM lesson_lifecycle WHERE lesson_id=%s", (lesson_id,)).fetchone()


def _ensure_active(conn, lesson_id: str) -> None:
    """Gate for new work: a lesson that is being deleted accepts no new save, confirm or registration."""
    row = _lifecycle(conn, lesson_id)
    if row is not None:
        raise AppError("INVALID_PHASE", "lesson is being deleted")


def _ensure_visible(conn, lesson_id: str) -> None:
    """The lesson body and draft disappear from the owner's view as soon as deletion is requested."""
    if _lifecycle(conn, lesson_id) is not None:
        raise AppError("NOT_FOUND", "lesson not found")


def _require_lesson(conn, owner: str, lesson_id: str) -> None:
    """A lesson exists for its owner only; any other caller gets the same answer as for a missing id."""
    if conn.execute("SELECT 1 FROM lesson_drafts WHERE lesson_id=%s AND owner_ref=%s", (lesson_id, owner)).fetchone() is None:
        raise AppError("NOT_FOUND", "lesson not found")
    row = _lifecycle(conn, lesson_id)
    if row is not None and row["state"] == "DELETED":
        raise AppError("NOT_FOUND", "lesson not found")  # results stay checkable until the retention ends


class StaleDraft(AppError):
    """409 STALE_REVISION for a draft save: the caller's generation is not the server's.

    Carries the real mismatching fields (``conflicts``) and whether an open draft exists.
    The closed common ``Error`` shape does not carry these yet; HTTP mapping is a later slice.
    """

    def __init__(self, conflicts: list[dict], *, has_open_draft: bool) -> None:
        super().__init__("STALE_REVISION", "draft changed since it was read")
        self.conflicts = conflicts
        self.has_open_draft = has_open_draft


class LessonDrafts:
    def __init__(self, store: Store, clock: Clock, *, active_registrations=None, registration_items=None) -> None:
        self.store = store
        self.clock = clock
        # (owner, lesson_id) -> LessonRegistrationItem dicts, one per goal. The product has no lesson-to-registration
        # link yet, so the goal list is injected.
        self._registration_items = registration_items or (lambda owner, lesson_id: [])
        # (owner, lesson_id) -> registration ids that were accepted and have not ended yet
        self._active_registrations = active_registrations or (lambda owner, lesson_id: [])
        with self.store.connect() as conn, tx(conn):
            conn.execute(LESSON_SCHEMA)

    def save_draft(self, owner: str, lesson_id: str, *, base_revision: int, draft_generation: int,
                   content: dict, save_token: str) -> dict:
        if not isinstance(save_token, str) or not 1 <= len(save_token) <= 64:
            raise AppError("INVALID_REQUEST", "save_token of 1 to 64 characters is required")  # old drafts stay readable
        with self.store.connect() as conn, tx(conn):
            row = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=%s", (lesson_id,)).fetchone()
            generation = draft_generation + 1
            if row is not None:
                if row["owner_ref"] != owner:
                    raise AppError("NOT_FOUND", "lesson not found")  # same answer as a missing id: no existence leak
                _ensure_active(conn, lesson_id)
                if row["is_open"] and row["draft_generation"] == generation and row["content_json"] == _normalize(content):
                    return _view(row)  # saved already, only the response was lost: no further write
                if row["draft_generation"] != draft_generation:
                    raise StaleDraft([{"field": "draft_generation", "expected": draft_generation,
                                       "current": row["draft_generation"]}], has_open_draft=bool(row["is_open"]))
                edit_id = row["edit_id"] if row["is_open"] else new_id("edit")  # a closed draft starts a new edit
                conn.execute(
                    "UPDATE lesson_drafts SET base_revision=%s, draft_generation=%s, content_json=%s, edit_id=%s,"
                    " save_token=%s, is_open=1, updated_at=%s WHERE lesson_id=%s",
                    (base_revision, generation, _normalize(content), edit_id, save_token, self.clock.now(), lesson_id),
                )
                return {"lesson_id": lesson_id, "base_revision": base_revision, "draft_generation": generation,
                        "content": content, "edit_id": edit_id, "save_token": save_token}
            edit_id = new_id("edit")
            conn.execute(
                "INSERT INTO lesson_drafts(lesson_id, owner_ref, base_revision, draft_generation, content_json,"
                " edit_id, save_token, updated_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (lesson_id, owner, base_revision, generation, _normalize(content),
                 edit_id, save_token, self.clock.now()),
            )
        return {"lesson_id": lesson_id, "base_revision": base_revision, "draft_generation": generation,
                "content": content, "edit_id": edit_id, "save_token": save_token}

    def get_draft(self, owner: str, lesson_id: str) -> dict:
        with self.store.connect() as conn:
            row = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=%s", (lesson_id,)).fetchone()
            if row is None or row["owner_ref"] != owner:
                raise AppError("NOT_FOUND", "lesson not found")
            _ensure_visible(conn, lesson_id)
            if row["is_open"]:
                return _view(row)
            latest = conn.execute("SELECT * FROM lesson_revisions WHERE lesson_id=%s", (lesson_id,)).fetchone()
        return {"lesson_id": lesson_id, "base_revision": latest["revision"], "draft_generation": row["draft_generation"],
                "content": json.loads(latest["content_json"]), "edit_id": None, "save_token": None}

    def confirm(self, owner: str, lesson_id: str, *, request_key: str, base_revision: int,
                draft_generation: int) -> dict:
        """Reserve the command, then commit the version in a second transaction.

        Returns the receipt (state ``committed``), or ``{"state": "reserved", ...}`` while another
        holder's reservation is still within its lease (HTTP 202 later).
        """
        return self.confirm_with_status(owner, lesson_id, request_key=request_key, base_revision=base_revision,
                                        draft_generation=draft_generation)[1]

    def confirm_with_status(self, owner: str, lesson_id: str, *, request_key: str, base_revision: int,
                            draft_generation: int) -> tuple[str, dict]:
        """Like ``confirm`` but also says what happened: ``created`` (201), ``replayed`` (200), ``pending`` (202)."""
        reservation = self.reserve_confirm(owner, lesson_id, request_key=request_key,
                                           base_revision=base_revision, draft_generation=draft_generation)
        if reservation["outcome"] == "replay":
            return "replayed", reservation["receipt"]
        if reservation["outcome"] == "pending":
            return "pending", {"command_id": reservation["command_id"], "state": "reserved"}
        try:
            receipt, created = self._commit(reservation)
        except Exception:
            self._release(reservation["command_id"])
            raise
        return ("created" if created else "replayed"), receipt

    def reserve_confirm(self, owner: str, lesson_id: str, *, request_key: str, base_revision: int,
                        draft_generation: int) -> dict:
        """Step 1: commit a reservation for the command key (or find the existing record)."""
        now = self.clock.now()
        request_digest = digest({"kind": COMMIT_KIND, "lesson_id": lesson_id, "base_revision": base_revision,
                                 "draft_generation": draft_generation})
        with self.store.connect() as conn, tx(conn):
            prior = conn.execute("SELECT * FROM commands WHERE owner_ref=%s AND kind=%s AND request_key=%s",
                                 (owner, COMMIT_KIND, request_key)).fetchone()
            if prior is not None:
                if prior["state"] == "expired" or (prior["expires_at"] and now >= prior["expires_at"]):
                    raise ReceiptExpired(COMMIT_KIND, prior["expires_at"])  # before the digest check: an expired key answers 410 for any content
                if prior["request_digest"] != request_digest:
                    raise AppError("IDEMPOTENCY_CONFLICT", "request_key reused with a different request")
                if prior["state"] == "committed":
                    return {"outcome": "replay", "receipt": json.loads(prior["receipt_json"])}
                if now < prior["lease_until"]:
                    return {"outcome": "pending", "command_id": prior["command_id"]}
                _ensure_active(conn, lesson_id)
                conn.execute("UPDATE commands SET lease_until=%s WHERE command_id=%s AND state='reserved'",
                             (_after_seconds(now, RESERVATION_LEASE_SECONDS), prior["command_id"]))  # take over
                command_id = prior["command_id"]
            else:
                if conn.execute("SELECT 1 FROM lesson_drafts WHERE lesson_id=%s AND owner_ref=%s",
                                (lesson_id, owner)).fetchone() is None:
                    raise AppError("NOT_FOUND", "lesson not found")  # nothing is reserved for an impossible request
                _ensure_active(conn, lesson_id)
                command_id = new_id("command")
                conn.execute(
                    "INSERT INTO commands(command_id, owner_ref, kind, request_key, request_digest, state,"
                    " created_at, lease_until) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                    (command_id, owner, COMMIT_KIND, request_key, request_digest, "reserved", now,
                     _after_seconds(now, RESERVATION_LEASE_SECONDS)))
        return {"outcome": "reserved", "command_id": command_id, "owner": owner, "lesson_id": lesson_id,
                "base_revision": base_revision, "draft_generation": draft_generation}

    def commit_confirm(self, reservation: dict) -> dict:
        """Step 2: re-check the reservation, versions and generation, then write everything atomically."""
        try:
            return self._commit(reservation)[0]
        except Exception:
            self._release(reservation["command_id"])  # best effort; a crashed holder leaves it to the lease
            raise

    def _release(self, command_id: str) -> None:
        try:
            with self.store.connect() as conn, tx(conn):
                conn.execute("DELETE FROM commands WHERE command_id=%s AND state='reserved'", (command_id,))
        except Exception:
            pass

    def _commit(self, reservation: dict) -> tuple[dict, bool]:
        owner, lesson_id = reservation["owner"], reservation["lesson_id"]
        base_revision, draft_generation = reservation["base_revision"], reservation["draft_generation"]
        now = self.clock.now()
        with self.store.connect() as conn, tx(conn):
            command = conn.execute("SELECT * FROM commands WHERE command_id=%s",
                                   (reservation["command_id"],)).fetchone()
            if command is None:
                raise AppError("INVALID_PHASE", "reservation was released")
            if command["state"] == "committed":
                return json.loads(command["receipt_json"]), False  # another holder already committed it
            draft = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=%s AND owner_ref=%s",
                                 (lesson_id, owner)).fetchone()
            if draft is None:
                raise AppError("NOT_FOUND", "lesson not found")
            _ensure_active(conn, lesson_id)
            latest = conn.execute("SELECT * FROM lesson_revisions WHERE lesson_id=%s", (lesson_id,)).fetchone()
            current_revision = latest["revision"] if latest else 0
            conflicts = []
            if base_revision != current_revision:
                conflicts.append({"field": "base_revision", "expected": base_revision, "current": current_revision})
            if draft_generation != draft["draft_generation"]:
                conflicts.append({"field": "draft_generation", "expected": draft_generation,
                                  "current": draft["draft_generation"]})
            if conflicts:
                raise StaleDraft(conflicts, has_open_draft=bool(draft["is_open"]))
            if not draft["is_open"]:
                raise ConfirmRejected("no open draft to confirm")
            if latest is not None and latest["content_json"] == draft["content_json"]:
                raise ConfirmRejected("draft equals the latest copy", reason="no_change")
            revision = base_revision + 1
            conn.execute(
                "INSERT INTO lesson_revisions(lesson_id, owner_ref, revision, content_json, confirmed_at)"
                " VALUES (%s,%s,%s,%s,%s) ON CONFLICT(lesson_id) DO UPDATE SET revision=excluded.revision,"
                " content_json=excluded.content_json, confirmed_at=excluded.confirmed_at",
                (lesson_id, owner, revision, draft["content_json"], now))
            conn.execute("UPDATE lesson_drafts SET is_open=0, updated_at=%s WHERE lesson_id=%s", (now, lesson_id))
            receipt = {"command_id": reservation["command_id"], "state": "committed", "lesson_id": lesson_id,
                       "revision": revision, "confirmed_at": now}
            conn.execute(
                "UPDATE commands SET state='committed', receipt_json=%s, confirmed_at=%s, expires_at=%s, lease_until=NULL"
                " WHERE command_id=%s AND state='reserved'",
                (json.dumps(receipt), now, _expires_at(now), reservation["command_id"]))
        return receipt, True

    def get_lesson(self, owner: str, lesson_id: str) -> dict:
        with self.store.connect() as conn:
            row = conn.execute("SELECT * FROM lesson_revisions WHERE lesson_id=%s AND owner_ref=%s",
                               (lesson_id, owner)).fetchone()
            if row is not None:
                _ensure_visible(conn, lesson_id)
        if row is None:
            raise AppError("NOT_FOUND", "lesson not found")
        return {"lesson_id": lesson_id, "revision": row["revision"], "content": json.loads(row["content_json"])}

    def command_result(self, owner: str, kind: str, request_key: str) -> dict:
        """Stored result of a command by key. Read only: no re-execution and no write."""
        with self.store.connect() as conn:
            row = conn.execute("SELECT * FROM commands WHERE owner_ref=%s AND kind=%s AND request_key=%s",
                               (owner, kind, request_key)).fetchone()
        if row is None:
            raise AppError("NOT_FOUND", "command not found")  # not proof that nothing was committed
        if row["state"] == "expired" or (row["expires_at"] and self.clock.now() >= row["expires_at"]):
            raise ReceiptExpired(kind, row["expires_at"])
        if row["state"] == "reserved":
            return {"command_id": row["command_id"], "state": "reserved"}
        return json.loads(row["receipt_json"])

    def expire_receipts(self) -> int:
        """Cleanup: drop receipts that are past expiry but keep the minimal used-key record."""
        with self.store.connect() as conn, tx(conn):
            return conn.execute(
                "UPDATE commands SET state='expired', receipt_json=NULL WHERE state='committed' AND expires_at<=%s",
                (self.clock.now(),)).rowcount

    def record_applied(self, owner: str, lesson_id: str, *, platform: str, object_kind: str, registration_id: str,
                       target_id: str, account_ref: str, lesson_revision: int, confirmed_values: dict,
                       complete: bool) -> dict:
        """Record what an independent observation confirmed on one exact product of one verified account.

        Never the draft or latest copy. Two products of the same kind on one lesson keep separate values.
        """
        if not target_id or not account_ref:
            raise AppError("INVALID_REQUEST", "the exact product and account are required")
        now = self.clock.now()
        with self.store.connect() as conn, tx(conn):
            _require_lesson(conn, owner, lesson_id)
            row = conn.execute("SELECT * FROM lesson_applied WHERE lesson_id=%s AND platform=%s AND object_kind=%s"
                               " AND target_id=%s", (lesson_id, platform, object_kind, target_id)).fetchone()
            if row is not None and row["account_ref"] != account_ref:
                raise AppError("ACCOUNT_MISMATCH", "the product is bound to another verified account")
            if row is None:
                values, revision = dict(confirmed_values), lesson_revision
                conn.execute(
                    "INSERT INTO lesson_applied(lesson_id, owner_ref, platform, object_kind, target_id, account_ref,"
                    " registration_id, lesson_revision, values_json, confirmed_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (lesson_id, owner, platform, object_kind, target_id, account_ref, registration_id, revision,
                     _normalize(values), now))
            else:
                values = {**json.loads(row["values_json"]), **confirmed_values}  # only confirmed fields change
                # the recorded revision moves only when every prepared field was confirmed: a partial
                # confirmation must not claim that older, unconfirmed values belong to the newer revision
                revision = lesson_revision if complete else row["lesson_revision"]
                conn.execute(
                    "UPDATE lesson_applied SET registration_id=%s, lesson_revision=%s, values_json=%s, confirmed_at=%s"
                    " WHERE lesson_id=%s AND platform=%s AND object_kind=%s AND target_id=%s",
                    (registration_id, revision, _normalize(values), now, lesson_id, platform, object_kind, target_id))
        return {"platform": platform, "object_kind": object_kind, "target_id": target_id, "account_ref": account_ref,
                "registration_id": registration_id, "lesson_revision": revision, "values": values,
                "confirmed_at": now}

    def get_applied(self, owner: str, lesson_id: str) -> list[dict]:
        with self.store.connect() as conn:
            _require_lesson(conn, owner, lesson_id)
            rows = conn.execute("SELECT * FROM lesson_applied WHERE lesson_id=%s AND owner_ref=%s"
                                " ORDER BY platform, object_kind, target_id", (lesson_id, owner)).fetchall()
        return [{"platform": r["platform"], "object_kind": r["object_kind"], "target_id": r["target_id"],
                 "account_ref": r["account_ref"], "registration_id": r["registration_id"],
                 "lesson_revision": r["lesson_revision"], "values": json.loads(r["values_json"]),
                 "confirmed_at": r["confirmed_at"]} for r in rows]

    def deletion_impact(self, owner: str, lesson_id: str) -> dict:
        """What a deletion request touches. Accepted work in progress is listed, it no longer refuses the request."""
        with self.store.connect() as conn:
            _require_lesson(conn, owner, lesson_id)
            _ensure_visible(conn, lesson_id)
            return self._impact(conn, owner, lesson_id)

    def _impact(self, conn, owner: str, lesson_id: str) -> dict:
        draft = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=%s", (lesson_id,)).fetchone()
        latest = conn.execute("SELECT revision FROM lesson_revisions WHERE lesson_id=%s", (lesson_id,)).fetchone()
        refs = [{"kind": "active_registration", "ref": ref} for ref in self._active_registrations(owner, lesson_id)]
        if draft["is_open"]:
            refs.append({"kind": "open_draft", "ref": draft["edit_id"]})
        for row in conn.execute("SELECT * FROM lesson_applied WHERE lesson_id=%s"
                                " ORDER BY platform, object_kind, target_id", (lesson_id,)):
            refs.append({"kind": "external_post", "ref": f"{row['platform']}:{row['object_kind']}:{row['target_id']}"})
        state = {"revision": latest["revision"] if latest else 0, "generation": draft["draft_generation"],
                 "refs": sorted(f"{r['kind']}={r['ref']}" for r in refs)}
        return {"impact_ref": digest(state), "blockers": [], "affected_refs": refs}

    def retire(self, owner: str, lesson_id: str, *, request_key: str, base_revision: int, impact_ref: str) -> dict:
        now = self.clock.now()
        request_digest = digest({"kind": RETIRE_KIND, "lesson_id": lesson_id, "base_revision": base_revision,
                                 "impact_ref": impact_ref})
        with self.store.connect() as conn, tx(conn):
            prior = conn.execute("SELECT * FROM commands WHERE owner_ref=%s AND kind=%s AND request_key=%s",
                                 (owner, RETIRE_KIND, request_key)).fetchone()
            if prior is not None:
                if prior["state"] == "expired" or (prior["expires_at"] and now >= prior["expires_at"]):
                    raise ReceiptExpired(RETIRE_KIND, prior["expires_at"])  # any content: the used key answers 410
                if prior["request_digest"] != request_digest:
                    raise AppError("IDEMPOTENCY_CONFLICT", "request_key reused with a different request")
                return json.loads(prior["receipt_json"])
            _require_lesson(conn, owner, lesson_id)
            _ensure_active(conn, lesson_id)
            latest = conn.execute("SELECT revision FROM lesson_revisions WHERE lesson_id=%s", (lesson_id,)).fetchone()
            current_revision = latest["revision"] if latest else 0
            if base_revision != current_revision:
                raise StaleDraft([{"field": "base_revision", "expected": base_revision, "current": current_revision}],
                                 has_open_draft=bool(conn.execute("SELECT is_open FROM lesson_drafts WHERE lesson_id=%s",
                                                                  (lesson_id,)).fetchone()["is_open"]))
            impact = self._impact(conn, owner, lesson_id)
            if impact["impact_ref"] != impact_ref:
                raise AppError("APPROVAL_INVALID", "the deletion impact changed; review it again")
            conn.execute("INSERT INTO lesson_lifecycle(lesson_id, owner_ref, state, retire_requested_at)"
                         " VALUES (%s,%s,%s,%s)", (lesson_id, owner, "DELETING", now))
            conn.execute("UPDATE lesson_drafts SET is_open=0, updated_at=%s WHERE lesson_id=%s", (now, lesson_id))
            command_id = new_id("command")
            receipt = {"command_id": command_id, "lesson_id": lesson_id, "state": "retired"}
            conn.execute(
                "INSERT INTO commands(command_id, owner_ref, kind, request_key, request_digest, state, receipt_json,"
                " created_at, confirmed_at, expires_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (command_id, owner, RETIRE_KIND, request_key, request_digest, "committed", json.dumps(receipt), now,
                 now, _expires_at(now)))
        return receipt

    def close_retention_wait(self, owner: str, lesson_id: str) -> bool:
        """Start the 30-day retention count once every accepted work has ended and no result is left open.

        ``active_registrations`` must list work that is still running or whose result is unknown and has not been
        confirmed or handed back to the teacher. While it is not empty nothing is counted. Returns whether the count
        is running.
        """
        now = self.clock.now()
        with self.store.connect() as conn, tx(conn):
            row = _lifecycle(conn, lesson_id)
            if row is None or row["owner_ref"] != owner:
                raise AppError("NOT_FOUND", "lesson not found")
            if self._active_registrations(owner, lesson_id):
                return False
            if row["retention_started_at"] is None:
                conn.execute("UPDATE lesson_lifecycle SET retention_started_at=%s WHERE lesson_id=%s", (now, lesson_id))
            return True

    def purge_retired(self) -> int:
        """End of retention: delete the drafts, latest copy and applied copy of lessons whose 30 days have passed.

        The lesson becomes DELETED. Used-key records in ``commands`` are kept (they follow the receipt policy).
        """
        now = self.clock.now()
        purged = 0
        with self.store.connect() as conn, tx(conn):
            due = conn.execute("SELECT lesson_id FROM lesson_lifecycle WHERE state='DELETING'"
                               " AND retention_started_at IS NOT NULL").fetchall()
            for row in due:
                started = conn.execute("SELECT retention_started_at FROM lesson_lifecycle WHERE lesson_id=%s",
                                       (row["lesson_id"],)).fetchone()["retention_started_at"]
                if now < _expires_at(started):
                    continue
                for table in ("lesson_drafts", "lesson_revisions", "lesson_applied"):
                    conn.execute(f"DELETE FROM {table} WHERE lesson_id=%s", (row["lesson_id"],))
                conn.execute("UPDATE lesson_lifecycle SET state='DELETED', deleted_at=%s WHERE lesson_id=%s",
                             (now, row["lesson_id"]))
                purged += 1
        return purged

    def registration_summary(self, owner: str, lesson_id: str) -> dict:
        """The goals of one lesson with counts. Only terminal accepted goals have a verdict; unaccepted goals
        are never counted as running, terminal or judged. An empty or all-unaccepted bundle is not finished."""
        with self.store.connect() as conn:
            _require_lesson(conn, owner, lesson_id)  # visible while DELETING: results stay checkable
            latest = conn.execute("SELECT revision FROM lesson_revisions WHERE lesson_id=%s", (lesson_id,)).fetchone()
        items = self._registration_items(owner, lesson_id)
        counts = {"confirmed": 0, "unknown": 0, "not_reached": 0, "failed": 0}
        accepted = running = terminal = 0
        for item in items:
            if item["acceptance_state"] == "not_accepted":
                if item["job_state"] is not None or item["goal_verdict"] is not None:
                    raise AppError("RUNTIME_ERROR", "an unaccepted goal cannot have a run state or verdict")
                continue
            accepted += 1
            if item["job_state"] in ("active", "stopping"):
                running += 1
            elif item["job_state"] in ("done", "stopped"):
                if item["goal_verdict"] not in counts:
                    raise AppError("RUNTIME_ERROR", "a finished goal must carry a verdict")
                terminal += 1
                counts[item["goal_verdict"]] += 1
            else:
                raise AppError("RUNTIME_ERROR", "an accepted goal must have a run state")
        return {"lesson_id": lesson_id, "latest_revision": latest["revision"] if latest else 0,
                "summary": {"accepted_count": accepted, "running_count": running, "terminal_count": terminal,
                            "not_accepted_count": len(items) - accepted,
                            "all_accepted_terminal": accepted >= 1 and terminal == accepted,
                            "verdict_counts": counts},
                "items": items}
