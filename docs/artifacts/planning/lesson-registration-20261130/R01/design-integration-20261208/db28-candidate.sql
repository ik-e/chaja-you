-- DB28 stateless PostgreSQL 14 candidate. NOT EXECUTED; no migration or activation.
-- SS01-11: necessary facts only. Logical execution protection and admission are service responsibilities.
BEGIN;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY (MAXVALUE 9007199254740991) PRIMARY KEY CHECK (id BETWEEN 1 AND 9007199254740991),
 google_sub text NOT NULL UNIQUE CHECK (btrim(google_sub) <> ''),
 settings jsonb NOT NULL DEFAULT '{"connections":{}}'::jsonb CHECK (jsonb_typeof(settings)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK (updated_at >= created_at), CHECK (retired_at IS NULL OR retired_at >= created_at)
);
CREATE TABLE platforms (
 id text PRIMARY KEY CHECK (btrim(id)<>''), name text NOT NULL CHECK (btrim(name)<>''),
 is_supported boolean NOT NULL, homepage_url text NOT NULL CHECK (homepage_url ~ '^https?://'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (updated_at>=created_at)
);
CREATE TABLE lessons (
 id bigint GENERATED ALWAYS AS IDENTITY (MAXVALUE 9007199254740991) PRIMARY KEY CHECK (id BETWEEN 1 AND 9007199254740991),
 account_id bigint NOT NULL REFERENCES accounts(id),
 draft jsonb CHECK (draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK (latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK (applied IS NULL OR CASE WHEN jsonb_typeof(applied)='array' THEN jsonb_array_length(applied)>0 ELSE false END),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(materials)='array'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), retired_at timestamptz,
 CHECK (draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL),
 CHECK (updated_at>=created_at), CHECK (retired_at IS NULL OR retired_at>=created_at)
);
CREATE TABLE operations (
 id bigint GENERATED ALWAYS AS IDENTITY (MAXVALUE 9007199254740991) PRIMARY KEY CHECK (id BETWEEN 1 AND 9007199254740991),
 account_id bigint NOT NULL REFERENCES accounts(id),
 type text NOT NULL CHECK (type IN ('REQUEST','START','END')),
 operation jsonb CHECK (operation IS NULL OR jsonb_typeof(operation)='object'),
 record_refs bigint[] NOT NULL DEFAULT '{}'::bigint[] CHECK (array_position(record_refs,NULL::bigint) IS NULL),
 result jsonb CHECK (result IS NULL OR jsonb_typeof(result)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK ((type='END')=(operation IS NULL)), CHECK ((type='END')=(result IS NOT NULL)),
 CHECK (cardinality(record_refs)=0 OR (array_ndims(record_refs)=1 AND array_lower(record_refs,1)=1)),
 CHECK (0 < ALL(record_refs) AND 9007199254740991 >= ALL(record_refs)),
 CHECK (type<>'END' OR cardinality(record_refs)=1)
);
-- Selected first lesson creation only: optional creation_ref lives inside validated REQUEST input.
-- Same owner/ref must compare exact intent; different content or create kind conflicts.
CREATE UNIQUE INDEX operations_new_lesson_ref ON operations (account_id, (operation->'input'->>'creation_ref'))
 WHERE type='REQUEST' AND operation->>'definition_id' IN ('Q10','Q11') AND operation->'input'->>'creation_ref' IS NOT NULL;
CREATE UNIQUE INDEX operations_one_end ON operations ((record_refs[1])) WHERE type='END';
CREATE INDEX operations_account_id ON operations(account_id,id);
CREATE INDEX operations_refs ON operations USING gin(record_refs);
CREATE INDEX lessons_account ON lessons(account_id,id);
-- Runtime role has SELECT/INSERT on operations only (no UPDATE/DELETE/TRUNCATE).
-- Array references, JSON schema, exact END->START, authorization, optional creation_ref validation,
-- protected effect reservation, sequence of accepted saves and cleanup are service transaction rules.
-- PostgreSQL lock: narrow relevant admission/target scope; same approved goal accepted once;
-- under READ COMMITTED take lock first then re-read in a separate statement. Never hold DB lock over browser I/O.
-- Before any external handoff commit minimal exact START/claim; ambiguous prior effects block further writes.
-- Existing Worker may derive eligible accepted goals; queue topology not mandated. No WAIT type.
-- Runtime grants, exact typed writer, ordered save and actual performer fence require implementation tests.
COMMIT;
