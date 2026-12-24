# 백엔드 설계 작업 공간

현재 기준: API 중심 7개 논리 모듈. 기존 상위 4분류/10책임 구조는 대체됨. 상세 의미 검증 및 물리 코드 설계 미완료.

## 현재 문서

- **[전체 업무 흐름 연결 검토 V01](D-overall-flow-verification-v01.md)** — 세부 알고리즘보다 먼저 8개 사용자·시스템 큰 흐름과 10개 연결 검증 관문을 확인한다. 현재 검토 후보. [검증 결과 V01](D-overall-flow-verification-results-v01.md): API 20/20·시스템 7/7 연결, 실제 충돌 1건 및 연결 보완 필요.

- **[새 통합 상세 설계 V01](D-api-centered-integrated-detail-v01.md)** — 7개 모듈 전체, 공개 API 20개·시스템 흐름 7개, 데이터·상태·오류·원자성 계약. 상위 설계와 별도 문서이며 필드·분기 의미 검증 및 실제 코드 대조는 미완료.

- [설계 기준](00-design-baseline.md)
- [채택 논리 아키텍처 및 배포 기준](H-architecture.md)
- [유지 상태·흐름](H-state-and-flows.md)
- [현재 작업 계획](D-plan.md)
- [기본 입출력 계약](H-api-centered-module-interfaces-v01.md)
- [V01 보완 계약](H-api-centered-module-interfaces-v02.md)
- [내부 기능 구조](H-api-centered-module-functions-v01.md)
- [상세 연산 추적](H-api-centered-internal-flows-v01.json)
- [구조 검증](H-api-centered-verification-v01.json)
- [검증 이력 및 현재 판정](H-review.md)
- [상태 인벤토리](03-state-subject-inventory-v04.json)

## 기존 정본

- API: `docs/design/api/openapi-v17.5.json`
- DB: `docs/design/api/db-v12-schema-corrected.sql`
- 배포: [V07](https://github.com/ik-e/chaja-you/blob/edc31512d91918ef3262b47f7e725621489fa5b9/product/lesson-registration-next/infra/DEPLOYMENT-BASELINE-V07.md)

## 참고 및 이력

[manifest.json](manifest.json)에서 전체 파일의 역할 및 blob을 확인한다. 과거 분해는 현재 설계 기준이 아니다. 기존 사용자 흐름, 상태, 보안, 오류 대응 및 운영 활성화 제한은 유지한다. 파일 삭제·이동 없음.
