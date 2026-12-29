# 6개 플랫폼 초기 레퍼런스: R03 연계 검증 기준과 R05 공유안

- 작성일: 2026-12-22 / 작성: R03
- 배경: 팀장 지시(12/22). 탈잉을 제외한 6개 플랫폼(크몽, 숨고, 프람피, 뮬, 힙합플레이야, 힙합LE)의 실행용 초기 레퍼런스 데이터 작성·적재가 구현 범위에 포함됐다. R05는 데이터 구체화와 적재, R03은 내부 서비스·AI·예외 처리 계약과의 일치 확인을 맡는다.
- 근거 브랜치(읽기 전용 확인): `origin/r05/repositories-20261221`(12/22 11:36), `origin/r03/implementation-20261221`(12/22 12:29)
- 한계: R05가 6개 플랫폼 실행용 데이터를 별도로 만들었는지는 확인하지 못했다. 두 브랜치의 `product/lesson-registration-next/`에는 seed·fixture가 없다. 아래 내용은 코드와 스키마 대조 결과이며 실제 데이터 검증은 아직 하지 않았다.

## 1. 현재 상태 (12/18 인계서와 달라진 점)

| 항목 | 12/18 인계서 | 12/22 확인 |
|---|---|---|
| DB | V11 | V12. `platforms` 모델은 같다 |
| 구현 위치 | `product/lesson-registration/` | `product/lesson-registration-next/backend/` |
| 저장 방식 | 버전마다 1행, 수정 불가 | 같음. UPDATE·DELETE 트리거로 강제 |

공백: 6개 플랫폼의 seed 데이터와 적재 코드가 없다. R05 `ReadProfile`은 selector 데이터를 받는 구조이고 플랫폼 값은 비어 있다.

## 2. 계약 기준표

### A. DB (V12 `platforms`)
- `reference` 루트는 `{version, pages}`와 선택 `session_policy`만 허용한다. `version`은 1 이상의 정수, `pages`는 1개 이상이다.
- page는 `{page_url, items[], access?[]}`다. `page_url`은 `^https?://공백없음`이고 한 reference 안에서 중복될 수 없다.
- `(homepage_url, reference.version)`은 유일하다. `is_supported` 기본값은 false다.
- `session_policy`를 넣으면 7개 키가 모두 있어야 한다. 시간 3개와 문자열 2개는 null 가능, `automation_permission`은 allowed/denied/unknown이다.
- reference가 있는 행은 `homepage_url`과 `reference`를 UPDATE할 수 없고 DELETE도 막힌다. 잘못 넣으면 새 버전으로만 고칠 수 있다. `is_supported`는 UPDATE 트리거가 막지 않는다.

### B. 내용 (OpenAPI 17.5 `DB_Reference_*`)
- item: `{locator, requires?, actions?}`. locator는 `{fixed}` 또는 `{pattern}`이며 값은 `css= | xpath= | text= | label= | placeholder= | role= | dialog=`로 시작한다.
- action 5종: INPUT(`type`, `value_type`, `constraints` 필수), READ(`property` 필수), CLICK, HOVER, PRESS(`key` 필수). 공통 선택 필드는 `requires`, `to`, `tab`, `changes`, `effect`.
- `effect = {operation: CREATE|UPDATE|DELETE, target, scope?}`. R03의 `operation_scope`는 여기서 도출한다.
- expectation/target의 `property`는 text, value, checked, visible, enabled, exists, count, attribute 중 하나이고 attribute일 때만 `attribute` 필드를 둔다.
- `value_type` 12종: string, integer, number, boolean, file, object과 각 배열형.

### C. R03 `services/reference/change.py`
- 안전하지 않은 payload는 거절한다(`assert_safe_payload`).
- `canonical_digest`가 계산돼야 한다.
- 모든 `page_url`이 `is_safe_business_url`을 통과해야 한다.
- 이번 증분은 기존 page 집합 안의 변경만 지원한다. page 추가·삭제는 HOLD다.

