# TASK-071 API 설계 참고 정보

2026-12-16 · R01 작업 기준. 기존 TASK/WORK-CONTEXT를 대체하지 않는다. API 범위: 외부 REST, 내부 모듈/Tool 계약, 프로토콜, 오류 전달·대응, 비동기, 기록 계약.

## 채택 설계 (2026-12-20)

- [OpenAPI 17.3.0](openapi-v17.json) — 사용자 API 정본 (17개).
- [상세 계약](SERVICE-API-DETAILED-CONTRACT-20261220.md), [시퀀스](SERVICE-API-SEQUENCES-20261220.md), [공통 외부 업무 계약](EXTERNAL-WORK-COMMON-CONTRACT-20261220.md).
- [런타임 V03](IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json) — 서버 원격 브라우저 채택; 이전 런타임은 이력.
- [원격 브라우저 통신](REMOTE-BROWSER-TRANSPORT-V01.md) — 로컬 실행기 통신 계약 대체.
- DB V11은 작업 대조 기준이며 동결 및 실제 구현 검증과 구분한다.

## 1. 현행 필수 입력

아래 V10 freeze/DDL은 관측된 CURRENT/Phase의 전역 포인터를 확인하는 근거다. TASK-071 API 통합의 작업 대조 기준은 R01의 2026-12-18 지시에 따라 [DB V11 candidate pin](../../../../artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-design-integration-plan-20261218.json)으로 따로 고정한다. V11은 아직 동결되지 않았으므로 전역 V10 포인터와 구분해 읽는다.

