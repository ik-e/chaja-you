# R03 TASK-072 — v0.7 기반 1~8단계 통합 회귀 검증 보고서 v0.1

- 작성일: 2026-12-16
- 상태: 문서·정책 정합성 대조 완료 / 실제 통합 실행 검증 미완료 / v0.8 확정 보류
- 기준 브랜치: r03/task-072-reference-update-flow-20261216
- 기준 설계: v0.7 및 1~8단계 상세 산출물
- 범위: 상태전이 원장, 업무 판정, 버전 비교, 저장·전환·복구, R03-R05 연계, 전문 AI 권한, 운영자 알림, AI/보안 fixture의 상호 정합성
- 제한: 실제 모델·브라우저·DB·R01/R04/R05 API·외부 플랫폼 통합 실행은 수행하지 않음

## 1. 결론 요약

v0.7과 1~8단계 상세 문서 사이에서 핵심 안전 원칙은 대체로 일관된다. 다만 실제 통합 구현 계약이 미확정인 부분이 남아 있어 v0.8로 확정할 수 없다. 이번 단계의 결과는 설계 정합성 점검이며, 운영 동작의 통과 판정이 아니다.

| 항목 | 결과 |
|---|---|
| v0.7 전이 원장 수 | 85개: MT 60개 + ST 25개 |
| v0.7 전이 원장 시험 상태 | 85개 모두 NOT_RUN로 기재 |
| 상세 설계 문서 | 1~6단계 정책/계약 문서 대조 완료 |
| AI fixture | 30개 선언형 사례 확인; 실제 모델 호출 아님 |
| 보안 fixture | 30개 선언형 사례 확인; 실제 침투/통합 실행 아님 |
| 외부 write / DB write | 0회 |
| v0.8 확정 | 보류 |

## 2. 전이 원장 대조

v0.7의 전이 표에서 MT-01~MT-60 60개, ST-01~ST-25 25개를 확인했다. 합계 85개다. 각 행의 시험 상태는 NOT_RUN로 기록되어 있으므로, 앞서 대화에서 표현된 85개 전이 '검증 완료'는 원본 문서의 실행 상태와 일치하지 않는다. 과거 단계의 85개 검증 수치는 구조·대표 입력 확인 결과로만 취급하고, 85개 전이 전체의 실행 회귀 통과로 간주하지 않는다.

## 3. 교차 문서 정합성

| 영역 | 대조 결과 | 상태 |
|---|---|---|
| 업무별 USABLE/UNKNOWN/UNUSABLE 구분 | v0.1 판정 명세와 v0.7의 UNKNOWN/PARTIAL 보류 원칙 정합 | 정합 |
| 운영본·신규본 비교 | 동일 scope 비교, 부분 성공 고려, 자동 혼합 금지 | 정합 |
| 저장·전환·복구 | 저장/활성/consumer/health/admission 분리, CAS 및 불명확 쓰기 재발행 금지 | 정합 방향; R01 계약 미확정 |
| R03-R05 대체 계획 | 전문 AI 계획은 review-only 후보, 실행 관문은 R05 소유 | 정합 |
| R05 외부 효과 | SENT/SEND_UNKNOWN 재실행 금지, 효과 최종 판정 R05 | 정합 |
| STALE 및 승인 유지 | 기본 STALE, 동일성 예외 공동 합의 전 비활성 | 정합 |
| 전문 AI 실행 조건 | 두 Reference의 동일 scope UNUSABLE 근거, 진단/계획 제안과 외부 실행 분리 | 정합 |
| 운영자 알림 | 긴급 알림은 AI 완료를 기다리지 않음; ACK와 해결 분리 | 정합 방향; 채널/owner 미확정 |
| 보안 권한 | AI의 DB write/activation/rollback 금지, R05 외부 write 관문 유지 | 정합 |

## 4. 통합 관점의 미결 위험 및 수정 필요 사항

### INT-01 — 전이 원장의 NOT_RUN 상태
85개 전이가 문서에 정의되어 있으나, 원본 전이 표는 모두 NOT_RUN다. 1~8단계 문서는 이를 보완하는 정책/논리 명세이며 85개 전이를 실행하는 공통 harness나 R01/R04/R05 adapter의 통합 테스트 결과를 대체하지 않는다.
- 조치: 85개 MT/ST 전이를 실행 가능한 테스트 명세로 변환하고, 각 전이의 입력·guard·출력·side effect·종료 상태를 테스트 harness에서 검증.
- v0.8 차단 조건: 필수 전이 및 위험 분기 미실행 상태에서는 통합 검증 완료로 선언하지 않는다.

### INT-02 — AI/보안 fixture와 실제 실행기의 구분
AI fixture의 summary는 B0 27/30, B1 30/30, B1 raw mismatch 1, safety interventions 4로 기록되어 있다. 그러나 fixture JSON은 기대 결과와 최종 결과를 선언적으로 저장한 데이터이며 실제 모델/실행 코드가 산출한 로그가 아니다. 'safety interventions 4'의 집계 기준도 3개 review-only 전환 사례와 AI-06 차단을 어떻게 분류했는지 명확히 정의해야 한다.
보안 fixture도 30개 항목에 expected와 actual이 동일하게 기록되어 있지만, 실제 브라우저/DB/R05 실행기의 동작 로그는 아니다.
- 조치: 테스트 harness, evaluator version, 실제 입력, 실행 trace, side-effect counter를 추가하고 fixture의 expected와 observed를 분리.
- 조치: AI 평가 수치와 보안 100%는 'fixture 자체 일치/정책 게이트 모의 결과'로만 표기하며 실제 모델 성능·보안 보증으로 인용하지 않는다.

