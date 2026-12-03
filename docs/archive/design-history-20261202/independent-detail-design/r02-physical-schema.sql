-- R01 independent design candidate, not a migration. MOCK only; do not apply to product.
-- PostgreSQL target; runtime version not yet pinned. Cross-row and JSON shape checks beyond CHECK require transaction gateway.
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
  draft_generation bigint NOT NULL DEFAULT 0 CHECK (draft_generation >= 0),
  last_save_token uuid,
  latest_change_no bigint NOT NULL DEFAULT 0 CHECK (latest_change_no >= 0),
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
  blob_ref text NOT NULL CHECK (btrim(blob_ref) <> ''),
  digest text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$') CHECK (btrim(digest) <> ''),
  media_type text NOT NULL CHECK (btrim(media_type) <> ''),
  size_bytes bigint NOT NULL CHECK (size_bytes >= 0),
  media_meta jsonb NOT NULL CHECK (jsonb_typeof(media_meta) = 'object'),
  storage_state text NOT NULL CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED')),
  cleanup jsonb CHECK (jsonb_typeof(cleanup) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (material_id),
  UNIQUE (owner_id, material_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
);
CREATE INDEX materials_owner_digest_idx ON materials (owner_id, digest);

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

CREATE TABLE work_requests (
  request_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  lesson_id uuid,
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  selection_change_no bigint NOT NULL DEFAULT 0 CHECK (selection_change_no >= 0),
  approval jsonb CHECK (jsonb_typeof(approval) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  accepted_at timestamptz,
  PRIMARY KEY (request_id),
  UNIQUE (owner_id, request_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
);
CREATE INDEX work_requests_owner_time_idx ON work_requests (owner_id, created_at DESC, request_id);

CREATE TABLE work_items (
  work_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  request_id uuid NOT NULL,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  goal_key text NOT NULL CHECK (btrim(goal_key) <> ''),
  operation text NOT NULL CHECK (operation IN ('REGISTER', 'UPDATE', 'DELETE', 'READ')),
  external_account_id uuid,
  target_id uuid,
  target_spec jsonb NOT NULL CHECK (jsonb_typeof(target_spec) = 'object'),
  disposition text NOT NULL CHECK (disposition IN ('SELECTED', 'HELD', 'EXCLUDED', 'ACCEPTED')),
  phase text NOT NULL CHECK (phase IN ('PREPARING', 'ACCEPTED', 'EXECUTING', 'VERIFYING', 'ENDED')),
  preparation jsonb CHECK (jsonb_typeof(preparation) = 'object'),
  accepted_input jsonb CHECK (jsonb_typeof(accepted_input) = 'object'),
  goal_result text CHECK (goal_result IN ('UNDETERMINED', 'CONFIRMED', 'FAILED', 'UNKNOWN', 'NOT_REACHED')),
  accepted_at timestamptz,
  ended_at timestamptz,
  PRIMARY KEY (work_id),
  UNIQUE (owner_id, work_id),
  FOREIGN KEY (owner_id, request_id) REFERENCES work_requests(owner_id, request_id),
  FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, external_account_id, target_id) REFERENCES external_targets(owner_id, external_account_id, target_id),
  CHECK (target_id IS NULL OR external_account_id IS NOT NULL),
  CHECK ((disposition = 'ACCEPTED') = (accepted_at IS NOT NULL)),
  CHECK ((disposition = 'ACCEPTED') = (accepted_input IS NOT NULL)),
  CHECK ((disposition = 'ACCEPTED') = (goal_result IS NOT NULL)),
  CHECK ((disposition = 'ACCEPTED') = (phase <> 'PREPARING')),
  CHECK ((phase = 'ENDED') = (ended_at IS NOT NULL))
);
CREATE INDEX work_items_request_idx ON work_items (owner_id, request_id);
CREATE INDEX work_items_account_idx ON work_items (external_account_id, phase) WHERE external_account_id IS NOT NULL;

CREATE TABLE access_contexts (
  access_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  work_id uuid,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  context_key text NOT NULL CHECK (btrim(context_key) <> ''),
  generation bigint NOT NULL CHECK (generation > 0) CHECK (generation >= 0),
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
  UNIQUE (owner_id, context_key, generation),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id),
  FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL),
  CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE')
);
CREATE INDEX access_contexts_cleanup_idx ON access_contexts (owner_id, expires_at) WHERE cleanup_state = 'PENDING' OR session_usage = 'USABLE';

