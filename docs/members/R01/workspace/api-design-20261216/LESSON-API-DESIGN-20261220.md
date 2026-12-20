# 레슨 API 상세 설계 후보 — 2026-12-20
TASK-071. 내부 모듈 연결 및 OpenAPI 통합은 전체 API 설계 후. 근거 W05 user stories/action ledger @cb4760becfba52909744de4bce2a217c1c80dbe7, DB V11 DDL/JSON schema @6837c4ed0e2a6f453fca6e2ffd589b832f7a4928, 기존 OpenAPI V16. L01~L07은 문서용 ID.
## 목록 및 요구 연결
L01 POST /lessons US06/10/12; L02 GET /lessons US07/11; L03 GET /lessons/{lesson_id} US07/11/14; L04 PUT /lessons/{lesson_id}/draft US08/09/10; L05 PUT /lessons/{lesson_id}/latest US09/12; L06 DELETE /lessons/{lesson_id} US45; L07 DELETE /lessons/{lesson_id}/draft US13. 기존 generic snapshots/{kind} 대신 draft 전용 권장: US13 명시 요구 존재, latest 개별 삭제 근거 미확인. 마지막 draft만 있는 경우 409 및 명시 레슨 삭제 안내. US14 과거 명령 정확 회수는 최신 합의의 현재 상태 조회/불명 유지로 축소된 범위임을 기록. 자동 재저장 금지.
## 공통 계약
HTTPS, session cookie, 쓰기 CSRF cookie/header 및 Origin, 계정 활성/소유권. Content-Type application/json (body 있을 때). 응답 code:string,message:string,data:object|array|null, X-Request-ID 응답 헤더. 개인 응답 캐시 금지. 타인/없는/폐기 레슨 404로 통일. UUID path 필수. 400 구문, 401 AUTH_REQUIRED, 403 CSRF_INVALID/ACCOUNT_RETIRED, 404 NOT_FOUND (대상 API), 409 CONFLICT (보호 참조/마지막 저장본 등), 422 VALIDATION_ERROR (입력 제약), 500 INTERNAL_ERROR, 503 UNAVAILABLE. 적용 가능한 오류만 사용. 오류 data:null; 쓰기 커밋 불명은 503 MUTATION_UNKNOWN, 확정 실패와 구별. DB 커밋 확인 또는 신뢰 가능한 영속 결과 근거 없이는 성공 단정 금지. 계정 폐기와 레슨 쓰기는 동일 계정 관문에서 직렬화하고 트랜잭션 내 활성 계정/소유권을 재검증한다. 동시 저장은 마지막 성공 커밋 우선, 자동 재실행 금지. 실제 보안 설정 미확정.
## 공통 데이터 계약
Content: DB V11 Lesson_Content 전체 schema 참조 (profile/lesson 선택, 추가 필드 금지). profile: description, summary, credentials, contacts, activity_name, headline. lesson: title, description, summary, keywords, packages, faq, notice. 모든 중첩 타입/제약은 고정 SHA의 JSON schema를 그대로 적용. 빈 초안 허용. 최신본은 재귀적으로 비어 있지 않은 실제 입력값(문자열, 수치, 불리언 등)이 하나 이상 존재해야 한다. 빈 객체/배열만으로는 확정 불가; 플랫폼 필수 입력은 준비 단계에서 검증. materials: array of {url:string,targets:string[]}; DB V11 정확 URL/JSON pointer 규칙. 저장 요청에는 해당 저장본 경로만 허용, 다른 저장본 연결 보존, 동일 URL 병합, 중복/잘못된 포인터 거절. targets 빈 배열은 미연결 자료를 의미한다. 요청 materials는 선택 저장본 연결과 공통 미연결 자료 목록의 전체 교체다. 기존 다른 저장본 연결은 항상 보존한다. 기존 미연결 URL을 유지하려면 요청에 포함하고, 생략하면 제거한다. 요청 []는 선택 저장본 연결과 미연결 자료를 모두 제거하되 다른 저장본 연결은 보존한다. URL별 다른 저장본 연결과 요청 연결을 합집합으로 병합하고, 연결이 없고 요청에 없는 URL은 제거한다. L07은 draft 연결만 제거하며 기존 미연결 자료는 보존한다. 외부 원본 삭제/자동 URL fetch 금지. applied: null 또는 [{platform_id:integer,url:string,record_id:integer,content:Content}], DB schema 참조; record_id는 내부 기록 식별자로 응답에서 제외한다. 읽기 응답 Lesson={lesson_id:uuid,snapshots:{draft:Content|null,latest:Content|null,applied:array|null},materials:array}. applied 공개 항목 platform_id,url,content; 내부 record_id 제외. last_observation은 별도 결과 영역 검토 전 제외. account_id/version/retired_at 내부. created_at/updated_at 목록 정렬/표시 필요성 확인 전 제외. 
## 상세 API
### L01 레슨 생성
POST /lessons. Authorization 공통 쓰기. Query 없음. Body {kind:"draft"|"latest",content:Content,materials:array} 모두 필수. 예 {"kind":"draft","content":{"lesson":{"title":"기타 레슨"}},"materials":[]}. 서버 UUID 발급, 최초 저장본과 자료 원자 생성. latest 선택은 명시 확정 의사. 201 Location:/lessons/{lesson_id}, {"code":"SUCCESS","message":"레슨이 생성되었습니다.","data":Lesson}. 오류 400/401/403/422/500/503, 보호 충돌 근거 있을 때 409. 응답 유실 시 L02/L03으로 현재 상태 확인, 특정 생성 식별 불가면 unknown; 자동 재생성 금지.
### L02 레슨 목록
GET /lessons. Authorization 읽기. Body/query 없음(페이지네이션/검색은 현재 필요성 확인 전 제외). 200 {"code":"SUCCESS","message":"레슨 목록을 조회했습니다.","data":[{"lesson_id":"123e4567-e89b-42d3-a456-426614174000","title":"기타 레슨","has_draft":true,"has_latest":false,"has_applied":false}]}. 빈 목록 data:[]; 본인 활성 레슨만. title은 latest, draft, applied 순서로 최초 비어 있지 않은 lesson.title 선택, 없으면 null(UI 제목 없음 표시). applied 복수는 저장 배열 순서. 목록 요약은 UI 확인 전 후보. 오류 401/403/500/503.
### L03 레슨 상세
GET /lessons/{lesson_id}. Authorization 읽기. Path UUID 필수, query/body 없음. 200 {"code":"SUCCESS","message":"레슨을 조회했습니다.","data":Lesson}. 저장본 부재 null, 조회 실패는 오류. 외부 신규 조회 없음. 오류 400/401/403/404/500/503.
### L04 초안 저장
PUT /lessons/{lesson_id}/draft. Authorization 쓰기. Path UUID 필수, query 없음. Body {content:Content,materials:array} 모두 필수. 예 {"content":{"lesson":{"title":"기타 레슨"}},"materials":[]}. draft 전체 교체, latest/applied 보존, 자료 연결 원자 변경. 200 {"code":"SUCCESS","message":"초안을 저장했습니다.","data":Lesson}. 오류 400/401/403/404/409/422/500/503. 응답 유실 시 L03 현재 값 확인, 자동 재저장 금지.
### L05 최신본 확정
PUT /lessons/{lesson_id}/latest. L04와 동일 req 타입. 명시 확정 요청, latest 전체 교체, draft/applied 및 기존 승인 입력 보존. 200 {"code":"SUCCESS","message":"최신본을 저장했습니다.","data":Lesson}. 오류 L04와 동일. 외부 실행 승인 아님.
### L06 레슨 삭제
DELETE /lessons/{lesson_id}. Authorization 쓰기. Path UUID 필수, query/body 없음. UI에서 L03의 applied 정보를 바탕으로 외부 등록물 잔존 가능성과 내부 삭제 영향을 고지 후 명시 요청. applied는 마지막 확인 정보이지 현재 외부 상태 증명 아님. 서버는 삭제 시 보호 참조 및 진행 업무를 재검증하고 충돌 시 409; 필요한 내부 정리가 완료되지 않으면 삭제하지 않는다. 보호 참조/진행 업무 충돌 409; 논리 폐기 및 기존 저장본/자료/로그 보존, 외부 삭제 없음. 200 {"code":"SUCCESS","message":"레슨이 삭제되었습니다.","data":null}. 오류 400/401/403/404/409/500/503. 응답 유실 시 목록/상세 현재 상태 확인, 과거 성공 단정 금지.
### L07 초안 삭제
DELETE /lessons/{lesson_id}/draft. Authorization 쓰기. Path UUID 필수, query/body 없음. draft만 null로 변경하고 해당 자료 연결 제거, latest/applied 보존. draft 부재는 200 no-op. 마지막 저장본이면 409, 레슨 삭제 안내. 보호 참조 충돌 409. 200 {"code":"SUCCESS","message":"초안이 삭제되었습니다.","data":null}. 오류 L06와 동일. 응답 유실 시 L03 확인.
## 시퀀스 상세
### L01
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: POST /lessons
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 malformed; 401 auth; 403 permission; 422 invalid content
 else valid
 B->>D: Create UUID and snapshot and materials atomically
 alt protected conflict or last snapshot constraint if applicable
 B-->>U: 409 CONFLICT
 else no conflict
 alt commit confirmed
 D-->>B: committed
 alt response received
 B-->>U: 201 Lesson and Location
 else response lost
 B--xU: 201 Lesson and Location
 U->>B: L02 list; identify only if unambiguous
 B-->>U: Current state only; no automatic replay
 end
 else commit unknown
 B-->>U: 503 MUTATION_UNKNOWN
 U->>B: L02 list; identify only if unambiguous
 B-->>U: Current state or unknown
 else confirmed failure
 B-->>U: 500 or 503
 end
 end
 end
