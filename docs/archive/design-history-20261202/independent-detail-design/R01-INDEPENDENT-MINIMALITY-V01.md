# R01 독립 설계 구조 필요성·최소성 검증 v0.10 — RQ07 (2026-12-02)

기준 `e22040a5878e5ba8547873716e4c023cd2f08489`. [정형 검토 원장](r01-independent-minimality-v01.json) · [FC07 확장 스키마](r01-independent-minimality-schema-v01.json) · [선택 검증 결과](r01-independent-minimality-results-v01.json). **독립 설계 후보, 팀 채택·구현 승인 아님.** 기획 목적/필수 기능/권한·효과·정합성 유지가 개수보다 우선.

## 1. 이번 검증에서 발견한 결함

A07 기존 R03 LessonList는 확정본이 있는 레슨만, A08 LessonDraftList는 신규 열린 초안만 포함한다. D12 승인 방향은 최초 유효 저장으로 성립한 레슨이 마지막 편집본 폐기 후에도 살아 있도록 한다. 따라서 두 기존 목록만으로는 빈 활성 레슨 및 APPLIED만 남은 활성 레슨의 조회/관리 경로가 없다. A09 기존 최신본 조회의 404도 레슨 자체 부재로 해석할 수 없다.

**FC07**: 확장 A07에 ALL/LATEST/DRAFT 명시 view를 두고, 한 owner-scoped 목록 쿼리 및 얕은 메타데이터 투영을 재사용. ALL에는 모든 활성 레슨(편집본만, 반영본만, 빈 저장본 포함), DRAFT에는 열린 편집본, LATEST에는 확정 최신본이 있는 레슨. 서로 다른 저장본 제목/기준을 혼동하지 않음. 기존 A07/A08 응답·cursor 유지, A08은 호환 어댑터 후보. 신규 UI02는 A07 사용. A09 확장 메타데이터 모드로 정확 소유 레슨과 저장본 존재를 조회하고 실제 최신본 내용이 필요할 때 기존 정확 상세 사용; 빈 값을 최신본으로 발명하지 않음. A10 편집 기준 및 A11 저장, A13 폐기 계약 재사용, 별도 생성 API 없음. 삭제 정책 H04 그대로. 기존 R03 route/cursor를 제거하지 않고 IF 확인 후 확장 버전만 도입 후보.

