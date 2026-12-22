# 모듈 인터페이스

현행 기준: [구현 기준 원장](../api/IMPLEMENTATION-BASELINE.json). OpenAPI 17.5 및 FILE-01 우선. 이 문서는 조회용이며 구현·실행 검증 완료를 의미하지 않는다.

원본: [MODULE-INTERFACES-V04.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/MODULE-INTERFACES-V04.json) · [INTERNAL-CONTRACT-RESOLUTION-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/INTERNAL-CONTRACT-RESOLUTION-V01.md) · [FILE-01 통합](../api/FILE-01-INTEGRATION.json)

## 모듈 책임과 계약

내부 계약 ID는 공개 API ID가 아니다. 아래 입력·출력은 논리 계약이며 과거 Q 번호 및 wire 표기는 OpenAPI 17.5와 FILE-01에 맞춰 해석한다. 충돌 또는 미해결 매핑은 해당 구현을 보류한다.

### identity

권한: accounts; own session only

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| A1 | proof:GoogleProof | verified account/session outcome; HTTP 204 success with own session issued in Set-Cookie, no public account identifier | 증명 검증 및 계정 확인 후만 발급; UI/요청 제어 | invalid_proof: deny_session; persistence_unknown: verify_account_no_session |
| A2 | account_id:AccountId (verified own session), resource:Resource, action:허용 행위 | context:AuthorizedContext | Own session verified by authentication middleware; check current account and ownership via NF007/NF012/NF072 as applicable; deny absent, retired, unknown or owner mismatch; return server-only authorization context bound to resource/action, not a token; creation/list authorize parent account scope; login proof separate from own session | unauthenticated: deny; ownership_unknown: deny; forbidden: deny |
| A3 | context:AuthorizedContext | own account exists for this verified session; HTTP 204, no public account identifier | 본인 범위; UI | not_found: stop; storage_failure: report |
| A4 | session:OwnSession | OpenAPI Cleanup (revocation, cleanup); no duplicate revoked field | 이미 종료 구별; 요청 제어/UI; invalidate own request authentication only; browser resource return separate; no external logout | revocation_unknown: deny_further_use_verify; cleanup_failed: report_cleanup |
| A5 | context:AuthorizedContext (explicit authenticated DELETE /account request) | OpenAPI AccountRetirement (retirement, revocation, cleanup) | Explicit DELETE request after UI impact confirmation; no separate confirm wire field; 요청 제어/UI; restricted system authorization context for owned lesson retirement; revoke all own account sessions, not external sessions; atomic conflict guard pending; enumerate owned active lessons under account scope; restricted context per lesson permits L5 ALL only, no external delete; retirement blocked on conflict/unknown; atomic persistence remains pending; confirmed retirement requires actual committed internal retirement, not merely session revocation; cleanup and revocation outcomes remain independent; no external platform deletion; account and owned active lessons retired_at committed in one DB transaction; preserve snapshots and operations evidence; no new table; actual transaction implementation pending | conflict: stop_retirement; persistence_unknown: verify_no_repeat |

| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF007 lookupAccountFacts | verified Google subject for pre-auth account lookup OR verified internal account_id for authenticated lookup; mutually exclusive trusted identity sources | OwnershipFacts | trusted internal only; never accept caller-supplied identity as authority; absent and storage unknown distinct |

### lesson

