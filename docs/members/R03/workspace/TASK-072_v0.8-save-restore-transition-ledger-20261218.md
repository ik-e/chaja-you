# TASK-072 v0.8 저장·사용 시점 실패·복구 전이 원장 (R03)

- 작성일: 2026-12-18 / 작성: R03
- 대상 설계: `TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md` 0절(R01 12/18 정책 변경)·5절
- 시험: `TASK-072_v0.8-save-restore-transition-tests-20261218.py` (표준 라이브러리만 사용)
- 결과: **31/31 통과**(시나리오 29 + 불변 조건 2). 전이 35개 전부 1회 이상 실행됨. 실행: `python -I TASK-072_v0.8-save-restore-transition-tests-20261218.py`
- 범위: 라우팅 규칙(전이, 재시도·저장 한도, 통지, incident 열기·닫기, DB 쓰기 횟수) 검증. 각 노드의 판정 결과는 합성 값이며 실제 DB·플랫폼·모델 호출은 없다. v0.7 원장 MT-22~MT-52·MT-60을 대체한다.

## 1. 노드

| 노드 | 업무 | 결과 값 |
|---|---|---|
| M07V | 저장 시점 검증(구조·규격·관측 근거) | VALID_FOR_SAVE / INVALID / INSUFFICIENT_EVIDENCE / PARTIAL |
| M07A | 기준 최신성 확인(advisory lock + 최대 버전), incident 저장 한도 확인 | FRESH / STALE |
| M07B | 신규 버전 INSERT(저장 = 활성) | SAVED / UNIQUE_CONFLICT / SAVE_FAILED / SAVE_UNKNOWN |
| M07C | 저장 결과 조회 `(homepage_url, base+1)` | FOUND_SAME_DIGEST / FOUND_OTHER_DIGEST / NOT_FOUND / LOOKUP_FAILED |
| M08C | 저장 확인(readback digest, 최대 버전) | CONFIRMED / SUPERSEDED / MISMATCH |
| M09 | 사용 시점 실패 피드백 접수(R04 I9, R05 I2) | CURRENT_MAX / OLD_VERSION / INCIDENT_OPEN_SAME_SCOPE / (그 외 = 무효) |
| M08E | 직전 버전 같은 범위 사용 가능 확인 | PREV_USABLE / PREV_FAILED / NO_PREVIOUS / UNKNOWN |
| M08D | 복구 버전 저장(직전 pages 복사, 5.1 저장 규칙) | RESTORED / ALREADY_RESTORED / SUPERSEDED / UNKNOWN |
| MI | incident 기록, 해당 범위 정상 실행 중단, 운영자 긴급 알림, 전문 AI 인계 | INCIDENT_RECORDED / RECORD_FAILED |
| SCOPED_RUN | 대상 범위 관측 및 별도 재검증(새 버전 저장 또는 운영자 재개 요청 뒤) | CHANGED / NO_CHANGE / CURRENT_USABLE / FAILED / UNVERIFIED |
| M04 | 새 기준으로 재비교 | (M07V로 복귀) |
| MR | 결과 기록·통지·종료 | — |

## 2. 전이

