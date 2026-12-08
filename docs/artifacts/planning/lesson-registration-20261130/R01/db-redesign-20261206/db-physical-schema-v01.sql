-- R01 independent redesign candidate only. PostgreSQL 14 target.
-- Run ONLY in a disposable test database. No migration of product tables.
-- No seed/actual platform activation. CHECK/FK constraints do NOT prove semantic guards.
BEGIN;
CREATE SCHEMA r01_db_candidate_v01;
SET LOCAL search_path TO r01_db_candidate_v01, pg_catalog;

-- I1: A01, A02, A03, A05
CREATE TABLE accounts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    issuer text NOT NULL CHECK (btrim(issuer) <> ''),
    subject text NOT NULL CHECK (btrim(subject) <> ''),
    status text NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','INACTIVE')),
    settings jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(settings) = 'object'),
    onboarding_record_id bigint,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    retired_at timestamptz,
    UNIQUE (issuer, subject),
    CHECK ((status = 'INACTIVE') = (retired_at IS NOT NULL)),
    CHECK (retired_at IS NULL OR retired_at >= created_at)
);

-- P1: P01
CREATE TABLE platforms (
    id text PRIMARY KEY CHECK (btrim(id) <> ''),
    name text NOT NULL CHECK (btrim(name) <> ''),
    is_supported boolean NOT NULL DEFAULT false,
    homepage_url text CHECK (homepage_url IS NULL OR btrim(homepage_url) <> ''),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- T4: T11
CREATE TABLE operation_records (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scope_kind text NOT NULL CHECK (scope_kind IN ('ACCOUNT','PRE_ACCOUNT','SERVICE')),
    account_id bigint REFERENCES accounts(id),
    preaccount_ref uuid,
    event_type text NOT NULL CHECK (event_type IN ('REQUEST','APPROVAL','START','END')),
    operation text NOT NULL CHECK (btrim(operation) <> ''),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    occurred_at timestamptz NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK ((scope_kind='ACCOUNT' AND account_id IS NOT NULL AND preaccount_ref IS NULL) OR (scope_kind='PRE_ACCOUNT' AND account_id IS NULL AND preaccount_ref IS NOT NULL) OR (scope_kind='SERVICE' AND account_id IS NULL AND preaccount_ref IS NULL))
);

-- T4: T12
CREATE TABLE record_links (
    record_id bigint NOT NULL REFERENCES operation_records(id),
    related_record_id bigint NOT NULL REFERENCES operation_records(id),
    relation text NOT NULL CHECK (relation IN ('REQUEST','APPROVAL','START','RELATED')),
    PRIMARY KEY (record_id, related_record_id, relation),
    CHECK (record_id <> related_record_id)
);

-- L1: L01
CREATE TABLE lessons (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    status text NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','INACTIVE')),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    retired_at timestamptz,
    UNIQUE (id, account_id),
    CHECK ((status='INACTIVE')=(retired_at IS NOT NULL)),
    CHECK (retired_at IS NULL OR retired_at >= created_at)
);

-- L1: L02, L03
CREATE TABLE lesson_copies (
    lesson_id bigint NOT NULL REFERENCES lessons(id),
    copy_kind text NOT NULL CHECK (copy_kind IN ('DRAFT','LATEST')),
    change_token uuid NOT NULL DEFAULT gen_random_uuid(),
    base_latest_token uuid,
    title text CHECK (title IS NULL OR btrim(title) <> ''),
    description text,
    summary text,
    recruitment_modes text[] CHECK (recruitment_modes IS NULL OR (cardinality(recruitment_modes)>0 AND array_position(recruitment_modes,NULL::text) IS NULL)),
    delivery_modes text[] CHECK (delivery_modes IS NULL OR (cardinality(delivery_modes)>0 AND array_position(delivery_modes,NULL::text) IS NULL)),
    locations jsonb CHECK (locations IS NULL OR jsonb_typeof(locations)='array'),
    audience jsonb CHECK (audience IS NULL OR jsonb_typeof(audience)='object'),
    participants_min integer CHECK (participants_min IS NULL OR participants_min>0),
    participants_max integer CHECK (participants_max IS NULL OR participants_max>0),
    offers jsonb CHECK (offers IS NULL OR jsonb_typeof(offers)='array'),
    price_conditions text,
    curriculum jsonb CHECK (curriculum IS NULL OR jsonb_typeof(curriculum)='array'),
    preparations text,
    instructor_name text,
    instructor_intro text,
    instructor_details jsonb CHECK (instructor_details IS NULL OR jsonb_typeof(instructor_details)='object'),
    links jsonb CHECK (links IS NULL OR jsonb_typeof(links)='array'),
    platform_overrides jsonb CHECK (platform_overrides IS NULL OR jsonb_typeof(platform_overrides)='array'),
    updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (lesson_id, copy_kind),
    CHECK (copy_kind='DRAFT' OR base_latest_token IS NULL),
    CHECK (participants_min IS NULL OR participants_max IS NULL OR participants_min<=participants_max)
);

-- L1: L04
CREATE TABLE materials (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lesson_id bigint NOT NULL REFERENCES lessons(id),
    blob_ref text NOT NULL CHECK (btrim(blob_ref) <> ''),
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    media_type text NOT NULL CHECK (btrim(media_type) <> ''),
    size_bytes bigint NOT NULL CHECK (size_bytes>0),
    width_px integer CHECK (width_px IS NULL OR width_px>0),
    height_px integer CHECK (height_px IS NULL OR height_px>0),
    duration_seconds numeric CHECK (duration_seconds IS NULL OR (duration_seconds>=0 AND duration_seconds<'Infinity'::numeric)),
    rights_evidence_ref text CHECK (rights_evidence_ref IS NULL OR btrim(rights_evidence_ref)<>''),
    storage_state text NOT NULL DEFAULT 'AVAILABLE' CHECK (storage_state IN ('AVAILABLE','RETIRING','DISPOSED')),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    disposed_at timestamptz,
    UNIQUE (id, lesson_id),
    CHECK ((storage_state='DISPOSED')=(disposed_at IS NOT NULL)),
    CHECK ((width_px IS NULL)=(height_px IS NULL))
);

-- L1: L05
CREATE TABLE copy_materials (
    lesson_id bigint NOT NULL,
    copy_kind text NOT NULL,
    role text NOT NULL CHECK (btrim(role)<>''),
    ordinal integer NOT NULL CHECK (ordinal>=0),
    material_id bigint NOT NULL,
    PRIMARY KEY (lesson_id, copy_kind, role, ordinal),
    FOREIGN KEY (lesson_id, copy_kind) REFERENCES lesson_copies(lesson_id, copy_kind) ON DELETE CASCADE,
    FOREIGN KEY (material_id, lesson_id) REFERENCES materials(id, lesson_id)
);

-- I1: A04
CREATE TABLE external_accounts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    platform_id text NOT NULL REFERENCES platforms(id),
    environment text NOT NULL CHECK (environment IN ('MOCK','ACTUAL')),
    identity_namespace text NOT NULL CHECK (btrim(identity_namespace)<>''),
    native_account_key text NOT NULL CHECK (btrim(native_account_key)<>''),
    identity_observation_id bigint NOT NULL,
    linked_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    unlinked_at timestamptz,
    UNIQUE (id, account_id),
    UNIQUE (id, account_id, platform_id),
    UNIQUE (id, platform_id, environment, identity_namespace, native_account_key),
    CHECK (unlinked_at IS NULL OR unlinked_at>=linked_at)
);

