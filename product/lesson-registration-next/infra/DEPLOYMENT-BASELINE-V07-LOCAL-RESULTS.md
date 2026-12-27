# TASK-075 / V07 local completion results

Checked: 2026-12-22 UTC (offline release-control extension)
Branch: `r01/implementation-20261221`
Implementation baseline before this extension: `c3a6e491` (Caddy runtime checks)
Hosted CI: [lesson-product-next-check #51012573169](https://github.com/ik-e/chaja-you/actions/runs/51012573169) — PASS on commit `dde2040378bc6f701c648fa5864391128b0f76e7`. This includes the latest IAM/alarm assertions, 21 infra tests, backend, frontend, Compose and DDL checks. Earlier Caddy runtime baseline: [#50998754600](https://github.com/ik-e/chaja-you/actions/runs/50998754600) — PASS.

## Completed in this pass

- Repaired the workflow's stale `NextBootstrap.template.json` assertion. The current CDK entry point synthesizes `Cell01Data.template.json`.
- Added offline CI checks for bootstrap with no CORS, a configured exact HTTPS CORS origin, OIDC provider create/import, and invalid origin/mode/provider-ARN inputs.
- Tightened imported GitHub OIDC provider ARN validation to an exact supported partition, 12-digit account, and GitHub token issuer path. Reject a provider ARN unless explicit import mode is selected.
- Integrated the current owner modules through CDK synthesis and the product CI environment. No R03/R04/R05 owned code was changed.
- Added a local-only Caddy edge to Compose, loopback bound, running as a non-root user with all capabilities dropped. CI checks production Caddyfile syntax, missing/wrong origin secret rejection, authenticated API proxying, and static frontend proxying.
- Added candidate EC2 systemd units and a secret loader that retrieves one named SSM SecureString without putting the value in argv/stdout/stderr, validates the value, and atomically writes a restricted runtime env file. These are offline artifacts only; no host or IAM permission was provisioned.
- Added optional CloudFront/S3/OAC ingress synthesis with the V07 default static behavior and 14 dynamic no-cache routes. The origin requires HTTPS/TLS 1.2 and a replacement secret header; the value is a `NoEcho` synth parameter, not a deployed/rotated credential.
- Added optional parameterised EC2 runtime synthesis with CloudFront prefix-list ingress on 443, ACME HTTP on 80, EIP-derived sslip.io host, IMDSv2 required, encrypted root disk, digest-pinned Caddy image parameter, repository-scoped ECR pull, and SSM parameter-name-scoped host retrieval. The host unit runs a bounded non-root Caddy container and supplies the secret through a protected env-file path.
- Replaced the broad host SSM managed policy with intended Run Command agent update/control-channel actions, exact named-document reads, and exact secret parameter read. Split app-deploy `SendCommand` document and tagged-instance grants so the `Cell=cell-01` condition applies only to the instance ARN. Added a two-period EC2 status alarm with an externally supplied SNS topic ARN.
- Wrote `DEPLOYMENT-CANDIDATE.md` and `DEPLOYMENT-COST-WORKSHEET.md` to record remaining policy, integration and cost gates. The latest local change replaces the broad SSM managed policy and adds a single external-topic host alarm. API/Viewer images and the fixed SSM deploy document/CD do not exist yet.
- Added an offline host release state machine with a strict cell/repository/digest manifest, cross-process lease, atomic non-secret journal, drain fence, readiness check, known-failure rollback, and fail-closed handling of unknown effects. Its fake-runtime tests exercise the V07 sequence and failure paths; it does not call Docker, SSM, AWS, or product readiness APIs.

## Verification

| Check | Result | Evidence |
|---|---|---|
| Infra offline unit tests | PASS, 12 tests | `infra/test_cell_data.py`, `infra/test_release_identity.py`; includes bootstrap CORS, exact origin, private RDS/S3 properties, OIDC boundary and malformed ARN cases. |
| New ingress/runtime/identity unit tests | PASS, 21 tests | Local `uv run --locked python -m unittest -v test_cell_data test_cell_ingress test_cell_runtime test_release_identity`; tests route/cache/OAC, IMDSv2, encrypted root disk, exact parameter/repository permissions, SSM Run Command agent actions, split deploy grants and two-period CloudWatch host alarm. Hosted run #51012573169 passed this revision. |
| Optional ingress/runtime CDK synth | PASS | `SYNTH_RUNTIME=1 uv run --locked python app.py`; hosted run #51012573169 synthesized ingress/runtime, checked the distribution route count, narrowed host/deployer IAM, alarm and runtime template boundaries. No AWS calls or resource changes. |
| CDK synthesis matrix | PASS | `Cell01Data` bootstrap omitted CORS; configured template contained only the exact HTTPS origin and POST; OIDC create produced one provider/role; import produced a role and no provider; missing/malformed mode/ARN and HTTP origin failed. |
| Backend regression | PASS, 648 passed / 1 skipped | CI run above. Local Windows run produced the same counts; one Starlette/httpx deprecation warning. |
| Frontend static checks | PASS | `node --check src/main.js`, stylesheet and script entry checks in CI. |
| DDL consistency | PASS | `database/schema/001-baseline.sql` matches `docs/design/api/db-v12-schema-corrected.sql`. |
| Compose configuration isolation | PASS | Compose config parsed and service build/bind paths remained inside `product/lesson-registration-next`. |
| Container and schema integration | PASS | Ubuntu hosted run #51007007596 built and started Compose services, checked API/static/Prometheus/Grafana health, and confirmed 33 columns across 4 baseline tables; cleanup passed. |
| Caddy / origin secret offline checks | PASS (offline only) | 5 local unit tests passed. Hosted CI #50998754600 built the restricted 8080 image, validated production Caddy syntax, denied missing/wrong origin secret with 403, proxied valid API and frontend requests, and completed Compose/schema checks. The earlier runs found and fixed the upstream image file-capability conflict and an ineffective negative matcher. |
| Release control state machine | PASS, 10 tests (offline fake runtime) | `infra/runtime/test_release_control.py`; exact digest/cell/repository validation, duplicate JSON key and release-ID reuse rejection, exclusive host lease, safe journal, success/idempotence, unresolved drain, rollback and unknown activation. No real adapter or SSM document was exercised. |
| Compose config / whitespace | PASS | Local `docker compose config --format json` with disposable placeholders and `git diff --check`. Container boot cannot run locally without a Docker daemon. |
| Previous Caddy/CloudFront PoC | Reused | See `CADDY-PREFLIGHT-RESULTS.md`; this work did not repeat ACME, AWS, or WSS feasibility tests. |

The local Windows Docker client has no running Docker daemon, so container boot was verified on the hosted Linux CI runner instead. The local Compose configuration check passed.

## Not completed / activation gates

- No public candidate URL is deployed. The composed CI endpoint is local to an ephemeral runner; it does not prove Google login → app session → attachment save/read → Viewer reconnect → mock registration result across a public URL.
- The current frontend entry point still renders `Environment bootstrap only`. TASK-077 (R04) and TASK-078 (R05) are still marked `할 일` in the current branch task records; TASK-076 (R03) is in progress. The backend suite passing does not imply the R04/R05 modules or this end-to-end flow are integrated.
- No cross-account Viewer test against a deployed candidate, expiry/replay check through the live viewer, or durable mock write-counter reconciliation was run in this pass. Existing unit coverage remains its own evidence and is not promoted to public-flow evidence.
- No production runtime/CDK deployment, ECR image publication/digest, host secret retrieval, least-privilege IAM simulation against synthesized deploy stacks, EC2 boot/replacement, independent alert delivery, renewal, restore/rollback, or load/cost test was executed.
- Hosted CI #51012573169 covers the latest offline implementation. No approved AWS sandbox or CloudFormation change set has run. EC2 boot package assumptions, actual managed prefix list selection, ACME issuance/renewal, and digest/repository parameter consistency remain unverified.
- The runtime policy removes the broad SSM managed policy and limits document reads to the named fixed document and secret reads to the parameter path. `ecr:GetAuthorizationToken` still uses wildcard Resource by AWS API design; repository image reads are scoped to the supplied ARN. The offline release state machine now tests the generic release/rollback contract, but a product adapter, readiness/drain contract, and fixed deployment document are still absent.
- The new runtime role/alert template has not been checked in an AWS IAM simulator or live Run Command flow. The SNS topic subscription and delivery receipt, Caddy boot, SSM retrieval, certificate issuance/renewal, CloudFront-to-origin TLS/WSS, and header rotation remain unverified on EC2. Caddy forwards `/ready` to the backend; it does not claim readiness until the backend owner supplies that contract.
- The V07 handoff explicitly gates paid AWS provisioning on a separately approved scope and cost. The prior Caddy PoC authorization covered a short-lived test and does not cover the V07 Cell. The V07 `$59.86/month` compute/RDS/IP subtotal is not a complete bill estimate; storage, CloudFront, S3/ECR, monitoring, model use, tax, and account budget remain open.
- Real external platform writes, retained activation, and unattended operation remain outside this work.

## Verdict

The **offline R01 bootstrap, local Caddy boundary, ingress/runtime candidate, narrowed IAM, host alarm, and fake-runtime release state machine** pass their local checks; the current revision still requires hosted CI. AWS sandbox integration is unrun. TASK-075 remains in progress. Product activation is **not ready** because the Docker/systemd adapter and fixed deploy document are absent, product drain/readiness behavior is not connected, and public candidate validation, alert receipt, complete budget and approved paid AWS provisioning remain open.
