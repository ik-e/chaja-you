# R03 TASK-072 — 운영자 개입 및 알림 정책 명세 v0.1

- 작성일: 2026-12-16
- 상태: R03 독립 설계 초안 / v0.7 및 1~5단계 명세 대조 / R01·R05 운영 계약 확인 대기
- 기준:
  - `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md`
  - `TASK-072_reference-availability-partial-success-criteria-v0.1-20261216.md`
  - `TASK-072_reference-version-comparison-adoption-criteria-v0.1-20261216.md`
  - `TASK-072_reference-persistence-activation-recovery-exception-handling-v0.1-20261216.md`
  - `TASK-072_R03-R05-integration-contract-draft-v0.1-20261216.md`
  - `TASK-072_specialist-ai-usage-conditions-and-permissions-v0.1-20261216.md`
  - R05 TASK-074 논리 설계 v0.3 (기준 commit `e3780ed443d88d77402c17ad5548d70d49694cc2`)
- 적용 원칙: v0.7 및 기존 협업 기준을 변경하지 않는다. 본 문서는 incident·운영자 개입·알림·종료의 논리 정책 초안이며 실제 채널, 수신자, SLA, 재전송 수치, DB/API 및 권한 계약을 확정하지 않는다.

## 1. 목적 및 정책 경계

본 명세는 Reference 관측·비교·저장·활성화·복구 및 전문 AI 예외 대응 중 운영자 판단이나 조치가 필요한 상황을 식별하고, 알림·인계·확인·복구·종료를 안전하게 관리하기 위한 기준을 정의한다.

v0.7에서 이미 정한 원칙을 유지한다.
- 긴급 알림은 incident가 확인되면 전문 AI 결과를 기다리지 않고 코드에서 즉시 시작한다.
- 양쪽 Reference가 동일 영향 scope에서 실제 FAIL이라는 근거가 확인된 경우 MI에서 incident를 등록/조회하고 긴급 알림을 시작한다.
- 두 버전 중 하나라도 UNKNOWN이거나 범위/근거가 불충분하면 양쪽 FAIL로 승격하지 않는다.
- NO_CHANGE는 Reference DB write가 없다는 의미일 뿐 서비스 정상 상태를 보장하지 않는다. R05 실패 피드백·열린 incident·health 불명은 별도 확인한다.
- incident 등록, 알림 전달, 업무 결과, 저장·전환·복구 결과는 각각 분리한다.
- 전문 AI는 운영자 알림을 대체하지 않으며 AI 응답을 기다린 뒤 알림하지 않는다.
- 정상 Reference 복구와 consumer/admission 확인 전 incident를 임의 종료하지 않는다.

본 문서는 운영자에게 알릴 조건과 처리 절차를 정의한다. 실제 장애 대응 인력, 연락처, 온콜 체계, 응답시간, 알림 채널, 법적/서비스 수준 의무는 조직/운영 정책이 필요하므로 임의로 정하지 않는다.

## 2. 핵심 개념 및 상태 분리

| 개념 | 의미 | 소유/권한 경계 |
|---|---|---|
| Incident | 하나의 원인 또는 영향 범위를 추적하는 durable 장애 기록 | R01의 durable 기록 계약 및 R03의 분류 규칙; owner 최종 협의 |
| Alert | 운영자에게 특정 사실과 필요한 조치를 전달하는 통지 시도 | 제어 코드가 발송 요청, R01의 전달/로그 계약 확인 필요 |
| Acknowledgement | 지정 운영자가 알림을 확인하고 책임을 인수했다는 확인 | 운영자/운영 도구 |
| Handoff | 시스템이 자동으로 해결할 수 없는 상황을 운영자 또는 담당 모듈에 넘긴 상태 | incident/work별 구분 |
| Recovery | Reference 또는 서비스 상태를 안전하게 복구하는 과정 | R01 writer, R04/R05 소비 확인 및 운영자 정책 |
| Closure | incident의 영향이 해소되고 필요한 근거가 기록되어 종료된 상태 | 종료 기준은 R03 초안; durable close 권한은 R01/운영 협의 |

