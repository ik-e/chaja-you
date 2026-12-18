# TASK-072 전문 AI 대체 경로 탐색·구성 — R03 제안 (R05 연계)

- 작성일: 2026-12-18 / 작성: R03
- 요청: R01 2026-12-17 02:14 R03 요청 ② "전문 AI를 활용한 오류 대응" — 정보·도구, 화면 관측·분석·추가 관측, 대체 경로 탐색·생성, 검증·분기, 비용·시간·종료, R05와의 역할·입출력
- 기준
  - R05 `TASK-074-AI-EXCEPTION-WORKFLOW-20261217.md`(origin/r05/design-20261216), TASK-074 v1.0 3.1·7절
  - R03 v0.7 S01~S08·부록 C, V11 저장·복구 초안, 계약 정리(A5)
- 방식: **R05가 이미 정한 틀(모델 직접 도구 0개, 목표당 호출 1회·후보 1개·추가 읽기 1회, 총 30초)을 그대로 수용**하고, R03 쪽에서 비어 있던 부분을 제안한다. 통합 설계 시점까지 이의가 없으면 이 기준으로 진행한다.
- 상태: 논리 설계. 실제 모델·플랫폼 호출 NOT_RUN.

## 0. 요약

| 항목 | R03 제안 |
|---|---|
| 진입 경로 | ① **실행 중 진입**(R05가 업무 수행 중 구조 변경 발견, 목표 1개 단위) ② **모니터링 진입**(R03 00:00 run에서 양쪽 Reference 불가, 업무 없음 → 진단 전용). 대체 경로 후보는 ①에서만 만든다 |
| "이전 규칙으로 복구 불가" 판정 | R05 로컬 코드가 같은 화면에서 **직전 버전의 같은 단계 locator**를 읽기 전용으로 대조. 유일하게 해석되면 AI가 아니라 R03 복구 흐름(M08E→M08D), 해석되지 않으면 AI 진단 |
| 대체 경로 탐색 | **코드가 후보 요소를 최대 5개로 좁히고**, AI는 그중 하나를 고르거나 "없음"을 답한다. AI는 요소를 새로 만들지 않는다 |
| 대체 경로 구성 | 실패한 **한 단계만 교체**하고 나머지 단계는 현재 Reference에서 그대로 가져온다. 결과 확인 단계는 항상 포함 |
| 검증 | R03 코드 검증(형식·유일성·유형 호환·같은 폼·위험 동작) → R05 관문(승인·효과 동일성, 별도 허용, 직전 검증) |
| 도구 | 모델 직접 도구 0개. 화면 읽기·실행은 R05 로컬 코드, 후보 좁히기·검증은 R03 코드 |
| 한도 | R05 제안 수용: 목표당 호출 1회, 후보 1개, 추가 읽기 1회(사실 2개), 총 30초, 입력 3,000·출력 600토큰. 자동 재시도·재호출 0회 |
| Reference 반영 | AI 후보와 실행 성공은 **Reference를 직접 바꾸지 않는다.** 성공 사례는 R03 재관측 큐에 넣고, 대상 범위 즉시 관측 run에서 관측 근거로 갱신(R01 12/18 정책: 업무 실행 중 변경 감지 시 신규 Reference 생성) |

## 1. 진입 경로와 역할

### 1.1 실행 중 진입 (대체 경로 후보 대상)

R05 7.1절 우선순위 4(AI 진단)에 해당하는 경우다.

| 순서 | 담당 | 내용 |
|---|---|---|
| 1 | R05 | 기존 상태·전송 여부·코드 처리 판정(우선순위 1~3). **미전송 입증**이 없으면 진입하지 않음 |
| 2 | R05 로컬 코드 | 실패 단계의 **직전 버전 locator 대조**(1.3절) |
| 3 | R05 → R03 | `DiagnosisRequest`(4.1) 전송 |
| 4 | R03 코드 | 요청 검증, 후보 요소 좁히기(2.1) |
| 5 | R03 모델 | 후보 선택 또는 추가 관측 요청 또는 없음(2.2) |
| 6 | R05 로컬 코드 | 추가 관측 1회(필요 시, 3절) |
| 7 | R03 코드 | 후보 검증 후 `PlanProposal`(4.3) 반환, 또는 보류 사유 |
| 8 | R05 | 승인·효과 대조, 별도 허용, 직전 검증, 실행 1회, 결과 확인 |
| 9 | R05 → R03 | `Outcome`(4.5). R03은 결과를 재관측 큐에 반영 |

### 1.2 모니터링 진입 (진단 전용)

