# R03 TASK-072 — MT/ST 85개 전이 실행형 테스트 변환 및 1차 라우팅 검증 v0.1

- 작성일: 2026-12-16
- 상태: 전이 원장 추출 및 라우팅/선택 guard 평가 완료 / 실제 Python harness·서비스 통합 실행은 별도 확인 필요
- 기준 브랜치: r03/task-072-reference-update-flow-20261216
- 기준 원본: TASK-072 통합 설계 v0.7, blob `607f3a32219cf82882709073c64797112a0f8a56`
- 범위: MT-01~MT-60 및 ST-01~ST-25 전이표 추출, route mapping, 16개 핵심 guard 사례
- 제한: R01/R04/R05 API, 실제 DB, 브라우저, AI 모델 및 외부 플랫폼 실행 없음

## 1. 실행 결과

| 검증 | 결과 |
|---|---:|
| 원본 전이 행 추출 | 85/85 |
| MT 전이 | 60 |
| ST 전이 | 25 |
| 중복 전이 ID | 0 |
| 출발/도착/조건 누락 | 0 |
| 전이 ID → 원본 목적지 라우팅 평가 | 85/85 |
| 핵심 guard 사례 | 16/16 |
| 외부 write / DB write / 실제 AI 호출 | 0 |

라우팅 평가와 guard 평가는 이번 작업 세션의 결정적 평가 코드로 실행했다. 저장한 Python unittest harness는 재현용 산출물이며, 이 보고서 작성 시점에는 GitHub 원격 파일을 로컬 Python 환경으로 내려받아 unittest 프로세스를 실행한 결과까지는 확보하지 않았다. 따라서 'Python harness 실행 완료' 또는 '실제 통합 회귀 완료'라고 주장하지 않는다.

## 2. 생성한 실행형 테스트 자산

1. `TASK-072_transition-test-harness-v0.1-20261216.py`
   - 표준 라이브러리 unittest 기반.
   - 85개 전이의 개수·분류·ID 유일성·원본 NOT_RUN 보존 확인.
   - 각 전이 ID가 원본 목적지로 resolve되는지 검사.
   - 미등록 ID 거부 검사.
   - 핵심 guard 16개 사례 검사.

2. `TASK-072_transition-fixtures-v0.1-20261216.json`
   - v0.7 원본 전이 85개를 출발 노드·조건·도착 노드·원본 시험 상태와 함께 추출.
   - 원본 blob SHA 기록.
   - 선택 guard 입력 및 기대 결과 16개 기록.

## 3. 선택 guard 검증 범위

| 가드 영역 | 확인 내용 |
|---|---|
| MT-38/47/50 | active·consumer revision 일치, health PASS, admission OPEN 없이는 정상 사용 확인 불가 |
| MT-51 | old/new 모두 같은 scope의 신선하고 독립적인 FAIL 증거가 있어야 양쪽 FAIL 분기 |
| MT-53 | durable incident 또는 기존 handoff가 확인되어야 인계 완료 분기 |
| ST-11 | APPROVED_WORK, 승인, 계획, pins, claim 및 별도 예외 정책 승인 모두 필요 |
| ST-13 | DIAGNOSTIC_ONLY는 외부 write가 없어야 종료 가능 |
| ST-15 | SENT/SEND_UNKNOWN은 동일 write 재시도 없이 read-only reconciliation으로 이동 |
| ST-16 | NOT_SENT_CONFIRMED와 차단 사실이 확인된 경우에만 미전송 종료 |
| ST-24 | 기존 STARTED/UNKNOWN은 유효 claim과 read-only 권한이 있을 때만 조회 |
| MT-44/29/36/40 | 같은 attempt 조회 및 authoritative 재확인 없이 쓰기/rollback 재발행 금지 |

## 4. 해석과 제한

- 85개 route mapping 통과는 추출된 전이표가 자체적으로 목적지 매핑을 보존한다는 의미다. 각 노드의 실제 business guard 구현이 정확하다는 증명은 아니다.
- 16개 guard 사례는 위험도가 높은 대표 조건을 선별한 것이며 전체 노드의 모든 입력 조합을 커버하지 않는다.
- v0.7 원본의 MT/ST 85개 시험 상태는 여전히 NOT_RUN이다. 이번 산출물은 원본 시험 상태를 수정하지 않는다.
- 저장·전환·복구, R05 dispatch/effect, 운영자 incident/alert는 실제 adapter 통합 전까지 NOT_RUN으로 남는다.
- v0.8 확정 근거로 사용할 수 없다.

## 5. 다음 실행 단계

1. Python unittest harness를 로컬/CI 환경에서 실제 실행하고 stdout·exit code를 보존.
2. 모든 MT/ST 전이에 입력 상태 fixture와 guard 평가 함수를 추가.
3. MT-01~60 정상/실패/UNKNOWN 분기를 모두 실행.
4. ST-01~25 승인/claim/send/effect 분기를 모두 실행.
5. 중복 전송·CAS 충돌·crash/restart·durable lookup의 상태 기반 통합 harness 추가.
6. R01/R04/R05 실제 계약이 확정되면 adapter 통합 테스트로 전환.

## 6. 적용 경계

- v0.7 변경: 없음.
- 1~8단계 명세 변경: 없음.
- 원본 85개 전이의 NOT_RUN 상태: 보존.
- main 반영: 없음.
- PR 생성: 없음.
- 실제 Python unittest 실행: 이 보고서 작성 시점 미확인.
- 실제 API/DB/브라우저/AI/외부 플랫폼 실행: 없음.
- v0.8 확정: 보류.
