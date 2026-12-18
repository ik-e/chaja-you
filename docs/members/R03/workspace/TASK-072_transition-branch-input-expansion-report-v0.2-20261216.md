# R03 TASK-072 — MT/ST 전이별 입력·분기 테스트 확장 보고서 v0.2

- 작성일: 2026-12-16
- 상태: 85개 전이의 branch fixture 생성 및 결정적 평가 완료 / Python unittest harness 자체 실행과 서비스 통합 실행은 미확인
- 기준: v0.7 전이 원장 blob `607f3a32219cf82882709073c64797112a0f8a56`
- 브랜치: `r03/task-072-reference-update-flow-20261216`

## 1. 이번 단계 결과

각 전이에 대해 아래 테스트 입력을 생성했다.

- Positive: 출발 노드에서 해당 transition condition이 단독으로 관측되면 원본 전이 ID와 목적지로 라우팅.
- Negative: 출발 노드는 같지만 해당 condition이 없으면 NO_MATCH.
- Conflict: 동일 출발 노드에서 두 개 이상의 outgoing condition이 동시에 들어오면 AMBIGUOUS로 보류.

| 구분 | 수량 | 결과 |
|---|---:|---:|
| Positive branch | 85 | 85/85 |
| Negative branch | 85 | 85/85 |
| Source-node conflict | 27 | 27/27 |
| Branch 합계 | 197 | 197/197 |
| 핵심 safety guard | 16 | 16/16 |

이 평가는 원본 전이표를 입력으로 사용하는 결정적 테이블 라우터에 대한 결과다. 각 condition의 실제 업무 의미를 구현한 전체 노드 evaluator나 R01/R04/R05 adapter를 실행한 결과가 아니다.

## 2. 테스트 입력 구조

각 branch case는 다음 필드를 가진다.

- id
- kind: positive / negative / conflict
- source_state
- signals
- expected
- actual
- pass

Conflict case는 여러 조건이 동시에 들어온 경우 특정 전이를 임의로 선택하지 않고 AMBIGUOUS로 처리한다. 이는 상위 코드가 명시적으로 우선순위를 정의하지 않은 경우 fail-closed하는 정책이다.

## 3. Python unittest harness

`TASK-072_transition-test-harness-v0.1-20261216.py`를 업데이트했다.

포함된 테스트:
- 85개 전이 및 MT/ST 개수 검증
- 전이 ID 유일성
- 원본 NOT_RUN 상태 보존
- 원본 목적지 매핑 확인
- 미등록 전이 ID 거부
- 197개 positive/negative/conflict fixture 실행
- 16개 critical guard fixture 실행

이 보고서 작성 시점에는 GitHub 원격 파일을 Python 실행 환경으로 내려받아 unittest 프로세스를 실행한 stdout/exit code를 확보하지 못했다. 따라서 저장된 Python harness의 재현 가능 테스트와 이번 세션에서 수행한 결정적 평가 결과를 구분한다.

## 4. 미해결 범위

아래는 다음 구현 단계에서 여전히 필요하다.

1. 각 MT/ST 조건의 실제 상태 입력 스키마 및 business guard 구현.
2. MT-05, MT-12, MT-29, MT-40, MT-44 등의 retry/recheck 상한과 durable attempt 계약.
3. MT-34~MT-50의 active/consumer/health/admission 통합 상태 evaluator.
4. ST-11 예외 실행 승인 및 R05 claim 계약.
5. ST-14~ST-25의 실제 send/effect/partial outcome 상태와 R05 adapter.
6. 프로세스 crash/restart, 동시 실행, 중복 메시지, CAS conflict harness.
7. 실제 Python unittest 실행 및 CI trace.

## 5. 협업·변경 경계

- v0.7 원본 전이 상태: NOT_RUN 유지.
- v0.7 설계 변경: 없음.
- 1~8단계 정책 명세 변경: 없음.
- R01/R04/R05 API/DB 변경: 없음.
- 실제 DB/브라우저/AI/외부 플랫폼 호출: 없음.
- 외부 write: 0.
- v0.8 확정: 보류.

## 6. 결론

85개 전이 각각에 positive 및 negative 입력을 만들었고, 27개 출발 노드의 복수 outgoing branch 충돌 입력을 추가했다. 이번 세션의 결정적 라우팅 평가에서는 197개 branch case와 16개 critical guard가 모두 기대 결과와 일치했다.

이는 전이표 기반의 branch selection 검증이며, 원본 v0.7에 기록된 85개 NOT_RUN을 실행 완료로 변경하지 않는다. 다음에는 실제 Python harness 실행 trace와 상태별 business guard, crash/replay 및 R01/R04/R05 adapter 통합 테스트를 진행해야 한다.
