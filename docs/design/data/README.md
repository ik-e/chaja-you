# 데이터 설계

DB 스키마, 엔터티 관계, 데이터 보존·마이그레이션 기준을 찾는 기술 참조 경로다. 사람용 데이터 구조 검토는 [설계 진입점](../README.md)의 목적별 DB 검토 자료에서 시작한다.

## 현행 레슨 등록 설계

12/2 고정 RB-03 기준은 PostgreSQL 대상 물리 설계(9관계·97컬럼)와 다음 계약이다.

- [PostgreSQL DDL](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql)
- [물리 데이터 사전](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json)
- [교환 스키마](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [생애주기 정책·검증 원장](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json)
- [세 저장본 관리 결정 ADR-004](../../adr/ADR-004_레슨_3종_관리.md)

실제 DB 및 전체 제품 수용과는 구별한다. 최신 revision과 적용 상태는 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

<details>
<summary>이전 SQLite 구현·V4.1 및 S1.0 제출 비교 근거</summary>

[이전 설계 기준](../lesson-registration/CURRENT-DESIGN.md) · [데이터 의미](../lesson-registration/03-DATA.md) · [V4.1 스키마](../lesson-registration/04-SCHEMA.md) · [플랫폼 프로필](../lesson-registration/05-PLATFORMS.md) · [이전 DB 제출 후보](../../step2/데이터베이스_스키마_설계서.md). 이전 SQLite 채택과 당시 구현 관찰은 [정리 전 안내](https://github.com/ik-e/chaja-you/blob/edd67d1f9d614f878e63bf59377daf7bf2ab46a4/docs/design/data/README.md)에 보존하며 현재 PostgreSQL 설계의 대체 지시로 해석하지 않는다.

</details>

[아키텍처](../architecture/README.md) · [API](../api/README.md) · [결정 기록](../decisions/README.md)
