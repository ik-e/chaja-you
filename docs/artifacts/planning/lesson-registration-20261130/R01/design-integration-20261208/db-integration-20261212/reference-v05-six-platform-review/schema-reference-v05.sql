-- Review candidate only. Run against an isolated PostgreSQL DB first.
-- Existing physical table/column names and types are unchanged.
-- Full JSON Schema, evidence, references and observed execution scope must be
-- checked by the trusted writer; this function is only a DB structural guard.
CREATE OR REPLACE FUNCTION chaja_db_review.valid_platform_reference_v05(v jsonb)
RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT SET search_path = pg_catalog AS $$
DECLARE p jsonb; i jsonb; l jsonb; u text; s text;
        urls text[] := ARRAY[]::text[]; locators text[];
BEGIN
  IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
  IF jsonb_array_length(v) = 0 THEN RETURN false; END IF;
  FOR p IN SELECT value FROM jsonb_array_elements(v) LOOP
    IF jsonb_typeof(p) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
    IF NOT (p ?& ARRAY['page_url','items']) OR
       p - ARRAY['page_url','items','permissions','preparation'] <> '{}'::jsonb OR
       jsonb_typeof(p->'page_url') IS DISTINCT FROM 'string' OR
       jsonb_typeof(p->'items') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
    u := p->>'page_url';
    IF u !~ '^https?://[^[:space:]]+$' OR u = ANY(urls) THEN RETURN false; END IF;
    urls := array_append(urls,u); locators := ARRAY[]::text[];
    IF p ? 'permissions' AND jsonb_typeof(p->'permissions') NOT IN ('array','null') THEN RETURN false; END IF;
    IF p ? 'preparation' AND jsonb_typeof(p->'preparation') NOT IN ('array','null') THEN RETURN false; END IF;
    FOR i IN SELECT value FROM jsonb_array_elements(p->'items') LOOP
      IF jsonb_typeof(i) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
      IF NOT (i ?& ARRAY['locator','evidence']) OR
         i - ARRAY['locator','requires','input','read','flow','evidence'] <> '{}'::jsonb OR
         jsonb_typeof(i->'locator') IS DISTINCT FROM 'object' OR
         jsonb_typeof(i->'evidence') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
      IF jsonb_array_length(i->'evidence') = 0 THEN RETURN false; END IF;
      l := i->'locator';
      IF l ? 'fixed' AND NOT l ? 'pattern' AND l - 'fixed' = '{}'::jsonb AND jsonb_typeof(l->'fixed')='string' THEN s:=l->>'fixed';
      ELSIF l ? 'pattern' AND NOT l ? 'fixed' AND l - 'pattern' = '{}'::jsonb AND jsonb_typeof(l->'pattern')='string' THEN s:=l->>'pattern';
      ELSE RETURN false; END IF;
      IF s !~ '^(css|xpath|text|label|placeholder|role|dialog)=.+' OR s = ANY(locators) THEN RETURN false; END IF;
      locators:=array_append(locators,s);
      IF i ? 'input' AND jsonb_typeof(i->'input') NOT IN ('object','null') THEN RETURN false; END IF;
      IF i ? 'read' AND jsonb_typeof(i->'read') NOT IN ('array','null') THEN RETURN false; END IF;
      IF i ? 'flow' AND jsonb_typeof(i->'flow') NOT IN ('object','null') THEN RETURN false; END IF;
    END LOOP;
  END LOOP;
  RETURN true;
END $$;

-- Do NOT replace the old check or migrate stored data automatically.
-- After audited backfill, a separate reviewed migration must lock the table,
-- check every non-null reference with valid_platform_reference_v05,
-- then replace the old CHECK and VALIDATE the new CHECK.
-- Keep is_supported=false for incomplete candidate data.
