# 설계 정본 공간

## 현행 설계에서 사용하는 자료

[설계 문서 진입점](../../design/README.md)은 현재 사용 기준과 이전 설계의 참조 역할을 구분한다. 정확한 기획·공통·상세·평가·개발 기준의 고정 revision과 적용 상태는 [CURRENT의 현행 작업 참조](../../../CURRENT.md#현행-작업-참조) 및 각 원본의 catalog/DEV-BASELINE pin을 따른다. 현재 설계 파일은 main의 원래 경로(planning 포함)에 배치했으며 [현행 작업 기준 원장](../../design/lesson-registration/WORKING-BASELINE-20261202.json)의 고정 ref/blob과 사용 역할을 따른다. 이 디렉터리에 있다는 이유만으로 현행 설계가 되는 것은 아니다. [이전 설계 보관](../../archive/design-history-20261202/README.md)은 재현·비교용이다.

## 이전 설계와 재사용 근거

- `lesson-registration-20261124/` 및 [이전 구현 기준선 인덱스](../../design/lesson-registration/CURRENT-DESIGN.json)는 11/24–26 설계·기존 구현의 추적 및 재현용이다. 명시 유지된 승인과 불변조건은 현재 공통 기준의 catalog에 따라 선별 참조한다.
- [이전 Target Design 가설](target_design.json) 및 [사람용 표현](../../design/TARGET-DESIGN.md)은 이전 상위 시스템 가설과 검증의 이력이다. 현재 레슨 등록 제품 계약을 대체하지 않는다.
- 독립 설계·이전 기준선·미채택 후보와 현행 설계의 구분은 [기존 조사 원장](../../review/DOCUMENT-INVENTORY-20261202.md)을 따른다. 경로·고정 원본과 이전 도구 의존을 보존한다.

## 설계 계층 (기존 방법론 및 이력 참조)

1. **Human Intent** — `docs/human/INTENT.md`
   - 장기 목적, 가치, 제약, 결정 권한.
2. **Target Design Hypothesis** — `target_design.json`
   - 최종 시스템에 필요한 능력, 경계, 설계 가설, 열린 질문.
   - 구현 구조의 확정본이 아니다.
3. **Domain / MVP Design**
   - 향후 `domains/` 또는 기존 `specs/`, `planning/`에서 관리.
   - 특정 도메인과 최소 실험이 어떤 Target Design 가설을 검증하는지 명시한다.
4. **Component / Interface Design**
   - 향후 `components/` 또는 관련 TASK/spec에서 관리.
   - 현재 구현에 필요한 상태, 계약, API/인터페이스를 구체화한다.
5. **Implementation**
   - 실제 코드와 실행 환경.
6. **Evidence / Evaluation**
   - `docs/artifacts/runs/`, `docs/artifacts/evaluations/`, TASK result.
   - 결과를 Target Design 가설에 되돌린다.

## 하위 설계 문서 규칙

새 하위 설계는 가능한 범위에서 다음을 가진다.

- `parent_ref`: 어떤 상위 설계에서 도출되었는지
- `tests_hypotheses`: 어떤 capability/가설/질문을 검증하는지
- `scope_boundaries`: 이번 설계가 다루지 않는 것
- `revisit_when`: 어떤 관찰이나 결과가 나오면 다시 설계할지

상위에서 필요한 **능력과 질문은 top-down**으로 유지하고, 구체 구조의 공통화와 일반화는 **실제 도메인 구현과 평가에서 bottom-up**으로 확인한다.

이전 사람용 Target Design은 `docs/design/TARGET-DESIGN.md`로 프로젝션한다. 사람이 수정 의견을 내면 먼저 정본 또는 Intent/ADR에 반영한 뒤 다시 생성한다.
