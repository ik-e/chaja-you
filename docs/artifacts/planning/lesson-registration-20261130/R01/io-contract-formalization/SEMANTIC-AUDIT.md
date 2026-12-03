# 입출력 계약 V0.2 독립 의미 재검토

2026-12-03 · R01 / TASK-058 · **CHANGE_REQUIRED — 보완 후보 그대로 채택 불가**. 검토 대상 `c5c51bb51dd74b3b81451715699bd5768280c178` / RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`. [정형 감사 기록](semantic-audit-v02.json) · [재현 입력](semantic-audit-fixtures-v02.json) · [검사기](verify-semantic-audit.cjs).

기존 설계 원본과 대조한 결과 구조·타입의 정의가 실제 의미 보장 또는 합성 증명과 동일하지 않음을 확인했다. 후보에서 표현 가능한 위반/불충분 사례를 검사했다. 실제 제품의 결함 또는 새로운 RB-03 결함이 입증된 것은 아니다.

| ID | 중요도 | 영역 | 판정 |
| --- | --- | --- | --- |
| SEM-01 | HIGH | I2 / PreparedValues | CONFIRMED_CONSTRAINT_MISMATCH |
| SEM-02 | HIGH | I2 / preparation applicability | CONFIRMED_SEMANTIC_VALIDATION_GAP |
| SEM-03 | HIGH | I2Request / work-only edit | CONFIRMED_SCOPE_GUARD_GAP |
| SEM-04 | HIGH | I2→Review/STORE | CONFIRMED_DATAFLOW_LOSS_AND_OPEN_RESOLUTION |
| SEM-05 | CRITICAL | I4 / proof and authorization | CONFIRMED_EVIDENCE_GUARD_GAP |
| SEM-06 | CRITICAL | AcceptedGoal / I5 / result | CONFIRMED_CROSS_CONTRACT_CONTRADICTION |
| SEM-07 | CRITICAL | I5→S-SETTLE | CONFIRMED_COMPOSITION_GUARD_GAP |
| SEM-08 | MEDIUM | I4 discovery | CONFIRMED_COVERAGE_UNDERSPECIFICATION |
| SEM-09 | MEDIUM | S-READ / A16 | CONFIRMED_RESPONSIBILITY_MISMATCH |
| SEM-10 | HIGH | runtime revoke/cleanup and follow-up settlement | OPEN_TYPED_BOUNDARY |

대표 사례: I2 blocking issue와 ready=true가 동시에 허용되지만 기존 Store_preparation은 거부한다. 필요한 field_requirements가 저장 조합에서 소실된다. I5는 CONFIRMED READ와 UNKNOWN query를 동시에 출력할 수 있지만 기존 Store_goal_state는 거부한다. S-READ A16은 원래 AC04 registry 경계인데 STORE로 분류된다. 외부 근거 후보/권한/정확 scope 및 TX04A 상태 확정의 입력·출력 관계는 의미 검증이 필요하다.

```text
valid input + exact pre-state + verified rules/authority/proof
    -> allowed output + exact state delta + effect/evidence constraints
```

15개 반례의 shape 허용을 재현하고 8개 대조 검사, 5개 정적 대조 및 1개 projection loss를 확인했다. 반례의 shape 허용은 제품의 실제 실행·권한 허용을 뜻하지 않는다. 일부 서술형 제약은 이미 명시되었으나 기계 검증·합성 의무가 부족하다. 전체 표준 JSON Schema validator, 실제 DB/runtime/외부 서비스, 전수 349개 동작 의미 검증 및 직접 IF ACK 미실행. V0.2와 RB-03은 수정하지 않았다.

우선 I2·I5 출력 보장, I4·S-SETTLE 권한/근거 관계, 준비/검토 조합의 데이터 손실과 정확 read provider를 보완한다. 이후 실제 safety/cleanup/prior-effect 경계를 관련 owner와 확인한다. 새 테이블·API·강제 내부 모듈을 만들 필요성은 확인하지 못했다. 독립 구현의 기존 승인 범위를 바꾸지 않고 후보만 교정한다.
