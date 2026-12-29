# 단일 에이전트 상태 전이 그래프 설계서

## 1. 목적과 범위
기본 업무 처리는 규칙 기반으로 수행한다. 첫 외부 실행에서 화면 구조 변경으로 입력 요소를 찾지 못하고 효과가 발생하지 않았음이 증명될 때 W03가 복구를 시도한다. W03는 허용된 화면을 관측해 저장 컨트롤 후보를 제안하고, Worker의 코드 기반 writer가 실제 입력·저장을 수행한다. API가 독립 증거로 외부 효과와 내부 반영 결과를 확인한다. 이 설계는 화면 구조 변경 복구 흐름을 설명한다.

## 2. 상태·노드·전이
```mermaid
flowchart TD
 start[첫 외부 실행에서 입력 요소를 찾지 못함] --> proof{외부 효과가 없었음이<br/>완전히 확인됐는가?}
 proof -->|아니오 / 불확실| stop1[추가 실행 없이 종료]
 proof -->|예| admit{접근·동의·대상 버전·소유권 확인}
 admit -->|실패 / 불확실| stop1
 admit -->|통과| session[Worker가 기존 브라우저 문맥에서<br/>허용 범위 복구 시작]
 session --> runtime{모델 호출 가능?}
 runtime -->|아니오| readback[독립적으로 외부 효과 확인]
 runtime -->|예| model[허용된 화면을 관측하고 판단]
 model --> valid{응답과 근거가 유효한가?}
 valid -->|아니오| readback
 valid -->|도구 요청| broker[도구 요청을 범위·기한·입력값으로 검사]
 broker -->|정상 결과| model
 broker -->|효과 불명 / 통신 유실| unknown[외부 효과 불명으로 종료<br/>재실행 금지]
 valid -->|후속 처리 후보| candidate{저장 후보와 근거가 충분한가?}
 candidate -->|아니오| readback
 candidate -->|예| writer[Worker의 코드 기반 writer가<br/>승인된 입력으로 저장 시도]
 writer --> readback
 readback --> effect{외부 효과 증거가 유효한가?}
 effect -->|아니오 / 불확실| unknown
 effect -->|예| record[API가 효과 확인 후<br/>업무 결과를 기록]
 record -->|기록 확인| result[최종 업무 결과 조회 가능]
 record -.->|기록 또는 재조정 실패| record_unknown[기록 확인 불가<br/>운영 사건 기록, 재실행 금지]
```
첫 실행에서 화면 구조가 달라 입력 요소를 찾지 못했더라도, 효과가 없었다는 증거가 불완전하면 복구를 시작하지 않는다. 효과 없음이 증명되면 API가 대상과 권한을 다시 확인한 뒤에만 한 번 더 시도한다. 증명은 같은 대상의 전체 범위가 전후로 일치하고, 쓰기 동작이 열리지 않았으며, 요청이 전송되지 않았음을 확인한다. 최초 실행을 포함한 외부 쓰기는 최대 2회다. 외부 효과나 업무 기록이 불확실하면 재실행하지 않는다. 만료된 업무의 S04 정리는 모델 대화를 복원하지 않는 별도 처리다.

## 3. LLM 및 프롬프트 정책
모델은 한 번에 `tool_call` 또는 `final_disposition` 하나를 strict schema로 반환한다. 모델은 승인된 불투명 참조와 제한된 관측만 받으며, 인증정보·업무 입력값·원시 DOM·URL은 전달하지 않는다. 모델 출력은 업무 성공이 아니라 후속 처리 후보를 뜻한다. 실제 외부 동작과 성공 판정은 Worker 및 API 코드가 수행한다.

