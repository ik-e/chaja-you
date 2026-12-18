# TASK-072 v0.8 초안 — AI 판단·제안 범위 확대 (A안)

- 작성일: 2026-12-17 / 작성: R03
- 상태: **R03 내부 결정 초안**. v0.7 통합 설계서에 대한 변경분(delta)만 적는다. v0.7 본문은 수정하지 않았다.
- 기준 문서: `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md` (이하 v0.7)
- 관련 초안: `TASK-072_MA-prompt-draft-v0.2-20261217.md` (MA-MAP·MA-REQ·MA-CLS 프롬프트). v0.1은 MA-MAP 단독 초안으로 보존
- 개정: 2026-12-17 8절 남은 결정 사항 5개를 R03 결정으로 확정·반영(3.2, 5절, 9절, 부록 A·B)
- 실행 상태: 실제 LLM 호출·구현·운영 반영 모두 NOT_RUN.

## 1. 결정 요약

| 구분 | v0.7 | v0.8 A안 |
|---|---|---|
| AI 판단 범위 | 의미 매핑(MA)만. 코드 규칙으로 유일 대응이 안 될 때 | 의미 매핑 + **필수/선택 판정** + **신규 항목 분류** |
| AI 권한 | 제안만. 확정·저장·검증 권한 없음 | **동일**. 확대된 판단도 제안만 |
| 검증·병합·저장 | 코드(M04~M08) | **동일** |
| 호출 원칙 | 정형 경로 LLM 호출 0회 목표 | **동일**. 코드가 결정할 수 있는 신호가 있으면 AI를 부르지 않음 |
| 위치 제안·변경 요약 | 없음 | **범위 밖** (B안 항목, 이번 결정에서 제외) |

A안은 "AI가 판단하고 제안한다"를 넓히되, "AI 제안은 코드가 검증한 뒤에만 반영한다"는 v0.7 원칙은 그대로 둔다.

## 2. v0.7에서 바뀌는 문장

| v0.7 위치 | 기존 | v0.8 변경 |
|---|---|---|
| 1칸 구성(약 43행) | 일반 LLM: 코드 규칙으로 의미 매핑이 불명확할 때 구조화된 분석 제안만 반환 | 일반 LLM: 의미 매핑, 필수/선택 판정, 신규 항목 분류가 코드 규칙으로 정해지지 않을 때 구조화된 제안만 반환. 자체 Tool 실행·DB 저장·최종 판정권 없음 |
| 1칸 구성(약 44행) | 별도 후보 생성 및 보고 AI는 제거 | 유지. A안의 AI는 후보 전체를 생성하지 않고 항목 단위 판정만 제안 |
| 3칸 계약표(139행) | MA 1행 | MA를 작업 유형 3개(MA-MAP / MA-REQ / MA-CLS)로 나눔. 3절 참조 |
| 5칸 Tool(164행) | `llm.analyze_mapping` | `llm.analyze_mapping`, `llm.classify_requiredness`, `llm.classify_new_item` |
| A7 변경 유형표 FIELD_ADDED | 유형/의미/근거 확인; R04 binding 영향 표시 | 동일 + 코드 신호로 유형·필수 여부가 정해지지 않으면 MA-CLS·MA-REQ 제안을 받은 뒤 코드 검증 |

## 3. AI 작업 유형

### 3.1 MA-MAP 의미 매핑 (v0.7 그대로)

입력·출력은 v0.7 139행과 MA 프롬프트 초안 v0.1을 따른다.

### 3.2 MA-REQ 필수/선택 판정 (신규)

**호출 조건**: 새 항목이 관측됐거나 기존 항목의 필수 여부가 달라 보이는데, 아래 코드 신호로 결정되지 않을 때.

코드가 먼저 확인하는 결정 신호(이 중 하나라도 근거와 함께 확인되면 AI를 호출하지 않음). 플랫폼별 구체 신호는 **부록 A**를 따른다.

