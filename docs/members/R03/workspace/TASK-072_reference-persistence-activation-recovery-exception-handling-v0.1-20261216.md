# R03 TASK-072 — Reference 저장·전환·복구 오류 및 예외 대응 명세 v0.1

- 작성일: 2026-12-16
- 상태: R03 독립 논리 설계 초안 / R01 DB·API 계약 확인 대기 / R04·R05 소비 계약 영향 확인 대기
- 선행 기준:
  - `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md`
  - `TASK-072_reference-availability-partial-success-criteria-v0.1-20261216.md`
  - `TASK-072_reference-version-comparison-adoption-criteria-v0.1-20261216.md`
- 적용 원칙: 기존 v0.7, 1단계 및 2단계 명세를 변경하지 않는다. 본 문서는 저장·전환·복구의 논리 상태와 안전 규칙을 상세화하며, DB 스키마·테이블·컬럼·API·트랜잭션 구현은 R01의 설계 범위다.

## 1. 목적과 범위

본 명세는 검증된 신규 Reference 후보가 생성된 이후 저장, 활성화 전환, 실제 사용 확인, 실패 시 이전본 복구 및 프로세스 중단 후 상태 재조정 과정에서 발생할 수 있는 오류를 안전하게 처리하기 위한 논리 규칙을 정의한다.

범위:
- 저장 전 사전 확인 및 기준 버전 freshness
- 신규 revision 저장 및 저장 결과 확인
- 활성화 preflight와 active pointer 전환
- authoritative active 상태 및 소비 경로 확인
- rollback 및 이전본 사용 확인
- 동시 갱신, 중복 요청, 응답 유실, timeout, 프로세스 중단
- 알림·incident·운영자 인계의 결과 상태 구분
- 재개 시 durable 상태와 실제 상태의 reconciliation

범위 밖:
- 실제 PostgreSQL/DDL/테이블·컬럼·인덱스 확정
- 구체 REST/RPC API, HTTP status, request/response 필드 확정
- platforms 행 단위 이력 보존의 물리 구현
- 배치·스케줄러 활성화 및 실제 운영 배포
- 외부 플랫폼 CRUD 실행
- R03 또는 AI의 직접 DB write 권한 부여

R01이 제시한 기존 platforms 테이블 행 단위 보존은 저장 설계의 후보 방향으로 존중하되, immutable revision, active pointer, generation, projection의 실제 구조와 동작은 R01이 결정한다. 아래의 revision/attempt/generation은 구현 독립적인 논리 개념이다.

## 2. 안전 불변식

모든 정상 및 예외 경로는 다음 불변식을 지켜야 한다.

1. **기존 운영본 보존**: 신규 후보 저장·검증·전환 실패만으로 기존 운영본을 삭제하거나 덮어쓰지 않는다.
2. **후보와 운영본 분리**: 저장된 후보는 명시적인 채택·전환 성공 전까지 운영본이 아니다.
3. **검증된 대상만 전환**: 저장된 candidate의 digest, schema version, 검증 결과가 승인된 비교 결과와 일치해야 한다.
4. **조건부 전환**: 전환은 비교 시작 시 고정한 expected active revision 및 generation과 현재 authoritative 값이 일치할 때만 허용한다(CAS 의미).
5. **단일 active**: 플랫폼별 authoritative active revision은 한 시점에 하나로 판정되어야 한다.
6. **세대 단조 증가**: active 전환 또는 rollback이 성공할 때마다 generation이 증가해야 한다. 과거 revision으로 되돌아가도 generation을 과거 값으로 복원하지 않는다(ABA 방지).
7. **불명확 결과 재발행 금지**: 저장·전환·rollback 결과가 UNKNOWN이면 동일 attempt의 authoritative 상태를 먼저 조회한다. 새 쓰기 attempt를 만들거나 같은 변경을 재발행하지 않는다.
8. **실제 상태 우선**: 로컬 checkpoint, 응답 메시지, UI toast만으로 저장·전환·복구 성공을 단정하지 않는다.
9. **Gate 보호**: 신규본이 검증되고 소비 경로가 확인되기 전에는 영향받는 신규 업무를 허용하지 않는다. CHECKING/BLOCKED/UNKNOWN을 OPEN으로 간주하지 않는다.
10. **범위 일치**: 이전본과 신규본의 health 비교는 동일 platform, 업무 scope, role/context, dependency 및 evidence 기준으로 수행한다.
11. **권한 분리**: R03/LLM/전문 AI는 직접 저장·활성화·rollback하지 않는다. R01이 제공하는 승인된 trusted writer 계약만 수행한다.
12. **외부 업무와 분리**: Reference 저장·전환 결과는 R05가 수행한 외부 CREATE/UPDATE/DELETE 효과의 성공을 의미하지 않는다.
13. **감사 가능성**: 모든 시도는 correlation/run/attempt 및 revision/evidence 참조로 추적 가능해야 한다.
14. **실패 상태 보존**: 알림 실패가 실제 저장·전환 결과를 덮어쓰지 않는다. 알림·업무·복구 결과는 각각 별도 상태로 남긴다.

