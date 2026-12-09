# 목표 DB28 — 필드별 저장·조회 매핑과 권한/성능 명세

기준: [정확 타입](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [writer 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json) · [입출력 연결](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json) · [DDL](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db28-candidate-v02.sql). 이 문서는 목표 4테이블의 문서화이며 현재 기존 PG 구현의 물리 매핑 또는 신규 공개 API 확정이 아니다. 기존 v1 40개 경로는 [별첨](./api-detail-index.md)의 기존 타입을 따르며, 목표 이관 시 차이와 전환 여부를 각각 검증해야 한다. 신규 공개 wire가 미정인 21개 경로와 응답 미정 3개는 정확 의미 타입이 있어도 공개 HTTP 계약을 추측하지 않는다.

## 1. 물리 컬럼 전체와 논리 타입의 대응

아래 대응은 DDL 컬럼명과 내부 의미 타입의 비교이다. 공개 HTTP 필드의 실제 저장·응답 선택 규칙을 정하는 표가 아니다.

| 컬럼 | 입력/출력/생성 책임 |
| --- | --- |
| accounts.id | 내부 인증 성공 후 서버가 발급; AccountView.id |
| accounts.google_sub | 검증된 Google 인증 주체로부터; 공개 응답 미노출 |
| accounts.settings | StoredSettings; 공개 Settings는 위치 범주만 |
| accounts.created_at | 서버 생성 시각; AccountView.created_at |
| accounts.updated_at | 서버 갱신 시각; AccountView.updated_at |
| accounts.retired_at | 명시 계정 종료; 활성 조건; 일반 조회 미노출 |
| platforms.id | PlatformView.id / PlatformId |
| platforms.name | PlatformView.name |
| platforms.is_supported | PlatformView.is_supported; 실제 실행 허용 별개 |
| platforms.homepage_url | PlatformView.homepage_url |
| platforms.created_at | 서버 생성 시각; 공개 PlatformView에 없음 |
| platforms.updated_at | 서버 갱신 시각; 공개 PlatformView에 없음 |
| lessons.id | LessonId UUID; 경로/저장 결과/조회.id |
| lessons.account_id | 검증된 내부 계정에서 유도; 외부 입력으로 신뢰하지 않음 |
| lessons.draft | Content; 저장 지정 DRAFT만; LessonView.draft |
| lessons.latest | Content; 저장 지정 LATEST만; LessonView.latest |
| lessons.applied | Applied; 연결 및 정확 독립 관측의 확인 사실만; LessonView.applied |
| lessons.materials | Materials; 실제 자료 및 권리 검증 후 메타데이터; LessonView.materials |
| lessons.created_at | 서버 생성 시각; LessonView.created_at |
| lessons.updated_at | 서버 갱신 시각; LessonView.updated_at/목록.updated_at |
| lessons.retired_at | 명시 내부 만료; 마지막 본 유지; 일반 조회 제외 |
| operations.id | 서버 발급 bigint Id; 공개 decision/acceptance/preparation/record ID는 정확 사건 참조 |
| operations.account_id | 검증된 내부 계정에서 유도 |
| operations.type | REQUEST/START/END; 의미 단계, 작업 성공 상태가 아님 |
| operations.operation | RequestEnvelope/StartEnvelope, 필요한 입력만; END는 NULL |
| operations.record_refs | RecordRefs; 실제 소유·역할 검증, END는 정확 START 1개 |
| operations.result | 해당 writer END 타입; REQUEST/START는 NULL |
| operations.created_at | 서버 기록 시각; 실제 효과 관측 시각과 다름 |

정확한 물리 타입·제약은 본문과 고정 DDL 참조. API ID와 DB ID의 대응: LessonId=UUID, 내부 Id=양의 JS 안전 범위 정수, 외부 대상 ID는 해당 플랫폼의 문자열, 접근 참조는 opaque. 자료 ID는 레슨 소속 메타데이터의 정수이며 실제 파일 경로·비밀과 구별한다.

## 2. 공개 DTO 및 저장 경계

공개 후보 타입의 정확한 정의는 [API 상세 명세](./api-detail-index.md)와 [통합 스키마](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)에 있다. 기록의 정확 역할·입출력은 [입출력 연결](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json) 및 [writer 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json)에 명시된 범위만 적용한다.

공개 wire의 21개 미정 경로 및 3개 응답뿐 아니라 정의된 공개 후보 필드의 실제 연결·변환·응답 투영도 검증되어야 한다. 업로드 참조에서 실제 자료로 연결하는 규칙, 저장 결과의 changed와 특정 기록의 연결, 공개 결정/수락 ID의 정확 기록 선택을 이 문서로 정하지 않는다. 내부 의미 타입과 공개 응답은 동일하다고 가정하지 않는다.

## 3. 정본·보완 입력·관측 데이터의 정확 필드

### 3.1 Content의 19개 직접 필드

| 필드 | 타입 | 필수 | 저장 경로 |
| --- | --- | --- | --- |
| profile.display_name | string | 선택 | lessons.{draft,latest}.profile.display_name |
| profile.introduction | string | 선택 | lessons.{draft,latest}.profile.introduction |
| profile.credentials | array(Credential) | 선택 | lessons.{draft,latest}.profile.credentials |
| profile.links | array(Link) | 선택 | lessons.{draft,latest}.profile.links |
| profile.material_refs | array(MaterialRef) | 선택 | lessons.{draft,latest}.profile.material_refs |
| lesson.title | string | 선택 | lessons.{draft,latest}.lesson.title |
| lesson.description | string | 선택 | lessons.{draft,latest}.lesson.description |
| lesson.summary | string | 선택 | lessons.{draft,latest}.lesson.summary |
| lesson.recruitment | array(string) | 선택 | lessons.{draft,latest}.lesson.recruitment |
| lesson.delivery | array(enum(ONLINE, OFFLINE, TRAVEL)) | 선택 | lessons.{draft,latest}.lesson.delivery |
| lesson.locations | array(Location) | 선택 | lessons.{draft,latest}.lesson.locations |
| lesson.audience | array(string) | 선택 | lessons.{draft,latest}.lesson.audience |
| lesson.participants | object | 선택 | lessons.{draft,latest}.lesson.participants |
| lesson.packages | array(Package) | 선택 | lessons.{draft,latest}.lesson.packages |
| lesson.price_conditions | array(string) | 선택 | lessons.{draft,latest}.lesson.price_conditions |
| lesson.curriculum | array(object) | 선택 | lessons.{draft,latest}.lesson.curriculum |
| lesson.preparations | array(string) | 선택 | lessons.{draft,latest}.lesson.preparations |
| lesson.links | array(Link) | 선택 | lessons.{draft,latest}.lesson.links |
| lesson.material_refs | array(MaterialRef) | 선택 | lessons.{draft,latest}.lesson.material_refs |

Content 자체는 profile/lesson 두 객체가 필수이고 직접 필드는 선택이다. 각 중첩 타입의 정확 구조는 [JSON Schema](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) 및 [공용 타입](./api-detail-v2-shared-types.json) 참조. 본문이 값의 모든 관계 제약(예: min/max 의미)을 DB가 강제한다고 뜻하지 않는다. 자료 파일·참조는 별도 확인한다.

### 3.2 재준비 보완 입력 46개

| RB_InputFields 키 | 타입 | 필요 기록/변환 |
| --- | --- | --- |
| instructor.display_name | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.summary | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.introduction | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.credentials | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.location | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.contacts | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| instructor.service_description | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.title | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.summary | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.description | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.audience | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.procedure | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.client_preparation | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.content_items | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.preparations | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.curriculum | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.price | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.delivery | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.locations | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.contacts | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| lesson.materials | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.category | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.packages | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.package_options | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.keywords | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.qa | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.pre_work_questions | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.time_ranges | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.operation_mode | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.approval_message | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.notice | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.tutor_channel | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.contact_hours | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.staff_count | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.service_kind | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.question_choices | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.profile_title | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.price_history_visible | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.verified_age_visible | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.field_kind | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.notification | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.search_visible | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.trackback | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.publication | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.curriculum_packages | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |
| platform.portfolio_items | 정의 참조 | Q29의 필요 REQUEST 기록; 자동 정본 저장 금지 |

모든 키의 정확 Q29 기록 경로는 `operations.operation.input.corrections[].answers`의 해당 **문자열 키**다. 기존 RB 필드와 목표 Content/AppliedFact가 이름이 유사해도 자동 저장·변환으로 확정하지 않는다. 특히 platform.* 25개는 구체 7개 플랫폼별 원본 재사용/관측 대응 미정. 필요하면 명시 저장 및 변환 계약을 별도로 결정한다. 전체 타입/저장 경로는 [매핑 JSON](./db-storage-mapping-20261209.json) 참조.

### 3.3 AppliedFact 37개 허용 관측 필드

| field 허용값 | value 타입 | 저장 위치 |
| --- | --- | --- |
| profile.display_name | anyOf(string, null) | `lessons.applied[].content[].value` |
| profile.introduction | anyOf(string, null) | `lessons.applied[].content[].value` |
| profile.credentials | anyOf(array(Credential), null) | `lessons.applied[].content[].value` |
| profile.links | anyOf(array(Link), null) | `lessons.applied[].content[].value` |
| profile.material_refs | anyOf(array(MaterialRef), null) | `lessons.applied[].content[].value` |
| lesson.title | anyOf(string, null) | `lessons.applied[].content[].value` |
| lesson.description | anyOf(string, null) | `lessons.applied[].content[].value` |
| lesson.summary | anyOf(string, null) | `lessons.applied[].content[].value` |
| lesson.recruitment | anyOf(array(string), null) | `lessons.applied[].content[].value` |
| lesson.delivery | anyOf(array(enum(ONLINE, OFFLINE, TRAVEL)), null) | `lessons.applied[].content[].value` |
| lesson.locations | anyOf(array(Location), null) | `lessons.applied[].content[].value` |
| lesson.audience | anyOf(array(string), null) | `lessons.applied[].content[].value` |
| lesson.participants | anyOf(object, null) | `lessons.applied[].content[].value` |
| lesson.packages | anyOf(array(Package), null) | `lessons.applied[].content[].value` |
| lesson.price_conditions | anyOf(array(string), null) | `lessons.applied[].content[].value` |
| lesson.curriculum | anyOf(array(object), null) | `lessons.applied[].content[].value` |
| lesson.preparations | anyOf(array(string), null) | `lessons.applied[].content[].value` |
| lesson.links | anyOf(array(Link), null) | `lessons.applied[].content[].value` |
| lesson.material_refs | anyOf(array(MaterialRef), null) | `lessons.applied[].content[].value` |
| values.title | anyOf(string, null) | `lessons.applied[].content[].value` |
| values.category_path | anyOf(array(P0_Id), null) | `lessons.applied[].content[].value` |
| values.description | anyOf(string, null) | `lessons.applied[].content[].value` |
| values.recruitment | anyOf(enum(individual, group, corporate), null) | `lessons.applied[].content[].value` |
| values.delivery | anyOf(enum(offline, online), null) | `lessons.applied[].content[].value` |
| values.region | anyOf(P0_KmongRegion, null) | `lessons.applied[].content[].value` |
| values.main_images | anyOf(array(P0_AssetRef), null) | `lessons.applied[].content[].value` |
| values.process | anyOf(string, null) | `lessons.applied[].content[].value` |
| values.preparation | anyOf(string, null) | `lessons.applied[].content[].value` |
| values.packages | anyOf(array(P0_KmongPackage), null) | `lessons.applied[].content[].value` |
| values.category | anyOf("midi_mock", null) | `lessons.applied[].content[].value` |
| values.daw | anyOf(array(enum(consult, logic, cubase, ableton, fl, garageband)), null) | `lessons.applied[].content[].value` |
| values.goals | anyOf(array(enum(hobby, entrance, production)), null) | `lessons.applied[].content[].value` |
| values.keyboard | anyOf(enum(yes, chords, no), null) | `lessons.applied[].content[].value` |
| values.ages | anyOf(array(enum(under10, teens, 20s, 30s, 40s, 50plus)), null) | `lessons.applied[].content[].value` |
| values.genders | anyOf(array(enum(male, female)), null) | `lessons.applied[].content[].value` |
| values.format | anyOf(array(enum(individual, group, online, academy)), null) | `lessons.applied[].content[].value` |
| values.location_mode | anyOf(array(enum(any, studio, travel, online)), null) | `lessons.applied[].content[].value` |

각 관측 사실은 field/value/observed_at/record_id 필수. 외부 대상 단위 Applied는 platform_id, target.type/id, record_id, content(사실 배열 또는 null). 동일 이름의 본문·보완값은 승인 또는 관측의 증거가 아니다. 다른 플랫폼의 전용 필드 추가는 명시 설계 및 검증 이후만 허용.

### 3.4 자료·설정 JSONB

| 정확 필드 | 위치/보호 |
| --- | --- |
| Material.id (integer) | `lessons.materials[].id`; 서버 확인 후 메타데이터 |
| Material.location (string) | `lessons.materials[].location`; 서버 확인 후 메타데이터 |
| Material.filename (string) | `lessons.materials[].filename`; 서버 확인 후 메타데이터 |
| Material.media_type (string) | `lessons.materials[].media_type`; 서버 확인 후 메타데이터 |
| Material.size_bytes (integer) | `lessons.materials[].size_bytes`; 서버 확인 후 메타데이터 |
| MaterialRef.id/role | Content.profile/`lesson.material_refs[]`; 정확 소속·권리 확인 |
| StoredSettings.connections.PL01–PL07 | accounts.settings.connections; 값은 null 또는 StoredAuthLocation |
| StoredAuthLocation.location | LOCAL/REMOTE |
| StoredAuthLocation.ref | 비밀 아닌 내부 collection ref; 외부 계정·환경·자원 incarnation의 확인은 격리 저장소 |
| Settings.connections 공개 값 | LOCAL/REMOTE/null; 내부 ref 노출 금지 |


## 4. 기록 writer와 저장 위치

REQUEST는 필요할 때만 operations.operation에 definition_id/input을 저장한다. 본문 전체를 로그에 복사하지 않는다. START는 실제 작업 정의와 필요한 입력, END는 해당 START 1개 참조 및 정확 결과를 저장한다. 정상 단순 조회의 자동 사건 기록을 강제하지 않는다.

| 요청 | 의미 | REQUEST 정확 타입 | 기록 조건 |
| --- | --- | --- | --- |
| Q01 | Google 로그인 | #/$defs/Q01Input | 정확한 인증 문맥/기존 계정 또는 접근 참조. 사용자 직접 인증이 필요하면 안내 반환으로 작업 종료; 인증 브라우저/SSO challenge 수명은 인증 소유자가 별도 관리. |
| Q02 | 최초 이용 결정(동의/거절) | #/$defs/Q02Input | 정확한 인증 문맥/기존 계정 또는 접근 참조. 사용자 직접 인증이 필요하면 안내 반환으로 작업 종료; 인증 브라우저/SSO challenge 수명은 인증 소유자가 별도 관리. |
| Q03 | Google 재인증 | #/$defs/Q03Input | 정확한 인증 문맥/기존 계정 또는 접근 참조. 사용자 직접 인증이 필요하면 안내 반환으로 작업 종료; 인증 브라우저/SSO challenge 수명은 인증 소유자가 별도 관리. |
| Q04 | 로그아웃 | #/$defs/Q04Input | 정확한 인증 문맥/기존 계정 또는 접근 참조. 사용자 직접 인증이 필요하면 안내 반환으로 작업 종료; 인증 브라우저/SSO challenge 수명은 인증 소유자가 별도 관리. |
| Q05 | 자신의 계정/설정/연결 조회 | #/$defs/Q05Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q06 | 설정 수정 | 없음(HOLD) | HOLD |
| Q07 | 외부 계정 연결 | #/$defs/Q07Input | Server retained first after validation; precise verified external account/connection and separate consent; private resource ref, actual publish/restore/revoke/disposal facts; no secret in ordinary DB or public output. |
| Q08 | 외부 계정 연결 해제 | #/$defs/Q08Input | Server retained first after validation; precise verified external account/connection and separate consent; private resource ref, actual publish/restore/revoke/disposal facts; no secret in ordinary DB or public output. |
| Q09 | 계정 삭제 | #/$defs/Q09Input | 검증 계정/연결 식별 및 현재 상태; 목표 이미 달성 시 필요한 현재 사실 반환. 접근/실제 폐기 불명 구별. |
| Q10 | 신규 레슨 임시저장 | #/$defs/NewSaveRecord | Client supplies existing lesson UUID candidate before first save, actual first valid save creates row; no creation_ref/digest requirement. Existing CREATE same current content no change; differing content/retired conflict; new explicit update only. |
| Q11 | 신규 레슨 확정 저장 | #/$defs/NewSaveRecord | Client supplies existing lesson UUID candidate before first save, actual first valid save creates row; no creation_ref/digest requirement. Existing CREATE same current content no change; differing content/retired conflict; new explicit update only. |
| Q12 | 레슨 목록 조회 | #/$defs/Q12Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q13 | 레슨 저장본 조회 | #/$defs/Q13Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q14 | 기존 편집본 저장 | #/$defs/ExistingSaveRecord | Full input validated; necessary minimal REQUEST lesson_id; preserve ordered save and other copies. |
| Q15 | 기존 레슨 최신본 확정 | #/$defs/ExistingSaveRecord | Full input validated; necessary minimal REQUEST lesson_id; preserve ordered save and other copies. |
| Q16 | 외부 등록물 연결 | #/$defs/Q16Input | lesson_id+정확 대상/관계, 현재 존재/관리 여부와 권한/참조 확인. 이미 충족 시 무변경. 외부 삭제와 내부 해제 별개. |
| Q17 | 외부 등록물 연결 해제 | #/$defs/Q17Input | Exact relation removal; if explicit final APPLIED removal would make all NULL, preserve physical last APPLIED and retire; no external deletion. |
| Q18 | 외부 등록물 재연결 | #/$defs/Q18Input | lesson_id+정확 대상/관계, 현재 존재/관리 여부와 권한/참조 확인. 이미 충족 시 무변경. 외부 삭제와 내부 해제 별개. |
| Q19 | 편집본 삭제 | #/$defs/Q19Input | Exact current draft deletion; if last nonnull copy keep physical DRAFT, set retired_at and return lesson_retired; actual impact/refs checked. |
| Q20 | 레슨 삭제 | #/$defs/Q20Input | lesson_id+정확 대상/관계, 현재 존재/관리 여부와 권한/참조 확인. 이미 충족 시 무변경. 외부 삭제와 내부 해제 별개. |
| Q21 | 다른 레슨/외부 정보 가져오기 | #/$defs/Q21Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q22 | 외부 인증 | #/$defs/Q22Input | Server retained first after validation; precise verified external account/connection and separate consent; private resource ref, actual publish/restore/revoke/disposal facts; no secret in ordinary DB or public output. |
| Q23 | 외부 인증/접근/보존 종료 | #/$defs/Q23Input | Server retained first after validation; precise verified external account/connection and separate consent; private resource ref, actual publish/restore/revoke/disposal facts; no secret in ordinary DB or public output. |
| Q24 | 외부 접근 권한 결정 | #/$defs/AuthDecisionRecord | condition_ref 또는 정확 준비/승인 record_id. 같은 조건·같은 결정 조회/재사용; 다른 결정의 허용 조건 검증, 승인 철회/권한 갱신 의미 보존. 정확 승인 snapshot 필요할 때 보존. |
| Q25 | 인증 정보 보존 권한 결정 | #/$defs/AuthDecisionRecord | Server retained first after validation; precise verified external account/connection and separate consent; private resource ref, actual publish/restore/revoke/disposal facts; no secret in ordinary DB or public output. |
| Q26 | 인증 정보 전달 권한 결정 | #/$defs/AuthDecisionRecord | condition_ref 또는 정확 준비/승인 record_id. 같은 조건·같은 결정 조회/재사용; 다른 결정의 허용 조건 검증, 승인 철회/권한 갱신 의미 보존. 정확 승인 snapshot 필요할 때 보존. |
| Q27 | 외부 변경 권한 결정 | #/$defs/MutateApprovalRecord | Reference immutable owned PREPARE END + selected item indices + exact decisions/consents, no duplicate reviewed values. Validate current conditions separately. Exact accepted decision END required before acceptance, REQUEST alone not authority. |
| Q28 | 외부 업무 정보 준비 | #/$defs/Q28Input | PREPARE actual START/END with necessary immutable output; terminate before user action. Q29 sends exact prior preparation_end_id plus typed actual corrections; no persistent waiting execution. |
| Q29 | 외부 업무 정보 재준비 | #/$defs/Q29Input | PREPARE actual START/END with necessary immutable output; terminate before user action. Q29 sends exact prior preparation_end_id plus typed actual corrections; no persistent waiting execution. Explicit reprepare may omit corrections after auth/rule/other changed conditions; new request always rechecks. |
| Q30 | 플랫폼 지원/조건 조회 | #/$defs/Q30Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q31 | 외부 대상 목록/상세/상태 조회 | #/$defs/Q31Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q32 | 외부 변경 결과 확인 | #/$defs/Q32Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q33 | 외부 관리 대상 생성 | #/$defs/Q33Input | 정확 승인 및 목표, 현재 대상 상태 확인, 관련 변경 충돌 직렬화·단일 수행권. 현재 목표 충족이면 무변경, 명확 미충족이고 이전 효과 불명 없을 때만 실행. 수락/시작/종료 및 불명 근거 보존. |
| Q34 | 외부 정보/상태 수정 | #/$defs/Q34Input | 정확 승인 및 목표, 현재 대상 상태 확인, 관련 변경 충돌 직렬화·단일 수행권. 현재 목표 충족이면 무변경, 명확 미충족이고 이전 효과 불명 없을 때만 실행. 수락/시작/종료 및 불명 근거 보존. |
| Q35 | 외부 관리 대상 삭제 | #/$defs/Q35Input | 정확 승인 및 목표, 현재 대상 상태 확인, 관련 변경 충돌 직렬화·단일 수행권. 현재 목표 충족이면 무변경, 명확 미충족이고 이전 효과 불명 없을 때만 실행. 수락/시작/종료 및 불명 근거 보존. |
| Q36 | 현재 처리 과정/기존 요청 결과 조회 | #/$defs/Q36Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q37 | 오류 대응 안내 조회 | #/$defs/Q37Input | 기존 대상·현재 관측·기록 ID로 조회. 반복 허용, 읽기 비용/횟수 제한. Q32의 후속 관측은 원래 작업 재실행 아님; 현재 사실과 과거 효과 귀속 구별. |
| Q38 | 후속 동작 전달 | #/$defs/Q38Input | 원래 기록 및 새 요청 식별. 해당 새 요청의 정책 적용; 종료된 작업 재개/자동 실행 없음. |
| Q39 | 의견 전달 | 없음(HOLD) | HOLD |

| START 정의 | 원 요청 | input 타입 | END result 타입 | 정확 인과 |
| --- | --- | --- | --- | --- |
| SAVE_LESSON | Q10, Q11, Q14, Q15 | 인라인 입력 스키마 | SaveEnd | REQUEST exact Q10/11/14/15 |
| DELETE_DRAFT | Q19 | #/$defs/Q19Input | DraftDeleteEnd | REQUEST Q19 |
| LINK_EXTERNAL | Q16, Q18, Q33, Q32 | #/$defs/LinkStart | BindingEnd | REQUEST Q16/Q18 or exact confirmed external creation observation END + original owned goal |
| UNLINK_EXTERNAL | Q17, Q18 | #/$defs/UnlinkStart | BindingEnd | REQUEST Q17/Q18 and exact existing binding anchor |
| CONNECT_PLATFORM | Q07 | #/$defs/ConnectionStart | ConnectionEnd | REQUEST Q07 + verified auth context |
| DISCONNECT_PLATFORM | Q08 | #/$defs/DisconnectStart | ConnectionEnd | REQUEST Q08 + exact connection record |
| RETIRE_LESSON | Q20 | #/$defs/RetireLessonStart | RetireLessonEnd | REQUEST Q20 |
| RETIRE_ACCOUNT | Q09 | #/$defs/RetireAccountStart | RetireAccountEnd | REQUEST Q09 |
| ACCEPT_AUTH_DECISION | Q24, Q25, Q26, Q27 | 인라인 입력 스키마 | AuthDecisionEnd | Exact Q24/Q25/Q26/Q27 REQUEST and decision_record_id. For Q27 require exact owned PREPARE END/item indices, verified current basis and actual consent before accepted=true. Q27 request alone never proves accepted approval. |
| TERMINATE_AUTHORITY | Q23, Q08, Q09 | #/$defs/AuthTerminationStart | AuthTerminationEnd | REQUEST Q23/Q08/Q09 + exact decision records |
| CONFIRM_AUTH_PRESERVATION | Q25 | #/$defs/PreserveAuthStart | PreserveAuthEnd | Q25 approval REQUEST and exact consent/connection; START contains reserved resource_ref |
| EVALUATE_MATERIAL_CLEANUP | Q19, Q20, Q09, Q14, Q15 | #/$defs/MaterialCleanupTarget | CleanupEvaluationEnd | exact source mutation/retirement REQUEST or END + protected material identity |
| CONFIRM_AUTH_DISPOSAL | Q23, Q08, Q09 | #/$defs/ConfirmDisposalStart | ConfirmDisposalEnd | exact disconnect/termination END + exact connection; compare cleanup scope |
| CREATE_ACCOUNT | Q01, Q02 | #/$defs/CreateAccountStart | CreateAccountEnd | new/existing verified account; actual authenticated Q01/Q02 fact only after account row exists; no fake preaccount FK |
| TRANSFER_AUTH | Q26 | #/$defs/TransferStart | TransferEnd | exact Q26 approval REQUEST |
| CONFIRM_TRANSFER_CLEANUP | Q26 | #/$defs/TransferCleanupStart | TransferCleanupEnd | exact TRANSFER_AUTH START |
| ACCEPT_EXTERNAL | Q33, Q34, Q35 | #/$defs/AcceptanceInput | AcceptanceEnd | REQUEST Q33/Q34/Q35 and Q27 approval records; exact requested goal partition |
| EXECUTE_EXTERNAL | Q33, Q34, Q35 | #/$defs/ExecuteInput | ExecutionEnd | ACCEPT_EXTERNAL END + exact approved item; approval/prep refs resolved transitively |
| VERIFY_EXTERNAL | Q32 | #/$defs/VerifyInput | VerificationEnd | exact prior EXECUTE_EXTERNAL START plus owned Q32 REQUEST if necessary |
| REFLECT_EXTERNAL | Q32, Q33, Q34, Q35 | #/$defs/ReflectInput | ReflectionEnd | exact verified execution/observation END |
| PREPARE | Q28, Q29 | #/$defs/PrepareInput | PreparationEnd | REQUEST Q28/Q29 plus previous PREPARE END if Q29 |
| RESTORE_AUTH | Q22, Q33, Q34, Q35 | #/$defs/RestoreAuthStart | RestoreAuthEnd | exact owned connection/retention decision, Q22 or eligible accepted goal; exact resource_ref |


## 5. 권한 및 DB 보안

| 원본 조건 | 확인 범위 |
| --- | --- |
| operations 기록 writer | SELECT/INSERT; UPDATE/DELETE/TRUNCATE 금지 (후보 DDL 주석의 명시 조건) |
| 계정·레슨·기록 소유권, 정확 인과 참조, 활성 여부 | 서버가 검사하는 설계 조건; 물리 FK만으로 충분하지 않음 |
| 외부 인증 비밀 | 일반 DB에 보관하지 않고 격리 인증 저장소 경계 사용 |

[DDL 원본](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db28-candidate-v02.sql)과 [정책 원본](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) 참조. 실제 DB 역할명·ROLE/GRANT·RLS 및 세부 CRUD 권한은 미정이며 실행/교차 계정 직접 SQL 시험은 미실행이다.

## 6. 서비스 인증·외부 인증 수명주기

| 구분 | 현재 확인 가능한 사실 | 목표/미확정 |
| --- | --- | --- |
| 서비스 로그인 | 로컬 synthetic Viewer 구성의 LocalSessions: 메모리 세션 map, 기본 TTL 1800초, lr_mock_session HttpOnly/SameSite=strict, loopback origin/host, 최대 128 활성 세션, 만료 제거 및 재시작 시 메모리 소실. 해당 구성의 코드 확인에 한정. | Google SSO callback, 세션 저장 위치·키·발급/갱신/종료/만료·CSRF·운영 TTL 미확정; 로컬 수치를 운영값으로 채택하지 않음 |
| 외부 임시 인증 | 정확 계정·현재 권한·유효성 확인 후 단기 access_ref/generation; Viewer 수명 별도 | 실제 운영 제한·플랫폼 허용 및 브라우저 수명 값은 별도 확정 |
| 외부 보존 | 로컬 합성 DPAPI 보존·복원/철회 증거; 일반 목표 DB는 nonsecret locator만 | 별도 동의, 암호화 격리 저장, 확인 후 참조 공개, 승인 수명/expiry 및 실제 보존 정책의 키·기간 미확정 |
| 외부 복원 | 현재 권한·정확 자원으로 새 격리 문맥에서 실제 계정 재검증 | 실패/불명은 직접 인증 안내 및 추가 효과 차단; 만료/철회 우선 |
| 종료·폐기 | 접근 차단과 실제 삭제 확인 별도, 불명은 UNKNOWN/PENDING | 실제 운영 백업/복제본·폐기 기간·증거 정책 및 다중 사용자 시험 필요 |

Redis/pgvector를 사용하지 않는 이유는 현재 구조화 레슨 정보와 서버 권한 중심 설계에 별도 벡터 검색/공유 캐시가 필요하다는 근거가 없기 때문이다. 교육상 필수 여부는 확인 대상이다. [로컬 세션 코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/app/http/viewer_composition.py) · [인증 보존 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/retained-auth-contract-v01.json) · [실제 로컬 검증](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json).

## 7. 인덱스·실행 계획

| 인덱스 | 정확 정의 | 근거·조회 | 확인 상태 |
| --- | --- | --- | --- |
| operations_one_end | UNIQUE ((record_refs[1])) WHERE type='END' | 동일 START 참조 END 중복 제한; 실제 존재/효과 단일 수행권은 서버 | DDL14/14에서 후보 기본 제약 시험; 운영 성능 미측정 |
| operations_account_id | (account_id,id) | 본인 기록 ID 범위·정렬 조회 | 대표 목록 조회 EXPLAIN ANALYZE 미실행 |
| operations_refs | GIN (record_refs) | 정확 인과 배열 포함 조회 | 포함 연산/표본 규모별 계획 미실행 |
| lessons_account | (account_id,id) | 본인 레슨 목록·UUID 정렬, 활성 필터 별도 | 활성 행 선택률/목록 성능 미측정 |

인덱스 정의는 고정 DDL에서 확인된다. 조회 목적은 인덱스 구조의 설명이며 확정된 운영 쿼리 계약은 아니다. 대표 쿼리·표본·성능 시험의 구체 계획은 미확정, EXPLAIN ANALYZE는 미실행이다. DDL14/14는 후보 기본 제약 시험, 기존 PG374/374는 기존 제품 회귀다.

## 8. 잔여 계약

정확 공개 DTO/권한 오류와 실제 HTTP/저장 동작 전수 연결, 7개 플랫폼 보완·관측 구조 및 정본 재사용, 전체 물리 이관·권한·경합·실제 운영 세션·실행 계획·백업/복원은 미완료다. 4테이블/28컬럼 자체 및 기존 writer/보안 정책을 변경하지 않는다.