-- I4: A13, A14, A15
CREATE TABLE authority_grants (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    platform_id text NOT NULL REFERENCES platforms(id),
    external_account_id bigint,
    kind text NOT NULL CHECK (kind IN ('ACCESS','RETAIN','TRANSFER','MUTATE')),
    scope jsonb NOT NULL CHECK (jsonb_typeof(scope)='object'),
    presented_at timestamptz NOT NULL,
    decision text CHECK (decision IS NULL OR decision IN ('APPROVED','REJECTED')),
    decided_at timestamptz,
    decision_record_id bigint REFERENCES operation_records(id),
    expires_at timestamptz,
    ended_at timestamptz,
    restrictions jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(restrictions)='array'),
    end_evidence_ref text,
    UNIQUE (id, account_id),
    FOREIGN KEY (external_account_id, account_id, platform_id) REFERENCES external_accounts(id, account_id, platform_id),
    CHECK ((decision IS NULL)=(decided_at IS NULL)),
    CHECK ((decision IS NULL)=(decision_record_id IS NULL)),
    CHECK (decided_at IS NULL OR decided_at>=presented_at),
    CHECK (ended_at IS NULL OR (decision='APPROVED' AND end_evidence_ref IS NOT NULL AND btrim(end_evidence_ref)<>'')),
    CHECK (ended_at IS NULL OR decision IS NOT NULL)
);