다음 상태를 하나의 SUCCESS/FAILED로 합치지 않는다.

- incident_status
- alert_delivery_status
- acknowledgement_status
- handoff_status
- reference_save_status
- activation_status
- rollback_status
- consumer_status
- health_status
- admission_status
- R05 work/effect outcome
- AI diagnostic/plan status

알림 전송 성공은 운영자 확인을 의미하지 않는다. 운영자 확인은 문제 해결을 의미하지 않는다. AI 계획 생성은 복구를 의미하지 않는다. Reference active 변경은 consumer 정상 사용을 의미하지 않는다.

## 3. 운영자 개입 등급 및 알림 분류

등급은 운영 영향과 안전상 필요한 조치를 구분하기 위한 논리 분류다. 실제 응답시간·SLA·채널 우선순위는 미확정이다.

| 등급 | 명칭 | 적용 기준 | 기본 조치 |
|---|---|---|---|
| P0 | 긴급 안전/서비스 장애 | authoritative active 상태 불명, 쓰기/전환/rollback outcome 불명확하면서 영향 업무가 진행될 위험, 이전본 복구 실패, 양 버전 동일 scope 실제 FAIL, 권한/데이터 무결성 침해 의심 | 즉시 신규 영향 업무 차단, incident durable 확인, 긴급 알림 및 운영자 인계 |
| P1 | 운영자 조치 필요 | 후보 저장/활성화 실패, consumer 불일치, health FAIL/UNKNOWN, 필수 업무 부분 불가, 전문 AI 실패/한도 도달, 승인/계약 미확정으로 자동 진행 불가 | 해당 scope 보류, 운영자 검토 요청, 재개 전 조건 확인 |
| P2 | 검토/추적 필요 | 비핵심 업무의 부분 성공, 반복 관측 차이, 미해결 증거 부족, 정상 업무는 유지되나 향후 조치 필요 | 비긴급 기록/요약 및 담당자 검토 |
| INFO | 정상 상태/이력 | 정상 전환·복구, 기존본 유지, 알림 전달 결과, 계획된 재관측 완료 등 조치 불필요한 상태 | 기록 및 관련 업무에 결과 통지 |

등급은 이벤트가 발생한 사실과 영향 범위에 근거해 코드가 분류한다. AI가 임의로 등급을 낮추거나 incident를 닫지 않는다. 하나의 incident에서 더 높은 위험이 확인되면 등급을 올릴 수 있으며, 단순 관측 회복만으로 자동 하향하지 않는다. 등급 하향에는 상태 재평가와 기록이 필요하다.

## 4. 운영자 개입 트리거

