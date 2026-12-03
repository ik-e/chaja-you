# 계약 합성 제약 V0.4 — 보완 후보

2026-12-03 · R01 · TASK-058 · **선택 검증 통과 / 채택 전**. 정본 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 감사 기준 `6e32480722ba8454bf523e8d8951eedb677b36e5`. 기존 V0.3 shape 그대로 사용. [합성 계약](composition-contract-v04.json) · [검증 결과](composition-validation-v04.json) · [검사기](verify-composition-v04.cjs).

## 변경

합성 제약은 기존 책임과 데이터에서 현재 상태, 정확한 요청/응답, 근거 및 실제 상태 전이를 확인하는 관계다. 새 물리 구조를 추가하지 않는다. 신뢰 context는 기존 책임자가 독립적으로 해석한 사실이며 사용자 입력/새 DTO가 아니다. 실제 구현에서 증명되지 않은 사실은 참으로 가정하지 않는다.

| 영역 | 보완 |
| --- | --- |
| G01 I1 → I2 → I2-REVIEW / S-ADMIT | Exact owner, work/goal/selection generation, rule key, lesson and profile; unaccepted PREPARING only. Older source basis permitted only on exact verified equivalence with same original basis/token. No fake LATEST; typed rejected result has no promotion. |
| G02 S-ADMIT/I3 → I4 | Accepted READ exact frozen query; verification read exact mutation effect or qualified STATUS scope; standalone discovery exact platform/environment/account/access generation where protected; public needs no fictitious session; WORK_GOAL current scope/selection; official preview exact token/rule and qualified zero mutation. Current scope never inferred from transport. |
| G03 S-FENCE → I4 actual boundary | Only newly CONSUMED authorized exclusive gate, EXECUTING, current access, same dispatch and effect bundle, strict before expiry. Runtime owns atomically serialized gate-use vs fence; reject replay or lost gate; cannot infer attempt from consume. |
| G04 I4 request → I4 response → AC06 qualification | Always check correlation even UNKNOWN/ERROR; proof required for known outcomes; separate raw candidate vs qualified authoritative evidence. Foreign scope is not attached as uncertainty. |
| G05 I5 → S-SETTLE / canonical Store_goal_state | At least one required effect for mutation; known attempt/returned not downgraded. All effects terminal when goal ends; exact scoped delta and canonical shape validated; unmodified effects/dispatches preserved in this scoped subrelation; no new attempt anchor or claim release without exact resolution. |
| G06 New explicit READ → original I5 | Same owner/env, distinct goal, original ENDED; UNKNOWN READ prior query ref distinct, or exact unresolved mutation prior effect. Exact original target/account/path/binding/query proof resolved by owner, not self-qualification. |
| G07 I3-RUNTIME safety → AC06/AC07 | Match envelope plus each access evidence generation/scope; no VERIFIED revival via safety response; A30 exact authorized command; disposal only independently proven, pending otherwise. |
| G08 I5 → S-SETTLE TX04A | Recheck authoritative current scope/selection generation, accepted/prior, authorization and qualified proposal; validate complete candidate poststate before eligible commit. |

## 검증

- 감사 반례 22/22 차단, 정상 13/13 유지; 추가 22/22 관계, 후행 상태 8/8, 실행권 순차 모델 7/7. 5개 사건을 길이 5로 구성한 3,125개 순서에서 지정 불변조건 위반 0.
- 과거 제한 검사 108/108 별도 재실행; 과거 합성 shape 14/14 (CE02/04/13 V0.3 강화로 의도적 거부, CE14는 shape 표현 가능하나 C07 관계 거부). 과거 검증 수치를 새 계약 완전성으로 해석하지 않는다.
- P10은 판정 후보 수준. 실제 저장은 모든 효과의 후행 상태를 확인한다. S01은 이미 소비되어 불명인 실제 시도 anchor가 있다고 가정한 합성 자료에서 기존 canonical 상태와 exact delta를 검사. 선택 효과를 일괄 UNKNOWN으로 변환하는 정책 아님. APPLIED 및 history, claim alias, 전체 dispatch/DB transition은 별도 검증.
- 실물 시스템 권한/근거/시간·lease·동시성, 전체 표준 스키마, PG/HTTP/UI/runtime, 플랫폼 허용, 349개 행동 의미 및 DB 최소성, IF 직접 합의 미검증. 신규 합성 계층은 검토 후보이며 실제 실행 권한을 부여하지 않는다.

## 후속

다음 단계는 동일 반례를 반복 생성하기보다 기획·행동→논리 경계→데이터 읽기·쓰기·상태·근거·트랜잭션의 추적을 실제 의미로 검증하고, 그 과정에서 발견된 미연결 관계를 보완한다. 실제 실행/저장 검증 및 owner 확인 별도. 정본과 팀원 구현은 변경 없음.
