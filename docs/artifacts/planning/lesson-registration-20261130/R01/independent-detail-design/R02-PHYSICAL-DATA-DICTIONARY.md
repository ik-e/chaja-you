# R02 통합 후보 — 물리 테이블·필드 사전 v0.1

- 기준: 승인된 D01~D12, 단일 레슨 행 A안, R02 기존 상세의 보호 계약. 비교 설계 후보이며 main/제품 DDL 반영 아님.
- [정형 사전](r02-physical-data-dictionary.json) · [DDL 후보](r02-physical-schema.sql)
- 12 relation candidate = retain R02 independent request/target/access/attempt/effect/history contracts; merge sources/source_revisions/source_edits and APPLIED into lessons, no operation_records duplicate. No final count; no blanket revision adoption; identifiers are internal change/guard purposes.
- JSONB 세부 구조는 후속 companion에서 전수 정의한다. 현재 sample은 합성 설명값, 실제 외부 정보 아님.

## 물리 관계

```mermaid
erDiagram
 ACCOUNTS ||--o{ LESSONS : owns
 ACCOUNTS ||--o{ MATERIALS : owns
 ACCOUNTS ||--o{ EXTERNAL_ACCOUNTS : owns
 EXTERNAL_ACCOUNTS ||--o{ EXTERNAL_TARGETS : verifies
 LESSONS o|--o{ EXTERNAL_TARGETS : exclusive_binding
 ACCOUNTS ||--o{ WORK_REQUESTS : owns
 LESSONS o|--o{ WORK_REQUESTS : context
 WORK_REQUESTS ||--o{ WORK_ITEMS : selects
 EXTERNAL_TARGETS o|--o{ WORK_ITEMS : verified_target
 WORK_ITEMS o|--o{ ACCESS_CONTEXTS : scope
 WORK_ITEMS o|--o{ ATTEMPTS : context
 ACCESS_CONTEXTS o|--o{ ATTEMPTS : access
 WORK_ITEMS ||--o{ EFFECTS : effects
 ATTEMPTS o|--o{ EFFECTS : attempt
 ACCOUNTS ||--o{ COMMAND_RECORDS : commands
 HISTORY {
 uuid record_id PK
 text scope_kind
 uuid owner_ref
 text record_kind
 jsonb facts
 }
```

history 및 JSONB 참조는 실제 FK와 구별한다. 활성 레슨/계정/업무의 삭제가 필요한 history를 cascade하지 않도록 history에는 활성 FK를 두지 않는다. 자료 사용처와 공유 대상 관계는 JSONB 정확 논리 참조 후보이며 보호/성능 검증 실패 시 관계 분리 재검토.

## accounts

- 역할·의미: 자체 이용 계정 식별·소유·권리 제한
- 한 행: 검증된 자체 계정 1개
- 분리 근거: 계정 자체 독립 생애주기 및 소유 FK 필요
- 생애주기: verified create → active → deleting → deleted; actual rights loss restricts immediately
- 보존: no unnecessary authentication identifiers after purpose ends; safe references and legal H04
- 규모/읽기/쓰기/변경/부하 가설: data_volume: A active + purpose-limited anchors; read_profile: every authenticated transaction uses PK; list only own; write_profile: rare account/settings/gate/lifecycle changes; change_characteristics: stable identity; short owner lock for own-data changes; load_considerations: avoid lock across external IO; measure same-owner concurrency.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| account_id | uuid | required | 안정 자체 계정 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; first verified account creation; table/gateway contract |
| issuer | text | required | 자체 인증 발급자 식별 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-auth` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(issuer) <> '') |
| subject | text | required | 발급자가 확인한 자체 인증 주체; 원문 비밀번호 아님 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-subject-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(subject) <> '') |
| lifecycle | text | required | 자체 계정 생애주기(ST11) | ["ACTIVE","DELETING","DELETED"] | none; supplied by authorized writer | `ACTIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')) |
| settings | jsonb | required; empty object means no explicit settings | 승인된 이용 설정만 | object; schema settings; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"schema_version":1}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(settings) = 'object') |
| deletion_gate | jsonb | nullable_or_conditional; present only when active restriction required | 삭제 수락 전 정확한 충돌 범위 제한·근거 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(deletion_gate) = 'object') |
| created_at | timestamptz | required | 계정 식별 확정 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | immutable; table/gateway contract |

PK: account_id

- UNIQUE (issuer, subject)

인덱스: PK/UNIQUE 외 선결정 없음.

## lessons

