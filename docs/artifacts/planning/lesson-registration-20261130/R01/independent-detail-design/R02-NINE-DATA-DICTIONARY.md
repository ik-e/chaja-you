# R02 물리 데이터 사전 v0.4 — 9개 관계 우선안

독립 비교 후보, 실제 DB/제품 적용 아님. [JSONB 사전](R02-NINE-JSONB-DICTIONARY.md) · [정형 사전](r02-nine-data-dictionary.json) · [DDL](r02-nine-schema.sql) · [합성 행 예시](r02-nine-fixture.json)

```mermaid
erDiagram
 ACCOUNTS ||--o{ LESSONS : owns
 ACCOUNTS ||--o{ MATERIALS : owns
 ACCOUNTS ||--o{ EXTERNAL_ACCOUNTS : owns
 EXTERNAL_ACCOUNTS ||--o{ EXTERNAL_TARGETS : verifies
 LESSONS o|--o{ EXTERNAL_TARGETS : exclusive_binding
 ACCOUNTS ||--o{ WORKS : owns
 LESSONS o|--o{ WORKS : context
 ACCOUNTS ||--o{ ACCESS_CONTEXTS : owns
 EXTERNAL_ACCOUNTS o|--o{ ACCESS_CONTEXTS : verifies
 ACCOUNTS ||--o{ COMMAND_RECORDS : owns
 HISTORY {
 uuid record_id PK
 text record_kind
 jsonb facts
 }
 WORKS {
 uuid work_id PK
 uuid owner_id FK
 uuid lesson_id FK
 jsonb selection
 jsonb preparation
 jsonb approval
 jsonb accepted_inputs
 jsonb current_state
 }
```

history와 JSON 참조는 물리 FK가 아니다. 정확 논리 참조·보존·권리·경합을 제한된 트랜잭션 writer로 검증해야 한다.

## accounts

- 역할·의미: 자체 이용 계정 식별·소유·권리 제한
- 관리 단위: 검증된 자체 계정 1개
- 분리/통합 근거: 계정 자체 독립 생애주기 및 소유 FK 필요
- 생애주기: verified create → active → deleting → deleted; actual rights loss restricts immediately
- 보존: no unnecessary authentication identifiers after purpose ends; safe references and legal H04
- 변경/조회/규모 가설: data_volume: A active + purpose-limited anchors; read_profile: every authenticated transaction uses PK; list only own; write_profile: rare account/settings/gate/lifecycle changes; change_characteristics: stable identity; short owner lock for own-data changes; load_considerations: avoid lock across external IO; measure same-owner concurrency

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| account_id | uuid | required | 안정 자체 계정 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; first verified account creation; table/writer constraint |
| issuer | text | required | 자체 인증 발급자 식별 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-auth` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(issuer) <> '') |
| subject | text | required | 발급자가 확인한 자체 인증 주체; 원문 비밀번호 아님 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-subject-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(subject) <> '') |
| lifecycle | text | required | 자체 계정 생애주기(ST11) | ["ACTIVE","DELETING","DELETED"] | none; supplied by authorized writer | `ACTIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')) |
| settings | jsonb | required; empty object means no explicit settings | 승인된 이용 설정만 | object; schema settings; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"schema_version":"v1"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(settings) = 'object') |
| deletion_gate | jsonb | nullable_or_conditional; present only when active restriction required | 삭제 수락 전 정확한 충돌 범위 제한·근거 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(deletion_gate) = 'object') |
| created_at | timestamptz | required | 계정 식별 확정 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | immutable; table/writer constraint |

PK: account_id
- UNIQUE (issuer, subject)

인덱스: PK/UNIQUE 외 추가 없음.

## lessons

