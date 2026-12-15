-- Run after the isolated schema and valid_platform_reference_v05 have been created.
DO $$
BEGIN
  IF NOT chaja_db_review.valid_platform_reference_v05('[{"page_url":"https://example.test/","items":[]}]'::jsonb) THEN RAISE EXCEPTION 'valid minimal array rejected'; END IF;
  IF chaja_db_review.valid_platform_reference_v05('{"screens":{},"results":{}}'::jsonb) THEN RAISE EXCEPTION 'old object accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05('[{"page_url":{},"items":[]}]'::jsonb) THEN RAISE EXCEPTION 'non-string URL accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05('[{"page_url":"https://example.test/","items":[]},{"page_url":"https://example.test/","items":[]}]'::jsonb) THEN RAISE EXCEPTION 'duplicate URL accepted'; END IF;
  IF chaja_db_review.valid_platform_reference_v05('[{"page_url":"https://example.test/","items":[{"locator":{"fixed":"css=#a","pattern":"css=#a-{n}"},"evidence":["test"]}]}]'::jsonb) THEN RAISE EXCEPTION 'locator XOR not enforced'; END IF;
  IF chaja_db_review.valid_platform_reference_v05('[{"page_url":"https://example.test/","items":[{"locator":{"fixed":"css=#a"},"evidence":["test"]},{"locator":{"fixed":"css=#a"},"evidence":["test"]}]}]'::jsonb) THEN RAISE EXCEPTION 'duplicate locator accepted'; END IF;
END $$;