### D. R05 `adapters/plan_gate.py`
- 예외 계획 step은 `page_url`, `locator`, `action`, `value_ref`, `key`로 환원돼야 한다.
- page 호스트는 https만 허용한다(DDL은 http도 허용).
- locator에 위험 단어(삭제, 탈퇴, 결제, cancel 등)가 있으면 대체 locator로 쓸 수 없다.
- INPUT 값은 `value_ref`로만 다루고 실제 값은 reference에 넣지 않는다.

## 3. 확인된 사실 (Q3 해소와 새 쟁점)

1. **R03 `save`는 첫 적재에 쓸 수 없다.** `compare`는 기준 행이 유효하고 `version`·digest가 일치해야 하며, `_current`는 현재 행이 없으면 None이다. 저장은 항상 기준 버전 +1이다. 그래서 reference가 없는 플랫폼에는 동작하지 않는다.
2. **R05 `insert_reference_version`은 첫 적재도 처리한다.** 이전 행이 없어도 INSERT되고, `anchor_id`는 쓰지 않으며 그룹은 `homepage_url`로 묶인다. 충돌이면 None을 돌려준다. `is_supported`는 같은 그룹의 최대 버전 행 값을 복사하고, 이전 행이 없으면 false다. 주석에 R03 12/18 결정으로 적혀 있다. 컬럼 `version`은 1로 고정이고 reference 버전은 JSON 안의 `version`이다.
3. **플랫폼 anchor.** `group_platforms`는 같은 `homepage_url` 그룹에서 reference가 NULL인 행도 포함한 가장 이른 행 id를 안정 id(`platform_id`)로 쓴다. reference가 처음 생겨도 anchor는 바뀌지 않는다. 이미 `lessons.applied`가 참조하는 `platform_id`가 있으면 기존 행을 먼저 확인해야 한다.
4. **실행 연계 쟁점.** `ReferenceService`의 기본 `SupportPolicy`는 `NoEvidenceSupport`라서 항상 `unverified`(`support_evidence_missing`)를 돌려준다. 서비스 docstring에는 "Reference → 목적별 지원 투영은 baseline에서 보류 중"이라고 되어 있다. 따라서 `is_supported`를 true로 바꿔도 이 경로로는 실행이 열리지 않는다. 이 투영 방식은 팀이 정하지 않았다. 추측하지 않고 미정으로 둔다.

### 3.1 후보 JSON 6개 형식 적합도 측정 (읽기 전용, 12/22)

- 대상: `docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review/*.candidate.json`(탈잉 제외 6개). 후보는 페이지 배열이며 `{version: 1, pages: <배열>}`로 감싸 OpenAPI 17.5 `DB_ReferencePages`로 검증했다. 스크립트는 세션 임시 폴더에 두었고 저장소에는 넣지 않았다.
- 결과: **6개 모두 스키마 오류 0건**, `page_url` 중복 0건, URL 형식 오류 0건, http 페이지 0건, 허용되지 않는 page 키 0건. 형식 변환 자체는 큰 장애가 아니다.
- 한계: 스키마 통과는 의미 정합성이나 실제 동작을 증명하지 않는다. SQL `valid_platform_reference`와 `change.py` 검사(안전 payload, 안전 URL)는 이번 측정에 포함하지 않았다.

| 플랫폼 | 후보 page / 조사 정의 page | 후보 INPUT / 조사 입력 필드 | 후보 액션 구성 | `effect` | 조건(`requires`) |
|---|---|---|---|---|---|
| 크몽 | 15 / 24 | 8 / 56 | CLICK 14, INPUT 8, READ 3, HOVER 1, PRESS 1 | UPDATE 1건 | 1건 |
| 숨고 | 6 / 22 | 9 / 20 | INPUT 9 | 없음 | 0 |
| 프람피 | 20 / 29 | 10 / 38 | INPUT 10, READ 1 | 없음 | 0 |
| 뮬 | 5 / 10 | 5 / 13 | INPUT 5 | 없음 | 0 |
| 힙합플레이야 | 4 / 13 | 13 / 15 | INPUT 13 | 없음 | 6건 |
| 힙합LE | 4 / 13 | 8 / 9 | INPUT 8 | 없음 | 0 |