| ID | 출발 | 조건 | 도착 | 부수 효과 | 시험 |
|---|---|---|---|---|---|
| MV-01 | M07V | VALID_FOR_SAVE | M07A | — | T01 |
| MV-02 | M07V | INVALID | MR | 저장 없음 | T02 |
| MV-03 | M07V | INSUFFICIENT_EVIDENCE·PARTIAL | MR | 저장 없음 | T03 |
| MV-04 | M07A | FRESH | M07B | — | T01 |
| MV-05 | M07A | STALE, 재비교 1회 남음 | M04 | 재비교 카운트 +1 | T05 |
| MV-06 | M07A | STALE, 재비교 소진 | MR | `STALE_BASE` | T05 |
| MV-07 | M07B | SAVED | M08C | DB 쓰기 1 | T01 |
| MV-08 | M07B | UNIQUE_CONFLICT, 재비교 남음 | M04 | 재비교 카운트 +1 | T04 |
| MV-09 | M07B | UNIQUE_CONFLICT, 재비교 소진 | MR | `STALE_BASE` | T23 |
| MV-10 | M07B | SAVE_FAILED 확정 | MR | 활성본 유지 | T24 |
| MV-11 | M07B | SAVE_UNKNOWN | M07C | — | T06 |
| MV-12 | M07C | FOUND_SAME_DIGEST | M08C | 저장 확정(쓰기 1로 집계) | T06 |
| MV-13 | M07C | FOUND_OTHER_DIGEST, 재비교 남음 | M04 | 다른 작업이 먼저 저장 | T08 |
| MV-14 | M07C | FOUND_OTHER_DIGEST, 재비교 소진 | MR | `STALE_BASE` | T25 |
| MV-15 | M07C | NOT_FOUND, 재시도 1회 남음 | M07B | 같은 version으로 재INSERT(유일 인덱스로 중복 불가) | T07 |
| MV-16 | M07C | NOT_FOUND 재시도 소진 또는 LOOKUP_FAILED | MR | `SAVE_UNKNOWN`, 운영자 알림, 재저장 금지 | T09 |
| MV-17 | M08C | CONFIRMED | MR | 통지 UPDATE(복구면 RESTORE), 열린 incident 유지 | T01·T12·T13·T27 |
| MV-18 | M08C | SUPERSEDED(더 큰 버전 존재) | MR | 통지 없음, 이력 보존 | T11 |
| MV-19 | M08C | MISMATCH | MR | `READBACK_MISMATCH`, 운영자 알림 | T10 |
| MV-20 | M09 | 피드백 대상 = 현재 최대 버전 | M08E | — | T12 |
| MV-21 | M09 | 피드백 대상 = 이전 버전 | MR | 기록만 | T15 |
| MV-22 | M09 | 범위·근거 누락 | MR | `FEEDBACK_INVALID` | T26 |
| MV-23 | M09 | 같은 범위 incident 열림 | MR | 기존 incident에 첨부, 추가 처리 없음 | T16 |
| MV-24 | M08E | PREV_USABLE | M08D | 복구 문맥 | T12 |
| MV-25 | M08E | PREV_FAILED·NO_PREVIOUS | MI | — | T13·T14 |
| MV-26 | M08E | UNKNOWN | MR | 중단하지 않고 보류, 운영자 보고 | T19 |
| MV-27 | M08D | RESTORED | M08C | DB 쓰기 1 | T12 |
| MV-28 | M08D | ALREADY_RESTORED(새 최대 digest = 직전 digest) | MR | 쓰기 없음 | T17 |
| MV-29 | M08D | SUPERSEDED·UNKNOWN | MR | `RECOVERY_*`, 운영자 알림 | T18 |
| MV-30 | M07A | incident 열림 + 범위 저장 1회 소진 | MR | `INCIDENT_SAVE_LIMIT`, 운영자 알림, 추가 저장 금지 | T20 |
| MV-31 | MI | INCIDENT_RECORDED | SCOPED_RUN | incident 열림, 범위 정상 실행 중단, 운영자 긴급 알림, 전문 AI 인계 | T13 |
| MV-32 | MI | RECORD_FAILED | MR | 긴급 알림은 이미 시도, `INCIDENT_RECORD_UNKNOWN` | T22 |
| MV-33 | SCOPED_RUN | CHANGED | M07V | 일반 저장 흐름 | T13 |
| MV-34 | SCOPED_RUN | NO_CHANGE·FAILED·UNVERIFIED 또는 종료 근거 없음·불일치 | MR | 열린 incident 유지, 최종 `INCIDENT_REMAINS_OPEN`. Reference 쓰기·통지·종료 이벤트 없음 | T14·T29 |
| MV-35 | SCOPED_RUN | 열린 incident의 원래 실패 범위를 현재 최대 버전의 일반 경로에서 해소한 근거 확인 | MR | incident 종료 기록, Reference 쓰기 0 | T21·T28 |

## 3. 한도와 불변 조건

| 항목 | 값 | 확인 |
|---|---|---|
| STALE 재비교 | 1회 | T04·T05·T23·T25 |
| 저장 불명 후 미저장 확인 재시도 | 1회 | T07·T09 |
| incident 중 범위당 R03 저장 | 1회 | T20 |
| 시나리오당 DB 쓰기 | 최대 1회 | 불변 조건 시험(전 시나리오) |
| 원장 밖 전이 사용 | 0 | 불변 조건 시험 |
| 시험되지 않은 전이 | 0 | 불변 조건 시험(작성 중 4개 누락을 이 검사로 찾아 T23~T26 추가) |

## 4. 시나리오

