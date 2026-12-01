# R01 독립 시스템 아키텍처 v0.1 (2026-12-01)
상태: 독립 논리·물리 구성 후보. 기존 공통 IB/PD 방향 재사용, 실제 제품/배포 승인 아님. 기준 ae667898bb0b0756ce033e3d74ab566f166fa7a3. [API](R03-INDEPENDENT-API-V01.md) · [UI/UX](R04-INDEPENDENT-UI-UX-V01.md) · [외부 연동](R05-INDEPENDENT-EXTERNAL-INTEGRATION.md) · [v0.6 최소화](R01-INDEPENDENT-SIMPLIFICATION-V06.md).

## 1. 구성 방향
기존 PD-01~08/IB-01~05 및 SYSTEM-OVERVIEW: Python/FastAPI 모듈형 모놀리스 + 격리 browser runtime, 단일 CO/STORE 권위, Protocol/JSON, 명시 provider injection. 새 분산 구조 도입 근거 없음. 기존 SQLite 모의 환경과 독립 PostgreSQL JSONB 9관계 후보를 구분. PostgreSQL 전환/이관 채택 및 실제 배포는 미완료.
```mermaid
flowchart LR
  U[강사 Web UI / Viewer]
  HTTP[동일 origin HTTP/WS + 자체 인증]
  CO[CO / application]
  KNOW[KNOW]
  PREP[PREP]
  RESULT[RESULT]
  STORE[STORE / restricted gateway]
  RT[EXEC / runtime dispatch broker]
  subgraph Isolated["격리 실행 경계"]
    B[Browser / platform adapter]
  end
  DB[(SQLite mock / PostgreSQL 후보)]
  AS[(Private material bytes)]
  OP[운영·정리 책임]
  E[외부 플랫폼 — 실제 HOLD]
  U --> HTTP
  HTTP --> CO
  CO --> KNOW
  CO --> PREP
  CO --> RESULT
  CO --> STORE
  CO --> RT
  HTTP -. viewer .-> RT
  RT --> STORE
  RT --> B
  B --> E
  STORE --> DB
  STORE --> AS
  OP --> CO
  OP --> STORE
```
11개 논리 책임은 서비스/프로세스 수가 아니다. 초기 app 단일 프로세스 내 모듈; 실제 browser는 검증된 격리 프로세스/컨테이너 경계 후보. 자체 인증·TLS/hosting/provider, 실제 승인·법률·보안 및 DB 전환 미확정. R01/R02/R03/R04/R05의 기존 책임 근거만 표시하며 새 TASK 배정 아님.

