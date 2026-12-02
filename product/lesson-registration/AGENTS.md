# 제품 작업 지침 (사람/AI 공통)

상위 [AGENTS](../../AGENTS.md), [CURRENT](../../CURRENT.md#현행-작업-참조), 실제 활성 Phase 및 본인 TASK/intent를 먼저 확인한다. [작업 정보 선택 원장](../../docs/design/lesson-registration/WORK-CONTEXT.json) 또는 저장소 루트에서 `python tools/work_context.py --task TASK-XXX`로 해당 작업의 공통/필수 계약과 선택 근거를 구분한다. RB-03·DEV-BASELINE의 적용 상태와 현재 승인된 모의 작업 범위만 사용하며, 기준 참조를 신규 실행 승인으로 해석하지 않는다. 다른 담당/전체 설계·과거 문서를 기본 열람하지 않는다.

작업이 승인된 경우에만 담당 branch·경로·PLAN·설치/시험 절차를 확인한다. TASK 목적·소유 범위 내 국소 결정은 owner 자율이며, 공통 계약/공유 의존성/다른 영역 변경은 영향·대안을 관련 owner와 협의한다. R01은 공통 계약·통합 책임이며 플랫폼 구현을 대신하지 않는다. 실제 플랫폼 로그인/등록·자격증명·외부 효과는 현재 금지. 합성 replay·모의 결과는 실제 제품 통과가 아니다. 결과에는 명령·commit·입력·기대/관측·pass/fail/incomplete를 기록한다. 미배정 TASK 활성화 및 다른 owner 원본 변경 금지.

## 이전 구현 재현과 영향 비교 (선택)

[기존 제품 작업 공간](README.md), [11/25 이전 공동 개발 기준](contracts/CURRENT-BASELINE.md), [기존 계약](contracts/README.md), [이전 설계 인덱스](../../docs/design/lesson-registration/CURRENT-DESIGN.json), [WORKSPACE](WORKSPACE.json) 및 기존 `dev.py`는 이전 코드 재현 또는 명시 재사용 경계 검토 시에만 필요한 부분을 사용한다. 당시 AGENTS·IB/PD·H1~H9·pinned schema는 현재 계약의 명시 보존 범위만 대조한다. 이전 SQLite 및 실행 명령을 신규 PostgreSQL 계약으로 자동 적용하지 않는다. 이전 원문은 [고정 원본](https://github.com/ik-e/chaja-you/blob/1e99a71ec565d25beaab57a0958f02df21651cf6/product/lesson-registration/AGENTS.md)에 보존한다.