| ID | 트리거 | 등급 | 즉시 안전 조치 | 운영자에게 요청할 내용 |
|---|---|---|---|---|
| OPS-01 | 두 Reference 버전이 동일 scope에서 근거상 UNUSABLE | P0 | 영향 업무 admission 차단, MI incident/alert | 대체 운영·근본 장애 조치 결정 |
| OPS-02 | 양 버전 상태가 UNKNOWN/NOT_ASSESSED뿐이고 사용 가능 업무가 확인되지 않음 | P1 | 자동 실행 보류, UNKNOWN 유지 | 관측/접근 장애와 실제 기능 불능 구분 |
| OPS-03 | authoritative active revision/digest/generation 조회 불가 | P0 | 저장·활성화·rollback 및 영향 write 중지 | DB/상태 정본 복구 및 확인 |
| OPS-04 | 저장/전환/rollback 결과가 응답 유실 등으로 UNKNOWN | P0 또는 P1 | 동일 attempt 상태 조회, 쓰기 재발행 금지 | durable 상태 확인 또는 수동 복구 결정 |
| OPS-05 | 활성화 후 consumer가 다른 revision을 사용 | P0 | 영향 업무 gate 차단 | cache/backend/pin 일관성 복구 |
| OPS-06 | 신규본 health FAIL 또는 admission BLOCKED/UNKNOWN | P0/P1 | 신규 업무 차단, 기존본 health/rollback 가능성 평가 | 안전한 유지/복구 결정 |
| OPS-07 | 이전본 rollback 실패 또는 복구 후 consumer 불일치 | P0 | 영향 업무 차단 유지, 추가 rollback 금지 | 운영자 복구 및 DB/consumer 조정 |
| OPS-08 | 두 버전 모두 실제 FAIL인지 독립 근거가 불충분 | P1 | 양쪽 FAIL로 승격 금지, 안전한 read-only 진단만 | 추가 관측 또는 수동 판단 |
| OPS-09 | R05 SENT/SEND_UNKNOWN 외부 효과 상태 불명 | P0/P1 | 동일 write 재실행 금지, R05 허용 read-only 확인 | 결과 확인 또는 플랫폼/운영자 조사 |
| OPS-10 | 승인·계정·대상·값·scope 불일치 또는 권한 위반 의심 | P0/P1 | 해당 실행 차단, 증거 보존 | 승인·권한 및 보안 검토 |
| OPS-11 | 전문 AI가 실패/예산·deadline 도달/응답 불명확 | P1 | 신규 AI 행동 중지, 상태 보존 | 수동 진단 또는 대체 운영 결정 |
| OPS-12 | prompt injection/비밀정보 노출/허용되지 않은 도구 접근 의심 | P0 | 해당 도구/세션 차단, 민감 근거 격리 | 보안 담당자 조사 및 비밀 교체 판단 |
| OPS-13 | 알림 전송 실패 또는 운영자 확인 여부 불명 | 원래 등급 유지 | 대체 전달 경로 시도; 업무 상태 변경 금지 | 대체 수신 경로를 통한 확인 |
| OPS-14 | 정상 업무 중 Reference 불일치이나 외부 효과는 R05가 확인 | P1/P2 | 해당 변경 범위만 보류, R05 effect 결과 보존 | 재관측·수정 후보 검토 |
| OPS-15 | 비핵심 업무만 부분 성공/제한 상태 | P2 | 제한된 범위 외 실행 차단 | 제품/운영 정책상 허용 여부 검토 |
| OPS-16 | 동일 incident/alert 중복 수신 | 기존 등급 유지 | 새 중복 incident/작업 생성 방지 | 기존 건에 새 근거 연결 |

P0/P1 등급은 자동 조치 우선순위를 정하는 제안이며 실제 온콜 응답 SLA는 아니다. 등급 결정이 모호하면 더 안전한 차단/보류를 적용하고 근거를 남긴다.

## 5. 알림 메시지 내용 및 전달 규격

운영자 알림은 빠른 판단과 조치를 돕도록 다음 정보를 최소한 포함한다.

| 필드 | 의미 | 규칙 |
|---|---|---|
| incident_ref | durable incident 참조 | 동일 원인/범위 추적 |
| alert_ref | 알림 시도 참조 | 중복 전달 및 결과 조회 |
| severity | P0/P1/P2/INFO | 코드가 산정, 근거 기록 |
| status | OPEN/DIAGNOSING/OPERATOR_REQUIRED/RECOVERING 등 | 실제 incident 상태 |
| platform_id | 영향 플랫폼 | 플랫폼별 독립성 보존 |
| affected_scope | role/context/work unit/operation | 필요한 최소 범위 |
| active_reference | revision/digest/generation | authoritative 조회 시각 포함 |
| candidate_reference | 신규 후보 revision/digest 및 검증 상태 | 후보와 active 구분 |
| health/admission | PASS/FAIL/UNKNOWN, OPEN/BLOCKED/CHECKING/UNKNOWN | 서로 분리 |
| observed_facts | 기대값·실제 관측·관측 상태 | 사실과 추정 구분 |
| evidence_refs | 마스킹 근거 참조 | 비밀 원문 직접 첨부 금지 |
| work_effect | R05 외부 전송/효과 상태 | R05 결과 그대로 참조 |
| attempted_actions | 이미 수행된 코드/복구/AI 동작 | 중복 실행 방지 |
| unresolved_items | 미확인 사항 | unknown을 명시 |
| requested_operator_action | 운영자에게 필요한 결정/조치 | 구체적이고 최소 범위 |
| safe_to_resume | YES/NO/UNKNOWN | 코드의 gate/health 검증 근거 필요 |
| created_at/updated_at | 이벤트 및 갱신 시각 | 관측 시각과 구분 |

