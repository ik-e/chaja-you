# 349개 행동의 입출력·상태 의미 추적 — 1차

2026-12-03 · R01 · TASK-058 · **FIRST_PASS_ACTION_LEVEL_SEMANTIC_MAPPING_FIELD_PROOF_PENDING**. 정본 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, V0.4 후보 `f7c2a0d71b00d6cf44900373c80f20d81de8e8e5`. [행동별 정형 원장](action-io-trace-v01.json) · [검증](action-io-trace-validation-v01.json).

## 무엇을 대조했는가

- 원래 W05 349개 행동과 RB-03 trace의 ID/SVO/스토리 귀속 일치. 48개 스토리, 기획 F01~F29 및 조건부 E01~E05 연결. 99 사용자/229 자체 시스템/21 외부 시스템 행동. 249 base design, 52 actual support unverified, 21 external context, 14 policy pending, 12 conditional inactive, 1 excluded.
- 원래 행동별 조건과 논리 read/change operand를 보존하고 52개 effective action overlay 및 62개 상태 전이 중 21개 scoped override를 원래 row와 대조했다. 모든 객체 참조와 상태 축 소유 주체 검사. 30개 의미 처리 유형은 검토 편의를 위한 묶음이며 새 모듈/테이블/의무 호출이 아니다.
- 상세 계약에서 312개 직접 행동 참조 확인; 37개 비직접 참조를 개별 판단하고 기존 정확 근거로 연결했다. 그 중 10개 기존 조회·보호·조건부 정리 재사용, 5개 외부 목표 조건부 선택, 22개 비활성/보류/제외. 89개 행동만 API 관련 참조가 있고, 실제 HTTP 요청 유형 35개. 관련 API는 자동 호출/쓰기 권한이 아니다. 나머지 260개를 새 API로 만들지 않는다.
- 기존 shape와 V0.4 관계 검사는 일부 처리 경계에 대한 후보. 전 행동의 타입/제약/후행 상태 의미 완전성 및 실제 호출·저장 증명은 별도. 이번에는 기획에서부터 정확 행동/조건/데이터/상태/기존 계약을 찾을 수 있는 정형 연결을 만들고 주요 의미 차이를 검토했다.

## 확인한 문제 및 조치

| ID | 종류 | 핵심 |
| --- | --- | --- |
| AS01 | TRACE_GAP_REPAIRED_IN_CANDIDATE | 10 ordinary/conditional actions had no literal action reference in detailed binding entries although relevant RB-03 semantics/routes exist. Manual exact references recorded, not a missing new API or component. Use existing projections/retirement/claim safety. Do not add endpoints. Exact post-loss account result path still HOLD. |
| AS02 | CONDITIONAL_SEMANTIC_TRACE_REPAIRED | Five specialized explicit user intentions were only indirectly represented. Separate profile creation, SET_PRIMARY, PUBLISH/ACTIVATE, external draft SAVE and WITHDRAW, never imply effect on local selection. Map to U08/U10/U11 and specialized existing action/effect plan; actual platform support H06 remains HOLD. |
| AS03 | BRANCH_HOLD_DISTINCTION | Source holds attach to some shared active safety paths. A single per-action active/disabled flag would either disable mandatory fencing/cleanup or activate deferred retry/withdrawal/re-auth/retention. Keep scope + hold_refs + exact branch guards. Active safety is not broader HOLD activation. J-023 continuation remains held; H-028 exact stop mandatory. |
| AS04 | LOGICAL_TO_STORAGE_MAPPING_OPEN | Logical changes O10/O24/O33/O22/O42 frequently denote local edit/intent/view, not committed data. GET request objects and local approval must not be interpreted as new rows, approval store, or lock/write sets. Action effect_domain and profiles distinguish local/request/external/guarded commit. Next derive exact conditional field-level read/write/lock sets from actual authority, not union of object carriers. |
| AS05 | REUSED_ACTION_EFFECT_OPEN_FOR_FIELD_PROOF | Two active save actions have empty direct logical changes because they intentionally delegate to B-021/B-023. Treating empty changes as pure or copying entire table write sets both incorrect. Explicit delegated_effect_refs retained; field-level proof follow selected DRAFT/LATEST contract with source condition. |
| AS06 | NORMALIZATION_ONLY | Repeated O10.value in source changes (3 rows). Not independent operations or repeated writes. Deduplicate read/change reference list only; original source and typed structured change semantics preserved; no canonical edits. |
| AS07 | LOGICAL_CONTRACT_COVERAGE_NOT_IMPLEMENTATION | V0.4 focuses on I2/I4/I5/fence/settle. Whole behavior set includes existing OWN, material, relation, receipt and retirement routes not independently proved by V0.4. Reuse RB-03 route/semantic/transaction authority rather than generate new modules. Next field-level ownership/authority/delta verification and targeted boundary checks before adoption. |
| AS08 | STATE_AND_EFFECT_COMPOSITION_OPEN | 62 transition rows and 21 exact one-based overrides traced, but a valid row is not a proof of real state reachability or exact atomic multi-object effect. Explicitly conditional child retirement and unknown follow-up need whole-state and lock proof. Next exact transaction delta/serialization and field subsets, including post-retirement existing results, no fake child state mutation, original result vs effect independence. |

## 사용 방법

원장의 각 행에서 source/guard의 pin+pointer로 원래 행동 및 scoped overlay를 읽는다. logical_read_refs/logical_change_refs는 논리 객체/값/축의 최소 의미 목록(물리 필드 아님), state_transitions는 원래/overlay row, transport는 명시/관련 경로, contract.refs는 정확 기존 binding, profile은 공통 입출력·효과 제약, semantic_note는 선택된 행동의 추가 주의사항. W05-Q01~07의 구조화된 operand value/when은 structured_change_ref의 원문이 우선한다. 객체별 carrier는 후보 mapping이며 table 전체 접근이 아니다.

**다음 단계:** 실제 변경 권한이 있는 기존 TX01A/B·TX02A/B·TX03A·TX04A·TX05A 및 stored-only read를 대상으로 행동별 정확 필드/JSON path read-write-lock·후행 상태 및 evidence 관계를 정의/검증. 서로 다른 행동의 의미가 같은 저장 계약을 재사용할 경우 중복 구조를 만들지 않는다. HOLD는 활성화하지 않는다. 주요 반례: 로컬 승인 저장 오인, GET 새 기록/외부 호출, 원본 저장 후 accepted input 변경, 소비 후 시도 확정, 부모 종료의 전체 child mutation, 불명 claim release. 실제 DB/runtime/외부 플랫폼/팀 합의 및 최종 채택은 미완료.
