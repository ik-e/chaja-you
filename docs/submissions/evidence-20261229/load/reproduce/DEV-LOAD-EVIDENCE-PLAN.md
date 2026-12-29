# Development load evidence protocol (Step 5)

No load has been generated. This plan is independent of AI evaluation and release/recovery work. Use only the verified development CloudFront origin. A public probe does not establish authenticated API or external-task capacity.

## Matrix and release gates

| Stage | Environment | VUs / maximum RPS | Duration | Scenario |
|--|--|--|--|--|
| A | deployed development | 1 / 1 | 120s | GET health, ready, root (reported separately) |
| B1 | deployed development, isolated approved accounts | 5 / 2 | 300s | GET account, lessons, own lesson, platforms |
| B2 | same | 10 / 5 | 300s | same |
| C1/C2 | separate isolated test cell/fixture DB, approved synthetic users | 5/10; 2/4 workflows per minute | 5/10min | L01 draft, F01 cover/detail fixture, L05 latest, L03 read, L05 title edit, W01 multi-platform preview, L06 delete only owned test item |
| D | isolated same API/PG & deterministic browser fixture, no third-party egress/AI | 1,2,5,10,20 VUs; one workflow per VU at most per 60s | 3min each then eligible 20 VU x10min | prepare/approve, observe/import and delegated C/U/D against fixture, poll W04, simulated login wait/cancel/resume, confirmed and unknown/no replay |
| E | separate authorized Linux G4 capacity experiment | start one browser session; do not presume 20 VUs means 20 simultaneous browsers | measure first | peak browser + viewer RSS/CPU/PID, DB pool, queue; increase only with measured reserve |

B2 follows B1 after review. C/D/E are not executable via this read-only runner: they require isolated fixture DB and reviewed identity setup/services. Do not point them at public or real platform endpoints. No actual provider calls or external writes in this load experiment. Record mocked provider/fixture costs as zero external usage only if telemetry confirms delta zero. Guide example 20 concurrent users/10min is illustrative, not a mandatory live target.

## Run only after release coordination

Use Python 3.11+ standard library (runner writes runtime version). Single origin hardcoded; no redirects; HTTP GET only. Store test cookies outside repo and do not include them in artifact. Require one independent legitimately authenticated test account per VU, distinct lesson IDs; do not create identities by fabricating tokens. Set CHAJA_LOAD_IDENTITIES to an operator-provided JSON file array of {"cookie":"session-name=...","lesson_id":"UUID"}. No real user existing records may be used for B. A requires none.

``powershell
py dev_load_readonly.py --stage public --release <deployed-sha> --gate [REDACTED_LOCAL_PATH] --out [REDACTED_LOCAL_PATH] --confirm-dev-read-only
``

Other stages use --stage read5 / read10 and independent gate/output names. Each stage must have a new output folder. Refresh gate atomically from private Prometheus and CloudWatch/health evidence at most every 30s. Never expose the metrics endpoint or paste credentials. Missing/stale field fails closed. Operator retains separate before/during/after time-series export. Gate JSON keys: checked_epoch (unix seconds), release (deployed SHA), release_ok, scrapes_up, ops_report_up, alerts (empty array), pending, running, waiting_login, memory_available_gib, disk_used_pct, cpu_pct, cpu_credits, pid_used_pct, pid_limit_hits_delta, db_healthy, ai_provider_delta. If any series is missing do not fabricate 0. Predicate matching live scrape semantics and release identity must be inspected. Stop if QA starts, release fence changes, or resource guards fail. This runner deliberately does not generate authenticated sessions or fetch AWS credentials.

## Acceptance / evidence format

Short API p95 <=2s, valid HTTP 200 and valid app response; error rate <1%, completion >=99%; zero cross-account operations, real external calls or AI provider delta. Baseline stops on first non-200 or >5s. Larger read stages stop on network/auth/object errors, >1% rolling error, >=20 recent samples p95 >2s, missing/stale monitor gate. Gate also rejects memory <1GiB, disk >=80%, CPU >=80%, credit balance <10, PID >=80% or new denial, work/login active, DB unhealthy, alert, or release mismatch. Async fixture: separate acceptance p95 <=2s and completed-work rate >=99% with named expected outcomes; report actual completion duration separately; do not invent a platform SLA. Fixture unknown outcome must not trigger unintended retry.

