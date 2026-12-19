# Local runner V01 logical contract closeout — 2026-12-19

Decision: adopt V01 as the TASK-071 logical adapter baseline on this branch, not a production release or repository-wide freeze.

## Necessity and sufficiency (logical scope)
| Capability | Minimal contract | Rationale |
|---|---|---|
| Resource lifecycle | open, close | acquire owned page/context and return it |
| URL transition | navigate | reference page URL and observed final URL |
| Read and result evidence | observe | DOM properties, page list, choices, bounded artifacts, transmission evidence |
| Reference CLICK/HOVER/PRESS | interact | atomic element actions |
| Reference INPUT | input | fill/select/check/upload; server decomposes complex values |
| Conditional readiness | wait | bounded condition; count lt/gte, server evaluates complex/delta conditions |
| Correlation and failure | command_id, outcome, conditional error/observation | distinguish command completion from business effect; no separate business status |
| Authority | connection scope and server approval | no external credentials or duplicate approval fields on atomic messages |

Q10/Q11/Q12/Q15: scoped observation; Q13: approved atomic commands and evidence; Q14: server records only; NF054/S02: owned resource cleanup. D8/D1/D4-D7 domain contracts remain unchanged; server adapter projects observations into evidence and verifies effects. No extra public HTTP operation or DB table justified by this logical boundary. Actual platform coverage is not established by schema alone.

## Evidence
- Exact schema blob 068572d62a71b9d8e232318809abb1f1a9b78cf1.
- CI commit 438a6d4c5c97d55373fc4d1c8382b9a38f8b6492.
- [GitHub Actions 50436318064](https://github.com/ik-e/chaja-you/actions/runs/50436318064): success; Draft 2020-12 schema check and 36/36 examples passed, including bad date after format dependency installation.
- LR01–LR17 addressed; paired-message and recovery checks are synthetic, not runtime proofs.

## Implementation gates
Physical runner selection and authenticated transport, artifact/material transfer, redaction, platform-specific permissions and actual browser CRUD, durable exclusive start and recovery, deadline/limits remain unverified. Keep authenticated external execution disabled until demonstrated. Actual Reference population is not a logical design prerequisite. DB V11 global freeze and wider TASK-071 release are separate. No main merge in this closeout.