- 역할·의미: 레슨별 독립 통합 입력과 편집본·최신본·반영본
- 한 행: 레슨 1개, 저장본은 각 최대 1개
- 분리 근거: D12 A selected; no separate copy/profile/version tables
- 생애주기: first valid save → active even empty copies; explicit delete distinct from draft discard
- 보존: active data purge by scope, protect accepted inputs and history independently; H04
- 규모/읽기/쓰기/변경/부하 가설: data_volume: L total lessons; max 3 current copies; JSON text bytes = sum of current body + metadata; read_profile: list narrow projection; detail by owner/id; exact path reverse queries only when required; write_profile: autosave high, explicit commit and readback occasional; no history body accumulation; change_characteristics: DRAFT/LATEST/APPLIED same row lock; patch only respective paths; draft generation and latest change independently checked; load_considerations: JSONB rewrite/TOAST/WAL, list projection, row lock wait; compare separate columns same row if measured material.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lesson_id | uuid | required | 첫 유효 저장 시 확보하는 안정 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | immutable; remains when copies empty; table/gateway contract |
| owner_id | uuid | required | 자체 계정 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; server-derived; table/gateway contract |
| lifecycle | text | required | 레슨 생애주기(ST12) | ["ACTIVE","DELETING","DELETED"] | none; supplied by authorized writer | `ACTIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')) |
| copies | jsonb | required | 종류별 독립 JSONB; absent key != present empty object | object; schema lesson_copies; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"DRAFT":{"content":{"schema_version":1,"common":{"instructor":{"display_name":"예시 강사"},"lesson":{"title":"보컬 레슨","price":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"materials":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-01T09:05:00Z"},"LATEST":{"content":{"schema_version":1,"common":{"instructor":{"display_name":"예시 강사"},"lesson":{"title":"보컬 레슨","price":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"materials":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]},"overrides":{}},"confirmed_at":"2026-12-01T09:00:00Z"},"APPLIED":{"targets":{"00000000-0000-4000-8000-000000000005":{"facts":{"lesson.title":{"last_confirmed":{"verdict":"PRESENT","value":"보컬 레슨","evidence_id":"00000000-0000-4000-8000-000000000011","confirmed_at":"2026-12-01T09:00:00Z"}}}}}}}` | owner save DRAFT; explicit commit LATEST; exact confirmed observation APPLIED; patch current locked row, never whole stale document; CHECK ((copies - ARRAY['DRAFT','LATEST','APPLIED']::text[]) = '{}'::jsonb); CHECK (NOT (copies ? 'DRAFT') OR jsonb_typeof(copies->'DRAFT') = 'object'); CHECK (NOT (copies ? 'LATEST') OR jsonb_typeof(copies->'LATEST') = 'object'); CHECK (NOT (copies ? 'APPLIED') OR jsonb_typeof(copies->'APPLIED') = 'object'); CHECK (jsonb_typeof(copies) = 'object') |
| draft_generation | bigint | required | 편집본 CAS 세대; 삭제/재생성 시에도 증가 | integer 0..9223372036854775807; increment only, never wrap | 0 | `2` | rotate on actual draft write/discard; not on repeat/no-op; CHECK (draft_generation >= 0) |
| last_save_token | uuid | nullable_or_conditional; present for last successful open-draft write; clear on discard/commit as agreed; legacy null | 최근 실제 편집 저장 요청 식별; 영수증과 구별 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000013` | same transaction with draft content/generation; table/gateway contract |
| latest_change_no | bigint | required | 최신본 변경 식별 번호; 과거 본문 버전 테이블 아님 | integer 0..9223372036854775807; increment only, never wrap | 0 | `1` | increment on actual explicit latest change; no wrap; exact API exposure HOLD; CHECK (latest_change_no >= 0) |
| shared_target_links | jsonb | required | 정확 확인된 공유 외부 프로필 관계만; 개별 등록물 정본은 external_targets.lesson_id | object; schema shared_links; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{}` | verified explicit relation/guard update; no inference by title; CHECK (jsonb_typeof(shared_target_links) = 'object') |
| deletion_gate | jsonb | nullable_or_conditional | 수락 전 충돌 제한 및 정리 근거 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(deletion_gate) = 'object') |
| updated_at | timestamptz | required | 최근 실제 레슨 데이터 변경(전체) | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:05:00Z` | actual scoped update only; not CAS; table/gateway contract |

PK: lesson_id

- UNIQUE (owner_id, lesson_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK (NOT (copies ? 'LATEST') OR latest_change_no > 0)
- CHECK (last_save_token IS NULL OR copies ? 'DRAFT')

인덱스: lessons_owner_updated_idx (owner_id, updated_at DESC, lesson_id) owner-scoped active list and stable paging.

## materials

- 역할·의미: 불변 내부 자료 객체와 권리/파기 예약
- 한 행: 계정 소유의 불변 파일 1개; 외부 URL은 별도 typed ref 가능
- 분리 근거: 자료의 파일 수명 및 재사용을 레슨과 구별; 파일 중복 금지 강제 아님
- 생애주기: available → retiring reservation → verified disposed; unknown stays retiring
- 보존: valid reference/approved input protected; actual blob and backup cleanup separately verified
- 규모/읽기/쓰기/변경/부하 가설: data_volume: M current/retained immutable files, binary outside DB; read_profile: exact ref and owner digest lookup; reference reverse query at retirement; write_profile: create and rights/cleanup rare; bytes not overwritten; change_characteristics: immutable bytes; same-owner transaction gate protects reference/retirement; load_considerations: object-store capacity separate from DB; JSON reference scan and rights enforcement.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| material_id | uuid | required | 불변 자료 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000003` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 자료 소유 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/gateway contract |
| blob_ref | text | required | 비공개 객체 저장소 locator; 서명 URL/비밀 제외 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `objects/synthetic-3` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(blob_ref) <> '') |
| digest | text | required | 불변 바이트 SHA-256 | 64 lowercase hex; verified from bytes | none; supplied by authorized writer | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | immutable; CHECK (digest ~ '^[0-9a-f]{64}$'); CHECK (btrim(digest) <> '') |
| media_type | text | required | 실제 확인 MIME type | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `image/png` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(media_type) <> '') |
| size_bytes | bigint | required | 파일 바이트 수 | integer 0..9223372036854775807; increment only, never wrap | none; supplied by authorized writer | `120000` | immutable; actual upload limits per rule; CHECK (size_bytes >= 0) |
| media_meta | jsonb | required | 자료 규격·권리·공개/증빙 목적 | object; schema media_meta; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"width":652,"height":488,"rights_state":"NEEDS_CONFIRMATION"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(media_meta) = 'object') |
| storage_state | text | required | 실제 파기 관리 기술 상태 | ["AVAILABLE","RETIRING","DISPOSED"] | none; supplied by authorized writer | `AVAILABLE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED')) |
| cleanup | jsonb | nullable_or_conditional | 정리 예약/완료/불명 근거 | object; schema cleanup; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(cleanup) = 'object') |
| created_at | timestamptz | required | 자료 등록 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: material_id

- UNIQUE (owner_id, material_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)

인덱스: materials_owner_digest_idx (owner_id, digest) within-owner reuse lookup; no cross-owner exposure.

## external_accounts

- 역할·의미: 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별
- 한 행: 소유 계정 × 환경 × 플랫폼 × namespace × 검증 외부 계정 1개
- 분리 근거: 정규 계정/연결 독립과 global fence; no credential/session payload
- 생애주기: verified link/unlink/relink guarded; actual external feature remains HOLD
- 보존: retain minimal inactive anchors while unknown effects/claims or proof needed; no raw secrets
- 규모/읽기/쓰기/변경/부하 가설: data_volume: E verified owner-account anchors, current + necessary inactive; read_profile: owner list, exact canonical lookup across owners for fence; write_profile: rare connect/disconnect; critical rights changes; change_characteristics: canonical key lock independent of owner; old anchors not auto-deleted; load_considerations: partial uniqueness and cross-owner claim lookup under stable canonical lock.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| external_account_id | uuid | required | 소유별 외부 계정 anchor ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/gateway contract |
| platform_id | text | required | 플랫폼 조사 식별자 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | none; supplied by authorized writer | `PL01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')) |
| environment | text | required | 실행/관측 환경 구분 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| identity_namespace | text | required | 플랫폼·환경에 맞는 검증 계정 namespace | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-account-v1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(identity_namespace) <> '') |
| native_account_key | text | required | 검증한 외부 고유 식별값; 표시명 아님 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-account-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(native_account_key) <> '') |
| link_state | text | required | 관리 연결(ST14); 접근 권한 자체 아님 | ["LINKED","UNLINKED"] | none; supplied by authorized writer | `LINKED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (link_state IN ('LINKED', 'UNLINKED')) |
| identity_evidence_id | uuid | required | 검증된 정확 identity evidence history ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| access_restriction | jsonb | nullable_or_conditional | 권리 상실/정리 범위 | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(access_restriction) = 'object') |
| updated_at | timestamptz | required | 최근 연결/권리 변경 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: external_account_id

- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- UNIQUE (owner_id, external_account_id)
- UNIQUE (owner_id, environment, platform_id, identity_namespace, native_account_key)

인덱스: external_accounts_canonical_active_uq (environment, platform_id, identity_namespace, native_account_key) same canonical account active link at most one owner; conditional policy, current candidate; external_accounts_canonical_idx (environment, platform_id, identity_namespace, native_account_key) all previous owner anchors including unresolved effects.

## external_targets

- 역할·의미: 정확 외부 대상과 개별 레슨 관리 연결 정본
- 한 행: 검증 owner-specific 외부 계정 내 정확 대상 1개
- 분리 근거: 정확 외부 식별/관계·공유 영향/업무 참조. 프로필 본문 레슨별 보존
- 생애주기: verified anchor creation; binding independent of external existence and APPLIED
- 보존: do not purge while proof/claim/retained linkage needs identity
- 규모/읽기/쓰기/변경/부하 가설: data_volume: T verified identities; no external content copy here; read_profile: exact identity/parent/binding; reverse lookup by lesson; write_profile: rare verified create/binding; late completion protected; change_characteristics: shared impact separately verified; no implicit multi-lesson exclusive binding; load_considerations: canonical namespace and binding CAS; parent traversal, cycle test.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| target_id | uuid | required | 검증 대상 anchor | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000005` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | immutable; table/gateway contract |
| external_account_id | uuid | required | 정확 검증 외부 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | immutable; table/gateway contract |
| kind | text | required | 외부 대상 종류 V06 | ["PRODUCT","CLASS","SERVICE_RELATION","FIELD_RELATION","PROFILE","POST","CHILD_ITEM"] | none; supplied by authorized writer | `PRODUCT` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (kind IN ('PRODUCT', 'CLASS', 'SERVICE_RELATION', 'FIELD_RELATION', 'PROFILE', 'POST', 'CHILD_ITEM')) |
| identity_namespace | text | required | 대상의 검증 namespace | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-product-v1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(identity_namespace) <> '') |
| native_object_key | text | required | 검증 native 대상 식별; 부모 범위 필요한 경우 namespace 포함 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-product-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(native_object_key) <> '') |
| parent_target_id | uuid | nullable_or_conditional; required when native namespace or rule requires parent; no cycle | 동일 계정의 검증 상위 대상 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| management_scope | text | required | 개별 등록물 또는 계정 공유 대상; 미확인 scope 보류 | ["LESSON_EXCLUSIVE","ACCOUNT_SHARED"] | none; supplied by authorized writer | `LESSON_EXCLUSIVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (management_scope IN ('LESSON_EXCLUSIVE', 'ACCOUNT_SHARED')) |
| lesson_id | uuid | nullable_or_conditional; only LESSON_EXCLUSIVE, null if unlinked; shared profile not exclusive | 개별 등록물의 현재 내부 관리 연결 단일 정본 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | exact binding CAS and event atomic; late result cannot overwrite unlink; table/gateway contract |
| binding_token | uuid | required | 현재 연결 사건 guard; 최초·해제·재연결에서 변화 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000012` | change only actual authorized binding transition; table/gateway contract |
| identity_evidence_id | uuid | required | 정확 identity proof | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: target_id

