# 현재 상태 원본

[project.json](project.json)의 최종 목표와 운영 원칙은 프로젝트 리더가 결정해 갱신한다. [PROJECT](../../../PROJECT.md)는 이 데이터에서 생성된다.

[current.json](current.json)의 `active_phase_intent_ref`는 [현재 단계 의도](../../human/phase-intents/README.md)를 가리킵니다. 이전 찾아you 제품·WBS의 실제 실행은 보류 중이며 공식 제출에 필요한 잠정안만 유지합니다.

`reference_navigation`은 확인된 후속 원본의 고정 commit/path/blob 및 적용 상태를 담는 탐색 정보다. 활성 Phase/TASK와 독립이며 새 업무 배정이나 승인으로 해석하지 않는다. [CURRENT](../../../CURRENT.md), PROJECT, EVAL의 참조 요약은 이 필드에서 생성한다. 생성기는 고정 commit/path/blob 및 기존 DEV-BASELINE의 설계 pin과 설계·개발·제출 기준선 연결을 검사한다. 이를 위해 관련 참조 브랜치를 포함한 Git 전체 이력(`git fetch --all`, 얕은 복제는 필요 시 unshallow)이 필요하다. 작업 트리의 이전 계약 사본으로 대체하지 않는다. 참조 대상 이력은 다른 보존 ref에서 확인하기 전 브랜치를 삭제하지 않는다. 이 검사는 설계 의미 검증·구현 승인과 별개다.

[current.json](current.json)의 우선순위·결정 요청·제출물 상태를 작업 담당자와 R01이 갱신한다. [CURRENT](../../../CURRENT.md), [검토 화면](../../review/README.md), [제출물 목록](../../submissions/README.md)은 이 데이터에서 생성된다.

[이전 TASK-001~021 종료 정산](legacy_task_closeout_20261118.json) · [원문 불변 스냅샷 목록](../../archive/2026-11-18-task-closeout/manifest.json)에서 과거 결과와 인계 사유를 확인합니다. 이전 TASK의 canonical 상태는 역사적 기록이므로 현재 실행 목록으로 취급하지 않습니다.

[11/30 설계 TASK 인계 원장](design-task-handoff-20261130.json)은 이전 구현 보류, 독립 결과 인계 및 현행 설계 배정을 연결한다. 기존 TASK 상태와 결과를 소급 변경하지 않는다.

## 담당자 직접 진행 보고

[팀원별 상태](../../members/README.md)는 각 owner의 최신 보고를 공식 TASK 배정·상태와 별도로 읽는다. current.json의 team_progress는 정책과 진입 경로만 담고 개인 보고 값을 중복 저장하지 않는다. `python tools/member_status.py` 및 CI Summary는 현재 파일을 읽어 집계한다. 실제 결과 및 실행 권한은 기존 정본과 명시 승인에 따른다. `current_baseline_lifecycle`은 11/25 전환 이력으로 표시되며 현행 Phase 포인터가 아니다.

## 운영 사건 기록

상세 원본은 원인 분석·유사 오류 판단·근거 확인 시 선택적으로 조회합니다. 현행 상태에는 미해결 영향만, 관련 규칙에는 필요한 교정 기준만 반영합니다. 이 목록은 활성 TASK나 기본 읽기 목록이 아닙니다.

- [OPS-20261126-MERGE-01](merge-review-20261126.json): 병합 판단 및 권한 확인 오류. 현행 규칙은 AGENTS.md에 반영.
- [OPS-20261201-TASK-01](task-identity-review-20261201.json): TASK ID 중복 및 교정 대상 오판. 현행 규칙은 TASK.md에 반영.

[AI 산출물 목차](../README.md)