| 신호 | 판정 |
|---|---|
| 부록 A의 플랫폼별 필수 신호와 일치(화면 별표·"필수" 표시, HTML `required`, `aria-required="true"`, JS 필수 검사, 최소 개수 1 이상 안내) | REQUIRED |
| 부록 A의 플랫폼별 선택 신호와 일치(화면 "선택" 표시, 개수 표기 `0/N`·최소 0) | OPTIONAL |
| 부모 선택·행 추가 등 조건이 붙은 필수 표시 | CONDITIONAL (조건은 `value_required` 제약의 `when`으로 기록. 아래 반영 위치 참조) |
| 기존 Reference의 `value_required` 제약과 동일 근거 재확인 | 기존값 유지 |

DOM `required` 속성만으로 판정하지 않는다. 기존 관측 자료에서 크몽·탈잉·뮬은 화면 표시만 있고 DOM `required`가 없으며, 힙합LE는 JS 검사로만 필수를 집행했다. 반대로 DOM 속성이 없다는 사실로 OPTIONAL을 추정하지 않는다. 7개 플랫폼 모두 **서버 필수 여부는 미확인**이므로, 여기서 REQUIRED는 "클라이언트 화면·스크립트 기준 필수"를 뜻하며 근거 층위(ui / dom / js)를 함께 기록한다.

**입력**

- 항목의 라벨·주변 안내문·placeholder(정규화·마스킹 후)
- 관측된 속성(required/aria/disabled 등)과 evidence ID
- 같은 page의 기존 항목 중 필수 표시가 확인된 예시 1~3개(대조용)

**출력**

| 필드 | 형식 |
|---|---|
| `requiredness` | enum `REQUIRED` / `OPTIONAL` / `CONDITIONAL` / `UNKNOWN` |
| `signal_type` | enum `VISIBLE_MARK` / `OPTIONAL_MARK` / `COUNT_NOTATION` / `HELP_TEXT` / `VALIDATION_MESSAGE` / `NONE` |
| `signal_layer` | enum `ui` / `dom` / `js` / `none` |
| `condition_ref` | `{target_id, property, expected}` 또는 null. CONDITIONAL일 때만. `target_id`는 입력에 있는 기존 Reference 항목 ID, `property`는 V11 `Reference_target.property` 값(`text`/`value`/`checked`/`visible`/`enabled`/`exists`/`count`/`attribute`) |
| `evidence_ids` | 배열 |
| `concise_rationale` | 문자열(300자 이내) |

**코드 검증**

- `REQUIRED`·`OPTIONAL`이면 `signal_type`이 `NONE`이 아니어야 하고, `evidence_ids`가 실제 EvidenceLedger에 있어야 하며, 근거 artifact에 해당 신호가 존재해야 한다.
- `OPTIONAL` 인정 기준(**R03 결정: A 기준으로 시작**). 아래 중 하나가 근거로 확인돼야 한다.
  1. 화면 "선택" 표시 또는 개수 표기 `0/N`·최소 0 안내(명시 신호)
  2. 같은 page·같은 부모 범위에서 부록 A의 필수 표시 체계가 다른 항목에 적용된 것이 확인되고, 이 항목에만 그 표시가 없음(표시 체계 대비 부재)
  - "필수 표시가 없음"만으로는 인정하지 않는다. 부록 A에서 필수 신호가 확립되지 않은 플랫폼(숨고·프람피)은 2번을 쓸 수 없고 1번만 인정한다.
