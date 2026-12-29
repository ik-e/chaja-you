-- Require a single installed V12 schema before a probe can write its fixtures.
DO $probe$
DECLARE
    matching_schemas text[];
BEGIN
    SELECT ARRAY(
        SELECT ns.nspname::text
        FROM pg_catalog.pg_namespace AS ns
        JOIN pg_catalog.pg_class AS tbl ON tbl.relnamespace = ns.oid
        WHERE ns.nspname IN ('chaja_db_review_v12', 'chajayou')
          AND tbl.relname IN ('accounts', 'lessons', 'operations', 'platforms')
          AND tbl.relkind IN ('r', 'p')
        GROUP BY ns.nspname
        HAVING count(*) = 4
    ) INTO matching_schemas;

    IF pg_catalog.cardinality(matching_schemas) <> 1 THEN
        RAISE EXCEPTION
            'Expected exactly one V12 schema (chaja_db_review_v12 or chajayou) with accounts, lessons, operations and platforms';
    END IF;

    PERFORM pg_catalog.set_config(
        'search_path', pg_catalog.format('%I, pg_catalog', matching_schemas[1]), false
    );
END;
$probe$;
