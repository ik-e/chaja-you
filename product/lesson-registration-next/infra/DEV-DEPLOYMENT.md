# DevCell01 deployment runbook

This stack is isolated to `ap-northeast-2`, `cell-01-dev`, and the GitHub
Environments `dev-image-publish` and `dev-deployment`. The workflow only runs
on `codex/r01-dev-deployment-20261228`; the two OIDC roles have different
subjects and grants. Configure both GitHub Environments to allow that branch.
Set `IMAGE_PUBLISHER_ROLE_ARN` on `dev-image-publish`; set `DEV_DEPLOY_ROLE_ARN`,
`WEB_ASSETS_BUCKET`, `WEB_DISTRIBUTION_ID`, and `DEV_RUNTIME_INSTANCE_ID` on
`dev-deployment`. The values must come from the matching DevCell01 stack outputs.

`DevReleaseIdentity` creates one immutable, scan-on-push repository named
`chaja-you-dev`. If the account already has the GitHub OIDC provider, pass its
exact ARN with `OIDC_MODE=import`; use `OIDC_MODE=create` only when the provider
does not exist. The inspected account currently has no GitHub OIDC provider,
so its first review should use create mode and recheck provider presence before
execution. The publisher role can push only to that repository. The
deployment role can upload to the dev static bucket, invalidate its matching
distribution, and invoke the fixed `ChajaYou-DevCell01-Deploy` document only on
instances tagged `Cell=cell-01-dev`.

The first infrastructure deployment is separate from the image workflow. The
data stack allocates the single EIP and exports only its dev VPC, subnet, DB
security group, materials bucket, EIP, and alarm topic. Ingress imports the
EIP hostname; release identity imports the ingress bucket/distribution; runtime
imports the data and identity outputs. Deploy in that order. The runtime stack
needs digest URIs for Caddy, API, and Browser Worker plus private SSM names
beginning `/chaja-you/dev/` for the origin-header and API configuration
`SecureString` matching `load_runtime_config.py`'s fixed schema. The app
configuration has separate `DB_DSN` and one-shot `DB_MIGRATION_DSN`; only the
migration container receives the latter. It must use a dedicated migration
principal when available. It is never mounted into the API or Browser Worker.
Both DSNs require RDS `verify-full` TLS.
The EC2 user data waits for IMDS to report the allocated EIP before writing the
sslip.io origin hostname and starting Caddy. CloudFront uses HTTPS to that
origin; its viewer-request function maps `/login` to the static login page.
Runtime VPC/subnet/DB security group/materials bucket and ECR permissions are
CloudFormation imports from the named DevCell01 data and release-identity
stacks, so those references cannot be redirected to a production resource.
The API image contains the AWS RDS global CA bundle snapshot from
`https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem` (SHA-256
`90a6f1a7978a1b1b096dca6c57511ca48d3b8cf052f8e704baf358f34ea2f21b`). Refresh
the bundle and rebuild the digest-pinned API image when AWS rotates RDS CAs.

The first data-stack deploy uses bootstrap mode with no S3 upload CORS origin.
After the ingress stack creates its viewer hostname, update `DevCell01Data`
with `SERVICE_ORIGIN=https://<that-distribution-domain>` and review that second
change set before enabling browser uploads.
The dev SNS topic has no subscriber by default; add and confirm a dev-only
subscription separately if alerts need to reach a person.
The synthesized stacks have no CDK asset dependencies and use the
`BootstraplessSynthesizer`; CloudFormation change sets do not require a separate
CDK bootstrap stack.

## Cost estimate for approval

AWS Price List API rates checked for Seoul on 2026-12-28, using a 730-hour
month and no Free Tier or commitment discounts:

| Meter | Quantity | Monthly estimate |
| --- | ---: | ---: |
| EC2 `t3.medium` | 730 hours at $0.052/hour | $37.96 |
| RDS PostgreSQL `db.t4g.micro` Single-AZ | 730 hours at $0.025/hour | $18.25 |
| Public IPv4/EIP | 730 hours at $0.005/hour | $3.65 |
| Runtime EBS gp3 | 30 GB at $0.0912/GB-month | $2.74 |
| RDS gp3 storage | 20 GB at $0.131/GB-month | $2.62 |
| Generated RDS Secrets Manager secret | 1 secret | $0.40 |
| **Base estimate** |  | **$65.62/month** |