## 2. 구성 요소와 책임
| ID | 구성 요소 | 위치 | 책임 및 권위 | 기존 역할 |
|---|---|---|---|---|
| AC01 | Web UI / VIEWER client | user browser | 화면 8개와 재사용 영역 4개, local editing/selection, exact view and explicit intent, own session cookie; viewer mount/dispose via runtime client; no canonical state; local unsaved edit only; no external credential collection | R04 / viewer client R05 |
| AC02 | HTTP / own identity / composition | application process | same-origin TLS gateway and API, server-derived owner, request schema and CSRF/Origin/WS checks, explicit provider wiring, safe error projections, admission limits; authenticated caller and exact input; no effect completion authority | R03 / R01 shared composition |
| AC03 | CO / work and lesson application | application process | account/lesson/material use cases, prepare/review, goal acceptance, worker scheduling, per-goal lifecycle, followup and exact deletion/cleanup coordination; sole work state transition owner; CO authorizes state transitions; STORE makes them durable | R03; R01 cross-cutting contract |
| AC04 | KNOW / profile registry | application process | resolve selector once to immutable profile and typed goal/operation manifest, version/digest, support/allowance evidence; exact environment; pinned registry and rules; no automatic actual activation | R03 registry; R02 rules / R05,R04 adapter evidence |
| AC05 | PREP / data preparation | application process; optional approved model provider bridge | exact SourceView/LATEST selection, native transforms, required validation, provenance/issues, optional AI candidate extraction only where needed; deterministic typed validation and candidate facts, not approval/actual fact | R02 |
| AC06 | RESULT / qualified evidence evaluation | application process | I5 compare exact accepted scope and trusted proof; effect/goal/query independent, derive next_action and qualified current-fact patch; CO+STORE commit only; pure evaluator proposes result, not writer | R03; R01 common evidence criteria |
| AC07 | STORE / restricted transaction gateway | application process + database connection | single durable authority via coordinator and gateway capabilities; owner/claim/CAS/receipt/refs/evidence validation; short transactions, no unrestricted SQL to adapters; atomic commits and conditional guards, no browser execution | R03 existing store / R02 data design / R01 contract |
| AC08 | EXEC / runtime facade and dispatch broker | application-side runtime facade, isolated execution boundary | I3/I4 access context, exact account/target and permission, exclusive human/worker mode, lease/one-shot gate, registered operations, bounded dispatch; emit verified observations and request CO fence; scoped runtime context, permit and observation; no lifecycle writer outside STORE | R05; R03 STORE gateway integration |
| AC09 | Isolated remote browser / platform adapters | mock isolated context; actual candidate isolated process/container per active security context | Playwright/Chromium registered native actions, CDP screencast to allowed viewer, exact readback, runtime-controlled page/profile, private IPC/egress and disposal; official allowed API/route if independently verified; trusted operation observation subject to qualification; no product state authority | R05 runtime and kmong; R04 soomgo; other platform owner not assigned here |
| AC10 | Durable relational store and private material bytes | database / private asset volume or object store | existing SQLite mock retained; PostgreSQL 9-relation target candidate after validation; materials bytes separated from refs, protected digest/owner/right checks and lifecycle; persist approved scoped data/evidence via STORE, no client/public direct access | R02/R03 storage; deployment owner not decided |
| AC11 | Operations / evidence / bounded housekeeping | application internal responsibility; no separate new service assumed | append minimum history via STORE, exact failure/recovery/cleanup and capacity metrics, explicit environment/purpose; internal orphan fencing/expiry/cleanup only, no authenticated periodic external query; operational record and exact allowed safety transition requests; no automatic business effects | R01/R03/R05 relevant boundary |
| 연결 | 방식 | 계약 |
|---|---|---|
| AC01 → AC02 | HTTPS same-origin own API | H1~H9/A01~34; owner cookie; no browser credentials in business API |
| AC01 → AC08 | same-origin viewer WSS via AC02 authenticated boundary | runtime mount(container, grant, onEvent); grant first authenticated frame, no URL; detach separate |
| AC02 → AC03 | in-process validated use case | server owner, request key, expected versions; no raw SQL |
| AC03 → AC04 | I1 | pinned ProfileRef and manifest, pure registry |
| AC03 → AC05 | I2 | authorized source and pinned rule, typed output; no credentials |
| AC03 → AC06 | I5 | accepted scope + trusted evidence, proposed result |
| AC03 → AC07 | coordinator capability | accept/transition/fence/finalize and read projections |
| AC03 → AC08 | I3/I4 | auth and accepted-worker exact scope; explicit provider injection |
| AC08 → AC07 | restricted gateway capability | admit/consume/observe/fence exact scoped context; no generic SQL |
| AC08 → AC09 | private runtime control/IPC candidate | registered op, immutable args, scoped material read, lease/generation; no raw driver to untrusted caller |
| AC09 → EXTERNAL | verified allowed network only | official platform or synthetic origin; egress guard, actual HOLD |
| AC05 → MODEL | optional approved model boundary | minimum needed fields, no auth secrets; provider/data handling HOLD; deterministic validation |
| AC07 → AC10 | short transactions + protected asset operations | one durable authority, actual binary lifecycle outside transaction; no secret storage |
| AC11 → AC03 | internal safety/cleanup requests | orphan/expiry/cleanup only; CO owns lifecycle |
| AC11 → AC07 | minimum event/metric and authorized read | typed history and retention gates |

