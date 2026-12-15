# V05.2 — locator/action requirements only
2026-12-15 / R01 review branch; not main or production adoption.

## Agreed change
- Page fields are exactly `page_url: string` and `items: array`.
- Delete `page.permissions` and `page.preparation`; do not add `page.requires`. Remove the now-unused schema definition `requirement`.
- `item.requires` applies only to additional conditions common to uses of the identified item. `flow[action].requires` applies only to that action's additional conditions.
- A condition already implied by the required locator match is not repeated. An observable denial outcome is not misclassified as a prerequisite. Raw observation (including absence) remains possible; permission to execute is separate from observation.
- Both requires fields retain the same optional nonempty Predicate[] or null contract. Omitted = no separately defined condition, null = unresolved, [] invalid. Requirements are conjunctions and any unknown condition prevents execution approval. These are model rules; live interpreter not verified.
- No new page-level gate, no renaming, no other schema key or enum changes. Other evidence fields remain unchanged pending a separate decision. Removal of page fields also removes their requirement-specific name/check/evidence wrapper.
- Authentication, expert certification and other facts remain available in original research and may be represented by actual observable items, action requirements or outcomes when supported. Do not infer lack of permission merely from a missing button, and do not execute a risky write to discover access.
- Existing 6 candidate JSON documents in ../v05.1-independent-review are byte-identical and contain neither removed page field nor page.requires. Reuse by reference; do not duplicate. 48 URL candidates, 33 item candidates (28 input), 6 items with additional requirements in Hiphopplaya, no observed action requirements in this partial candidate set.
- Actual schema delta: page properties removed, unused requirement definition removed, title version change only. All other definitions preserved.

## Validation
Local Python jsonschema Draft202012Validator, semantic checks, and test-only observation evaluator: 183/183 (previous 144 + 25 delta + 14 scope). Reconstructed exact V05.1 blob 727ff903208c5d5fe651ebcb587df905280cf73d; V05.2 schema blob 9e75282e7460561ada944b17008f83eb0acbb69f. Verified all six unchanged V05.1 candidate blobs. Reject page-level permission/preparation/requires including null, [], and nonempty array. Scope tests include common false, additional false, unknown, unrelated action/read, empty/null requires, and future observation prohibited.
The SQL structural guard and smoke test are updated as review-only candidates. PostgreSQL is unavailable in the local environment; no actual PostgreSQL execution, no schema migration, no external platform interaction. Full reference mapping, dynamic forbidden terms, locator/format execution contracts, requery parameter consistency, evidence version and other previously disclosed gaps remain.