CREATE TABLE attempts (
  attempt_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  work_id uuid,
  access_id uuid,
  kind text NOT NULL CHECK (kind IN ('READ', 'WRITE')),
  purpose_key text NOT NULL CHECK (btrim(purpose_key) <> ''),
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  sequence_no bigint NOT NULL CHECK (sequence_no > 0) CHECK (sequence_no >= 0),
  dispatch_state text NOT NULL CHECK (dispatch_state IN ('RESERVED', 'STARTED', 'ENDED')),
  attempt_verdict text NOT NULL CHECK (attempt_verdict IN ('NOT_ATTEMPTED', 'ATTEMPTED', 'UNKNOWN')),
  query_result text CHECK (query_result IN ('UNDETERMINED', 'RETURNED', 'BLOCKED', 'ERROR', 'UNKNOWN', 'NOT_REACHED')),
  requested_at timestamptz NOT NULL,
  started_at timestamptz,
  finished_at timestamptz,
  response_evidence_id uuid,
  PRIMARY KEY (attempt_id),
  UNIQUE (owner_id, attempt_id),
  UNIQUE (owner_id, work_id, attempt_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id),
  FOREIGN KEY (owner_id, access_id) REFERENCES access_contexts(owner_id, access_id),
  CHECK (kind <> 'WRITE' OR (work_id IS NOT NULL AND access_id IS NOT NULL)),
  CHECK (kind = 'READ' OR query_result IS NULL),
  CHECK (finished_at IS NULL OR dispatch_state = 'ENDED')
);
CREATE INDEX attempts_work_idx ON attempts (owner_id, work_id, sequence_no);

CREATE TABLE effects (
  effect_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  work_id uuid NOT NULL,
  attempt_id uuid,
  prior_effect_id uuid,
  effect_kind text NOT NULL CHECK (effect_kind IN ('CREATE', 'ADD_RELATION', 'SAVE', 'SUBMIT', 'WITHDRAW', 'PUBLISH', 'BUMP', 'DELETE', 'ACTIVATE', 'SET_PRIMARY', 'UPLOAD')),
  logical_effect_key text NOT NULL CHECK (btrim(logical_effect_key) <> ''),
  rule_ref text NOT NULL CHECK (btrim(rule_ref) <> ''),
  intent_digest text NOT NULL CHECK (intent_digest ~ '^[0-9a-f]{64}$') CHECK (btrim(intent_digest) <> ''),
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  claims jsonb NOT NULL CHECK (jsonb_typeof(claims) = 'object'),
  claim_state text NOT NULL CHECK (claim_state IN ('RESERVED', 'ACTIVE', 'UNRESOLVED', 'RELEASED')),
  attempt_verdict text NOT NULL CHECK (attempt_verdict IN ('NOT_ATTEMPTED', 'ATTEMPTED', 'UNKNOWN')),
  effect_verdict text NOT NULL CHECK (effect_verdict IN ('UNDETERMINED', 'CONFIRMED', 'FAILED', 'UNKNOWN', 'NOT_REACHED')),
  verdict_evidence_id uuid,
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (effect_id),
  UNIQUE (owner_id, effect_id),
  UNIQUE (work_id, logical_effect_key),
  FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id),
  FOREIGN KEY (owner_id, work_id, attempt_id) REFERENCES attempts(owner_id, work_id, attempt_id),
  FOREIGN KEY (owner_id, prior_effect_id) REFERENCES effects(owner_id, effect_id),
  CHECK (effect_verdict <> 'UNKNOWN' OR claim_state = 'UNRESOLVED')
);
CREATE INDEX effects_unresolved_idx ON effects (work_id, claim_state) WHERE claim_state <> 'RELEASED';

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
  CHECK (state <> 'expired' OR target_scope IS NULL),
  CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))
);
CREATE INDEX command_records_expiry_idx ON command_records (expires_at) WHERE expires_at IS NOT NULL AND state <> 'expired';

CREATE TABLE history (
  record_id uuid NOT NULL,
  scope_kind text NOT NULL CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT')),
  owner_ref uuid,
  record_kind text NOT NULL CHECK (record_kind IN ('INTAKE', 'COMMAND', 'APPROVAL', 'ATTEMPT', 'OBSERVATION', 'JUDGMENT', 'ERROR', 'INCIDENT', 'ACTION', 'MEASUREMENT', 'CLEANUP', 'RETENTION', 'BINDING')),
  occurred_at timestamptz,
  recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  source jsonb NOT NULL CHECK (jsonb_typeof(source) = 'object'),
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
-- No production application, no session/credential columns. See transaction contracts and remaining checks.