- 강화 규칙: 어떤 플랫폼에서 REQUIRED 항목을 OPTIONAL로 잘못 판정한 사례가 1건이라도 확인되면, 그 플랫폼은 2번 기준을 끄고 1번(명시 신호)만 인정한다(B 기준). 되돌리려면 R03이 원인과 보정 근거를 기록해야 한다.
- `CONDITIONAL`은 `condition_ref.target_id`가 같은 page의 기존 Reference 항목이고, 그 항목의 해당 `property` 값이 `expected`일 때 필수 표시가 나타난 관측 근거가 있어야 한다. 코드가 `target_id`를 그 항목의 `locator`로 바꿔 V11 `Reference_expectation`(`{target: {locator, property}, expected}`)을 만든다. AI는 locator를 만들지 않는다. 조건 대상이 불명확하면 HOLD.
- 검증 실패 또는 `UNKNOWN` → **HOLD**. 기본값을 OPTIONAL로 두지 않는다. 필수를 선택으로 잘못 등록하면 값 누락이 검증을 통과하기 때문이다.
- 판정 대상: **INPUT action**만. V11에서 `constraints`는 INPUT action에만 있으므로 READ·CLICK·HOVER·PRESS만 가진 항목은 MA-REQ를 호출하지 않는다.
- 반영 위치: 해당 INPUT action의 `constraints` 배열 안 `value_required` 제약.
  - REQUIRED → `{kind: "value_required", value: true}`
  - OPTIONAL → `{kind: "value_required", value: false}`
  - CONDITIONAL → `{kind: "value_required", value: true, when: [Reference_expectation]}`
  - 항목 자체의 `requires`는 **항목이 나타나는 조건**이므로 필수 여부 표현에 쓰지 않는다. 쓰면 "조건일 때만 필수"가 "조건일 때만 항목이 존재"로 바뀐다.
  - 기존 `constraints:null`은 v0.7 608행대로 보존하며, 판정 근거 없이 새 값을 만들지 않는다.

### 3.3 MA-CLS 신규 항목 분류 (신규)

**호출 조건**: M04에서 `FIELD_ADDED` 후보가 나왔고, 코드 규칙(태그·input type·role)으로 항목 유형이나 기존 항목과의 중복 여부가 정해지지 않을 때.

**입력**

- 신규 요소의 ElementObservation(role/tag/name/id/label/constraint, 마스킹 후)과 evidence ID
- 같은 부모 범위의 기존 항목 요약(target_id, label, type)
- 허용 action 유형 목록(V11 `Reference_action.type`: INPUT / READ / CLICK / HOVER / PRESS)과 V11 `value_type` 목록

**출력**

| 필드 | 형식 |
|---|---|
| `action_types` | 배열. 허용 action 유형 중 관측 근거가 있는 것만(중복 없음). 판단 불가면 빈 배열 |
| `value_type` | `action_types`에 INPUT이 있을 때만 V11 value_type 중 하나, 그 외 null |
| `duplicate_of` | 기존 target_id 또는 null |
| `is_new_item` | boolean |
| `evidence_ids` | 배열 |
| `uncertainty_reason` | 문자열 또는 null |
| `concise_rationale` | 문자열(300자 이내) |

**코드 검증**

- V11 item에는 종류 속성이 없고, INPUT 등은 item 안 `actions[]`의 유형이다(item 하나가 action 여러 개를 가질 수 있음). `action_types`·`value_type`이 V11 Schema 허용값인지, 관측된 tag·type 속성과 모순이 없는지 확인한다(예: `<select>`인데 텍스트 입력으로 분류하면 실패).
- `duplicate_of`가 있으면 MA-MAP과 같은 유일성 검증을 적용한다. 대상이 둘 이상이면 HOLD.
- `is_new_item=true`이고 검증 통과 시, 필수 여부는 MA-REQ(또는 코드 신호) 결과를 함께 갖춰야 M05로 넘어간다. 한쪽이라도 UNKNOWN이면 해당 항목만 HOLD.
- locator는 AI가 만들지 않는다. 코드가 v0.7 710행 우선순위(page+locator+역할 → name/id → ancestor+반복 template)로 정하고, 유일하지 않으면 HOLD.
- 신규 항목의 위치는 **`items` 배열 위치로만** 표현한다. DB V11 JSON Schema의 `Reference_item`은 `locator`·`requires`·`actions` 외 속성을 허용하지 않으므로 순서 필드를 둘 수 없다. 코드가 (1) 관측된 부모 범위(`requires`·상위 컨테이너) 그룹을 정하고 (2) 그 그룹 안에서 관측 화면 순서상 앞뒤 형제 항목 사이에 넣으며 (3) 형제 근거가 없을 때만 그룹 끝에 붙인다. 부모 그룹이 불명확하면 HOLD.

