-- R01 candidate migration. Apply only after checking/repairing legacy rows.
-- Preserve every copy; this migration refuses to delete or rewrite data.
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM lessons WHERE copies = '{}'::jsonb) THEN
    RAISE EXCEPTION 'R1_MIGRATION_BLOCKED_EMPTY_COPIES: inspect and preserve affected lesson rows first'
      USING ERRCODE = '23514';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conrelid = 'lessons'::regclass AND conname = 'lessons_copies_nonempty'
  ) THEN
    ALTER TABLE lessons
      ADD CONSTRAINT lessons_copies_nonempty CHECK (copies <> '{}'::jsonb) NOT VALID;
  END IF;
END $$;

ALTER TABLE lessons VALIDATE CONSTRAINT lessons_copies_nonempty;
