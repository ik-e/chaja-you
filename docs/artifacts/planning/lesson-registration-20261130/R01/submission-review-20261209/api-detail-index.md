# API 상세 명세 — 읽는 순서와 공통 규칙

기준: 기존 상세 설계 d8108148, 목표 설계 d74ad0d5, 구현 소스 05592441. 실제 코드 경로·기존 wire 계약·목표 후보는 각각 다르다. API 원고의 경로 표만으로 정확한 JSON을 알 수 없었던 공백을 보완한다.

## 1. 문서 구성

- [works (6경로)](./api-detail-v1-works.md)
- [account-lesson (12경로)](./api-detail-v1-account-lesson.md)
- [materials-catalog (11경로)](./api-detail-v1-materials-catalog.md)
- [results-retirement (11경로)](./api-detail-v1-results-retirement.md)
- [신규 v2 상세 후보](./api-detail-v2-candidates.md) — 6 입출력 후보, 3 입력 후보, 21 상세 미정(기존 유지/보류는 v1 명세 참조).
- [v1 공용 중첩 타입 JSON Schema](./api-detail-v1-shared-types.json) — 208개, 원본의 도달 가능한 정의 복사.
- [v2 공용 중첩 타입 JSON Schema](./api-detail-v2-shared-types.json) — 55개, 원본의 도달 가능한 정의 복사.
- [정확 구조/예시 검사 및 미확정 목록](./api-detail-qa-20261209.json).

각 상세 명세의 필드 표·루트 JSON Schema와 공용 중첩 타입이 함께 정확한 계약을 나타낸다. 원본을 수정하지 않았다. 예시를 임의로 실제 시험 성공으로 취급하지 않는다. 예시 생성은 지원하는 JSON Schema 제약의 로컬 구조 검사이며 표준 Draft 2020-12 검증기 및 HTTP 실증과 별개. 자동 예시 미생성 타입은 검사 기록에 명시한다.

## 2. 실제 구현의 공통 HTTP 규칙(소스 확인)

| 항목 | 실제 후보 | 목표 공개 계약 |
| --- | --- | --- |
| 인증 | 개발 모의 X-Mock-Owner는 loopback만; 운영 owner_resolver 경계 | Google 서비스 인증 세부 헤더·callback·CSRF 미확정 |
| 형식 | Content-Type: application/json; 자료 수신은 일부 multipart | JSON 및 자료 별도 계약 |
| 한도 | 서버 기본 max_body_bytes=16 MiB; Origin 허용 목록 | 운영 한도 및 timeout 별도 확정 |
| 자동 API 문서 | 현행 FastAPI docs_url/redoc_url/openapi_url=None | 운영 /docs/OpenAPI 제공 여부 미정 |
| HTTP 오류 | code/message, 선택 issues/current_revision. Cache-Control: no-store | 의미 Error와 공개 envelope 매핑 미확정 |
| 실행 | 동기 응답과 명령 조회·수락 분리, 효과는 별도 관측 | 정확 승인·수행권·불명 시 자동 재실행 금지 |

실제 코드의 HTTP 상태표: 400 INVALID_REQUEST; 401 UNAUTHENTICATED; 403 PERMISSION_DENIED; 404 NOT_FOUND; 409 STALE_REVISION/APPROVAL_INVALID/IDEMPOTENCY_CONFLICT/INVALID_PHASE/ACCOUNT_MISMATCH/CONNECTION_MISMATCH/TARGET_AMBIGUOUS/DUPLICATE_RISK/PROFILE_CHANGED; 422 VALIDATION_FAILED/FACT_CONFLICT/AUTH_REQUIRED/UNSUPPORTED_TARGET; 503 MODEL_UNAVAILABLE/RUNTIME_ERROR. 미처리/응답 구조 오류의 500 경계도 존재한다. EFFECT_UNKNOWN/EVIDENCE_INSUFFICIENT는 결과 전용. 이는 현행 코드의 공통 매핑이며 모든 경로에서 모든 오류가 발생한다고 뜻하지 않는다. 신규 후보에서 403/409 등 최종 선택은 아직 미정.

```json
{"code":"INVALID_REQUEST","message":"요청 형식을 확인해 주세요."}
```

## 3. HTTP 경로 등록 소스 대조

