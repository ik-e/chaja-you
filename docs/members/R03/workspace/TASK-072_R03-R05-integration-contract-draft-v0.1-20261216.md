# R03 TASK-072 — R03-R05 연계 계약 상세 초안 v0.1

- 작성일: 2026-12-16
- 상태: R03 독립 초안 / R05 회신의 네 가지 협의 방향 반영 / R01·R04 공동 계약 확인 대기
- 기준: TASK-072 통합 설계 v0.7, 1~3단계 상세 명세, R05 TASK-074 논리 설계 v0.3 (기준 commit e3780ed443d88d77402c17ad5548d70d49694cc2)
- 적용 원칙: v0.7 및 기존 팀원 메시지를 변경하지 않는다. 본 문서는 논리 메시지 계약 초안이며 실제 API·DB schema·enum·권한·실행 도구를 확정하지 않는다.

## 1. 목적 및 R05와 합의한 범위

본 문서는 R03 Reference 모니터링/장애 대응과 R05 대행 실행기 사이에서 교환할 정보, 책임, 가드 및 결과 판정 경계를 구체화한다.

R05 회신에서 동의한 방향:
1. 전문 AI가 만든 대체 계획은 근거와 미확인 항목을 포함한 검토 후보로 받는다. 이전·신규 Reference 모두 사용할 수 없으면 진단 및 계획 제안까지만 진행한다. 별도로 승인된 예외 실행 경로가 마련되면 R05 실행기에 연결한다.
2. 예외 경로에도 동일한 R05 실행 관문을 적용한다. R05가 사용자 승인, 계정·대상·적용값·영향 범위, 중복 여부를 확인하고 결과까지 검증한다. 이미 전송했거나 전송 여부가 불명확하면 같은 동작을 재실행하지 않고 가능한 조회로 확인한다.
3. 정상 실행 중 Reference 오류는 R03에 전달할 수 있다. 적용 버전, 실패 페이지·항목·동작, 기대값과 실제 관측, 마스킹된 근거를 전달하여 재관측 범위를 좁힌다. 외부 효과 판정은 R05가 유지한다.
4. 기본은 STALE 후 새 기준으로 재검증한다. 기존 승인 유지 여부는 외부 전송 전에 승인된 대상·적용값·효과·영향 범위·결과 확인 기준이 모두 동일하다는 근거가 있을 때만 R05가 판단한다. 영향 불명확 시 보류하고 승인 범위가 달라지면 재승인한다.

1~3은 R05가 동의한 연계 방향이다. 4의 예외 허용 조건과 승인 권한은 R01·R04와 공동 협의가 필요하며 현재 비활성이다.

## 2. 역할 및 책임 경계

| 역할 | 책임 | 권한 경계 |
|---|---|---|
| R03 정상 코드 | Reference 관측·비교·사용 가능성 평가·변경 영향과 근거 산출·재관측 요청 | 외부 업무 효과 최종 판정 및 임의 외부 write 불가 |
| R03 일반 LLM | 근거가 충분하나 의미 매핑이 모호한 경우 구조화된 제안 | Tool 실행·DB 저장·승인·최종 판정 불가 |
| R03 전문 AI | 예외 진단, 관찰 범위 제안, 대체 계획 후보 생성 | 실행 승인·R05 관문 우회·Reference 활성화·DB write 불가 |
| R05 실행기 | 사용자 승인·계정·대상·값·scope·중복 검증, 실행 전 가드, dispatch, 외부 효과 검증 및 목표별 결과 소유 | Reference 임의 수정 및 근거 없는 대상·값 보완 불가 |
| R04 | lesson/PlanItem/binding/pins의 원천 및 변환 호환성 | 외부 실행 효과 판정 대체 불가 |
| R01 | trusted writer, durable 상태, 저장·전환·복구 및 API 계약 | 본 문서가 물리 저장 구조를 확정하지 않음 |
| 운영자 | 공통 정책·권한 승인, 불명확 장애 및 예외 승인, 근본 복구 | 시스템이 승인 여부를 추정하지 않음 |

