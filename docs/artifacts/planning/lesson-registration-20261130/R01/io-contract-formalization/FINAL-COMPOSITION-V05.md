# 전체 계약 합성 재검토 V0.5

2026-12-03 · R01 · TASK-058. **선택 reference 합성 검증 통과 / 조건부 후보 / 공통 계약 채택 전**. RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 이전 후보 `e00038a09e7c31d325ec9af164aef8bb7bb2c9e5`. [교차 관계](final-composition-v05.json) · [시험 입력](final-composition-fixtures-v05.json) · [검증](final-composition-validation-v05.json) · [재현 검사기](verify-final-composition-v05.cjs).

## 재실행 및 교차 검토

기존 V04 고정 원본 reference 72/72 사례, 이전 108/108 검사, 14/14 shape 사례, 3125 짧은 gate sequences 0 위반을 실제 재실행. 신규 35/35 사례 (10 정상/25 거부), 11/11 원본/교차 참조 검사 통과. 기존 V04 guard가 허용한 신규 음성 사례 22개. 별도 dispatch closure에는 이전 명시 guard가 없으므로 이전 오허용 수에 포함하지 않음. 첫 trial의 claim 계정 schema 명칭 오입력 수정 후 최종 테스트 전부 shape 통과.

| ID | 보완된 연결 | 핵심 조건 |
| --- | --- | --- |
| F01 | G02/G03 · PX04/PX06 · MB02 | Accepted/verification READ actual crossing requires independently resolved current STARTED READ dispatch (empty effects/no WRITE guard), exact fresh query occurrence and current access/route. Missing/RESERVED/ENDED/replay/fenced denied. Standalone discovery/preview retains own explicit command/qualification. Accepted READ UNKNOWN before possible egress; actual proof separate. |
| F02 | G04 · PX05/PX06 · MB04 | Before promotion of any evidence to qualified attached history, exact independently resolved occurrence scope/source/facts/correlation/time/proof and dispatch/query required even UNKNOWN. Unqualified raw candidate may be examined/quarantined, not attached as exact history. |
| F03 | G05/G08 · PX05/PX06 · MB04 | Changed accepted READ axes require exact original query/attempt independent evidence; RETURNED requires actual ATTEMPTED, NOT_REACHED positive nonreach. Preserve unchanged prior pair without new attempt. Original-specific followup must be qualified to original scope; actual cross-query resolver and late proof owner validation remain open. |
| F04 | G05/G08 · PX07 · MB01/MB05 | Active APPLIED patch requires independently resolved ACTIVE account/lesson, exact LINKED current binding incarnation, explicit scope and qualified exact path/key/anchor/order. Older/conflict/incomparable preserve, same-proof no write, exact retirement only. Retired lesson late proof historical only. Actual per-fact delta and order proof open. |
| F05 | G05/G08 · PX05/PX07 · MB03/MB04/MB06 | Claim release exact frozen claim index/qualified segments, independent canonical lock/no delayed effect. Append exact resolutions only and preserve effect evidence unless separately authorized effect change. RELEASED only all effective claims resolved; no timeout/expiry/incident/read-failure release or retry grant. |
| F06 | G05/G07/G08 · PX07 · MB03/MB04 | Goal ENDED requires independent end-of-execution/safe-confirmation and no further egress proof, preserve in-flight uncertainty/claims. Separate exact dispatch closure: RESERVED->ENDED only positively proven nonreach, STARTED->ENDED exact closure/no future crossing. Preserve identity/bundle/consume/time/anchor in selected candidate; actual TX03A/TX04A owner and typed closure anchor semantics open. ENDED no new dispatch. |

기존 선택 정상 통과는 해당 버전의 제한 범위 재현이며 V05 실제 권한/근거의 통과를 의미하지 않는다. F01-06은 기존 책임·DB 필드·route를 재사용하는 reference relation; 새 wire field/mandatory transaction 아님. V05에서 요구하는 context는 독립적인 신뢰 resolver의 출력이고 단순 bool 또는 사용자 요청이 권한이 아님. 실제 resolver와 정본 구현이 별도로 증명해야 함.

## 남은 채택 조건

- **FG01 (R02/R03/R05)** Actual trusted resolver, read reservation/start/close and N12 atomic handoff; occurrence dedupe, exact runtime egress/restart/fence/lease; no actual H06 activation.
- **FG02 (R02/R03)** Actual PG restricted DML, exact typed path/canonical cross-owner/alias/quota locks and absence, atomic receipt/history/APPLIED/claim, full poststate, conditional child/ref protection.
- **FG03 (R02/R03/R04/R05)** Full standard JSON Schema and broader positive/negative paths including official preview, management discovery, late followup, account restriction/goal safety; direct impacted IF ACK.
- **FG04 (R02/R03)** 5 timestamp consumer proofs, measured query/lock/JSONB/WAL load and index necessity; no physical minimum or change.
- **FG05 (R01)** Latest machine index and main/WORK-CONTEXT source reconcile; no main merge/shared adoption without scope and owner evidence.

기존 349 행동·97 필드 원장 보존. 실제 PostgreSQL/SQL 권한·lock·동시성·부하·HTTP/UI/runtime/provider 시험 및 표준 JSON Schema 전체 검증 미실행. 물리 최소성/실제 field-level 완전성/직접 IF ACK 미완료. H02/H04/H06/P2, 기존 RB-03, main, 팀원 구현 범위 불변. 현재 R01 추가 정책 판단 없이 진행 가능. 다음은 최신 통합 원장 및 main 원본 대조와 미결사항 정산.