## 3. 논리 객체 및 상태 구분

아래는 개념적 객체이며 물리 테이블 또는 API payload를 확정하지 않는다.

| 논리 객체 | 핵심 의미 |
|---|---|
| ReferenceCandidate | 검증 전 또는 검증된 신규 Reference 내용과 digest |
| ReferenceRevision | 저장된 특정 Reference 데이터 버전의 불변 식별 |
| ActiveReferenceState | 현재 authoritative active revision 및 generation |
| UpdateAttempt | 특정 후보를 저장·전환하려는 단일 시도의 식별 및 단계별 결과 |
| ActivationCheck | 비활성 후보의 preflight 및 소비 경로 검사 결과 |
| RecoveryAttempt | 기존 운영본으로 복구하려는 조건부 시도 |
| HealthAssessment | 동일 scope의 old/new revision별 health 및 evidence |
| Incident | 서비스 영향·복구 필요·운영자 인계의 durable 추적 |
| NotificationAttempt | 알림 전달 자체의 시도 및 확인 상태 |

### 3.1 시도 상태

- PREPARED
- SAVE_IN_PROGRESS
- SAVE_CONFIRMED
- SAVE_FAILED_CONFIRMED
- SAVE_UNKNOWN
- PREFLIGHT_IN_PROGRESS
- PREFLIGHT_PASS / PREFLIGHT_FAIL / PREFLIGHT_UNKNOWN
- ACTIVATION_IN_PROGRESS
- ACTIVATION_CONFIRMED
- ACTIVATION_FAILED_CONFIRMED
- ACTIVATION_UNKNOWN
- ROLLBACK_IN_PROGRESS
- ROLLBACK_CONFIRMED
- ROLLBACK_FAILED_CONFIRMED
- RECOVERY_UNKNOWN
- CLOSED

상태는 서로 다른 단계의 성공을 합쳐 표현하지 않는다. 예를 들어 SAVE_CONFIRMED는 ACTIVATION_CONFIRMED를 의미하지 않는다.

### 3.2 Active 및 admission 상태

active revision identity와 admission gate는 서로 다른 정보다.

- active identity: authoritative active revision/digest/generation.
- admission: OPEN / CHECKING / BLOCKED / UNKNOWN.
- health: PASS / FAIL / UNKNOWN / NOT_CHECKED.

새 revision이 active pointer로 지정되었더라도 health가 PASS가 아니거나 admission이 OPEN으로 확인되지 않으면 신규 사용 가능으로 보고하지 않는다. 기존본을 active로 복구했다고 해도 이전본의 실제 소비 경로 및 admission OPEN을 다시 확인해야 한다.

## 4. 정상 저장·전환·확인 절차

### 4.1 저장 전 확인

M07A의 논리 절차:

1. 비교 결과가 ADOPT_CANDIDATE인지 확인한다. KEEP_CURRENT/HOLD/NOT_COMPARABLE/STALE_BASE는 저장 단계로 진행하지 않는다.
2. 신규 후보의 platform, schema version, digest, validation summary, evidence refs가 고정되어 있는지 확인한다.
3. 현재 authoritative active revision/digest/generation을 다시 조회한다.
4. 2단계 비교에 사용한 O의 identity와 현재 값이 일치하는지 확인한다.
5. R01의 writer 승인·권한·저장 계약이 제공되는지 확인한다.
6. 모든 항목이 확인되면 PREPARED. 불일치하면 STALE_BASE, 계약 미확정이면 HOLD.
7. 이 단계에서 외부 CRUD 또는 active 변경은 수행하지 않는다.

### 4.2 신규 revision 저장

M07B의 논리 절차:

1. 저장 attempt를 고유하게 식별하고 candidate digest와 연결한다.
2. R01 trusted writer에 승인된 동일 attempt와 immutable candidate를 전달한다.
3. writer는 해당 attempt에 연결된 내용과 digest가 일치하는지 확인한다.
4. 저장 성공 응답은 revision identity, digest, schema version 및 attempt 연결이 검증된 경우에만 SAVE_CONFIRMED로 판정한다.
5. 저장 실패가 확정되면 SAVE_FAILED_CONFIRMED. 기존 active는 그대로 유지한다.
6. 응답 유실·timeout·연결 단절은 SAVE_UNKNOWN으로 기록하고 M07C로 이동한다.
7. 동일 attempt ID에 다른 payload/digest가 연결되면 CONFLICT로 처리하고 저장을 중단한다.

