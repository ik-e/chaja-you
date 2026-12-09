-- Target DB28 candidate, read-only query-plan proposal, NOT EXECUTED.
-- Use only a disposable loopback PG14 database after applying the pinned target DDL.
-- Set fixed test fixture values in psql; never run on production.
\set ON_ERROR_STOP on
BEGIN READ ONLY;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
SELECT id, updated_at FROM lessons WHERE account_id = :account_id AND retired_at IS NULL AND id > :'lesson_cursor'::uuid ORDER BY id LIMIT 50;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
SELECT id, type, created_at FROM operations WHERE account_id = :account_id AND id > :record_cursor ORDER BY id LIMIT 50;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
SELECT id, type FROM operations WHERE account_id = :account_id AND record_refs @> ARRAY[:start_id]::bigint[];
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
SELECT id FROM operations WHERE type = 'END' AND record_refs[1] = :start_id;
ROLLBACK;
