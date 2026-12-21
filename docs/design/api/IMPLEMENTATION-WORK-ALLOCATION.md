# Implementation allocation — 2026-12-21

Authority: R01 approved implementation allocation after PR #144. Design: [baseline](IMPLEMENTATION-BASELINE.json). Workspace: [next](../../..//product/lesson-registration-next/README.md). Existing task ownership and outstanding obligations are preserved. No actual external execution or deployment authorization.

| Owner | Responsibility | Exclusive primary paths |
|---|---|---|
| R01 | Integration, infrastructure, monitoring, deployment preparation, system verification and documentation | infra/, monitoring/, root tests/, compose.yaml, common CI |
| R03 | API, internal services, identity policy, conversion, reference, AI, work control, outcome and operations policy | backend/app/api/, schemas/, services/, ports/, ai/, main.py, config.py, backend dependency manifests |
| R04 | Information architecture, page separation, layout, vanilla HTML/CSS/JS implementation; independent R03/R05 verification | frontend/ |
| R05 | DB, repositories, Google proof, S3, model provider adapter, remote browser/profile/viewer, external commands and observations | database/, backend/app/adapters/ |

Paths relative to product/lesson-registration-next. Backend tests split by owner without concurrent edits; R03 owns transaction policy, R05 atomic storage implementation. R02 absence is not a dependency. R01 or another independent reviewer verifies R04. Owners agree affected interfaces directly; R01 resolves common policy conflicts. Owner plans determine detailed dependencies, estimates and test cases.

## TDD and verification
Define expected behavior and relevant quality criteria before implementing each increment; write tests first where executable, implement, run and refactor. Apply relevant quality characteristics at service, feature, module and function/code levels, not a blanket matrix. Verify input/pre-state, output/post-state, side effects, boundary and failure cases against contracts. Record actual evidence and distinguish PASS, FAIL, UNKNOWN and not run. Independent verification follows existing project rules. Final integrated verification includes realistic user workload and deliberate fault injection (before acceptance/effect, after effect before response, storage/network failures), recovery, no blind replay of unknown effects, security/isolation, latency/throughput/resources and user cost/value. Detailed criteria and tooling are owner implementation decisions. No external writes or production activation without separate approval.

R04 prioritizes stability and trust, then minimizes time, actions and cognitive cost; distinguish draft/latest/applied, acceptance/completion and failed/unknown, preserve approval and security boundaries. No React/Vite requirement.

Environment readiness is complete (PR #144); dependency locks belong to implementation. Task registration and owner acknowledgment are tracked separately.
