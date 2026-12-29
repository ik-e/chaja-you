# 단일 에이전트 상태 전이 그래프 설계서 — 사용자 검토본

기준 구현 acdf410cc1db2abccd405c3567b98e41eeef00bd, 시험 구현 ddffd7f0be379a2f7935f0e2a38746e406645160, 가이드 5f45ac51257f2111c3293ebcc66c2eca934d05f5. 기존 제출본은 보존한다. 지정 핵심 AI 파일 비교에서 `services/work_recovery.py` 변경을 확인했다. 다른 의존·배포 설정 전체가 두 기준에서 동일하다고 간주하지 않는다.

## 1. 목적과 범위
규칙 기반 외부 업무 실행 중 화면 구조가 달라 첫 시도가 `NOT_REACHED`인 경우에만, 독립 no-effect proof와 재접근/동의/claim 검증을 거쳐 W03가 저장 컨트롤의 제한된 후보 binding을 제시한다. Worker의 code-owned native writer와 독립 readback이 실제 효과를 결정한다. A2·MA는 범위 밖이다. 사용자 요청→업무 수락→첫 시도는 바깥 경계이고, 그래프는 복구 후보 조건 확인부터 final `AttemptEvidence`, per-goal END, work aggregate END/결과 반환까지 다룬다.

## 2. 상태·노드·전이
```mermaid
flowchart TD
 N01[1차 시도 NOT_REACHED 구조 변경] -->|T01 후보 + 독립 no-effect proof| N02{재시도 admission}
 N02 -->|T02 proof·접근·version 검증 및 2차 claim 영속화| N03[Worker staged session 승격]
 N02 -->|T03 미충족/미확인| E01[2차 실행 없이 종료]
 N03 -->|T04| N04{지속 가능}
 N04 -->|T05 통과| N05[런타임 호출]
 N04 -->|T06 불가| E02[hold]
 N05 -->|T07 반환| N06{응답 검증}
 N06 -->|T08 유효| N07{응답 유형}
 N06 -->|T09 실패/비활성| E02
 N07 -->|T10 도구 호출| N08[Broker 처리]
 N08 -->|T11 결과| N09[문맥 갱신]
 N09 -->|T12 반복| N04
 N07 -->|T13 최종 판단| N10{근거 검증}
 N10 -->|T14 통과| E03[판단 반환]
 N10 -->|T15 불일치| E02
 E02 -->|T16| N11{Broker unknown}
 E03 -->|T16| N11
 N11 -->|T17 unknown| E05[unknown]
 N11 -->|T18 확인 가능| N12{Native 실행 조건}
 N12 -->|T19 충족| N13[Native 실행]
 N12 -->|T20 미충족| N14[독립 효과 확인]
 N13 -->|T21 결과| N15{증거 유효}
 N14 -->|T22 결과| N15
 N15 -->|T23 무효/미확인| E05
 N15 -->|T24 유효| E04[AttemptEvidence 반환]
 E04 -->|T26| N16[API effect 검증 및 goal END 기록]
 N16 -->|T27 정상 기록| N17[내부 projection 및 aggregate 결과 구성]
 N17 -->|T28 terminal END commit| E06[work 결과 조회 가능]
 N16 -.->|T29 기록 불확실| E07[WORK_RECORD_UNCONFIRMED]
 N17 -.->|T29 기록 불확실| E07
 N03 -.->|T25 예외| E05
 N05 -.->|T25 예외| E05
 N08 -.->|T25 예외| E05
 N13 -.->|T25 예외| E05
 N14 -.->|T25 예외| E05
```
N01~N17 및 E01~E07은 문서용 식별자이며 코드 enum이 아니다. 이 흐름은 W03 진입 전 1차 외부 시도에서 `reason_code=structure_changed`, `failure_stage=input_element_check`, `effect=not_reached`가 확인되고 Worker가 완전 범위 no-effect proof를 보관한 경우에만 시작한다. T01~T03은 proof·접근성·동의·version·소유권 확인과 2차 claim 기록을 나타낸다. T04부터 Worker 세션 승격과 모델 루프가 이어진다. N04~N10은 AI 판단/도구 루프, N11~N15는 effect evidence 판정, N16~N17은 API persistence/aggregate 결과 경계다. T25는 W03/Worker 실행 예외의 대표 묶음이다. T29는 외부 효과 불명과 구별되는 durable work-record 문제다. S04 만료 업무 봉합은 W03 복원 경로와 별도다.