## 2. API 전수 검토 (44개 후보)
- H1 `POST /v1/sources` — LEGACY_WIRE: Immutable source ID, ordered asset refs, old H4/H5 depend on source; share material ingestion with A14, never force new source for expanded LATEST.
- H2 `GET /v1/sources` — LEGACY_WIRE: Pinned independent source list and owner cursor; no new UI requirement but old consumer remains.
- H3 `GET /v1/sources/{id}` — LEGACY_WIRE: Pinned exact independent source detail; cannot derive from mutable current lesson.
- H4 `POST /v1/registrations` — LEGACY_PLUS_EXPANDED: Creates/selects preaccept work, not acceptance; FC01/02 expanded LATEST/query variants; cannot merge with H7 without losing review and approval.
- H5 `PATCH /v1/registrations/{id}` — LEGACY_PLUS_EXPANDED: Updates unaccepted exact preparation and preserves frozen accepted goal; not LATEST write; same PREP as H4.
- H6 `POST /v1/registrations/{id}/authentication` — LEGACY_PLUS_EXPANDED: Explicit authentication/finish/refresh/close and viewer server state; independent access/approval; no secret persistence.
- H7 `POST /v1/registrations/{id}/start` — LEGACY_PLUS_EXPANDED: Explicit per-goal acceptance boundary and receipt, separate from mutable preparation; FC06 atomic move; external delete/read convenience adapter only.
- H8 `GET /v1/registrations/{id}` — LEGACY_PLUS_EXPANDED: Stored exact work detail/progress/receipt; FC02/03/06 separate query/effect/access and no external query.
- H9 `GET /v1/registrations` — LEGACY_PLUS_EXPANDED: Owner-wide work list/pagination; share underlying query with A17 but not page-only aggregate or new lesson context by inference.
- A01 `POST /v1/accounts` — DISTINCT: Own account creation; independent from session issue, no implicit existing identity takeover.
- A02 `POST /v1/sessions` — DISTINCT: Own login/session establishment; no credential reset or external authentication.
- A03 `POST /v1/account-recovery` — DISTINCT: Own access recovery; different verification/proof and rate limits from normal login.
- A04 `DELETE /v1/sessions/current` — DISTINCT: Current own session termination only; no account/lesson/external deletion.
- A05 `GET /v1/account` — DISTINCT: Stored account/settings read; must not mutate or reveal secrets.
- A06 `PATCH /v1/account` — DISTINCT: Explicit account/settings change and validation; not recovery or own retirement.
- A07 `GET /v1/lessons` — CANONICAL_EXPANDED: One typed list projection for all active lesson IDs, LATEST or open DRAFT filter; FC07 candidate version. Preserve old latest-only response/cursor.
- A08 `GET /v1/lesson-drafts` — COMPATIBILITY_ALIAS_CANDIDATE: Old new-draft-only view/cursor differs. Expanded UI uses A07 view=DRAFT; derive old A08 through same query and legacy projector, not remove endpoint before verified consumers/migration.
- A09 `GET /v1/lessons/{lesson_id}` — DISTINCT: Exact LATEST read (legacy 404 absent); FC07 expanded owned lesson presence projection distinguishes empty active row or APPLIED-only from 404. Do not return DRAFT content by default.
- A10 `GET /v1/lessons/{lesson_id}/draft` — DISTINCT: Edit recovery and exact generation/incarnation/base; no open draft differs from missing lesson. Cannot infer from list or LATEST; existing A10 edit basis reused.
- A11 `PUT /v1/lessons/{lesson_id}/draft` — DISTINCT: Exact draft save/first valid owned caller UUID, CAS; no implicit LATEST or source; no extra create endpoint.
- A12 `POST /v1/lessons/{lesson_id}/revisions` — DISTINCT: Explicit LATEST commit and command receipt; not every autosave, no external effect.
- A13 `DELETE /v1/lessons/{lesson_id}/draft` — DISTINCT: Exact DRAFT discard, preserves active lesson even if copies empty; no deletion of LATEST/APPLIED or external target.
- A14 `POST /v1/materials` — DISTINCT_SHARED_INTERNAL: Material upload before lesson/source exists, immutable rights/bytes ref; share H1 ingress, distinct result/source lifecycle.
- A15 `GET /v1/commands/{kind}/{request_key}` — DISTINCT: Receipt lookup by exact owner/kind/key; 404/410 not proof of non-effect; no write or replay.
- A16 `GET /v1/platforms` — DISTINCT: Stored capability/rule evidence independent of lesson/work; reuse registry, no authenticated provider poll.
- A17 `GET /v1/lessons/{lesson_id}/registration-summary` — DISTINCT_SHARED_INTERNAL: Lesson-scoped complete-scope goal aggregate and per-goal page; H9 owner list insufficient, share work query. No aggregate table.
- A18 `GET /v1/lessons/{lesson_id}/registered` — DISTINCT_SHARED_INTERNAL: Current bound per-lesson confirmed facts and FC05 advisory; independent from LATEST and latest query attempt; lazy projection no extra external read.
- A19 `GET /v1/external-accounts` — DISTINCT: Own external account list and link states separate from own account/target; reuse stored account query.
- A20 `POST /v1/external-accounts` — DISTINCT: Verified external account link; proof/owner/environment/canonical identity and actual HOLD; not H6 authentication itself.
- A21 `POST /v1/external-accounts/{account_id}/disconnection` — DISTINCT: Disconnect external account, exact affected binding/access/work scope; not external delete or own logout.
- A22 `POST /v1/registrations/{id}/target-discovery` — DISTINCT: Explicit support DISCOVERY, not accepted READ/STATUS/EFFECT or stored GET; FC02 exact purpose and no write.
- A23 `POST /v1/lessons/{lesson_id}/targets` — DISTINCT: Exact lesson-target association with independently verified identity and binding; no external registration.
- A24 `POST /v1/lessons/{lesson_id}/targets/{target_id}/disconnection` — DISTINCT: Disconnect exact lesson-target binding only; other links/external object remain.
- A25 `GET /v1/registrations/{id}/history` — DISTINCT_SHARED_INTERNAL: Paged restricted historical evidence by work; share history reader with A18/A32 but raw events and current facts differ.
- A26 `GET /v1/lessons/{lesson_id}/deletion-impact` — DISTINCT_SHARED_INTERNAL: Preview internal lesson retirement, external objects remain; shared typed impact evaluator.
- A27 `POST /v1/lessons/{lesson_id}/retirement` — DISTINCT: Internal lesson retirement (H04), scoped impact revalidation; not draft discard or external deletion.
- A28 `GET /v1/account/deletion-impact` — DISTINCT_SHARED_INTERNAL: Own account retirement impact, recent own auth as needed; shared impact evaluator with separate permission and scope.
- A29 `POST /v1/account/retirement` — DISTINCT: Own account retirement and access loss/cleanup; not session logout or external disconnect.
- A30 `POST /v1/access-contexts/{access_id}/revocations` — DISTINCT: Revoke exact access generation/context; not account unlink or close viewer; separate permission loss.
- A31 `GET /v1/targets/{target_id}/deletion-impact` — DISTINCT_SHARED_INTERNAL: External deletion impact, exact target/shared scope, no write or network; must not reuse lesson retirement impact.
- A32 `GET /v1/targets/{target_id}/observations/latest` — DISTINCT_SHARED_INTERNAL: Stored exact query receipt, purpose/effect/access/proof distinct from APPLIED; FC02 targetless effect via H8/A25; shared history reader.
- A33 `GET /v1/external-accounts/{account_id}/disconnection-impact` — DISTINCT_SHARED_INTERNAL: External account disconnect impact (related links, access, works), no external login; separate scope.
- A34 `GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact` — DISTINCT_SHARED_INTERNAL: Exact lesson-target binding disconnect impact; cannot widen to whole external account or actual object delete.
- A35 `POST /v1/lesson-structure` — DISTINCT_OPTIONAL_COMPUTE: Only when user chooses server-assisted unstructured input; before any platform/lesson persistence. H1/H4/A11 not interchangeable without needless durable write or platform selection. No mandatory extra call/screen/table.

