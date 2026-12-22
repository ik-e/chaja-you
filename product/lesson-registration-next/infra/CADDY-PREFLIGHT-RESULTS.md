# TASK-075 — Caddy Origin PoC preflight results

Checked at: 2026-12-22 04:57–05:00 UTC  
Branch: `r01/implementation-20261221`  
Starting HEAD: `875e638a` (handoff and deployment design)

## Summary

No AWS resources were created or changed. The handoff's exact first gate is public CA issuance for the EC2 default public DNS name. Current evidence indicates that Let's Encrypt rejects generic `*.compute.amazonaws.com` identifiers by policy. Without a publicly trusted origin certificate whose SAN matches the EC2 origin hostname, CloudFront HTTPS-only custom-origin validation cannot pass. Caddy also has ZeroSSL fallback, but no live CA request was made; whether that issuer accepts the AWS-owned hostname remains unverified. Therefore this preflight does not claim an end-to-end TLS or WSS result.

The user-provided comparison repository does show a working owner-domain-free **alternative hostname** pattern: its current QA/deployment docs use an IP-derived `sslip.io` name and record Caddy running at the front. A TLS-only handshake to the public hostname documented there succeeded with TLS 1.3 and a publicly trusted Let's Encrypt certificate whose SAN exactly matched that `sslip.io` name; the matching DNS A lookup returned the encoded public IP. This proves public CA issuance for the `sslip.io` name in the observed environment, not issuance for an AWS `compute.amazonaws.com` name. It also does not prove CloudFront-to-origin TLS/WSS because the comparison deployment documents direct browser-to-Caddy access and contains no CloudFront origin setup or Caddy ACME config/log. An `sslip.io`-based CloudFront origin is therefore a plausible variant, but it changes the hostname and DNS dependency in this handoff and has not been tested.

The account/Seoul read-only inventory found no EC2 instances, VPCs, public IP allocations, or CloudFront distributions. No API, database, or operating resource was changed. `gcloud` and local Caddy are not installed; no package or binary was installed for this preflight.

## Verification results

| ID | Status | Evidence and limits |
|---|---|---|
| V01 | PARTIAL | AWS documents that EC2 public IPv4 DNS names use the `compute.amazonaws.com` namespace. Let's Encrypt community staff state generic EC2 names are not issuable, and Plesk's current support note identifies `*.amazonaws.com` as a forbidden domain. This is strong evidence the staging request will be rejected before HTTP-01/TLS-ALPN-01 validation, but Caddy was not run against a live CA and no production issuance was attempted. |
| V02 | NOT_RUN | Handoff stop condition: do not create CloudFront unless V01 passes. |
| V03 | NOT_RUN | No CloudFront distribution or mock origin was created. |
| V04 | NOT_RUN | No viewer endpoint exists to test WSS. |
| V05 | NOT_RUN | No origin secret or security group was created. |
| V06 | NOT_RUN | No ACME certificate or persistent Caddy storage exists. |
| V07 | NOT_RUN | No EC2 instance was launched; address and reboot behavior were not measured. |
| V08 | NOT_RUN | No isolated fault-injection environment was created. |
| V09 | PARTIAL | AWS Price List API and public AWS pricing pages support the estimate below. Actual billing, account-level remaining free usage, and the education credit balance were not queried. |
| V10 | NOT_RUN | No temporary resources were created, so teardown did not run. A read-only post-inventory showed no EC2, VPC, public IP allocation, or CloudFront distribution in scope. |

## Commands and observations

All AWS commands below were read-only and used profile `iam-review`:

```powershell
aws sts get-caller-identity --profile iam-review --output json
aws ec2 describe-instances --profile iam-review --region ap-northeast-2 --query 'Reservations[].Instances[].[InstanceId,State.Name,InstanceType,LaunchTime,PublicDnsName,PublicIpAddress]' --output json
aws ec2 describe-vpcs --profile iam-review --region ap-northeast-2 --query 'Vpcs[].[VpcId,IsDefault,State,CidrBlock]' --output json
aws ec2 describe-addresses --profile iam-review --region ap-northeast-2 --query 'Addresses[].[AllocationId,AssociationId,PublicIp,InstanceId]' --output json
aws cloudfront list-distributions --profile iam-review --query 'DistributionList.Items[].[Id,DomainName,Status,Enabled,Origins.Quantity]' --output json
aws pricing get-products --profile iam-review --region us-east-1 --service-code AmazonEC2 --filters 'Type=TERM_MATCH,Field=location,Value=Asia Pacific (Seoul)' 'Type=TERM_MATCH,Field=instanceType,Value=t3.small' 'Type=TERM_MATCH,Field=operatingSystem,Value=Linux' 'Type=TERM_MATCH,Field=tenancy,Value=Shared' 'Type=TERM_MATCH,Field=preInstalledSw,Value=NA' 'Type=TERM_MATCH,Field=capacitystatus,Value=Used' 'Type=TERM_MATCH,Field=licenseModel,Value=No License required' --max-results 20 --output json
```

`sts get-caller-identity` succeeded. The EC2/VPC/address queries returned empty arrays and the CloudFront query returned `null`. The EC2 Price List API returned Linux shared `t3.small` at `$0.026/hour` for Asia Pacific (Seoul). VPC and security-group resources have no hourly charge in this estimate.

