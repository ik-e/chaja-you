# 개발 협업

GitHub 코드·문서 작업과 변경 통합 시 아래 **현행 운영 기준**을 확인합니다.

- **협업 규칙:** [GitHub 코드 관리 협업 규칙](GitHub_코드_관리_협업_규칙.md) — 브랜치, PR, owner별 검증 책임, 커밋, 통합·릴리스 및 보안
- **결정 근거:** [HRESP-20261113-01 협업 운영 분산](../human/responses/HRESP-20261113-01_협업_운영_분산.md) — 2026-11-13 R01 운영 변경
- **확정 문서 기준:** [문서와 산출물 관리 규칙](../문서_관리_규칙.md) — 2026-11-18 갱신, 브랜치·PR·main 및 정본 편집 규칙
- **역할·책임:** [팀 헌장](../charter/팀_헌장.md)
- **AI 작업 진입점:** [AGENTS.md](../../AGENTS.md)
- **과거 배경:** [2026-11-10 킥오프 회의록](../meetings/2026-11-10_킥오프_회의록.md) — 현재의 PR 운영 기준보다 이전 기록

현재는 **의미 있는 기능·계약 변경에 TASK 브랜치와 PR을 기본으로 사용**합니다. 의미가 바뀌지 않는 작은 문서·프로젝션 갱신은 직접 반영할 수 있으며, 모든 PR에 R01 승인을 요구하지 않습니다. TASK 내부는 owner, 공유 계약은 관련 owner, 제품 범위·공통 구조는 R01이 결정·확인합니다.

**브랜치 종료 기준:** [브랜치 수명 주기와 종료](GitHub_코드_관리_협업_규칙.md#브랜치-수명-주기와-종료)에 따라 통합 완료된 작업 브랜치는 삭제한다. 미채택·취소·보류는 필요한 원본과 사유를 보존하고 정리하며, 활성 작업과 개인 브랜치는 유지한다. [2026-11-24 R01 결정 근거](../human/responses/HRESP-20261124-01_branch-lifecycle.md).

이 README와 협업 규칙은 기존 결정을 설명하는 문서입니다. 새 운영 결정을 임의로 만들지 않으며, 기준이 바뀔 때에는 사람의 결정 기록을 근거로 함께 갱신합니다.

## 현행 개발 참조

| 목적 | 먼저 확인할 문서 |
| --- | --- |
| 개발 기준 및 공통 경계 | [DEV-BASELINE](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEV-BASELINE-20261202.md) |
| 공통 로컬 구축 | [LOCAL-SETUP](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/LOCAL-SETUP.md) |
| 자신의 구현 영역 | [R01](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/R01-LOCAL-GUIDE.md) · [R02](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/R02-LOCAL-GUIDE.md) · [R03](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/R03-LOCAL-GUIDE.md) · [R04](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/R04-LOCAL-GUIDE.md) · [R05](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/R05-LOCAL-GUIDE.md) 중 해당 담당만 |
| 정확한 파일·경로·참조 검증 | [개발 참조 지도](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEVELOPER-REFERENCE-MAP.md) (선택 상세 자료) |

공통 개발 기준 및 필요한 역할별 절차만 확인한다. 다른 담당 안내, 전체 경로 지도, 환경 인계 당시의 보고서는 일반 선행 읽기 대상이 아니다. 기존 기준의 정확한 적용·실행 권한은 CURRENT를 따른다.

[CURRENT의 현행 작업 참조](../../CURRENT.md#현행-작업-참조)에서 고정 설계 RB, DEV-BASELINE, 활성 TASK와 별도 구현 근거를 확인한다. 기준선·실행 허용·담당별 작업 결과를 분리한다. 기존 제품 작업 공간은 이전 구현 재현에도 사용되며 새 구현 승인으로 해석하지 않는다.

## 2026-11-24 독립 PoC 적용 경계 (당시 기록)

당시 [작업 공간](../../prototype/lesson-registration/README.md)의 R03/R04/R05 독립 실험은 해당 TASK 브랜치와 디렉터리에 격리한다. 기존 PR #41은 종료되었고, 이번 공통 기준선 보완에 새 PR은 만들지 않는다. 일반 협업 규칙은 유지하며 제품 코드 승격·통합은 R01의 별도 결정 이후 진행한다.
