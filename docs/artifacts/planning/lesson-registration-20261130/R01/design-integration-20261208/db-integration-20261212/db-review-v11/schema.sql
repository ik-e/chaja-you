-- V11 fresh review DDL candidate only; operations inherited as provisional pending API. No production migration. PostgreSQL execution status recorded separately in core validation evidence.
BEGIN;
CREATE SCHEMA chaja_db_review_v11;
SET LOCAL search_path = chaja_db_review_v11, pg_catalog;
CREATE FUNCTION valid_refs(v bigint[]) RETURNS boolean LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT cardinality(v)=0 OR (array_ndims(v)=1 AND array_lower(v,1)=1
 AND NOT EXISTS(SELECT 1 FROM unnest(v) AS u(x) WHERE x IS NULL OR x<1 OR x>9007199254740991)
 AND cardinality(v)=(SELECT count(DISTINCT x) FROM unnest(v) AS u(x)));
$$;
CREATE FUNCTION valid_material_targets(v jsonb, row_content jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE m jsonb; t jsonb; u text; p text; part text; token text; cur jsonb; seen_urls text[] := ARRAY[]::text[]; seen_targets text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 FOR m IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(m) IS DISTINCT FROM 'object' OR NOT (m ?& ARRAY['url','targets']) OR m - 'url' - 'targets' <> '{}'::jsonb THEN RETURN false; END IF;
  IF jsonb_typeof(m->'url') IS DISTINCT FROM 'string' OR jsonb_typeof(m->'targets') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
  u := m->>'url';
  IF u !~ '^https?://[^[:space:]/?#@%]+([/?#][^[:space:]]*)?>0 OR u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u); seen_targets := ARRAY[]::text[];
  FOR t IN SELECT x FROM jsonb_array_elements(m->'targets') AS q(x) LOOP
   IF jsonb_typeof(t) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
   p := t #>> '{}';
   IF p !~ '^/(draft|latest|applied/(0|[1-9][0-9]*)/content)/(profile|lesson)(/([^~/]|~[01])*)*$' OR p=ANY(seen_targets) THEN RETURN false; END IF;
   seen_targets := array_append(seen_targets,p); cur := row_content;
   FOREACH part IN ARRAY string_to_array(substr(p,2),'/') LOOP
    token := replace(replace(part,'~1','/'),'~0','~');
    IF jsonb_typeof(cur)='object' THEN cur := cur->token;
    ELSIF jsonb_typeof(cur)='array' AND token ~ '^(0|[1-9][0-9]*)$' THEN
      IF length(token)>10 OR token::numeric>2147483647 THEN RETURN false; END IF;
      cur := cur->(token::integer);
    ELSE RETURN false; END IF;
    IF cur IS NULL THEN RETURN false; END IF;
   END LOOP;
   IF jsonb_typeof(cur) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
  END LOOP;
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 google_sub text COLLATE "C" NOT NULL UNIQUE CHECK(length(google_sub) BETWEEN 1 AND 255 AND google_sub ~ '^[!-~]+$'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at))
);
CREATE FUNCTION valid_applied(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE item jsonb; pid numeric; rid numeric; seen jsonb := '[]'::jsonb; k jsonb;
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v)=0 THEN RETURN false; END IF;
 FOR item IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(item) IS DISTINCT FROM 'object' OR NOT (item ?& ARRAY['platform_id','url','record_id','content']) OR item - 'platform_id' - 'url' - 'record_id' - 'content' <> '{}'::jsonb OR jsonb_typeof(item->'content') IS DISTINCT FROM 'object' OR jsonb_typeof(item->'platform_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'record_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'url') IS DISTINCT FROM 'string' OR (item->>'url') !~ '^https?://[^[:space:]/?#@%{}]+([/?][^[:space:]#{}]*)?$' OR position(chr(92) in item->>'url')>0 THEN RETURN false; END IF;
  pid := (item->>'platform_id')::numeric; rid := (item->>'record_id')::numeric;
  IF pid<1 OR pid>9007199254740991 OR trunc(pid)<>pid OR rid<1 OR rid>9007199254740991 OR trunc(rid)<>rid THEN RETURN false; END IF;
  k := jsonb_build_object('platform_id',pid,'url',item->>'url');
  IF seen @> jsonb_build_array(k) THEN RETURN false; END IF;
  seen := seen || jsonb_build_array(k);
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(applied IS NULL OR valid_applied(applied)),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL),
 CHECK(valid_material_targets(materials,jsonb_build_object('draft',draft,'latest',latest,'applied',applied)))
);
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE p jsonb; u text; seen_urls text[] := ARRAY[]::text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'object' OR NOT (v ?& ARRAY['version','pages']) OR v - 'version' - 'pages' <> '{}'::jsonb THEN RETURN false; END IF;
 IF jsonb_typeof(v->'version') IS DISTINCT FROM 'number' OR jsonb_typeof(v->'pages') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF (v->>'version')::numeric < 1 OR trunc((v->>'version')::numeric) <> (v->>'version')::numeric OR (v->>'version')::numeric > 9007199254740991 OR jsonb_array_length(v->'pages')=0 THEN RETURN false; END IF;
 FOR p IN SELECT x FROM jsonb_array_elements(v->'pages') AS q(x) LOOP
  IF jsonb_typeof(p) IS DISTINCT FROM 'object' OR NOT (p ?& ARRAY['page_url','items']) OR p - 'page_url' - 'items' - 'access'<>'{}'::jsonb OR jsonb_typeof(p->'page_url') IS DISTINCT FROM 'string' OR (p->>'page_url') !~ '^https?://[^[:space:]]+$' OR jsonb_typeof(p->'items') IS DISTINCT FROM 'array' OR (p ? 'access' AND jsonb_typeof(p->'access') IS DISTINCT FROM 'array') THEN RETURN false; END IF;
  u := p->>'page_url';
  IF u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u);
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(name ~ '[^[:space:]]'),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]/?#@%{}]+([/?#][^[:space:]{}]*)?$' AND position(chr(92) in homepage_url)=0),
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
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review_v11,pg_catalog AS $$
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
 IF NEW.reference IS DISTINCT FROM OLD.reference AND OLD.reference IS NOT NULL THEN RAISE EXCEPTION 'immutable reference generation'; END IF;
 -- Activation and stable platform identity require confirmed contract.
 RETURN NEW;