- 역할·의미: 레슨별 독립 통합 입력과 편집본·최신본·반영본
- 관리 단위: 레슨 1개, 저장본은 각 최대 1개
- 분리/통합 근거: D12 A selected; no separate copy/profile/version tables
- 생애주기: first valid save → active even empty copies; explicit delete distinct from draft discard
- 보존: active data purge by scope, protect accepted inputs and history independently; H04
- 변경/조회/규모 가설: data_volume: L total lessons; max 3 current copies; JSON text bytes = sum of current body + metadata; read_profile: list narrow projection; detail by owner/id; exact path reverse queries only when required; write_profile: autosave high, explicit commit and readback occasional; no history body accumulation; change_characteristics: DRAFT/LATEST/APPLIED same row lock; patch only respective paths; draft generation and latest change independently checked; load_considerations: JSONB rewrite/TOAST/WAL, list projection, row lock wait; compare separate columns same row if measured material

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| lesson_id | uuid | required | 첫 유효 저장 시 확보하는 안정 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | immutable; remains when copies empty; table/writer constraint |
| owner_id | uuid | required | 자체 계정 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; server-derived; table/writer constraint |
| lifecycle | text | required | 레슨 생애주기(ST12) | ["ACTIVE","DELETING","DELETED"] | none; supplied by authorized writer | `ACTIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')) |
| copies | jsonb | required | 종류별 독립 JSONB; absent key != present empty object | object; schema lesson_copies; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"DRAFT":{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-01T09:01:00Z"},"LATEST":{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"confirmed_at":"2026-12-01T09:00:00Z"},"APPLIED":{"targets":{"00000000-0000-4000-8000-000000000005":{"facts":{"/listing/title":{"obs.title":{"last_confirmed":{"verdict":"PRESENT","value":"보컬 레슨","evidence_id":"00000000-0000-4000-8000-000000000011","confirmed_at":"2026-12-01T09:03:00Z","order_ref":"mock-ordered-evidence"}}}}}}}}` | owner save DRAFT; explicit commit LATEST; exact confirmed observation APPLIED; patch current locked row, never whole stale document; CHECK ((copies - ARRAY['DRAFT','LATEST','APPLIED']::text[]) = '{}'::jsonb); CHECK (NOT (copies ? 'DRAFT') OR jsonb_typeof(copies->'DRAFT') = 'object'); CHECK (NOT (copies ? 'LATEST') OR jsonb_typeof(copies->'LATEST') = 'object'); CHECK (NOT (copies ? 'APPLIED') OR jsonb_typeof(copies->'APPLIED') = 'object'); CHECK (jsonb_typeof(copies) = 'object') |
| draft_generation | bigint | required | 편집본 CAS 세대; 삭제/재생성 시에도 증가 | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 0 | `2` | rotate on actual draft write/discard; not on repeat/no-op; CHECK (draft_generation >= 0); CHECK (draft_generation <= 9007199254740991) |
| last_save_token | uuid | nullable_or_conditional; present for last successful open-draft write; clear on discard/commit as agreed; legacy null | 최근 실제 편집 저장 요청 식별; 영수증과 구별 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000013` | same transaction with draft content/generation; table/writer constraint |
| latest_change_no | bigint | required | 최신본 변경 식별 번호; 과거 본문 버전 테이블 아님 | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 0 | `1` | increment on actual explicit latest change; no wrap; exact API exposure HOLD; CHECK (latest_change_no >= 0); CHECK (latest_change_no <= 9007199254740991) |
| shared_target_links | jsonb | required | 정확 확인된 공유 외부 프로필 관계만; 개별 등록물 정본은 external_targets.lesson_id | object; schema shared_links; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{}` | verified explicit relation/guard update; no inference by title; CHECK (jsonb_typeof(shared_target_links) = 'object') |
| deletion_gate | jsonb | nullable_or_conditional | 수락 전 충돌 제한 및 정리 근거 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(deletion_gate) = 'object') |
| updated_at | timestamptz | required | 최근 실제 레슨 데이터 변경(전체) | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:05:00Z` | actual scoped update only; not CAS; table/writer constraint |

PK: lesson_id
- UNIQUE (owner_id, lesson_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK (NOT (copies ? 'LATEST') OR latest_change_no > 0)
- CHECK (last_save_token IS NULL OR copies ? 'DRAFT')

인덱스: lessons_owner_updated_idx owner_id, updated_at DESC, lesson_id — owner-scoped active list and stable paging.

## materials

- 역할·의미: 불변 내부 자료 객체와 권리/파기 예약
- 관리 단위: 계정 소유의 불변 파일 1개; 외부 URL은 별도 typed ref 가능
- 분리/통합 근거: 자료의 파일 수명 및 재사용을 레슨과 구별; 파일 중복 금지 강제 아님
- 생애주기: available → retiring reservation → verified disposed; unknown stays retiring
- 보존: valid reference/approved input protected; actual blob and backup cleanup separately verified
- 변경/조회/규모 가설: data_volume: M current/retained immutable files, binary outside DB; read_profile: exact ref and owner digest lookup; reference reverse query at retirement; write_profile: create and rights/cleanup rare; bytes not overwritten; change_characteristics: immutable bytes; same-owner transaction gate protects reference/retirement; load_considerations: object-store capacity separate from DB; JSON reference scan and rights enforcement

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| material_id | uuid | required | 불변 자료 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000003` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 자료 소유 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/writer constraint |
| blob_ref | text | required | 비공개 객체 저장소 locator; 서명 URL/비밀 제외 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `objects/synthetic-3` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(blob_ref) <> '') |
| digest | text | required | 불변 바이트 SHA-256 | 64 lowercase hex; verified from bytes | none; supplied by authorized writer | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | immutable; CHECK (digest ~ '^[0-9a-f]{64}$'); CHECK (btrim(digest) <> '') |
| media_type | text | required | 실제 확인 MIME type | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `image/png` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(media_type) <> '') |
| size_bytes | bigint | required | 파일 바이트 수 | integer 0..9007199254740991; lossless JSON number in candidate; immutable verified byte count, provider limit separately verified | none; supplied by authorized writer | `120000` | immutable; actual upload limits per rule; CHECK (size_bytes >= 0); CHECK (size_bytes <= 9007199254740991) |
| media_meta | jsonb | required | 자료 규격·권리·공개/증빙 목적 | object; schema media_meta; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"width":652,"height":488,"rights_state":"NEEDS_CONFIRMATION"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(media_meta) = 'object') |
| storage_state | text | required | 실제 파기 관리 기술 상태 | ["AVAILABLE","RETIRING","DISPOSED"] | none; supplied by authorized writer | `AVAILABLE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED')) |
| cleanup | jsonb | nullable_or_conditional; required RETIRING/DISPOSED; absent AVAILABLE; actual disposal evidence required DISPOSED | 정리 예약/완료/불명 근거 | object; schema cleanup; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(cleanup) = 'object') |
| created_at | timestamptz | required | 자료 등록 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: material_id
- UNIQUE (owner_id, material_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK ((storage_state = 'AVAILABLE') = (cleanup IS NULL))
- CHECK (storage_state <> 'DISPOSED' OR (cleanup ? 'evidence_id'))

인덱스: materials_owner_digest_idx owner_id, digest — within-owner reuse lookup; no cross-owner exposure.

## external_accounts

- 역할·의미: 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별
- 관리 단위: 소유 계정 × 환경 × 플랫폼 × namespace × 검증 외부 계정 1개
- 분리/통합 근거: 정규 계정/연결 독립과 global fence; no credential/session payload
- 생애주기: verified link/unlink/relink guarded; actual external feature remains HOLD
- 보존: retain minimal inactive anchors while unknown effects/claims or proof needed; no raw secrets
- 변경/조회/규모 가설: data_volume: E verified owner-account anchors, current + necessary inactive; read_profile: owner list, exact canonical lookup across owners for fence; write_profile: rare connect/disconnect; critical rights changes; change_characteristics: canonical key lock independent of owner; old anchors not auto-deleted; load_considerations: partial uniqueness and cross-owner claim lookup under stable canonical lock

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| external_account_id | uuid | required | 소유별 외부 계정 anchor ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/writer constraint |
| platform_id | text | required | 플랫폼 조사 식별자 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | none; supplied by authorized writer | `PL01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')) |
| environment | text | required | 실행/관측 환경 구분 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| identity_namespace | text | required | 플랫폼·환경에 맞는 검증 계정 namespace | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-account-v1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(identity_namespace) <> '') |
| native_account_key | text | required | 검증한 외부 고유 식별값; 표시명 아님 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-account-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(native_account_key) <> '') |
| link_state | text | required | 관리 연결(ST14); 접근 권한 자체 아님 | ["LINKED","UNLINKED"] | none; supplied by authorized writer | `LINKED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (link_state IN ('LINKED', 'UNLINKED')) |
| identity_evidence_id | uuid | required | 검증된 정확 identity evidence history ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000021` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| access_restriction | jsonb | nullable_or_conditional | 권리 상실/정리 범위 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(access_restriction) = 'object') |
| updated_at | timestamptz | required | 최근 연결/권리 변경 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: external_account_id
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- UNIQUE (owner_id, external_account_id)
- UNIQUE (owner_id, environment, platform_id, identity_namespace, native_account_key)