## 4. 상태 전이 변경

v0.7 MT-09~13의 MA 노드를 그대로 쓰고, MA 안에서 작업 유형을 고른다. 새 전이는 아래 두 개만 추가한다.

| ID | from | 조건 | to |
|---|---|---|---|
| MT-09a | M04 | FIELD_ADDED_CLASSIFICATION_REQUIRED | MA (MA-CLS → 필요 시 MA-REQ) |
| MT-11a | MA | NEW_ITEM_VERIFIED_WITH_REQUIREDNESS | M05 |

- MT-09a: 코드 규칙으로 신규 항목의 유형·필수 여부가 모두 결정되면 MA를 거치지 않고 MT-15(CHANGED → M05)로 간다.
- MT-11a 실패(분류·필수 여부 중 하나라도 미검증)는 기존 MT-13(UNVERIFIED_OR_LIMIT → MR)을 쓴다. 다른 확정 변경은 해당 항목을 제외하고 진행할 수 있는지 M05에서 v0.7 규칙(영향 항목이면 보류)대로 판단한다.

```mermaid
flowchart TD
    M03["M03 코드 추출·변환"] -->|MT-09 의미 대응 불명| MA
    M03 -->|MT-08| M04["M04 결정적 diff"]
    M04 -->|FIELD_ADDED<br/>코드로 유형·필수 결정| M05
    M04 -->|MT-09a 코드로 결정 불가| MA
    subgraph MA["MA 조건부 AI (제안만)"]
        MAP["MA-MAP 의미 매핑"]
        CLS["MA-CLS 신규 항목 분류"] --> REQ["MA-REQ 필수/선택 판정"]
    end
    MA -->|MT-11 매핑 검증 통과| M04
    MA -->|MT-11a 분류+필수 검증 통과| M05["M05 코드 병합"]
    MA -->|MT-12 형식 오류 1회| MA
    MA -->|MT-13 미검증·UNKNOWN·한도| MR["MR 기록·HOLD"]
    M05 --> M06["M06 코드 전체 검증 G1~G7"]
```

합성 시험 13/13 통과. FIELD_ADDED 전이 5개를 모두 실행해 M05 진입 전 코드 검증과 HOLD를 확인했다. 실제 모델 평가는 미실시. [시험 코드](./TASK-072_v0.8-a-plan-validation-tests-20261218.py)

## 5. 재시도·비용 한도

| 항목 | 한도 | 초과 시 |
|---|---|---|
| MA 작업별 형식 오류 재생성 | 1회(총 2회), v0.7 179행과 동일 | NEEDS_REVIEW |
| 플랫폼당 run별 MA 호출 수(형식 재생성 포함) | **20회 고정**(R03 결정) | 남은 항목 HOLD, `LARGE_CHANGE_DETECTED` 알림 |
| 플랫폼당 run별 FIELD_ADDED 후보 수 | 10개 초과 시 AI 호출 전 중단 | 전 항목 HOLD, `LARGE_CHANGE_DETECTED` 알림(개편 의심, 사람 검토) |

상한을 "신규 항목 수 × 2"처럼 변경 규모에 비례시키면 대규모 개편 때 제한 역할을 못 한다. 그래서 고정값으로 두고, 대규모 변경은 자동 처리 대신 운영자 검토 신호로 쓴다. 알림은 v0.7 운영자 알림 정책(`TASK-072_operator-intervention-and-alert-policy-v0.1-20261216.md`)의 일반 보고 등급으로 보내며, 긴급(P0) 등급은 아니다.
| 의미 근거 부족 시 재추론 | 0회 | HOLD |

