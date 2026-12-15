# DB 최종 설계 — 팀 검토 기준안 (2026-12-15)

**상태: REVIEW / 설계 합의 전 / 운영 적용·마이그레이션 금지.**  
기준 스냅샷: `366d32ad9fb8d57a70527c45fcccf1fd81dadc9a` (레슨 검토 브랜치). 최신 원천 main `9f894967ebe24941232881f50dce1f041c173070`, 탈잉 후속 관측 `434625a184a5fee63237c39a60bee1e01dbbf3a2`. 이 문서는 기존 검토 산출물의 정리 및 판단 기준이며 신규 규격을 채택하거나 실제 DB/API/제품을 변경하지 않는다. 문서 번호와 실제 운영 정의 버전을 혼동하지 않는다.

## 1. 팀 검토의 목적

4개 물리 테이블, 33개 컬럼 유지 후보에서 각 정보가 필요한 이유, 값/조건, 다른 정보와의 연결, 정보 중복·손실, 정상/오류/불명 처리의 충분성을 검토한다. 기존 결정의 불필요한 재논의보다 구체적인 반례로 검토한다. 원천 불충분, 구현 미검증, 설계 자체 결함을 구별한다.

**현재 통합본 주의:** `design.json`은 여전히 레슨 V02 스키마/대응표를 참조한다. 레슨 V08 검토본, V07 대응표, 플랫폼 V05.10 후보, operations V17은 서로 독립된 검토 산출물이다. 단일 실행 가능한 최종 통합 스키마로 주장하지 않는다. `schema.sql`에는 L13 손상(함수 본문 중 잘린 문자열과 중복 CREATE TABLE platforms, 잘못된 dollar delimiter)이 실제로 존재한다. 원본 DDL 수리·PG 실행은 별도 필수 관문. 물리 정의의 표는 DDL 실행 결과가 아닌 `design.json.physical` 기준이다.

## 2. 책임과 관계

```mermaid
erDiagram
  accounts ||--o{ lessons : owns
  accounts o|--o{ operations : "account_id (system exception)"
  accounts {
    BIGINT id PK
    INTEGER version
    TEXT google_sub UK
    JSONB settings
  }
  lessons {
    UUID id PK
    BIGINT account_id FK
    JSONB draft
    JSONB latest
    JSONB applied
    JSONB materials
  }
  platforms {
    BIGINT id PK
    INTEGER version
    TEXT name
    JSONB reference
  }
  operations {
    BIGINT id PK
    BIGINT account_id FK
    TEXT type
    TEXT action
    BIGINT_ARRAY record_refs
    JSONB data
  }
```

ERD는 물리 FK만 표시한다. 논리 참조: lessons.applied.applied_refs[].platform_id → platforms.id, record_id → operations.id, operations.record_refs[] → 선행 operations.id, 업무별 API/service 계약·정확 원본 및 정의 pin을 통한 lesson/platform 참조. JSON/배열 내부 참조는 일반 FK로 자동 보장되지 않으므로 신뢰된 writer의 정확한 대상·소유·버전·참조 역할 검사 필요.

### accounts (7 컬럼)

| 필드 | 타입 | 의미 및 제약 |
|---|---|---|
| id | BIGINT | PK identity; 불변 |
| version | INTEGER | 양의 정의 버전, 명시 |
| google_sub | TEXT | UNIQUE; verified subject |
| settings | JSONB | StoredSettings; non-secret |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |
| retired_at | TIMESTAMPTZ | nullable; 현재 종료 |

### lessons (10 컬럼)

| 필드 | 타입 | 의미 및 제약 |
|---|---|---|
| id | UUID | PK |
| version | INTEGER | 양의 정의 버전, 명시 |
| account_id | BIGINT | NOT NULL FK accounts |
| draft | JSONB | nullable common Content |
| latest | JSONB | nullable common Content; 명시 확정 |
| applied | JSONB | nullable Applied; 공통 Content 1개 |
| materials | JSONB | Materials URL 배열 |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |
| retired_at | TIMESTAMPTZ | nullable; 마지막 본 보존 후 논리 종료 |

### platforms (8 컬럼)