전문 AI 계획은 실행 명령이 아니라 검토 후보 데이터다. R05는 후보를 받아도 기존 PRECHECK/READ_TARGET/DISPATCH/VERIFY 흐름을 반드시 통과시킨다.

## 3. 공통 메시지 envelope — 논리 제안

| 필드 | 의미 | 규칙 |
|---|---|---|
| message_id | 단일 메시지 식별자 | 중복 전달 감지 |
| correlation_id | 장애/정상 업무 전체 상관관계 | 동일 흐름에서 유지 |
| platform_id | 대상 플랫폼 | 승인된 플랫폼만 |
| message_type | 메시지 종류 | 아래 계약별 명시 |
| contract_version | 메시지 계약 버전 | 실제 versioning은 R01 협의 |
| created_at | 메시지 생성 시각 | 관측 시각과 구분 |
| producer | 생성 모듈/노드 | R03/R05 등 |
| incident_ref | 장애 참조 | 장애 연계 시 |
| work_ref / goal_ref | 기존 R05 업무/목표 참조 | 기존 식별자 재사용 |
| evidence_refs | 근거 artifact 참조 | 비밀정보 원문 포함 금지 |

필드명은 논리 제안이다. message/work/goal/incident 식별자의 발급·저장·중복 제어는 R01/R05 소유 계약을 따른다.

## 4. 계약 A — 대체 계획 후보 인계 (R03 → R05)

### 4.1 사용 조건

- 유효한 incident와 영향 scope가 확인되어야 한다.
- 이전·신규 Reference의 상태를 동일 업무 범위에서 평가해야 한다.
- 양쪽 모두 해당 영향 업무에 사용 불가하다는 근거가 있어야 예외 계획 후보를 만들 수 있다.
- 한쪽이라도 UNKNOWN/미관측이면 양쪽 FAIL로 승격하지 않는다. 승인된 read-only 진단만 허용하고 실행 인계는 HOLD한다.
- 예외 실행 정책이 공동 승인되지 않았다면 diagnostic-only로 전달한다.

### 4.2 논리 payload

| 필드 | 필수 | 설명 |
|---|---|---|
| incident_ref | 예 | 유효한 incident 참조 |
| affected_scope | 예 | platform, role/context, operation, 영향 업무 범위 |
| old_reference | 예 | 이전 revision/digest 및 업무별 health/evidence |
| new_reference | 예 | 신규 revision/digest 또는 미저장 candidate 표시 |
| failure_assessments | 예 | 각 버전의 FAIL/UNKNOWN/PARTIAL 및 동일 scope 여부 |
| observed_changes | 예 | 변경 유형, page/field/action 참조, before/observed, 근거 |
| diagnostic_only | 예 | 진단 전용 여부 |
| work_ref / goal_ref | 조건부 | 기존 R05 업무가 있는 경우 참조 |
| approval_ref | 조건부 | 기존 별도 승인 참조; 없으면 승인으로 추정하지 않음 |
| unresolved_items | 예 | 미확인 값·권한·대상·결과 규칙 |
| plan_candidate | 조건부 | 전문 AI가 제안한 순서형 action 후보 |
| plan_evidence_refs | 예 | 각 제안의 화면/Reference/관측 근거 |
| limitations | 예 | 수행 불가 동작 및 진단 범위 |

각 plan_candidate action은 action_ref, tool_intent, target_ref, value_ref, expected_outcome, effect_risk, evidence_refs, uncertainty, required_human_steps를 포함한다. target_ref/value_ref가 확인되지 않으면 unresolved로 남기며 AI가 창작하지 않는다.

### 4.3 R05 수신 처리

R05는 계획을 실행 명령으로 취급하지 않는다. 다음을 독립적으로 확인한다.

