# 독립 설계 통합 보완 v0.8 — RQ01~03 (2026-12-02)

기준 `02a01f60863f0651679d5deec1eeab72ed57fce9`. [활성 설계 인덱스](r01-independent-active-design-index-v08.json) · [공유 계약 및 부분 설계 연결](r01-integrated-function-contract-v01.json) · [교환 데이터 JSON Schema 후보](r01-integrated-function-schema-v01.json) · [참조 연결 뷰](r01-integrated-function-trace-v01.json) · [검증 결과](r01-integrated-function-results-v01.json).

기획·공통 정책이 우선. 설계 보완은 DB/API/UI/서비스 처리/아키텍처/외부 연동/운영 평가에서 같은 의미와 같은 교환 타입을 참조하는 단일 변경 집합으로 관리. 기존 파일 및 실제 H1~H9, FV/CV 및 HOLD 기록 보존. 독립 상세 후보의 부분 설계간 연결 보완; 제품·팀 채택/IF 합의 아님.

## 보완 내용
### FC01 / RQ01
Existing DRAFT and explicit LATEST hold user-selected typed values. A35 is ephemeral candidate suggestion only; no durable source, prep, lesson, new history required solely for suggestion. Existing H1 immutable raw source remains legacy-only boundary. Optional exact provenance on approved applicable fields retained through existing evidence and I2 input/accepted minimal basis; no mandatory raw prompt retention or fabricated legacy SourceView.

| 제공 | 교환 | 소비 | 조건/효과 |
|---|---|---|---|
| UI04/AC01 | A35 StructureRequest | AC02/AC03 → AC05 existing PREP responsibility | validate own uploaded material IDs, authorized content; no platform/profile/registration required; no external access |
| AC05 | StructureResponse | UI04 | typed common input field candidates + explicit origins/issue; echo exact input_token and digest; UI discards stale response |
| UI04 | A11 then A12 existing contracts | AC03/AC07 TX01B | only user-selected/corrected typed DRAFT; explicit latest commit with exact generation/CAS, no implicit save or APPLIED write |
| AC03 | I2 variant from exact LATEST + goal/profile | AC05 → TX02A → UI05 | derive platform-specific values and provenance from confirmed common values; do not rerun freeform extraction per platform; old PrepareInput SourceView remains exact separate variant; freeze exact prepared inputs at TX02B |

연결: US06, US08, US10, US12, US18, US17, US19, US20; D-003, N02, N03, D-002, D-004, D-007, B-020, B-023; TX01B, TX02A, TX02B, TXL01; IF-01, IF-02, IF-03, IF-04, IF-07, IF-08. 실제 검증/합의: A35 logical route candidate, external wire/transport/limits/model safety, legacy/latest coexistence and source rights actual validation IF open; RQ04 atomic field override remains later

### FC02 / RQ02
QuerySpec is the exact requested intent; target may be existing selected target or exact verified collection/locator (unknown-new-target effect may have no target_id). Accepted READ stored in existing selection/admission immutable basis; execution readback is a read linked to current accepted write effect; DISCOVERY uses support query, no accepted goal or write approval. Existing history QUERY record_id is query_ref; observation proof_ids link exact QUERY and independent qualification/binding proof; no new query table. Stored GET only projection.

| 제공 | 교환 | 소비 | 조건/효과 |
|---|---|---|---|
| UI05 | expanded H4/H5 query / A22 DISCOVERY | AC03/TX02A | validate purpose, exact paths/target/locator/collection, current owner/environment/permission; no fabricated prior effect or LATEST |
| AC03 | H7 expanded explicit READ intent | AC07 TX02B | STATUS/EFFECT only; per-goal acceptance exact frozen query; DISCOVERY never accepted; READ no mutation approval |
| AC03/AC08 | I4/RT-04 + EX06 exact QuerySpec | AC09 | actual support/allowance/permission required; current execution readback uses exact registered effect; no new external writes |
| AC08/AC06 | QueryReceipt + ObservationFact + scoped proof | AC03/AC07 TX04A | ST04 vs ST05 vs ST06 independent; separate effect/access; qualified evidence atomic APPLIED anchor; only exact prior effect reassessed, old goal ENDED |
| AC07/AC03 | H8/A25 or A32 stored projection | UI07/UIX04 | target-known A32, target-unknown previous registration H8/A25; no implicit network access, no fake target id |

연결: US24, US25, US26, US34, US38, US39, US42; F-002, I-001, I-002, I-003, I-004, I-005, I-006, I-007, I-018, I-021, J-017, J-018; TX02A, TX02B, TX03A, TX04A; IF-01, IF-02, IF-04, IF-05, IF-07, IF-08. 실제 검증/합의: Actual route/support, independent native proof, strict field/path authorization, alias mapping, PG/HTTP/UI IF and complete wire version not tested; old R03 A32 path/query unchanged