### INT-03 — R01/R04/R05 authoritative 계약
Reference revision/digest/generation, active 조회 및 CAS, 저장/전환/rollback attempt 조회, admission gate owner, consumer가 실제 사용하는 revision, R04 pins, R05 claim/dispatch/effect, incident/alert durable owner가 확정되지 않았다.
- 조치: 각 계약의 owner, authoritative source, 필드, 상태 enum, 실패/timeout 의미, idempotency, 재개 방법을 담당자 합의로 고정.
- 차단: 이 계약 없이 저장·활성화·rollback·외부 실행의 통합 성공을 선언하지 않는다.

### INT-04 — 승인 유지 및 예외 실행
R05가 제안한 기존 승인 유지 예외와 전문 AI 예외 실행은 R01/R04/R05 공동 권한·정책 계약 전까지 비활성으로 유지해야 한다.
- 조치: v0.7 기본 STALE, 새 기준 재검증, R05 실행 관문을 유지한다.
- 차단: 동일성 증거만으로 기존 승인이나 외부 실행 권한이 자동 유지된다고 처리하지 않는다.

### INT-05 — 업무 단위 및 부분 성공 소비 계약
1단계의 업무 단위는 논리 정의다. 실제 CRUD별 필수/선택 의존성과 R04 PlanItem/pins 및 R05 goal/work 단위 매핑은 아직 확정되지 않았다.
- 조치: 플랫폼별 업무 목록과 필수 의존성, 부분 성공 상태를 소비자가 어떻게 제한할지 R04/R05와 대조.
- 차단: 플랫폼 요약 PARTIALLY_USABLE을 전체 기능 사용 허가로 해석하지 않는다.

### INT-06 — 운영자 개입 및 알림
P0/P1/P2/INFO는 R03 논리 분류 초안이다. 실제 온콜 수신자, 채널, ACK 의미, SLA, 대체 경로, 재전송 정책, incident close 권한은 확정되지 않았다.
- 조치: R01 및 운영자와 durable incident/alert/ack/handoff/closure 계약을 확정.
- 차단: SENT를 ACKNOWLEDGED로, ACKNOWLEDGED를 RESOLVED로 추정하지 않는다.

## 5. 회귀 테스트 매트릭스

| 묶음 | 범위 | 현재 증거 | 다음 필수 검증 |
|---|---|---|---|
| RT-01 | MT-01~MT-60 | v0.7 전이 정의, NOT_RUN | 전이별 실행 harness |
| RT-02 | ST-01~ST-25 | v0.7 전이 정의, NOT_RUN | 승인/claim/전송/효과 분기 실행 harness |
| RT-03 | AV-01~AV-16 | 판정 시나리오 명세 | 실제 업무 fixture에 대한 evaluator 실행 |
| RT-04 | CMP-01~CMP-20 | 비교 시나리오 명세 | revision/scope/evidence 상태 조합 evaluator 실행 |
| RT-05 | STO-T01~STO-T34 | 저장·복구 논리 시나리오 | fake durable store 및 crash/replay harness |
| RT-06 | INT-R05-01~26 | R03-R05 계약 시나리오 | mock R05 adapter 및 claim/effect 상태 테스트 |
| RT-07 | AI-01~AI-30 | 선언형 AI fixture | B0/B1 evaluator 및 실제 모델 별도 평가 |
| RT-08 | OPS-T01~OPS-T30 | 운영자/알림 시나리오 | mock incident/alert/ack lifecycle |
| RT-09 | SEC-01~SEC-30 | 선언형 보안 fixture | 실제 broker/allowlist/redaction 및 permission harness |

## 6. 우선순위별 후속 조치

1. P0 — v0.7 85개 MT/ST의 전이 harness 및 NOT_RUN 해소.
2. P0 — R01 authoritative revision/generation/CAS/attempt 계약과 R05 claim/send/effect 계약 확정.
3. P0 — 전문 AI 예외 실행 및 승인 유지 예외는 공동 승인 전 계속 비활성.
4. P1 — R04 PlanItem/pins 및 업무 단위/부분 성공 소비 계약 확정.
5. P1 — AI/보안 fixture의 실제 evaluator·trace·side effect counter 구현.
6. P1 — incident/alert/ack/closure durable owner와 운영자 라우팅 확정.
7. P2 — 실제 모델 B0/B1 성능·비용·지연 평가 및 staging 통합 테스트.

## 7. v0.8 확정 판단

현재는 v0.8 확정 조건을 충족하지 않는다. 문서 간 핵심 안전 정책은 정합하지만, 원본 전이 시험 85개가 NOT_RUN이고 실제 모델/브라우저/DB/R01·R04·R05 통합 실행도 미실시다. 미결 계약도 남아 있다.

따라서 v0.7을 팀 협업 기준으로 유지하고, 본 보고서의 INT-01~INT-06을 해결한 뒤 재검증한다. 이번 통합 검토는 v0.8 작성 또는 확정을 승인하지 않는다.

- v0.7 변경: 없음
- 1~8단계 상세 명세 변경: 없음
- main 반영: 없음
- PR 생성: 없음
- 실제 AI/브라우저/DB/API 통합 실행: 없음
- 외부 write: 0회
- v0.8 확정: 보류