- UNIQUE (owner_id, target_id)
- UNIQUE (owner_id, external_account_id, target_id)
- UNIQUE (external_account_id, kind, identity_namespace, native_object_key)
- FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, external_account_id, parent_target_id) REFERENCES external_targets(owner_id, external_account_id, target_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
- CHECK (parent_target_id IS NULL OR parent_target_id <> target_id)
- CHECK (management_scope <> 'ACCOUNT_SHARED' OR lesson_id IS NULL)

인덱스: external_targets_lesson_idx (owner_id, lesson_id) exact inverse management lookup.

## work_requests

- 역할·의미: 일괄 선택·승인·수락의 정확 집합 관리
- 한 행: 사용자 요청/일괄 선택 1건; 개별 목표 여러 건 가능
- 분리 근거: 일괄 선택/공통 승인/미수락 목표와 개별 목표 수락 경계 보존
- 생애주기: open selection → optional approval → accepted frozen; no accepted if zero admissible targets
- 보존: preserve necessary approval and chosen/accepted set; no unlimited full lesson body
- 규모/읽기/쓰기/변경/부하 가설: data_volume: R requests; selection and final accepted target set bounded by actual user selection; read_profile: owner request/detail and associated targets; write_profile: create, selection/approval updates before acceptance, frozen once accepted; change_characteristics: one parent locks exact selection and all admitted target guards; load_considerations: batch acceptance and partial dispositions; test parent omission before merging.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| request_id | uuid | required | 요청 집합 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000006` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 요청 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| lesson_id | uuid | nullable_or_conditional; null for legitimate non-lesson request/public inquiry | 레슨 기반 요청의 안정 참조 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000002` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| environment | text | required | 실행 환경 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| selection_change_no | bigint | required | 선택 집합 변경 식별 | integer 0..9223372036854775807; increment only, never wrap | 0 | `1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (selection_change_no >= 0) |
| approval | jsonb | nullable_or_conditional; external mutation acceptance requires exact approval; pure read/internal work no external write approval | 현재 정보/효과 범위 승인 및 정확 목표 집합; 수락 시 고정 | object; schema approval; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"selection_change_no":1,"decision":"APPROVED","work_ids":["00000000-0000-4000-8000-000000000007"],"scope_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","evidence_id":"00000000-0000-4000-8000-000000000011"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(approval) = 'object') |
| created_at | timestamptz | required | 요청 생성 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| accepted_at | timestamptz | nullable_or_conditional | 명령 수락 시각; 미수락 null | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | set once when exact accepted set committed; table/gateway contract |

PK: request_id

- UNIQUE (owner_id, request_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)

인덱스: work_requests_owner_time_idx (owner_id, created_at DESC, request_id) recent requests and paging.

## work_items

- 역할·의미: 개별 목표 준비·수락·실행 결과
- 한 행: 요청 안에서 독립 선택한 목표 1개
- 분리 근거: 개별 목표의 독립 수명, 부분 성공 및 조회; request parent retained pending test
- 생애주기: preparing → accepted → executing/verifying → ended; held/excluded not execution failure
- 보존: keep minimum accepted input and evidence; no past complete lesson versions
- 규모/읽기/쓰기/변경/부하 가설: data_volume: G goals per request, retained by purpose; accepted payload bounded by actual affected values; read_profile: goal result list, preparation and exact target lookup; write_profile: bursty preparation/acceptance/phase/goal judgment; no append event arrays; change_characteristics: freeze input; phase independent of observation; material change only invalidates affected preparation; load_considerations: avoid rewriting accepted input with every attempt; independent effects/history tables.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| work_id | uuid | required | 정확 개별 목표 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000007` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 요청 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| request_id | uuid | required | 부모 요청 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000006` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| platform_id | text | required | 선택 플랫폼 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | none; supplied by authorized writer | `PL01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')) |
| goal_key | text | required | 공통 세부 목표/조건부 직접 업무 식별 | approved goal catalog (34 current external templates HOLD) or explicit internal/conditional goal reference; no invented activation | none; supplied by authorized writer | `PL01-Q01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(goal_key) <> '') |
| operation | text | required | 업무 종류 V07 | ["REGISTER","UPDATE","DELETE","READ"] | none; supplied by authorized writer | `READ` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (operation IN ('REGISTER', 'UPDATE', 'DELETE', 'READ')) |
| external_account_id | uuid | nullable_or_conditional; required when verified management route needs it; public read may be null | 검증 외부 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| target_id | uuid | nullable_or_conditional; null for NEW or unbound PUBLIC; no guessed native ID | 검증 기존 대상 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000005` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| target_spec | jsonb | required | 정확 기존/신규/공개 읽기 지정 | object; schema target_spec; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing","operation":"READ"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(target_spec) = 'object') |
| disposition | text | required | 선택 처분; 수락하지 않은 목표도 구별 | ["SELECTED","HELD","EXCLUDED","ACCEPTED"] | none; supplied by authorized writer | `ACCEPTED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (disposition IN ('SELECTED', 'HELD', 'EXCLUDED', 'ACCEPTED')) |
| phase | text | required | 개별 목표 처리(ST01) | ["PREPARING","ACCEPTED","EXECUTING","VERIFYING","ENDED"] | none; supplied by authorized writer | `ENDED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (phase IN ('PREPARING', 'ACCEPTED', 'EXECUTING', 'VERIFYING', 'ENDED')) |
| preparation | jsonb | nullable_or_conditional; retain only needed for current preparation/resume; fixed accepted input authoritative after accept | 현재 업무 준비값과 검증·이슈·승인 전 근거 | object; schema preparation; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(preparation) = 'object') |
| accepted_input | jsonb | nullable_or_conditional; required if accepted; never mutable with lesson changes | 수락 시 실제 입력·자료·규칙·범위 동결 | object; schema accepted_input; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"rule_ref":"mock:kmong:1","input_change_no":1,"apply_values":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"material_refs":[],"shared_impact":[],"prep_token":"00000000-0000-4000-8000-000000000016","approved_scope_ref":"00000000-0000-4000-8000-000000000011","accepted_at":"2026-12-01T09:05:00Z"}` | immutable after acceptance; controlled retention only; CHECK (jsonb_typeof(accepted_input) = 'object') |
| goal_result | text | nullable_or_conditional; null before accept; after accept required; later judgment append evidence | 수락된 목표 판정 ST03 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | none; supplied by authorized writer | `CONFIRMED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (goal_result IN ('UNDETERMINED', 'CONFIRMED', 'FAILED', 'UNKNOWN', 'NOT_REACHED')) |
| accepted_at | timestamptz | nullable_or_conditional | 개별 목표 수락 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| ended_at | timestamptz | nullable_or_conditional; only ENDED; execution phase remains ended on later observation | 개별 목표 종료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: work_id

