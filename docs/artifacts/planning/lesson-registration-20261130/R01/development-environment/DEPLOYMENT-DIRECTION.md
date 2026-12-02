# 배포 환경 기본 방향 — 공통 기준 확정

2026-12-02 / R01 / DEPLOYMENT_DEFAULTS_FIXED_DETAILS_PENDING. [현행 기준](DEV-BASELINE-20261202.md). R01 배포 담당, 강사 SSH VM 테스트, AWS 운영 목표. Docker를 기본 패키징 방식으로 정하고 다음 초기 운영 구성을 기본으로 사용한다. 실제 인프라의 용량/비용/구성 확정이나 생성은 아님.

| 영역 | 기준 |
|---|---|
| 테스트 | 강사 제공 SSH VM, VM 지원 시 Docker/Compose + 테스트 전용 PostgreSQL, MOCK 기본 |
| 서버 패키징 | Docker; 가능하면 동일 검증 이미지 digest, 설정·DB·자료·비밀 분리 |
| 초기 AWS 실행 | EC2 + Docker Compose (ECS/EKS 초기 필수 아님) |
| DB | RDS PostgreSQL, R02/R03 공통 버전·driver·이관 협의 |
| 이미지 | ECR |
| 권한·비밀 | IAM 최소 권한 / Secrets Manager; 실제 외부 인증 비밀은 임시 사용 후 폐기, 영구 Secrets 저장으로 대체 금지 |
| 네트워크 | VPC/Security Group, HTTPS/WSS 진입점 |
| 선택 | private S3 자료 저장 필요 시; CloudWatch/Systems Manager 운영 필요 시 |
| 원격 실행 | 독립 세션 격리·접근 차단·폐기·자원 한계 검증; R01/R05 배치 세부 협의 |

구현자의 내부 기술/구조는 자율. 특정 AWS SDK, ECS/Fargate, IaC, 컨테이너 분할, 신규 디렉터리는 강제하지 않음. R01은 실행·설정·포트·저장·초기화·정상 확인·종료 등 배포 접점만 협의. VM 접속 후 OS/자원/권한/네트워크 점검, 실제 통합 결과·비용·용량·region·네트워크 상세·인증 격리·배포 갱신/복구 설계 후 확정. ENV-04~07 및 실제 시험 미실행. AWS 리소스 생성, 비용 승인, 외부 실행 승인 없음. [구조화 기록](DEPLOYMENT-DIRECTION.json).