- [WORK-CONTEXT.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/design/lesson-registration/WORK-CONTEXT.json)
- [proposal-v1.2.json](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) — 목적·요구사항
- [common-design-baseline.json](https://github.com/ik-e/chaja-you/blob/f81071636b6286626008cae1ea73b17fbfd559d8/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json) — 채택 공통 정책 및 우선순위
- [HRESP-20261216-01_api-ai-design-assignment.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/human/responses/HRESP-20261216-01_api-ai-design-assignment.md)
- [PHASE-20261216-01.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/human/phase-intents/PHASE-20261216-01.md)
- [DESIGN-BASELINE-20261216.md](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/DESIGN-BASELINE-20261216.md)
- [freeze-20261216.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/freeze-20261216.json) — CURRENT/Phase 전역 포인터 확인용 V10 freeze
- [design.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/design.json)
- [json-values.schema.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/json-values.schema.json)
- [schema.sql](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/schema.sql)
- [reference.v06.3.schema.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review/reference.v06.3.schema.json)
- [conversion-rules.json](https://github.com/ik-e/chaja-you/blob/r01/design-20261216/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/conversion-rules.json)

### TASK-071 DB V11 작업 대조 기준

- 기준 브랜치/커밋: [`r01/db-reference-minimal-20261216` @ `6837c4e`](https://github.com/ik-e/chaja-you/tree/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11)
- [V11 schema.sql](https://github.com/ik-e/chaja-you/blob/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11/schema.sql)
- [V11 json-values.schema.json](https://github.com/ik-e/chaja-you/blob/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11/json-values.schema.json)
- [V11 integrity-rules-20261217.md](https://github.com/ik-e/chaja-you/blob/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11/integrity-rules-20261217.md)
- [V11 verification-20261217.json](https://github.com/ik-e/chaja-you/blob/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11/verification-20261217.json) — 상태 `FAIL_NOT_FROZEN`; 미결 검증을 보존한다.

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

TASK-071의 통합 설계 작업 기준은 [2026-12-18 고정 기준 묶음 및 완료·통합 계획](../../../../artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-design-integration-plan-20261218.json)이다. R01의 지시에 따라 DB V11을 이번 API 통합의 작업 기준으로 대조한다. 단, V11은 현재 후보/미동결이며 저장소 전역 CURRENT와 활성 Phase는 V10 freeze를 가리키므로, 이 작업 지시는 전역 기준 변경이나 V11 동결 선언이 아니다. V10과 V11 차이는 숨기지 않고 V11 검증·기준 포인터가 정리될 때까지 미결로 추적한다. 기획 V1.2와 유지된 공통 정책은 계속 적용하며, 강사 가이드는 방법론으로 사용한다.

### TASK-071 고정 입력 묶음

| 영역 | 고정 ref | 적용 상태 |
|---|---|---|
| API/R01 | [`6d5534b`](https://github.com/ik-e/chaja-you/commit/6d5534b59fbcfb378b68b496d9e7d953aa686fb5) (`r01/design-20261216`) + 현재 로컬 변경 | OpenAPI V16 (0.16.0); 이 응답 동기화분은 미커밋·미병합 |
| DB V11 | [`6837c4e`](https://github.com/ik-e/chaja-you/commit/6837c4ed0e2a6f453fca6e2ffd589b832f7a4928) (`r01/db-reference-minimal-20261216`) | R01 지시로 API 작업 대조 기준에 사용. candidate / not frozen |
| R03 | [`f85ecbe`](https://github.com/ik-e/chaja-you/commit/f85ecbecf1500f880351fc36bf1a39f4ac66afe4) (`r03/task-072-final-closeout-20261218`) | 논리 closeout 및 R04/R05 교차검토 기록. 물리 API/wire와 V11 공식 포인터 확인은 미결 |
| R04 | [`b9f153b`](https://github.com/ik-e/chaja-you/commit/b9f153b5) (`main`) | TASK-073 v0.8 최신 설계. 설계 완료 보고; R05 TASK-074 v1.0 논리 인계는 R04 v0.8과 정합; 물리 API wire는 R01 통합 범위 |
| R05 | [`e6cd232`](https://github.com/ik-e/chaja-you/commit/e6cd232b) (`r05/design-20261216`) | 최신 설계 handoff; 물리 API wire 미확정 |

각 ref의 정확 경로·상태·미결 항목과 교체 조건은 JSON 계획 정본에 둔다. 참조 커밋 고정은 팀 설계 내부 승인이나 main 병합을 뜻하지 않는다.

- 각 레슨 본 SQL NULL 허용, 활성 행 최소 한 본; JSON null 금지. 외부 인증 및 세션은 사용자 로컬에서 관리하며 서버로 인증정보를 전송하지 않는다. 서비스는 인증 이용 가능 여부 확인 및 필요 시 사용자 요청만 수행하고 자체 실행 자원만 정리한다. settings 없음.
- 명시 승인, 정확 대상, 불명 효과 재쓰기 차단, 외부 쓰기 자동 재시도 없음. TASK-071은 Q16의 인증 폐기 후 결과 회수를 위해 작업 범위에 한정한 `Idempotency-Key`를 사용하며 Q13 `command_ref`와 추적용 `X-Request-ID`를 구분한다.
- TASK-071에서 REST/JSON, Q16 전용 결과 회수 키, 동기/비동기 경계, R03/R04/R05 wire projection을 R01 API 계약으로 정했다. 큐/멀티에이전트 강제 없음.
- Operations V03와 AI 모듈 입력을 API wire에 연결했다. 내구성·복구·timeout·실제 플랫폼 동작과 DB V11은 별도 구현 검증 범위다. 외부 실행 승인과 DB 전역 포인터 변경은 포함하지 않는다.

## 6. 확인 범위

2026-12-18 기준: 19개 HTTP 연산을 요청부터 모듈 handoff·결과 복원까지 재추적했다. Q03 반복 204와 Q10 동기 최종 결과 규칙을 OpenAPI·Operations·Communication 문서에 맞췄고, Q01/Q02 계정 식별자 및 Q10 공개 candidate 등 오래된 투영 설명도 정정했다. DB V11 후보의 DB 모양 schema 30개는 일치하지만 V11 검증은 FAIL_NOT_FROZEN이며 전역 기준은 V10이다. Q04 생성 응답 유실 뒤 요청별 재생성 상관자는 두지 않는다. L05 정책대로 Q05는 현재 상태만 보여 주고 모호하면 unknown으로 유지하며 자동 재실행하지 않는다. Q04 draft/latest는 OpenAPI x-L04-decision의 last-successful-save-wins 정책을 따른다. V16 런타임, transaction/recovery, R03/R04/R05 adapter는 별도 미검증이다. 상세 판정과 구현 검증 잔여는 [API 계약 필요충분성 검토](../../../../artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-contract-sufficiency-review-20261218.json)를 본다.

## 로컬 실행기 상세 계약 (2026-12-19)
- [명령·응답 JSON Schema](LOCAL-RUNNER-WIRE-V01.schema.json)
- [통신·권한·복구 계약](LOCAL-RUNNER-PROTOCOL-V01.md)
- [기존 통신 설계 연결](COMMUNICATION-PROTOCOLS-V03.md)
- 내부 어댑터 논리 설계 기준이며 OpenAPI V16 및 기존 업무 모듈 I/O를 대체하지 않는다. LR01~LR17 보완 및 부분 합성 검증 완료. 원본 표준 회귀 검증 36/36 PASS. 물리 연결 및 구현 실증 미완료. 실제 Reference 데이터 구축은 논리 설계의 선행 조건이 아니다. [논리 설계 완료 판정](LOCAL-RUNNER-CLOSEOUT-V01.md). 전역 동결 선언 없음.
