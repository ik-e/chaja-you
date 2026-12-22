# TASK-075 — AWS 기본 도메인 Google SSO 검증
2026-12-22 / R01 / r01/implementation-20261221

## 목적
A안(CloudFront 제공 도메인)에서 기존 Google GIS ID Token 인증을 운영할 수 있는지 확인한다. B안(소유 도메인)은 대안으로 유지한다. 인증 시스템 재설계, Cognito 전환은 범위 밖이다.

## 시작 및 근거
git fetch origin; git switch r01/implementation-20261221; git pull --ff-only; git status --short
기존 변경 보존. infra/PREFLIGHT-RESULTS.md, DEPLOYMENT-DESIGN.md, DEPLOYMENT-VERIFICATION.md 및 docs/design/api/IMPLEMENTATION-BASELINE.json 확인. 최신 main과 작업 HEAD 기록.

## 1. 무변경 검증 (즉시 수행)
- 최신 Google 공식 GIS/OAuth 문서에서 승인된 JavaScript origin, HTTPS/FQDN, public suffix/registrable domain, authorized domain, basic openid/email/profile 범위, testing/external production, 브랜드 표시 및 검증 필요 조건을 구분한다. 모든 앱에 브랜드 검증이 필수라고 가정하지 않는다.
- CloudFront 기본 hostname의 public suffix 및 소유권 증명 가능 방식(HTML/URL-prefix 등)이 Google OAuth authorized domain 검증에 실제 인정되는지 확인한다. Search Console 등록 가능성과 OAuth 승인 가능성을 혼동하지 않는다.
- 접근 가능한 Google Cloud Console에서 기존 OAuth client 유형, publishing status, scope, 승인 origin 및 검증 상태를 읽기 전용 확인한다. 권한 없으면 UNKNOWN, 필요한 사용자 조작을 정확히 제시한다. client secret/token/개인정보 기록 금지.
- 기존 CloudFront distribution이 있는지 AWS read-only 조회. 실제 hostname이 없으면 가상의 hostname 등록 성공을 주장하지 않는다.
- 기존 Google ID Token 서버 검증 계약과 테스트를 확인한다. issuer/audience/expiry/signature 및 자체 세션 발급 조건 유지.

## 2. 최소 PoC 계획 (1단계로 결론 불가 시)
- S3 private + OAC + CloudFront 기본 HTTPS 도메인 + GIS 정적 페이지 후보. EC2/RDS 불필요. 별도 테스트 OAuth client 후보, 기존 운영 client 변경 금지.
- 실제 hostname 승인 origin 등록, 테스트 사용자 직접 로그인, ID Token 발급 및 기존 로컬 검증기에서 검증(토큰을 로그/파일/커밋에 남기지 않음), 잘못된 audience 거부, 운영 publishing/brand/domain 조건 별도 확인.
- 사용자 직접 로그인 필요 시 중단하고 필요한 조작만 안내. 테스트 성공은 production 승인 증거가 아님.
- AWS 자원/Google 설정 변경 전 계획, 예상 비용(시간/요청/저장), 실행 명령, 정확한 자원 목록, cleanup 순서 및 검증 기준을 제시하고 별도 승인 대기. CloudFront disable 후 삭제 및 OAC/S3 객체 버전 정리, 임시 OAuth client 삭제, 잔여 자원 확인 포함.
- origin TLS 및 Viewer WSS는 별도 ingress 검증 게이트로 유지. S3 정적 PoC로 EC2 origin TLS/WSS 성립을 주장하지 않는다. 통합 PoC가 더 효율적이면 비교 제안.

## 판정
A PASS: 실제 origin 등록/로그인/기존 검증 및 해당 사용 범위의 production 정책 충족 근거 확보.
A PARTIAL: 테스트 로그인만 성공 또는 운영 정책 미확정.
A FAIL: 실제 정책/등록 제약으로 불가함을 근거로 확인. B안 제안.
UNKNOWN: 접근/실험/공식 근거 부족. 필요한 다음 조치 명시.

## 결과 및 제한
infra/SSO-PREFLIGHT-RESULTS.md에 질문별 PASS/FAIL/UNKNOWN/NOT_RUN, 공식 URL/조회일, 실제 명령과 비밀 제거된 결과, A/B 판정, 사용자 결정 및 최소 PoC 계획 기록. 같은 브랜치 commit/push, SHA 보고. main 병합, 팀원 코드 수정, AWS 자원 생성/변경/삭제, Google OAuth 설정 변경, 실제 외부 플랫폼 로그인/쓰기 금지. 이번 핸드오프는 읽기 전용 검증 승인 범위이며 비용 발생 PoC 실행 승인이 아니다.
