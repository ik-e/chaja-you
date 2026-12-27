-- Apply only with matching backend and stopped writes; never on an active work in flight.
BEGIN;
SET LOCAL search_path = chajayou, pg_catalog;
LOCK TABLE operations IN ACCESS EXCLUSIVE MODE;
ALTER TABLE operations ADD CONSTRAINT operations_attempt_no_check CHECK (NOT data ? 'attempt_no' OR (
  type='TASK' AND action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL')
  AND data->'execution_claim'='true'::jsonb AND jsonb_typeof(data->'attempt_no')='number'
  AND data->'attempt_no' IN ('1'::jsonb,'2'::jsonb)
 ) IS TRUE);
DROP INDEX uq_external_claim_goal;
CREATE UNIQUE INDEX uq_external_claim_goal ON operations ((record_refs[1]), ((data->>'goal_index')::numeric), ((COALESCE(data->>'attempt_no','1'))::numeric))
 WHERE type='TASK' AND action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL') AND data->'execution_claim'='true'::jsonb;
CREATE OR REPLACE FUNCTION guard_operation_insert() RETURNS trigger LANGUAGE plpgsql SET search_path=chajayou,pg_catalog AS $$
DECLARE k bigint; mate operations%ROWTYPE; prior operations%ROWTYPE; prior_end operations%ROWTYPE; proof jsonb;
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
  IF NEW.data->'attempt_no'='2'::jsonb THEN
   IF cardinality(NEW.record_refs)<>5 THEN RAISE EXCEPTION 'invalid second attempt refs'; END IF;
   SELECT * INTO prior FROM operations WHERE id=NEW.record_refs[4];
   SELECT * INTO prior_end FROM operations WHERE id=NEW.record_refs[5];
   proof := prior_end.data->'result'->'no_effect_proof';
   IF (prior.type='TASK' AND prior.action=NEW.action AND prior.account_id=NEW.account_id AND prior.version=NEW.version
      AND prior.record_refs=NEW.record_refs[1:3] AND COALESCE(prior.data->'attempt_no','1'::jsonb)='1'::jsonb
      AND prior.data-'attempt_no'=NEW.data-'attempt_no'
      AND prior_end.type='END' AND prior_end.account_id=NEW.account_id AND prior_end.version=NEW.version
      AND prior_end.record_refs=ARRAY[prior.id] AND prior_end.data->>'outcome'='FAILED'
      AND prior_end.data->'result'->>'external_effect'='not_reached'
      AND jsonb_typeof(proof)='object' AND proof->'claim_record_id'=to_jsonb(prior.id)
      AND proof->'scope_complete'='true'::jsonb AND proof->'effect_gate_never_opened'='true'::jsonb
      AND proof->'effect_dispatches'='0'::jsonb
      AND proof->>'command_digest' ~ '^[a-f0-9]{64}$' AND proof->>'before_digest' ~ '^[a-f0-9]{64}$'
      AND proof->>'before_digest'=proof->>'after_digest'
      AND proof - ARRAY['claim_record_id','command_digest','before_digest','after_digest','scope_complete','effect_gate_never_opened','effect_dispatches']='{}'::jsonb
      AND NOT EXISTS (SELECT 1 FROM operations WHERE type='END' AND record_refs[1]=NEW.record_refs[2])) IS NOT TRUE
   THEN RAISE EXCEPTION 'second attempt lacks verified first-attempt evidence'; END IF;
  END IF;
 END IF;
 -- Non-pair roles including null-account/global evidence and historic version compatibility require V16 writer.
 RETURN NEW;
END $$;
COMMIT;
