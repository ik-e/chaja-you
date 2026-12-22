# TASK-075 / V07 local completion results

Checked: 2026-12-22 UTC (offline runtime/ingress extension)
Branch: `r01/implementation-20261221`
Implementation baseline before this extension: `c3a6e491` (Caddy runtime checks)
Hosted CI: [lesson-product-next-check #51007007596](https://github.com/ik-e/chaja-you/actions/runs/51007007596) — PASS on commit `82813db6ad1864d83ea8eb9087644dc949756f50`. Earlier Caddy runtime baseline: [#50998754600](https://github.com/ik-e/chaja-you/actions/runs/50998754600) — PASS.

## Completed in this pass

- Repaired the workflow's stale `NextBootstrap.template.json` assertion. The current CDK entry point synthesizes `Cell01Data.template.json`.
- Added offline CI checks for bootstrap with no CORS, a configured exact HTTPS CORS origin, OIDC provider create/import, and invalid origin/mode/provider-ARN inputs.
- Tightened imported GitHub OIDC provider ARN validation to an exact supported partition, 12-digit account, and GitHub token issuer path. Reject a provider ARN unless explicit import mode is selected.
- Integrated the current owner modules through CDK synthesis and the product CI environment. No R03/R04/R05 owned code was changed.
- Added a local-only Caddy edge to Compose, loopback bound, running as a non-root user with all capabilities dropped. CI checks production Caddyfile syntax, missing/wrong origin secret rejection, authenticated API proxying, and static frontend proxying.
- Added candidate EC2 systemd units and a secret loader that retrieves one named SSM SecureString without putting the value in argv/stdout/stderr, validates the value, and atomically writes a restricted runtime env file. These are offline artifacts only; no host or IAM permission was provisioned.
- Added optional CloudFront/S3/OAC ingress synthesis with the V07 default static behavior and 14 dynamic no-cache routes. The origin requires HTTPS/TLS 1.2 and a replacement secret header; the value is a `NoEcho` synth parameter, not a deployed/rotated credential.
- Added optional parameterised EC2 runtime synthesis with CloudFront prefix-list ingress on 443, ACME HTTP on 80, EIP-derived sslip.io host, IMDSv2 required, encrypted root disk, digest-pinned Caddy image parameter, repository-scoped ECR pull, and SSM parameter-name-scoped host retrieval. The host unit runs a bounded non-root Caddy container and supplies the secret through a protected env-file path.
- Wrote `DEPLOYMENT-CANDIDATE.md` to identify remaining policy and integration gates. The runtime role still uses `AmazonSSMManagedInstanceCore`, the API/Viewer images are not installed, and no exact CF execution policy/SSM deploy document/CD exists.

## Verification

| Check | Result | Evidence |
|---|---|---|
| Infra offline unit tests | PASS, 12 tests | `infra/test_cell_data.py`, `infra/test_release_identity.py`; includes bootstrap CORS, exact origin, private RDS/S3 properties, OIDC boundary and malformed ARN cases. |
| New ingress/runtime/identity unit tests | PASS, 20 tests | Local `uv run --locked python -m unittest -v test_cell_data test_cell_ingress test_cell_runtime test_release_identity`; tests exact route/cache boundaries, OAC/private S3, IMDSv2, encrypted root disk, ingress and scoped host permissions. Hosted run #51007007596 repeated this suite. |
| Optional ingress/runtime CDK synth | PASS | `SYNTH_RUNTIME=1 uv run --locked python app.py`; hosted run #51007007596 synthesized ingress and runtime and checked distribution route count and runtime template boundaries. No AWS calls or resource changes. |
| CDK synthesis matrix | PASS | `Cell01Data` bootstrap omitted CORS; configured template contained only the exact HTTPS origin and POST; OIDC create produced one provider/role; import produced a role and no provider; missing/malformed mode/ARN and HTTP origin failed. |
| Backend regression | PASS, 648 passed / 1 skipped | CI run above. Local Windows run produced the same counts; one Starlette/httpx deprecation warning. |
| Frontend static checks | PASS | `node --check src/main.js`, stylesheet and script entry checks in CI. |
| DDL consistency | PASS | `database/schema/001-baseline.sql` matches `docs/design/api/db-v12-schema-corrected.sql`. |
| Compose configuration isolation | PASS | Compose config parsed and service build/bind paths remained inside `product/lesson-registration-next`. |
| Container and schema integration | PASS | Ubuntu hosted run #51007007596 built and started Compose services, checked API/static/Prometheus/Grafana health, and confirmed 33 columns across 4 baseline tables; cleanup passed. |
| Caddy / origin secret offline checks | PASS (offline only) | 5 local unit tests passed. Hosted CI #50998754600 built the restricted 8080 image, validated production Caddy syntax, denied missing/wrong origin secret with 403, proxied valid API and frontend requests, and completed Compose/schema checks. The earlier runs found and fixed the upstream image file-capability conflict and an ineffective negative matcher. |
| Compose config / whitespace | PASS | Local `docker compose config --format json` with disposable placeholders and `git diff --check`. Container boot cannot run locally without a Docker daemon. |
| Previous Caddy/CloudFront PoC | Reused | See `CADDY-PREFLIGHT-RESULTS.md`; this work did not repeat ACME, AWS, or WSS feasibility tests. |

The local Windows Docker client has no running Docker daemon, so container boot was verified on the hosted Linux CI runner instead. The local Compose configuration check passed.

## Not completed / activation gates

- No public candidate URL is deployed. The composed CI endpoint is local to an ephemeral runner; it does not prove Google login → app session → attachment save/read → Viewer reconnect → mock registration result across a public URL.
- The current frontend entry point still renders `Environment bootstrap only`. TASK-077 (R04) and TASK-078 (R05) are still marked `할 일` in the current branch task records; TASK-076 (R03) is in progress. The backend suite passing does not imply the R04/R05 modules or this end-to-end flow are integrated.
- No cross-account Viewer test against a deployed candidate, expiry/replay check through the live viewer, or durable mock write-counter reconciliation was run in this pass. Existing unit coverage remains its own evidence and is not promoted to public-flow evidence.
- No production runtime/CDK deployment, ECR image publication/digest, host secret retrieval, least-privilege IAM simulation against synthesized deploy stacks, EC2 boot/replacement, independent alert delivery, renewal, restore/rollback, or load/cost test was executed.
- The new `CellIngress` and `CellRuntime` synth candidates have not yet been exercised by a hosted Linux CI run, approved AWS sandbox, or CloudFormation change set. EC2 boot package assumptions, actual managed prefix list selection, ACME issuance/renewal, and digest/repository parameter consistency remain unverified.
- The runtime instance's ECR GetAuthorizationToken is necessarily wildcard-resource; actual repository image reads are scoped to the supplied ARN. The broad SSM managed policy must be replaced by the exact reviewed channel/action set before this is a least-privilege production role.
- The candidate host secret loader has no attached exact-parameter IAM policy or install/provisioning path yet. The Caddy service/systemd boot, SSM retrieval, certificate issuance/renewal, CloudFront-to-origin TLS/WSS, header rotation, and failure alerts remain unverified on EC2. Caddy forwards `/ready` to the backend; it does not claim readiness until the backend owner supplies that contract.
- The V07 handoff explicitly gates paid AWS provisioning on a separately approved scope and cost. The prior Caddy PoC authorization covered a short-lived test and does not cover the V07 Cell. The V07 `$59.86/month` compute/RDS/IP subtotal is not a complete bill estimate; storage, CloudFront, S3/ECR, monitoring, model use, tax, and account budget remain open.
- Real external platform writes, retained activation, and unattended operation remain outside this work.

## Verdict

The **offline R01 bootstrap, local Caddy boundary, ingress/runtime synthesis candidate, and product CI integration** pass on commit `82813db6ad1864d83ea8eb9087644dc949756f50`, including hosted run #51007007596. AWS sandbox integration is still unrun. TASK-075 remains in progress. Product production activation is **not ready** because exact IAM, product image integration, public candidate validation, operating cost/alert decisions, and approved paid AWS provisioning are still outstanding.
