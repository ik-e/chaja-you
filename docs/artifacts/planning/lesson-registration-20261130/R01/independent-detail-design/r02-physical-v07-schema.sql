-- R01 v0.7 ten-relation consolidated candidate, MOCK only; not a product migration.
-- Existing legacy store remains authoritative until verified cutover.
-- PostgreSQL execution NOT_RUN; restricted transaction gateway is mandatory.
-- Cross-row/typed JSONB constraints require verified restricted transaction gateway.
BEGIN;
CREATE TABLE accounts (
  account_id uuid NOT NULL,
  issuer text NOT NULL CHECK (btrim(issuer) <> ''),
  subject text NOT NULL CHECK (btrim(subject) <> ''),
  lifecycle text NOT NULL CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')),
  settings jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(settings) = 'object'),
  deletion_gate jsonb CHECK (jsonb_typeof(deletion_gate) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (account_id),
  UNIQUE (issuer, subject)
);

CREATE TABLE lessons (
  lesson_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  lifecycle text NOT NULL CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')),
  copies jsonb NOT NULL DEFAULT '{}'::jsonb CHECK ((copies - ARRAY['DRAFT','LATEST','APPLIED']::text[]) = '{}'::jsonb) CHECK (NOT (copies ? 'DRAFT') OR jsonb_typeof(copies->'DRAFT') = 'object') CHECK (NOT (copies ? 'LATEST') OR jsonb_typeof(copies->'LATEST') = 'object') CHECK (NOT (copies ? 'APPLIED') OR jsonb_typeof(copies->'APPLIED') = 'object') CHECK (jsonb_typeof(copies) = 'object'),
  draft_generation bigint NOT NULL DEFAULT 0 CHECK (draft_generation >= 0) CHECK (draft_generation <= 9007199254740991),
  last_save_token text CHECK (last_save_token IS NULL OR char_length(last_save_token) BETWEEN 1 AND 64),
  latest_change_no bigint NOT NULL DEFAULT 0 CHECK (latest_change_no >= 0) CHECK (latest_change_no <= 9007199254740991),
  shared_target_links jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(shared_target_links) = 'object'),
  deletion_gate jsonb CHECK (jsonb_typeof(deletion_gate) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (lesson_id),
  UNIQUE (owner_id, lesson_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  CHECK (NOT (copies ? 'LATEST') OR latest_change_no > 0),
  CHECK (last_save_token IS NULL OR copies ? 'DRAFT')
);
CREATE INDEX lessons_owner_updated_idx ON lessons (owner_id, updated_at DESC, lesson_id) WHERE lifecycle = 'ACTIVE';

CREATE TABLE materials (
  material_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  legacy_asset_id text CHECK (legacy_asset_id IS NULL OR char_length(legacy_asset_id) BETWEEN 1 AND 256),
  legacy_rights_confirmed boolean,
  blob_ref text NOT NULL CHECK (btrim(blob_ref) <> ''),
  digest text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$') CHECK (btrim(digest) <> ''),
  media_type text NOT NULL CHECK (btrim(media_type) <> ''),
  size_bytes bigint NOT NULL CHECK (size_bytes >= 0) CHECK (size_bytes <= 9007199254740991),
  media_meta jsonb NOT NULL CHECK (jsonb_typeof(media_meta) = 'object'),
  storage_state text NOT NULL CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED')),
  cleanup jsonb CHECK (jsonb_typeof(cleanup) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (material_id),
  UNIQUE (owner_id, material_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  UNIQUE (legacy_asset_id),
  CHECK ((legacy_asset_id IS NULL) = (legacy_rights_confirmed IS NULL)),
  CHECK (legacy_asset_id IS NULL OR (size_bytes > 0 AND media_type IN ('image/png','image/jpeg'))),
  CHECK ((storage_state = 'AVAILABLE') = (cleanup IS NULL)),
  CHECK (storage_state <> 'DISPOSED' OR (cleanup ? 'evidence_id'))
);
CREATE INDEX materials_owner_digest_idx ON materials (owner_id, digest);

CREATE TABLE legacy_sources (
  source_id text COLLATE "C" NOT NULL CHECK (char_length(source_id) BETWEEN 1 AND 256),
  owner_id uuid NOT NULL,
  previous_source_id text COLLATE "C",
  raw_text text NOT NULL,
  ordered_material_ids uuid[] NOT NULL DEFAULT ARRAY[]::uuid[] CHECK (coalesce(array_ndims(ordered_material_ids), 1) = 1 AND array_position(ordered_material_ids, NULL::uuid) IS NULL),
  created_at timestamptz NOT NULL CHECK (created_at = date_trunc('second', created_at)),
  PRIMARY KEY (source_id),
  UNIQUE (owner_id, source_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, previous_source_id) REFERENCES legacy_sources(owner_id, source_id),
  CHECK (previous_source_id IS NULL OR previous_source_id <> source_id)
);
CREATE INDEX legacy_sources_owner_order_idx ON legacy_sources (owner_id, created_at DESC, source_id DESC);
-- Array elements need restricted writer, owner/material reference and retirement locks.
-- Optional alternative: source_material_refs with ordered PK and composite owner FK.
-- No GIN on ordered_material_ids until exact reverse lookup/load justifies it.

CREATE TABLE external_accounts (
  external_account_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  identity_namespace text NOT NULL CHECK (btrim(identity_namespace) <> ''),
  native_account_key text NOT NULL CHECK (btrim(native_account_key) <> ''),
  link_state text NOT NULL CHECK (link_state IN ('LINKED', 'UNLINKED')),
  identity_evidence_id uuid NOT NULL,
  access_restriction jsonb CHECK (jsonb_typeof(access_restriction) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (external_account_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  UNIQUE (owner_id, external_account_id),
  UNIQUE (owner_id, environment, platform_id, identity_namespace, native_account_key)
);
CREATE UNIQUE INDEX external_accounts_canonical_active_uq ON external_accounts (environment, platform_id, identity_namespace, native_account_key) WHERE link_state = 'LINKED';
CREATE INDEX external_accounts_canonical_idx ON external_accounts (environment, platform_id, identity_namespace, native_account_key);

CREATE TABLE external_targets (
  target_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  external_account_id uuid NOT NULL,
  kind text NOT NULL CHECK (kind IN ('PRODUCT', 'CLASS', 'SERVICE_RELATION', 'FIELD_RELATION', 'PROFILE', 'POST', 'CHILD_ITEM')),
  identity_namespace text NOT NULL CHECK (btrim(identity_namespace) <> ''),
  native_object_key text NOT NULL CHECK (btrim(native_object_key) <> ''),
  parent_target_id uuid,
  management_scope text NOT NULL CHECK (management_scope IN ('LESSON_EXCLUSIVE', 'ACCOUNT_SHARED')),
  lesson_id uuid,
  binding_token uuid NOT NULL,
  identity_evidence_id uuid NOT NULL,
  PRIMARY KEY (target_id),
  UNIQUE (owner_id, target_id),
  UNIQUE (owner_id, external_account_id, target_id),
  UNIQUE (external_account_id, kind, identity_namespace, native_object_key),
  FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, external_account_id, parent_target_id) REFERENCES external_targets(owner_id, external_account_id, target_id),
  FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id),
  CHECK (parent_target_id IS NULL OR parent_target_id <> target_id),
  CHECK (management_scope <> 'ACCOUNT_SHARED' OR lesson_id IS NULL)
);
CREATE INDEX external_targets_lesson_idx ON external_targets (owner_id, lesson_id) WHERE lesson_id IS NOT NULL;

CREATE TABLE works (
  work_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  lesson_id uuid,
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  selection_change_no bigint NOT NULL DEFAULT 0 CHECK (selection_change_no >= 0) CHECK (selection_change_no <= 9007199254740991),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  accepted_at timestamptz,
  selection jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(selection) = 'object'),
  preparation jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(preparation) = 'object'),
  legacy_contexts jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(legacy_contexts) = 'object'),
  approval jsonb CHECK (jsonb_typeof(approval) = 'object'),
  accepted_inputs jsonb CHECK (jsonb_typeof(accepted_inputs) = 'object'),
  current_state jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(current_state) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (work_id),
  UNIQUE (owner_id, work_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id),
  CHECK ((accepted_at IS NULL) = (accepted_inputs IS NULL)),
  CHECK (accepted_inputs IS NULL OR accepted_inputs <> '{}'::jsonb),
  CHECK (accepted_at IS NOT NULL OR current_state = '{}'::jsonb)
);
CREATE INDEX works_owner_time_idx ON works (owner_id, created_at DESC, work_id);

