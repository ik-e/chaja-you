# 외부 업무 준비 API 초안
기준 V16 Q10/Q11/Q12, US15/16/17/18/20 @cb4760becfba52909744de4bce2a217c1c80dbe7. 서버 원격 브라우저, 외부 인증값 브라우저 내부 일시 유지, 추출/복사/별도 저장 금지. 로컬 실행기 폐기. 내부 모듈 계약 후속.
## API 범위
W01 POST /preparations: 단일 플랫폼/목적 준비. Q11 인증 확인은 내부 처리로 통합. Q12 외부 목록/상세 조회는 사용자 독립 조회 필요성 및 대상 선택 흐름에 따라 후속 업무 조회 API에서 결정. 별도 브라우저 자원 CRUD 없음. 일괄 선택은 프론트가 개별 준비 요청으로 구성 후보, 독립 결과 보존.
## Request
HTTPS service session cookie + CSRF cookie/header + Origin. JSON, no query/path. {platform_id:integer,purpose:CREATE|UPDATE|DELETE|READ|REFRESH,lesson_id?:uuid,target_url?:string,supplement?:object,preparation_ref?:string}. platform_id/purpose 필수; CREATE/UPDATE lesson_id 필수 및 확정 latest 필요. CREATE target_url 금지. UPDATE/DELETE 기존 대상 정확 식별 필요; 소유 applied 참조 또는 허용 관측으로 확인, 임의 URL 탐색 금지. READ/REFRESH 의미와 대상 조건 후속 검증. supplement 작업 한정 필드별 값, 검증된 필드 ID만, latest 자동 변경 금지. preparation_ref는 이전 미승인 준비의 보완/로그인 후 재개에만 사용, 소유/목적/대상/기준 일치, 만료 시 새 요청. 사용자 인증값 입력 금지.
예 {"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"}
## Response
공통 code/message/data, X-Request-ID, no cache. 200 최종 준비 단계 결과, data {status,preparation_ref?,target?,items?,issues?,impact?,interaction?}. status ready|input_required|target_required|auth_required|blocked|unknown. ready만 실행 승인 후보, 준비 자체 승인 아님. preparation_ref는 ready 및 사용자 보완 가능한 상태에서만 발급, 서버 소유/유효기간/정확 기준/불변 후보 연결. 보완 시 새 후보 발급, 이전 미승인 후보 대체; 이미 승인된 입력 변경 금지.
target {platform_id,purpose,lesson_id?,url?}; CREATE url 없음, UPDATE/DELETE 정확 URL 필요. items [{field_id,label,value,disposition}] disposition unchanged|transformed|omitted; omitted value null, 사용자 검토 가능한 변환/누락 근거 추가 reason 필요 시. issues [{kind,owner,message,field_id?,options?,blocking}] owner user|system; kind input|target|permission|support|mapping|conflict|observation. options는 실제 확인된 선택지, 대상 후보 URL 포함 가능. impact string 실제 효과 및 삭제 영향, ready 필수. interaction {url,expires_at} auth_required일 때만, 서버 원격 화면 연결용 단기 소유자 제한 URL, 외부 인증값/브라우저 쿠키 아님. 연결 방식 및 만료 수치 후속 통신 설계. auth_required 이후 사용자 명시 재개 요청 W01, 로그인 자체로 실행하지 않음. 브라우저는 준비-승인-실행에 필요한 동안만 유지, 만료/종료/계정 폐기 시 반환. 연결 유실/인증 만료 시 재검증. 응답 유실 자동 재요청 금지, 명시 새 준비 가능, 미사용 후보 만료 정리. 
예 {"code":"SUCCESS","message":"준비 완료","data":{"status":"ready","preparation_ref":"prep-example","target":{"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"},"items":[{"field_id":"title","label":"제목","value":"기타 레슨","disposition":"unchanged"}],"issues":[],"impact":"외부 레슨 신규 등록"}}.
## 오류
400 BAD_REQUEST, 401 AUTH_REQUIRED(서비스 인증), 403 CSRF_INVALID/ACCOUNT_RETIRED, 404 NOT_FOUND(타인/없는 레슨 또는 플랫폼), 409 CONFLICT(이전 세대/기준 변경/준비 만료), 422 VALIDATION_ERROR(입력 형식/금지 필드), 500 INTERNAL_ERROR, 503 UNAVAILABLE. data:null. 업무상 정보 부족/외부 인증 필요/지원 불가/관측 불명은 200 상태로 구분. 실제 외부 쓰기 없음.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 participant R as Server browser
 participant P as External platform
 U->>B: POST /preparations
 B->>B: Validate service auth and request
 alt invalid
 B-->>U: 400/401/403/422
 else valid
 B->>D: Read owned latest and exact platform generation
 alt missing or stale or dependency failure
 B-->>U: 404/409/500/503
 else valid basis
 B->>B: Check support and prepare inputs
 alt missing input or blocked
 B-->>U: 200 issues and status
 else observation needed
 B->>R: Acquire isolated browser and inspect permitted path
 R->>P: Read only
 alt external login required
 B-->>U: 200 auth_required and interaction
 U->>R: Login directly
 U->>B: POST /preparations with preparation_ref
 Note over B,R: Revalidate owner, basis and observed authentication
 else observation unknown or target missing
 B-->>U: 200 unknown or target_required
 else confirmed
 B->>B: Bind immutable candidate and impact
 B-->>U: 200 ready and preparation_ref
 end
 else no observation needed
 B->>B: Bind immutable candidate and impact
 B-->>U: 200 ready and preparation_ref
 end
 end
 end
```
## 미확정/검증
동기 단계 응답 후보, 장시간/인증 대기와 비동기 상태 조회 필요성 검증. 준비 상태 저장 및 만료/자원 반환 계약, items/issue 상세 제약, target 조회 독립 API 필요성, READ/REFRESH, 일괄 요청, 승인 경계, 실제 7개 지원 근거 검증 필요. 내부 모듈 및 OpenAPI/DB 변경 없음. 중요 보안 파라미터 미확정. 실제 실행 없음.
