-- R03 lesson save flow: SQLite schema draft (2026-11-30). NOT product code.
-- Target: product/lesson-registration/src/lesson_registration/app/store/schema.sql once a TASK exists.
-- Source: R02 DB detail design (PostgreSQL logical) + 11/30 R02 third-reply agreement.
-- Name map (product `sources` already means immutable raw text):
--   R02 sources -> lessons, source_edits -> lesson_edits, source_revisions -> lesson_revisions.

-- Idempotency ledger for every command kind. Cleanup never deletes a row: it sets
-- state='expired' and clears request_digest, receipt_ref, scope_json and lesson_id, so a
-- reused key is always recognised. reserved rows are never cleaned.
-- Minimal record kept after cleanup (R02 4th reply): command_id, owner_ref, kind,
-- request_key, state, expires_at. created_at and confirmed_at are content-free timestamps
-- and stay as NOT NULL bookkeeping.
-- NULL rules:
--   confirmed_at, expires_at : NULL  <=> state='reserved'
--   request_digest           : NULL  <=> state='expired'
--   receipt_ref              : value <=> state IN ('committed','rejected')
--   scope_json, lesson_id    : optional; always NULL when state='expired'
CREATE TABLE IF NOT EXISTS commands (
    command_id     TEXT PRIMARY KEY,
    owner_ref      TEXT NOT NULL,
    kind           TEXT NOT NULL CHECK (kind IN ('lesson.draft', 'lesson.commit', 'lesson.retire')),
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
    CHECK ((state = 'reserved') = (confirmed_at IS NULL)),
    CHECK ((state = 'reserved') = (expires_at IS NULL)),
    CHECK ((state = 'expired') = (request_digest IS NULL)),
    CHECK ((state IN ('committed', 'rejected')) = (receipt_ref IS NOT NULL)),
    CHECK (state <> 'expired' OR (scope_json IS NULL AND lesson_id IS NULL))
);
CREATE INDEX IF NOT EXISTS commands_expiry ON commands(state, expires_at);

-- Lesson anchor. The id is reserved at the first draft save; the row is OBJ.LESSON only once
-- latest_revision is set by B.SAVE_NEW (revision 1). Until then it is an id reservation for the
-- open OBJ.NEW_EDIT and never appears in lesson reads or lists.
-- (previously: The id is issued at the first draft save.) latest_revision is NULL until the
-- first commit (API exposes it as 0); committed revisions start at 1.
-- last_generation is the highest draft generation ever issued and is never reused.
CREATE TABLE IF NOT EXISTS lessons (
    lesson_id       TEXT PRIMARY KEY,
    owner_ref       TEXT NOT NULL,
    latest_revision INTEGER CHECK (latest_revision > 0),
    last_generation INTEGER NOT NULL DEFAULT 0 CHECK (last_generation >= 0),
    -- AX03: absent (reserved id, no revision) -> managed (B.SAVE_NEW) -> retired (ACT.DELETE_LESSON)
    management_state TEXT NOT NULL DEFAULT 'absent' CHECK (management_state IN ('absent', 'managed', 'retired')),
    retired_at      TEXT,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    CHECK ((management_state = 'absent') = (latest_revision IS NULL)),
    CHECK ((management_state = 'retired') = (retired_at IS NOT NULL))
);

-- Draft (edit session) = TERM-DELTA OBJ.NEW_EDIT / OBJ.EXISTING_EDIT, identity owner+edit_id.
-- State follows ST.EDIT_LIFECYCLE (open/saved/discarded). One open edit per lesson; saved/discarded rows are kept.
-- generation = TERM-DELTA draft_revision (API name draft_generation).
-- base_revision is NULL for a lesson never committed (API 0); otherwise it is the revision number
-- the edit started from, used only for the concurrency check (no FK: past contents are not kept).
CREATE TABLE IF NOT EXISTS lesson_edits (
    edit_id            TEXT PRIMARY KEY,
    lesson_id          TEXT NOT NULL REFERENCES lessons(lesson_id),
    owner_ref          TEXT NOT NULL,
    base_revision      INTEGER CHECK (base_revision > 0),
    generation         INTEGER NOT NULL CHECK (generation > 0),
    content_json       TEXT NOT NULL,
    state              TEXT NOT NULL CHECK (state IN ('open', 'saved', 'discarded')),
    committed_revision INTEGER,
    updated_at         TEXT NOT NULL,
    UNIQUE (lesson_id, generation),
    CHECK ((state = 'saved') = (committed_revision IS NOT NULL))
);
CREATE UNIQUE INDEX IF NOT EXISTS lesson_edits_one_open ON lesson_edits(lesson_id) WHERE state = 'open';

