# 찾아you — DB 설계서 (논리·물리·데이터 사전 RB-03)

2026-12-02 · 멘토 검토용 프로젝션. 통합 상세 설계 RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247`. PostgreSQL 물리 후보 9개 테이블, 97개 컬럼, JSONB 17개. 실제 PostgreSQL 실행/마이그레이션·부하·권한·직접 IF 합의 미완료. 기존 구현 SQLite/이전 DDL과 구분. 숫자는 현재 설계 구조의 범위이며 최소성이나 실제품 적합성 증명 아님.

[사용자 스토리](USER-STORY-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [81개 필드 카탈로그](DB-FIELD-CATALOG-RB03.md) · [활성 PostgreSQL DDL](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql)

## 1. 설계 목적과 논리 구조

레슨 원본을 한 번 관리하고 플랫폼별로 재사용하기 위해 동일 lesson_id 안에 편집본(DRAFT), 확정 최신본(LATEST), 독립 확인 반영본(APPLIED)을 구별한다. DRAFT는 외부 업무 직접 기준이 아니며, LATEST 명시 확정과 DRAFT 폐기는 별개이다. APPLIED는 실제 확인된 외부 대상·필드별 근거가 있는 값만 반영한다. 단순 과거 본문 전체 이력 대신 필요한 업무·명령·근거와 운영 기록을 남긴다. 외부 접근 권한/폐기, 실제 업무와 명령 수락/영수증, 외부 대상의 관계 및 운영 기록은 의미와 생애주기가 달라 분리한다.

| 엔터티(물리 테이블) | 1행의 의미 | 역할 | 컬럼 수 |
|---|---|---|---:|
| `accounts` (자체 계정) | 검증된 자체 계정 1개 | 자체 이용 계정 식별·소유·권리 제한 | 6 |
| `lessons` (레슨 및 세 저장본) | 레슨 1개, 저장본은 각 최대 1개 | 레슨별 독립 통합 입력과 편집본·최신본·반영본 | 9 |
| `materials` (레슨 자료) | 계정 소유의 불변 파일 1개; 외부 URL은 별도 typed ref 가능 | 불변 내부 자료 객체와 권리/파기 예약 | 10 |
| `external_accounts` (외부 계정) | 소유 계정 × 환경 × 플랫폼 × namespace × 검증 외부 계정 1개 | 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별 | 10 |
| `external_targets` (외부 등록 대상) | 검증 owner-specific 외부 계정 내 정확 대상 1개 | 정확 외부 대상과 개별 레슨 관리 연결 정본 | 11 |
| `works` (업무/승인/상태) | 하나의 사용자 요청; 내부 UUID별 개별 목표, 현재 effect/dispatch; 과거 사실 history | 한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합 | 12 |
| `access_contexts` (외부 접근 문맥) | 인증/접근 문맥의 독립 generation 1개; 비밀 제외 | 접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB | 14 |
| `command_records` (명령 영수증) | owner × command kind × request key 1건; 반복 발생은 history 별도 | 내부 변경/수락 명령의 단일 재확인 영수증 | 11 |
| `history` (독립 기록·근거) | 독립 기록 사건/관측/판정/기회 1건, append-only 중 정상 처리 | 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완 | 14 |

### 논리 관계 개요

```mermaid
flowchart LR
 A[자체 계정] --> L[레슨]
 A --> M[재사용 자료]
 A --> E[외부 계정]
 L --> C[편집본 / 최신본 / 반영본]
 E --> T[정확 외부 등록 대상]
 L -. 정확 관리 연결 .-> T
 A --> W[업무 / 승인 / 진행]
 L -. 선택한 레슨 .-> W
 T -. 대상 범위 .-> W
 A --> X[접근 권한 / 폐기 상태]
 W -. 접근 범위 .-> X
 A --> R[명령 영수증]
 W -. 사건과 독립 증거 .-> H[이력 / 관측 / 근거]
 R -. 처리 근거 .-> H
