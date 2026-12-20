# 사용자 API 시퀀스 검토본
기준 상세 계약 ac66df429d6bc48d31245ba73ac4fb65c4ae5cfe, MODULE-INTERFACES-V04 bb28f73dd221f0dafdbe8a823598a7e960e53f38, AI-RUNTIME-CONTRACTS-V01 19ae9bdd60cd9b1f9f3a7802333079177da876d9. 기존 통합 모듈 책임 재사용. 최신 HTTP/원격 브라우저 정책 우선. 내부 함수 명칭은 논리 계약이며 신규 HTTP API 아님. 공통 인증 A2, 형식 검사, 오류 envelope, 소유권, 기록 실패 관문 적용. 아래 성공 경로와 주요 오류 분기 표현; 구현 검증 아님.

## A01 로그인
```mermaid
sequenceDiagram
participant U as UI
participant A as Identity A1
participant G as Google
participant DB as accounts
U->>A: credential, g_csrf_token
A->>A: validate form and matching CSRF cookie
alt form and CSRF valid
opt verification keys needed
A->>G: retrieve verification keys
G-->>A: public keys
end
A->>A: verify proof signature, issuer, audience, expiry, subject
alt proof valid
A->>DB: verified sub lookup or create if absent
DB-->>A: active committed account or retired/error
alt active and committed
A-->>U: 303 / + session and CSRF cookies
else invalid, retired or unknown
A-->>U: 303 /login?error=code
end
else invalid proof
A-->>U: 303 /login?error=INVALID_GOOGLE_PROOF
end
else invalid form or CSRF
A-->>U: 303 /login?error=LOGIN_CSRF_INVALID
end
```

## A02 계정 조회
```mermaid
sequenceDiagram
participant U as UI
participant A as Identity A2/A3
participant DB as accounts
U->>A: GET /account
A->>DB: verified session account lookup
DB-->>A: account facts or error
alt active
A-->>U: 200 data settings
else invalid or unavailable
A-->>U: 401/403/503
end
```

## A05 계정 설정 변경
```mermaid
sequenceDiagram
participant U as UI
participant A as Identity and account gate
participant DB as accounts and Operations
participant C as Cleanup S03
U->>A: PATCH settings, background_access boolean
A->>A: verify session, CSRF, Origin and active owner
A->>DB: atomic settings and consent evidence, purge obligation if revoked
alt committed
opt withdrawal
A->>C: fence background access and schedule purge
end
A-->>U: 200 data settings
else invalid or unknown
A-->>U: 400/401/403/500/503
end
```
See SESSION-LIFECYCLE-CONTRACT-V01; account gate fences before success, purge asynchronous.

## A03 계정 탈퇴
```mermaid
sequenceDiagram
participant U as UI
participant A as Identity A2/A5
participant L as Lesson L5
participant O as Operations O1
participant DB as DB transaction
U->>A: DELETE /account
A->>A: account retirement and effect-start gate
A->>DB: begin transaction under gate
A->>L: restricted owned ALL retirement in same transaction
L-->>A: owned retirement outcome
alt retirement staging confirmed
A->>O: retirement facts and cleanup obligation in same transaction
O-->>A: record staging outcome
alt record staged
A->>DB: atomic account and lesson retirement with evidence
DB-->>A: commit outcome
alt committed
A-->>U: 200 clear cookies
else conflict or unknown
A-->>U: 409/503
end
else record staging failed
A->>DB: rollback
A-->>U: 503
end
else lesson staging failed
A->>DB: rollback
A-->>U: 503
end
Note over A,DB: no external deletion; cleanup independent
```

## A04 로그아웃
```mermaid
sequenceDiagram
participant U as UI
participant A as Identity A4
U->>A: DELETE /auth/session with cookie, Origin and CSRF
A->>A: verify origin and applicable session/CSRF
alt valid CSRF or allowed expired session cleanup
A-->>U: 200 expire cookies
else invalid origin or CSRF
A-->>U: 403
end
Note over U,A: close remote view and safely stop waiting work; accepted running work independent
```

