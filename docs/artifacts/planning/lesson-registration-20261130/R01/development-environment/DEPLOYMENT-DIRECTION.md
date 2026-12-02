# 배포 환경 방향 — 잠정 권장안
2026-12-02 / R01 / DEPLOYMENT-DIRECTION-20261202
**PROVISIONAL_RECOMMENDATION**. AWS 구성은 구현 결과에 따라 변경 가능하며 확정 물리 설계가 아니다.

## 확인된 전제
- 배포 담당: R01.
- 테스트 배포: 강사 제공 SSH 접속 가능 VM. OS/자원/설치 권한/네트워크는 실제 접속 후 확인.
- 실제 배포 목표: AWS. 세부 서비스 구성은 잠정 후보.
- PostgreSQL 방향 및 기존 승인된 보안·계약·실행 제한 유지.

## 잠정 권장 구성
| 영역 | 후보 |
|---|---|
| 패키징/실행 | Docker / 초기 Docker Compose |
| AWS 컴퓨팅 | EC2 |
| DB | RDS PostgreSQL |
| 이미지 | ECR |
| 접근 권한/비밀 | IAM / Secrets Manager |
| 자료 | 필요시 Private S3 |
| 네트워크 | VPC / Security Group / HTTPS·WSS 진입점 |
| 운영 | 필요시 CloudWatch / Systems Manager |
| 원격 실행 | 별도 격리 경계. EC2 또는 ECS/Fargate 등은 호환성과 격리 검증 후 선택 |
| 테스트 VM | VM 지원 시 Docker 기반 합성 시험, disposable PostgreSQL |
가능한 경우 동일 검증 이미지 digest와 환경별 설정을 사용하되 필수 구현 방식으로 고정하지 않는다. 서비스 수·인스턴스·비용·IaC·배포 경로는 미확정.

## 적용 경계와 후속 판단
구현자는 담당 기술과 내부 구조를 독립적으로 계획한다. 특정 AWS 서비스에 직접 의존하는 구현, 컨테이너 분할, Dockerfile/배포 디렉터리 신설을 현재 요구하지 않는다. R01은 실행·설정·포트·저장·초기화·정상 확인·종료 등 배포에 필요한 접점만 관련 owner와 협의한다.
실제 구현 계획과 통합 결과, 자원 요구량, VM 환경, 브라우저 세션 격리 및 비밀 보호, 비용/운영 부담을 근거로 재검토한다. 기존 승인 정책과 외부 실행 HOLD는 유지. 운영 환경은 검증된 접근 권한·격리·폐기 조건을 충족해야 한다.

ENV-01~03 공통 기준은 [통합 개발환경 및 배포 연결 기준](INTEGRATION-ENVIRONMENT.md)에 정리했다. 실제 실행 구성과 검증은 대기. ENV-04~07 VM 조사 및 테스트/실제 배포·갱신·복구 상세 설계는 후속. 현재 AWS 리소스 생성, VM 접속, 비용 검증, 배포·구현 승인 없음.
[구조화 기록](DEPLOYMENT-DIRECTION.json) · [개발 운영 경계](DEV-OPERATING-BOUNDARIES.md).
