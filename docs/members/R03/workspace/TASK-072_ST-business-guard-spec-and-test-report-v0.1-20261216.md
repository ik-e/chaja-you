# R03 TASK-072 — ST-01~ST-25 전문 AI 업무별 Guard 논리 명세 및 테스트 v0.1

- 작성일: 2026-12-16
- 상태: 25개 전이 논리 입력 계약 초안 및 결정적 단위 테스트 통과 / R01·R04·R05 wire 계약과 실제 adapter 검증 대기
- 기준: v0.7 전이 원장 blob `607f3a32219cf82882709073c64797112a0f8a56`
- 범위: 전문 AI 예외 흐름 ST-01~ST-25의 조건별 최소 판정 fact, 추가 필수 guard 및 부정 입력 검증
- 제한: 실제 LLM/브라우저/R05 API/DB/외부 플랫폼 호출 없음

## 1. 설계 원칙

v0.7의 ST 전이 ID·조건 코드·목적지를 변경하지 않는다. 본 문서의 fact 이름은 논리 테스트 입력이며 R01 DB 컬럼, R04 PlanItem 필드, R05 API payload의 실제 wire 필드명이 아니다.

각 ST 전이는 아래 두 층을 확인한다.
1. 전이 조건에 대응하는 업무 결과 fact.
2. 승인·incident·scope·plan·pins·claim·send phase·effect verification·stop/budget·handoff 등 위험별 추가 guard.

필수 fact 누락, UNKNOWN, scope mismatch 또는 권한 미확정은 fail-closed다.

## 2. ST 전이별 기본 판정 fact

| ID | 원본 조건 코드 | 논리 fact | 기대 값 |
|---|---|---|---|
| ST-01 | TRIGGER_VALID_AND_DISTINCT_OR_RESUMABLE_WORK | trigger_state | VALID_DISTINCT_OR_RESUMABLE |
| ST-02 | INVALID_STALE_OR_DUPLICATE_WORK | trigger_state | INVALID_STALE_OR_DUPLICATE |
| ST-03 | DIAGNOSIS_ALLOWED | diagnosis_state | ALLOWED |
| ST-04 | STOP_NO_POLICY_OR_BUDGET | diagnosis_state | STOP_NO_POLICY_OR_BUDGET |
| ST-05 | APPROVED_WORK_CONTEXT_READY_NOT_STARTED | work_context_state | APPROVED_READY_NOT_STARTED |
| ST-06 | DIAGNOSTIC_ONLY | work_context_state | DIAGNOSTIC_ONLY |
| ST-07 | NO_APPROVAL_OR_INPUT_OR_UNSAFE_CONTEXT | work_context_state | NO_APPROVAL_INPUT_OR_UNSAFE |
| ST-08 | PLAN_PROPOSED | plan_state | PROPOSED |
| ST-09 | FORMAT_OR_READ_RETRY_ALLOWED | retry_state | FORMAT_OR_READ_RETRY_ALLOWED |
| ST-10 | NO_SAFE_PLAN_OR_LIMIT | plan_state | NO_SAFE_PLAN_OR_LIMIT |
| ST-11 | APPROVED_MODE_PLAN_AND_EXECUTION_AUTHORIZED | execution_gate_state | APPROVED_MODE_PLAN_AND_EXECUTION_AUTHORIZED |
| ST-12 | PLAN_NEEDS_NEW_APPROVAL_OR_DENIED_OR_MODE_UNKNOWN | execution_gate_state | NEEDS_NEW_APPROVAL_DENIED_OR_MODE_UNKNOWN |
| ST-13 | DIAGNOSTIC_ONLY_COMPLETED | execution_gate_state | DIAGNOSTIC_ONLY_COMPLETED |
| ST-14 | EXECUTION_CLAIMED_AND_RESULT_RECEIVED | dispatch_state | CLAIMED_AND_RESULT_RECEIVED |
| ST-15 | SENT_OR_SEND_UNKNOWN_EFFECT_RECONCILE | dispatch_state | SENT_OR_SEND_UNKNOWN_RECONCILE |
| ST-16 | NOT_SENT_CONFIRMED_AND_BLOCKED | dispatch_state | NOT_SENT_CONFIRMED_BLOCKED |
| ST-17 | VERIFIED_SUCCESS | effect_state | VERIFIED_SUCCESS |
| ST-18 | CONFIRMED_NO_EFFECT | effect_state | CONFIRMED_NO_EFFECT |
| ST-19 | UNKNOWN_EFFECT | effect_state | UNKNOWN_EFFECT |
| ST-20 | FINAL_OUTCOME_RECORDED | finalization_state | FINAL_OUTCOME_RECORDED |
| ST-21 | REPORT_OR_DELIVERY_UNCONFIRMED | finalization_state | REPORT_OR_DELIVERY_UNCONFIRMED |
| ST-22 | PARTIAL_EFFECT_CONFIRMED | effect_state | PARTIAL_EFFECT_CONFIRMED |
| ST-23 | PRIOR_VERIFIED_RESULT_AVAILABLE | prior_work_state | PRIOR_VERIFIED_RESULT_AVAILABLE |
| ST-24 | PRIOR_STARTED_OR_UNKNOWN_AUTHORIZED_READ_ONLY | prior_work_state | PRIOR_STARTED_OR_UNKNOWN_READ_ONLY |
| ST-25 | NOT_ATTEMPTED_CONFIRMED | effect_state | NOT_ATTEMPTED_CONFIRMED |