첫 시도의 proof는 Worker의 same-owner-thread native staging이 만든다. complete before/after snapshot digest 일치, complete scope, effect gate never opened, dispatch count 0 및 exact command digest/claim이 필요하다. API는 이 Worker proof를 다시 검증하고 access를 재조회한 뒤 first claim END와 attempt 2 TASK를 트랜잭션에 기록한다. second call은 consent, live lease, owner, operation, first/second claim chain, no END, goal/reference pin, lesson version을 재검증한 뒤 Worker가 보유한 staged opportunity를 promote한다. 구성할 수 있는 native operation 코드는 Kmong CREATE, HiphoPle CREATE, HiphopPlaya CREATE, Prompie CREATE, Soomgo UPDATE의 reviewed save path다. 실제 플랫폼 활성 상태는 별도며 W03 evidence에서 AWS recovery scope configured는 false다.

## 3. LLM 및 프롬프트 정책
OpenAI Responses API, 시험 모델 gpt-6-luna, strict `agent_w03`, `store=false`, provider tool 없음. 모델은 한 번에 `tool_call` 또는 `final_disposition` 하나만 반환한다. 관측은 신뢰하지 않는 데이터이며 승인된 불투명 ref만 사용한다. 인증값·업무값·원시 DOM·URL은 model payload/tool arguments로 전달하지 않는다. AIRuntime이 입력/출력과 정책/자원 guard를 적용한다. evidence matrix의 호출은 reasoning effort medium, output cap 1500, 최대 3 model turns/2 tool calls 조건이다. 이 campaign 설정을 profile env 또는 배포값으로 단정하지 않는다.

### 공통 런타임 제어
| 단계 | 실제 guard 및 실패 결과 |
|---|---|
| G01 | profile 존재, agent 일치, caller 허용 확인; 실패 `policy_denied/caller_not_allowed` |
| G02 | prerequisite와 trusted transfer consent 확인; consent reader 예외/미허용은 fail-closed |
| G03 | payload safety/secret 검사, profile input schema와 추정 input cap 검사 |
| G04 | 동기 admission: 전역 4, 계정당 1, 예약 token pool 100,000 기본값; 중복 invocation/capacity 거부 |
| G05 | provider dispatch 직전 consent와 deadline 재검사. OpenAI adapter는 단일 Responses 요청, no tools, store=false, strict schema이며 자동 provider retry 없음 |
| G06 | deadline, provider status, output schema, 민감 output 검증; timeout/provider failure/unknown 구분 |
| G07 | 검증된 구조화 응답만 `ok`로 반환. 이 값은 업무 완료 판정이 아니다 |
| G08 | 알려진 usage는 예약 반환, provider outcome/usage 불명은 reserved token을 retained 상태로 보존; 별도 reconcile가 일회 정산 |

**코드와 시험 설정 구분:** `AIRuntime` 기본 admission 값은 위 표와 같고, runtime composition은 별도 override 없이 구성한다. W03 profile의 input/output caps는 `W03_MAX_INPUT_TOKENS`/`W03_MAX_OUTPUT_TOKENS`로 둘 다 지정해야 생성된다. 코드 native staged broker의 `max_calls=8`, second 경로 `max_turns=min(16,max_calls+1)`이므로 해당 경로 상한은 8도구/9턴이다. 이는 전체 업무 write 최대 시도 수(초기+재시도 2회)와 다른 한도다. 증거의 **12-case matrix campaign**은 3 model turns/2 tools 및 1500 output cap으로 실행되었다. service/paired fixtures는 실제 관측 호출·fixture별 집계이고, 그 수치를 matrix campaign config와 동일한 broker 상한으로 일반화하지 않는다. 배포 profile caps, reviewed scopes, key, budget env 상태는 evidence에 확인되지 않는다.

