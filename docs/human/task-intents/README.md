# TASK별 R01 작업 의도

이 디렉터리는 각 TASK를 수행할 때 R01이 중요하게 보는 목적·우선순위·범위 경계를 보존합니다.

문장은 AI가 구조화할 수 있지만 `authority: R01`인 문서의 의미에 대한 최종 권한은 R01에게 있습니다. `drafted_by: AI`는 작성 주체를, `status`는 R01 확인 상태를 나타냅니다.

## 사용 규칙

- TASK에 `intent_ref`가 있으면 작업 시작 전에 해당 파일을 읽습니다.
- Task Intent는 작업 목적·우선순위·범위 경계의 권위 입력입니다.
- Task Intent는 외부 사실이나 조사 결과를 미리 정하는 정답이 아닙니다.
- 근거가 의도의 가정과 충돌하면 결과를 의도에 맞추지 말고 충돌과 근거를 TASK result에 기록합니다.
- Task Intent와 다른 결론을 제안할 수 있으며, 중요한 차이는 `decision_requests`로 R01에게 돌립니다.
- Task Intent 자체를 ADR·current·spec의 확정 결정으로 자동 승격하지 않습니다.
- 최종 프로젝트 기준으로 채택할 내용은 R01 검토 후 ADR·state·spec 등에 별도로 반영합니다.

## 이전 APP-A/C 작업 의도 (원본 보존)

- [TASK-002 · R01 제출 조건 확인](TASK-002.md)
- [TASK-003 · R04 사용자 문제·결과 화면](TASK-003.md)
- [TASK-004 · R02 데이터·이용 조건·운영 제약](TASK-004.md)
- [TASK-005 · R03 동적 구성 MVP·평가](TASK-005.md)

- [TASK-006 · R05 최소 구현 구조·통합 순서](TASK-006.md)
- [TASK-007 · R01 MVP 범위 수렴](TASK-007.md)

## 11/30~12/2 공통 및 상세 설계 TASK 인계

- [TASK-058 · R01 공통/통합](../../artifacts/tasks/TASK-058.json) · [TASK-060 · R02 데이터/DB/정보 준비](../../artifacts/tasks/TASK-060.json) · [TASK-061 · R03 시스템/API](../../artifacts/tasks/TASK-061.json) · [TASK-062 · R04 스토리/UI](../../artifacts/tasks/TASK-062.json) · [TASK-063 · R05 외부 실행/보안](../../artifacts/tasks/TASK-063.json).
- [현행 Phase](../phase-intents/PHASE-20261130-01.md) 및 [주간 운영 의도](../responses/HRESP-20261130-03_week4_design_to_implementation.md). 12/2 구현 필수 인계·교차 검토, 12/3 승인 영역 mock 구현 목표를 기록한 당시 의도다. 적용 단계·활성 TASK·보류 범위는 [CURRENT](../../../CURRENT.md)에서 확인한다.

## 이전 사용자 스토리·플랫폼 조사 단계 (입력 인계 이력)

- [TASK-055 · R02 독립 조사](../phase-intents/PHASE-20261126-01.md) · [TASK-056 · R04 독립 조사](../phase-intents/PHASE-20261126-01.md) · [TASK-057 · R05 독립 조사](../phase-intents/PHASE-20261126-01.md) · [TASK-058 · R01 통합/DB 설계](../phase-intents/PHASE-20261126-01.md)

당시 공통 의도는 이전 Phase에 기록되어 있으며 조사 결과는 후속 상세 설계의 입력으로 참조한다. [작업 공간](../../artifacts/planning/lesson-registration-20261126/README.md)

## 이전 제품 개발 TASK (신규 구현 보류·원본 보존)

- [TASK-048 · 공통 계약·개발 환경 유지 및 점진 통합 검증](TASK-048.md)
- [TASK-049 · 등록 정보 준비·AI 구조화 및 검증](TASK-049.md)
- [TASK-050 · 공통 앱·API·저장·결과 판정 구현](TASK-050.md)
- [TASK-051 · 등록 지원 웹 UI 구현](TASK-051.md)
- [TASK-052 · 숨고 등록 adapter 및 독립 mock 구현](TASK-052.md)
- [TASK-053 · 원격 브라우저 runtime·인증·뷰어 구현](TASK-053.md)
- [TASK-054 · 크몽 등록 adapter 및 독립 mock 구현](TASK-054.md)
