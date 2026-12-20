# 외부 대상 조회 API 초안
근거 V16 Q12, US22/24/26/34 @cb4760becfba52909744de4bce2a217c1c80dbe7. 서버 원격 브라우저 내부 일시 인증, 비밀 추출/복사/저장 금지. 독립 브라우저/인증 API 없음. 조회는 외부 쓰기/레슨 저장/연결/변경 승인 없이 가능. US25 연결은 별도 범위 확인.
## W02 POST /external-targets/observe
POST: 현재 외부 관측 요청 및 작업기록 생성, GET DB 조회와 구별. HTTPS JSON, service session cookie, CSRF cookie/header + Origin, no path/query.
Request {platform_id:integer,scope:list|detail,target_url?:string,observation_ref?:integer}. platform_id JS-safe positive, scope 필수. list target_url 금지, detail 필수(관측된 URL 또는 사용자 단서, 허용 경로 및 정확 대상/권한 검증 전 탐색 금지). observation_ref는 인증 대기 재개 시만, 동일 계정/플랫폼/범위/대상, 만료/재사용 금지. lesson_id/latest 불필요. 외부 인증값 입력 금지. 조회 범위는 본인 등록물 목록 및 선택 상세의 허용된 필드 전체 후보; 공개 조회는 허용 경로에서만, 공개 접근은 소유/쓰기 권한 증거 아님.
예 {"platform_id":1,"scope":"list"}
## Response
200 {code,message,data}, X-Request-ID, private no cache. data {status,observation_ref?,platform_id,scope,observed_at?,items?,issues?,interaction?}. status confirmed|partial|not_found|auth_required|blocked|unknown. confirmed list items[] (완전한 요청 범위 빈 목록 [] 허용), detail 정확 한 항목; not_found는 상세 부재가 입증된 경우만 items []; partial 관측된 항목과 누락 범위 issues 필수, 빈 결과를 부재로 해석 금지. blocked 명시 지원/권한/선행조건 차단, unknown 확인 불가; 둘 다 issues 필수. auth_required observation_ref/interaction 필수, items 미제공. observed_at 및 observation_ref는 confirmed/partial/not_found 필수, 확정 기록 후 응답. 
items [{url:string,title:string|null,management_scope:confirmed|denied|unknown,fields?:array}]; list URL 정확 식별 필수, title 미확인 null, 상세 fields [{field_id,label,state:present|absent|not_applicable|unknown,value?:JSON}]; present만 value 필수, 그 외 value 금지. 필드 목록은 요청 범위의 레퍼런스 기반, 누락을 absent로 해석 금지. issues [{kind,message}] 실제 누락 범위/원인 포함. observation_ref는 operations RESPONSE id 후보, 소유 및 정확 기준/관측 시각/내부 근거 결합. 공개 조회 결과와 본인 관리 권한 확인 결과는 내부 근거에서 분리; 준비 API가 URL만으로 권한 확정 금지. 조회 결과는 현재 관측이지 과거 실행 효과 증명 아님.
interaction {url,expires_at}: auth_required만, 단기 소유자 제한 원격 화면 연결, 인증값/쿠키 아님. 직접 로그인 후 동일 POST + observation_ref 명시 재개, 서버 실제 인증/계정/권한 재관측. 연결 및 참조 일회성/만료/재발급 계약 후속. 브라우저는 로그인 대기 동안만 유지, 조회 종료/만료/계정 폐기 시 반환; 로그인 성공 자체로 쓰기/자동 재개 금지. 인증 대기 응답 유실 시 만료 정리, 자동 재요청 금지. 새 명시 조회는 새 관측. 외부 페이지 입력/저장/삭제 금지(인증은 사용자 직접 수행).
예 {"code":"SUCCESS","message":"조회 완료","data":{"status":"confirmed","observation_ref":201,"platform_id":1,"scope":"list","observed_at":"2026-12-20T09:00:00Z","items":[{"url":"https://example.com/lesson/1","title":"기타 레슨"}],"issues":[]}} (가상 예시)
## 오류
400 BAD_REQUEST,401 AUTH_REQUIRED(서비스),403 CSRF_INVALID/ACCOUNT_RETIRED,404 NOT_FOUND(플랫폼/소유 참조 없음),409 CONFLICT(세대/재개 기준 변경/만료),422 VALIDATION_ERROR,500 INTERNAL_ERROR,503 UNAVAILABLE. data:null. 외부 대상 부재는 200 not_found, 외부 인증 필요는 200 auth_required. DB 장애는 unknown으로 은폐 금지. 동기 단계 응답 후보, 로그인 대기는 HTTP 요청 유지하지 않음.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 participant R as Server browser
 participant P as External platform
 U->>B: POST /external-targets/observe
 B->>B: Validate service auth and request
 B->>D: Read exact platform generation and record request
 alt invalid or unavailable
 B-->>U: HTTP error
 else allowed
 B->>R: Acquire isolated browser
 R->>P: Observe permitted read path
 alt login needed
 B->>D: Record pending observation without secrets
 B-->>U: auth_required and connection
 U->>R: Direct login
 U->>B: Explicit resume with observation_ref
 Note over B,R: Revalidate owner, expiry, basis and actual account
 else observation finished
 R-->>B: Observed facts and scope
 B->>D: Append response and evidence
 B->>R: Release browser
 B-->>U: Observation result or record error
 end
 end