하나의 내부 함수로 통합할 수 있어도 사용자 동작/권한/효과/생애주기가 다르면 공개 인터페이스를 섞지 않는다. A26/A28/A31/A33/A34 다섯 영향 조회는 한 typed impact evaluator로, H1/A14는 하나의 자료 ingress로, H4/H5/H7/A22 및 외부 직접 shortcut은 같은 목표 pipeline으로, A17/A18/A25/A32는 기존 저장 데이터/기록 투영으로 재사용. A35는 플랫폼 미선택 자유형식 보조 계산이 필요한 경우에만 요청. 기존 43 + A35 = 44 후보 목록; 신규 확장 기준 43 canonical 후보 + A08 호환 alias 1개. **실제 endpoint 수 축소 확정이나 기존 소비자 제거 아님.**

## 3. 물리 저장 최소성 검토
- **accounts**: Owner and account lifecycle/authorization anchor. Merging into lessons loses account before any lesson and account retirement with multiple/no lessons; keep.
- **lessons**: One stable lesson row, DRAFT/LATEST/APPLIED independent logical copies. Separate copy rows or profile/version tables not required unless measured row contention; D12 holds; empty active row remains manageable.
- **materials**: Independent immutable bytes/rights/reference cleanup, reusable across lesson/work/legacy source. Embedding into one lesson duplicates bytes or loses cross-lesson references and accepted input protection; keep metadata relation, private bytes outside DB.
- **legacy_sources**: Immutable H1~3 source identity/order/H4~5 references independent of lesson; compatibility only. Nine domain relations + current legacy store sufficient as interim separate boundary; ten consolidated only after exact migration; eleven reference relation if array integrity/load fails. Never infer source from LATEST or duplicate as new lesson version.
- **external_accounts**: Independent verified canonical external account identity/link/claim across targets, owners and access contexts. Embedding under lesson/target cannot safely model link before target, cross-owner canonical claims or unlink scope; keep.
- **external_targets**: Exact external object/parent identity, shared target link and collision scope independent of lesson. Embedding in each lesson duplicates native identity and breaks shared claims; FC05 per-lesson facts independent, no new common APPLIED relation.
- **works**: Independent work/goal/accepted basis, current effects and unresolved fences. Embedding in lesson would block target-only READ/legacy work and lose lifecycle; FC06 minimizes maps; no separate goal/effect table absent proven lock/index/claim need.
- **access_contexts**: Independent auth/access generation, expiration/revocation/disposal before or across work. Embedding into account/work collapses auth-only scope and actual loss vs cleanup; keep metadata only, secret runtime ephemeral.
- **command_records**: Unique owner/kind/key reservation and durable receipt across work/lesson, including expiry/unknown. Could physically share typed history table using partial unique index and mutable command row, but breaks current append-only evidence assumptions and requires separate retention/privilege/claim/race tests; no evidence to merge. Keep one receipt relation, no per-work duplicate body.
- **history**: Independent immutable evidence/operation/measurement lifecycle and authorized lookup, including non-work events. Embedding in work loses independent ownership/retention and non-work observations; must preserve current APPLIED anchors, approval proof and receipts after active data cleanup. No duplicate operational log table.