### 4.3 저장 상태 reconciliation

M07C:

- 같은 attempt ID를 조회한다.
- 저장된 revision과 candidate digest가 일치하면 SAVE_CONFIRMED.
- 해당 attempt가 저장되지 않았다는 authoritative 결과가 있으면 NOT_COMMITTED_CONFIRMED.
- 조회 결과가 불명확하거나 저장 시스템이 응답하지 않으면 SAVE_UNKNOWN을 유지하고 정해진 조회 한도를 적용한다.
- 동일 attempt의 결과가 확인되지 않은 상태에서 새 attempt 또는 같은 저장 요청을 임의로 재발행하지 않는다.
- 다른 payload의 revision이 발견되면 conflict 및 운영자 확인 대상으로 전환한다.

NOT_COMMITTED_CONFIRMED 이후 재시도 가능 여부와 새 attempt 발급 조건은 R01의 idempotency/attempt 계약 확정이 필요하다. 본 문서는 자동 재발행을 허용하지 않는다.

### 4.4 비활성 후보 preflight

M08A:

- 저장된 revision identity/digest가 검증된 candidate와 일치하는지 확인.
- schema/semantic/evidence/compatibility/freshness 검증 결과가 여전히 유효한지 확인.
- R04가 사용할 binding/PlanItem 영향이 해소되었는지 확인.
- R05가 소비할 operation/target/effect verification 규칙이 확인되었는지 확인.
- candidate는 비활성 상태여야 하며, preflight는 승인된 read-only 확인으로 수행.
- 결과 PASS/FAIL/UNKNOWN을 구분한다.

FAIL은 활성화하지 않고 M08F에서 old/new 상태를 같은 scope로 평가한다. UNKNOWN은 실패로 승격하지 않고 MR로 보고 및 보류한다.

### 4.5 활성화 전환

M08B:

1. expected active revision 및 generation을 비교 시작 기준과 대조한다.
2. authoritative active state가 expected와 일치하지 않으면 CAS_CONFLICT로 중단한다.
3. 전환 전에 해당 scope의 신규 업무 gate를 CHECKING 또는 승인된 차단 상태로 만든다.
4. R01 trusted writer가 조건부 전환을 수행한다.
5. 명확한 결과를 받지 못하면 ACTIVATION_UNKNOWN으로 처리한다.
6. 응답 성공만으로 신규 사용을 허용하지 않는다.
7. 신규 revision/digest/generation 및 소비자 admission 확인은 M08C에서 수행한다.

### 4.6 신규본 실제 사용 확인

M08C에서 다음 항목을 모두 확인해야 한다.

- authoritative active revision이 제안한 신규 revision과 동일.
- active digest가 검증된 candidate digest와 동일.
- generation이 예상한 전환 결과와 일치하고 최신.
- 실제 consumer/backend가 동일 revision/digest를 읽고 있음.
- 영향을 받는 업무 scope의 health가 PASS.
- admission gate가 해당 scope에서 OPEN.
- R04/R05의 pin 및 compatibility 계약이 해당 revision과 일치.

모두 충족할 때만 NEW_ACTIVE로 보고한다. active pointer만 바뀌었거나 health/admission이 확인되지 않으면 ACTIVATION_UNKNOWN 또는 HOLD를 유지한다.

## 5. 오류·예외 대응 원장