## L01 레슨 생성
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L1
participant DB as lessons
U->>A: POST /lessons with content and materials, snapshot_type
A->>L: authorized context, snapshot_type, content, materials
L->>L: validate content and L7 scoped links; preserve protected and unlinked refs
L->>DB: atomic scoped save with protected material refs
DB-->>L: commit outcome and lesson_id
alt commit confirmed
L-->>A: confirmed lesson_id
A-->>U: 201 lesson_id and Location
else rejected or unavailable
A-->>U: 404/409/422/503 as applicable
end
```

## L02 레슨 목록
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L2
participant DB as lessons
participant O as Operations
U->>A: GET /lessons
A->>L: authorized context, account scope
L->>DB: read owned active records
DB-->>L: lesson rows or error
alt lesson rows confirmed
L->>O: O2 context and exact current linked targets
O-->>L: record facts or error
alt read confirmed
L->>L: omit never observed; compare only confirmed comparable values; preserve observed_at; pair latest error with attempted_at
L-->>A: rows and linked observation facts
A->>A: project lesson_id,title,snapshots,anchor platform_id,url,review/student_requests,changed,error and attempted_at
A-->>U: 200 summaries and observations
else rejected or unavailable
A-->>U: 404/503
end
else lesson read failed
A-->>U: 404/503 as applicable
end
```

## L03 레슨 상세
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L2
participant DB as lessons
participant O as Operations
U->>A: GET /lessons/id
A->>L: authorized context, lesson_id
L->>DB: read owned active records
DB-->>L: lesson rows or error
alt lesson rows confirmed
L->>O: O2 context and exact current linked targets
O-->>L: record facts or error
L->>L: omit never observed; compare only confirmed comparable values; preserve observed_at; pair latest error with attempted_at
alt read confirmed
L-->>A: rows and linked observation facts
A->>A: project full observations and stable platform IDs; omit record_id
A-->>U: 200 draft latest applied materials observations
else rejected or unavailable
A-->>U: 404/503
end
else lesson read failed
A-->>U: 404/503 as applicable
end
```

## L04 초안 저장
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L3
participant DB as lessons
U->>A: PUT /lessons/id/draft with content and materials
A->>L: authorized context, lesson_id, content, materials
L->>L: validate content and L7 scoped links; preserve protected and unlinked refs
L->>DB: atomic scoped save with protected material refs
DB-->>L: commit outcome and lesson_id
alt commit confirmed
L-->>A: confirmed mutation outcome
A-->>U: 200 data null
else rejected or unavailable
A-->>U: 404/409/422/503 as applicable
end
```

## L05 최신본 확정
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L4
participant DB as lessons
U->>A: PUT /lessons/id/latest with content and materials
A->>L: authorized context, lesson_id, content, materials
L->>L: validate content and L7 scoped links; preserve protected and unlinked refs; require nonempty latest
L->>DB: atomic scoped save with protected material refs
DB-->>L: commit outcome and lesson_id
alt commit confirmed
L-->>A: confirmed mutation outcome
A-->>U: 200 data null
else rejected or unavailable
A-->>U: 404/409/422/503 as applicable
end
```

## L06 레슨 삭제
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L5
participant DB as lessons
U->>A: DELETE /lessons/id
A->>L: authorized context, lesson_id, ALL
L->>DB: owned active gate and logical retirement
DB-->>L: commit outcome
alt commit confirmed
L-->>A: confirmed mutation outcome
A-->>U: 200 data null
else rejected or unavailable
A-->>U: 404/409/422/503 as applicable
end
```

## L07 초안 삭제
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L5
participant DB as lessons
U->>A: DELETE /lessons/id/draft
A->>L: authorized context, lesson_id, draft
L->>DB: remove draft and scoped pointers if another snapshot exists
DB-->>L: commit outcome, absent no-op or last snapshot conflict
alt commit confirmed or draft already absent
L-->>A: confirmed mutation outcome
A-->>U: 200 data null
else rejected or unavailable
A-->>U: 404/409/422/503 as applicable
end
```

## P01 플랫폼 조회
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant P as Reference P1
participant DB as platforms
U->>A: GET /platforms
A->>P: authorized list
P->>DB: platform and support evidence
DB-->>P: rows and evidence or error
alt read confirmed
P->>P: group by homepage_url; stable anchor ID; independent IMPORT support
P-->>A: platform_id, name, operations
A-->>U: 200 list
else storage failure
P-->>A: error
A-->>U: 503
end
```