For the external comparison, a shallow read-only clone of the public `develop` branch was inspected at commit `8ede41b31fd8836d507f79189ca9dfccf1d17d69`. `infra/DEPLOY.md` names an IP-derived `sslip.io` HTTPS URL, and its 2026-11-26 resource measurement records a running front Caddy process. `infra/jitsi/README.md` says Caddy routes the Jitsi web service. A Python standard-library TLS handshake to the documented public hostname returned TLS 1.3, a trusted Let's Encrypt chain, exact hostname SAN, and validity from 2026-11-17 to 2027-02-15 UTC. `Resolve-DnsName -Type A` confirmed the hostname maps to the IP encoded in that public name. No HTTP request, login, API call, or write was performed. The repository does not include the live Caddy configuration or ACME issuance log, so the issuer is observed but the exact process that obtained the current certificate is not independently proven.

## Cost and proposed execution scope for approval

No charge has been incurred by this preflight. A bounded attempt would create a dedicated disposable VPC, one public subnet and route, an internet gateway, one security group, one narrowly scoped EC2 instance profile/role for Systems Manager, one `t3.small` x86 Linux instance with an encrypted 8 GiB gp3 root volume, and one Elastic IP to keep the EC2 public DNS origin stable across stop/start. No SSH ingress, NAT, ALB, RDS, S3, Route 53, WAF, or production API/DB resources are included.

First, run Caddy with the Let's Encrypt staging CA against the instance's actual default public DNS hostname. Only if V01 passes would the conditional remainder create one PAYG CloudFront distribution and run the V02–V08 mock transport/security/lifecycle checks. If V01 fails, the handoff requires stopping immediately without creating CloudFront. Any production CA certificate request would publish the hostname in Certificate Transparency logs; it would occur only after a successful staging gate. The existing product APIs and DB remain outside the target scope.

Bounded cost estimate, USD before tax:

| Item | Unit price / bound | 4-hour upper estimate |
|---|---:|---:|
| EC2 `t3.small` Linux, Seoul | `$0.026/hour` | `$0.104` |
| Encrypted gp3 root volume | 8 GiB at `$0.08/GiB-month`, prorated | `$0.0035` |
| One in-use public IPv4 / EIP | `$0.005/hour` | `$0.020` |
| CloudFront PAYG, conditional on V01 pass | up to 100 MB egress and 1,000 HTTPS requests; first 1 TB and 10 million requests/month currently free, otherwise Seoul list rates imply about `$0.0132` for the cap | `$0.0132` |
| **Estimated total upper bound** | one instance, at most 4 billed hours | **about `$0.141`; round to `$0.15`** |

The first V01-only attempt should cost about `$0.04` for at most one billed hour (including the EIP and prorated volume), plus minimal bootstrap egress. VPC/IGW/routes/SG/IAM/SSM Standard and Caddy/ACME have no separately estimated hourly charge here. This is a usage estimate, not an AWS hard spend cap: remaining account-wide CloudFront free usage, ancillary internet egress, taxes, and cleanup overrun are not known. Stop test traffic at 100 MB / 1,000 requests and stop the instance within the four-hour bound; CloudFront is never created after a V01 failure.

## Sources

- [AWS EC2 hostname types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/hostname-types.html) — public IPv4 DNS uses AWS's `compute.amazonaws.com` namespace.
- [Let's Encrypt community response on generic EC2 hostnames](https://community.letsencrypt.org/t/urnparamserror-rejectedidentifier/110334/2) — states these names are refused by policy because they can change hands.
- [Plesk support: forbidden `*.amazonaws.com` domains](https://support.plesk.com/hc/en-us/articles/12377453705367-Cannot-issue-a-Let-s-Encrypt-SSL-TLS-certificate-for-domain-Error-creating-new-authz-Policy-forbids-issuing-for-name) — current support documentation lists `*.amazonaws.com` as blocked by Let's Encrypt.
- [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https) — Caddy's default issuers are Let's Encrypt and ZeroSSL; challenge validation and failover do not establish that the AWS-owned hostname is eligible.
- [CloudFront PAYG pricing](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/) — current free allowances and South Korea data/request rates used for the bound.
- [AWS VPC pricing](https://aws.amazon.com/vpc/pricing/) — in-use public IPv4 at `$0.005/hour`.
- [AWS EBS pricing](https://aws.amazon.com/ebs/pricing/) — gp3 capacity price basis of `$0.08/GiB-month`.
- [Comparison repository deployment guide](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/infra/DEPLOY.md#L31) — documents the IP-derived `sslip.io` address; its [resource measurement](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/infra/DEPLOY.md#L353) records a front Caddy process.
- [Comparison repository Jitsi/Caddy guide](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/infra/jitsi/README.md) — documents Caddy proxying a local Jitsi service.
- [Comparison repository QA guide](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/Docs/QA/README.md) — documents HTTPS access via the `sslip.io` host.

## Decision still needed

The documented CA restriction makes the exact AWS default-hostname route unlikely, while the comparison shows a plausible alternative using `sslip.io` without a user-owned domain. There is not enough evidence to claim either the exact route or a CloudFront/WSS variant PASS. No AWS creation has occurred. The proposed maximum execution scope and estimate are above for review; actual AWS creation requires the user's explicit confirmation of this scope and cost first. Choosing the `sslip.io` variant also requires acknowledging its third-party DNS dependency and changing the tested origin hostname from the one stated in V01.
