# V05.6 — remaining input constraint review

2026-12-15 / review branch only. Source commit c22d94e4e772986b9d3fe7cd99de9ffb72e411ae. No production adoption.

## Changes
- value_choices: remove complete from executable shape, preserve completeness and original values in migration-review.json. Static values[] objects specify label, value or both; no invented DOM values. A currently verified unique matching option is required. Partial lists held outside the candidate.
- Dynamic value_choices.from is {page_url?, locator, read}, mutually exclusive with static values. Same-account/target observation and declared read required. Multiple text values describe labels; property/attribute values are actual selectable values only if verified. Paired label/value extraction and runtime choice resolution remain dependencies. No dynamic rule promoted.
- string_allowed: {scope:all_characters|punctuation, values:unique nonempty single-code-point strings}. Complete whitelist only; punctuation classification needs verification. Partial title punctuation list held (KMONG-P07-F01); does not establish acceptance of other characters.
- string_forbidden: {match:contains|prefix, values:unique nonempty string[]}. Literal keyword and Mule phone-prefix rules converted; external normalization/case/word boundaries unverified. Dynamic forbidden words remain in research (K-C09).
- string_format shape retained, nonempty string. No verified format registry; HTML storage or type=tel alone is not an admissibility rule.
- file_formats unchanged. file_size: {each_max?,total_max?,unit}, at least one positive bound. Merge only equal unit/context/conditions; no assumed conversion of MB to bytes. file_dimensions: width?/height? bounds, implicit px, no forced recommendations.
- All other definitions including requires, when, lesson_field_mapping, read, flow and outcomes unchanged.

## Verification and recovery
Prior connector continuation expired before the branch update; branch was checked at c22d94e4e772986b9d3fe7cd99de9ffb72e411ae. Re-ran local Python jsonschema 4.26.0 Draft202012Validator and mock checks on the exact prior schema and candidate blobs: 250/250. Verify Git blobs before updating the branch. Six inverse documents equal source; 21 source constraints, 20 candidate constraints, one partial whitelist held. Changed candidates: Kmong, Mule, Hiphopplaya. Reuse Soomgo and Prompie from V05.5 and HiphopLE from V05.1. Original V05.4 separated metadata and source audits remain available. No full prior regression, live browser, real file/format verifier or PostgreSQL test.

## Next
Review input.type using all six platform source audits: scalar vs repeated item vs collection, file reference vs data type, unknown values. Then read, flow and outcome rules.
