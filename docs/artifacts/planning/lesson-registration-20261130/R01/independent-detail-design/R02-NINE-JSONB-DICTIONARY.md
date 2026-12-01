# JSONB 내부 데이터 사전 v0.4

[정형 원본](r02-nine-json-schemas.json) · [조사 그룹 대조](r02-nine-platform-trace.json) · [합성 행 예시](r02-nine-fixture.json)

object closed fields; ref named schema; map typed dynamic keys; array; scalar; catalog_value typed by exact catalog key; record_facts variant by record_kind; conditions must be enforced by transaction gateway

- All field entries include type, range, sample, requiredness, meaning, change; reference example points to named schema, composed concrete samples validated in separate fixture.
- Common/override catalog keyed by semantic fields; unknown provider enum/length/requiredness is not invented. Group-level fields vs exact native controls still need R02/R05 verification. Domain input and observation distinct, history never raw body/secret.
- JSON field presence UNSET = absent; CLEAR explicitly removes, VALUE including 0/false valid where typed. No untyped arbitrary values. APPLIED observation values validated by catalog, field+target+scope evidence.
- Reference examples are separate typed field samples; row fixture carries exact cross-table proof IDs. No actual support/official limit inferred.
- Dynamic APPLIED map uses exact canonical JSON Pointer then exact observation field key. Raw observations use catalog scalar/object type, not VALUE wrapper. Observed raw value may not contain internal material_id; observed_media and observed_credential are separate. Exact proof/rights/field rules require writer and actual provider verification.
- All concrete sample fields are illustrative synthetic values. For generic catalog_value sample the chosen field is lesson.title (input) or obs.title (observation); map keys determine actual type. Examples do not establish provider support.

## material_ref

불변 내부 자료 또는 검증 공개 URL의 용도별 참조

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| material_id | string | optional_or_conditional; exactly one of material_id or public_url | 내부 자료 ID | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| public_url | string | optional_or_conditional; exactly one of material_id or public_url | 공개 외부 자료 URL | https/http public URL, no credential/query secret; provider allowlist and rights checked | `https://example.invalid/lesson` | authorized scoped change; schema applies at every write |
| role | string | required; optional unless stated | 자료 용도 | ["PROFILE","LISTING_MAIN","LISTING_DETAIL","THUMBNAIL","BODY_IMAGE","VIDEO","PORTFOLIO","CREDENTIAL_PROOF","CURRICULUM","BACKGROUND","OTHER_VERIFIED"] | `LISTING_MAIN` | authorized scoped change; schema applies at every write |
| position | integer | required; optional unless stated | 순서 | safe integer 0..9007199254740991 in JSON; no rounding | `0` | authorized scoped change; schema applies at every write |
| caption | string | optional_or_conditional; optional unless stated | 사용자가 지정한 설명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| publication_evidence_id | string | optional_or_conditional; required before affected external publication | 공개/사용 권리 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |

- exactly one material_id/public_url; owner and rights verified; no auto-import observed media

## price

사용자 작성 가격 의미; 표시 총액과 구별

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| amount | integer | optional_or_conditional; independently supplied in internal partial input; required only for actual monetary interpretation/conversion as verified by rule | 명시 금액 | safe integer 0..9007199254740991 in JSON; no rounding | `200000` | authorized scoped change; schema applies at every write |
| currency | string | optional_or_conditional; independently supplied in internal partial input; required only for actual monetary interpretation/conversion as verified by rule | ISO currency code; KRW integer won, other currencies minor-unit rule separately verified | ["KRW"] | `KRW` | authorized scoped change; schema applies at every write |
| basis | string | optional_or_conditional; independently supplied in internal partial input; required only for actual monetary interpretation/conversion as verified by rule | 금액 적용 단위 | ["PACKAGE","PER_SESSION","PER_HOUR","OTHER_VERIFIED","UNSPECIFIED"] | `PACKAGE` | authorized scoped change; schema applies at every write |
| sessions | integer | optional_or_conditional; optional unless stated | 회차 수 | safe integer 1..9007199254740991 in JSON; no rounding | `4` | authorized scoped change; schema applies at every write |
| minutes_per_session | integer | optional_or_conditional; optional unless stated | 회당 분 | safe integer 1..9007199254740991 in JSON; no rounding | `60` | authorized scoped change; schema applies at every write |
| tax | string | optional_or_conditional; optional unless stated | 세금 조건 | ["INCLUDED","EXCLUDED","UNKNOWN"] | `INCLUDED` | authorized scoped change; schema applies at every write |
| notes | string | optional_or_conditional; optional unless stated | 가격 조건 | nonempty UTF-8; platform limits only from versioned verified rules | `예시 조건` | authorized scoped change; schema applies at every write |

- UNSPECIFIED permits internal draft/latest storage but never assumed conversion; verified platform rules before prepare
- partial object allowed, but no implicit currency/basis/amount; prepare must validate exact required values before price conversion; no empty object interpreted as confirmed price

## package

패키지별 가격·제공 내용

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| key | string | required; optional unless stated | 패키지 식별 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| title | string | optional_or_conditional; optional unless stated | 단계명 | nonempty UTF-8; platform limits only from versioned verified rules | `기본` | authorized scoped change; schema applies at every write |
| description | string | optional_or_conditional; optional unless stated | 제공 설명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| price | ref:price | optional_or_conditional; optional unless stated | 패키지 금액/단위 | defined price | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` | authorized scoped change; schema applies at every write |
| work_days | integer | optional_or_conditional; optional unless stated | 작업일 수 | safe integer 1..9007199254740991 in JSON; no rounding | `3` | authorized scoped change; schema applies at every write |
| revision_count | integer | optional_or_conditional; optional unless stated | 수정 횟수; 0 가능 | safe integer 0..9007199254740991 in JSON; no rounding | `0` | authorized scoped change; schema applies at every write |
| inclusions | array<string> | optional_or_conditional; optional unless stated | 포함 항목의 정확 선택 코드 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| options | array<ref:add_option> | optional_or_conditional; optional unless stated | 추가 옵션 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |

- no provider limits inferred

## add_option

추가 가격 및 수량의 의미

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 추가 옵션 종류 | ["FAST_WORK","ADDITIONAL_REVISION","EXTRA_SESSION_MINUTES","EXTRA_SESSION_COUNT","MATERIAL_COST","ROOM_HOURS","CUSTOM"] | `FAST_WORK` | authorized scoped change; schema applies at every write |
| title | string | optional_or_conditional; optional unless stated | 맞춤 옵션 설명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| quantity | integer | optional_or_conditional; optional unless stated | 옵션 수량 | safe integer 1..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| unit | string | optional_or_conditional; optional unless stated | 옵션 수량 단위 | ["MINUTE","SESSION","DAY","HOUR","COUNT","NONE"] | `MINUTE` | authorized scoped change; schema applies at every write |
| price | ref:price | optional_or_conditional; optional unless stated | 추가 금액 | defined price | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` | authorized scoped change; schema applies at every write |

- conditional required fields from verified rule; no unit default

## credential

공개 가능한 강사 이력

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 이력 구분 | ["SECONDARY_EDUCATION","EDUCATION","TRAINING","EXPERIENCE","QUALIFICATION","OTHER_VERIFIED"] | `SECONDARY_EDUCATION` | authorized scoped change; schema applies at every write |
| label | string | required; optional unless stated | 이력 내용 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| organization | string | optional_or_conditional; optional unless stated | 기관 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| period | string | optional_or_conditional; optional unless stated | 사용자 제공 기간 표시 | nonempty UTF-8; platform limits only from versioned verified rules | `2025` | authorized scoped change; schema applies at every write |
| proof_refs | array<ref:material_ref> | optional_or_conditional; optional unless stated | 공개/증빙 용도 자료 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |

- identity documents and payout secrets excluded

## curriculum_item

순서 있는 회차/단계

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| position | integer | required; optional unless stated | 순서 | safe integer 0..9007199254740991 in JSON; no rounding | `0` | authorized scoped change; schema applies at every write |
| title | string | required; optional unless stated | 회차/단계 제목 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| description | string | optional_or_conditional; optional unless stated | 설명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| minutes | integer | optional_or_conditional; optional unless stated | 회차 분 | safe integer 1..9007199254740991 in JSON; no rounding | `60` | authorized scoped change; schema applies at every write |
| materials | array<ref:material_ref> | optional_or_conditional; optional unless stated | 해당 회차 자료 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |



## location