| 필드 | 타입 | 의미 및 제약 |
|---|---|---|
| id | BIGINT | PK identity; 불변 |
| version | INTEGER | 양의 테이블 정의 버전 |
| name | TEXT | 표시명 |
| is_supported | BOOLEAN | 전체 지원 표시; default false |
| homepage_url | TEXT | 대표 URL |
| reference | JSONB | nullable PlatformReference; exact V04 bundle |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |

### operations (8 컬럼)

| 필드 | 타입 | 의미 및 제약 |
|---|---|---|
| id | BIGINT | PK identity |
| account_id | BIGINT | nullable FK accounts.id, restricted system/pre-account exceptions |
| version | INTEGER | NOT NULL >0 |
| type | TEXT | REQUEST/RESPONSE/TASK/END |
| action | TEXT | REQUEST/TASK required, RESPONSE/END null |
| record_refs | BIGINT[] | NOT NULL default []; distinct prior exact references |
| data | JSONB | NOT NULL object |
| created_at | TIMESTAMPTZ | NOT NULL record creation time |

공통: created_at/updated_at은 실제 생성/변경 시각. retired_at은 논리 종료. bigint PK/참조의 안전한 정수 범위 1~9007199254740991. lessons UUID는 최초 생성 시 안정. version은 테이블 독립 정의 버전, 데이터 수정 카운터가 아님. 과거 정의 보존, 정확한 release/version+type/action 및 platform id+version으로 복원. 신규 번호 할당/동시성·실제 배포는 미정. 실제 행 버전은 V08/V17 문서 번호가 아니다.

## 3. accounts.settings 및 생명주기

```json
{"auth_storage":"SERVER","auth_discard_at":null,"auth_storage_ref":null}
```

| 위치 | 기한 | 참조 | 의미 |
|---|---|---|---|
| LOCAL | null | null | 서버 보존 없음; 로컬 구현 HOLD |
| SERVER | null | null | 작업 중 임시 사용 |
| SERVER | 절대 시각 | null | 보존 설정만 있음 또는 현재 참조 없음 |
| SERVER | 절대 시각 | non-secret reference | 실제 계정 단위 저장소 참조, 접근 권한 자체 아님 |

Google SSO 검증 sub만 저장. 인증 원본·비밀 금지. 보존 허가/접근 권한/외부 쓰기 승인 별도. 사용 차단과 실제 파기 구분. 만료 후 사용 금지; 만료된 설정 기록이 존재해도 실제 보존 권한 아님. 동일 sub 활성 로그인은 신규 생성 아님; 종료 계정은 명시 복원/이전 권한 격리. 정확한 실제 시각·소유·권한·자원 검증은 writer. 근거 [accounts-settings-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/accounts-settings-review-20261212.md).

## 4. lessons — 상세 공통 콘텐츠

draft(편집 중) / latest(명시 확정 등록 대상) / applied(실제 외부 반영 확인)는 독립 변경. 공통 Content 규격 유지; 세 개의 JSONB는 개별 NULL 가능, 활성 레슨은 최소 하나 존재. 현재 V08 schema는 V07과 같은 구조. 기존 V02/V05/V06/V07 역사 보존. 필수/선택은 공통 저장의 partial 허용과 플랫폼 제출 시 조건을 분리.

| 정의 | 필수 하위 키 | 하위 필드 및 타입(개요) |
|---|---|---|
| Credential | type, description | type: string; description: string; start_month: string; end_month: string; ongoing: boolean |
| Contact | type, value | type: string(PHONE/FAX); value: string; public: boolean |
| Profile | — | display_name: string; title: string; description: string; summary: string; credentials: array; contacts: array |
| Item | — | title: string; description: string |
| Group | type, item_indices | type: string(PROCEDURE/STAGE/CLASS); title: string; item_indices: array |
| Curriculum | — | items: array; groups: array |
| Participants | — | description: string; min: integer; max: union |
| Location | — | mode: string(ONLINE/IN_PERSON); venue_type: string(INSTRUCTOR_SITE/PARTICIPANT_SITE/OTHER_SITE); region: string; address: string; description: string; negotiable: boolean; address_visibility: string(HIDDEN/REGION_ONLY/FULL_ADDRESS) |
| Slot | day, start, end | day: string(MON/TUE/WED/THU/FRI/SAT/SUN); start: string; end: string |
| Schedule | — | location: Location; availability: array |
| Pricing | — | minutes_per_class: integer; class_count: union; amount: integer; charge_basis: string(PER_PERSON/PER_GROUP); tax_included: boolean; amount_basis: string(PACKAGE/SESSION/HOUR) |
| Package | — | title: string; description: string; curriculum: Curriculum; participants: Participants; schedule: array; preparations: array; pricing: Pricing |
| Lesson | — | title: string; description: string; summary: string; keywords: array; packages: array |
| Material | url, target | url: string; target: string |
| Content | — | profile: Profile; lesson: Lesson; material_links: array |
| Applied | content, applied_refs | content: Content; applied_refs: array |
| Materials | — | URL 배열 |