-- I3: A09, A10, A11
CREATE TABLE access_contexts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    external_account_id bigint NOT NULL,
    access_grant_id bigint NOT NULL,
    runtime_ref text NOT NULL CHECK (btrim(runtime_ref)<>''),
    scope jsonb NOT NULL CHECK (jsonb_typeof(scope)='object'),
    valid_until timestamptz NOT NULL,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    blocked_at timestamptz,
    lifecycle_facts jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(lifecycle_facts)='array'),
    cleanup_confirmed_at timestamptz,
    cleanup_evidence_ref text,
    UNIQUE (id, account_id, external_account_id),
    FOREIGN KEY (external_account_id, account_id) REFERENCES external_accounts(id, account_id),
    FOREIGN KEY (access_grant_id, account_id) REFERENCES authority_grants(id, account_id),
    CHECK ((cleanup_confirmed_at IS NULL)=(cleanup_evidence_ref IS NULL)),
    CHECK (valid_until>=created_at)
);

-- T1: T01, T02
CREATE TABLE command_receipts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint REFERENCES accounts(id),
    preaccount_ref uuid,
    operation text NOT NULL CHECK (btrim(operation)<>''),
    request_key text NOT NULL CHECK (btrim(request_key)<>''),
    request_semantics jsonb NOT NULL CHECK (jsonb_typeof(request_semantics)='object'),
    state text NOT NULL CHECK (state IN ('RESERVED','COMMITTED','REJECTED','EXPIRED')),
    receipt jsonb CHECK (receipt IS NULL OR jsonb_typeof(receipt)='object'),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at timestamptz,
    expires_at timestamptz,
    UNIQUE (id, account_id),
    CHECK ((account_id IS NULL)<>(preaccount_ref IS NULL)),
    CHECK ((state='RESERVED')=(resolved_at IS NULL)),
    CHECK (state NOT IN ('COMMITTED','REJECTED') OR receipt IS NOT NULL),
    CHECK (state<>'RESERVED' OR receipt IS NULL)
);