권한: lessons

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| L1 | context:AuthorizedContext, OpenAPI LessonCreate | OpenAPI Lesson | draft/latest만, 최초 본 원자 생성; UI; validate material rights, format, ownership and protected references; change only selected snapshot links atomically; preserve other links and external originals | invalid_input: reject; persistence_unknown: report_unknown_and_offer_Q05; material_in_use: preserve_links_and_reject_save |
| L2 | context:AuthorizedContext, lesson_id?:LessonId | OpenAPI Lesson or LessonList according to request | ID 없으면 본인 활성 목록, 있으면 본인 활성 레슨 전체 저장본; 기존 관측은 선택 반환, 신규 외부 호출 없음; UI/D2/Q05 | not_found: stop; storage_failure: report |
| L3 | context:AuthorizedContext, lesson_id:LessonId, OpenAPI DraftSave | OpenAPI Lesson | draft 및 자료 참조 원자 정합; UI; validate material rights, format, ownership and protected references; change only selected snapshot links atomically; preserve other links and external originals; no edit-session basis check; atomic scoped mutation and business conflicts remain | invalid_input: reject; persistence_unknown: report_unknown_and_offer_Q05; material_in_use: preserve_links_and_reject_save |
| L4 | context:AuthorizedContext, lesson_id:LessonId, OpenAPI LatestSave | OpenAPI Lesson | 명시 latest 저장, 기존 자료와 정합; UI; latest scope only; preserve other snapshots and material links; validate material rights, format, ownership and protected references; change only selected snapshot links atomically; preserve other links and external originals; no edit-session basis check; atomic scoped mutation and business conflicts remain | invalid_input: reject; persistence_unknown: report_unknown_and_offer_Q05; material_in_use: preserve_links_and_reject_save |
| L5 | context:AuthorizedContext, lesson_id:LessonId, scope:SnapshotKind 또는 ALL | OpenAPI Mutation (outcome; retired is optional and reports known current lesson retirement state); actual deleted scope from request and confirmed mutation evidence | 명시 삭제; 다른 저장본 존재 시 지정 draft/latest 및 해당 자료 연결만 원자 제거; 마지막 본 삭제는 conflict로 거부; 명시적 ALL만 저장본 보존 및 retired_at 기록; UI; direct applied deletion held; ALL retires lesson without external deletion; account retirement caller may use restricted system authorization context only for owned lesson ALL, with account confirmation inherited; no independent external action; explicit authenticated DELETE after UI impact confirmation; no separate confirm field; account retirement inherits restricted authority; no edit-session basis check; atomic scoped mutation and business conflicts remain | conflict: stop; persistence_unknown: verify_no_repeat |
| L6 | context:AuthorizedContext, lesson_id:LessonId, basis:ChangeBasis, record_id:RecordId, target:Target, confirmed:VerifiedEffect\|CurrentObservation | OpenAPI Lesson | confirmed scope only; current observation sync independent of historical causality; exact target and record linkage; prior END immutable; DB V11 applied semantics; atomic storage | evidence_invalid: preserve_applied; basis_conflict: revalidate_confirmed_scope; persistence_unknown: verify_no_repeat |
| L7 | internal to L1/L3/L4: AuthorizedContext, selected draft/latest, proposed Materials, existing protected links | validated scoped material merge or rejection; no independent persistence | NF019–021; validate add/replace/remove during explicit save; preserve other snapshots and active work references; no standalone API or write | invalid_input: reject_save; material_in_use: preserve_links_and_reject_save |

| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF012 lookupLessonOwnership | trusted identity caller, verified account_id, lesson_id | OwnershipFacts | minimal facts only; no AuthorizedContext recursion |
| NF073 lastObservation | context, lesson_id, RecordFacts[] | CurrentObservation? | no new external read |

### reference

