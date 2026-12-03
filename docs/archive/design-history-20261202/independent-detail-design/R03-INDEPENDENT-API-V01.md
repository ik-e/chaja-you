# R01 독립 API 설계 v0.1 (2026-12-01)
상태: 독립 논리 인터페이스/요청·응답 계약 후보, 기존 wire 및 제품 미변경. 기준 a5b9a55a4a6a4398a7beab979c347db8f77847b8; [최소화 v0.6](R01-INDEPENDENT-SIMPLIFICATION-V06.md) · [서비스 처리](R03-INDEPENDENT-SERVICE-PROCESS-DETAIL.md) · [외부 연동](R05-INDEPENDENT-EXTERNAL-INTEGRATION.md) · [데이터 계약](R02-DATA-CONTRACT-V05.md).

## 1. 도출 기준 및 선택
48 사용자 스토리와 349 행동 원장(포함 보류/제외)을 연결하되 화면 선택·로컬 편집·인증 외부 직접 행동·시스템 내부 처리·외부 관측은 개별 HTTP API로 만들지 않는다. 외부 플랫폼별 별도 API 대신 기존 I1~I5/H1~H9와 목표별 공통 처리. 모든 실제 외부 업무 HOLD. 기존 9 route 보존(legacy SourceView 포함), R03의 15개 상세 API는 비교 대상이지 채택 사실 아님. 전체 후보 43 method/path(9 기존 + 34 독립 추가 후보), 그 중 R03의 13개 동일 경로 대조, 2개 편의 adapter 대안. 신규 모든 후보를 MVP 필수 구현으로 해석 금지; 실제 사용 필요/소비자/중복 조율 후 축소. 같은 목표를 처리하는 별도 business path 금지.
- 원자 동작별/플랫폼별 route 도입: 중복·권한 분산 → 미선택.
- 임의 generic command route: 요청 범위/권한/오류 및 상태 의미 불명 → 미선택.
- 자원별 의도 및 기존 goal lifecycle 경계 재사용: 선택. 인증·계정/연결/자료/레슨/관측·결과/관리 종료의 필요한 요청만 구분. 별도 서버/테이블을 의미하지 않음.

## 2. 기존 HTTP 계약 (보전)
| ID | Method/path | 요청 → 응답 | 동작 및 제약 |
|---|---|---|---|
| H1 | POST `/v1/sources` | SourceInput → SourceView | owner 인증; 기존 source/asset owner 일치; raw_text 또는 권리 확인된 유효 asset; application/json if no new files; multipart/form-data: manifest JSON SourceInput + exact new_assets.part_name parts; reject duplicate/missing/extra; bytes media verify; rights false or unsafe asset reject 422, keep existing immutable sources |
| H2 | GET `/v1/sources` | ListQuery → SourceList | owner 인증; ListQuery cursor/limit; default limit 20; opaque owner-bound cursor, order created_at DESC then source_id DESC; invalid cursor 400 |
| H3 | GET `/v1/sources/{id}` | - → SourceView | owner 인증; id owner; id path opaque source_id; no body |
| H4 | POST `/v1/registrations` | RegistrationInput → RegistrationView | owner owns source; selector only; server resolves supported registry; unsupported/blocked persist normal view, no external navigation; supported prepares; model unavailable => persisted ready=false issue; no raw credentials |
| H5 | PATCH `/v1/registrations/{id}` | PreparationEdit → RegistrationView | owner; job_state=null; revision current; auth human/verifying must close first; at least one source_id/selector/answers/corrections. Source/selector changed -> no simultaneous old answers/corrections; clear incompatible facts/answers and binding, regenerate. Same source_id may explicitly reprepare after transient model failure. Current issue_id->field; corrections reference valid profile field JSON Pointer; normalize server ResolvedAnswer; no direct values/status patch; duplicate/conflicting paths rejected. Shared fact correction needs new Source. Material change invalidates review/binding. Recalculate ready; source/profile unchanged retain compatible answers. |
| H6 | POST `/v1/registrations/{id}/authentication` | AuthCommand → AuthResponse | owner; job_state=null; supported+ready for open; expected_revision current; generation required for finish/close/refresh; open from none/closed; return human grant. finish only human current generation: fence human then verify account, target, connection; verified even target existing/ambiguous but no review. close prestart only, fence and invalidate binding/review; refresh human only current generation; rotate grant, prior grant invalid; timeout closes/fences, no verified binding. Do not expose internal ref or credentials. Viewer disconnect not close command. |
| H7 | POST `/v1/registrations/{id}/start` | StartInput → RegistrationView | owner; id owned; exact current revision/review digest, ready, verified/new, supported, scope/permission/connection current; lookup owner+start request_key before stale/phase checks (after authentication/owner check); same key+same canonical payload -> persisted same registration (200); same key different payload -> 409; different key on accepted registration -> 409; new registration same unresolved/confirmed effect/ambiguous target blocked. Accept snapshot + key + active state atomically before dispatch; no additional user approval/cancel/resume |
| H8 | GET `/v1/registrations/{id}` | - → RegistrationView | owner; id owned; GET persisted view only; no external mutation/readback; terminal result mandatory; progress advisory; poll without keeping viewer alive |
| H9 | GET `/v1/registrations` | ListQuery → RegistrationList | owner 인증; ListQuery cursor/limit; default 20; opaque owner-bound cursor ordered creation then registration_id; no external access |