-- T2/T3: T03, T04, T05, T09, T10
CREATE TABLE work_goals (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    lesson_id bigint,
    external_account_id bigint NOT NULL,
    command_id bigint,
    operation text NOT NULL CHECK (btrim(operation)<>''),
    effect_kind text NOT NULL CHECK (effect_kind IN ('READ','CREATE','UPDATE','DELETE')),
    target_namespace text NOT NULL CHECK (btrim(target_namespace)<>''),
    target_kind text NOT NULL CHECK (btrim(target_kind)<>''),
    native_target_key text CHECK (native_target_key IS NULL OR btrim(native_target_key)<>''),
    creation_context jsonb CHECK (creation_context IS NULL OR jsonb_typeof(creation_context)='object'),
    binding_id bigint,
    profile_ref text NOT NULL CHECK (btrim(profile_ref)<>''),
    profile_sha256 text NOT NULL CHECK (profile_sha256 ~ '^[0-9a-f]{64}$'),
    source_copy_token uuid,
    approved_values jsonb NOT NULL CHECK (jsonb_typeof(approved_values)='object'),
    mutation_grant_id bigint,
    phase text NOT NULL DEFAULT 'ACCEPTED' CHECK (phase IN ('ACCEPTED','EXECUTING','VERIFYING','ENDED')),
    wait_reason text,
    accepted_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at timestamptz,
    ended_at timestamptz,
    goal_outcome text CHECK (goal_outcome IS NULL OR goal_outcome IN ('CONFIRMED','FAILED','NOT_REACHED','UNKNOWN')),
    confirmed_effects jsonb CHECK (confirmed_effects IS NULL OR jsonb_typeof(confirmed_effects)='array'),
    possible_effects jsonb CHECK (possible_effects IS NULL OR jsonb_typeof(possible_effects)='array'),
    verdict_issues jsonb CHECK (verdict_issues IS NULL OR jsonb_typeof(verdict_issues)='array'),
    judged_at timestamptz,
    reflection_status text CHECK (reflection_status IS NULL OR reflection_status IN ('CONFIRMED','FAILED','BLOCKED','UNKNOWN','NOT_REQUIRED')),
    reflection_detail jsonb CHECK (reflection_detail IS NULL OR jsonb_typeof(reflection_detail)='object'),
    UNIQUE (id, account_id),
    UNIQUE (id, lesson_id),
    UNIQUE (id, external_account_id),
    FOREIGN KEY (lesson_id, account_id) REFERENCES lessons(id, account_id),
    FOREIGN KEY (external_account_id, account_id) REFERENCES external_accounts(id, account_id),
    FOREIGN KEY (command_id, account_id) REFERENCES command_receipts(id, account_id),
    FOREIGN KEY (mutation_grant_id, account_id) REFERENCES authority_grants(id, account_id),
    CHECK ((effect_kind='CREATE' AND creation_context IS NOT NULL AND native_target_key IS NULL AND binding_id IS NULL) OR (effect_kind<>'CREATE' AND native_target_key IS NOT NULL AND creation_context IS NULL)),
    CHECK (binding_id IS NULL OR lesson_id IS NOT NULL),
    CHECK ((effect_kind='READ')=(mutation_grant_id IS NULL)),
    CHECK ((phase='ENDED')=(ended_at IS NOT NULL)),
    CHECK (started_at IS NULL OR started_at>=accepted_at),
    CHECK (ended_at IS NULL OR ended_at>=accepted_at),
    CHECK ((goal_outcome IS NULL)=(judged_at IS NULL)),
    CHECK ((goal_outcome IS NULL)=(confirmed_effects IS NULL)),
    CHECK ((goal_outcome IS NULL)=(possible_effects IS NULL)),
    CHECK (reflection_status IS NULL OR goal_outcome IS NOT NULL)
);

-- T2: T04
CREATE TABLE goal_materials (
    goal_id bigint NOT NULL,
    lesson_id bigint NOT NULL,
    role text NOT NULL CHECK (btrim(role)<>''),
    ordinal integer NOT NULL CHECK (ordinal>=0),
    material_id bigint NOT NULL,
    PRIMARY KEY (goal_id, role, ordinal),
    FOREIGN KEY (goal_id, lesson_id) REFERENCES work_goals(id, lesson_id),
    FOREIGN KEY (material_id, lesson_id) REFERENCES materials(id, lesson_id)
);

-- T2: T06
CREATE TABLE work_attempts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    goal_id bigint NOT NULL REFERENCES work_goals(id),
    runtime_ref text NOT NULL CHECK (btrim(runtime_ref)<>''),
    claimed_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    entry_state text NOT NULL DEFAULT 'NOT_ENTERED' CHECK (entry_state IN ('NOT_ENTERED','POSSIBLE','ENTERED','PROVEN_NOT_ENTERED')),
    entry_marked_at timestamptz,
    entry_evidence_ref text,
    blocked_at timestamptz,
    ended_at timestamptz,
    report jsonb CHECK (report IS NULL OR jsonb_typeof(report)='object'),
    UNIQUE (id, goal_id),
    CHECK (entry_state NOT IN ('POSSIBLE','ENTERED') OR entry_marked_at IS NOT NULL),
    CHECK (entry_state NOT IN ('ENTERED','PROVEN_NOT_ENTERED') OR (entry_evidence_ref IS NOT NULL AND btrim(entry_evidence_ref)<>'')),
    CHECK (ended_at IS NULL OR ended_at>=claimed_at)
);

