-- Apply with matching backend, before enabling AI transfer policy.
BEGIN;
SET LOCAL search_path = chajayou, pg_catalog;
ALTER TABLE accounts DROP CONSTRAINT accounts_settings_check, ADD CONSTRAINT accounts_settings_check CHECK ((jsonb_typeof(settings)='object' AND settings ? 'background_access' AND jsonb_typeof(settings->'background_access')='boolean'
  AND settings - ARRAY['background_access','ai_data_transfer']='{}'::jsonb
  AND (NOT settings ? 'ai_data_transfer' OR (jsonb_typeof(settings->'ai_data_transfer')='object'
   AND (settings->'ai_data_transfer') ?& ARRAY['allowed','policy_version']
   AND (settings->'ai_data_transfer') - ARRAY['allowed','policy_version']='{}'::jsonb
   AND jsonb_typeof(settings->'ai_data_transfer'->'allowed')='boolean'
   AND jsonb_typeof(settings->'ai_data_transfer'->'policy_version')='string'
   AND settings->'ai_data_transfer'->>'policy_version' ~ '^[A-Za-z0-9._-]{1,80}$'))) IS TRUE);
COMMIT;