## W01 업무 준비
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant L as Lesson L2
participant P as Reference P2
participant D as External domain
participant O as Operations
U->>C: operation, targets
C->>C: A2 and validate request
loop each target
C->>L: context,lesson_id
L-->>C: latest,materials,applied,basis or error
alt lesson facts confirmed and target resolvable
C->>C: CREATE uses lesson/platform; UPDATE/DELETE require exact applied URL
C->>P: platform_id,purpose,resolved target
P-->>C: ReferenceSnapshot,SupportFacts or error
alt supported and required target facts valid
alt CREATE or UPDATE with latest
C->>C: derive request correlation and fixed rules blob from request and pinned rules
C->>D: D2 context,content,materials,snapshot,support,purpose,target,correlation,rules pins
D->>D: transform and validate against pinned rules; unresolved inputs remain explicit
D-->>C: items,unresolved,readiness,pins,errors,applied_diff
else DELETE with exact applied target
C->>C: empty inputs; derive deletion impact from applied and remaining snapshots
else missing required facts
C->>C: missing or blocking error
end
else unavailable or invalid target
C->>C: executable false and errors
end
else lesson read failed or target missing
C->>C: executable false and blocking error
end
C->>C: project exact target_url, changes from applied_diff, inputs,missing,errors,effects,executable; validate operation-specific projection
end
alt any executable
C->>O: durable preparation basis including exact target and expected changes, and expiry
O-->>C: preparation_id or failure
alt durable confirmed
C-->>U: 200 preparation_id,targets
else persistence failed or unknown
C-->>U: 503
end
else none executable
C-->>U: 200 targets without preparation_id
end
```

## W03 업무 실행
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant L as Lesson L2/L6
participant P as Reference P2
participant D as External domain
participant O as Operations
participant B as Remote browser
participant R as Work control live state
U->>C: preparation_id,targets
C->>C: A2 validate request and owner scope
C->>O: O2 owned preparation and prior acceptance
O-->>C: PlanItems,pins,effects,prior work if any
alt identical prior selection
C-->>U: 202 existing work_id
else changed selection or invalid basis
C-->>U: 409 or applicable error
else valid new approval
C->>L: current basis for selected targets
L-->>C: current snapshots and targets
C->>P: current reference and support
P-->>C: current pins and support
C->>C: D3 compare basis and combined effects
alt basis unchanged and approval valid
C->>O: atomic REQUEST, RESPONSE and representative TASK with goal list
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
C->>R: publish owner,work_id,operation,deadline and execution ownership
loop approved target
C->>P: platform_id,purpose,target
P-->>C: snapshot,support
C->>L: context,lesson_id
L-->>C: current basis and target
C->>O: target TASK without execution claim
O-->>C: target task_id or failure
alt target TASK confirmed
C->>D: context,work,approval,prepared,target,execution,snapshot
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution; produce AccessDecision
opt interaction required
D-->>C: AccessDecision interaction_required
C->>R: publish scoped interaction URL,platform_id,expiry and waiting phase
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline; replace AccessDecision
D-->>C: access outcome
C->>R: clear interaction; publish running phase if valid
end
D->>D: recheck approval,identity,basis,effect and runtime constraints
opt structural failure and proven no transmission; exception enabled
D->>D: obtain and independently validate scoped recovery candidate or block
end
alt access and all gates valid
D->>O: separate TASK execution claim before effect linked to accepted goal
O-->>D: newly inserted claim_task_id or existing or unknown or failure
alt new claim committed and ownership valid
D->>B: approved action once
B-->>D: AttemptEvidence and observations
D->>D: D7 goal,target,approval,attempt,observations,identity_match
D->>O: END for claim_task_id with attempt outcome; reconcile unknown commit
D-->>C: goal_outcome,VerifiedEffect if confirmed,confirmed effects
else existing or unknown claim
D->>O: reread claim and END; recover evidence only
O-->>D: confirmed facts or unknown
D-->>C: recovered outcome or unknown; no new write
else claim rejected before any effect
D-->>C: not_reached, no write
end
else blocked or timeout
D-->>C: not_reached
end
alt confirmed effect requiring applied update
C->>L: L6 context,lesson_id,basis,target,VerifiedEffect,approved content/materials,target task_id
L->>O: target END referencing target task_id in same transaction
O-->>L: staged record_id or failure
L->>L: commit applied/materials and END only if staging succeeds; otherwise rollback
L-->>C: confirmed/failed/unknown persistence
else no applied update
C->>C: preserve applied
end
D->>B: release
else target TASK unavailable
C->>C: not_reached; no external write
end
C->>O: reconcile TASK by accepted request and goal index
O-->>C: existing TASK or proven absence or unknown
alt TASK absent confirmed
C->>O: create non-executing recovery TASK
O-->>C: task_id or failure
end
alt TASK confirmed
C->>O: ensure END referencing task_id with target IDs,URL,external_effect,applied_update,effects,error; reread on commit unknown
else record unavailable
C->>C: retain unresolved accepted goal; no representative END
end
end
C->>O: representative END referencing representative TASK only if every target and claim END confirmed
O-->>C: confirmed or unknown
alt representative END confirmed
C->>R: clear live ownership and interaction
else not confirmed
C->>R: retain recovery obligation; no new external effect
end
else acceptance failed
C-->>U: 503
end
end
else basis changed or approval invalid
C-->>U: 409 or applicable error
end
Note over C,D: unknown external effect never retried
```