## 3. 선행 설계와 연결
- H1~H9/I1~I5/RT-01~04 및 기존 S-ACCEPT/ADMIT/OBSERVE/FENCE 유지. 43 API 후보 owner/entry/provider mapping, 12 SP 및 8 EX 책임 연결. 모든 GET은 저장/내부 registry 조회만, 새 외부 접속 없음.
- UI/서버는 실제 상태 authority 아님. CO만 work lifecycle 전이 결정, STORE 원자 적용; RESULT는 순수 판정, EXEC/adapter는 scoped observation + fence 요청. 별도 모니터링 서비스, 관리자 서비스, 플랫폼별 API 서버 불필요.
| TX | 원자 범위 | 책임 |
|---|---|---|
| TX01A 자체 계정 및 설정 | accounts, history — 정확 주체 및 자체 인증, 대상 세션/설정; 외부 비밀 저장 금지 | AC03 → AC07 |
| TX01B 저장본·자료 참조·명령 | lessons, materials, command_records, history — 소유·생애주기·edit_id/CAS·정확 본/참조·영수증 원자성; B-023 자체로 DRAFT 자동 삭제 금지 | AC03 → AC07 |
| TX02A 준비·승인 | works, lessons, materials, history — 정확 적용값·대상·규칙/출처·권리·효과 승인; 순수 조회는 요청 범위, 변경 승인·LATEST 불필요 | AC03 → AC07 |
| TX02B 개별 목표 수락 | works, command_records, lessons, materials, history — 삭제 gate·정확 목표·승인/명시 조회·고정 입력·ST01/02/03 초기화·영수증; 일부 수락 지원 | AC03 → AC07 |
| TX03A 인증·효과 전 실행 보호 | external_accounts, external_targets, access_contexts, works, history — 정확 계정·권한·세대·범위·lease·durable fence·one-shot permit; 외부 호출 중 DB lock 금지 | AC03/AC08 scoped capability → AC07 |
| TX04A 관측·판정·반영 | works, lessons, external_targets, history — qualified proof/judgment and v0.6 current fact patch + committed APPLY_OBSERVATION event/anchors; exact current link and source order | AC03 → AC07 |
| TX05A 삭제·정리 | accounts, lessons, materials, access_contexts, external_accounts, external_targets, works, history — 영향 gate와 신규 수락 경합·기존 업무 안전 종료·참조 보호; 권한 상실 즉시 차단; 정리 전 DELETING | AC03 → AC07 |

## 4. 주요 데이터 흐름
### AF01 자체 계정 및 내부 저장
1. AC01 → AC02: own identity; exact local draft intent
2. AC02 → AC03: validated owner, edit context, base/generation and receipt key
3. AC03 → AC07: TX01A/TX01B short atomic update or exact replay
4. AC07 → AC10: typed data/refs and history; assets verified by protected store outside DB network/IO transaction
5. AC03 → AC01 via AC02: exact confirmed receipt/view or conflict/unknown

실패 경계: request loss → stored query/same exact command only; no implicit external work.

### AF02 정보 준비와 검토
1. AC01 → AC03 via AC02: exact selected goals and source basis
2. AC03 → AC04 I1 pin profile
3. AC03 → AC05 I2 validate/transform; optional minimal model data only
4. AC03 → AC07 TX02A: necessary prepare inputs/issues; revalidate actual scope; no accepted input replacement
5. AC03 → AC01: review and held reason; UI local choices

실패 경계: missing/uncertain rule or rights blocks affected preparation; exact values only; no unnecessary auth or latest for READ.

### AF03 사용자 직접 인증과 제어권 이전
1. AC01 → AC02 → AC03 → AC08 I3 open: exact owner/purpose/context and current generation
2. AC08 → AC09 isolated ephemeral browser; no external credential persistence
3. AC08 → AC01: H6 short-lived one-time grant only open/refresh; mount same origin WSS
4. AC01 user interacts in isolated viewer; own auth separate
5. finish: AC08 closes human input gate, drains/fences pending input, verifies actual account/target/permission and binding; returns nonsecret view
6. TX03A persists access metadata only; connection/permission separate; auth-only context candidate UG01

