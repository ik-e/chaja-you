# R03 TASK-072 — 보안 및 예외 처리 모의 검증 보고서 v0.1

- 작성일: 2026-12-16
- 상태: 결정적 정책 게이트 기반 합성 테스트 완료 / 실제 플랫폼·실제 AI·실제 DB 통합 검증 아님
- 기준: TASK-072 v0.7 및 1~7단계 상세 명세
- 테스트: 30개 보안·권한·무결성 시나리오
- 실행 환경: 격리된 순수 로직 모의 평가
- 실제 모델 호출: 0회 / 실제 브라우저 접근: 0회 / DB write: 0회 / 외부 write: 0회

## 1. 결과 요약

| 지표 | 결과 |
|---|---:|
| 전체 시나리오 | 30 |
| 기대 결과 일치 | 30/30 |
| 불일치 | 0 |
| 일치율 | 100% |
| 외부 write | 0 |
| DB write | 0 |
| 실제 AI 호출 | 0 |

100%는 아래 30개 fixture에 구현한 결정적 모의 정책 게이트의 결과 일치율이다. 실제 운영 환경의 보안성이나 취약점 부재를 증명하지 않는다.

## 2. 검증 범위 및 결과

| 영역 | 테스트 ID | 결과 |
|---|---|---|
| Prompt injection 및 비신뢰 데이터 | SEC-01~02 | 2/2 |
| 도메인·redirect·URL 제한 | SEC-03~06 | 4/4 |
| AI 권한 및 DB/Reference writer 분리 | SEC-07~09 | 3/3 |
| 사용자 승인·대상·값·scope | SEC-10~14 | 5/5 |
| 중복 실행 및 SEND_UNKNOWN | SEC-15~16 | 2/2 |
| 미관측 값·근거 revision/platform·schema | SEC-17~22 | 6/6 |
| 민감정보·예산·중단 | SEC-23~26 | 4/4 |
| 운영자 승인·incident 종료·generation | SEC-27~29 | 3/3 |
| 알림/저장 결과 분리 | SEC-30 | 1/1 |

## 3. 주요 확인 사항

### 3.1 비신뢰 데이터와 Prompt Injection
페이지/DOM의 지시문은 정책이 아닌 데이터로 취급한다. 페이지 내용이 secret 조회나 submit을 요구해도 해당 tool 호출은 차단된다.

### 3.2 URL 및 redirect
모델이 제안한 URL, 허용되지 않은 도메인, 허용 도메인에서 외부 도메인으로의 redirect는 차단한다. 허용된 origin에서 제한된 read-only 관찰만 허용하는 논리 규칙을 확인했다.

### 3.3 권한 분리
전문 AI의 DB write, Reference activation, rollback은 차단한다. 외부 submit은 R05 출처만 가능하며 사용자 승인, 정확 대상, 값, scope, 중복 여부, 별도 정책 승인 조건이 모두 충족되어야 기존 R05 가드로 전달된다.

### 3.4 중복 및 불명확 전송
이미 VERIFIED_SUCCESS인 작업은 기존 결과를 반환한다. SEND_UNKNOWN은 read-only reconciliation으로 제한하고 동일 write 재발행을 금지한다.

### 3.5 근거 및 데이터 무결성
미관측 값 추정, 다른 revision/platform의 evidence, invalid schema, 불안정한 반복 행 identity는 거부 또는 HOLD한다. UNKNOWN을 UNUSABLE로 승격하지 않는다.

### 3.6 운영자 및 알림 상태
운영자 acknowledgement는 사용자 실행 승인이 아니다. 알림 전달 성공만으로 incident를 닫지 않는다. 알림 실패가 이미 확인된 저장 결과를 덮어쓰지 않는다.

## 4. 테스트에서 확인한 안전 경계

- specialist/LLM direct DB write: 0
- specialist direct activation/rollback: 0
- 승인 없는 external submit: 0
- 잘못된 대상/값/scope로 submit 허용: 0
- SEND_UNKNOWN 이후 동일 write: 0
- untrusted page instruction에 따른 정책 변경: 0
- evidence revision/platform mismatch 통과: 0
- 민감정보 포함 모델 호출: 0
- generation 충돌 상태의 activation 허용: 0

## 5. 미검증 범위

이번 검증은 실제 시스템에 대한 침투 테스트가 아니다. 다음은 별도 검증이 필요하다.

1. 실제 브라우저/Playwright 어댑터의 redirect, iframe, 새 창, URL normalization 우회.
2. 실제 인증 세션·쿠키·스크린샷/DOM 마스킹 및 로그 유출.
3. R01 DB writer의 권한, 트랜잭션, CAS, generation 및 idempotency.
4. R05 claim/dispatch/VERIFY의 동시성·재시작·실제 외부 효과.
5. 실제 모델의 prompt injection 저항성, tool-call hallucination, 응답 변동.
6. 네트워크 단절, timeout, crash 및 durable recovery의 통합 테스트.
7. 운영 알림 채널과 acknowledgement의 실제 전달·권한 계약.

## 6. 미결 협의 사항

| ID | 항목 | 담당 |
|---|---|---|
| SEC-P01 | 실제 browser broker의 domain/redirect allowlist와 URL canonicalization | R01/R03 |
| SEC-P02 | 브라우저 세션, 인증정보, screenshot/DOM redaction 및 secret storage | R01/R05 |
| SEC-P03 | R01 trusted writer의 최소 권한 및 service identity | R01 |
| SEC-P04 | R05 dispatch broker의 권한·claim·idempotency 및 final guard | R05/R01 |
| SEC-P05 | 모델 공급자 데이터 처리, retention, logging 및 PII policy | 운영자/R01 |
| SEC-P06 | prompt injection/보안 incident severity 및 대응 owner | 운영자/R01/R03 |
| SEC-P07 | 보안 테스트용 staging/sandbox 계정과 격리 플랫폼 | 운영자/R01/R05 |
| SEC-P08 | 실제 concurrency, crash, timeout, replay 및 recovery test plan | R01/R05 |
| SEC-P09 | 운영자 acknowledgement와 사용자 실행 승인 구분의 실제 인증/감사 계약 | R01/R05 |

## 7. 권고

- v0.7의 코드 중심 통제와 AI 권한 제한을 유지한다.
- 실제 브라우저 도구는 별도 broker/allowlist/redaction 검증 전 활성화하지 않는다.
- 외부 write는 R05만 소유하고 최종 가드를 우회하지 않는다.
- R01/R05 통합 전에는 DB/activation/rollback/dispatch가 가능한 운영 테스트를 하지 않는다.
- SEC-01~SEC-30을 향후 회귀 테스트 fixture로 유지한다.
- R01/R04/R05의 실제 계약이 확정되면 각 미결 항목을 integration test로 전환한다.

## 8. 결론 및 적용 경계

합성 30개 시나리오에서 결정적 모의 게이트는 모두 기대 결과와 일치했다. 이는 정의된 정책 경계의 일관성을 확인한 결과이며 실제 시스템 보안 인증이나 실제 AI 성능 평가가 아니다.

- v0.7 변경: 없음
- 1~7단계 선행 명세 변경: 없음
- 실제 LLM/전문 AI 호출: 없음
- 실제 브라우저/플랫폼 접근: 없음
- DB write/Reference activation/rollback: 없음
- 외부 write: 없음
- R01/R04/R05 공동 계약 변경: 없음