실제 레슨 또는 강사 활동 위치

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| mode | string | optional_or_conditional; optional unless stated | 진행 방식 | ["ONLINE","OFFLINE","BOTH","OTHER_VERIFIED"] | `ONLINE` | authorized scoped change; schema applies at every write |
| region | string | optional_or_conditional; optional unless stated | 지역명/검증 코드 | nonempty UTF-8; platform limits only from versioned verified rules | `예시 지역` | authorized scoped change; schema applies at every write |
| detail | string | optional_or_conditional; optional unless stated | 상세 지역 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| address | string | optional_or_conditional; optional unless stated | 정확 주소; 사용자 입력/공개 동의 필요 | nonempty UTF-8; platform limits only from versioned verified rules | `예시 주소` | authorized scoped change; schema applies at every write |
| radius_m | integer | optional_or_conditional; optional unless stated | 이동 범위 미터 | safe integer 0..9007199254740991 in JSON; no rounding | `1000` | authorized scoped change; schema applies at every write |
| publish_address | boolean | optional_or_conditional; optional unless stated | 주소 공개 의사 | true or false | `false` | authorized scoped change; schema applies at every write |

- no automatic publication or inferred address

## delivery

모집 및 참여 조건

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| mode | string | optional_or_conditional; optional unless stated | 진행 형태 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| recruitment | string | optional_or_conditional; optional unless stated | 모집 형태 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| participants_min | integer | optional_or_conditional; optional unless stated | 최소 인원 | safe integer 1..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| participants_max | integer | optional_or_conditional; optional unless stated | 최대 인원 | safe integer 1..9007199254740991 in JSON; no rounding | `4` | authorized scoped change; schema applies at every write |
| audience | string | optional_or_conditional; optional unless stated | 대상 설명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |

- min<=max when both; provider code set verified separately

## qa

질문과 답변

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| question_id | string | optional_or_conditional; optional unless stated | 플랫폼 고정 질문 식별(있을 때) | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| question | string | optional_or_conditional; optional unless stated | 질문 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| answer | string | optional_or_conditional; optional unless stated | 답변 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |

- fixed questions use verified ID; no empty invented answer

## time_range

사용자가 제시한 가능 시간 범위, 실제 일정 등록과 별개

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| day | string | optional_or_conditional; optional unless stated | 요일/날짜 구분 | nonempty UTF-8; platform limits only from versioned verified rules | `MON` | authorized scoped change; schema applies at every write |
| start | string | optional_or_conditional; optional unless stated | 시작 로컬 시각 | nonempty UTF-8; platform limits only from versioned verified rules | `10:00` | authorized scoped change; schema applies at every write |
| end | string | optional_or_conditional; optional unless stated | 종료 로컬 시각 | nonempty UTF-8; platform limits only from versioned verified rules | `12:00` | authorized scoped change; schema applies at every write |
| timezone | string | required; optional unless stated | IANA zone | nonempty UTF-8; platform limits only from versioned verified rules | `Asia/Seoul` | authorized scoped change; schema applies at every write |

- valid timezone, times and interval checked by rule; no schedule creation

## contact

사용자 입력 연락/웹 링크

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 연락 유형 | ["WEBSITE","PHONE","FAX","SOCIAL","OTHER_VERIFIED"] | `WEBSITE` | authorized scoped change; schema applies at every write |
| value | string | required; optional unless stated | 명시 사용자 값; no credential or account secret | nonempty UTF-8; platform limits only from versioned verified rules | `synthetic-contact` | authorized scoped change; schema applies at every write |
| publish | boolean | optional_or_conditional; optional unless stated | 명시 공개 여부 | true or false | `false` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; required before public display | 공개 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## tutor_channel

탈잉 채널 등 부속 입력, 실제 지원 HOLD

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| title | string | optional_or_conditional; optional unless stated | 채널명 | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | authorized scoped change; schema applies at every write |
| search_terms | array<string> | optional_or_conditional; optional unless stated | 검색어 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| location | ref:location | optional_or_conditional; optional unless stated | 위치 | defined location | `{}` | authorized scoped change; schema applies at every write |
| background | ref:material_ref | optional_or_conditional; optional unless stated | 배경 자료 | defined material_ref | `{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}` | authorized scoped change; schema applies at every write |
| visibility | boolean | optional_or_conditional; optional unless stated | 공개 여부 | true or false | `false` | authorized scoped change; schema applies at every write |



## observed_price

외부 표시 금액·단위; 원하는 가격과 분리

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| display | string | required; optional unless stated | 관측 원문 표시 | nonempty UTF-8; platform limits only from versioned verified rules | `200,000원` | authorized scoped change; schema applies at every write |
| amount | integer | optional_or_conditional; optional unless stated | 검증 금액 | safe integer 0..9007199254740991 in JSON; no rounding | `200000` | authorized scoped change; schema applies at every write |
| currency | string | optional_or_conditional; optional unless stated | 확인 통화 | ["KRW"] | `KRW` | authorized scoped change; schema applies at every write |
| basis | string | optional_or_conditional; optional unless stated | 관측 단위 | ["PACKAGE","PER_SESSION","PER_HOUR","OTHER_VERIFIED","UNSPECIFIED"] | `PACKAGE` | authorized scoped change; schema applies at every write |
| sessions | integer | optional_or_conditional; optional unless stated | 관측 회차 | safe integer 1..9007199254740991 in JSON; no rounding | `4` | authorized scoped change; schema applies at every write |

- unknown basis is UNSPECIFIED or absent; no inference

## lesson_content

통합 레슨 작성 정보; 공통/플랫폼 차이/업무 값 구별

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| schema_version | string | required; optional unless stated | JSON 계약 버전 | ["v1"] | `v1` | authorized scoped change; schema applies at every write |
| common | map<common_input_field_key, catalog_value> | required; optional unless stated | 공통 항목 map | keys common_input_field_key; each value typed; unknown keys rejected when catalogued | `{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}}` | authorized scoped change; schema applies at every write |
| overrides | map<platform_id, map<target_scope_key, map<input_field_key, catalog_value>>> | required; optional unless stated | 플랫폼별·정확 대상별 항목; platform code -> PLATFORM or exact target UUID -> field map | keys platform_id; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |

- absent key = UNSET; VALUE with typed value; CLEAR without value, distinct from 0/false; no JSON null for field value; no platform observation as input; verify scope and rule
- A VALUE replaces the exact catalog field at its specified scope; no silent recursive merge of partially provided objects. Distinct subfields may be complemented only by explicit documented preparation rule and user verification.

## confirmed_fact

정확 관측 범위별 확인값과 증거

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 독립 확인 상태 | ["PRESENT","ABSENT"] | `PRESENT` | authorized scoped change; schema applies at every write |
| value | catalog_value | optional_or_conditional; required PRESENT only; absent ABSENT | 정확 field key로 타입 검증된 확인값 | typed by catalog field key; exact presence; no arbitrary extra values | `보컬 레슨` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 적격 history 관측 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| confirmed_at | string | required; optional unless stated | 실제 관측 확인 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |
| order_ref | string | required; optional unless stated | 관측 선후 판정 근거; timestamp alone insufficient | nonempty UTF-8; platform limits only from versioned verified rules | `mock-ordered-evidence` | authorized scoped change; schema applies at every write |



## observation_pointer

최근 시도/조회 관측의 상태; last_confirmed를 실패로 덮지 않음

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| applicability | string | required; optional unless stated | ST05 | ["APPLICABLE","NOT_APPLICABLE","UNKNOWN"] | `APPLICABLE` | authorized scoped change; schema applies at every write |
| verdict | string | required; optional unless stated | ST06 | ["NOT_CHECKED","PRESENT","ABSENT","UNKNOWN"] | `NOT_CHECKED` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; required actual observation; NOT_CHECKED derived | 시도/관측 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| observed_at | string | optional_or_conditional; optional unless stated | 관측 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |



## applied_fact

필드별 확인값과 마지막 관측 독립

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| last_confirmed | ref:confirmed_fact | optional_or_conditional; optional unless stated | 마지막 독립 확인 사실 | defined confirmed_fact | `{"verdict":"PRESENT","value":"보컬 레슨","evidence_id":"00000000-0000-4000-8000-000000000011","confirmed_at":"2026-12-01T09:03:00Z","order_ref":"mock-ordered-evidence"}` | authorized scoped change; schema applies at every write |
| last_observation | ref:observation_pointer | optional_or_conditional; optional unless stated | 최근 관측/불명 | defined observation_pointer | `{"applicability":"APPLICABLE","verdict":"PRESENT","evidence_id":"00000000-0000-4000-8000-000000000011","observed_at":"2026-12-01T09:03:00Z"}` | authorized scoped change; schema applies at every write |

- at least one; exact field catalog key and observation scope; no guess

## applied_target