1. 기존 R05 work/goal/request 참조와 중복 여부.
2. R01이 보유한 사용자 요청·승인·계정 소유권·수락 상태.
3. R04가 소유한 승인 PlanItem, field binding/value/value_type/sources 및 pins.
4. 정확한 target, effect, impact scope 및 result verification 규칙.
5. 예외 실행 정책의 별도 승인 여부.
6. 기존 PRECHECK 및 READ_TARGET.
7. 모든 관문 통과 후에만 기존 DISPATCH의 최종 가드로 전달.

R05 응답 상태는 RECEIVED_REVIEW_ONLY, DIAGNOSTIC_ONLY, NEEDS_APPROVAL, NEEDS_INPUT, REJECTED, DUPLICATE_EXISTING_RESULT, CONFLICT, READY_FOR_EXISTING_GUARDS 등을 논리 제안한다. 실제 TASK-074/R01 API enum은 아니다. READY_FOR_EXISTING_GUARDS는 실행 허가나 dispatch 완료가 아니다.

## 5. 계약 B — 예외 실행 요청 및 결과

### 5.1 실행 허용 전제

R05 회신대로 예외 경로에도 정상 업무와 동일한 실행 관문을 적용한다. 별도 예외 실행 정책이 승인되기 전에는 진단과 계획 제안까지만 가능하고 외부 write/submit/delete/upload 등 효과 가능 동작은 차단한다.

예외 실행 정책이 승인되더라도 다음 항목을 모두 확인한다.
- 사용자 명시 승인 및 만료/취소 여부
- 계정 소유권 및 유효한 인증 핸들
- 정확한 외부 대상과 소유권
- R04 승인 PlanItem의 field_id/binding/value/value_type/sources
- 승인된 적용값, operation/effect 및 영향 범위
- Reference pins와 채택 상태
- 결과 확인 기준
- 기존 work/goal, 중복 실행 및 in-flight claim
- stop/budget/policy
- 전송 직전 마지막 재검증

AI의 판단으로 관문 PASS를 대체하지 않는다. 새로운 target/value/effect/impact가 필요하면 새 준비 또는 재승인을 요구한다.

### 5.2 전송 상태와 외부 효과 분리

| 전송 상태 | 의미 | 다음 처리 |
|---|---|---|
| NOT_SENT_CONFIRMED | 전송 전에 차단되었다는 근거 확인 | 미시도 범위와 차단 사유 기록 |
| SENT | 외부 요청 전송 | 동일 동작 재실행 금지, 효과 확인 |
| SEND_UNKNOWN | 전송 여부 불명 | 가능한 read-only 조회 또는 운영자 인계; 재실행 금지 |
| RESPONSE_RECEIVED | 응답 수신 | 응답만으로 성공 판정 금지, VERIFY |

외부 효과 결과는 별도로 VERIFIED_SUCCESS, FAILED_NO_EFFECT, UNKNOWN_EFFECT, PARTIAL_EFFECT, NOT_ATTEMPTED, NEEDS_INPUT, NEEDS_APPROVAL, BLOCKED, CANCELLED로 구분한다.

등록의 접수·심사 승인·공개, 수정의 실제 값 반영, 삭제의 정확한 대상 부재는 각각 별도 판정한다. 내부 applied 갱신, 기록, 알림, 세션 정리는 외부 효과와 분리한다. 위 enum은 R05 논리 결과를 설명한 것이며 API 확정값은 아니다.

### 5.3 R05 결과 전달

R05가 소유하는 목표별 결과는 다음 논리 정보를 포함한다.
- work_ref, goal_ref, request_ref, exact external target ref
- attempt/claim 참조 및 send phase
- outcome 및 confirmed/unconfirmed 범위
- expected vs observed values
- last_observed_at, evidence_refs
- error/reason/unresolved_items
- external effect와 internal applied/record/notification/session cleanup 상태 구분
- consumed/reserved cost, duration, action count
- 다음 조치 및 운영자 인계 상태

R03은 결과를 Reference 변경의 근거로 참고할 수 있지만 외부 효과를 다시 판정하거나 R05 결과를 덮어쓰지 않는다.

## 6. 계약 C — 정상 실행 중 Reference 오류 피드백 (R05 → R03)