```

논리 개요의 점선은 의미상 참조·범위이며 SQL FK를 뜻하지 않는다. 편집본·최신본·반영본은 하나의 lessons 행에 속하는 저장 구조이지 독립 물리 테이블 3개가 아니다. 물리 설계는 아래 DDL의 정확 관계를 따른다.

## 2. 물리 ERD

아래는 **실제 DDL의 FK**를 연결한 ERD. 선택적 FK는 0..1 관계. 복합 FK/UNIQUE/CHECK/인덱스는 각 테이블 정의에서 확인. history는 독립 근거 보존을 위해 부모 FK cascade를 강제하지 않으므로 ERD에서 FK 관계를 허위로 표시하지 않는다. JSONB 내부 참조·증거 UUID는 관계형 FK가 아니라 서버의 정확 owner/권한·트랜잭션 검증 대상이다.

```mermaid
erDiagram
  accounts {
    uuid account_id PK
    text issuer
    text subject
    text lifecycle
    jsonb settings
    timestamptz created_at
  }
  lessons {
    uuid lesson_id PK
    uuid owner_id FK
    text lifecycle
    jsonb copies
    bigint draft_generation
    text last_save_token
    bigint latest_change_no
    jsonb shared_target_links
    timestamptz updated_at
  }
  materials {
    uuid material_id PK
    uuid owner_id FK
    text blob_ref
    text digest
    text media_type
    bigint size_bytes
    jsonb media_meta
    text storage_state
    jsonb cleanup
    timestamptz created_at
  }
  external_accounts {
    uuid external_account_id PK
    uuid owner_id FK
    text platform_id
    text environment
    text identity_namespace
    text native_account_key
    text link_state
    uuid identity_evidence_id
    jsonb access_restriction
    timestamptz updated_at
  }
  external_targets {
    uuid target_id PK
    uuid owner_id FK
    uuid external_account_id FK
    text kind
    text identity_namespace
    text native_object_key
    uuid parent_target_id FK
    text management_scope
    uuid lesson_id FK
    uuid binding_token
    uuid identity_evidence_id
  }
  works {
    uuid work_id PK
    uuid owner_id FK
    uuid lesson_id FK
    text environment
    bigint selection_change_no
    timestamptz created_at
    timestamptz accepted_at
    jsonb selection
    jsonb preparation
    jsonb accepted_inputs
    jsonb current_state
    timestamptz updated_at
  }
  access_contexts {
    uuid access_id PK
    uuid owner_id FK
    text platform_id
    text environment
    text context_key
    bigint generation
    uuid expected_account_id FK
    uuid verified_account_id FK
    jsonb scope
    text session_usage
    timestamptz expires_at
    timestamptz blocked_at
    text cleanup_state
    uuid cleanup_evidence_id
  }
  command_records {
    uuid command_id PK
    uuid owner_id FK
    text command_kind
    text request_key
    text request_digest
    text state
    jsonb target_scope
    jsonb receipt
    timestamptz created_at
    timestamptz confirmed_at
    timestamptz expires_at
  }
  history {
    uuid record_id PK
    text scope_kind
    uuid owner_ref
    text record_kind
    timestamptz occurred_at
    timestamptz recorded_at
    jsonb source
    jsonb scope
    jsonb correlation
    jsonb facts
    uuid_array proof_ids
    text retention_class
    text retention_policy_ref
    timestamptz retention_until
  }
  accounts ||--o{ lessons : owns
  accounts ||--o{ materials : owns
  accounts ||--o{ external_accounts : owns
  external_accounts ||--o{ external_targets : belongs_to
  external_targets o|--o{ external_targets : parent
  lessons o|--o{ external_targets : exclusive_binding
  accounts ||--o{ works : owns
  lessons o|--o{ works : optional_lesson
  accounts ||--o{ access_contexts : owns
  external_accounts o|--o{ access_contexts : expected
  external_accounts o|--o{ access_contexts : verified
  accounts ||--o{ command_records : owns
```

## 3. 물리 테이블 및 필드 정의

필수 여부는 DDL의 NOT NULL 기준(선택/조건부는 SQL NULL 가능). 값·범위는 원본 사전과 SQL CHECK를 구분. JSONB는 아래 각 컬럼에서 root key/value 정의로 바로 이동. Sample은 설계 사전의 개별 합성 예시이며 서로 참조하는 완전한 삽입용 데이터셋이 아니다. 필드의 조건부 요구사항과 생성/갱신 규칙을 아래 변경 계약에도 보존한다.

### 1. accounts — 자체 계정

**역할:** 자체 이용 계정 식별·소유·권리 제한

**행 단위:** 검증된 자체 계정 1개  
**분리 이유:** 계정 자체 독립 생애주기 및 소유 FK 필요; own provider owns credential verifier and OWN session, not access_contexts; exact owner guard for all protected data.

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `account_id` | `uuid` | 안정 자체 계정 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `issuer` | `text` | 자체 인증 발급자 식별 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"mock-auth"` | none; supplied by authorized writer | — |
| `subject` | `text` | 발급자가 확인한 자체 인증 주체; 원문 비밀번호 아님 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"synthetic-subject-1"` | none; supplied by authorized writer | — |
| `lifecycle` | `text` | 자체 계정 생애주기(ST11) | 필수 (NOT NULL) | `ACTIVE`, `DELETING`, `DELETED` | `"ACTIVE"` | none; supplied by authorized writer | — |
| `settings` | `jsonb` | 승인된 이용 설정만 | 필수 (NOT NULL) | object; schema settings; unknown fields rejected unless defined dynamic map | `{}` | '{}'::jsonb | [Store_settings](DB-JSON-01-RB03.md#schema-store_settings) |
| `created_at` | `timestamptz` | 계정 식별 확정 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:00:00Z"` | CURRENT_TIMESTAMP | — |

**PK:** `account_id`

**관계·제약 (원본):**
- UNIQUE (issuer, subject)
- U13: pre-admission conflict derives from exact confirmed RESERVED retirement/unlink command under owner/canonical lock; no duplicated gate column. DELETING/DELETED authoritative after acceptance. DELETED only after required logical closure independently evidenced, not physical purge.

**인덱스 (원본):**
- PK/UNIQUE 외 별도 인덱스 없음

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `account_id` | — | immutable; first verified account creation | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `issuer` | — | stable verified own provider issuer, not user-editable; provider change/rebinding separate verified recovery decision | `CHECK (btrim(issuer) <> '')` |
| `subject` | — | stable verified own provider subject bound to exact account; never inferred from user text or changed by settings | `CHECK (btrim(subject) <> '')` |
| `lifecycle` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED'))` |
| `settings` | empty object => effective preview_enabled=true, local_restore_enabled=false; no explicitly stored preferences | Exact ACTIVE owner, explicit allowed preference patch, preserve unmentioned keys; default preview=true; OV07 held local restore; atomic existing ACCOUNT_SETTINGS_UPDATE receipt. Profile/issuer/subject/credential not settings. | `CHECK (jsonb_typeof(settings) = 'object')` |
| `created_at` | — | immutable | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** verified create → active → deleting → deleted; actual rights loss restricts immediately; U13 DELETING blocks normal OWN immediately; N16 only after K-028 exact logical closure. No post-account-loss generic result lookup.

**보존:** no unnecessary authentication identifiers after purpose ends; safe references and legal H04

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | A active + purpose-limited anchors |
| 주요 읽기 | every authenticated transaction uses PK; list only own |
| 주요 쓰기 | rare account/settings/lifecycle changes; retirement reservation in command_records |
| 변경 특성 | stable identity; short owner lock for own-data changes |
| 부하 검토 | avoid lock across external IO; measure same-owner concurrency |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE accounts (
  account_id uuid NOT NULL,
  issuer text NOT NULL CHECK (btrim(issuer) <> ''),
  subject text NOT NULL CHECK (btrim(subject) <> ''),
  lifecycle text NOT NULL CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')),
  settings jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(settings) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (account_id),
  UNIQUE (issuer, subject)
);
```

</details>

### 2. lessons — 레슨 및 세 저장본

**역할:** 레슨별 독립 통합 입력과 편집본·최신본·반영본

**행 단위:** 레슨 1개, 저장본은 각 최대 1개  
**분리 이유:** D12 A selected; no separate copy/profile/version tables

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `lesson_id` | `uuid` | 첫 유효 저장 시 확보하는 안정 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000002"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 자체 계정 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `lifecycle` | `text` | 레슨 생애주기(ST12) | 필수 (NOT NULL) | `ACTIVE`, `DELETING`, `DELETED` | `"ACTIVE"` | none; supplied by authorized writer | — |
| `copies` | `jsonb` | 종류별 독립 JSONB; absent key != present empty object | 필수 (NOT NULL) | object; schema lesson_copies; unknown fields rejected unless defined dynamic map | `{"DRAFT":{"content":{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-02T00:00:00Z","edit_id":"00000000-0000-4000-8000-000000000014"},"LATEST":{"content":{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}},"confirmed_at":"2026-12-02T00:00:00Z"}}` | '{}'::jsonb | [Store_lesson_copies](DB-JSON-01-RB03.md#schema-store_lesson_copies) |
| `draft_generation` | `bigint` | 편집본 CAS 세대; 삭제/재생성 시에도 증가 | 필수 (NOT NULL) | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | `2` | 0 | — |
| `last_save_token` | `text` | 최근 실제 편집 저장 요청 식별; 영수증과 구별 | 선택/조건부 (SQL NULL 가능) | opaque exact Unicode string length 1..64 code points; no normalization; NULL if no DRAFT or verified controlled legacy import | `"save-attempt-a"` | none; supplied by authorized writer | — |
| `latest_change_no` | `bigint` | 최신본 변경 식별 번호; 과거 본문 버전 테이블 아님 | 필수 (NOT NULL) | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | `1` | 0 | — |
| `shared_target_links` | `jsonb` | 정확 확인된 공유 외부 프로필 관계만; 개별 등록물 정본은 external_targets.lesson_id | 필수 (NOT NULL) | object; schema shared_links; unknown fields rejected unless defined dynamic map | `{}` | '{}'::jsonb | [Store_shared_links](DB-JSON-04-RB03.md#schema-store_shared_links) |
| `updated_at` | `timestamptz` | 최근 실제 레슨 데이터 변경(전체) | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:05:00Z"` | CURRENT_TIMESTAMP | — |

**PK:** `lesson_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, lesson_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK (NOT (copies ? 'LATEST') OR latest_change_no > 0)
- CHECK ((copies ? 'DRAFT') OR last_save_token IS NULL)
- CHECK (NOT (copies ? 'DRAFT') OR draft_generation > 0)
- U13: pre-admission conflict derives from exact confirmed RESERVED retirement/unlink command under owner/canonical lock; no duplicated gate column. DELETING/DELETED authoritative after acceptance. DELETED only after required logical closure independently evidenced, not physical purge.
- 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
- 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `lesson_id` | — | immutable; preallocated candidate not persisted/existence; first valid DRAFT or direct explicit LATEST with owner/copy/receipt atomic; never reuse retired identity; retained when copies empty | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | immutable; server-derived | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `lifecycle` | — | 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원. | `CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED'))` |
| `copies` | DRAFT/LATEST v2 typed content, APPLIED qualified current observations only; absent copy distinct from present | owner save DRAFT; explicit commit LATEST; exact confirmed observation APPLIED; patch current locked row, never whole stale document; exact first copy only; no empty first row; no automatic merge/rebase, preserve independent other paths; U05 direct explicit latest write or exact DRAFT discard, no automatic other copy change.; U12 exact per-field APPLIED anchor replacement only with qualified newer order/current binding; I-023 retirement, other copies/lessons unchanged.; 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변. | `CHECK ((copies - ARRAY['DRAFT','LATEST','APPLIED']::text[]) = '{}'::jsonb)` / `CHECK (NOT (copies ? 'DRAFT') OR jsonb_typeof(copies->'DRAFT') = 'object')` / `CHECK (NOT (copies ? 'LATEST') OR jsonb_typeof(copies->'LATEST') = 'object')` / `CHECK (NOT (copies ? 'APPLIED') OR jsonb_typeof(copies->'APPLIED') = 'object')` / `CHECK (jsonb_typeof(copies) = 'object')` |
| `draft_generation` | — | positive when DRAFT present; retained monotonic across discard/new incarnation; increment only actual scoped change/discard; no-change/replay no rotation; first valid legacy NULL token establishment is actual metadata change, one increment; replay/stale/failed no increment. | `CHECK (draft_generation >= 0)` / `CHECK (draft_generation <= 9007199254740991)` |
| `last_save_token` | No DRAFT => NULL (DDL). Open DRAFT => non-null on normal saves; verified controlled legacy migration may import NULL until first valid save. Gateway and restricted privileges mandatory; strict native constraint can be reinstated only after verified zero legacy rows and import closed. | Atomic actual current DRAFT change; first valid save of imported open NULL draft establishes actual token and increments generation once even if content/basis equal, changed=true, same edit_id, receipt atomic. After token established no-change preserves token. No direct writes, fabricated old token, or NULL introduction by normal saves; historical proof only exact receipt.; Shared exact nonblank scalar token; legacy NULL exception unchanged. | `NULL or 1..64 nonblank Unicode scalar key, explicit White_Space set` |
| `latest_change_no` | — | increment on actual explicit LATEST content change only (initial valid LATEST becomes positive); no-change/replay preserve revision and confirmed_at; DRAFT/APPLIED mutation independent | `CHECK (latest_change_no >= 0)` / `CHECK (latest_change_no <= 9007199254740991)` |
| `shared_target_links` | — | verified explicit relation/guard update; no inference by title; U07 exact shared target per-lesson binding scope/token, explicit qualified rule; no auto propagation or identity-only link; 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변. | `CHECK (jsonb_typeof(shared_target_links) = 'object')` |
| `updated_at` | — | actual scoped update only; not CAS | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** first valid save → ACTIVE → DELETED if atomic closure verified; DELETING only real required pending logical closure. 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**보존:** LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | L total lessons; max 3 current copies; JSON text bytes = sum of current body + metadata |
| 주요 읽기 | list narrow projection; detail by owner/id; exact path reverse queries only when required |
| 주요 쓰기 | autosave high, explicit commit and readback occasional; no history body accumulation |
| 변경 특성 | DRAFT/LATEST/APPLIED same row lock; patch only respective paths; draft generation and latest change independently checked |
| 부하 검토 | JSONB rewrite/TOAST/WAL, list projection, row lock wait; compare separate columns same row if measured material; DRAFT_SAVE minimum receipt per distinct accepted save, no duplicate old body; measure autosave frequency, receipt WAL/storage/expiry and contention before acceptance |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE lessons (
  lesson_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  lifecycle text NOT NULL CHECK (lifecycle IN ('ACTIVE', 'DELETING', 'DELETED')),
  copies jsonb NOT NULL DEFAULT '{}'::jsonb CHECK ((copies - ARRAY['DRAFT','LATEST','APPLIED']::text[]) = '{}'::jsonb) CHECK (NOT (copies ? 'DRAFT') OR jsonb_typeof(copies->'DRAFT') = 'object') CHECK (NOT (copies ? 'LATEST') OR jsonb_typeof(copies->'LATEST') = 'object') CHECK (NOT (copies ? 'APPLIED') OR jsonb_typeof(copies->'APPLIED') = 'object') CHECK (jsonb_typeof(copies) = 'object'),
  draft_generation bigint NOT NULL DEFAULT 0 CHECK (draft_generation >= 0) CHECK (draft_generation <= 9007199254740991),
  last_save_token text CHECK (last_save_token IS NULL OR (char_length(last_save_token) BETWEEN 1 AND 64 AND btrim(last_save_token, U&'\0009\000A\000B\000C\000D\0020\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000') <> '')),
  latest_change_no bigint NOT NULL DEFAULT 0 CHECK (latest_change_no >= 0) CHECK (latest_change_no <= 9007199254740991),
  shared_target_links jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(shared_target_links) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (lesson_id),
  UNIQUE (owner_id, lesson_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  CHECK (NOT (copies ? 'LATEST') OR latest_change_no > 0),
  CHECK ((copies ? 'DRAFT') OR last_save_token IS NULL),
  CHECK (NOT (copies ? 'DRAFT') OR draft_generation > 0)
);
```

</details>

### 3. materials — 레슨 자료

**역할:** 불변 내부 자료 객체와 권리/파기 예약

**행 단위:** 계정 소유의 불변 파일 1개; 외부 URL은 별도 typed ref 가능  
**분리 이유:** Independent immutable material metadata and reusable owned references; private bytes, independent disposal.

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `material_id` | `uuid` | 불변 자료 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000003"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 자료 소유 계정 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `blob_ref` | `text` | 비공개 객체 저장소 locator; 서명 URL/비밀 제외 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"objects/synthetic-3"` | none; supplied by authorized writer | — |
| `digest` | `text` | 불변 바이트 SHA-256 | 필수 (NOT NULL) | 64 lowercase hex; verified from bytes | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` | none; supplied by authorized writer | — |
| `media_type` | `text` | 실제 확인 MIME type | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"image/png"` | none; supplied by authorized writer | — |
| `size_bytes` | `bigint` | 파일 바이트 수 | 필수 (NOT NULL) | integer 1..9007199254740991; immutable verified positive byte count; provider limit separate | `120000` | none; supplied by authorized writer | — |
| `media_meta` | `jsonb` | 자료 규격·권리·공개/증빙 목적 | 필수 (NOT NULL) | object; schema media_meta; unknown fields rejected unless defined dynamic map | `{"rights_state":"NEEDS_CONFIRMATION"}` | none; supplied by authorized writer | [Store_media_meta](DB-JSON-04-RB03.md#schema-store_media_meta) |
| `storage_state` | `text` | 실제 파기 관리 기술 상태 | 필수 (NOT NULL) | `AVAILABLE`, `RETIRING`, `DISPOSED` | `"AVAILABLE"` | none; supplied by authorized writer | — |
| `cleanup` | `jsonb` | 정리 예약/완료/불명 근거 | 선택/조건부 (SQL NULL 가능) | object; schema cleanup; unknown fields rejected unless defined dynamic map | SQL NULL | none; supplied by authorized writer | [Store_cleanup](DB-JSON-04-RB03.md#schema-store_cleanup) |
| `created_at` | `timestamptz` | 자료 등록 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:00:00Z"` | CURRENT_TIMESTAMP | — |

**PK:** `material_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, material_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK ((storage_state = 'AVAILABLE') = (cleanup IS NULL))
- CHECK (storage_state <> 'DISPOSED' OR (cleanup ? 'evidence_id'))
- U13 RETIRING only after exact current DRAFT/LATEST/other lesson/frozen accepted and protected proof/retention references verified absent or safely handled under reference locks; no new refs to RETIRING; bytes disposal outside lock; exact reservation/proof before DISPOSED; physical policy H04.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `material_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | immutable | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `blob_ref` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(blob_ref) <> '')` |
| `digest` | — | immutable | `CHECK (digest ~ '^[0-9a-f]{64}$')` / `CHECK (btrim(digest) <> '')` |
| `media_type` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(media_type) <> '')` |
| `size_bytes` | positive verified bytes for all newly acquired material; no zero byte accepted | immutable; actual upload limits per rule | `CHECK (size_bytes > 0)` / `CHECK (size_bytes <= 9007199254740991)` |
| `media_meta` | — | server-verified MIME/metadata; exact qualified internal rights evidence for CONFIRMED, separate from assertion/publication; owner-scoped rights check does not overwrite immutable bytes. | `CHECK (jsonb_typeof(media_meta) = 'object')` |
| `storage_state` | — | AVAILABLE only after durable verified bytes and committed metadata/receipt; RETIRING/DISPOSED independently verified, no reference removal => automatic purge. | `CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED'))` |
| `cleanup` | required RETIRING/DISPOSED; absent AVAILABLE; actual disposal evidence required DISPOSED | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (jsonb_typeof(cleanup) = 'object')` |
| `created_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** available → retiring reservation → verified disposed; unknown stays retiring

**보존:** Protect current/frozen material references, independent rights and cleanup evidence; purpose-bound H04.; staged orphan and current owned referenced bytes separate, no blind cleanup or new arbitrary retention period; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | M current/retained immutable files, binary outside DB |
| 주요 읽기 | Exact owned material reference/digest, current independently qualified rights and reverse reference query before retirement; no native legacy alias. |
| 주요 쓰기 | create and rights/cleanup rare; bytes not overwritten |
| 변경 특성 | Immutable private bytes; same-owner guard protects reference/retirement; fresh exact rights, necessary prior proof; transition separate. |
| 부하 검토 | object-store capacity separate from DB; JSON reference scan and rights enforcement; exact batch acquisition/rights check receipts and staging/orphan cleanup; measure binary size, WAL, safe locks and per-file UX |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE materials (
  material_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  blob_ref text NOT NULL CHECK (btrim(blob_ref) <> ''),
  digest text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$') CHECK (btrim(digest) <> ''),
  media_type text NOT NULL CHECK (btrim(media_type) <> ''),
  size_bytes bigint NOT NULL CHECK (size_bytes > 0) CHECK (size_bytes <= 9007199254740991),
  media_meta jsonb NOT NULL CHECK (jsonb_typeof(media_meta) = 'object'),
  storage_state text NOT NULL CHECK (storage_state IN ('AVAILABLE', 'RETIRING', 'DISPOSED')),
  cleanup jsonb CHECK (jsonb_typeof(cleanup) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (material_id),
  UNIQUE (owner_id, material_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  CHECK ((storage_state = 'AVAILABLE') = (cleanup IS NULL)),
  CHECK (storage_state <> 'DISPOSED' OR (cleanup ? 'evidence_id'))
);
```

</details>

### 4. external_accounts — 외부 계정

**역할:** 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별

**행 단위:** 소유 계정 × 환경 × 플랫폼 × namespace × 검증 외부 계정 1개  
**분리 이유:** 정규 계정/연결 독립과 global fence; no credential/session payload

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `external_account_id` | `uuid` | 소유별 외부 계정 anchor ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000004"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 내부 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `platform_id` | `text` | 플랫폼 조사 식별자 | 필수 (NOT NULL) | `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` | none; supplied by authorized writer | — |
| `environment` | `text` | 실행/관측 환경 구분 | 필수 (NOT NULL) | `MOCK`, `ACTUAL` | `"MOCK"` | none; supplied by authorized writer | — |
| `identity_namespace` | `text` | 플랫폼·환경에 맞는 검증 계정 namespace | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"mock-account-v1"` | none; supplied by authorized writer | — |
| `native_account_key` | `text` | 검증한 외부 고유 식별값; 표시명 아님 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"synthetic-account-1"` | none; supplied by authorized writer | — |
| `link_state` | `text` | 관리 연결(ST14); 접근 권한 자체 아님 | 필수 (NOT NULL) | `LINKED`, `UNLINKED` | `"LINKED"` | none; supplied by authorized writer | — |
| `identity_evidence_id` | `uuid` | 검증된 정확 identity evidence history ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000021"` | none; supplied by authorized writer | — |
| `access_restriction` | `jsonb` | 실제 외부 계정 단위 권한/보안 제한 | 선택/조건부 (SQL NULL 가능) | object; schema access_restriction; exact verified account-wide issue; no pending deletion command data | SQL NULL | none; supplied by authorized writer | [Store_access_restriction](DB-JSON-04-RB03.md#schema-store_access_restriction) |
| `updated_at` | `timestamptz` | 최근 연결/권리 변경 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:00:00Z"` | CURRENT_TIMESTAMP | — |

**PK:** `external_account_id`

**관계·제약 (원본):**
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- UNIQUE (owner_id, external_account_id)
- UNIQUE (owner_id, environment, platform_id, identity_namespace, native_account_key)

**인덱스 (원본):**
- [object Object]
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `external_account_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | immutable | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `platform_id` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07'))` |
| `environment` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (environment IN ('MOCK', 'ACTUAL'))` |
| `identity_namespace` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(identity_namespace) <> '')` |
| `native_account_key` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(native_account_key) <> '')` |
| `link_state` | — | explicit verified exact canonical relation; reuse same owner row, candidate single active owner constraint; global prior unresolved claims protect, no foreign disclosure or implicit auth/target link | `CHECK (link_state IN ('LINKED', 'UNLINKED'))` |
| `identity_evidence_id` | — | qualified exact current provider identity evidence; no inference from authentication or user display name | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `access_restriction` | only actual verified account-wide restriction; per-generation restriction in access_contexts | exact qualified safety proof; independent of link_state and deletion reservation; clear only current qualified restored safety | `CHECK (jsonb_typeof(access_restriction) = 'object')` |
| `updated_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** verified link/unlink/relink guarded; actual external feature remains HOLD; U13 exact unlink preserves target binding and APPLIED, block dependent access; new relink requires qualified identity/permission and no protected conflicting claims; old generations never reused.

**보존:** retain minimal inactive anchors while unknown effects/claims or proof needed; no raw secrets

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | E verified owner-account anchors, current + necessary inactive |
| 주요 읽기 | owner list, exact canonical lookup across owners for fence |
| 주요 쓰기 | rare connect/disconnect; critical rights changes |
| 변경 특성 | canonical key lock independent of owner; old anchors not auto-deleted |
| 부하 검토 | partial uniqueness and cross-owner claim lookup under stable canonical lock; canonical claim lock across owner anchors and protected unresolved evidence; exact current projection no provider read |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE external_accounts (
  external_account_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  identity_namespace text NOT NULL CHECK (btrim(identity_namespace) <> ''),
  native_account_key text NOT NULL CHECK (btrim(native_account_key) <> ''),
  link_state text NOT NULL CHECK (link_state IN ('LINKED', 'UNLINKED')),
  identity_evidence_id uuid NOT NULL,
  access_restriction jsonb CHECK (jsonb_typeof(access_restriction) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (external_account_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  UNIQUE (owner_id, external_account_id),
  UNIQUE (owner_id, environment, platform_id, identity_namespace, native_account_key)
);
```

</details>

### 5. external_targets — 외부 등록 대상

**역할:** 정확 외부 대상과 개별 레슨 관리 연결 정본

**행 단위:** 검증 owner-specific 외부 계정 내 정확 대상 1개  
**분리 이유:** 정확 외부 식별/관계·공유 영향/업무 참조. 프로필 본문 레슨별 보존

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `target_id` | `uuid` | 검증 대상 anchor | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000005"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 내부 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `external_account_id` | `uuid` | 정확 검증 외부 계정 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000004"` | none; supplied by authorized writer | — |
| `kind` | `text` | 외부 대상 종류 V06 | 필수 (NOT NULL) | `PRODUCT`, `CLASS`, `SERVICE_RELATION`, `FIELD_RELATION`, `PROFILE`, `POST`, `CHILD_ITEM` | `"PRODUCT"` | none; supplied by authorized writer | — |
| `identity_namespace` | `text` | 대상의 검증 namespace | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"mock-product-v1"` | none; supplied by authorized writer | — |
| `native_object_key` | `text` | 검증 native 대상 식별; 부모 범위 필요한 경우 namespace 포함 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"synthetic-product-1"` | none; supplied by authorized writer | — |
| `parent_target_id` | `uuid` | 동일 계정의 검증 상위 대상 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | SQL NULL | none; supplied by authorized writer | — |
| `management_scope` | `text` | 개별 등록물 또는 계정 공유 대상; 미확인 scope 보류 | 필수 (NOT NULL) | `LESSON_EXCLUSIVE`, `ACCOUNT_SHARED` | `"LESSON_EXCLUSIVE"` | none; supplied by authorized writer | — |
| `lesson_id` | `uuid` | 개별 등록물의 현재 내부 관리 연결 단일 정본 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000002"` | none; supplied by authorized writer | — |
| `binding_token` | `uuid` | 현재 연결 사건 guard; 최초·해제·재연결에서 변화 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000012"` | none; supplied by authorized writer | — |
| `identity_evidence_id` | `uuid` | 정확 identity proof | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000022"` | none; supplied by authorized writer | — |

**PK:** `target_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, target_id)
- UNIQUE (owner_id, external_account_id, target_id)
- UNIQUE (external_account_id, kind, identity_namespace, native_object_key)
- FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, external_account_id, parent_target_id) REFERENCES external_targets(owner_id, external_account_id, target_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
- CHECK (parent_target_id IS NULL OR parent_target_id <> target_id)
- CHECK (management_scope <> 'ACCOUNT_SHARED' OR lesson_id IS NULL)
- 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `target_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | immutable | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `external_account_id` | — | immutable | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `kind` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (kind IN ('PRODUCT', 'CLASS', 'SERVICE_RELATION', 'FIELD_RELATION', 'PROFILE', 'POST', 'CHILD_ITEM'))` |
| `identity_namespace` | — | immutable verified namespace covers required canonical parent/account scope according to provider identity rule; ambiguous or cyclic parent blocked, no invented normalization | `CHECK (btrim(identity_namespace) <> '')` |
| `native_object_key` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(native_object_key) <> '')` |
| `parent_target_id` | required when native namespace or rule requires parent; no cycle | verified exact same-owner/account/platform/env parent identity, immutable unless separately approved identity rule; acyclic full chain; no guessed parent | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `management_scope` | — | server-derived verified rule (exclusive/shared); no client-chosen broad sharing; unverified rule blocked | `CHECK (management_scope IN ('LESSON_EXCLUSIVE', 'ACCOUNT_SHARED'))` |
| `lesson_id` | only LESSON_EXCLUSIVE, null if unlinked; shared profile not exclusive | exclusive current binding only; null for verified unbound identity or shared; no link from discovery or work selection; protect existing exact relationship | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `binding_token` | — | exclusive actual binding incarnation when lesson_id present; identity-only row token is not an active binding; shared per-lesson token authority in shared_target_links; rotate on exact reattach, no duplicate | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `identity_evidence_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** verified anchor creation; binding independent of external existence and APPLIED; U13 target unlink removes only exact lesson relationship (exclusive lesson_id cleared, shared exact per-lesson map), old binding token evidence retained; other bindings/external object unchanged; new explicit link rotates token.; 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**보존:** do not purge while proof/claim/retained linkage needs identity

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | T verified identities; no external content copy here |
| 주요 읽기 | exact identity/parent/binding; reverse lookup by lesson |
| 주요 쓰기 | rare verified create/binding; late completion protected |
| 변경 특성 | shared impact separately verified; no implicit multi-lesson exclusive binding |
| 부하 검토 | canonical namespace and binding CAS; parent traversal, cycle test; identity-only anchors on explicit managed work selection only; canonical and parent verification; exact shared-map inverse lookup and lock/load test before final acceptance |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE external_targets (
  target_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  external_account_id uuid NOT NULL,
  kind text NOT NULL CHECK (kind IN ('PRODUCT', 'CLASS', 'SERVICE_RELATION', 'FIELD_RELATION', 'PROFILE', 'POST', 'CHILD_ITEM')),
  identity_namespace text NOT NULL CHECK (btrim(identity_namespace) <> ''),
  native_object_key text NOT NULL CHECK (btrim(native_object_key) <> ''),
  parent_target_id uuid,
  management_scope text NOT NULL CHECK (management_scope IN ('LESSON_EXCLUSIVE', 'ACCOUNT_SHARED')),
  lesson_id uuid,
  binding_token uuid NOT NULL,
  identity_evidence_id uuid NOT NULL,
  PRIMARY KEY (target_id),
  UNIQUE (owner_id, target_id),
  UNIQUE (owner_id, external_account_id, target_id),
  UNIQUE (external_account_id, kind, identity_namespace, native_object_key),
  FOREIGN KEY (owner_id, external_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, external_account_id, parent_target_id) REFERENCES external_targets(owner_id, external_account_id, target_id),
  FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id),
  CHECK (parent_target_id IS NULL OR parent_target_id <> target_id),
  CHECK (management_scope <> 'ACCOUNT_SHARED' OR lesson_id IS NULL)
);
```

</details>

### 6. works — 업무/승인/상태

**역할:** 한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합

**행 단위:** 하나의 사용자 요청; 내부 UUID별 개별 목표, 현재 effect/dispatch; 과거 사실 history  
**분리 이유:** Independent work and frozen goals, keyed maps and history; no separate goal/effect relation absent integrity/load evidence.

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `work_id` | `uuid` | 안정 요청 ID (기존 request_id 의미) | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000006"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 요청 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `lesson_id` | `uuid` | 레슨 기반 요청의 안정 참조 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000002"` | none; supplied by authorized writer | — |
| `environment` | `text` | 실행 환경 | 필수 (NOT NULL) | `MOCK`, `ACTUAL` | `"MOCK"` | none; supplied by authorized writer | — |
| `selection_change_no` | `bigint` | 선택 집합 변경 식별 | 필수 (NOT NULL) | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | `1` | 0 | — |
| `created_at` | `timestamptz` | 요청 생성 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:00:00Z"` | CURRENT_TIMESTAMP | — |
| `accepted_at` | `timestamptz` | 한 요청의 정확 비어 있지 않은 수락 집합 원자 확정 시각; 목표별 중복 저장 없음 | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:02:00Z"` | none; supplied by authorized writer | — |
| `selection` | `jsonb` | 목표별 정확 의도 및 독립 수락 전 상태; 수락 시 동결 | 필수 (NOT NULL) | typed object/map selection | `{"00000000-0000-4000-8000-000000000007":{"platform_id":"PL01","goal_key":"PL01-Q01","operation":"READ","external_account_id":"00000000-0000-4000-8000-000000000004","target":{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"},"query":{"purpose":"STATUS","route":"MANAGEMENT","paths":["/listing"]},"disposition":"ACCEPTED"}}` | '{}'::jsonb | [Store_selection](DB-JSON-04-RB03.md#schema-store_selection) |
| `preparation` | `jsonb` | 현재 준비값; 수락 후 불필요 준비 제거 | 필수 (NOT NULL) | typed object/map preparations | `{}` | '{}'::jsonb | [Store_preparations](DB-JSON-04-RB03.md#schema-store_preparations) |
| `accepted_inputs` | `jsonb` | 수락 목표별 고정 적용값/효과/근거; 정본 선택은 selection의 동결 동일 goal key | 선택/조건부 (SQL NULL 가능) | typed object/map accepted_inputs | `{"00000000-0000-4000-8000-000000000007":{"rule_ref":"mock-rule-v1","apply_values":{},"shared_impact":[],"effect_plan":{},"consents":[],"admission":{"evidence_id":"00000000-0000-4000-8000-000000000021"}}}` | none; supplied by authorized writer | [Store_accepted_inputs](DB-JSON-07-RB03.md#schema-store_accepted_inputs) |
| `current_state` | `jsonb` | 목표·효과·현재 dispatch/claim 상태; 효과 계획은 accepted_inputs 참조 | 필수 (NOT NULL) | typed object/map current_state | `{"00000000-0000-4000-8000-000000000007":{"phase":"ENDED","result":"CONFIRMED","effects":{},"dispatches":{},"ended_at":"2026-12-01T09:04:00Z","result_evidence_id":"00000000-0000-4000-8000-000000000025","query_result":"RETURNED","attempt_verdict":"ATTEMPTED"}}` | '{}'::jsonb | [Store_current_state](DB-JSON-07-RB03.md#schema-store_current_state) |
| `updated_at` | `timestamptz` | 최근 실제 업무 상태 변경 | 필수 (NOT NULL) | finite UTC instant; not CAS | `"2026-12-01T09:04:00Z"` | CURRENT_TIMESTAMP | — |

**PK:** `work_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, work_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id)
- CHECK ((accepted_at IS NULL) = (accepted_inputs IS NULL))
- CHECK (accepted_inputs IS NULL OR accepted_inputs <> '{}'::jsonb)
- CHECK (accepted_at IS NOT NULL OR current_state = '{}'::jsonb)
- Semantic gateway U08: exact registry goal/owner/target and per-goal scope; nonaccepted selection PREPARING/ENDED; ENDED requires HELD/EXCLUDED reason and no live basis/approval/token; accepted set immutable, no current_state/accepted_inputs for unaccepted; no external I/O within TX02A.
- U09 semantic gateway: apply_values/provenance exact key and scope correspondence; exact current prep/source/CAS/material references, ready/eligible blocking gates independent. Preserve current and accepted refs; no provider I/O or implicit lesson save.
- U10: exact unique nonempty admitted set iff accepted_at nonnull; admitted goal keys equal frozen selection/current_state, all effect keys equal immutable plan, read query pair separate. No pending approval map; immutable APPROVAL/CONSENT/ACCEPTANCE history and frozen evidence refs. Zero accepted decision receipt only. Semantic gateway enforcement pending actual tests.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `work_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `lesson_id` | one exact owned lesson context for information-dependent goal; null permitted for legitimate target-only/public work. Multi-lesson UI groups independent work requests; no batch row. | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `environment` | — | table write contract; immutable identity, otherwise scoped validated transition; A17 one environment, ACTUAL default, cursor scope bound. | `CHECK (environment IN ('MOCK', 'ACTUAL'))` |
| `selection_change_no` | — | server-managed exact selection CAS; actual change only; same command replay before CAS; atomic selection/receipt | `CHECK (selection_change_no >= 0)` / `CHECK (selection_change_no <= 9007199254740991)` |
| `created_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `accepted_at` | null until first nonempty accepted set; evaluated zero accepted leaves null; one immutable admission time | set once at first exact admission; no later addition/admission in same work; remaining unaccepted no result; later execution new work; Filtered unaccepted remainder eligibility derived from persisted accepted_at. | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `selection` | — | exact unaccepted PREPARING changes before admission; after set-once accepted_at only exact unaccepted end/cleanup; accepted and preaccept ENDED immutable. Exact reason/phase, no result/attempt for unaccepted. | `CHECK (jsonb_typeof(selection) = 'object')` |
| `preparation` | — | exact current scope only; eligibility independent of readiness; on preaccept terminal remove live basis/token/approval and retain minimal needed proof/ref protection under H04; no implicit save or accepted rewrite; U09 exact current answers/apply_values/provenance/issue gate and material source basis CAS, only affected revalidation; no new copy/second raw payload | `CHECK (jsonb_typeof(preparation) = 'object')` |
| `accepted_inputs` | null before acceptance; nonempty map after acceptance | set atomically once; controlled retention only; U09 freeze actual final typed values and relevant origin/qualified proof/i2_basis, no mutable answers or old copy body; U10 exact admitted goal keys equal ACCEPTED selection/current_state, historical approval and consent evidence, admission.evidence_id only; time in works.accepted_at; U11 immutable exact effect/performer scope; verified compound bundle and qualified dependency/identity without rebase. | `CHECK (jsonb_typeof(accepted_inputs) = 'object')` |
| `current_state` | — | current row lock and exact path patch; append evidence atomically; U10 atomic initial ACCEPTED/UNDETERMINED and per-effect RESERVED/NOT_ATTEMPTED/UNDETERMINED or READ query/attempt, no dispatch/attempt record at admission; U11 TX03A exact scoped start, reserve/consume before possible send, attempt correlation and UNKNOWN-first claim fence; N12 qualified history attempt_verdict only, READ independent, H-028 scoped stop and H-029 no writes from VERIFYING. No provider I/O under lock or replay. EX-01: accepted READ RETURNED requires ATTEMPTED; NOT_REACHED query requires positive NOT_ATTEMPTED; CONFIRMED READ requires ATTEMPTED+RETURNED and all exact completion predicates; NOT_REACHED goal requires positive nonreach. BLOCKED/ERROR/UNKNOWN do not alone prove nonreach; prior result and observation separate. Active exchange Store_goal_state cross-field conditions supersede weaker pinned structures descriptions.; READ goal dispatch READ only; exact frozen operation gateway. | `CHECK (jsonb_typeof(current_state) = 'object')` |
| `updated_at` | — | authorized scoped update; immutable identity and accepted input | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** selection → preparation → exact acceptance → independent goal execution/verification/ended; unresolved fence retained after ended

**보존:** accepted inputs and required claims until safe; old attempt/observation/judgment facts independent history; purpose-limited cleanup; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | W requests; goals/effects/dispatches bounded by exact selection and required effects; frozen accepted inputs separate; no prior whole preparation or legacy payload. Necessary history only. |
| 주요 읽기 | owner work list narrow, detail exact work/goal; global active/unknown claim lookup across canonical identities |
| 주요 쓰기 | preaccept selection/preparation; atomic accepted input; frequent per-goal state patches; append history |
| 변경 특성 | same row locks; cold accepted_inputs unchanged; active state bounded by required effects, no whole stale document writes |
| 부하 검토 | Measure JSONB hot rewrite/WAL/TOAST/row contention and global canonical claim scans; immutable effect plan, typed ref scans. Split hot effect relation/add index only when actual constraints/load justify; no legacy registration table as native requirement. |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE works (
  work_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  lesson_id uuid,
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  selection_change_no bigint NOT NULL DEFAULT 0 CHECK (selection_change_no >= 0) CHECK (selection_change_no <= 9007199254740991),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  accepted_at timestamptz,
  selection jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(selection) = 'object'),
  preparation jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(preparation) = 'object'),
  accepted_inputs jsonb CHECK (jsonb_typeof(accepted_inputs) = 'object'),
  current_state jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(current_state) = 'object'),
  updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (work_id),
  UNIQUE (owner_id, work_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, lesson_id) REFERENCES lessons(owner_id, lesson_id),
  CHECK ((accepted_at IS NULL) = (accepted_inputs IS NULL)),
  CHECK (accepted_inputs IS NULL OR accepted_inputs <> '{}'::jsonb),
  CHECK (accepted_at IS NOT NULL OR current_state = '{}'::jsonb)
);
```

</details>

### 7. access_contexts — 외부 접근 문맥

**역할:** 접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB

**행 단위:** 인증/접근 문맥의 독립 generation 1개; 비밀 제외  
**분리 이유:** 기존 R02 독립 접근 수명·폐기 계약 재사용. actual session in isolated runtime

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `access_id` | `uuid` | 문맥 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000008"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 자체 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `platform_id` | `text` | 외부 플랫폼 | 필수 (NOT NULL) | `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` | none; supplied by authorized writer | — |
| `environment` | `text` | 인증 환경 | 필수 (NOT NULL) | `MOCK`, `ACTUAL` | `"MOCK"` | none; supplied by authorized writer | — |
| `context_key` | `text` | 환경·플랫폼·소유자 범위의 논리 접근 문맥 키 | 필수 (NOT NULL) | nonempty exact UTF-8 string; normalized only by documented contract | `"mock-context-1"` | none; supplied by authorized writer | — |
| `generation` | `bigint` | 동일 문맥 generation; 이전 재활성화 금지 | 필수 (NOT NULL) | integer 1..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | `1` | none; supplied by authorized writer | — |
| `expected_account_id` | `uuid` | 사용자가 지정한 기대 계정 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000004"` | none; supplied by authorized writer | — |
| `verified_account_id` | `uuid` | 독립 검증한 실제 계정 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000004"` | none; supplied by authorized writer | — |
| `scope` | `jsonb` | 검증 목적·업무/개별 목표 쌍·대상·기간/동의 범위 | 필수 (NOT NULL) | object; schema access_scope; unknown fields rejected unless defined dynamic map | `{"purpose":"MANAGEMENT_READ","goals":[{"work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007","selection_change_no":0}],"target_ids":["00000000-0000-4000-8000-000000000005"],"sharing_consent":false,"auth_phase":"HUMAN"}` | none; supplied by authorized writer | [Store_access_scope](DB-JSON-08-RB03.md#schema-store_access_scope) |
| `session_usage` | `text` | 실제 생성 세션의 사용 가능성 ST15 | 선택/조건부 (SQL NULL 가능) | `USABLE`, `UNUSABLE` | `"UNUSABLE"` | none; supplied by authorized writer | — |
| `expires_at` | `timestamptz` | 접근 만료 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:05:00Z"` | none; supplied by authorized writer | — |
| `blocked_at` | `timestamptz` | 사용 차단 시각 | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:05:00Z"` | none; supplied by authorized writer | — |
| `cleanup_state` | `text` | 폐기 의무가 있을 때 ST16 | 선택/조건부 (SQL NULL 가능) | `PENDING`, `DISPOSED` | `"DISPOSED"` | none; supplied by authorized writer | — |
| `cleanup_evidence_id` | `uuid` | 실제 폐기 증거 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000023"` | none; supplied by authorized writer | — |

**PK:** `access_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, access_id)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id)
- CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL)
- CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE')
- UNIQUE (owner_id, environment, platform_id, context_key, generation)
- CHECK (cleanup_state IS NULL OR (blocked_at IS NOT NULL AND session_usage IS DISTINCT FROM 'USABLE'))
- U13 exact affected generation block and permit/viewer fence atomic before any further external effect; cleanup PENDING when sensitive runtime exists (even no session), DISPOSED only exact independent actual proof; current authorization lost => no user lookup; no resurrection or blanket unrelated cleanup.
- U13 fence unused permits; already crossed/in-flight external effects remain separate qualified judgments and unresolved claims, not rolled back or inferred absent.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `access_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `platform_id` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07'))` |
| `environment` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (environment IN ('MOCK', 'ACTUAL'))` |
| `context_key` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(context_key) <> '')` |
| `generation` | — | server unique stable access_id per context generation; never reactivate invalidated generation; grant refresh rotates separate one-use capability, no session extension | `CHECK (generation > 0)` / `CHECK (generation >= 0)` / `CHECK (generation <= 9007199254740991)` |
| `expected_account_id` | nullable before identity known | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `verified_account_id` | optional if independent identity proof before link; required exact linked-account reference where applicable management scope; match expected/explicit selection, verified platform/environment, not invented | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `scope` | — | authorized exact current scope/auth_phase and verified work-goal pair/selection/permission evidence; no silent retarget, no grant or credential; SNS HOLD | `CHECK (jsonb_typeof(scope) = 'object')` |
| `session_usage` | null if no session created | null until actual session acquired; actual NEW -> USABLE/UNUSABLE; USABLE -> UNUSABLE only, never reactivate; exact scope/expiry/permission and qualified evidence; access availability separately derived | `CHECK (session_usage IN ('USABLE', 'UNUSABLE'))` |
| `expires_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `blocked_at` | required for actual invalidation/expiry/revoke/close and before required cleanup; may exist without actual session if runtime fenced | table write contract; immutable identity, otherwise scoped validated transition; CLOSED/BLOCKED requires blocked_at and no USABLE session; cleanup separate. | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `cleanup_state` | null until actual cleanup need; required PENDING when blocked and disposal needed, even if no session ever acquired; failed/unknown stays PENDING; DISPOSED only exact proof | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (cleanup_state IN ('PENDING', 'DISPOSED'))` |
| `cleanup_evidence_id` | required only qualified DISPOSED evidence; no false disposal from logical block | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** metadata allocated → actual session if created → blocked/expired → verified disposal; no implied restoration

**보존:** minimum metadata until cleanup/evidence purpose ends; never credentials/cookies/grants; exact needed nonsecret access generation/cleanup proof; never retain credentials; H02/H04 actual disposal/retention pending

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | C access generations; bounded lifetime except needed cleanup proof |
| 주요 읽기 | current context/gen and expiry; independent cleanup lookup |
| 주요 쓰기 | auth, block/expire/dispose independently of work |
| 변경 특성 | old gen never reusable; no durable secret; no browser IO locks |
| 부하 검토 | critical CAS and cleanup query separate from work payload; stored-only status avoids runtime keepalive; scoped auth transitions/receipt and nonsecret proof only, no grant per poll; test runtime/DB fence and retention |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE access_contexts (
  access_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  platform_id text NOT NULL CHECK (platform_id IN ('PL01', 'PL02', 'PL03', 'PL04', 'PL05', 'PL06', 'PL07')),
  environment text NOT NULL CHECK (environment IN ('MOCK', 'ACTUAL')),
  context_key text NOT NULL CHECK (btrim(context_key) <> ''),
  generation bigint NOT NULL CHECK (generation > 0) CHECK (generation >= 0) CHECK (generation <= 9007199254740991),
  expected_account_id uuid,
  verified_account_id uuid,
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  session_usage text CHECK (session_usage IN ('USABLE', 'UNUSABLE')),
  expires_at timestamptz NOT NULL,
  blocked_at timestamptz,
  cleanup_state text CHECK (cleanup_state IN ('PENDING', 'DISPOSED')),
  cleanup_evidence_id uuid,
  PRIMARY KEY (access_id),
  UNIQUE (owner_id, access_id),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  FOREIGN KEY (owner_id, expected_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  FOREIGN KEY (owner_id, verified_account_id) REFERENCES external_accounts(owner_id, external_account_id),
  CHECK (cleanup_state <> 'DISPOSED' OR cleanup_evidence_id IS NOT NULL),
  CHECK (blocked_at IS NULL OR session_usage IS DISTINCT FROM 'USABLE'),
  CHECK ((scope->>'auth_phase') NOT IN ('CLOSED','BLOCKED') OR (blocked_at IS NOT NULL AND session_usage IS DISTINCT FROM 'USABLE')),
  CHECK (cleanup_state IS NULL OR (blocked_at IS NOT NULL AND session_usage IS DISTINCT FROM 'USABLE')),
  UNIQUE (owner_id, environment, platform_id, context_key, generation)
);
```

</details>

### 8. command_records — 명령 영수증

**역할:** 내부 변경/수락 명령의 단일 재확인 영수증

**행 단위:** owner × command kind × request key 1건; 반복 발생은 history 별도  
**분리 이유:** 내부 쓰기/일괄 수락 영수증·중복 방지의 독립 수명; no duplicate per-work payload

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `command_id` | `uuid` | 안정 명령 영수증 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000017"` | none; supplied by authorized writer | — |
| `owner_id` | `uuid` | 검증 내부 소유자 | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `command_kind` | `text` | 정확 내부 명령 종류 | 필수 (NOT NULL) | `LATEST_COMMIT`, `WORK_CREATE`, `WORK_EDIT`, `WORK_ACCEPT`, `AUTH_OPEN`, `AUTH_FINISH`, `AUTH_REFRESH`, `AUTH_CLOSE`, `ACCOUNT_LINK`, `ACCOUNT_UNLINK`, `TARGET_DISCOVERY`, `TARGET_LINK`, `TARGET_UNLINK`, `LESSON_RETIRE`, `ACCOUNT_RETIRE`, `ACCESS_REVOKE`, `ACCOUNT_SETTINGS_UPDATE`, `DRAFT_SAVE`, `MATERIAL_ACQUIRE`, `MATERIAL_RIGHTS_CHECK`, `DRAFT_DISCARD` | `"LATEST_COMMIT"` | none; supplied by authorized writer | — |
| `request_key` | `text` | 호출자 멱등 키 | 필수 (NOT NULL) | Opaque exact nonsecret key: DRAFT_SAVE 1..64 Unicode scalar values, other current requests 1..256; reject whitespace-only/invalid transport without normalization. Reversible URI encoding for A15; gateway verifies exact key. | `"00000000-0000-4000-8000-000000000014"` | none; supplied by authorized writer | — |
| `request_digest` | `text` | 정규 요청 의미 digest | 선택/조건부 (SQL NULL 가능) | 64 lowercase hex; exact action/scope/base/input | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` | none; supplied by authorized writer | — |
| `state` | `text` | 영수증 처리/만료 기술 상태 | 필수 (NOT NULL) | `reserved`, `committed`, `rejected`, `expired` | `"committed"` | none; supplied by authorized writer | — |
| `target_scope` | `jsonb` | 명령 대상과 범위 | 선택/조건부 (SQL NULL 가능) | object; schema command_scope; unknown fields rejected unless defined dynamic map | `{"action":"WORK_CREATE"}` | none; supplied by authorized writer | [Store_command_scope](DB-JSON-09-RB03.md#schema-store_command_scope) |
| `receipt` | `jsonb` | 확정·거절 결과 최소 근거/정확 참조 | 선택/조건부 (SQL NULL 가능) | object; schema receipt; unknown fields rejected unless defined dynamic map | `{"verdict":"COMMITTED","lesson_id":"00000000-0000-4000-8000-000000000002","latest_change_no":1,"evidence_id":"00000000-0000-4000-8000-000000000024"}` | none; supplied by authorized writer | [Store_receipt](DB-JSON-09-RB03.md#schema-store_receipt) |
| `created_at` | `timestamptz` | 처리 시작 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:00:00Z"` | CURRENT_TIMESTAMP | — |
| `confirmed_at` | `timestamptz` | 명령 결과 확정 시각 | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:05:00Z"` | none; supplied by authorized writer | — |
| `expires_at` | `timestamptz` | 승인된 영수증 만료 시각 | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | SQL NULL | none; supplied by authorized writer | — |

**PK:** `command_id`

**관계·제약 (원본):**
- UNIQUE (owner_id, command_kind, request_key)
- FOREIGN KEY (owner_id) REFERENCES accounts(account_id)
- CHECK ((state IN ('committed','rejected')) = (receipt IS NOT NULL))
- CHECK ((state = 'reserved') = (confirmed_at IS NULL))
- CHECK ((state = 'expired') = (request_digest IS NULL))
- CHECK (state <> 'expired' OR (target_scope IS NULL AND expires_at IS NOT NULL))
- CHECK (state <> 'reserved' OR expires_at IS NULL)
- CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))
- U13 confirmed exact RESERVED LESSON_RETIRE/ACCOUNT_RETIRE/ACCOUNT_UNLINK/TARGET_UNLINK scope + impact_ref is sole durable pre-admission restriction; same-key replay before stale, no generic pending queue, terminal rejection removes only own reservation fence, no timeout release. Current lifecycle/link after accepted transaction independent. W04 evaluates exact overlap under same locks.
- U13 exclude only own exact current reservation during K-025; other overlapping confirmed reservations and unresolved conflicting writes checked under same lock. Known noncommit terminal decision frees only that reservation, never physical/effect claims.
- U13 Conflict is actual incompatibility, not any shared reference: resolve the exact resource/path/incarnation whose use or mutation would be invalidated, ended, denied or destructively changed by the confirmed operation, and the accepted/new goal's required resources/effects (including approved shared impact). Merely referencing the same material, identity or target while removing only a different lesson's link/reference does not conflict if its continued validity/access and proof are protected. Material retirement is separate and requires all protected references absent; unknown actual overlap blocks only the possible affected scope. Do not reserve or lock other owner/lesson work merely because a common material or canonical identity is present.

**인덱스 (원본):**
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `command_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `owner_id` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `command_kind` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(command_kind) <> '')` |
| `request_key` | — | table write contract; immutable identity, otherwise scoped validated transition; Exact scalar nonblank, no normalization, reversible transport before reservation; no silent legacy rewrite. | `nonblank explicit Unicode White_Space set` / `1..64 DRAFT_SAVE, 1..256 otherwise` |
| `request_digest` | required except expired minimized record | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (request_digest ~ '^[0-9a-f]{64}$')` / `CHECK (btrim(request_digest) <> '')` |
| `state` | reserved cannot expire; terminal rejected row stores exact semantic resolution (actual rejection, FAILED_NO_COMMIT, NO_COMMIT_PROVEN) and required proof; no inferred failure or absence from transport/404/410. | same owner+kind+key/digest lookup before stale; exact mutation/receipt commit; unresolved reservation retained; expire only completed and approved deadline | `CHECK state` / `reserved -> expires_at NULL` / `expired -> expires_at present and scope/digest/receipt minimized` |
| `target_scope` | expired minimized record has no active scope | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (jsonb_typeof(target_scope) = 'object')` |
| `receipt` | required committed/rejected; absent reserved/expired; selection_change_no if present is nonnegative safe integer; rejected receipt requires reason_code, exact kind/row and conditional projection rules still enforced by gateway. | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (jsonb_typeof(receipt) = 'object')` |
| `created_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `confirmed_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `expires_at` | reserved null; terminal expiry per adopted policy; R02 30d provisional, no final duration asserted | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** reserved → committed/rejected → expired minimized; unresolved reservation held

**보존:** Exact unresolved command reservations and needed proof protected; expiry duration H04/policy pending; never invent universal 30d.; U05 retain unresolved/needed proof and exact non-reuse fence, no blanket duration adopted; prior result independent of current copy.; U14: Unresolved exact commands never expire/release by delivery failure, read failure, operational resolution or timeout. A15 result and current projections remain independent.; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | Exact accepted/rejected/reserved commands requiring independent recovery; every distinct accepted DRAFT_SAVE minimum receipt per U05; same-key replay no new logical command. |
| 주요 읽기 | exact owner/kind/key lookup; expiry; exact owner/kind/state and target_scope overlap for confirmed retirement/unlink reservations; existing owner/kind key index first; measure before new index. |
| 주요 쓰기 | reserve then atomic effect+result; actual retries no duplicate record; occurrence logged separately |
| 변경 특성 | same key different semantics conflict; unknown expiry cannot authorize new write |
| 부하 검토 | Append/indexed expiry, minimum receipt, no full payload duplication. Measure autosave receipt volume/WAL/lock; do not omit receipt or release unresolved fence without approved equivalent safety. |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE command_records (
  command_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  command_kind text NOT NULL CHECK (btrim(command_kind) <> ''),
  request_key text NOT NULL CHECK (btrim(request_key, U&'\0009\000A\000B\000C\000D\0020\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000') <> '') CHECK (char_length(request_key) BETWEEN 1 AND CASE WHEN command_kind = 'DRAFT_SAVE' THEN 64 ELSE 256 END),
  request_digest text CHECK (request_digest ~ '^[0-9a-f]{64}$') CHECK (btrim(request_digest) <> ''),
  state text NOT NULL CHECK (state IN ('reserved', 'committed', 'rejected', 'expired')),
  target_scope jsonb CHECK (jsonb_typeof(target_scope) = 'object'),
  receipt jsonb CHECK (jsonb_typeof(receipt) = 'object'),
  created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  confirmed_at timestamptz,
  expires_at timestamptz,
  PRIMARY KEY (command_id),
  UNIQUE (owner_id, command_kind, request_key),
  FOREIGN KEY (owner_id) REFERENCES accounts(account_id),
  CHECK ((state IN ('committed','rejected')) = (receipt IS NOT NULL)),
  CHECK ((state = 'reserved') = (confirmed_at IS NULL)),
  CHECK ((state = 'expired') = (request_digest IS NULL)),
  CHECK (state <> 'expired' OR (target_scope IS NULL AND expires_at IS NOT NULL)),
  CHECK (state <> 'reserved' OR expires_at IS NULL),
  CHECK (expires_at IS NULL OR (confirmed_at IS NOT NULL AND expires_at >= confirmed_at))
);
```

</details>

### 9. history — 독립 기록·근거

**역할:** 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완

**행 단위:** 독립 기록 사건/관측/판정/기회 1건, append-only 중 정상 처리  
**분리 이유:** reuse existing history as independent durable log; do not add operation_records duplicate; covers non-work and ownerless records

| Field | 타입 | 내용(의미) | 필수 여부 | 허용 값·범위 | Sample | 기본값/생성 | JSON key/value 정의 |
|---|---|---|---|---|---|---|---|
| `record_id` | `uuid` | 불변 기록 이벤트 ID | 필수 (NOT NULL) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000011"` | none; supplied by authorized writer | — |
| `scope_kind` | `text` | 소유/서비스/미확정 주체 범위 | 필수 (NOT NULL) | `OWNER`, `SERVICE`, `PRE_ACCOUNT` | `"OWNER"` | none; supplied by authorized writer | — |
| `owner_ref` | `uuid` | 최소 opaque 소유 식별; active account FK 아님 | 선택/조건부 (SQL NULL 가능) | UUID; non-nil; stable exact identifier | `"00000000-0000-4000-8000-000000000001"` | none; supplied by authorized writer | — |
| `record_kind` | `text` | 형식화 기록 종류 | 필수 (NOT NULL) | `INTAKE`, `COMMAND`, `PREPARATION`, `APPROVAL`, `ACCEPTANCE`, `ATTEMPT`, `QUERY`, `OBSERVATION`, `JUDGMENT`, `ERROR`, `INCIDENT`, `ACTION`, `MEASUREMENT`, `CLEANUP`, `RETENTION`, `BINDING`, `ACCESS`, `IDENTITY`, `MUTATION`, `RESPONSE`, `EFFECT`, `OPPORTUNITY`, `CONSENT`, `QUALIFICATION` | `"OBSERVATION"` | none; supplied by authorized writer | — |
| `occurred_at` | `timestamptz` | 검증 사건/관측 시각; 불명 null | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:03:00Z"` | none; supplied by authorized writer | — |
| `recorded_at` | `timestamptz` | 서버 기록 시각 | 필수 (NOT NULL) | finite UTC instant; original event time distinct from ingest time | `"2026-12-01T09:05:00Z"` | CURRENT_TIMESTAMP | — |
| `source` | `jsonb` | 출처 종류·컴포넌트·근거 수준·revision | 필수 (NOT NULL) | record_source closed schema; explicit environment MOCK/ACTUAL/INTERNAL, independent source.kind | `{"kind":"OFFICIAL_RULE","component":"mock-choice-1","revision":"mock-choice-1","environment":"MOCK"}` | none; supplied by authorized writer | [Store_record_source](DB-JSON-09-RB03.md#schema-store_record_source) |
| `scope` | `jsonb` | 정확 영향 대상의 비민감 안정 참조 | 필수 (NOT NULL) | object; schema record_scope; unknown fields rejected unless defined dynamic map | `{}` | none; supplied by authorized writer | [Store_record_scope](DB-JSON-04-RB03.md#schema-store_record_scope) |
| `correlation` | `jsonb` | 요청 발생/업무/시도/효과/증거/사건/독립 기회 연결 | 필수 (NOT NULL) | object; schema correlation; unknown fields rejected unless defined dynamic map | `{}` | '{}'::jsonb | [Store_correlation](DB-JSON-09-RB03.md#schema-store_correlation) |
| `facts` | `jsonb` | 종류별 최소 허용된 관측/판정/계측 사실 | 필수 (NOT NULL) | object; schema record_facts; unknown fields rejected unless defined dynamic map | `{"applicability":"APPLICABLE","verdict":"PRESENT","field_key":"obs.title","value":"보컬 레슨","order_ref":"mock-observation-1","query_result":"RETURNED"}` | none; supplied by authorized writer | [Store_record_facts](DB-JSON-09-RB03.md#schema-store_record_facts) |
| `proof_ids` | `uuid[]` | 적격 불변 history 증거 참조 배열 | 필수 (NOT NULL) | UUID array; no null/duplicates/cycles; compatible exact scope; transaction validation | `["00000000-0000-4000-8000-000000000030","00000000-0000-4000-8000-000000000022"]` | ARRAY[]::uuid[] | — |
| `retention_class` | `text` | 보존 목적 분류 | 필수 (NOT NULL) | `COMMAND`, `WORK_EVIDENCE`, `SECURITY`, `OPERATIONS`, `MEASUREMENT`, `CLEANUP` | `"WORK_EVIDENCE"` | none; supplied by authorized writer | — |
| `retention_policy_ref` | `text` | 보존 정책 권위/버전 또는 명시 HOLD | 필수 (NOT NULL) | approved policy ref or explicit HOLD; no invented period | `"H04-PENDING"` | none; supplied by authorized writer | — |
| `retention_until` | `timestamptz` | 정해진 보존 만료 시각 | 선택/조건부 (SQL NULL 가능) | finite UTC instant; original event time distinct from ingest time | SQL NULL | none; supplied by authorized writer | — |

**PK:** `record_id`

**관계·제약 (원본):**
- CHECK ((scope_kind = 'OWNER') = (owner_ref IS NOT NULL))
- U12 exact QUERY/OBSERVATION/QUALIFICATION proof chain, original UNKNOWN judgment link and I-023 scoped retirement. Protect active APPLIED anchors, retirement proof and unresolved effect refs from normal purge. Actual H04/PG/privileges/load pending.
- U13 exact approved impact once in MUTATION history, logical closure vs disposal separate, protect unresolved receipt/effect/claim, active APPLIED anchors, scoped retirement and required minimum proof across inactive objects. H04 actual policy/physical purge pending.
- U14 exact record_kind/facts shape validated by gateway (Store_record_facts anyOf alone is not discriminator); ERROR stage, existing policy IDs, exact unique/disjoint confirmed/possible goal sets, qualified cause and confirmed impact separately. Scope and proof graph exact; immutable occurrence dedup under writer authority, not by equal content. User projections only authorized history and compatible proof. INCIDENT/ACTION resolution proof separate from goal/claim; no raw error or second incident/error table.

**인덱스 (원본):**
- [object Object]
- [object Object]
- [object Object]

**필드별 조건 및 쓰기 규칙:**

| Field | 적용 조건 | 변경/생성 계약 | SQL 컬럼 제약 |
|---|---|---|---|
| `record_id` | — | insert once; same ID same content idempotent | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `scope_kind` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT'))` |
| `owner_ref` | OWNER requires; service/pre-account null; pseudonym not anonymity | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `record_kind` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK allowed record_kind` / `facts schema variant selected by record_kind` |
| `occurred_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `recorded_at` | — | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `source` | — | table write contract; immutable identity, otherwise scoped validated transition | `JSONB object; explicit environment enum` / `trusted source/qualification verification` |
| `scope` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (jsonb_typeof(scope) = 'object')` |
| `correlation` | — | table write contract; immutable identity, otherwise scoped validated transition; U14: Exact occurrence and command/attempt/incident/prior proof where applicable, no duplicate same occurrence, no content-only dedup. | `CHECK (jsonb_typeof(correlation) = 'object')` |
| `facts` | — | table write contract; immutable identity, otherwise scoped validated transition; U14: Immutable event payload, kind-specific typed minimum; ERROR stage/policy/impact sets in existing JSONB only. No raw diagnostic or arbitrary text. | `CHECK (jsonb_typeof(facts) = 'object')` |
| `proof_ids` | — | immutable after insert except approved minimization/purge | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |
| `retention_class` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (retention_class IN ('COMMAND', 'WORK_EVIDENCE', 'SECURITY', 'OPERATIONS', 'MEASUREMENT', 'CLEANUP'))` |
| `retention_policy_ref` | — | table write contract; immutable identity, otherwise scoped validated transition | `CHECK (btrim(retention_policy_ref) <> '')` |
| `retention_until` | nullable if unresolved approved policy/hold; not indefinite license | table write contract; immutable identity, otherwise scoped validated transition | 별도 컬럼 CHECK 없음; 테이블/업무 제약 적용 |

**생애주기:** append immutable fact → later correction/resolution event → purpose-limited controlled minimize/purge

**보존:** H04/H05 policy/authorization/backup pending; preserve needed evidence across active data/receipt deletion; U14: Preserve minimum necessary exact active APPLIED anchors, approval/admission, unresolved commands/effects/claims and retirement/cleanup proof. Known/unknown retention gaps explicit in authorized A25; H04/H05 legal/backup/duration/authorization and physical minimization/purge remain HOLD, no automatic alert or permanent archive license.; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**데이터 변화/부하 특성 (설계 가설, 실측 아님):**

| 관점 | 설계 기준 |
|---|---|
| 데이터 양 | H sum intake + outcomes + necessary evidence + incident/measurement; grows with events and retention |
| 주요 읽기 | exact proof ID, authorized owner/kind/time, incident and occurrence correlation lookup; direct current anchor_ref lookup to qualified observation/query, exact scope retirement lookup. Actual index/load measurement pending. |
| 주요 쓰기 | append-dominant; controlled minimize/purge only, not ordinary UPDATE |
| 변경 특성 | no parent FK cascade; business atomic evidence vs pre-effect fence; independent missingness |
| 부하 검토 | log volume/WAL/index retention cost; typed correlation expression index only when actual query warrants |
| 실측 상태 | hypothesis_not_measured |

<details><summary>정확 PostgreSQL CREATE TABLE 구문</summary>

```sql
CREATE TABLE history (
  record_id uuid NOT NULL,
  scope_kind text NOT NULL CHECK (scope_kind IN ('OWNER', 'SERVICE', 'PRE_ACCOUNT')),
  owner_ref uuid,
  record_kind text NOT NULL CHECK (record_kind IN ('INTAKE', 'COMMAND', 'PREPARATION', 'APPROVAL', 'ACCEPTANCE', 'ATTEMPT', 'QUERY', 'OBSERVATION', 'JUDGMENT', 'ERROR', 'INCIDENT', 'ACTION', 'MEASUREMENT', 'CLEANUP', 'RETENTION', 'BINDING', 'ACCESS', 'IDENTITY', 'MUTATION', 'RESPONSE', 'EFFECT', 'OPPORTUNITY', 'CONSENT', 'QUALIFICATION')),
  occurred_at timestamptz,
  recorded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
  source jsonb NOT NULL CHECK (jsonb_typeof(source) = 'object') CHECK (source ? 'environment' AND jsonb_typeof(source->'environment') = 'string' AND source->>'environment' IN ('MOCK','ACTUAL','INTERNAL')),
  scope jsonb NOT NULL CHECK (jsonb_typeof(scope) = 'object'),
  correlation jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(correlation) = 'object'),
  facts jsonb NOT NULL CHECK (jsonb_typeof(facts) = 'object'),
  proof_ids uuid[] NOT NULL DEFAULT ARRAY[]::uuid[],
  retention_class text NOT NULL CHECK (retention_class IN ('COMMAND', 'WORK_EVIDENCE', 'SECURITY', 'OPERATIONS', 'MEASUREMENT', 'CLEANUP')),
  retention_policy_ref text NOT NULL CHECK (btrim(retention_policy_ref) <> ''),
  retention_until timestamptz,
  PRIMARY KEY (record_id),
  CHECK ((scope_kind = 'OWNER') = (owner_ref IS NOT NULL))
);
```

</details>

## 4. 공통 불변식과 트랜잭션/보안

1. All owner-scoped references are checked server-side from authenticated principal; owner cannot be user-selected. Composite FK where relational; JSON references/proof IDs validated in same guarded transaction, not PostgreSQL FK.
2. Internal writes lock owner row first then exact lesson/request/material/receipt scope in stable order. External canonical locks acquired before owner rows where both needed, deterministic canonical account sorted order; avoid acquiring canonical lock after owner lock. Global canonical lock across old owner links/claims; no DB lock across browser IO. Actual lock protocol test pending.
3. Exact effect reservation before external boundary, durable claim fence and unknown evidence; no actual external execution. Canonical identity namespace and exact parent/NEW/claim overlap proof required.
4. U05 current exact explicit save contract supersedes earlier closed-on-success/422/last-token-only candidates: A11/A12 exact scoped CAS and immutable receipt, no-change confirmed changed=false, DRAFT/APPLIED independent, current view separate.
5. All history writes typed, allowlisted and append-only in normal role, transactional effect evidence or durable outbox; no active parent FK cascade. Separate privileged retention path required. Service incidents/intake possible without account. Unknown/missing explicit. Real monitoring/evaluation HOLD.
6. SQL constraints shown are structural subset. Cross-row JSON schemas, scope/permission, immutability, cycles, claim predicate, access context generation, history proof/retention and command identity enforced by restricted transaction gateway; implementation and database privilege proof pending.
7. All mutable work patches use current locked row and exact goal/effect paths. Global canonical account lock keys acquired in deterministic order before owner/work locks; query all relevant active/unresolved claims including inactive prior owner rows, parent/child/NEW slot/quota. Do not filter by current owner alone. Exact predicate and performance pending real DB tests; no copied claim index as authority.
8. History field catalog extends PREPARATION/ACCEPTANCE/QUERY/ACCESS; independent occurrence/manifest/measurement/incident/cleanup. Business state transition + required evidence atomic, external pre-effect fence durable; no log-only current state.
9. works acceptance: accepted_inputs keys = selection ACCEPTED keys = current_state keys; immutable selection and exact plan/values/consent; goal effect state keys correspond to effect_plan; no accepted_at duplication; material refs derived from actual input paths; read route separate V12 from V03 target. Exact canonical approval covers actual affected plan, binding guard, values and shared effects.
10. Access scope contains exact (work_id,goal_id) pairs, not independent ID sets. Identity proof, generation, account/platform/environment and expiry required before effects; cleanup proof independent. Pending cleanup blocks purge.
11. history records distinguish actual request occurrences, response delivery, independent opportunity, identity, effect, judgment and cleanup; per-kind scope/proof typed and purpose-limited; never duplicate full input or raw secret payload.
12. Physical candidate bigint values exposed as JSON numeric fields must be lossless (safe integer max 9007199254740991); counter exhaustion requires explicit new contract, never wrap. Native IF and implementation remain HOLD.
13. APPLIED exact target UUID -> facts[canonical JSON Pointer][catalog field key]; known fact proof must match owner, target, path, key, value and qualified observation; no stale arrival implies newer observation.
14. restricted transaction gateway: no ordinary direct DML. JSON/array cross-row refs, canonical claims, exact history order/qualification and no-secret rules need actual privilege/transaction proof.
15. Independent native work/goal/effect IDs; accepted input references frozen selection and per-goal immutable approval; no historical source/registration alias required. FC01~07 remain.
16. RQ08: explicit preaccept reprepare/terminate/override removal, immutable receipt before stale check, exact discovery and direct route, no auto account unlink cascade. Current state is not historical command receipt.
17. Exact command kind, immutable receipt projection; independent proof before link; new/normal saved open DRAFT requires save token; controlled verified legacy NULL import is the sole exception; positive usable material.
18. U08 exact work selection and actual route eligibility server-validated; generic support view not permission. Multi-lesson selection independent work groups, no new relation; preaccept end not accepted outcome, one admission set per work.
19. U09 exact verified field requirements/precedence/guarded price and compact provenance within existing preparation/accepted_inputs JSONB; no duplicate values or archive; explicit reuse through existing copy-save CAS/receipt; source/rule/rights/impact recheck before admission.
20. U10: no works.approval in default same-transaction explicit approval/admission; history APPROVAL/CONSENT + accepted_inputs.approved_scope_ref suffice. H03 separate waiting stage inactive, no speculative storage. One works.accepted_at for same atomic admitted set, per-goal admission evidence only.
21. U11 atomically fence exact one-shot dispatch and all canonical claims before external I/O; READ no write guard, DirectStep stored bundle only; actual attempt independent of consume (ATTEMPT.attempt_verdict only N12). No replay/timeout release. Real PG/IPC/egress HOLD.
22. U12 APPLIED one exact qualification anchor per fact, no duplicate time/order/binding; exact scope/order under TX04A. I-023 retirement proof blocks stale resurrection; no implicit unlink, shared fanout or other copy change. No new SQL column/index/table.
23. U12 J-004 atomic terminal judgment and J-017 original ENDED UNKNOWN only; exact causal evidence and separate safe claim release; query outcome, fact, goal result and current state distinct.
24. U13 remove two redundant accounts/lessons.deletion_gate columns; existing command_records RESERVED exact confirmed scope is single preadmission restriction for account/lesson retirement and both unlinks. Under shared canonical/owner locks admission and deletion serialize; read-only preview no gate; known rejection clears only own gate, unknown remains fenced. Accepted lifecycle or link state and actual safety restriction independent.
25. CP-11 / LC-01–04 approved R01. LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도. 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원. 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변. CP-12 / LC-05 approved R01. LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.
26. U15 native excludes legacy aliases and whole historical lesson; transition separate. Exact minimum distinct accepted DRAFT_SAVE receipt per U05, no normalization. Prior QUERY and MEASUREMENT typed scope enforced by gateway; actual PG/load pending.
27. 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.
28. LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.
29. DR-01/02: verified legacy import is controlled, not ordinary API; no fabricated token or arbitrary NULL native draft. Gate normal writes and enforce no token regression; validate migration provenance and restrict direct DML. Restore stronger CHECK only when no legacy NULL remains and import is closed.
30. EX-01 active Store_goal_state in exchange-v03.json enforces READ attempt/query/result combinations. Pinned v0.11 storage structure remains base field catalog; these integrated cross-field constraints take precedence. Exact qualified proof and TX04A result/claim checks mandatory; no new column or state value.

## 5. 사용자 흐름과 데이터 연결

| 사용자 상황 | 데이터 책임 및 변화 |
|---|---|
| 자체 계정 가입/인증/설정 | accounts 및 history. 인증 비밀은 저장하지 않음; 자체 인증 제공자 별도. |
| 신규 작성·자동/명시 저장·복원·확정 | lessons.copies 및 draft_generation, last_save_token, latest_change_no; command_records; materials. 최신본과 편집본 독립 갱신. |
| 자료 제공·재사용 | materials의 불변 blob_ref/digest, 권리/저장 상태; 정확 레슨 참조와 목적 검증. |
| 플랫폼 선택·준비·승인 | works의 selection/preparation/accepted_inputs를 구별. 변경 번호와 고정 승인 입력, 정확 명령 영수증. |
| 외부 인증/대상 연결 | external_accounts, external_targets, access_contexts; owner/환경/정확 세대/권한/폐기. |
| 실행·독립 결과 확인 | works.current_state, history, 정확 외부 대상 및 lessons APPLIED 필드 근거. 저장 조회는 외부 호출 아님. |
| 오류/응답 유실·중복 방지 | command_records의 owner+kind+원본 key, 동일 digest, 정확 현재 상태·영수증·history 구별. A15 query 조회. |
| 관리 종료·연결 해제·물리 파기 | 실제 lifecycle/관계별 조건, 보호 참조와 과거 증거 유지. 레슨 종료는 외부 삭제/물리 파기와 다름. |

## 6. 검증 및 남은 사항

- DDL 9개 관계·97개 컬럼의 이름·순서·타입·NOT NULL과 데이터 사전 전수 대조 일치. JSONB 17개 root 참조 및 127개 활성 참조 정의 연결 확인. 81개 카탈로그 key 활성 대응 확인.
- 15개 JSON root 합성 샘플 subset 통과, SQL NULL 2개 별도. 공식 PostgreSQL/스키마 실행 및 실제 FK/lock/권한/동시성·migration·부하 시험은 미실행. JSON 세부 샘플/조건은 [JSONB 인덱스](DB-JSON-INDEX-RB03.md) 참조.
- Actual PostgreSQL DDL, restricted writer privileges, typed validation and lock/load NOT_RUN. / H04 deletion/retention and IF-01~08 remain HOLD. Actual provider and product gates not run. / LC-01–05 approved R01; exact physical purge/legal/privacy/backup/privileges PG and H04 remain HOLD. 9/97 not minimum proven.
- 물리 폐기는 데이터별 필요성·권리·법적 의무·참조 보호·보안·백업과 실제 근거 소실의 영향을 검증해 확정. 일률 30일 파기 미채택. H04/H05/H06 및 실제 외부 실행 HOLD.

## 원본 기준
- [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) · blob `eba33e4c1947bde336f16e3fdfa8d237da88eef1`
- [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) · blob `94860a93cd69205efbcd85cc5fa0b9bb14bd004e`
- [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) · blob `69d749e6a46e54244c3461a6e1d8306b81df94b1`
- [r02-independent-native-structures-v11.json](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-independent-native-structures-v11.json) · blob `bd379765a0daf912d3ac2c1a30e33d8628f81bd0`
- [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json) · blob `7e8098acd6cfb4ce00d61aef7bee38a7fd2e2fff`
- [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) · blob `a74ea4dcd232d5cef3d7857ee4185d2a461a87a8`

이 문서는 설계 기준에서 뽑은 검토용 프로젝션이며 정본 DDL/계약/제품/배정/승인 상태 변경 없음.
