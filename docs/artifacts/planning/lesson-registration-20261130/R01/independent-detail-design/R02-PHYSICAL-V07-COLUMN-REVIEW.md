# R02 v0.7 전체 컬럼 검토 사전

기준 2b513fd1a5641352fb6aab656723848c898a86e0. 독립 후보, 기존 저장소 유지. 자세한 JSON 구조·조건은 [통합 구조 필드 사전](r02-physical-v07-json-schemas.json). 아래 예시는 합성 또는 조건부 값이며 실제 provider 양성 fixture 아님.

## accounts

자체 이용 계정 식별·소유·권리 제한

- 행 단위: 검증된 자체 계정 1개
- 분리 이유: 계정 자체 독립 생애주기 및 소유 FK 필요
- 생애주기: verified create → active → deleting → deleted; actual rights loss restricts immediately
- 부하: {"data_volume":"A active + purpose-limited anchors","read_profile":"every authenticated transaction uses PK; list only own","write_profile":"rare account/settings/gate/lifecycle changes","change_characteristics":"stable identity; short owner lock for own-data changes","load_considerations":"avoid lock across external IO; measure same-owner concurrency","measurement_status":"hypothesis_not_measured"}
- 보존: no unnecessary authentication identifiers after purpose ends; safe references and legal H04

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| account_id | uuid | 안정 자체 계정 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | immutable; first verified account creation |
| issuer | text | 자체 인증 발급자 식별 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "mock-auth" | table write contract; immutable identity, otherwise scoped validated transition |
| subject | text | 발급자가 확인한 자체 인증 주체; 원문 비밀번호 아님 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "synthetic-subject-1" | table write contract; immutable identity, otherwise scoped validated transition |
| lifecycle | text | 자체 계정 생애주기(ST11) | required;  | ["ACTIVE","DELETING","DELETED"] | "ACTIVE" | table write contract; immutable identity, otherwise scoped validated transition |
| settings | jsonb | 승인된 이용 설정만 | required; empty object means no explicit settings | object; schema settings; unknown fields rejected unless defined dynamic map | {"schema_version":"v1"} | table write contract; immutable identity, otherwise scoped validated transition |
| deletion_gate | jsonb | 삭제 수락 전 정확한 충돌 범위 제한·근거 | nullable_or_conditional; present only when active restriction required | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | null | table write contract; immutable identity, otherwise scoped validated transition |
| created_at | timestamptz | 계정 식별 확정 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:00:00Z" | immutable |

## lessons

레슨별 독립 통합 입력과 편집본·최신본·반영본

