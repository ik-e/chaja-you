# R02 9개 관계 물리 설계 최종 검토안

상태: 설계 검토 가능, 실제 DB/통합 채택 미완료.

- 9개 테이블, 100개 물리 컬럼, 83개 내부 구조, 363개 내부 속성, 80개 정보 항목, 합성 행 19개.
- 직접 검사 691/691 통과. 거부 기대 사례 35개 포함. 이전 참조 모델 67/67 및 결함 탐지 16/16은 별도 검증이며 합산하지 않는다.
- 발견 보완: APPLIED sample proof order ref matches history; Missing current goal state explicitly rejected rather than test exception; Synchronize concrete APPLIED sample order references with fixture evidence.

| 기준 | 판정 | 근거 |
|---|---|---|
| PHY01 | PASS_DOCUMENT | 9 table roles/granularity/lifecycle |
| PHY02 | PASS_DOCUMENT_AND_SAMPLE | 100 columns, 83 structures, 363 properties, 80 catalog entries |
| PHY03 | PASS_SELECTED_FIXTURES | 19 rows, selected positive/negative conditions and references; native rules not exhaustive |
| PHY04 | PARTIAL | static DDL and selected JSON/reference constraints checked; actual gateway/SQL enforcement pending |
| PHY05 | PARTIAL | qualitative workload assumptions; no measured physical performance |
| PHY06 | PARTIAL | static DDL dictionary alignment and synthetic evidence checks; actual transactions and retention pending |
| PHY07 | PASS_REPORTING_ONLY | design vs SQL/load/migration/IF approval separated |

## 검토 결정

9 relations remain preferred review candidate; no evidence requiring another relation in selected design checks; no proof of absolute minimum.

## 미검증 및 HOLD

- H4/H5 external API pair and no-op/auto-save contract final adoption unresolved; do not change existing WIRE
- actual external identity/support/permissions, quota and claims semantics, SNS reuse, local recovery conditional
- retention period, legal basis, log access and purge/backup; no actual telemetry/user evaluation activation
- DDL actual PostgreSQL parse/execute, JSONB constraints, permissions, lock contention, performance, migration, IF ACK NOT_RUN
- All 243 research groups mapped at group level; native rule/validator and concrete payload per provider still unverified
- Candidate schema typed; actual CHECK/trigger/writer gateway, production credentials, full proof retention and migration not implemented

R01 review of design candidate, then R02/R03/R04/R05 interface alignment and real PostgreSQL execution/concurrency/load/retention/migration tests; external effects and SV activation remain HOLD.

- [데이터 사전](R02-NINE-DATA-DICTIONARY.md)
- [JSONB 사전](R02-NINE-JSONB-DICTIONARY.md)
- [검증 코드](r02-nine-validation.js) / [결과](r02-nine-validation-results.json)
- [DDL](r02-nine-schema.sql) / [합성 행](r02-nine-fixture.json)
