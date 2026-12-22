# TASK-075 Deployment operations V04
2026-12-22. Additive candidate to DETAIL V02 / REVIEW V03. Caddy PoC in parallel; no origin choice assumed. No production authorization.

## 1 IAM implementation contract
Names below logical; resolve account/region/stack IDs at synthesis. Default deny; separate CI environments image-publish (main only) and production (main + reviewer). OIDC issuer token.actions.githubusercontent.com, aud sts.amazonaws.com, exact sub repo:ik-e/chaja-you:environment:<environment>. Verify actual environment protections and workflow permissions (id-token:write only jobs needing STS, contents:read). Account singleton OIDC provider imported if existing. No static AWS keys.
| Role | Actions | Resource / condition |
|---|---|---|
| Publisher | ecr:GetAuthorizationToken | * required |
| Publisher | ecr:BatchCheckLayerAvailability,InitiateLayerUpload,UploadLayerPart,CompleteLayerUpload,PutImage | exact image repository ARN; immutable tags |
| InfraDeploy | cloudformation:CreateChangeSet,DescribeChangeSet,ExecuteChangeSet,DeleteChangeSet,DescribeStacks,DescribeStackEvents | approved stack/change-set ARN patterns; constrain cloudformation:RoleArn to exact execution role where supported |
| InfraDeploy | iam:PassRole | exact CFExecution ARN, iam:PassedToService=cloudformation.amazonaws.com |
| AppDeploy | ssm:SendCommand | exact custom deployment document AND tagged Cell instance; document permission separate from instance condition |
| AppDeploy | ssm:GetCommandInvocation,ListCommandInvocations | * only where action requires; no secret-bearing output |
| Runtime | ecr:GetAuthorizationToken | * required |
| Runtime | ecr:BatchGetImage,GetDownloadUrlForLayer,BatchCheckLayerAvailability | exact repositories |
| Runtime | ssm:UpdateInstanceInformation; ssmmessages:CreateControlChannel,CreateDataChannel,OpenControlChannel,OpenDataChannel | * where required; verify agent version and additional required actions |
| API | s3:PutObject,GetObject,GetObjectVersion,DeleteObject,DeleteObjectVersion | materials staging/final prefixes, split upload signing vs finalization/cleanup permissions where practical |
| API | s3:ListBucket,ListBucketVersions | materials bucket, s3:prefix restrictions where supported |
| API | secretsmanager:GetSecretValue / ssm:GetParameter | exact app DB and provider secrets; no master secret |
| Operator | ssm:StartSession,TerminateSession,ResumeSession | approved instance/session/document; own session conditions where supported |
| Monitor | cloudwatch:PutMetricData | * with cloudwatch:namespace=ChajaYou/Cell; no app data |
CFExecution is not a wildcard admin role. Generate per-stack action inventory from synthesized resources: network EC2 VPC/subnet/route/SG/IGW create/describe/tag/delete; data RDS instance/subnet/parameter group/snapshot and S3 bucket/policy/encryption/versioning/CORS; runtime EC2 instance/volume/profile and SSM; ingress CloudFront distribution/OAC; monitoring alarms/SNS. Restrict resource ARNs/tags and request tags only where supported; Describe and create exceptions individually justified. IAM role creation/policy attachment belongs to separate bootstrap approval, not routine CFExecution; PassRole only exact runtime roles to EC2. CDK asset publishing permissions separate if required by synth; no default administrator bootstrap. This inventory is not a deployable policy: actual action/resource/condition support, dependent actions, service-linked roles and rollback must be validated with IAM simulator and sandbox change set.
API credentials: initial trusted host runtime role can include exact materials/secret permissions if API alone receives them through controlled local credential endpoint; browser namespace has no route to IMDS or endpoint. Prefer dedicated API role assumed by host with exact sts:AssumeRole and short-lived credentials, broker authenticates API workload, never forwards instance credentials to browser. Mechanism remains implementation gate; do not expose unrestricted IMDS to containers. DB app role CRUD only required schema, migration role separate, master bootstrap only. S3 presigned grant policy exact key/type/size/checksum/expiry, final immutable conditional creation, no public access. IAM cannot replace owner checks. KMS permissions only if customer key selected. No secrets in CF outputs, CI logs, user data, image layers, command output.
Negative tests: wrong repo/env/aud, PR deploy, publisher delete/deploy, AppDeploy arbitrary shell/wrong instance, runtime CF/IAM, browser IMDS/credential endpoint, API foreign bucket/master secret, operator unauthorized Cell, rollback permissions. Test actual policy simulation; no claim PASS from policy text.