```

### L02
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: GET /lessons
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 401 auth; 403 retired
 else valid
 B->>D: Read owned active lesson summaries
 alt read succeeded
 B-->>U: 200 array including empty
 else read failed
 B-->>U: 500 or 503
 end
 end
```

### L03
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: GET /lessons/{id}
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 invalid UUID; 401 auth; 403 retired
 else valid
 B->>D: Read owned active lesson
 alt missing or not owned
 B-->>U: 404 NOT_FOUND
 else target available
 alt read succeeded
 B-->>U: 200 Lesson
 else read failed
 B-->>U: 500 or 503
 end
 end
 end
```

### L04
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: PUT /lessons/{id}/draft
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 malformed; 401 auth; 403 permission; 422 invalid content
 else valid
 B->>D: Replace draft and scoped material links atomically
 alt missing or not owned
 B-->>U: 404 NOT_FOUND
 else target available
 alt protected conflict or last snapshot constraint if applicable
 B-->>U: 409 CONFLICT
 else no conflict
 alt commit confirmed
 D-->>B: committed
 alt response received
 B-->>U: 200 Lesson
 else response lost
 B--xU: 200 Lesson
 U->>B: L03 current draft and materials
 B-->>U: Current state only; no automatic replay
 end
 else commit unknown
 B-->>U: 503 MUTATION_UNKNOWN
 U->>B: L03 current draft and materials
 B-->>U: Current state or unknown
 else confirmed failure
 B-->>U: 500 or 503
 end
 end
 end
 end
```

