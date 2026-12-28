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
`SecureString` matching `load_runtime_config.py`'s fixed schema.
Keep Google OAuth client configuration, database DSN, session secret, worker
token, and the origin header in their intended secret stores. Never put values
in GitHub variables, command lines, CloudFormation logs, or committed files.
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
host takes a cross-process release lock, records a non-secret journal, starts
the candidate, checks both container health checks, and restores the previous
image pair if candidate readiness fails. If the journal says an effect or
rollback is unresolved, inspect and reconcile the host before retrying.

## Known validation limits

- The Browser Worker is isolated on an internal-only Docker network. External
  platform pages cannot be reached until the V07 controlled egress proxy and
  its host/IP validation are implemented and verified. Do not attach a direct
  internet network as a shortcut.
- API and worker container health plus CloudFront/API routing can be checked
  locally. Google SSO, HTTPS certificate issuance, AWS-managed DB connectivity,
  profile persistence on EC2, and real external platform pages require a
  provisioned dev stack and authorized live test accounts.
- The host release lock and rollback are implemented. A request-level drain
  contract for long-running browser work is not yet proven; external writes
  stay disabled by the runtime config, and a live task interruption test is
  still required before treating deploys as interruption-safe.
- No deployment runs from pull requests. The workflow has not been run against
  AWS. Do not execute a change set until the new-resource list, account scope,
  and complete recurring/usage-based cost estimate are reported and approved.
