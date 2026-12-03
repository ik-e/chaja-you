# 물리 접근 V0.2 — 분기별 변경 범위

2026-12-03 · R01 · TASK-058 · **분기 참조 및 선택 델타 검증 통과 / 실제 최소성 및 gateway 미확정**. 정본 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247` 우선. [분기 원장](physical-branch-access-v02.json) · [검증 결과](physical-branch-validation-v02.json) · [재현 검사기](verify-physical-branch-v02.cjs).

- 이전 27개 넓은 접근 후보를 81개 분기(조회/비활성 분기 포함)와 공통 9개 명령 단계로 구분. 40개 route, 21개 command kind, 7개 TX 연결. 2720개 경로 참조 검사, 137개 고유 경로; 오류 0. 48개 선택 전후 변경범위 시험(16 정상, 32 금지) 통과. 실제 PG 시험 아님.
- 비즈니스 delta와 명령 예약/확정/재생·history append 별도. 동적 경로는 독립 검증된 정확 대상에만 적용. 읽기 후보 및 선택 subtree는 SQL 최소 집합/허용 권한 아님. `compose_with`는 필요한 정확 범위 같은 트랜잭션에서 적용하는 후보이지 두 번째 커밋/자동 전체 합집합 아님.

| 검토 | 내용 | 조치 |
|---|---|---|
| BR01 | W03 STATUS and AUTH_REFRESH must not inherit broad access writes. STATUS no command, grant or persistence. REFRESH rotates transient grant without session expiry extension; receipt for fresh command only. | separate branches, no new schema |
| BR02 | A14 ACQUIRE versus CONFIRM_RIGHTS have different operands; no binary reupload or immutable byte metadata change on rights check. | separate existing command kinds |
| BR03 | Exclusive versus shared target binding are alternative authoritative paths, not cumulative writes. Unlink composes exact old binding APPLIED retirement, not other targets. | scoped branch plus conditional exact delta |
| BR04 | No-change/replay/unknown/rejection do not inherit normal business writes. Command reservation/finalization/delivery and history separate; no fake receipt of provider effect. | common nine receipt stages; retention expiry remains policy/gateway pending |
| BR05 | Zero acceptance, accepted READ, mutation acceptance, preaccept END and already accepted work are different states. No fake LATEST or empty accepted record. | branch-specific writes, owner checks complete poststate |
| BR06 | Exact consume and actual attempt qualification separate; unknown effect/claim preserved; safety fence does not prove disposal. Actual N12 TX03A/TX04A handoff and exact reserve claim delta still need owner proof. | separate phase/attempt/claim/evidence paths; no claim of concurrency |
| BR07 | Logical parent retirement changes lifecycle, not all child slots/links/refs; qualified exact child cleanup only. General material cleanup remains H04. | no blanket deletion or new fields |
| BR08 | works.created_at has direct W01 insertion and W06 stable sort evidence, also DDL works_owner_time_idx. materials.cleanup is conditional cleanup reservation/proof, null default for ACQUIRE and H04 future transitions; not an active general purge path. | retain as candidates; resolve conditional policy before minimum claim |
| BR09 | Whole JSON subtrees in some insert/selected-scope deltas, e.g. preparation/{goal}, accepted_inputs/{goal}, or history typed facts, still require exact full-shape/field minimization and actual SQL selection. Shared row lock cannot be reduced to JSON path lock. | no table split until measured; require PG exact lock mode/absence/alias proof |
| BR10 | A11 stale closed edit rejection mapped; exact fresh new draft creation on existing closed active lesson needs explicit route/guard and test (do not infer from stale edit). W02 no-change receipt detail and A06 other permitted setting keys also need owner review. | open candidate branch questions, no new policy |

## 남은 검증

실제 트랜잭션과 현재 권한/증거 resolver, JSON shape 및 exact field SQL/locking, 모든 행동의 정확한 분기 연결, 부하 측정, 팀 직접 합의. 이 단계는 구조 최소성을 증명하지 않으며, 새로운 DB 구조를 제안하지 않는다. 특히 stale closed edit vs fresh edit, W02 no-change, A06 설정 허용 키, reserve/attempt handoff의 세부를 확인해야 한다. 일반 파기 H04, 외부 허용 H06 그대로. main 및 제품 변경 없음.