권한: platforms; P4 validated code save/restore authorized

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| P1 | query:ListQuery, context?:AuthorizedContext | platforms:PlatformView[] | 공개 범위만 무인가; UI | storage_failure: report |
| P2 | platform_id:PlatformId, purpose:Purpose, target?:Target | snapshot:ReferenceSnapshot | 목적별 대상 필요 시 필수; D2/D3/D1/P3 | reference_missing: block_use; storage_failure: block_use |
| P3 | context:AuthorizedContext, snapshot:ReferenceSnapshot, observation_scope:허용 관측 범위 | R03 run result (O6): run_id, platform_key, affected scope, outcome SUCCESS\|FAILED\|UNKNOWN, result_code, related reference version, evidence/errors; candidate and change evidence only when available; distinguish observed unchanged from failed/unknown observation | Daily 00:00 or scoped use-failure feedback from R04/R05; no overlapping run; candidate only, P4 validated code save; no scheduled user listing observation | observation_insufficient: hold_candidate; ai_failure: hold_candidate |
| P4 | context:AuthorizedContext, platform_id:PlatformId, candidate:Reference, evidence:Evidence[], basis:ChangeBasis | snapshot:ReferenceSnapshot | Validate structure, specification/semantic consistency and observation evidence before save; dry-run R04/R05 optional, not storage gate; serialize homepage group and recheck max version; insert max+1; readback digest and maximum version; restore by new version; use-time validation R04/R05 mandatory; no AI direct DB write or prior operator approval; unknown persistence verify before retry; failure alert; Reference monitoring daily 00:00 and event-triggered use failure feedback; no scheduled user listing observation; new save alone never closes incident; current maximum version normal path must demonstrate resolution of original failure scope; record closure evidence/version; alternative path success is reobservation signal only | validation_failed: reject_candidate; basis_conflict: revalidate_candidate; persistence_unknown: verify_before_retry; restore_failed: block_scope_notify |

| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF025 getSupport | platform_id, purpose, target? | SupportFacts | exact generation; support not permission |

### preparation

권한: no external writes; immutable approved scope

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| D2 | context:AuthorizedContext, content:Content, materials:Materials, snapshot:ReferenceSnapshot, support:SupportFacts, purpose:Purpose, target:Target, observations?:Evidence[]; lesson_id, account_id (from context), request correlation (pre-acceptance; R04 execution ID naming requires alignment), task_overrides?: map keyed by field_id; UPDATE resolved applied target; fixed rules blob and current max reference version | R04 v0.8 §12.3 independent result: run_status, readiness when present, resolved_target_url/target_candidates, full items[] (field identity, mode/executor, value/type/status, producer/source, constraint results, binding, requires, when_runtime_checks, applied_diff), full unresolved[] (target, reason_code, verified_facts, satisfaction_condition, selectable_options, owner, impact), internal pins, reference_signals[], use_failure_feedback[], error. Q10 returns the full user-review items/unresolved projection. The narrower PreparedInput remains server-side under preparation_ref for Q13; it is not a second client values payload. | CREATE/UPDATE conversion only; support and snapshot refer to the same exact version row; observations only when required for comparison; missing information or system gap distinct; R04 v0.8 sections 12.3–12.4; latest only, no external writes, overrides do not modify latest; material metadata needed where rule requires; DB V11 one applied per homepage_url group; multiple is integrity violation, not user choice; maximum stored Reference version active; purpose support and authorization independent; D1 detail/preview observation only for resolved target and documented read path, same account/reference, request-scoped before acceptance; absent optional observation never treated as confirmed; before normal conversion query overlapping open incident via O2 with platform_key/homepage_url, operation, and target scope; store incident_id/affected_scope/status as internal basis; OPEN or lookup/scope/status unknown => PREVIEW_ONLY/system_gap and safe unresolved reason; no approval; no approval unless COMPLETED and READY_FOR_APPROVAL; preserve all unresolved owners and impacts; route sanitized I8/I9 to R03. | input_required: return_preparation_state; target_required: return_preparation_state; integrity_violation: block_notify; stale: return_stale; system_gap: return_preparation_state; ai_failure: return_processing_failure |
| D3 | context:AuthorizedContext, prepared?:PreparedInput, target:Target, purpose:Purpose, confirm:boolean, reference_basis:ChangeBasis, impact:승인 영향 | approval:ApprovalScope | CREATE/UPDATE prepared 필수, DELETE 영향 필수; confirm=true; D4~6; bind exact prepared candidate and pinned basis, no silent replacement; see AI-RUNTIME-CONTRACTS-V01 handoffs; for CREATE/UPDATE require D2 COMPLETED and READY_FOR_APPROVAL, exact retained items and pins; no approval from preview or stale/failed result. | confirmation_required: request_confirmation; scope_mismatch: reject_approval; stale: revalidate_no_substitution |



