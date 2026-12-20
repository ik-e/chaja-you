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
opt verification keys needed
A->>G: retrieve verification keys
G-->>A: public keys
end
A->>A: verify proof signature, issuer, audience, expiry, subject
A->>DB: verified sub lookup or create if absent
DB-->>A: active committed account or retired/error
alt active and committed
A-->>U: 303 / + session and CSRF cookies
else invalid, retired or unknown
A-->>U: 303 /login?error=code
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
A-->>U: 200 data null
else invalid or unavailable
A-->>U: 401/403/503
end
```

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
A->>L: restricted owned ALL retirement in same transaction
A->>O: retirement facts and cleanup obligation in same transaction
A->>DB: atomic account and lesson retirement with evidence
DB-->>A: commit outcome
alt committed
A-->>U: 200 clear cookies
else conflict or unknown
A-->>U: 409/503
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
L->>O: O2 current linked observation evidence
O-->>L: record facts
alt read confirmed
L-->>A: rows and linked observation facts
A->>A: project title,snapshots,review/student_requests,changed and attempted_at
A-->>U: 200 summaries and observations
else rejected or unavailable
A-->>U: 404/503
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
L->>O: O2 current linked observation evidence
O-->>L: record facts
alt read confirmed
L-->>A: rows and linked observation facts
A->>A: project full observations and stable platform IDs; omit record_id
A-->>U: 200 draft latest applied materials observations
else rejected or unavailable
A-->>U: 404/503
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
alt commit confirmed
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
P->>P: group by homepage_url; stable anchor ID; independent IMPORT support
P-->>A: platform_id, name, operations
A-->>U: 200 list or 503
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
participant B as Remote browser
U->>C: operation, targets
C->>C: A2 and validate request
loop each target
C->>L: context,lesson_id
L-->>C: latest,materials,applied,basis or error
C->>P: platform_id,purpose,resolved target
P-->>C: ReferenceSnapshot,SupportFacts or error
alt supported and required target facts valid
alt CREATE or UPDATE with latest
C->>D: D2 context,content,materials,snapshot,support,purpose,target,correlation,rules pins
D-->>C: items,unresolved,readiness,pins,errors
else DELETE with exact applied target
C->>C: empty inputs and deletion impact
else missing required facts
C->>C: missing or blocking error
end
else unavailable or invalid target
C->>C: executable false and errors
end
C->>C: project inputs,missing,errors,effects,executable
end
alt any executable
C->>O: durable preparation basis and expiry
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
participant L as Lesson L2
participant P as Reference P2
participant D as External domain
participant O as Operations
participant B as Remote browser
U->>C: preparation_id,targets
C->>O: O2 owned preparation and prior acceptance
O-->>C: PlanItems,pins,effects,prior work if any
alt identical prior selection
C-->>U: 202 existing work_id
else changed selection or invalid basis
C-->>U: 409 or applicable error
else valid new approval
C->>C: D3 ApprovalScope and combined effects
C->>O: atomic durable acceptance
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
loop approved target
C->>P: platform_id,purpose,target
P-->>C: snapshot,support
C->>L: context,lesson_id
L-->>C: current basis and target
C->>D: context,work,approval,prepared,target,execution,snapshot
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution
opt interaction required
D-->>C: AccessDecision interaction_required
C->>C: scoped view URL and expiry
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline
end
D->>D: recheck approval,identity,basis,effect and runtime constraints
alt access and all gates valid
D->>O: TASK execution claim before effect
O-->>D: task_id or failure
alt claim confirmed
D->>B: approved action once
B-->>D: AttemptEvidence and observations
D->>D: D7 goal,target,approval,attempt,observations,identity_match
D-->>C: goal_outcome,VerifiedEffect if confirmed,confirmed effects
else claim failed or unknown
D-->>C: not_reached, no write
end
else blocked or timeout
D-->>C: not_reached
end
alt confirmed effect requiring applied update
C->>L: L6 context,lesson_id,basis,target,VerifiedEffect
L->>O: target END insert in same transaction
O-->>L: record_id
L->>L: applied/materials commit or rollback
L-->>C: confirmed/failed/unknown persistence
else no applied update
C->>C: preserve applied
end
C->>O: ensure exactly one target END or recovery obligation
D->>B: release
end
C->>O: representative END after all target ENDs
else acceptance failed
C-->>U: 503
end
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
U->>C: targets platform_id and optional lesson_id
C->>C: A2 validate and normalize scopes
C->>O: durable REQUEST and RESPONSE
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
loop each requested scope
C->>L: context,lesson_id or account scope
L-->>C: exact linked target or link facts
C->>P: platform_id,READ,target
P-->>C: snapshot,support
C->>O: target TASK
O-->>C: task_id or failure
alt valid scope and task recorded
C->>D: context,target,execution,snapshot
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution
opt interaction required
D-->>C: AccessDecision interaction_required
C->>C: scoped view URL and expiry
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline
end
alt access available
D->>B: D1 read only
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
C->>O: scope END or durable recovery obligation
end
C->>O: representative END after all scope results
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
alt valid representative END
C-->>U: 200 operation,ended,typed results
else accepted request without END
C->>R: work_id and owner scope
R-->>C: live ownership,interaction,deadline or unavailable
alt valid waiting interaction
C-->>U: 200 interaction_required and scoped connection
else valid running ownership
C-->>U: 200 running
else accepted not started
C-->>U: 200 accepted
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
participant L as Lesson L2
participant P as Reference P2
participant D as External domain
participant O as Operations
participant B as Remote browser
U->>C: source work_id,targets platform_id/url/destination
C->>O: O2 owned ended READ evidence
O-->>C: confirmed unlinked selection facts
C->>L: destination ownership and duplicate checks
L-->>C: destination basis or conflict
C->>O: durable acceptance if valid
O-->>C: work_id or failure
alt accepted
C-->>U: 202 work_id and Location
loop each selection
C->>P: platform_id,IMPORT,target
P-->>C: snapshot,support
C->>O: target TASK
O-->>C: task_id or failure
alt valid scope and task recorded
C->>D: context,target,execution,snapshot
D->>B: allocate isolated browser
D->>D: D8 context,target,purpose,work,execution
opt interaction required
D-->>C: AccessDecision interaction_required
C->>C: scoped view URL and expiry
U->>C: W04 work_id
C-->>U: interaction
U->>B: direct login
D->>D: D8 reobserve identity and permission before deadline
end
alt access available
D->>B: D1 exact read only
B-->>D: verified field candidates and evidence
D->>D: D7 identity and observation validation
D-->>C: verified fields or error
alt verified identity and sufficient evidence
C->>D: reverse mapping target,verified_fields,reference
D-->>C: Content,Materials,unmapped_fields,errors
alt valid content and no blocking errors
C->>L: L6 context,destination,basis,target,confirmed content
L->>L: recheck links and allocate UUID if new
L->>O: target END insert in same transaction
O-->>L: record_id
L->>L: applied/materials commit or rollback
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
C->>O: ensure target END or recovery obligation
end
C->>O: representative END after all target ENDs
else rejected
C-->>U: 404/409/422/503 as applicable
end
```