END $$;
CREATE TRIGGER platforms_identity_guard BEFORE UPDATE ON platforms FOR EACH ROW EXECUTE FUNCTION guard_platform_update();
CREATE FUNCTION guard_platform_delete() RETURNS trigger LANGUAGE plpgsql AS $
BEGIN
 IF OLD.reference IS NOT NULL THEN RAISE EXCEPTION 'preserve reference generation'; END IF;
 RETURN OLD;
END $;
CREATE TRIGGER platforms_generation_delete_guard BEFORE DELETE ON platforms FOR EACH ROW EXECUTE FUNCTION guard_platform_delete();
-- No grants or activation: trusted non-owner writer registry, semantic guards, version publication, nested FK, actual durability and executor fencing remain required.
COMMIT;
 OR position(chr(92) in u)>0 OR u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u); seen_targets := ARRAY[]::text[];
  FOR t IN SELECT x FROM jsonb_array_elements(m->'targets') AS q(x) LOOP
   IF jsonb_typeof(t) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
   p := t #>> '{}';
   IF p !~ '^/(draft|latest|applied/content)/(profile|lesson)(/([^~/]|~[01])*)*$' OR p=ANY(seen_targets) THEN RETURN false; END IF;
   seen_targets := array_append(seen_targets,p); cur := row_content;
   FOREACH part IN ARRAY string_to_array(substr(p,2),'/') LOOP
    token := replace(replace(part,'~1','/'),'~0','~');
    IF jsonb_typeof(cur)='object' THEN cur := cur->token;
    ELSIF jsonb_typeof(cur)='array' AND token ~ '^(0|[1-9][0-9]*)$' THEN
      IF length(token)>10 OR token::numeric>2147483647 THEN RETURN false; END IF;
      cur := cur->(token::integer);
    ELSE RETURN false; END IF;
    IF cur IS NULL THEN RETURN false; END IF;
   END LOOP;
   IF jsonb_typeof(cur) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
  END LOOP;
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 google_sub text COLLATE "C" NOT NULL UNIQUE CHECK(length(google_sub) BETWEEN 1 AND 255 AND google_sub ~ '^[!-~]+$'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at))
);
CREATE FUNCTION valid_applied(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE item jsonb; pid numeric; rid numeric;
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'object' OR NOT (v ?& ARRAY['content','applied_refs']) OR v - 'content' - 'applied_refs'<>'{}'::jsonb OR jsonb_typeof(v->'content') IS DISTINCT FROM 'object' OR jsonb_typeof(v->'applied_refs') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v->'applied_refs')=0 OR jsonb_array_length(v->'applied_refs')<>(SELECT count(DISTINCT x) FROM jsonb_array_elements(v->'applied_refs') AS q(x)) THEN RETURN false; END IF;
 FOR item IN SELECT x FROM jsonb_array_elements(v->'applied_refs') AS q(x) LOOP
  IF jsonb_typeof(item) IS DISTINCT FROM 'object' OR NOT (item ?& ARRAY['platform_id','url','record_id']) OR item - 'platform_id' - 'url' - 'record_id'<>'{}'::jsonb OR jsonb_typeof(item->'platform_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'record_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'url') IS DISTINCT FROM 'string' OR ((item->>'url') !~ '^https?://[^[:space:]/?#@%{}]+([/?][^[:space:]#{}]*)?$' OR position(chr(92) in item->>'url')>0) THEN RETURN false; END IF;
  pid := (item->>'platform_id')::numeric; rid := (item->>'record_id')::numeric;
  IF pid<1 OR pid>9007199254740991 OR trunc(pid)<>pid OR rid<1 OR rid>9007199254740991 OR trunc(rid)<>rid THEN RETURN false; END IF;
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(applied IS NULL OR valid_applied(applied)),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL),
 CHECK(valid_material_targets(materials,jsonb_build_object('draft',draft,'latest',latest,'applied',applied)))
);
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE p jsonb; u text; seen_urls text[] := ARRAY[]::text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v)=0 THEN RETURN false; END IF;
 FOR p IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(p) IS DISTINCT FROM 'object' OR NOT (p ?& ARRAY['page_url','items']) OR p - 'page_url' - 'items' - 'access'<>'{}'::jsonb OR jsonb_typeof(p->'page_url') IS DISTINCT FROM 'string' OR (p->>'page_url') !~ '^https?://[^[:space:]]+$' OR jsonb_typeof(p->'items') IS DISTINCT FROM 'array' OR (p ? 'access' AND jsonb_typeof(p->'access') IS DISTINCT FROM 'array') THEN RETURN false; END IF;
  u := p->>'page_url';
  IF u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u);
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(name ~ '[^[:space:]]'),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]/?#@%{}]+([/?#][^[:space:]{}]*)?$' AND position(chr(92) in homepage_url)=0),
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
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review_v11,pg_catalog AS $$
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
 OR position(chr(92) in item->>'url')>0 THEN RETURN false; END IF;
  pid := (item->>'platform_id')::numeric; rid := (item->>'record_id')::numeric;
  IF pid<1 OR pid>9007199254740991 OR trunc(pid)<>pid OR rid<1 OR rid>9007199254740991 OR trunc(rid)<>rid THEN RETURN false; END IF;
  k := jsonb_build_array(pid,item->>'url');
  IF seen @> jsonb_build_array(k) THEN RETURN false; END IF;
  seen := seen || jsonb_build_array(k);
 END LOOP;
 RETURN true;