## 3. 추가 후보 HTTP 계약
모든 대상/요청은 명시 owner/목적/범위 검증. 기존 Error/Problem 적용, 실제 새 enum 채택 아님. `input` 필드는 정형 원장의 타입/필수 조건/범위·sample/의미 참조. 응답 view의 정확 구조 중 기존 R03 타입을 이용하거나 정형 원장 대표 필드 정의를 사용한다. 신규 view 전체 스키마/OpenAPI/HTTP 구현은 아직 미완료.
| ID | Method/path | 목적 | 입력(필수/조건부 상세는 원장) | 응답 | 주요 처리 조건 |
|---|---|---|---|---|---|
| A01 | POST `/v1/accounts` | 자체 계정 생성 | account_input, verification_proof | AccountView; 201 | public signup only; verified identity, uniqueness, rate limit; credential provider actual schema HOLD |
| A02 | POST `/v1/sessions` | 자체 로그인 | login_identifier, proof | OwnSessionView (secure transport; no raw secret in body/log); 200 | actual credential provider; session isolated from external authentication; rate limit |
| A03 | POST `/v1/account-recovery` | 자체 접근 복구 | stage, login_identifier, challenge_ref, proof | RecoveryView (stage and nonsecret challenge ref only); 200/202 | anti-enumeration; separate one-time challenge; completion does not silently authenticate; provider details HOLD |
| A04 | DELETE `/v1/sessions/current` | 현재 자체 세션 로그아웃 | - | 204 no body; 204 | exact own session, invalidate access; not external target delete or other sessions |
| A05 | GET `/v1/account` | 자체 계정·이용 설정 조회 | - | AccountView; 200 | owner only; whitelisted profile/preferences, no credentials |
| A06 | PATCH `/v1/account` | 자체 계정·이용 설정 변경 | patch, expected_change | AccountView; 200 | owner; explicit allowed fields; no account identity/credential overwrite; preview not approval |
| A07 | GET `/v1/lessons` | 자신의 레슨 목록 | page | LessonList; 200 | owner, no external access; draft-only discoverable by draft list |
| A08 | GET `/v1/lesson-drafts` | 저장된 편집본 목록 | page | LessonDraftList; 200 | owner, edit id/generation/title derived; no old history |
| A09 | GET `/v1/lessons/{lesson_id}` | 최신본 조회 | lesson_id | Lesson; 200 | owner; no LATEST => explicit absent/legacy not found response; no fabricated content |
| A10 | GET `/v1/lessons/{lesson_id}/draft` | 편집본 및 편집 기준 조회 | lesson_id | Draft; 200 | owner; when no open draft, basis and edit_id=null distinguished from stored DRAFT; draft-only legal |
| A11 | PUT `/v1/lessons/{lesson_id}/draft` | 자동·명시 임시저장 | lesson_id, base_revision, draft_generation, content, save_token, edit_id | Draft; 200 | owner + exact generation/base/current edit; same gen+1 normalized same content replay no extra write (only valid same incarnation); protect newer local edits; no silent LATEST commit |
| A12 | POST `/v1/lessons/{lesson_id}/revisions` | 명시 최신본 확정 저장 | lesson_id, request_key, base_revision, draft_generation, edit_id | Receipt or Pending / Problem; 201/200/202 | owner; command replay before stale; validate rights/required; same normalized content -> existing 422 no_change; atomic LATEST and receipt; DRAFT disposal only exact explicit/agreed rule, not new automatic deletion |
| A13 | DELETE `/v1/lessons/{lesson_id}/draft` | 정확 편집본 폐기 | lesson_id, draft_generation, edit_id | 204 no body; 204 | owner; exact DRAFT only; same request after verified disposal may return 204 if no newer edit; if new edit stale 409; no automatic LATEST/APPLIED/lesson delete; no DELETE body |
| A14 | POST `/v1/materials` | 레슨에서 사용할 자료 등록 | manifest, binary_parts | MaterialRef[]; 201 | owner; verify bytes/type/rights; immutable reference; no full SourceView or extra lesson version; removing reference does not imply asset purge |
| A15 | GET `/v1/commands/{kind}/{request_key}` | 내부 명령 결과 확인 | kind, request_key | Receipt / Pending / Resolution / ExpiredReceipt; 200/202 | 404 not proof of no commit; reserved 202; expiry independent of cleanup; 410 no lesson_id; no external query or reexecution |
| A16 | GET `/v1/platforms` | 플랫폼별 지원 업무 및 제약 조회 | platform | PlatformCapabilityView[]; 200 | pinned rule registry; capability/support/allowance/permission separate; all actual goals HOLD; guide may be included if verified |
| A17 | GET `/v1/lessons/{lesson_id}/registration-summary` | 레슨별 업무 묶음 조회 | lesson_id, page | GoalSummary + goal items; 200 | owner; accepted terminal only verdict counts; exact failed distinct; stored read only |
| A18 | GET `/v1/lessons/{lesson_id}/registered` | 반영본 조회 | lesson_id, include_evidence | AppliedCopy; 200 | owner; currently linked target only; v0.6 current fact + derive evidence/time; no field versions/new source duplicates |
| A19 | GET `/v1/external-accounts` | 자체 계정의 외부 연결 목록 | page | ExternalAccountList; 200 | internal stored verified identity/link state only, no new login |
| A20 | POST `/v1/external-accounts` | 검증된 외부 계정 연결 | request_key, identity_scope, approved | ExternalAccountView or Pending; 200/201/202 | owner, exact verified identity and current permission to link; session != relation; duplicate account binding protection; actual external prerequisites HOLD |
| A21 | POST `/v1/external-accounts/{account_id}/disconnection` | 외부 계정 연결 해제 | account_id, request_key, impact_ref, approved | Receipt / Pending + access cleanup state; 200/202 | owner; recheck affected links/works; no external object delete; immediate actual rights loss handled independently; H04 |
| A22 | POST `/v1/registrations/{id}/target-discovery` | 업무 준비 중 정확 대상 식별 지원 | id, expected_revision, query, request_key | DiscoveryView (candidate IDs + verification status/proof, never inferred identity); 200/202 | explicit support read only; exact permitted account/generation or allowed public route; no external writes, no accepted goal result; actual route HOLD |
| A23 | POST `/v1/lessons/{lesson_id}/targets` | 정확 외부 등록물과 레슨 연결 | lesson_id, target_id, request_key, identity_scope, approved | LinkView or Pending; 200/201/202 | owner + verified target/account + shared scope; exclusive vs shared exact binding; not external change, not APPLIED update; reattach new binding incarnation |
| A24 | POST `/v1/lessons/{lesson_id}/targets/{target_id}/disconnection` | 레슨과 외부 대상 연결 해제 | lesson_id, target_id, binding_token, request_key, impact_ref, approved | Receipt / Pending; 200/202 | owner; affected active work and protection; remove current APPLIED only for exact binding; preserve history; no external deletion |
| A25 | GET `/v1/registrations/{id}/history` | 정확 업무 기록과 증거 조회 | id, page | HistoryPage; 200 | authorized projection only; no raw response, secrets or full old lesson; not external read |
| A26 | GET `/v1/lessons/{lesson_id}/deletion-impact` | 레슨 관리 종료 영향 조회 | lesson_id | Impact; 200 | owner; internal read; external objects remain unless independently deleted; exact current affected refs/blockers |
| A27 | POST `/v1/lessons/{lesson_id}/retirement` | 레슨 관리 종료 | lesson_id, request_key, base_revision, impact_ref, approved | Receipt / Pending; 200/202 | owner; recheck exact impact, collision restrictions and existing work safety; only logical delete after required cleanup; no cascade/external delete; H04 |
| A28 | GET `/v1/account/deletion-impact` | 자체 계정 삭제 영향 조회 | - | Impact; 200 | owner and recent verified own authentication as needed; exact owned objects/access/history scope |
| A29 | POST `/v1/account/retirement` | 자체 계정 삭제 요청 | request_key, impact_ref, approved | Receipt / Pending (no reactivation for receipt); 200/202 | owner + verified own identity; revalidate impact; disable access on accepted deletion; cleanup separate; after loss of access no unowned lookup; safe recovery/receipt projection H04 |
| A30 | POST `/v1/access-contexts/{access_id}/revocations` | 정확 외부 접근 철회 | access_id, session_generation, request_key | AccessView / Pending; 200/202 | owner; immediately block further affected access/permits; actual disposal separate; not general cancellation or rollback; H6 prestart close unchanged; external server revoke actual allowed route HOLD |
| A31 | GET `/v1/targets/{target_id}/deletion-impact` | 외부 대상 삭제 영향 조회 | target_id | Impact; 200 | owner; internal stored scope only; if fresh external fact needed separate permitted support query A22; no mutation; shared scope |
| A32 | GET `/v1/targets/{target_id}/observations/latest` | 저장된 최신 관측 조회 | target_id, purpose, effect_id | ObservationView; 200 | owner; stored records only; query outcome, applicability/presence/qualified confirmation distinct; not implicit external query |
| A33 | GET `/v1/external-accounts/{account_id}/disconnection-impact` | 외부 계정 연결 해제 영향 확인 | account_id | Impact; 200 | owner; read stored exact affected scope; no external login |
| A34 | GET `/v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact` | 레슨과 외부 대상 연결 해제 영향 확인 | lesson_id, target_id | Impact; 200 | owner; exact binding and related active work; no external change |