`OpenAICostBudget`은 개발 호출 gate가 활성화된 경우 모델 `gpt-6-luna`, 월 $20/중단 $18, input/output 32768/2048 hard cap, 고정 ledger 경로 조건을 강제한다. 캠페인 evidence의 $1 test cap/추정 사용량은 코드 gate 및 별도 campaign budget wrapper와 구분한다. 배포 env 상태와 실제 invoice는 확인되지 않았다.

## 4. CoT·ReAct 매핑
판단(N05)→행동 요청(N07)→독립 관측/검증(N08)→피드백(N09)→후속 판단. 내부 추론 원문이 아니라 구조화된 결정과 도구 결과만 증빙한다. ambiguous 시험에서 observe→preflight_rejected→needs_user가 관찰되었다.

## 5. Tool 선택 및 재추론
| 도구 | 입력 계약 | 선택/차단 조건 | 출력 계약 |
|---|---|---|---|
| `navigate` | `page_ref` | `approved_scope.pages` 내 페이지. Worker host가 pinned URL만 사용 | `execution_status`, `tool_action_effect=not_reached`; 성공 시 현재 페이지 갱신, 관측/연결 폐기 |
| `observe` | `page_ref`, `scope_ref` | 현재 승인 페이지와 `observation_scopes`에 있는 범위. Host는 지정 scope에서 최대 64개 제한 사실만 반환 | 제한된 `elements`와 `evidence_refs`, 효과는 `not_reached`; 새 관측은 이전 관측/연결 폐기 |
| `propose_runtime_binding` | `semantic_ref`, `observed_element_ref`, 정확한 `evidence_refs` | 관측 element가 현재 page에 있고 visible이며 host가 semantic uniqueness를 재검증해야 함 | 완료 시 불투명 `runtime_binding_ref`; 효과는 `not_reached` |
| `click` | `page_ref`, action 또는 binding ref | action/page 승인 scope와 host preflight. staged native continuation에서는 금지 | 범용 broker는 HostResult를 전달; native 후보 경로에서 호출하면 `native_candidate_only`/`not_reached` |
| `fill` | `page_ref`, field 또는 binding ref, `approved_value_ref` | 승인 value ref만 허용; raw 업무값/임의 값 입력 불가. staged native continuation에서는 금지 | 범용 broker HostResult; native 후보 경로는 `native_candidate_only`/`not_reached` |
| `select_option` | `page_ref`, field 또는 binding ref, `approved_option_ref` | 승인 option ref만 허용. staged native continuation에서는 금지 | 범용 broker HostResult; native 후보 경로는 `native_candidate_only`/`not_reached` |

모든 호출 응답은 `invocation_id`, `tool_call_id`, `execution_status`(completed/not_reached/failed/unknown), `tool_action_effect`(confirmed/failed/not_reached/unknown), 시간, evidence ref, 허용된 `bounded_projection`만 가진다. strict schema는 추가 필드를 거부한다. staged native recovery에서 모델이 할 수 있는 것은 navigate/observe/binding 제안까지다. 실제 submit은 모델 도구 호출이 아니라 Worker의 trusted native plan이 처리한다.

Worker `ToolBroker`는 스키마, 호출 ID, active callback, deadline, max_calls, page/scope/action/field/value 범위를 검사하고 Host preflight 직후 active를 재검사한다. 동일 ID/동일 요청은 캐시 결과, ID 충돌은 `tool_call_id_conflict`. binding 실패는 `binding_unverified`/`binding_scope_mismatch`, 범위·승인값 오류는 `scope_or_value_mismatch`, preflight 거절은 `preflight_rejected`, consumed mutation 중복은 `action_already_dispatched`. Host 예외나 invalid result는 `host_result_unconfirmed`로 unknown 및 이후 loop 중단한다. read 도구가 효과를 보고하면 `read_effect_unconfirmed`로 unknown이다. API `RemoteToolBroker`는 Worker 결과 schema·invocation/tool ID·scope/evidence 범위를 검증하며 브라우저 authority는 Worker에만 있다. IPC 응답 유실은 재호출하지 않고 `worker_result_unconfirmed` unknown 처리한다.

