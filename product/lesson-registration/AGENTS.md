# 제품 작업 지침 (사람/AI 공통)

상위 [AGENTS](../../AGENTS.md), [CURRENT](../../CURRENT.md#현행-작업-참조), 실제 활성 Phase 및 본인 TASK/intent를 먼저 확인한다. [작업 정보 선택 원장](../../docs/design/lesson-registration/WORK-CONTEXT.json) 또는 저장소 루트에서 `python tools/work_context.py --task TASK-XXX`로 해당 작업의 공통/필수 계약과 선택 근거를 구분한다. RB-03·DEV-BASELINE의 적용 상태와 현재 승인된 모의 작업 범위만 사용하며, 기준 참조를 신규 실행 승인으로 해석하지 않는다. 다른 담당/전체 설계·과거 문서를 기본 열람하지 않는다.

작업이 승인된 경우에만 담당 branch·경로·PLAN·설치/시험 절차를 확인한다. TASK 목적·소유 범위 내 국소 결정은 owner 자율이며, 공통 계약/공유 의존성/다른 영역 변경은 영향·대안을 관련 owner와 협의한다. R01은 공통 계약·통합 책임이며 플랫폼 구현을 대신하지 않는다. 실제 플랫폼 로그인/등록·자격증명·외부 효과는 현재 금지. 합성 replay·모의 결과는 실제 제품 통과가 아니다. 결과에는 명령·commit·입력·기대/관측·pass/fail/incomplete를 기록한다. 미배정 TASK 활성화 및 다른 owner 원본 변경 금지.

**12/4 한시 예외:** [R03 임시 크몽 통합 책임](../../docs/human/responses/HRESP-20261204-01_r03-temporary-kmong-integration.md). 12/4 한시 위임: R03(TASK-061)이 R05 부재 중 크몽 최초 등록 MOCK 통합에 필요한 Runtime/Viewer/Adapter/독립 관측의 임시 제공자·구현·수정·시험 책임을 맡는다. R02/R04 등 영향 담당자는 직접 ACK·검증, R03 겸임 구간은 역할별 계약·양방향 시험 및 R01 독립 검증. R05 본인 ACK로 기록하지 않는다. 원래 TASK-063·패키지 소유권·원본 브랜치·직접 보고 유지; 복귀 시 인계/권한 종료. 이 구간만 기존 부재 HOLD 예외, 미합의 연결만 HOLD. WORKSPACE 원래 패키지 owner/경로 검사 유지. 여러 패키지 후보는 허용 경로 집합을 정확한 base와 대조, 검사 무력화 금지. 실제 외부 실행 승인 전 MOCK 유지.

## 이전 구현 재현과 영향 비교 (선택)

[기존 제품 작업 공간](README.md), [11/25 이전 공동 개발 기준](contracts/CURRENT-BASELINE.md), [기존 계약](contracts/README.md), [이전 설계 인덱스](../../docs/design/lesson-registration/CURRENT-DESIGN.json), [WORKSPACE](WORKSPACE.json) 및 기존 `dev.py`는 이전 코드 재현 또는 명시 재사용 경계 검토 시에만 필요한 부분을 사용한다. 당시 AGENTS·IB/PD·H1~H9·pinned schema는 현재 계약의 명시 보존 범위만 대조한다. 이전 SQLite 및 실행 명령을 신규 PostgreSQL 계약으로 자동 적용하지 않는다. 이전 원문은 [고정 원본](https://github.com/ik-e/chaja-you/blob/1e99a71ec565d25beaab57a0958f02df21651cf6/product/lesson-registration/AGENTS.md)에 보존한다.


**12/4 후속 책임 경계:** [R05 전수 조사](../../docs/human/responses/HRESP-20261204-02_r05-platform-transition-research.md). R05 연락 연결 및 작업 가능은 R01 보고. R05는 TASK-063에서 7개 플랫폼의 실제 외부 계약 보완 조사와 근거 인계를 담당한다. R03은 TASK-061 및 기존 위임에 따른 크몽 Runtime/Viewer/Adapter/독립 관측의 현재 통합 구현·수정·시험을 계속 담당한다. R05는 기존 코드 읽기/비교 및 조사 결과·변경 제안 전달만 하며 해당 통합 코드·시험·브랜치를 동시에 수정하거나 별도 경쟁 통합을 수행하지 않는다. R03은 전체 7개 재조사를 수행하지 않으며 구현에 필요한 질문/차이만 R05에 전달한다. R05 복귀 자체로 위임이 자동 종료되지 않으며, 인계·권한 복원은 R01이 별도 기록한다. R02/R04의 정보 준비/화면 책임 및 기존 R05 원본·소유권 유지. 조사·실제 실행 승인 구분 유지.

**12/4 독립 재현 후속:** [검토·승인·실행값 정합성 적용](../../docs/human/responses/HRESP-20261204-03_kmong-independent-verification-and-review-values.md). 기존 공통 의미/타입 우선, 동일 준비값에서 사용자 확인 정보 파생·승인 고정·실행/독립 관측 일치. 표현 불가 값만 영향 IF 직접 협의·최소 계약 변경 제안; 현재 고정 RB-03 변경 없음. TASK-065는 완료된 R01 독립 재현 근거(L3 보류); 실제 외부 효과 별도 승인 전 금지.
