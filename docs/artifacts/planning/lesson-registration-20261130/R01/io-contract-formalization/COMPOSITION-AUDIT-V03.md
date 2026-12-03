# V0.3 독립 계약 합성 감사

2026-12-03 · R01 · TASK-058 · **CHANGE_REQUIRED_BEFORE_ADOPTION**

검토 대상 `f2816e1efab5c449abd1ea99c7382c035d2a340d` / 정본 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`. [정형 감사](composition-audit-v03.json) · [재현 입력](composition-audit-fixtures-v03.json) · [검사기](verify-composition-audit-v03.cjs). 기존 후보를 수정하지 않고 검증 결과를 보존했다.

## 결과

- 기존 V0.3 108개 제한 검사 다시 실행, 실패 0. 신규 35개 사례 모두 기존 제한 형식 검사 통과; 정상 13/13, 반례 22/22가 기존 선택 관계 검사에서 허용됨. 독립 검토 조건은 정상 13개 허용, 반례 22개 거부. 새 전체 계약의 안전성 증명 아님.
- 22개는 8개 그룹으로 분류. 그 중 3개는 기존 서술에 있는 live egress gate를 검사 함수가 다루지 않는 **검증 범위 차이**, 2개는 모순된 synthetic trust context를 입력한 **resolver/방어적 합성 의무**. 나머지는 선택 관계/후행 상태 검사 누락. 실제 제품 결함이나 권한 허용이 확인된 것이 아니다.

| 그룹 | 우선 | 사례 | 문제 | 보완 기준 |
| --- | --- | --- | --- | --- |
| G01 | HIGH | C01, C02, C03, C04 | I2 source and rule composition | Exact current AC03 snapshot and AC04 rule; bind basis to source; retained basis requires original preparation + qualified current semantic equivalence; accepted input frozen. |
| G02 | CRITICAL | C05, C06, C07, C08, C09 | I4 accepted/verification/discovery request correlation | Discriminated accepted READ vs verification READ, exact frozen/authorized query, same owner/environment/current context, exact effect/standalone scope, qualified route and state. |
| G03 | CRITICAL | C10, C11, C12 | S-FENCE → I4 live egress | Explicit live authorization relation consuming fresh exclusive gate once; current time/access/gen/lease/permit/digest, exact request and fence; response loss/replay never send; actual runtime owner test required. |
| G04 | CRITICAL | C13, C14, C15, C16 | I4 request → response correlation on all outcomes | Always validate variant, request scope/dispatch/query/receipt including unknown/error; missing effect proof can retain UNKNOWN but cannot attach to foreign request. |
| G05 | HIGH | C17, C18, C19 | I5 accepted plan and exact post-state composition | Preserve known attempt/occurrence; at least one required effect; compute/check exact effective post-state including all effect dispositions before terminal commit, not blanket release. Explicitly qualify changes and preserve partial results. |
| G06 | HIGH | C20 | I5 original vs new followup scope | Verify original and new same owner/env, exact original query/effect/target/account/binding/path, new distinct query, only original eligible unresolved judgment, no replay/reopen. |
| G07 | HIGH | C21 | I3 safety response → access/cleanup proof | Per-occurrence exact access/generation/env/owner/scope and independent qualified proof; fence immediately, cleanup pending until disposal verified; quarantine unrelated raw evidence. |
| G08 | HIGH | C22 | I5 → S-SETTLE current frozen snapshot | Compare authoritative selection and generation, accepted input, prior state, completion/rule, exact evidence and current scope under lock; return precise unchanged/commit/reject/unknown relation. |

## 상태 합성 핵심 반례

C19: 필수 효과 CONFIRMED, 선택 효과 UNDETERMINED인 이전 상태에서 goal CONFIRMED 종료 후보는 기존 검사에서 통과한다. 하지만 해당 상태를 그대로 ENDED로 투영한 PS01은 기존 Store_goal_state를 통과하지 못한다. PS02처럼 선택 효과 UNKNOWN + UNRESOLVED claim을 명시하고 별도 근거를 유지한 모의 상태는 통과한다. 실제 판정은 정확한 독립 증거 및 원자 트랜잭션을 요구한다. 단순히 선택 효과를 일괄 UNKNOWN으로 바꾸는 정책을 추가하지 않는다.

## 후속 작업

- 독립 검토 기준을 실제 합성 계약의 입력/이전 상태/신뢰 context/출력/후속 상태에 연결. G02/G03/G04 및 G05 우선. 기존 canonical 참조·권한 우선; 불필요한 필드·테이블·API 추가 금지.
- exact current selection/source/rule, live one-shot, unknown correlation, terminal effect poststate, followup/cleanup scope, TX04A lock을 명시. 가능한 정상 경로를 유지하고 불명은 불명으로 보존.
- 이전 합성·의미·형식 회귀와 실제 표준 validator, 신규 정상/오류, PG/HTTP/UI/runtime/owner 직접 합의 별도. 349개 동작의 실제 의미와 field-level read/write/lock 최소성 전수검증은 아직 시작하지 않음.

이번 검사기는 기존 V0.3 순수 JS 함수와 제한된 형식 해석기를 호출하며, 독립 oracle은 신규 사례의 선택된 조건만 확인한다. Node CLI·실제 제품·실제 외부 플랫폼은 실행하지 않았다. main과 RB-03, 제품 코드, 정책/작업 상태는 변경하지 않았다.