## 2 Observability and incident contract
Existing OBSERVABILITY-V01 governs data privacy and Operations separation. Local Prometheus 15s candidate, 30d bounded retention, JSON logs 14d size cap candidate; Grafana private SSM. Independent AWS EC2 StatusCheckFailed alarm and HTTPS synthetic probe of uncached safe /ready route via CloudFront (not static root); missing probe heartbeat alarm. CloudWatch Synthetics or equivalent managed probe candidate, SNS email primary independent notification; Discord webhook secondary candidate, destination approval pending. Probe uses no user credentials, verifies TLS, expected status/body, timeout; /ready internal dependency status only no topology/secrets. Probe failure and EC2 failure distinct. Monitor itself missing data must alert. No public metrics.
| Signal | Initial trigger candidate | Response / owner |
|---|---|---|
| EC2 status | failed 2 consecutive 1min periods | isolate admission, operator R01; recover host only after durable reconciliation |
| HTTPS readiness | 3 consecutive 1min failures or missing heartbeat | alert R01; inspect origin/API/DB, do not replay work |
| API errors | 5xx >5% over 5min with >=20 requests | inspect dependency, throttle/admission, alert if persistent |
| API latency | p95 >2s over 5min for short CRUD only | reserve capacity, investigate; exclude async external execution |
| Browser capacity | >= configured limit | reject before acceptance, reserve viewer/CRUD, no blind restart |
| Browser crash | any active work crash | fence, read-only reconcile external effect, unknown hold; R05/R01 |
| DB pool | >80% for 5min | throttle, inspect locks, no external IO in transaction |
| Disk | >80% warn, >90% critical | bounded log cleanup, stop admission before exhaustion, never delete active profile/data |
| Profile purge failure | any | fence retained access, durable obligation, retry same generation, alert immediately |
| Security isolation breach | any | isolate immediately + alert parallel, preserve safe evidence |
| AI budget | 80% configured quota warn; 100% block new AI work | R03/R01; preserve non-AI paths |
| Reference rollout mismatch | any | stop next Cell, keep pinned version, verify/restore per P4 |
| Deployment failure | any failed gate | stop rollout, compatible rollback, verify readiness |
Thresholds are proposed defaults not measured SLO; tune with G4. Severity critical immediate, warning after persistence; dedup by cell/service/event, retry bounded, recovery notification, maintenance suppress only expected health warnings not security/purge. Alerts contain cell, safe event code, time, correlation, action and owner; no credentials/PII/URL/grant. Operations business facts remain separate. Local telemetry failure not business failure unless safety evidence missing. Independent probe/SNS costs and availability verify before activation.

## 3 Capacity and cost
Initial x86 t3.medium 2vCPU/4GiB candidate, RDS db.t4g.micro PG17 Single-AZ 20GiB, root EBS 30GiB gp3 candidate, one public IPv4. Prior preflight Seoul prices 730h: EC2 37.96 + RDS 18.25 + IPv4 3.65 = 59.86 USD. Not current quote or full total. EIP if needed replaces auto public IPv4, not automatically additional; idle/extra addresses cost. No ALB/NAT unless origin gate requires. ARM deferred until Linux browser/Viewer verified.
Monthly model = 59.86 + 30*EBS_GB_rate + 20*RDS_GB_rate + RDS_backup_excess + S3_storage_requests_versions + ECR_storage + CF_requests_transfer + internet_egress + monitoring_probe_alarm_logs_SNS + AI_tokens + burst_credits + tax. Avoid double counting CF origin transfer where pricing exempts. Scenario inputs (planning assumptions only): low/base/high active browser concurrency 1/2/4; materials 1/5/20GB; viewer traffic 10/50/200GB; AI usage separately measured by input/output tokens and model rates. No full cost claim until regional rates, actual codec/traffic and model confirmed. Budget target $150, 20% planning reserve candidate => planned recurring <=120; actual billing unavailable, request institution usage report. Daily inventory and estimated usage, alert at 80% target; not hard AWS cap. AI hard admission budget separate.
Capacity formula: available memory = host RAM - measured OS/API/monitor/proxy baseline - safety reserve; concurrency <= floor(available / measured peak browser+viewer RSS), further bounded by CPU, DB pool, platform and AI limits. Initial concurrency 1 until Linux G4 measurement; no Windows mock extrapolation. Increase only after sustained p95/CPU/memory/queue checks; t3 burst credits monitored. Scale up first if resource bottleneck, scale out only with fencing/host routing; Cell out when independent capacity/fault boundary needed. No arbitrary user count threshold.