-- T2: T07
CREATE TABLE effect_claims (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    attempt_id bigint NOT NULL,
    goal_id bigint NOT NULL,
    external_account_id bigint NOT NULL,
    platform_id text NOT NULL,
    environment text NOT NULL CHECK (environment IN ('MOCK','ACTUAL')),
    identity_namespace text NOT NULL,
    native_account_key text NOT NULL,
    conflict_key text NOT NULL CHECK (btrim(conflict_key)<>''),
    acquired_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    released_at timestamptz,
    release_basis text,
    FOREIGN KEY (attempt_id, goal_id) REFERENCES work_attempts(id, goal_id),
    FOREIGN KEY (goal_id, external_account_id) REFERENCES work_goals(id, external_account_id),
    FOREIGN KEY (external_account_id, platform_id, environment, identity_namespace, native_account_key) REFERENCES external_accounts(id, platform_id, environment, identity_namespace, native_account_key),
    CHECK ((released_at IS NULL)=(release_basis IS NULL)),
    CHECK (released_at IS NULL OR (released_at>=acquired_at AND btrim(release_basis)<>''))
);

-- T3: T08
CREATE TABLE observations (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts(id),
    external_account_id bigint,
    goal_id bigint,
    attempt_id bigint,
    binding_id bigint,
    target_context jsonb NOT NULL CHECK (jsonb_typeof(target_context)='object'),
    status text NOT NULL CHECK (status IN ('CONFIRMED','PARTIAL','UNKNOWN','DENIED')),
    source text NOT NULL CHECK (btrim(source)<>''),
    facts jsonb NOT NULL CHECK (jsonb_typeof(facts)='object'),
    order_basis jsonb CHECK (order_basis IS NULL OR jsonb_typeof(order_basis)='object'),
    observed_at timestamptz,
    recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id, account_id),
    UNIQUE (id, account_id, external_account_id),
    UNIQUE (id, goal_id),
    FOREIGN KEY (external_account_id, account_id) REFERENCES external_accounts(id, account_id),
    FOREIGN KEY (goal_id, account_id) REFERENCES work_goals(id, account_id),
    FOREIGN KEY (attempt_id, goal_id) REFERENCES work_attempts(id, goal_id),
    CHECK (attempt_id IS NULL OR goal_id IS NOT NULL),
    CHECK (binding_id IS NULL OR external_account_id IS NOT NULL),
    CHECK (status NOT IN ('CONFIRMED','PARTIAL') OR observed_at IS NOT NULL)
);

-- L2: L06
CREATE TABLE listing_bindings (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lesson_id bigint NOT NULL,
    account_id bigint NOT NULL,
    external_account_id bigint NOT NULL,
    target_namespace text NOT NULL CHECK (btrim(target_namespace)<>''),
    target_kind text NOT NULL CHECK (btrim(target_kind)<>''),
    native_target_key text NOT NULL CHECK (btrim(native_target_key)<>''),
    identity_observation_id bigint NOT NULL,
    linked_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    unlinked_at timestamptz,
    UNIQUE (id, lesson_id, external_account_id),
    UNIQUE (id, account_id, external_account_id),
    FOREIGN KEY (lesson_id, account_id) REFERENCES lessons(id, account_id),
    FOREIGN KEY (external_account_id, account_id) REFERENCES external_accounts(id, account_id),
    FOREIGN KEY (identity_observation_id, account_id, external_account_id) REFERENCES observations(id, account_id, external_account_id),
    CHECK (unlinked_at IS NULL OR unlinked_at>=linked_at)
);

-- L2: L07
CREATE TABLE applied_facts (
    binding_id bigint NOT NULL,
    account_id bigint NOT NULL,
    external_account_id bigint NOT NULL,
    fact_key text NOT NULL CHECK (btrim(fact_key)<>''),
    presence text NOT NULL CHECK (presence IN ('VALUE','ABSENT')),
    value jsonb,
    observation_id bigint NOT NULL,
    PRIMARY KEY (binding_id, fact_key),
    FOREIGN KEY (binding_id, account_id, external_account_id) REFERENCES listing_bindings(id, account_id, external_account_id),
    FOREIGN KEY (observation_id, account_id, external_account_id) REFERENCES observations(id, account_id, external_account_id),
    CHECK ((presence='ABSENT')=(value IS NULL))
);