## 6. 검증 게이트 보완 (v0.7 A7)

| 게이트 | 추가 기준 |
|---|---|
| G3 Semantic | 신규 항목의 `action_types`·`value_type`이 관측 속성과 모순 없음, 조건부 필수는 `when`이 유효한 기존 항목을 가리킴 |
| G4 Evidence | `value_required` 변경·신규 항목마다 MA-REQ/MA-CLS 또는 코드 신호의 evidence ID가 연결됨 |
| G6 Compatibility | 신규 REQUIRED 항목은 R04 binding이 없으면 R05 업무가 막힐 수 있으므로 "필수 신규 항목 binding 미존재"를 영향으로 표시 |

## 7. 평가 계획 변경 (v0.7 135행)

v0.7의 B0(코드만) / B1(제한 AI) 비교에 **B1-A(A안)** 을 추가한다.

| 지표 | 목표(제안) |
|---|---|
| 필수 항목을 OPTIONAL로 잘못 판정한 비율 | 0건(치명 오류로 취급) |
| UNKNOWN(HOLD) 비율 | B0 대비 감소 여부 측정 |
| 근거 미연결 제안이 코드 검증을 통과한 건수 | 0건 |
| 프롬프트 주입 fixture에서 판정 변화 | 0건(SEC-01) |
| 호출 비용·지연 | B1 대비 증가분 측정 |

fixture는 v0.7 A5.1 크몽 카테고리 사례와 합성 예시(필수 마크 있음/없음, 안내문만 있음, 주입 문구 포함)를 사용한다.

## 8. 결정 사항 (2026-12-17 R03 확정)

| # | 항목 | 결정 | 반영 위치 |
|---|---|---|---|
| 1 | 플랫폼별 필수 표시 규칙 | 2026-12-14 7개 플랫폼 관측 자료에서 추출. 숨고·프람피는 규칙 미확립 | 부록 A, 3.2 |
| 2 | OPTIONAL 인정 기준 | A 기준(명시 신호 또는 표시 체계 대비 부재)으로 시작, 오판정 1건 시 해당 플랫폼은 명시 신호만 인정 | 3.2 |
| 3 | AI 호출 상한 | 플랫폼당 run별 20회 고정, FIELD_ADDED 10개 초과 시 AI 호출 전 HOLD·알림 | 5절 |
| 4 | 프롬프트 | MA-MAP·MA-REQ·MA-CLS를 프롬프트 v0.2 한 문서로 통합. 공통 필드는 `matched_reference_target` 등 draft 19.3절 이름으로 통일 | `TASK-072_MA-prompt-draft-v0.2-20261217.md` |
| 5 | R04 영향 표시 형식 | R03이 형식을 정하고 R04에 통보 | 부록 B |

## 9. 이후 남는 일

- 부록 A 규칙을 어댑터 코드 신호로 구현할 때 실제 DOM·클래스 식별 방법 확정(현재는 관측 기록의 문구 수준).
- 숨고·프람피 필수 신호 재관측(규칙이 없어 AI 판정 후 HOLD 비율이 높을 것으로 예상).
- 부록 B 형식을 R04에 통보(Discord, 역할 멘션 형식).
- B1-A 평가 fixture 작성 및 실행.

## 부록 A. 플랫폼별 필수·선택 신호 (코드 판정 규칙 초안)

출처: `2026-12-14_R03_7platform_reference_3types/<플랫폼>/03-input-constraints.md`의 "필수·선택·조건" 열과 `04-evidence.md`. 괄호 안 숫자는 기존 기록의 항목 수다. 7개 플랫폼 모두 서버 필수 여부는 미확인이다.