## 6. 메모리 및 체크포인트
`run_recovery`의 `prior_tool_calls`/`tool_results`는 함수 로컬 배열로 시작하며 해당 루프 동안 다음 model turn 입력에만 누적한다. Broker `observations`, `bindings`, completed call cache, consumed mutation set, `unknown`, `partial_effect`, current page는 Worker 프로세스의 `ToolBroker` 메모리다. `RecoverySessions`는 account/platform/work/claim/invocation key, exact Playwright context/thread, staged proof, broker, finisher/native callback을 process-local로 보유한다. registration/promote/step/finish/native는 같은 owner thread/context를 다시 확인하고, promote/finish/native는 권한을 한 번 소비하도록 제거한다. native staged candidate deadline은 생성 시 90초, 업무 lease와 Worker deadline 중 더 짧은 한도를 따른다. 만료/close/revoke/account end에서 세션과 staged entry를 제거한다. process restart 시 세션 재구성/모델 대화 재개는 없다.

Provider request는 `store=false`; AI transcript/checkpoint를 DB에 영속화하지 않는다. 내구 기록은 API의 Operations REQUEST/TASK/END: attempt 1 claim, 검증된 no-effect proof가 포함된 첫 END, attempt 2 claim, 최종 외부 effect/result END 및 aggregate END다. 별도 `OpenAICostBudget` ledger는 비용·usage·reservation만 기록한다. S04 interrupted-work sweeper는 기본 60초 간격, 10분 `WORK_DEADLINE` 및 미완료 effect claim의 추가 2분 settle grace 이후 unresolved effect를 UNKNOWN으로 봉합하고 incident를 낸다. S04는 W03 context 복원이나 업무 재실행이 아니다. 상세 claim별 DB schema/type을 이 문서의 AI State와 동일시하지 않는다.

## 7. State 정의
| 필드 | 타입/초기값 | 읽기/쓰기 |
|---|---|---|
| invocation_id, work_ref, goal_ref, target_ref | 참조 문자열/호출자 | N03 생성, N05 읽기 |
| operation | CREATE/UPDATE/DELETE | N03/N05 |
| error.reason_code/phase/effect_state | structure_changed/input_element_check/not_reached | N03/N05 |
| reference.row_ref/version/digest | 참조/양의 정수/해시 | N03/N05 |
| approved_scope.pages | 참조 배열 | N03/N08 |
| approved_scope.observation_scopes | page_ref, scope_refs 배열 | N03/N08 |
| approved_scope.actions | action_ref,page_ref 배열 | N03/N08 |
| approved_scope.fields | field_ref,page_ref,approved_value_refs,approved_option_refs 배열 | N03/N08 |
| current_page_ref | 문자열 또는 null | N08 갱신/N05 읽기 |
| observation | 최대 64 요소 | N08 갱신/N05 읽기 |
| observation 요소 | element_ref,evidence_ref,page_ref,role,label,control_type 문자열; visible,enabled boolean | N08/N05 |
| limits.allowed_tools | 문자열 배열 | N03/N05 |
| limits.deadline | ISO datetime | N04/N05 |
| limits.remaining_turns/remaining_tools | 정수 | N04/N05 |
| prior_tool_calls/tool_results | 배열, 초기 [] | N09 추가/N05 읽기 |
| tool_results 요소 | invocation_id,tool_call_id,execution_status,tool_action_effect,observed_at,evidence_refs,bounded_projection | N08/N09 |
| bounded_projection | reason_code/runtime_binding_ref/elements 선택 필드 | N08/N05 |
| calls | int=0 | N08 증가 |
| unknown/partial_effect | bool=false | N08 갱신/N04,N11 읽기 |
| observations/bindings/completed | dict={} | N08 갱신 |
| consumed/evidence | set={} | N08 갱신/N10 읽기 |
| candidate_only | bool=false 기본값 | Worker 정책 설정 |
bindings, consumed, candidate_only는 Worker 측 상태이며 API mirror에 동일 필드가 있다고 가정하지 않는다.