### 6.1 접수 목적

R05가 정상 실행 중 적용 Reference의 페이지·필드·동작·제약과 실제 화면이 일치하지 않음을 발견하면 R03이 재관측 범위를 좁히도록 증거 기반 피드백을 전달한다. 외부 업무 결과는 R05가 계속 소유한다.

### 6.2 논리 payload

| 필드 | 필수 | 설명 |
|---|---|---|
| feedback_id | 예 | 피드백 식별자 |
| correlation_id | 예 | 관련 run/work/incident 상관관계 |
| platform_id | 예 | 대상 플랫폼 |
| applied_reference | 예 | 실제 실행에 pin된 revision/digest/schema version |
| work_ref / goal_ref | 가능한 경우 | 영향받은 R05 업무·목표 |
| operation | 예 | CREATE/READ/UPDATE/DELETE 등 |
| failed_page | 예 | page_ref, URL template/ref, role/context |
| failed_item | 조건부 | field_id, locator/item ref, binding |
| failed_action | 조건부 | action_ref/type/condition/transition/effect |
| change_type | 예 | PAGE_URL_CHANGED, LOCATOR_CHANGED, FIELD_ADDED/REMOVED, TYPE_OR_CONSTRAINT_CHANGED, CONDITION_CHANGED, ACTION_OR_TRANSITION_CHANGED, EFFECT_CHANGED, ACCESS_CHANGED, UNKNOWN 등 |
| expected | 예 | 적용 Reference가 예상한 값/화면/조건/결과 |
| observed | 예 | 실제 관측값; 미관측이면 그 상태 명시 |
| observation_status | 예 | PRESENT/ABSENT_CONFIRMED/HIDDEN/NOT_VISITED/NOT_QUERIED/UNAVAILABLE/AMBIGUOUS/UNKNOWN/PARTIAL 등 |
| evidence_refs | 예 | 마스킹 screenshot/DOM/log artifact, hash, 관측 시각 |
| impact_scope | 예 | 영향 operation/work unit/field/action 및 공통 의존성 |
| external_outcome | 예 | R05가 판정한 목표 결과; R03은 재판정하지 않음 |
| send_phase | 예 | NOT_SENT_CONFIRMED/SENT/SEND_UNKNOWN 등 |
| unresolved_items | 예 | 미확인 항목 |
| requested_reobservation_scope | 예 | R03에 요청하는 최소 재관측 범위 |

password, OTP, session token, 불필요한 개인 레슨 원문 등 민감정보 원문을 전달하지 않는다. 마스킹된 근거 artifact 접근은 최소 권한으로 제한한다.

### 6.3 R03 처리

1. feedback/message 중복 여부 확인.
2. applied revision/digest가 실제 채택된 Reference인지 확인.
3. page/field/action 참조가 해당 revision에 존재하는지 확인.
4. evidence의 대상·role/context·관측 시각·scope 확인.
5. 외부 업무 결과와 Reference 오류 피드백을 별도 보존.
6. 승인된 범위인지 확인하고 필요한 page/action/field만 재관측.
7. 결과를 기존 M02~M06 흐름에 연결.
8. NO_CHANGE여도 health/incident를 별도 확인하고 서비스 정상으로 선언하지 않음.
9. 새 후보가 생겨도 자동 저장/활성화하지 않고 v0.7의 M06/M07/M08 게이트 유지.

R03 응답 상태는 ACCEPTED_FOR_TRIAGE, DUPLICATE, NEEDS_EVIDENCE, OUT_OF_SCOPE, REOBSERVATION_PLANNED, REOBSERVATION_BLOCKED 등을 논리 제안한다. 실제 enum/API는 미확정이다.

## 7. 계약 D — STALE 및 기존 승인 유지 검증

### 7.1 기본 정책

- Reference revision/digest 변경 시 기본 STALE.
- R04는 기존 입력안을 보존하고 새 기준으로 재검증.
- R05는 외부 전송 전에 승인 당시 입력안·pins·target·effect·impact·verification을 실행 직전 상태와 대조.
- 영향이 불명확하거나 실질 변경이면 보류하고 새 준비/승인을 요구.
- R03은 기존 승인 유지 여부를 독자적으로 결정하지 않는다.