정확 타입·범위·패턴은 [lesson-content-v08/json-values.schema.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/json-values.schema.json). 주요 의미 규칙: 문자열 공백 금지, positive time/count; 명시 미정 class_count=null vs 미수집 생략; participants.max=null은 상한 없음. 경력 연월 순서, ongoing/end_month 상호 조건; 그룹 참조 index 및 순서, 같은 패키지 관계; 요일별 시작/종료 및 동일 행 중첩; 온라인/대면 및 주소 공개 범위; 가격 amount/amount_basis 쌍, 정수 KRW, PACKAGE/SESSION/HOUR, PER_PERSON/PER_GROUP, tax_included boolean. 의미 검증과 제출 준비 검증은 별개. 같은 판매 조건 확인 및 정확한 유리수 환산 후 정수 원 금액만 허용; 임의 반올림/가격·세금 추정 금지. 가격 기준이 같은 경우 추가 환산 조건 불필요. 회차별 시간 차이/한 판매 옵션의 독립 복수 가격은 구조 한계: 원문 보존·보완/범위 판단, 임의 평균/동일화 금지. 신규 공통 필드 확정 없음.

### applied
```json
{"content":{"lesson":{"title":"예시 레슨"}},"applied_refs":[{"platform_id":1,"url":"https://example.invalid/post/101","record_id":105}]}
```
공통 확인값 한 번 저장. 빈 content는 연결 있지만 공통 확인값 없음; SQL NULL은 반영 관계 없음. record_id는 해당 관계의 최신 커밋된 반영 END; 외부 ID/환경/계정/종류/최초 anchor는 정확한 기록 역할에서 복원. 동일 URL로 다른 자원 식별 가능, URL만으로 관계를 묶지 않음. draft/latest를 그대로 반영본으로 복사하지 않는다. 전체 현재 대상에서 동일 의미 확인값만 저장, 충돌/미확인 제외. 부분 조회의 누락은 삭제 아님. 반영본과 END 원자성/복구 및 동시성 검증 필요. 근거 [applied-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/applied-review-20261212.md) (Content V02 문구 및 count 용어는 V08과 동기화 필요).

### materials
불변 HTTPS 소속 URL 배열 default [] (비밀/서명 URL 금지), `material_links[]`는 정확 URL+Content JSON pointer. 기존 materials 상세 계약의 role 표현(V02)을 그대로 V08에 추가하지 않는다. 동일 대상 이미지의 대표/상세/순서·공개 용도는 변환/사용자 확인에서 정확 tuple로 지정; storage identity/owner/bytes 및 출처 확인. 외부 공개 링크와 내부 소유 파일 구별. 신규 UUID STAGED, 최초 저장과 소속 부착, 참조 보호, 연결 제거와 물리 파기 독립. H04 파기 정책 및 실제 writer/storage 미결. 근거 [materials-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/materials-review-20261212.md), [lesson-content-v08/semantic-review.mjs](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/semantic-review.mjs). 구형 MaterialRef(url,role) → V08 target 연결의 실제 통합은 별도.

## 5. platforms.reference — 현재 통합 V04와 V05.10 후보의 관계

물리 테이블 8컬럼 변경 없음. 현재 상위 DB 규격은 `{screens,results}` V04이며 V05.10은 URL 중심 배열 후보다. V05.10 실제 구조는 page_url → items[] → locator(fixed/pattern,information) / requires / input(type,constraints,lesson_field_mapping) / flow(click,hover,set,press) → outcomes(checks,writes,page_url,tab). 행동별 조건·효과·전이 확인; 쓰기 미관측은 writes:null, 무효과 단정 금지. page_url은 문자열, 내부 요소 locator, 확인된 정보만 사용. 실행 절차·행위의 업무 목적/대상 상태 및 직접 관측 조건을 구별. 접근/권한·선행 준비 조건은 실제 관측 근거와 연결. 상세 schema [reference-v05-six-platform-review/v05.10-source-first-outcomes/reference.v05.10.schema.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v05.10-source-first-outcomes/reference.v05.10.schema.json).