해석(사실만): 후보는 조사 정의보다 page·입력 수가 적다. 크몽을 제외한 5개 플랫폼은 CLICK·HOVER·PRESS 같은 이동·제출 행동이 없고, **6개 플랫폼 중 `effect.operation`(CREATE/UPDATE/DELETE)이 있는 곳은 크몽 1건뿐이다.** R03 `operation_scope`는 `effect.operation`에서 도출하므로(A7) 나머지 5개는 `UNKNOWN`이 된다. 이는 이 후보에 구조화가 안 된 것이지 플랫폼에 행동이 없다는 뜻이 아니다. 이 후보 파일이 R05가 쓰는 최신본인지는 확인하지 못했다.

## 4. R03 제안 (이의 없으면 이 기준으로 진행)

| # | 제안 |
|---|---|
| P1 | 첫 적재는 R05의 `insert_reference_version` 경로를 쓴다. R03 `save`는 기준 행이 있는 갱신 전용으로 유지하고 변경하지 않는다. reference 버전은 1부터 시작한다. |
| P2 | 초기 적재 시 `is_supported`는 false로 둔다(기존 코드와 12/18 R03 결정). true 전환은 기존 합의대로 R01·운영자가 최대 버전 행에 반영하며, 외부 쓰기 승인 정책과 함께 판단한다. |
| P3 | 적재 전 게이트: 위 A·B·C 기준을 후보 JSON 6개 각각에 통과시킨 뒤 적재한다. 불변 저장이라 사후 수정이 불가능하기 때문이다. |
| P4 | 적재 후 R03 확인: 6개 모두 그룹이 정확히 1개이고 현재 행이 존재하며 digest가 계산되고 `getSupport`가 오류 없이 응답하는지, `platform_id`가 기존 참조와 일치하는지 본다. |
| P5 | 로컬 일회용 PostgreSQL에서만 검증한다. 외부 플랫폼 접속과 쓰기는 하지 않는다. |

## 5. 미정 사항 (팀이 정하지 않음. 추측하지 않고 질문)

| # | 질문 | 대상 |
|---|---|---|
| U1 | Reference → 목적별 지원 여부(`SupportFacts`) 투영을 누가 어떤 근거로 정하는가. 정해지기 전에는 실행 연계가 `unverified`에서 멈춘다. | R01, 팀장 |
| U2 | http 페이지가 있는 플랫폼을 예외 계획 경로(https만)에서 어떻게 처리할 것인가. | R05 |
| U3 | 후보 JSON은 `{version, pages}`로 감싸면 스키마를 통과한다(3.1절). 남은 문제는 내용이다. 크몽 외 5개 플랫폼의 `effect.operation`과 이동·제출 행동을 R05가 어떤 근거로 채우는가. 실행 가능 범위(쓰기 포함)는 외부 쓰기 승인 정책과 함께 정해야 한다. | R05 |
| U4 | 기존 `platforms` 행(reference NULL)이 이미 있는지. 있으면 anchor를 그대로 쓰고, 없으면 첫 reference 행이 anchor가 된다. | R01, R05 |

## 6. R05 공유 초안 (사용자가 직접 전송)

```
@R05 안녕하세요. 6개 플랫폼 초기 레퍼런스 건으로 R03 쪽 확인 결과와 기준을 공유드립니다.

1. 기준: V12 platforms CHECK(valid_platform_reference)와 OpenAPI 17.5 DB_Reference_*, R03 change.py의 안전 payload·URL·digest 검사를 모두 통과해야 합니다. 한 번 적재하면 수정할 수 없어서 적재 전에 통과 여부를 확인해야 합니다. 상세 표는 R03 workspace 문서에 있습니다.
2. 첫 적재는 R05의 insert_reference_version을 그대로 쓰는 것으로 정리했습니다. R03 save는 기준 행이 있는 갱신 전용입니다. reference 버전은 1부터 시작합니다.
3. is_supported는 false로 적재합니다(현행 코드와 동일). true 전환은 R01·운영자가 최대 버전 행에 반영하고 외부 쓰기 승인 정책과 함께 판단합니다.
4. 이의 없으시면 이 기준으로 진행하겠습니다. R03은 6개 JSON을 받는 대로 위 기준으로 대조하고 로컬 DB에서만 적재를 검증하겠습니다.

확인 부탁드릴 점입니다.
- 후보 6개는 {version, pages}로 감싸면 OpenAPI 스키마를 통과했습니다(R03 측정). 다만 크몽 외 5개는 CLICK·PRESS 같은 이동·제출 행동과 effect.operation이 없습니다. 이 부분을 R05에서 어떤 근거로 채우실 계획인가요? 사용하시는 후보 파일이 v06.3-condition-review 폴더 것이 맞는지도 알려주세요.
- http 페이지가 있는 플랫폼이 있나요? 예외 계획 게이트는 https만 허용합니다.
- platforms에 reference가 없는 기존 행이 이미 있나요?
```

