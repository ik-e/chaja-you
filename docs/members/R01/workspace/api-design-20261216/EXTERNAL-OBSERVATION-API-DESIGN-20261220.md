# W02 연결된 외부 레슨 관리 정보 조회
2026-12-20 사용자 방향 반영. 이전 9853a5d의 외부 등록물 탐색 계약을 대체한다.
## 상세 계약
POST /external-targets/observe
HTTPS JSON, 서비스 세션 쿠키, CSRF/Origin 검증. path/query 없음.
Request: {lesson_ids?: UUID[], platform_ids?: integer[], fields?: string[]}
모든 배열은 지정 시 nonempty unique. 생략은 해당 범위 전체. lesson_ids와 platform_ids 동시 지정은 교집합. 유효한 필터에 일치하는 연결 없음은 빈 결과. 소유 활성 레슨만; 명시한 미소유/없는 레슨 404. 플랫폼 ID는 applied의 정확한 연결 ID 기준, 현재 활성 레퍼런스와 호환성 검증; 임의 대체 금지. fields는 허용된 추가 정보 ID만, 미지원 필드는 명시적 상태 반환, 임의 locator 금지. target_url/scope/observation_ref 입력 제거. 대상은 applied의 platform_id/url/record_id로 서버 확정, 동일 플랫폼 복수 등록물도 URL별 구분. 연결 없음은 정상 빈 결과. 자동 모니터링 없음.
## 기본 조회 정보
- registration_status: 임시저장/심사 중/등록 완료/반려 등 실제 관측 상태
- exposure_status: 공개/비공개/판매 중/중지 등 실제 관측 상태
- review: 심사 결과, 반려 사유, 보완 요청
- student_requests: 연결 등록물에 귀속 확인된 문의/신청/예약 요청. 확인 가능한 유형, 건수, 요청 식별자, 상태, 시각, 관리에 필요한 최소 내용. 계정 전체 문의를 임의 귀속 금지. 답변/수락/거절 등 쓰기 금지.
- 추가 fields: 제목/설명/가격/수업 조건 등 레퍼런스에서 지원되는 정보.
각 정보는 {state:present|absent|not_applicable|unsupported|unknown,value?:JSON}; present만 value 필수, 나머지 금지. 빈 요청 배열은 확인된 0건, unsupported/unknown과 구별. 상태 문자열은 플랫폼 원문 보존, 공통 정규화는 근거 있을 때만. 요청 목록 일부 확인은 partial 및 누락 범위 표시. 개인정보 최소화, 인증정보/세션 비밀 저장 금지.
## Response
202 {code,message,data:{work_ref:integer}}; Location /works/{work_ref}. 아래는 W04 ended result 구조.
{status:confirmed|partial|blocked|unknown|auth_required,lessons:[{lesson_id,targets:[{platform_id,url,status:confirmed|partial|blocked|unknown|auth_required|not_found,observed_at?:date-time,registration_status,exposure_status,review,student_requests,fields?:[{field_id,state,value?}],issues:array}]}],issues:array}
각 기본 정보는 위 state 객체. 확인된 대상 부재만 not_found, 조회 실패는 unknown. 관측된 사실과 시각 기록, applied 자동 수정 금지. 전체 confirmed는 모든 대상 요청 범위 확인(명시적 unsupported/not_applicable 포함), 일부 대상 미확인 partial, 전체 인증 필요 auth_required, 전체 명시 차단 blocked, 전체 불명 unknown; 혼합 미확인은 partial. 빈 연결 confirmed. 인증 필요 시 공통 계약의 동일 브라우저 대기 및 재검증 적용. HTTP 400/401/403/404/409/422/500/503 공통 오류 data:null. X-Request-ID, no-store.
## 시퀀스
```mermaid
sequenceDiagram
 actor U as User
 participant S as Service
 participant D as DB
 participant B as Remote browser
 participant P as Platform
 U->>S: POST observe (optional filters)
 S->>D: Verify owner and resolve applied targets
 alt invalid request
 S-->>U: HTTP error
 else valid
 S->>D: Persist accepted request
 S-->>U: 202 work_ref
 loop each connected target
 S->>B: Acquire isolated browser
 B->>P: Read allowed management information
 alt authentication needed
 S->>D: Record interaction required
 Note over U,B: Direct login via separate connection
 B->>P: Reverify account and access
 end
 P-->>B: Facts or access condition
 B-->>S: Observation
 S->>D: Record facts and outcome
 S->>B: Release browser
 end
 S->>D: Record grouped END result
 Note over U,D: W04 retrieves recorded result
 end
```
URL allowlist/redirect checks, exact target/account verification, cleanup on errors and expiry, operator alert on cleanup failure. No automatic external writes. Runtime, platform-specific read support, student request attribution, deadlines and authentication interaction remain unverified.
## Cross-contract
W01 uses owned applied target evidence; W02 is not a discovery or linking API and observation_ref is not a W01 user input. US24/25/26 historical discovery/link/import scope needs reconciliation against latest user direction. No DB/OpenAPI/internal module changes.

W05 제거 결정: W02는 현재 외부 관리 정보 관측만 수행하며 과거 실행 결과를 자동 확정/변경하지 않는다. W03 내부 검증 및 W04 기록 조회와 분리.

공통 규범 EXTERNAL-WORK-COMMON-CONTRACT-20261220.md 적용. 집계는 공통 규범 5항 우선.