### L05
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: PUT /lessons/{id}/latest
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 malformed; 401 auth; 403 permission; 422 invalid or empty latest
 else valid
 B->>D: Replace latest and scoped material links atomically
 alt missing or not owned
 B-->>U: 404 NOT_FOUND
 else target available
 alt protected conflict or last snapshot constraint if applicable
 B-->>U: 409 CONFLICT
 else no conflict
 alt commit confirmed
 D-->>B: committed
 alt response received
 B-->>U: 200 Lesson
 else response lost
 B--xU: 200 Lesson
 U->>B: L03 current latest and materials
 B-->>U: Current state only; no automatic replay
 end
 else commit unknown
 B-->>U: 503 MUTATION_UNKNOWN
 U->>B: L03 current latest and materials
 B-->>U: Current state or unknown
 else confirmed failure
 B-->>U: 500 or 503
 end
 end
 end
 end
```

### L06
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: DELETE /lessons/{id}
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 invalid UUID; 401 auth; 403 permission
 else valid
 B->>D: Check cleanup and protected references; logically retire
 alt missing or not owned
 B-->>U: 404 NOT_FOUND
 else target available
 alt protected conflict or last snapshot constraint if applicable
 B-->>U: 409 CONFLICT
 else no conflict
 alt commit confirmed
 D-->>B: committed
 alt response received
 B-->>U: 200 data null
 else response lost
 B--xU: 200 data null
 U->>B: L02 or L03 current visibility
 B-->>U: Current state only; no automatic replay
 end
 else commit unknown
 B-->>U: 503 MUTATION_UNKNOWN
 U->>B: L02 or L03 current visibility
 B-->>U: Current state or unknown
 else confirmed failure
 B-->>U: 500 or 503
 end
 end
 end
 end
```

### L07
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: DELETE /lessons/{id}/draft
 B->>B: Validate request and authentication
 alt invalid request or authentication
 B-->>U: 400 invalid UUID; 401 auth; 403 permission
 else valid
 B->>D: Remove draft and scoped links; absent draft no-op
 alt missing or not owned
 B-->>U: 404 NOT_FOUND
 else target available
 alt protected conflict or last snapshot constraint if applicable
 B-->>U: 409 CONFLICT
 else no conflict
 alt commit confirmed
 D-->>B: committed
 alt response received
 B-->>U: 200 data null
 else response lost
 B--xU: 200 data null
 U->>B: L03 current draft
 B-->>U: Current state only; no automatic replay
 end
 else commit unknown
 B-->>U: 503 MUTATION_UNKNOWN
 U->>B: L03 current draft
 B-->>U: Current state or unknown
 else confirmed failure
 B-->>U: 500 or 503
 end
 end
 end
 end
```

## 1차 검증 후 보완
목록 요약, 최신본 최소 의미, 미연결 자료 처리, 내부 record_id 제외, 계정 폐기 경쟁, 오류 및 유실 분기 반영. 공통 미연결 목록 전체 교체는 후보 정책으로 UI 소비 확인 필요. 반영본 배열 재배치는 외부 결과 API 설계 시 검증. DB/모듈/OpenAPI 미변경. 실제 실행 및 중요 보안 설정 확정 없음.
