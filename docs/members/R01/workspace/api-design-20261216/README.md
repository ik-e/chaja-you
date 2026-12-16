# TASK-071 API 설계 참고 정보

2026-12-16 · R01 작업 기준. 기존 TASK/WORK-CONTEXT를 대체하지 않는다. API 범위: 외부 REST, 내부 모듈/Tool 계약, 프로토콜, 오류 전달·대응, 비동기, 기록 계약.

## 1. 현행 필수 입력

- [WORK-CONTEXT.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/design/lesson-registration/WORK-CONTEXT.json)
- [proposal-v1.2.json](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) — 목적·요구사항
- [common-design-baseline.json](https://github.com/ik-e/chaja-you/blob/f81071636b6286626008cae1ea73b17fbfd559d8/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json) — 채택 공통 정책 및 우선순위
- [HRESP-20261216-01_api-ai-design-assignment.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/human/responses/HRESP-20261216-01_api-ai-design-assignment.md)
- [PHASE-20261216-01.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/human/phase-intents/PHASE-20261216-01.md)
- [DESIGN-BASELINE-20261216.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/DESIGN-BASELINE-20261216.md)
- [freeze-20261216.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/freeze-20261216.json)
- [design.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/design.json)
- [json-values.schema.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/json-values.schema.json)
- [schema.sql](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/schema.sql)
- [reference.v06.3.schema.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review/reference.v06.3.schema.json)
- [conversion-rules.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/conversion-rules.json)

### 공통 정책의 정확한 근거

- SC 서비스 범위: [w03-remediated-action-scope.json](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w03-remediated-action-scope.json)
- J11 EP01~12 오류 정책: [w06-error-response-policy.json](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-error-response-policy.json)
- CP 공통 정책 원장: [common-policy-ledger.json](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json)
- ADR-JSON ADR-004 정형 원본: [ADR-004_레슨_3종_관리.json](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.json)

## 2. 강사 원본 가이드

- [API설계문서_작성법.html](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step2/API%EC%84%A4%EA%B3%84%EB%AC%B8%EC%84%9C_%EC%9E%91%EC%84%B1%EB%B2%95.html)
- [최종프로젝트_API서버_백그라운드워커_구조.html](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step2/%EC%B5%9C%EC%A2%85%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8_API%EC%84%9C%EB%B2%84_%EB%B0%B1%EA%B7%B8%EB%9D%BC%EC%9A%B4%EB%93%9C%EC%9B%8C%EC%BB%A4_%EA%B5%AC%EC%A1%B0.html)

API 목록·상세 명세·공통 인증/오류·검증/권한·Tool 정의/호출 흐름·타임아웃/재시도/중복 방지. 워커/큐 구조는 선택지이며 채택 확정 아님.

## 3. 병행 모듈 연계

- [TASK-072.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/tasks/TASK-072.json) — R03 Reference 변경 감지/후보
- [TASK-073.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/tasks/TASK-073.json) — R04 레슨 추출/변환
- [TASK-074.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/tasks/TASK-074.json) — R05 대행 실행/결과/예외

## 4. 조건부 근거

- J03 동작 원장: [w05-service-action-ledger.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-service-action-ledger.json) — 유지된 의미/불변조건만 대조
- J04 흐름 원장: [w05-flow-dependencies.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json) — 유지된 의미/불변조건만 대조
- J05 상태 전이: [w05-state-transition-ledger.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-state-transition-ledger.json) — 유지된 의미/불변조건만 대조
- J06 사용자 스토리: [w05-user-stories.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json) — 유지된 의미/불변조건만 대조
- J07 AM01~08 의미 보완: [w05-semantic-amendments.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-semantic-amendments.json) — 유지된 의미/불변조건만 대조
- J08 INT01~05 통합 보완: [w05-integration-refinements.json](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-integration-refinements.json) — 유지된 의미/불변조건만 대조
- J09 OV01~06 현행 적용 뷰: [w05-w06-policy-overlay.json](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-policy-overlay.json) — 유지된 의미/불변조건만 대조
- IF 의존 관계/IF 원장: [common-design-dependency-review.json](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-dependency-review.json) — 유지된 의미/불변조건만 대조
- WIRE 기존 채택 공통 계약 H6/H8: [common-integration-v1.json](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json) — 유지된 의미/불변조건만 대조

이전 API/IO/구현·제출본과 조사 원본은 기본 입력 제외. 필요한 근거만 선택 조회.

## 5. 적용 우선순위 및 미확정 경계

현행 Phase/R01 결정, DB V10 및 12/16 연결 기준 우선. 기획 V1.2와 유지된 공통 정책 적용. 강사 가이드는 방법론이며 예시 기술 강제 아님.

- 각 레슨 본 SQL NULL 허용, 활성 행 최소 한 본; JSON null 금지. 외부 인증 및 세션은 사용자 로컬에서 관리하며 서버로 인증정보를 전송하지 않는다. 서비스는 인증 이용 가능 여부 확인 및 필요 시 사용자 요청만 수행하고 자체 실행 자원만 정리한다. settings 없음.
- 명시 승인, 정확 대상, 불명 효과 재쓰기 차단, 자동 재시도 없음, 범용 멱등키 의무 없음. 가이드 중복 방지 예시와 구분.
- 프로토콜, 오류 분류/전달/대응, 동기/비동기, 모듈 계약은 후속 설계에서 정의. 큐/멀티에이전트 강제 없음.
- Operations 상세는 API 이후. AI 모듈 계약 병행 합의. Reference 데이터 완성 및 외부 실행 승인 별도. 멘토 피드백 수신 후 반영 여부 기록.

## 6. 확인 범위

TASK 지정 입력 11개 조회 확인, 공통 기준 catalog 확인. 조건부 원본 및 모듈별 세부 내용 전수 대조는 아직 수행하지 않음. 실제 외부 쓰기·배포 없음.


## 7. 논리 구조 기반 설계 입력 확정 방향

- [기존 논리 컴포넌트 원본](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)의 components 및 component_integration만 상위 구조 참고로 사용. 이전 routes/transactions/wire 및 9개 관계는 채택하지 않는다.
- 현행 기획·공통 정책·12/16 연결 기준·DB V10·강사 원본을 우선 적용한다. 업무 흐름 원본은 누락 대조용이며 이전 동작 후보를 그대로 API로 전환하지 않는다.
- H6/H8 등 명시 유지된 보안 불변조건, CP-02/03/04/06/07 및 J11 오류 정책을 적용한다. 기존 상세 계약은 선택 근거만 사용한다.
- 다음 작업: [논리 모듈 및 연결 검토](LOGICAL-MODULES.md). 모듈 책임 및 정상/예외 분기를 도출하고 API/프로토콜/오류 계약으로 연결한다. R03~05 상세는 병행 합의. Operations 상세는 이후 확정.

## 설계 진행 기준 (R01 승인 2026-12-17)
[DESIGN-PROCESS-BASELINE.md](DESIGN-PROCESS-BASELINE.md)를 TASK-071의 단계별 결정 및 검증 기준으로 적용한다. 기존 초안은 검증 대상이며 상위 결정부터 재검증한다.