레슨별 외부 대상의 정확 관측 범위/필드별 확인 및 마지막 관측

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| facts | map<json_pointer, map<observed_field_key, ref:applied_fact>> | required; optional unless stated | field key -> fact; target scope distinguished by exact path/namespace | exact canonical JSON Pointer -> observation field map; target identity separate | `{}` | authorized scoped change; schema applies at every write |

- canonical exact path then field key; no duplicate composite string encoding; independent target/path/field evidence for last_confirmed; no observed local material_id

## draft_copy

편집값 및 기준

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| content | ref:lesson_content | required; optional unless stated | 현재 편집 내용 | defined lesson_content | `{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}}` | authorized scoped change; schema applies at every write |
| base_latest_change_no | integer | optional_or_conditional; when based on LATEST | 편집 시작 기준 최신 변경값 | safe integer 0..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| saved_at | string | required; optional unless stated | 최근 정확 저장 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |



## latest_copy

최신 확정값

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| content | ref:lesson_content | required; optional unless stated | 확정 내용 | defined lesson_content | `{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}}` | authorized scoped change; schema applies at every write |
| confirmed_at | string | required; optional unless stated | 확정 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |



## applied_copy

정확 대상별 확인값

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| targets | map<uuid, ref:applied_target> | required; optional unless stated | verified target UUID -> facts | keys uuid; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |



## lesson_copies

3종 current copy; 없는 본은 key absent

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| DRAFT | ref:draft_copy | optional_or_conditional; optional unless stated | 편집본 | defined draft_copy | `{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-01T09:01:00Z"}` | authorized scoped change; schema applies at every write |
| LATEST | ref:latest_copy | optional_or_conditional; optional unless stated | 명시 확정 최신본 | defined latest_copy | `{"content":{"schema_version":"v1","common":{"instructor.display_name":{"presence":"VALUE","value":"예시 강사"},"lesson.title":{"presence":"VALUE","value":"보컬 레슨"},"lesson.price":{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}},"lesson.materials":{"presence":"VALUE","value":[{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}]}},"overrides":{}},"confirmed_at":"2026-12-01T09:00:00Z"}` | authorized scoped change; schema applies at every write |
| APPLIED | ref:applied_copy | optional_or_conditional; optional unless stated | 외부 반영본 | defined applied_copy | `{"targets":{"00000000-0000-4000-8000-000000000005":{"facts":{"/listing/title":{"obs.title":{"last_confirmed":{"verdict":"PRESENT","value":"보컬 레슨","evidence_id":"00000000-0000-4000-8000-000000000011","confirmed_at":"2026-12-01T09:03:00Z","order_ref":"mock-ordered-evidence"}}}}}}}` | authorized scoped change; schema applies at every write |

- keys at most three; empty copies valid; no old bodies; APPLIED only verified observations

## settings

자체 이용 설정; 미지정 값 기본 동작

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| schema_version | string | optional_or_conditional; optional unless stated | 설정 schema | ["v1"] | `v1` | authorized scoped change; schema applies at every write |
| local_restore_enabled | boolean | optional_or_conditional; optional unless stated | 안전하고 편의성 손실 없는 경우만 조건부 로컬 복원 | true or false | `false` | authorized scoped change; schema applies at every write |

- OV07 HOLD until safe/feasible verified; default server restore

## deletion_gate

정확 신규 수락 제한과 cleanup 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| gate_id | string | required; optional unless stated | 제한 사건 ID | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| scope | ref:record_scope | required; optional unless stated | 정확 영향 | defined record_scope | `{}` | authorized scoped change; schema applies at every write |
| reason_code | string | required; optional unless stated | 검증 제한 사유 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 결정 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| created_at | string | required; optional unless stated | 제한 시작 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |



## cleanup

실제 파기 예약 및 확인 근거

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| reservation_id | string | required; optional unless stated | 정확 정리 예약 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; DISPOSED requires independent proof | 파기/불명 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| checked_at | string | optional_or_conditional; optional unless stated | 확인 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |

- materials.storage_state is authority; cleanup present RETIRING/DISPOSED, independent DISPOSED proof required; absence of proof never disposed

## media_meta

파일 규격·권리·용도

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| width | integer | optional_or_conditional; optional unless stated | 픽셀 가로 | safe integer 1..9007199254740991 in JSON; no rounding | `652` | authorized scoped change; schema applies at every write |
| height | integer | optional_or_conditional; optional unless stated | 픽셀 세로 | safe integer 1..9007199254740991 in JSON; no rounding | `488` | authorized scoped change; schema applies at every write |
| duration_ms | integer | optional_or_conditional; optional unless stated | 재생 시간 밀리초 | safe integer 0..9007199254740991 in JSON; no rounding | `1000` | authorized scoped change; schema applies at every write |
| rights_state | string | required; optional unless stated | 권리 확인 구분 | ["NEEDS_CONFIRMATION","CONFIRMED","DENIED"] | `NEEDS_CONFIRMATION` | authorized scoped change; schema applies at every write |
| rights_evidence_id | string | optional_or_conditional; required when confirmed | 권리 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## shared_link

정확 공유 외부 프로필 관리 관계

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| link_state | string | required; optional unless stated | ST14 | ["LINKED","UNLINKED"] | `LINKED` | authorized scoped change; schema applies at every write |
| binding_token | string | required; optional unless stated | 정확 연결 guard | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| scope | string | required; optional unless stated | 관계 범위 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 검증 연결 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## shared_links

레슨별 공유 대상 관계; 개별 등록물은 external_targets.lesson_id 정본

타입: map<uuid, ref:shared_link>. 범위: keys uuid; each value typed; unknown keys rejected when catalogued. Sample: `{}`.

## target_spec

정확 기존/신규/공개 조회 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 공통 V03 대상 지정 종류 | ["EXISTING","NEW"] | `EXISTING` | authorized scoped change; schema applies at every write |
| target_id | string | optional_or_conditional; required EXISTING | 검증 기존 대상 ID | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| parent_target_id | string | optional_or_conditional; optional unless stated | 정확 신규/기존 상위 대상 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| new_slot | string | optional_or_conditional; required NEW | 규칙 기반 신규 생성 범위 식별 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| path | string | required; optional unless stated | 정확 항목/관계 범위 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped change; schema applies at every write |

- EXISTING requires target_id and forbids new_slot; NEW requires new_slot and forbids target_id; parent only when required/verified; exact field path and scope

## goal_selection

한 요청 내부의 목표 지정 및 선택 처분

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| platform_id | string | required; optional unless stated | 플랫폼 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | `PL01` | authorized scoped change; schema applies at every write |
| goal_key | string | required; optional unless stated | 공통 세부 목표/명시 조건부 목표 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| operation | string | required; optional unless stated | 업무 종류 | ["REGISTER","UPDATE","DELETE","READ"] | `REGISTER` | authorized scoped change; schema applies at every write |
| external_account_id | string | optional_or_conditional; required for management route when known; verify owner | 검증 계정 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| target | ref:target_spec | optional_or_conditional; required mutation; optional READ when exact query scope is otherwise provided | 정확 대상/조회 지정 | defined target_spec | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"}` | authorized scoped change; schema applies at every write |
| disposition | string | required; optional unless stated | 선택/보류/제외/수락 | ["SELECTED","HELD","EXCLUDED","ACCEPTED"] | `SELECTED` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; required HELD/EXCLUDED | 보류/제외 이유 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| query | ref:query_spec | optional_or_conditional; required READ; forbidden for mutation | READ의 정확 조회 경로 및 범위 | defined query_spec | `{"route":"PUBLIC","locator":"https://example.invalid/lesson","path":"/listing"}` | authorized scoped write; no implicit value |

- mutation requires exact target; READ requires query and exact target or collection/locator; no target type PUBLIC_UNBOUND; verified account and scope before managed acceptance; HELD/EXCLUDED reason required

## selection

선택 목표 ID별 정본; 선택 확정 이후 정확 집합 동결

타입: map<uuid, ref:goal_selection>. 범위: keys uuid; each value typed; unknown keys rejected when catalogued. Sample: `{"00000000-0000-4000-8000-000000000007":{"platform_id":"PL01","goal_key":"PL01-Q01","operation":"READ","external_account_id":"00000000-0000-4000-8000-000000000004","target":{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"},"query":{"route":"MANAGEMENT","path":"/listing"},"disposition":"ACCEPTED"}}`.

## issue

검증/보완 문제

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| code | string | required; optional unless stated | 구조화 오류 코드/EP 참조 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| field_path | string | optional_or_conditional; optional unless stated | 정확 입력 위치 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped change; schema applies at every write |
| blocking | boolean | required; optional unless stated | 해당 목표 차단 여부 | true or false | `false` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 검증 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## preparation