이 표는 모델 input projection과 Worker broker 내부 필드를 분리해 읽는다. 입력 schema는 `recovery_profile`에서 `additionalProperties=false`, ref pattern 1~128, evidence/ref 배열 최대 32, `observation` 최대 64, `prior_tool_calls`/`tool_results` 최대 16으로 제한한다. `error`는 구조 변경/input_element_check/not_reached 상수이고 `reference.version>=1`; output `decision`은 tool_call 또는 final_disposition 중 하나다. worker-only fields: `bindings`, `completed`, `consumed`, `candidate_only`, `unknown`, `partial_effect`, `calls`; API remote mirror에는 일부만 있다. DB Operations claim/version/state는 이 transient State가 아니다. 코드와 7절의 나머지 필드/초기값은 설명용 projection이므로 정확 저장 스키마를 뜻하지 않는다.

### 전체 모델 입력·출력 contract

| 필드 | 타입·초기/제약 | 생성·읽기·쓰기 주체 |
|---|---|---|
| input `invocation_id`, `work_ref`, `goal_ref`, `target_ref` | required opaque ref string, `[A-Za-z0-9_.:-]{1,128}`; recovery invocation마다 생성 | API/Worker composition 생성; runtime/model input 읽음 |
| `operation` | required enum CREATE/UPDATE/DELETE | code가 `WriteCommand.purpose`에서 생성; profile schema 검사 |
| `error` | required object, `structure_changed`, `input_element_check`, `not_reached` const | first attempt/validated proof가 만든 고정 code projection |
| `reference` | `row_ref` ref, `version` integer≥1, `digest` 64-hex(+optional sha256 prefix) | API pin에서 생성, model input only |
| `approved_scope` | required pages/ref arrays; actions/fields typed mapping의 array projection | Worker staged native candidate에서 scope를 만들고 API가 projection, model은 읽기 |
| `current_page_ref` | ref 또는 null; 생성 시 broker의 current page( native 경로 시작은 `form`) | Worker Broker 소유, API mirror projection, 각 tool 결과 후 갱신 |
| `observation` | required array, element schema, max 64; 처음 비어 있거나 scoped snapshot | Worker Host→Broker 작성, API RemoteBroker 검증/투영, next model turn 읽음 |
| `limits` | required: allowed_tools enum array, ISO datetime deadline, remaining_turns 1..16, remaining_tools 0..16 | code가 매 turn 재작성, model은 읽기만 |
| `prior_tool_calls`, `tool_results` | required arrays, each max 16; `run_recovery` entry에서 `[]` | API loop가 매 응답/Worker 결과 후에만 append; loop 끝나면 ephemeral |
| output `decision` | strict union: `{tool_call}` xor `{final_disposition}` | provider structured output, AIRuntime + TURN_SCHEMA 검증 |
| `tool_call` | call ID ref, enum tool name, tool별 required typed ref arguments, no extra props | model 생성, Broker schema/active/deadline/call budget/scope로 재검증 |
| `final_disposition` | enum `needs_user`/`hold`/`candidate_complete`, `evidence_refs`와 `unresolved` ref arrays max32 | model 생성, `evidence_refs`가 Broker evidence set의 subset인지 code 검사 |
| Worker internal Broker/session | calls=0, unknown=false, partial_effect=false, observation/binding/completed/consumed empty; candidate_only defaults false but native build explicitly true | Worker thread mutates; API RemoteBroker has separate mirror/counter/cache; neither is DB state |

`candidate_only`가 true인 staged native session에서는 `click`/`fill`/`select_option` 요청을 Broker가 `native_candidate_only`로 거부한다. `native_continuation`은 `navigate`/`observe`/`propose_runtime_binding`만 model에 허용한다. 입력/출력 JSON schema가 구현 source of truth다. 이 문서 표는 그 contract의 구조 요약이며 각 schema object의 완전한 JSON 사본은 아니다.