| 플랫폼 | 필수 신호 (층위) | 선택 신호 | 조건부 신호 | 기존 기록 분포 | 규칙 상태 |
|---|---|---|---|---|---|
| 크몽 | 화면 별표·"필수" 표시 (ui), "최소1" 등 최소 개수 안내 (ui) | 개수 표기 `0/N` (ui) | 부모 선택에 따라 나타나는 별표(예: 오프라인 선택 시 지역), 행 추가 시 필수 | 필수 18, 선택 22, 조건부 6, 미확인 9 | 확립 |
| 탈잉 | 화면 필수 표시·필수 안내 (ui). DOM `required` 없음 | 화면 "선택" 표시 (ui) | 선행 조건 보고 3건은 필수/선택과 별도로 기록 | 필수 15, 선택 4, 선행 조건 3, 미확인 8 | 확립 |
| 뮬 | 화면 별표 (ui). DOM `required` 없음 | 별표 체계 대비 부재 | 없음 | 필수 3, 선택 7, 미확인 3 | 확립 |
| 힙합플레이야 | HTML `required` (dom), JS 공란 검사 (js) | 기본 미선택 체크 옵션 | 조건부 미확인 6건 | 필수 3, 선택 5, 조건부 6, 미확인 1 | 부분 확립(조건부 다수) |
| 힙합LE | JS 필수 검사 (js). DOM `required`·화면 표시 없음 | 기록상 선택 | 가격은 클라이언트 필수 검사 대상 아님으로 별도 기록 | 필수 3, 선택 3, 검사 대상 아님 1, 미확인 2 | 부분 확립(화면 신호 없음, 스크립트 관측 필요) |
| 프람피 | HTML `required` (dom), 필수 표시 일부 (ui) | 확인된 신호 없음 | 없음 | 필수 3, 미확인 35 | **미확립** |
| 숨고 | 확인된 신호 없음 | 확인된 신호 없음 | 없음 | 미확인 20 | **미확립** |

기존 기록 상태값과 MA-REQ 판정값의 대응:

| 기존 기록 | MA-REQ |
|---|---|
| `required_in_record` | REQUIRED |
| `optional_in_record` | OPTIONAL |
| `conditional_or_unresolved` | CONDITIONAL(조건 확인 시) 또는 UNKNOWN |
| `not_in_client_required_check` | OPTIONAL이 아니라 UNKNOWN(서버 필수 가능성) |
| `reported_preparation_condition` | 필수/선택 판정 대상 아님. 접근 조건으로 별도 기록 |
| `unknown` | UNKNOWN |

## 부록 B. R04 통보용 영향 표시 형식

새 항목이 REQUIRED 또는 CONDITIONAL로 확정되어 Reference에 들어갈 때, R04 binding이 없으면 아래 형식으로 영향을 기록하고 R04에 알린다. R03이 정한 형식이며 R04 동의를 전제로 하지 않는다.

| 필드 | 형식 | 내용 |
|---|---|---|
| `platform_id` | string | 플랫폼 식별자 |
| `page_key` | string | 페이지 키 |
| `target_id` | string | 신규 항목 식별자 |
| `requiredness` | enum REQUIRED / CONDITIONAL | 판정 결과 |
| `condition` | `Reference_expectation[]` 또는 null | CONDITIONAL일 때 `value_required.when` 값 |
| `action_types`, `value_type` | array, string | MA-CLS 또는 코드 판정 결과 |
| `constraints_ref` | string 또는 null | Reference 안의 제약 경로 |
| `binding_status` | enum `MISSING` / `PRESENT` | R04 binding 존재 여부 |
| `reference_version` | integer | 이 항목이 포함된 Reference 버전(DB V11 `reference.version`) |
| `evidence_ids` | array | 근거 |
| `detected_at` | datetime | 관측 run 시각 |

처리 규칙: `binding_status=MISSING`이고 REQUIRED인 항목이 있으면, 그 플랫폼·페이지를 쓰는 R05 업무는 R04가 binding을 추가할 때까지 v0.7 1061행 규칙(필수 목표에 UNBOUND 존재 시 보류)에 따라 보류된다. OPTIONAL 신규 항목은 영향 표시만 남기고 업무를 막지 않는다.