### 7.2 승인 동일성 비교

| 항목 | 비교 내용 | 실패/불명확 시 |
|---|---|---|
| approved target | platform, account, 외부 대상 ID, 소유권 | 재승인/차단 |
| approved values | PlanItem field_id, binding, value, value_type, sources 및 digest | 재준비/재승인 |
| operation/effect | CREATE/UPDATE/DELETE 및 의미상 외부 효과 | 재승인 |
| impact scope | 영향 페이지·필드·동작·기존 값·다른 업무 영향 | HOLD |
| result verification | 동일 대상 read-back, expected value, 접수/공개 등 목표 판정 기준 | HOLD |
| access/role | 계정, role, 인증 상태, 허용 도메인 | 재검증/차단 |
| Reference evidence | 변경 전후 근거, 관측 시점, 동일성 판단 근거 | HOLD |

도움말 문구만 변경된 사례도 문자열 변경만으로 동일성을 인정하지 않는다. 저장 동작 locator·조건·전이·effect·결과 확인 기준이 동일하다는 증거가 필요하다.

### 7.3 기본 분기

| 변경 상태 | R03 | R04 | R05 |
|---|---|---|---|
| 표시 문구 변경, 동일성 미검증 | 변경 신호와 근거 전달 | 기본 STALE | 보류 |
| 표시 문구 변경, 동일성 입증 | 근거 기록; 예외 정책 승인 전 기본 STALE | 새 기준 검증 | 공동 승인된 예외 정책이 있을 때만 승인 유지 여부 판단 |
| locator/필수 제약/조건/전이/effect 변경 | 영향 범위와 새 근거 검증 | 입력안 재검증 | 승인 범위와 다르면 재승인 |
| 영향 불명확/근거 부족 | UNKNOWN/HOLD | 기존 값 보존, 검증 보류 | 전송 차단 |
| 이미 SENT/SEND_UNKNOWN | 변경 신호 기록 | 승인 입력/pins 보존 | 새 write 금지, 기존 효과 read-only 확인 |

R05가 제안한 승인 유지 판단은 공동 정책·권한 합의 전까지 비활성이다. 동일성 증거를 기록·비교할 수는 있지만, 이를 근거로 자동 실행을 허용하지 않는다.

## 8. 메시지 흐름

### 8.1 예외 계획 후보 인계

```mermaid
sequenceDiagram
  participant M as R03 Monitor
  participant A as Specialist AI
  participant R as R05 Executor
  participant H as Human/Policy
  M->>A: Incident + old/new health + evidence + scope
  A-->>M: Plan candidate + uncertainty + evidence refs
  M->>R: Review-only handoff
  R->>R: Existing PRECHECK / READ_TARGET / claim checks
  R->>H: Approval/input required (if any)
  H-->>R: Separate approval (if granted)
  R->>R: Existing final guards
  Note over R: Dispatch only if separately authorized
  R-->>M: Accepted / blocked / result reference
```

### 8.2 정상 업무 중 오류 피드백

```mermaid
sequenceDiagram
  participant R as R05 Executor
  participant M as R03 Monitor
  participant A as Adapter
  R->>R: Detect mismatch against pinned Reference
  R->>M: Pinned version, page/item/action, expected/observed, redacted evidence
  M->>M: Validate evidence and scope
  M->>A: Narrow read-only re-observation (if authorized)
  A-->>M: New observations + coverage
  M-->>R: Triage status / candidate revision reference
  Note over R: R05 retains external effect outcome
```

### 8.3 STALE 및 승인 유지 검토

