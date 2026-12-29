# 데이터베이스 설계

현행 기준: [구현 기준 원장](../api/IMPLEMENTATION-BASELINE.json). OpenAPI 17.5 및 FILE-01 우선. 이 문서는 조회용이며 구현·실행 검증 완료를 의미하지 않는다.

원본: [수정 DDL](../api/db-v12-schema-corrected.sql) · [db-v12-candidate/json-values.schema.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json) · [OPERATIONS-SEQUENCE-CONTRACT-V03.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OPERATIONS-SEQUENCE-CONTRACT-V03.md)

## 논리 관계

```mermaid
erDiagram
 ACCOUNTS ||--o{ LESSONS : owns
 ACCOUNTS o|--o{ OPERATIONS : records
 PLATFORMS ||..o{ LESSONS : applied_reference
 OPERATIONS ||..o{ OPERATIONS : record_refs
```
실선은 물리 FK, 점선은 논리 참조. applied의 플랫폼 및 기록 ID는 JSON 내부 참조이며 신뢰된 writer 검증이 필요하다.

## 물리 구조 (4개 테이블, 33개 컬럼)

| 테이블 | 컬럼 | 타입 및 필수 조건 |
|---|---|---|
| accounts | id, version, settings, google_sub, created_at, updated_at, retired_at | bigint PK, integer, jsonb, unique text, timestamptz 3개; retired_at만 nullable |
| lessons | id, version, account_id, draft, latest, applied, materials, created_at, updated_at, retired_at | uuid PK, integer, bigint FK, jsonb 4개, timestamptz 3개; draft/latest/applied/retired_at nullable |
| platforms | id, version, name, is_supported, homepage_url, reference, created_at, updated_at | bigint PK, integer, text, boolean, text, jsonb, timestamptz 2개; reference만 nullable |
| operations | id, account_id, version, type, action, record_refs, data, created_at | bigint PK, bigint FK, integer, text 2개, bigint[], jsonb, timestamptz; account_id/action nullable (이벤트별 제약) |

- accounts.settings: background_access boolean 기본 false. 외부 비밀번호나 쿠키 저장 컬럼이 아니다.
- lessons: 활성 레슨은 draft/latest/applied 중 하나 이상 존재. applied는 비어 있지 않은 배열, platform_id+url 중복 금지. materials는 URL과 실제 존재하는 객체 JSON Pointer의 연결; 다른 저장본의 연결 보호.
- platforms: reference.version과 homepage_url 조합 고유. 기존 reference 세대 변경·삭제 금지, 복구도 새 세대. 테이블 version과 reference.version 구별.
- operations: append-only. REQUEST/RESPONSE, TASK/END 연결; RESPONSE/END는 대응 원본과 계정·버전 일치, 각 원본당 최대 한 개. END outcome SUCCESS/FAILED/UNKNOWN; 실패·불명은 errors 필요. 외부 실행 claim은 요청/goal_index 고유 및 scope_key와 platforms_version 검증. SQL 외 승인·소유권·registry 검증 필요.

## JSONB 필드 구조

아래는 스키마의 객체별 필드와 필수 항목이다. 타입·조건·정규식의 정확한 정의는 원본 스키마를 따른다. 필수 없음은 빈 객체 허용을 뜻하지 않는다.

| 정의 | 필드 | 필수 |
|---|---|---|
| Lesson_Credential | type, description, start_month, end_month, ongoing | type, description |
| Lesson_Contact | type, value, public | type, value |
| Lesson_Profile | description, summary, credentials, contacts, activity_name, headline | 없음 |
| Lesson_Item | title, description | 없음 |
| Lesson_Curriculum | items, stages, classes | 없음 |
| Lesson_Participants | description, min, max | 없음 |
| Lesson_Location | mode, venue_type, region, address, negotiable, address_visibility, online_meeting_place | 없음 |
| Lesson_Slot | day, start, end | day, start, end |
| Lesson_Schedule | location, available_times | 없음 |
| Lesson_Pricing | minutes_per_class, class_count, amount, tax_included, price_time_unit, price_group_scope, note | 없음 |
| Lesson_Package | title, description, curriculum, participants, schedule, preparations, pricing | 없음 |
| Lesson_Lesson | title, description, summary, keywords, packages, faq, notice | 없음 |
| Lesson_Content | profile, lesson | 없음 |
| Lesson_Applied | platform_id, url, record_id, content | platform_id, url, record_id, content |
| Lesson_Materials | url, targets | url, targets |
| Lesson_CurriculumGroup | title, item_indices | item_indices |
| PlatformReference | version, pages, session_policy | version, pages |
| Reference_target | page_url, locator, property, attribute | locator, property |
| Reference_expectation | target, expected, op | target, expected |
| Reference_item | locator, requires, actions | locator |
| Reference_page | page_url, access, items | page_url, items |
| Reference_change | target, expected, op | target, expected |
| SessionPolicy | idle_timeout_seconds, absolute_timeout_seconds, maintenance_interval_seconds, maintenance_action, auth_check, evidence, automation_permission | idle_timeout_seconds, absolute_timeout_seconds, maintenance_interval_seconds, maintenance_action, auth_check, evidence, automation_permission |
| AccountSettings | background_access | background_access |

가격 amount와 price_time_unit은 함께 존재해야 한다. available_times는 주간 반복 시간이며 예약 일자가 아니다. FILE-01 파일 권리·소유권·연결 검증은 저장 계약과 함께 적용한다. PostgreSQL 실제 실행 및 전체 스키마 검증은 별도 release gate다.