- V05.10 6개 혼합 버전 후보: 28개 구조화 입력, 나머지 규격·위치·분기 미확정; 95/95 집중 표준/정적 검증은 live/PG 검증 아님. 크몽 source-to-tree 전체 투영과 실행 가능 후보 분리.
- 탈잉 최신 후속 관측 434625a184a5fee63237c39a60bee1e01dbbf3a2: grouped screen_fields 28개(185 원자 항목과 별도). 이전 24개 대비 운영 클래스 소개 수정 제한, 회차 및 참여 유형/시간 비활성, 수강료 입력 가능 표시와 서버 수락 미확인, 상태 변경 안내 추가. 임시 초안과 운영 상태 일반화 금지. 일정·장소는 OPEN 상태의 별도 운영 업무로 HOLD, 자동 등록 범위에 임의 포함 안 함. [원천](https://github.com/ik-e/chaja-you/blob/434625a184a5fee63237c39a60bee1e01dbbf3a2/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json).
- reference 변경 관측과 검토/활성화 독립. 해당 플랫폼 pin만 전진, 변경 없는 다른 플랫폼 pin 유지. 정확한 이전/현재 규격 복원, 비교 범위·digest·근거, 변경 시 승인 및 입력 재검증. 무변경도 확인된 비교의 결과. is_supported=true 자체는 행동 허용이 아님. 멘토 일 1회 제안은 실제 주기/허용 범위 미확정, 외부 등록물 자동 감시와 구분. 근거 [platform-reference-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/platform-reference-review-20261212.md).

## 6. operations V17 — immutable event records

REQUEST / RESPONSE: 실제 API가 정의하는 normalized request/response를 그대로 또는 필요한 lossless projection으로 참조. RESPONSE는 finalized server response이지 수신 확인 아님. TASK / END: 실제 시작/종료 업무의 계약. REQUEST/TASK action 필수, RESPONSE/END null; 각각 첫 record_refs가 정확 REQUEST/TASK. 동일 계정 및 정의 버전, 유일 pair, 존재하는 선행 참조. 실행 전에 실제 시작 자체가 없는 거절은 RESPONSE; 가상 TASK/END 생성하지 않음. 한 요청의 복수 작업 및 응답-실행 독립. 사용자 승인은 독립 REQUEST/RESPONSE; 승인 당시 입력·범위·정의 pin 보호. DB에 API 계약을 중복 생성하지 않음.

### 25개 TASK 및 25개 END 업무 계약 후보

| 범위 | action | 목적 | 성공 조건 | 상태 |
|---|---|---|---|---|
| 계정 | `CREATE_ACCOUNT` | 검증된 신규 계정 생성 | 이번 작업으로 실제 신규 계정 생성 확인. 기존 동일 계정 생성 경합이면 중복 FAILED; 일반 기존 로그인은 생성 작업 아님. | CANDIDATE |
| 계정 | `UPDATE_SETTINGS` | 요청 설정 적용 | 요청한 설정이 실제 현재 상태와 일치 | CANDIDATE |
| 계정 | `DELETE_ACCOUNT` | 계정 사용 종료 및 논리 삭제 | 접근 차단 및 논리 삭제를 확인 | CANDIDATE |
| 계정 | `RESTORE_ACCOUNT` | 조건을 충족한 계정 복원 | 계정 활성화 및 파기 중/권한 조건 확인 | CANDIDATE |
| 레슨 및 자료 | `SAVE_DRAFT` | 정확한 편집본 저장 | 요청값과 저장값 일치 및 필요한 자료 연결 | CANDIDATE |
| 레슨 및 자료 | `CONFIRM_LESSON` | 정확한 등록 대상 확정 | 등록 대상 저장 및 필요한 자료 연결 확인 | CANDIDATE |
| 레슨 및 자료 | `DELETE_DRAFT` | 활성 편집본 제거 또는 마지막 본 보존과 레슨 논리 종료 | 정확한 제거/마지막 본 논리 종료/이미 없음 확인; 마지막 저장본 보존 정책 유지. | CANDIDATE |
| 레슨 및 자료 | `DELETE_LESSON` | 레슨 논리 삭제 | 정확 레슨의 논리 삭제 확인 | CANDIDATE |
| 레슨 및 자료 | `SAVE_MATERIAL` | 자료 저장 및 소속 확인 | 예약 URL에서 저장과 소속이 실제 확인 | CANDIDATE |
| 레슨 및 자료 | `REMOVE_MATERIAL` | 자료 연결 제거 | 정확 자료의 연결 제거 확인 | CANDIDATE |
| 레슨 및 자료 | `DISPOSE_MATERIAL` | 자료 원본 파기 | 정확 자료 삭제 또는 이미 없음 검증 | HOLD |
| 레슨 및 자료 | `EXTRACT_LESSON` | 근거 있는 레슨 후보 생성 | 사용 가능한 근거 있는 후보 도출; 보완 필요사항 명시 | SURVEY_HOLD_CONTENT |
| 인증 | `AUTHENTICATE_EXTERNAL` | 외부 인증 유효성과 주체 확인 | 실제 인증 주체/현재 접근 유효성 확인 | CANDIDATE |
| 인증 | `PRESERVE_AUTH` | 승인된 정확한 인증 자원 실제 보존 | 승인된 위치·보존 기한·정확 자원의 보존 및 참조 적용 확인 | CANDIDATE |
| 인증 | `TERMINATE_AUTHORITY` | 정확 권한 사용 차단 | 해당 권한이 사용 불가함 확인 | CANDIDATE |
| 인증 | `DISPOSE_AUTH` | 인증 자원 실제 파기 | 정확 자원의 실제 파기 또는 없음 확인 | CANDIDATE |
| 변환 및 외부 업무 | `CONVERT_PLATFORM_INPUT` | 요청한 플랫폼용 검토 가능한 유효 입력값 생성 | 필수 입력 및 규격·근거를 모두 확인한 검토 가능한 값 확보. 누락/검증 실패 후보는 FAILED/UNKNOWN; EXTRACT_LESSON과 다름. | SURVEY_HOLD_EXTERNAL |
| 변환 및 외부 업무 | `CREATE_EXTERNAL` | 외부 등록물 생성과 필요한 반영본 갱신 | 정확 목표의 실제 외부 효과 및 필요한 내부 반영 완료 확인 | SURVEY_HOLD_EXTERNAL |
| 변환 및 외부 업무 | `UPDATE_EXTERNAL` | 외부 등록물 수정과 필요한 반영본 갱신 | 정확 목표의 실제 외부 효과 및 필요한 내부 반영 완료 확인 | HOLD |
| 변환 및 외부 업무 | `DELETE_EXTERNAL` | 외부 등록물 삭제와 필요한 반영본 갱신 | 정확 목표의 실제 외부 효과 및 필요한 내부 반영 완료 확인 | HOLD |
| 변환 및 외부 업무 | `READ_EXTERNAL` | 실제 외부 정보 확인 | 실제 요청한 목록/대상 확인; LIST(빈 목록 가능)/FOUND/ABSENT를 명시. 요청된 조회 목표는 확인 자체. | SURVEY_HOLD_EXTERNAL |
| 변환 및 외부 업무 | `VERIFY_EXTERNAL` | 정확 이전 실행 효과 재확인 | 이전 효과 발생 또는 미발생을 증거로 확정 | SURVEY_HOLD_EXTERNAL |
| 변환 및 외부 업무 | `SYNC_APPLIED_LESSON` | 확인된 외부 효과의 반영본 갱신 복구 | 정확 이전 관측 사실을 현재 반영본에 원자 반영 | SURVEY_HOLD_EXTERNAL |
| 플랫폼 규격 | `MONITOR_PLATFORM_REFERENCE` | 현재 레퍼런스와 실제 플랫폼 규격 비교 | 동일 비교 범위의 기존 버전과 실제 관측 규격 비교 및 변경 유무 확인. 무변경도 검증된 비교 근거 필수. | SURVEY_HOLD_REFERENCE |
| 플랫폼 규격 | `UPDATE_PLATFORM_REFERENCE` | 검증된 플랫폼 규격을 새 버전으로 적용 | 정확히 검증된 레퍼런스와 테이블 버전 원자 반영 | SURVEY_HOLD_REFERENCE |

### END와 결과
```json
{"outcome":"SUCCESS","result":{"changed":true}}
```
SAVE_DRAFT 성공 예시. SUCCESS는 목표 확인, FAILED는 실패 확인, UNKNOWN은 목표 불확정. FAILED/UNKNOWN errors 필수; 확인된 독립 결과는 보존. 외부 변경 작업의 result.effect_state(CONFIRMED/NO_EFFECT/PARTIAL/POSSIBLE/NOT_ATTEMPTED) 및 local_apply(APPLIED/NOT_REQUIRED/FAILED/UNKNOWN) 분리. 예: 외부 성공·내부 반영 실패는 확인된 실제 외부 효과와 오류 유지, 원래 결과 재조회 및 SYNC_APPLIED_LESSON, 외부 재실행 금지. 오류 code/업무별 step/선택 field/UNCLASSIFIED certainty 등 정확 schema, 임의 UNKNOWN code나 획일 오류 구조 생성 금지. 작업 시작 여부 및 효과 여부와 outcome 구별. V17은 25+25 정의 및 기존 33 API binding 후보, 실제 API variant/정확 source pointer 미완료. AUTH 보존 결과의 LOCAL/SERVER 조건, URL-only SYNC, staged material 참조 세부 보완 포함. 중복 claim, owner/scope/approval, 버전/현재 head, 불명 효과는 trusted writer의 실제 검증 필요. DDL index/trigger 초안만으로 정확성 증명 불가. [operations-data-v17-review.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/operations-data-v17-review.md) · [operations-data-v17.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/operations-data-v17.json).

## 7. 변환 검증 현황 및 기준

| 플랫폼 | 입력 항목 | 관측 제약 일부 기계 검사 | 검사 미구성 |
|---|---:|---:|---:|
| kmong | 60 | 36 | 24 |
| soomgo | 20 | 3 | 17 |
| prompie | 38 | 13 | 25 |
| mule | 13 | 6 | 7 |
| hiphopplaya | 15 | 3 | 12 |
| hiphople | 9 | 4 | 5 |
| taling | 30 | 14 | 16 |
| 합계 | 185 | 79 | 106 |

185개 원천 대응, 644/644 정적/합성 기대 일치(정상·보류·예외 포함), 25개 직접 복사 값 대조. 26개 결정적 후보의 알려진 제약 일부 충족, 20개 결정적 후보 제약 공백, 46개 의미 검토, 38개 별도 입력, 24개 자료 지정, 24개 원본/의미 부족, 6개 행동/승인, 1개 합성 제한 위반(크몽 패키지 설명 60자). 106개는 제약 없음이 아니다. 이 전수 검토의 실제 변환 adapter 실행 0개. V08 초기 semantic helper 88/88 및 2205 가격 조합, 이후 자료 승인 11/11 별도 순수 계약 테스트; 마지막 코드 수정 이후 전체 회귀 결과 미기록. 185개 대응표는 V07이며 V08 코드와 동기화 미완. HOUR 문구 등 구형 규칙 보완, 실제 AI 추출/조건/정확 동일 행/정보 보존 및 입력 제약 검증 남음. 설계 검토 완료와 실행 승인 구분. [lesson-content-v08/EXHAUSTIVE-REVIEW-20261215.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/EXHAUSTIVE-REVIEW-20261215.md) · [lesson-content-v08/exhaustive-field-review.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/exhaustive-field-review.json).

## 8. 팀 검토 질문 및 완료 조건

| 대상 | 검토 질문 | 완료 조건 |
|---|---|---|
| 공통/물리 | 각 컬럼을 제거·통합하면 어떤 업무나 정보가 깨지는가? | 4/33 유지 또는 구체 반례와 근거. 실제 PG DDL L13 수리 및 CHECK/FK/trigger/index 시험 |
| 계정 | 검증된 sub, 설정과 권한/자원 참조만으로 생명주기 및 인증 보존을 표현하는가? | 신규/복원/삭제/만료/권한 격리/LOCAL HOLD 및 정책 검증 |
| 레슨 | 3본과 자료의 소유/사용/보호, 45개 leaf·가격/그룹/시간 표현 충분한가? | 7개 플랫폼 원천 대응, 구조/의미 제약, 손실·보완 예시. 회차별 시간/독립 가격 범위 판단 |
| 플랫폼 | 위치와 조건에 따른 입력·행동·전이·관측 결과를 정확하게 표현하는가? | 대상 상태·동일 ID·반복 행·선택/필수/조건·결과의 관측 범위 확인; 보류 분리. V04→후보 선택 및 검증 |
| operations | 실제 API·서비스 업무에 필요한 입력·결과·오류·참조가 충분하고 중복 없는가? | REQUEST/RESPONSE 실제 계약 binding, TASK/END 25+25 및 부분효과/불명/중복/시스템 작업 반례 확인 |
| 교차 연결 | 소유·버전·승인·관계 head·자료 참조의 무결성이 유지되는가? | 정확한 reader/writer 및 실제 PG 트랜잭션/동시성/권한/실패 복구 확인 |

팀원은 독립적으로 확인 가능한 범위를 검토하되 동일 파일 동시 편집을 피하고, 결론은 R01이 통합한다. 검토 결과는 **대상 파일·필드/업무 / 기대 동작 / 실제 근거 또는 반례 / 수정 필요 여부 및 최소 보완 제안 / 재현 방법** 형식. 단순 선호나 가정 대신 근거; 실행 미확인은 설계 오류와 별도. 검토 중 외부 운영 클래스 쓰기, 약관 동의, 공개/삭제, 자동 실행 확대를 요구하지 않음.

## 9. 최종 채택 전 반드시 해결할 사항

| ID | 현재 상태 | 조치 |
|---|---|---|
| L13/B01 | 물리 SQL 손상, 실제 PG 미검증 | 구문 수리, 단일 4테이블 생성, DB 제약·writer·트랜잭션 검증 |
| 통합 | design.json V02, V04 reference와 V05.10 후보, V07 mapping/V08 helper 분리 | 명시적 최종 통합 후보·schema namespace 충돌 해결·참조/버전 일관성 |
| B02 | 플랫폼 규격 및 locator/조건 공백 | 확인 범위와 HOLD 확정, 7개 플랫폼별 정확한 입력·효과 계약 |
| B03 | 레슨/IO 실제 API DTO·변환 모듈 불일치 | 실제 규격 바인딩, V08 전체 회귀/정보 보존, 실제 사용자 흐름 검증 |
| B04 | 외부 대상의 정확한 관계·현재 head | 공유 화면/하위 자원 식별, 실제 관측·반영 트랜잭션 |
| B05 | 실제 release 등록·monitor/apply | 이전 정의 복원, scope/normalizer/원자적 변경과 승인 보호 |
| B06 | trusted writer, 권한/자료/인증·API 업무 계약 | 실제 구현·독립 검증, 미확정 정책 및 H04/H06/LOCAL 범위 |

이번 문서는 팀 검토를 위한 통합 관점 정리다. **설계 파일 수정, DDL 수리, main 병합, 제품 구현, 운영 버전 배정은 수행하지 않았다.** 완료 기준은 통합 설계에 대한 팀의 근거 기반 합의 및 남은 차단 조건의 명확한 확인이다.

## 10. 근거 목록

- [design.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/design.json) — blob `2893d216db7dfd39e9ef296e89200854a70f593e`
- [schema.sql](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/schema.sql) — blob `d2e4ad6a01af958c46e9debce0df4eb246115c94`
- [json-values.schema.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/json-values.schema.json) — blob `1ebf4e3e9fa63416570de4483d1f447f849542d1`
- [accounts-settings-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/accounts-settings-review-20261212.md) — blob `b792b1b6c5eb622174a18841d862562e50a418c0`
- [accounts-settings-validation-20261212.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/accounts-settings-validation-20261212.json) — blob `fb1d526ed6535a2df50fcd0e9b7196bf06108421`
- [applied-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/applied-review-20261212.md) — blob `8a659bee29af1d805ade7f08c0b28c2861c24560`
- [applied-validation-20261212.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/applied-validation-20261212.json) — blob `19c68d3190e6318f95622042c781c95ca5d58a07`
- [materials-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/materials-review-20261212.md) — blob `807c4579de3b6131ab8cba1e8964aa636862f500`
- [materials-validation-20261212.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/materials-validation-20261212.json) — blob `fb950826e7976325c7d5a5480c0324301abe7f83`
- [platform-reference-review-20261212.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/platform-reference-review-20261212.md) — blob `c9bc27099dcfca063868b998248db163787405fd`
- [platform-reference-validation-20261212.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/platform-reference-validation-20261212.json) — blob `7aeed30edefd208e50e890516a963d1e3a81f319`
- [operations-data-v17.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/operations-data-v17.json) — blob `88abc4e1544187e7a6783db532c1004ae646d847`
- [operations-data-v17-review.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/operations-data-v17-review.md) — blob `1370845b363395bb24b748acfde205cc7f292a73`
- [operations-data-v17-validation.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/operations-data-v17-validation.json) — blob `5b882ffb4b4afe9634e9cdd993522c7088ff7635`
- [lesson-content-v07/conversion-rules.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v07/conversion-rules.json) — blob `7b04145f5e85e4d381a9679c70caa0ab52d0e45b`
- [lesson-content-v07/db-binding.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v07/db-binding.json) — blob `62b804faa7e5734ed26c3512bee2a233ec91a4c6`
- [lesson-content-v08/json-values.schema.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/json-values.schema.json) — blob `97fdc179e10e7d2e22e060ccd60ce0890a87e98f`
- [lesson-content-v08/semantic-review.mjs](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/semantic-review.mjs) — blob `cd129882b79195a6bde6a677e91032ea32dfa0bf`
- [lesson-content-v08/verify-semantic.mjs](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/verify-semantic.mjs) — blob `130669f3e4ba5fdaf43141fa68dae4e8b3be55af`
- [lesson-content-v08/semantic-validation.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/semantic-validation.json) — blob `0db485857d033efbdf57773170ca90666fd7b331`
- [lesson-content-v08/assignment-regression.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/assignment-regression.json) — blob `87e0ff791db00966d41d0b904db05a883b3bc574`
- [lesson-content-v08/EXHAUSTIVE-REVIEW-20261215.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/EXHAUSTIVE-REVIEW-20261215.md) — blob `a426921788a808cf926f6df4f3beb031b330d865`
- [lesson-content-v08/exhaustive-field-review.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/exhaustive-field-review.json) — blob `c49e50f78c99826d90639e58c95eb6d96bcecf69`
- [lesson-content-v08/verify-exhaustive.mjs](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/lesson-content-v08/verify-exhaustive.mjs) — blob `a96a8f3f73aefb6ac55dd37c691f70dcebc1d9e3`
- [reference-v05-six-platform-review/v05.10-source-first-outcomes/REVIEW.md](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v05.10-source-first-outcomes/REVIEW.md) — blob `173e030d8dfe27393a01b9bff4408d29574c2123`
- [reference-v05-six-platform-review/v05.10-source-first-outcomes/reference.v05.10.schema.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v05.10-source-first-outcomes/reference.v05.10.schema.json) — blob `2818b3eafb6c7a3f1f92151f1ba0bc42d8d345d3`
- [reference-v05-six-platform-review/v05.10-source-first-outcomes/validation-summary.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v05.10-source-first-outcomes/validation-summary.json) — blob `dfe6003116bd8c06eef61d0d3539ecae98a43db8`
- [reference-v05-six-platform-review/v05.10-source-first-outcomes/kmong.candidate.json](https://github.com/ik-e/chaja-you/blob/366d32ad9fb8d57a70527c45fcccf1fd81dadc9a/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v05.10-source-first-outcomes/kmong.candidate.json) — blob `cf89f04fe73b98a8a3f202ce7a81bb68ec5e774f`

R03 독립 검토 [보고서](https://github.com/ik-e/chaja-you/blob/9f894967ebe24941232881f50dce1f041c173070/docs/members/R03/workspace/R03_platform_reference_V06_independent_review_20261215.md): 6개 혼합 후보의 입력/반복행/행동·결과·근거 부족. 보고서의 기존 9개 관계 비교는 이전 통합 설계 기준이며 현재 4테이블 후보와 구별.
