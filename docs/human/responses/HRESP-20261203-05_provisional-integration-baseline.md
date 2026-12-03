# HRESP-20261203-05 · 잠정 통합 대상과 실행환경 적용

- target: TASK-058, TASK-060~063, G-KM-01, ENV-01~03
- action: approve
- authority: R01
- date: 2026-12-03
- drafted_by: AI (R01 지시 및 권장안 수용 기록)

## 사람의 지시 원문

> 이렇게 진행하면 될 것 같은데 우선 반영하고 팀원들이 피드백을 주면 바꾸는 식으로 하면 될 것 같고 지금 팀원들의 작업 상황을 고려해서 수정이 필요한 부분은 수정하고 반영하면 될 것 같아 너 생각은 어때?

## 적용 안내

[기존 R01 실행 계획의 12/3 잠정 통합 기준](../../../product/lesson-registration/evidence/PLAN.md#123-잠정-통합-대상-및-실행환경-task-058)을 적용한다. 기존 main 기반 R01 통합 브랜치 재사용, R03 PostgreSQL 서버 중심 조립, Python 3.12/uv, 공동 시험 후보 PostgreSQL 14.24/psycopg 3.2.10, 기존 웹·Playwright/Chromium, 실제 내부 모듈과 명시 외부 MOCK을 우선한다. 로컬 통합 먼저, Docker/VM/AWS는 기존 승인 경계와 실제 결과를 따르며 별도 검증한다. OS/PG 배포 버전·물리 분리·실행 기술은 잠정 후보 또는 owner 세부 결정이다.

기존 [크몽 작업 범위](HRESP-20261203-03_kmong-first-registration-work-order.md), [공통 검증 기준](HRESP-20261203-04_io-clarification-and-verification.md), RB-03 고정 pin 및 ENV-01~03 유지. 독립 작업은 계속하고, 실제 인계 SHA와 영향 IF 직접 ACK 전 해당 연결을 확정하지 않는다. 다른 owner 코드를 임의 병합·수정하지 않는다. 실제 플랫폼·유료 모델·외부 공개·VM/AWS 변경 및 P2 권한을 추가하지 않는다.

팀 피드백은 INTENT-GOV-002에 따라 현재 근거와 범위에 맞게 판단한다. 단순 환경/조립 조정은 기존 담당자 협의와 시험으로 반영하고, 공유 의미·정책·범위 변화만 필요한 권한자에게 반환한다. 이번 기준은 팀 최종 합의·실행 완료가 아니며 별도의 새 TASK나 일괄 문서 재작성 의무를 만들지 않는다.