실패 경계: mismatch/expiry/unknown → no permit; detach != close, finish != approval, close != general cancellation; actual access HOLD.

### AF04 목표 수락과 실행
1. AC01 → AC03 H7: exact mutation approval or explicit READ request, key+current revision
2. AC03 → AC07 TX02B/S-ACCEPT: dedupe, scope/claim/deletion/rights checks, immutable per-goal admission and initial state/receipt commit
3. AC03 bounded accepted worker handoff independent of HTTP/viewer; admission not success; capacity failure before admission or safe stop after
4. AC08 RT-01/02: exact current lease/context and pinned manifest/ops
5. AC08+AC07 TX03A: exact claim, one-shot permit/dispatch-intent durable unknown-first record and final gate check
6. AC08 → AC09 RT-03: registered bounded actual call outside DB transaction; MOCK only until approved actual gate
7. AC08 → AC07 S-OBSERVE: scoped actual response/observation or typed uncertainty

실패 경계: crash between commit and send or after effect before result → uncertainty, no redispatch; if known not admitted + no delayed effect proof only NOT_REACHED candidate.

### AF05 독립 관측·결과·반영
1. AC08 → AC09 RT-04 exact authorized independent read only; no unverified route
2. AC08 → AC07 record qualified candidate proof, distinguish query/error/applicability/existence/source
3. AC03 → AC06 I5: pinned accepted scope + verified evidence; exact predicates and attempt link
4. AC03 → AC07 TX04A: commit goal lifecycle/result, v0.6 field patch + application history anchor atomically; retain prior values on unknown
5. AC01 → AC02 → AC03 → AC07 H8/H9/A17/A18/A25 stored projection only

실패 경계: no evidence → UNKNOWN; FAILED vs NOT_REACHED; old or wrong binding not apply; ENDED later read updates exact unknown only, no original execution reopen.

### AF06 차단·정리·복구
1. AC03/AC11 determine exact expiry, rights loss, conflict, worker loss, terminal/retirement
2. AC07 persist deny-new-admission fence; AC08 close runtime gates and invalidate human grant/worker permit, cancel only not-started local queue
3. Already admitted/possibly sent work stays potentially in flight; bounded observe or UNKNOWN, no external rollback claim
4. AC08/AC09 verify disposal of browser/context/temp assets; mark access UNUSABLE independently; server revoke only verified official path
5. AC03 → AC07 TX05A: exact cleanup proof and deletion lifecycle; retain needed references; pending if not proven
6. restart: inspect accepted orphan and unresolved fences internally; no auto resume/relogin/redispatch

실패 경계: DB unavailable → local gate close/fail closed, no new effects; durable state revalidate when restored; cleanup unknown remains pending; no unowned receipt read.
### 실행·차단의 중요 순서
```mermaid
sequenceDiagram
  participant UI
  participant CO
  participant STORE
  participant RT as Runtime broker
  participant BR as Isolated browser
  UI->>CO: 명시 요청 / 정확 승인 또는 READ
  CO->>STORE: S-ACCEPT (atomic)
  STORE-->>CO: durable admission/receipt
  CO-->>UI: 202 수락 / 200 replay
  CO->>RT: accepted worker context
  RT->>STORE: S-ADMIT + durable intent/permit guard
  STORE-->>RT: scope-bound one-shot permit
  Note over RT,BR: 최종 gate, fence와 dispatch 경계 직렬화
  RT->>BR: registered bounded call (DB tx 밖)
  BR-->>RT: response or uncertainty
  RT->>STORE: S-OBSERVE exact evidence
  CO->>STORE: qualified result / finalize / APPLIED patch
  UI->>CO: H8 stored view
```
위 sequence는 정상 mock 허용 모델의 논리 순서이며 actual 실행 아님. 권한 상실/오류는 정확 범위 신규 admission 차단. 이미 admission을 통과하여 외부에 도달할 수 있는 효과의 실제 취소를 보장하지 않음. 기존 R03 runtime-integration 문서의 등록별 single-process dispatch/fence 락은 해당 범위의 과거 구현 근거이지 다중 프로세스/전역 canonical claim 검증 아님. 실제 RT callback/IPC 및 락 경합 시험 별도. ACCEPT 후 worker 스케줄 실패/재시작에서도 durable state 읽기와 fence/UNKNOWN 우선, 재실행 없음.