This excludes CloudFront viewer requests and data transfer, S3 and ECR storage,
CloudWatch alarm/metrics, Secrets Manager API calls, backups above included
allowance, CPU credit overage, and tax. Total is usage-dependent and cannot be
bounded from current evidence. The AWS free-tier eligibility of the account was
not checked. Rates are sourced from the [EC2](https://aws.amazon.com/ec2/pricing/),
[RDS for PostgreSQL](https://aws.amazon.com/rds/postgresql/pricing/),
[VPC public IPv4](https://aws.amazon.com/vpc/pricing/), [Secrets Manager](https://aws.amazon.com/secrets-manager/pricing/),
and [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) pricing pages;
region-specific EC2, RDS, and gp3 rates were queried from the AWS Price List API.

Every image release is digest-pinned. The workflow uploads same-origin static
files, requests the fixed SSM document, and waits for the command result. The
API/Worker image pair and static frontend carry the same release ID. Every
static API request sends that ID; the API rejects a mismatch with 409 before
business work starts. This keeps stale CloudFront objects and open old tabs
fail-closed while the front and API move between releases. Versioned static
assets remain under `/__releases/<release-id>/` so rollback does not require
rebuilding the old frontend.

The host takes a cross-process release lock, closes Caddy ingress, stops the
API admission process, checks durable unresolved work, applies the pinned V12
empty-database baseline and idempotent Reference seeds, starts the digest-pinned
API/Worker pair, and checks API release identity plus API, Worker and proxy
health. An unresolved job or failed check blocks the update and restores the
prior service pair. The SSM `rollback` operation restores the saved prior API,
Worker and release ID. If the journal says the result is unresolved, reconcile
the host before retrying.

### Google OAuth for the actual dev URL

After `DevCell01Ingress` exists, get its `DistributionDomainName` output and
use exactly `https://<distribution-domain>` (no path or trailing slash) as the
dev public origin. Create a separate OAuth 2.0 Web application client in the
dev Google Cloud project. Add that exact origin under **Authorized JavaScript
origins**, and add `https://<distribution-domain>/auth/google` under
**Authorized redirect URIs**. Google Identity Services redirect UX posts the
credential to `login_uri`; Google requires that login endpoint as an authorized
redirect URI. Do not add the production origin or wildcard origins. See
[GIS redirect UX](https://developers.google.com/identity/gsi/web/guides/display-google-one-tap#redirect)
and [server-side token verification](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token).

Set the public client ID as GitHub Environment variable
`DEV_GOOGLE_CLIENT_ID` in `dev-deployment`, and set the identical value in the
dev SSM `SecureString` app configuration. Set `PUBLIC_ORIGIN` in that document
to the same distribution origin. The publish/deploy workflow inserts the
client ID into both `index.html` and `login/index.html`; the value is public and
must match the audience verified by the API. Before rollout, compare the SSM
`PUBLIC_ORIGIN`, GitHub variable and Google authorized origin exactly. Google
sign-in itself still requires an approved test account and live HTTPS run.

### Required environment inputs

| Location | Required names | Handling |
| --- | --- | --- |
| CDK synthesis/deployment | `CDK_DEFAULT_ACCOUNT`, `CDK_DEFAULT_REGION`, `OIDC_MODE`; optional `OIDC_PROVIDER_ARN` only when importing an existing provider | Synthesis inputs; `OIDC_MODE=create` only after rechecking provider absence |
| `DevCell01Ingress` | `OriginHeaderSecret` | Secret value supplied through the approved secure deployment channel; never CI output |
| `DevCell01Runtime` | `CloudFrontOriginFacingPrefixListId`, `AmiId`, `CaddyImageDigestUri`, `ApiImageDigestUri`, `BrowserWorkerImageDigestUri`, `OriginSecretParameterName`, `ApiConfigParameterName` | Dev-only identifiers; image values must be immutable SHA-256 digests |
| GitHub `dev-image-publish` | `IMAGE_PUBLISHER_ROLE_ARN` | Role ARN from `DevReleaseIdentity` output |
| GitHub `dev-deployment` | `DEV_DEPLOY_ROLE_ARN`, `DEV_IMAGE_REPOSITORY_URI`, `WEB_ASSETS_BUCKET`, `WEB_DISTRIBUTION_ID`, `WEB_DISTRIBUTION_DOMAIN`, `DEV_RUNTIME_INSTANCE_ID`, `DEV_GOOGLE_CLIENT_ID` | Outputs from the matching DevCell01 stacks; client ID is public and must equal the SSM/API audience |
| SSM app `SecureString` | `DB_DSN`, `DB_MIGRATION_DSN`, `GOOGLE_CLIENT_ID`, `SESSION_SECRET`, `BROWSER_WORKER_TOKEN`, `S3_BUCKET`, `MATERIALS_BASE_URL`, `PUBLIC_ORIGIN`, `AWS_REGION`, `CONSENT_POLICY_VERSION`, `UPLOAD_GRANT_BUDGET_BYTES`, `BROWSER_EGRESS_ALLOWED_HOSTS` | Fixed JSON schema; the two DSNs use TLS `verify-full`; `DB_MIGRATION_DSN` is mounted only in the one-shot migration service |
| SSM origin `SecureString` | `ORIGIN_SECRET` | Random high-entropy value; exact host/distribution pair only |

For first data-stack creation, `SERVICE_ORIGIN` is omitted. After the CloudFront
domain exists, synthesize the data stack with `SERVICE_ORIGIN=https://<domain>`
and review its distinct second change set before allowing browser upload CORS.
`BROWSER_EGRESS_ALLOWED_HOSTS` is a JSON array of exact lowercase hostnames;
it has no wildcard or suffix matching.

### Database baseline and reruns

The API image carries the exact `docs/design/api/db-v12-schema-corrected.sql`
bytes, pinned by SHA-256. The migration runner takes a PostgreSQL advisory
lock, applies that baseline only to a database with no `chajayou` schema, and
records version 12 plus the SQL digest in `chajayou.schema_migrations` in the
same transaction. A repeat with the same recorded digest returns
`already-current`; an untracked schema, unexpected version or digest mismatch
fails closed. It does not attempt to adopt or rewrite existing tables. The
runner creates or reconciles the distinct API login using `DB_DSN`, sets it
`NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT`, and grants only schema usage,
needed table SELECT/INSERT/UPDATE, and identity sequence usage; the API role
gets no DELETE or DDL permission. Existing elevated or role-inherited API
identities are rejected. The API container never receives `DB_MIGRATION_DSN`.
The bundled migration role must be able to create schema objects and the API
role; use a dedicated migration principal instead of the RDS master when that
role can safely own the new schema.
The
bundled six-platform Reference seed uses the existing append-only seed service:
first run inserts missing generations and later runs return `unchanged`; it
does not overwrite a stored generation or enable platform support. A higher
stored Reference generation is kept. The API does not start until migration
and seed commands succeed.

### Browser egress boundary

The Browser Worker remains on the Docker `browser-rpc` network marked
`internal: true`; that network has no direct route to the internet. It can
reach the API controller and `egress-proxy` only. The proxy is the sole service
also attached to the outbound Docker network. It accepts HTTPS CONNECT on port
443 only, requires an exact configured hostname, resolves once per connection,
rejects the whole answer set if any address is non-public, and connects to the
validated numeric address. It does not decrypt TLS. Redirects require another
CONNECT and are checked again; non-allowlisted hosts, private/link-local/IMDS
targets, cleartext HTTP, arbitrary ports and direct Worker egress stay blocked.
The allowlist is a dev SSM app-config field and must be the exact host set
needed by the selected Reference/login flow. External writes remain disabled.

## Known validation limits

- The proxy's policy and socket path have offline synthetic tests. Runtime
  network namespace/firewall behavior, public platform login pages and redirect
  chains still need Linux container and authorized-account validation; the
  Worker must not receive a direct internet network as a shortcut.
- API and worker container health plus CloudFront/API routing can be checked
  locally. Google SSO, HTTPS certificate issuance, AWS-managed DB connectivity,
  profile persistence on EC2, and real external platform pages require a
  provisioned dev stack and authorized live test accounts.
- API/Worker/frontend release matching, durable-work blocking and previous-pair
  rollback have synthetic Linux host-adapter tests in WSL2, including a failed
  candidate restoring the prior image pair and release ID. EC2/SSM/CDN rollback
  and concurrent live deployment behavior still require a provisioned dev cell.
- The V12 migration and Reference seed are offline/testable against a disposable
  PostgreSQL database. No new RDS has been provisioned or initialized.
- No deployment runs from pull requests. The workflow has not been run against
  AWS. Do not execute a change set until the new-resource list, account scope,
  and complete recurring/usage-based cost estimate are reported and approved.
