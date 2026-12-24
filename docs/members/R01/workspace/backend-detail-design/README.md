# 백엔드 상세 설계 작업 공간

현재 단계: H07 확정 권고, 상세 설계 진입 전. 기존 API/DB 정본 우선.

## 사용 순서

1. [설계 기준](00-design-baseline.md)
2. [논리·물리 아키텍처](H-architecture.md)
3. [상태 및 흐름](H-state-and-flows.md)
4. [상태 인벤토리 V04](03-state-subject-inventory-v04.json)
5. [검증 기록](H-review.md)

[manifest.json](manifest.json)은 문서별 역할과 기준 blob을 관리한다. 후보 문서는 구현 명세가 아니다. 파일 이동은 역참조 조사 후 수행한다.

## 기존 정본

- API: `docs/design/api/openapi-v17.5.json`
- DB: `docs/design/api/db-v12-schema-corrected.sql`
- 배포: [V07 edc31512](https://github.com/ik-e/chaja-you/blob/edc31512d91918ef3262b47f7e725621489fa5b9/product/lesson-registration-next/infra/DEPLOYMENT-BASELINE-V07.md)

## 재검증 대상 (51)

- [00-db-contract-delta.json](00-db-contract-delta.json)
- [00-db-design-review.json](00-db-design-review.json)
- [00-db-minimum-data-review.json](00-db-minimum-data-review.json)
- [00-operations-api-system-contract.json](00-operations-api-system-contract.json)
- [00-operations-field-contract.json](00-operations-field-contract.json)
- [00-operations-minimum-by-flow.json](00-operations-minimum-by-flow.json)
- [00-operations-minimum-verification.json](00-operations-minimum-verification.json)
- [00-operations-record-principles.json](00-operations-record-principles.json)
- [01-architecture.json](01-architecture.json)
- [01-branch-candidate-triage.json](01-branch-candidate-triage.json)
- [01-data-contract-catalog.json](01-data-contract-catalog.json)
- [01-data-field-lineage.json](01-data-field-lineage.json)
- [01-data-flow-draft.json](01-data-flow-draft.json)
- [01-data-minimum-review.json](01-data-minimum-review.json)
- [01-golden-case-branches.json](01-golden-case-branches.json)
- [01-internal-operations.json](01-internal-operations.json)
- [01-operation-branch-inventory.json](01-operation-branch-inventory.json)
- [01-operation-dependencies.json](01-operation-dependencies.json)
- [01-public-contract-branch-baseline.json](01-public-contract-branch-baseline.json)
- [01-shared-policy-operation-map.json](01-shared-policy-operation-map.json)
- [01-source-branch-operation-map.json](01-source-branch-operation-map.json)
- [01-source-policy-branches.json](01-source-policy-branches.json)
- [01-source-sequence-branches.json](01-source-sequence-branches.json)
- [01-verification.json](01-verification.json)
- [02-functional-connections.json](02-functional-connections.json)
- [02-functional-definitions.json](02-functional-definitions.json)
- [02-functional-dependencies.json](02-functional-dependencies.json)
- [02-functional-refinement.json](02-functional-refinement.json)
- [02-functional-structure.json](02-functional-structure.json)
- [02-functional-verification.json](02-functional-verification.json)
- [02-logical-functions-v01.json](02-logical-functions-v01.json)
- [02-logical-module-review.json](02-logical-module-review.json)
- [03-four-component-design-v02.json](03-four-component-design-v02.json)
- [03-logical-architecture-candidate.json](03-logical-architecture-candidate.json)
- [03-logical-architecture-review.json](03-logical-architecture-review.json)
- [03-logical-boundaries-v02.json](03-logical-boundaries-v02.json)
- [03-module-boundaries-v03.json](03-module-boundaries-v03.json)
- [03-module-boundary-review.json](03-module-boundary-review.json)
- [03-state-transition-cross-review-v01.json](03-state-transition-cross-review-v01.json)
- [04-flow-module-connections-v01.json](04-flow-module-connections-v01.json)
- [04-function-branch-trace-v01.json](04-function-branch-trace-v01.json)
- [04-function-connections-v03.json](04-function-connections-v03.json)
- [04-functional-reconciliation.json](04-functional-reconciliation.json)
- [04-resource-connections-v01.json](04-resource-connections-v01.json)
- [05-conversion-reference-source-review.json](05-conversion-reference-source-review.json)
- [05-functional-interface-linkage.json](05-functional-interface-linkage.json)
- [05-integrated-function-access-v01.json](05-integrated-function-access-v01.json)
- [05-interface-boundary-classification.json](05-interface-boundary-classification.json)
- [05-module-interface-catalog-v01.json](05-module-interface-catalog-v01.json)
- [05-transfer-contracts-specialized.json](05-transfer-contracts-specialized.json)
- [06-function-signatures-file-candidates-v01.json](06-function-signatures-file-candidates-v01.json)

## 현행 기준 (5)

- [00-design-baseline.md](00-design-baseline.md)
- [03-state-subject-inventory-v04.json](03-state-subject-inventory-v04.json)
- [H-architecture.md](H-architecture.md)
- [H-review.md](H-review.md)
- [H-state-and-flows.md](H-state-and-flows.md)

## 과거 이력 (4)

- [03-five-view-design-v01.json](03-five-view-design-v01.json)
- [03-state-subject-inventory-v02.json](03-state-subject-inventory-v02.json)
- [03-state-subject-inventory-v03.json](03-state-subject-inventory-v03.json)
- [04-function-connections-v02.json](04-function-connections-v02.json)

## 남은 검증

후보 간 의미 충돌, 정확한 상태 판정 및 전이, 데이터 계약, 파일/함수 매핑, 역참조 및 CI. 기존 API/DB/코드는 변경하지 않는다.
