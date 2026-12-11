-- PostgreSQL 14 fresh-schema review candidate, not a migration or deployed schema.
-- Source: V06 unchanged accounts/lessons/platforms plus operations-review-v07.json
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
 type text NOT NULL CHECK(type IN ('REQUEST','RESPONSE','TASK','END')),
 action text,
 record_refs bigint[] NOT NULL DEFAULT ARRAY[]::bigint[] CHECK(valid_refs(record_refs)),
 data jsonb NOT NULL DEFAULT '{}'::jsonb CHECK(jsonb_typeof(data)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK ((type='REQUEST' AND action IS NOT NULL AND action IN ('DECIDE_TERMS@3', 'UPDATE_SETTINGS@3', 'DELETE_ACCOUNT@3', 'CREATE_DRAFT@3', 'CREATE_LESSON@3', 'SAVE_DRAFT@3', 'CONFIRM_LESSON@3', 'LINK_EXTERNAL@3', 'UNLINK_EXTERNAL@3', 'RELINK_EXTERNAL@3', 'DELETE_DRAFT@3', 'DELETE_LESSON@3', 'IMPORT_INFORMATION@3', 'AUTHENTICATE_EXTERNAL@3', 'TERMINATE_AUTHORITY@3', 'DECIDE_ACCESS@3', 'DECIDE_RETENTION@3', 'DECIDE_EXTERNAL_CHANGE@3', 'PREPARE_EXTERNAL@3', 'REPREPARE_EXTERNAL@3', 'READ_EXTERNAL@3', 'VERIFY_EXTERNAL@3', 'CREATE_EXTERNAL@3', 'UPDATE_EXTERNAL@3', 'DELETE_EXTERNAL@3', 'RESTORE_ACCOUNT@3', 'SAVE_MATERIAL@3', 'REMOVE_MATERIAL@3', 'CONVERT_LESSON@3'))
 OR (type='TASK' AND action IS NOT NULL AND action IN ('CREATE_ACCOUNT@3', 'UPDATE_SETTINGS@3', 'DELETE_ACCOUNT@3', 'RESTORE_ACCOUNT@3', 'SAVE_DRAFT@3', 'CONFIRM_LESSON@3', 'DELETE_DRAFT@3', 'DELETE_LESSON@3', 'LINK_EXTERNAL@3', 'UNLINK_EXTERNAL@3', 'RELINK_EXTERNAL@3', 'SAVE_MATERIAL@3', 'REMOVE_MATERIAL@3', 'DISPOSE_MATERIAL@3', 'VERIFY_AUTH@3', 'ACCEPT_ACCESS_DECISION@3', 'ACCEPT_RETENTION_DECISION@3', 'ACCEPT_CHANGE_DECISION@3', 'PRESERVE_AUTH@3', 'RESTORE_AUTH@3', 'TERMINATE_AUTHORITY@3', 'DISPOSE_AUTH@3', 'READ_EXTERNAL@3', 'PREPARE_EXTERNAL@3', 'ACCEPT_EXTERNAL@3', 'CREATE_EXTERNAL@3', 'UPDATE_EXTERNAL@3', 'DELETE_EXTERNAL@3', 'VERIFY_EXTERNAL@3', 'REFLECT_EXTERNAL@3', 'CONVERT_LESSON@3'))
 OR (type IN ('RESPONSE','END') AND action IS NULL)),
 CHECK (type<>'RESPONSE' OR cardinality(record_refs)>=1),
 CHECK (type<>'END' OR cardinality(record_refs) BETWEEN 1 AND 2),
 CHECK (type<>'END' OR (
   jsonb_typeof(data->'outcome')='string' AND data->>'outcome' IN ('SUCCESS','FAILED','UNKNOWN')
   AND data - 'outcome' - 'result' - 'errors'='{}'::jsonb
   AND (NOT data ? 'result' OR (jsonb_typeof(data->'result')='object' AND data->'result'<>'{}'::jsonb))
   AND (NOT data ? 'errors' OR CASE WHEN jsonb_typeof(data->'errors')='array' THEN jsonb_array_length(data->'errors')>0 ELSE false END)
 ) IS TRUE),
 CHECK (NOT data ? 'execution_claim' OR (type='TASK' AND action ~ '^(CREATE|UPDATE|DELETE)_EXTERNAL@[1-9][0-9]*$' AND jsonb_typeof(data->'execution_claim')='boolean') IS TRUE),
 CHECK (NOT (type='TASK' AND data->'execution_claim'='true'::jsonb) OR (
   cardinality(record_refs)=3
   AND CASE WHEN jsonb_typeof(data->'item_index')='number'
     THEN (data->>'item_index')::numeric BETWEEN 0 AND 9007199254740991
       AND trunc((data->>'item_index')::numeric)=(data->>'item_index')::numeric ELSE false END
   AND jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key') BETWEEN 1 AND 256
 ) IS TRUE)
);
-- The first reference is the exact pair mate; duplicate handling may have a second source.
CREATE UNIQUE INDEX uq_operations_end_task ON operations ((record_refs[1])) WHERE type='END';
CREATE UNIQUE INDEX uq_operations_response_request ON operations ((record_refs[1])) WHERE type='RESPONSE';
-- Claim uniqueness is NOT task uniqueness. Claimless duplicate tasks can coexist.
CREATE UNIQUE INDEX uq_external_claim_item ON operations ((record_refs[1]), ((data->>'item_index')::numeric))
 WHERE type='TASK' AND action ~ '^(CREATE|UPDATE|DELETE)_EXTERNAL@[1-9][0-9]*$' AND data->'execution_claim'='true'::jsonb;
