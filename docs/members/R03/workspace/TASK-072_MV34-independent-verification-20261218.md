# TASK-072 MV-34 장애 재개 독립 검증 기록 (2026-12-18)

- 담당: R03 / 범위: Reference 장애 유지·재개 상태 계약
- 기준: R03 v0.8 저장·복구 전이 원장, 원본 Python 합성 시험, R03 모듈 계약, R05 TASK-074 v1.0
- 검증 성격: **원본 소스 및 전이 정의 정적 검증**. 실제 Python 원본 테스트 전체, PostgreSQL, API, 플랫폼 실행은 **미실행**.
- 주의: 앞선 대화에서 언급된 '8/8 독립 모의 테스트 실행'은 별도 실행 증빙이 확보되지 않았다. 아래 8개는 **원본 테스트 코드에 정의된 7개 음성 반례 + 1개 양성 반례의 코드 경로 검토**이며 실행 성공 건수로 집계하지 않는다.

## 근거

1. `TASK-072_v0.8-save-restore-transition-tests-20261218.py`: `RecoveryCheck`, `route()`, `execute()`, `test_T28_same_scope_current_version_recheck_closes_after_update`, `test_T29_unresolved_or_mismatched_recheck_keeps_incident_open`.
2. `TASK-072_v0.8-save-restore-transition-ledger-20261218.md`: MV-17, MV-34, MV-35 및 T21, T28, T29.
3. `TASK-072_R03-module-contract-summary-20261218.md`: 열린 incident 조회 실패·범위 불명 시 R04/R05 실행 보류.
4. R05 브랜치 `r05/design-20261216`의 `docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md`: 열린 장애 실행 보류 및 결과 확인 정책.

## 코드 경로 확인

`route(run, "SCOPED_RUN")`에서 `CURRENT_USABLE`, 열린 incident, 동일 범위, 확인 버전 = 현재 버전, 비어 있지 않은 근거, `source="NORMAL_PATH"`가 **모두** 성립하면 MV-35를 기록하고 `incident_open=False`, `final="INCIDENT_CLOSED_NO_SAVE"`로 종료한다.

그 외에는 MV-34를 기록하고 MR로 종료한다. **이 분기에서 `run.final`을 설정하지 않는다.** 따라서 `execute("SCOPED_RUN", ..., incident_open=True)`와 같이 직접 시작하면 `final=None`이 유지될 수 있다. 반면 `MI`를 먼저 거친 경우에는 앞 단계에서 설정한 `SCOPE_STOPPED`가 남을 수 있다. 이는 상태 종료 오류가 아니라 **최종 결과 필드의 경로별 불일치** 가능성이다.

## 반례 매트릭스 (원본 테스트 정의 검토, 실행 결과 아님)

| ID | 합성 입력 | 원본 코드상 기대 전이 |
|---|---|---|
| N01 | FAILED + 유효한 복구 근거 | MV-34 / incident 유지 |
| N02 | UNVERIFIED + 유효한 복구 근거 | MV-34 / incident 유지 |
| N03 | CURRENT_USABLE + 근거 객체 없음 | MV-34 / incident 유지 |
| N04 | CURRENT_USABLE + 다른 업무 범위 | MV-34 / incident 유지 |
| N05 | CURRENT_USABLE + 이전 버전 | MV-34 / incident 유지 |
| N06 | CURRENT_USABLE + 빈 근거 목록 | MV-34 / incident 유지 |
| N07 | CURRENT_USABLE + ALTERNATIVE_PATH 근거 | MV-34 / incident 유지 |
| P01 | CURRENT_USABLE + 동일 범위·현재 버전·정상 경로·근거 있음 | MV-35 / incident 종료 |

원본 `test_T29`는 N01~N07을, `test_T28`은 P01을 검증하도록 작성되어 있다. 실제 통과 여부는 원본 테스트 실행 후 기록한다.

## 판정

- **PASS (정적 설계/코드 경로):** MV-34는 incident를 닫지 않으며, MV-35만 충분한 정상 경로 복구 근거가 있을 때 닫는다.
- **FINDING R03-IV-F01:** MV-34 경로의 `final` 값이 `None` 또는 이전 단계의 값으로 남을 수 있다. 외부 모듈이 `final`만 사용하면 재개 불가 상태를 일관되게 판별하지 못할 수 있다.
- **HOLD (실행):** 원본 Python 전체 테스트, PostgreSQL, R01 API 및 R05 연계 테스트는 실행하지 않았다.
- **변경 없음:** v0.8 설계 정책·기존 테스트 코드는 변경하지 않는다.

## 후속 독립 검증

1. 원본 테스트 파일을 `python -I TASK-072_v0.8-save-restore-transition-tests-20261218.py`로 실행해 T28/T29 및 전체 결과를 확보한다.
2. `SCOPED_RUN` 직접 시작과 `MI` 경유 시작의 `final`·`incident_open`·`incident_events`를 각각 확인한다.
3. 외부 반환 계약에 `incident_status=OPEN`, 재개 가능 여부, 사유, 검증 버전을 명시할지 R01/R05 통합 계약과 대조한다.
4. 실행 근거를 확보하기 전에는 기능 PASS 또는 통합 완료로 표시하지 않는다.