- UNIQUE (owner_id, work_id)
- FOREIGN KEY (owner_id, request_id) REFERENCES work_requests(owner_id, request_id)
- FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, external_account_id, target_id) REFERENCES external_targets(owner_id, external_account_id, target_id)
- CHECK (target_id IS NULL OR external_account_id IS NOT NULL)
- CHECK ((disposition = 'ACCEPTED') = (accepted_at IS NOT NULL))
- CHECK ((disposition = 'ACCEPTED') = (accepted_input IS NOT NULL))
- CHECK ((disposition = 'ACCEPTED') = (goal_result IS NOT NULL))
- CHECK ((disposition = 'ACCEPTED') = (phase <> 'PREPARING'))
- CHECK ((phase = 'ENDED') = (ended_at IS NOT NULL))

인덱스: work_items_request_idx (owner_id, request_id) goal list and exact accepted set; work_items_account_idx (external_account_id, phase) canonical account work/claim join.

## access_contexts

- 역할·의미: 접근 문맥 식별·기대/검증 계정·권한·만료·폐기
- 한 행: 인증/접근 문맥의 독립 generation 1개; 비밀 제외
- 분리 근거: 기존 R02 독립 접근 수명·폐기 계약 재사용. actual session in isolated runtime
- 생애주기: metadata allocated → actual session if created → blocked/expired → verified disposal; no implied restoration
- 보존: minimum metadata until cleanup/evidence purpose ends; never credentials/cookies/grants
- 규모/읽기/쓰기/변경/부하 가설: data_volume: C access generations; bounded lifetime except needed cleanup proof; read_profile: current context/gen and expiry; independent cleanup lookup; write_profile: auth, block/expire/dispose independently of work; change_characteristics: old gen never reusable; no durable secret; no browser IO locks; load_considerations: critical CAS and cleanup query separate from work payload.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| access_id | uuid | required | 문맥 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000008` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 자체 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| work_id | uuid | nullable_or_conditional; may be independent authentication/link or scoped multi-work context | 특정 목표 문맥이면 연결 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000007` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| platform_id | text | required | 외부 플랫폼 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | none; supplied by authorized writer | `PL01` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')) |
| environment | text | required | 인증 환경 | ["MOCK","ACTUAL"] | none; supplied by authorized writer | `MOCK` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (environment IN ('MOCK', 'ACTUAL')) |
| context_key | text | required | 안정 논리 접근 문맥 식별 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock-context-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(context_key) <> '') |
| generation | bigint | required | 동일 문맥 generation; 이전 재활성화 금지 | integer 0..9223372036854775807; increment only, never wrap | none; supplied by authorized writer | `1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (generation > 0); CHECK (generation >= 0) |
| expected_account_id | uuid | nullable_or_conditional; nullable before identity known | 사용자가 지정한 기대 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| verified_account_id | uuid | nullable_or_conditional; required for management effects; match expected if given | 독립 검증한 실제 계정 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000004` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| scope | jsonb | required | 접근 목적/허용 목표·대상·기간·동의 범위 | object; schema access_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"purpose":"MANAGEMENT_READ","work_ids":["00000000-0000-4000-8000-000000000007"],"target_ids":["00000000-0000-4000-8000-000000000005"],"sharing_consent":false}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| session_usage | text | nullable_or_conditional; null if no session created | 실제 생성 세션의 사용 가능성 ST15 | ["USABLE","UNUSABLE"] | none; supplied by authorized writer | `UNUSABLE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (session_usage IN ('USABLE', 'UNUSABLE')) |
| expires_at | timestamptz | required | 접근 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| blocked_at | timestamptz | nullable_or_conditional | 사용 차단 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| cleanup_state | text | nullable_or_conditional; null if no cleanup required; not inferred from block | 폐기 의무가 있을 때 ST16 | ["PENDING","DISPOSED"] | none; supplied by authorized writer | `DISPOSED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (cleanup_state IN ('PENDING', 'DISPOSED')) |
| cleanup_evidence_id | uuid | nullable_or_conditional; required if DISPOSED | 실제 폐기 증거 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: access_id

