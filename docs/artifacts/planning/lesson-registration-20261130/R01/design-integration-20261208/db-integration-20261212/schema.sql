-- Fresh PostgreSQL review schema; NOT migration, NOT executable service authorization. Based on pinned V07 and latest V16 physical/record contract.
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
 version integer NOT NULL CHECK(version>0),
 google_sub text COLLATE "C" NOT NULL UNIQUE CHECK(length(google_sub) BETWEEN 1 AND 255 AND google_sub ~ '^[!-~]+$'),
 settings jsonb NOT NULL DEFAULT '{"auth_storage":"SERVER","auth_discard_at":null,"auth_storage_ref":null}'::jsonb CHECK(valid_settings(settings)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at))
);
CREATE FUNCTION valid_applied(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $
DECLARE item jsonb; pid numeric; rid numeric;
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'object' OR NOT (v ?& ARRAY['content','applied_refs'])
  OR v - 'content' - 'applied_refs'<>'{}'::jsonb
  OR jsonb_typeof(v->'content') IS DISTINCT FROM 'object'
  OR jsonb_typeof(v->'applied_refs') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v->'applied_refs')=0 THEN RETURN false; END IF;
 IF jsonb_array_length(v->'applied_refs')<>(SELECT count(DISTINCT x) FROM jsonb_array_elements(v->'applied_refs') AS u(x)) THEN RETURN false; END IF;
 FOR item IN SELECT x FROM jsonb_array_elements(v->'applied_refs') AS u(x) LOOP
  IF jsonb_typeof(item) IS DISTINCT FROM 'object' OR NOT (item ?& ARRAY['platform_id','url','record_id'])
   OR item - 'platform_id' - 'url' - 'record_id'<>'{}'::jsonb
   OR jsonb_typeof(item->'platform_id') IS DISTINCT FROM 'number'
   OR jsonb_typeof(item->'record_id') IS DISTINCT FROM 'number'
   OR jsonb_typeof(item->'url') IS DISTINCT FROM 'string'
   OR (item->>'url') !~ '^https?://[^[:space:]#]+
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(applied IS NULL OR valid_applied(applied)),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb CHECK(valid_material_urls(materials)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL)
);
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE STRICT AS $
 SELECT (jsonb_typeof(v)='object' AND v ?& ARRAY['screens','results']
   AND v - 'screens' - 'results' = '{}'::jsonb
   AND jsonb_typeof(v->'screens')='object' AND v->'screens'<>'{}'::jsonb
   AND jsonb_typeof(v->'results')='object' AND (v->'results') ?& ARRAY['register','update','delete','query']
   AND (v->'results') - ARRAY['register','update','delete','query'] = '{}'::jsonb) IS TRUE;
$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(btrim(name)<>''),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]]+$'),
 reference jsonb CHECK(reference IS NULL OR valid_platform_reference(reference)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), CHECK(updated_at>=created_at)
);
 THEN RETURN false; END IF;
  pid:=(item->>'platform_id')::numeric; rid:=(item->>'record_id')::numeric;
  IF pid<1 OR pid>9007199254740991 OR trunc(pid)<>pid OR rid<1 OR rid>9007199254740991 OR trunc(rid)<>rid THEN RETURN false; END IF;
 END LOOP;
 RETURN true;
END $;
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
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
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE sql IMMUTABLE STRICT AS $
 SELECT (jsonb_typeof(v)='object' AND v ?& ARRAY['screens','results']
   AND v - 'screens' - 'results' = '{}'::jsonb
   AND jsonb_typeof(v->'screens')='object' AND v->'screens'<>'{}'::jsonb
   AND jsonb_typeof(v->'results')='object' AND (v->'results') ?& ARRAY['register','update','delete','query']
   AND (v->'results') - ARRAY['register','update','delete','query'] = '{}'::jsonb) IS TRUE;
