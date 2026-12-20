# 계정 및 인증 상세 계약 — 2026-12-20
TASK-071. AUTH-LOGOUT-DECISION-20261220.md 후속. 상세 계약 후보, 전역 freeze 아님.
## 공통
HTTPS. JSON 응답 code:string, message:string, data:object|array|null. X-Request-ID 응답 헤더. JWT 서명 및 허용 알고리즘 검증(구체 알고리즘·키·운영 설정은 비공개 구현 단계에서 결정), sub=account PK 문자열, iss/aud 설정값, iat/exp NumericDate, exp=iat+86400 (R01 확정 24시간, 연장 없음). session 쿠키 Secure HttpOnly SameSite=Lax Path=/ host-only Max-Age=86400. XSRF-TOKEN 쿠키 동일하되 HttpOnly 제외. 난수 CSRF 값을 JWT csrf_hash에 결합; 쓰기 요청에서 cookie/header X-CSRF-Token 및 Origin 검증. 보호 요청마다 JWT 및 활성 계정/소유권 확인. 토큰 로그 금지. 별도 세션 저장소 없음.
## Q01 POST /auth/google
인증: Google credential. Content-Type application/x-www-form-urlencoded. Body credential:string 필수, g_csrf_token:string 필수, client_id:string 선택(권한 근거 아님). Cookie g_csrf_token 필수. CSRF 일치 확인 후 Google 서명/aud/iss/exp/sub 검증. nonce 발급 시 검증; nonce 적용 여부 및 발급/검증 계약은 구현 전 보안 검증에서 결정. Google sub 고유 계정 조회/최초 생성 트랜잭션. 동시 생성 충돌 시 검증된 sub로 재조회하고 활성 계정 및 커밋 확인 후에만 인증 발급. 폐기 계정 자동 복구 금지. 성공 303 Location /, session 및 XSRF-TOKEN Set-Cookie, body 없음. 실패는 고정 /login?error=허용코드 로 303, 인증 쿠키 신규 발급 없음. 내부 오류 분류 BAD_REQUEST, LOGIN_CSRF_INVALID, INVALID_GOOGLE_PROOF, ACCOUNT_RETIRED, UNAVAILABLE, INTERNAL_ERROR. 비밀값 및 임의 redirect 금지.
## Q02 GET /account
인증 session cookie 필수. query/body 없음. 200 {"code":"SUCCESS","message":"인증되었습니다.","data":{"settings":{"background_access":false}}}. 401 AUTH_REQUIRED, 403 ACCOUNT_RETIRED, 503 UNAVAILABLE, 500 INTERNAL_ERROR. 쿠키 갱신 없음.
## Q03 DELETE /auth/session
session cookie 존재 시 사용. 유효 세션이면 XSRF-TOKEN cookie 및 X-CSRF-Token header 필수; 신뢰 Origin 필수. body 없음. 200 {"code":"SUCCESS","message":"로그아웃되었습니다.","data":null}. session 및 XSRF-TOKEN 동일 속성으로 Max-Age=0. 만료/누락/잘못된 세션은 신뢰 Origin에서 쿠키 제거 후 동일 200. 유효 세션 CSRF 불일치 또는 Origin 불일치 403 CSRF_INVALID. 로그아웃 자체는 DB/Google 호출 없음. UI는 원격 화면 연결 및 개인 화면 데이터를 종료/제거한다. 원격 화면 연결 종료 실패 시 공용 PC에서 안전한 종료를 보장하지 못했음을 안내한다. 이미 승인·수락된 업무는 취소하지 않으며 사용자 추가 입력이 필요한 경우 안전 중단 정책을 따른다. 원격 연결은 독립 권한 검증과 유한 수명, 종료 관측이 필요하다. 응답 유실 시에도 개인 UI 제거 및 원격 화면 연결 종료를 시도하고 동일 로그아웃 재요청; Q02는 현재 인증 상태 확인에만 사용하며 로그아웃 성공 증명으로 사용하지 않는다. 성공 단정 금지. 복제 JWT는 발급 후 최대 24시간 유효. GIS 자동 로그인 정책 변경 없음; 명시적 로그아웃 직후 서비스가 자동 인증 요청하지 않음.
## Q16 DELETE /account
Authorization: 유효한 session cookie, CSRF cookie/header, 신뢰 Origin. Body/query 없음. 별도 결과 회수 키 없음. 계정 및 소유 활성 레슨 논리 폐기와 폐기 근거 기록을 동일 DB 트랜잭션으로 커밋한다. 스냅샷/로그/외부 게시물 보존. 성공 200 {"code":"SUCCESS","message":"계정이 폐기되었습니다.","data":null}, 인증 쿠키 제거. 401 AUTH_REQUIRED, 403 CSRF_INVALID 또는 ACCOUNT_RETIRED, 409 CONFLICT, 503 UNAVAILABLE, 500 INTERNAL_ERROR. 커밋 불명 시 성공 단정 금지. 응답 유실 시 사용자가 Q01 Google 재인증을 명시적으로 요청하면 검증된 Google sub의 retired_at을 확인하고 ACCOUNT_RETIRED 오류 화면으로 폐기 사실을 안내한다. 인증 발급/계정 재생성/자동 복구 금지. 커밋 불명도 동일 확인 경로를 사용한다. 활성 계정 확인 시 정상 로그인 후 현재 활성 상태를 안내하고 명시적 폐기 재요청만 허용한다. 인증 증거 검증 또는 DB 조회 실패 시 폐기 여부 불명으로 안내한다. 이는 현재 폐기 사실 확인이며 원래 응답 재현이 아니다.
계정 폐기와 업무 수락 및 외부 쓰기 시작은 동일 계정 단위 실행 권한 관리자에서 직렬화한다. 폐기 관문 이후 신규 효과 시작 금지. 이미 시작한 효과는 안전 중단 및 관측, 불명 시 재쓰기 금지. 실제 dispatch와 관문의 원자적 순서 보장 및 분산 실행권 검증은 구현 전 필요. 외부 I/O 중 DB 트랜잭션 유지 금지.
브라우저 자원 정리는 사용자 응답과 독립된 내부 책임이다. 폐기 커밋과 함께 정리 의무를 영속 기록하고 내부 작업자가 재조회하여 처리한다. TASK/END에 정리 결과를 기록하고 실패/불명은 운영자 알림 및 안전한 정리 재시도 대상으로 관리한다. 폐기 성공을 정리 실패로 뒤집지 않는다. 기존 Operations 구조 사용 후보, 신규 API/테이블 없음. 정리 의무 기록과 장애 복구의 실제 구현 검증 필요.
## G-EXT-03 GET https://www.googleapis.com/oauth2/v1/certs
Google-auth 라이브러리 기본 공개키 조회 후보. 인증/query/body 없음. 200 JSON kid:PEM 매핑, Cache-Control 준수. 키 조회 실패 및 사용 가능한 캐시 없음은 503, 잘못된 인증 증거는 거절. 실제 라이브러리 버전 검증 필요. Google ID Token 만료 정책 변경 없음. 공식 문서 https://developers.google.com/identity/gsi/web/guides/verify-google-id-token
## 오류 공통
{"code":"AUTH_REQUIRED","message":"다시 로그인해 주세요.","data":null}. Q01 redirect 및 Google 응답은 공통 JSON 예외. 내부 예외/비밀 노출 금지.
## 시퀀스 (오류 분기 포함)
```mermaid
sequenceDiagram
 participant F as Browser
 participant G as Google
 participant B as Backend
 participant D as DB
 F->>G: GIS login
 G-->>F: credential
 F->>B: Q01 form and CSRF cookie
 alt malformed or CSRF invalid
 B-->>F: 303 login error
 else valid request
 opt signing key cache miss
 B->>G: GET signing keys
 G-->>B: keys or failure
 end
 B->>B: Verify Google proof
 alt proof invalid or keys unavailable
 B-->>F: 303 login error
 else proof valid
 B->>D: Find or create by verified sub
 D-->>B: committed account or conflict or failure
 opt uniqueness conflict
 B->>D: Re-read verified sub
 D-->>B: account or failure
 end
 alt confirmed active account
 B-->>F: 303 home and cookies
 else retired or persistence unknown or error
 B-->>F: 303 login error
 end
 end
 end
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 participant D as DB
 F->>B: Q02 cookie
 B->>B: Verify JWT
 alt invalid or expired
 B-->>F: 401
 else valid
 B->>D: Check active account
 D-->>B: account or failure
 alt active
 B-->>F: 200 envelope
 else retired
 B-->>F: 403
 else dependency or internal failure
 B-->>F: 503 or 500
 end
 end
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 F->>B: Q03 cookie and CSRF
 alt untrusted origin or applicable CSRF invalid
 B-->>F: 403 no cookie change
 else trusted request
 alt response received
 B-->>F: 200 and expired cookies
 F->>F: Clear private UI and close remote view
 else response lost
 B--xF: 200 and expired cookies
 F->>F: Close remote view and clear private UI
 F->>B: Repeat Q03
 B-->>F: 200 or error
 opt authentication state check needed
 F->>B: Q02
 B-->>F: Current authentication state only
 end
 end
 end
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 participant D as DB
 participant W as Remote worker
 F->>B: Q16 cookie and CSRF
 alt unauthorized or retired
 B-->>F: 401 or 403
 else authorized
 B->>B: Serialize retirement and effect admission
 alt conflicting operation
 B-->>F: 409
 else admitted
 B->>D: Retire account and lessons and record cleanup obligation
 alt commit confirmed
 D-->>B: committed
 par response delivery
 alt received
 B-->>F: 200 envelope and expired cookies
 else lost
 B--xF: 200 envelope and expired cookies
 end
 and independent cleanup
 W->>D: Read durable cleanup obligation
 W->>W: Safe stop and cleanup
 W->>D: Record cleanup outcome
 opt cleanup failed or unknown
 W->>W: Notify operator and reconcile
 end
 end
 else commit failed or unknown
 D-->>B: failure or unknown
 B-->>F: 503 or 500 without claiming success
 end
 opt response lost or commit unknown
 F->>B: Q01 explicit Google reauthentication
 B->>B: Verify Google proof
 alt proof valid
 B->>D: Lookup verified Google sub
 alt retired
 D-->>B: retired account
 B-->>F: 303 ACCOUNT_RETIRED no new cookie
 else active
 D-->>B: active account
 B-->>F: 303 home and cookies
 F->>F: Show current active state and allow explicit retry
 else lookup failed
 D-->>B: failure
 B-->>F: 303 login error; retirement unknown
 end
 else proof invalid or unavailable
 B-->>F: 303 login error; retirement unknown
 end
 end
 end
 end
```
```mermaid
sequenceDiagram
 participant B as Verification library
 participant G as Google key endpoint
 alt usable cached key
 B->>B: Verify proof using cache
 else key retrieval needed
 B->>G: GET signing keys
 alt successful response
 G-->>B: 200 keys and cache metadata
 B->>B: Verify proof
 else unavailable
 G-->>B: failure
 B->>B: Fail closed if no usable key
 end
 end
```
## 검증 경계
24시간은 사용자 확정. 서명 알고리즘 및 nonce 정책 미확정, 오류 redirect, 자동 복구 금지, 누락 세션 로그아웃은 상세 후보. DB 고유 sub/생명주기, Q16 동시성/응답 유실, GIS 실제 POST, 키 캐시, JWT/CSRF 테스트 및 OpenAPI 동기화 미완료. 원격 플랫폼 인증은 격리 브라우저 내부 임시 유지, 로컬 실행기 API 제외.

