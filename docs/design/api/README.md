# API 설계

엔드포인트, 요청·응답 스키마, 인증, 오류 형식과 예시를 찾는 기술 참조 경로다. 전체 사람용 검토는 [설계 진입점](../README.md), 정확한 현재 revision과 적용 범위는 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

## 현행 구현 기준 (2026-12-21)

PR #142 병합 완료. API V17.5 (20 공개 API, 7 시스템 시퀀스; PR #142의 V17.4.1에 FILE-01 보완 적용), DB V12 (4 테이블, 33 컬럼), Operations registry V02를 구현 기준으로 사용한다. 이전 멘토 검토는 완료되었으며 세부 수정마다 재검토를 요구하지 않는다(R01 확인). 실행 검증은 구현 단계에서 수행하며 실제 외부 실행 및 배포 승인은 별도이다.

- [현행 구현 기준 및 우선순위](IMPLEMENTATION-BASELINE.json)
- [현행 OpenAPI V17.5](openapi-v17.5.json)
- [파일 전송 상세 계약](FILE-TRANSFER-CONTRACT-V01.md)
- [파일 내부 계약 및 시퀀스 보완](FILE-01-INTEGRATION.json)

아래 PR #142 원본은 FILE-01 보완과 함께 적용하며, 이전 OpenAPI V17.4.1은 현행 wire 기준이 아니다. UI 상세 설계 및 실제 실행 검증은 별도이다.

- [README.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/README.md)
- [openapi-v17.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/openapi-v17.json)
- [MODULE-INTERFACES-V04.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/MODULE-INTERFACES-V04.json)
- [SYSTEM-SEQUENCES-20261220.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SYSTEM-SEQUENCES-20261220.md)
- [AI-RUNTIME-CONTRACTS-V01.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json)
- [AI-RUNTIME-GUARDRAILS-V01.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json)
- [OPERATIONS-SEQUENCE-CONTRACT-V03.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OPERATIONS-SEQUENCE-CONTRACT-V03.md)
- [OPERATIONS-ACTION-REGISTRY-V02.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OPERATIONS-ACTION-REGISTRY-V02.json)
- [REMOTE-BROWSER-TRANSPORT-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/REMOTE-BROWSER-TRANSPORT-V01.md)
- [db-v12-candidate/schema.sql](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/db-v12-candidate/schema.sql)
- [db-v12-candidate/json-values.schema.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json)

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