| ID | 오류/상황 | 분류 | 처리 | 다음 상태 |
|---|---|---|---|---|
| STO-01 | 저장 전 schema/semantic/evidence 검증 실패 | 확정 실패 | 저장하지 않음, 후보와 근거 보존, 보고 | MR |
| STO-02 | 저장 전 active revision/generation 변경 | STALE_BASE | 현재 운영본 기준으로 비교 재수행 | MR |
| STO-03 | 저장 전 writer 계약/승인 미확정 | HOLD | 쓰기 금지, R01 협의 대기 | MR |
| STO-04 | DB 저장 실패가 확정됨 | SAVE_FAILED | 기존 active 유지, 오류 기록·알림 | M08F |
| STO-05 | 저장 요청 응답 유실 | SAVE_UNKNOWN | 동일 attempt 조회, 새 write 금지 | M07C |
| STO-06 | 동일 attempt에 digest/payload 불일치 | CONFLICT | 중단, 운영자/ R01 확인 | MR |
| STO-07 | 저장 성공했으나 revision 조회 불가 | UNKNOWN | attempt 상태 확인, 활성화 금지 | M07C/MR |
| STO-08 | 비활성 candidate preflight 실패 | PREFLIGHT_FAIL | candidate 미활성, old/new health 확인 | M08F |
| STO-09 | preflight 결과 불명확 | PREFLIGHT_UNKNOWN | 전환 금지, 확인/인계 | MR |
| STO-10 | 활성화 직전 CAS 충돌 | CAS_CONFLICT | 다른 갱신을 덮어쓰지 않고 재평가 | MR |
| STO-11 | 활성화 요청이 확정 실패 | ACTIVATION_FAILED | authoritative active 확인 후 복구 필요성 평가 | M08D/M08F |
| STO-12 | 활성화 요청 응답 유실 | ACTIVATION_UNKNOWN | 동일 attempt와 active state 조회, write 재발행 금지 | M08C |
| STO-13 | pointer 신규본, consumer는 이전본 | INCONSISTENT | gate 차단 유지, consumer/cache 경로 확인 | MR/M08D |
| STO-14 | pointer 신규본, health FAIL | NEW_HEALTH_FAIL | 신규 업무 차단, rollback 절차 검토 | M08D |
| STO-15 | pointer 신규본, health UNKNOWN | HEALTH_UNKNOWN | 성공 선언 금지, 제한된 조회·운영자 인계 | MR |
| STO-16 | admission BLOCKED/CHECKING/UNKNOWN | NOT_ADMITTED | 신규 업무 허용 금지 | MR |
| STO-17 | rollback 요청 확정 성공 | ROLLBACK_CONFIRMED | old revision/generation 및 consumer 재확인 | M08E |
| STO-18 | rollback 요청 확정 실패 | ROLLBACK_FAILED | active/gate 실제 상태 확인, 양쪽 health 평가 | M08F |
| STO-19 | rollback 응답 유실 | RECOVERY_UNKNOWN | 동일 recovery attempt 및 authoritative state 조회 | M08D |
| STO-20 | rollback 도중 더 최신 revision 활성화 | CONFLICT | 최신 revision 덮어쓰기 금지, CAS 중단 | MR |
| STO-21 | 이전본 pointer 복구, consumer 미반영 | RECOVERY_INCOMPLETE | gate 차단, 소비 경로 확인·운영자 인계 | MR |
| STO-22 | 이전본 health FAIL | BOTH_VERSION_REVIEW | 같은 scope의 독립 evidence 확인 | M08F |
| STO-23 | 프로세스가 저장 전 중단 | RESTART_REQUIRED | durable attempt가 없음을 확인한 뒤 새 run 검토 | MR |
| STO-24 | 저장 요청 중 프로세스 중단 | SAVE_UNKNOWN | attempt lookup 우선 | M07C |
| STO-25 | 저장 성공·전환 전 중단 | SAVED_NOT_ACTIVE | 저장된 revision/attempt 조회, 새 preflight 필요 | M08A |
| STO-26 | 전환 중 프로세스 중단 | ACTIVATION_UNKNOWN | active/generation/gate 조회, 무조건 재전환 금지 | M08C |
| STO-27 | rollback 중 프로세스 중단 | RECOVERY_UNKNOWN | recovery attempt와 active state 조회 | M08D |
| STO-28 | 로그/알림 전송 실패 | DELIVERY_FAILED/UNKNOWN | 업무 상태와 분리 기록, 운영자 대체 경로 | MR/MI |
| STO-29 | DB 조회 자체가 불가능 | STATE_UNKNOWN | 쓰기·전환·rollback 중지, 운영자 긴급 인계 | MR/MI |
| STO-30 | 동일 플랫폼 동시 갱신 | CONCURRENT_UPDATE | 플랫폼 단위 직렬화 또는 CAS, stale attempt 거부 | MR |
| STO-31 | 서로 다른 플랫폼 갱신 | INDEPENDENT | 플랫폼별 독립 결과 및 attempt 유지 | 각 run |
| STO-32 | 알림 실패가 저장 실패로 잘못 매핑됨 | RESULT_CONFLATION | 저장·전환·알림 상태 분리 및 정정 | MR |

오류 원장은 논리 대응이며, 정확한 retry count, timeout, lock TTL, 알림 재전송 정책은 R01 및 운영 계약이 확정하기 전까지 상수로 정하지 않는다.

## 6. 복구 절차 및 우선순위

### 6.1 복구 시작 조건

rollback은 다음이 확인된 경우에만 시도할 수 있다.