## 4. 기존 계약에 영향을 주는 정확 차이
### E01. 목표 선택 및 준비 (H4, H5)
existing default RegistrationInput/PreparationEdit unchanged; candidate versioned goal context only for expanded goals: goal_template, operation, exact target/new slot or query, lesson_id/lesson_revision where information required, selection/impact scope. One registration per accepted goal, batch grouped in existing works + derived A17; client selection local, server only actual prepare. Read/delete without irrelevant LATEST or I2 fields; H5 changes only unaccepted goal; exclude/hold/prepare close not delete external.

- 미결: existing H4/H5 adopted pair and actual field names/version negotiation IF; no source_id silently replaced.

### E02. 인증 및 대상·권한 (H6)
keep default open/refresh/finish/close and no job_state for old wire; new operation-aware context only if needed: read/delete or discovery may not need full information.ready. Auth never approval, direct external auth only. Existing grant memory-only, owner, generation, expiry, single-use, same-origin; finish fences human; view disconnect not close. Explicit account check / permission separate, no grant in other responses.

- 미결: new auth-only/managed existing routes actual support and IF HOLD.

### E03. 정확 승인·수락 (H7)
existing start request unchanged for default new registration; expanded goal variant exact goal and target scope, required approval digest for external mutation; pure READ explicit request without fake change approval; no blanket ready/new check across new variants; exact current semantic basis, required scope/rights/allowance checked. Accept each target once, command key replay before stale. Direct route can be accepted only when explicitly allocated and allowed; guide alone not result. No postaccept modify/cancel/resume.

