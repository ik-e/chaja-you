# 단일 에이전트 상태 전이 그래프 설계서

**구현 기준:** [e0de0c13](https://github.com/ik-e/chaja-you/commit/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f) · 2026-12-30. W01은 규칙 기반 변환(자동 AI 보정 0회), W03은 예외 복구 판단을 수행한다.

## 1. 목적과 범위
W01 준비 과정은 저장된 레슨 최신본·자료와 플랫폼 레퍼런스를 입력으로 규칙 기반 변환을 수행한다. AI는 레슨 내용을 변환하거나 누락 값을 임의 생성하지 않는다. 입력 누락·제약 불확실·변환 오류는 해당 플랫폼의 준비 결과로 전달하고, 승인 가능한 대상만 업무 요청에 포함한다. 사용자 보완 입력은 재준비의 입력이며 원본 레슨을 자동 수정하지 않는다. W01과 W03 복구는 별개 단계다. 이전 PREP의 조건부 AI 변환은 적용하지 않는다.

기본 외부 업무 처리는 승인된 입력과 레퍼런스의 코드 기반 계획대로 수행한다. 일상적인 정상 W03 실행에는 AI가 필요하지 않다. 첫 외부 실행에서 화면 구조 변경으로 입력 요소를 찾지 못하고 효과가 발생하지 않았음이 증명될 때 W03가 복구를 시도한다. W03는 허용된 화면을 관측해 저장 컨트롤 후보를 제안하고, Worker의 코드 기반 writer가 실제 입력·저장을 수행한다. API가 독립 증거로 외부 효과와 내부 반영 결과를 확인한다.

## 2. 상태·노드·전이
### 전체 서비스와 AI 진입점

```mermaid
flowchart TD
 S01["S01 저장 레슨 + 플랫폼 reference"] --> S02["S02 W01 규칙 변환·준비"]
 S02 -->|보완 필요·대상별 실패| S03["S03 결과 표시·사용자 보완"]
 S03 -->|수정 저장/재준비| S01
 S02 -->|실행 가능 대상| S04["S04 사용자 승인·버전 재검사"]
 S04 -->|승인 유효| S05["S05 코드 기반 첫 외부 실행"]
 S04 -->|승인/버전 불일치| S03
 S05 -->|정상 또는 효과 확인 필요| S06["S06 독립 효과 확인·결과 기록"]
 S05 -->|structure_changed + 미도달 증명| S07["S07 W03 AI 복구 상세 진입"]
 S07 -->|후보 검사·코드 저장 또는 안전 종료| S06
 S06 --> S08["S08 W04 결과 조회"]
 classDef ai fill:#efe8fc,stroke:#6a4ca3
 class S07 ai
```

S01~S06 및 S08은 결정적 코드/사용자 단계이며 AI 호출은 없다. S07만 아래 17노드 복구 상세로 연결된다. 구조 변경이어도 미발생 증거가 불충분하거나 효과가 UNKNOWN이면 S06 확인/결과 기록으로 보내고 재실행하지 않는다. S03의 보완·재준비는 사용자가 명시적으로 저장/요청하며 자동 보완 여부가 아니다.

### 개념 흐름
```mermaid
flowchart TB
 c1[실행 실패 감지] --> c2[무효과 증명<br/>실행 조건 확인]
 c2 -->|통과| c3[W03 관측·후보<br/>판단]
 c2 -->|불충분| c0[복구 중단]
 c3 -->|후보 적격| c4[Worker 저장]
 c3 -->|후보 부적격 / 호출 불가| c5[독립 효과 확인]
 c4 --> c5
 c5 -->|효과 확인| c6[API 업무 결과 기록]
 c5 -->|효과 불명| c7[외부 효과 UNKNOWN]
 c7 --> c6
```

### 상세 상태 흐름
17개 노드·23개 간선의 전체 복구 흐름이다. **파랑: API 업무 관리·판정**, **초록: Worker 실행·관측**, **보라: W03 판단 및 모델 호출·응답 검사**. 보라 영역의 W03 판단만 AI이며 호출·응답 검사는 코드가 수행한다.
```mermaid
flowchart TD
 start[실행 실패 감지] --> proof[무효과 증명]
 proof -->|불충분 / 효과 있음| stop1[복구 중단]
 proof -->|완전한 증명| admit[실행 조건 확인]
 admit -->|실패 / 불확실| stop1
 admit -->|통과| session[Worker 세션]
 session --> runtime[모델 호출 가능?]
 runtime -->|아니오| readback[외부 효과 확인]
 runtime -->|예| model[W03 판단]
 model --> valid[응답 유효?]
 valid -->|아니오| readback
 valid -->|도구 요청| broker[도구 검사]
 broker -->|검사 결과 반환| model
 broker -->|효과 불명 / 통신 유실| unknown[효과 UNKNOWN]
 valid -->|후속 처리 후보| candidate[후보 충분?]
 candidate -->|아니오| readback
 candidate -->|예| writer[Worker 저장]
 writer --> readback
 readback --> effect[효과 검증]
 effect -->|증거 불일치 / 확인 불가| unknown
 effect -->|예| record[업무 결과 기록]
 record -->|기록 확인| result[결과 조회]
 record -.->|기록 또는 재조정 실패| record_unknown[운영 사건 기록]
 unknown -->|UNKNOWN 결과 기록| record
 classDef api fill:#e8f1fc,stroke:#29558c,color:#142c4d,stroke-width:1.4px
 classDef worker fill:#e0f3e8,stroke:#286749,color:#19452f,stroke-width:1.4px
 classDef agent fill:#efe8fc,stroke:#6a4ca3,color:#3e286b,stroke-width:2px
 class start,proof,stop1,admit,candidate,effect,unknown,record,result,record_unknown api
 class session,broker,writer,readback worker
 class runtime,model,valid agent
```
API는 실행 조건과 업무 상태를 관리하고 Worker는 기존 브라우저 문맥에서 승인된 화면 관측과 저장을 수행한다. 모델은 승인된 참조로 판단하며 외부 동작을 직접 실행하지 않는다.
첫 실행에서 화면 구조가 달라 입력 요소를 찾지 못했더라도 효과가 없었다는 증거가 불완전하면 복구를 시작하지 않는다. 효과 없음이 증명되면 API가 대상과 권한을 다시 확인한 뒤에만 한 번 더 시도한다. 증명은 같은 대상의 전체 범위가 전후로 일치하고, 쓰기 동작이 열리지 않았으며, 요청이 전송되지 않았음을 확인한다. 최초 실행을 포함한 외부 쓰기는 최대 2회다. 외부 효과나 업무 기록이 불확실하면 재실행하지 않는다. 만료 업무 정리는 모델 대화나 브라우저 문맥을 복원하지 않고 결과만 확정한다.

## 3. LLM 및 프롬프트 정책
모델 응답은 root `decision` 안에 `tool_call` 또는 `final_disposition` 중 하나만 담는 strict schema다. 모델은 승인된 불투명 참조와 제한된 관측만 받으며, 인증정보·업무 입력값·원시 DOM·URL은 전달하지 않는다. 모델 출력은 업무 성공이 아니라 후속 처리 후보를 뜻한다. 실제 외부 동작과 성공 판정은 Worker 및 API 코드가 수행한다.

이 프로필의 system instruction은 page 관측을 비신뢰 입력으로 취급하고, 입력으로 받은 opaque ref만 요청하며, 이전 요청과 결과를 `tool_call_id`로 대응하고, 한 번에 요청 하나만 내도록 제한한다. candidate-only 복구에서는 관측 후 runtime 실행 위치 연결을 제안하고, 필요한 실행 위치 연결 결과가 확인될 때만 `candidate_complete`를 반환한다. 근거 부족·불가한 동작은 `hold` 또는 `needs_user`로 끝내며 권한·성공·인증정보·업무값을 추정하지 않는다.

### W03 판단 한 회의 입출력

| 입력 | 출력 | 제약 |
|---|---|---|
| 업무·대상·오류 참조, 승인 범위, 최근 관측과 도구 결과, 남은 기한·호출 수 | `decision.tool_call` 또는 `decision.final_disposition` | 두 형태 중 하나만 허용, 미정의 필드 금지 |
| 도구 결과가 근거를 제공함 | 다음 관측·후보 제안 또는 `candidate_complete` | 같은 후보를 반복 제안하지 않음 |
| 근거 부족·권한 밖 요청 | `hold` 또는 `needs_user` | 실제 실행 성공이나 인증·업무값을 추정하지 않음 |

정확한 프롬프트와 요청·응답 JSON은 [계약 예시](07-w03-contract-examples.md)에 보존하고, 필드별 제약은 7절에 정의한다.

### 모델 호출과 결과 처리
| 순서 | 설계 동작 |
|---|---|
| 호출 허용 | 해당 에이전트와 호출자, 복구 조건, 동의, 입력 형식 및 크기를 확인한다. 확인할 수 없으면 호출하지 않는다. |
| 자원 확보 | 전역 동시 실행 4, 계정당 1, 기본 예약 토큰 한도 100,000을 적용한다. 중복 요청과 한도 초과는 차단한다. |
| 호출 직전 | 동의와 기한을 다시 확인한다. Responses API 요청은 모델 제공자 tool 없이 `store=false`, strict schema로 한 번 보낸다. 모델 제공자 자동 재시도는 없다. |
| 응답 검사 | 모델 제공자 상태, 기한, 출력 schema, 민감 출력 여부를 확인한다. 실패·시간 초과·결과 불명은 업무 완료로 보지 않는다. |
| 자원 정산 | 사용량이 확인되면 예약을 반환한다. 결과나 사용량이 불명확하면 예약을 보존해 별도 정산한다. |

W03 프로필은 입력·출력 token cap을 모두 지정해야 생성할 수 있다. 복구 경로는 최대 8회 도구 호출과 최대 9회 모델 판단을 허용하며 외부 쓰기 횟수와는 별개다.

## 4. CoT·ReAct 매핑
에이전트의 반복은 `판단 → 도구 요청 → 도구 결과 → 후속 판단`으로 진행한다. 문서에는 내부 추론 원문 대신 구조화된 결정과 도구 결과를 남긴다.

| 실행 단계 | 행동 | 다음 판단에 전달된 값 |
|---|---|---|
| 입력 | 화면 구조 변경, 입력 요소 확인 실패 | 첫 실행 상태와 승인된 작업 참조, 도구 요청·결과 빈 배열 |
| 첫 판단 | `observe` 요청 | 호출 ID와 페이지·관측 범위 |
| 도구 결과 | 사전 검사가 거절해 `not_reached` 및 `preflight_rejected` 반환 | 같은 호출 ID, 실행 상태, 효과 상태와 사유 |
| 두 번째 판단 | 다시 `observe` 요청 | 이전 호출과 결과가 함께 전달됨 |
| 도구 결과 | 두 번째 `preflight_rejected` 반환 | 도구 결과 배열에 두 번째 결과 추가 |
| 최종 판단 | `hold`, 실행 위치 연결 0개, 효과 `not_reached` | 추가 도구 호출 없이 종료 |

한 실행에서 관측 요청이 사전 검사에서 두 번 거절되면, 각 결과가 다음 판단에 전달되고 모델은 실행 위치 연결 없이 hold로 끝날 수 있다. 또한 최초 관측에 적격했던 후보도 화면 재렌더링으로 유일성 조건을 잃으면 독립 검사가 binding_unverified / not_reached를 반환한다. 그 실제 결과를 받아 재관측하고 새 증거의 유일한 후보를 검증한 뒤 candidate_complete로 종료할 수 있다. 이는 변화된 화면에 대한 후보 재탐색이며 최초 판단의 오판을 의미하지 않는다. 별도 답안 비평·수정 에이전트는 없다.

## 5. 도구 선택 및 재판단
모델이 요청할 수 있는 도구는 아래와 같다. 입력은 실제 API schema의 필드 이름으로 적었으며, 참조값은 승인된 작업 범위에서만 쓸 수 있다.

| 도구 | 입력 | 사용·차단 조건 | 결과 |
|---|---|---|---|
| `navigate` | `page_ref` | 승인된 페이지로만 이동. Worker는 사전에 고정한 URL을 사용 | 현재 페이지가 바뀌고 이전 관측과 연결 후보는 폐기 |
| `observe` | `page_ref`, `scope_ref` | 현재 승인 페이지와 관측 범위만 조회. 최대 64개 제한된 사실 반환 | 화면 요소 참조와 근거 참조 반환. 이전 관측과 연결 후보는 폐기 |
| `propose_runtime_binding` | `semantic_ref`, `observed_element_ref`, `evidence_refs` | 현재 화면에서 관측됐고 보이며 의미상 하나로 특정되는 요소여야 함 | 검증된 요소 참조 반환. 외부 동작은 발생하지 않음 |
| `click` | `page_ref`, `action_ref_or_runtime_binding_ref` | 승인된 페이지와 동작이어야 하며 Worker 사전 검사를 통과해야 함. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |
| `fill` | `page_ref`, `field_ref_or_runtime_binding_ref`, `approved_value_ref` | 승인된 값 참조만 허용. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |
| `select_option` | `page_ref`, field 또는 요소 참조, `approved_option_ref` | 승인된 선택지 참조만 허용. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |

각 결과에는 호출 식별자, 실행 상태(`completed`/`not_reached`/`failed`/`unknown`), 외부 동작 상태, 시간, 근거 참조와 제한된 요약 정보만 포함된다. 추가 필드는 schema가 거부한다. 복구 후보 처리에서 모델은 화면 이동·관측·요소 연결 제안까지만 할 수 있다. 실제 입력과 저장은 Worker가 코드로 수행한다.

Worker의 도구 검사기는 입력 형식, 호출 식별자, 기한, 호출 횟수, 페이지·관측·동작·값의 승인 범위를 확인한다. 같은 식별자로 같은 요청이 반복되면 이전 결과를 돌려주고, 내용이 다른 요청이면 거절한다. 요소 연결, 승인 범위, 사전 검사에 실패하면 해당 오류를 반환한다. Worker 예외나 응답 검증 실패, API와 Worker 사이 응답 유실로 실행 결과를 확인할 수 없으면 상태를 `unknown`으로 두고 반복을 멈춘다. API도 Worker 결과의 schema와 식별자, 범위 및 근거를 확인하지만 브라우저 제어 권한은 Worker에만 있다.

복구 후보 처리에서는 `navigate`, `observe`, `propose_runtime_binding`만 모델에 허용한다. Worker/native code가 제한한 broker 상한은 8회 호출과 최대 9회 모델 판단이다. 도구 오류 응답은 다시 모델 판단에 전달할 수 있지만 호출 상한을 넘기면 중단한다. 결과가 `unknown`이거나 응답을 잃으면 요청을 재전송하지 않고 외부 효과 확인 및 업무 결과 기록으로 넘긴다.

| 상황 | 처리 | 자동 재시도 | 상한 도달·실패 시 |
|---|---|---:|---|
| 승인된 페이지·범위에서 화면 정보가 필요 | `navigate` 또는 `observe` | 0회. 반환된 거절/오류를 다음 판단 입력으로 제공 | 다음 판단에서 다른 허용 동작을 고르거나 종료. 전체 도구 호출 상한은 8회 |
| 관측된 요소와 의미를 연결할 증거가 있음 | `propose_runtime_binding` | 0회. 동일 실행 위치 연결 제안은 Worker가 막음 | 실행 위치 연결 없이 `hold`/`needs_user` 또는 독립 확인 경로 |
| 모델이 `click`/`fill`/`select_option` 요청 | candidate-only 제한으로 거절 | 0회 | Worker 코드 기반 저장기만 저장을 수행하고 효과를 독립 확인 |
| tool ID 재사용 | 동일 요청이면 기존 결과 반환, 다른 내용이면 conflict 거절 | 재실행하지 않음 | 거절 결과를 전달하거나 unknown이면 즉시 중단 |
| Worker 결과 유실·schema/identity 불일치·effect unknown | 결과를 `unknown`으로 보존 | 0회 | 추가 쓰기 금지, API 효과 판정·업무 기록 경로로 이동 |
| 도구/모델 한도 또는 기한 도달 | 호출 차단 | 0회 | 새 외부 쓰기 없이 효과 확인 또는 UNKNOWN 종료 |

## 6. 메모리 및 체크포인트
모델이 주고받은 도구 요청과 결과는 한 번의 복구 실행 동안 다음 판단에만 사용한다. 화면 관측, 요소 연결, 호출 기록, 현재 페이지와 효과 불명 여부는 Worker의 메모리에 보관한다. 복구 세션은 계정·플랫폼·업무·실행 시도에 묶이며 원래 브라우저 문맥과 실행 스레드를 확인한다. 승격·도구 실행·종료 과정에서 필요한 권한은 한 번만 사용한다. 복구 세션의 최대 수명은 90초이며 업무 기한이나 Worker 기한이 더 짧으면 그 기한을 따른다. 세션은 만료·종료·동의 취소·계정 종료 시 폐기한다. 프로세스가 재시작되면 모델 대화와 브라우저 세션을 복원하지 않는다.

요청은 `store=false`로 보내며 모델 대화나 graph checkpoint를 저장·재개하지 않는다. 모델 입력의 prior calls/results와 Worker의 observations/bindings/current page/호출 기록은 한 복구 실행 동안만 유지되고 세션 종료·만료 때 폐기한다. API는 업무 요청·실행 시도·실행 결과를 Operations 기록으로 남기고 별도 비용 장부가 사용량과 예약 상태를 기록한다. 이 기록은 모델 대화 State나 재개용 checkpoint가 아니다. 중단 업무는 기본 60초 간격으로 확인한다. 업무 기한 10분과 효과 확인 유예 2분 뒤에도 결과가 불명확하면 UNKNOWN 결과와 운영 사건을 남기고 문맥을 복원하거나 업무를 재실행하지 않는다.

## 7. State 정의
### 모델 입력
| 필드 | 타입·초기값·제약 | 작성·사용 주체 |
|---|---|---|
| `invocation_id`, `work_ref`, `goal_ref`, `target_ref` | 각각 `_REF`: 1~128자의 `[A-Za-z0-9_.:-]` 문자열. 없음/null 불가 | API/Worker가 생성·검증해 각 모델 판단에 다시 전달 |
| `operation` | `CREATE`/`UPDATE`/`DELETE` enum | 승인 업무에서 API가 설정, 모델은 읽음 |
| `error` | object: `reason_code="structure_changed"`, `phase="input_element_check"`, `effect_state="not_reached"` 상수 | 첫 실행 proof가 복구 조건을 만족할 때 코드가 생성 |
| `reference` | `row_ref: _REF`, `version: integer ≥1`, `digest: ^(sha256:)?[a-f0-9]{64}$` | API가 고정한 대상 revision을 전달, Worker/API가 proof 및 실행 선점 기록에 사용 |
| `approved_scope.pages` | `_REF` 배열, 최대 32개 | API가 승인한 범위 구성, Worker가 실제 도구별로 재검사 |
| `approved_scope.observation_scopes` | object 배열 `{page_ref: _REF, scope_refs: _REF[]}`; 각 `scope_refs` 최대 32개 | API 작성, Worker는 페이지·승인 범위 모두 대조 |
| `approved_scope.actions` | `{action_ref: _REF, page_ref: _REF}` 배열 | API 작성, Worker는 action과 페이지 소유권을 대조 |
| `approved_scope.fields` | `{field_ref, page_ref: _REF, approved_value_refs: _REF[], approved_option_refs: _REF[]}` 배열; ref 배열 최대 32개 | API 작성, Worker는 field/page/value/option을 각각 대조 |
| `_REF`, `_REF[]` 공통 제약 | `_REF`는 1~128자 `[A-Za-z0-9_.:-]`; ref 배열은 최대 32개 | schema validator가 형식·최대 길이 검증 |
| `current_page_ref` | `_REF` 또는 null. 매 복구 시작 시 실제 Worker 현재 페이지 | Worker가 소유하고 코드가 모델 입력으로 투영 |
| `observation` | `_ELEMENT[]`, 최대 64개. 시작 시 빈 배열. 요소 필드: `element_ref/evidence_ref/page_ref: _REF`; `role` 최대 80자, `label` 160자, `control_type` 80자; `visible/enabled: boolean` | Worker가 승인 범위에서 관측, API가 구조·identity·증거 승인 범위 검사 |
| `limits.allowed_tools` | 6개 도구 enum 배열. candidate-only에선 `navigate`, `observe`, `propose_runtime_binding`만 활성 | 코드가 호출 전 검사. 나머지 세 effect 도구는 모델 입력에 허용돼도 Worker가 거절 |
| `limits.deadline` | ISO `date-time`; 업무와 Worker 기한 중 먼저 도래 | API/Worker clock이 매 판단 전 검사 |
| `limits.remaining_turns`, `remaining_tools` | 각각 integer 1~16, 0~16 | loop/broker가 매 판단마다 계산해 전달 |
| `prior_tool_calls` | tool 요청 object 배열, 처음 `[]`, 최대 16개. `tool_call_id: _REF`, `tool_name` 6개 도구 enum, `arguments`는 도구별 필수 키만 허용 | 모델 요청을 loop가 보존하고 다음 판단에 전달 |
| `tool_results` | 결과 object 배열, 처음 `[]`, 최대 16개. `invocation_id`, `tool_call_id: _REF`; `execution_status` completed/not_reached/failed/unknown; `tool_action_effect` confirmed/failed/not_reached/unknown; `observed_at: date-time`; `evidence_refs: _REF[]` 최대 32; `bounded_projection` 아래 참조 | Worker가 작성, API mirror가 schema·invocation/call ID·효과·근거를 검증 |
| `bounded_projection` | 선택 필드 `reason_code: _REF`, `runtime_binding_ref: _REF`, `elements: _ELEMENT[]` 최대 64개. 추가 필드 불가 | Worker의 제한된 결과 요약만 전달, 원시 DOM·URL·값은 금지 |

### 모델 출력
| 필드 | 타입·초기값·제약 | 작성·검증 주체 |
|---|---|---|
| root `decision` | object union: `tool_call` 또는 `final_disposition` object 중 정확히 하나. 추가 필드 불가 | 모델 생성, AIRuntime/W03 loop가 strict schema 검사 |
| `decision.tool_call` | `{tool_call_id: _REF, tool_name: enum, arguments: object}`. 도구별 arguments 키는 정확히: `navigate(page_ref)`, `observe(page_ref, scope_ref)`, `propose_runtime_binding(semantic_ref, observed_element_ref, evidence_refs[])`, `click(page_ref, action_ref_or_runtime_binding_ref)`, `fill(page_ref, field_ref_or_runtime_binding_ref, approved_value_ref)`, `select_option(page_ref, field_ref_or_runtime_binding_ref, approved_option_ref)`. ref 1~128자, `evidence_refs` 최대 32, 추가 속성 불가 | 모델 생성, Worker가 ID·도구 활성·기한·페이지·승인 범위·값·증거를 검사 |
| `decision.final_disposition` | `{disposition: enum(needs_user, hold, candidate_complete), evidence_refs: _REF[], unresolved: _REF[]}`; 각 배열 최대 32, 추가 속성 불가 | 모델 생성, loop가 schema 및 증거 membership을 검사. disposition 자체는 업무 성공 판정이 아님 |

### Worker 내부 도구 상태
| 필드 | 타입·초기값·제약 | 작성·사용 주체 |
|---|---|---|
| `calls` | 정수, 0부터 시작, `max_calls` 1~16 | Worker 도구 검사기가 호출마다 증가 |
| `unknown`, `partial_effect` | boolean, false부터 시작 | Worker가 결과에 따라 설정; unknown이면 후속 호출 차단 |
| `observations`, `bindings`, `completed`, `consumed`, `evidence` | map/set, 빈 값부터 시작 | Worker 도구 검사기가 관측·연결·호출·효과 근거를 보관 |
| `current_page` | 참조 또는 null | Worker가 이동·관측 결과에 따라 갱신 |
| `candidate_only` | boolean, 기본 false; 복구 후보 처리에서 true | Worker가 설정; 이때 `click`/`fill`/`select_option` 거절 |

모델 입력 State는 각 model turn마다 새로 조립되는 API 계약이고, 위 Worker 내부 상태는 브라우저 권한을 가진 broker의 실행 중 메모리다. 둘 사이 값은 제한해 투영한다. 어느 쪽도 장기 agent memory나 복구 재개용 checkpoint가 아니다.

### 필드 작성·읽기 관계
| State 그룹 | 최초 작성·갱신 | 읽는 단계 | 쓰기 범위 |
|---|---|---|---|
| invocation/work/goal/operation/target/error/reference | API retry admission과 second execution 구성 | W03 loop, Worker host/broker, effect verifier | 대상·업무·실행 선점 기록 고정; 모델은 읽기만 함 |
| approved_scope | API가 retry 조건과 승인된 작업에서 구성 | prompt builder, API mirror broker, Worker broker | Worker가 도구별 페이지·승인 범위·action·field·값을 재검사. 모델은 ref 목록만 받음 |
| current_page_ref/observation | Worker broker가 navigate/observe 결과로 갱신하고 API가 입력 투영 | 다음 모델 판단, broker의 후속 도구 검사 | Worker가 작성; model은 값을 직접 수정하지 않음 |
| limits | 호출 loop가 현재 기한과 남은 turn/tool 예산으로 갱신 | prompt builder, runtime, remote/local broker | 코드가 작성; 모델은 값 선택에 참고할 뿐 변경 권한 없음 |
| prior_tool_calls/tool_results | run loop가 요청과 검증된 Worker 응답을 순서대로 누적 | 다음 모델 판단 및 API schema/ID 검사 | 모델은 새 요청만 생성; 기존 history는 API/Worker가 작성 |
| decision/tool_call/final_disposition | strict output schema를 통해 모델이 매 turn 하나 생성 | AIRuntime 및 run loop; tool request는 broker가 다시 검사 | 모델 출력. 코드가 실행·효과·업무결과를 따로 판정 |
| calls/unknown/partial_effect/observations/bindings/completed/consumed/evidence/current_page/candidate_only | Worker broker가 복구 세션 동안 초기화·도구 실행별 갱신 | Worker broker, 코드 기반 저장기와 독립 재조회 | Worker 프로세스 메모리; API mirror는 subset만 제한적으로 보유 |

**승인 데이터의 생성·재검사:** W01의 [pins 생성](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/preparation/service.py#L489-L580)에서 `lesson_version=lesson.version`, `materials_digest=lesson.materials` 전체 digest, `latest_materials_digest`를 기록한다. 과거 `lesson_updated_at`은 현재 구현에서 사용하지 않는다. [승인 후 다시 검사](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py#L294-L385)하는 값은 버전과 자료 digest다. 가격은 변환됐지만 설명이 빠진 대상은 보완 대상으로 반환하며 저장돼 있던 레슨 값은 변경하지 않는다. 사용자가 설명을 보완하고 다시 준비한다. [대상별 부분 실패·5/5 및 DB 유지 증거](04-implementation-evidence-trace.md).

입력 schema는 정의하지 않은 필드를 거부한다. 모델 입력과 Worker 내부 상태는 구별되며, Worker 안의 실행 위치 연결·중복 방지 기록은 API mirror나 업무 DB State가 아니다.

## 8. 전이 조건
### 전체 서비스 전이 (S01~S08)

| 시작 | 다음 | 조건 및 처리 |
|---|---|---|
| S01 | S02 | 저장된 lesson.latest·자료 및 플랫폼 reference를 규칙 변환 |
| S02 | S03 | 대상별 입력 누락·변환 오류·제약 불확실 반환; 저장된 레슨 불변 |
| S03 | S01 | 사용자 보완 저장·재준비 요청 |
| S02 | S04 | 실행 가능한 대상과 준비 결과 확보 |
| S04 | S05 | 사용자 승인 및 lesson_version/materials digest, 대상·권한 재검사 통과 |
| S04 | S03 | 승인/버전 불일치 시 재준비 필요, 외부 쓰기 없음 |
| S05 | S06 | 정상 실행 결과 또는 독립 효과 확인 필요; UNKNOWN 재실행 금지 |
| S05 | S07 | structure_changed 및 독립적 외부 효과 미도달 증명, 모든 재시도 조건 충족 |
| S07 | S06 | 상세 복구에서 후보 검증·코드 저장 또는 안전 종료; 결과는 독립 검증 |
| S06 | S08 | 목표별 효과와 반영 결과 기록 후 사용자 조회 |

상세 복구 전이와 아래 표는 이전 17노드·23간선을 그대로 유지하며 S07에 해당한다.

표의 시작·다음 노드 이름은 2절 상세 그림과 같고, 한 행은 그림의 화살표 하나다.

| 시작 노드(그림) | 다음 노드(그림) | 전이 조건 | 실패·불확실 시 처리 |
|---|---|---|---|
| 실행 실패 감지 | 무효과 증명 | `structure_changed`, input 요소 검사 실패 | — |
| 무효과 증명 | 복구 중단 | 전체 범위 proof 불완전, effect gate가 열렸거나 dispatch가 있었음, digest 불일치 | 재실행 금지 |
| 무효과 증명 | 실행 조건 확인 | 완전한 proof와 같은 실행 대상 확인 | — |
| 실행 조건 확인 | 복구 중단 | 접근/동의/lease/소유권/대상 버전/claim chain 불일치 또는 불확실 | 추가 실행 금지 |
| 실행 조건 확인 | Worker 세션 | 조건 통과, 첫 종료와 두 번째 실행 기록 저장 | — |
| Worker 세션 | 모델 호출 가능? | 같은 브라우저 문맥에서 복구 세션 승격 | — |
| 모델 호출 가능? | 외부 효과 확인 | 호출 직전 동의/기한 검사 실패, 모델 제공자 오류·timeout 또는 응답 검증 실패 | 외부 쓰기 없이 확인 경로로 이동 |
| 모델 호출 가능? | W03 판단 | 프로필·동의·입력·자원·기한 검사 통과 | — |
| W03 판단 | 응답 유효? | 모델 제공자 결과 반환 | — |
| 응답 유효? | 외부 효과 확인 | schema/근거 검증 실패 또는 runtime 결과 오류 | 모델 판단으로 완료 처리하지 않음 |
| 응답 유효? | 도구 검사 | 유효한 `tool_call` | — |
| 도구 검사 | W03 판단 | 제한된 결과를 반환; 거절 결과도 모델에 전달 | — |
| 도구 검사 | 효과 UNKNOWN | 도구 효과 또는 API/Worker 통신 결과 불명 | 재전송 금지, API에 결과 전달 |
| 응답 유효? | 후보 충분? | 유효한 `final_disposition` 반환 | — |
| 후보 충분? | 외부 효과 확인 | `hold`/`needs_user`, 후보·근거 부족, 기한 만료, 비활성 또는 이미 부분 효과 | 모델은 저장하지 않음 |
| 후보 충분? | Worker 저장 | `candidate_complete`, 근거 유효, 활성, 기한 내, 부분 효과 없음 | — |
| Worker 저장 | 외부 효과 확인 | 승인 입력을 사용해 저장 시도 완료 | — |
| 외부 효과 확인 | 효과 검증 | 독립 재조회 및 실행 증거를 함께 평가 | — |
| 효과 검증 | 효과 UNKNOWN | Worker 증거가 잘못됐거나 실제 효과/관측을 확정할 수 없음 | 재실행 금지 |
| 효과 검증 | 업무 결과 기록 | Worker가 실행 선점 기록에 연결한 `AttemptEvidence` 반환 | claim/URL/기대 효과 불일치는 성공으로 인정하지 않음 |
| 업무 결과 기록 | 결과 조회 | 목표별 결과 및 승인된 내부 반영 상태 저장 | — |
| 업무 결과 기록 | 운영 사건 기록 | DB 결과 저장/재조정 실패 | 재실행 금지; 별도 재조정 |
| 효과 UNKNOWN | 업무 결과 기록 | UNKNOWN 결과를 목표/업무 결과로 보존 | 쓰기 재실행 없음 |

### 구현 추적과 대표 경로 시험 (2026-12-30, e0de0c13)

[W01 준비·대상 실패 처리](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/preparation/service.py#L270-L350) · [W03 실행 조건·효과 판정](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py#L536-L924) · [AI 판단·도구 검사 코드](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py) · [Worker 관측·검증](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/adapters/browser/recovery_host.py).

| 사례·입력 | 경유 단계·호출 | 반환·종료 사유 |
|---|---|---|
| TC01 정상 기존 제목 요소 | 규칙 실행 → 독립 효과 검증, 모델 0 | 합성 CREATE/UPDATE 2/2 confirmed |
| TC05 제목 위치 재렌더링 | W03 판단 → 도구 거절 → 관측 → 새 binding → 후보 완료, 모델 4회·도구 3회 | binding_unverified 이후 candidate_complete, 후보 1개(외부 저장 0) |
| TC04 유효 활성 제목 후보 2개 | W03 판단 → 외부 효과 확인, 모델 1회·도구 0회 | needs_user, 추가 쓰기 없이 정지 |

실제 모델 합성 시험 원본: [TC01~04](https://github.com/ik-e/chaja-you/tree/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/) 및 [TC05](https://github.com/ik-e/chaja-you/tree/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/). 각 전이 및 구현 함수의 자세한 매핑은 [구현 추적표](04-implementation-evidence-trace.md). 실제 외부 플랫폼 쓰기 시험은 아니다.

## 9. 종료 조건
모델의 `candidate_complete`/`hold`/`needs_user` 판단과 외부 효과의 `confirmed`/`failed`/`not_reached`/`unknown` 결과는 별개다. 모델 timeout, 잘못된 응답, Worker 통신 유실, 증명 부족, 권한·동의·실행 기한·대상 버전 불일치는 추가 쓰기 없이 종료한다. 외부 효과가 불명확하면 재실행하지 않는다. 모델이 `hold`를 반환해도 앞선 도구 요청으로 효과가 발생했을 수 있으면 Worker가 별도로 확인한다. 업무 기한 10분과 2분 유예 이후에도 미확인인 효과는 UNKNOWN으로 기록하고 문맥은 복원하지 않는다.

| 종료 유형 | 실제 판정 기준 | 기록·다음 처리 |
|---|---|---|
| 정상 완료 | 모델 후보만으로 완료하지 않음. Worker 저장 이후 readback/claim 연결 증거가 유효하고 API가 효과와 허용된 내부 반영 결과를 확인 | 목표별/업무 결과를 기록하고 결과 조회 경로 제공 |
| 안전 실패·미도달 | proof·권한·동의·범위·입력·기한·schema 검사 실패, 효과가 `failed` 또는 `not_reached`로 확정 | 추가 외부 쓰기 없이 해당 결과를 기록. 검증 가능한 effect 여부를 유지 |
| 불확실 종료 | tool/Worker 결과나 외부 독립 재조회이 `unknown`, 또는 기록/재조정이 확정되지 않음 | 재실행 금지; effect UNKNOWN 또는 별도 record-uncertain 사건을 기록하고 재조정 대상화 |
| 사용자 조치 필요 | 모델 `needs_user` 또는 `hold`, 또는 운영상 권한·입력·범위 결정을 사람이 해야 하는 경우 | disposition과 필요 사유를 업무 결과에 남긴다. 에이전트는 별도 알림을 직접 보내지 않는다. |

재시도 상한은 서로 구분한다. 최초 외부 실행 뒤 proof를 통과해 API가 허용하는 복구 외부 실행은 최대 1회(업무 전체 최대 2회)다. candidate-only 복구 세션은 최대 8회 도구 호출, 최대 9회 모델 판단, 최대 90초다. 업무 기한은 10분이며 효과 확인 유예 2분 뒤에도 불명확하면 UNKNOWN으로 종료한다. 이 수치들은 서로 다른 상한이다.