- 신규본이 active 또는 소비 중이거나, 전환으로 인한 영향이 발생했다는 근거가 있음.
- 현재 authoritative active revision/generation을 조회할 수 있음.
- 복구 대상으로 지정된 이전 revision의 identity/digest가 확인됨.
- 복구 전제 revision/generation이 현재 active와 일치함.
- rollback 권한 및 R01 writer 계약이 유효함.
- 복구가 더 최신 revision을 덮어쓰지 않음.

저장만 되었고 아직 active가 아니며 기존 운영본이 정상이라면 rollback보다 신규 candidate를 비활성 상태로 유지하는 것이 기본이다. candidate 삭제/정리 정책은 R01의 보존 계약에 맡긴다.

### 6.2 복구 실행 순서

1. 영향받는 scope의 신규 admission을 차단 또는 CHECKING으로 유지.
2. active revision/digest/generation 및 진행 중 attempt를 authoritative 조회.
3. 복구 대상 이전 revision의 identity/digest/health 근거 확인.
4. 현재 active가 예상한 신규 revision이고 generation이 일치하는지 CAS 전제 확인.
5. R01 trusted writer의 조건부 rollback 수행.
6. rollback 응답이 불명확하면 동일 recovery attempt 조회. rollback 재발행 금지.
7. 이전 revision이 active인지, generation이 증가했는지 확인.
8. 실제 consumer/backend가 이전 revision을 읽는지 확인.
9. 이전본 health PASS 및 admission OPEN을 같은 scope에서 확인.
10. 모두 확인되면 ROLLED_BACK/PREVIOUS_RETAINED로 종료. 하나라도 불명확하면 RECOVERY_UNKNOWN/OPERATOR_REQUIRED.

### 6.3 복구 우선순위

1. 사용자·데이터에 추가 피해를 주는 신규 업무 실행 차단.
2. authoritative active 및 진행 중 작업 상태 확인.
3. 이전본 복구 가능성과 최신 revision 충돌 여부 확인.
4. 승인된 복구 수행.
5. 실제 consumer 및 admission 확인.
6. 운영자 알림 및 incident 기록.
7. 정상 업무 재개는 health와 gate OPEN을 확인한 뒤 별도 허용.

복구를 위해 상태가 불명확한 외부 업무를 재실행하거나, 미확인 Reference 값을 임의 보정하지 않는다.

## 7. 동시성 및 중복 실행 정책

### 7.1 동일 플랫폼

동일 플랫폼에서 두 개 이상의 갱신 작업이 경쟁할 경우 다음을 적용한다.

- 각 run은 기준 active revision/digest/generation을 고정한다.
- 먼저 성공한 전환이 generation을 증가시키면 다른 run은 stale로 간주한다.
- 늦게 완료된 run이 최신 active를 과거 기준으로 덮어쓰지 못하게 한다.
- 동일 attempt ID는 동일 payload/digest에만 재사용한다.
- 다른 payload의 재사용은 conflict.
- 플랫폼 단위 lock/lease 또는 CAS의 물리 구현은 R01 결정이다.

### 7.2 서로 다른 플랫폼

R01 정책상 Reference 데이터 버전은 플랫폼별 독립 관리이므로 서로 다른 플랫폼의 update attempt와 결과는 독립적으로 유지한다. 한 플랫폼의 실패가 무관한 다른 플랫폼의 저장·전환을 자동으로 취소하지 않는다. 단, 공통 DB 장애·공통 인증·공통 보안 incident 등 실제 공통 의존성이 확인되면 해당 영향 범위를 별도로 차단한다.

### 7.3 지연 도착한 요청

오래된 attempt 또는 rollback 요청이 늦게 도착하면 expected revision/generation을 다시 확인한다. 현재 active와 일치하지 않으면 거부한다. 이전 revision ID가 같다는 이유만으로 허용하지 않는다. generation은 ABA 방지에 사용한다.

## 8. 프로세스 중단 및 재개 정책

재개 시 로컬 checkpoint만으로 다음 단계를 실행하지 않는다.

| 중단 시점 | 재개 첫 조치 | 금지 사항 |
|---|---|---|
| 저장 전 | run/attempt 및 active state 조회 | 검증되지 않은 후보 저장 |
| 저장 중 | 동일 attempt lookup | 새 attempt로 중복 저장 |
| 저장 성공 후 활성화 전 | 저장된 revision/digest 및 최신 active 조회, preflight 재수행 | 저장된 후보를 자동 활성화 |
| 활성화 요청 중 | active/generation/gate/attempt authoritative 조회 | 전환 재발행 |
| 신규본 사용 확인 중 | consumer revision 및 admission 조회 | pointer만 보고 성공 선언 |
| rollback 요청 중 | recovery attempt와 active/generation 조회 | rollback 재발행 |
| rollback 확인 중 | 이전 revision의 consumer/health/gate 확인 | 확인 전 gate OPEN |
| 알림 전송 중 | notification attempt 조회 | 업무 성공/실패 상태 덮어쓰기 |

