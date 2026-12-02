# 설계 문서

## 현재 레슨 등록 지원 서비스

**사람 검토:** [목적별 멘토링 자료](https://github.com/ik-e/chaja-you/blob/e59198d980195e12c8a0f92e7cb8666a72ee28bc/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/README.md)에서 기획, 플랫폼 분석, 사용자 스토리, DB 설계의 현재 공유 버전을 선택한다. Notion은 프로젝트 맥락·진행 상황·검토 질문 및 의견 교환 공간이다. 이전 통합 검토본은 이력이며 필수 선행 읽기가 아니다.

**구현·정밀 검토:** [CURRENT의 현행 작업 참조](../../CURRENT.md#현행-작업-참조)에서 최신 고정 설계와 개발 기준 및 적용 범위를 확인한다. 필요한 영역만 선택한다.

| 찾을 내용 | 경로 |
| --- | --- |
| 논리 구성·책임·상태 | [아키텍처](architecture/README.md) |
| HTTP·업무 포트·실행 경계 | [API](api/README.md) |
| 데이터 의미·스키마·생애주기 | [데이터](data/README.md) |
| 결정·선행 근거·검증 | [설계 결정](decisions/README.md) |
| 개발환경·담당자별 안내 | [개발 협업](../development/README.md) |

<details>
<summary>11/24~26 기존 설계·구현 및 제출 근거 (재현·비교용)</summary>

다음은 해당 시점의 설계·제품 재현과 영향 분석을 위한 자료다. 최신 RB-03 계약이나 실제 제품 수용을 대체하지 않는다.

- [기존 설계 기준 · 사람용](lesson-registration/CURRENT-DESIGN.md) · [기존 설계 인덱스 · AI용](lesson-registration/CURRENT-DESIGN.json) · [시스템 설계 요약](lesson-registration/SYSTEM-OVERVIEW.md) · [11/26 제출 문서 연결](lesson-registration/CURRENT-DOCUMENTS.md)
- [기존 제품 계약](../../product/lesson-registration/contracts/README.md) · [작업 공간](../../product/lesson-registration/README.md)
- [고정 스냅샷](lesson-registration/README.md) · [전체 이력](lesson-registration/12-HISTORY.md) · [2026-11-25 브랜치 검토](lesson-registration/BRANCH-REVIEW-20261125.md)
- [기존 기준선 적용 규칙](lesson-registration/BASELINE-POLICY.md) · [독립 검증 실행](lesson-registration/VALIDATION.md)

11/24~26 생성 인덱스의 정본을 갱신할 때는 `node tools/generate_lesson_current_design.mjs`와 `--check`를 사용한다. 생성 인덱스는 과거 설계 채택·IB-01~05·작업 패키지·검증의 연결이며 새 정본 또는 승인으로 취급하지 않는다.

</details>

[AI 설계 정본 공간](../artifacts/design/README.md) · [ADR](../adr/README.md) · [문서 관리 규칙](../문서_관리_규칙.md) · [팀 헌장](../charter/팀_헌장.md). 실서비스 권한 및 최종 제품 수용은 별도 확인한다.
