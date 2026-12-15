-- Run after the isolated schema and valid_platform_reference_v05_2 have been created.
DO $$
BEGIN
  IF NOT chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[]}]'::jsonb) THEN RAISE EXCEPTION 'valid minimal array rejected'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('{"screens":{},"results":{}}'::jsonb) THEN RAISE EXCEPTION 'old object accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":{},"items":[]}]'::jsonb) THEN RAISE EXCEPTION 'non-string URL accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[]},{"page_url":"https://example.test/","items":[]}]'::jsonb) THEN RAISE EXCEPTION 'duplicate URL accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[{"locator":{"fixed":"css=#a","pattern":"css=#a-{n}"},"evidence":["test"]}]}]'::jsonb) THEN RAISE EXCEPTION 'locator XOR not enforced'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[{"locator":{"fixed":"css=#a"},"evidence":["test"]},{"locator":{"fixed":"css=#a"},"evidence":["test"]}]}]'::jsonb) THEN RAISE EXCEPTION 'duplicate locator accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[],"permissions":null}]'::jsonb) THEN RAISE EXCEPTION 'page permissions accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[],"preparation":null}]'::jsonb) THEN RAISE EXCEPTION 'page preparation accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05_2('[{"page_url":"https://example.test/","items":[],"requires":null}]'::jsonb) THEN RAISE EXCEPTION 'page requires accepted'; END IF;
END $;