알림에 password, OTP, session token, 인증 쿠키, 불필요한 개인정보/레슨 원문, 전체 DOM 등 민감정보를 포함하지 않는다. 링크가 있다면 최소 권한의 내부 incident/evidence 화면을 참조하며 외부 페이지의 임의 URL을 신뢰 링크로 만들지 않는다.

## 6. 알림 전달·확인·재전달 절차

### 6.1 기본 흐름

1. 코드가 트리거를 감지하고 영향 범위와 severity를 산정한다.
2. incident를 생성하거나 기존 incident를 조회해 중복 여부를 확인한다.
3. incident 상태와 alert attempt를 durable하게 기록할 수 있는지 확인한다.
4. P0/P1은 전문 AI 호출과 병렬이 아니라, 전문 AI 응답을 기다리지 않고 알림 전달을 시작한다.
5. 발송 결과를 SENT/FAILED/UNKNOWN으로 별도 기록한다.
6. 운영자의 acknowledgement를 별도 수신한다.
7. acknowledgement가 없거나 전달 결과가 불명확하면 합의된 대체 수신 경로로 인계한다.
8. 운영자가 조치를 인수하면 owner/next_action/status를 갱신한다.
9. 복구 증거 및 consumer/admission 확인 후 운영자 또는 승인된 코드 경로에서 종료한다.

### 6.2 전달 상태

| 상태 | 의미 | 처리 |
|---|---|---|
| NOT_ATTEMPTED | 알림 시도 전 | 원인 및 미시도 상태 기록 |
| SENT | 채널이 전달을 수락/확인 | 운영자 확인과 구분 |
| FAILED | 전달 실패가 명확 | 대체 경로 및 운영자 인계 |
| UNKNOWN | 전송 여부 불명 | 동일 alert attempt 상태 조회; 무한 재전송 금지 |
| ACKNOWLEDGED | 지정 운영자가 확인/인수 | incident 해결은 아님 |
| ESCALATED | 대체 수신 경로로 인계 | 기존 incident 유지 |
| CLOSED | alert 작업 자체 종료 | incident 종료와 별개 |

채널별 delivered/read/acknowledged 의미는 도구에 따라 다르므로 R01/운영자가 확정해야 한다. SENT를 ACKNOWLEDGED로 변환하지 않는다.

### 6.3 알림 전송 실패

- 알림 실패는 저장/활성화/rollback/외부 업무 결과를 실패로 바꾸지 않는다.
- 알림 전송 실패 시 원래 incident의 severity를 낮추지 않는다.
- 미확인 P0/P1은 대체 연락/운영 경로를 통해 전달을 시도한다.
- 대체 경로가 정해지지 않았거나 확인할 수 없으면 delivery UNKNOWN 및 OPERATOR_REQUIRED로 유지한다.
- 재전송은 동일 alert ID/attempt 및 채널의 idempotency 계약에 따라야 한다. 계약이 없으면 무제한 재전송하지 않고 조회/대체 인계를 선택한다.
- 실제 재전송 횟수·간격·SLA는 임의로 정하지 않는다.

## 7. 운영자 인수 후 처리

운영자 acknowledgement는 다음 정보와 연결하는 것을 제안한다.

- operator_ref 및 확인 시각
- incident_ref / alert_ref
- 인수한 영향 scope
- 선택한 next_action
- 승인/보류/수동 조사 등 결정
- 별도 승인 참조가 필요한 경우 approval_ref
- 수동 조치 전후 관측 근거
- 담당자 변경/인계 이력