## W02 외부 조회
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant L as Lesson L2
participant P as Reference P2
participant D as External domain
participant O as Operations
participant B as Remote browser
participant R as Work control live state
U->>C: targets platform_id and optional lesson_id
C->>C: A2 validate and normalize scopes
C->>O: atomic REQUEST, RESPONSE and representative TASK with goal list
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
C->>R: publish owner,work_id,operation,deadline and execution ownership
loop each requested scope
C->>L: context,lesson_id or account scope
L-->>C: exact linked target or link facts
C->>P: platform_id,READ,target
P-->>C: snapshot,support
C->>O: target TASK
O-->>C: task_id or failure
alt supported scope and task recorded
C->>D: context,target,execution,snapshot,support,work_id,purpose
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution; produce AccessDecision
opt interaction required
D-->>C: AccessDecision interaction_required
C->>R: publish scoped interaction URL,platform_id,expiry and waiting phase
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline; replace AccessDecision
D-->>C: access outcome
C->>R: clear interaction; publish running phase if valid
end
alt AccessDecision available
D->>D: D1 context,target,execution,snapshot,AccessDecision,scope
D->>B: read only
B-->>D: target and observations
D->>D: D7 goal,target,observations,scope,identity_match
D-->>C: CurrentObservation,goal_outcome,evidence
else denied or timeout
D-->>C: scope error and no invented observations
end
D->>B: release
else blocked
C->>C: scope error
end
C->>O: reconcile TASK by accepted request and goal index
O-->>C: existing TASK or proven absence or unknown
alt TASK absent confirmed
C->>O: create non-executing recovery TASK
O-->>C: task_id or failure
end
alt TASK confirmed
C->>O: ensure END referencing task_id with scope platform_id,optional lesson_id,items with URL/title/link/observation,error; reread on commit unknown
else record unavailable
C->>C: retain unresolved accepted goal; no representative END
end
end
C->>O: representative END referencing representative TASK only if every scope END confirmed
O-->>C: confirmed or unknown
alt representative END confirmed
C->>R: clear live ownership and interaction
else not confirmed
C->>R: retain recovery obligation; no new external effect
end
else acceptance failed
C-->>U: 409/422/503 as applicable
end
```

## W04 업무 결과 조회
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control A2
participant O as Operations O2
participant R as Work control live state
U->>C: GET /works/work_id
C->>O: context,work_id
O-->>C: owned REQUEST,TASK,END facts or error
alt valid representative END and exact one-to-one accepted goal/result match
C-->>U: 200 operation,ended,typed results
else END present but incomplete, duplicate or mismatched goals
C-->>U: 503
else accepted request without END
C->>R: work_id and owner scope
R-->>C: owner-bound work_id, execution ownership, phase, deadline, optional scoped interaction or unavailable
alt valid waiting interaction
C-->>U: 200 operation,interaction_required,platform_id,url,expires_at
else valid running ownership
C-->>U: 200 operation,running
else durable acceptance and no start evidence before deadline
C-->>U: 200 operation,accepted
else lost ownership or inconsistent
C-->>U: 503
end
else missing or storage failure
C-->>U: 404/503
end
Note over C,R: GET does not resume or recover work
```

