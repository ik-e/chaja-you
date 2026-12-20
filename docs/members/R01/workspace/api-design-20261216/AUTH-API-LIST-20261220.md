# 계정 및 인증 API 목록 결정 — 2026-12-20
TASK-071 / R01. 목록 단계 결정. OpenAPI V16 상세 계약은 후속 통합 대상이며 이 문서는 전역 freeze가 아니다.

## 근거
12/19 멘토링 전사문 https://univai.co.kr/share/dbb91d35-0fc1-4913-8dc0-6753ac9a7094 (01:20–02:35 로그아웃/계정 폐기, 23:27–23:58 콜백, 31:48–34:58 사전 등록 및 인증). 기존 openapi-v16.json Q01/Q02/Q03/Q16. Google GIS 공식 가이드 https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid 및 https://developers.google.com/identity/gsi/web/guides/verify-google-id-token.

## 사전 연동 (운영자, 사용자 API 아님)
Google Cloud 프로젝트, Auth Platform Branding/Audience/Data Access, Web OAuth client, 테스트 사용자/게시 상태, 실제 HTTPS origin 및 직접 POST login_uri의 정확한 redirect URI 등록. 개발/운영 설정 분리. Client ID를 UI GIS 초기화와 서버 허용 audience에 설정. 필요한 신원 정보만 사용. 도메인/브랜딩 검증은 Google 요구 조건에 따라 수행. Client secret, access/refresh token 교환은 ID token 직접 POST 방식에 불필요. 실제 등록 여부 및 테스트는 미확인.

## 외부 연동
UI → Google GIS SDK: 로그인 시작/사용자 인증. Google GIS를 통한 브라우저 → Q01: credential 및 g_csrf_token cookie/body. 서버 → Google 공개 서명키 endpoint: 지원 라이브러리로 키 조회/캐시, signature/aud/iss/exp/sub 검증. 별도 사용자정보 API 불필요. nonce 사용 시 발급·일회성 검증을 함께 설계; 별도 API를 전제하지 않음.

## 서비스 API 목록 (3)
| ID | Method | URI | 목적 | 입력 획득 |
|---|---|---|---|---|
| Q01 | POST | /auth/google | Google 결과 검증, 계정 조회/최초 생성, 자체 인증 발급 | GIS credential, CSRF cookie/body |
| Q02 | GET | /account | 새로고침/진입 시 본인 활성 계정 및 인증 확인 | Q01 쿠키 |
| Q16 | DELETE | /account | 명시적 계정 폐기, 접근 차단 및 소유 자원 정리 | Q01 쿠키, CSRF 값; 결과 회수 키 정책은 상세 계약 재검토 |

Q03 제외: 명시적 로그아웃은 현 기능 범위에서 제외하며 만료 처리로 대체. Google 로그아웃과 자체 로그아웃은 기술적으로 별개. 별도 signup/login-start/callback/token-refresh API 없음; Q01이 callback 역할. Q02는 기존 204 상태 확인 의미 유지.

## 자체 인증 및 안전 조건
서명된 유한 수명 인증값을 Secure HttpOnly 쿠키로 발급; SameSite/Origin 및 세션에 결합된 CSRF 검증. Google 증거는 검증 후 폐기, 로그 금지. 보호 API마다 서명/만료/활성 계정 및 소유권 확인. 만료 후 Q01 재인증. 별도 세션 저장소/Redis/DB 테이블 추가 없음. 개별 세션 즉시 폐기 기능 없음. 계정 복구 시 이전 인증값 재활성화 금지: DB 생명주기 기준과 발급값 대조가 가능한지 검증하고 불가능하면 복구 보류. Q16은 외부 게시물 삭제 금지; 원격 브라우저 연결 차단 및 자원 폐기, 진행 중 효과는 별도 확인. 외부 플랫폼 인증값은 격리 원격 브라우저 내부 임시 유지, 서비스 코드에서 추출/복사/별도 저장 금지. 로컬 작업 API 제외.

## 검증 및 후속
목록 수준: 사전 등록→GIS 시작→결과 수신→계정 확인/생성→자체 인증→보호 요청→만료/재인증→계정 폐기 경로 대응. 신규 API 추가 근거 없음. 상세 단계에서 직접 POST 성공 후 303 등 화면 이동, 실패/취소/응답 유실, TTL/nonce, CSRF, 복구 시 이전 토큰 차단, Q16 결과 회수 및 자원 정리 계약을 검증. Google 실제 등록/연동, DB V11 생명주기 필드 검증, OpenAPI 및 관련 문서 동기화 미완료. 기존 V16 보존; 전체 API 목록 확정 후 상세 계약과 시퀀스 작성.
