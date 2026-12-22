# TASK-075 배포 상세 설계 V02
2026-12-22. 설계 보완 후보; 구현/배포 승인 아님. 기존 API/DDL/FILE-01/REMOTE-BROWSER-TRANSPORT/SESSION-LIFECYCLE 계약 우선. SSO-PREFLIGHT-RESULTS.md blob 204c81669265b3902f4ba02b61c0f61e66315e67: 기술 PASS, 운영 PARTIAL, 임시 AWS/Google 자원 제거 확인 기록. 청구 미확인.

## D01 물리 구조
초기 단일 Cell, 서울, 공통 CloudFront PAYG 및 정적 웹 전용 private S3/OAC, 자료 S3 별도. Cell VPC 2 AZ subnet group, public compute 후보 1대, isolated RDS PG17 Single-AZ, encrypted root EBS, Nginx/API/Viewer/격리 browser/Prometheus. ECR/OIDC 계정 공통(저장소는 이미지 종류별), SSM 관리, 중앙 독립 감시. 다중 Cell은 별도 승인; 초기 directory/broker/NAT/EIP/WAF 미도입.
```mermaid
flowchart TD
 U[User] --> CF[CloudFront]
 CF --> WEB[Private web S3 OAC]
 CF --> O[Origin TLS gate]
 O --> N[Nginx]
 N --> A[API]
 N --> V[Viewer]
 A --> B[Browser controller]
 V --> B
 B --> X[Isolated browser]
 X --> P[Controlled egress]
 P --> E[External platform]
 A --> D[(Private RDS)]
 A --> S[(Private materials S3)]
 U -->|Presigned POST GET| S
 A --> G[Google AI HTTPS]
 M[Independent monitor] --> N
 A --> L[Cell metrics]
 X --> L
```
Origin 후보 O1: CloudFront VPC origin + EC2 private origin, compute public subnet outbound IGW 가능 여부와 WSS 지원/원본 TLS 신뢰 검증 필요. O2: public HTTPS origin with trusted matching hostname/certificate, CloudFront origin-facing prefix list + origin secret validation; owned domain/ACM ALB 또는 trusted cert on Nginx 필요, B안 비용/승인. O3: private ALB VPC origin, 비용/지원 검증. CloudFront viewer certificate는 origin certificate 아님. HTTP origin 금지(민감 데이터); ALB HTTPS target 암호화만으로 target identity 검증 보장하지 않음. O1~O3 선택 전 compute/ingress production 구현 hold. 공식 지원 및 실제 handshake/WSS 검증 미완료. CloudFront hostname 유지하여 OAuth/stable material URL 유지; 교체는 URL migration 별도.
CloudFront behaviors: /api 및 실제 OpenAPI 경로, /materials/*, W04 viewer path 모두 dynamic origin, caching disabled, 필요한 cookies/headers/query/Authorization 전달, all required methods, HTTPS only, no grant logging. Static default GET/HEAD OAC, SPA fallback은 static에만; API 오류를 HTML로 바꾸지 않음. 실제 route inventory 통합 시 확인.

## D02 통신 매트릭스
| 출발→목적 | 프로토콜/포트 | 허용 및 검증 |
|---|---|---|
| User→CF | HTTPS/WSS 443 | TLS, Origin/session/grant |
| CF→web S3 | HTTPS 443 | OAC distribution ARN, private |
| CF→Nginx | HTTPS 443 | O1~O3 gate, origin 직접 우회 거부 |
| Nginx→API/Viewer | private local TCP | 전용 network, 외부 publish 금지, trusted proxy headers |
| API→RDS | TLS TCP5432 | API SG, verify-full CA, app DB user |
| API→S3/Google/AI | HTTPS443 | service role/allowlist, timeouts |
| Host→ECR/SSM/Secrets Manager | HTTPS443 | instance role, no inbound SSH |
| User→materials S3 | HTTPS443 | scoped presigned POST/GET, exact CORS |
| Controller→browser | isolated local IPC | bounded command, no public CDP |
| Browser→platform | controlled HTTPS443 | allowlist incl required auth/CDN, redirect/DNS recheck |
| Browser→DB/IMDS/host/other profile | none | deny, negative tests |
| Monitor→health/metrics | authenticated TLS | safe readiness, private metrics, no admin public |
| Operator→SSM | HTTPS443 | audited IAM session |
DNS via controlled resolver; SG stateful, NACL not domain enforcement. Host HTTPS egress and API DB egress explicit; browser namespace deny direct network except proxy, proxy resolves and rejects private/link-local/metadata/IPv6 bypass, block UDP/QUIC/WebRTC direct egress, fail closed. Docker firewall enforcement must cover forwarding, not just host INPUT. API/host outbound 443 is not browser allowlist. External URL FILE-01 fetch same SSRF protections. Test redirect/rebinding/alternate IP/proxy bypass.

## D03 IAM matrix
| Principal | Allowed | Boundary |
|---|---|---|
| Bootstrap operator | create OIDC/roles/bootstrap | local approved, no persistent keys in CI |
| ImagePublisher | ECR auth/push | exact repo, no delete/deploy |
| InfraDeploy | CF change set create/describe/execute | approved stack scope, PassRole exact CFExecution only |
| CFExecution | provision approved resources | scoped tags/ARN where supported, explicit PassRole runtime only; no IAM privilege escalation |
| ApplicationDeploy | SSM approved deployment document/target | no arbitrary shell, pinned digest, no secret read |
| EC2Runtime | ECR pull, SSM managed instance | no CF/IAM mutation |
| API credential boundary | materials scoped prefixes, exact secrets | no browser access, app DB user not master |
| Operator | audited SSM session, read metrics | break-glass separate, no routine root |
OIDC single account provider; aud sts.amazonaws.com, sub exact repo+environment; production environment main-only and reviewer gate independently verified. Image publishing environment separate candidate to preserve automatic main CI; existing publisher production subject needs alignment before use. IAM role separation alone insufficient if browser can reach IMDS or host credentials. IMDSv2 required, hop limit 1 candidate plus network deny. API credential delivery via restricted local broker/host mechanism candidate; no secret env shared with browser. SSM SecureString for config secrets, RDS generated master secret only bootstrap/migration; exact runtime access and rotation test. No wildcard privileges except API actions requiring resource *, documented. CDK bootstrap trust and CF execution role policy must be inspected; default admin bootstrap not accepted as least privilege.

## D04 dependency DAG
Account bootstrap -> ECR/roles -> network -> data -> compute -> origin -> CF -> actual service origin configuration -> OAuth/CORS -> readiness -> activation.
Static bucket/OAC before CF; bucket policy scoped to CF ARN after creation; materials CORS initially absent (no uploads), then actual HTTPS origin update. No placeholder origin in production. Avoid CF-to-data circular stack exports: deploy staged config parameter, not mutual references. RDS secret -> bootstrap app DB role -> runtime config. ECR image digest exists before compute release. OIDC provider shared and retained/imported if exists. Stack partition GlobalIdentity, WebIngress, CellNetwork, CellData, CellRuntime, Observability candidate; origin dependency ordering split WebIngress into bootstrap/attach phases. Current CellDataStack combines network/data; split or retain dependency closure before deploy.

## D05 lifecycle
Provision: plan/change set/cost -> approval -> create dependencies -> config -> smoke -> readiness -> activate. Failure: stop, preserve evidence, rollback only resources created by attempt and safe to delete; unknown state describe/readback before retry.
Update: immutable digest -> compatibility check -> drain new work -> settle accepted work/viewer -> deploy -> health + contract smoke -> observe -> resume; next Cell only after pass. Single host downtime accepted as limitation, no zero downtime claim. DB expand/migrate/contract separate approval, rollback only compatible version. Reference publication independent, pin generation, stop on mismatch.
Scale up/down: drain, resource change, restart, verify profile/consent and capacity. Scale out/in: distributed fencing/host routing first, no profile copy, drain and purge removed host. Cell out: provision/verify then assign new users, no existing user migration initially.
Recover: isolate -> reconcile durable work/external effects/consent -> restore -> verify -> resume; unknown external write never replay. Restore DB in isolated network, compare post-backup effects and revocations; if cannot prove, hold affected work/retained access.
Decommission: block assignment/work -> drain/reconcile -> revoke/purge profiles -> remove route -> runtime -> data disposition -> network/roles -> residual inventory/cost. Active users block deletion. Retained live RDS requires subnet group/VPC/SG retention; alternatively approved snapshot + DB deletion then network removal. S3 retained separately. Shared OIDC/ECR not deleted with Cell. Retained resource inventory and owner/cost explicit. PoC deletion evidence not production teardown proof.

## D06 security
Same-origin W04 grant owner/work/platform/browser/expiry, single-use WSS establishment, fresh grant reconnect, session/Origin check, exclusive viewer/automation, no screen/input logs, no arbitrary CDP/shell/clipboard/files. Viewer and API dynamic no cache. Google proof verified server-side signature/aud/iss/exp; own session/CSRF per existing contract. No Google token to S3. FILE-01 stable URL, exact presigned staging key/size/checksum/type, immutable final, version pin, no blind final expiry; worker via authorized adapter, isolated temp file cleanup.
Browser nonprivileged user, sandbox enabled, no docker socket/host mounts except own bounded profile/work directory, no host network, capabilities dropped, resource caps, per-account/platform profile exclusive lock. Root EBS encrypted; no profile-containing root snapshot/AMI backups; rebuild from image, DB/S3 backups only. If future backup required, separate cryptographic erasure design before adoption. Host loss requires reauth; retained consent/expiry/purge obligations survive via existing durable contract; unknown purge blocks reuse. Retained/unattended disabled until verified. Logs redact cookies/tokens/URLs/grants/PII; CF access logs disabled or safe redaction proven, Nginx query-free logging.

## D07 monitoring
Cell Prometheus + structured logs + local rules; independent external heartbeat via central monitor or managed health alarm candidate, separate failure domain required. Central Grafana private via SSM; no public metrics/admin. Independent monitor checks safe health/readiness and missing heartbeat; central failure detected via independent managed alarm or operator channel. Alertmanager/webhook Discord candidate, dedup/retry/recovery/maintenance; fallback channel selection pending. Critical security/data loss alert parallel to isolation; routine auto recovery then alert if unresolved. API p95/errors, work backlog/capacity, browser RSS, Viewer disconnect, DB pool/locks, AI tokens/cost, disk, Reference version, deployment digest, purge failure. Bounded cell/service labels; no account/work labels. Thresholds after measurement. Independent monitor implementation and cost pending; same EC2 alone insufficient.

## D08 capacity/cost
Preflight Seoul prices: t3.small $18.98/mo, t3.medium $37.96, t4g.small $15.18, t4g.medium $30.37, RDS db.t4g.micro $18.25, public IPv4 $3.65 (730h). x86 t3.medium + RDS + IPv4 subtotal $59.86; candidate only, excludes EBS/RDS storage, S3/ECR, CF/transfer, monitoring, AI, tax, burst credits. ARM not validated; Linux Viewer/browser not measured. $150 target not hard cap; billing access denied. No capacity claim from Windows mock samples. Measure baseline RSS + browser peak per concurrent work + viewer + safety reserve, CPU/p95/DB pool/disk/AI quotas; reserve CRUD/W04; admission limit min(memory, CPU, DB, platform, AI, viewer), reject before durable acceptance when full. Scale trigger sustained measured saturation with hysteresis; no arbitrary thresholds until load test. Cost estimate include each retained resource and independent monitoring; ALB/NAT alternatives priced before choice.

## D09 verification trace
| Problem | Design | Acceptance | State |
|---|---|---|---|
| P01 | D01/D02 | trusted origin TLS, WSS upgrade/reconnect, bypass denial | OPEN technology |
| P02 | D02 | each allowed path works; denied path blocked | designed, untested |
| P03 | D02/D06 | browser cannot reach DB/IMDS/host/other profile even bypass attempts | designed, untested |
| P04 | D03 | synth IAM negative tests, OIDC wrong repo/env denied, no escalation | partial; role delivery/bootstrap unresolved |
| P05 | D04 | staged synth no cycle, no uploads before actual CORS, OAuth real hostname | designed, untested |
| P06 | D06 | rebuild without auth profile backup, revoke/purge/restore fault tests | designed, untested |
| P07 | D07 | whole Cell loss detected externally, central loss fallback | candidate, unresolved |
| P08 | D05 | retain dependency closure or approved snapshot/delete, residual inventory | designed, untested |
| FILE-01 | D02/D06 | cross-owner, checksum, immutable final, unknown effect, cleanup | untested |
| Runtime | D05/D08 | durable 202, fencing, no replay, capacity reserve | untested |
| SSO | D01/D06 | test GIS token PASS; product backend/production pending | PARTIAL |
| Cost | D08 | full estimate and measured load within approved budget | PARTIAL |
G1 offline synth/assertions before deployment; G2 local integration/fault; G3 approved temporary AWS transport; G4 lifecycle/load/cost; G5 multi-cell mock; G6 external writes/retained/unattended separate approval. No API/DDL changes. Existing code drafts not certified: app.py placeholder origin, combined data/network, API SG only DB, publisher trust environment alignment, release stack not wired, no full IAM. Current verdict PARTIAL; independent design review required before further production infrastructure code. No AWS changes.