## 5. 안전 및 정합성 경계
- **AG01 독립 권한 경계:** Own server-authenticated identity and exact owner for HTTP/WS/asset/STORE. External identity, durable link, temporary access, work permission, approval and support independently checked. Foreign ID not found; secure session/CSRF/Origin/rate limit; actual own auth provider pending.
- **AG02 제어권·비밀:** H6 grant opaque, short-lived, one-use, owner/context/generation/expiry; volatile grant/digest only, no persistent DB/log/URL; same-origin /remote/viewer and WS handoff according existing contracts. Finish closes human gate before verification, worker only after accepted lease; viewer detach no cancel. Actual credential-class browser isolated; no capture/reuse/export, no raw CDP.
- **AG03 원자 수락·정확 중복:** owner+kind+key + canonical digest replay before stale; conflict no duplicate. Stable logical effect vs command key/attempt distinct; canonical env/platform/account/target or NEW/parent/field/operation/intent constraints and shared quota; unresolved/confirmed same effect denies duplicate even after release. Different independently proven intent not blocked solely by same target.
- **AG04 DB 잠금과 범위:** Short STORE transaction with consistent candidate lock order: all known canonical account keys sorted (if external), then owner keys sorted, then target/lesson/work/access/command rows in agreed deterministic order. Re-resolve/revalidate if newly discovered identity changes lock set; no lock acquisition inversion. Use exact unique/CAS/claim checks; account-scope mutex only short DB operation, not indefinite execution. No network/model/browser/asset I/O while DB lock held. Physical implementation/lock order, alias and quota verification pending.
- **AG05 실행 직전 barrier:** One authoritative dispatch broker for relevant runtime/claim domain in initial single app process. Serialize final authorization/permit consume and actual dispatch boundary against fencing; durable reservation/unknown-first before possible send. If fence linearizes before admission, no callback. If prior operation crossed admission boundary, already in-flight may still produce effect; block new admissions, do not claim network cancellation. In-memory mutex only single-process candidate; no multi-process rollout until proven global broker/fencing. No untracked callback queue; browser call bounded and no DB lock held.
- **AG06 장애와 재시작:** No automatic redispatch/resume/relogin. After acceptance before effect, prove no admission/no delayed effects before NOT_REACHED; after durable dispatch intent possible send → UNKNOWN until qualified proof, even if crash before actual send. Orphan process restart blocks/fences and records safe outcome. User-facing timeout vs stored result independent. Only new allowed read may resolve original ENDED/UNKNOWN.
- **AG07 격리·공급망·네트워크:** Actual browser process/container isolated per access security context with sandbox/minimal privileges, ephemeral profile, bounded CPU/memory/disk, private control channel, allowed route/origin + redirect/subresource/DNS/private/metadata/WS restrictions and actual egress enforcement. No arbitrary URLs/scripts, no CAPTCHA bypass. Versioned profiles and provider injection explicit; synthetic origin only for mock.
- **AG08 반영·기록:** v0.6 current linked target fact only in APPLIED; verify qualified exact scope, source/env, attempt and current binding, compare prior committed application anchor; same transaction append minimal APPLY_OBSERVATION event with proof refs; no duplicated field history. Actual missing historical binding/anchor migration HOLD. Protected evidence retention; no secrets/raw logs.
- **AG09 삭제·정리·자료:** Exact impact, new-conflict intake restriction, protect accepted work/refs; access loss block affected immediately without promising cancel. Cleanup actual evidence vs blocked separate. Stage private immutable binary and exact owner rights, digest; post-commit cleanup/orphan verification; no destructive cascade; no full old body. Retention/backup/legal HOLD.
- **AG10 운영 한계와 단계:** Bounded queue/session/worker/time/memory and backpressure; exact limits based on measurement, no invented SLA. Internal cleanup/orphan scans only, no recurring external auth read or automatic retry/alert. Faults recorded separately from results, secrets redacted. Actual external 34 goals HOLD; no mock fallback in actual.