| ID | 시나리오 | 기대 경로 | 기대 결과 |
|---|---|---|---|
| T01 | 정상 저장 | MV-01→04→07→17 | NEW_ACTIVE, 쓰기 1, 통지 UPDATE |
| T02 | 구조·규격 위반 | MV-02 | 저장 없음 |
| T03 | 관측 근거 부족 | MV-03 | 저장 없음 |
| T04 | 동시 저장 1회 패배 후 재비교 성공 | MV-01→04→08→01→04→07→17 | 쓰기 1 |
| T05 | 기준 변경 2회 | MV-01→05→01→06 | STALE_BASE, 쓰기 0 |
| T06 | 저장 불명 → 같은 내용 발견 | MV-01→04→11→12→17 | 쓰기 1 |
| T07 | 저장 불명 → 없음 → 재시도 | MV-01→04→11→15→07→17 | 쓰기 1 |
| T08 | 저장 불명 → 다른 내용 → 재비교에서 근거 부족 | MV-01→04→11→13→03 | 쓰기 0 |
| T09 | 저장 불명 2회 | MV-01→04→11→15→11→16 | SAVE_UNKNOWN, 운영자 알림, 쓰기 0 |
| T10 | readback 불일치 | …→MV-19 | 운영자 알림 |
| T11 | 저장 직후 더 큰 버전 존재 | …→MV-18 | 통지 없음 |
| T12 | 사용 시점 실패 → 직전 버전으로 복구 | MV-20→24→27→17 | RESTORED, 통지 RESTORE |
| T13 | 양쪽 불가 → incident → 즉시 관측 run으로 새 버전 저장 | MV-20→25→31→33→01→04→07→17 | incident 열림 유지, 통지 UPDATE |
| T14 | 첫 버전 실패(직전 없음), 즉시 관측에서 변화 없음 | MV-20→25→31→34 | incident 유지, 범위 중단 |
| T15 | 이전 버전 대상 피드백 | MV-21 | 기록만 |
| T16 | 같은 범위 중복 피드백 | MV-23 | incident에 첨부 |
| T17 | 다른 작업이 이미 복구 | MV-20→24→28 | 쓰기 0 |
| T18 | 복구 중 다른 갱신 | MV-20→24→29 | RECOVERY_SUPERSEDED |
| T19 | 직전 버전 확인 불가 | MV-20→26 | 보류, incident 없음 |
| T20 | incident 중 두 번째 저장 시도 | MV-01→30 | 저장 금지 |
| T21 | 운영자 재개 요청 후 현재 버전으로 원래 실패 범위 해소 확인 | MV-35 | incident 닫힘, Reference 쓰기 0 |
| T22 | incident 기록 실패 | …→MV-32 | 긴급 알림은 시도됨 |
| T23 | 유일성 충돌 2회 | …→MV-08→…→MV-09 | STALE_BASE |
| T24 | 저장 실패 확정 | …→MV-10 | 활성본 유지 |
| T25 | 재비교 뒤 다시 다른 작성자 | …→MV-05→…→MV-14 | STALE_BASE |
| T26 | 범위·근거 없는 피드백 | MV-22 | FEEDBACK_INVALID |
| T27 | 열린 incident에 대해 복구 버전 저장·확인 | MV-27→17 | incident 열림 유지, 통지 RESTORE |
| T28 | 새 버전 저장 후 같은 실패 범위·최대 버전에서 해소 근거 확인 | MV-35 | incident 닫힘, Reference 쓰기 0 |
| T29 | 실패·미확인·근거 없음·범위 불일치·버전 변경·대체 경로 결과 | MV-34 | 두 진입 경로 모두 `INCIDENT_REMAINS_OPEN`, incident 열림 유지, 쓰기·통지·종료 이벤트 없음 |

## 5. 시험이 보장하지 않는 것

- 각 노드 판정의 정확성(예: M07V가 실제로 구조 위반을 찾는지, M08E가 직전 버전을 올바르게 판단하는지). 이는 노드별 구현 시험에서 다룬다.
- PostgreSQL 실제 동시성(advisory lock, 유일 인덱스 경합)과 응답 유실. 계약 정리 5.2 V-1·V-3·V-4에서 실제 DB로 검증한다.
- 전문 AI 진단 흐름(S01~S08)과 R05 실행 관문. 별도 설계(`TASK-072_specialist-ai-alternative-path-proposal-20261218.md`)와 R05 TASK-074 범위.