R03 00:00 run의 M08F에서 신규·이전 Reference가 모두 같은 범위에서 실제로 실패하면 incident를 등록하고 운영자에게 알린다(V11 규칙). 이때는 승인된 업무와 목표가 없으므로 **대체 경로 후보를 만들지 않는다.** R03은 R03 관측 어댑터로 읽은 근거를 정리해 `IncidentSummary`(실패 범위, 각 버전 실패 근거, 관측된 변화 요약)를 운영자·R05에 전달하고, R05는 해당 범위의 신규 실행을 보류한다. 이후 그 범위에서 실행 중 진입이 생기면 1.1을 따른다.

### 1.3 "이전 규칙으로 복구 불가" 판정 (R05 로컬 코드)

R05 설계는 AI 진입 조건으로 "이전 규칙으로 복구할 수 없다는 증거"를 요구한다. 이 증거를 AI나 R03 전체 재관측 없이 30초 안에서 만들기 위해 다음을 제안한다.

1. R05가 실패한 단계의 `{page_url, item locator, action}`을 현재 버전에서 확인한다.
2. 같은 그룹의 **직전 버전**(현재 최대 버전 바로 아래) Reference에서 같은 단계(같은 page_url·같은 의미의 item)를 찾는다.
3. 이미 열린 현재 화면에서 직전 버전 locator가 **정확히 1개 요소로 해석되는지** 읽기만으로 확인한다.

| 결과 | 분기 |
|---|---|
| 직전 버전 locator가 유일하게 해석됨 | `PREV_STEP_RESOLVES` → AI 진단 안 함. R05는 해당 업무를 보류하고 R03에 Reference 오류 피드백(I2)에 결과를 붙여 보냄. R03은 M09 → M08E(직전 버전 확인) → M08D(복구 버전 저장). 새 버전이 저장되면 R05는 STALE로 재검증 |
| 해석 안 됨(0개 또는 복수) | `PREV_STEP_FAILS` → AI 진단 진입 조건 충족 |
| 직전 버전 없음 또는 같은 단계가 없음 | `NO_PREVIOUS_STEP` → AI 진단 진입 조건 충족 |
| 화면 읽기 불가 | 진입하지 않음. 보류 |

## 2. 대체 경로 탐색과 구성

### 2.1 코드가 후보 요소를 좁힌다 (R03 코드)

R05가 보낸 마스킹 화면 스냅샷(실패 단계가 속한 폼·컨테이너 범위의 요소 목록)에서 다음 순서로 후보를 고른다.

| 단계 | 기준 | 탈락 조건 |
|---|---|---|
| 1 범위 | 실패 단계와 **같은 폼·상위 컨테이너**(Reference의 앞뒤 단계 요소가 속한 조상과 같은 조상) | 다른 폼·다른 페이지 영역 |
| 2 유형 | 실패 동작과 호환되는 요소: CLICK → button·링크·`role=button`, INPUT → 같은 `value_type`을 받는 입력(텍스트·select·file 등) | 유형 불일치 |
| 3 상태 | 보이고(visible) 사용 가능(enabled) | 숨김·비활성 |
| 4 위험 | 승인된 효과와 다른 동작을 암시하는 라벨(삭제·탈퇴·결제·구매·공개 범위 변경 등) | 승인 효과가 그 동작이 아닌 한 제외 |
| 5 순위 | 기존 라벨·placeholder·name과의 문자열 유사도, 기존 위치와의 상대 순서, 같은 폼 안 다른 단계와의 거리 | 상위 5개만 남김 |

후보가 0개면 AI를 호출하지 않고 `NO_CANDIDATE`로 보류한다.

### 2.2 AI가 하나를 고른다 (R03 모델)

- 입력: 실패 단계의 기존 정의(라벨·동작·기대 결과), 후보 요소 최대 5개의 마스킹 속성(태그·role·라벨·주변 안내문·상대 위치), 앞뒤 단계 요약, 목표의 의미(예: "제목 저장"), 화면 오류 문구(마스킹). 모두 비신뢰 데이터 블록으로 전달.
- 출력(strict JSON):

| 필드 | 형식 |
|---|---|
| `decision` | enum `SELECT` / `NEED_OBSERVATION` / `NONE` |
| `selected_candidate_id` | 입력 후보 ID 또는 null |
| `observation_request` | `NEED_OBSERVATION`일 때 읽을 사실 최대 2개(`{candidate_id, property}`; property는 `form_owner`·`aria_controls`·`text`·`attribute` 등 허용 목록) |
| `expected_result` | 선택한 요소를 조작한 뒤 관측돼야 할 결과(문구·상태 변화) |
| `evidence_ids` | 입력에 있는 근거 ID만 |
| `uncertainty` | string 또는 null |
| `concise_rationale` | 300자 이내 |

- AI는 locator·URL·값을 만들지 않는다. `selected_candidate_id`는 입력 목록 안의 ID만 허용한다.
- 모델 호출은 목표당 1회. `NEED_OBSERVATION` 뒤에도 모델을 다시 부르지 않는다(3절).

