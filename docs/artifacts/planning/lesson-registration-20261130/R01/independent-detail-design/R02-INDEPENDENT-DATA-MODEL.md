# R01 독립 R02 논리·물리 데이터 모델 초안

- 기준: [D01~D12 승인 원장](r02-decision-register.json) / R01 공통 기준선 f81071636b62
- 상태: 독립 비교용 설계 후보. 제품 스키마/구현/외부 실행 승인 아님.
- 원본: [r02-independent-data-model.json](r02-independent-data-model.json)

## 최소 구조와 존재 이유

| 관계 후보 | 기본 키 | 이유 |
| --- | --- | --- |
| accounts | account_id | independent account ownership/authentication/lifecycle |
| lessons | lesson_id | approved A: identity survives no copies, one FK anchor, no copy/profile/history table |
| materials | material_id | files may be reused, actual destruction requires protection of valid refs, not duplication |
| external_accounts | external_account_id | exact verified external account identity and independently changeable connection; no persistent password/token |
| external_targets | target_id | same actual shared profile/target must have a single conflict/identity anchor even across independently stored lessons; only verified target inserted |
| lesson_targets | lesson_id+target_id | many-to-many target lookup/share impact, independent unlink, and reverse lookup cannot be inferred from APPLIED |
| work_items | work_id | fixed accepted inputs independent of changing latest, one goal per work; nested effects initially serialized; no separate preparation/version/approval/preview/status tables |
| command_records | owner_id+request_key | internal writes independent of work, response-loss recovery; reuse work evidence where sufficient; no generic log table by default |
| material_refs | ref_id | multi-use file protection and reverse lookup, independently enforce cleanup/acceptance races; relation index not duplicated user content; no extra material management UI |

9개 후보 관계이며 테이블 수 확정 아님. 레슨/저장본/프로필/전체 버전은 하나의 레슨 행으로 구성한다.

```mermaid
erDiagram
 ACCOUNTS ||--o{ LESSONS : owns
 ACCOUNTS ||--o{ MATERIALS : owns
 ACCOUNTS ||--o{ EXTERNAL_ACCOUNTS : links
 EXTERNAL_ACCOUNTS ||--o{ EXTERNAL_TARGETS : identifies
 LESSONS ||--o{ LESSON_TARGETS : manages
 EXTERNAL_TARGETS ||--o{ LESSON_TARGETS : referenced
 LESSONS o|--o{ WORK_ITEMS : context
 ACCOUNTS ||--o{ WORK_ITEMS : owns
 EXTERNAL_ACCOUNTS o|--o{ WORK_ITEMS : scope
 EXTERNAL_TARGETS o|--o{ WORK_ITEMS : target
 ACCOUNTS ||--o{ COMMAND_RECORDS : issues
 MATERIALS ||--o{ MATERIAL_REFS : protects
 LESSONS o|--o{ MATERIAL_REFS : copy_use
 WORK_ITEMS o|--o{ MATERIAL_REFS : fixed_input_use
 LESSONS {
 uuid lesson_id PK
 uuid owner_id FK
 text lifecycle
 jsonb copies
 uuid draft_token
 uuid latest_token
 jsonb deletion_gate
 }
```

## 레슨 저장본

```json
{
  "lesson_id": "L001", "owner_id": "U001", "lifecycle": "ACTIVE",
  "copies": {
    "DRAFT": {"content": {"instructor": {}, "lesson": {"title": "보컬 레슨"}, "overrides": {}, "materials": []}},
    "LATEST": {"content": {"instructor": {}, "lesson": {"title": "보컬 레슨"}, "overrides": {}, "materials": []}},
    "APPLIED": {"targets": {"T001": {"facts": {"title": {"last_confirmed": {"value": "보컬 레슨", "evidence_ref": "E001", "confirmed_at": "example-time"}}}}}}
  }
}
```

예시는 형태 설명이며 실데이터 아님. 없는 본은 키 없음. DRAFT/LATEST의 토큰은 버전 보존과 별개이며 부재로 전환되어도 오래된 요청 방지. APPLIED는 서버의 정확 관측 범위 갱신. 외부 계정/대상 연결은 APPLIED 유무와 별개다.

## 제약 및 처리 경계

- PK lessons.lesson_id, owner stable; copies object only allowed keys; absent is not {}, present object not null
- first valid save creates lesson and initial tokens atomically; DRAFT/LATEST independent; no auto deletion when empty
- DRAFT/LATEST tokens not content history, rotate on meaningful writes and removal; keep absent-state token; comparison+patch in one transaction; on commit check exact draft and latest base if relevant; no-change handling keeps existing common contract until IF decision
- Patch current row in transaction using path-scoped JSONB updates; no full stale copies overwrite; APPLIED update with row lock/current facts and exact scope/order evidence; no APPLIED token by default
- Owner integrity: composite unique(owner_id, ID) and scoped FKs/transaction guards across lesson/work/material refs; no client-derived authorization; verify exact external account+target+parent; single external account owner candidate; shared multi-owner policy HOLD
- Target identity unique in verified namespace (external_account_id,kind,canonical_native_key); target relation distinct from copy; no native ID guessed; external account unlink does not remove target/last confirmed values
- For external admission lock exact verified account coordination row briefly to serialize conflict check across target/parent/NEW scope, record durable reservation/unknown in work_items effects before effect; no DB lock across browser I/O; unknown/conflicting scope blocks same effect; no global independent target blocking by business rule; prove scope predicate/index/lock order with R03/R05; actual execution HOLD
- Material ref exactly one lesson copy or work; for lesson copy validate key exists, same-owner and path; immutable bytes; lock material/refs before commit; copy/ref and accepted_input/ref atomic; external file removal is separate
- Commands owner+key UNIQUE, same meaning returns existing result, different meaning conflict preserves original, result atomic with internal effect; owner/receipt retention and expiry unresolved
- Deletion gate before acceptance only exact conflicts, accepted deletion lifecycle DELETING until required cleanup; remove active copies/refs/links by scope, protect work evidence, no implicit external delete; DELETED may retain minimal anchor then purge when permitted; no permanent full body
- Never persist external passwords, OTP, cookies/session/Grant secrets; isolated runtime only, disposal evidence without secret; no monitoring activation

## 논리 개념·관계·상태 매핑

48개 개념, 38개 관계, 16개 상태 축의 저장/파생/임시/비활성 위치는 원본에 모두 연결. 이것은 ID 및 설계 표현 매핑이며 전수 실행 도달성이나 동시성 증명이 아니다.

## 설계 최소성

- lesson_copies, lesson_versions, profiles, sources, platform_rules, previews, validation_results, aggregate tables: omit — approved A, no whole history, unified input, config and derived data; work evidence only when necessary
- external_accounts / external_targets / lesson_targets: retain in candidate — verified identity and link life distinct from copy, shared-target reverse lookup/concurrency/permission; account+target IDs not display names
- material_refs: retain in candidate — reverse lookup/valid references/conditional removal, requires atomic sync with JSON content and acceptance; use purpose and exact locator; no physical duplication
- work_effects / observations / approvals: embed initially — one work owner can serialize bounded updates; independently queryable/concurrent effects may justify separation after test
- command_records: retain for internal writes not covered by work receipts — lost response and exact key/content/result; do not duplicate per-work receipt

## 검증 한계

- 9 relations are candidate, not final table count
- PostgreSQL JSONB and concurrent transaction/FK/lock implementation not tested
- exact FK/index SQL, retention periods, auth provider, accepted input and runtime IF not approved
- 7 platforms designed not activated