운영자는 다음 중 하나를 선택할 수 있다.

| 운영자 결정 | 의미 | 시스템 처리 |
|---|---|---|
| INVESTIGATE | 추가 사실 확인 | 읽기 전용 범위와 근거를 제한 |
| KEEP_CURRENT | 기존 운영본 유지 | 신규 후보 비활성 유지, 기존본 health 확인 |
| APPROVE_RECOVERY | 복구 절차 승인 | R01 trusted writer 및 CAS/권한 계약 통과 시에만 수행 |
| REQUEST_REOBSERVATION | 추가 관측 요청 | 허용 origin/scope에서 read-only 관측 |
| REQUEST_NEW_APPROVAL | 사용자 승인 재확보 | 기존 승인 확장 금지, 별도 승인 흐름 |
| STOP_AUTOMATION | 자동 처리 중단 | 전문 AI/신규 실행 중지, durable 상태 확인 |
| ACCEPT_RISK/DEFER | 명시적 위험 수용 또는 보류 | 정책상 허용 범위·만료·책임자 기록; 안전 gate 우회 금지 |
| RESOLVED_PENDING_VERIFICATION | 운영자 조치 완료, 시스템 확인 대기 | health/consumer/admission 검증 전 재개 금지 |

운영자의 일반 메시지나 알림 확인만으로 외부 실행 승인으로 간주하지 않는다. 실행 승인에는 별도 명시적 승인 계약이 필요하다.

## 8. 전문 AI 및 R05와의 관계

### 8.1 전문 AI

- incident 확인 및 P0/P1 알림은 전문 AI보다 우선하며 AI 응답을 기다리지 않는다.
- 전문 AI는 진단·계획 후보를 만들 수 있지만 운영자 알림, incident 등록, 복구 완료 판정을 대체하지 않는다.
- 예산/deadline/stop/권한/근거 부족이면 신규 AI 행동을 중지하고 운영자 인계.
- DIAGNOSTIC_ONLY는 외부 write 및 임의 R05 work 생성 금지.
- 별도 승인된 예외 실행 정책이 없는 현재는 PLAN_REVIEW_ONLY까지이며 R05 dispatch는 금지.
- 정상 Reference 복구 및 consumer/admission 확인 후 신규 AI 행동을 중지하고 종료 검토.

### 8.2 R05 외부 업무 효과

- R05가 SENT/SEND_UNKNOWN을 보고하면 동일 write를 다시 실행하지 않는다.
- R05가 소유한 VERIFIED_SUCCESS/FAILED_NO_EFFECT/UNKNOWN_EFFECT/PARTIAL_EFFECT 등의 결과를 운영자 알림에 그대로 참조한다.
- Reference 오류 피드백은 R03 재관측을 위한 것이며 외부 효과 결과를 변경하지 않는다.
- 외부 업무 성공 뒤 내부 applied/기록/알림 실패는 각각 분리 보고한다.
- R05의 실행 관문, claim, 승인, target, values, effect verification을 운영자 알림 또는 전문 AI가 우회할 수 없다.

## 9. 복구·재개 및 incident 종료 기준

### 9.1 재개 전 필수 확인

영향 업무 재개 전에 다음 조건이 모두 확인되어야 한다.

1. authoritative active revision/digest/generation 확인.
2. 실제 consumer/backend가 동일 revision을 사용.
3. 관련 업무 scope의 health PASS.
4. admission gate가 해당 scope에서 OPEN.
5. R04 binding/PlanItem/pins 호환성 확인.
6. R05 진행 중/불명확 외부 효과와 claim이 reconciliation됨.
7. 승인·계정·대상·적용값·scope가 유효.
8. incident에 남은 unresolved_items가 재개를 막지 않음.
9. 운영자 승인 또는 자동 재개 정책이 명시적으로 허용된 경우 그 조건 충족.

하나라도 UNKNOWN/CHECKING/BLOCKED이면 재개하지 않는다.