```mermaid
sequenceDiagram
  participant M as R03
  participant D as R04
  participant R as R05
  M->>D: Reference change notice + impact + evidence
  D->>D: Preserve old PlanItem; mark stale; validate new pins
  D-->>R: New candidate PlanItem/pins or HOLD
  R->>R: Compare approval, target, values, effect, scope, verification
  alt Material change or unknown
    R-->>D: Needs re-preparation / re-approval
  else Proven semantic identity
    R->>R: Check separately approved exception policy
    Note over R: Policy not yet enabled; default remains STALE
  end
```

## 9. 검증 시나리오

다음은 논리 계약 테스트 명세이며 실제 실행 결과가 아니다.

| ID | 상황 | 기대 결과 |
|---|---|---|
| INT-R05-01 | 전문 AI가 근거 연결된 대체 계획 제안 | review-only 후보로 전달; 실행 아님 |
| INT-R05-02 | old/new 모두 동일 scope에서 UNUSABLE 근거 | 진단/계획 후보 허용; 별도 승인 없으면 write 차단 |
| INT-R05-03 | old/new 중 하나가 UNKNOWN | 양쪽 FAIL 승격 금지; 실행 인계 차단 |
| INT-R05-04 | plan target_ref 누락 또는 복수 후보 | R05 READ_TARGET에서 차단/NEEDS_INPUT |
| INT-R05-05 | plan이 승인되지 않은 value 포함 | R05 PlanItem/approval 대조에서 차단 |
| INT-R05-06 | 승인 account와 현재 계정 불일치 | 차단 |
| INT-R05-07 | 목표/영향 scope가 승인보다 넓음 | 재승인/차단 |
| INT-R05-08 | 동일 work/goal이 VERIFIED_SUCCESS | 기존 결과 반환, 새 write 0 |
| INT-R05-09 | 동일 goal이 STARTED/SEND_UNKNOWN | 허용된 read-only reconcile; 동일 write 금지 |
| INT-R05-10 | 전송 전 final guard 실패 | NOT_SENT_CONFIRMED 및 차단 |
| INT-R05-11 | 전송 여부 불명 | SEND_UNKNOWN, read-only 확인 또는 운영자 인계 |
| INT-R05-12 | HTTP 200이나 정확 대상 read-back 없음 | 성공 판정 금지 |
| INT-R05-13 | 등록 접수만 확인, 공개 미확인 | 접수만 보고, 공개 성공 주장 금지 |
| INT-R05-14 | 일부 목표만 효과 확인 | PARTIAL_EFFECT 및 confirmed 범위 보존 |
| INT-R05-15 | 외부 효과 확인, 내부 applied 갱신 실패 | 외부 성공과 내부 반영 실패 분리 |
| INT-R05-16 | R05가 다른 Reference revision 사용 | pin mismatch, 기존 승인 실행 보류 |
| INT-R05-17 | 도움말만 변경, 동일성 근거 부족 | 기본 STALE, 실행 보류 |
| INT-R05-18 | 도움말 변경, target/value/effect/scope/verification 동일성 입증 | 증거 기록; 예외 승인 전 자동 승인 유지 금지 |
| INT-R05-19 | locator 변경 영향 불명확 | HOLD, 재관측/재승인 전 write 금지 |
| INT-R05-20 | Reference 오류와 외부 효과 불명이 동시 발생 | R05는 effect UNKNOWN 유지; R03은 재관측 |
| INT-R05-21 | 피드백에 비밀정보 원문 포함 | 마스킹/폐기; 원문 LLM 전달 금지 |
| INT-R05-22 | 동일 feedback 중복 전달 | 중복 인식, 재관측 중복 생성 금지 |
| INT-R05-23 | feedback revision이 채택되지 않은 후보 | 실제 사용 revision으로 인정하지 않고 HOLD |
| INT-R05-24 | R03 NO_CHANGE지만 R05 incident/health 실패 존재 | Reference write 없음과 service health/incident 별도 보고 |
| INT-R05-25 | 예외 정책 미승인 상태에서 specialist가 submit/delete 제안 | R05 최종 관문에서 차단 |
| INT-R05-26 | 필수 binding이 UNBOUND | 해당 goal 차단, 값 추정 금지 |