- 미결: H7 extension and actual external allowance/permission/identity/readback HOLD.

### E04. 결과/진행/관측 (H8, H9, A17, A32, A25)
existing job state/H8 progress unchanged. canonical candidate goal state ST01/ST03, result=UNDETERMINED when ongoing, null if unaccepted, 4 terminal results. Legacy job stopped not sufficient to infer FAILED; query/observed fact/effect/access distinct; late evidence updates verdict without reopening. Snapshot effect kind must distinguish DELETE/WITHDRAW/ACTIVATE/SET_PRIMARY/READ and not flatten absent/not attempted; fields with no values omitted or null per version.

- 미결: FAILED and legacy snapshot enums cannot losslessly encode all states; explicit new negotiated response contract only after IF.

### E05. 반영본 (A18)
target_id and exact current facts (v0.6) plus optional derived evidence view; no single registration/version/time for mixed confirmed values, no duplicate field version metadata. Keep old RegisteredCopy response only when lossless; prefer new response version on same logical read rather than extra API path; no inferred fake latest version. Verified ABSENT distinct from missing key.

- 미결: wire consumer agreement; v0.6 actual migration/anchor lookup/load HOLD.

### E06. 저장·명령 (A11, A12, A13, A15)
edit_id server issued; monotonic generation protects recreated context; add edit_id to save/commit request only if necessary after integration. R03 save_token wire string max64 vs UUID storage candidate: preserve opaque string, lossless conversion only if exact, storage final review. 409 actual conflict fields+has_open_draft; 422 no_change; 410 expired no lesson_id; reserved never expired while commit unknown; no automatic draft disposal or local persistence activation.

