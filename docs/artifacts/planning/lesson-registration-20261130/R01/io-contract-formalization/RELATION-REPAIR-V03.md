# 입출력·상태·효과 관계 보완 V0.3 — 검토 후보

2026-12-03 · R01 · TASK-058 · **제한된 후보 검증 PASS / 공통 계약 채택 전**. 기준 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 이전 후보 감사 `e395583c8038041450ab8c6331ab7fe89bad5096`. 기존 설계 정본 및 제품 범위 불변.

## 정의

각 논리 경계 b를 (X, S, Eobs, C) → 허용 관계 (Y, S', Eobs', W)로 정의한다. X/Y=입출력, S=권위 있는 내부 상태, Eobs=실제로 관측 가능한 외부 상태, C=독립적으로 확인한 규칙·권한·시점·근거, W=효과·지식·근거. 미확인은 외부 상태의 부재나 실행 실패가 아니다. 순수 처리 S'=S, 외부 효과 없음. DB와 외부 서비스 사이의 원자성을 가정하지 않는다. 입력/출력 형식 + 이전 상태 + 제약 + 관계 + 이후 상태/효과 + 불명 경로를 함께 만족해야 한다.

- [13개 관계 정형 원장](relation-contract-v03.json) — 기존 책임·전제·보장 및 상태·신뢰 출처·효과·오류를 결합. L2 함수 분할 및 알고리즘은 구현자 자율.
- [후보 shape V0.3](internal-io-v03.schema.json) — 기존 exchange 참조, 새 API나 테이블 없음. shape만으로 안전성 증명 불가.
- [검증 기록](relation-validation-v03.json) · [재실행 검사기](verify-relations-v03.cjs). 이전 감사와 반례는 그대로 보존.

## 감사 대응

| ID | 경계 | 변경 |
| --- | --- | --- |
| SEM-01 | I2 | PreparedValues inherits canonical information/eligibility gates |
| SEM-02 | I2 | Exact requirement evaluation, resolved typed path/value and provenance/rights; no ready on unverified |
| SEM-03 | I2 | Edit preaccept phase, exact goal/selection/token and authority recheck |
| SEM-04 | I2-REVIEW | Transient field requirements and resolved answers; lossless exact projection |
| SEM-05 | I4 | Protected read access and evidence candidate minimum; trusted exact correlation before promotion |
| SEM-06 | I5 | Discriminate READ/mutation, exact frozen plan/state keys and terminal predicates |
| SEM-07 | S-SETTLE | Same authority/scope, current prior and exact lock guard |
| SEM-08 | I4 | Coverage explicit and independent qualified QUERY; otherwise UNKNOWN |
| SEM-09 | I1 / S-READ | Registry A16 removed from STORE, existing AC02/04 projection |
| SEM-10 | I3-RUNTIME / I5 | Separate safety trigger envelope, exact qualified followup and multiple bindings; current resolver and cleanup not proven |

## 검증 및 제한

- 관계 사례 45/45, 기존 감사 15개 모두 선택한 의미 검사에서 차단. shape 15/15 기대값, 기존 대조 8/8, 기존 형식 회귀 35/35(의도적 변경 F07/F12/F14/F23), 정적 경로 5/5.
- 정상 검토 projection fixture를 실제 준비 입력에서 생성해 일치 여부 확인. 두 다른 requirements가 같은 저장 projection을 갖더라도 검토 입력에 transient requirements를 전달한다. 실제 rule의 exact derivation은 owner 검증 대상.
- A03/A06/A13/A15는 JSON shape로 여전히 표현 가능. 교차 관계/신뢰 context에서 거부 또는 미승격; raw evidence와 권위 있는 기록을 혼동하지 않는다. 테스트 context는 합성 가정으로 실제 권한·외부 진실을 증명하지 않는다.
- 기존 349개 동작 의미 전수, 실제 권한/근거/동시성/DB/HTTP/UI/외부 provider, 완전한 표준 schema 검사, IF 직접 합의 미실행. 신규 safety/followup은 논리 handoff 후보로 실제 resolver 및 전이 검증 필요. H04/H06/P2 불변. 새 공통 기준 승인 아님.

## 다음

상태·효과 조합의 독립 검토(실제 canonical predicate와의 비교), 신규 shape의 정상/오류 사례 확대, 기획·행동 전수 의미 대조, per-action read/write/lock 최소성 검증 및 최신 main 작업별 정보체계와 충돌 없는 통합. 승인 전에는 기존 RB-03 우선.