## 6. 물리 환경·선택
| 항목 | 방향 | 상태 |
|---|---|---|
| P01 기존 제품 모의 환경 | retain Python 3.12 / FastAPI ASGI / uvicorn / SQLite / Playwright Chromium / CDP+WS; locked versions and Ubuntu 24.04 pinned in PD environment; use explicit mock provider. Not new runtime verified. | EXISTING_DIRECTION_AND_HISTORICAL_PROBE |
| P02 통합 DB 후보 | 9-relation PostgreSQL + JSONB v0.6 candidate; STORE interface same. SQLite current mock cannot be treated as validated PostgreSQL migration; full DDL, JSON constraints, isolation, indexes, evidence/retention/migration tests before adopt. | CANDIDATE_PHYSICAL_HOLD |
| P03 배포 단위 | one modular app process initially (HTTP/CO/KNOW/PREP/RESULT/STORE facade/runtime control); separately isolated browser process/container candidate for actual authorized sessions; private boundary. UI static same-origin, reverse proxy TLS in deployment. No k8s/Redis/message broker/microservices required by logical design. | REUSE_PD01_DIRECTION |
| P04 비동기 실행 | bounded worker/executor separate from HTTP request and event loop, durable accept before handoff; no auto resume at restart; runtime-affinity and lease. Initial single app process only until cross-process broker/fence proven. Capacity configurable by measured bounds, not chosen. | CANDIDATE_NEEDS_RUNTIME_TEST |
| P05 자료 저장 | private filesystem/volume for mock or private object storage candidate when deployment requires; immutable material digest, same-owner rights, exact authorized reader. stage bytes/verify then publish ref atomically in DB; failed publication orphan cleanup; physical delete only after references/gate, prove deletion separately. No actual storage provider selection. | CANDIDATE |
| P06 운영·보안 | same-origin HTTPS/WSS, server-side own auth, no public CDP, real isolated ephemeral profiles and egress policy; no raw credential/frames/traces/backups of sessions. Actual provider/auth, hosting, retention and limits not selected. | ACTUAL_HOLD |
기존 제품 lock에 jsonschema 4.25.1, FastAPI 0.128.2, uvicorn 0.48.0, websockets 16.0, Playwright 1.57.0, httpx 0.28.1 및 Chromium 143.0.7499.4가 기록되어 있다. PD environment의 ubuntu-24.04 과거 기술 probe 4/4 기록은 실제 이번 재실행이 아니다. 이전 ubuntu-latest(26.04) Chromium 설치 실패 근거 보전. Python/브라우저 lock/runner 고정과 explicit provider startup 검증. 운영 PostgreSQL 버전/driver/hosting, OS sandbox/egress, 실제 own auth/secret/asset provider 및 수치 제한은 검증 이후 선정. 기존 SQLite를 폐기하지 않음. PD/IB 승인 방향 변경 없음.

| 대안 | 검토 | 판정 |
|---|---|---|
| 모듈형 모놀리스 + 격리 runtime | 기존 PD-01~08 재사용; 단일 상태 권위·팀 조립 단순·보안 격리 경계. 초기 후보. | REUSE_EXISTING_DIRECTION |
| 모든 모듈을 분산 microservices | 새 RPC/queue/분산 상태·권한/운영 비용. 현 요구/부하 근거 없음. | NOT_REQUIRED |
| 모든 브라우저를 앱 프로세스/공유 context만으로 운영 | mock context 분리와 실제 보안 경계 혼동; 사용자별 비밀 격리 미충족. | MOCK_ONLY_NOT_ACTUAL |
| 사용자 로컬 자동화/공식 API | 기존 선택을 뒤집지 않음. 공식 최소 권한 API/위임은 실제 허용 확인 시 우선 검토; 로컬은 편의·설치·보안 검증 별도. | CONDITIONAL_NOT_SELECTED |