## I01 불러오기
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant L as Lesson L2/L6
participant P as Reference P2
participant D as External domain
participant O as Operations
participant B as Remote browser
participant R as Work control live state
U->>C: source work_id,targets platform_id/url/destination
C->>C: A2 validate request and owner scope; reject composite duplicates 422
C->>O: under account transaction lock, lookup owned prior acceptance by source READ and normalized full target/destination set
O-->>C: exact prior work or confirmed absence or unknown
alt exact prior acceptance
C-->>U: 202 original work_id and Location; no new work
else lookup unknown
C-->>U: 503; no new work
else confirmed absence
C->>O: O2 owned ended READ evidence
O-->>C: confirmed unlinked selection facts
C->>L: destination ownership, existing links and active import conflicts under same account lock
L-->>C: destination basis or conflict; null means new UUID at commit
alt source and destination valid
C->>O: atomic REQUEST, RESPONSE and representative TASK with normalized goal list; release lock on commit or rollback
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
C->>R: publish owner,work_id,operation,deadline and execution ownership
loop each selection
C->>P: platform_id,IMPORT,target
P-->>C: snapshot,support
C->>O: target TASK
O-->>C: task_id or failure
alt supported scope and task recorded
C->>D: context,target,execution,snapshot,support,work_id,purpose
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution; produce AccessDecision
opt interaction required
D-->>C: AccessDecision interaction_required
C->>R: publish scoped interaction URL,platform_id,expiry and waiting phase
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline; replace AccessDecision
D-->>C: access outcome
C->>R: clear interaction; publish running phase if valid
end
alt AccessDecision available
D->>D: D1 context,target,execution,snapshot,AccessDecision,detail scope
D->>B: exact read only
B-->>D: verified field candidates and evidence
D->>D: D7 identity and observation validation
D-->>C: verified fields or error
alt verified identity and sufficient evidence
C->>D: reverse mapping target,verified_fields,reference
D-->>C: Content,Materials,unmapped_fields,errors
alt valid content and no blocking errors
C->>L: L6 context,destination,basis,target,confirmed Content,Materials,target task_id
L->>L: recheck links and allocate UUID if new
L->>O: target END insert in same transaction
O-->>L: staged record_id or failure
L->>L: commit applied/materials and END only if staging succeeds; otherwise rollback
L-->>C: lesson_id and mutation outcome
else mapping blocked
C->>C: failed or unknown
end
else evidence insufficient
C->>C: failed or unknown
end
else access blocked
C->>C: not_reached
end
D->>B: release
else blocked
C->>C: not_reached
end
C->>O: reconcile TASK by accepted request and goal index
O-->>C: existing TASK or proven absence or unknown
alt TASK absent confirmed
C->>O: create non-executing recovery TASK
O-->>C: task_id or failure
end
alt TASK confirmed
C->>O: ensure END referencing task_id with platform_id,URL,destination/result lesson_id,result,error; reread on commit unknown
else record unavailable
C->>C: retain unresolved accepted goal; no representative END
end
end
C->>O: representative END referencing representative TASK only if every target END confirmed
O-->>C: confirmed or unknown
alt representative END confirmed
C->>R: clear live ownership and interaction
else not confirmed
C->>R: retain recovery obligation; no new external effect
end
else acceptance failed
C-->>U: 503
end
else rejected
C-->>U: 404/409/422/503 as applicable
end
end
```

## 연결 검토 잔여
17개 다이어그램 작성. A1/A3/A4/A5/L1/L3/L4/L5 기존 wire 출력과 최신 HTTP projection 차이는 최신 상세 계약 우선. 기존 AI 통합 문서에 R05 v1.0 핀 및 R04 v0.8 handoff 확인. 로컬 실행기/기존 sync 전제는 최신 원격 브라우저/202 계약으로 대체. I01 역변환 내부 계약 및 신규 applied-only 생성은 기존 L6 확장 필요 후보. W04 활성 상태/interaction의 실제 출처, 기록 원자성, 플랫폼 ID 매핑, 실패/타임아웃 세부 분기 및 다이어그램 렌더 검증은 후속 정합성 검증. 기존 통합 문서, DB, OpenAPI 변경 없음.

## 상세 데이터 보완 기준
SERVICE-API-SEQUENCE-DATA-20261220.md blob 83e3cb0f2e2988cf975340d3fe76899e6533f091의 01~07 후보 반영. 플랫폼 ID 08 정정 후보: homepage_url 그룹의 최초 생성 행을 영구 anchor로 사용(Reference null 포함). 최초 행은 그룹 생성 시 지정하고 보존, ID 재사용/행 삭제/그룹 URL 변경 금지. 기존 그룹은 최소 id를 초기 anchor로 선택하는 이관 후보이며 기존 공개 ID 변경 여부 확인 필요. 신규 행은 같은 그룹에만 추가하고 anchor보다 작은 ID 삽입 금지. P1은 anchor id, P2는 anchor→최대 reference.version의 실제 행 id를 해석. reference 없는 그룹도 anchor 유지, 지원 unverified. applied에는 실제 세대 행 ID 유지, 응답 시 anchor 투영. SQL 현재 보장하지 않는 불변성은 trusted writer 및 이관 검증 필요. 사용자 명시 확정 전 후보이며 DB 변경 없음. 상세 매핑 문서의 기존 최초 비null 기준보다 본 절 우선 후보. 렌더 및 실행 검증 미수행.

## 2차 보완
검증 보고서 9543e69 기준 17개 도식 보완. 수락 후 모든 대상 종료 또는 복구 의무, 실행 전 claim, 로그인 재확인, 역변환 차단, 내부 결과/HTTP 투영 구분 반영. 복구 의무의 영속화 및 실제 타입/렌더/DB/실행 검증은 남음. 새 API/DB 변경 없음.

## 3차 보완
재검증 ecd1b4a의 잔여 10개만 수정. AI runtime 기준 19ae9bdd60cd9b1f9f3a7802333079177da876d9. 복구 원천은 accepted REQUEST 목표 목록; TASK/END 재조회, 확인된 부재에서만 비실행 복구 TASK 생성. 대표 END는 모든 목표 종료 확인 후. 실행 claim TASK 자체의 종료 및 대상 TASK와의 관계, 동시성 보장, live state 구현, 실제 역변환 규칙은 추가 계약 검증 필요. 실제 DB/렌더 미검증.

## API 설계 범위 고정
D2 및 예외 후보 내부 구현은 black box. 기존 팀원 설계 변경/완료를 요구하지 않는다. API 계약은 입력, 출력, 차단 조건만 고정. W02 복구는 각 목표 루프 내부. W03 claim END와 target END 구분. 실제 claim 불명은 재조회 전 쓰기 금지. 대표 TASK는 수락 시 REQUEST에 연결하고 대표 END는 해당 TASK 참조. 목표 TASK는 REQUEST+goal_index+role로 식별, 동시 생성은 동일 work 소유권으로 직렬화; 구현 제약 검증은 후속. W04 live state는 작업 제어의 유효 소유권/기한/개입 정보, 저장 기술 미지정. I01 역변환 세부 알고리즘은 범위 밖, Content/Materials 유효성 및 근거 부족 차단만 계약. 플랫폼 anchor는 기존 후보 유지. 논리 API 설계 기준, 구현/렌더 미검증.

## 최종 대조 보완
a89ee45의 7개 지적 반영. 수락/종료 기록과 live state 발행, 신규 claim만 실행 허가, 조회/저장 실패 차단, 결과 필드 근거 명시. 기존 claim 또는 불명은 근거 복구만 허용. 구현 기술과 팀원 내부 설계는 범위 밖.