## 연결 검토 잔여
17개 다이어그램 작성. A1/A3/A4/A5/L1/L3/L4/L5 기존 wire 출력과 최신 HTTP projection 차이는 최신 상세 계약 우선. 기존 AI 통합 문서에 R05 v1.0 핀 및 R04 v0.8 handoff 확인. 로컬 실행기/기존 sync 전제는 최신 원격 브라우저/202 계약으로 대체. I01 역변환 내부 계약 및 신규 applied-only 생성은 기존 L6 확장 필요 후보. W04 활성 상태/interaction의 실제 출처, 기록 원자성, 플랫폼 ID 매핑, 실패/타임아웃 세부 분기 및 다이어그램 렌더 검증은 후속 정합성 검증. 기존 통합 문서, DB, OpenAPI 변경 없음.

## 상세 데이터 보완 기준
SERVICE-API-SEQUENCE-DATA-20261220.md blob 83e3cb0f2e2988cf975340d3fe76899e6533f091의 01~07 후보 반영. 플랫폼 ID 08 정정 후보: homepage_url 그룹의 최초 생성 행을 영구 anchor로 사용(Reference null 포함). 최초 행은 그룹 생성 시 지정하고 보존, ID 재사용/행 삭제/그룹 URL 변경 금지. 기존 그룹은 최소 id를 초기 anchor로 선택하는 이관 후보이며 기존 공개 ID 변경 여부 확인 필요. 신규 행은 같은 그룹에만 추가하고 anchor보다 작은 ID 삽입 금지. P1은 anchor id, P2는 anchor→최대 reference.version의 실제 행 id를 해석. reference 없는 그룹도 anchor 유지, 지원 unverified. applied에는 실제 세대 행 ID 유지, 응답 시 anchor 투영. SQL 현재 보장하지 않는 불변성은 trusted writer 및 이관 검증 필요. 사용자 명시 확정 전 후보이며 DB 변경 없음. 상세 매핑 문서의 기존 최초 비null 기준보다 본 절 우선 후보. 렌더 및 실행 검증 미수행.

## 2차 보완
검증 보고서 9543e69 기준 17개 도식 보완. 수락 후 모든 대상 종료 또는 복구 의무, 실행 전 claim, 로그인 재확인, 역변환 차단, 내부 결과/HTTP 투영 구분 반영. 복구 의무의 영속화 및 실제 타입/렌더/DB/실행 검증은 남음. 새 API/DB 변경 없음.
