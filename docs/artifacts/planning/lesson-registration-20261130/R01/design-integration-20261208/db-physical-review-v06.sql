-- PostgreSQL 14 fresh-schema review candidate, not a migration or deployed schema.
-- Source: V05 physical candidate plus operations-single-table-contract-v06.json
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
 applied jsonb CHECK(CASE WHEN applied IS NULL THEN true WHEN jsonb_typeof(applied)='object' THEN (applied ?& ARRAY['content','applied_refs'] AND applied - 'content' - 'applied_refs' = '{}'::jsonb AND jsonb_typeof(applied->'content')='object' AND CASE WHEN jsonb_typeof(applied->'applied_refs')='array' THEN jsonb_array_length(applied->'applied_refs')>0 ELSE false END) ELSE false END),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb CHECK(valid_material_urls(materials)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL)
);
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991), name text NOT NULL CHECK(btrim(name)<>''),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]]+$'),
 reference jsonb CHECK(reference IS NULL OR (jsonb_typeof(reference)='object' AND reference<>'{}'::jsonb)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), CHECK(updated_at>=created_at)
);
-- Single immutable event record. Definitions stay in source registry, not DB rows.
CREATE TABLE operations (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 operation_code text NOT NULL CHECK(operation_code IN ('Q02@2.REQUEST',
  'Q06@2.REQUEST',
  'Q09@2.REQUEST',
  'Q40@2.REQUEST',
  'Q10@2.REQUEST',
  'Q11@2.REQUEST',
  'Q14@2.REQUEST',
  'Q15@2.REQUEST',
  'Q16@2.REQUEST',
  'Q17@2.REQUEST',
  'Q18@2.REQUEST',
  'Q19@2.REQUEST',
  'Q20@2.REQUEST',
  'Q22@2.REQUEST',
  'Q23@2.REQUEST',
  'Q24@2.REQUEST',
  'Q25@2.REQUEST',
  'Q27@2.REQUEST',
  'Q28@2.REQUEST',
  'Q29@2.REQUEST',
  'Q31@2.REQUEST',
  'Q32@2.REQUEST',
  'Q33@2.REQUEST',
  'Q34@2.REQUEST',
  'Q35@2.REQUEST',
  'Q41@2.REQUEST',
  'Q42@2.REQUEST',
  'Q21@2.REQUEST',
  'Q43@2.REQUEST',
  'CREATE_ACCOUNT@2.TASK',
  'UPDATE_SETTINGS@2.TASK',
  'DELETE_ACCOUNT@2.TASK',
  'RESTORE_ACCOUNT@2.TASK',
  'SAVE_LESSON@2.TASK',
  'DELETE_LESSON@2.TASK',
  'SET_EXTERNAL_BINDING@2.TASK',
  'SAVE_MATERIAL@2.TASK',
  'REMOVE_MATERIAL@2.TASK',
  'DISPOSE_MATERIAL@2.TASK',
  'VERIFY_AUTH@2.TASK',
  'ACCEPT_AUTH_DECISION@2.TASK',
  'PRESERVE_AUTH@2.TASK',
  'RESTORE_AUTH@2.TASK',
  'TERMINATE_AUTHORITY@2.TASK',
  'DISPOSE_AUTH@2.TASK',
  'READ_EXTERNAL@2.TASK',
  'PREPARE@2.TASK',
  'ACCEPT_EXTERNAL@2.TASK',
  'EXECUTE_EXTERNAL@2.TASK',
  'VERIFY_EXTERNAL@2.TASK',
  'REFLECT_EXTERNAL@2.TASK',
  'CONVERT_LESSON@2.TASK',
  'END')),
 record_refs bigint[] NOT NULL DEFAULT ARRAY[]::bigint[] CHECK(valid_refs(record_refs)),
 data jsonb NOT NULL DEFAULT '{}'::jsonb CHECK(jsonb_typeof(data)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK(operation_code<>'END' OR cardinality(record_refs)=1),
 CHECK(operation_code<>'END' OR (
  data ? 'outcome' AND jsonb_typeof(data->'outcome')='string'
  AND data->>'outcome' IN ('CONFIRMED','NOT_REACHED','FAILED','UNKNOWN')
  AND data - 'outcome' - 'result' - 'errors' - 'effects' - 'evidence' = '{}'::jsonb
  AND (NOT data ? 'result' OR (jsonb_typeof(data->'result')='object' AND data->'result'<>'{}'::jsonb))
  AND (NOT data ? 'errors' OR CASE WHEN jsonb_typeof(data->'errors')='array' THEN jsonb_array_length(data->'errors')>0 ELSE false END)
  AND (NOT data ? 'effects' OR CASE WHEN jsonb_typeof(data->'effects')='array' THEN jsonb_array_length(data->'effects')>0 ELSE false END)
  AND (NOT data ? 'evidence' OR CASE WHEN jsonb_typeof(data->'evidence')='array' THEN jsonb_array_length(data->'evidence')>0 ELSE false END)
  AND ((data->>'outcome'='CONFIRMED' AND NOT data ? 'errors') OR (data->>'outcome'<>'CONFIRMED' AND data ? 'errors'))
 ) IS TRUE),
 CHECK(operation_code<>'EXECUTE_EXTERNAL@2.TASK' OR (
   cardinality(record_refs)=3
   AND CASE WHEN jsonb_typeof(data->'item_index')='number'
    THEN (data->>'item_index')::numeric BETWEEN 0 AND 9007199254740991
    AND trunc((data->>'item_index')::numeric)=(data->>'item_index')::numeric ELSE false END
   AND (jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key') BETWEEN 1 AND 256) IS TRUE
 ))
);
CREATE UNIQUE INDEX uq_operations_end_task ON operations ((record_refs[1])) WHERE operation_code='END';
CREATE UNIQUE INDEX uq_execution_accepted_item ON operations ((record_refs[1]), (data->'item_index')) WHERE operation_code='EXECUTE_EXTERNAL@2.TASK';
CREATE INDEX ix_execution_scope ON operations ((data->>'scope_key')) WHERE operation_code='EXECUTE_EXTERNAL@2.TASK';
CREATE INDEX ix_operations_account_id ON operations(account_id,id);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operations%ROWTYPE; accepted operations%ROWTYPE; accepted_task operations%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operations WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
  IF NEW.operation_code='END' AND prior.operation_code !~ '[.]TASK$' THEN RAISE EXCEPTION 'END must reference exact TASK'; END IF;
 END LOOP;
 IF NEW.operation_code='EXECUTE_EXTERNAL@2.TASK' THEN
  SELECT * INTO accepted FROM operations WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR accepted.account_id<>NEW.account_id OR accepted.operation_code<>'END'
    OR accepted.data->>'outcome' IS DISTINCT FROM 'CONFIRMED'
    OR jsonb_typeof(accepted.data#>'{result,admissions}') IS DISTINCT FROM 'array'
  THEN RAISE EXCEPTION 'invalid acceptance basis'; END IF;
  SELECT * INTO accepted_task FROM operations WHERE id=accepted.record_refs[1];
  IF NOT FOUND OR accepted_task.operation_code<>'ACCEPT_EXTERNAL@2.TASK' OR accepted_task.account_id<>NEW.account_id
  THEN RAISE EXCEPTION 'wrong acceptance task'; END IF;
  IF (SELECT count(*) FROM jsonb_array_elements(accepted.data#>'{result,admissions}') AS x(item)
       WHERE item->'goal_index'=NEW.data->'item_index')<>1
     OR NOT EXISTS (SELECT 1 FROM jsonb_array_elements(accepted.data#>'{result,admissions}') AS x(item)
       WHERE item->'goal_index'=NEW.data->'item_index' AND item->>'status'='ACCEPTED')
  THEN RAISE EXCEPTION 'item not uniquely accepted'; END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER operations_insert_guard BEFORE INSERT ON operations FOR EACH ROW EXECUTE FUNCTION guard_operation_insert();
CREATE FUNCTION reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable operation record'; END $$;
CREATE TRIGGER immutable_operations BEFORE UPDATE OR DELETE ON operations FOR EACH ROW EXECUTE FUNCTION reject_mutation();
CREATE FUNCTION guard_account_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.id IS DISTINCT FROM OLD.id OR NEW.google_sub IS DISTINCT FROM OLD.google_sub
    OR NEW.created_at IS DISTINCT FROM OLD.created_at
 THEN RAISE EXCEPTION 'immutable account identity'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER accounts_identity_guard BEFORE UPDATE ON accounts FOR EACH ROW EXECUTE FUNCTION guard_account_update();
CREATE FUNCTION guard_lesson_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.id IS DISTINCT FROM OLD.id OR NEW.account_id IS DISTINCT FROM OLD.account_id
    OR NEW.created_at IS DISTINCT FROM OLD.created_at
 THEN RAISE EXCEPTION 'immutable lesson identity/owner'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER lessons_identity_guard BEFORE UPDATE ON lessons FOR EACH ROW EXECUTE FUNCTION guard_lesson_update();
CREATE FUNCTION guard_platform_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.id IS DISTINCT FROM OLD.id OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN RAISE EXCEPTION 'immutable platform identity'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER platforms_identity_guard BEFORE UPDATE ON platforms FOR EACH ROW EXECUTE FUNCTION guard_platform_update();
-- Registry list is generated at release; append allowed versions, do not remove historical codes.
-- This is fresh-schema review DDL, not migration. A controlled writer must enforce full projected
-- schema, exact reference roles, actual facts, gate/claim/dispatch, source evidence, and lifecycle.
-- Runtime role must not own tables, cannot TRUNCATE or update/delete operations.
-- Actual grant/role creation and H04 erasure are not authorized here.
COMMIT;
