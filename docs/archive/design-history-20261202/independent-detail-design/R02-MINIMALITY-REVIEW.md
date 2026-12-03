# R02 테이블 최소성 재검증

상태: 9개 후보 우선 검토, 물리 채택 전.

| 관계 | 판단 | 근거 |
|---|---|---|
| accounts | retain | independent identity/owner |
| lessons | retain | D12 A, three current copies |
| materials | retain_candidate | independent immutable blob rights/retirement |
| external_accounts | retain_candidate | canonical cross-owner identity and connection |
| external_targets | retain_candidate | exact verified identity, exclusive binding guard and parent |
| work_requests + work_items | merge_candidate | one request row, keyed goal map, exact frozen accepted set |
| attempts | merge_candidate | current dispatch fence in works; past attempt facts in history |
| effects | merge_candidate | current exact claim and verdict in works; global canonical guard and exact indexed reverse lookup required |
| access_contexts | retain_candidate | independent generations and pending cleanup across works; equivalent durable runtime metadata could replace |
| command_records | retain_candidate | independent internal receipt and key expiry fence; history occurrences distinct |
| history | retain | independent evidence and operating record lifetime |

## 결과

분리/통합 각각 18/18, 결함 대안 6/6 탐지. 동일 전이 규칙을 이상적 직렬 트랜잭션에서 실행한 표현 비교이며 제품/DB 검증 아님.

- Separate immutable accepted_inputs JSONB from frequently changed current_state JSONB within same row; candidate only. No full accepted body in current state.
- Current state contains keyed goal/dispatch/effect/claim fences; past events in history. Scope lookup must include previous owners, parent/NEW aliases and quotas. No log-only execution fence.
- All patches locked against current row; external canonical locks precede owner and work locks. No lock across IO. Independent access metadata persists until verified cleanup.

## 남은 검증

- Actual PostgreSQL unavailable in current environment; no measured latency, WAL, lock, query plan or storage cost.
- Compare 9 aggregate with separate hot/cold JSONB, 10 with effects split, 12 baseline; same synthetic traffic and correctness invariants. No chosen table count based on serialization proxy.
- 8 relation option only if existing durable runtime proves access generation, scope, cleanup and restart recovery; no current evidence.
- Full data dictionary/JSON schemas/DDL and cross-owner locking, scope/retention, migration and IF agreement pending. Actual provider and operations HOLD.
