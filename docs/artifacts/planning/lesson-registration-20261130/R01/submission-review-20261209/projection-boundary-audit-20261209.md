# 제출 문서 프로젝션 경계 검증 (2026-12-09)

검토 기준 `9e499cd16278f46f07b5d68c5e59851309f873a9` · 판정 **PROJECTION_REMEDIATION_REQUIRED**. 이 기록은 사용자 지시 및 [기존 프로젝션 계약](https://github.com/ik-e/chaja-you/blob/5040fb435d39d23590bfb9dc4cc364db52100383/docs/deliverables/PROJECTION-CONTRACT.md)에 따라 정본과 제출 원고 사이의 경계를 확인한 감사 기록이다. 제품·설계·계획 정본 및 제출 본문은 수정하지 않는다.

## 기준 고정
- [main 운영/의도/TASK](https://github.com/ik-e/chaja-you/blob/5040fb435d39d23590bfb9dc4cc364db52100383/docs/artifacts/state/current.json) 5040fb435d39d23590bfb9dc4cc364db52100383
- [신규 목표 설계 후보](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) d74ad0d5958a45fcd6ac458e50f034d6aae2f956 (팀 공통 채택·런타임 완료와 별개)
- [기존 상세 설계](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) d81081486b7f14b277c367d5b1fdac882022b247
- [실제 구현 및 검증 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) 0559244182bbb925eec13bafcbe123578bb90bb2 (시험 자체의 candidate를 구별)

## 직접 대조 결과

| 항목 | 일치 / 전체 | 범위 |
| --- | ---: | --- |
| F action 문장 | 29/29 | V1.2 core_features |
| 기존 API ID/method/path | 40/40 | contract-v03 |
| 목표 경로 | 40/40 | transition 후보/composites; wire 확정 아님 |
| 공용 schema v1/v2 | 208/208, 55/55 | 원본 정의 객체 |
| 상세 명세 root schema/예시 표시 | 각각 148/148 | 원본 root 및 합성 예시 파일; standard validator/HTTP 미실행 |
| Content/보완/관측 | 19/19, 46/46, 37/37 | 정확 필드 스키마 |
| 요청/writer 표 | 39/39, 22/22 | io-binding/writer dispatch |
| WBS 계획 표 | 55/55 | 검토용 가안 JSON과만 일치. 정본 TASK 참조 0/55; 미승인 |

일치 검사는 타입 및 표시 구조/이름을 비교한 것이며 모든 서술의 의미·권한/실행 규칙, 가이드 전체 충족, 실제 제품 시험 통과를 입증하지 않는다.

## 발견 사항 및 처리

### P01 · WBS — FAIL_PROJECTION

55개 예정 작업은 제출 검토 브랜치 자체의 가안. 개별 TASK/정본 계획 참조 0/55, approval=false. S11 신규 이관 2인일 R01(12/19–20), T05A 0.5인일 R04(12/31), 일별 공수 재배분은 별도 계획 결정이지 정본 추출이 아니다.

**처리:** 공식 작업/일정으로 표현하지 않는다. 가안 및 R03/R05 의견은 내부 검토 기록으로 보존하고 기존 계획 담당과 정본에서 결정. 확정 TASK/기간/상태/마감만 투영, 실제 기간 미정은 미정.

[대조 근거](https://github.com/ik-e/chaja-you/blob/9e499cd16278f46f07b5d68c5e59851309f873a9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json)

### P02 · WBS·공통 상태 — FAIL_FRESHNESS

main STATE-001/PHASE-20261209-01은 현재 TASK-067/068/069/070 활성, TASK-066 완료, 이전 재설계 범위 비활성 보존. 실제 TASK의 due=null. WBS 본문에 067–070 참조 없음. 이전 WBS v0.8도 draft_unconfirmed.

**처리:** 현재 Phase와 실제 TASK/선행관계/status/미확정 due 투영. 55개 가안으로 승인/진행 상태 대체 금지; 공식/내부 마감은 검증된 원본 참조.

[대조 근거](https://github.com/ik-e/chaja-you/blob/5040fb435d39d23590bfb9dc4cc364db52100383/docs/human/phase-intents/PHASE-20261209-01.md)

### P03 · API 상세 — PASS_EXTRACTED_WITH_LIMITS

v1 40/40 경로 ID·method·path, 목표 표 40/40 경로(transition 및 composites), 공용 타입 v1 208/208·v2 55/55, 루트 스키마 표시 133+15/148 정확 일치. 105개 예시 JSON은 각 표시 사례 148회와 일치. 예시는 설명용 합성, 구조 검사 기록뿐이고 실제 성공/계약 정본 아님. 표준 검증기 미실행.

**처리:** 정확 원본 표현은 유지. v1 기존 설계와 현행 실제 HTTP, 신규 목표 미채택 후보를 독자에게 선명하게 분리. 미정 21+3 wire 채우기 금지; per-route guard/오류/timeout, 표준 검증 및 HTTP 실증은 미완료.

[대조 근거](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)

### P04 · DB 매핑 — PARTIAL_INFERENCE_NOT_CANONICAL

Content 19/19, 보완 입력 46/46, AppliedFact 37/37 정확 schema 일치; 물리 28개, 의미 요청 39 및 writer 22 행 원본 일치. 그러나 신규 20개 공개 필드 묶음의 매핑은 작성 시 해석. 예: SaveWireInput.upload_refs에서 실제 materials로 변환, PublicSaveResponse.changed의 특정 END projection, PublicAcceptanceResponse.decision_record_id의 정확 사건 선택은 공개 경계 구현/정본 연결 미완료. 물리 컬럼 설명과 논리 매핑의 존재만으로 전체 공개 API 저장 계약 확정 아님.

**처리:** 원본에 명시된 데이터 경로/제약만 확정 표현; 파생·제안/미확정 연결은 따로 표시하거나 원고에서 제외. Q29의 보완 입력을 자동 정본 저장하지 않음. 새로운 매핑 채택은 정본 설계 작업에서만.

[대조 근거](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json)

### P05 · DB 권한/SQL — PARTIAL_PLUS_PROPOSED_TEST

DDL의 operations SELECT/INSERT, UPDATE/DELETE/TRUNCATE 금지와 서버 소유권, 인증 격리 원칙은 근거 있음. 세분화한 논리 CRUD 권한표는 정책 해석이며 실제 role/grants/RLS 없음. db28-explain-proposed.sql은 이 제출 브랜치에서 새로 제안한 미실행 시험으로 성능 증거/정본 쿼리 계약이 아님.

**처리:** 기존 정책만 명확히 투영. 세부 role/SQL/대표 쿼리 선정 및 성능 검증은 작업 기록으로 분리하고 미확정 상태 유지. 로컬 mock TTL을 운영값으로 채택 금지.

[대조 근거](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db28-candidate-v02.sql)

### P06 · 기획서 — PARTIAL_PROJECTION

F01–29 action 원문 29/29 일치. 20–30분은 V1.2의 희망 목표이며 채택된 서비스 평가 V0.3의 6개 수치 목표는 모두 value=null/UNSET_NEEDS_BASELINE_AND_APPROVAL. 29개 새 수용 기준 문장에는 개별 정본 참조/동일성 검증 부족. 가이드 채우기 위한 신규 수치·기능 우선순위·합격조건 생성 금지.

**처리:** 기존 Must/기능/서비스 평가 ID와 원본 합격조건 매핑; 명확한 미측정/미정 및 R02 희망값의 지위. 해당 문장이 기존 기준을 요약하는 경우에만 유지.

[대조 근거](https://github.com/ik-e/chaja-you/blob/5040fb435d39d23590bfb9dc4cc364db52100383/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json)

### P07 · 단일 에이전트 — PARTIAL_NONCANONICAL_FLOW

정본 Q28/Q29와 SS02/SS03, PREPARE writer의 독립 종료·정확 타입은 근거 있음. 실제 provider.py는 extractor.extract 호출; 어댑터 max_output_tokens=1200/store=false 확인. 제출 7노드/11전이는 설명용 구성, 정본/실제 StateGraph로 확인되지 않음. select_input의 조건부 AI 호출, 혼합값 병합, 목표별 최대 1회 및 State/trace는 원문에서 확정·구현된 계약으로 입증되지 않음. 문서는 일부 목표임을 명시함.

**처리:** 실제 함수 및 기존 업무 계약에서 직접 도출하는 설명도만 유지하고 미정 조건/별도 State 설계 제거. 설명용 이름과 실제 상태/전이 구분. 교육 요구 미충족은 그대로.

[대조 근거](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/provider.py)

### P08 · 자기 성찰 — PASS_SCOPE_WITH_OPEN_EVIDENCE

합성 시험 6개 메서드와 A/B 1쌍(양쪽 ready 0/1), 61/61 집계의 의미 구별, 실모델 0 및 원시 trace 없음 표시. 기록은 기존 pinned CI/코드 대조이지 이번 독립 실행 아님. E01–E05b는 기존 assertions 설명으로만 사용; 시험 전 정본 합격선으로 격상 금지.

**처리:** 실제 시험 근거를 그대로 유지. 추가 평가/시험 계획은 실제 작업 계획에서 정하고 제출 결과서에 시험하지 않은 수치 금지.

[대조 근거](https://github.com/ik-e/chaja-you/blob/9e499cd16278f46f07b5d68c5e59851309f873a9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/06-self-reflection-evidence.json)

### P09 · 협업 — FAIL_PROJECTION_IF_TREATED_AS_DESIGN

AI2 평가 역할·의견 schema(goal_index,candidate_index,verdict,quote,reason), 1회 비교·MA 시험은 제출 원고의 비채택 제안임을 원고/AD03이 명시. 기존 정본의 실제 역할/계약이 아님.

**처리:** 제안 전문과 새 계약은 내부 대안 검토로 분리. 공식 협업 설계에는 실제 채택 구조·미채택 기술 사유·교육 미충족만. 신규 채택은 정본에서 별도.

[대조 근거](https://github.com/ik-e/chaja-you/blob/9e499cd16278f46f07b5d68c5e59851309f873a9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/07-collaboration.md)

### P10 · 보안·Auto-Healing — PARTIAL_FRESHNESS_AND_TEST_SCOPE

기존 권한/효과 보호는 정본 원칙. SEC/AH 식별자와 미실행 시험 조건은 작성 시 평가 정리/계획으로, 실제 시험 결과로 쓰지 않음. SEC-05/AH 보존 관련 문구는 후속 로컬 DPAPI/복원/철회 증거보다 오래됨; 정확 동시 철회/만료 범위와 별도 증거 구별 필요.

**처리:** 최신 고정 시험 기록만 반영; 실행하지 않은 케이스는 미실행. 안전 차단을 자동 복구 성공으로 계산 금지; 시험 제안은 실제 시험 계획에서 확정.

[대조 근거](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json)

### P11 · 중간 발표 내용안 — STALE_SEPARATE_WORK

13 원고의 근거는 이전 1db8af53/153db7c1 기준. 최신 실제 PT/시연 리허설이 아님. 현재 시연 Phase/후속 observer 구현과 구분 필요.

**처리:** 별도 발표 작업의 최신 원본에서 다시 투영; 새 발표 내용/시연 범위 임의 확정 금지.

[대조 근거](https://github.com/ik-e/chaja-you/blob/9e499cd16278f46f07b5d68c5e59851309f873a9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/13-midterm-content.md)

### P12 · 검토 원장/공유 — FAIL_FRESHNESS

review-manifest 기본 pin(main 0e3439b, design 1db8af53, product 153db7c1), R3–R6 미완료 문구 및 작성기준 일부가 이후 기록을 반영하지 않음. PG374는 d609c006 정확 후보 시험; 현재 제품 05592441 전체 재시험/공식 수용이 아니다. Drive PDF는 이전 da4fcecf 기준.

**처리:** 최신 정본과 시험 대상별 고정 참조를 구별해 원장 갱신, 오래된 기록은 당시 기준 표시. PDF는 최신 원고 검수 전 사용 금지. 공식 제출 상태 유지.

[대조 근거](https://github.com/ik-e/chaja-you/blob/9e499cd16278f46f07b5d68c5e59851309f873a9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/review-manifest.json)

## 처리 원칙
1. 정본에 이미 있는 사실은 그대로 표현하고 원본 ID/commit/경로 연결. 단순 편집·그림·합성 구조 예시는 실제 계약이나 실행 증거와 분리.
2. 정본의 빈 부분을 가이드 때문에 설계/합격선/담당/공수/시험 결과로 생성하지 않음. 미확정 상태 및 필요 원본을 표시.
3. 기존 팀원 의견 및 가안은 내부 기록으로 보존. 정책/설계/계획 채택이 필요한 경우 별도 정본 작업에서 판단하고 이후 제출용 원고를 재생성.
4. 다음 제출 원고 변경 전 현재 Phase/TASK 및 실제 시험 대상 ref를 고정. G0–G3 가이드/프로젝션 검증, G4 실제 렌더링·공유, G5 R01 판단은 별도.

이번 감사의 범위는 현재 중간 6종/후속 3종/발표 내용안 및 최근 API/DB/WBS 별첨의 대표 의미 주장과 구조 대조이다. 모든 문장에 대한 정본 ID 추적, 전체 실제 API 계약·표준 스키마 시험, 실제 DB/모델/브라우저 실행, 최신 강사 안내·Drive/대시보드·렌더링은 별도 미검증. 본문·정본·제품 코드·공식 제출 변경 없음.