## 4 CD executable sequence contract
Each step records run ID, actor, target cell, desired digest/template hash, previous version, start/end, outcome and safe evidence. Existing Operations not repurposed for infra logs.
| Phase | Preconditions | Action | Verify / failure |
|---|---|---|---|
| Plan | main pinned, tests pass | synth, diff/change set, inventory, estimate | reject destructive/unknown changes, approval |
| Bootstrap | approved operator | OIDC/roles/assets | trust and negative IAM tests |
| Provision | approved change set | network/data/runtime/ingress staged | describe actual state, rollback only safe new resources |
| Configure | actual service origin known | OAuth/CORS, secret references, DB app role, proxy cert | no placeholder, TLS/ready checks |
| Release | immutable image digest, compatible DB | drain admission, settle work/viewer, deploy via scoped SSM document | health, smoke, digest, observe; stop/rollback on fail |
| Activate | all gates pass | resume admission/routing | monitor, no next Cell until pass |
| Recover | incident fenced | inspect durable facts, restore compatible release/data | unknown external effect hold, reauth if profile lost |
| Decommission | no active users or approved disposition | drain, purge, remove route/runtime, retain/delete data by policy, remove unused dependencies | inventory and residual costs; no shared identity deletion |
SSM deployment document accepts only validated digest/release manifest and cell target; no arbitrary shell parameter. Host checks digest, stages config, atomically switches release pointer, records previous digest; bounded timeout. Single EC2 downtime allowed, no zero downtime promise. DB migration expand/contract separate, incompatible rollback blocked. No profile-containing EBS snapshot/AMI. RDS restore in isolated environment, reconcile post-backup effects/consent before resume. Retained live RDS retains network dependency closure; snapshot/delete only approval. CF disable/delete async wait; EIP release and orphan EBS check. Caddy certificate storage/renewal and DNS lifecycle conditional on PoC.

## 5 Acceptance matrix
| ID | Test / expected | Gate |
|---|---|---|
| I01 | synth no public DB, encrypted storage, exact CORS, no unnecessary NAT/ALB | G1 |
| I02 | IAM positive and negative cases above, no admin bootstrap | G1/G3 |
| I03 | dependency graph acyclic, staged actual origin, no placeholder | G1/G3 |
| I04 | browser namespace bypass attempts denied incl IMDS/DB/host/other profile | G2 |
| I05 | durable 202, concurrent claims/fencing, unknown no replay | G2 |
| I06 | FILE-01 exact grant, checksum, ownership, immutable final, cleanup | G2/G3 |
| I07 | W04 exclusive control, replay/expiry/origin/cross-owner denial | G2/G3 |
| I08 | Caddy V01-V10 evidence, trusted TLS/WSS, no direct bypass | G3 |
| I09 | whole host loss and missing heartbeat independent alert, recovery notification | G3/G4 |
| I10 | restart/deploy rollback, DB restore, purge and unknown reconciliation | G4 |
| I11 | measured Linux browser/viewer load, CRUD reserve, cost model | G4 |
| I12 | retain-aware teardown, no orphan chargeable resources | G4 |
| I13 | multi-cell assignment/fencing/Reference rollout isolation | G5 |
| I14 | actual platform permissions/writes/retained access separate approval | G6 |
All unexecuted here. Existing SSO technical PASS not product backend PASS. Caddy results pending. No AWS resource changes, code changes or main merge. Remaining design gates: origin choice, actual IAM policy support and credential delivery, independent probe selection/pricing, complete cost inputs, route/port inventory and independent cross-contract review. Proposed thresholds, 30GB root disk, concurrency 1 and reserve are defaults subject to measurement/approval.
