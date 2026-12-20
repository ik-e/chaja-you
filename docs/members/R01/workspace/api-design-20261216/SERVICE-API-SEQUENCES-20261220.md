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
A->>G: verify proof / keys
A->>DB: verified sub lookup or create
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
A->>L: restricted owned ALL retirement
A->>O: retirement and cleanup evidence
A->>DB: atomic account and lesson retirement with evidence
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
U->>A: DELETE /auth/session
alt valid CSRF or allowed expired session cleanup
A-->>U: 200 expire cookies
else invalid origin or CSRF
A-->>U: 403
end
Note over U,A: close remote view; no server session store or global revocation
```

## L01 레슨 생성
```mermaid
sequenceDiagram
participant U as UI
participant A as Request control A2
participant L as Lesson L1
participant DB as lessons
participant O as Operations
U->>A: POST /lessons
A->>L: authorized context, snapshot_type, content, materials
L->>L: L7 validate scoped material links
L->>DB: atomic scoped save
alt commit confirmed
L-->>A: 201 lesson_id
A-->>U: 201 lesson_id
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
L->>O: O2 current linked observation evidence
O-->>L: record facts
alt read confirmed
L-->>A: 200 summaries and observations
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
L->>O: O2 current linked observation evidence
O-->>L: record facts
alt read confirmed
L-->>A: 200 draft latest applied materials observations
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
participant O as Operations
U->>A: PUT /lessons/id/draft
A->>L: authorized context, lesson_id, content, materials
L->>L: L7 validate scoped material links
L->>DB: atomic scoped save
alt commit confirmed
L-->>A: 200 data null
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
participant O as Operations
U->>A: PUT /lessons/id/latest
A->>L: authorized context, lesson_id, content, materials
L->>L: L7 validate scoped material links
L->>DB: atomic scoped save
alt commit confirmed
L-->>A: 200 data null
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
participant O as Operations
U->>A: DELETE /lessons/id
A->>L: authorized context, lesson_id, ALL
L->>DB: logical retirement
alt commit confirmed
L-->>A: 200 data null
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
participant O as Operations
U->>A: DELETE /lessons/id/draft
A->>L: authorized context, lesson_id, draft
L->>DB: remove draft if another snapshot exists
alt commit confirmed
L-->>A: 200 data null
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
P->>P: group by homepage_url; stable anchor ID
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
participant D as D2 conversion
participant O as Operations
U->>C: operation, targets
loop each target
C->>L: owned latest/materials/applied as needed
C->>P: platform_id, purpose, target
P-->>C: ReferenceSnapshot, SupportFacts
opt CREATE or UPDATE
C->>D: context, content, materials, snapshot, support, purpose, target, correlation, rules pins
D-->>C: run_status, items, unresolved, readiness, pins, signals, errors
end
C->>C: project inputs, missing, errors, effects, executable
end
opt any executable
C->>O: durable preparation basis
O-->>C: preparation_id
end
C-->>U: 200 target preparation results
Note over C,O: persistence failure cannot return usable approval
```

## W03 업무 실행
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control D3
participant O as Operations
participant D as D4/D5/D6 and D7
participant P as Reference P2/P3
participant B as Remote browser
participant X as External platform
participant L as Lesson L6
U->>C: preparation_id, selected targets
C->>O: O2 context, preparation_id
O-->>C: prepared inputs, pins, effects
C->>C: D3 validate selected targets and ApprovalScope
C->>O: O1 durable acceptance with approval
alt accepted
C-->>U: 202 work_id
loop approved target
C->>D: approved PlanItems, pins, scope
D->>P: platform_id, purpose, target
P-->>D: ReferenceSnapshot, SupportFacts
D->>D: D8 context, target, purpose, work, execution
D->>B: isolated browser and exact target
opt login needed
D->>C: AccessDecision interaction_required
C->>C: issue scoped remote view URL and expiry
U->>C: W04 work_id
C-->>U: interaction platform_id, url, expires_at
U->>B: direct login via authorized remote view
end
D->>D: verify approval, target, effect and transmission gate
alt authorized and proven safe
D->>B: approved action once
B->>X: external effect
D->>B: observe actual result
D->>D: D7 goal, target, approval, AttemptEvidence, observations, identity_match
opt confirmed effect
D->>L: verified effect and evidence
L->>O: insert target END within same transaction
O-->>L: record_id
L->>L: applied/materials update and commit atomically
end
else blocked or unknown
D->>O: no further write, target result
end
D->>B: release browser
end
C->>O: representative END
else rejected
C-->>U: 409/422/503
end
```

