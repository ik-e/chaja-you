# V05.4 — input simplification and explicit comparison targets

2026-12-15. Review branch only. No production adoption.

## Changes
- requires and exceptional constraints.when share optional nonempty AND-list of {target, op, compare_to} or null. target.locator required even for self; same-page URL omitted, other page URL explicit. property and read are mutually exclusive; neither means observe exists. Unknown observation is not absence. Preserve op and literal value scope from V05.3. No recursive conditions, dynamic right references, or arbitrary rebinding.
- when only for a remaining change to an input rule after locator and requires have been minimized. If not applicable, that rule is skipped, not all input restrictions. Omitted when = unconditional; null = unresolved. Unknown must not be silently treated as false. For K-C03 conditional address, test-only fixture demonstrates expression; actual paired branch/locator/server enforcement not yet verified, so no new runtime condition promoted.
- Remove constraints.at and per-constraint evidence from runtime schema according to proposed input structure. Existing candidates contain zero at and zero when. Observation timing stays in original audit/outcomes. If action-specific admissibility is later demonstrated, review narrowly. Other evidence fields unchanged.
- input.lesson replaced by lesson_field_mapping: nonempty unique array of actual lesson paths or null, optional. No transform string in runtime reference. Preserve former transform and evidence in removed-metadata.json linked by old commit and item pointer, and keep previous research/crosswalk/guards. AI transformation remains responsible for correct value/unit/meaning; path validity or input range validation does not guarantee semantic correctness. No change to AI transformation code.
- All 12 constraint kinds and their value schemas preserved pending separate review; other predicates (outcomes.when, checks.test), checks/writes/read/flow unchanged except requires. No new inferred constraints.

## Verification
Source commit 594948c43b9ed9f485a0793844d9cc8f1c4de4e3; 6 candidate files, 48 URLs, 33 items, 28 inputs, 6 conditions, 21 constraints, 13 mappings, 7 old transform strings preserved. Full candidate inverse including separated metadata equals source. Local 172/172 focused tests; Git-side schema/candidate/metadata blob matching. All 16 distinct mapping paths resolve against pinned lesson schema 163df77b56aed6d7cb5c7fabcfba5c68dd8bdb1e. HiphopLE unchanged, reused from V05.1. No live browser or PostgreSQL, full mapping remains incomplete. Do not claim full previous regression or production readiness.

## Next review
Review each constraint kind/value: required vs absent; length vs count; range/step/unit; choices value/label/completeness and dynamic source; format/characters/prefix/forbidden terms; file_formats/file_size/dimensions. Then read (property redundancy, within, multiple, parse), action params, outcomes.when/checks/writes and evidence/certainty. Review before changing. Avoid arbitrary defaults.
