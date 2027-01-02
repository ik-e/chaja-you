-- V15: accept nested curriculum stage pointers; preserve all existing associations.
-- Run only under the schema migration transaction and deployment work fence.
LOCK TABLE lessons IN SHARE ROW EXCLUSIVE MODE;
CREATE OR REPLACE FUNCTION valid_material_targets(v jsonb, row_content jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE m jsonb; t jsonb; u text; p text; part text; token text; cur jsonb; seen_urls text[] := ARRAY[]::text[]; seen_targets text[];
BEGIN
 IF jsonb_typeof(v) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
 FOR m IN SELECT x FROM jsonb_array_elements(v) AS q(x) LOOP
  IF jsonb_typeof(m) IS DISTINCT FROM 'object' OR NOT (m ?& ARRAY['url','targets']) OR m - 'url' - 'targets' - 'purpose' - 'original_filename' <> '{}'::jsonb THEN RETURN false; END IF;
  IF jsonb_typeof(m->'url') IS DISTINCT FROM 'string' OR jsonb_typeof(m->'targets') IS DISTINCT FROM 'array' THEN RETURN false; END IF;
  IF m ? 'purpose' AND (jsonb_typeof(m->'purpose') IS DISTINCT FROM 'string' OR m->>'purpose' NOT IN ('cover_image','detail_image','intro_video','curriculum_image')) THEN RETURN false; END IF;
  IF m ? 'original_filename' AND (jsonb_typeof(m->'original_filename') IS DISTINCT FROM 'string' OR length(m->>'original_filename') NOT BETWEEN 1 AND 255 OR position('/' in m->>'original_filename')>0 OR position(chr(92) in m->>'original_filename')>0 OR m->>'original_filename' ~ '[[:cntrl:]]' OR m->>'original_filename' IN ('.','..')) THEN RETURN false; END IF;
  u := m->>'url';
  IF u !~ '^https?://[^[:space:]/?#@%{}]+([/?#][^[:space:]{}]*)?$' OR position(chr(92) in u)>0 OR u=ANY(seen_urls) THEN RETURN false; END IF;
  seen_urls := array_append(seen_urls,u); seen_targets := ARRAY[]::text[];
  FOR t IN SELECT x FROM jsonb_array_elements(m->'targets') AS q(x) LOOP
   IF jsonb_typeof(t) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
   p := t #>> '{}';
   IF p !~ '^/(draft|latest|applied/(0|[1-9][0-9]*)/content)/(profile|lesson)(/([^~/]|~[01])*)*$' OR p=ANY(seen_targets) THEN RETURN false; END IF;
   IF m ? 'purpose' AND p NOT LIKE '/applied/%' THEN
    IF m->>'purpose' = 'curriculum_image' THEN
     IF p !~ '^/(draft|latest)/lesson/packages/(0|[1-9][0-9]*)/curriculum(/items/(0|[1-9][0-9]*)|/classes/(0|[1-9][0-9]*)/stages/(0|[1-9][0-9]*))?$' THEN RETURN false; END IF;
    ELSIF p NOT IN ('/draft/lesson','/latest/lesson') THEN RETURN false;
    END IF;
   END IF;
   seen_targets := array_append(seen_targets,p); cur := row_content;
   FOREACH part IN ARRAY string_to_array(substr(p,2),'/') LOOP
    token := replace(replace(part,'~1','/'),'~0','~');
    IF jsonb_typeof(cur)='object' THEN cur := cur->token;
    ELSIF jsonb_typeof(cur)='array' AND token ~ '^(0|[1-9][0-9]*)$' THEN
      IF length(token)>10 OR token::numeric>2147483647 THEN RETURN false; END IF;
      cur := cur->(token::integer);
    ELSE RETURN false; END IF;
    IF cur IS NULL THEN RETURN false; END IF;
   END LOOP;
   IF jsonb_typeof(cur) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
  END LOOP;
 END LOOP;
 RETURN true;
END $$;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM lessons WHERE NOT valid_material_targets(materials,jsonb_build_object('draft',draft,'latest',latest,'applied',applied))) THEN
  RAISE EXCEPTION 'material filename migration did not preserve existing lessons';
 END IF;
END $$;
