# V05.8 — semantic information declarations

2026-12-15. Review branch only. Source ddce040daae3aa153449be02448c753ef7df20f6.

## Decision
- locator retains exactly one of fixed/pattern and optional information[] (nonempty array of {name, locator?}). Name is a nonblank trimmed semantic label, not a fixed enum or DOM property name. Optional locator identifies a descendant within the parent item; absent means read the parent itself. No extraction method, fixed output type, parse, or separate read field. Actual relative-locator scoping and semantic observation still require an execution contract; syntax and name resolution do not prove live observations.
- Each item must have unique information names (semantic validation, including same name with different relative locator). References identify page_url? + locator + exact information name. Omitted information means existence in comparison and operand references, consistently; choice source must name an information entry. Dynamic choices still require a verified list of actual option records satisfying the existing label/value contract. No inferred values, first-match behavior, or conversion of unknown to false/zero/null.
- Existing five declarations renamed to Korean semantic names and eight references migrated together. No new inferred fields or locators. V05.7 enum removed; earlier evidence preserved. Keep all existing input types, constraints, action keys, outcome branching/checks/writes and certainty unchanged except information references and optional existence reference. Original changed item snapshots in migration-review.json; unaffected candidate files reused. This is not approval for external write execution.

## Validation
Actual local Python jsonschema 4.26.0 Draft202012Validator and focused name-resolution/inverse/shape tests: 121/121. Exact original seven blob hashes matched GitHub. All six candidates valid and invert exactly; 48 URLs, 33 items, 28 inputs, 20 constraints, 8 action definitions unchanged. Five declared names and eight references changed. Test fixture coverage includes parent/relative child, duplicate names, unknown references, dynamic choices, same/cross-page, constraint conditions and requery. Live DOM extraction, returned-value semantics, relative child containment, PostgreSQL and full prior regression not tested. Git blob match required before branch update.

## Next discussion
Action vs runtime navigation; check/uncheck vs click; keyboard action parameters; native dialog vs HTML popup; then outcomes.when, checks, writes/certainty. No further schema changes in this version.