### 9.2 incident 종료 조건

다음 조건을 모두 만족해야 CLOSED_NORMAL 후보가 된다.

- 원인 및 영향 scope가 기록됨.
- active Reference와 consumer revision 일치가 authoritative하게 확인됨.
- 관련 health PASS 및 admission OPEN.
- 저장/전환/rollback attempt가 모두 확인된 종결 상태.
- R05 외부 work/effect가 VERIFIED 또는 미시도/안전한 별도 종료 상태로 확인됨.
- 전문 AI 작업 중단 및 비용 정산/미해결 상태가 확인됨.
- 필요한 운영자 조치 및 승인 이력이 보존됨.
- 미확인·미해결 항목이 없거나, 영향 없는 항목으로 운영자가 명시적으로 분리함.

incident 종료와 alert 전달 종료는 별도다. 알림이 미확인이라고 incident를 정상 종료하지 않으며, incident가 해결되어도 미전달 알림을 성공으로 표시하지 않는다.

### 9.3 종료 불가 상황

- active state 조회 불가
- consumer revision 불일치
- health/admission UNKNOWN
- R05 SEND_UNKNOWN/UNKNOWN_EFFECT 미해결
- rollback 결과 불명확
- 권한/보안 incident 조사 중
- 운영자 인수 후 조치 미완료
- durable attempt/incident 상태 확인 불가

이 경우 incident는 OPEN/OPERATOR_REQUIRED 또는 해당 진행 상태로 유지한다.

## 10. 상태 흐름

```mermaid
stateDiagram-v2
  [*] --> DETECTED
  DETECTED --> INCIDENT_RECORDED: create or lookup
  INCIDENT_RECORDED --> ALERT_PENDING: alert required
  ALERT_PENDING --> ALERT_SENT: delivery confirmed
  ALERT_PENDING --> DELIVERY_FAILED: failure/unknown
  ALERT_SENT --> AWAITING_ACK
  DELIVERY_FAILED --> ESCALATED: alternate handoff
  AWAITING_ACK --> ACKNOWLEDGED: operator accepts
  ESCALATED --> ACKNOWLEDGED: operator accepts
  ACKNOWLEDGED --> INVESTIGATING
  INVESTIGATING --> RECOVERING: approved action
  INVESTIGATING --> OPERATOR_REQUIRED: unresolved
  RECOVERING --> VERIFYING: action result known
  RECOVERING --> OPERATOR_REQUIRED: recovery unknown/fail
  VERIFYING --> CLOSED_NORMAL: health + consumer + gate + effects confirmed
  VERIFYING --> OPERATOR_REQUIRED: any required check unknown/fail
  OPERATOR_REQUIRED --> INVESTIGATING: new evidence/decision
  CLOSED_NORMAL --> [*]
```

이 그림은 논리 상태 흐름이다. alert 전달 상태와 incident 상태는 별도 저장/조회되어야 하며 실제 durable owner/API는 R01/운영 계약에 따른다.

## 11. 검증 시나리오

다음은 논리 테스트 명세이며 실제 채널/온콜/알림 도구에서 실행한 결과가 아니다.