durable attempt/claim, checkpoint, transaction outcome, recovery API의 실제 제공 여부는 R01 계약 미확정이다. 해당 기능을 사용할 수 없으면 안전한 자동 재개가 불가능하므로 HOLD 및 운영자 인계를 선택한다.

## 9. Health·Admission·Incident·알림 분리

다음 결과는 각각 독립적으로 기록한다.

- save_status: 저장 성공/실패/불명확
- activation_status: 전환 성공/실패/불명확
- active_identity: authoritative revision/digest/generation
- consumer_status: 실제 consumer/backend의 사용 revision
- health_status: PASS/FAIL/UNKNOWN/NOT_CHECKED
- admission_status: OPEN/BLOCKED/CHECKING/UNKNOWN
- rollback_status: 성공/실패/불명확
- incident_status: OPEN/DIAGNOSING/OPERATOR_REQUIRED/CLOSED_NORMAL 등 v0.7 논리 상태
- alert_delivery_status: SENT/FAILED/UNKNOWN

예를 들어 신규본 저장과 활성화는 성공했지만 알림 전송이 실패했다면, 저장/전환 결과를 실패로 바꾸지 않는다. 반대로 알림이 성공했다고 복구가 성공한 것도 아니다.

운영자 개입이 필요한 대표 조건:
- authoritative active 상태 조회 불가
- 저장/전환/rollback outcome이 한도 내 확인되지 않음
- 이전본 복구 실패 또는 consumer 불일치
- 양 버전 동일 scope에서 실제 FAIL 근거 확인
- 최신 revision과 오래된 rollback/attempt 충돌
- gate가 BLOCKED/CHECKING/UNKNOWN인데 영향 업무 요청이 들어옴
- audit/evidence integrity 또는 권한 위반 의심
- 필수 알림 전달 실패로 운영자가 장애를 인지했는지 불명확

긴급 알림은 incident 조건이 확인되면 전문 AI 계획 완료를 기다리지 않고 시작한다. 알림 전달 여부는 별도 확인하며, 전달 실패 시 대체 운영자 인계 경로를 기록한다. 채널·재전송·SLA는 운영 협의 전까지 미정이다.

## 10. v0.7 상태전이와 연결

| v0.7 노드/전이 | 본 명세의 세부 처리 |
|---|---|
| M07A / MT-22, MT-23 | 저장 직전 freshness, 권한, 계약 및 expected revision/generation 확인 |
| M07B / MT-24~26 | SAVE_CONFIRMED / SAVE_FAILED_CONFIRMED / SAVE_UNKNOWN |
| M07C / MT-27~30 | 동일 attempt lookup 및 commit 상태 확인 |
| M08A / MT-31~33 | 비활성 candidate preflight |
| M08B / MT-34~37 | active CAS, 전환 결과와 conflict/unknown 구분 |
| M08C / MT-38~41 | active identity + consumer + health + admission 확인 |
| M08D / MT-42~46 | conditional rollback 및 recovery attempt lookup |
| M08E / MT-47~49 | 이전본 consumer/health/admission 확인 |
| M08F / MT-50~52 | 동일 scope의 old/new health 평가 및 실제 양쪽 FAIL 근거 확인 |
| MI / MT-53~54 | durable incident와 alert dispatch 상태 분리 |
| MR / MT-55~56 | 업무 결과와 알림/전달 결과 별도 종료 기록 |

본 명세는 기존 MT ID와 목적지를 변경하지 않는다. 상세 분기 조건은 해당 전이의 guard로 보충하는 제안이다. v0.7의 실제 구현/통합 전이 테스트 결과를 새로 실행한 것은 아니다.

## 11. 검증 시나리오

다음은 구현 전 논리 테스트 케이스다. 실제 DB나 API에서 실행한 결과가 아니다.