CREATE TABLE access_contexts (
  access_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  context_key text NOT NULL CHECK (btrim(context_key) <> ''),
  generation bigint NOT NULL CHECK (generation > 0) CHECK (generation >= 0) CHECK (generation <= 9007199254740991),
  expected_account_id uuid,
  verified_account_id uuid,
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  session_usage text CHECK (session_usage IN ('USABLE', 'UNUSABLE')),
  expires_at timestamptz NOT NULL,
  blocked_at timestamptz,
  cleanup_state text CHECK (cleanup_state IN ('PENDING', 'DISPOSED')),
  cleanup_evidence_id uuid,
  PRIMARY KEY (access_id),
  UNIQUE (owner_id, access_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL),
  CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE'),
  UNIQUE (owner_id, environment, platform_id, context_key, generation)
);
CREATE INDEX access_contexts_cleanup_idx ON access_contexts (owner_id, expires_at) WHERE cleanup_state = 'PENDING' OR session_usage = 'USABLE';

CREATE TABLE command_records (
  command_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  command_kind text NOT NULL CHECK (btrim(command_kind) <> ''),
  request_key text NOT NULL CHECK (btrim(request_key) <> ''),
  request_digest text CHECK (request_digest ~ '^[0-9a-f]{64}$') CHECK (btrim(request_digest) <> ''),
  state text NOT NULL CHECK (state IN ('reserved', 'committed', 'rejected', 'expired')),
  target_scope jsonb CHECK (jsonb_typeof(target_scope) = 'object'),
  receipt jsonb CHECK (jsonb_typeof(receipt) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  confirmed_at timestamptz,
  expires_at timestamptz,
  PRIMARY KEY (command_id),
  UNIQUE (owner_id, command_kind, request_key),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  CHECK ((state IN ('committed','rejected')) = (receipt IS NOT NULL)),
  CHECK ((state = 'reserved') = (confirmed_at IS NULL)),
  CHECK ((state = 'expired') = (request_digest IS NULL)),
  CHECK (state <> 'expired' OR (target_scope IS NULL AND expires_at IS NOT NULL)),
  CHECK (state <> 'reserved' OR expires_at IS NULL),
  CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))
);
CREATE INDEX command_records_expiry_idx ON command_records (expires_at) WHERE expires_at IS NOT NULL AND state <> 'expired';