- UNIQUE (owner_id, access_id)
- UNIQUE (owner_id, context_key, generation)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id)
- FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL)
- CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE')

인덱스: access_contexts_cleanup_idx (owner_id, expires_at) expired/pending cleanup checks.

## attempts

- 역할·의미: 개별 읽기/쓰기 호출 의도 및 실제 시작·응답 근거
- 한 행: 독립 호출 시도 1건; 한 시도가 여러 효과를 수행 가능
- 분리 근거: 독립 읽기/쓰기 호출 및 복수 효과 연결; R02 상세 계약 유지 후보
- 생애주기: reserve→start once→end or unknown evidence; no effect success inference
- 보존: purpose-limited attempts and proof; no raw browser payload
- 규모/읽기/쓰기/변경/부하 가설: data_volume: sum of authorized read/write attempts, including failed/unknown; read_profile: lookup by work/access and exact purpose; write_profile: append/reserve/start/end small row; readback separate attempt; change_characteristics: start only once, no automatic external retry; evidence response separate; load_considerations: bursty append/update; stable index; compare nested only if independent lookup and guards hold.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| attempt_id | uuid | required | 안정 호출 시도 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000009` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| work_id | uuid | nullable_or_conditional; optional incidental query; write requires accepted work | 관련 수락 목표 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000007` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| access_id | uuid | nullable_or_conditional; public/internal read may not require external session | 검증 접근 문맥 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000008` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| kind | text | required | 호출 종류 | ["READ","WRITE"] | none; supplied by authorized writer | `READ` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (kind IN ('READ', 'WRITE')) |
| purpose_key | text | required | 정확 조회·쓰기 목적/근거 분류 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `MANAGEMENT_READ` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(purpose_key) <> '') |
| scope | jsonb | required | 정확 대상/효과/조회 범위 | object; schema target_spec; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing","operation":"READ"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| sequence_no | bigint | required | 동일 실행/조회 문맥 내 순서 번호 | integer 0..9223372036854775807; increment only, never wrap | none; supplied by authorized writer | `1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (sequence_no > 0); CHECK (sequence_no >= 0) |
| dispatch_state | text | required | 내부 실행 경계 기술 상태 | ["RESERVED","STARTED","ENDED"] | none; supplied by authorized writer | `ENDED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (dispatch_state IN ('RESERVED', 'STARTED', 'ENDED')) |
| attempt_verdict | text | required | 효과/조회 실행 시도 여부 ST02 | ["NOT_ATTEMPTED","ATTEMPTED","UNKNOWN"] | none; supplied by authorized writer | `ATTEMPTED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (attempt_verdict IN ('NOT_ATTEMPTED', 'ATTEMPTED', 'UNKNOWN')) |
| query_result | text | nullable_or_conditional; read only, independent of observed fact | 조회 처리 결과 ST04 | ["UNDETERMINED","RETURNED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"] | none; supplied by authorized writer | `RETURNED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (query_result IN ('UNDETERMINED', 'RETURNED', 'BLOCKED', 'ERROR', 'UNKNOWN', 'NOT_REACHED')) |
| requested_at | timestamptz | required | 호출 의도 기록 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| started_at | timestamptz | nullable_or_conditional | 실제 시작 확인 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| finished_at | timestamptz | nullable_or_conditional | 호출 종료 확인 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| response_evidence_id | uuid | nullable_or_conditional; no response is explicit unknown, not success | 외부 응답/조회 처리 증거 history ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: attempt_id

- UNIQUE (owner_id, attempt_id)
- UNIQUE (owner_id, work_id, attempt_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id)
- FOREIGN KEY (owner_id, access_id) REFERENCES access_contexts(owner_id, access_id)
- CHECK (kind <> 'WRITE' OR (work_id IS NOT NULL AND access_id IS NOT NULL))
- CHECK (kind = 'READ' OR query_result IS NULL)
- CHECK (finished_at IS NULL OR dispatch_state = 'ENDED')

인덱스: attempts_work_idx (owner_id, work_id, sequence_no) ordered attempt/evidence lookup.

## effects

- 역할·의미: 개별 외부 효과의 승인 의도·경합 claim·판정
- 한 행: 수락 목표의 정확한 논리 효과 단위 1개
- 분리 근거: 독립 효과와 claim의 전역 경합/지속 불명·여러 시도 구별; R02 유지 후보
- 생애주기: reserve before external IO; execution start; independent evidence; unresolved blocks; release only proven safe
- 보존: unresolved/contested effects protect minimal identity/proof until resolved; actual retention H04
- 규모/읽기/쓰기/변경/부하 가설: data_volume: sum exact required effects, may exceed attempts; unresolved kept until safe; read_profile: canonical account global active/unresolved claim query; write_profile: reserve/active/judgment/resolve with short canonical lock; evidence appended separately; change_characteristics: all conflicting claims acquired atomically; no write repeat if unknown; prior-owner fence; load_considerations: test parent/child/new slot, quotas, exact namespace; JSON claim predicate and index cost.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| effect_id | uuid | required | 정확 효과 단위 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000010` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| work_id | uuid | required | 수락 목표 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000007` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| attempt_id | uuid | nullable_or_conditional; before attempt absent; same work required | 실제 관련 쓰기 시도 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| prior_effect_id | uuid | nullable_or_conditional; only exact predecessor when necessary | 관련 선행 효과 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| effect_kind | text | required | 외부 효과 종류 V11 | ["CREATE","ADD_RELATION","SAVE","SUBMIT","WITHDRAW","PUBLISH","BUMP","DELETE","ACTIVATE","SET_PRIMARY","UPLOAD"] | none; supplied by authorized writer | `SAVE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (effect_kind IN ('CREATE', 'ADD_RELATION', 'SAVE', 'SUBMIT', 'WITHDRAW', 'PUBLISH', 'BUMP', 'DELETE', 'ACTIVATE', 'SET_PRIMARY', 'UPLOAD')) |
| logical_effect_key | text | required | 동일 목표 내 정확 효과 식별 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `synthetic-save-1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(logical_effect_key) <> '') |
| rule_ref | text | required | 고정 검증 규칙/효과 계약 참조 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `mock:kmong:1` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(rule_ref) <> '') |
| intent_digest | text | required | 승인 의도 정규 digest | 64 lowercase hex; canonicalization contract | none; supplied by authorized writer | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (intent_digest ~ '^[0-9a-f]{64}$'); CHECK (btrim(intent_digest) <> '') |
| scope | jsonb | required | 정확 계정·대상/신규 slot·부모/필드 scope | object; schema target_spec; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing","operation":"READ"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| claims | jsonb | required | 정규 계정/대상/한도별 경합 범위와 필요한 예약 | object; schema claims; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"items":[{"claim_key":"mock:canonical-account:synthetic-account-1:product:1","kind":"TARGET_SCOPE","scope_path":"/listing"}]}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(claims) = 'object') |
| claim_state | text | required | 경합 예약의 기술적 수명; 결과/실행 상태와 별개 | ["RESERVED","ACTIVE","UNRESOLVED","RELEASED"] | none; supplied by authorized writer | `RELEASED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (claim_state IN ('RESERVED', 'ACTIVE', 'UNRESOLVED', 'RELEASED')) |
| attempt_verdict | text | required | 실행 시도 ST02 | ["NOT_ATTEMPTED","ATTEMPTED","UNKNOWN"] | none; supplied by authorized writer | `NOT_ATTEMPTED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (attempt_verdict IN ('NOT_ATTEMPTED', 'ATTEMPTED', 'UNKNOWN')) |
| effect_verdict | text | required | 개별 효과 판정; 목표 전체 결과와 별개 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | none; supplied by authorized writer | `NOT_REACHED` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (effect_verdict IN ('UNDETERMINED', 'CONFIRMED', 'FAILED', 'UNKNOWN', 'NOT_REACHED')) |
| verdict_evidence_id | uuid | nullable_or_conditional; confirmed/failed/unknown requires appropriate evidence; no observation inferred | 현재 판정 근거 history | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| updated_at | timestamptz | required | 최근 예약/판정 변경 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: effect_id

- UNIQUE (owner_id, effect_id)
- UNIQUE (work_id, logical_effect_key)
- FOREIGN KEY (owner_id, work_id) REFERENCES work_items(owner_id, work_id)
- FOREIGN KEY (owner_id, work_id, attempt_id) REFERENCES attempts(owner_id, work_id, attempt_id)
- FOREIGN KEY (owner_id, prior_effect_id) REFERENCES effects(owner_id, effect_id)
- CHECK (effect_verdict <> 'UNKNOWN' OR claim_state = 'UNRESOLVED')

인덱스: effects_unresolved_idx (work_id, claim_state) active/unknown claim lookup across canonical accounts via work/account join.

## command_records

- 역할·의미: 내부 변경/수락 명령의 단일 재확인 영수증
- 한 행: owner × command kind × request key 1건; 반복 발생은 history 별도
- 분리 근거: 내부 쓰기/일괄 수락 영수증·중복 방지의 독립 수명; no duplicate per-work payload
- 생애주기: reserved → committed/rejected → expired minimized; unresolved reservation held
- 보존: provisional 30d receipt contract not global retention; protect unresolved and minimal expiry fence
- 규모/읽기/쓰기/변경/부하 가설: data_volume: Ccmd accepted/rejected/reserved commands requiring independent recovery; auto-save can use last token not receipt per adopted scope; read_profile: exact owner/kind/key lookup; expiry; write_profile: reserve then atomic effect+result; actual retries no duplicate record; occurrence logged separately; change_characteristics: same key different semantics conflict; unknown expiry cannot authorize new write; load_considerations: append and indexed expiry; no full payload duplication; high-frequency draft receipt omission conditional.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| command_id | uuid | required | 안정 명령 영수증 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000017` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| owner_id | uuid | required | 검증 내부 소유자 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| command_kind | text | required | 정확 내부 명령 종류 | nonempty exact UTF-8 string; normalized only by documented contract | none; supplied by authorized writer | `COMMIT_LESSON` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(command_kind) <> '') |
| request_key | text | required | 호출자 멱등 키 | new route lowercase UUID; legacy nonempty key only where compatible; not auth secret | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000014` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(request_key) <> '') |
| request_digest | text | nullable_or_conditional; required except expired minimized record | 정규 요청 의미 digest | 64 lowercase hex; exact action/scope/base/input | none; supplied by authorized writer | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (request_digest ~ '^[0-9a-f]{64}$'); CHECK (btrim(request_digest) <> '') |
| state | text | required | 영수증 처리/만료 기술 상태 | ["reserved","committed","rejected","expired"] | none; supplied by authorized writer | `committed` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (state IN ('reserved', 'committed', 'rejected', 'expired')) |
| target_scope | jsonb | nullable_or_conditional; expired minimized record has no active scope | 명령 대상과 범위 | object; schema command_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"lesson_id":"00000000-0000-4000-8000-000000000002","action":"COMMIT_LESSON"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(target_scope) = 'object') |
| receipt | jsonb | nullable_or_conditional; required committed/rejected; absent reserved/expired | 확정·거절 결과 최소 근거/정확 참조 | object; schema receipt; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"verdict":"COMMITTED","lesson_id":"00000000-0000-4000-8000-000000000002","latest_change_no":1,"evidence_id":"00000000-0000-4000-8000-000000000011"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(receipt) = 'object') |
| created_at | timestamptz | required | 처리 시작 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| confirmed_at | timestamptz | nullable_or_conditional | 명령 결과 확정 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| expires_at | timestamptz | nullable_or_conditional; reserved null; terminal expiry per adopted policy; R02 30d provisional, no final duration asserted | 승인된 영수증 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: command_id

- UNIQUE (owner_id, command_kind, request_key)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK ((state IN ('committed','rejected')) = (receipt IS NOT NULL))
- CHECK ((state = 'reserved') = (confirmed_at IS NULL))
- CHECK ((state = 'expired') = (request_digest IS NULL))
- CHECK (state <> 'expired' OR target_scope IS NULL)
- CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))

인덱스: command_records_expiry_idx (expires_at) eligible receipt expiry sweep.

## history

- 역할·의미: 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완
- 한 행: 독립 기록 사건/관측/판정/기회 1건, append-only 중 정상 처리
- 분리 근거: reuse existing history as independent durable log; do not add operation_records duplicate; covers non-work and ownerless records
- 생애주기: append immutable fact → later correction/resolution event → purpose-limited controlled minimize/purge
- 보존: H04/H05 policy/authorization/backup pending; preserve needed evidence across active data/receipt deletion
- 규모/읽기/쓰기/변경/부하 가설: data_volume: H sum intake + outcomes + necessary evidence + incident/measurement; grows with events and retention; read_profile: exact proof ID, authorized owner/kind/time, incident and occurrence correlation lookup; write_profile: append-dominant; controlled minimize/purge only, not ordinary UPDATE; change_characteristics: no parent FK cascade; business atomic evidence vs pre-effect fence; independent missingness; load_considerations: log volume/WAL/index retention cost; typed correlation expression index only when actual query warrants.

| 필드 | PostgreSQL 타입 | 필수/조건 | 의미 | 값 범위 | 기본/생성 | Sample | 변경/제약 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| record_id | uuid | required | 불변 기록 이벤트 ID | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000011` | insert once; same ID same content idempotent; table/gateway contract |
| scope_kind | text | required | 소유/서비스/미확정 주체 범위 | ["OWNER","SERVICE","PRE_ACCOUNT"] | none; supplied by authorized writer | `OWNER` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT')) |
| owner_ref | uuid | nullable_or_conditional; OWNER requires; service/pre-account null; pseudonym not anonymity | 최소 opaque 소유 식별; active account FK 아님 | UUID; non-nil; stable exact identifier | none; supplied by authorized writer | `00000000-0000-4000-8000-000000000001` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| record_kind | text | required | 형식화 기록 종류 | ["INTAKE","COMMAND","APPROVAL","ATTEMPT","OBSERVATION","JUDGMENT","ERROR","INCIDENT","ACTION","MEASUREMENT","CLEANUP","RETENTION","BINDING"] | none; supplied by authorized writer | `OBSERVATION` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (record_kind IN ('INTAKE', 'COMMAND', 'APPROVAL', 'ATTEMPT', 'OBSERVATION', 'JUDGMENT', 'ERROR', 'INCIDENT', 'ACTION', 'MEASUREMENT', 'CLEANUP', 'RETENTION', 'BINDING')) |
| occurred_at | timestamptz | nullable_or_conditional | 검증 사건/관측 시각; 불명 null | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `2026-12-01T09:00:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| recorded_at | timestamptz | required | 서버 기록 시각 | finite UTC instant; original event time distinct from ingest time | CURRENT_TIMESTAMP | `2026-12-01T09:05:00Z` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |
| source | jsonb | required | 출처 종류·컴포넌트·근거 수준·revision | object; schema record_source; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"kind":"MOCK","component":"fixture","revision":"v1"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(source) = 'object') |
| scope | jsonb | required | 정확 영향 대상의 비민감 안정 참조 | object; schema record_scope; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"lesson_id":"00000000-0000-4000-8000-000000000002","target_id":"00000000-0000-4000-8000-000000000005","work_id":"00000000-0000-4000-8000-000000000007"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(scope) = 'object') |
| correlation | jsonb | required | 요청 발생/업무/시도/효과/증거/사건/독립 기회 연결 | object; schema correlation; unknown fields rejected unless defined dynamic map | '{}'::jsonb | `{"occurrence_id":"00000000-0000-4000-8000-000000000015","attempt_id":"00000000-0000-4000-8000-000000000009"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(correlation) = 'object') |
| facts | jsonb | required | 종류별 최소 허용된 관측/판정/계측 사실 | object; schema record_facts; unknown fields rejected unless defined dynamic map | none; supplied by authorized writer | `{"applicability":"APPLICABLE","verdict":"PRESENT","field_path":"/lesson/title","value":"보컬 레슨","query_result":"RETURNED"}` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (jsonb_typeof(facts) = 'object') |
| proof_ids | uuid[] | required | 적격 불변 history 증거 참조 배열 | UUID array; no null/duplicates/cycles; compatible exact scope; transaction validation | ARRAY[]::uuid[] | `[]` | immutable after insert except approved minimization/purge; table/gateway contract |
| retention_class | text | required | 보존 목적 분류 | ["COMMAND","WORK_EVIDENCE","SECURITY","OPERATIONS","MEASUREMENT","CLEANUP"] | none; supplied by authorized writer | `WORK_EVIDENCE` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (retention_class IN ('COMMAND', 'WORK_EVIDENCE', 'SECURITY', 'OPERATIONS', 'MEASUREMENT', 'CLEANUP')) |
| retention_policy_ref | text | required | 보존 정책 권위/버전 또는 명시 HOLD | approved policy ref or explicit HOLD; no invented period | none; supplied by authorized writer | `H04-PENDING` | table write contract; immutable identity, otherwise scoped validated transition; CHECK (btrim(retention_policy_ref) <> '') |
| retention_until | timestamptz | nullable_or_conditional; nullable if unresolved approved policy/hold; not indefinite license | 정해진 보존 만료 시각 | finite UTC instant; original event time distinct from ingest time | none; supplied by authorized writer | `null` | table write contract; immutable identity, otherwise scoped validated transition; table/gateway contract |