END $;
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(applied IS NULL OR valid_applied(applied)),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL),
 CHECK(valid_material_targets(materials,jsonb_build_object('draft',draft,'latest',latest,'applied',applied)))
);
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE p jsonb; u text; seen_urls text[] := ARRAY[]::text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v)=0 THEN RETURN false; END IF;
 FOR p IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(p) IS DISTINCT FROM 'object' OR NOT (p ?& ARRAY['page_url','items']) OR p - 'page_url' - 'items' - 'access'<>'{}'::jsonb OR jsonb_typeof(p->'page_url') IS DISTINCT FROM 'string' OR (p->>'page_url') !~ '^https?://[^[:space:]]+$' OR jsonb_typeof(p->'items') IS DISTINCT FROM 'array' OR (p ? 'access' AND jsonb_typeof(p->'access') IS DISTINCT FROM 'array') THEN RETURN false; END IF;
  u := p->>'page_url';
  IF u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u);
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(name ~ '[^[:space:]]'),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]/?#@%{}]+([/?#][^[:space:]{}]*)?$' AND position(chr(92) in homepage_url)=0),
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
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review_v11,pg_catalog AS $$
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
 OR position(chr(92) in u)>0 OR u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u); seen_targets := ARRAY[]::text[];
  FOR t IN SELECT x FROM jsonb_array_elements(m->'targets') AS q(x) LOOP
   IF jsonb_typeof(t) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
   p := t #>> '{}';
   IF p !~ '^/(draft|latest|applied/content)/(profile|lesson)(/([^~/]|~[01])*)*$' OR p=ANY(seen_targets) THEN RETURN false; END IF;
   seen_targets := array_append(seen_targets,p); cur := row_content;
   FOREACH part IN ARRAY string_to_array(substr(p,2),'/') LOOP
    token := replace(replace(part,'~1','/'),'~0','~');
    IF jsonb_typeof(cur)='object' THEN cur := cur->token;
    ELSIF jsonb_typeof(cur)='array' AND token ~ '^(0|[1-9][0-9]*)$' THEN
      IF length(token)>10 OR token::numeric>2147483647 THEN RETURN false; END IF;
      cur := cur->(token::integer);
    ELSE RETURN false; END IF;
    IF cur IS NULL THEN RETURN false; END IF;
   END LOOP;
   IF jsonb_typeof(cur) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
  END LOOP;
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE accounts (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 google_sub text COLLATE "C" NOT NULL UNIQUE CHECK(length(google_sub) BETWEEN 1 AND 255 AND google_sub ~ '^[!-~]+$'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at))
);
CREATE FUNCTION valid_applied(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE item jsonb; pid numeric; rid numeric;
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'object' OR NOT (v ?& ARRAY['content','applied_refs']) OR v - 'content' - 'applied_refs'<>'{}'::jsonb OR jsonb_typeof(v->'content') IS DISTINCT FROM 'object' OR jsonb_typeof(v->'applied_refs') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v->'applied_refs')=0 OR jsonb_array_length(v->'applied_refs')<>(SELECT count(DISTINCT x) FROM jsonb_array_elements(v->'applied_refs') AS q(x)) THEN RETURN false; END IF;
 FOR item IN SELECT x FROM jsonb_array_elements(v->'applied_refs') AS q(x) LOOP
  IF jsonb_typeof(item) IS DISTINCT FROM 'object' OR NOT (item ?& ARRAY['platform_id','url','record_id']) OR item - 'platform_id' - 'url' - 'record_id'<>'{}'::jsonb OR jsonb_typeof(item->'platform_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'record_id') IS DISTINCT FROM 'number' OR jsonb_typeof(item->'url') IS DISTINCT FROM 'string' OR ((item->>'url') !~ '^https?://[^[:space:]/?#@%{}]+([/?][^[:space:]#{}]*)?$' OR position(chr(92) in item->>'url')>0) THEN RETURN false; END IF;
  pid := (item->>'platform_id')::numeric; rid := (item->>'record_id')::numeric;
  IF pid<1 OR pid>9007199254740991 OR trunc(pid)<>pid OR rid<1 OR rid>9007199254740991 OR trunc(rid)<>rid THEN RETURN false; END IF;
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE lessons (
 id uuid PRIMARY KEY,
 version integer NOT NULL CHECK(version>0),
 account_id bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT,
 draft jsonb CHECK(draft IS NULL OR jsonb_typeof(draft)='object'),
 latest jsonb CHECK(latest IS NULL OR jsonb_typeof(latest)='object'),
 applied jsonb CHECK(applied IS NULL OR valid_applied(applied)),
 materials jsonb NOT NULL DEFAULT '[]'::jsonb,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 retired_at timestamptz,
 CHECK(updated_at>=created_at AND (retired_at IS NULL OR retired_at>=created_at)),
 CHECK(retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL),
 CHECK(valid_material_targets(materials,jsonb_build_object('draft',draft,'latest',latest,'applied',applied)))
);
CREATE FUNCTION valid_platform_reference(v jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE p jsonb; u text; seen_urls text[] := ARRAY[]::text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 IF jsonb_array_length(v)=0 THEN RETURN false; END IF;
 FOR p IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(p) IS DISTINCT FROM 'object' OR NOT (p ?& ARRAY['page_url','items']) OR p - 'page_url' - 'items' - 'access'<>'{}'::jsonb OR jsonb_typeof(p->'page_url') IS DISTINCT FROM 'string' OR (p->>'page_url') !~ '^https?://[^[:space:]]+$' OR jsonb_typeof(p->'items') IS DISTINCT FROM 'array' OR (p ? 'access' AND jsonb_typeof(p->'access') IS DISTINCT FROM 'array') THEN RETURN false; END IF;
  u := p->>'page_url';
  IF u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u);
 END LOOP;
 RETURN true;
END $$;
CREATE TABLE platforms (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK(id BETWEEN 1 AND 9007199254740991),
 version integer NOT NULL CHECK(version>0),
 name text NOT NULL CHECK(name ~ '[^[:space:]]'),
 is_supported boolean NOT NULL DEFAULT false,
 homepage_url text NOT NULL CHECK(homepage_url ~ '^https?://[^[:space:]/?#@%{}]+([/?#][^[:space:]{}]*)?$' AND position(chr(92) in homepage_url)=0),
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
CREATE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chaja_db_review_v11,pg_catalog AS $$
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