9 도메인 관계 + 기존 호환 저장 경계, 10 통합 후보, 11 ordered reference FK 대안은 별도 비교. 실제 전체 배포 테이블 수 아님. 특히 command_records/history, works/goal/effect 분리 여부는 권한·원자성·보존·조회 부담 실측 없이 개수 맞추기 금지. 기존 세 저장본과 FC04~06 유지. 실제 PG P1~P4 미실행.

## 4. UI/아키텍처
- UI01 자체 인증: Authentication needed before own functions; login/register/recovery modes share screen shell.
- UI02 내 레슨 목록: Find/resume all managed lessons; A07 combined list, no separate draft page; empty active record remains manageable.
- UI03 레슨 상세: Lesson details and current confirmed/related work, distinct view state; may share desktop list/detail route shell.
- UI04 레슨 작성·편집: Editable lesson context with unsaved data, draft/confirm semantics; same editor for new, resume and corrections; no per-platform page.
- UI05 외부 업무 준비 공간: One preparation/review/approval workspace for selected goals; reuse same forms, auth panel, no per-step page.
- UI06 외부 업무 목록: Work discovery/list across lessons, independent from lesson list; may share desktop work detail shell.
- UI07 업무 진행·결과 상세: Progress/result/partial/unknown/evidence and followup, separate from preaccept mutable review; panel not mandatory page.
- UI08 설정·연결 관리: Own account, external connections/access settings; shared nested panels, no distinct admin screen.

4개 공통 패널은 기존 화면의 영역으로 재사용; 8 논리 UI 문맥은 8개의 필수 페이지가 아니다. 11 logical components는 11 microservices가 아니다. 앱의 내부 책임 분리와 격리 runtime/저장소의 실제 보안 경계를 구별. 별도 관리 UI, rule DB, queue, broker, Redis, K8s, 자동 모니터링 서비스 없음. 실제 배포/용량/화면 구성 검증 전 수 확정 금지.

## 5. 정합성/남은 게이트

FC07 UI02/UI03/UI04 ↔ A07/A09/A10/A11/A12/A13 ↔ AC03/AC07 ↔ lessons/TX01B; US06/07/11/13/45 및 B-007/B-101 연결. A18 FC05, FC04 가격 합성, FC06 수락 고정값 독립. IF-01/02/07/08 확장 계약 합의 및 기존 호환 검증 필요. 실제 성능/보안/DB/HTTP/browser와 제품·가치 RQ08 대기. 실제 34+8 HOLD, 공통 H01~07 유지. 팀/main/제품 변경 없음.