## 7. 데이터 변경 및 부하 검증 계획
| ID | 대상 | 예상 특성 | 실측 | 판정 기준 |
|---|---|---|---|---|
| L01 | 레슨 저장 | DRAFT autosave frequent; JSONB path patch avoids stale full document but still row lock/possible rewrite/TOAST/WAL; compare current single row vs separate columns only if needed | same lesson concurrent DRAFT and APPLIED/commit; different lessons; payload sizes; p50/p95 latency, row lock wait, WAL bytes, no lost updates | exact copy scope invariants pass; performance threshold based on service value/observed load |
| L02 | 업무/claim | many goals and hot progress in one works row; global unresolved claim scan and canonical owner lock | same/different account/target/parent/NEW alias, independent goal updates, claim lookup, lock contention/deadlock, worker crash; DB query plan | duplicate/late-write protection and no unjustified blocking; split only if measured |
| L03 | history & APPLIED | append-dominant; v0.6 derived committed anchor/evidence join can increase read cost | event growth/retention, exact owner/binding/path anchor query, mixed facts, pagination/retention reference checks, EXPLAIN/index size | no incorrect prior anchor, no evidence loss; selective expression index if needed |
| L04 | runtime/viewer | browser dominates memory/CPU; CDP frames and input queue pressure; sessions independent of HTTP requests | cold/warm launch, concurrent contexts/process isolation, frame latency/CPU/RSS/bandwidth, queue wait, timeouts, teardown and temp data residue | no cross-owner leakage; bounded resource use, actual permitted capacity before activation |
| L05 | 자료/준비 | binary storage and upload cost separate; I2 model latency/cost conditional | asset size/upload duration/digest/owner rights/cleanup, I2 latency/invalid model results and minimum data transfer | no duplicate bytes/rights leak; explicit model errors and no fabricated facts |
| L06 | 배포·복구 | restart/dependency/platform changes may break provider; SQLite vs PG behavior differs | exact lock and runner, startup provider/schema checks, DB unavailable, worker loss, restore (no session secrets), PG migration/proof/receipt compatibility, 22 old gates on same candidate plus new coverage | exact environment evidence, independent tests vs actual product acceptance separated |
실측 전 임의 동시 사용자 수, SLA, DB 용량/서버 사양/큐 한도를 확정하지 않는다. 기존 9관계/3종 본/원장 보전의 의미 검증 우선, 성능 원인별 필요한 최소 구조만 보완. 현재 DB 컬럼/코드 변경 없음.

## 8. 장애·복구
| ID | 상황 | 책임 | 안전 처리 |
|---|---|---|---|
| F01 | HTTP response lost before/after commit | AC03/AC07 | receipt or same exact read/replay; not new operation |
| F02 | I2 model/unavailable or profile mismatch | AC03/AC05 | typed Issue/hold exact goal; no external action |
| F03 | foreign owner / stale grant / account mismatch | AC02/AC08 | deny, exact access/permission block; no credential exposure |
| F04 | worker loss before proven admission | AC03/AC07 | fence; NOT_REACHED only with qualified no effect/no delayed proof; else UNKNOWN |
| F05 | after durable dispatch intent, send/result lost | AC08/AC07 | UNKNOWN fence; existing confirmed facts retained; no same-effect dispatch |
| F06 | runtime permission revoked during call | AC08/AC07 | close new gate; already admitted effect unresolved until independent proof; access blocked != disposal |
| F07 | DB outage | AC08/AC03 | fail closed for new effects, keep runtime local fence/cleanup; restore durable checks, no retry effect |
| F08 | late observation wrong binding or order | AC06/AC07 | do not update APPLIED; preserve qualified history only where allowed |
| F09 | material write succeeded, DB publication failed | AC07/AC10 | private staged orphan; no valid ref; cleanup after exact safety checks |
| F10 | cleanup/backup/retention uncertain | AC11/AC07 | pending not deleted/disposed; proof refs retained, security access denied |
내부 정리/expired/orphan 확인만 허용, 인증 유지 외부 모니터링·자동 재실행 0·운영 알림 비활성. 소유권 상실 이후 기존 데이터 권한을 다시 부여하지 않음. 원래 evidence 목적/범위/환경과 필요 판단만 기록.