### 모델 호출과 결과 처리
| 순서 | 설계 동작 |
|---|---|
| 호출 허용 | 해당 에이전트와 호출자, 복구 조건, 동의, 입력 형식 및 크기를 확인한다. 확인할 수 없으면 호출하지 않는다. |
| 자원 확보 | 전역 동시 실행 4, 계정당 1, 기본 예약 token pool 100,000을 적용한다. 중복 요청과 한도 초과는 차단한다. |
| 호출 직전 | 동의와 기한을 다시 확인한다. Responses API 요청은 provider tool 없이 `store=false`, strict schema로 한 번 보낸다. provider 자동 재시도는 없다. |
| 응답 검사 | provider 상태, 기한, 출력 schema, 민감 출력 여부를 확인한다. 실패·시간 초과·결과 불명은 업무 완료로 보지 않는다. |
| 자원 정산 | 사용량이 확인되면 예약을 반환한다. 결과나 사용량이 불명확하면 예약을 보존해 별도 정산한다. |

W03 profile은 입력·출력 token cap을 모두 지정해야 생성할 수 있다. 코드의 복구 도구 한도는 최대 8회, 모델 판단은 최대 9회이며 외부 쓰기 횟수와는 별개다. 구체 시험의 한도는 결과서 2절에 기록한다.

개발 환경에서 비용 제한 기능을 켠 경우 월 예산, token 상한 및 사용량 장부를 추가 적용한다.

## 4. CoT·ReAct 매핑
에이전트의 반복은 `판단 → 도구 요청 → 도구 결과 → 후속 판단`으로 진행한다. 문서에는 내부 추론 원문 대신 구조화된 결정과 도구 결과를 남긴다. 중복 후보 시험에서는 관측 요청이 사전 검사에서 거절된 뒤 `needs_user`로 끝났다.

## 5. 도구 선택 및 재판단
모델이 요청할 수 있는 도구는 아래와 같다. 입력은 실제 API schema의 필드 이름으로 적었으며, 참조값은 승인된 작업 범위에서만 쓸 수 있다.

| 도구 | 입력 | 사용·차단 조건 | 결과 |
|---|---|---|---|
| `navigate` | `page_ref` | 승인된 페이지로만 이동. Worker는 사전에 고정한 URL을 사용 | 현재 페이지가 바뀌고 이전 관측과 연결 후보는 폐기 |
| `observe` | `page_ref`, `scope_ref` | 현재 승인 페이지와 관측 범위만 조회. 최대 64개 제한된 사실 반환 | 화면 요소 참조와 근거 참조 반환. 이전 관측과 연결 후보는 폐기 |
| `propose_runtime_binding` | `semantic_ref`, `observed_element_ref`, `evidence_refs` | 현재 화면에서 관측됐고 보이며 의미상 하나로 특정되는 요소여야 함 | 검증된 요소 참조 반환. 외부 동작은 발생하지 않음 |
| `click` | `page_ref`, action 또는 요소 참조 | 승인된 페이지와 동작이어야 하며 Worker 사전 검사를 통과해야 함. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |
| `fill` | `page_ref`, field 또는 요소 참조, `approved_value_ref` | 승인된 값 참조만 허용. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |
| `select_option` | `page_ref`, field 또는 요소 참조, `approved_option_ref` | 승인된 선택지 참조만 허용. 복구 후보 처리 중에는 차단 | 외부 동작 가능. 복구 후보 처리 중 요청하면 `native_candidate_only`로 거절 |

각 결과에는 호출 식별자, 실행 상태(`completed`/`not_reached`/`failed`/`unknown`), 외부 동작 상태, 시간, 근거 참조와 제한된 요약 정보만 포함된다. 추가 필드는 schema가 거부한다. 복구 후보 처리에서 모델은 화면 이동·관측·요소 연결 제안까지만 할 수 있다. 실제 입력과 저장은 Worker가 코드로 수행한다.

Worker의 도구 검사기는 입력 형식, 호출 식별자, 기한, 호출 횟수, 페이지·관측·동작·값의 승인 범위를 확인한다. 같은 식별자로 같은 요청이 반복되면 이전 결과를 돌려주고, 내용이 다른 요청이면 거절한다. 요소 연결, 승인 범위, 사전 검사에 실패하면 해당 오류를 반환한다. Worker 예외나 응답 검증 실패, API와 Worker 사이 응답 유실로 실행 결과를 확인할 수 없으면 상태를 `unknown`으로 두고 반복을 멈춘다. API도 Worker 결과의 schema와 식별자, 범위 및 근거를 확인하지만 브라우저 제어 권한은 Worker에만 있다.