CREATE INDEX ix_external_claim_scope ON operations ((data->>'scope_key'))
 WHERE type='TASK' AND action ~ '^(CREATE|UPDATE|DELETE)_EXTERNAL@[1-9][0-9]*$' AND data->'execution_claim'='true'::jsonb;
CREATE INDEX ix_operations_account_id ON operations(account_id,id);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; prior operations%ROWTYPE; mate operations%ROWTYPE; accepted operations%ROWTYPE; accepted_task operations%ROWTYPE; duplicate_source operations%ROWTYPE; original_claim operations%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id THEN RAISE EXCEPTION 'self reference'; END IF;
  SELECT * INTO prior FROM operations WHERE id=k;
  IF NOT FOUND OR prior.account_id<>NEW.account_id THEN RAISE EXCEPTION 'missing or different-owner reference'; END IF;
 END LOOP;
 IF NEW.type IN ('END','RESPONSE') THEN
  SELECT * INTO mate FROM operations WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR (NEW.type='END' AND mate.type<>'TASK') OR (NEW.type='RESPONSE' AND mate.type<>'REQUEST')
  THEN RAISE EXCEPTION 'invalid pair reference'; END IF;
 END IF;
 IF NEW.type='TASK' AND NEW.data->'execution_claim'='true'::jsonb THEN
  SELECT * INTO accepted FROM operations WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR accepted.type<>'END' OR accepted.data->>'outcome' IS DISTINCT FROM 'SUCCESS'
    OR jsonb_typeof(accepted.data#>'{result,admissions}') IS DISTINCT FROM 'array' THEN RAISE EXCEPTION 'invalid acceptance basis'; END IF;
  SELECT * INTO accepted_task FROM operations WHERE id=accepted.record_refs[1];
  IF NOT FOUND OR accepted_task.type<>'TASK' OR accepted_task.action !~ '^ACCEPT_EXTERNAL@[1-9][0-9]*$' THEN RAISE EXCEPTION 'wrong acceptance task'; END IF;
  IF (SELECT count(*) FROM jsonb_array_elements(accepted.data#>'{result,admissions}') AS x(item) WHERE item->'goal_index'=NEW.data->'item_index')<>1
    OR NOT EXISTS (SELECT 1 FROM jsonb_array_elements(accepted.data#>'{result,admissions}') AS x(item) WHERE item->'goal_index'=NEW.data->'item_index' AND item->>'status'='ACCEPTED')
  THEN RAISE EXCEPTION 'item not uniquely accepted'; END IF;
 END IF;
 IF NEW.type='END' THEN
  IF COALESCE(NEW.data#>>'{result,disposition}','') IN ('EXISTING_IN_PROGRESS','EXISTING_END','EXISTING_UNRESOLVED') THEN
   IF cardinality(NEW.record_refs)<>2 OR NEW.data->>'outcome'<>'SUCCESS' OR mate.action !~ '^(CREATE|UPDATE|DELETE)_EXTERNAL@[1-9][0-9]*$' OR mate.data->'execution_claim'='true'::jsonb THEN RAISE EXCEPTION 'invalid duplicate treatment'; END IF;
   SELECT * INTO duplicate_source FROM operations WHERE id=NEW.record_refs[2];
   IF duplicate_source.type='END' THEN SELECT * INTO original_claim FROM operations WHERE id=duplicate_source.record_refs[1];
   ELSE original_claim:=duplicate_source; END IF;
   IF original_claim.type IS DISTINCT FROM 'TASK' OR original_claim.action IS DISTINCT FROM mate.action OR original_claim.id=mate.id OR original_claim.data->'execution_claim' IS DISTINCT FROM 'true'::jsonb OR original_claim.record_refs[1] IS DISTINCT FROM mate.record_refs[1] OR original_claim.data->'item_index' IS DISTINCT FROM mate.data->'item_index' THEN RAISE EXCEPTION 'wrong original claim'; END IF;
   IF NEW.data#>>'{result,disposition}'='EXISTING_END' AND duplicate_source.type<>'END' THEN RAISE EXCEPTION 'original END required'; END IF;
  ELSIF cardinality(NEW.record_refs)<>1 THEN RAISE EXCEPTION 'extra END reference';
  END IF;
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
-- V07 fresh-schema review only, not deployed or migration. Registry release must retain prior exact versions.
-- Dedicated non-owner writer, SELECT/INSERT only on operations; TRUNCATE denied. Actual grants and PG tests remain pending.
-- Actual authorization, exact roles/goal kind, semantic schemas, claimless result constraints and cross-owner scope fencing are writer obligations.
COMMIT;