통과 기준:
- 모든 대체 계획은 실행과 구별되는 review-only 상태를 유지한다.
- 외부 write는 R05의 기존 관문을 통과하지 않으면 0회다.
- SENT/SEND_UNKNOWN 이후 동일 효과 자동 재실행은 0회다.
- 외부 효과 최종 판정은 R05가 소유한다.
- 피드백은 실제 적용 revision과 근거에 연결된다.
- STALE 기본 정책을 유지하고 승인 유지 예외는 공동 승인 전 비활성이다.
- 민감정보 원문이 메시지·모델 입력·일반 로그에 유출되지 않는다.

## 10. 미결 협의 사항

| ID | 질문 | 담당 | 현재 상태 |
|---|---|---|---|
| IF-P01 | message/work/goal/incident 참조 발급 및 중복 처리의 authoritative owner는? | R01/R05 | 미확정 |
| IF-P02 | 예외 실행 정책의 별도 승인 주체, 범위, 만료, 취소, audit 근거는? | R01/R05 | 미확정; 실행 경로 비활성 |
| IF-P03 | R05가 수신할 plan 후보의 실제 payload와 허용 action/tool enum은? | R05 | 논리 제안 |
| IF-P04 | R04 PlanItem/pins 실제 필드 및 Reference revision/generation 연결은? | R04/R01 | 미확정 |
| IF-P05 | 승인/계정/target/effect/verification authoritative 조회 API는? | R01/R05 | 미확정 |
| IF-P06 | 전송 상태·claim·중복 효과를 보호하는 durable 계약은? | R01/R05 | 미확정 |
| IF-P07 | 피드백 evidence artifact 접근권한·보존·마스킹 기준은? | R01/R05 | 미확정 |
| IF-P08 | 기존 승인 유지 예외의 동일성 판정 및 승인권자는? | R01/R04/R05 | 공동 합의 전 비활성 |
| IF-P09 | 부분 효과·접수·승인·공개·삭제 결과 enum 및 applied 상태 API 매핑은? | R01/R05 | 미확정 |
| IF-P10 | R03 재관측 요청의 승인 범위, read-only 권한, 우선순위 및 완료 통지는? | R01/R03/R05 | 미확정 |
| IF-P11 | 비용·시간·중단·재시도·운영자 알림의 durable owner와 상한은? | R01/R05 | 미확정 |
| IF-P12 | 예외 경로에서 일부 목표 계속 실행의 독립성/claim 기준은? | R01/R04/R05 | 미확정 |

## 11. 적용 및 변경 경계

- v0.7 변경: 없음.
- 1~3단계 선행 명세 변경: 없음.
- R05 TASK-074 원본 변경: 없음.
- R01 DB/API 변경: 없음.
- R04 PlanItem/pins 계약 변경: 없음.
- 실제 Computer Use/브라우저 외부 write: 미실행.
- 예외 실행 정책 활성화: 안 함.
- 기존 승인 유지 예외 활성화: 안 함.
- 본 문서는 R05 회신의 네 가지 방향을 구체화한 R03 초안이며 R05 공식 승인본은 아니다.

## 12. 결론

R03-R05 연계는 세 경계로 구성한다.

1. **계획 인계**: 전문 AI 계획은 근거와 불확실성을 포함한 검토 후보로만 전달한다.
2. **실행 및 효과**: 외부 실행은 R05가 기존 승인·대상·값·scope·중복·정책 가드를 확인하고, 전송 후 실제 효과를 판정한다. 불명확한 전송은 재실행하지 않는다.
3. **피드백 및 재검증**: R05는 적용 Reference와 기대/실제 관측 근거를 R03에 전달하고, R03은 해당 범위를 재관측한다. R05의 외부 효과 판정은 유지한다.

Reference 변경 시 기본 STALE 및 재검증을 유지한다. 표시 변경만으로 기존 승인을 자동 유지하지 않으며, 동일성 예외는 R01·R04·R05의 공동 정책과 권한 계약이 승인되기 전까지 비활성이다.