- 미결: draft exact disposal contract, opaque ID/token type and local recovery activation; actual HTTP/DB tests.

### E07. 외부 삭제·명시 조회 (H4, H5, H7, H8, A31, A32)
new expanded goal uses same H4/H5/H7/H8 acceptance and exact READ request; A31 impact, A32 stored observation. R03 candidate POST /targets/{target_id}/deletions and /observations are alternate convenience adapters if interface requires; delegate to same goal acceptance/receipt, not parallel business path. Preserve prior effect read and unknown new target lookup scope. Actual externally authenticated reads/writes remain HOLD.

- 미결: do not remove any existing implemented endpoint; team candidate routes comparison and direct ACK pending.

### E08. 연결·권한 수명 (A19, A20, A21, A22, A23, A24, A30, A33, A34)
separate durable relation intent and temporary access, exact target discovery support vs accepted query, exact disconnection impact/commit; independent revoke and disposal. A22 may require prestart context even when no registration field ready; use I3 validated session and exact allowed scope. Existing H6 not poststart cancel.

- 미결: H02 H04 actual auth, scope, provider, account deletion/revoke pending.

중요: 단일 revision 등록본이 아니라 v0.6 현재 확인 정보와 필요한 history 기반 근거를 응답으로 투영. FAILED/NOT_REACHED 독립. H4/H5 lesson_revision 준비 기준과 registration revision 별개; 실제 적용값 영향 검증을 기존 wire에 일방 적용하지 않는다. 승인과 수락 동작이 반드시 별도 HTTP인 것은 아님(H7 기존 atomic approval). 일괄 UI는 독립 goal을 구성하고 각 수락 결과를 집계; 공통 atomic all-or-nothing API 추가 없음. 기존/미수락 후보 제외는 H5 선택 변경 또는 local, 수락 후 수정/취소/재실행 금지. 외부 직접 제출은 시스템 실행 및 인증 뷰어와 독립; 독립 확인 없으면 성공 아님.