## 3. 추가 필수 Guard

- ST-01/02: incident dedup과 goal claim dedup을 별개로 확인한다. 중복 work의 기존 결과를 확인하지 못하면 새 실행하지 않고 보류한다. 동일 incident 안의 별도 승인 work를 일괄 차단하지 않는다.
- ST-03/04: 진단 정책·incident·동일 영향 scope·stop/budget을 확인한다. 정책/예산이 없으면 신규 AI 행동을 중지하고 운영자 인계한다.
- ST-05~07: 승인된 account/goal, 미시작 상태, 최신 pins를 확인한다. DIAGNOSTIC_ONLY는 work 생성과 외부 write가 금지된다. 승인/입력/안전 맥락이 없으면 새 실행을 차단한다.
- ST-08~10: 계획은 순서·근거·불확실성을 포함해야 하며 target/value를 창작하지 않는다. 형식/읽기 재시도만 허용된 예산·중단 조건 내에서 제한한다. 안전 계획이 없으면 외부 write 없이 인계한다.
- ST-11~13: ST-11은 승인, goal, plan, pins, claim, stop/budget 및 별도 예외 정책 승인이 모두 있어야 한다. 예외 정책은 공동 승인 전 비활성이다. DIAGNOSTIC_ONLY 완료는 S08로 종료하며 실행 dispatch 금지. 모드가 불명확하면 ST-12.
- ST-14~16: R05 소유의 claim과 durable send 상태를 기준으로 한다. SENT/SEND_UNKNOWN은 동일 write 재실행 금지 및 read-only reconcile. NOT_SENT_CONFIRMED는 실제 미전송이 확인된 경우에만 인정.
- ST-17~19/22/25: 외부 효과는 R05만 판정한다. 정확 대상·기대 효과·신선한 증거가 필요하다. UNKNOWN_EFFECT는 성공으로 승격하지 않는다. PARTIAL_EFFECT는 확인된/미확인 범위를 분리하고 동일 write 재시도 금지. NOT_ATTEMPTED는 미전송 증거가 있어야 한다.
- ST-20/21: 업무 결과·비용·카운터·알림 전달 상태를 별도로 기록한다. 알림 실패가 외부 효과를 덮어쓰지 않고 incident 종료와 work 종료도 분리한다.
- ST-23/24: 기존 VERIFIED 결과는 authoritative 결과 참조로 반환하며 새 write 금지. STARTED/UNKNOWN은 유효 claim/attempt, 정확 대상, 승인된 read-only 권한이 있을 때만 S07에서 효과 확인한다. 읽기 권한이 없으면 S08 인계.
  
## 4. 실행 결과

격리된 Python 3 표준 라이브러리 unittest로 실행했다.

| 테스트 | 결과 |
|---|---:|
| 25개 전이 정상 fact | 25/25 |
| 필수 primary fact 누락 거부 | 25/25 |
| 추가 Guard 개별 위반 거부 | 83/83 |
| DIAGNOSTIC_ONLY 외부 dispatch 금지 | 통과 |
| SEND_UNKNOWN 동일 write 재시도 금지 | 통과 |
| UNKNOWN_EFFECT 성공 승격 금지 | 통과 |
| 알림/운영자 ACK를 실행 승인으로 오인 금지 | 통과 |
| 기존 VERIFIED 결과 반환 시 새 write 금지 | 통과 |

총 8개 unittest 테스트 메서드 통과. 각 테스트 내부에서 모든 전이 및 개별 추가 guard를 반복 검사한다.

## 5. 미확정 및 다음 단계

- fact 명칭/타입은 논리 테스트 계약이며 R05 실제 payload가 아니다.
- ST-01/02의 incident dedup과 goal claim의 authoritative owner/API는 R01/R05 확인 필요.
- ST-05/11의 사용자 승인·계정·goal·PlanItem·pins는 R01/R04/R05 연결 필요.
- ST-14~25의 claim/send/effect/partial result는 R05의 실제 실행 계약 필요.
- 예외 실행 정책은 공동 승인 전 비활성 상태를 유지한다.
- timeout, crash/restart, concurrent claim, send unknown, effect reconciliation의 stateful 테스트는 별도 필요.
- v0.7 원본 ST-01~25의 NOT_RUN 표기는 변경하지 않는다.
- v0.8 확정은 보류한다.

## 6. 적용 경계

- v0.7 변경: 없음.
- 실제 AI/브라우저/R05 API/DB/외부 플랫폼 실행: 없음.
- DB write / 외부 write: 0회.
- 본 테스트 통과는 논리 fact evaluator의 단위 검증이며 실제 specialist workflow 통합 통과가 아니다.