### FC03 / RQ03
No comparison/summary table. O31 derived from exact prep_token/current binding, applicable observed field and independent committed APPLIED anchor. Each confirmed fact's timestamp from qualified observation, not latest query/receipt. target identity/environment from external_targets + external_accounts, locator only exact qualified safely displayable fact. Per-lesson APPLIED logical and independent D09 currently unchanged; RQ05 alternatives not adopted. A17 counts accepted ended results only, items carry unaccepted phase without result.

| 제공 | 교환 | 소비 | 조건/효과 |
|---|---|---|---|
| AC07/AC05 | current confirmed values + planned scoped values/rules | AC03 | G-001/002 comparison, same meaning/unit/path verified; unknown baseline explicitly unknown; no fake zero/absence |
| AC03 | negotiated H4/H5/H8 review comparison | UI05 | only applicable update fields and exact shared impact; one existing approval interaction; no extra screen/mandatory user confirmation |
| UI05 | H7 exact current reviewed scope | AC03/TX02B | material changes to apply_values/rules/binding/affected scope invalidate relevant approval; no blanket invalidation; fixed input unaffected by later LATEST edits |
| AC07 | A17 GoalSummary/A18 AppliedProjection/A32 ObservationProjection | UI03/UI06/UI07/UIX04 | per-fact confirmed time + anchor; latest status request outcome separate; historical effect/access separate; no real-time claim or extra external read |

연결: US28, US29, US32, US33, US38, US39, US40, US41, US42, US43; G-001, G-002, G-003, G-012, I-021, I-024, J-004, J-017; TX02A, TX02B, TX04A; IF-01, IF-02, IF-03, IF-04, IF-05, IF-07, IF-08. 실제 검증/합의: Full expanded review/response routing and exact existing schema coexistence/IF, actual history join/retention/load, qualified native semantic comparison. No table/count finalization. RQ05 shared physical fact choice and RQ06 prep/frozen consolidation remain pending.

## 적용 및 최소성
- A35는 기존 PREP로 서버 계산을 요청하는 비저장 후보 하나. 플랫폼 선택/인증/새 레슨 생성이나 원본 보존 강제 없음. 기존 A11/A12 저장 재사용; 신규 필수 API 수 미결. 실제 43개 기존 경로 및 9개 고정 H 계약 유지. 
- QuerySpec 단일 참조: STATUS/EFFECT/DISCOVERY, prior_effect canonical triple/legacy pair, 정확 paths; ST04와 ST05/06 독립. A22 discovery와 H7 accepted READ 및 실행 후 readback 구별. H8/A25/A32 저장 GET은 외부 조회 0.
- 비교/반영/집계는 기존 데이터와 history로 파생. 확인 시간·근거 per fact; 최근 조회 실패와 이전 확인값 독립. 신규 table/화면/service/상태 축 없음.
- D09 레슨별 독립 마지막 확인값의 의미 보존. RQ05 공유 물리 정본 후보는 별도 검증/필요시 판단 전 미반영. RQ04/05/06/07/08 남음.

## 검증 결과
| 범위 | 결과 | 의미 |
|---|---:|---|
| trace | 229/229 | 정본 ID/스키마 참조 및 기존 범위 |
| FC01 | 13/13 | 정형 교환 모양·선택 합성 흐름/부정 사례 |
| FC02 | 32/32 | 정형 교환 모양·선택 합성 흐름/부정 사례 |
| FC03 | 13/13 | 정형 교환 모양·선택 합성 흐름/부정 사례 |
총 287/287. 명시 스키마 53 정의, common 21, input 46, observation 34 catalog shape 참조; 의미·권리·조건·provider native 검증은 별도. [검사 코드](r01-integrated-function-check.cjs). Full Draft 2020-12 validator, PostgreSQL, HTTP/브라우저, 실제 provider 허용·독립 증거 및 서비스 가치 NOT_RUN. 34+8 actual HOLD, direct IF 미확인. 과거 검증 수치와 합산하여 제품 합격 선언 금지.

## 다음
RQ04~06 논리 데이터 구조 간소화 시 FC01~03 제공/소비 타입과 상태/기록에 영향 검증을 선행. 특히 RQ05는 승인된 D09와 충돌하는 변경을 임의 채택하지 않는다. 다음으로 RQ07 최소성 및 RQ08 실제 검증 조건. 공통 정책 변경 없음; main/팀원 브랜치/기존 제품 불변.