```
## 후속 검증
목록 완전성/페이지 처리, detail field schema 및 권한 표시 필요성, 대상 단서 URL 허용 정책, 인증 재개 원자성/자원 정리/동시성, 정확 세대와 준비 API 연결, US26 가져오기/US25 연결 범위, READ vs REFRESH, 실제 플랫폼 지원 및 runtime. 중요 보안 파라미터 미확정. DB/OpenAPI/내부 모듈 변경 없음.

## 2차 보완 (1차 검증 20df027)
- 목록 confirmed는 허용된 전체 요청 범위의 페이지/필터/종료 조건 확인 시만. 제한 또는 누락은 partial 및 issues에 범위 명시. detail 대상 자체 미확정은 unknown, 대상 확정 후 일부 필드 미확인은 partial. confirmed/partial/not_found는 observed_at, observation_ref, items, issues 필수. blocked/unknown은 issues 필수, items 금지; auth_required는 interaction 및 pending observation_ref 필수, items/observed_at 금지.
- management_scope는 관측 당시 본인 관리 대상 근거 여부이며 실제 쓰기 허가 아님. 공개 접근만으로 confirmed 금지. 상세 fields는 레퍼런스별 검증된 타입/단위/반복 구조 유지, 단위가 필요한 값은 value 내부 구조에 포함; 추측 변환 금지. title null은 미확인. 선택 필드 요청은 독립 UI 요구 입증 전 추가하지 않음.
- URL은 HTTPS/허용 origin 및 경로 패턴 검증, redirect와 하위 탐색도 재검증, 사설/루프백/내부 네트워크 및 임의 탐색 차단. 허용 경로 미입증 시 차단.
- pending RESPONSE와 완료 RESPONSE는 별도 요청 기록. 재개는 동일 계정/플랫폼/범위/대상/세대, 유효한 pending 참조의 원자적 단일 소비; 동시/만료 재개 409. 재개 후 인증이 여전히 필요하면 새 pending 참조 발급. 연결 비밀은 로그에 저장하지 않음. 로그아웃/폐기/만료/실패/종료 시 연결 차단 및 브라우저 반환, 반환 실패 운영자 알림 및 안전 정리 재시도. 실제 원자성 구현 후속.
- W01은 외부 관측으로 선택한 대상의 observation_ref와 target_url을 함께 받아 정확 소유/세대/URL/management_scope 확인. pending/unknown/공개만 확인된 결과는 관리 대상 근거 불가. 실제 쓰기 직전 재검증.
- 아래 시퀀스가 앞의 초안 시퀀스를 대체한다.
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 participant R as Server browser
 participant P as Platform
 U->>B: POST observe or explicit resume
 B->>D: Validate basis and record request
 alt invalid or resume conflict
 B-->>U: HTTP error
 else accepted
 B->>R: Acquire or resume isolated browser
 R->>P: Observe permitted path
 alt authentication required
 B->>D: Record pending without secrets
 B-->>U: auth_required and connection
 Note over U,R: Direct login then new explicit request
 else terminal result or failure
 R-->>B: Facts or failure
 B->>D: Record outcome and evidence
 B->>R: Release browser
 B-->>U: Result or HTTP error
 end
 end
```
Pending 기록 실패 시 연결 발급 금지 및 반환. 종료/만료/로그아웃/폐기 시 별도 내부 정리. 실제 플랫폼/DB/통신 검증 후속.
