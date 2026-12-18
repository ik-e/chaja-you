# API 설계

엔드포인트, 요청·응답 스키마, 인증, 오류 형식과 예시를 찾는 기술 참조 경로다. 전체 사람용 검토는 [설계 진입점](../README.md), 정확한 현재 revision과 적용 범위는 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

## 현행 작업 라우팅 (2026-12-18)

TASK-071 진행 중: 상세 계약 통합 및 검증 단계. 아래는 고정 작업 후보이며 확정 계약 또는 실행 승인 아님. 기존 12/2 RB-03은 비교/제출 이력으로만 사용한다.

### 적용 기준
[작업별 정보 선택 원장](../lesson-registration/WORK-CONTEXT.json), [TASK-071](../../artifacts/tasks/TASK-071.json), [작업 기준 및 강사 원본 안내](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/README.md). DB V10 동결 기준과 V11 변경 후보는 구분하며 최종 채택 여부를 확인한다.

### 작업본 (목적별)
- [openapi-v15.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/openapi-v15.json) — 외부 REST 21개 동작
- [REQUEST-CONTROL-GRAPH-V05.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/REQUEST-CONTROL-GRAPH-V05.json) — 요청 제어 흐름
- [MODULE-INTERFACES-V04.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/MODULE-INTERFACES-V04.json) — 내부 I/O
- [AI-RUNTIME-CONTRACTS-V01.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json) — AI 교차 계약 및 미결
- [OPERATIONS-CONTRACT-V03.md](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/OPERATIONS-CONTRACT-V03.md) — 업무 기록
- [COMMUNICATION-PROTOCOLS-V03.md](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/COMMUNICATION-PROTOCOLS-V03.md) — 통신 및 실행 경계
- [OBSERVABILITY-V01.md](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/OBSERVABILITY-V01.md) — 운영 관측

### 검증 근거
- [API-V15-INDEPENDENT-REVIEW-20261218.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/API-V15-INDEPENDENT-REVIEW-20261218.json) — 정적 부분 검증; 표준 검증/실행 미완료
- [API-V12-VERIFICATION-20261217.json](https://github.com/ik-e/chaja-you/blob/5e281fdf1b4463bd55704ed771b8795f2058bb76/docs/members/R01/workspace/api-design-20261216/API-V12-VERIFICATION-20261217.json) — 이전 후보 검증 이력

### 작업 의존성
- R01 독립 진행: API 의미/스키마 검증, Operations action/data/참조, 공통 AI 가드레일, 전달·선점·복구 계약.
- 팀 협의: R03 Reference 활성 권한 및 S04, R04 A2 상세 타입, R05 최신 실행 계약과 교차 I/O. 자동 모니터링 제외; 실제 외부 쓰기·배포 미승인.
- 담당자별 공식 상태 및 ACK는 owner 원본을 따르며 작업 후보 존재와 구분한다.

## 이전 레슨 등록 설계 (비교·제출 이력)

12/2 고정 RB-03:

- [논리 API·컴포넌트 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [요청·응답 교환 스키마](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [행동·계약·근거 추적](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)

논리 API 40개는 설계 범위이며 전체 HTTP 제품 검증 완료를 의미하지 않는다. 승인 및 실제 외부 실행은 별도 조건을 따른다.

<details>
<summary>이전 V4.1/V1, S1.0 제출 및 코드 비교 근거</summary>

[이전 설계 기준](../lesson-registration/CURRENT-DESIGN.md) · [API·포트·오류](../lesson-registration/06-API-PORTS.md) · [이전 코드 경계](../../../product/lesson-registration/contracts/interfaces.py) · [Viewer](../../../product/lesson-registration/contracts/viewer.d.ts) · [S1.0 API 제출 후보](../../step2/API_설계_문서.md). H1~H9/I1~I5, S8 및 PR #44 관련 설명은 [정리 전 안내](https://github.com/ik-e/chaja-you/blob/edd67d1f9d614f878e63bf59377daf7bf2ab46a4/docs/design/api/README.md)에 보존한다. 현행 작업 후보 또는 확정 기준을 대체하지 않는다.

</details>

[아키텍처](../architecture/README.md) · [데이터](../data/README.md) · [결정 기록](../decisions/README.md)