| ID | 상황 | 기대 결과 |
|---|---|---|
| OPS-T01 | 양 버전 동일 scope UNUSABLE, 근거 충분 | MI incident + P0 알림을 전문 AI 결과 전 시작 |
| OPS-T02 | 양 버전 중 하나 UNKNOWN | 양쪽 FAIL 승격 금지, P1 보류/확인 |
| OPS-T03 | NO_CHANGE지만 R05 incident 열림 | Reference write 없이 별도 health/incident 알림 |
| OPS-T04 | 저장 성공, alert 실패 | save success 유지, alert FAILED 분리 |
| OPS-T05 | alert SENT, operator 미확인 | ACKNOWLEDGED로 간주 금지, 기존 등급 유지 |
| OPS-T06 | P0 alert 전송 실패 | 원래 P0 유지, 대체 경로 및 OPERATOR_REQUIRED |
| OPS-T07 | alert 전송 여부 UNKNOWN | 같은 alert attempt 조회, 무제한 재전송 금지 |
| OPS-T08 | 중복 incident 신호 | 기존 incident 조회, 중복 생성 없이 근거 추가 |
| OPS-T09 | consumer가 다른 revision 사용 | 신규 업무 차단, P0/P1 인계 |
| OPS-T10 | rollback 실패 | gate 차단 유지, 운영자 인계 |
| OPS-T11 | 운영자가 ACK만 함 | incident 해결/재개로 간주하지 않음 |
| OPS-T12 | 운영자 APPROVE_RECOVERY | 승인된 R01 writer/CAS 경로만 수행 |
| OPS-T13 | 운영자 일반 메시지로 실행 승인 추정 | 승인으로 인정하지 않음 |
| OPS-T14 | 전문 AI가 계획 생성 중 | 긴급 알림 지연 0, 병렬 처리 |
| OPS-T15 | 전문 AI 예산 초과 | AI 중지, incident 유지, 운영자 인계 |
| OPS-T16 | R05 SEND_UNKNOWN | 동일 write 금지, read-only reconcile/운영자 인계 |
| OPS-T17 | R05 effect VERIFIED_SUCCESS, 내부 applied 실패 | 외부 성공 및 내부 실패 분리 통지 |
| OPS-T18 | health PASS지만 admission BLOCKED | 업무 재개 금지 |
| OPS-T19 | active pointer 복구, consumer 미확인 | CLOSED_NORMAL 금지 |
| OPS-T20 | 모든 복구 검증 통과 | CLOSED_NORMAL 후보, 종료 근거 기록 |
| OPS-T21 | 알림 전달은 실패했지만 incident 해결됨 | incident와 alert delivery 각각 상태 유지 |
| OPS-T22 | incident 해결됐지만 미확인 알림 존재 | alert를 성공 처리하지 않고 별도 인계 유지 |
| OPS-T23 | prompt injection/민감정보 노출 의심 | P0 보안 인계, 근거 격리, 도구 차단 |
| OPS-T24 | 공통 DB 조회 장애 | 쓰기·전환·복구 중지, UNKNOWN 및 운영자 인계 |
| OPS-T25 | 비핵심 업무만 부분 성공 | P2 검토, 제한 범위 밖 사용 금지 |
| OPS-T26 | operator가 위험 수용/보류 선택 | 책임·범위 기록, 안전 gate 우회 금지 |
| OPS-T27 | incident 종료 후 같은 원인 새 이벤트 | 기존 종료 건과 상관관계 확인 후 새 incident 필요성 결정 |
| OPS-T28 | ACK가 잘못된 incident에 연결 | ACK 거부, 올바른 incident 확인 |
| OPS-T29 | 대체 수신 경로도 확인 불가 | delivery UNKNOWN, OPERATOR_REQUIRED 유지 |
| OPS-T30 | alert channel의 SENT가 실제 delivered를 의미하지 않음 | 채널 계약에 맞는 상태만 기록; ACK 추정 금지 |

통과 기준:
- P0/P1 incident 알림은 전문 AI 응답을 기다리지 않는다.
- 알림 실패/성공이 업무·저장·복구 결과를 덮어쓰지 않는다.
- SENT와 ACKNOWLEDGED를 혼동하지 않는다.
- operator ACK만으로 복구/실행 승인/incident 종료를 하지 않는다.
- UNKNOWN 상태를 성공/실패로 추정하지 않는다.
- 재개 전 active·consumer·health·admission 및 R05 effect 확인.
- 동일 incident/alert 중복 생성 및 무제한 재전송 0.
- 민감정보 원문 노출 0.
- 실제 채널/SLA/수신자/대체 경로는 운영 합의 전 확정된 것으로 표시하지 않는다.

## 12. 미결 협의 사항