- 행 단위: 레슨 1개, 저장본은 각 최대 1개
- 분리 이유: D12 A selected; no separate copy/profile/version tables
- 생애주기: first valid save → active even empty copies; explicit delete distinct from draft discard
- 부하: {"data_volume":"L total lessons; max 3 current copies; JSON text bytes = sum of current body + metadata","read_profile":"list narrow projection; detail by owner/id; exact path reverse queries only when required","write_profile":"autosave high, explicit commit and readback occasional; no history body accumulation","change_characteristics":"DRAFT/LATEST/APPLIED same row lock; patch only respective paths; draft generation and latest change independently checked","load_considerations":"JSONB rewrite/TOAST/WAL, list projection, row lock wait; compare separate columns same row if measured material","measurement_status":"hypothesis_not_measured"}
- 보존: active data purge by scope, protect accepted inputs and history independently; H04

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| lesson_id | uuid | 첫 유효 저장 시 확보하는 안정 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000002" | immutable; remains when copies empty |
| owner_id | uuid | 자체 계정 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | immutable; server-derived |
| lifecycle | text | 레슨 생애주기(ST12) | required;  | ["ACTIVE","DELETING","DELETED"] | "ACTIVE" | table write contract; immutable identity, otherwise scoped validated transition |
| copies | jsonb | 종류별 독립 JSONB; absent key != present empty object | required;  | object; schema lesson_copies; unknown fields rejected unless defined dynamic map | {"DRAFT":{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-01T09:01:00Z"},"LATEST":{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"confirmed_at":"2026-12-01T09:00:00Z"},"APPLIED":{"targets":{"00000000-0000-4000-8000-000000000005":{"facts":{"/listing/title":{"obs.title":{"last_confirmed":{"verdict":"PRESENT","value":"보컬 레슨","evidence_id":"00000000-0000-4000-8000-000000000011","confirmed_at":"2026-12-01T09:03:00Z","order_ref":"mock-observation-1"}}}}}}}} | owner save DRAFT; explicit commit LATEST; exact confirmed observation APPLIED; patch current locked row, never whole stale document |
| draft_generation | bigint | 편집본 CAS 세대; 삭제/재생성 시에도 증가 | required;  | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 2 | rotate on actual draft write/discard; not on repeat/no-op |
| last_save_token | text | 최근 실제 편집 저장 요청 식별; 영수증과 구별 | nullable_or_conditional; last successfully stored open draft token when provided; clear only according to exact saved edit contract | opaque exact Unicode string length 1..64 code points; no UUID or trim normalization; NULL if absent | "save-attempt-a" | atomic with current edit content/generation; compare exact raw token, no full command receipt; different attempt token not proof of save |
| latest_change_no | bigint | 최신본 변경 식별 번호; 과거 본문 버전 테이블 아님 | required;  | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 1 | increment on actual explicit latest change; no wrap; exact API exposure HOLD |
| shared_target_links | jsonb | 정확 확인된 공유 외부 프로필 관계만; 개별 등록물 정본은 external_targets.lesson_id | required;  | object; schema shared_links; unknown fields rejected unless defined dynamic map | {} | verified explicit relation/guard update; no inference by title |
| deletion_gate | jsonb | 수락 전 충돌 제한 및 정리 근거 | nullable_or_conditional;  | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | null | table write contract; immutable identity, otherwise scoped validated transition |
| updated_at | timestamptz | 최근 실제 레슨 데이터 변경(전체) | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:05:00Z" | actual scoped update only; not CAS |

## materials

불변 내부 자료 객체와 권리/파기 예약

- 행 단위: 계정 소유의 불변 파일 1개; 외부 URL은 별도 typed ref 가능
- 분리 이유: 자료의 파일 수명 및 재사용을 레슨과 구별; 파일 중복 금지 강제 아님
- 생애주기: available → retiring reservation → verified disposed; unknown stays retiring
- 부하: {"data_volume":"M current/retained immutable files, binary outside DB","read_profile":"exact ref and owner digest lookup; reference reverse query at retirement; legacy source material refs resolve by material PK and verified legacy alias","write_profile":"create and rights/cleanup rare; bytes not overwritten","change_characteristics":"immutable bytes; same-owner transaction gate protects reference/retirement; historical legacy rights projection immutable; current use checks fresh rights","load_considerations":"object-store capacity separate from DB; JSON reference scan and rights enforcement","measurement_status":"hypothesis_not_measured"}
- 보존: valid reference/approved input protected; actual blob and backup cleanup separately verified

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| material_id | uuid | 불변 자료 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000003" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 자료 소유 계정 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | immutable |
| legacy_asset_id | text | 기존 불변 AssetRef의 외부 wire ID; 새 material_id와 동일 의미 아님 | nullable_or_conditional; always unless nullable | opaque legacy Id length 1..256; unique when present | "asset-legacy-a" | immutable after legacy ingest or approved migration |
| legacy_rights_confirmed | boolean | 기존 AssetRef에서 기록된 당시 확인값; 현재 사용 허용은 media_meta와 최신 적격 권리 근거로 별도 판단 | nullable_or_conditional; always unless nullable | true/false, NULL exactly when no legacy_asset_id | true | immutable historical wire projection; no permission grant |
| blob_ref | text | 비공개 객체 저장소 locator; 서명 URL/비밀 제외 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "objects/synthetic-3" | table write contract; immutable identity, otherwise scoped validated transition |
| digest | text | 불변 바이트 SHA-256 | required;  | 64 lowercase hex; verified from bytes | "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" | immutable |
| media_type | text | 실제 확인 MIME type | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "image/png" | table write contract; immutable identity, otherwise scoped validated transition |
| size_bytes | bigint | 파일 바이트 수 | required;  | integer 0..9007199254740991; lossless JSON number in candidate; immutable verified byte count, provider limit separately verified | 120000 | immutable; actual upload limits per rule |
| media_meta | jsonb | 자료 규격·권리·공개/증빙 목적 | required;  | object; schema media_meta; unknown fields rejected unless defined dynamic map | {"width":652,"height":488,"rights_state":"NEEDS_CONFIRMATION"} | table write contract; immutable identity, otherwise scoped validated transition |
| storage_state | text | 실제 파기 관리 기술 상태 | required;  | ["AVAILABLE","RETIRING","DISPOSED"] | "AVAILABLE" | table write contract; immutable identity, otherwise scoped validated transition |
| cleanup | jsonb | 정리 예약/완료/불명 근거 | nullable_or_conditional; required RETIRING/DISPOSED; absent AVAILABLE; actual disposal evidence required DISPOSED | object; schema cleanup; unknown fields rejected unless defined dynamic map | null | table write contract; immutable identity, otherwise scoped validated transition |
| created_at | timestamptz | 자료 등록 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:00:00Z" | table write contract; immutable identity, otherwise scoped validated transition |

## legacy_sources

기존 H1~H3 독립 불변 원본 정본과 H4/H5 source_id 참조. 레슨의 네 번째 저장본이나 모든 과거 최신본 아님.

- 행 단위: one immutable legacy SourceView per source_id; multiple sources independent of lesson; N sources per verified owner
- 분리 이유: existing independent ID, list order and immutable source lifetime cannot be reconstructed from three current lesson copies or history; one new relation candidate sufficient only with verified gateway
- 생애주기: create H1; read H2/H3/H4/H5; no ordinary update; approved retention cleanup only after referenced obligations and source chain protection
- 부하: {"data_volume":"S legacy source rows; text bytes + ordered IDs, no duplicate file bytes; grows per legacy H1 create until authorized retention","read_profile":"H2 owner cursor narrow summary, H3 exact PK/owner and ordered refs, H4/H5/review resolve exact source","write_profile":"append only H1; optional verified retention deletion; no draft auto-save writes","change_characteristics":"stable source row, asset creation/ref and source commit atomically; material reference vs purge uses shared/exclusive row and owner lifecycle locks","load_considerations":"measure text/TOAST/list keyset and reverse ref count; compare array vs ordered child relation at 1/4/20 synthetic refs; no production bound","measurement_status":"hypothesis_not_measured"}
- 보존: H04 actual duration/purge/backup/old cursor signing owner mapping HOLD; retain existing legacy store if lossless migration not proved

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| source_id | text COLLATE "C" | 기존 opaque source ID; wire round trip 및 전역 중복 방지 | required; always unless nullable | 1..256 Unicode chars, exact binary ordering, nonempty | "source-legacy-a" | immutable; no implicit UUID conversion |
| owner_id | uuid | 검증된 자체 계정 소유자; 기존 owner_ref mapping separate evidence | required; always unless nullable | non-nil UUID exact owner | "00000000-0000-4000-8000-000000000001" | immutable; no cross-owner transfer |
| previous_source_id | text COLLATE "C" | 선행 불변 원본 ID; 독립 history chain | nullable_or_conditional; always unless nullable | NULL or exact same-owner existing source Id | "source-legacy-prev" | immutable; prior source must exist and acyclic |
| raw_text | text | 원본의 정확한 원문; Unicode 문자열 그대로 | required; always unless nullable | legacy SourceInput raw_text string; blank permitted only with rights-confirmed valid assets at creation | "보컬 레슨 원본" | immutable; authorized retention deletion only |
| ordered_material_ids | uuid[] | 기존 reuse asset 순서 뒤에 신규 part 순서. material aliases로 정확 AssetRef[] 복원 | required; always unless nullable | one-dimensional ordered non-null distinct non-nil material UUIDs, zero allowed; owner exact; no invented max | ["00000000-0000-4000-8000-000000000003"] | immutable; reference and material retirement locks in same transaction |
| created_at | timestamptz | 기존 UTC 생성 시각; H2 descending timestamp/source_id ordering | required; always unless nullable | canonical UTC seconds; migration must preserve exact old wire string and sort or keep legacy boundary | "2026-12-01T09:00:00Z" | immutable |

## external_accounts

검증 외부 계정의 소유별 관리 연결과 전역 정규 식별

- 행 단위: 소유 계정 × 환경 × 플랫폼 × namespace × 검증 외부 계정 1개
- 분리 이유: 정규 계정/연결 독립과 global fence; no credential/session payload
- 생애주기: verified link/unlink/relink guarded; actual external feature remains HOLD
- 부하: {"data_volume":"E verified owner-account anchors, current + necessary inactive","read_profile":"owner list, exact canonical lookup across owners for fence","write_profile":"rare connect/disconnect; critical rights changes","change_characteristics":"canonical key lock independent of owner; old anchors not auto-deleted","load_considerations":"partial uniqueness and cross-owner claim lookup under stable canonical lock","measurement_status":"hypothesis_not_measured"}
- 보존: retain minimal inactive anchors while unknown effects/claims or proof needed; no raw secrets

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| external_account_id | uuid | 소유별 외부 계정 anchor ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000004" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 내부 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | immutable |
| platform_id | text | 플랫폼 조사 식별자 | required;  | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | "PL01" | table write contract; immutable identity, otherwise scoped validated transition |
| environment | text | 실행/관측 환경 구분 | required;  | ["MOCK","ACTUAL"] | "MOCK" | table write contract; immutable identity, otherwise scoped validated transition |
| identity_namespace | text | 플랫폼·환경에 맞는 검증 계정 namespace | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "mock-account-v1" | table write contract; immutable identity, otherwise scoped validated transition |
| native_account_key | text | 검증한 외부 고유 식별값; 표시명 아님 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "synthetic-account-1" | table write contract; immutable identity, otherwise scoped validated transition |
| link_state | text | 관리 연결(ST14); 접근 권한 자체 아님 | required;  | ["LINKED","UNLINKED"] | "LINKED" | table write contract; immutable identity, otherwise scoped validated transition |
| identity_evidence_id | uuid | 검증된 정확 identity evidence history ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000021" | table write contract; immutable identity, otherwise scoped validated transition |
| access_restriction | jsonb | 권리 상실/정리 범위 | nullable_or_conditional;  | object; schema deletion_gate; unknown fields rejected unless defined dynamic map | null | table write contract; immutable identity, otherwise scoped validated transition |
| updated_at | timestamptz | 최근 연결/권리 변경 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:00:00Z" | table write contract; immutable identity, otherwise scoped validated transition |

## external_targets

정확 외부 대상과 개별 레슨 관리 연결 정본

- 행 단위: 검증 owner-specific 외부 계정 내 정확 대상 1개
- 분리 이유: 정확 외부 식별/관계·공유 영향/업무 참조. 프로필 본문 레슨별 보존
- 생애주기: verified anchor creation; binding independent of external existence and APPLIED
- 부하: {"data_volume":"T verified identities; no external content copy here","read_profile":"exact identity/parent/binding; reverse lookup by lesson","write_profile":"rare verified create/binding; late completion protected","change_characteristics":"shared impact separately verified; no implicit multi-lesson exclusive binding","load_considerations":"canonical namespace and binding CAS; parent traversal, cycle test","measurement_status":"hypothesis_not_measured"}
- 보존: do not purge while proof/claim/retained linkage needs identity

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| target_id | uuid | 검증 대상 anchor | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000005" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 내부 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | immutable |
| external_account_id | uuid | 정확 검증 외부 계정 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000004" | immutable |
| kind | text | 외부 대상 종류 V06 | required;  | ["PRODUCT","CLASS","SERVICE_RELATION","FIELD_RELATION","PROFILE","POST","CHILD_ITEM"] | "PRODUCT" | table write contract; immutable identity, otherwise scoped validated transition |
| identity_namespace | text | 대상의 검증 namespace | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "mock-product-v1" | table write contract; immutable identity, otherwise scoped validated transition |
| native_object_key | text | 검증 native 대상 식별; 부모 범위 필요한 경우 namespace 포함 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "synthetic-product-1" | table write contract; immutable identity, otherwise scoped validated transition |
| parent_target_id | uuid | 동일 계정의 검증 상위 대상 | nullable_or_conditional; required when native namespace or rule requires parent; no cycle | UUID; non-nil; stable exact identifier | null | table write contract; immutable identity, otherwise scoped validated transition |
| management_scope | text | 개별 등록물 또는 계정 공유 대상; 미확인 scope 보류 | required;  | ["LESSON_EXCLUSIVE","ACCOUNT_SHARED"] | "LESSON_EXCLUSIVE" | table write contract; immutable identity, otherwise scoped validated transition |
| lesson_id | uuid | 개별 등록물의 현재 내부 관리 연결 단일 정본 | nullable_or_conditional; only LESSON_EXCLUSIVE, null if unlinked; shared profile not exclusive | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000002" | exact binding CAS and event atomic; late result cannot overwrite unlink |
| binding_token | uuid | 현재 연결 사건 guard; 최초·해제·재연결에서 변화 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000012" | change only actual authorized binding transition |
| identity_evidence_id | uuid | 정확 identity proof | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000022" | table write contract; immutable identity, otherwise scoped validated transition |

## works

한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합

- 행 단위: 하나의 사용자 요청; 내부 UUID별 개별 목표, 현재 effect/dispatch; 과거 사실 history
- 분리 이유: request/goal/attempt/effect logical semantics preserved by keyed maps and history, reference replay 18/18; no separate physical relation unless proven necessary
- 생애주기: selection → preparation → exact acceptance → independent goal execution/verification/ended; unresolved fence retained after ended
- 부하: {"data_volume":"W requests; goals bounded by actual selection, current effects/dispatches only; immutable inputs separate; no history growth inside works; legacy-only compatibility map separate from new goal state, no duplicate authoritative payload","read_profile":"owner work list narrow, detail exact work/goal; global active/unknown claim lookup across canonical identities","write_profile":"preaccept selection/preparation; atomic accepted input; frequent per-goal state patches; append history","change_characteristics":"same row locks; cold accepted_inputs unchanged; active state bounded by required effects, no whole stale document writes","load_considerations":"actual JSONB hot rewrite/WAL/TOAST/lock contention and global exact claim scans; compare 10 effect split if measured; immutable effect plan and typed ref scans; no duplicate hot copy of effect plan; test exact opaque registration lookup across works and legacy mapping; separate registration relation if constraints/load cannot be verified","measurement_status":"hypothesis_not_measured"}
- 보존: accepted inputs and required claims until safe; old attempt/observation/judgment facts independent history; purpose-limited cleanup

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| work_id | uuid | 안정 요청 ID (기존 request_id 의미) | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000006" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 요청 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | table write contract; immutable identity, otherwise scoped validated transition |
| lesson_id | uuid | 레슨 기반 요청의 안정 참조 | nullable_or_conditional; null for legitimate non-lesson request/public inquiry | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000002" | table write contract; immutable identity, otherwise scoped validated transition |
| environment | text | 실행 환경 | required;  | ["MOCK","ACTUAL"] | "MOCK" | table write contract; immutable identity, otherwise scoped validated transition |
| selection_change_no | bigint | 선택 집합 변경 식별 | required;  | integer 0..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 1 | table write contract; immutable identity, otherwise scoped validated transition |
| created_at | timestamptz | 요청 생성 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:00:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| accepted_at | timestamptz | 한 요청의 정확 수락 집합 원자 확정 시각; 개별 목표 수락 시각 중복 저장 안 함 | nullable_or_conditional;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:02:00Z" | set once when exact accepted set committed |
| selection | jsonb | 목표 ID별 요청 지정 및 처분; 수락 후 동결 | required;  | typed object/map selection | {"00000000-0000-4000-8000-000000000007":{"platform_id":"PL01","goal_key":"PL01-Q01","operation":"READ","external_account_id":"00000000-0000-4000-8000-000000000004","target":{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"},"query":{"route":"MANAGEMENT","path":"/listing"},"disposition":"ACCEPTED"}} | authorized scoped update; immutable identity and accepted input |
| preparation | jsonb | 현재 준비값; 수락 후 불필요 준비 제거 | required;  | typed object/map preparations | {} | authorized scoped update; immutable identity and accepted input |
| legacy_contexts | jsonb | 기존 등록 준비 문맥: opaque registration ID별 source/selector/revision 및 legacy-only projection; 기존 원본을 동결 참조하고 새 목표에 중복 정본을 만들지 않음 | required; legacy only; full provider mapping, actual cutover HOLD | closed map keyed exact legacy Id -> legacy_context; {} when none; unsupported/unaccepted registration allowed independent of accepted goal | {} | mutable preaccept exact revision; accepted basis immutable; existing goal state separate; no raw grant/cookie/credential |
| approval | jsonb | 정보 승인과 효과 범위 승인 | nullable_or_conditional; mutation acceptance needs exact approval; READ may have null | typed object/map approval | null | authorized scoped update; immutable identity and accepted input |
| accepted_inputs | jsonb | 수락 목표별 실제 값·효과 계획·동의; 고정 입력 및 수락 집합 정본 | nullable_or_conditional; null before acceptance; nonempty map after acceptance | typed object/map accepted_inputs | {"00000000-0000-4000-8000-000000000007":{"rule_ref":"mock-rule-v1","apply_values":{},"shared_impact":[],"prep_token":"00000000-0000-4000-8000-000000000016","effect_plan":{},"consents":[]}} | set atomically once; controlled retention only |
| current_state | jsonb | 목표·효과·현재 dispatch/claim 상태; 효과 계획은 accepted_inputs 참조 | required;  | typed object/map current_state | {"00000000-0000-4000-8000-000000000007":{"phase":"ENDED","result":"CONFIRMED","effects":{},"dispatches":{},"ended_at":"2026-12-01T09:04:00Z","result_evidence_id":"00000000-0000-4000-8000-000000000025","query_result":"RETURNED","attempt_verdict":"ATTEMPTED"}} | current row lock and exact path patch; append evidence atomically |
| updated_at | timestamptz | 최근 실제 업무 상태 변경 | required;  | finite UTC instant; not CAS | "2026-12-01T09:04:00Z" | authorized scoped update; immutable identity and accepted input |

## access_contexts

접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB

- 행 단위: 인증/접근 문맥의 독립 generation 1개; 비밀 제외
- 분리 이유: 기존 R02 독립 접근 수명·폐기 계약 재사용. actual session in isolated runtime
- 생애주기: metadata allocated → actual session if created → blocked/expired → verified disposal; no implied restoration
- 부하: {"data_volume":"C access generations; bounded lifetime except needed cleanup proof","read_profile":"current context/gen and expiry; independent cleanup lookup","write_profile":"auth, block/expire/dispose independently of work","change_characteristics":"old gen never reusable; no durable secret; no browser IO locks","load_considerations":"critical CAS and cleanup query separate from work payload","measurement_status":"hypothesis_not_measured"}
- 보존: minimum metadata until cleanup/evidence purpose ends; never credentials/cookies/grants

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| access_id | uuid | 문맥 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000008" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 자체 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | table write contract; immutable identity, otherwise scoped validated transition |
| platform_id | text | 외부 플랫폼 | required;  | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | "PL01" | table write contract; immutable identity, otherwise scoped validated transition |
| environment | text | 인증 환경 | required;  | ["MOCK","ACTUAL"] | "MOCK" | table write contract; immutable identity, otherwise scoped validated transition |
| context_key | text | 환경·플랫폼·소유자 범위의 논리 접근 문맥 키 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "mock-context-1" | table write contract; immutable identity, otherwise scoped validated transition |
| generation | bigint | 동일 문맥 generation; 이전 재활성화 금지 | required;  | integer 1..9007199254740991; lossless JSON number in candidate; server-managed generation/number; no wrap | 1 | table write contract; immutable identity, otherwise scoped validated transition |
| expected_account_id | uuid | 사용자가 지정한 기대 계정 | nullable_or_conditional; nullable before identity known | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000004" | table write contract; immutable identity, otherwise scoped validated transition |
| verified_account_id | uuid | 독립 검증한 실제 계정 | nullable_or_conditional; required for management effects; match expected if given | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000004" | table write contract; immutable identity, otherwise scoped validated transition |
| scope | jsonb | 검증 목적·업무/개별 목표 쌍·대상·기간/동의 범위 | required;  | object; schema access_scope; unknown fields rejected unless defined dynamic map | {"purpose":"MANAGEMENT_READ","goals":[{"work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007"}],"target_ids":["00000000-0000-4000-8000-000000000005"],"sharing_consent":false} | table write contract; immutable identity, otherwise scoped validated transition |
| session_usage | text | 실제 생성 세션의 사용 가능성 ST15 | nullable_or_conditional; null if no session created | ["USABLE","UNUSABLE"] | "UNUSABLE" | table write contract; immutable identity, otherwise scoped validated transition |
| expires_at | timestamptz | 접근 만료 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:05:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| blocked_at | timestamptz | 사용 차단 시각 | nullable_or_conditional;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:05:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| cleanup_state | text | 폐기 의무가 있을 때 ST16 | nullable_or_conditional; null if no cleanup required; not inferred from block | ["PENDING","DISPOSED"] | "DISPOSED" | table write contract; immutable identity, otherwise scoped validated transition |
| cleanup_evidence_id | uuid | 실제 폐기 증거 | nullable_or_conditional; required if DISPOSED | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000023" | table write contract; immutable identity, otherwise scoped validated transition |

## command_records

내부 변경/수락 명령의 단일 재확인 영수증

- 행 단위: owner × command kind × request key 1건; 반복 발생은 history 별도
- 분리 이유: 내부 쓰기/일괄 수락 영수증·중복 방지의 독립 수명; no duplicate per-work payload
- 생애주기: reserved → committed/rejected → expired minimized; unresolved reservation held
- 부하: {"data_volume":"Ccmd accepted/rejected/reserved commands requiring independent recovery; auto-save can use last token not receipt per adopted scope","read_profile":"exact owner/kind/key lookup; expiry","write_profile":"reserve then atomic effect+result; actual retries no duplicate record; occurrence logged separately","change_characteristics":"same key different semantics conflict; unknown expiry cannot authorize new write","load_considerations":"append and indexed expiry; no full payload duplication; high-frequency draft receipt omission conditional","measurement_status":"hypothesis_not_measured"}
- 보존: provisional 30d receipt contract not global retention; protect unresolved and minimal expiry fence

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| command_id | uuid | 안정 명령 영수증 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000017" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_id | uuid | 검증 내부 소유자 | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | table write contract; immutable identity, otherwise scoped validated transition |
| command_kind | text | 정확 내부 명령 종류 | required;  | nonempty exact UTF-8 string; normalized only by documented contract | "COMMIT_LESSON" | table write contract; immutable identity, otherwise scoped validated transition |
| request_key | text | 호출자 멱등 키 | required;  | new route lowercase UUID; legacy nonempty key only where compatible; not auth secret | "00000000-0000-4000-8000-000000000014" | table write contract; immutable identity, otherwise scoped validated transition |
| request_digest | text | 정규 요청 의미 digest | nullable_or_conditional; required except expired minimized record | 64 lowercase hex; exact action/scope/base/input | "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" | table write contract; immutable identity, otherwise scoped validated transition |
| state | text | 영수증 처리/만료 기술 상태 | required; reserved cannot expire; rejected receipt explicitly distinguishes no_commit_proven when qualified proof exists | ["reserved","committed","rejected","expired"] | "committed" | same owner+kind+key/digest lookup before stale; exact mutation/receipt commit; unresolved reservation retained; expire only completed and approved deadline |
| target_scope | jsonb | 명령 대상과 범위 | nullable_or_conditional; expired minimized record has no active scope | object; schema command_scope; unknown fields rejected unless defined dynamic map | {"lesson_id":"00000000-0000-4000-8000-000000000002","action":"COMMIT_LESSON"} | table write contract; immutable identity, otherwise scoped validated transition |
| receipt | jsonb | 확정·거절 결과 최소 근거/정확 참조 | nullable_or_conditional; required committed/rejected; absent reserved/expired | object; schema receipt; unknown fields rejected unless defined dynamic map | {"verdict":"COMMITTED","lesson_id":"00000000-0000-4000-8000-000000000002","latest_change_no":1,"evidence_id":"00000000-0000-4000-8000-000000000024"} | table write contract; immutable identity, otherwise scoped validated transition |
| created_at | timestamptz | 처리 시작 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:00:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| confirmed_at | timestamptz | 명령 결과 확정 시각 | nullable_or_conditional;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:05:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| expires_at | timestamptz | 승인된 영수증 만료 시각 | nullable_or_conditional; reserved null; terminal expiry per adopted policy; R02 30d provisional, no final duration asserted | finite UTC instant; original event time distinct from ingest time | null | table write contract; immutable identity, otherwise scoped validated transition |

## history

독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완

- 행 단위: 독립 기록 사건/관측/판정/기회 1건, append-only 중 정상 처리
- 분리 이유: reuse existing history as independent durable log; do not add operation_records duplicate; covers non-work and ownerless records
- 생애주기: append immutable fact → later correction/resolution event → purpose-limited controlled minimize/purge
- 부하: {"data_volume":"H sum intake + outcomes + necessary evidence + incident/measurement; grows with events and retention","read_profile":"exact proof ID, authorized owner/kind/time, incident and occurrence correlation lookup","write_profile":"append-dominant; controlled minimize/purge only, not ordinary UPDATE","change_characteristics":"no parent FK cascade; business atomic evidence vs pre-effect fence; independent missingness","load_considerations":"log volume/WAL/index retention cost; typed correlation expression index only when actual query warrants","measurement_status":"hypothesis_not_measured"}
- 보존: H04/H05 policy/authorization/backup pending; preserve needed evidence across active data/receipt deletion

| 필드 | 타입 | 의미 | 필수/조건 | 범위 | 예시 | 변경 |
|---|---|---|---|---|---|---|
| record_id | uuid | 불변 기록 이벤트 ID | required;  | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000011" | insert once; same ID same content idempotent |
| scope_kind | text | 소유/서비스/미확정 주체 범위 | required;  | ["OWNER","SERVICE","PRE_ACCOUNT"] | "OWNER" | table write contract; immutable identity, otherwise scoped validated transition |
| owner_ref | uuid | 최소 opaque 소유 식별; active account FK 아님 | nullable_or_conditional; OWNER requires; service/pre-account null; pseudonym not anonymity | UUID; non-nil; stable exact identifier | "00000000-0000-4000-8000-000000000001" | table write contract; immutable identity, otherwise scoped validated transition |
| record_kind | text | 형식화 기록 종류 | required;  | ["INTAKE","COMMAND","PREPARATION","APPROVAL","ACCEPTANCE","ATTEMPT","QUERY","OBSERVATION","JUDGMENT","ERROR","INCIDENT","ACTION","MEASUREMENT","CLEANUP","RETENTION","BINDING","ACCESS","IDENTITY","MUTATION","RESPONSE","EFFECT","OPPORTUNITY","CONSENT","QUALIFICATION"] | "OBSERVATION" | table write contract; immutable identity, otherwise scoped validated transition |
| occurred_at | timestamptz | 검증 사건/관측 시각; 불명 null | nullable_or_conditional;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:03:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| recorded_at | timestamptz | 서버 기록 시각 | required;  | finite UTC instant; original event time distinct from ingest time | "2026-12-01T09:05:00Z" | table write contract; immutable identity, otherwise scoped validated transition |
| source | jsonb | 출처 종류·컴포넌트·근거 수준·revision | required;  | record_source closed schema; explicit environment MOCK/ACTUAL/INTERNAL, independent source.kind | {"kind":"MOCK","component":"fixture","revision":"v1","environment":"MOCK"} | table write contract; immutable identity, otherwise scoped validated transition |
| scope | jsonb | 정확 영향 대상의 비민감 안정 참조 | required;  | object; schema record_scope; unknown fields rejected unless defined dynamic map | {"lesson_id":"00000000-0000-4000-8000-000000000002","target_id":"00000000-0000-4000-8000-000000000005","work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007","path":"/listing/title"} | table write contract; immutable identity, otherwise scoped validated transition |
| correlation | jsonb | 요청 발생/업무/시도/효과/증거/사건/독립 기회 연결 | required;  | object; schema correlation; unknown fields rejected unless defined dynamic map | {"occurrence_id":"00000000-0000-4000-8000-000000000015","attempt_id":"00000000-0000-4000-8000-000000000009"} | table write contract; immutable identity, otherwise scoped validated transition |
| facts | jsonb | 종류별 최소 허용된 관측/판정/계측 사실 | required;  | object; schema record_facts; unknown fields rejected unless defined dynamic map | {"applicability":"APPLICABLE","verdict":"PRESENT","field_key":"obs.title","value":"보컬 레슨","order_ref":"mock-observation-1","query_result":"RETURNED"} | table write contract; immutable identity, otherwise scoped validated transition |
| proof_ids | uuid[] | 적격 불변 history 증거 참조 배열 | required;  | UUID array; no null/duplicates/cycles; compatible exact scope; transaction validation | ["00000000-0000-4000-8000-000000000030","00000000-0000-4000-8000-000000000022"] | immutable after insert except approved minimization/purge |
| retention_class | text | 보존 목적 분류 | required;  | ["COMMAND","WORK_EVIDENCE","SECURITY","OPERATIONS","MEASUREMENT","CLEANUP"] | "WORK_EVIDENCE" | table write contract; immutable identity, otherwise scoped validated transition |
| retention_policy_ref | text | 보존 정책 권위/버전 또는 명시 HOLD | required;  | approved policy ref or explicit HOLD; no invented period | "H04-PENDING" | table write contract; immutable identity, otherwise scoped validated transition |
| retention_until | timestamptz | 정해진 보존 만료 시각 | nullable_or_conditional; nullable if unresolved approved policy/hold; not indefinite license | finite UTC instant; original event time distinct from ingest time | null | table write contract; immutable identity, otherwise scoped validated transition |
