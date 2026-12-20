# System-initiated sequences — logical integration
Sources: R03 TASK-072 module contract summary 2026-12-18 §§0–4, AI runtime V01, external work common contract, service API sequences, observability V01. A05 settings API added; no new table. S06 user listing observation and S07 session maintenance included.

## S01 Scheduled Reference observation
```mermaid
sequenceDiagram
participant S as Scheduler
participant P as Reference control
participant O as Operations
participant B as Read-only observer
participant A as AI runtime
participant DB as Repository
participant N as Operator notification
S->>P: daily 00:00 tick
P->>P: acquire exclusive run ownership
alt previous run active
P->>N: overlap report
else acquired
P->>O: REQUEST and representative TASK
loop each configured platform and scope
P->>DB: current maximum version and support
DB-->>P: row/version/digest or error
P->>O: scope TASK
P->>B: permitted read-only scope
B-->>P: masked observations, coverage, evidence
alt complete and changed
opt semantic mapping unresolved
P->>A: scoped base, observation, evidence, allowed change types
A-->>P: mapping candidate or HOLD
end
P->>P: code validates structure, semantics and evidence
P->>DB: guarded new version insert if valid
DB-->>P: confirmed row or failure/unknown
opt confirmed new version
P->>P: publish advisory change notice
end
else incomplete or unchanged
P->>P: distinguish partial, unknown and no change
end
P->>O: scope END with result and evidence
end
P->>O: representative END after all scope outcomes
P->>P: release run ownership
end
```
Schedule timezone deployment setting; proposed Asia/Seoul, not independently approved. No user credentials or user listing observation. Missing access or evidence blocks save; incomplete coverage is not NO_CHANGE. Group transaction lock, maximum-version recheck, new version only, name/support copied. Unknown commit: reread target version/digest; only proven absence permits one retry per R03; unresolved blocks further save and alerts. Notice is advisory, not authorization.

## S02 Reference use failure and recovery
```mermaid
sequenceDiagram
participant D as R04/R05 caller
participant P as Reference control
participant B as Read-only observer
participant DB as Repository
participant O as Operations
participant N as Operator notification
D->>P: scoped failure feedback and send evidence
P->>DB: current and previous versions
alt feedback is historical
P->>O: historical failure facts
else current scope failure
P->>B: reproduce same permitted scope
B-->>P: current/previous usability evidence
alt previous confirmed usable
P->>DB: guarded restore as new version
DB-->>P: commit outcome
P->>O: restore outcome
else both confirmed unusable
P->>O: open scoped incident
P->>N: alert and incident reference
P->>P: request scoped observation via S01
P-->>D: block normal path; specialist candidate only under existing gate
else unknown
P->>O: unresolved failure
P-->>D: hold affected scope
end
end
```
Failure feedback reuses R03 I2/I9; actual external write uncertainty permits result observation only. AI runtime specialist proposal (not system sequence S04) remains inside approved W03 flow, never autonomous write. Incident query before W01 conversion and W03 transmission: overlap or unknown blocks execution; preview only where applicable. New version alone never closes incident. Close only after latest-version same-scope ordinary-path resolution evidence, under group lock and version recheck; append closure referencing open incident. No automatic user write to test closure; if safe evidence unavailable remain open. Change notice fields reuse R03 O2, binding impact O3. In-process notification proposed; consumers independently reread current version, no new public endpoint.

## S03 Deadline and resource cleanup
```mermaid
sequenceDiagram
participant T as Timer or runtime event
participant C as Work control
participant B as Browser/viewer
participant O as Operations
participant N as Operator notification
T->>C: deadline, termination or cleanup obligation
C->>C: validate owner/work and revoke expired interaction
C->>B: stop new commands and return process/viewer; purge profile if required
B-->>C: resource return and required purge confirmed or unknown
C->>O: cleanup outcome when business relevant
opt failed or unknown
C->>N: safe resource incident
end
```
Return browser process and viewer at work end; retain only consented isolated profile within retention deadline. Consent withdrawal, retirement or retention expiry purges profile; viewer disconnect alone does not. No new effect after work deadline or termination; viewer grant expiry alone revokes viewer input, not an otherwise authorized running work. in-flight effect uncertainty enters S04 recovery. Logout/retirement follow auth contract. Cleanup failure never changes confirmed business effect. Retry resource return or required purge only for same resource identity, not external action.

