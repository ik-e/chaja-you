# R03 TASK-072 — MT/ST 전이 입력·분기 및 Python 하네스 실행 보고서 v0.3

- 작성일: 2026-12-16
- 상태: Python unittest 실제 실행 완료 / 테이블 기반 분기 및 선택 핵심 guard 검증 완료 / 실제 업무 adapter 통합은 미실행
- 기준: v0.7 전이 원장 blob `607f3a32219cf82882709073c64797112a0f8a56`
- 브랜치: `r03/task-072-reference-update-flow-20261216`

## 1. Python unittest 실행 결과

격리된 Python 3 환경에서 GitHub에 저장된 harness와 동일한 테스트 코드를 실행했다. 테스트 데이터는 v0.7 원본 MT/ST 전이표에서 재구성한 fixture를 사용했다.

| 테스트 | 결과 |
|---|---:|
| unittest test method | 9/9 통과 |
| MT/ST 행 개수 및 고유 ID | 85개 확인 |
| Positive branch | 85/85 |
| Negative branch | 85/85 |
| Conflict branch | 27/27 |
| Wrong source | 85/85 |
| Wrong condition | 85/85 |
| Critical guard 사례 | 16/16 |
| 외부 write / DB write / 실제 AI 호출 | 0 |

Python unittest 출력 요약:
```
Ran 9 tests
OK
```

각 테스트 method 내부에서 subTest를 통해 개별 branch/guard fixture를 반복 검사한다.

## 2. 테스트 의미

- Positive: 원본 출발 노드와 조건이 일치하면 해당 전이 ID 및 목적지로 이동.
- Negative: 조건이 없으면 NO_MATCH.
- Conflict: 같은 출발 노드에 둘 이상의 조건이 들어오면 AMBIGUOUS.
- Wrong source: 조건 문자열이 같아도 출발 노드가 다르면 NO_MATCH.
- Wrong condition: 출발 노드가 같아도 조건이 다르면 NO_MATCH.
- Critical guard: active/consumer/health/admission, 동일 scope 양쪽 FAIL 근거, incident durable, 예외 실행 승인, SENT/SEND_UNKNOWN 재실행 금지 등 16개 사례를 확인.

## 3. 중요한 제한

이번 하네스는 **전이표의 조건 문자열을 입력 신호로 사용하는 table-driven router**다. 원본에 기재된 모든 조건의 실제 비즈니스 로직을 구현한 것은 아니다.

세부 비즈니스 guard가 명시적으로 구현된 전이는 14개 핵심 전이 중심이다. 나머지 전이는 현재 원본 조건 문자열의 일치 여부를 검사한다. 조건의 실제 데이터 출처·정책·도메인별 의미는 R01/R04/R05 계약과 상태 입력 스키마가 있어야 정확하게 구현할 수 있다.

따라서 9개 unittest method 통과를 MT/ST 85개 실제 업무 전이의 통합 통과로 해석하지 않는다. v0.7 원본의 85개 NOT_RUN 표기는 그대로 보존한다.

## 4. 다음 구현 과제

1. 각 MT/ST의 business guard 입력 스키마를 정의하고 원본 조건에 연결.
2. M02/M03/M04/M05/M06의 evidence, mapping, diff, merge guard 구현.
3. M07/M08의 save, CAS, attempt lookup, consumer, health, admission, rollback guard 구현.
4. S01~S08의 incident, approval, claim, send phase, effect verification guard 구현.
5. unknown/timeout/crash/restart/concurrency에 대한 stateful harness 작성.
6. R01/R04/R05 adapter 계약 확정 후 통합 테스트.

## 5. 적용 경계

- v0.7 변경: 없음.
- v0.7 85개 전이 원본 NOT_RUN: 유지.
- Python harness: 9개 unittest method 실행 통과.
- DB/API/브라우저/실제 모델/외부 플랫폼 통합: 미실행.
- 외부 write: 0.
- v0.8 확정: 보류.
