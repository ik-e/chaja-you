# DEV-BASELINE-20261202 — 설계 및 공통 개발 세팅 기준 확정

2026-12-02 / R01 / DEVELOPMENT_REFERENCE_FIXED_FINAL_APPROVAL_PENDING. 사용자 요청에 따른 개발 기준 지정. 이 문서는 설계 정본의 SHA 및 개발 준비 기준을 확정하며, 팀의 최종 상세 설계 승인·신규 TASK 활성화·실제 실행 승인과 구분한다.

## 1. 고정 참조 및 권위
| 구분 | 기준 |
|---|---|
| 설계 | [RB-20261202-03](https://github.com/ik-e/chaja-you/blob/f0aea62dffa53d2500c1f89ffe8f70014762a95f/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TEAM-REVIEW-BASELINE-20261202-03.md), [고정 설계 트리](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design), `d81081486b7f14b277c367d5b1fdac882022b247` |
| 코드 출발점 | main 스냅샷 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0` ([제품 경로](https://github.com/ik-e/chaja-you/tree/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/product/lesson-registration)) |
| 이전 제품 재현 | `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8` 및 역할별 별도 고정 ref; 현재 main과 이전 제품 및 두 R01 작업 브랜치의 제품 167개 blob 모두 동일(정적 대조) |
| 제품 루트 | `product/lesson-registration/` |
| 검증/합의 | RB-03 독립 스키마 191/191 및 기록된 국소 모의 시험; 신규 공식 validator 및 직접 IF 합의 대기. 실제 제품 시험 아님. |
RB-02는 역사 근거, RB-03 활성 API/스키마 우선. A15는 GET /v1/commands/{kind}?request_key=...; 정확 원본 키 및 64/256 조건 유지. 기존 11/24 제품 contract pin/runner는 legacy 재현에만 사용. 정본 적용/신규 TASK는 AGENTS → 현재 Phase/CURRENT → 실제 배정 TASK/intent 확인. 현재 main의 048~054 보류를 자동 해제하지 않는다.

## 2. 공통 개발 기준
| 항목 | 확정 기준 |
|---|---|
| Git/작업 공간 | 공통 코드 출발 SHA 고정, owner별 branch/worktree, 기존 작업 변경 보존; 새 구현 branch는 승인 TASK에 연결. 다른 owner 파일 직접 변경 금지. |
| 로컬 재현 | 기존 Git, uv, Python 3.12, 제품 uv.lock 및 dependency group, `--locked`; 새 내부 라이브러리/프레임워크는 담당자가 결정, shared 변경만 협의 |
| DB | PostgreSQL 목표, RB-03 9관계/97컬럼 계약; R02/R03이 동일 주요 버전·driver·DDL 이관/잠금/시험 및 정확 신규 경로 책임을 협의, SQLite는 기존 시험 재현용 |
| 실행 | 제품 루트의 공통 실행·종료·정상 확인 방법은 통합 시 제공; 현 dev.py는 구 제품용. 필수 공통 포트/설정 키·컨테이너 분할을 임의로 고정하지 않음. |
| 연결 | I1~I5/IF-01~08. HTTP·UI/Viewer 권한과 same-origin, 실제 API 실패를 모의 성공으로 대체하지 않음. |
| 시험 | 독립/통합/VM은 명시 MOCK 기본; DB/자료/로그/profile/자격증명 환경별 분리, 실제 비밀·개인정보·인증 세션 커밋 금지. 운영 환경과 도메인 ACTUAL/MOCK 구분. |
| 협업 | DEV-D01 핵심 가치·필수 의존·정확성/안전 우선; D04 책임 경계, D05 영향 계약 협의. 그 밖의 계획·기술·순서·시험 방법 담당자 자율; 담당자→관련 담당자→R01 조정. |

## 3. 배포 기본 방향 확정
R01 배포 담당. 강사 제공 SSH VM을 테스트 배포 환경으로, AWS를 실제 배포 환경으로 한다. 서버 배포의 기본은 Docker 이미지; 초기 운영은 EC2 + Docker Compose, DB는 RDS PostgreSQL, 이미지 ECR, IAM 최소 권한 및 Secrets Manager, VPC/Security Group과 HTTPS/WSS 연결. S3는 자료 저장 필요 시, CloudWatch/Systems Manager는 운영 필요에 따라 적용. ECS/EKS는 초기 필수 아님. 원격 브라우저는 검증된 격리 경계·세션 폐기 조건 충족 후 배치한다. 가능한 동일 검증 이미지 digest를 사용하고 설정·DB·자료·비밀·profile 분리.

실제 VM의 OS/자원/권한/네트워크, DB major/driver, AWS region/용량/비용·상세 네트워크·컨테이너 분할/이미지/배포·갱신·복구는 아직 확정할 근거 부족. R01이 담당자 실행 접점과 실제 검증을 받아 결정. 배포 방향을 채택했지만 자원 생성/비용 승인/실제 배포/외부 실행은 아니다. 구현 모듈의 AWS SDK 직접 의존·ECS·IaC·별도 서비스/디렉터리는 강제하지 않는다.

## 4. 팀 전달 및 다음 단계
공통 [로컬 안내](LOCAL-SETUP.md) · [참조 지도](DEVELOPER-REFERENCE-MAP.md) · [개발 운영 경계](DEV-OPERATING-BOUNDARIES.md) · [통합 기준](INTEGRATION-ENVIRONMENT.md) · [배포 기본 방향](DEPLOYMENT-DIRECTION.md) · [팀 전달](TEAM-LOCAL-SETUP-HANDOFF.md).
각 owner의 기존 PLAN/README에 필요한 설치·start/health/test/stop·버전·포트/origin·DB/자료·mock/외부 의존·근거만 기록한다. 새 강제 제출 양식 없음.
R03 공식 validator 실행, IF-01/02/08 영향 재확인 및 다른 미합의 IF 직접 ACK. R02/R03 DB 책임·실행 접점 협의. R04 UI와 API/Viewer 연결 및 오류 표시. R05 runtime과 브라우저 격리·A15 복구 조건. R01 공통 개발 준비/통합·배포. 실제 신규 구현의 활성화와 공용 계약 변경은 현재 Phase/TASK 및 합의 조건 확인 후; 독립 계획·로컬 재현·안전한 준비는 지금 병행.
기존 H04/H05/H06, 34+8 실제 외부 HOLD, 유료 호출 승인 별도, 미합의 계약은 확정으로 간주하지 않음.

## 5. 검증 상태
RB-03 고정 파일 11개 blob pin 및 source 167개 동일 확인. 실제 팀 로컬 설치/통합/VM/AWS·공식 RB03 Python 미실행, 팀 ACK 및 전달 수신 미확인. 기존 증거의 SHA와 시험 종류 보존. [AI 원장](DEV-BASELINE-20261202.json).