등록 함수/조건에 따라 실제 앱에 포함되는 경로가 달라진다. 아래는 두 HTTP 파일의 decorator 관찰이며 전체 운영 노출이나 실행 테스트가 아니다. 별도 viewer 및 레거시 lessons.py는 구성에 따라 사용하므로 이번 목록에서 제외했다.

| 메서드·경로 | 기존 계약 ID | 소스 |
| --- | --- | --- |
| `GET /v1/lessons` | A07 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/lessons/{lesson_id}` | A09 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/lessons/{lesson_id}/draft` | A10 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `PUT /v1/lessons/{lesson_id}/draft` | A11 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/lessons/{lesson_id}/latest` | A12 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `DELETE /v1/lessons/{lesson_id}/draft` | A13 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/commands/{kind}` | A15 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/access-contexts/authentication` | W03 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v2/access-contexts/{access_id}/retentions` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v2/access-contexts/{access_id}/retentions` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `DELETE /v2/access-contexts/{access_id}/retentions` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/lessons/{lesson_id}/work-summary` | A17 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/lessons/{lesson_id}/applied` | A18 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/works/{work_id}/history` | A25 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/lessons/{lesson_id}/deletion-impact` | A26 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/lessons/{lesson_id}/retirement` | A27 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/access-contexts/{access_id}/revocations` | A30 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/platforms` | A16 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/works` | W01 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `PATCH /v1/works/{work_id}` | W02 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/works/{work_id}/acceptance` | W04 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/works/{work_id}` | W05 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `GET /v1/works` | W06 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py) |
| `POST /v1/sources` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `GET /v1/sources` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `GET /v1/sources/{id}` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `POST /v1/registrations` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `PATCH /v1/registrations/{id}` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `POST /v1/registrations/{id}/authentication` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `POST /v1/registrations/{id}/start` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `GET /v1/registrations/{id}` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |
| `GET /v1/registrations` | 별도/후속 | [코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) |

소스: [HTTP 경계](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/api.py) · [실제 오류](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/errors.py) · [목표 API 전환](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json).

## 4. 잔여 공개 계약

실제 v1 구현과 기존 RB03 상세 계약 차이(예: discard의 impact_ref 및 신규 보존 경로)를 별도 호환 시험으로 확인한다. 21 신규 상세 미정, 3 신규 응답 미정과 공통 인증·오류·timeout은 숨기지 않는다. 별첨의 의미 요청 JSON과 원본 내부 타입이 공개 HTTP의 승인된 wire와 동일하다고 간주하지 않는다. 정확 공개 계약의 승인·연결·수용 시험 전 제품 완료 또는 가이드 전체 충족을 선언하지 않는다.

## 5. 예시 보완 및 DB 연결

기존 미생성 6종 예시를 수동 구성했고, 이전 예시를 포함한 105개 서로 다른 타입(기존 92, 신규 13)의 구조 및 원본 루트 스키마를 재검사했다. [예시 JSON](./api-detail-examples.json) · [검증 기록](./api-detail-qa-20261209.json) · [표준 Draft 2020-12 재현 스크립트](./verify-api-detail-examples.py) (이 환경에서 표준 검증기는 미실행). [DB 필드별 명세](./db-storage-mapping.md)는 원본 DDL·내부 타입·writer 경계를 설명한다. 공개 DTO의 실제 저장·응답 매핑은 미확정이며 이전 추론 매핑은 공식 명세에서 제외했다. 공개 미확정 21+3 경로 및 HTTP 수용은 남아 있다.

## 6. 기존 내부 인터페이스 상세 계약

[12/3 공식 API 제출본](https://github.com/ik-e/chaja-you/blob/78606dca8e7798318b9d1b0346b2c42962d7cc9d/docs/step2/submission-rb03/API_설계_문서.md) 및 [RB-03 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)의 기존 I1–I5를 보존한다. 아래는 이전 내부 인터페이스이며 신규 공개 HTTP나 목표 내부 타입의 확정 계약이 아니다.

| Port | 기존 입력 원문 | 기존 출력 원문 |
| --- | --- | --- |
| I1 | platform_id + goal_key + operation | immutable ProfileIdentity and applicable exact manifest/rule references; support/allowance separate |
| I2 | Exact owned confirmed LATEST + LatestBasis when information needed; exact selected goal, target scope and verified I1 rule/conditions; current work-only typed answers, exact current preparation token and qualified alternative selection, relevant material refs/rights and proof. U04/U09 scope precedence and PATCH guard, optional A35 only for genuine freeform need; no fake copy for information-free goals. | One canonical resolved InputFields and compact per-field origin/proof (no duplicate raw value), verified applicable field requirements, ReviewView and scoped PreparationIssue including information/eligibility gate, relevant impact and material representation derived from pinned rule. Exact source/prep basis and affected change semantics shared by W01/W02/W05/W04; no provider effect/approval.; U10 exact expected comparison and review digests, independent current qualified comparison basis, optional verified official preview proof only; no live approval for accepted/blocked scope. |
| I3 | AuthRequest from W03 | AuthResponse: exact command receipt or STATUS current AuthView; optional fresh transient ViewerGrant only valid new OPEN/REFRESH HUMAN; independent qualified identity/session/permission and cleanup. No legacy H6 wire change. |
| I4 | frozen selection/work/goal and accepted_inputs, exact effect/QuerySpec and scoped permission/permit; A22 discovery separate support read; pinned exclusive performer, direct fence before handoff; actual viewer/direct route HOLD; U06 exact current OWN/access scope, generation, expiry, per-goal target/effect permission, exclusive control and runtime fence; auth-only never management authority; U07 explicit DISCOVERY list/detail locator or scoped candidate, independently allowed path and exact read scope, no write; U10 optional internal OFFICIAL_PREVIEW support read from explicit current preparation/repreparation (DISCOVERY purpose) only after verified zero-mutation path and exact token/scope/rights; not accepted effect/read or target discovery; actual HOLD. H-001 exact accepted frozen basis safety, no LATEST rebase.; U11 exact verified provider call/controlled handoff nonempty unique same-performer frozen effect bundle with all dependencies/claims or independent exact READ; durable consume-before-send, current access/gen/lease/fence/digest, no bearer | qualified scoped observation/effect evidence and errors; no lifecycle writer; exact correlated dispatch/actual-attempt evidence, response/error/uncertainty, qualified effect/observation candidates; no result/claim-release writer EX-01: return independently qualified actual query attempt and query outcome; no RETURNED without ATTEMPTED, no NOT_REACHED without positive nonreach proof. Guide/response/timeout is not completion. |
| I5 | exact accepted frozen scope + trusted evidence refs and comparison rule; U12 exact original work/goal/effect or read query, frozen completion predicates, independent query/observation/qualification/causal and order proof, prior judgment and exact binding scope. | proposed goal/effect/query judgment and exact APPLIED patch; only AC03/AC07 commits; U12 separate per-effect assessment, attempt/query/fact, proposed terminal goal/UNKNOWN-only rejudgment, exact APPLIED field+anchor/retirement and separately proven claim-release candidate; comparison last/current distinct; no writer/replay. EX-01: reject contradictory query attempt/outcome/result pairs; exact causal and requested fact coverage still required. |

| Port | 주 호출 및 권위(이전) | 실패·불명 후 처리(이전) |
| --- | --- | --- |
| I1 | CO/KNOW, 고정 platform/goal/rule | 정확 profile/규칙 부재·불일치면 영향 목표 HOLD, 지원/권한 추정 금지 |
| I2 | CO → PREP, 검증된 원본/범위/규칙 | 누락/충돌 issue 및 준비 차단; 모델 후보 자체가 승인/저장 아님 |
| I3 | CO → 인증 Runtime, 사용자 직접 인증 | 만료/실패/정확 계정·scope 불일치 시 실행 제한 및 실제 정리; grant는 메모리만 |
| I4 | 수락된 CO → EXEC, 정확 scope/permit/fence | 미도달 증거와 응답 불명을 구분, 외부 효과 자동 재실행 금지; 관측 후보 반환 |
| I5 | CO → RESULT, 고정 수락 범위·검증 근거 | 증거·인과·범위 불일치면 확정 금지, 불명과 확인된 기존값 보호; writer는 CO/STORE |

목표 설계의 정확한 guard와 종료 타입은 [요청별 수용 조건](./requirements-acceptance-detail.md) 2절을 따른다. RB-03의 구체 필드·일반 멱등키·9개 물리 테이블을 신규 계약에 자동 승계하지 않는다.
