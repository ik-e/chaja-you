-- Run after loading 001-baseline.sql into a disposable PostgreSQL database.
BEGIN;
SET LOCAL search_path = chaja_db_review_v12, pg_catalog;

DO $$
DECLARE
    owner_id bigint;
    work_id bigint;
    work_task bigint;
    goal_task bigint;
    delete_claim bigint;
    delete_claim_end bigint;
    goal_end bigint;
    lesson_uuid uuid := 'f897a8a1-c15b-4540-ba4b-3bcba579a8f0';
BEGIN
    INSERT INTO accounts(version, google_sub) VALUES (1, 'synthetic-r03-v12') RETURNING id INTO owner_id;

    INSERT INTO operations(account_id, version, type, action, data)
    VALUES (owner_id, 3, 'REQUEST', 'W03', '{"request_id":"synthetic-v12","operation":"DELETE","targets":[]}')
    RETURNING id INTO work_id;
    INSERT INTO operations(account_id, version, type, record_refs, data)
    VALUES (owner_id, 3, 'RESPONSE', ARRAY[work_id],
            jsonb_build_object('http_status', 202, 'result', jsonb_build_object('accepted', true, 'work_id', work_id)));
    INSERT INTO operations(account_id, version, type, action, record_refs, data)
    VALUES (owner_id, 3, 'TASK', 'EXTERNAL_WORK', ARRAY[work_id],
            jsonb_build_object('operation', 'DELETE', 'work_id', work_id)) RETURNING id INTO work_task;
    INSERT INTO operations(account_id, version, type, action, record_refs, data)
    VALUES (owner_id, 3, 'TASK', 'EXTERNAL_GOAL', ARRAY[work_id], '{"operation":"DELETE","goal_index":0}')
    RETURNING id INTO goal_task;
    INSERT INTO operations(account_id, version, type, action, record_refs, data)
    VALUES (owner_id, 3, 'TASK', 'DELETE_EXTERNAL', ARRAY[work_id, goal_task],
            '{"goal_index":0,"scope_key":"synthetic","platforms_version":1,"execution_claim":true}')
    RETURNING id INTO delete_claim;
    INSERT INTO operations(account_id, version, type, action, record_refs, data)
    VALUES (owner_id, 3, 'TASK', 'DELETE_EXTERNAL', ARRAY[work_id, goal_task],
            '{"goal_index":0,"scope_key":"synthetic","platforms_version":1,"execution_claim":true}')
    ON CONFLICT DO NOTHING;
    IF FOUND THEN
        RAISE EXCEPTION 'duplicate execution claim accepted';
    END IF;

    INSERT INTO lessons(id, version, account_id, applied, materials)
    VALUES (lesson_uuid, 1, owner_id,
            jsonb_build_array(
                jsonb_build_object('platform_id', 1, 'url', 'https://platform.invalid/1', 'record_id', goal_task,
                                   'content', '{"lesson":{"title":"first"}}'::jsonb),
                jsonb_build_object('platform_id', 2, 'url', 'https://platform.invalid/2', 'record_id', goal_task,
                                   'content', '{"lesson":{"title":"second"}}'::jsonb)),
            '[{"url":"https://materials.invalid/file","targets":["/applied/0/content/lesson","/applied/1/content/lesson"]}]');

    BEGIN
        UPDATE lessons SET version = 2, updated_at = clock_timestamp(), applied = applied - 0
        WHERE id = lesson_uuid;
        RAISE EXCEPTION 'pointer validation accepted the stale applied index';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
    UPDATE lessons SET version = 2, updated_at = clock_timestamp(), applied = applied - 0,
        materials = '[{"url":"https://materials.invalid/file","targets":["/applied/0/content/lesson"]}]'
    WHERE id = lesson_uuid;

    BEGIN
        UPDATE lessons SET version = 3, updated_at = clock_timestamp(), applied = NULL, materials = '[]'
        WHERE id = lesson_uuid;
        RAISE EXCEPTION 'last snapshot removed without retirement';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
    UPDATE lessons SET version = 3, updated_at = clock_timestamp(), applied = NULL,
        materials = '[{"url":"https://materials.invalid/file","targets":[]}]', retired_at = clock_timestamp()
    WHERE id = lesson_uuid;

    INSERT INTO operations(account_id, version, type, record_refs, data)
    VALUES (owner_id, 3, 'END', ARRAY[delete_claim], '{"outcome":"SUCCESS","result":{"external_effect":"confirmed"}}')
    RETURNING id INTO delete_claim_end;
    INSERT INTO operations(account_id, version, type, record_refs, data)
    VALUES (owner_id, 3, 'END', ARRAY[goal_task, delete_claim],
            '{"outcome":"SUCCESS","result":{"goal_index":0,"result":{"external_effect":"confirmed","applied_update":"confirmed"}}}')
    RETURNING id INTO goal_end;
    INSERT INTO operations(account_id, version, type, record_refs, data)
    VALUES (owner_id, 3, 'END', ARRAY[work_task, goal_end],
            jsonb_build_object('outcome','SUCCESS','result',jsonb_build_object('goal_end_refs',ARRAY[goal_end])));
    IF NOT EXISTS (SELECT 1 FROM lessons WHERE id = lesson_uuid AND retired_at IS NOT NULL AND applied IS NULL)
       OR NOT EXISTS (SELECT 1 FROM operations WHERE id = delete_claim_end AND record_refs[1] = delete_claim) THEN
        RAISE EXCEPTION 'terminal evidence or retired lesson missing';
    END IF;
END $$;

ROLLBACK;