## 정적 검증 결과 (2026-12-20)
근거: DB V11 schema.sql @6837c4ed0e2a6f453fca6e2ffd589b832f7a4928; 작업 브랜치 openapi-v16.json. DB accounts.google_sub UNIQUE, id PK, retired_at, lessons.account_id FK 확인. 추가 인증 테이블 불필요. 폐기 계정 복구 시 기존 토큰 재활성화 위험으로 보류. API 필요성 Q01 로그인/생성, Q02 화면 진입 확인, Q03 공용 PC 로그아웃, Q16 계정 폐기, G-EXT-03 공개키 조회 각각 대응. Q02는 별도 초기 화면 인증 확인이 필요한 경우 유지. 정상/만료/로그아웃/CSRF/잘못된 Google 증거는 계약상 대응; 실제 테스트 미실행. Q16 응답 유실 후 결과 회수 및 작업 관문 동시성 미해결. Q03 로그아웃과 진행 중 원격 작업/화면 연결의 관계 미확정. V16 충돌: Q01 204 vs 303 및 복구, Q02 204 vs 200, Q03 강제 폐기/정리 vs 쿠키 삭제, Q16 복구키 및 revocation 필드, 공통 오류 envelope. 통합 전 조정 필요. 비밀키/실제 설정값/중요 보안 파라미터는 공개 문서에 확정하지 않음; 실제 값 없음. 판정 조건부 통과, 전체 완료 아님.

