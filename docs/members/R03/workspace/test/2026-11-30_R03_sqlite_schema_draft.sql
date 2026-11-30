-- R03 lesson save flow: SQLite schema draft (2026-11-30). NOT product code.
-- Target: product/lesson-registration/src/lesson_registration/app/store/schema.sql once a TASK exists.
-- Source: R02 DB detail design (PostgreSQL logical) + 11/30 R02 third-reply agreement.
-- Name map (product `sources` already means immutable raw text):
--   R02 sources -> lessons, source_edits -> lesson_edits, source_revisions -> lesson_revisions.

-- Idempotency ledger for every command kind. Cleanup never deletes a row: it sets
-- state='expired' and clears receipt_ref, request_digest and scope_json, so a reused key
-- is always recognised. reserved rows are never cleaned.
CREATE TABLE IF NOT EXISTS commands (
    command_id     TEXT PRIMARY KEY,
    owner_ref      TEXT NOT NULL,
    kind           TEXT NOT NULL,
    request_key    TEXT NOT NULL,
    request_digest TEXT,
    state          TEXT NOT NULL CHECK (state IN ('reserved', 'committed', 'rejected', 'expired')),
    receipt_ref    TEXT,
    scope_json     TEXT,
    lesson_id      TEXT REFERENCES lessons(lesson_id),
    created_at     TEXT NOT NULL,
    confirmed_at   TEXT,
    expires_at     TEXT,
    UNIQUE (owner_ref, kind, request_key),
    CHECK (state = 'reserved' OR (confirmed_at IS NOT NULL AND expires_at IS NOT NULL)),
    CHECK (state <> 'expired' OR (receipt_ref IS NULL AND request_digest IS NULL AND scope_json IS NULL)),
    CHECK (state = 'expired' OR request_digest IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS commands_expiry ON commands(state, expires_at);

-- Lesson anchor. The id is fixed at the first draft save; latest_revision 0 = not committed yet.
-- last_generation is the highest draft generation ever issued and is never reused.
CREATE TABLE IF NOT EXISTS lessons (
    lesson_id       TEXT PRIMARY KEY,
    owner_ref       TEXT NOT NULL,
    latest_revision INTEGER NOT NULL DEFAULT 0 CHECK (latest_revision >= 0),
    last_generation INTEGER NOT NULL DEFAULT 0 CHECK (last_generation >= 0),
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

-- Draft (edit session). One open edit per lesson; committed/discarded rows are kept.
CREATE TABLE IF NOT EXISTS lesson_edits (
    edit_id            TEXT PRIMARY KEY,
    lesson_id          TEXT NOT NULL REFERENCES lessons(lesson_id),
    owner_ref          TEXT NOT NULL,
    base_revision      INTEGER NOT NULL CHECK (base_revision >= 0),
    generation         INTEGER NOT NULL CHECK (generation > 0),
    content_json       TEXT NOT NULL,
    state              TEXT NOT NULL CHECK (state IN ('open', 'committed', 'discarded')),
    committed_revision INTEGER,
    updated_at         TEXT NOT NULL,
    UNIQUE (lesson_id, generation),
    CHECK ((state = 'committed') = (committed_revision IS NOT NULL))
);
CREATE UNIQUE INDEX IF NOT EXISTS lesson_edits_one_open ON lesson_edits(lesson_id) WHERE state = 'open';

-- Immutable committed revisions. The general Store has no UPDATE/DELETE path.
-- source_id optionally points at the existing immutable raw-text row.
CREATE TABLE IF NOT EXISTS lesson_revisions (
    lesson_id    TEXT NOT NULL REFERENCES lessons(lesson_id),
    revision     INTEGER NOT NULL CHECK (revision > 0),
    content_json TEXT NOT NULL,
    source_id    TEXT REFERENCES sources(source_id),
    command_id   TEXT NOT NULL UNIQUE REFERENCES commands(command_id),
    committed_at TEXT NOT NULL,
    PRIMARY KEY (lesson_id, revision)
);

-- Commit transaction (BEGIN IMMEDIATE), after the reservation was committed separately:
--   1. re-check commands.state='reserved' for this command_id
--   2. compare base_revision with lessons.latest_revision and draft_generation with the open
--      edit's generation; on mismatch return only the mismatched {field, expected, current}
--   3. INSERT lesson_revisions (latest_revision + 1)
--   4. UPDATE lessons.latest_revision
--   5. UPDATE lesson_edits SET state='committed', committed_revision
--   6. UPDATE commands SET state='committed', receipt_ref, confirmed_at, expires_at = +30 days
-- Any failure before COMMIT rolls back 3-6; the reservation stays reserved (lookup -> 202).
--
-- Cleanup (any time, idempotent):
--   UPDATE commands SET state='expired', receipt_ref=NULL, request_digest=NULL, scope_json=NULL
--   WHERE state IN ('committed','rejected') AND expires_at <= :now;
