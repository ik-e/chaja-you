# HRESP-20261130-01 · 공통 설계 기준 검토 및 상세 설계 배정

- target: TASK-058, TASK-060~063, PHASE-20261126-01
- action: modify
- author / authority: R01
- date: 2026-11-30
- drafted_by: AI (R01 대화 지시 및 전달 보고 요약, 팀원 대리 승인 아님)

R01은 11/30 아침 회의의 1차 강사 식별 및 레슨 공고 임시저장·등록·수정·삭제·조회, 외부 등록·갱신·삭제·심사 상태 조회, 전체 확정 저장 버전 보존(부담 과도 시 최신+이전 최대5 대안), 조건부 2차 공고 자동 조회 및 수강생 신청 조회/관리 검토를 반영하도록 했다. 오류/Auto-healing 상세는 사용자 스토리 이후. 공통 기준안 Discord 전달을 보고했고, R01 TASK 정리와 팀원 상세 설계 TASK 할당을 지시했다. R05 부재 중 배정 유지, 복귀/착수/ACK·기한 미확인.

- R01 TASK-058 통합 책임 연속 개정, R02 TASK-060 데이터/DB/정보 준비, R03 TASK-061 시스템/API/상태/오류, R04 TASK-062 스토리/UI, R05 TASK-063 플랫폼/실행/인증/보안. 공통 의미·범위/불변 조건 변화만 R01 판단, 세부 IF 관련 담당자 직접 합의.
- 이전 단계의 R01 단독 상세 DB 및 API 후속 단계 제한은 이번 상세 설계 배정에 한해 개정. 사용자 스토리→데이터→API의 판단 순서 유지, 초안 병행. 기존 TASK-048~054 구현 보류, 055~057/059 입력 인계·상태 보존. 실제 구현/마이그레이션/로그인·자동화/인증정보 취급/외부 효과 및 P2 활성화 금지.
- R05 부재 동안 IF-04/05/06·IF-08 외부 구간 잠정, 나머지 독립 진행. 12/4 통합·12/1 R04 1차 인계·R02 부재 전 인계는 내부 목표 제안, 실제 가능성 별도 확인. 기존 12/8 mock MVP 및 1/4 목표 확대 없음.

[공통 기준](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/COMMON-DESIGN-BASELINE.md) · [용어](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/TERM-DELTA.md) · [팀 인계](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/TEAM-HANDOFF.md) · [배정안](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/KICKOFF-REVIEW-AND-ASSIGNMENTS.md).

## 후속 적용 안내 (2026-11-30)

위 원문은 당시 배정 근거로 보존한다. 설계 통합 시점·구현 전환 조건은 [HRESP-20261130-03](HRESP-20261130-03_week4_design_to_implementation.md)로 부분 개정되었다(12/2 구현 필수 설계 검토, 12/3 승인 영역 mock 구현 및 잔여 보완 목표; 그 전까지 구현 보류). 기존 배정·범위·R05 부재 및 외부 실행 제한은 유지한다.

> **2026-12-01 식별자 정정:** 당시 R02 배정 `TASK-060`은 main의 R01 회의록 TASK-060과 충돌하여 동일 작업을 `TASK-064`로 이동한다. 당시 사용자 의도·담당·범위·목표일 및 근거는 유지하며 새 작업 배정이 아니다. [현행 인계 원장](../../artifacts/state/design-task-handoff-20261130.json).
