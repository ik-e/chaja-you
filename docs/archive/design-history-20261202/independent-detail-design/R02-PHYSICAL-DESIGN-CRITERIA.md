# R02 독립 물리 설계 작성 및 검증 기준

- 기준일: 2026-12-01 / TASK-058 / R01 독립 설계 브랜치
- 상태: 사용자 요구 반영, 상세 물리 설계 및 DB 검증 대기.
- [정형 기준](r02-physical-design-criteria.json)

## 사용자 요구

물리 설계에는 테이블 역할·의미, 모든 필드의 타입·의미(내용)·필수값/값 범위·sample이 포함되어야 하며 데이터 변경 및 부하를 고려한다.

테이블 수를 목표로 삼지 않는다. 역할과 제약, 변경 특성 및 실제 부하를 함께 고려하여 필요성이 증명되는 구조만 유지한다. 기존 D12 단일 레슨 행 기준을 유지하고 다른 물리 구조는 비교 후보로만 둔다.

## 1. 테이블 사전

| 항목 | 정의 |
| --- | --- |
| table_name | physical identifier |
| role_and_meaning | table purpose and precise logical domain, reason to persist |
| row_granularity | one row represents exactly what, cardinality |
| relationships | PK/FK or verified logical references, cardinality, owner and integrity |
| lifecycle | create/read/update/delete and authority, retained vs active |
| separation_reason | why separate or merge; compare plausible alternative |
| data_volume | estimated row count/size, growth drivers, retention; assumptions distinguished from measurements |
| write_profile | writer, operation, changed fields/paths, frequency, transaction, overlap/locking |
| read_profile | query pattern, expected frequency, scope, filtering/pagination, indexes and justification |
| retention | purpose, expiry, proof, actual deletion/backup requirements; unresolved H04 marked |
| field_dictionary | all physical fields and structured payload nested paths |

## 2. 필드 사전

| 항목 | 정의 |
| --- | --- |
| name_or_path | column or JSON path; arrays and dynamic key maps defined by schema |
| type | PostgreSQL type or JSON type/logical format, units and encoding |
| meaning | exact semantic content, role and source of truth |
| requiredness | NOT NULL / nullable / conditional; distinguish column presence, JSON key presence, explicit null, confirmed absence, unknown, empty, and platform-specific requirement |
| allowed_values | enum/catalog, min/max inclusive/exclusive, length, units, cardinality, precision, format; no invented platform bounds; unknown/decision ref if unverified |
| default_or_generation | default, generated value, or none; producer and timing |
| sample | synthetic type-correct example or explicit absent example when applicable; coherent across tables; do not include secrets |
| constraints | PK/FK/UNIQUE/CHECK/index or transactional enforcement, owner, scope and referential behavior |
| change_contract | allowed writer, trigger, mutability and atomicity, state transition or append-only |
| basis_and_status | decision/common concept/research/contract and known/proposed/HOLD; no unverified value presented as confirmed |

JSONB 내부의 구조/필드/배열/키-값 맵도 타입 및 조건을 명시한다. 플랫폼 규칙의 필수값과 내부 저장값의 유효성은 독립이다. 예시값은 합성 데이터이며 실제 지원/허용 근거로 사용하지 않는다.

## 3. 변경 및 부하 고려

- Compare data change and data load together with semantic independence. No table-count target; choose simplest structure meeting invariants and expected workload.
- Record per-table and relevant high-change field/path: insert/update/delete/read frequencies or qualitative hypothesis, typical and upper test row/payload size, lifetime, growth, concurrency, update/read overlap, access path, transaction and lock scope, indexes, WAL/dead tuples/IO impact where applicable.
- Measure representative workload, not isolated throughput only: read/write p50/p95/p99, throughput, lock wait/conflict/rollback, rows/pages read, WAL bytes, table/index/TOAST sizes, growth/dead tuples, actual plans and CPU/IO where available. No invented production SLA or capacity; use labeled synthetic fixture/load assumptions, baseline and sensitivity.
- For approved single-row lesson design, JSONB path patch is logical scope only; PostgreSQL locks the entire row during update. Same row update contention, JSONB changed value rewrite/TOAST/WAL, and lost update prevention need real test. Compare one copies JSONB vs three separately stored JSONB columns within the same row as a conditional alternative only; approved copies-key structure remains baseline, no silent change.
- Read-heavy stable fields vs write-heavy drafts and effects vs append-heavy history must be considered separately. Avoid default all-column or whole-document indexing; justify each index by actual access path, write cost and retention. Binaries stay out of JSONB; do not store secret payloads.
- Use R02 current strengths for recent save token, global canonical external account/effect claims, binding guard, access cleanup, command states/receipt expiry, history append-only. Reuse/extend existing history or equivalent durable sink rather than duplicate history+operation_records. Physical grouping of request/access/attempt/effect remains conditional.
- Keep data/evidence correctness tests separate from capacity tests and from actual service evaluation. If test infrastructure is absent, state NOT_RUN; actual provider activity, P2, monitoring, operations activation and SV-W09 remain HOLD.