## 5. 조회·저장·권한 및 오류
- AR01: owner-scoped identity; foreign resource not found; public auth routes anti-enumeration; no auth secret in record/view/URL; no client-set state
- AR02: stored GET never external I/O or effects; explicit POST for actual new read; no monitoring; H8 progress fields preserved
- AR03: DRAFT and LATEST separate; exact edit/generation, replay only current incarnation; explicit latest save; preserve APPLIED & accepted values; no direct DRAFT external basis
- AR04: command replay same key/digest precedes stale, mismatch conflict, pending 202; 410 expired minimized no lesson_id; no_commit_proven only qualified proof; no expired unresolved reservation
- AR05: goal selection not acceptance; immutable accepted exact input; read no mutation approval; H4/H5 exact actual effect impact; current rule/auth/target checks; all actual external operations HOLD
- AR06: H6 grant only open/refresh; generation/owner/single use/expiry; exact permission independent; no SNS reuse/reauth activation; block/revoke != disposal
- AR07: effect/goal/query/observation independent; exact proof and source/env; no retry/cancel/resume; terminal result mandatory, late read only changes verdict; FAILED != NOT_REACHED
- AR08: v0.6 target-level APPLIED current facts; history proves exact scope, no duplicated metadata; mixed provenance explicit incompatibility with old wire
- AR09: deletion impact and explicit request, re-evaluate exact scope, protect active/uncertain refs, access loss immediate, actual cleanup required; no cascaded external delete
- AR10: prepare only needed data and exact typed I2 values/facts/provenance/issues; no persisted arbitrary preview/old lesson versions; derived list/summary/history view bounded; no duplicate canonical storage
- 저장 GET(H8/H9/A17/A18/A25/A32 등)은 외부 접근 없이 기존 상태/증거를 읽는다. 실제 새 조회는 명시 요청 + 허용 경로/수락, 준비 중 discovery A22와 종료 불명 확인을 구별. 34 goal 및 조건부 SX 후보 실제 route는 외부 HOLD.
- 외부 계정/대상 연결 해제와 외부 대상 삭제 별개. 연결 해제 영향은 A33/A34, 실제 처리 A21/A24. 내부 관리 종료 A26/A27, 자체 계정 A28/A29. 접근 철회 A30은 H6 prestart close 또는 업무 취소와 같지 않다. 검증 근거/기간/실제 지원 HOLD.
- 조회 권한/보안: owner 및 정확 대상, cursor scope, 최소 필드. 인증/복구 provider, rate-limit/TTL, 비밀 transport 구체 사항은 아키텍처에서 검증. 외부 grant URL/log 금지. 명령/복구/삭제 원본 secrets 저장 금지.
- HTTP 의미는 기존 contract 유지. 400 형식, 401 자체 인증, 403 허용 범위 거부, 404 타인/없는 자원(외부 부재나 미커밋 입증 아님), 409 정확 충돌, 410 영수증 만료, 422 내용 검증/no_change, 503 runtime 오류. 성공 200/201/202/204 차이는 처리 의미에 맞춤. 실제 HTTP 응답 schema/오류 이름 협의 필요.