### external_access

권한: availability only; no external secrets

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| D8 | context:AuthorizedContext, target:Target, purpose:Purpose, work?:WorkRef, execution?:ExecutionRef | AccessDecision | standalone/preparation checks need no accepted work; execution gate requires accepted context; no external secrets; exact target or platform scope for list/create | auth_required: return_access_state; access_denied: return_access_state; access_unknown: block_write |



### external_execution

권한: restricted browser access; no direct DB writes

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| D1 | context:AuthorizedContext, target:Target, execution?:ExecutionRef, snapshot:ReferenceSnapshot, access:AccessDecision, observation_scope:list\|detail\|preview\|result | target:Target, observations:Evidence[] | allowed scope only; detail/result exact target; preview only documented read path; access and snapshot match target; required for accepted execution, standalone read uses request-scoped resource; pre-acceptance caller D2 uses request-scoped context, no ExecutionRef required; preview unavailable returns no confirmed evidence | target_mismatch: return_unconfirmed_observation; access_denied: stop_read; observation_unknown: return_unknown |
| D4 | context:AuthorizedContext, work:WorkRef, approval:ApprovalScope, prepared:PreparedInput, execution:ExecutionRef, reference:ReferenceSnapshot, access:AccessDecision | attempt:AttemptEvidence | CREATE 및 수락 범위 일치; D7; match approved reference basis and current permitted target; revalidate before action; R05 v1.0 section 1: approved PlanItem fields field_id,binding,value,value_type,produced_by,sources plus pins; ABSENT preserves existing value; required UNBOUND/HOLD/CONSTRAINT_UNKNOWN blocks; explicit clearing not supported; before external transmission check overlapping open incident; normal path blocked on OPEN or lookup/scope unknown; separately validated specialist candidate only within existing exception gate and proven NOT_SENT; no rewrite after uncertain transmission; compare current maximum reference version and exact approved target/value/effect/scope/verification criteria; retain prior approval only when equivalence proven; otherwise reprepare/reapprove; sent or unknown remains readback only. | precondition_failed: preserve_attempt_evidence; execution_interrupted: classify_attempt; effect_unknown: read_only_verify |
| D5 | context:AuthorizedContext, work:WorkRef, approval:ApprovalScope, prepared:PreparedInput, target:Target, execution:ExecutionRef, reference:ReferenceSnapshot, access:AccessDecision | attempt:AttemptEvidence | UPDATE 및 정확 기존 대상; D7; match approved reference basis and current permitted target; revalidate before action; R05 v1.0 section 1: approved PlanItem fields field_id,binding,value,value_type,produced_by,sources plus pins; ABSENT preserves existing value; required UNBOUND/HOLD/CONSTRAINT_UNKNOWN blocks; explicit clearing not supported; before external transmission check overlapping open incident; normal path blocked on OPEN or lookup/scope unknown; separately validated specialist candidate only within existing exception gate and proven NOT_SENT; no rewrite after uncertain transmission; compare current maximum reference version and exact approved target/value/effect/scope/verification criteria; retain prior approval only when equivalence proven; otherwise reprepare/reapprove; sent or unknown remains readback only. | precondition_failed: preserve_attempt_evidence; execution_interrupted: classify_attempt; effect_unknown: read_only_verify |
| D6 | context:AuthorizedContext, work:WorkRef, approval:ApprovalScope, target:Target, execution:ExecutionRef, reference:ReferenceSnapshot, access:AccessDecision | attempt:AttemptEvidence | DELETE 및 정확 영향; D7; match approved reference basis and current permitted target; revalidate before action; before external transmission check overlapping open incident; normal path blocked on OPEN or lookup/scope unknown; separately validated specialist candidate only within existing exception gate and proven NOT_SENT; no rewrite after uncertain transmission | precondition_failed: preserve_attempt_evidence; execution_interrupted: classify_attempt; effect_unknown: read_only_verify |

| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF053 refresh | context, work:WorkRef, approval:ApprovalScope, target:Target, execution:ExecutionRef, reference:ReferenceSnapshot, access:AccessDecision | AttemptEvidence | 정확 기존 대상, 승인된 노출 갱신만; 신규 등록 금지; match approved reference basis and current permitted target; revalidate before action |
| NF047 identifyTarget | context, target candidate, Evidence[] | match:matched\|mismatch\|unknown, target?:Target, evidence:Evidence[] | exact identity required |

### verification

권한: facts and causal judgment; no external writes

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| D7 | context:AuthorizedContext, goal:Goal, target?:Target, approval?:ApprovalScope, attempt?:AttemptEvidence, attempt_state?:AttemptState, observations:Evidence[], observation_scope, execution?:ExecutionRef, identity_match?:matched\|mismatch\|unknown | current:CurrentObservation; effect?:VerifiedEffect; goal_outcome:confirmed\|failed\|not_reached\|unknown | READ uses current observation only; write causal judgment requires attempt and matching evidence; Q15 historical effect separate from current observation; no reentry into execution; absent historical evidence is not not_attempted; exact match required for confirmed target; standalone observation does not require accepted execution; R05 v1.0 goal-level output maps to existing ExecutionResult/VerificationResult; exact target, observation time, evidence and effect distinct; applied change candidate only for confirmed fields | evidence_missing: return_unknown; target_mismatch: preserve_applied; observation_unknown: preserve_historical_effect |



### work_control

권한: acceptance, lifecycle, error guidance; no direct domain DB writes



| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF049 checkConditions | context, goal, prepared?:PreparedInput, approval?:ApprovalScope, reference:ReferenceSnapshot, phase:accept\|start, support:SupportFacts, access?:AccessDecision; current conflict facts and capacity availability when relevant to acceptance/start (obtained from existing state/resource checks, not new public fields) | eligible\|blocked\|unknown, reasons | READ 승인 불필요; 변경 목적 승인 일치; 실행 직전 재검증; access required at execution gate when applicable; preliminary facts do not replace atomic conflict recheck in NF062/NF063 |
| NF054 cleanup | context, owned_resources:Resource[] | OpenAPI Cleanup | 자체 자원만; 외부 인증 변경 금지 |
| NF062 accept | context:AuthorizedContext, OpenAPI ExecutionRequest, validated conditions, existing RecordFacts and ConflictFacts | OpenAPI Acceptance \| AcceptanceDecision \| Error; internal accepted scope derived from durable acceptance record and validated request | atomic recheck of command and conflicts at acceptance; prior query not lock; durable acceptance before response; independent identical content allowed; EXECUTION-DISPATCH-CONTRACT-V01 accept governs durable acceptance and delivery; same command returns existing acceptance, changed command conflicts; authenticate and authorize access to existing acceptance before same-command lookup; existing acceptance lookup must precede new-command-only readiness, reference and capacity gates; changed payload conflicts; unknown lookup must not create new acceptance |
| NF063 start | context, work:WorkRef, goal_ref, accepted_goal, conditions, approval?:ApprovalScope, prepared?:PreparedInput, reference:ReferenceSnapshot, access:AccessDecision | execution:ExecutionRef \| blocked \| unknown | dispatch only matching accepted goal and purpose; execution gate revalidation; no duplicate execution; exclusive business execution authorization required; implementation mechanism not selected; revalidate before effect boundary |
| NF064 classifyAttempt | goal_ref, attempt?:AttemptEvidence, pre_attempt_facts:Evidence[] | AttemptState | 근거 부재로 미시도 단정 금지 |
| NF065 finishGoal | work:WorkRef, goal_ref, attempt_state:AttemptState, effect?:VerifiedEffect, observation?:CurrentObservation, goal_outcome, applied_update, cleanup:CleanupResult, issue?:Issue | OpenAPI ExecutionResult and persistence outcome (internal only) | 종료 불변; READ 효과/반영 해당 없음; 확인된 사실만; 기록 실패와 실제 효과 독립; single canonical VerifiedEffect; dispatch finish governs durable terminal state and same-DB mutation/evidence atomicity |
| NF066 getState | context, scope:Resource, work?:WorkRef | actual durable work facts for NF067/NF068 or ConflictFacts for retirement/acceptance; unknown when unavailable | 삭제 충돌 조회와 작업 조회 구별; 조회만으로 원자 배제 보장 금지; account/lesson retirement must share atomic conflict protection with acceptance and execution start; unknown conflict blocks retirement (logical candidate) |
| NF067 projectGoal | context, accepted goal, actual state, ended result? | actual goal lifecycle fact and existing ExecutionResult if ended; internal aggregation helper, no independent wire schema | 진행 중 최종 결과 합성 금지 |
| NF068 aggregate | accepted_scope, goal views | OpenAPI WorkResult | goal_ref 유일 및 수락 집합 일치; 부분 성공 보존; reuse API state and completed_results/result rules; no separate work view schema |
| NF069 classifyIssue | goal, phase, actual facts, attempt_state?, effect?:VerifiedEffect | Issue | 사용자 부족과 시스템 결함 분리; 읽기 실패와 쓰기 불명 분리 |
| NF070 guideFollowup | issue, goal view | allowed next action \| none | 자동 재시도·종료 재개 금지; 불명 효과 재쓰기 금지 |
| NF055 guideProcedure | context, target:Target, permitted procedure, issue, support:SupportFacts | user guidance | 안내만; NF056 보류 유지 |