$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(btrim(name)<>''),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]]+$'),
 reference jsonb CHECK(reference IS NULL OR valid_platform_reference(reference)),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), CHECK(updated_at>=created_at)
);
-- V09/V11/V12/V16: immutable event rows; exact registry/action contracts enforced by trusted writer.
CREATE TABLE operations (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 account_id bigint REFERENCES accounts(id) ON DELETE RESTRICT,
 version integer NOT NULL CHECK(version>0),
 type text NOT NULL CHECK(type IN ('REQUEST','RESPONSE','TASK','END')),
 action text,
 record_refs bigint[] NOT NULL DEFAULT ARRAY[]::bigint[] CHECK(valid_refs(record_refs)),
 data jsonb NOT NULL DEFAULT '{}'::jsonb CHECK(jsonb_typeof(data)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK ((type IN ('REQUEST','TASK') AND action IS NOT NULL AND action ~ '^[A-Z][A-Z0-9_]*$') OR (type IN ('RESPONSE','END') AND action IS NULL)),
 CHECK (type NOT IN ('RESPONSE','END') OR cardinality(record_refs)>=1),
 CHECK (type<>'END' OR (
  jsonb_typeof(data->'outcome')='string' AND data->>'outcome' IN ('SUCCESS','FAILED','UNKNOWN')
  AND data - 'outcome' - 'result' - 'errors'='{}'::jsonb
  AND (NOT data ? 'result' OR (jsonb_typeof(data->'result')='object' AND data->'result'<>'{}'::jsonb))
  AND (NOT data ? 'errors' OR CASE WHEN jsonb_typeof(data->'errors')='array' THEN jsonb_array_length(data->'errors')>0 ELSE false END)
  AND (data->>'outcome'='SUCCESS' OR data ? 'errors')
 ) IS TRUE),
 CHECK (NOT data ? 'execution_claim' OR (type='TASK' AND action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL') AND jsonb_typeof(data->'execution_claim')='boolean') IS TRUE),
 CHECK (NOT (type='TASK' AND data->'execution_claim'='true'::jsonb) OR (
  account_id IS NOT NULL AND cardinality(record_refs)>=1
  AND CASE WHEN jsonb_typeof(data->'goal_index')='number' THEN (data->>'goal_index')::numeric>=0 AND trunc((data->>'goal_index')::numeric)=(data->>'goal_index')::numeric ELSE false END
  AND jsonb_typeof(data->'scope_key')='string' AND length(data->>'scope_key')>0
  AND CASE WHEN jsonb_typeof(data->'platforms_version')='number' THEN (data->>'platforms_version')::numeric>=1 AND trunc((data->>'platforms_version')::numeric)=(data->>'platforms_version')::numeric ELSE false END
 ) IS TRUE)
);
CREATE UNIQUE INDEX uq_operations_end_task ON operations ((record_refs[1])) WHERE type='END';
CREATE UNIQUE INDEX uq_operations_response_request ON operations ((record_refs[1])) WHERE type='RESPONSE';
-- Partial SQL guard, actual approved goal/registry/scope/owner verified before INSERT.
CREATE UNIQUE INDEX uq_external_claim_goal ON operations ((record_refs[1]), ((data->>'goal_index')::numeric))
 WHERE type='TASK' AND action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL') AND data->'execution_claim'='true'::jsonb;
CREATE INDEX ix_external_claim_scope ON operations ((data->>'scope_key'))
 WHERE type='TASK' AND action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL') AND data->'execution_claim'='true'::jsonb;
CREATE INDEX ix_operations_account_id ON operations(account_id,id);
CREATE INDEX ix_lessons_owner ON lessons(account_id) WHERE retired_at IS NULL;
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review,pg_catalog AS $$
DECLARE k bigint; mate operations%ROWTYPE;
BEGIN
 FOREACH k IN ARRAY NEW.record_refs LOOP
  IF k=NEW.id OR NOT EXISTS(SELECT 1 FROM operations WHERE id=k) THEN RAISE EXCEPTION 'missing or self reference'; END IF;
 END LOOP;
 IF NEW.type IN ('RESPONSE','END') THEN
  SELECT * INTO mate FROM operations WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR mate.account_id IS DISTINCT FROM NEW.account_id OR mate.version IS DISTINCT FROM NEW.version
   OR (NEW.type='RESPONSE' AND mate.type<>'REQUEST') OR (NEW.type='END' AND mate.type<>'TASK')
  THEN RAISE EXCEPTION 'invalid pair reference'; END IF;
 END IF;
 IF NEW.type='TASK' AND NEW.data->'execution_claim'='true'::jsonb THEN
  SELECT * INTO mate FROM operations WHERE id=NEW.record_refs[1];
  IF NOT FOUND OR mate.type<>'REQUEST' OR mate.account_id IS DISTINCT FROM NEW.account_id THEN RAISE EXCEPTION 'invalid claim request'; END IF;
 END IF;
 -- Non-pair roles including null-account/global evidence and historic version compatibility require V16 writer.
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
-- No grants or activation: trusted non-owner writer registry, semantic guards, version publication, nested FK, actual durability and executor fencing remain required.
COMMIT;