## 6. 사용자 스토리 및 설계 추적
| ID | 사용자 스토리 | 관련 API |
|---|---|---|
| US01 | 자체 계정 가입 | A01 |
| US02 | 자체 로그인과 접근 | A02 |
| US03 | 계정 정보 확인 및 변경 | A05, A06 |
| US04 | 접근 복구 | A03, A02 |
| US05 | 로그아웃 | A04 |
| US06 | 레슨 신규 작성 | A11, A12, A14 |
| US07 | 레슨과 저장본 조회 | A07, A09, A10, A18 |
| US08 | 공통 및 플랫폼별 정보 편집 | A09, A10, A11 |
| US09 | 자료 관리 | A14, A11, A12 |
| US10 | 편집본 임시저장 | A11, A10, A15 |
| US11 | 저장된 편집본 복귀 | A08, A10, A09 |
| US12 | 최신본 확정 저장 | A12, A15 |
| US13 | 편집본 삭제 | A13, A10 |
| US14 | 저장 충돌 및 결과 불명 해결 | A10, A09, A11, A12, A15 |
| US15 | 플랫폼 지원 업무 확인 | A16, H8 |
| US16 | 개별·일괄 업무 선택 | A16, H4, H5, H9 |
| US17 | 플랫폼별 정보 준비 | H4, H5, A12 |
| US18 | 자유형식 정보 구조화·정정 | H1, H4, H5, A11 |
| US19 | 부족 정보와 제약 보완 | H5, H8 |
| US20 | 보완 정보 재사용 | H5, A11, A12, A15 |
| US21 | 정보 준비 다시 요청 | H5, H8 |
| US22 | 외부 플랫폼 인증 및 권한 확인 | H6, H4, H5 |
| US23 | 외부 계정 연결 및 조회 | A19, A20, H6 |
| US24 | 기존 외부 등록물 탐색·식별 | A22, H6, H5 |
| US25 | 외부 등록물 관리 연결 | A23, A22 |
| US26 | 외부 정보 가져오기 | A22, H4, H8, A11, A12 |
| US27 | 미리보기 이용 설정 | A05, A06, H8 |
| US28 | 적용 예정 정보와 영향 확인 | H8 |
| US29 | 정보·실행 범위 승인 | H5, H8, H7 |
| US30 | 개별·일괄 업무 실행 요청 및 수락 확인 | H7, H8, A15, A17 |
| US31 | 신규 외부 레슨 등록 대행 | H4, H5, H6, H7, H8 |
| US32 | 외부 레슨 정보 수정·노출 갱신 | H4, H5, H6, H7, H8 |
| US33 | 외부 레슨 삭제 대행 | A31, H4, H5, H6, H7, H8 |
| US34 | 외부 등록물 정보 조회 | H4, H5, H6, H7, H8, A32 |
| US35 | 등록 관련 추가 외부 업무 | H4, H5, H6, H7, H8 |
| US36 | 필수 사용자 직접 수행 | H7, H8 |
| US37 | 업무 진행 확인 | H8, H9, A17 |
| US38 | 업무 결과 및 확인 근거 | H8, A17, A25, A32 |
| US39 | 통합 관리 및 반영 정보 확인 | A17, A18, A32 |
| US40 | 업무 운영 기록 확인 | A25, H8, A18 |
| US41 | 업무 오류 및 중복 위험 확인 | H8, A17, A25, A16 |
| US42 | 종료 결과 미확인 해소 | H4, H5, H6, H7, H8, A25, A32 |
| US43 | 후속 업무 요청 | H4, H5, H7, H8, A17 |
| US44 | 대행 불가 직접 절차 안내 | A16, H8 |
| US45 | 레슨 삭제 | A26, A27, A15 |
| US46 | 외부 연결 해제·재연결 | A19, A20, A33, A21, A23, A34, A24 |
| US47 | 자체 계정 삭제 | A28, A29, A33, A21, A34, A24 |
| US48 | 외부 접근 철회 및 세션 폐기 | A30, H6 |
정형 원장 349 행동별 mode/route_refs/처리 책임/flow/HOLD 연결. 내부 action 및 외부 fact를 endpoint로 만들지 않으며 실제 UI 이벤트의 local/HTTP 구분을 명시. B-104는 조건부 같은 기기 복구로 server endpoint 없음, B-105는 제외. 모든 48 스토리가 논리 route에 연결되나 각 actor sequence/조건의 완전한 실행 가능성 검증은 아님.