목표별 현재 준비 및 검증

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| rule_ref | string | required; optional unless stated | 고정 규칙/evidence revision | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| input_change_no | integer | optional_or_conditional; internal only when relevant; H4/H5 HOLD | 필요한 최신 변경 식별 | safe integer 0..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| apply_values | map<input_field_key, catalog_value> | required; optional unless stated | 업무 실제 적용 입력 | keys input_field_key; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |
| issues | array<ref:issue> | required; optional unless stated | 현재 검증 문제 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| ready | boolean | required; optional unless stated | 정보 준비 완료 | true or false | `false` | authorized scoped change; schema applies at every write |
| eligible | boolean | required; optional unless stated | 실제 실행 허용/검증 별도; actual false while HOLD | true or false | `false` | authorized scoped change; schema applies at every write |
| shared_impact | array<string> | required; optional unless stated | 정확 영향 target UUID set | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| prep_token | string | required; optional unless stated | 현재 준비 식별 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| effect_plan | map<uuid, ref:effect_plan> | required; optional unless stated | 효과 ID별 고정 계획; READ empty | typed keys uuid | `{}` | authorized scoped write; no implicit value |
| consents | array<ref:consent> | required; optional unless stated | 특정 약관/공개/공유 영향의 별도 증거 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |

- all actual material references are canonical inside typed apply_values, including work-specific material roles; derive ref protection from those values, no duplicate material_refs array

## preparations

목표별 현재 준비; 수락 전 필요한 범위만

타입: map<uuid, ref:preparation>. 범위: keys uuid; each value typed; unknown keys rejected when catalogued. Sample: `{}`.

## approval

정확 정보 승인과 효과 범위 승인; 읽기/쓰기 구별

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| selection_change_no | integer | required; optional unless stated | 승인 기준 선택 변경 번호 | safe integer 0..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| information_goal_ids | array<string> | required; optional unless stated | 정보 승인 목표 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| scope_goal_ids | array<string> | required; optional unless stated | 효과 범위 승인 목표 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| info_digest | string | required; optional unless stated | 정규 실제 값 승인 근거 | 64 lowercase hexadecimal SHA-256 | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped change; schema applies at every write |
| scope_digest | string | required; optional unless stated | 정확 대상/효과/공유 영향 승인 근거 | 64 lowercase hexadecimal SHA-256 | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 독립 승인 기록 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| approved_at | string | required; optional unless stated | 승인 시각 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |

- write acceptance requires exact applicable information and scope; explicit consent not implied by authentication

## accepted_input

수락된 목표의 실제 불변 입력

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| rule_ref | string | required; optional unless stated | 검증 규칙 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| apply_values | map<input_field_key, catalog_value> | required; optional unless stated | 동결 입력값 | keys input_field_key; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |
| shared_impact | array<string> | required; optional unless stated | 정확 영향 target IDs | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| prep_token | string | required; optional unless stated | 수락 준비 식별 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| approved_scope_ref | string | optional_or_conditional; required for mutation | 정확 승인 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| effect_plan | map<uuid, ref:effect_plan> | required; optional unless stated | 효과 ID별 고정 계획; READ empty | typed keys uuid | `{}` | authorized scoped write; no implicit value |
| consents | array<ref:consent> | required; optional unless stated | 특정 약관/공개/공유 영향의 별도 증거 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |

- exact accepted input only; no mutable latest pointer
- all actual material references are canonical inside typed apply_values, including work-specific material roles; derive ref protection from those values, no duplicate material_refs array
- accepted_at is the parent works.accepted_at; one atomic admission; selection and effect_plan immutable; accepted key set is authoritative

## accepted_inputs

키 집합 자체가 수락 목표 집합 정본; 별도 accepted_set 저장 금지

타입: map<uuid, ref:accepted_input>. 범위: keys uuid; each value typed; unknown keys rejected when catalogued. Sample: `{"00000000-0000-4000-8000-000000000007":{"rule_ref":"mock-rule-v1","apply_values":{},"shared_impact":[],"prep_token":"00000000-0000-4000-8000-000000000016","effect_plan":{},"consents":[]}}`.

## canonical_account

검증 정규 외부 계정 전역 식별; owner는 키에 포함하지 않음

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| environment | string | required; optional unless stated | 환경 | ["MOCK","ACTUAL"] | `MOCK` | authorized scoped change; schema applies at every write |
| platform_id | string | required; optional unless stated | 플랫폼 | ["PL01","PL02","PL03","PL04","PL05","PL06","PL07"] | `PL01` | authorized scoped change; schema applies at every write |
| namespace | string | required; optional unless stated | 정규 ID namespace | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| native_key | string | required; optional unless stated | 검증 native account key | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## claim

외부 효과의 정확 경합 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 효과 경합 종류 | ["TARGET_SCOPE","NEW_SLOT","QUOTA"] | `TARGET_SCOPE` | authorized scoped change; schema applies at every write |
| account | ref:canonical_account | required; optional unless stated | 정규 계정 | defined canonical_account | `{"environment":"MOCK","platform_id":"PL01","namespace":"mock-choice-1","native_key":"mock-choice-1"}` | authorized scoped change; schema applies at every write |
| segments | array<string> | optional_or_conditional; required TARGET_SCOPE/NEW_SLOT | exact scope segments (not string prefix) | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| quota_bucket | string | optional_or_conditional; required QUOTA | 검증 한도/기간 범위 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| units | integer | optional_or_conditional; required QUOTA | 예약 단위 수 | safe integer 1..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| rule_ref | string | required; optional unless stated | 정확 경합 의미/한도 규칙 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| alias_evidence_id | string | optional_or_conditional; optional unless stated | 신규→정확 실제 target 매핑 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |

- canonical lock across owners; unknown scope or quota HOLD; alias/parent overlap and all claims atomic

## effect_state

현재 효과 및 미확인 fence; 과거 변화 history

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| claim_state | string | required; optional unless stated | 경합 유지 상태 | ["RESERVED","ACTIVE","UNRESOLVED","RELEASED"] | `RESERVED` | authorized scoped change; schema applies at every write |
| attempt_id | string | optional_or_conditional; optional unless stated | 정확 실행 시도 연결 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| attempt_verdict | string | required; optional unless stated | ST02 | ["NOT_ATTEMPTED","ATTEMPTED","UNKNOWN"] | `NOT_ATTEMPTED` | authorized scoped change; schema applies at every write |
| verdict | string | required; optional unless stated | 효과 판정 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; required for terminal/unknown | 판정 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| claim_resolutions | array<ref:claim_resolution> | required; optional unless stated | 정확 NEW slot 해소 근거; original claims in accepted_inputs | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |

- UNKNOWN requires UNRESOLVED; do not release on timeout or receipt only; no effect key reuse
- effect key references exact immutable accepted_inputs[goal].effect_plan; compare effective claims using original and verified alias resolutions across all owners; absent/ambiguous alias cannot permit new conflicting write

## dispatch

현재 실행 시작 fence; history retains past attempts

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 읽기/쓰기 | ["READ","WRITE"] | `READ` | authorized scoped change; schema applies at every write |
| state | string | required; optional unless stated | 실행 경계 | ["RESERVED","STARTED","ENDED"] | `RESERVED` | authorized scoped change; schema applies at every write |
| access_id | string | optional_or_conditional; required for managed write | 검증 접근 문맥 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| effect_ids | array<string> | required; nonempty exact effect ID set for WRITE; empty for incidental READ; active fence must point to fixed plan | 연관 효과 ID set | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| sequence_no | integer | required; optional unless stated | 안정 시도 순번 | safe integer 1..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| started_at | string | optional_or_conditional; optional unless stated | 실제 시작 경계 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 예약/시작/종료 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |

- STARTED cannot be replayed; public read may be no access; terminal attempt history before removal

## goal_state