## W02 외부 조회
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant O as Operations
participant L as Lesson L2
participant P as Reference P2
participant D as D1/D7
participant B as Remote browser
participant X as External platform
U->>C: targets platform_id and optional lesson_id
C->>O: durable acceptance
C-->>U: 202 work_id
loop each scope
C->>L: owned linked targets or account link facts
C->>P: read reference
C->>D: context, Target union, execution, snapshot, AccessDecision, scope
D->>B: open isolated browser
opt login needed
D->>C: AccessDecision interaction_required
C->>C: issue scoped remote view URL and expiry
U->>C: W04 work_id
C-->>U: interaction platform_id, url, expires_at
U->>B: direct login
end
B->>X: read only
D->>D: D7 goal, target, observations, scope, identity_match
D-->>C: CurrentObservation, goal_outcome, exact target evidence
C->>O: scoped result or error
D->>B: release
end
C->>O: representative END
Note over L,O: no applied mutation
```

## W04 업무 결과 조회
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control A2
participant O as Operations O2
U->>C: GET /works/work_id
C->>O: O2 context, work_id
O-->>C: REQUEST, TASK, END facts
C->>C: combine durable facts with live execution ownership and interaction
alt ended
O-->>C: representative END and results
C-->>U: 200 operation, ended, results
else active interaction
C-->>U: 200 interaction_required, platform_id, url, expires_at
else accepted or running
C-->>U: 200 operation and status
else missing or inconsistent
C-->>U: 404/503
end
Note over C,O: no external call or resume
```

## I01 불러오기
```mermaid
sequenceDiagram
participant U as UI
participant C as Request control
participant O as Operations
participant D as D1/D7
participant B as Remote browser
participant L as Lesson L6
U->>C: source work_id, selected URL and destination
C->>O: verify owned READ evidence and accept
alt valid selection
C-->>U: 202 work_id
loop selected registration
C->>D: exact target read
D->>B: remote browser read only
opt login needed
D->>C: AccessDecision interaction_required
C->>C: issue scoped remote view URL and expiry
U->>C: W04 work_id
C-->>U: interaction platform_id, url, expires_at
U->>B: direct login
end
D-->>C: verified external content
C->>D: target, verified_fields, reference
D-->>C: Content, Materials, unmapped_fields, errors
C->>L: context, destination UUID or null, basis, target, confirmed content
L->>L: recheck duplicate links; allocate UUID for new applied-only lesson
L->>O: insert target END within same transaction
O-->>L: record_id
L->>L: applied/materials commit atomically
D->>B: release
end
C->>O: representative END
else invalid or conflict
C-->>U: 404/409/422/503
end
Note over C,L: reverse mapping interface gap; no external write
```

## 연결 검토 잔여
17개 다이어그램 작성. A1/A3/A4/A5/L1/L3/L4/L5 기존 wire 출력과 최신 HTTP projection 차이는 최신 상세 계약 우선. 기존 AI 통합 문서에 R05 v1.0 핀 및 R04 v0.8 handoff 확인. 로컬 실행기/기존 sync 전제는 최신 원격 브라우저/202 계약으로 대체. I01 역변환 내부 계약 및 신규 applied-only 생성은 기존 L6 확장 필요 후보. W04 활성 상태/interaction의 실제 출처, 기록 원자성, 플랫폼 ID 매핑, 실패/타임아웃 세부 분기 및 다이어그램 렌더 검증은 후속 정합성 검증. 기존 통합 문서, DB, OpenAPI 변경 없음.

## 상세 데이터 보완 기준
SERVICE-API-SEQUENCE-DATA-20261220.md blob 83e3cb0f2e2988cf975340d3fe76899e6533f091의 01~07 후보 반영. 플랫폼 ID 08 정정 후보: homepage_url 그룹의 최초 생성 행을 영구 anchor로 사용(Reference null 포함). 최초 행은 그룹 생성 시 지정하고 보존, ID 재사용/행 삭제/그룹 URL 변경 금지. 기존 그룹은 최소 id를 초기 anchor로 선택하는 이관 후보이며 기존 공개 ID 변경 여부 확인 필요. 신규 행은 같은 그룹에만 추가하고 anchor보다 작은 ID 삽입 금지. P1은 anchor id, P2는 anchor→최대 reference.version의 실제 행 id를 해석. reference 없는 그룹도 anchor 유지, 지원 unverified. applied에는 실제 세대 행 ID 유지, 응답 시 anchor 투영. SQL 현재 보장하지 않는 불변성은 trusted writer 및 이관 검증 필요. 사용자 명시 확정 전 후보이며 DB 변경 없음. 상세 매핑 문서의 기존 최초 비null 기준보다 본 절 우선 후보. 렌더 및 실행 검증 미수행.
