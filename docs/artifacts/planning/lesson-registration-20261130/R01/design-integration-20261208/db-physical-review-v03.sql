-- PostgreSQL 14 fresh-schema review candidate, not a migration or deployed schema.
-- Source: db-operations-review-v03.json at a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f
BEGIN;
CREATE SCHEMA chaja_db_review;
SET LOCAL search_path = chaja_db_review, pg_catalog;
CREATE FUNCTION valid_refs(v bigint[]) RETURNS boolean LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT cardinality(v)=0 OR (array_ndims(v)=1 AND array_lower(v,1)=1
 AND NOT EXISTS(SELECT 1 FROM unnest(v) AS u(x) WHERE x IS NULL OR x<1 OR x>9007199254740991)
 AND cardinality(v)=(SELECT count(DISTINCT x) FROM unnest(v) AS u(x)));
$$;
CREATE FUNCTION valid_material_urls(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
 IF jsonb_typeof(v)<>'array' THEN RETURN false; END IF;
 RETURN NOT EXISTS(SELECT 1 FROM jsonb_array_elements(v) AS u(x) WHERE jsonb_typeof(x)<>'string' OR (x #>> '{}') !~ '^https://[^[:space:]?#]+([?][^[:space:]#]*)?$')
 AND jsonb_array_length(v)=(SELECT count(DISTINCT x) FROM jsonb_array_elements(v) AS u(x));
END $$;
CREATE FUNCTION valid_settings(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
 IF jsonb_typeof(v)<>'object' THEN RETURN false; END IF;
 IF NOT (v ?& ARRAY['auth_storage','auth_discard_at','auth_storage_ref']) OR (SELECT count(*) FROM jsonb_object_keys(v))<>3 THEN RETURN false; END IF;
 IF v->>'auth_storage'='LOCAL' THEN RETURN v->'auth_discard_at'='null'::jsonb AND v->'auth_storage_ref'='null'::jsonb; END IF;
 IF v->>'auth_storage' IS DISTINCT FROM 'SERVER' THEN RETURN false; END IF;
 IF v->'auth_discard_at'='null'::jsonb THEN RETURN v->'auth_storage_ref'='null'::jsonb; END IF;
 RETURN jsonb_typeof(v->'auth_discard_at')='string' AND (v->>'auth_discard_at') ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})$'
 AND (v->'auth_storage_ref'='null'::jsonb OR (jsonb_typeof(v->'auth_storage_ref')='string' AND length(v->>'auth_storage_ref') BETWEEN 1 AND 256));
END $$;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 google_sub text COLLATE "C" NOT NULL UNIQUE CHECK(length(google_sub) BETWEEN 1 AND 255 AND google_sub ~ '^[!-~]+$'),
 settings jsonb NOT NULL DEFAULT '{"auth_storage":"SERVER","auth_discard_at":null,"auth_storage_ref":null}'::jsonb CHECK(valid_settings(settings)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at))
);
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(CASE WHEN applied IS NULL THEN true WHEN jsonb_typeof(applied)='array' THEN jsonb_array_length(applied)>0 ELSE false END),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb CHECK(valid_material_urls(materials)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL)
);
CREATE TABLE platforms (
 id text PRIMARY KEY CHECK(btrim(id)<>''), name text NOT NULL CHECK(btrim(name)<>''),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]]+$'),
 reference jsonb CHECK(reference IS NULL OR (jsonb_typeof(reference)='object' AND reference<>'{}'::jsonb)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), CHECK(updated_at>=created_at)
);
CREATE TABLE operations (
 id text PRIMARY KEY CHECK(id ~ '^[A-Z][A-Z0-9_]*@[1-9][0-9]*[.](REQUEST|START|END)$'),
 type text NOT NULL CHECK(type IN ('REQUEST','START','END') AND type=split_part(id,'.',2)),
 actions jsonb,
 data_schema jsonb NOT NULL CHECK(jsonb_typeof(data_schema)='object'),
 ref_rules jsonb NOT NULL CHECK(jsonb_typeof(ref_rules)='object'),
 CHECK((type='START' AND actions IS NOT NULL AND jsonb_typeof(actions)='object') OR (type<>'START' AND actions IS NULL))
);
CREATE TABLE operation_records (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 ops_id text NOT NULL REFERENCES operations(id) ON DELETE RESTRICT,
 record_refs bigint[] NOT NULL DEFAULT ARRAY[]::bigint[] CHECK(valid_refs(record_refs)),
 data jsonb NOT NULL CHECK(jsonb_typeof(data)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK(ops_id NOT LIKE '%.END' OR cardinality(record_refs)=1)
);
-- For EXECUTE_EXTERNAL, record_refs[1] is the exact accepted END.
-- JSONB equality on numeric item_index treats 1 and 1.0 as the same key.
ALTER TABLE operation_records ADD CONSTRAINT ck_exec_claim_shape CHECK (
 ops_id !~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE; accepted operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 IF NEW.ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE FUNCTION guard_account_update() RETURNS trigger LANGUAGE plpgsql AS $
BEGIN
 IF NEW.id IS DISTINCT FROM OLD.id OR NEW.google_sub IS DISTINCT FROM OLD.google_sub
    OR NEW.created_at IS DISTINCT FROM OLD.created_at
 THEN RAISE EXCEPTION 'immutable account identity'; END IF;
 RETURN NEW;
END $;
CREATE TRIGGER accounts_identity_guard BEFORE UPDATE ON accounts FOR EACH ROW EXECUTE FUNCTION guard_account_update();
CREATE FUNCTION guard_lesson_update() RETURNS trigger LANGUAGE plpgsql AS $
BEGIN
 IF NEW.id IS DISTINCT FROM OLD.id OR NEW.account_id IS DISTINCT FROM OLD.account_id
    OR NEW.created_at IS DISTINCT FROM OLD.created_at
 THEN RAISE EXCEPTION 'immutable lesson identity/owner'; END IF;
 RETURN NEW;
END $;
CREATE TRIGGER lessons_identity_guard BEFORE UPDATE ON lessons FOR EACH ROW EXECUTE FUNCTION guard_lesson_update();
-- Retired lifecycle transitions and all semantic guards still require trusted writer.
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
 OR (
 cardinality(record_refs)=3 AND
 (CASE WHEN jsonb_typeof(data->'item_index')='number'
 THEN (data->>'item_index')::numeric BETWEEN 0 AND 9007199254740991
 AND trunc((data->>'item_index')::numeric)=(data->>'item_index')::numeric
 ELSE false END)
 AND (jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key') BETWEEN 1 AND 256) IS TRUE
 ));
CREATE UNIQUE INDEX uq_execution_accepted_item ON operation_records ((record_refs[1]), (data->'item_index'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
-- Scope lookup index is not a uniqueness proof across different acceptances.
CREATE INDEX ix_execution_scope ON operation_records ((data->>'scope_key'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
CREATE UNIQUE INDEX uq_operation_records_end_start ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
 THEN
  IF cardinality(NEW.record_refs)<>3 THEN RAISE EXCEPTION 'invalid execution reference count'; END IF;
  SELECT * INTO accepted FROM operation_records WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR accepted.account_id<>NEW.account_id
    OR accepted.ops_id !~ '^ACCEPT_EXTERNAL@[1-9][0-9]*[.]END BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
 OR (
 cardinality(record_refs)=3 AND
 (CASE WHEN jsonb_typeof(data->'item_index')='number'
 THEN (data->>'item_index')::numeric BETWEEN 0 AND 9007199254740991
 AND trunc((data->>'item_index')::numeric)=(data->>'item_index')::numeric
 ELSE false END)
 AND (jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key') BETWEEN 1 AND 256) IS TRUE
 ));
CREATE UNIQUE INDEX uq_execution_accepted_item ON operation_records ((record_refs[1]), (data->'item_index'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
-- Scope lookup index is not a uniqueness proof across different acceptances.
CREATE INDEX ix_execution_scope ON operation_records ((data->>'scope_key'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
CREATE UNIQUE INDEX uq_operation_records_end_start ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;

    OR (accepted.data->>'outcome') IS DISTINCT FROM 'CONFIRMED'
    OR jsonb_typeof(accepted.data#>'{data,admissions}') IS DISTINCT FROM 'array'
  THEN RAISE EXCEPTION 'invalid acceptance basis'; END IF;
  IF jsonb_typeof(NEW.data->'item_index') IS DISTINCT FROM 'number' THEN RAISE EXCEPTION 'invalid item index'; END IF;
  IF (SELECT count(*) FROM jsonb_array_elements(accepted.data#>'{data,admissions}') AS x(item)
       WHERE item->'goal_index'=NEW.data->'item_index')<>1
     OR NOT EXISTS (SELECT 1 FROM jsonb_array_elements(accepted.data#>'{data,admissions}') AS x(item)
       WHERE item->'goal_index'=NEW.data->'item_index' AND item->>'status'='ACCEPTED')
  THEN RAISE EXCEPTION 'item not uniquely accepted'; END IF;
  -- Other role and semantic guards remain trusted writer obligations.
 END IF;
 RETURN NEW;
END $;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
 OR (
 cardinality(record_refs)=3 AND
 (CASE WHEN jsonb_typeof(data->'item_index')='number'
 THEN (data->>'item_index')::numeric BETWEEN 0 AND 9007199254740991
 AND trunc((data->>'item_index')::numeric)=(data->>'item_index')::numeric
 ELSE false END)
 AND (jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key') BETWEEN 1 AND 256) IS TRUE
 ));
CREATE UNIQUE INDEX uq_execution_accepted_item ON operation_records ((record_refs[1]), (data->'item_index'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
-- Scope lookup index is not a uniqueness proof across different acceptances.
CREATE INDEX ix_execution_scope ON operation_records ((data->>'scope_key'))
 WHERE ops_id ~ '^EXECUTE_EXTERNAL@[1-9][0-9]*[.]START ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
;
CREATE UNIQUE INDEX uq_operation_records_end_start ON operation_records ((record_refs[1])) WHERE ops_id LIKE '%.END';
CREATE INDEX ix_records_account_time ON operation_records(account_id,created_at,id);
CREATE INDEX ix_records_ops ON operation_records(ops_id);
CREATE INDEX ix_records_refs ON operation_records USING gin(record_refs);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_record_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operation_records%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operation_records WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.ops_id LIKE '%.END' AND prior.ops_id<>regexp_replace(NEW.ops_id,'[.]END$','.START') THEN RAISE EXCEPTION 'wrong START definition/version'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER records_insert_guard BEFORE INSERT ON operation_records FOR EACH ROW EXECUTE FUNCTION guard_record_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable definition or event'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE TRIGGER immutable_records BEFORE UPDATE OR DELETE ON operation_records FOR EACH ROW EXECUTE FUNCTION reject_mutation();
-- Runtime roles must not own tables; grant only necessary SELECT/INSERT or controlled writer execution.
-- No TRUNCATE; controlled erasure/migration requires separate policy/role.
-- Writer enforces full JSON Schema including calendar validity, reference roles, lifecycle,
-- source evidence, admission order, external scope claims and concurrency.
COMMIT;
