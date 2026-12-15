# V05.3 — simple locator/action requirements (2026-12-15)

Review branch only; no DB adoption or main merge.

## Contract
`requires[]` is an optional nonempty AND-list of exactly {l,op,r}, or null (unresolved). Omitted means no additional declared guard. A missing/invalid observation never satisfies a condition. Retain separate common item and action-specific requirements. Raw observation is not gated. Do not use guards for already sufficient locator matching/availability or for observed denial outcomes.

- l: existing locator observation, {page_url?, locator?, read | property}. Self/current page defaults. If page_url is explicitly supplied, locator is mandatory. read and property mutually exclusive. property: exists/visible/enabled/value/checked/in_viewport. Other URL observations must be fresh, verified, same account/session and correct target; the guard does not automatically navigate. Actual freshness/acquisition contract remains a runtime dependency.
- No l.params, at, generic Operand, URL-only operand, recursive boolean or quantifier. Patterns reuse already known in-scope URL/locator variables; unbound variables rejected by semantic check.
- op: eq/ne/in/gt/gte/lt/lte. r: literal JSON scalar string/number/boolean/null for eq/ne; number for ordered comparisons; nonempty unique scalar array for in. No right reference or arbitrary objects. Strict types, no coercion; malformed boolean property observation is unknown. null literal is distinct from missing.
- No change to other predicates (constraints.when, outcomes.when, checks.test), locator, inputs, outputs, writes or evidence. Different-source OR, aggregation or dynamic-to-dynamic comparison are intentionally unsupported in requires; no claim that all future requirements are expressible. Re-evaluate only on evidence of required conditions. Request scope/authorization and actual selector uniqueness are separate execution invariants.
- Source review of 22 compound rules and KM-READY-01: see coverage-review.md. KM-READY-01 is why an explicit other page reference is retained; concrete observed values/locators still incomplete. No synthetic platform locators in candidate.

## Data and checks
Source main pinned f2ed048272a0dc8ccde782dc0ff4ea63761b15e8; prior candidate commit 9e71e0b9979258a57f3f43622ad6867fd7e7ae67. All 6 existing requires (Hiphopplaya) were converted losslessly, including the original item association. No action requires existed in the candidate set. Inverse conversion equals each original complete document. Five unchanged candidates are reused from v05.1-independent-review instead of duplicating them. New hiphopplaya.candidate.json replaces that platform only.
174/174 focused tests passed locally with standard Draft202012Validator and a mock observation evaluator. Exact schema and changed candidate Git hashes match local artifacts; validation-summary.json provides expected hashes and groups. Previous V05.2 count 183 is separate, not added. Full per-test report and revalidate.py provided in local ZIP.
Still only 33 item candidates (28/155 field records); no comprehensive runtime mapping or live browser. Existing SQL structural guard does not validate deep requires, so no physical table migration and no new PostgreSQL claim. Unknown source facts remain in audit.
