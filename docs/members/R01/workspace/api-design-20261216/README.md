# TASK-071 selected API baseline — 2026-12-20

Logical design baseline; implementation and DB V11 freeze not asserted.

## Current contracts (precedence)
- [Approved session and listing monitoring policy](SESSION-MONITORING-POLICY-20261220.md) supersedes previous session disposal and listing exclusion; 17 public APIs, 7 system flows, detailed persistence/consent contracts pending.
- [Sequence closure and 22-flow routing](SEQUENCE-CONTRACT-CLOSURE-20261220.md), [system sequences](SYSTEM-SEQUENCES-20261220.md), [internal resolutions](INTERNAL-CONTRACT-RESOLUTION-V01.md), [Operations V03](OPERATIONS-SEQUENCE-CONTRACT-V03.md). These resolve internal handoffs; public wire contract remains OpenAPI and detailed API below. Operations V03 supersedes legacy V02 action/payload mappings.
- [OpenAPI 17.3](openapi-v17.json), [detailed API](SERVICE-API-DETAILED-CONTRACT-20261220.md), [sequences](SERVICE-API-SEQUENCES-20261220.md), [sequence data](SERVICE-API-SEQUENCE-DATA-20261220.md).
- [Auth](AUTH-DETAILED-CONTRACT-20261220.md), [external work](EXTERNAL-WORK-COMMON-CONTRACT-20261220.md).
- [Runtime V03](IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json), [remote browser transport](REMOTE-BROWSER-TRANSPORT-V01.md). Server remote browser, no local runner; no external credential extraction or separate storage.
- [Module interfaces](MODULE-INTERFACES-V04.json), [AI contracts](AI-RUNTIME-CONTRACTS-V01.json), [AI guardrails](AI-RUNTIME-GUARDRAILS-V01.json), [operations data](OPERATIONS-DATA-CONTRACT-V02.json), [action registry](OPERATIONS-ACTION-REGISTRY-V01.json), [payload projections](OPERATIONS-PAYLOAD-PROJECTIONS-V01.json), [observability](OBSERVABILITY-V01.md).

The last group is inherited supporting design, not an override of current API/sequence/auth/transport contracts. Old Q identifiers, V16 request mappings and local runner/transport references are historical; implementation must map to the 17 current API operations and fail closed on unresolved conflicts. All 22 flow IDs are mapped to integrated contracts and Operations policy. Legacy Q identifiers and response shapes are not implementation authority. Nine synthetic W04 cases matched expected outcomes using a partial schema checker and target matching; full schema validation, actual DB/runtime tests, platform reverse mappings, evidence allowlists and per-message verification remain implementation/release gates. Stable platform anchor physical enforcement and ownership fencing are not proven. Review before merge; no production enablement. Reference and daily linked listing monitoring remain; platform-specific permitted session maintenance added. Prior 22-flow verification predates this policy change.

Historical source and alternatives: [design branch](https://github.com/ik-e/chaja-you/tree/e5e32b7d303776233e4045509918afe92c38cd7f/docs/members/R01/workspace/api-design-20261216). DB V11 candidate remains not frozen; do not change global DB pointer through this integration. No production enablement implied.
