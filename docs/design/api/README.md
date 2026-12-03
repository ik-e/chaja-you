# API 설계

엔드포인트, 요청·응답 스키마, 인증, 오류 형식과 예시를 찾는 기술 참조 경로다. 전체 사람용 검토는 [설계 진입점](../README.md), 정확한 현재 revision과 적용 범위는 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

## 현행 레슨 등록 설계

12/2 고정 RB-03:

- [논리 API·컴포넌트 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [요청·응답 교환 스키마](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [행동·계약·근거 추적](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)

논리 API 40개는 설계 범위이며 전체 HTTP 제품 검증 완료를 의미하지 않는다. 승인 및 실제 외부 실행은 별도 조건을 따른다.

<details>
<summary>이전 V4.1/V1, S1.0 제출 및 코드 비교 근거</summary>

[이전 설계 기준](../lesson-registration/CURRENT-DESIGN.md) · [API·포트·오류](../lesson-registration/06-API-PORTS.md) · [이전 코드 경계](../../../product/lesson-registration/contracts/interfaces.py) · [Viewer](../../../product/lesson-registration/contracts/viewer.d.ts) · [S1.0 API 제출 후보](../../step2/API_설계_문서.md). H1~H9/I1~I5, S8 및 PR #44 관련 설명은 [정리 전 안내](https://github.com/ik-e/chaja-you/blob/edd67d1f9d614f878e63bf59377daf7bf2ab46a4/docs/design/api/README.md)에 보존한다. 최신 RB-03 계약을 대체하지 않는다.

</details>

[아키텍처](../architecture/README.md) · [데이터](../data/README.md) · [결정 기록](../decisions/README.md)