-- T3: T08, T09
CREATE TABLE goal_evidence (
    goal_id bigint NOT NULL REFERENCES work_goals(id),
    observation_id bigint NOT NULL,
    role text NOT NULL CHECK (role IN ('EFFECT','CURRENT_FACT','LIMITATION')),
    PRIMARY KEY (goal_id, observation_id, role),
    FOREIGN KEY (observation_id, goal_id) REFERENCES observations(id, goal_id)
);

ALTER TABLE accounts ADD CONSTRAINT late_fk_1 FOREIGN KEY (onboarding_record_id) REFERENCES operation_records(id);
ALTER TABLE external_accounts ADD CONSTRAINT late_fk_2 FOREIGN KEY (identity_observation_id, account_id) REFERENCES observations(id, account_id);
ALTER TABLE observations ADD CONSTRAINT late_fk_3 FOREIGN KEY (binding_id, account_id, external_account_id) REFERENCES listing_bindings(id, account_id, external_account_id);
ALTER TABLE work_goals ADD CONSTRAINT late_fk_4 FOREIGN KEY (binding_id, lesson_id, external_account_id) REFERENCES listing_bindings(id, lesson_id, external_account_id);

CREATE UNIQUE INDEX external_accounts_active_owner_identity ON external_accounts (account_id, platform_id, environment, identity_namespace, native_account_key) WHERE unlinked_at IS NULL;
CREATE UNIQUE INDEX listing_bindings_active_lesson_target ON listing_bindings (lesson_id, external_account_id, target_namespace, target_kind, native_target_key) WHERE unlinked_at IS NULL;
CREATE UNIQUE INDEX command_receipts_account_key ON command_receipts (account_id, operation, request_key) WHERE account_id IS NOT NULL;
CREATE UNIQUE INDEX command_receipts_preaccount_key ON command_receipts (preaccount_ref, operation, request_key) WHERE preaccount_ref IS NOT NULL;
CREATE UNIQUE INDEX effect_claims_open_identity_key ON effect_claims (platform_id, environment, identity_namespace, native_account_key, conflict_key) WHERE released_at IS NULL;
CREATE INDEX lessons_by_owner ON lessons (account_id, status, id);
CREATE INDEX bindings_by_lesson ON listing_bindings (lesson_id, unlinked_at, id);
CREATE INDEX materials_by_lesson ON materials (lesson_id, storage_state, id);
CREATE INDEX copy_materials_by_material ON copy_materials (material_id, lesson_id);
CREATE INDEX goal_materials_by_material ON goal_materials (material_id, lesson_id);
CREATE INDEX goals_by_account ON work_goals (account_id, accepted_at DESC, id);
CREATE INDEX goals_by_lesson ON work_goals (lesson_id, phase);
CREATE INDEX attempts_by_goal ON work_attempts (goal_id, id);
CREATE INDEX claims_by_attempt ON effect_claims (attempt_id, released_at);
CREATE INDEX observations_by_goal ON observations (goal_id, attempt_id, id);
CREATE INDEX records_by_account ON operation_records (account_id, occurred_at, id);
CREATE INDEX record_links_reverse ON record_links (related_record_id);
CREATE INDEX access_by_external_account ON access_contexts (external_account_id, blocked_at);

-- Projection candidate only: active connections shown; old facts remain protected.
-- A detached binding's visibility/retention policy is not adopted by this view.
CREATE VIEW lesson_copy_presence AS
    SELECT lesson_id, copy_kind FROM lesson_copies
    UNION ALL
    SELECT DISTINCT lesson_id, 'APPLIED'::text AS copy_kind
    FROM listing_bindings WHERE unlinked_at IS NULL;

-- A binding without confirmed facts returns SQL NULL content, not invented values.
CREATE VIEW applied_by_binding AS
SELECT b.lesson_id, b.id AS binding_id, b.external_account_id,
       b.target_namespace, b.target_kind, b.native_target_key,
       (SELECT jsonb_object_agg(f.fact_key,
                    jsonb_build_object('presence',f.presence,'value',f.value,
                                       'observation_id',f.observation_id))
          FROM applied_facts f WHERE f.binding_id=b.id) AS content
FROM listing_bindings b WHERE b.unlinked_at IS NULL;

COMMIT;