## 8. 노드 및 전이
| ID | 전이 | 조건/구현 |
|---|---|---|
| T01 | N01→N02 | 1차 structure_changed/input_element_check/NOT_REACHED와 Worker의 독립 no-effect proof가 모두 확인 |
| T02 | N02→N03 | API가 proof·재접근·동의·version을 확인하고 1차 END와 attempt_no=2 claim을 원자적으로 기록; Worker가 보관한 세션 승격 |
| T03 | N02→E01 | proof, 접근/동의, lease, ownership 또는 version 불충족이면 재실행하지 않음. claim transaction uncertainty는 durable work-record issue이며 second effect dispatch가 아니다 |
| T04 | N03→N04 | `promote_recovery`가 동일 Worker context/thread의 staged 세션을 소비해 scoped broker 구성 |
| T05 | N04→N05 | 활성·기한·턴·unknown 검사 통과 |
| T06 | N04→E02 | 지속 불가 |
| T07 | N05→N06 | AIRuntime.invoke 반환 |
| T08 | N06→N07 | status ok 및 TURN_SCHEMA 유효 |
| T09 | N06→E02 | 실패 또는 비활성 |
| T10 | N07→N08 | tool_call |
| T11 | N08→N09 | Broker 결과 |
| T12 | N09→N04 | 문맥 누적 |
| T13 | N07→N10 | final_disposition |
| T14 | N10→E03 | 근거 부분집합 |
| T15 | N10→E02 | 근거 불일치 |
| T16 | E02/E03→N11 | execute_recovery_attempt |
| T17 | N11→E05 | broker.unknown |
| T18 | N11→N12 | unknown 아님 |
| T19 | N12→N13 | native_execute 존재, candidate_complete, 부분효과 없음, 활성, 기한 내 |
| T20 | N12→N14 | 그 외 |
| T21 | N13→N15 | native 결과 |
| T22 | N14→N15 | verify_attempt 결과 |
| T23 | N15→E05 | 타입/claim 불일치 또는 독립 확인 경로에서 부분효과 미확인 |
| T24 | N15→E04 | Worker 반환 AttemptEvidence type/claim 일치, partial effect이면 independently confirmed 필요 |
| T25 | N03/N05/N08/N13/N14→E05 | Worker promotion 이후 모델·tool·native·independent verification 예외/유실은 effect UNKNOWN (대표 경로) |
| T26 | E04→N16 | API `verify_effect`에서 claim/url/expected effects를 검사하고 per-goal END 저장 |
| T27 | N16→N17 | 정상 durable goal END; confirmed만 승인 version/value 확인 후 internal lesson projection 적용 |
| T28 | N17→E06 | representative/aggregate END commit; accepted work 결과는 API 조회로 제공 |
| T29 | N16/N17→E07 | DB 기록/재조정 불확실; WORK_RECORD_UNCONFIRMED 경계, 외부 command replay 금지 |
구현 위치: product/lesson-registration-next/backend/app/ai/work_recovery.py, ai/runtime.py, services/operations/recovery_execution.py, adapters/openai_model.py, adapters/browser/recovery_host.py, adapters/browser/native_recovery.py.

## 9. 종료 조건
AI disposition(`candidate_complete`/`hold`/`needs_user`)과 `AttemptEvidence.effect`(`confirmed`/`failed`/`not_reached`/`unknown`)은 별개다. 모델/Worker 문제의 timeout, malformed output, worker IPC 유실, no-effect proof 불충분, claim/version/consent/lease 불일치는 재시도하지 않고 안전 종료한다. 첫 외부 attempt+추가 attempt 최대 2회이며 추가 attempt는 정확한 complete no-effect proof와 다시 검증된 durable claim이 있을 때만 가능하다. effect가 UNKNOWN이면 절대 재실행하지 않는다. AI가 `hold`를 반환해도 이전 tool effect 가능성이 있으면 Worker independent readback은 실행된다. S04 expired-work reconciliation은 WORK_DEADLINE 10분 이후 unfinished effect의 settle grace 2분이 지나면 UNKNOWN END/incident를 기록하지만 browser/model context는 복원하지 않는다. API/Worker 내부 분기 대조는 [추적표](04-implementation-evidence-trace.md)에 기록했다.