| ID | 항목 | 담당 | 현재 상태 |
|---|---|---|---|
| OPS-P01 | incident durable record의 authoritative owner, ID, 중복키, 상태 전이 API | R01/R03 | v0.7 MI 논리 유지; 실제 계약 대기 |
| OPS-P02 | 알림 채널, 수신자/온콜 그룹 및 P0/P1 라우팅 | 운영자/R01 | 미정 |
| OPS-P03 | delivery receipt와 operator acknowledgement의 채널별 의미 | R01/운영자 | 미정 |
| OPS-P04 | ACK deadline, P0/P1 응답 SLA, escalation 단계/간격 | 운영자 | 수치 미정 |
| OPS-P05 | 대체 연락 경로 및 채널 장애 시 수동 연락 절차 | 운영자/R01 | 미정 |
| OPS-P06 | 알림 idempotency, 재전송 횟수/간격, attempt 조회 | R01 | 미정; 무제한 재전송 금지 |
| OPS-P07 | incident severity 소유 및 등급 변경 승인 주체 | R01/R03/운영자 | 논리 분류는 R03 제안 |
| OPS-P08 | 운영자 acknowledgement 및 handoff 기록의 durable owner | R01/운영자 | 미정 |
| OPS-P09 | 운영자 수동 복구/위험 수용/승인 권한 및 감사 계약 | R01/R04/R05/운영자 | 미정 |
| OPS-P10 | incident 종료 및 정상 재개 승인 주체 | R01/R04/R05/운영자 | 논리 기준 제안, 실제 owner 미정 |
| OPS-P11 | 알림/evidence 보존 기간, 접근권한, 마스킹/폐기 | R01/보안/운영자 | 미정 |
| OPS-P12 | R05 effect/claim 결과와 incident의 연결 및 미해결 시 종료 금지 조건 | R05/R01 | 논리 분리; API 미정 |
| OPS-P13 | 전문 AI stop, 비용 정산, 종료 및 incident 상태 연계 | R01/R05/R03 | v0.7 논리 분리; durable 계약 미정 |
| OPS-P14 | 공통 장애의 영향 scope 및 여러 플랫폼 incident 연계/분리 기준 | R01/R03/운영자 | 미정 |
| OPS-P15 | P0/P1/P2/INFO 분류를 실제 운영 위험 기준에 매핑하는 정책 | 운영자/R01 | 논리 초안, 운영 승인 대기 |

## 13. 결론 및 적용 경계

본 v0.1은 v0.7의 MI/MR/S01~S08 구조와 3단계 복구 명세, 5단계 전문 AI 권한 명세를 바탕으로 운영자 개입·알림·acknowledgement·escalation·복구·incident 종료의 논리 기준을 구체화한 R03 초안이다.

핵심:
- incident 확인 시 긴급 알림은 전문 AI 결과를 기다리지 않는다.
- 동일 scope에서 두 버전의 실제 FAIL 근거가 없으면 양쪽 FAIL로 단정하지 않는다.
- incident, alert delivery, operator acknowledgement, 업무 결과, 저장/전환/복구 결과는 각각 분리한다.
- 알림 전달 실패 시 원래 severity를 유지하고 대체 경로/운영자 인계를 수행한다.
- R05 외부 효과 결과는 R05가 소유하며 SEND_UNKNOWN 이후 동일 write를 재실행하지 않는다.
- operator ACK는 해결·승인·재개가 아니다.
- health PASS만으로 재개하지 않으며 active, consumer, admission, R04/R05 호환성과 effect 확인을 요구한다.
- incident 종료와 alert 종료는 별개다.
- 채널·수신자·SLA·재전송·durable owner는 R01 및 운영자 협의 전까지 미정이다.

- v0.7 변경: 없음.
- 1~5단계 선행 명세 변경: 없음.
- DB/API 변경: 없음.
- 실제 알림/온콜 채널 실행: 미실행.
- 실제 운영자 인계/복구 실행: 미실행.
- 외부 플랫폼 실행: 미실행.
- 전문 AI 예외 실행 정책 활성화: 안 함.
- R01/R04/R05 공동 운영 계약 확정: 없음.