## 7. 기존 R03 API 비교
| method/path | R03 operation | 독립 대응 | 판정 |
|---|---|---|---|
| POST `/v1/lessons/{lesson_id}/revisions` | commitLesson | A12 | REUSE_WITH_NARROW_CONTRACT_REVIEW |
| PUT `/v1/lessons/{lesson_id}/draft` | saveDraft | A11 | REUSE_WITH_NARROW_CONTRACT_REVIEW |
| GET `/v1/lessons/{lesson_id}/draft` | readDraft | A10 | REUSE_R03_CANDIDATE |
| GET `/v1/lessons/{lesson_id}` | readLesson | A09 | REUSE_R03_CANDIDATE |
| GET `/v1/commands/{kind}/{request_key}` | readCommand | A15 | REUSE_R03_CANDIDATE |
| GET `/v1/lessons/{lesson_id}/deletion-impact` | assessRetirement | A26 | REUSE_R03_CANDIDATE |
| POST `/v1/lessons/{lesson_id}/retirement` | retireLesson | A27 | REUSE_R03_CANDIDATE |
| GET `/v1/targets/{target_id}/deletion-impact` | assessExternalDeletion | A31 | REUSE_R03_CANDIDATE |
| POST `/v1/targets/{target_id}/deletions` | acceptExternalDeletion | H4/H7 | ALTERNATE_ADAPTER_CANDIDATE |
| POST `/v1/targets/{target_id}/observations` | requestObservation | H4/H7 | ALTERNATE_ADAPTER_CANDIDATE |
| GET `/v1/targets/{target_id}/observations/latest` | readObservation | A32 | REUSE_R03_CANDIDATE |
| GET `/v1/lessons/{lesson_id}/registration-summary` | readRegistrationSummary | A17 | REUSE_WITH_LOSSLESS_RESPONSE_REVIEW |
| GET `/v1/lessons` | listLessons | A07 | REUSE_R03_CANDIDATE |
| GET `/v1/lesson-drafts` | listLessonDrafts | A08 | REUSE_R03_CANDIDATE |
| GET `/v1/lessons/{lesson_id}/registered` | readRegisteredCopy | A18 | REUSE_WITH_LOSSLESS_RESPONSE_REVIEW |
비교 pin 1320738c8188bf25bbeb98041234998a46eb290c; 기존 R03 제안의 삭제/관측 POST는 동일 H7 acceptance에 연결하는 편의 API 대안, 제거/채택 결정 아님. 기존 팀 API의 13 동일 경로에서도 실제 schema 완전 동일하지 않을 수 있다. 기존 I1~I5 및 EX01~08, TX/DC refs 유지. 실제 제품 코드/최신 팀 리뷰/ACK 별도.

## 8. 검증 및 제한
- 정형 구조 검사 6/6, 선택 구조/모의 규칙 검사 46/46. route uniqueness, 48 story/349 action refs, 기존 9 및 R03 15 대조, 5 ports/8 EX, edit/receipt, read vs write, actual HOLD, result counts, mixed APPLIED legacy projection, progress, grant, deletion, late verdict. 기존 시험 수와 합산 금지.
- 실제 V8 모델 실행, Node 재현 코드 제공. 실제 HTTP 요청, OpenAPI 전체 schema validation, own auth provider, PG/동시성/부하/이관, actual adapter/provider, UI/IF 직접 ACK는 미수행. 신규 view 완전 필드 사전과 스키마·API별 실제 테스트는 다음 API 상세 또는 통합 단계. 표의 추가 route는 후보이며 필요/호환성 최종 결정 전 제품 활성화 아님.
- [정형 API 계약](r03-independent-api-v01.json) · [검증 결과](r03-independent-api-v01-results.json) · [재현 검사](r03-independent-api-v01-check.cjs).
- 다음: UI/UX 설계 입력(화면/행동/권한/결과/오류). API 세부 응답 필드와 소비 경계는 UI 요구사항으로 검증 후 통합. 기존 정책으로 판단 가능한 차이는 직접 보완, 주요 의미/UX/제품 범위 대안만 별도 결정. main/팀원/기존 wire/제품/TASK/PR 미변경.