### 2.3 경로를 구성한다 (R03 코드)

1. 현재 Reference에서 해당 목표의 단계 목록을 가져온다.
2. **실패한 단계 하나만** 선택된 요소로 교체한다. locator는 R03 코드가 선택된 요소의 안정 속성(id·name·data-testid·role+name 순)으로 만든다.
3. 앞 단계(대상 확인)와 **결과 확인 단계**를 반드시 포함한다. 결과 확인 단계는 Reference의 기존 확인 기준(`changes`·READ)을 쓰고, 보호 항목(가격·공개 상태 등 승인 범위 밖 값)이 유지되는지도 넣는다.
4. 계획 전체에 incident·목표·`reference_row_id`/`reference_version`, 대상·승인값 참조, 기대 효과, 미확인 사항, 유효기간(요청 시각 + 남은 예산 시간)을 붙인다.

R05 예시(‘저장’ → ‘적용’)와 같은 형태가 된다.

## 3. 추가 관측

R05 3절 절차를 그대로 수용한다. R03 쪽 규칙만 덧붙인다.

- 요청은 **이미 선택 후보가 있는 경우**에 그 후보의 확인을 위해서만 보낸다. 예: "후보 C2 버튼의 `form` 속성이 제목 입력란과 같은 폼인가".
- 최대 사실 2개, 1회. 결과는 R03 코드가 2.2에서 정한 확인 조건과 대조만 한다. **모델을 다시 부르지 않는다.**
- 확인 조건 불충족·관측 불가·다른 대상 → `HOLD_INSUFFICIENT_EVIDENCE`로 현재 시도 종료, 재관측 큐에 등록.

## 4. R03 ↔ R05 입출력

필드 이름은 V11 용어를 쓴다. 실제 wire 형식은 R01 API 설계에서 확정한다.

### 4.1 DiagnosisRequest (R05 → R03)

| 필드 | 필수 | 내용 |
|---|---|---|
| `request_id`, `incident_ref`, `work_id`, `goal_index` | 예 | 중복 방지 키는 `(work_id, goal_index, reference_row_id)` |
| `platform_key`, `reference_row_id`, `reference_version` | 예 | 실패한 현재(최대) 버전 |
| `previous_check` | 예 | 1.3절 결과(`PREV_STEP_FAILS` / `NO_PREVIOUS_STEP`)와 직전 버전 `reference_row_id` |
| `failed_step` | 예 | `{page_url, item_locator, action_type, step_index}` |
| `screen_snapshot` | 예 | 실패 단계 폼·컨테이너 범위의 마스킹 요소 목록(태그·role·라벨·name·id·data 속성·visible·enabled·상대 위치), `screenshot_redacted` 참조 |
| `error_text` | 아니오 | 마스킹한 화면 오류 문구 |
| `goal_semantic` | 예 | `operation`, 대상 `field_id` 목록, 기대 효과·결과 확인 기준(값 원문 없이 참조) |
| `send_phase` | 예 | `NOT_SENT`와 근거 참조. 그 외 값이면 R03은 거부 |
| `deadline`, `budget_ref` | 예 | 남은 시간·비용 예약 |

### 4.2 ObservationRequest / ObservationResult

| 방향 | 필드 |
|---|---|
| R03 → R05 | `request_id`, `candidate_id`, `facts[]`(최대 2개, `{property}`), `deadline` |
| R05 → R03 | `request_id`, `facts[]`(`{property, value(마스킹), observed_at, evidence_id}`), `unresolved[]`, `send_phase` |

### 4.3 PlanProposal (R03 → R05)

v0.7 부록 C 4.3 필드를 V11 용어로 바꾼다.

| 필드 | 내용 |
|---|---|
| `proposal_id`, `request_id`, `incident_ref`, `work_id`, `goal_index` | 식별 |
| `reference_row_id`, `reference_version` | 기준 버전 |
| `steps[]` | `{step_index, page_url, locator, action_type, value_ref(승인값 참조), expected_result, evidence_ids, replaced(bool)}` |
| `result_check` | 결과 확인 단계와 보호 항목 목록 |
| `unresolved[]` | 남은 미확인 사항(실행 영향 있으면 R05가 차단) |
| `valid_until` | 유효기간 |
| `model_ref`, `prompt_version`, `cost_spent`, `elapsed_ms` | 추적 |

### 4.4 HoldResult (R03 → R05)

`request_id`, `reason`(`NO_CANDIDATE` / `MODEL_NONE` / `HOLD_INSUFFICIENT_EVIDENCE` / `VALIDATION_FAILED` / `TIMEOUT` / `BUDGET_EXCEEDED` / `REQUEST_INVALID`), `evidence_ids`, `next_action`(운영자 확인·재관측 대기 등).