Each stage output requests.csv (route template, no account ID/query string, status, elapsed ms, outcome, offset), summary.json (release, origin, runner/OS, UTC start, stage, VUs, configured rate/time, elapsed, attempts/completions, achieved throughput, p50/95/99, errors/completion, reason and pass bool). Record release image digest, runner network/location, exact test version, start/end and Grafana screenshots independently. Capture per-route counts/p95, resource min/max, alerts, scrape health, pending/running/login, DB query/connect/commit duration and DB connections, active browser, AI provider calls before/after. State explicitly actual versus fixture; business metrics cohort includes other traffic and is not attribution by itself. Do not store identifiers, cookies, SQL record contents or customer data.

V07 scaling: one cell t3.medium 2 vCPU/4GiB, RDS db.t4g.micro; capacity bound by measured host baseline + safety reserve and peak browser/viewer RSS, CPU credits, DB and platform limits. Scale-up only on measured bottleneck; scale-out requires distributed fencing/routing; no actual scaling/change in this test.

## Live automatic gate sampler

Run from the existing authorized AWS CLI operator host (not in the application/monitor container). It reads only fixed dev EC2/RDS, localhost Prometheus and API readiness, active/release journal, plus direct application-container PID counters/quotas via cgroup v2. It does not read credentials, query business rows, write host files, restart services or modify AWS resources. No AWS keys are transferred. CloudWatch 5-minute samples are refreshed every 5 minutes, require age <=15 minutes; independent host observations every 20 seconds, runner gate stale after 45 seconds; a missing sample fails closed. Standard read-only CloudWatch API calls remain subject to existing account usage quotas. If the operator does not have read rights, do not broaden IAM. Report actual AWS query sample times and existing API quotas rather than treating every 20s sample as a new CloudWatch data point.

Open two operator terminals after approval; sampler before runner, allow initial gate file to appear. On Windows:

``powershell
py dev_load_gate_sampler.py --release <deployed-release-id> --gate [REDACTED_LOCAL_PATH] --evidence [REDACTED_LOCAL_PATH] --duration 180 --confirm-dev-sampling
py dev_load_readonly.py --stage public --release <deployed-release-id> --gate [REDACTED_LOCAL_PATH] --out [REDACTED_LOCAL_PATH] --confirm-dev-read-only
``

Use duration 360 for read5/read10. Fresh output path required; run each stage with new gate/evidence paths to prevent stale state. A literal release ID matches API response X-Deployment-Release and exact X-Client-Release request header for protected GET routes. Root static SPA does not have release header, so no release claim for HTML beyond correlated active release. Never infer user identity via HTTP status alone; independently verify supplied test identities/owned lesson and consent. Do not run B if sessions are unavailable. Actual PID data from cgroup for API/browser-worker/egress-proxy are required even if node exporter has no PID series; other monitor container limits may be unlimited and are outside the app PID percentage denominator; state that boundary in results. No process restarts allowed; a process-marker change aborts. Lazy counters can legitimately be absent before any event: preserve nullable raw total and explicit coverage (absent_both/new_series/present). Zero *observed delta* in absent_both is not proof of historical zero provider usage; require fresh scrape, current AI in-flight zero, unchanged process marker/release, and no invocation routes. Counter disappearing/reset aborts. DB health is derived from bounded RDS CPU <80%, connections <80 (conservative test stop, not configured capacity), read/write latency <100ms, free memory >=64MiB, free storage >=1GiB and no new observed DB error counter. Keep raw values and thresholds in evidence. Review alerts and sample failures before testing; stop the sampler if the test is cancelled.

For isolated C/D use a separate disposable stack from the exact deployed commit and image/build lock, a separate test database/bucket and synthetic accounts, no production credentials, external egress disabled except local fixtures, actual AI provider disabled. Existing tests under backend/tests/test_backend_user_flow.py and backend/tests/test_backend_candidate_conversion.py can provide deterministic functional fixture setup; they are not load results. Measure HTTP via the actual API process against fixture backend, with separately seeded test-only identities and explicit approval of local endpoints; verify fixture state and rollback/cleanup of only seeded records. Build a dedicated Locust/k6 task set for C/D before executing (not the public runner). Record image digests and PG schema version, fixture implementation commit, VUs/rate, clean DB start/end, no real platform/AI credentials. Do not count fixture completion as a live platform success.