## 6.1 검증 결과 (12/22, R03 측 로컬 검증)

기준: `origin/r03/implementation-20261221`(`8b09f7b4`)을 별도 worktree로 열어 실행했다. 외부 플랫폼 접속과 쓰기는 없다.

| 검증 | 결과 |
|---|---|
| 기존 R03 reference 시험 3개 파일 | 51건 통과(기준선) |
| 신규 `TASK-076_initial-reference-candidates-tests-20261222.py`(구현 트리에서는 `tests/r03/test_initial_reference_candidates.py`) | 13건 통과: 6개 후보 각각 고정 V12 값 스키마·안전 payload·안전 URL·digest(64자 hex)·`page_url` 유일·https 확인, 첫 적재(version 1, `is_supported=false`, 재적재는 None), `getSupport`는 `unverified`, 6개 그룹·anchor 분리 |
| R03 전체 회귀(`tests/r03`) | 759 passed, 1 skipped |
| 일회용 PostgreSQL 14에 V12 정본 DDL(`database/schema/001-baseline.sql`) 적용 | 적용 성공. 6개 후보 모두 실제 `valid_platform_reference` CHECK를 통과해 적재됨(`is_supported=false`) |
| DB 방어 확인 | reference UPDATE 거절, DELETE 거절, 같은 `(homepage_url, version)` 중복 거절, `page_url` 중복·알 수 없는 루트 키 거절, `is_supported` UPDATE는 허용 |

- 스크립트: `TASK-076_initial-reference-postgres-load-check-20261222.py`(인자는 worktree 경로, 일회용 클러스터 포트 55433, 종료 시 정리). 기존 PostgreSQL 서비스는 건드리지 않았다.
- 판단: 후보 6개는 **형식·저장 계약 기준으로는 적재 가능**하다. P3(적재 전 게이트)와 P4(적재 후 확인)의 R03 측 항목은 이 후보 기준으로 통과했다.
- 한계: 이는 형식과 저장 계약만 증명한다. 실제 페이지에서 동작하는지, 입력·제약이 플랫폼 실제 규격과 맞는지는 증명하지 않는다. DB는 PostgreSQL 14에서만 확인했고 정본 환경은 17이다(compose). 운영 버전은 미확인이다. 후보 파일이 R05의 최신 입력인지도 미확인이다.
- digest 형식 확인: 내부 `canonical_digest`는 접두어 없는 hex이고 외부 전달 시 `"sha256:"`를 붙인다(`preparation/service.py`). O7과 일치한다.
- 관찰: 후보 homepage는 첫 page의 origin으로 가정했다(예: 뮬은 `https://www.mule.co.kr`). 실제 `homepage_url`은 R01·R05가 정한 값을 써야 한다. 그룹 키이므로 바뀌면 다른 플랫폼이 된다.

## 7. 다음 단계
- R05 회신 전: R03 쪽 대조용 검증 스크립트(후보 JSON → A·B·C 기준 판정)를 로컬에서 준비한다. 외부 쓰기 없음.
- R05 데이터 수령 후: 6개 플랫폼을 하나씩 대조하고 일회용 PostgreSQL에 적재해 P4 항목을 확인한다.
- U1은 R01·팀장 확인 전까지 미정으로 표시한다.