### 4.5 Outcome (R05 → R03)

R05 TASK-074 결과 판정(`VERIFIED_SUCCESS` / `PARTIAL_EFFECT` / `FAILED_NO_EFFECT` / `UNKNOWN_EFFECT` / `NOT_ATTEMPTED` 등), `proposal_id`, 결과 확인 근거. R03은 이 값을 재관측 우선순위와 동일 범위 재검증의 참고 근거로 쓴다. 대체 경로에서의 개별 업무 성공으로 incident를 종료하지 않는다. [저장·복구 상세안 0.3절](./TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md#03-사용-불가-reference의-반복-사용-방지와-재개-r03-제안)

## 5. 검증과 분기

| 단계 | 검사 | 실패 시 |
|---|---|---|
| R03 요청 검증 | 필수 필드, `send_phase=NOT_SENT`, 중복 키, `reference_row_id`가 현재 최대 버전, 마감 시간 여유 | `REQUEST_INVALID` 또는 중복이면 기존 결과 반환 |
| R03 후보 좁히기 | 2.1 | 후보 0개 → `NO_CANDIDATE` |
| R03 모델 출력 | JSON Schema, 후보 ID 실재, 근거 ID 실재 | 형식 오류는 재생성 없이 `VALIDATION_FAILED`(R05 정책: 재호출 0회) |
| R03 경로 검증 | 선택 요소 유일성, 유형 호환, 같은 폼, 위험 라벨 없음, 교체 단계 1개, 결과 확인 단계 존재 | `VALIDATION_FAILED` |
| R05 관문 | 근거·승인·효과 동일성, 별도 허용, 직전 검증(R05 4절) | R05 분기(STALE·재준비·재승인·보류) |

## 6. 시간·비용·종료

R05 5절 수치를 수용한다(초기 관측 4초, 모델 10초, 후보·직전 검증 8초(추가 읽기 최대 4초 포함), 실행·결과 확인 8초, 총 30초. 입력 3,000·출력 600토큰). R03 몫은 **요청 검증 + 후보 좁히기 1초 이내, 모델 10초, 경로 검증 1초 이내**로 잡는다.

| 종료 조건 | 처리 |
|---|---|
| 시간·비용 한도 도달 | 늦은 출력 폐기, `TIMEOUT`/`BUDGET_EXCEEDED` |
| 기준 버전 변경(복구·갱신 저장) | 진행 중 후보 폐기, R05는 STALE 재검증 |
| 운영자 중지·정책 비활성 | `DIAGNOSTIC_ONLY`로 종료, 후보 미전달 |
| 전송 상태가 `NOT_SENT`가 아니게 됨 | 후보 폐기, R05 결과 확인으로 전환 |
| 정상 Reference로 해결됨 | 시도 종료 |

비용 상한(목표·일괄·일일)은 R01·운영자 정책으로 정하며, R03은 호출 전 `budget_ref`로 예약 가능 여부만 확인한다.

## 7. Reference 반영 원칙

- AI 후보, 추가 관측 결과, R05 실행 성공 모두 **Reference를 직접 바꾸지 않는다.**
- `VERIFIED_SUCCESS`인 후보는 R03 재관측 큐에 `{platform_key, page_url, 교체된 단계, 선택 요소 속성, evidence_ids}`로 등록한다. **대상 범위 즉시 관측 run**(R01 12/18 정책: 업무 실행 중 변경 감지 시 신규 Reference 생성)에서 R03 관측 어댑터가 그 범위를 다시 관측하고, 일반 갱신 흐름(M02~M06 → 저장 시점 검증 M07V → 저장)으로만 새 버전을 저장한다.
- 그 사이 같은 범위의 다른 업무는 다시 실행 중 진입을 거친다(후보 재사용 없음). 재사용 허용은 R05·R01 정책 결정 사항으로 남긴다.

## 8. R05에 확인 요청하는 항목 (R03 제안 기준)

| # | 항목 | R03 제안 |
|---|---|---|
| P1 | 1.3절 직전 버전 locator 대조를 R05 로컬 코드가 수행 | 수용 요청. R03 전체 재관측보다 빠르고 AI 호출을 줄임 |
| P2 | `screen_snapshot` 범위 | 실패 단계가 속한 폼·컨테이너의 요소만, 마스킹 후. 전체 DOM·입력값 원문은 보내지 않음 |
| P3 | 형식 오류 재생성 | R05 정책(재호출 0회)에 맞춰 R03도 0회. v0.7의 "형식 오류 1회 재생성"은 실행 중 진입에는 적용하지 않음(모니터링 MA에만 유지) |
| P4 | 성공 후보 재사용 | 하지 않음(7절). 필요하면 R01 정책으로 별도 결정 |