## 6. 메모리 및 체크포인트
모델이 주고받은 도구 요청과 결과는 한 번의 복구 실행 동안 다음 판단에만 사용한다. 화면 관측, 요소 연결, 호출 기록, 현재 페이지와 효과 불명 여부는 Worker의 메모리에 보관한다. 복구 세션은 계정·플랫폼·업무·실행 시도에 묶이며 원래 브라우저 문맥과 실행 스레드를 확인한다. 승격·도구 실행·종료 과정에서 필요한 권한은 한 번만 사용한다. 복구 세션의 최대 수명은 90초이며 업무 기한이나 Worker 기한이 더 짧으면 그 기한을 따른다. 세션은 만료·종료·동의 취소·계정 종료 시 폐기한다. 프로세스가 재시작되면 모델 대화와 브라우저 세션을 복원하지 않는다.

요청은 `store=false`로 보내므로 AI 대화나 체크포인트를 DB에 저장하지 않는다. API는 업무 요청, 실행 시도, 실행 결과를 Operations 기록으로 보존한다. 별도의 비용 장부에는 사용량과 예약 상태를 기록한다. 중단된 업무는 기본 60초 간격으로 확인하며, 업무 기한 10분과 효과 확인 유예 2분이 지나도 결과가 불명확하면 UNKNOWN 결과와 운영 사건을 남긴다. 이 처리는 브라우저나 모델 문맥을 복원하거나 업무를 재실행하지 않는다.

## 7. State 정의
| 필드 | 타입·초기값·제약 | 작성·사용 주체 |
|---|---|---|
| `invocation_id`, `work_ref`, `goal_ref`, `target_ref` | 참조 문자열 | API/Worker가 만들고 모델 입력에 포함 |
| `operation` | CREATE/UPDATE/DELETE | 업무 요청에서 가져와 모델 입력으로 전달 |
| `error.reason_code`, `phase`, `effect_state` | `structure_changed`, `input_element_check`, `not_reached` | Worker가 첫 실행 결과로 설정 |
| `reference.row_ref`, `version`, `digest` | 참조, 양의 정수, 해시 | API가 고정한 대상을 모델 입력으로 전달 |
| `approved_scope.pages` | 승인 페이지 참조 배열 | Worker가 설정하고 도구 검사기가 확인 |
| `approved_scope.observation_scopes` | page와 scope 참조 배열 | Worker가 설정하고 관측 도구가 사용 |
| `approved_scope.actions` | action과 page 참조 배열 | Worker가 설정하고 도구 검사기가 확인 |
| `approved_scope.fields` | field/page와 승인된 value/option 참조 배열 | Worker가 설정하고 입력 검사기가 확인 |
| `current_page_ref` | 참조 문자열 또는 null | 도구 실행 후 Worker가 갱신 |
| `observation` | 최대 64 요소 | 화면 관측 후 Worker가 작성, 모델이 읽음 |
| observation 요소 | 요소·근거·페이지 참조, role/label/control type 문자열, visible/enabled boolean | Worker가 작성, 모델이 읽음 |
| `limits.allowed_tools` | 도구 이름 배열 | Worker가 정하고 모델이 읽음 |
| `limits.deadline` | ISO datetime | 실행 기한으로 설정하고 매 호출에 검사 |
| `limits.remaining_turns`, `remaining_tools` | 정수 | Worker가 차감하고 모델 입력에 전달 |
| `prior_tool_calls`, `tool_results` | 배열, 초기값 `[]`, 각각 최대 16개 | 호출/도구 결과마다 API가 추가하고 다음 판단에 전달 |
| tool result | 호출 참조, 실행/효과 상태, 시간, 근거 참조, 제한된 요약 | Worker가 작성하고 API가 검증 |
| `calls` | 정수, 초기값 0 | Worker 도구 검사기가 증가 |
| `unknown`, `partial_effect` | boolean, 초기값 false | Worker가 도구 결과에 따라 설정 |
| 관측·연결·완료 호출·사용한 호출·근거 모음 | Worker 내부 map/set, 빈 값으로 시작 | 도구 검사기가 생성·갱신 |
| `candidate_only` | boolean, 기본값 false | 복구 후보 처리에서는 Worker가 true로 설정 |