CREATE TABLE history (
  record_id uuid NOT NULL,
  scope_kind text NOT NULL CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT')),
  owner_ref uuid,
  record_kind text NOT NULL CHECK (record_kind IN ('INTAKE', 'COMMAND', 'PREPARATION', 'APPROVAL', 'ACCEPTANCE', 'ATTEMPT', 'QUERY', 'OBSERVATION', 'JUDGMENT', 'ERROR', 'INCIDENT', 'ACTION', 'MEASUREMENT', 'CLEANUP', 'RETENTION', 'BINDING', 'ACCESS', 'IDENTITY', 'MUTATION', 'RESPONSE', 'EFFECT', 'OPPORTUNITY', 'CONSENT', 'QUALIFICATION')),
  occurred_at timestamptz,
  recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  source jsonb NOT NULL CHECK (jsonb_typeof(source) = 'object') CHECK (source ? 'environment' AND jsonb_typeof(source->'environment') = 'string' AND source->>'environment' IN ('MOCK','ACTUAL','INTERNAL')),
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  correlation jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(correlation) = 'object'),
  facts jsonb NOT NULL CHECK (jsonb_typeof(facts) = 'object'),
  proof_ids uuid[] NOT NULL DEFAULT ARRAY[]::uuid[],
  retention_class text NOT NULL CHECK (retention_class IN ('COMMAND', 'WORK_EVIDENCE', 'SECURITY', 'OPERATIONS', 'MEASUREMENT', 'CLEANUP')),
  retention_policy_ref text NOT NULL CHECK (btrim(retention_policy_ref) <> ''),
  retention_until timestamptz,
  PRIMARY KEY (record_id),
  CHECK ((scope_kind = 'OWNER') = (owner_ref IS NOT NULL))
);
CREATE INDEX history_owner_time_idx ON history (owner_ref, recorded_at DESC, record_id) WHERE owner_ref IS NOT NULL;
CREATE INDEX history_kind_time_idx ON history (record_kind, recorded_at DESC, record_id);
CREATE INDEX history_retention_idx ON history (retention_until) WHERE retention_until IS NOT NULL;

COMMIT;