### operations

권한: operations append only

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| O1 | authorized recording context (verified account or explicitly permitted pre-auth/system scope), event_type:REQUEST/RESPONSE/TASK/END, action:existing action registry entry, facts:actual safe contract data, record_refs:RecordId[] | record_id:RecordId | Existing DB reference constraints; actual API/module JSON stored directly, prohibited secrets excluded; record binding and atomicity pending; OPERATIONS-CONTRACT-REUSE-V01 governs; derive account_id from trusted context, version from source contract registry and created_at/id from persistence; never record GoogleProof credentials or session material; pre-auth Q01 and system ownership constraints require DB verification | invalid_record: reject; persistence_unknown: verify_record; record_failure: notify_without_recursion |
| O2 | context:AuthorizedContext, query:ListQuery, record_id?:RecordId | RecordFacts[] | 민감정보 제거; Q14/Q15; N1 restricted system authorization context permits only incident-linked record_id and minimized facts; no unrestricted account search; missing record does not prevent notification; restricted R03 A8 lookup by platform group and page/item/action scope, return overlapping open incident identifiers/scope/status; lookup failure or overlap unknown is not absence | forbidden: deny; storage_failure: report |

| 내부 기능 | 입력 | 출력 | 규칙 |
|---|---|---|---|
| NF072 lookupRecordOwnership | trusted identity caller, verified account_id, record_id | OwnershipFacts | no record content |
|  findExistingCommand | context, command_ref, exact goal scope | RecordFacts[], ConflictFacts | same account; atomic check at acceptance; compare same-account command_ref and canonical command content; return existing acceptance or conflict; atomic check belongs to NF062; helper of NF062 acceptance, not an independent canonical function; NF072 remains record lookup |

### incident

권한: safe notification

| ID | 입력 | 출력 | 조건 | 오류 대응 |
|---|---|---|---|---|
| N1 | context:AuthorizedContext, event_class:운영 사건 분류, occurred_at:Instant, impact:영향 범위, evidence:Evidence[], work?:WorkRef, record_id?:RecordId | delivery:CONFIRMED/FAILED/UNKNOWN | 시스템 권한, 기록 실패 시 ID 불필요; 재귀 금지; 운영 대응; optional O2 lookup only with incident-linked restricted context, safe facts only; lookup failure does not recurse or suppress safe alert | delivery_failed: return_failed_no_recursion; delivery_unknown: return_unknown_no_recursion |


