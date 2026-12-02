"""Lesson draft save/read (R03 design 12/02). Own tables; the pinned H1-H9 store schema is untouched."""

from __future__ import annotations

import json

from .errors import AppError
from .ids import new_id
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
    updated_at       TEXT NOT NULL
);
"""


def _normalize(content: dict) -> str:
    return json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _view(row) -> dict:
    return {"lesson_id": row["lesson_id"], "base_revision": row["base_revision"],
            "draft_generation": row["draft_generation"], "content": json.loads(row["content_json"]),
            "edit_id": row["edit_id"], "save_token": row["save_token"]}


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
    def __init__(self, store: Store, clock: Clock) -> None:
        self.store = store
        self.clock = clock
        with self.store.connect() as conn:
            conn.executescript(LESSON_SCHEMA)

    def save_draft(self, owner: str, lesson_id: str, *, base_revision: int, draft_generation: int,
                   content: dict, save_token: str | None) -> dict:
        with self.store.connect() as conn, tx(conn):
            row = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=?", (lesson_id,)).fetchone()
            generation = draft_generation + 1
            if row is not None:
                if row["owner_ref"] != owner:
                    raise AppError("NOT_FOUND", "lesson not found")  # same answer as a missing id: no existence leak
                if row["draft_generation"] == generation and row["content_json"] == _normalize(content):
                    return _view(row)  # saved already, only the response was lost: no further write
                if row["draft_generation"] != draft_generation:
                    raise StaleDraft([{"field": "draft_generation", "expected": draft_generation,
                                       "current": row["draft_generation"]}], has_open_draft=True)
                conn.execute(
                    "UPDATE lesson_drafts SET draft_generation=?, content_json=?, save_token=?, updated_at=?"
                    " WHERE lesson_id=?",
                    (generation, _normalize(content), save_token, self.clock.now(), lesson_id),
                )
                return {"lesson_id": lesson_id, "base_revision": base_revision, "draft_generation": generation,
                        "content": content, "edit_id": row["edit_id"], "save_token": save_token}
            edit_id = new_id("edit")
            conn.execute(
                "INSERT INTO lesson_drafts(lesson_id, owner_ref, base_revision, draft_generation, content_json,"
                " edit_id, save_token, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (lesson_id, owner, base_revision, generation, _normalize(content),
                 edit_id, save_token, self.clock.now()),
            )
        return {"lesson_id": lesson_id, "base_revision": base_revision, "draft_generation": generation,
                "content": content, "edit_id": edit_id, "save_token": save_token}

    def get_draft(self, owner: str, lesson_id: str) -> dict:
        with self.store.connect() as conn:
            row = conn.execute("SELECT * FROM lesson_drafts WHERE lesson_id=?", (lesson_id,)).fetchone()
        if row is None or row["owner_ref"] != owner:
            raise AppError("NOT_FOUND", "lesson not found")
        return _view(row)