인덱스: external_accounts_canonical_active_uq environment, platform_id, identity_namespace, native_account_key — same canonical account active link at most one owner; conditional policy, current candidate; external_accounts_canonical_idx environment, platform_id, identity_namespace, native_account_key — all previous owner anchors including unresolved effects.

## external_targets

- 역할·의미: 정확 외부 대상과 개별 레슨 관리 연결 정본
- 관리 단위: 검증 owner-specific 외부 계정 내 정확 대상 1개
- 분리/통합 근거: 정확 외부 식별/관계·공유 영향/업무 참조. 프로필 본문 레슨별 보존
- 생애주기: verified anchor creation; binding independent of external existence and APPLIED
- 보존: do not purge while proof/claim/retained linkage needs identity
- 변경/조회/규모 가설: data_volume: T verified identities; no external content copy here; read_profile: exact identity/parent/binding; reverse lookup by lesson; write_profile: rare verified create/binding; late completion protected; change_characteristics: shared impact separately verified; no implicit multi-lesson exclusive binding; load_considerations: canonical namespace and binding CAS; parent traversal, cycle test

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| target_id | uuid | required | 검증 대상 anchor | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000005` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/writer constraint |
| external_account_id | uuid | required | 정확 검증 외부 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | immutable; table/writer constraint |
| kind | text | required | 외부 대상 종류 V06 | ["PRODUCT","CLASS","SERVICE_RELATION","FIELD_RELATION","PROFILE","POST","CHILD_ITEM"] | none; supplied by authorized writer | `PRODUCT` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (kind IN ('PRODUCT', 'CLASS', 'SERVICE_RELATION', 'FIELD_RELATION', 'PROFILE', 'POST', 'CHILD_ITEM')) |
| identity_namespace | text | required | 대상의 검증 namespace | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-product-v1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(identity_namespace) <> '') |
| native_object_key | text | required | 검증 native 대상 식별; 부모 범위 필요한 경우 namespace 포함 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-product-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(native_object_key) <> '') |
| parent_target_id | uuid | nullable_or_conditional; required when native namespace or rule requires parent; no cycle | 동일 계정의 검증 상위 대상 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| management_scope | text | required | 개별 등록물 또는 계정 공유 대상; 미확인 scope 보류 | ["LESSON_EXCLUSIVE","ACCOUNT_SHARED"] | none; supplied by authorized writer | `LESSON_EXCLUSIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (management_scope IN ('LESSON_EXCLUSIVE', 'ACCOUNT_SHARED')) |
| lesson_id | uuid | nullable_or_conditional; only LESSON_EXCLUSIVE, null if unlinked; shared profile not exclusive | 개별 등록물의 현재 내부 관리 연결 단일 정본 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | exact binding CAS and event atomic; late result cannot overwrite unlink; table/writer constraint |
| binding_token | uuid | required | 현재 연결 사건 guard; 최초·해제·재연결에서 변화 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000012` | change only actual authorized binding transition; table/writer constraint |
| identity_evidence_id | uuid | required | 정확 identity proof | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000022` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: target_id
- UNIQUE (owner_id, target_id)
- UNIQUE (owner_id, external_account_id, target_id)
- UNIQUE (external_account_id, kind, identity_namespace, native_object_key)
- FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, external_account_id, parent_target_id) REFERENCES external_targets(owner_id, external_account_id, target_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
- CHECK (parent_target_id IS NULL OR parent_target_id <> target_id)
- CHECK (management_scope <> 'ACCOUNT_SHARED' OR lesson_id IS NULL)

인덱스: external_targets_lesson_idx owner_id, lesson_id — exact inverse management lookup.

## works

- 역할·의미: 한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합
- 관리 단위: 하나의 사용자 요청; 내부 UUID별 개별 목표, 현재 effect/dispatch; 과거 사실 history
- 분리/통합 근거: request/goal/attempt/effect logical semantics preserved by keyed maps and history, reference replay 18/18; no separate physical relation unless proven necessary
- 생애주기: selection → preparation → exact acceptance → independent goal execution/verification/ended; unresolved fence retained after ended
- 보존: accepted inputs and required claims until safe; old attempt/observation/judgment facts independent history; purpose-limited cleanup
- 변경/조회/규모 가설: data_volume: W requests; goals bounded by actual selection, current effects/dispatches only; immutable inputs separate; no history growth inside works; read_profile: owner work list narrow, detail exact work/goal; global active/unknown claim lookup across canonical identities; write_profile: preaccept selection/preparation; atomic accepted input; frequent per-goal state patches; append history; change_characteristics: same row locks; cold accepted_inputs unchanged; active state bounded by required effects, no whole stale document writes; load_considerations: actual JSONB hot rewrite/WAL/TOAST/lock contention and global exact claim scans; compare 10 effect split if measured; immutable effect plan and typed ref scans; no duplicate hot copy of effect plan

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| work_id | uuid | required | 안정 요청 ID (기존 request_id 의미) | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000006` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 요청 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| lesson_id | uuid | nullable_or_conditional; null for legitimate non-lesson request/public inquiry | 레슨 기반 요청의 안정 참조 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| environment | text | required | 실행 환경 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| selection_change_no | bigint | required | 선택 집합 변경 식별 | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 0 | `1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (selection_change_no >= 0); CHECK (selection_change_no <= 9007199254740991) |
| created_at | timestamptz | required | 요청 생성 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| accepted_at | timestamptz | nullable_or_conditional | 한 요청의 정확 수락 집합 원자 확정 시각; 개별 목표 수락 시각 중복 저장 안 함 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:02:00Z` | set once when exact accepted set committed; table/writer constraint |
| selection | jsonb | required | 목표 ID별 요청 지정 및 처분; 수락 후 동결 | typed object/map selection | '{}'::jsonb | `{"00000000-0000-4000-8000-000000000007":{"platform_id":"PL01","goal_key":"PL01-Q01","operation":"READ","external_account_id":"00000000-0000-4000-8000-000000000004","target":{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"},"query":{"route":"MANAGEMENT","path":"/listing"},"disposition":"ACCEPTED"}}` | authorized scoped update; immutable identity and accepted input; CHECK (jsonb_typeof(selection) = 'object') |
| preparation | jsonb | required | 현재 준비값; 수락 후 불필요 준비 제거 | typed object/map preparations | '{}'::jsonb | `{}` | authorized scoped update; immutable identity and accepted input; CHECK (jsonb_typeof(preparation) = 'object') |
| approval | jsonb | nullable_or_conditional; mutation acceptance needs exact approval; READ may have null | 정보 승인과 효과 범위 승인 | typed object/map approval | none; supplied by authorized writer | `null` | authorized scoped update; immutable identity and accepted input; CHECK (jsonb_typeof(approval) = 'object') |
| accepted_inputs | jsonb | nullable_or_conditional; null before acceptance; nonempty map after acceptance | 수락 목표별 실제 값·효과 계획·동의; 고정 입력 및 수락 집합 정본 | typed object/map accepted_inputs | none; supplied by authorized writer | `{"00000000-0000-4000-8000-000000000007":{"rule_ref":"mock-rule-v1","apply_values":{},"shared_impact":[],"prep_token":"00000000-0000-4000-8000-000000000016","effect_plan":{},"consents":[]}}` | set atomically once; controlled retention only; CHECK (jsonb_typeof(accepted_inputs) = 'object') |
| current_state | jsonb | required | 목표·효과·현재 dispatch/claim 상태; 효과 계획은 accepted_inputs 참조 | typed object/map current_state | '{}'::jsonb | `{"00000000-0000-4000-8000-000000000007":{"phase":"ENDED","result":"CONFIRMED","effects":{},"dispatches":{},"ended_at":"2026-12-01T09:04:00Z","result_evidence_id":"00000000-0000-4000-8000-000000000025","query_result":"RETURNED","attempt_verdict":"ATTEMPTED"}}` | current row lock and exact path patch; append evidence atomically; CHECK (jsonb_typeof(current_state) = 'object') |
| updated_at | timestamptz | required | 최근 실제 업무 상태 변경 | finite UTC instant; not CAS | CURRENT_TIMESTAMP | `2026-12-01T09:04:00Z` | authorized scoped update; immutable identity and accepted input; table/writer constraint |

PK: work_id
- UNIQUE (owner_id, work_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
- CHECK ((accepted_at IS NULL) = (accepted_inputs IS NULL))
- CHECK (accepted_inputs IS NULL OR accepted_inputs <> '{}'::jsonb)
- CHECK (accepted_at IS NOT NULL OR current_state = '{}'::jsonb)

인덱스: works_owner_time_idx owner_id, created_at DESC, work_id — owner-scoped request list and exact paging.

## access_contexts

- 역할·의미: 접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB
- 관리 단위: 인증/접근 문맥의 독립 generation 1개; 비밀 제외
- 분리/통합 근거: 기존 R02 독립 접근 수명·폐기 계약 재사용. actual session in isolated runtime
- 생애주기: metadata allocated → actual session if created → blocked/expired → verified disposal; no implied restoration
- 보존: minimum metadata until cleanup/evidence purpose ends; never credentials/cookies/grants
- 변경/조회/규모 가설: data_volume: C access generations; bounded lifetime except needed cleanup proof; read_profile: current context/gen and expiry; independent cleanup lookup; write_profile: auth, block/expire/dispose independently of work; change_characteristics: old gen never reusable; no durable secret; no browser IO locks; load_considerations: critical CAS and cleanup query separate from work payload

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| access_id | uuid | required | 문맥 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000008` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 자체 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| platform_id | text | required | 외부 플랫폼 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | none; supplied by authorized writer | `PL01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')) |
| environment | text | required | 인증 환경 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| context_key | text | required | 환경·플랫폼·소유자 범위의 논리 접근 문맥 키 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-context-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(context_key) <> '') |
| generation | bigint | required | 동일 문맥 generation; 이전 재활성화 금지 | integer 1..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | none; supplied by authorized writer | `1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (generation > 0); CHECK (generation >= 0); CHECK (generation <= 9007199254740991) |
| expected_account_id | uuid | nullable_or_conditional; nullable before identity known | 사용자가 지정한 기대 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| verified_account_id | uuid | nullable_or_conditional; required for management effects; match expected if given | 독립 검증한 실제 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| scope | jsonb | required | 검증 목적·업무/개별 목표 쌍·대상·기간/동의 범위 | object; schema access_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"purpose":"MANAGEMENT_READ","goals":[{"work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007"}],"target_ids":["00000000-0000-4000-8000-000000000005"],"sharing_consent":false}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| session_usage | text | nullable_or_conditional; null if no session created | 실제 생성 세션의 사용 가능성 ST15 | ["USABLE","UNUSABLE"] | none; supplied by authorized writer | `UNUSABLE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (session_usage IN ('USABLE', 'UNUSABLE')) |
| expires_at | timestamptz | required | 접근 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| blocked_at | timestamptz | nullable_or_conditional | 사용 차단 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| cleanup_state | text | nullable_or_conditional; null if no cleanup required; not inferred from block | 폐기 의무가 있을 때 ST16 | ["PENDING","DISPOSED"] | none; supplied by authorized writer | `DISPOSED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (cleanup_state IN ('PENDING', 'DISPOSED')) |
| cleanup_evidence_id | uuid | nullable_or_conditional; required if DISPOSED | 실제 폐기 증거 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000023` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: access_id
- UNIQUE (owner_id, access_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL)
- CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE')
- UNIQUE (owner_id, environment, platform_id, context_key, generation)

인덱스: access_contexts_cleanup_idx owner_id, expires_at — expired/pending cleanup checks.

## command_records

- 역할·의미: 내부 변경/수락 명령의 단일 재확인 영수증
- 관리 단위: owner × command kind × request key 1건; 반복 발생은 history 별도
- 분리/통합 근거: 내부 쓰기/일괄 수락 영수증·중복 방지의 독립 수명; no duplicate per-work payload
- 생애주기: reserved → committed/rejected → expired minimized; unresolved reservation held
- 보존: provisional 30d receipt contract not global retention; protect unresolved and minimal expiry fence
- 변경/조회/규모 가설: data_volume: Ccmd accepted/rejected/reserved commands requiring independent recovery; auto-save can use last token not receipt per adopted scope; read_profile: exact owner/kind/key lookup; expiry; write_profile: reserve then atomic effect+result; actual retries no duplicate record; occurrence logged separately; change_characteristics: same key different semantics conflict; unknown expiry cannot authorize new write; load_considerations: append and indexed expiry; no full payload duplication; high-frequency draft receipt omission conditional

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| command_id | uuid | required | 안정 명령 영수증 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000017` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| owner_id | uuid | required | 검증 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| command_kind | text | required | 정확 내부 명령 종류 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `COMMIT_LESSON` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(command_kind) <> '') |
| request_key | text | required | 호출자 멱등 키 | new route lowercase UUID; legacy nonempty key only where compatible; not auth secret | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000014` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(request_key) <> '') |
| request_digest | text | nullable_or_conditional; required except expired minimized record | 정규 요청 의미 digest | 64 lowercase hex; exact action/scope/base/input | none; supplied by authorized writer | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (request_digest ~ '^[0-9a-f]{64}$'); CHECK (btrim(request_digest) <> '') |
| state | text | required | 영수증 처리/만료 기술 상태 | ["reserved","committed","rejected","expired"] | none; supplied by authorized writer | `committed` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (state IN ('reserved', 'committed', 'rejected', 'expired')) |
| target_scope | jsonb | nullable_or_conditional; expired minimized record has no active scope | 명령 대상과 범위 | object; schema command_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"lesson_id":"00000000-0000-4000-8000-000000000002","action":"COMMIT_LESSON"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(target_scope) = 'object') |
| receipt | jsonb | nullable_or_conditional; required committed/rejected; absent reserved/expired | 확정·거절 결과 최소 근거/정확 참조 | object; schema receipt; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"verdict":"COMMITTED","lesson_id":"00000000-0000-4000-8000-000000000002","latest_change_no":1,"evidence_id":"00000000-0000-4000-8000-000000000024"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(receipt) = 'object') |
| created_at | timestamptz | required | 처리 시작 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| confirmed_at | timestamptz | nullable_or_conditional | 명령 결과 확정 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| expires_at | timestamptz | nullable_or_conditional; reserved null; terminal expiry per adopted policy; R02 30d provisional, no final duration asserted | 승인된 영수증 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: command_id
- UNIQUE (owner_id, command_kind, request_key)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK ((state IN ('committed','rejected')) = (receipt IS NOT NULL))
- CHECK ((state = 'reserved') = (confirmed_at IS NULL))
- CHECK ((state = 'expired') = (request_digest IS NULL))
- CHECK (state <> 'expired' OR target_scope IS NULL)
- CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))

