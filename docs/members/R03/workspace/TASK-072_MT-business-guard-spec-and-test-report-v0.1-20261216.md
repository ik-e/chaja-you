# R03 TASK-072 — MT-01~MT-60 업무별 Guard 논리 명세 및 테스트 v0.1

- 작성일: 2026-12-16
- 상태: 60개 전이의 논리 입력 계약 초안 및 결정적 단위 테스트 통과 / R01·R04·R05 wire 계약 및 실제 adapter 검증 대기
- 기준: v0.7 전이 원장 blob `607f3a32219cf82882709073c64797112a0f8a56`
- 범위: MT-01~MT-60의 조건별 최소 판정 fact, 위험 전이의 추가 필수 guard, 부정 입력 검증
- 제한: DB/API/브라우저/실제 AI/외부 플랫폼 호출 없음

## 1. 설계 원칙

v0.7의 조건 코드와 목적지를 바꾸지 않는다. 본 문서에서 제안하는 fact 이름은 **논리 테스트 입력**이며 R01 DB 컬럼, API 필드, R04 binding 또는 R05 payload의 실제 필드명이 아니다.

각 MT 전이는 아래 두 층을 검사한다.
1. 전이 조건에 대응하는 업무 결과 fact가 기대 상태인지.
2. 전이 위험에 따라 freshness, evidence, authorization, attempt, active/consumer/health/admission, no-retry, incident 등 추가 guard가 충족되는지.

조건 fact만 일치해도 추가 guard가 필요한 전이는 통과하지 않는다. 필수 fact가 누락되거나 UNKNOWN이면 fail-closed 처리한다.

## 2. 60개 전이별 기본 판정 fact

| ID | 조건 코드 | 논리 fact | 기대 값 |
|---|---|---|---|