## S04 Interrupted accepted work reconciliation
```mermaid
sequenceDiagram
participant T as Recovery trigger
participant C as Work control
participant O as Operations
participant D as Authorized observation
T->>C: lost ownership or unresolved durable acceptance
C->>C: acquire exclusive recovery ownership
C->>O: accepted REQUEST, representative TASK, goal TASK/END, claim records
O-->>C: facts or unknown
loop each accepted goal
alt existing valid END
C->>C: preserve outcome
else missing END
opt safe authorized observation possible
C->>D: exact target read only
D-->>C: confirmed facts or unknown
end
C->>O: reconcile missing TASK/END without external write
end
end
C->>O: representative END only when all goals and claims resolved
C->>C: clear live ownership or retain recovery obligation
```
Accepted REQUEST is durable goal inventory. Unknown record read blocks new record/effect until reconciled. No automatic external write replay. No login session recreation for recovery without authorized user interaction; unavailable evidence remains unknown. Recovery trigger is startup/ownership expiry/internal record failure, not W04 GET.

## S05 Telemetry
```mermaid
sequenceDiagram
participant A as App and exporters
participant P as Prometheus
participant G as Grafana
participant N as Operator notification
A->>A: emit bounded metrics and safe structured logs
P->>A: private scrape
A-->>P: metrics
G->>P: private query
P-->>G: aggregate
opt configured alert condition
P->>N: safe incident
end
```
Reuse OBSERVABILITY-V01; no business API, no user PC resource collection, no business state inferred from metrics. Actual thresholds/retention are deployment decisions. Telemetry failure isolated from business outcome.

## S06 Daily linked listing observation
```mermaid
sequenceDiagram
participant S as Scheduler
participant C as Work control
participant O as Operations
participant B as Existing W02 read flow
S->>C: daily tick, active consenting linked targets
C->>C: verify consent, policy and profile lock
C->>O: lookup occurrence under acceptance lock
O-->>C: existing occurrence, proven absence or unknown
alt proven absence
C->>O: owned REQUEST with frozen goals and TASK
else existing or unknown
C->>C: reuse existing via S04 or hold unknown
end
opt newly accepted occurrence
C->>B: read-only observation without interactive login
B-->>C: confirmed fields or safe error
C->>O: END and latest confirmed observation projection
C->>C: release process, retain authorized profile
end
```
Reuse W02 D8/D1/D7 and result projection. No external writes. Failed fields preserve previous confirmed values; newer observation wins by observed_at. Manual W02 always requests fresh observation and may request login. Manual work has priority before next background goal.

## S07 Permitted session maintenance
```mermaid
sequenceDiagram
participant S as Scheduler
participant C as Profile control
participant B as Browser and D8
S->>C: due profile
C->>C: verify consent, generation, policy digest, timestamps and exclusive lock
alt permitted and due
C->>B: approved read-only refresh or activity
B-->>C: authenticated, expired or unknown
C->>C: record verified activity in Operations and release process
else unavailable or prohibited
C->>C: skip maintenance
end
```
Unknown policy disables maintenance. Expired/unknown authentication requires user interaction before further unattended access. Never bypass absolute expiry or challenges. S06 and W02 activity counts only with platform evidence. See SESSION-MONITORING-POLICY-20261220.md.

## Contract boundary
S01/S02 use trusted code for DB writes, no AI direct tools. S03/S04 share existing work control and Operations. S05 is operational telemetry, not business Operations. Proposed internal identifiers S01–S07 are sequence labels, not public API or final action registry. Record projections are defined in OPERATIONS-SEQUENCE-CONTRACT-V03.md; existing module routing is in SEQUENCE-CONTRACT-CLOSURE-20261220.md. No runtime verification claimed.

## N01–N07 lifecycle synchronization
Normative details: SESSION-LIFECYCLE-CONTRACT-V01.md. S03 purges only the recorded profile creation TASK generation; no individual platform disconnect API. Unknown consent commit blocks dispatch; recheck committed consent and lease before every command. Missing retention evidence blocks reuse and triggers purge; refresh never extends retention. S06 occurrence identity is account/platform/local date; freeze goals, no missed-date replay. S04 reconciles existing unfinished occurrences by authorized read only. S07 requires known idle/absolute limits and verified same-generation authentication start and extending activity; interval shorter than idle limit, before both deadlines. Resolve exact maintenance_action/auth_check JSON Pointers in pinned Reference; verify permitted read-only effect and origin, compare separate canonical session_policy digest. S06/S07 code only; S01 AI scope unchanged.
