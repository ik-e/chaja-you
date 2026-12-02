# 팀원 전달 — 설계 기준 및 공통 개발 세팅 확정 (R01)

2026-12-02 / DEV-BASELINE-20261202 / 팀 확인 요청. [공통 기준](DEV-BASELINE-20261202.md) · [RB-03 기준선](https://github.com/ik-e/chaja-you/blob/f0aea62dffa53d2500c1f89ffe8f70014762a95f/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TEAM-REVIEW-BASELINE-20261202-03.md) · [로컬 안내](LOCAL-SETUP.md) · [참조 지도](DEVELOPER-REFERENCE-MAP.md).
- 설계 기준: RB-20261202-03, `d81081486b7f14b277c367d5b1fdac882022b247` ([고정 설계](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design)). RB-02는 과거 기록. A15 query 방식 적용. 공식 validator/직접 IF 합의는 별도 마무리.
- 코드 공통 출발점: `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 제품 루트 product/lesson-registration/. 기존 source refs는 재사용/재현 근거, 현재 제품 167개 blob 동일 확인. 기존 팀 브랜치 및 변경 보존.
- 로컬: 기존 Git/uv/Python 3.12/lock 재현. PostgreSQL 목표, 실제 버전·driver·마이그레이션 책임 R02/R03 협의. 내부 기술/작업 순서 자율.
- 테스트 배포: 강사 SSH VM. 운영 기본: AWS EC2 + Docker/Compose, RDS PostgreSQL, ECR, IAM, Secrets Manager; R01 담당. 실제 세팅·검증/자원 선택 별도.
- 우선순위: 핵심 사용자 가치, 필수 의존 해소, 정확성·안전. 파일/TASK 한 명 책임, 공유 계약 관련 owner 직접 협의, 미해결만 R01.
- 개발·통합 시험 MOCK 기본, 실제 로그인/등록/유료 모델/H04/H05/H06 및 외부 HOLD 유지. 기존 세션·비밀·실제 개인정보·운영 데이터 재사용 금지.

| 역할 | 확인할 내용 |
|---|---|
| R01 | 공통 환경·실행·통합·배포 기준, 미해결 계약 조정 |
| R02 | 데이터/정보 준비, PG DB 책임·실행 접점과 IF-02/08 및 미합의 IF 확인 |
| R03 | 공식 RB-03 validator, API/내부 동작/DB 쓰기 및 A15 exact key 시험, IF-01/02/08 |
| R04 | UI/숨고, query encoding/receipt-current, API origin/Viewer, 미합의 IF 확인 |
| R05 | Runtime/크몽, 원본 키와 동일 요청 재실행 방지 조건 확인, IF-04/05/06/08 |
각자의 [R01](R01-LOCAL-GUIDE.md) / [R02](R02-LOCAL-GUIDE.md) / [R03](R03-LOCAL-GUIDE.md) / [R04](R04-LOCAL-GUIDE.md) / [R05](R05-LOCAL-GUIDE.md) 안내 참조. 전체 설계를 반복 검토하지 않고 변경 영향 및 미합의 계약만 확인.

회신은 기존 PLAN/README 또는 기존 TASK 기록에서 필요한 내용만: 역할/기준 SHA/실제 로컬 결과(PASS/FAIL/NOT_RUN 및 근거), 사용 기술/버전·설치·start/health/test/stop·포트/origin·DB/임시 자원·mock 의존, 관련 IF별 ACK/CONFLICT/NOT_REVIEWED 및 남은 협의. 공통 설정/파일 변경은 영향 담당자와 직접 협의. 비밀값/개인 절대 경로 금지. 새 강제 양식 없음.
현재 Phase/TASK 확인: 기존 048~054 보류는 자동 해제되지 않는다. 독립 계획·로컬 재현 및 준비 병행 가능, 신규 구현 활성화·미합의 계약 확정·제품/실서비스 실행은 별도. 팀 실제 전달 수신 미확인.