모델에 전달하는 값과 Worker 안에만 있는 실행 상태는 서로 다르다. 입력 schema는 정의하지 않은 필드를 거부하며 관측은 64개, 요청·결과 기록은 각각 16개까지 허용한다. Worker 내부의 화면 연결과 사용된 호출 기록은 API 입력이나 DB 업무 상태가 아니다. 도구 입력과 검사 규칙은 5절에 정리했다.

## 8. 전이 조건
| 구간 | 다음 단계로 가는 조건 | 실패·불확실 시 처리 |
|---|---|---|
| 첫 실행 → 복구 확인 | 구조 변경으로 입력을 찾지 못했고, 외부 효과가 없었다는 증명이 완전함 | 증명 불충분이면 복구 시도 없이 종료 |
| 복구 확인 → 추가 실행 승인 | API가 효과 없음 증명, 접근 권한, 동의, 실행 기한, 소유권, 대상과 버전을 다시 확인 | 조건 불일치·확인 불가면 추가 실행 금지 |
| 추가 실행 승인 → Worker 복구 시작 | 첫 시도 결과와 두 번째 실행 기록이 저장되고, Worker가 가진 같은 브라우저 문맥을 확인 | 기록 또는 문맥 확인 실패면 진행하지 않음 |
| Worker 복구 시작 → 모델 호출 | profile, 동의, 입력, 자원, deadline이 유효 | 차단·시간 초과·provider 오류면 안전 종료 |
| 모델 응답 → 도구 실행 | strict schema와 응답 근거가 유효하고 호출 조건이 승인 범위에 포함 | 응답·근거 불일치는 도구 실행 없이 종료 |
| 도구 실행 → 후속 판단 | Worker가 요청 범위·호출 ID·기한·횟수를 검사하고 제한된 결과를 반환 | 실행/응답 결과가 불명확하면 unknown으로 종료, 재호출 금지 |
| 모델 판단 → Worker 저장 | `candidate_complete`, 유효 근거, 활성 상태, 기한 내이며 부분 효과가 없음 | 그 외에는 독립 효과 확인으로 이동 |
| 저장 또는 모델 종료 → 독립 확인 | Worker가 실행 결과 또는 기존 효과를 확인 | 확인 불가면 외부 효과 unknown으로 종료 |
| Worker 결과 → goal 결과 | API가 실행 시도 기록, URL, 기대 효과와 Worker 증거의 연결을 확인 | 증거 불일치면 성공으로 기록하지 않음 |
| 목표 업무 결과 → 업무 결과 | 목표별 종료와 승인된 내부 반영이 기록되고 대표 업무 종료가 구성됨 | 기록을 확인할 수 없으면 운영 사건을 남기고 실행을 재개하지 않음 |

이 표는 복구 경로의 사용자 관점 전이를 요약한다. 모든 언어 수준 예외 분기를 별도 행으로 열거하지는 않는다. 구현 함수와 시험 증거의 상세 연결은 [추적표](04-implementation-evidence-trace.md)에 둔다.

## 9. 종료 조건
모델의 `candidate_complete`/`hold`/`needs_user` 판단과 외부 효과의 `confirmed`/`failed`/`not_reached`/`unknown` 결과는 별개다. 모델 timeout, 잘못된 응답, Worker 통신 유실, 증명 부족, 권한·동의·실행 기한·대상 버전 불일치는 추가 쓰기 없이 종료한다. 외부 효과가 불명확하면 재실행하지 않는다. 모델이 `hold`를 반환해도 앞선 도구 요청으로 효과가 발생했을 수 있으면 Worker가 별도로 확인한다. 업무 기한 10분과 2분 유예 이후에도 미확인인 효과는 UNKNOWN으로 기록하고 문맥은 복원하지 않는다. 함수와 시험 증거의 대조는 [추적표](04-implementation-evidence-trace.md)에 있다.