| MT-01 | BASE_READY | base_state | READY |
| MT-02 | BASE_MISSING_OR_INVALID | base_state | MISSING_OR_INVALID |
| MT-03 | READ_FAILED_OR_UNAUTHORIZED | read_state | FAILED_OR_UNAUTHORIZED |
| MT-04 | OBSERVATION_WITH_USABLE_EVIDENCE | observation_state | USABLE_EVIDENCE |
| MT-05 | TRANSIENT_READ_AND_RETRY_ALLOWED | retry_state | TRANSIENT_ALLOWED |
| MT-06 | NO_USABLE_EVIDENCE_OR_ACCESS_DENIED | observation_state | NO_EVIDENCE_OR_ACCESS_DENIED |
| MT-07 | RETRY_EXHAUSTED | retry_state | EXHAUSTED |
| MT-08 | PROJECTION_READY | projection_state | READY |
| MT-09 | MEANING_UNCERTAIN_EVIDENCE_SUFFICIENT | mapping_state | UNCERTAIN_EVIDENCE_SUFFICIENT |
| MT-10 | INSUFFICIENT_OR_UNMAPPABLE | mapping_state | INSUFFICIENT_OR_UNMAPPABLE |
| MT-11 | PROPOSAL_CODE_VERIFIED | llm_proposal_state | CODE_VERIFIED |
| MT-12 | FORMAT_ERROR_RETRY_ALLOWED | llm_format_state | RETRY_ALLOWED |
| MT-13 | UNVERIFIED_OR_LIMIT | llm_proposal_state | UNVERIFIED_OR_LIMIT |
| MT-14 | NO_CHANGE | diff_state | NO_CHANGE |
| MT-15 | CHANGED | diff_state | CHANGED |
| MT-16 | UNKNOWN_OR_PARTIAL | diff_state | UNKNOWN_OR_PARTIAL |
| MT-17 | DRAFT_READY | merge_state | DRAFT_READY |
| MT-18 | MERGE_FAILED_OR_UNSAFE | merge_state | FAILED_OR_UNSAFE |
| MT-19 | VALID_AND_CONTRACT_READY | validation_state | VALID_AND_CONTRACT_READY |
| MT-20 | INVALID_OR_NEEDS_REVIEW | validation_state | INVALID_OR_NEEDS_REVIEW |
| MT-21 | STALE_BASE_OR_CONTRACT_UNREADY | freshness_contract_state | STALE_OR_UNREADY |
| MT-22 | FRESH_AND_POLICY_READY | save_preflight_state | FRESH_AND_POLICY_READY |
| MT-23 | STALE_OR_DENIED | save_preflight_state | STALE_OR_DENIED |
| MT-24 | SAVED | save_state | SAVED |
| MT-25 | SAVE_FAILED_CONFIRMED | save_state | FAILED_CONFIRMED |
| MT-26 | SAVE_UNKNOWN | save_state | UNKNOWN |
| MT-27 | COMMITTED_SNAPSHOT_CONFIRMED | snapshot_lookup_state | COMMITTED_CONFIRMED |
| MT-28 | NOT_COMMITTED_CONFIRMED | snapshot_lookup_state | NOT_COMMITTED_CONFIRMED |
| MT-29 | STILL_UNKNOWN_RECHECK_ALLOWED | snapshot_lookup_state | UNKNOWN_RECHECK_ALLOWED |
| MT-30 | UNKNOWN_LIMIT_OR_CONFLICT | snapshot_lookup_state | UNKNOWN_LIMIT_OR_CONFLICT |
| MT-31 | PREFLIGHT_PASS | preflight_state | PASS |
| MT-32 | PREFLIGHT_FAIL | preflight_state | FAIL |
| MT-33 | PREFLIGHT_UNKNOWN_OR_STALE | preflight_state | UNKNOWN_OR_STALE |
| MT-34 | SWITCH_CONFIRMED | switch_state | CONFIRMED |
| MT-35 | SWITCH_FAILED_CONFIRMED | switch_state | FAILED_CONFIRMED |
| MT-36 | SWITCH_UNKNOWN | switch_state | UNKNOWN |
| MT-37 | CAS_CONFLICT | switch_state | CAS_CONFLICT |
| MT-38 | ACTIVE_HEALTH_AND_GATE_OPEN | activation_assessment | ACTIVE_HEALTH_GATE_OPEN |
| MT-39 | SWITCH_OR_USE_FAIL_CONFIRMED | activation_assessment | SWITCH_OR_USE_FAIL_CONFIRMED |
| MT-40 | UNKNOWN_RECHECK_ALLOWED | activation_assessment | UNKNOWN_RECHECK_ALLOWED |
| MT-41 | UNKNOWN_LIMIT_OR_CONFLICT | activation_assessment | UNKNOWN_LIMIT_OR_CONFLICT |
| MT-42 | PREVIOUS_POINTER_CONFIRMED | rollback_state | PREVIOUS_POINTER_CONFIRMED |
| MT-43 | ROLLBACK_COMMITTED | rollback_state | COMMITTED |
| MT-44 | ROLLBACK_UNKNOWN_RECHECK_ALLOWED | rollback_state | UNKNOWN_RECHECK_ALLOWED |
| MT-45 | ROLLBACK_FAILED_CONFIRMED | rollback_state | FAILED_CONFIRMED |
| MT-46 | UNKNOWN_LIMIT_OR_CONFLICT | rollback_state | UNKNOWN_LIMIT_OR_CONFLICT |
| MT-47 | PREVIOUS_HEALTH_AND_GATE_OPEN | previous_assessment | HEALTH_AND_GATE_OPEN |
| MT-48 | PREVIOUS_HEALTH_FAIL | previous_assessment | HEALTH_FAIL |
| MT-49 | HEALTH_OR_GATE_UNCONFIRMED | previous_assessment | HEALTH_OR_GATE_UNCONFIRMED |
| MT-50 | PREVIOUS_PASS_AUTH_ACTIVE_GATE_OPEN | pair_assessment | PREVIOUS_PASS_ACTIVE_GATE_OPEN |
| MT-51 | BOTH_FAIL_INDEPENDENT_SAME_SCOPE_CONFIRMED | pair_assessment | BOTH_FAIL_INDEPENDENT_SAME_SCOPE |
| MT-52 | ANY_UNKNOWN_OR_OTHER_CONFLICT | pair_assessment | UNKNOWN_OR_OTHER_CONFLICT |
| MT-53 | INCIDENT_DURABLE_OR_EXISTING_HANDOFF_CONFIRMED | incident_dispatch_state | DURABLE_OR_HANDOFF_CONFIRMED |
| MT-54 | INCIDENT_DISPATCH_UNKNOWN_OR_FAILED | incident_dispatch_state | UNKNOWN_OR_FAILED |
| MT-55 | FINAL_REPORT_RECORDED | report_state | FINAL_RECORDED |
| MT-56 | REPORT_OR_DELIVERY_UNCONFIRMED | report_state | DELIVERY_UNCONFIRMED |
| MT-57 | HEALTH_CHECKED_OR_NOT_REQUIRED_WITH_RESULT | health_result_state | CHECKED_OR_NOT_REQUIRED_WITH_RESULT |
| MT-58 | EXISTING_PAIR_REASSESSMENT_REQUIRED_AND_ALLOWED | health_result_state | PAIR_REASSESSMENT_ALLOWED |
| MT-59 | HEALTH_UNKNOWN_OR_DEGRADED_WITHOUT_PAIR | health_result_state | UNKNOWN_OR_DEGRADED_WITHOUT_PAIR |
| MT-60 | NEW_PASS_OR_THIRD_REVISION_RECONCILE_REQUIRED | health_result_state | NEW_PASS_OR_THIRD_REVISION_CONFLICT |

