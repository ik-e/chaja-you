# 아키텍처

시스템 구성·책임·데이터 흐름을 찾는 기술 참조 경로다. 사람이 서비스 전체를 검토할 때는 [설계 진입점](../README.md)의 목적별 멘토링 자료를 선택하고, 실제 구현 기준과 적용 범위는 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

## 현행 레슨 등록 설계

12/2 고정 RB-03의 구조·흐름 확인 경로:

- [설계 개요 및 활성 파일](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) — 구조와 정책, 적용 한계
- [시스템 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) — 컴포넌트 책임과 논리 계약
- [사용자 행동·상태·흐름](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) — 업무 및 상태 전이
- [UI 상호작용 체크리스트](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) — 화면과 사용자 행동

실제 모듈 통합 및 외부 실행의 완료를 의미하지 않는다. 정확한 현재 revision은 CURRENT의 참조를 우선한다.

<details>
<summary>11/24~26 이전 설계·구현 비교 근거</summary>

[이전 설계 기준](../lesson-registration/CURRENT-DESIGN.md) · [논리 상태](../lesson-registration/02-LOGIC.md) · [실행·저장·인증·UI](../lesson-registration/07-EXECUTION.md) · [통합 구조](../lesson-registration/08-INTEGRATION.md) · [공통 구현 계약](../../../product/lesson-registration/contracts/README.md) · [시스템 구조 요약](../lesson-registration/SYSTEM-OVERVIEW.md) · [PREP 제출 후보](../../step3/단일에이전트_상태전이그래프_설계서.md). [정리 전 안내와 당시 해석](https://github.com/ik-e/chaja-you/blob/edd67d1f9d614f878e63bf59377daf7bf2ab46a4/docs/design/architecture/README.md).

</details>

[API](../api/README.md) · [데이터](../data/README.md) · [결정 기록](../decisions/README.md)
