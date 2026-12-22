# TASK-075 — Caddy Origin PoC results

Checked: 2026-12-22 05:08–05:34 UTC
Branch: `r01/implementation-20261221`  
Starting HEAD: `f6008de774f455e3029932abcf3ef88f10b25ca0`

## Summary and verdict

The requested **sslip.io variant** passed the positive end-to-end path: Caddy obtained a publicly trusted Let's Encrypt production certificate for the EIP-derived `3-36-182-200.sslip.io` name; CloudFront connected to that origin using HTTPS only; GET/POST and WSS echo traffic passed through CloudFront; origin ingress was restricted to the CloudFront origin-facing managed prefix list and Caddy required a distribution-specific secret header. The production certificate SAN matched the origin hostname. Its validity was observed as 2026-12-22 through 2027-03-22 UTC.

This establishes technical feasibility for this temporary sslip.io hostname and this test setup. It does not establish the original EC2 `compute.amazonaws.com` hostname path, ownership/control of the shared sslip.io DNS namespace, production identity/grant checks, automated certificate renewal over time, or a production-ready threat model. sslip.io is a third-party DNS dependency. The publicly trusted certificate makes the hostname discoverable through Certificate Transparency.

The distribution was disabled and deleted, then the instance, EIP, IAM role/profile, and isolated VPC resources were removed. Final read-only inventory found no live PoC resources. Actual billing data was not queried, so cost incurred remains unknown; the test stayed well below the request/transfer limits.

## Results

| ID | Status | Evidence and limits |
|---|---|---|
| V01 | PASS (sslip.io variant) | Caddy 2.10.2 with Let's Encrypt staging first; Caddy logs recorded successful HTTP-01 validation and staging certificate issuance. After clearing only the staging certificate cache, Caddy obtained one production certificate. `openssl s_client` on the instance showed issuer Let's Encrypt, subject/SAN `3-36-182-200.sslip.io`, and validity 2026-12-22–2027-03-22 UTC. No second production request was made. The EC2 default DNS name was deliberately not used. |
| V02 | PARTIAL | CloudFront status became `Deployed`; origin policy was `https-only`, TLS minimum 1.2, and `/healthz` returned 200 through CloudFront with `Via`/`X-Cache` response headers. This proves the normal origin TLS/SNI path. A deliberately wrong origin certificate/hostname was not injected, so negative certificate rejection is untested. |
| V03 | PASS | Managed `CachingDisabled` and `AllViewerExceptHostHeader` policies were attached. GET and POST succeeded. Mock response showed query `x=one`, POST body `payload-check`, Cookie, Authorization, and Origin were forwarded; `Set-Cookie` returned. Request counts and payloads were small (single-digit HTTP requests and two WSS sessions; far below 1,000 and 100 MB). |
| V04 | PASS | A standard-library TLS/WebSocket client verified two `HTTP/1.1 101 Switching Protocols` handshakes, exact bidirectional echo payloads, close, and reconnect through the CloudFront hostname. No actual viewer grant was involved. |
| V05 | PARTIAL | Security group ingress was only TCP/443 from managed CloudFront prefix list `pl-22a6434b`, plus TCP/80 public for ACME HTTP-01. Direct internet HTTPS to origin timed out. Local origin requests with missing/wrong secret returned 403; the configured secret returned 200. A second distribution was not created to test cross-distribution isolation. Port 80 is necessary for HTTP-01; Caddy's automatic HTTP-to-HTTPS redirect behavior remains on for non-challenge paths, but the application is served only through TLS and the CloudFront-prefix-restricted 443 path. The temporary secret was passed in SSM Run Command parameters; a read-only `list-commands` check confirmed a secret-bearing command record remains in SSM history. The distribution and instance are deleted, so the value no longer grants access. SSM history retention and CloudTrail payload visibility were not verified. |
| V06 | PARTIAL | Staging-to-production issuance and Caddy certificate persistence across EC2 stop/start were observed. Caddy reloaded its configured certificate without a manual cert install. A later staging reissue/renewal and renewal without process reload were not run; real expiry-driven automatic renewal is unverified. |
| V07 | PARTIAL | EC2 stop/start preserved EIP `3.36.182.200`; Caddy and CloudFront origin service returned after restart (about 52 seconds to instance running, followed by SSM/app recovery). Certificate storage persisted. The mock backend was launched manually and did not auto-start after reboot; application-level boot supervision is outside the PoC. |
| V08 | PASS (backend fault only) | Stopping the mock backend produced CloudFront HTTP 502; restarting it restored HTTP 200. No HTTP downgrade occurred in the configured CloudFront HTTPS-only origin. Wrong-certificate fault injection and secret-in-log scanning were not performed. |
| V09 | PARTIAL | No NAT, ALB, Route 53, WAF, S3, or RDS was used. Instance type was `t3.small`, encrypted 8 GiB gp3, one EIP. Runtime was roughly 20 minutes. Estimated direct compute + EIP + prorated volume is well under $0.02 before small egress; CloudFront traffic was single digit requests plus two small WS messages. The earlier conservative maximum remains about $0.15 for 4 hours/100 MB/1,000 requests, but account-level free allowance and actual bill were not read. |
| V10 | PASS | Distribution deletion completed. EC2 instance is `terminated`; tagged VPC/subnet/IGW/routes/security group, EIP allocation, and EBS volume queries returned empty; temporary IAM role/profile is absent; SSM instance information is absent. A final independent read-only query found no matching CloudFront distribution. |