-- Latest committed copy (최근 저장본): at most one row per lesson (11/30 team meeting, R02 PR #70).
-- Each commit replaces the row and the revision number keeps increasing; past contents are not
-- kept. Accepted registrations keep their own frozen input in jobs.accepted_scope (I07).
-- NOTE: conflicts with common baseline D02/I05 (all revisions kept) until R01 updates it.
-- source_id optionally points at the existing immutable raw-text row.
CREATE TABLE IF NOT EXISTS lesson_revisions (
    lesson_id    TEXT PRIMARY KEY REFERENCES lessons(lesson_id),
    revision     INTEGER NOT NULL CHECK (revision > 0),
    content_json TEXT NOT NULL,
    source_id    TEXT REFERENCES sources(source_id),
    command_id   TEXT NOT NULL UNIQUE REFERENCES commands(command_id),
    committed_at TEXT NOT NULL
);

-- Registered copy (등록본): one per lesson, holding the confirmed values per external target.
-- A target entry is written only when that target's effect is confirmed (goal_verdict confirmed);
-- preparation, submission, failure or unknown never overwrite it. values_json is the accepted
-- input that was confirmed (jobs.accepted_scope values), not an external readback (R05 scope).
CREATE TABLE IF NOT EXISTS lesson_registered_values (
    lesson_id        TEXT NOT NULL REFERENCES lessons(lesson_id),
    target_key       TEXT NOT NULL,
    platform         TEXT NOT NULL,
    object_kind      TEXT NOT NULL,
    registration_id  TEXT NOT NULL REFERENCES registrations(registration_id),
    lesson_revision  INTEGER NOT NULL CHECK (lesson_revision > 0),
    values_json      TEXT NOT NULL,
    confirmed_at     TEXT NOT NULL,
    PRIMARY KEY (lesson_id, target_key)
);

-- Commit transaction (BEGIN IMMEDIATE), after the reservation was committed separately:
--   1. re-check commands.state='reserved' for this command_id
--   2. compare base_revision with lessons.latest_revision and draft_generation with the open
--      edit's generation; on mismatch return only the mismatched {field, expected, current}
--   3. UPSERT lesson_revisions (one row per lesson) with revision COALESCE(latest_revision, 0) + 1
--   4. UPDATE lessons.latest_revision
--   5. UPDATE lesson_edits SET state='saved', committed_revision
--   6. UPDATE commands SET state='committed', receipt_ref, confirmed_at, expires_at = +30 days
-- Any failure before COMMIT rolls back 3-6; the reservation stays reserved (lookup -> 202).
--
-- Cleanup (any time, idempotent):
--   UPDATE commands SET state='expired', request_digest=NULL, receipt_ref=NULL, scope_json=NULL,
--          lesson_id=NULL
--   WHERE state IN ('committed','rejected') AND expires_at <= :now;

-- Registration -> lesson revision link (R02 6th reply, adjusted for latest-only retention).
-- registrations is an existing product table: the two columns are added by a one-time migration.
-- Past revisions are not kept, so the link is checked against the latest revision when it is set
-- (H4 create, H5 rebase) and frozen after acceptance; H7 re-checks "still latest" in the Store.
-- Migration (run once, guarded by PRAGMA table_info(registrations)):
--   ALTER TABLE registrations ADD COLUMN lesson_id TEXT;
--   ALTER TABLE registrations ADD COLUMN lesson_revision INTEGER;
-- Legacy registrations keep both NULL: H8/H9 reads unchanged, excluded from lesson summary.
CREATE TRIGGER IF NOT EXISTS registrations_lesson_link_insert
BEFORE INSERT ON registrations
WHEN NEW.lesson_id IS NOT NULL OR NEW.lesson_revision IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'lesson_id and lesson_revision must be set together')
    WHERE NEW.lesson_id IS NULL OR NEW.lesson_revision IS NULL;
    SELECT RAISE(ABORT, 'lesson revision is not the latest for this owner')
    WHERE NOT EXISTS (SELECT 1 FROM lessons l
                      WHERE l.lesson_id = NEW.lesson_id AND l.latest_revision = NEW.lesson_revision
                        AND l.owner_ref = NEW.owner_ref AND l.management_state = 'managed');
END;
CREATE TRIGGER IF NOT EXISTS registrations_lesson_link_update
BEFORE UPDATE OF lesson_id, lesson_revision ON registrations
BEGIN
    -- I07: the lesson revision is frozen once the registration is accepted.
    SELECT RAISE(ABORT, 'lesson link is frozen after acceptance')
    WHERE OLD.job_state IS NOT NULL
      AND (NEW.lesson_id IS NOT OLD.lesson_id OR NEW.lesson_revision IS NOT OLD.lesson_revision);
    SELECT RAISE(ABORT, 'lesson_id and lesson_revision must be set together')
    WHERE (NEW.lesson_id IS NULL) <> (NEW.lesson_revision IS NULL);
    SELECT RAISE(ABORT, 'lesson revision is not the latest for this owner')
    WHERE NEW.lesson_id IS NOT NULL
      AND (NEW.lesson_id IS NOT OLD.lesson_id OR NEW.lesson_revision IS NOT OLD.lesson_revision)
      AND NOT EXISTS (SELECT 1 FROM lessons l
                      WHERE l.lesson_id = NEW.lesson_id AND l.latest_revision = NEW.lesson_revision
                        AND l.owner_ref = NEW.owner_ref AND l.management_state = 'managed');
END;
