# V05 six-platform reference review (2026-12-15)

Status: review candidate, not execution approval. Taling is excluded pending further observations.
Physical DB table count and columns unchanged. The previous agreed array / page_url string / locator / input.constraints / read / action / outcomes.checks / writes structure is preserved.

Cross-platform refinements to verify:
- `choices.value_kind`: observed display label is not automatically a DOM/wire value (Prompie options and Mule categories).
- `prefix`: reported Mule 0504 phone-number restriction; do not turn it into a global character ban or infer server enforcement.
- `dialog=...`, `accept`, `dismiss`, `dialog_message`: native browser recovery confirmation in HiphopLE is not an HTML element. Only use once the actual page URL and dialog type are confirmed.
- `writes[].certainty`, effect-specific evidence: Mule deletion has reported post removal and unconfirmed point deduction. Known and uncertain effects must coexist without asserting all effects occurred.
- Hidden editor backing fields, shared group names, raw upload configuration without actual size scope, and unknown page URLs remain unresolved. Never create a fake DOM locator.
- URL variable spelling normalized from {글번호} to {postId}; preserve original source spelling in the audit. No extra page ID or screen bind.
- Evidence and observation layer remain in the pinned source/audit. Empty candidate items indicate no promotable candidate, not absence of UI. Candidate JSON must not be imported as supported production reference.

SQL: added structural check candidate and smoke test only. No PostgreSQL binary available in current environment; package registry DNS fails. Existing schema.sql/check and data untouched. Full JSON Schema and referential checks remain writer responsibilities. No live platform interaction or payment.
