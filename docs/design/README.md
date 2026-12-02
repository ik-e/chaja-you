# 설계 문서

## 현재 레슨 등록 지원 서비스

**사람 검토:** [목적별 멘토링 자료](https://github.com/ik-e/chaja-you/blob/e59198d980195e12c8a0f92e7cb8666a72ee28bc/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/README.md)에서 기획, 플랫폼 분석, 사용자 스토리, DB 설계의 현재 공유 버전을 선택한다. Notion은 프로젝트 맥락·진행 상황·검토 질문 및 의견 교환 공간이다. 이전 통합 검토본은 이력이며 필수 선행 읽기가 아니다.

## 현행 설계 작업에 사용하는 자료

설계 시작 시 [CURRENT의 현행 작업 참조](../../CURRENT.md#현행-작업-참조)를 우선한다. 검토 기준의 고정, 정책 채택, 세부 계약 합의, 구현 재개, 실제 외부 실행 및 제품 수용은 별개다.

| 설계 영역 | 사용 기준 | 적용 범위 |
| --- | --- | --- |
| 기획·요구사항 | [기획 V1.2](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) | 후속 설계 입력, 실제 제품 범위 승인 별도 |
| 공통 정책·용어·동작·흐름·상태 | [공통 설계 기준선](https://github.com/ik-e/chaja-you/blob/f81071636b6286626008cae1ea73b17fbfd559d8/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json) | 12/1 채택 범위; catalog의 고정 원본과 보완 우선순위 적용 |
| 상세 API·DB·UI·업무·생애주기 | [RB-03 검토 공지](https://github.com/ik-e/chaja-you/blob/a1272285c29429baedf79b68e34603fff342dfe8/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TEAM-REVIEW-BASELINE-20261202-03.md) · [고정 상세 설계](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) | DEV-BASELINE의 11개 pin; 최종 상세 승인·직접 IF 합의 별도 |
| 가치·품질·수용·운영 설계 | [서비스 평가 V0.3.1](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/README.md) | 채택된 설계 기준과 상세 판정 규칙; 실측/운영 승인 별도 |
| 개발 환경·구현 경계 | [DEV-BASELINE](https://github.com/ik-e/chaja-you/blob/9c5bdf4e57cfa9e477020c156086f816bd608e3d/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEV-BASELINE-20261202.json) | 고정 개발 참조; 실행 승인이나 실제 배포 아님 |

필요한 상세 영역만 선택한다.

| 찾을 내용 | 경로 |
| --- | --- |
| 논리 구성·책임·상태 | [아키텍처](architecture/README.md) |
| HTTP·업무 포트·실행 경계 | [API](api/README.md) |
| 데이터 의미·스키마·생애주기 | [데이터](data/README.md) |
| 결정·선행 근거·검증 | [설계 결정](decisions/README.md) |
| 개발환경·담당자별 안내 | [개발 협업](../development/README.md) |

<details>
<summary>이전 설계 — 11/24–26 기준 및 독립안 (재현·비교·선별 재사용)</summary>

다음은 해당 시점의 설계·제품 재현과 영향 분석을 위한 자료다. 최신 RB-03 계약이나 실제 제품 수용을 대체하지 않는다. 이전 자료 중 현재 공통 기준선의 catalog 또는 RB-03에서 명시 참조한 내용은 해당 역할과 범위에서만 재사용한다. 예를 들어 A1–A4, H6/H8 기존 불변조건, 독립안의 데이터 사전·외부 근거 및 U15 평가 근거는 무조건 폐기하지 않는다.

- [독립 상세 설계 V0.11 — 비교 원본](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-final-review-index-v01.json) · 이전 공통·팀 독립안·수정 전 RB-01/02는 비교 이력.
- [이전 구현 기준선 추적 · 사람용](lesson-registration/CURRENT-DESIGN.md) · [이전 구현 인덱스 · AI용](lesson-registration/CURRENT-DESIGN.json) · [시스템 설계 요약](lesson-registration/SYSTEM-OVERVIEW.md) · [11/26 제출 문서 연결](lesson-registration/CURRENT-DOCUMENTS.md)
- [기존 제품 계약](../../product/lesson-registration/contracts/README.md) · [작업 공간](../../product/lesson-registration/README.md)
- [고정 스냅샷](lesson-registration/README.md) · [전체 이력](lesson-registration/12-HISTORY.md) · [2026-11-25 브랜치 검토](lesson-registration/BRANCH-REVIEW-20261125.md)
- [기존 기준선 적용 규칙](lesson-registration/BASELINE-POLICY.md) · [독립 검증 실행](lesson-registration/VALIDATION.md)

11/24~26 생성 인덱스의 정본을 갱신할 때는 `node tools/generate_lesson_current_design.mjs`와 `--check`를 사용한다. 생성 인덱스는 과거 설계 채택·IB-01~05·작업 패키지·검증의 연결이며 새 정본 또는 승인으로 취급하지 않는다.

</details>

[AI 설계 정본 공간](../artifacts/design/README.md) · [ADR](../adr/README.md) · [문서 관리 규칙](../문서_관리_규칙.md) · [팀 헌장](../charter/팀_헌장.md). 실서비스 권한 및 최종 제품 수용은 별도 확인한다.