| ID | 검증 대상 | 부하 특성(가설) | 비교 | 측정 항목 |
| --- | --- | --- | --- | --- |
| PWL01 | lessons draft autosave + applied observation + latest commit | high-relative draft writes; occasional commit/readback; same row contention | approved copies JSONB vs same-row split JSONB attributes; separate relation only if material evidence | latency percentiles; lock wait; WAL/TOAST bytes; row/index growth; lost updates |
| PWL02 | lesson list/detail, material reuse and deletion | read list without all payloads; exact reverse lookup before retire | structured lookup/index vs JSONB exact path; relationship table only if safe/efficient enforcement fails | EXPLAIN ANALYZE BUFFERS; row count; read latency; reference scan and lock cost |
| PWL03 | work requests, access, attempts, effects and claims | bursty multi-target state transitions, independent access cleanup, prior-owner unknown effects | existing R02 separate relations vs proven subset of nested structure | claim/lookup latency; lock wait; transaction failures; write amplification; scope guard correctness |
| PWL04 | commands and history | high append count, duplicate delivery/denied request, service-wide incident, retention purge | existing history reuse/extend; partition or separate durable sink only when justified | events per request; write throughput; daily bytes and retained size under declared scenarios; retention/purge cost; scope/time query plans; evidence loss |
| PWL05 | account/external identity/link lifecycle and cleanup | low-relative ordinary writes, critical concurrent bind/unbind/reconnect/delete | structured relations vs JSONB references, actual constraint and migration tests | unique/FK violation handling; lock wait; reverse lookup cost; migration and rollback integrity |

특히 하나의 행 내부 JSONB 경로별 수정이 논리적 독립 갱신을 가능하게 하더라도 물리 잠금이 JSON 키별로 분리되는 것은 아니다. PostgreSQL 문서: [JSON types](https://www.postgresql.org/docs/17/datatype-json.html), [TOAST](https://www.postgresql.org/docs/18/storage-toast.html). 실제 버전/환경/워크로드 고정 후 검증. 수치 기준과 실측은 아직 없음.

## 4. 완료 검증 기준

- PHY01: all tables have complete table metadata and explicit granularity
- PHY02: all columns and structured JSON fields have typed dictionary, requiredness/range/sample, constraints and meaning; dynamic maps specify value schema
- PHY03: synthetic samples conform to field schema and relationships; invalid, missing, boundary and conditional fixtures
- PHY04: all PK/FK/UNIQUE/CHECK and transaction-only invariants defined; no assumed FK for JSONB references
- PHY05: each table has read/write/volume/retention and change-load rationale; compare alternatives where material
- PHY06: ERD/data dictionary/DDL and transactional contract mutually consistent; independent history and evidence retention
- PHY07: design validation, actual PostgreSQL concurrency/load, migration/compatibility and IF approval separately reported; no PASS by merely writing a test plan

## 5. 기존 R02 비교 후속

R02 14 field-dictionary candidate relations vs independent 7 + proposed record store. A lesson storage retained; use R02 field preparation, recent save_token, canonical global external claims, binding guard, access cleanup, commands, and history. request/access/attempt/effect grouping conditional. No actual performance comparison and no global table count adopted.

- 기존 R02 정형 설계: https://github.com/ik-e/chaja-you/blob/a7260203ae86c65073d49dfba2406bdd67499161/docs/artifacts/research/R02_DATA_DB_DETAIL_20261130.json
- 독립 운영 기록 보존: [R02-OPERATING-RECORD-PRESERVATION.md](R02-OPERATING-RECORD-PRESERVATION.md)

## 한계

- Physical design acceptance specification only; no finalized data dictionary, DDL, actual load test or R02 contract change in this update.
- No arbitrary storage size, traffic, retention or platform field limits approved. Actual target PostgreSQL version/environment to be pinned before tests.
- Existing D01~D12 approval preserved; actual schema choices, H4/H5 and team consensus not changed.