## Reproduction outline (secrets omitted)

- Profile: `iam-review`; region: `ap-northeast-2`; AMI: Amazon Linux 2023 x86_64; instance: `t3.small`; encrypted 8 GiB gp3.
- Caddy binary: v2.10.2; Caddy ran as a root systemd service with admin endpoint on loopback only.
- First-stage Caddy global option used Let's Encrypt staging directory `https://acme-staging-v02.api.letsencrypt.org/directory`; public port 80 served HTTP-01. After staging success, staging certificate storage was removed and Caddy was restarted without staging override.
- CloudFront used `https-only` custom origin, origin TLS 1.2, viewer HTTPS redirect, managed cache policy `4135ea2d-6df8-44a3-9df3-4b5a84be39ad` (`Managed-CachingDisabled`), and managed origin request policy `b689b0a8-53d0-40ab-baf2-68738e2966ac` (`Managed-AllViewerExceptHostHeader`).
- Validation commands included `aws cloudfront get-distribution`, `curl.exe https://<distribution>/healthz`, `curl.exe -X POST ... /echo?x=one`, a Python standard-library WSS client, local `openssl s_client -connect 127.0.0.1:443 -servername <origin>`, and `aws ssm send-command` to inspect ACME/systemd state and test missing/wrong/correct origin headers. Secret values and credential material are intentionally omitted.
- Teardown disabled and deleted the distribution; terminated EC2; released EIP; removed instance profile/role; deleted route, route table, subnet, IGW, security group, and VPC. Follow-up `describe-*`, `list-distributions`, and `get-role` calls confirmed absence.

## Cost and scope

The actual instance was active for roughly 20 minutes, rather than the 4-hour maximum. At the previously checked Seoul list rates (`t3.small` $0.026/hour; in-use public IPv4 $0.005/hour; gp3 $0.08/GiB-month prorated), those compute/IP/storage components are estimated below $0.02 before egress and tax. CloudFront usage stayed within the stated caps; actual account allowance and invoice are unavailable. No hard spend limit was configured. CloudFront propagation and teardown time are separate from instance runtime.

No existing API, database, production or main-branch resources were changed. No Google Cloud or real external platform login/write occurred.

## Remaining limitations and decision

- **Technical feasibility:** PASS for the tested sslip.io → Caddy → CloudFront HTTPS/WSS path.
- **Operational readiness:** PARTIAL. Shared DNS dependency, certificate renewal behavior, boot supervision, negative TLS/SNI testing, and cross-distribution isolation need separate validation before production use.
- **Cost:** Under the stated conservative bound by measured scope; actual AWS billing is UNKNOWN.
- **Cleanup:** PASS; no temporary live resources remained on the final inventory.
- **Temporary secret handling:** The origin secret is absent from the repository and local PoC temp files were removed. AWS SSM Run Command history still retains the command parameter, but its associated distribution and origin are deleted. This is a cleanup limitation; a future run should deliver origin secrets through a short-lived secure mechanism rather than a Run Command parameter.
- If the design requires an organization-owned, stable domain, replace sslip.io with a controlled hostname and repeat certificate/origin validation. Do not infer that the AWS EC2 default hostname is issuable based on this PoC.

## Sources

- [AWS EC2 hostname types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/hostname-types.html)
- [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- [CloudFront PAYG pricing](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/)
- [AWS VPC public IPv4 pricing](https://aws.amazon.com/vpc/pricing/)
- [AWS EBS pricing](https://aws.amazon.com/ebs/pricing/)
- [Comparison repository deployment guide](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/infra/DEPLOY.md#L31)
- [Comparison repository Jitsi/Caddy guide](https://github.com/aio-final-2team/FinalProject_2Team/blob/8ede41b31fd8836d507f79189ca9dfccf1d17d69/infra/jitsi/README.md)
