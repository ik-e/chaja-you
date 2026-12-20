# 외부 업무 준비 API — 2차 계약
기준 US15~32, V16, DB V11 및 1차 검증 bde76215f791c870135cad793bf375cb955164b1. 서버 원격 브라우저는 외부 조회/실행에서만 사용. 로컬 실행기 없음. 내부 모듈 통합 후속.
## W01 POST /preparations
서비스 인증 쿠키, CSRF cookie/header 및 Origin, HTTPS JSON, query/path 없음. 단일 목표 단위; 일괄은 독립 요청 후보. 외부 쓰기/조회/로그인/브라우저 생성 없음.
Request: {platform_id:integer,purpose:CREATE|UPDATE|DELETE,lesson_id?:uuid,target_url?:string,supplement?:object,preparation_ref?:integer}. platform_id JS-safe positive, purpose 필수. CREATE/UPDATE lesson_id 필수, 소유 active lesson latest 확정 필요. CREATE target_url 금지. UPDATE/DELETE 정확 대상 필요: 소유 applied와 일치하는 URL만; URL 단독 증거 아님. UPDATE 대상 없으면 target_required; DELETE lesson_id 선택, latest 불필요. DELETE supplement 금지. supplement는 검증된 field_id별 JSON 값, 타입/제약 검사, 작업 한정, 저장본 불변. preparation_ref는 이전 미승인 준비의 보완 시만, 동일 계정/플랫폼/목적/레슨/기준. 미확정 대상은 소유 applied에서 정확히 선택하여 확정 가능; 이미 확정한 대상 변경은 새 준비. 만료/기준 변경 시 409 및 새 준비. 이전 값과 supplement 병합은 명시 필드만 교체; 누락은 유지, null은 허용 제약에 한해 명시 값. 신규 요청은 독립 후보. READ는 W02 조회. 단순 결과 재조회는 READ에 포함. 외부 노출 변경은 실제 효과가 검증된 UPDATE 범위 후보이며 명시 승인 필수; 지원 확정 전 실행 금지.
예 {"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"}
## Response
200 envelope {code,message,data}; X-Request-ID, no cache. data {status,preparation_ref?,target,items,issues,impact?}. status ready|input_required|target_required|blocked|unknown. target {platform_id,purpose,lesson_id?,url?}; items/ issues 배열 필수, DELETE items []. ready: 정확 대상(등록 제외 URL 필수), impact 및 preparation_ref 필수, blocking issue 없음. input_required: 사용자 해결 가능한 필수 입력 issue, ref 필수. target_required: 대상 issue, ref 필수. blocked: 시스템/권한/지원 등 해결 불가 또는 시스템 차단 issue, 승인 불가. unknown: 확인 불명 issue, 승인 불가. 혼합 차단은 blocked 우선, 모든 issue 보존. target_required 우선 input_required 다음. ready는 예상 적용 정보/범위 검토 가능, 현재 외부 권한/실행 성공 보장 아님.
items [{field_id:string,label:string,value:JSON,disposition:unchanged|transformed|omitted,source_paths:string[],reason?:string}]. source_paths는 실제 latest/supplement 근거의 논리 경로, 근거 없는 사실 생성 금지; transformed/omitted reason 필수, omitted value null, 필수 누락은 blocking issue. 예상 표현만 제공, 공식 외부 미리보기 아님.
issues [{kind:input|target|permission|support|mapping|conflict|observation,owner:user|system,message:string,blocking:boolean,field_id?:string,value_type?:string,constraints?:object,options?:array,resolution?:string}]. 사용자 입력 보완 issue는 field_id/value_type/constraints/resolution 필수; 실제 확인된 대안만 options에 포함. 대상 선택은 소유 applied 연결만, 유사 제목/진술만으로 확정 금지. 정정 후 전체 영향 재검증. 시스템 문제를 사용자 입력으로 위장 금지.
impact string: 정확 예상 효과/삭제 영향, 실제 저장·제출·공개 구분, 되돌리기 없음 고지. 준비만으로 외부 변경/승인/연결/저장 없음.
예 {"code":"SUCCESS","message":"준비 완료","data":{"status":"ready","preparation_ref":101,"target":{"platform_id":1,"purpose":"CREATE","lesson_id":"123e4567-e89b-42d3-a456-426614174000"},"items":[{"field_id":"title","label":"제목","value":"기타 레슨","disposition":"unchanged","source_paths":["/latest/lesson/title"]}],"issues":[],"impact":"외부 신규 등록 예상"}}
## 기록 및 수명
operations REQUEST/RESPONSE 기록 후보. preparation_ref는 소유자에게 귀속된 RESPONSE id, 비밀 아님. 응답 전 불변 준비 기준(latest 내용/자료, 정확 platform_id/reference.version, 대상 applied 연결 근거, 적용값/누락/영향)을 내부 기록에 결합, 기록 확정 실패 시 ready 반환 금지. 공개 응답에 내부 기준/비밀 노출 금지. 만료는 승인 가능 기간이지 로그 삭제 아님; 기간/보존/JSON 상세는 operations 설계 후속. 보완은 새 기록, 기존 승인값 불변. 보완 결과가 확정되면 이전 후보는 신규 수락 불가. 보완과 수락은 동일 준비 계보의 원자 관문에서 판정; 이미 수락된 준비는 보완 불가. 별도 신규 준비는 독립 후보. 실제 동시성 검증 후속. 제외/종료는 프론트 선택 해제, 미사용 후보 만료, 브라우저 없음. 명시 새 준비는 종료된 외부 실행 재개 아님. 응답 유실 자동 재시도 금지; 명시 새 준비 가능, 외부 효과 없음. 동기 deadline 내 응답 후보; 장시간 처리 실측 후 비동기 필요성 검토.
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
연결된 외부 레슨 관리 정보 조회 API, 로그인 연결/재개, 실제 권한/대상/기준 실행 직전 재검증, 실질 변경 재승인, 승인 수락 동시성, REFRESH 의미, 일괄 UX, operations data 계약, 실제 7개 지원 근거. DB/OpenAPI/모듈 변경 없음. 중요 보안 파라미터 미확정.


## W02 연결 정책 변경 (2026-12-20)
W02는 applied 연결 대상 관리 조회 전용. 이전 외부 탐색 기반 observation_ref 입력 제안 폐기. UPDATE/DELETE 대상은 소유 applied의 정확한 URL/플랫폼으로 확인. 미연결 대상 탐색/연결/가져오기는 최신 범위와 별도 대조 전 지원 확정하지 않음. 실행 직전 권한/대상 재검증 유지. 이 정책은 앞선 외부 관측 기반 대상 선택 문구를 대체한다.

platform_id는 고정 플랫폼 식별자이며 reference.version은 내부 승인 기준. DB 물리 매핑은 통합 검토 대상.

## 최종 삭제 영향 규칙
DELETE 준비 시 마지막 applied 제거 후 draft/latest/applied 모두 부재하면 레슨 ID 논리 삭제 영향까지 impact에 명시하고 승인 기준에 결합한다. 실행 직전 재검증, 영향 변경 시 새 준비 및 승인. 공통 계약 적용.
