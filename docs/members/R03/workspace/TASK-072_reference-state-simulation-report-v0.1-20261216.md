# R03 TASK-072 — Reference 저장·활성화·복구 상태 기반 모의 테스트 v0.1

- 작성일: 2026-12-16
- 상태: 메모리 기반 가상 저장소 테스트 실행 완료 / 실제 DB·R01 API 통합 미실행
- 기준: 저장·전환·복구 예외 대응 명세 v0.1 및 v0.7 M07/M08 전이
- 실행 범위: 저장, attempt 재조회, CAS, 활성화, consumer/admission 확인, rollback, crash/restart reconciliation
- 격리: 네트워크·실제 DB·브라우저·외부 플랫폼 접근 없음

## 1. 실행 결과

| 테스트 영역 | 사례 | 결과 |
|---|---:|---:|
| 저장 성공·응답 유실·동일 attempt 충돌·commit 후 crash | 4 | 4/4 |
| 활성화 CAS·generation·응답 유실·crash·health·consumer mismatch | 6 | 6/6 |
| rollback·generation·응답 유실·crash·CAS 충돌·consumer mismatch | 5 | 5/5 |
| 외부 쓰기 격리 | 1 | 1/1 |
| **합계** | **16** | **16/16** |

Python unittest 출력: `Ran 16 tests — OK`.

## 2. 확인된 안전 속성

- 신규 candidate 저장은 기존 active revision을 변경하지 않는다.
- 동일 attempt에 동일 digest를 재사용하면 저장을 중복 수행하지 않는다.
- 동일 attempt에 다른 digest를 제출하면 CONFLICT 처리한다.
- 저장 응답 유실 및 commit 후 프로세스 중단은 attempt 조회로 결과를 확인하며 재저장하지 않는다.
- activation은 expected revision 및 generation이 일치할 때만 진행한다.
- stale generation은 CAS_CONFLICT로 차단한다.
- 활성화 성공 후에도 gate는 BLOCKED로 유지되며 consumer/health 확인 전 OPEN하지 않는다.
- health UNKNOWN candidate는 활성화하지 않는다.
- rollback도 expected current revision/generation을 확인하고 성공 시 generation을 단조 증가시킨다.
- rollback 응답 유실 및 commit 후 crash는 같은 recovery attempt 조회로 재조정한다.
- 더 최신 revision이 active인 경우 오래된 rollback은 CAS_CONFLICT로 차단한다.
- rollback 이후 이전 consumer가 실제로 전환되지 않으면 gate를 열지 않는다.
- 외부 write count는 0이다.

## 3. 해석 및 한계

이 테스트는 Python 메모리 객체로 durable store의 핵심 동작을 모의한 것이다. 프로세스 crash는 commit 직후 예외를 발생시켜 재시작 후 동일 객체의 attempt 상태를 조회하는 방식으로 재현했다. 실제 디스크/DB 영속성이나 OS 프로세스 재기동을 시험한 것은 아니다.

다음은 아직 검증하지 않았다.
- R01 실제 저장/API 트랜잭션 및 CAS 원자성
- 다중 프로세스/스레드 동시 갱신과 lock/lease
- DB failover, 네트워크 partition, 실제 timeout
- attempt 보존·만료 및 실제 idempotency key 계약
- R04 pins 및 R05 consumer/backend의 실제 revision pin
- 운영자 incident/alert durable 처리

따라서 이 결과를 실제 DB 저장·활성화·복구 통합 테스트 통과로 해석하지 않는다.

## 4. 다음 단계

1. R01이 authoritative revision/generation/CAS/attempt lookup 계약을 제공하면 adapter에 연결.
2. fake store의 상태 모델을 R01 contract test double과 대조.
3. concurrent activation/rollback race 및 crash/restart process test 추가.
4. R04 pins 및 R05 consumer revision verification 연결.
5. 실제 staging 환경의 read-only 검증 후 승인된 통합 환경에서 쓰기성 테스트 수행.

## 5. 적용 경계

- v0.7 변경: 없음.
- 1~8단계 명세 변경: 없음.
- 실제 DB/API 호출: 없음.
- 실제 DB write: 0.
- 외부 플랫폼 write: 0.
- 실제 LLM/브라우저 호출: 0.
- v0.8 확정: 보류.
