# 개발환경 준비 진입점 (R01)
2026-12-02 / 준비용, 팀 확인 대기. 최종 상세 설계 및 실제 구현 승인 아님.
- [기존 자산 조사](ASSET-REVIEW-20261202.md) / [전수 목록](ASSET-INVENTORY-20261202.json)
- [개발환경 준비 범위](WORKSPACE-PREP-20261202.md)
- [담당별 참조/경로/계약 지도](DEVELOPER-REFERENCE-MAP.md) / [AI 원장](DEVELOPER-REFERENCE-MAP.json)
- [공통 로컬 구축 안내](LOCAL-SETUP.md) / [환경 확인 원장](LOCAL-READINESS.json)
- [R01 공통 환경·통합](R01-LOCAL-GUIDE.md)
- [R02 데이터·정보 준비](R02-LOCAL-GUIDE.md)
- [R03 API·시스템 동작·저장](R03-LOCAL-GUIDE.md)
- [R04 UI/UX·숨고](R04-LOCAL-GUIDE.md)
- [R05 원격 Runtime·크몽](R05-LOCAL-GUIDE.md)
기술 선정은 각 구현자. 기존 제품 기준 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8, 최신 설계 후보 c17e86a284bee63359a9d93ca31f20847675749c. 실제 로컬 확인/팀 ACK/최종 설계·구현 배정/기준선 배포는 미완료. main, 제품 코드 및 CI 미변경.

## 환경 준비 문서 검증 완료 / 팀 로컬 확인 요청
[정적 검증 결과](ENV-PREP-REVIEW-20261202.md) · [팀 전달 및 회신 양식](TEAM-LOCAL-SETUP-HANDOFF.md). 기존 제품/설계/참조 경로와 문서 링크 일치. 현재 팀 로컬 확인 요청 가능; 실제 설치/검증·담당자 계획·최종 설계/배정·공통 구현 기준선은 미완료.

## 개발 운영 결정 범위
[책임·공유 계약·우선순위 규칙](DEV-OPERATING-BOUNDARIES.md) · [AI용 원장](DEV-OPERATING-BOUNDARIES.json). R01은 책임 경계와 공유 계약 관리 및 공통 우선순위 규칙을 정리한다. 구현 계획·세부 방법은 담당자 자율, 협의 불가 시 R01 조정. 기존 협업 규칙 유지.

## 배포 환경 방향 (잠정)
[배포 환경 권장안](DEPLOYMENT-DIRECTION.md) · [구조화 기록](DEPLOYMENT-DIRECTION.json). R01 배포 담당, 강사 제공 SSH VM 테스트, AWS 운영 목표. Docker/EC2/RDS/ECR/IAM/Secrets 등은 구현 및 검증 결과에 따라 조정할 권장 후보이며 확정 설계나 구현 제약이 아니다.

## 통합 개발환경 공통 준비 (ENV-01~03)
[통합 실행·환경별 분리·배포 연결 기준](INTEGRATION-ENVIRONMENT.md) · [구조화 기록](INTEGRATION-ENVIRONMENT.json). 권장 공통 준비만 정리 완료. 구현자 기술 선택 자율, 실제 로컬/통합 실행 및 배포는 후속 확인.