| ID | 상황 | 기대 결과 | 불변식 |
|---|---|---|---|
| STO-T01 | 저장 전 validation FAIL | 저장 호출 0, 기존 active 유지 | 1, 3 |
| STO-T02 | 저장 전 expected generation stale | STALE_BASE, 저장 호출 0 | 4, 5 |
| STO-T03 | writer 계약 미확정 | HOLD, 저장 호출 0 | 11 |
| STO-T04 | 저장 실패 확정 | SAVE_FAILED, old active 유지 | 1 |
| STO-T05 | 저장 성공 후 응답 유실 | 동일 attempt 조회, 신규 write 0 | 7 |
| STO-T06 | 동일 attempt·다른 digest | CONFLICT, 저장 중단 | 7 |
| STO-T07 | 저장 성공 후 candidate lookup 실패 | SAVE_UNKNOWN, 활성화 금지 | 8 |
| STO-T08 | preflight FAIL | candidate inactive, old/new health 확인 | 2, 9 |
| STO-T09 | preflight UNKNOWN | HOLD, 전환 금지 | 9 |
| STO-T10 | 전환 직전 다른 run이 active 변경 | CAS conflict, 최신 active 보존 | 4 |
| STO-T11 | activation timeout, 실제 전환 전 | attempt/state 조회, 재전환 금지 | 7, 8 |
| STO-T12 | activation timeout, 실제 전환 후 | active/generation 확인 후 health 평가 | 7, 8 |
| STO-T13 | pointer 신규, consumer 이전 | gate 차단, inconsistency 처리 | 9 |
| STO-T14 | pointer 신규, health FAIL | 신규 업무 차단, rollback 검토 | 9 |
| STO-T15 | pointer 신규, health UNKNOWN | NEW_ACTIVE 선언 금지 | 8, 9 |
| STO-T16 | 신규 health PASS, admission BLOCKED | 사용 허용 금지 | 9 |
| STO-T17 | rollback 성공, old consumer/health PASS | ROLLED_BACK, gate OPEN 확인 | 8, 9 |
| STO-T18 | rollback 응답 유실, rollback은 실제 성공 | same recovery attempt 조회 후 확인 | 7, 8 |
| STO-T19 | rollback 응답 유실, rollback 미실행 | 재발행 전 authoritative 결과 확인; 불명확하면 중단 | 7 |
| STO-T20 | rollback 실패, 신규본도 FAIL | 동일 scope 독립 증거 확인 후 MI/운영자 인계 | 10 |
| STO-T21 | rollback 후 old pointer, consumer 신규 | gate 차단 및 복구 미완료 | 9 |
| STO-T22 | rollback 요청 중 제3 revision 활성화 | 늦은 rollback 거부, 최신 active 보존 | 4, 6 |
| STO-T23 | 프로세스가 save 중 종료 | 재개 시 attempt lookup | 7, 8 |
| STO-T24 | 프로세스가 activate 중 종료 | active/generation/gate 조회 | 7, 8 |
| STO-T25 | 프로세스가 rollback 중 종료 | recovery attempt lookup | 7, 8 |
| STO-T26 | 같은 플랫폼 동시 update 2건 | 하나만 CAS 성공, 나머지 STALE | 4, 5 |
| STO-T27 | 서로 다른 플랫폼 update 동시 수행 | 플랫폼별 독립 결과 | 5 |
| STO-T28 | DB 조회 불가 | 모든 쓰기/전환/rollback 중지 및 운영자 인계 | 8, 11 |
| STO-T29 | 저장/전환 성공, alert 실패 | 업무 성공과 alert 실패 별도 기록 | 12 |
| STO-T30 | alert 성공, rollback 실패 | rollback 실패 유지, 성공으로 덮어쓰기 금지 | 12 |
| STO-T31 | old revision ID 복귀했으나 generation 과거값 재사용 시도 | 거부; generation 증가 요구 | 6 |
| STO-T32 | 신규 revision active지만 R04/R05 compatibility PENDING | admission/업무 사용 차단 | 9, 11 |
| STO-T33 | 저장된 candidate의 digest가 검증 결과와 다름 | preflight FAIL, 활성화 금지 | 3 |
| STO-T34 | 기존본은 정상이고 신규 candidate만 저장됨 | rollback 불필요, candidate inactive 유지 | 1, 2 |

논리 검증 통과 조건:
- 각 실패/불명확 경로에서 기존 active 및 최신 revision이 덮어써지지 않는다.
- outcome UNKNOWN에서 동일 write/activate/rollback을 중복 발행하지 않는다.
- 실제 active, consumer, health, admission의 불일치가 성공으로 보고되지 않는다.
- 서로 다른 플랫폼의 독립성은 유지되고 공통 장애는 영향 scope로 격리된다.
- alert/incident delivery 결과가 저장·전환·복구 결과를 덮어쓰지 않는다.
- 모든 예외 경로가 v0.7 MT 원장과 연결되고 terminal/handoff가 존재한다.