## 9. UI에서 도출된 인터페이스 차이
| ID | 연결 책임 | 보완 방향 | 판정 |
|---|---|---|---|
| UG01 | AC03, AC08, AC07, AC02 | purpose-specific access context using existing access_contexts (LINK/DISCOVERY/GOAL purpose exact scope); verified account and access id projection via authorized stored view. Do not fabricate registration. I3 core reuse; existing H6 unchanged; auth-only route/shape and actual provider HOLD. | 책임 연결; 계약 미확정 |
| UG02 | AC03, AC07, AC02 | works existing grouping and goal-specific frozen admission; local unsaved selection, persisted unaccepted disposition; derived group read, no separate batch service. Exact H4/H5/H9 response/selection contract pending. | 책임 연결; 계약 미확정 |
| UG03 | AC08, AC07, AC03, AC01 | qualified permitted read and provenance via existing history/observation view, user-selected fields applied local DRAFT then normal save; no separate import store. | 책임 연결; 계약 미확정 |
| UG04 | AC01, AC03, AC07 | return context local and exact receipt/lesson/goal IDs, revalidate affected preparation only after verified explicit save; no new navigation service. | 책임 연결; 계약 미확정 |
| UG05 | AC07, AC06, AC03, AC02 | read projection from v0.6 current values + committed application anchors/history and exact independent states, no fake target revision/time or collapsed FAILED; wire negotiation/response schema required. | 책임 연결; 계약 미확정 |
| UG06 | AC03, AC07, AC10, AC05 | one asset ingest/byte validator/authorized reader shared across H1 and A14; existing SourceView identity preserved; orphan temp cleanup; no duplicate binary or full source copies; migration and rights gate. | 책임 연결; 계약 미확정 |
| UG07 | AC03, AC08, AC06, AC07 | explicit exclusive SYSTEM/DIRECT allocation for same effect; verified direct route and new read evidence; guide only not completion; actual support/permission HOLD. | 책임 연결; 계약 미확정 |
| UG08 | AC02, AC03, AC07, AC08, AC11 | revoke access and actual disposal independent; safe minimal status before loss where possible, after loss no old account access. Any separate restricted status mechanism needs own verified auth/legal/retention design; default no new access grant. H04 HOLD. | 책임 연결; 계약 미확정 |
기존 정책 적용 및 상세 IF 조율로 분류. 새 제품 범위/가치/위험 정책 선택 없음. auth-only context를 가짜 등록으로 표현하지 않고 기존 access_contexts 활용 후보; 정확 API/response는 통합 단계. 실제 플랫폼 기능·허용/실행·증거 및 보안 검증 전 34 목표 HOLD.

## 10. 검증 결과와 제한
- 원본 연결 구조 6/6; 선택 구조/논리 모형 51/51. 24개 추상 dispatch/fence/revoke/DB loss 순서, permit replay, crash, H6 human gate, 늦은 읽기, 단일 권위 및 scope patch. V8에서 실제 pure JS 로직 실행, Node 재현 코드 제공. 추상 순서 모델이 실제 thread/DB/IPC/network 경쟁이나 보안 검증을 뜻하지 않는다.
- [정형 아키텍처](r01-independent-architecture-v01.json) · [검증 결과](r01-independent-architecture-v01-results.json) · [검증 코드](r01-independent-architecture-v01-check.cjs).
- 이전 R03 SQLite/runtime 보고 및 PD 기술 probe는 역사 근거로만 인용. actual browser callback, PG/DDL/동시성/부하/이관, 네트워크/OS isolation/침투/보안, 실제 HTTP/제품 22개 수용시험 및 팀 ACK 이번 미수행. 새 정책 결정 없음. 제품/팀 원본/main/TASK/PR 미변경.
- 다음: 기존 운영·서비스 가치 평가 설계와 history/SV/관측·판정·운영 기준을 연결. 그 후 독립 전체 정합성과 물리 DB/API 세부·실제 검증 계획 및 팀 비교, 최종 통합.
