# 계정 및 인증 상세 계약 — 2026-12-20
TASK-071. AUTH-LOGOUT-DECISION-20261220.md 후속. 상세 계약 후보, 전역 freeze 아님.
## 공통
HTTPS. JSON 응답 code:string, message:string, data:object|array|null. X-Request-ID 응답 헤더. JWT HS256 전용 비밀키, 알고리즘 고정, sub=account PK 문자열, iss/aud 설정값, iat/exp NumericDate, exp=iat+86400 (R01 확정 24시간, 연장 없음). session 쿠키 Secure HttpOnly SameSite=Lax Path=/ host-only Max-Age=86400. XSRF-TOKEN 쿠키 동일하되 HttpOnly 제외. 난수 CSRF 값을 JWT csrf_hash에 결합; 쓰기 요청에서 cookie/header X-CSRF-Token 및 Origin 검증. 보호 요청마다 JWT 및 활성 계정/소유권 확인. 토큰 로그 금지. 별도 세션 저장소 없음.
## Q01 POST /auth/google
인증: Google credential. Content-Type application/x-www-form-urlencoded. Body credential:string 필수, g_csrf_token:string 필수, client_id:string 선택(권한 근거 아님). Cookie g_csrf_token 필수. CSRF 일치 확인 후 Google 서명/aud/iss/exp/sub 검증. nonce 발급 시 검증; 기본 흐름 nonce 미발급 후보. Google sub 고유 계정 조회/최초 생성 트랜잭션. 폐기 계정 자동 복구 금지. 성공 303 Location /, session 및 XSRF-TOKEN Set-Cookie, body 없음. 실패는 고정 /login?error=허용코드 로 303, 인증 쿠키 신규 발급 없음. 내부 오류 분류 BAD_REQUEST, LOGIN_CSRF_INVALID, INVALID_GOOGLE_PROOF, ACCOUNT_RETIRED, UNAVAILABLE, INTERNAL_ERROR. 비밀값 및 임의 redirect 금지.
## Q02 GET /account
인증 session cookie 필수. query/body 없음. 200 {"code":"SUCCESS","message":"인증되었습니다.","data":null}. 401 AUTH_REQUIRED, 403 ACCOUNT_RETIRED, 503 UNAVAILABLE, 500 INTERNAL_ERROR. 쿠키 갱신 없음.
## Q03 DELETE /auth/session
session cookie 존재 시 사용. 유효 세션이면 XSRF-TOKEN cookie 및 X-CSRF-Token header 필수; 신뢰 Origin 필수. body 없음. 200 {"code":"SUCCESS","message":"로그아웃되었습니다.","data":null}. session 및 XSRF-TOKEN 동일 속성으로 Max-Age=0. 만료/누락/잘못된 세션은 신뢰 Origin에서 쿠키 제거 후 동일 200. 유효 세션 CSRF 불일치 또는 Origin 불일치 403 CSRF_INVALID. DB/Google 호출 없음. 복제 JWT는 발급 후 최대 24시간 유효. GIS 자동 로그인 정책 변경 없음; 명시적 로그아웃 직후 서비스가 자동 인증 요청하지 않음.
## Q16 DELETE /account
session cookie, XSRF-TOKEN cookie, X-CSRF-Token header, 신뢰 Origin 필수. body 없음. 계정 및 소유 활성 레슨 논리 폐기 트랜잭션, 스냅샷/로그 보존. 신규 외부 효과 차단, 원격 브라우저 정리 요청, 진행 중 효과 불명 가능. 외부 게시물 삭제 금지. DB 폐기 확인 후 200 {"code":"SUCCESS","message":"계정이 폐기되었습니다.","data":{"retirement":"confirmed","cleanup":"confirmed"}}. cleanup enum confirmed/failed/unknown/not_applicable. 인증 쿠키 제거. 401 AUTH_REQUIRED, 403 CSRF_INVALID 또는 ACCOUNT_RETIRED, 409 CONFLICT, 503 UNAVAILABLE, 500 INTERNAL_ERROR. 응답 유실 시 자동 계정 재생성 금지; 기존 V16 복구 키 계약과 조정 필요. 복구 정책 확정 전 자동 복구 금지. 작업 진입 경쟁 및 정리 타임아웃 계약 검증 필요.
## G-EXT-03 GET https://www.googleapis.com/oauth2/v1/certs
Google-auth 라이브러리 기본 공개키 조회 후보. 인증/query/body 없음. 200 JSON kid:PEM 매핑, Cache-Control 준수. 키 조회 실패 및 사용 가능한 캐시 없음은 503, 잘못된 인증 증거는 거절. 실제 라이브러리 버전 검증 필요. Google ID Token 만료 정책 변경 없음. 공식 문서 https://developers.google.com/identity/gsi/web/guides/verify-google-id-token
## 오류 공통
{"code":"AUTH_REQUIRED","message":"다시 로그인해 주세요.","data":null}. Q01 redirect 및 Google 응답은 공통 JSON 예외. 내부 예외/비밀 노출 금지.
## 시퀀스
```mermaid
sequenceDiagram
 participant F as Browser
 participant G as Google
 participant B as Backend
 participant D as DB
 F->>G: GIS login
 G-->>F: credential
 F->>B: Q01 form and CSRF cookie
 B->>B: Verify CSRF
 B->>G: Keys on cache miss
 G-->>B: Keys
 B->>B: Verify proof
 B->>D: Find or create account
 D-->>B: Account
 B-->>F: 303 and cookies
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 participant D as DB
 F->>B: Q02 cookie
 B->>B: Verify JWT
 B->>D: Check active account
 D-->>B: Account state
 B-->>F: 200 or error
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 F->>B: Q03 cookie and CSRF
 B->>B: Verify Origin and applicable CSRF
 B-->>F: 200 and expired cookies
```
```mermaid
sequenceDiagram
 participant F as Browser
 participant B as Backend
 participant D as DB
 participant W as Remote worker
 F->>B: Q16 cookie and CSRF
 B->>B: Verify authorization
 B->>D: Retire account and lessons
 D-->>B: Commit confirmed
 B->>W: Block new effects and request cleanup
 W-->>B: Cleanup observation
 B-->>F: 200 and expired cookies
```
## 검증 경계
24시간은 사용자 확정. HS256, nonce 미발급, 오류 redirect, 자동 복구 금지, 누락 세션 로그아웃은 상세 후보. DB 고유 sub/생명주기, Q16 동시성/응답 유실, GIS 실제 POST, 키 캐시, JWT/CSRF 테스트 및 OpenAPI 동기화 미완료. 원격 플랫폼 인증은 격리 브라우저 내부 임시 유지, 로컬 실행기 API 제외.