## 2차 보완 및 재검증 범위
ROUND2 A01–A15 대응: 오류 시퀀스 보완, Q03 응답 유실/화면 종료, Q16 회수 전용 키 후보(후속 간소화 결정으로 폐기) 및 실행 관문 후보 반영. Q16 복구 헤더 후보는 후속 결정으로 제거. 폐기 근거 및 정리 의무의 원자 기록은 구현 검증 필요. 기존 V16 정책 재사용 후보이며 R01 최종 승인 전 확정 아님. 실제 키/알고리즘/중요 설정값 미확정. 정적 문서 보완이며 실제 실행 검증 및 OpenAPI 통합 미실시.

## 3차 검토 후 R01 승인 방향 (2026-12-20)
ROUND3 간소화안 채택. Q16 복구 키와 사용자 cleanup/revocation 결과 제거; data:null. Q01 재인증으로 폐기 사실만 확인. 내부 정리 의무 및 결과는 Operations, 운영자 알림. 기존 V16 회수 키 계약은 이 결정으로 대체 예정. Q03 정책 유지. 과거 검증 기록은 이력이며 현재 계약에 우선하지 않는다. 중요 보안 설정 미확정. 실제 DB/worker 및 GIS 테스트, 실행 관문 검증, OpenAPI 통합 미완료.

## 4차 보완 (2026-12-20)
Q03 전달 성공/유실 상호 배타 분기, Q16 커밋 불명 및 재인증 활성/폐기/불명 분기, 409/503/500, 독립 정리 병렬 흐름 반영. 실제 연결 종료, 실행 관문 및 장애 복구는 구현 검증 대상. OpenAPI 통합 전 단계.

## Current A05 / external profile amendment (supersedes historical Q contracts)
A02 returns current account settings, not null; A05 PATCH /account/settings requires session, CSRF, Origin and active account, strict boolean background_access. Atomic settings and consent evidence; withdrawal fences new background commands and records durable purge obligation before success. A03 retires account and revokes background access atomically with purge obligation. A04 clears service cookies and viewer only; separate explicit background consent survives logout. Service JWT remains stateless; external native browser profiles may persist only under consent and bounded retention, never extracted into service DB. See SESSION-LIFECYCLE-CONTRACT-V01 and OpenAPI 17.4.
