# 외부 업무 준비 API — 2차 계약
기준 US15~32, V16, DB V11 및 1차 검증 bde76215f791c870135cad793bf375cb955164b1. 서버 원격 브라우저는 외부 조회/실행에서만 사용. 로컬 실행기 없음. 내부 모듈 통합 후속.
## W01 POST /preparations
서비스 인증 쿠키, CSRF cookie/header 및 Origin, HTTPS JSON, query/path 없음. 단일 목표 단위; 일괄은 독립 요청 후보. 외부 쓰기/조회/로그인/브라우저 생성 없음.
Request: {platform_id:integer,purpose:CREATE|UPDATE|DELETE,lesson_id?:uuid,target_url?:string,observation_ref?:integer,supplement?:object,preparation_ref?:integer}. platform_id JS-safe positive, purpose 필수. CREATE/UPDATE lesson_id 필수, 소유 active lesson latest 확정 필요. CREATE target_url 금지. UPDATE/DELETE 정확 대상 필요: 소유 applied 또는 소유자에게 귀속된 허용 외부 관측 기록과 일치하는 URL만; URL 단독 증거 아님. UPDATE 대상 없으면 target_required; DELETE lesson_id 선택, latest 불필요. DELETE supplement 금지. supplement는 검증된 field_id별 JSON 값, 타입/제약 검사, 작업 한정, 저장본 불변. preparation_ref는 이전 미승인 준비의 보완 시만, 동일 계정/목표/대상/기준, 만료/변경 시 409 및 새 준비. 이전 값과 supplement 병합은 명시 필드만 교체; 누락은 유지, null은 허용 제약에 한해 명시 값. 신규 요청은 독립 후보. READ는 별도 조회 후보; REFRESH가 노출 갱신이면 쓰기 승인 필요, 재조회면 읽기; 후속 계약에서 확정.
예 {"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"}
## Response
200 envelope {code,message,data}; X-Request-ID, no cache. data {status,preparation_ref?,target,items,issues,impact?}. status ready|input_required|target_required|blocked|unknown. target {platform_id,purpose,lesson_id?,url?}; items/ issues 배열 필수, DELETE items []. ready: 정확 대상(등록 제외 URL 필수), impact 및 preparation_ref 필수, blocking issue 없음. input_required: 사용자 해결 가능한 필수 입력 issue, ref 필수. target_required: 대상 issue, ref 필수. blocked: 시스템/권한/지원 등 해결 불가 또는 시스템 차단 issue, 승인 불가. unknown: 확인 불명 issue, 승인 불가. 혼합 차단은 blocked 우선, 모든 issue 보존. target_required 우선 input_required 다음. ready는 예상 적용 정보/범위 검토 가능, 현재 외부 권한/실행 성공 보장 아님.
items [{field_id:string,label:string,value:JSON,disposition:unchanged|transformed|omitted,source_paths:string[],reason?:string}]. source_paths는 실제 latest/supplement 근거의 논리 경로, 근거 없는 사실 생성 금지; transformed/omitted reason 필수, omitted value null, 필수 누락은 blocking issue. 예상 표현만 제공, 공식 외부 미리보기 아님.
issues [{kind:input|target|permission|support|mapping|conflict|observation,owner:user|system,message:string,blocking:boolean,field_id?:string,value_type?:string,constraints?:object,options?:array,resolution?:string}]. 사용자 입력 보완 issue는 field_id/value_type/constraints/resolution 필수; 실제 확인된 대안만 options에 포함. 대상 선택은 검증된 조회 결과만, 유사 제목/진술만으로 확정 금지. 정정 후 전체 영향 재검증. 시스템 문제를 사용자 입력으로 위장 금지.
impact string: 정확 예상 효과/삭제 영향, 실제 저장·제출·공개 구분, 되돌리기 없음 고지. 준비만으로 외부 변경/승인/연결/저장 없음.
예 {"code":"SUCCESS","message":"준비 완료","data":{"status":"ready","preparation_ref":101,"target":{"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"},"items":[{"field_id":"title","label":"제목","value":"기타 레슨","disposition":"unchanged","source_paths":["/latest/lesson/title"]}],"issues":[],"impact":"외부 신규 등록 예상"}}
## 기록 및 수명
operations REQUEST/RESPONSE 기록 후보. preparation_ref는 소유자에게 귀속된 RESPONSE id, 비밀 아님. 응답 전 불변 준비 기준(latest 내용/자료, 정확 platform_id/reference.version, 대상 관측 근거, 적용값/누락/영향)을 내부 기록에 결합, 기록 확정 실패 시 ready 반환 금지. 공개 응답에 내부 기준/비밀 노출 금지. 만료는 승인 가능 기간이지 로그 삭제 아님; 기간/보존/JSON 상세는 operations 설계 후속. 보완은 새 기록, 기존 승인값 불변. 이전 미승인 후보 대체 여부는 실행 수락 시 검증, 동시성 후속. 제외/종료는 프론트 선택 해제, 미사용 후보 만료, 브라우저 없음. 명시 새 준비는 종료된 외부 실행 재개 아님. 응답 유실 자동 재시도 금지; 명시 새 준비 가능, 외부 효과 없음. 동기 deadline 내 응답 후보; 장시간 처리 실측 후 비동기 필요성 검토.
## 오류
400 BAD_REQUEST, 401 AUTH_REQUIRED, 403 CSRF_INVALID/ACCOUNT_RETIRED, 404 NOT_FOUND, 409 CONFLICT(기준/세대/만료), 422 VALIDATION_ERROR, 500 INTERNAL_ERROR, 503 UNAVAILABLE. envelope data:null. 업무 정보 부족/미지원/관측 불명은 200 상태. DB 장애를 unknown으로 은폐하지 않음.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: POST /preparations
 B->>B: Validate auth and request
 alt invalid
 B-->>U: 400/401/403/422
 else valid
 B->>D: Read owned basis and exact platform generation
 alt missing or stale or dependency failure
 B-->>U: 404/409/500/503
 else valid basis
 B->>D: Record REQUEST
 B->>B: Resolve stored target evidence and validate support
 B->>B: Convert if CREATE or UPDATE and validate issues
 B->>D: Append immutable RESPONSE and basis
 alt record not confirmed
 B-->>U: 500/503 no ready
 else record confirmed
 B-->>U: 200 preparation result
 end
 end
 end
```
## 후속
외부 목록/상세 조회 독립 API, 로그인 연결/재개, 실제 권한/대상/기준 실행 직전 재검증, 실질 변경 재승인, 승인 수락 동시성, REFRESH 의미, 일괄 UX, operations data 계약, 실제 7개 지원 근거. DB/OpenAPI/모듈 변경 없음. 중요 보안 파라미터 미확정.

## W02 연결 보완
외부 관측으로 선택한 UPDATE/DELETE 대상은 target_url과 observation_ref(JS-safe positive RESPONSE id) 필수. 소유 계정/정확 플랫폼 세대/URL/관측 당시 management_scope=confirmed 확인. pending/unknown/공개만 확인된 결과 거부. 기존 소유 applied 기반이면 observation_ref 불필요. CREATE에는 금지. target_required 이전 후보의 미확정 대상은 최초 확정 가능, 이미 확정한 대상 변경은 새 준비. 실제 실행 직전 권한 및 대상 재검증. 이전 미승인 후보의 강제 대체 여부는 실행 수락 계약 후속.
