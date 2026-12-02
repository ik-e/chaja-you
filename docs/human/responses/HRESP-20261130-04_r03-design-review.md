# HRESP-20261130-04 · R03 상세 설계 검토 판단

- target: TASK-058, TASK-061, TASK-050, I04/I08/I10/I14/I16, D03/D06, IF-01/02/08
- action: clarify
- authority: R01
- date: 2026-11-30
- drafted_by: AI (R01 대화 판단 요약)
- 전달: R01이 Discord 전달 완료 보고. R03 수신·정식 TASK ACK·완료·추가 정책 합의는 미확인.
- 기준: 기존 PR69 `2308769`; [기존 운영 의도](HRESP-20261130-03_week4_design_to_implementation.md), [성과 재사용](HRESP-20261130-02_reuse-team-work-and-task-handoff.md) 유지.

## 판단

| ID | 대상 | 판단 및 후속 조건 |
| --- | --- | --- |
| R03-01 | TASK-050 구현 재개 | **보류 유지.** 상세 설계 완료 및 검토 후 별도 승인. 12/2 구현 필수 설계 검토, 12/3 승인 구간 구현 목표 유지. TASK-061 설계·협의는 계속. |
| R03-02 | 인계 경로 | **자율 결정.** 기존 workspace/test/ 유지 또는 workstreams/R03/ 선택 가능. 문서/TASK/근거 참조 유지. 이동·복제·새 PR 강제 없음. |
| R03-03 | 레슨 ID | **조건부 수용.** 첫 임시저장 ID 사전 확보와 최초 확정 버전 생성은 구별. 레슨/편집 객체·식별·상태·목록 표시의 의미 및 R02/R04 계약 일치 검증 후 확정. |
| R03-04 | 내부 임시저장 ACT | **기존 설계 활용.** TERM-DELTA의 CD_REQUEST_INTERNAL_DRAFT_SAVE, CD_PERSIST_INTERNAL_DRAFT, CD_REQUEST_INTERNAL_DRAFT_READ, CD_READ_INTERNAL_DRAFT를 우선 검토; 중복 ACT 추가 금지, 실제 누락만 정규화. |
| R03-05 | AX04 명령 상태 | **공통 설계 보완 필요.** 명령/요청값/결과의 정규 객체 및 상태 귀속, 처리 진행·반영 판정·결과 보존/조회 가능 상태의 전이·허용 조합 검증. 만료가 과거 반영 사실을 바꾸지 않음. reserved/expired 물리 대응 잠정; no_commit_proven은 지연 반영 불가 근거 없으면 미판정. |
| R03-06 | ER 보존 만료 | **잠정 계약 허용.** 만료·실패·결과 불명 구별 및 동일 명령 자동 재실행 금지. 410·최신 레슨 확인·30일·ER-06 하위 연결은 관련 담당자 합의 후 잠정 적용. 최종 오류/보존/권리 정책 수립 시 재검토(최소 키 기록·폐기 포함). |

## 연결 및 후속

- R01(TASK-058): 위 03~06을 기존 공통 정규화/오류 정책 검증 입력으로 연결. G1/G2 객체·상태 귀속, G3/G4 상황·원자 동작, G5/G6 팀 IF 정합성·검토. 공통 의미 최종 승인 전 후보 유지.
- R03(TASK-061): 아래 기존 상세 설계/협의/시험 근거 재사용. IF-02/01 보고된 합의, IF-03 예시·보류 사유 및 레슨/버전/목표 집계 연결 확인. IF-05/06/08 외부 영역 R05 확인 대기. API·Store·UI 영향만 보완. 신규 구현·마이그레이션 및 실제 외부 실행 미승인.
- 210개 기존 회귀·19개 독립 SQLite 제약 및 모형 시험은 R03 보고된 결과(재실행 안 함). HV-01~22 제품 HTTP 시험은 재개 후 별도. PR70 합의와 main 병합 구분.

## 고정 근거

- [R03 11/30 일일 인계·결과 및 미완료](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/daily/2026-11-30.md)
- [R03 공통 기준·의미 영향 4건](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_공통기준_검토.md)
- [R03 API·Store·port 계약](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_계약.md)
- [R03 R02·R04 교차 검토 및 보고된 ACK](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_R02-R04_교차검토.md)
- [R03 기존 코드 재사용/신규 구분](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_실제코드_대조.md)
- [R03 FLO API 영향표](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_FLO_API_변경영향표.md)
- [R03 OpenAPI 설계 초안](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json)
- [R03 API-DB 대응표](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_API-DB_대응표.md)
- [R03 SQLite 스키마 초안](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_sqlite_schema_draft.sql)
- [R03 오류·복구 검증 사례](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_오류복구_검증사례.md)
- [R03 HV-01~22 제품 HTTP 재검증 명세](https://github.com/ik-e/chaja-you/blob/39ff229543757a1cd9f2e4e1c4dd51a7b50d6a03/docs/members/R03/workspace/test/2026-11-30_R03_HTTP_재검증_명세.md)
- [R02 PR70](https://github.com/ik-e/chaja-you/pull/70)
- [기존 TERM-DELTA](https://github.com/ik-e/chaja-you/blob/bffd3000391f3174d21fcf519d3f4d12ef1e8e4a/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/TERM-DELTA.md)
- [TASK-058](../../artifacts/tasks/TASK-058.json) · [TASK-061](../../artifacts/tasks/TASK-061.json) · [인계 원장](../../artifacts/state/design-task-handoff-20261130.json) · [정규화 검증 원장](../../artifacts/planning/lesson-registration-20261130/R01/agreement-and-validation.json)
