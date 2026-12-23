# TASK-075 — 로컬 Codex 사전 조사·검증 핸드오프
2026-12-22 / R01 / 작업 브랜치 r01/implementation-20261221

## 목적
추가 인프라 구현 전에 외부 제약, 팀원 계약, 기존 CDK 코드의 성립 여부를 증거로 확인한다. 별도 TASK 생성하지 않는다. GitHub를 정본으로 사용하고 결과도 같은 브랜치에 기록한다.

## 시작
git fetch origin
git switch r01/implementation-20261221
git pull --ff-only
git status --short
작업 트리가 깨끗하지 않으면 기존 변경을 보존하고 충돌 범위를 보고한다. main 최신 SHA와 작업 브랜치 SHA를 기록한다. 팀원 브랜치는 조회만 하고 병합하지 않는다.

## 읽을 기준
- docs/artifacts/tasks/TASK-075.json
- docs/design/api/IMPLEMENTATION-BASELINE.json
- docs/design/api/IMPLEMENTATION-WORK-ALLOCATION.md
- docs/design/api/FILE-TRANSFER-CONTRACT-V01.md
- product/lesson-registration-next/infra/DEPLOYMENT-DESIGN.md
- product/lesson-registration-next/infra/DEPLOYMENT-VERIFICATION.md
- infra/cell_data.py, test_cell_data.py, app.py, pyproject.toml (제품 루트 기준)
- 구현 기준이 가리키는 session lifecycle, remote browser transport, runtime, module interfaces, observability 계약. 최신 amendment 우선.

## 작업 범위
1. 팀원 최신 PR/브랜치와 main 확인: R03 API 실행/포트/환경변수/health/readiness/종료/스케줄러/AI, R04 frontend 빌드/상대 API 경로/Google/Viewer/S3, R05 DB/S3/browser/profile/외부 실행. 실제 파일과 SHA로 근거 기록. 누락 계약만 식별하고 담당 코드 변경 금지.
2. AWS read-only 사전 조사: 기존 IAM 검증(관리자, Budgets/CE 제한)을 참고하되 현재 STS identity/region 확인. ap-northeast-2 EC2 유형/가용 AZ/vCPU quota, RDS PG17 엔진 minor 및 orderable instance, VPC/EIP/NAT/ALB/CF quotas, 기존 VPC/stack/ECR/OIDC provider/CDK bootstrap/SSM 접근 조건 확인. AWS CLI describe/list/get 및 IAM simulation만 사용; denied/unknown 구분. 계정번호, ARN의 계정 부분, 토큰, 비밀값 공개 금지. 공개 요금 출처와 조회일 기록; $150/월 목표, AI/전송/백업/IPv4 포함, 강제 예산 아님.
3. 도메인 A/B: A AWS 제공 CloudFront 도메인 우선, B 소유 도메인+ACM 대안. 공식 최신 문서 및 기존 구현 사례로 viewer TLS, origin TLS 인증서/SNI, VPC Origin WSS 지원, 쿠키/Origin/캐시 정책, Google GIS ID token JS origin/브랜드 검증/운영 사용, S3 CORS 검증. 문서 확인과 실제 실험 구분. 기존 직접 Google 인증 유지; Cognito 전환 임의 결정 금지. 실제 AWS/Google 설정 변경 없이 가능한 범위만 확인하고 남은 PoC 절차/예상 비용/삭제 절차 제안.
4. 로컬 브라우저: 기존 R05 코드와 의존성 확인, 설치된 환경에서 Chromium/Headless Shell 호환, 모의 플랫폼 기준 1/2/4 동시 실행 자원 CPU/RSS/프로세스/Viewer 지연·전송량/종료 회수/프로필 격리·폐기 측정. 미구현 Viewer 등은 미검증으로 표시. 실제 외부 로그인/쓰기/인증정보 수집 금지. 사용자 환경과 Linux 배포 환경 차이 명시.
5. CDK 코드 실행: infra에서 uv sync(기존 lock 우선), uv run python -m unittest test_cell_data, uv run python app.py. 현재 app.py는 빈 Bootstrap이므로 기존 synth 성공을 Cell 성공으로 간주 금지. 별도 로컬 테스트 app으로 CellDataStack synth, 템플릿 검사. PG17 version constant, instance type, rds.force_ssl parameter group, AZ/subnet, SG, S3 TLS/POST CORS/retain/versioning, secret 보존 정책 검증. 오류 원인 기록; R01 소유 infra 내 최소 수정 허용, 테스트 추가 후 재실행. 운영 entrypoint 자동 활성화 금지. 임의 AWS deploy/bootstrap 금지.
6. 설계 갭: egress allowlist 강제(DNS/redirect/private/IMDS/QUIC 등), 브라우저 권한 격리, durable acceptance/분산 fencing, FILE-01 immutable final 및 staging lifecycle, P4 Reference max+1/unknown readback 및 Cell 전파, 독립 관측/알림, CD 생성·순차 업데이트·rollback·해제, DB 복구 후 외부 효과/동의 대조. 구현 전 결정과 구현 후 실험 분리.

## 실행 제한
AWS 자원 생성/변경/삭제, CDK deploy/bootstrap, 실제 외부 플랫폼 호출·로그인·쓰기, Google OAuth 설정 변경, 비용 발생 실험, main 병합 금지. 기존 자원 및 팀원 변경 보존. 비밀값을 stdout/로그/커밋에 남기지 않는다. 로컬 모의 시험은 허용. 의존성 설치 실패나 권한 부족은 우회하지 말고 기록. 승인 필요한 실험은 명령/비용/정리/합격 기준만 제안.

## 결과 산출 및 완료 기준
같은 브랜치 product/lesson-registration-next/infra/PREFLIGHT-RESULTS.md 작성. 각 항목 ID, 질문, 확인 명령(비밀 제거), 출처 URL/파일 SHA, 관측 결과, PASS/FAIL/UNKNOWN/NOT_RUN, 영향, 다음 조치, 승인 필요 여부. 비용표와 로컬 실측 환경/반복수 포함. 테스트 실제 출력 요약 및 실패 재현 절차. 결정 필요 사항만 별도 표. 기존 설계와 충돌 시 임의 변경하지 않고 제안. 문서 링크/registry 정책 확인 후 python tools/project_docs.py --validate-only 및 python tools/check_document_links.py 실행 가능한 경우 실행; 실패 기록. git diff --check, 변경 범위 확인, 결과 및 허용된 최소 수정 커밋 후 작업 브랜치 push. CI 결과 조회 가능하면 기록. main 병합 금지.
완료 보고: 결과 문서 링크, 커밋 SHA, 시험별 집계, 남은 blocker, 사용자 결정 필요 사항. 확인하지 않은 항목을 합격으로 표시하지 않는다.
