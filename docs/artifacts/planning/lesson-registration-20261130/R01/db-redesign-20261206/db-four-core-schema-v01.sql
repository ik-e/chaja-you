-- R01 independent candidate only. PostgreSQL 14; NOT executed against PostgreSQL.
-- Part A: four core business tables. Part B: two independent control tables.
-- Original (id,copies) design remains in redesign-record-v01.json at 339d057bbc.
-- No seed, migration, product activation, external execution, or secret material.
BEGIN;
CREATE TYPE lesson_content_candidate AS (
  title text,
  description text,
  summary text,
  recruitment_modes text[],
  delivery_modes text[],
  locations jsonb,
  audience jsonb,
  participants_min integer,
  participants_max integer,
  offers jsonb,
  price_conditions text,
  curriculum jsonb,
  preparations text,
  instructor_name text,
  instructor_intro text,
  instructor_details jsonb,
  links jsonb,
  material_refs jsonb,
  platform_overrides jsonb
);

CREATE TABLE accounts (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  identity_issuer text NOT NULL CHECK (btrim(identity_issuer) <> ''),
  identity_subject text NOT NULL CHECK (btrim(identity_subject) <> ''),
  status text NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','INACTIVE')),
  settings jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(settings)='object'),
  onboarding_condition_ref text,
  onboarding_record_id bigint,
  external_connections jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(external_connections)='object'),
  authority_decisions jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(authority_decisions)='object'),
  access_contexts jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(access_contexts)='object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  retired_at timestamptz,
  UNIQUE (identity_issuer,identity_subject),
  CHECK ((status='INACTIVE')=(retired_at IS NOT NULL)),
  CHECK ((onboarding_condition_ref IS NULL)=(onboarding_record_id IS NULL))
);
CREATE TABLE platforms (
  id text PRIMARY KEY CHECK (btrim(id)<>''),
  name text NOT NULL CHECK (btrim(name)<>''),
  is_supported boolean NOT NULL DEFAULT false,
  homepage_url text NOT NULL CHECK (btrim(homepage_url)<>''),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE lessons (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id bigint NOT NULL REFERENCES accounts(id),
  status text NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','INACTIVE')),
  draft_content lesson_content_candidate,
  draft_token uuid,
  draft_base_latest_token uuid,
  latest_content lesson_content_candidate,
  latest_token uuid,
  -- APPLIED: binding id -> exact relation lifetime + confirmed facts/evidence.
  -- SQL NULL = absent APPLIED; active connection alone is sufficient, facts may be empty.
  applied jsonb CHECK (applied IS NULL OR jsonb_typeof(applied)='object'),
  -- Immutable material id -> blob reference, hash, metadata, rights and disposal status.
  materials jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(materials)='object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  retired_at timestamptz,
  UNIQUE (id,account_id),
  CHECK ((status='INACTIVE')=(retired_at IS NOT NULL)),
  CHECK ((draft_token IS NULL)=(draft_content IS NOT DISTINCT FROM NULL::lesson_content_candidate)),
  CHECK ((latest_token IS NULL)=(latest_content IS NOT DISTINCT FROM NULL::lesson_content_candidate)),
  CHECK (draft_token IS NOT NULL OR draft_base_latest_token IS NULL)
);
CREATE TABLE operation_records (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id bigint REFERENCES accounts(id),
  preaccount_ref uuid,
  event_type text NOT NULL CHECK (event_type IN ('REQUEST','APPROVAL','START','END')),
  operation jsonb NOT NULL CHECK (jsonb_typeof(operation)='object'),
  referenced_record_ids bigint[] NOT NULL DEFAULT '{}'::bigint[] CHECK (array_position(referenced_record_ids,NULL::bigint) IS NULL),
  result jsonb CHECK (result IS NULL OR jsonb_typeof(result)='object'),
  occurred_at timestamptz NOT NULL,
  recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK ((account_id IS NULL)<>(preaccount_ref IS NULL)),
  CHECK ((event_type='END')=(result IS NOT NULL)),
  CHECK (event_type<>'END' OR cardinality(referenced_record_ids)>0)
);
ALTER TABLE accounts ADD CONSTRAINT accounts_onboarding_record_fk
  FOREIGN KEY (onboarding_record_id) REFERENCES operation_records(id);
CREATE INDEX lessons_owner_status ON lessons(account_id,status,id);
CREATE INDEX records_owner_time ON operation_records(account_id,occurred_at,id);
CREATE INDEX records_preaccount_time ON operation_records(preaccount_ref,occurred_at,id) WHERE preaccount_ref IS NOT NULL;
-- Part A alone does not implement command/work recovery. Do not run external effects.
COMMIT;

BEGIN;
-- Part B: independent durable command control (including before account creation).
CREATE TABLE commands (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id bigint REFERENCES accounts(id),
  preaccount_ref uuid,
  operation text NOT NULL CHECK (btrim(operation)<>''),
  request_key text NOT NULL CHECK (btrim(request_key)<>''),
  request_semantics jsonb NOT NULL CHECK (jsonb_typeof(request_semantics)='object'),
  status text NOT NULL CHECK (status IN ('RESERVED','COMMITTED','REJECTED','EXPIRED')),
  receipt jsonb CHECK (receipt IS NULL OR jsonb_typeof(receipt)='object'),
  result_account_id bigint REFERENCES accounts(id),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resolved_at timestamptz,
  expires_at timestamptz,
  UNIQUE (id,account_id),
  CHECK ((account_id IS NULL)<>(preaccount_ref IS NULL)),
  CHECK ((status='RESERVED')=(resolved_at IS NULL)),
  CHECK (status NOT IN ('COMMITTED','REJECTED') OR receipt IS NOT NULL),
  CHECK (status<>'RESERVED' OR receipt IS NULL),
  CHECK (result_account_id IS NULL OR preaccount_ref IS NOT NULL)
);
CREATE UNIQUE INDEX commands_owner_key ON commands(account_id,operation,request_key) WHERE account_id IS NOT NULL;
CREATE UNIQUE INDEX commands_preaccount_key ON commands(preaccount_ref,operation,request_key) WHERE preaccount_ref IS NOT NULL;

-- One row per accepted persistent external goal. Attempts, observations and held
-- effects are structured aggregates, not log rows and not independent table mandates.
CREATE TABLE works (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id bigint NOT NULL REFERENCES accounts(id),
  lesson_id bigint,
  command_id bigint,
  platform_id text NOT NULL REFERENCES platforms(id),
  external_connection_ref uuid NOT NULL,
  environment text NOT NULL CHECK (environment IN ('MOCK','ACTUAL')),
  identity_namespace text NOT NULL CHECK (btrim(identity_namespace)<>''),
  native_account_key text NOT NULL CHECK (btrim(native_account_key)<>''),
  operation text NOT NULL CHECK (btrim(operation)<>''),
  effect_kind text NOT NULL CHECK (effect_kind IN ('READ','CREATE','UPDATE','DELETE')),
  target jsonb NOT NULL CHECK (jsonb_typeof(target)='object'),
  frozen_input jsonb NOT NULL CHECK (jsonb_typeof(frozen_input)='object'),
  profile_ref text NOT NULL CHECK (btrim(profile_ref)<>''),
  profile_sha256 text NOT NULL CHECK (profile_sha256 ~ '^[0-9a-f]{64}$'),
  phase text NOT NULL DEFAULT 'ACCEPTED' CHECK (phase IN ('ACCEPTED','EXECUTING','VERIFYING','ENDED')),
  wait_reason text,
  attempts jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(attempts)='object'),
  open_effects jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(open_effects)='array'),
  observations jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(observations)='object'),
  goal_outcome text CHECK (goal_outcome IS NULL OR goal_outcome IN ('CONFIRMED','FAILED','NOT_REACHED','UNKNOWN')),
  confirmed_effects jsonb CHECK (confirmed_effects IS NULL OR jsonb_typeof(confirmed_effects)='array'),
  possible_effects jsonb CHECK (possible_effects IS NULL OR jsonb_typeof(possible_effects)='array'),
  verdict_evidence jsonb CHECK (verdict_evidence IS NULL OR jsonb_typeof(verdict_evidence)='object'),
  judged_at timestamptz,
  reflection_status text CHECK (reflection_status IS NULL OR reflection_status IN ('CONFIRMED','FAILED','BLOCKED','UNKNOWN','NOT_REQUIRED')),
  reflection_detail jsonb CHECK (reflection_detail IS NULL OR jsonb_typeof(reflection_detail)='object'),
  accepted_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  started_at timestamptz,
  ended_at timestamptz,
  FOREIGN KEY (lesson_id,account_id) REFERENCES lessons(id,account_id),
  FOREIGN KEY (command_id,account_id) REFERENCES commands(id,account_id),
  CHECK ((phase='ENDED')=(ended_at IS NOT NULL)),
  CHECK ((goal_outcome IS NULL)=(judged_at IS NULL)),
  CHECK ((goal_outcome IS NULL)=(confirmed_effects IS NULL)),
  CHECK ((goal_outcome IS NULL)=(possible_effects IS NULL)),
  CHECK ((goal_outcome IS NULL)=(verdict_evidence IS NULL)),
  CHECK (reflection_status IS NULL OR goal_outcome IS NOT NULL)
);
CREATE INDEX works_owner_phase ON works(account_id,phase,id);
CREATE INDEX works_lesson ON works(lesson_id,id) WHERE lesson_id IS NOT NULL;
-- This index accelerates lookup ONLY. It does not guarantee overlap exclusion.
-- All acquisitions for the same canonical external identity must share a DB lock
-- and re-read committed claims under that lock before marking POSSIBLE/dispatch.
CREATE INDEX works_open_effect_identity ON works(platform_id,environment,identity_namespace,native_account_key)
  WHERE jsonb_array_length(open_effects)>0;
COMMIT;
-- DDL deliberately does not pretend to enforce semantic JSON schemas, append-only
-- permissions, causal order, reference checks, work immutability, guard linearization,
-- or runtime fencing. See contract and validation plan before any adoption.
