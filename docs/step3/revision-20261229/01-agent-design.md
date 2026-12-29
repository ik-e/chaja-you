# 단일 에이전트 상태 전이 그래프 설계서 — 사용자 검토본

기준 구현 acdf410cc1db2abccd405c3567b98e41eeef00bd, 시험 ddffd7f0be379a2f7935f0e2a38746e406645160, 가이드 5f45ac51. 기존 제출본 보존. 핵심 AI 파일 6개 blob 동일 확인; 전체 의존성 및 배포 설정 동일성 미확인.

## 1. 목적과 범위
W03 화면 구조 변경 복구 후보 생성. 규칙 기반 업무 실행이 우선이며 AI는 외부 효과 미발생 증명 및 적격성 확인 후 제한된 후보를 제안한다. 업무 성공 판정은 독립 코드가 수행한다. A2 및 MA는 본 범위 제외.

## 2. 상태·노드·전이
```mermaid
flowchart TD
 N01[복구 요청] -->|T01| N02{적격성}
 N02 -->|T02 적격| N03[문맥 구성]
 N02 -->|T03 부적격| E01[복구 미진입]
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
 N02 -.->|T25 예외| E05
 N03 -.->|T25 예외| E05
 N05 -.->|T25 예외| E05
 N08 -.->|T25 예외| E05
 N13 -.->|T25 예외| E05
 N14 -.->|T25 예외| E05
```
N01~N15 및 E01~E05는 문서용 식별자이며 코드 enum이 아니다. N03~N10은 AI 판단/도구 루프, N11 이후는 업무 효과 판정 경계다. admitted 내부 조회 예외는 부적격으로 처리한다. 적격 판정 이후 승격·문맥 구성·실행 예외는 `second` 또는 `execute_recovery_attempt` 경로에서 unknown으로 처리한다. T25는 여러 지점의 대표 예외 묶음이며 개별 예외를 한 간선으로 구현했다는 뜻은 아니다. T16은 AI 결과 반환에서 업무 실행기로 넘어가는 추상 경계다.

## 3. LLM 및 프롬프트 정책
OpenAI Responses API, 시험 모델 gpt-6-luna, strict agent_w03, store=false, 공급자 도구 없음. 모델은 한 번에 tool_call 또는 final_disposition 하나만 반환한다. 관측은 신뢰하지 않는 데이터이며 승인된 불투명 참조만 사용한다. 인증값·업무값·원시 DOM·URL을 추론하거나 제공하지 않는다. AIRuntime이 입력·출력 및 정책·자원 제한을 검사한다. 시험 설정 medium, 최대 출력 1500 토큰, 3턴/2도구; 운영 설정값으로 단정하지 않는다.

### 공통 런타임 제어
| 단계 | 책임 |
|---|---|
| G01 | 프로필 및 호출자 허용 검사 |
| G02 | 선행 조건 및 AI 전송 동의 |
| G03 | 입력 스키마·안전성·보수적 크기 제한 |
| G04 | 동시 실행·토큰 예약·중복 호출 제한 |
| G05 | 공급자 호출 직전 동의·기한 재검사 |
| G06 | 응답 상태·기한·스키마·민감 정보 검증 |
| G07 | 후보 결과 반환 |
| G08 | 자원 반환 또는 불확실 예약 유지 |

코드 기본값과 실제 배포 설정은 구분한다. second의 모델 턴 상한은 min(16, broker.max_calls + 1)이다. 기한은 Worker 기한과 업무 lease 기한 중 이른 값이다.

## 4. CoT·ReAct 매핑
판단(N05)→행동 요청(N07)→독립 관측/검증(N08)→피드백(N09)→후속 판단. 내부 추론 원문이 아니라 구조화된 결정과 도구 결과만 증빙한다. ambiguous 시험에서 observe→preflight_rejected→needs_user가 관찰되었다.

## 5. Tool 선택 및 재추론
| 도구 | 조건 | 결과 |
|---|---|---|
| navigate | 승인 페이지 | 페이지 상태 갱신 |
| observe | 현재 페이지 및 승인 영역 | 제한된 요소·근거 |
| propose_runtime_binding | 의미·관측·근거 일치 및 host 검증 | runtime_binding_ref |
| click/fill/select_option | 일반 계약에 존재, 후보 전용 경로 차단 | native_candidate_only |

Broker는 스키마, 호출 ID, 활성 상태, 기한, 한도, 범위를 검사한다. 동일 ID/동일 요청은 기존 결과, 충돌은 tool_call_id_conflict. 연결 검증 실패는 binding_unverified, 범위 오류는 binding_scope_mismatch 또는 scope_or_value_mismatch, 사전 검사 실패는 preflight_rejected. 중복 변경은 action_already_dispatched. 응답 유실/검증 불능은 host_result_unconfirmed 또는 worker_result_unconfirmed로 unknown 설정. 관측에서 효과 발생은 read_effect_unconfirmed. 일반 거절은 피드백으로 반환하며 unknown이면 다음 반복을 금지한다. API RemoteToolBroker는 Worker 결과의 ID·스키마·관측 범위를 검증하며 브라우저 권한을 소유하지 않는다.

## 6. 메모리 및 체크포인트
prior_tool_calls, tool_results, observations, bindings는 실행 중 메모리다. 매 모델 호출마다 문맥 재구성. 페이지 이동·새 관측 시 기존 관측/연결을 무효화한다. 공급자 대화 저장 비활성화. 확인된 루프에 장기 AI 메모리나 영속 체크포인트 없음. DB 업무 기록과 S04 중단 업무 정리는 별도이며 모델 대화 재개가 아니다. 전체 로그 보존·폐기 정책은 추가 확인 대상.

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

## 8. 노드 및 전이
| ID | 전이 | 조건/구현 |
|---|---|---|
| T01 | N01→N02 | second/admitted |
| T02 | N02→N03 | 적격 |
| T03 | N02→E01 | 부적격 |
| T04 | N03→N04 | run_recovery 문맥 구성 |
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
| T24 | N15→E04 | 유효 증거 |
| T25 | N02/N03/N05/N08/N13/N14→E05 | 적격 판정 이후 승격·실행 예외 (대표 경로) |
구현 위치: product/lesson-registration-next/backend/app/ai/work_recovery.py, ai/runtime.py, services/operations/recovery_execution.py, adapters/openai_model.py, adapters/browser/recovery_host.py, adapters/browser/native_recovery.py.

## 9. 종료 조건
AI 판단 candidate_complete/hold/needs_user와 업무 효과 confirmed/failed/not_reached/unknown은 별개다. 모델 턴·도구 한도 코드 허용 범위 1~16, 시험 3/2. 최초 외부 시도 포함 최대 2회, 미발생 증명 없이 재시도 금지. unknown은 재실행 금지. 시험 대응은 동봉 결과서 참조. 런타임 자원 분기 및 Worker 내부 전이 전수 검증은 미완료.