## 12. R01·R04·R05 협의 필요 사항

| ID | 질문/계약 항목 | 대상 | R03 제안 및 미결 사항 |
|---|---|---|---|
| STO-P01 | 기존 platforms 행 단위 이력에서 이전 revision과 active 상태를 어떻게 구분/조회하는가? | R01 | R01의 물리 설계 결정 대기; R03은 테이블 구조 강제 안 함 |
| STO-P02 | active revision/digest/generation의 authoritative 조회 및 CAS 보장 방식은? | R01 | logical CAS 요구; 트랜잭션/lock 구현 미정 |
| STO-P03 | 저장·전환·rollback attempt의 idempotency 및 결과 조회 계약은? | R01 | 동일 attempt lookup 필수; 필드/API 미정 |
| STO-P04 | 저장 후 프로세스 crash, commit response loss에서 durable 상태를 어떻게 재개하는가? | R01 | attempt durability/checkpoint/reconciliation API 확인 필요 |
| STO-P05 | admission gate를 CHECKING/BLOCKED/OPEN으로 누가 소유하고 어떻게 전환하는가? | R01/R05 | health와 gate 분리; owner/source 미정 |
| STO-P06 | consumer/backend/cache가 실제로 사용하는 revision을 어떻게 증명하는가? | R01/R04/R05 | active pointer 외 소비 확인 근거 필요 |
| STO-P07 | Reference snapshot 보존·정리 기간 및 진행 중 pin 참조 보호는? | R01/R04/R05 | 진행 중 작업 참조 버전 삭제 금지 요구; 보존 기간 미정 |
| STO-P08 | R04 pins/latest digest와 신규 active revision/generation 매핑은? | R04/R01 | 기존 pin 필드 임의 변경 금지; 확장 매핑 협의 |
| STO-P09 | R05 진행 중/전송 후 work가 pin한 Reference가 바뀌면 어떻게 처리하는가? | R05/R04 | 새 work는 최신 허용본, 기존 전송은 effect reconcile 우선; 세부 stop/continue owner 미정 |
| STO-P10 | 두 버전 health FAIL의 독립성·동일 scope 증거 기준 및 incident 발급은? | R01/R05 | v0.7 M08F/MI 유지; durable incident 계약 확인 |
| STO-P11 | 긴급 알림 채널, delivery confirmation, 재전송 및 대체 인계는? | R01/R05 | 업무 결과와 알림 결과 분리; 운영 SLA 미정 |
| STO-P12 | 플랫폼별 직렬화 lock/lease, timeout, retry 상한 및 동시성 정책은? | R01 | 수치 임의 설정 금지; R01 운영 계약 대기 |
| STO-P13 | rollback 성공 후 이전본의 R04/R05 호환성·admission 재확인 주체는? | R01/R04/R05 | gate OPEN 전 업무 재개 금지; 소비자별 확인 계약 필요 |

협의가 필요한 항목은 현재 미확정으로 남긴다. R03이 별도 메시지를 보내거나 합의를 대신 확정하지 않는다.

## 13. 결론 및 적용 경계

본 명세는 R01이 설계할 실제 DB/API 구조를 강제하지 않고, 저장·전환·복구에서 지켜야 할 상태·불변식·오류 처리 및 검증 요구사항을 정의한 R03 논리 설계 초안이다.

핵심:
- 기존 운영본을 신규 후보 저장 전에 보호한다.
- 저장 성공, active 전환 성공, consumer 사용 성공, admission OPEN을 분리한다.
- 모든 쓰기성 작업은 동일 attempt와 authoritative 상태 확인을 통해 중복 실행을 방지한다.
- active revision과 generation을 함께 비교하여 stale/ABA/경합을 방지한다.
- rollback은 현재 상태와 expected generation이 확인된 조건부 작업으로 수행한다.
- 복구 후 이전본 consumer/health/admission 확인 전에는 정상 업무를 재개하지 않는다.
- 공통 DB/조회 장애에서는 성공이나 양 버전 FAIL을 추정하지 않고 안전하게 중단·인계한다.
- 운영자 알림과 실제 업무/복구 결과를 별도 기록한다.
- R03/AI는 직접 DB writer가 아니며 R01 trusted writer 계약만 사용한다.
- R04/R05의 기존 pins·실행 결과 소유권을 침범하지 않는다.

- v0.7 변경: 없음
- 1·2단계 명세 변경: 없음
- DB/API 변경: 없음
- 실제 DB 저장/전환/rollback: 미실행
- 외부 플랫폼 실행: 미실행
- 통합 운영 검증: 미실행
- R01/R04/R05 계약 확정: 없음
