-- PostgreSQL 14 candidate. Not executed on PostgreSQL.
-- No product migration. All control events and audit events use the same immutable table.
BEGIN;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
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
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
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
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 account_id bigint NOT NULL REFERENCES accounts(id),
 type text NOT NULL CHECK (type IN ('REQUEST','START','END')),
 operation jsonb CHECK (operation IS NULL OR jsonb_typeof(operation)='object'),
 record_refs bigint[] NOT NULL DEFAULT '{}'::bigint[] CHECK (array_position(record_refs,NULL::bigint) IS NULL),
 request_key text CHECK (request_key IS NULL OR btrim(request_key)<>''),
 result jsonb CHECK (result IS NULL OR jsonb_typeof(result)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK ((type='END')=(operation IS NULL)), CHECK ((type='END')=(result IS NOT NULL)),
 CHECK (type='REQUEST' OR request_key IS NULL), CHECK (type<>'END' OR cardinality(record_refs)=1 AND array_lower(record_refs,1)=1)
);
CREATE UNIQUE INDEX operations_request_key ON operations(account_id,request_key) WHERE type='REQUEST' AND request_key IS NOT NULL;
CREATE UNIQUE INDEX operations_one_end ON operations ((record_refs[1])) WHERE type='END';
CREATE INDEX operations_account_id ON operations(account_id,id);
CREATE INDEX operations_refs ON operations USING gin(record_refs);
CREATE INDEX lessons_account ON lessons(account_id,id);
-- Runtime role has SELECT/INSERT on operations only (no UPDATE/DELETE/TRUNCATE).
-- Array references, JSON schema, exact END->START, authorization,
-- protected effect reservation, sequence of accepted saves and cleanup are service transaction rules.
-- PostgreSQL lock: one account-scoped admission lock, actual external effect scope lock when needed;
-- under READ COMMITTED take lock first then re-read in a separate statement. Never hold DB lock over browser I/O.
COMMIT;