인덱스: command_records_expiry_idx expires_at — eligible receipt expiry sweep.

## history

- 역할·의미: 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완
- 관리 단위: 독립 기록 사건/관측/판정/기회 1건, append-only 중 정상 처리
- 분리/통합 근거: reuse existing history as independent durable log; do not add operation_records duplicate; covers non-work and ownerless records
- 생애주기: append immutable fact → later correction/resolution event → purpose-limited controlled minimize/purge
- 보존: H04/H05 policy/authorization/backup pending; preserve needed evidence across active data/receipt deletion
- 변경/조회/규모 가설: data_volume: H sum intake + outcomes + necessary evidence + incident/measurement; grows with events and retention; read_profile: exact proof ID, authorized owner/kind/time, incident and occurrence correlation lookup; write_profile: append-dominant; controlled minimize/purge only, not ordinary UPDATE; change_characteristics: no parent FK cascade; business atomic evidence vs pre-effect fence; independent missingness; load_considerations: log volume/WAL/index retention cost; typed correlation expression index only when actual query warrants

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | 기본/생성 | Sample | 변경/제약 |
|---|---|---|---|---|---|---|---|
| record_id | uuid | required | 불변 기록 이벤트 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | insert once; same ID same content idempotent; table/writer constraint |
| scope_kind | text | required | 소유/서비스/미확정 주체 범위 | ["OWNER","SERVICE","PRE_ACCOUNT"] | none; supplied by authorized writer | `OWNER` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT')) |
| owner_ref | uuid | nullable_or_conditional; OWNER requires; service/pre-account null; pseudonym not anonymity | 최소 opaque 소유 식별; active account FK 아님 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| record_kind | text | required | 형식화 기록 종류 | ["INTAKE","COMMAND","PREPARATION","APPROVAL","ACCEPTANCE","ATTEMPT","QUERY","OBSERVATION","JUDGMENT","ERROR","INCIDENT","ACTION","MEASUREMENT","CLEANUP","RETENTION","BINDING","ACCESS","IDENTITY","MUTATION","RESPONSE","EFFECT","OPPORTUNITY","CONSENT"] | none; supplied by authorized writer | `OBSERVATION` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (record_kind IN ('INTAKE', 'COMMAND', 'PREPARATION', 'APPROVAL', 'ACCEPTANCE', 'ATTEMPT', 'QUERY', 'OBSERVATION', 'JUDGMENT', 'ERROR', 'INCIDENT', 'ACTION', 'MEASUREMENT', 'CLEANUP', 'RETENTION', 'BINDING', 'ACCESS', 'IDENTITY', 'MUTATION', 'RESPONSE', 'EFFECT', 'OPPORTUNITY', 'CONSENT')) |
| occurred_at | timestamptz | nullable_or_conditional | 검증 사건/관측 시각; 불명 null | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:03:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| recorded_at | timestamptz | required | 서버 기록 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |
| source | jsonb | required | 출처 종류·컴포넌트·근거 수준·revision | object; schema record_source; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"kind":"MOCK","component":"fixture","revision":"v1"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(source) = 'object') |
| scope | jsonb | required | 정확 영향 대상의 비민감 안정 참조 | object; schema record_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"lesson_id":"00000000-0000-4000-8000-000000000002","target_id":"00000000-0000-4000-8000-000000000005","work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007","path":"/listing/title"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| correlation | jsonb | required | 요청 발생/업무/시도/효과/증거/사건/독립 기회 연결 | object; schema correlation; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"occurrence_id":"00000000-0000-4000-8000-000000000015","attempt_id":"00000000-0000-4000-8000-000000000009"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(correlation) = 'object') |
| facts | jsonb | required | 종류별 최소 허용된 관측/판정/계측 사실 | object; schema record_facts; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"applicability":"APPLICABLE","verdict":"PRESENT","field_key":"obs.title","value":"보컬 레슨","order_ref":"mock-observation-1","query_result":"RETURNED"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(facts) = 'object') |
| proof_ids | uuid[] | required | 적격 불변 history 증거 참조 배열 | UUID array; no null/duplicates/cycles; compatible exact scope; transaction validation | ARRAY[]::uuid[] | `["00000000-0000-4000-8000-000000000030","00000000-0000-4000-8000-000000000022"]` | immutable after insert except approved minimization/purge; table/writer constraint |
| retention_class | text | required | 보존 목적 분류 | ["COMMAND","WORK_EVIDENCE","SECURITY","OPERATIONS","MEASUREMENT","CLEANUP"] | none; supplied by authorized writer | `WORK_EVIDENCE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (retention_class IN ('COMMAND', 'WORK_EVIDENCE', 'SECURITY', 'OPERATIONS', 'MEASUREMENT', 'CLEANUP')) |
| retention_policy_ref | text | required | 보존 정책 권위/버전 또는 명시 HOLD | approved policy ref or explicit HOLD; no invented period | none; supplied by authorized writer | `H04-PENDING` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(retention_policy_ref) <> '') |
| retention_until | timestamptz | nullable_or_conditional; nullable if unresolved approved policy/hold; not indefinite license | 정해진 보존 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/writer constraint |

PK: record_id
- CHECK ((scope_kind = 'OWNER') = (owner_ref IS NOT NULL))

인덱스: history_owner_time_idx owner_ref, recorded_at DESC, record_id — authorized owner time-range retrieval; history_kind_time_idx record_kind, recorded_at DESC, record_id — restricted operations and retention-scope query; history_retention_idx retention_until — eligible expiry candidates; dependent proof still protected.


## 원자 처리 및 제약

- All owner-scoped references are checked server-side from authenticated principal; owner cannot be user-selected. Composite FK where relational; JSON references/proof IDs validated in same guarded transaction, not PostgreSQL FK.
- Internal writes lock owner row first then exact lesson/request/material/receipt scope in stable order. External canonical locks acquired before owner rows where both needed, deterministic canonical account sorted order; avoid acquiring canonical lock after owner lock. Global canonical lock across old owner links/claims; no DB lock across browser IO. Actual lock protocol test pending.
- Exact effect reservation before external boundary, durable claim fence and unknown evidence; no actual external execution. Canonical identity namespace and exact parent/NEW/claim overlap proof required.
- Atomic explicit commit checks expected draft generation and base latest change; preserve APPLIED; close or retain DRAFT by adopted exact save contract, currently R02 closed-on-success candidate; no-change 422 candidate; last-save-token recovery without repeated draft receipt candidate.
- All history writes typed, allowlisted and append-only in normal role, transactional effect evidence or durable outbox; no active parent FK cascade. Separate privileged retention path required. Service incidents/intake possible without account. Unknown/missing explicit. Real monitoring/evaluation HOLD.
- SQL constraints shown are structural subset. Cross-row JSON schemas, scope/permission, immutability, cycles, claim predicate, access context generation, history proof/retention and command identity enforced by restricted transaction gateway; implementation and database privilege proof pending.
- All mutable work patches use current locked row and exact goal/effect paths. Global canonical account lock keys acquired in deterministic order before owner/work locks; query all relevant active/unresolved claims including inactive prior owner rows, parent/child/NEW slot/quota. Do not filter by current owner alone. Exact predicate and performance pending real DB tests; no copied claim index as authority.
- History field catalog extends PREPARATION/ACCEPTANCE/QUERY/ACCESS; independent occurrence/manifest/measurement/incident/cleanup. Business state transition + required evidence atomic, external pre-effect fence durable; no log-only current state.
- works acceptance: accepted_inputs keys = selection ACCEPTED keys = current_state keys; immutable selection and exact plan/values/consent; goal effect state keys correspond to effect_plan; no accepted_at duplication; material refs derived from actual input paths; read route separate V12 from V03 target. Exact canonical approval covers actual affected plan, binding guard, values and shared effects.
- Access scope contains exact (work_id,goal_id) pairs, not independent ID sets. Identity proof, generation, account/platform/environment and expiry required before effects; cleanup proof independent. Pending cleanup blocks purge.
- history records distinguish actual request occurrences, response delivery, independent opportunity, identity, effect, judgment and cleanup; per-kind scope/proof typed and purpose-limited; never duplicate full input or raw secret payload.
- Physical candidate bigint values exposed as JSON numeric fields must be lossless (safe integer max 9007199254740991); counter exhaustion requires explicit new contract, never wrap. Existing WIRE adoption remains HOLD.
- APPLIED exact target UUID -> facts[canonical JSON Pointer][catalog field key]; known fact proof must match owner, target, path, key, value and qualified observation; no stale arrival implies newer observation.

## HOLD

- H4/H5 external API pair and no-op/auto-save contract final adoption unresolved; do not change existing WIRE
- actual external identity/support/permissions, quota and claims semantics, SNS reuse, local recovery conditional
- retention period, legal basis, log access and purge/backup; no actual telemetry/user evaluation activation
- DDL actual PostgreSQL parse/execute, JSONB constraints, permissions, lock contention, performance, migration, IF ACK NOT_RUN
- All 243 research groups mapped at group level; native rule/validator and concrete payload per provider still unverified
- Candidate schema typed; actual CHECK/trigger/writer gateway, production credentials, full proof retention and migration not implemented