수락된 목표의 현재 진행/판정 및 미해결 상태

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| phase | string | required; optional unless stated | ST01 | ["ACCEPTED","EXECUTING","VERIFYING","ENDED"] | `ACCEPTED` | authorized scoped change; schema applies at every write |
| result | string | required; optional unless stated | ST03 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |
| effects | map<uuid, ref:effect_state> | required; optional unless stated | effect UUID map | keys uuid; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |
| dispatches | map<uuid, ref:dispatch> | required; optional unless stated | active or unresolved attempt UUID map | keys uuid; each value typed; unknown keys rejected when catalogued | `{}` | authorized scoped change; schema applies at every write |
| ended_at | string | optional_or_conditional; required ENDED | 목표 종료 | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | authorized scoped change; schema applies at every write |
| result_evidence_id | string | optional_or_conditional; required terminal/unknown | 판정 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| query_result | string | optional_or_conditional; required READ; absent mutation | ST04 current query result for read goals, independent of observed facts | ["UNDETERMINED","RETURNED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped write; no implicit value |
| attempt_verdict | string | optional_or_conditional; required READ; mutation derived from exact effect/attempt evidence | ST02 read goal attempt confirmation when no effect plan; independent of query result | ["NOT_ATTEMPTED","ATTEMPTED","UNKNOWN"] | `NOT_ATTEMPTED` | authorized scoped write; no implicit value |

- goal result from all required effects/query, not one attempt; ENDED may be rejudged with new evidence; no forced successful aggregation
- keys effects = accepted effect_plan keys while retained; query result != observed facts; derive mutation goal attempt verdict from effect/attempt evidence; result judgment uses all required effects

## current_state

수락 목표의 현재 상태; keys exactly accepted_inputs keys

타입: map<uuid, ref:goal_state>. 범위: keys uuid; each value typed; unknown keys rejected when catalogued. Sample: `{"00000000-0000-4000-8000-000000000007":{"phase":"ENDED","result":"CONFIRMED","effects":{},"dispatches":{},"ended_at":"2026-12-01T09:04:00Z","result_evidence_id":"00000000-0000-4000-8000-000000000025","query_result":"RETURNED","attempt_verdict":"ATTEMPTED"}}`.

## access_scope

검증 접근 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| purpose | string | required; optional unless stated | 정확 인증/관리/공개 조회 목적 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| target_ids | array<string> | required; optional unless stated | 허용 정확 대상 ID set | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| sharing_consent | boolean | required; optional unless stated | 명시 세션 재사용 동의 여부 | true or false | `false` | authorized scoped change; schema applies at every write |
| consent_evidence_id | string | optional_or_conditional; required true; actual SNS reuse HOLD | 별도 동의 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| goals | array<ref:access_goal> | required; optional unless stated | 정확 허용 업무/목표 쌍 집합; 독립 연결/인증은 빈 배열 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |

- pair binding avoids independent work_ids/goal_ids cross product; exact platform/account/environment verification; consent true needs proof, actual reuse HOLD

## command_scope

내부 명령 정확 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| action | string | required; optional unless stated | 정확 명령 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| lesson_id | string | optional_or_conditional; optional unless stated | 레슨 ID | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| work_id | string | optional_or_conditional; optional unless stated | 요청 ID | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| target_id | string | optional_or_conditional; optional unless stated | 외부 대상 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| scope_path | string | optional_or_conditional; optional unless stated | 세부 범위 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped change; schema applies at every write |



## receipt

명령 확정/거절 결과

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 정확 처리 판정 | ["COMMITTED","REJECTED"] | `COMMITTED` | authorized scoped change; schema applies at every write |
| lesson_id | string | optional_or_conditional; optional unless stated | 관련 레슨 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| work_id | string | optional_or_conditional; optional unless stated | 관련 요청 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| accepted_goal_ids | array<string> | optional_or_conditional; optional unless stated | 정확 수락 목표 ID set | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| latest_change_no | integer | optional_or_conditional; optional unless stated | 확정 저장 변경값 | safe integer 0..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| draft_generation | integer | optional_or_conditional; optional unless stated | 편집 저장 세대 | safe integer 0..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 거절/충돌 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | required; optional unless stated | 근거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## record_source

기록 출처 및 수집/규칙 버전

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | V08 증거 출처 | ["OFFICIAL_RULE","UI_OBSERVATION","USER_REPORT","MOCK","ACTUAL_EFFECT","INTERNAL_RECORD"] | `OFFICIAL_RULE` | authorized scoped change; schema applies at every write |
| component | string | required; optional unless stated | 발생 컴포넌트 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| revision | string | required; optional unless stated | 빌드/규칙/계측 revision | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## record_scope

정확 기록 대상; active FK 아닌 보존 참조

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| lesson_id | string | optional_or_conditional; optional unless stated | 관련 정확 lesson_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| target_id | string | optional_or_conditional; optional unless stated | 관련 정확 target_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| work_id | string | optional_or_conditional; optional unless stated | 관련 정확 work_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| goal_id | string | optional_or_conditional; optional unless stated | 관련 정확 goal_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| effect_id | string | optional_or_conditional; optional unless stated | 관련 정확 effect_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| access_id | string | optional_or_conditional; optional unless stated | 관련 정확 access_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| material_id | string | optional_or_conditional; optional unless stated | 관련 정확 material_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| external_account_id | string | optional_or_conditional; optional unless stated | 관련 정확 external_account_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| path | string | optional_or_conditional; optional unless stated | 정확 범위 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped change; schema applies at every write |
| service_component | string | optional_or_conditional; optional unless stated | 서비스 영향 범위 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## correlation

요청 발생/사건/기회/시도/이전 근거의 연결

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| occurrence_id | string | optional_or_conditional; optional unless stated | 독립 occurrence_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| opportunity_id | string | optional_or_conditional; optional unless stated | 독립 opportunity_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| attempt_id | string | optional_or_conditional; optional unless stated | 독립 attempt_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| command_id | string | optional_or_conditional; optional unless stated | 독립 command_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| incident_id | string | optional_or_conditional; optional unless stated | 독립 incident_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| prior_record_id | string | optional_or_conditional; optional unless stated | 독립 prior_record_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| manifest_id | string | optional_or_conditional; optional unless stated | 독립 manifest_id | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| request_key_ref | string | optional_or_conditional; optional unless stated | 비민감 명령 key 참조; 원문 비밀 금지 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_INTAKE

history INTAKE 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| route | string | required; optional unless stated | V10 요청 경로 | ["OWN_REQUEST","INTERNAL_REQUEST","EXTERNAL_REQUEST"] | `OWN_REQUEST` | authorized scoped change; schema applies at every write |
| operation | string | required; optional unless stated | 정확 요청 종류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| goal_ids | array<string> | optional_or_conditional; optional unless stated | 관련 정확 목표 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |

- correlation.occurrence_id required; same request key separate occurrences

## facts_COMMAND

history COMMAND 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["RESERVED","COMMITTED","REJECTED","REPLAY","CONFLICT","UNKNOWN","EXPIRED"] | `RESERVED` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## facts_PREPARATION

history PREPARATION 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| ready | boolean | required; optional unless stated | 정보 준비 | true or false | `false` | authorized scoped change; schema applies at every write |
| eligible | boolean | required; optional unless stated | 실행 적격 | true or false | `false` | authorized scoped change; schema applies at every write |
| rule_ref | string | required; optional unless stated | 규칙 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| issues | array<ref:issue> | required; optional unless stated | 검증 오류 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |



## facts_APPROVAL

history APPROVAL 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["APPROVED","INVALIDATED","REJECTED"] | `APPROVED` | authorized scoped change; schema applies at every write |
| goal_ids | array<string> | optional_or_conditional; optional unless stated | 관련 정확 목표 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| scope_digest | string | optional_or_conditional; optional unless stated | 정확 승인 범위 digest | 64 lowercase hexadecimal SHA-256 | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_ACCEPTANCE

history ACCEPTANCE 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["ACCEPTED","REJECTED","UNKNOWN"] | `ACCEPTED` | authorized scoped change; schema applies at every write |
| selected_goal_ids | array<string> | required; optional unless stated | 선택 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| accepted_goal_ids | array<string> | required; optional unless stated | 수락 집합 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_ATTEMPT

history ATTEMPT 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 읽기/쓰기 | ["READ","WRITE"] | `READ` | authorized scoped change; schema applies at every write |
| stage | string | required; optional unless stated | 실행 경계 | ["RESERVED","STARTED","ENDED","UNKNOWN"] | `RESERVED` | authorized scoped change; schema applies at every write |
| effect_ids | array<string> | optional_or_conditional; optional unless stated | 정확 효과 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| duration_ms | integer | optional_or_conditional; optional unless stated | 실측 monotonic duration | safe integer 0..9007199254740991 in JSON; no rounding | `5` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_QUERY

history QUERY 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| query_result | string | required; optional unless stated | ST04 | ["UNDETERMINED","RETURNED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |
| route | string | required; optional unless stated | V12 | ["INTERNAL","MANAGEMENT","PUBLIC","OFFICIAL_PREVIEW"] | `INTERNAL` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_OBSERVATION

history OBSERVATION 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| applicability | string | required; optional unless stated | ST05 | ["APPLICABLE","NOT_APPLICABLE","UNKNOWN"] | `APPLICABLE` | authorized scoped change; schema applies at every write |
| verdict | string | required; optional unless stated | ST06 | ["NOT_CHECKED","PRESENT","ABSENT","UNKNOWN"] | `NOT_CHECKED` | authorized scoped change; schema applies at every write |
| field_key | string | required; optional unless stated | exact catalog field key | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| value | catalog_value | optional_or_conditional; required PRESENT, forbidden otherwise | typed by field_key | typed by catalog field key; exact presence; no arbitrary extra values | `보컬 레슨` | authorized scoped change; schema applies at every write |
| order_ref | string | optional_or_conditional; optional unless stated | 정확 관측 선후 근거 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| query_result | string | optional_or_conditional; optional unless stated | ST04 | ["UNDETERMINED","RETURNED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |

- PRESENT requires applicable exact typed value; ABSENT/UNKNOWN/NOT_CHECKED forbid value; positive/negative confirmed facts require exact source/scope and evidence; timestamp alone insufficient

## facts_JUDGMENT

history JUDGMENT 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |
| prior_verdict | string | optional_or_conditional; optional unless stated | 이전 판정 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## facts_ERROR

history ERROR 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| error_code | string | required; optional unless stated | EP/구조화 오류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| cause_certainty | string | required; optional unless stated | 원인 확인 수준 | ["CONFIRMED","UNKNOWN"] | `CONFIRMED` | authorized scoped change; schema applies at every write |
| affected_goal_ids | array<string> | required; optional unless stated | 영향 목표 | ordered unless explicitly a set; length >= 0 | `[]` | authorized scoped change; schema applies at every write |
| action_code | string | optional_or_conditional; optional unless stated | 차단/복구 방향 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_INCIDENT

history INCIDENT 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| state | string | required; optional unless stated | 운영 사건 현재 판정 | ["OPEN","MITIGATED","RESOLVED","UNKNOWN"] | `OPEN` | authorized scoped change; schema applies at every write |
| classification | string | required; optional unless stated | 장애/안전/품질 구분 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| policy_ref | string | required; optional unless stated | 기준 revision | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| responsibility | string | optional_or_conditional; optional unless stated | 담당 영역 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_ACTION

history ACTION 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| action_code | string | required; optional unless stated | 보호/조치/개선/재검증/재개 승인 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| verdict | string | required; optional unless stated | 사건 판정 | ["REQUESTED","DONE","FAILED","UNKNOWN"] | `REQUESTED` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_MEASUREMENT

history MEASUREMENT 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| metric_ref | string | required; optional unless stated | 승인 계측 정의 revision | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| state | string | required; optional unless stated | 관측/결측/미해당/충돌 | ["OBSERVED","MISSING","NOT_APPLICABLE","CONFLICT"] | `OBSERVED` | authorized scoped change; schema applies at every write |
| unit | string | optional_or_conditional; required OBSERVED | 측정 단위 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| value_decimal | string | optional_or_conditional; required OBSERVED | 정확 수치 decimal string; no floating rounding | signed canonical decimal | `5` | authorized scoped change; schema applies at every write |
| duration_kind | string | optional_or_conditional; optional unless stated | 시간 의미 | ["INTERNAL","USER_BOUND","EXTERNAL_WAIT"] | `INTERNAL` | authorized scoped change; schema applies at every write |
| rate_ref | string | optional_or_conditional; optional unless stated | 비용 단가 revision | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| allocation_ref | string | optional_or_conditional; optional unless stated | 공유 비용 할당 근거 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |

- OBSERVED requires value_decimal and unit, non-observed forbids numeric value; independent opportunity_id required; cost uses explicit rate/allocation where applicable; user-bound time not inferred

## facts_CLEANUP

history CLEANUP 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["PENDING","DISPOSED","UNKNOWN","BLOCKED"] | `PENDING` | authorized scoped change; schema applies at every write |
| target_kind | string | required; optional unless stated | 정확 정리 대상 종류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| verification_ref | string | optional_or_conditional; required DISPOSED; pending/unknown may omit | 실제 파기를 독립 확인한 최소 검증 근거 locator; 비밀/원문 없음 | approved non-sensitive proof reference | `mock:runtime-disposal-check:positive` | immutable observation; no inference from access block or attempt completion |

- DISPOSED requires independently verified proof, pending/unknown not proof of disposal
- DISPOSED requires verification_ref plus exact scope; attempt completion by itself insufficient

## facts_RETENTION

history RETENTION 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["HELD","MINIMIZED","PURGED","UNKNOWN"] | `HELD` | authorized scoped change; schema applies at every write |
| policy_ref | string | required; optional unless stated | 보존 정책 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |



## facts_BINDING

history BINDING 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| link_state | string | required; optional unless stated | ST14 | ["LINKED","UNLINKED"] | `LINKED` | authorized scoped change; schema applies at every write |
| binding_token | string | required; optional unless stated | 정확 변경 guard | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## facts_ACCESS

history ACCESS 형식

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 사건 판정 | ["VERIFIED","BLOCKED","EXPIRED","REJECTED","UNKNOWN"] | `VERIFIED` | authorized scoped change; schema applies at every write |
| generation | integer | optional_or_conditional; optional unless stated | 접근 문맥 세대 | safe integer 1..9007199254740991 in JSON; no rounding | `1` | authorized scoped change; schema applies at every write |
| reason_code | string | optional_or_conditional; optional unless stated | 구조화 원인 분류 | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | authorized scoped change; schema applies at every write |
| evidence_id | string | optional_or_conditional; optional unless stated | 정확 증거 | UUID; exact non-nil identity | `00000000-0000-4000-8000-000000000011` | authorized scoped change; schema applies at every write |



## record_facts

record_kind selects exact allowed facts schema; no raw request/response

- INTAKE → facts_INTAKE
- COMMAND → facts_COMMAND
- PREPARATION → facts_PREPARATION
- APPROVAL → facts_APPROVAL
- ACCEPTANCE → facts_ACCEPTANCE
- ATTEMPT → facts_ATTEMPT
- QUERY → facts_QUERY
- OBSERVATION → facts_OBSERVATION
- JUDGMENT → facts_JUDGMENT
- ERROR → facts_ERROR
- INCIDENT → facts_INCIDENT
- ACTION → facts_ACTION
- MEASUREMENT → facts_MEASUREMENT
- CLEANUP → facts_CLEANUP
- RETENTION → facts_RETENTION
- BINDING → facts_BINDING
- ACCESS → facts_ACCESS
- IDENTITY → facts_IDENTITY
- MUTATION → facts_MUTATION
- RESPONSE → facts_RESPONSE
- EFFECT → facts_EFFECT
- OPPORTUNITY → facts_OPPORTUNITY
- CONSENT → facts_CONSENT

## observed_media

관측 자료 표시. 사용자의 원본 파일이나 업로드 권한을 추론하지 않음

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| role | string | required; optional unless stated | 정확 관측 용도 | ["PROFILE","LISTING_MAIN","LISTING_DETAIL","THUMBNAIL","BODY_IMAGE","VIDEO","PORTFOLIO","CREDENTIAL_PROOF","CURRICULUM","BACKGROUND","OTHER_VERIFIED"] | `PROFILE` | authorized scoped write; no implicit value |
| position | integer | optional_or_conditional; optional unless stated | 관측 순서 | safe integer 0..9007199254740991 | `0` | authorized scoped write; no implicit value |
| public_url | string | optional_or_conditional; optional unless stated | 공개로 확인한 URL만 | https/http public URL, no credential/query secret; provider allowlist and rights checked | `https://example.invalid/lesson` | authorized scoped write; no implicit value |
| display_ref | string | optional_or_conditional; optional unless stated | 민감정보 없는 관측 식별 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| caption | string | optional_or_conditional; optional unless stated | 관측된 설명, 목적상 필요한 경우 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |

- at least exact display_ref or verified public_url or independently observed existence at exact field scope; no import or rights inference

## prerequisite

실제 확인한 업무 전제 상태. 신분증·정산 계좌·결제 정보는 저장하지 않음

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 조건 유형 | ["MEMBER_TYPE","EXPERT_PROFILE","VERIFICATION","SETTLEMENT","OTHER_VERIFIED"] | `MEMBER_TYPE` | authorized scoped write; no implicit value |
| verdict | string | required; optional unless stated | 확인 여부 | ["SATISFIED","NOT_SATISFIED","UNKNOWN"] | `SATISFIED` | authorized scoped write; no implicit value |
| display_code | string | optional_or_conditional; optional unless stated | 확인된 회원 유형 등 비민감 코드 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| evidence_id | string | required; optional unless stated | 근거 참조 | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |



## curriculum_package

커리큘럼과 개별 가격 연결

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| curriculum_position | integer | required; optional unless stated | 정확 커리큘럼 순서 | safe integer 0..9007199254740991 | `0` | authorized scoped write; no implicit value |
| price | ref:price | required; optional unless stated | 해당 가격 및 시간 | defined price | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` | authorized scoped write; no implicit value |

- reference exact existing curriculum item; no inferred conversion

## portfolio_item

포트폴리오 한 항목

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| position | integer | required; optional unless stated | 항목 순서 | safe integer 0..9007199254740991 | `0` | authorized scoped write; no implicit value |
| materials | array<ref:material_ref> | required; optional unless stated | 항목의 사진/영상 및 용도 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |
| caption | string | optional_or_conditional; optional unless stated | 해당 항목 설명 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |



## observed_credential

관측 강사 이력; 원본 증빙 자료와 구별

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 이력 구분 | ["SECONDARY_EDUCATION","EDUCATION","TRAINING","EXPERIENCE","QUALIFICATION","OTHER_VERIFIED"] | `SECONDARY_EDUCATION` | authorized scoped change; schema applies at every write |
| label | string | required; optional unless stated | 표시 이력 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| organization | string | optional_or_conditional; optional unless stated | 표시 기관 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| period | string | optional_or_conditional; optional unless stated | 표시 기간 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| proof_display | array<ref:observed_media> | optional_or_conditional; optional unless stated | 관측 공개 증빙 정보; no auto-import | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |



## query_spec

공통 V12 조회 경로와 정확 조회 범위

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| route | string | required; optional unless stated | 조회 경로 | ["INTERNAL","MANAGEMENT","PUBLIC","OFFICIAL_PREVIEW"] | `INTERNAL` | authorized scoped write; no implicit value |
| locator | string | optional_or_conditional; optional unless stated | 검증 공개 상세 URL | https/http public URL, no credential/query secret; provider allowlist and rights checked | `https://example.invalid/lesson` | authorized scoped write; no implicit value |
| collection_key | string | optional_or_conditional; optional unless stated | 검증 목록/검색 범위 식별 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| filters | map<verified_filter_id, array<string>> | optional_or_conditional; optional unless stated | 현재 요청에서 필요한 필터 값; 검증 field ID별 선택 코드 | typed keys verified_filter_id | `{}` | authorized scoped write; no implicit value |
| search_text | string | optional_or_conditional; optional unless stated | 요청에서 실제 필요한 검색어; 과거 로그에 무조건 복제하지 않음 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| path | string | optional_or_conditional; optional unless stated | 조회 대상 세부 경로 | canonical JSON Pointer; exact segment, no substring equality | `/lesson/title` | authorized scoped write; no implicit value |

- READ requires exact target or query locator/collection; PUBLIC may have no verified account or target; no inferred ownership; ad-hoc query need not persist a work

## effect_plan

승인·수락 시 고정하는 효과 단위 계획

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 외부 효과 V11 | ["CREATE","ADD_RELATION","SAVE","SUBMIT","WITHDRAW","PUBLISH","BUMP","DELETE","ACTIVATE","SET_PRIMARY","UPLOAD"] | `CREATE` | authorized scoped change; schema applies at every write |
| scope | ref:target_spec | required; optional unless stated | 고정 정확 효과 대상 | defined target_spec | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"}` | authorized scoped write; no implicit value |
| claims | array<ref:claim> | required; optional unless stated | 고정 전역 경합 범위 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |
| binding_token | string | optional_or_conditional; when management binding is required | 승인 대상의 관리 연결 guard | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |
| prior_effect_id | string | optional_or_conditional; optional unless stated | 선행 효과 ID | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |

- exact effect keys, prior dependency acyclic, no changed plan after acceptance; existing binding token checked before admission/start; canonical scope/quotas verified

## consent

별도 명시 동의 근거

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 동의 대상 유형 | ["PLATFORM_TERMS","PUBLICATION","SHARED_EFFECT","OTHER_VERIFIED"] | `PLATFORM_TERMS` | authorized scoped write; no implicit value |
| scope_digest | string | required; optional unless stated | 정확 대상/효과/공유 영향 승인 근거 | 64 lowercase hexadecimal SHA-256 | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped change; schema applies at every write |
| policy_ref | string | required; optional unless stated | 실제 약관/공개/공유 영향 정책 버전 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| evidence_id | string | required; optional unless stated | 승인/동의 사건 | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |

- authentication is not consent; no auto-agree; require correct scope at effect

## claim_resolution

신규 대상→실제 대상의 정확 연결; immutable original claim retained

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| claim_index | integer | required; optional unless stated | 원래 계획의 정확 claim 배열 위치 | safe integer 0..9007199254740991 | `0` | authorized scoped write; no implicit value |
| resolved_segments | array<string> | required; optional unless stated | 검증 정규 대상 경로 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |
| evidence_id | string | required; optional unless stated | 정확 독립 매핑 근거 | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |

- original claim remains until safe release; uncertain alias HOLD

## access_goal

접근 권한의 정확 업무/목표 쌍

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| work_id | string | required; optional unless stated | 요청 ID | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |
| goal_id | string | required; optional unless stated | 해당 요청의 목표 ID | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |



## facts_IDENTITY

정확 외부 계정/대상 식별 확인

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| identity_kind | string | required; optional unless stated | 계정 또는 대상 | ["ACCOUNT","TARGET"] | `ACCOUNT` | authorized scoped write; no implicit value |
| namespace | string | required; optional unless stated | 검증 정규 namespace | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| native_key | string | required; optional unless stated | 검증 고유 식별값; 목적상 필요한 최소값만 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| canonical_account_ref | string | required; optional unless stated | 정확 검증 외부 계정 anchor | non-nil UUID | `00000000-0000-4000-8000-000000000011` | authorized scoped write; no implicit value |
| verdict | string | required; optional unless stated | 검증 판정 | ["VERIFIED","UNKNOWN","REJECTED"] | `VERIFIED` | authorized scoped write; no implicit value |

- verified proof exact scope and identity; no guessed identity or display name

## facts_MUTATION

내부 저장/변경/폐기 사건

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| action | string | required; optional unless stated | 정확 동작 식별 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| verdict | string | required; optional unless stated | 효과 판정 | ["COMMITTED","REJECTED","UNKNOWN","NO_CHANGE"] | `COMMITTED` | authorized scoped write; no implicit value |
| changed_paths | array<string> | required; optional unless stated | 실제 변경 경로만 | ordered; set only where explicitly stated | `[]` | authorized scoped write; no implicit value |
| draft_generation | integer | optional_or_conditional; optional unless stated | 확인 세대 | safe integer 0..9007199254740991 | `1` | authorized scoped write; no implicit value |
| latest_change_no | integer | optional_or_conditional; optional unless stated | 확인 변경 번호 | safe integer 0..9007199254740991 | `1` | authorized scoped write; no implicit value |
| reason_code | string | optional_or_conditional; optional unless stated | 거부 이유 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |

- never full previous lesson content

## facts_RESPONSE

요청 응답 전달 관측

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| verdict | string | required; optional unless stated | 전달/미전달/불명 구별 | ["DELIVERED","FAILED","UNKNOWN"] | `DELIVERED` | authorized scoped write; no implicit value |
| duration_ms | integer | optional_or_conditional; optional unless stated | 측정한 처리/전달 시간 | safe integer 0..9007199254740991 | `5` | authorized scoped write; no implicit value |
| reason_code | string | optional_or_conditional; optional unless stated | 분류 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |

- correlation.occurrence_id required; result not inferred from delivery

## facts_EFFECT

외부 효과 경합·예약·판정 변화

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| transition | string | required; optional unless stated | 경합/효과 사건 | ["RESERVED","STARTED","UNRESOLVED","RELEASED","REJUDGED"] | `RESERVED` | authorized scoped write; no implicit value |
| verdict | string | required; optional unless stated | 효과 판정 | ["UNDETERMINED","CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"] | `UNDETERMINED` | authorized scoped write; no implicit value |
| plan_digest | string | required; optional unless stated | 승인된 정확 효과 계획 지문 | 64 lowercase hex SHA-256 | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped write; no implicit value |
| reason_code | string | optional_or_conditional; optional unless stated | 정확 분류 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |

- scope effect ID and exact work/goal required; no raw external response

## facts_OPPORTUNITY

승인된 독립 예정/실제 관측 기회

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 요청/평가/예정 probe 등 승인된 기회 종류 | ["REQUEST","APPROVED_MEASUREMENT","SCHEDULED_PROBE"] | `REQUEST` | authorized scoped write; no implicit value |
| state | string | required; optional unless stated | 독립 기회 적격/미해당/불명 | ["ELIGIBLE","NOT_APPLICABLE","UNKNOWN"] | `ELIGIBLE` | authorized scoped write; no implicit value |
| definition_ref | string | required; optional unless stated | 승인 기준/manifest revision | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| expected_at | string | optional_or_conditional; optional unless stated | 예정 시각 | RFC3339 UTC finite timestamp | `2026-12-01T09:00:00Z` | authorized scoped write; no implicit value |
| reason_code | string | optional_or_conditional; optional unless stated | 분류 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |

- correlation.opportunity_id and independent manifest reference required; no automatic probe or SV activation

## facts_CONSENT

별도 동의/철회 사건

| 필드 | 타입 | 필수/조건 | 의미 | 범위 | Sample | 변경 |
|---|---|---|---|---|---|---|
| kind | string | required; optional unless stated | 동의 종류 | ["PLATFORM_TERMS","PUBLICATION","SHARED_EFFECT","SNS_REUSE","OTHER_VERIFIED"] | `PLATFORM_TERMS` | authorized scoped write; no implicit value |
| verdict | string | required; optional unless stated | 명시 동의/철회/거부 | ["GRANTED","WITHDRAWN","REJECTED"] | `GRANTED` | authorized scoped write; no implicit value |
| policy_ref | string | required; optional unless stated | 동의 정책/약관 버전 | nonempty UTF-8; verified catalog only where required | `mock-code` | authorized scoped write; no implicit value |
| scope_digest | string | required; optional unless stated | 정확 동의 범위 | 64 lowercase hex | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | authorized scoped write; no implicit value |



## 정보 항목 카탈로그

| 키 | 의미 | 타입 | 범위 | Sample | 적용 범위 |
|---|---|---|---|---|---|
| instructor.display_name | 활동명 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시 강사` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.summary | 한 줄 소개 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.introduction | 강사 소개 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.credentials | 공개 이력 | array<ref:credential> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.location | 강사 활동 위치 | ref:location | defined location | `{}` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.contacts | 강사 링크/연락 | array<ref:contact> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| instructor.service_description | 강사/공유 프로필 제공 설명 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.title | 레슨 제목 | string | nonempty UTF-8; platform limits only from versioned verified rules | `보컬 레슨` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.summary | 레슨 요약 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.description | 레슨 설명/본문 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.audience | 레슨 대상 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.procedure | 제공 절차 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.client_preparation | 의뢰인 준비사항 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.content_items | 제공 내용 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.preparations | 준비물 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.curriculum | 순서 있는 커리큘럼 | array<ref:curriculum_item> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.price | 가격 및 단위 | ref:price | defined price | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.delivery | 모집/인원/방식 | ref:delivery | defined delivery | `{}` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.locations | 레슨 위치 | array<ref:location> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.contacts | 레슨 링크/연락 | array<ref:contact> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| lesson.materials | 용도별 자료 | array<ref:material_ref> | ordered unless explicitly a set; length >= 0 | `[]` | COMMON_OR_OVERRIDE; optional in lesson; platform-required only by verified rule |
| platform.category | 플랫폼 검증 분류 경로 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.packages | 플랫폼 패키지 단계 및 옵션 | array<ref:package> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.package_options | 패키지 외 추가 옵션 | array<ref:add_option> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.keywords | 검색 키워드·태그 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.qa | 고정/일반 FAQ | array<ref:qa> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.pre_work_questions | 작업 전 질문 | array<ref:qa> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.time_ranges | 가능 시간 | array<ref:time_range> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.operation_mode | 운영 방식 코드 | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.approval_message | 승인 메시지 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.notice | 공지사항 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.tutor_channel | 튜터 채널 입력 | ref:tutor_channel | defined tutor_channel | `{}` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.contact_hours | 연락 가능 시간 | array<ref:time_range> | ordered unless explicitly a set; length >= 0 | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.staff_count | 직원 수 | integer | safe integer 0..9007199254740991 in JSON; no rounding | `1` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.service_kind | 제공 서비스 종류 코드 | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| verified_question_id | 검증 질문 ID별 복수 선택값 | map<verified_question_id, array<string>> | keys verified_question_id; each value typed; unknown keys rejected when catalogued | `{}` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.profile_title | 프로필 제목 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.price_history_visible | 제안 가격 이력 공개 | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.verified_age_visible | 검증 연령대 공개 여부 (생년월일 아님) | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.field_kind | 제공 분야 코드 | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.notification | 알림 옵션 | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.search_visible | 검색 노출 옵션 | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.trackback | 엮인글 허용 | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| platform.publication | 공개 옵션 | boolean | true or false | `false` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.title | 외부 제목 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.author | 작성자 표시; 소유 증거 아님 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.native_id | 정확 검증 native ID | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.locator | 공개 locator | string | https/http public URL, no credential/query secret; provider allowlist and rights checked | `https://example.invalid/lesson` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.created_at | 외부 생성 시각 | string | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.modified_at | 외부 수정 시각 | string | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.draft_at | 외부 임시저장 시각 | string | RFC3339 UTC time; finite | `2026-12-01T09:00:00Z` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.expiry_remaining | 만료까지 남은 표시; 기준 시각 근거 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.submission | 제출 상태 ST07 | string | ["NOT_SUBMITTED","SUBMITTED","WITHDRAWN"] | `NOT_SUBMITTED` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.review | 심사 상태 ST08 | string | ["PENDING","APPROVED","REJECTED"] | `PENDING` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.rejection_reason | 검증 반려 분류; raw provider response 금지 | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.visibility | 노출 상태 ST09 | string | ["VISIBLE","NOT_VISIBLE"] | `VISIBLE` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.operation | 운영 상태 ST10 | string | ["ACTIVE","INACTIVE"] | `ACTIVE` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.price | 표시 가격/단위 | ref:observed_price | defined observed_price | `{"display":"200,000원"}` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.operation_mode | 운영 방식 관측 코드 | string | nonempty UTF-8; platform limits only from versioned verified rules | `mock-choice-1` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.profile_summary | 프로필 한 줄 소개 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.media | 관측 자료; 자동 원문 가져오기 금지 | array<ref:observed_media> | ordered; set only where explicitly stated | `[]` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.region | 지역 관측 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.radius_m | 활동 범위 미터 | integer | safe integer 0..9007199254740991 in JSON; no rounding | `1000` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.service_relations | 정확 확인된 서비스/대표 관계 ID 집합 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.service_display_name | 제공 서비스 표시명 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.service_description | 서비스 설명 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.credentials | 공개 이력 확인 | array<ref:observed_credential> | ordered; set only where explicitly stated | `[]` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.qa | 질문 답변 관측 | array<ref:qa> | ordered unless explicitly a set; length >= 0 | `[]` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.completeness | 프로필 완성도 표시, 목표 성공과 구별 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.settings_state | 세부 설정 상태 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.registration_step | 등록 단계 표시 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.category | 관측 분류 | array<string> | ordered unless explicitly a set; length >= 0 | `[]` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.description | 관측 본문 | string | nonempty UTF-8; platform limits only from versioned verified rules | `예시` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.review_request_url | 생성된 리뷰 요청 URL; 필요할 때만 공개 locator 검증 | string | https/http public URL, no credential/query secret; provider allowlist and rights checked | `https://example.invalid/lesson` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| approved_metric_key | 명시 승인 범위의 통계; 범위 외 기본 제외 | map<approved_metric_key, integer> | keys approved_metric_key; each value typed; unknown keys rejected when catalogued | `{}` | EXACT_VERIFIED_TARGET_ONLY; optional in lesson; platform-required only by verified rule |
| obs.session_count | 외부에 표시된 회차 수 | integer | safe integer 1..9007199254740991 | `4` | EXACT_VERIFIED_TARGET_ONLY; only when applicable exact observation; never inferred |
| obs.service_names | 표시된 서비스명 목록; 관계 ID로 추론하지 않음 | array<string> | ordered; set only where explicitly stated | `[]` | EXACT_VERIFIED_TARGET_ONLY; only when applicable exact observation; never inferred |
| obs.prerequisite | 외부 회원/정산/인증 등의 준비 조건 판정만 | ref:prerequisite | defined prerequisite | `{"kind":"MEMBER_TYPE","verdict":"SATISFIED","evidence_id":"00000000-0000-4000-8000-000000000011"}` | EXACT_VERIFIED_TARGET_ONLY; only when applicable exact observation; never inferred |
| platform.curriculum_packages | 커리큘럼별 가격/시간 묶음 | array<ref:curriculum_package> | ordered; set only where explicitly stated | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-specific required only by verified rule |
| platform.portfolio_items | 포트폴리오 항목별 자료와 설명 | array<ref:portfolio_item> | ordered; set only where explicitly stated | `[]` | PLATFORM_OR_TARGET_ONLY; optional in lesson; platform-specific required only by verified rule |

그룹별 대조는 실제 플랫폼 세부 필드 검증/실행 지원을 확정하지 않는다.