PK: record_id

- CHECK ((scope_kind = 'OWNER') = (owner_ref IS NOT NULL))

인덱스: history_owner_time_idx (owner_ref, recorded_at DESC, record_id) authorized owner time-range retrieval; history_kind_time_idx (record_kind, recorded_at DESC, record_id) restricted operations and retention-scope query; history_retention_idx (retention_until) eligible expiry candidates; dependent proof still protected.


## 공통 계약 및 HOLD

- All owner-scoped references are checked server-side from authenticated principal; owner cannot be user-selected. Composite FK where relational; JSON references/proof IDs validated in same guarded transaction, not PostgreSQL FK.
- Internal writes lock owner row first then exact lesson/request/material/receipt scope in stable order. External canonical locks acquired before owner rows where both needed, deterministic canonical account sorted order; avoid acquiring canonical lock after owner lock. Global canonical lock across old owner links/claims; no DB lock across browser IO. Actual lock protocol test pending.
- Exact effect reservation before external boundary, durable claim fence and unknown evidence; no actual external execution. Canonical identity namespace and exact parent/NEW/claim overlap proof required.
- Atomic explicit commit checks expected draft generation and base latest change; preserve APPLIED; close or retain DRAFT by adopted exact save contract, currently R02 closed-on-success candidate; no-change 422 candidate; last-save-token recovery without repeated draft receipt candidate.
- All history writes typed, allowlisted and append-only in normal role, transactional effect evidence or durable outbox; no active parent FK cascade. Separate privileged retention path required. Service incidents/intake possible without account. Unknown/missing explicit. Real monitoring/evaluation HOLD.
- SQL constraints shown are structural subset. Cross-row JSON schemas, scope/permission, immutability, cycles, claim predicate, access context generation, history proof/retention and command identity enforced by restricted transaction gateway; implementation and database privilege proof pending.

- HOLD: H4/H5 external API pair and no-op/auto-save contract final adoption unresolved; do not change existing WIRE
- HOLD: actual external identity/support/permissions, quota and claims semantics, SNS reuse, local recovery conditional
- HOLD: retention period, legal basis, log access and purge/backup; no actual telemetry/user evaluation activation
- HOLD: DDL actual PostgreSQL parse/execute, JSONB constraints, permissions, lock contention, performance, migration, IF ACK NOT_RUN
