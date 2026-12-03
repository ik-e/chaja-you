# 물리 데이터 접근 검토 V0.1

정본 RB-03 기준. **1차 필드 목적 및 처리 경계 검토 / 최소성 증명 전**.

9개 테이블, 97개 필드, 40개 API를 대조하고 27개 기존 처리 경계의 읽기·쓰기 후보 및 조건부 접근·잠금 범위를 작성했다. 349개 행동은 기존 처리 경계 연결 후보로 추적한다. 관련 API 참조를 합쳐 필드 접근 권한으로 사용하지 않는다. 특히 각 목록은 조건부 분기별 정확 SQL 집합이 아닌 검토용 상한 후보이다.

| 항목 | 검토 결과 |
|---|---|
| M01 lessons.copies | Three slots have independent semantic write paths but one physical row. Serialize exact row patch; whole stale JSON overwrite invalid. Separate tables only if measured contention warrants. |
| M02 works.selection/preparation/accepted_inputs/current_state | Different mutability and lifecycle justify separation as logical payloads; frozen input not redundant with mutable prep. No duplicated accepted_at or effect plan. Exact JSON paths and retention proof pending. |
| M03 last_save_token vs command_records | Current DRAFT token cannot establish old command receipt; different information and lifecycle, retain pending exact idempotency proof. |
| M04 external_targets.lesson_id/binding_token vs lessons.shared_target_links | Exclusive versus shared binding authorities differ; no dual active authority for same relation. Normalize only if actual uniqueness/index/lock proof requires. |
| M05 access_contexts.scope/session_usage/cleanup_state | Permission, actual session existence/usability and disposal proof independent; no raw secret. Do not reduce to one status. |
| M06 history vs command_records vs current_state | Immutable occurrence/proof, immutable command receipt and current business projection have different authority; avoid copying entire responses or storing redundant timestamps. Audit individual typed fact payloads. |
| M07 timestamps, retention, cleanup | Review actual ordering/audit consumers and policy-dependent fields before claiming necessity. No generic 30-day expiry. Held purge does not authorize writes. |
| M08 SQL locking | Exact JSON subpath logical writes do not imply subrow PostgreSQL locks. Same row serializes; measure contention; no provider I/O in lock. Actual SQL and migration tests required. |

명시 read/write 후보에 직접 등장하지 않는 필드: materials.cleanup, works.created_at. 조건부 또는 미해결로 유지하며 삭제 근거로 해석하지 않는다.

실제 PG 테스트 없음. 새 테이블/필드, 정본/제품/main 변경 없음. 다음은 각 분기별 정확 필드/JSON 경로 및 잠금 검증과 최소성 판정이다.