## 3. 추가 필수 guard

고위험 전이에 대해 추가로 확인할 fact는 다음과 같다.

- MT-04: 승인 scope 및 보존 가능한 evidence.
- MT-05/12: read-only 또는 format retry 허용, retry budget, stop 상태.
- MT-09/11: evidence 충분성, 대상 유일성, schema 및 evidence 연결.
- MT-14/15/16: 전체 coverage, 변경 근거, UNKNOWN 보존 및 write 금지.
- MT-17/18: 기존 snapshot 보존, patch 근거, active 불변.
- MT-19: schema·semantic·evidence·compatibility·freshness PASS.
- MT-22/23: expected revision/generation, writer 권한, 정책 및 stale 시 write 금지.
- MT-24~30: digest/attempt 조회, UNKNOWN에서 write 재발행 금지.
- MT-31~37: candidate 비활성 preflight, CAS, gate CHECKING, conflict 시 최신 active 보존.
- MT-38~41: active/consumer/health/admission 일치 또는 안전 차단·authoritative 재조회.
- MT-42~46: 이전 revision 확인, generation 단조 증가, rollback 재발행 금지 및 복구 중 gate 차단.
- MT-47~52: 이전본 실제 health/admission, 동일 scope 양쪽 독립 FAIL, UNKNOWN을 FAIL로 승격 금지.
- MT-53~56: durable incident, AI를 기다리지 않는 긴급 알림, 결과/전달 상태 분리.
- MT-57~60: health 결과 기록, 기존 version pair만 재평가, 새 revision 자동 활성화 금지.

## 4. 실행 결과

격리된 Python 3 표준 라이브러리 unittest로 다음을 실행했다.

| 테스트 | 결과 |
|---|---:|
| 60개 전이 positive fact | 60/60 |
| 60개 전이 primary fact 누락 거부 | 60/60 |
| 추가 guard 개별 위반 거부 | 전 항목 통과 |
| MT-51 공통 접근 장애와 양쪽 FAIL 구분 | 통과 |
| MT-38 active/consumer/health/gate 필수 확인 | 통과 |
| MT-58 신규 revision 생성 금지 | 통과 |

전체 unittest: 6개 테스트 메서드 통과. 각 테스트 내부에서 모든 전이 및 추가 guard를 반복 검사한다.

## 5. 미확정 및 다음 단계

- fact 명칭과 타입은 논리 테스트 계약이며 R01 API/DB 필드가 아니다.
- MT-01~60의 입력 fact를 실제 M01~M09 노드 결과에 연결하는 adapter가 필요하다.
- M07/M08의 authoritative revision, digest, generation, attempt lookup, CAS, health, consumer, admission은 R01 계약 필요.
- 업무 단위 및 PlanItem/pins 연결은 R04 협의 필요.
- R05 effect, incident, claim, alert 상태는 R05/R01 계약 필요.
- timeout, retry, crash/restart, concurrency, partial evidence의 stateful test는 아직 별도 작업.
- v0.7 원본 60개 MT의 NOT_RUN 표기는 변경하지 않는다.
- v0.8 확정은 보류한다.

## 6. 적용 경계

- v0.7 변경: 없음.
- 실제 DB/API/브라우저/외부 플랫폼: 미실행.
- 실제 LLM 호출: 없음.
- DB write / 외부 write: 0회.
- 이 테스트 통과는 논리 fact evaluator의 단위 검증이며 실제 adapter 통합 통과가 아니다.
