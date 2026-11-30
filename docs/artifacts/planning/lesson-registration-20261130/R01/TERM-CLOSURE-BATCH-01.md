# 서비스 용어 정의 — 세부 정규화 1차: 레슨과 내용

검토 후보. 기존 큰 분류와 V01~18 유지. 한글 명칭과 신규 필드/값 ID는 검토안이다. 정책·DB·구현을 변경하지 않는다. 이 문서에서 정의한 용어만 표시하며 미정의 참조를 숨기지 않는다.

## 작업 기준

1. 존재 필요성과 다른 개념과의 경계 검토
2. 정규 유형 및 한글 표제·식별자·의미 정의
3. 유형별 구성/상태/관계/동작/조건·결과의 의미 정의; 해당없음은 근거
4. 하위 참조를 재귀 탐색하고 순환 관계는 연결 전체를 검증
5. 각 V01~V18에 PASS/N/A/PARTIAL/FAIL/HOLD와 증거를 기록
6. 독립 반례로 원자성·구성 및 조건의 의미 확인
7. 미확정 정책 값과 개념 정의를 구별; 외부 사실 미확인 HOLD
8. 정의와 검증이 닫힌 용어만 완료; 사람 문서는 같은 원장에서 생성

완료 판정: 적용 기준 전체 PASS 또는 근거 있는 N/A 및 의존 정의 폐쇄가 필요. 구조 테스트 PASS는 의미 PASS 아님.

## 핵심 용어

### 레슨

식별자: `OBJ.LESSON` · ENTITY

최초 확정 저장 후 한 계정에 귀속되어 독립적으로 관리되는 레슨의 동일성. 최신 내용값, 확정 버전, 편집 발생 및 외부 등록물과 다른 개념.

식별/귀속: 소유 계정과 레슨 식별값. 식별값은 재사용하지 않음.

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 레슨 식별값 | F.LESSON.id | 같은 레슨을 내용 변경 전후에도 식별 | V.ID.LESSON | 1 |
| 소유 계정 | F.LESSON.owner | 레슨의 내부 관리 권한 귀속 계정 | OBJ.ACCOUNT | 1 |
| 최신 확정 버전 참조 | F.LESSON.latest_revision | 정확히 동일 레슨의 최신 확정 버전을 가리킴 | OBJ.LESSON_REVISION | 1 |
| 레슨 관리 상태 | F.LESSON.management_state | 현재 내부 관리 여부 | ST.LESSON_MANAGEMENT | 1 |

상태: 레슨 관리 상태 (`ST.LESSON_MANAGEMENT`)

**관계**

| 용어 | 대상 식별자 | 의미 | 수량 |
| --- | --- | --- | --- |
| 레슨 소유 | OBJ.ACCOUNT | 레슨은 정확히 한 계정에 귀속 | 1 |
| 확정 버전 포함 | OBJ.LESSON_REVISION | 레슨별 확정 버전의 동일 레슨 귀속; 최신 참조는 한 개 | 1..n |
| 외부 관리 연결 | REL.LESSON_LINK | 내부 레슨과 정확 외부 관리 대상의 연결. 외부 쓰기와 구별 | 0..n |

**연결 동작 후보**

| 동작 | 효과 |
| --- | --- |
| OP.CREATE | 최초 확정 저장으로만 생성 |
| OP.READ | 권한 있는 주체가 정확 레슨·버전을 조회 |
| OP.CHANGE | 새 확정 버전으로 최신 참조를 변경하거나 내부 관리를 종료 |

**불변 조건**

- 최초 확정 이전에는 레슨 인스턴스 없음; NEW 편집은 레슨 아님
- 최신 참조는 동일 레슨에 귀속된 확정 버전
- 관리 종료는 외부 등록물 삭제 아님

**의미 검토 근거** (통과 선언 아님)

| 기준 | 검토 근거 |
| --- | --- |
| V01 | 독립 동일성 필요: 내용 수정 뒤 동일 레슨 유지 |
| V02 | 관리 ID와 내용·편집·외부 대상 분리 |
| V03 | owner+lesson_id |
| V04 | 최신 참조와 상태 포함; 참조 대상 전수 완료 전 PARTIAL |
| V05 | 버전 귀속·소유·외부 관계 연결 검토 |
| V06 | 최초 확정 생성·관리 종료 정의; G4 전이 검증 필요 |
| V16 | 레슨당 독립 ID 하나, 내용값 복제하지 않음 |

미정의 의존 참조: OBJ.ACCOUNT, REL.LESSON_LINK, OP.CREATE, OP.READ, OP.CHANGE

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 확정 버전

식별자: `OBJ.LESSON_REVISION` · RECORD

확정 저장 시점의 정확한 레슨 내용 및 그 참조 근거를 고정한 불변 기록. 편집본과 최신 레슨 관리 참조와 구별.

식별/귀속: 레슨 식별값+확정 버전 번호

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 귀속 레슨 | F.LESSON_REVISION.lesson | 버전이 속하는 정확 레슨 | OBJ.LESSON | 1 |
| 확정 버전 번호 | F.LESSON_REVISION.revision | 해당 레슨에서 확정 저장의 순서 | V.VERSION | 1 |
| 확정 내용값 | F.LESSON_REVISION.content | 확정 시점의 레슨 정보와 자료 관계 | VAL.LESSON_CONTENT | 1 |
| 확정 시각 | F.LESSON_REVISION.confirmed_at | 확정 저장이 이루어진 시각 | V.TIME | 1 |

상태: 내용 자체는 불변; 접근 가능성·현재 적용·보존은 별도 사실/정책

**관계**

| 용어 | 대상 식별자 | 의미 | 수량 |
| --- | --- | --- | --- |
| 귀속 | OBJ.LESSON | 정확히 한 레슨에 속함 | 1 |
| 자료 사용 | REL.MATERIAL_USE | 내용값의 정확 버전 내 자료 관계 및 권리 참조 | 0..n |

**연결 동작 후보**

| 동작 | 효과 |
| --- | --- |
| OP.CREATE | 확정 저장 시 새로운 버전 기록 |
| OP.READ | 권한 및 보존 조건을 충족할 때 정확 버전 조회 |

**불변 조건**

- 기존 버전의 내용 변경 금지
- 확정 내용과 최신 참조 갱신은 동일 원자 그룹
- D02의 보존 기본 및 권리 제한을 변경하지 않음

**의미 검토 근거** (통과 선언 아님)

| 기준 | 검토 근거 |
| --- | --- |
| V01 | 정확 과거 승인 근거와 내용 참조 필요 |
| V02 | 편집·최신 참조와 분리 |
| V03 | lesson+revision |
| V04 | 내용의 하위 필드·자료 권리 참조 연결 검토 필요 |
| V05 | 동일 레슨 귀속 |
| V06 | 불변 기록; 보존 정책 별도 |
| V16 | 버전 자체와 실행용 고정값의 중복 필요성 별도 검토 |

미정의 의존 참조: REL.MATERIAL_USE, OP.CREATE, OP.READ

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 편집 발생

식별자: `OBJ.LESSON_EDIT` · OCCURRENCE

사용자가 하나의 신규 레슨을 작성하거나 기존 레슨의 정확 확정 버전을 변경하기 위해 시작한 특정 편집. 입력값의 변경, 내부 임시저장, 확정 저장, 폐기에서 동일 발생을 참조한다.

식별/귀속: 소유 계정+편집 식별값+편집 종류

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 편집 식별값 | F.LESSON_EDIT.id | 특정 편집 발생 식별 | V.LESSON_EDIT_ID | 1 |
| 편집 소유 계정 | F.LESSON_EDIT.owner | 편집 발생의 관리 권한 귀속 | OBJ.ACCOUNT | 1 |
| 편집 종류 | F.LESSON_EDIT.kind | 신규 작성인지 기존 레슨 변경인지 구별 | E.LESSON_EDIT_KIND | 1 |
| 대상 레슨 | F.LESSON_EDIT.lesson | 기존 편집의 정확 대상 | OBJ.LESSON | 0..1 / EXISTING일 때 1, NEW일 때 0 |
| 기준 확정 버전 | F.LESSON_EDIT.base_revision | 기존 편집의 비교 기준 | OBJ.LESSON_REVISION | 0..1 / EXISTING일 때 1, NEW일 때 0 |
| 편집 내용값 | F.LESSON_EDIT.content | 현재 편집에서 작성 중인 값; 저장 초안과는 정확 세대로 구별 | VAL.LESSON_EDIT_CONTENT | 1 |
| 임시저장 버전 | F.LESSON_EDIT.draft_revision | 마지막으로 확정된 내부 임시저장 순서 | V.VERSION | 0..1 / 임시저장 미존재 시 없음 |
| 편집 생명주기 상태 | F.LESSON_EDIT.state | 편집 진행/확정 종료/폐기 | ST.EDIT_LIFECYCLE | 1 |

상태: 편집 생명주기 (`ST.EDIT_LIFECYCLE`)

**관계**

| 용어 | 대상 식별자 | 의미 | 수량 |
| --- | --- | --- | --- |
| 기준 확정 버전 참조 | OBJ.LESSON_REVISION | 기존 편집인 경우 동일 레슨의 정확 버전 참조 | 0..1 |

**연결 동작 후보**

| 동작 | 효과 |
| --- | --- |
| OP.CREATE | 신규/기존 편집 발생 시작 |
| OP.READ | 정확 편집 내용 또는 저장된 초안 조회 |
| OP.CHANGE | 편집 슬롯 변경, 임시저장, 확정 종료 또는 폐기 |

**불변 조건**

- NEW에는 기존 레슨·기준 버전 없음; EXISTING에는 둘 다 필요
- 임시저장은 OPEN 유지 및 확정 레슨 변경 없음
- 폐기와 화면 이탈 구별
- 확정 저장 시 버전 비교 및 원자 효과 필요

**의미 검토 근거** (통과 선언 아님)

| 기준 | 검토 근거 |
| --- | --- |
| V01 | 여러 편집 발생과 버전 충돌 구별 |
| V02 | 편집 동작과 발생·내용·초안 분리 |
| V03 | owner+id+kind |
| V04 | 필드와 조건부 수량 제안; UI 미저장 값과 저장 초안의 구체 계약 보완 |
| V05 | 기존 편집의 동일 레슨 기준 버전 조건 |
| V06 | OPEN/SAVED/DISCARDED; 전이 근거 확인 |
| V16 | 신규/기존을 별도 객체 대신 종류로 분리 |

미정의 의존 참조: OBJ.ACCOUNT, OP.CREATE, OP.READ, OP.CHANGE

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 편집 종류

식별자: `E.LESSON_EDIT_KIND` · ENUM

편집 대상의 최초 확정 레슨 존재 여부에 따른 구분. 편집 상태가 아니다.

식별/귀속: 열거값

**상태값/허용값**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 편집 | E.LESSON_EDIT_KIND.NEW | 기존 확정 레슨 없이 새 레슨 작성 |
| 기존 편집 | E.LESSON_EDIT_KIND.EXISTING | 기존 레슨의 정확한 확정 버전을 기준으로 작성 |

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 관리 상태

식별자: `ST.LESSON_MANAGEMENT` · STATE_AXIS

최초 확정 전 부재(상태값 아님). 레슨 관리 상태와 편집/외부 효과 상태 별개

식별/귀속: 정확 귀속 대상의 한 상태 축

**상태값/허용값**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 관리 중 | ST.LESSON_MANAGEMENT.MANAGED | 최초 확정 이후 내부 관리 대상임 |
| 관리 종료 | ST.LESSON_MANAGEMENT.RETIRED | 내부 레슨 관리가 종료됨; 외부 삭제가 아님 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건/의미 |
| --- | --- | --- |
| MANAGED | RETIRED | explicit internal retirement and rights/retention/effect review |

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 편집 생명주기

식별자: `ST.EDIT_LIFECYCLE` · STATE_AXIS

기존 SAVED는 확정 종료만 의미. 임시저장 보유 여부와 접근/화면 활성은 별도 파생 사실, 동일 축의 상태로 혼합하지 않음. 저장 후 계속 편집/이탈/재접속 모두 가능. 미저장 화면 변경과 마지막 저장된 초안 구분; 닫힘 자체는 폐기 아님. OBJ.INPUT_EDIT의 기존 수명은 별도 검토

식별/귀속: 정확 귀속 대상의 한 상태 축

**상태값/허용값**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 편집 중 | ST.EDIT_LIFECYCLE.OPEN | 확정 저장 또는 폐기 전의 편집 발생; 임시저장 및 이탈 후 복귀 가능 |
| 확정 저장 완료 | ST.EDIT_LIFECYCLE.SAVED | 편집의 확정 저장이 성공하여 해당 발생 종료 |
| 편집 폐기 | ST.EDIT_LIFECYCLE.DISCARDED | 편집 발생이 명시적으로 폐기됨; 확정본 변경 아님 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건/의미 |
| --- | --- | --- |
| OPEN | OPEN | owner, exact edit/revision, command commit; draft only |
| OPEN | OPEN | same owner, authorized persisted draft; no mutation |
| OPEN | SAVED | NEW edit, atomic first revision and command result |
| OPEN | SAVED | EXISTING edit, base revision CAS, atomic new revision and command result |
| OPEN | DISCARDED | explicit discard, unresolved save fenced/known, retention rights checked; may discard persisted draft |

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 확정 내용값

식별자: `VAL.LESSON_CONTENT` · COMPOSITE_VALUE

레슨 확정 버전의 내용. 부분 입력이 가능한 공통 정보; 플랫폼 필수 규칙과 별개.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 레슨 제목 | F.LESSON_CONTENT.title | 레슨 제목 | V.L_TITLE | 0..1 |
| 강사 활동명 | F.LESSON_CONTENT.instructor_display_name | 강사 활동명 | V.L_INSTRUCTOR_DISPLAY_NAME | 0..1 |
| 레슨 분야 | F.LESSON_CONTENT.subject | 레슨 분야 | VAL.SUBJECT | 0..1 |
| 레슨 상세 소개 | F.LESSON_CONTENT.description | 레슨 상세 소개 | V.L_DESCRIPTION | 0..1 |
| 레슨 요약 | F.LESSON_CONTENT.summary | 레슨 요약 | V.L_SUMMARY | 0..1 |
| 강사 소개 | F.LESSON_CONTENT.instructor_bio | 강사 소개 | V.L_INSTRUCTOR_BIO | 0..1 |
| 수업 진행 방식 | F.LESSON_CONTENT.delivery_mode | 수업 진행 방식 | E.DELIVERY_MODE | 0..1 |
| 모집 형태 | F.LESSON_CONTENT.group_mode | 모집 형태 | E.GROUP_MODE | 0..1 |
| 수강 인원 | F.LESSON_CONTENT.participant_count | 수강 인원 | VAL.CAPACITY | 0..1 |
| 대상 수강생 설명 | F.LESSON_CONTENT.audience_description | 대상 수강생 설명 | V.L_AUDIENCE_DESCRIPTION | 0..1 |
| 수업 가능 지역 | F.LESSON_CONTENT.region | 수업 가능 지역 | VAL.REGION | 0..1 |
| 수업 장소명 | F.LESSON_CONTENT.venue_name | 수업 장소명 | V.L_VENUE_NAME | 0..1 |
| 수업 장소 주소 | F.LESSON_CONTENT.venue_address | 수업 장소 주소 | V.L_VENUE_ADDRESS | 0..1 |
| 수업 장소 협의 가능 여부 | F.LESSON_CONTENT.venue_negotiable | 수업 장소 협의 가능 여부 | V.BOOL | 0..1 |
| 회당 수업 시간 | F.LESSON_CONTENT.session_duration | 회당 수업 시간 | V.MINUTES | 0..1 |
| 총 수업 횟수 | F.LESSON_CONTENT.session_count | 총 수업 횟수 | V.POS_COUNT | 0..1 |
| 레슨 제공 절차 설명 | F.LESSON_CONTENT.delivery_procedure | 레슨 제공 절차 설명 | V.L_DELIVERY_PROCEDURE | 0..1 |
| 수강생 준비사항 | F.LESSON_CONTENT.student_preparation | 수강생 준비사항 | V.L_STUDENT_PREPARATION | 0..1 |
| 수업 제공 가능 시간 | F.LESSON_CONTENT.availability | 수업 제공 가능 시간 | VAL.WEEKLY_SLOT | 0..n |
| 연락 가능 시간 | F.LESSON_CONTENT.contact_availability | 연락 가능 시간 | VAL.WEEKLY_SLOT | 0..n |
| 모집 연락용 전화번호 | F.LESSON_CONTENT.contact_phone | 모집 연락용 전화번호 | V.CONTACT_PHONE | 0..1 |
| 연락처 공개 여부 | F.LESSON_CONTENT.contact_public | 연락처 공개 여부 | V.BOOL | 0..1 |
| 공개 소개 웹사이트 링크 | F.LESSON_CONTENT.website_url | 공개 소개 웹사이트 링크 | V.URL | 0..1 |
| 검색 키워드 | F.LESSON_CONTENT.search_keyword | 검색 키워드 | V.L_SEARCH_KEYWORD | 0..n |
| 레슨 태그 | F.LESSON_CONTENT.tag | 레슨 태그 | V.L_TAG | 0..n |
| 수강 전 요청사항 | F.LESSON_CONTENT.before_lesson_request | 수강 전 요청사항 | V.L_BEFORE_LESSON_REQUEST | 0..1 |
| 강사 학력 소개 | F.LESSON_CONTENT.education_text | 강사 학력 소개 | V.L_EDUCATION_TEXT | 0..1 |
| 강사 경력 소개 | F.LESSON_CONTENT.career_text | 강사 경력 소개 | V.L_CAREER_TEXT | 0..1 |
| 레슨 기본 포함 항목 | F.LESSON_CONTENT.included_items | 레슨 기본 포함 항목 | V.L_INCLUDED_ITEMS | 0..n |
| 가격 참고 설명 | F.LESSON_CONTENT.price_note | 가격 참고 설명 | V.L_PRICE_NOTE | 0..1 |
| 강사 보유 기술 소개 | F.LESSON_CONTENT.skill_text | 강사 보유 기술 소개 | V.L_SKILL_TEXT | 0..1 |
| 강사 자격 소개 | F.LESSON_CONTENT.qualification_text | 강사 자격 소개 | V.L_QUALIFICATION_TEXT | 0..1 |
| 강사 교육 이수 소개 | F.LESSON_CONTENT.training_text | 강사 교육 이수 소개 | V.L_TRAINING_TEXT | 0..1 |
| 가격 조건 | F.LESSON_CONTENT.price | 가격 조건 | VAL.PRICE | 0..1 |
| 커리큘럼 회차 목록 | F.LESSON_CONTENT.curricula | 커리큘럼 회차 목록 | OBJ.CURRICULUM | 0..n |
| FAQ 항목 | F.LESSON_CONTENT.faq | FAQ 항목 | OBJ.FAQ | 0..n |
| 포트폴리오 항목 | F.LESSON_CONTENT.portfolios | 포트폴리오 항목 | OBJ.PORTFOLIO | 0..n |
| TEXT 자료 사용 관계 | F.LESSON_CONTENT.text_uses | TEXT 자료 사용 관계 | REL.MATERIAL_USE/TEXT | 0..n |
| IMAGE 자료 사용 관계 | F.LESSON_CONTENT.image_uses | IMAGE 자료 사용 관계 | REL.MATERIAL_USE/IMAGE | 0..n |
| VIDEO 자료 사용 관계 | F.LESSON_CONTENT.video_uses | VIDEO 자료 사용 관계 | REL.MATERIAL_USE/VIDEO | 0..n |
| AUDIO 자료 사용 관계 | F.LESSON_CONTENT.audio_uses | AUDIO 자료 사용 관계 | REL.MATERIAL_USE/AUDIO | 0..n |
| DOCUMENT 자료 사용 관계 | F.LESSON_CONTENT.document_uses | DOCUMENT 자료 사용 관계 | REL.MATERIAL_USE/DOCUMENT | 0..n |
| URL 자료 사용 관계 | F.LESSON_CONTENT.url_uses | URL 자료 사용 관계 | REL.MATERIAL_USE/URL | 0..n |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

**불변 조건**

- 목록 값 부재와 빈 목록 및 null 구별 필요
- 플랫폼별 필수 여부는 별도 규칙
- 자료 사용 관계는 정확 부모/버전/목적에 귀속

미정의 의존 참조: REL.MATERIAL_USE/TEXT, REL.MATERIAL_USE/IMAGE, REL.MATERIAL_USE/VIDEO, REL.MATERIAL_USE/AUDIO, REL.MATERIAL_USE/DOCUMENT, REL.MATERIAL_USE/URL

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 편집 내용값

식별자: `VAL.LESSON_EDIT_CONTENT` · COMPOSITE_VALUE

레슨 편집 발생에 귀속된 내용. 확정값과 격리되고 가격 일부 입력 허용.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 레슨 제목 | F.LESSON_EDIT_CONTENT.title | 레슨 제목 | V.L_TITLE | 0..1 |
| 강사 활동명 | F.LESSON_EDIT_CONTENT.instructor_display_name | 강사 활동명 | V.L_INSTRUCTOR_DISPLAY_NAME | 0..1 |
| 레슨 분야 | F.LESSON_EDIT_CONTENT.subject | 레슨 분야 | VAL.SUBJECT | 0..1 |
| 레슨 상세 소개 | F.LESSON_EDIT_CONTENT.description | 레슨 상세 소개 | V.L_DESCRIPTION | 0..1 |
| 레슨 요약 | F.LESSON_EDIT_CONTENT.summary | 레슨 요약 | V.L_SUMMARY | 0..1 |
| 강사 소개 | F.LESSON_EDIT_CONTENT.instructor_bio | 강사 소개 | V.L_INSTRUCTOR_BIO | 0..1 |
| 수업 진행 방식 | F.LESSON_EDIT_CONTENT.delivery_mode | 수업 진행 방식 | E.DELIVERY_MODE | 0..1 |
| 모집 형태 | F.LESSON_EDIT_CONTENT.group_mode | 모집 형태 | E.GROUP_MODE | 0..1 |
| 수강 인원 | F.LESSON_EDIT_CONTENT.participant_count | 수강 인원 | VAL.CAPACITY | 0..1 |
| 대상 수강생 설명 | F.LESSON_EDIT_CONTENT.audience_description | 대상 수강생 설명 | V.L_AUDIENCE_DESCRIPTION | 0..1 |
| 수업 가능 지역 | F.LESSON_EDIT_CONTENT.region | 수업 가능 지역 | VAL.REGION | 0..1 |
| 수업 장소명 | F.LESSON_EDIT_CONTENT.venue_name | 수업 장소명 | V.L_VENUE_NAME | 0..1 |
| 수업 장소 주소 | F.LESSON_EDIT_CONTENT.venue_address | 수업 장소 주소 | V.L_VENUE_ADDRESS | 0..1 |
| 수업 장소 협의 가능 여부 | F.LESSON_EDIT_CONTENT.venue_negotiable | 수업 장소 협의 가능 여부 | V.BOOL | 0..1 |
| 회당 수업 시간 | F.LESSON_EDIT_CONTENT.session_duration | 회당 수업 시간 | V.MINUTES | 0..1 |
| 총 수업 횟수 | F.LESSON_EDIT_CONTENT.session_count | 총 수업 횟수 | V.POS_COUNT | 0..1 |
| 레슨 제공 절차 설명 | F.LESSON_EDIT_CONTENT.delivery_procedure | 레슨 제공 절차 설명 | V.L_DELIVERY_PROCEDURE | 0..1 |
| 수강생 준비사항 | F.LESSON_EDIT_CONTENT.student_preparation | 수강생 준비사항 | V.L_STUDENT_PREPARATION | 0..1 |
| 수업 제공 가능 시간 | F.LESSON_EDIT_CONTENT.availability | 수업 제공 가능 시간 | VAL.WEEKLY_SLOT | 0..n |
| 연락 가능 시간 | F.LESSON_EDIT_CONTENT.contact_availability | 연락 가능 시간 | VAL.WEEKLY_SLOT | 0..n |
| 모집 연락용 전화번호 | F.LESSON_EDIT_CONTENT.contact_phone | 모집 연락용 전화번호 | V.CONTACT_PHONE | 0..1 |
| 연락처 공개 여부 | F.LESSON_EDIT_CONTENT.contact_public | 연락처 공개 여부 | V.BOOL | 0..1 |
| 공개 소개 웹사이트 링크 | F.LESSON_EDIT_CONTENT.website_url | 공개 소개 웹사이트 링크 | V.URL | 0..1 |
| 검색 키워드 | F.LESSON_EDIT_CONTENT.search_keyword | 검색 키워드 | V.L_SEARCH_KEYWORD | 0..n |
| 레슨 태그 | F.LESSON_EDIT_CONTENT.tag | 레슨 태그 | V.L_TAG | 0..n |
| 수강 전 요청사항 | F.LESSON_EDIT_CONTENT.before_lesson_request | 수강 전 요청사항 | V.L_BEFORE_LESSON_REQUEST | 0..1 |
| 강사 학력 소개 | F.LESSON_EDIT_CONTENT.education_text | 강사 학력 소개 | V.L_EDUCATION_TEXT | 0..1 |
| 강사 경력 소개 | F.LESSON_EDIT_CONTENT.career_text | 강사 경력 소개 | V.L_CAREER_TEXT | 0..1 |
| 레슨 기본 포함 항목 | F.LESSON_EDIT_CONTENT.included_items | 레슨 기본 포함 항목 | V.L_INCLUDED_ITEMS | 0..n |
| 가격 참고 설명 | F.LESSON_EDIT_CONTENT.price_note | 가격 참고 설명 | V.L_PRICE_NOTE | 0..1 |
| 강사 보유 기술 소개 | F.LESSON_EDIT_CONTENT.skill_text | 강사 보유 기술 소개 | V.L_SKILL_TEXT | 0..1 |
| 강사 자격 소개 | F.LESSON_EDIT_CONTENT.qualification_text | 강사 자격 소개 | V.L_QUALIFICATION_TEXT | 0..1 |
| 강사 교육 이수 소개 | F.LESSON_EDIT_CONTENT.training_text | 강사 교육 이수 소개 | V.L_TRAINING_TEXT | 0..1 |
| 가격 조건 | F.LESSON_EDIT_CONTENT.price | 가격 조건 | VAL.PRICE_EDIT | 0..1 |
| 커리큘럼 회차 목록 | F.LESSON_EDIT_CONTENT.curricula | 커리큘럼 회차 목록 | OBJ.CURRICULUM | 0..n |
| FAQ 항목 | F.LESSON_EDIT_CONTENT.faq | FAQ 항목 | OBJ.FAQ | 0..n |
| 포트폴리오 항목 | F.LESSON_EDIT_CONTENT.portfolios | 포트폴리오 항목 | OBJ.PORTFOLIO | 0..n |
| TEXT 자료 사용 관계 | F.LESSON_EDIT_CONTENT.text_uses | TEXT 자료 사용 관계 | REL.MATERIAL_USE/TEXT | 0..n |
| IMAGE 자료 사용 관계 | F.LESSON_EDIT_CONTENT.image_uses | IMAGE 자료 사용 관계 | REL.MATERIAL_USE/IMAGE | 0..n |
| VIDEO 자료 사용 관계 | F.LESSON_EDIT_CONTENT.video_uses | VIDEO 자료 사용 관계 | REL.MATERIAL_USE/VIDEO | 0..n |
| AUDIO 자료 사용 관계 | F.LESSON_EDIT_CONTENT.audio_uses | AUDIO 자료 사용 관계 | REL.MATERIAL_USE/AUDIO | 0..n |
| DOCUMENT 자료 사용 관계 | F.LESSON_EDIT_CONTENT.document_uses | DOCUMENT 자료 사용 관계 | REL.MATERIAL_USE/DOCUMENT | 0..n |
| URL 자료 사용 관계 | F.LESSON_EDIT_CONTENT.url_uses | URL 자료 사용 관계 | REL.MATERIAL_USE/URL | 0..n |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

**불변 조건**

- 목록 값 부재와 빈 목록 및 null 구별 필요
- 플랫폼별 필수 여부는 별도 규칙
- 자료 사용 관계는 정확 부모/버전/목적에 귀속

미정의 의존 참조: REL.MATERIAL_USE/TEXT, REL.MATERIAL_USE/IMAGE, REL.MATERIAL_USE/VIDEO, REL.MATERIAL_USE/AUDIO, REL.MATERIAL_USE/DOCUMENT, REL.MATERIAL_USE/URL

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 가격 조건값

식별자: `VAL.PRICE` · COMPOSITE_VALUE

금액·통화·과금 단위를 결합한 가격 조건. 금액만으로 가격 의미 확정 불가.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 금액 | F.PRICE.amount | 금액 | V.AMOUNT | 1 |
| 통화 | F.PRICE.currency | 통화 | V.CURRENCY | 1 |
| 적용 단위 | F.PRICE.basis | 적용 단위 | E.PRICE_BASIS | 1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

**불변 조건**

- 금액·통화·단위 모두 존재할 때만 완성 가격값
- 0은 유효한 숫자이며 부재 아님
- 단위별 변환은 필요한 피연산자 및 규칙 있을 때만 가능

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 가격 편집값

식별자: `VAL.PRICE_EDIT` · COMPOSITE_VALUE

가격 조건의 작성 중 값. 금액·통화·단위의 부분 입력 가능. 값 부재와 0 구별.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 금액 | F.PRICE_EDIT.amount | 금액 | V.AMOUNT | 0..1 |
| 통화 | F.PRICE_EDIT.currency | 통화 | V.CURRENCY | 0..1 |
| 적용 단위 | F.PRICE_EDIT.basis | 적용 단위 | E.PRICE_BASIS | 0..1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

**불변 조건**

- 부분 입력 허용
- 미입력은 값 부재, 0과 구별
- 완성 가격값과 구별; 불완전 가격을 확정 조건값으로 변환 금지

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 레슨 분야값

식별자: `VAL.SUBJECT` · COMPOSITE_VALUE

정확 분류 체계와 분야 코드의 조합.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 분류 체계 | F.SUBJECT.taxonomy | 분류 체계 | V.TAXONOMY_KEY | 1 |
| 분야 코드 | F.SUBJECT.code | 분야 코드 | V.CATEGORY_CODE | 1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 수강 인원 조건값

식별자: `VAL.CAPACITY` · COMPOSITE_VALUE

최소 인원·최대 인원·정원은 서로 다른 의미. 값이 같이 존재하면 상호 정합성 확인.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 최소 | F.CAPACITY.minimum | 최소 | V.POS_COUNT | 0..1 |
| 최대 | F.CAPACITY.maximum | 최대 | V.POS_COUNT | 0..1 |
| 정원 | F.CAPACITY.capacity | 정원 | V.POS_COUNT | 0..1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

**불변 조건**

- 존재하는 최소 인원은 최대 인원보다 클 수 없음
- 정원의 구체 규칙은 정책/플랫폼별로 판정

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 수업 지역값

식별자: `VAL.REGION` · COMPOSITE_VALUE

정확 지역 분류 체계와 지역 코드의 조합.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 지역 체계 | F.REGION.taxonomy | 지역 체계 | V.TAXONOMY_KEY | 1 |
| 지역 코드 | F.REGION.code | 지역 코드 | V.REGION_CODE | 1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 요일별 가능 시간값

식별자: `VAL.WEEKLY_SLOT` · COMPOSITE_VALUE

요일 및 그 요일의 시간 범위.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 요일 | F.WEEKLY_SLOT.day | 요일 | E.WEEKDAY | 1 |
| 시간 범위 | F.WEEKLY_SLOT.interval | 시간 범위 | VAL.INTERVAL | 1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 시간 범위값

식별자: `VAL.INTERVAL` · COMPOSITE_VALUE

정확 시작 및 종료 시간으로 표현하는 시간 구간.

식별/귀속: 정확 부모 슬롯과 구성값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 시작 | F.INTERVAL.start | 시작 | V.LOCAL_TIME | 1 |
| 종료 | F.INTERVAL.end | 종료 | V.LOCAL_TIME | 1 |
| 시간대 | F.INTERVAL.zone | 시간대 | V.TIME_ZONE | 1 |

상태: 정확 부모 슬롯의 내용으로 표현; 독립 가변 상태 없음

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 커리큘럼 회차

식별자: `OBJ.CURRICULUM` · COMPONENT

레슨 내용의 특정 회차. 순번은 위치이고 항목 식별자가 아니다.

식별/귀속: 정확 부모 내용 버전+항목 ID

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 부모 내 항목 식별값 | F.CURRICULUM.id | 정확 부모·버전 안의 항목 식별; 순번 및 내용과 구별 | V.ID.CURRICULUM | 1 |
| 회차 번호 | F.CURRICULUM.sequence | 회차 번호 | V.POS_COUNT | 1 |
| 회차 내용 | F.CURRICULUM.content | 회차 내용 | V.L_CURRICULUM_SESSION_TEXT | 0..1 |
| 단계 후보 | F.CURRICULUM.stage | 단계 후보 | V.CURRICULUM_STAGE | 0..1 |
| 회차 길이 | F.CURRICULUM.minutes | 회차 길이 | V.MINUTES | 0..1 |
| 회차별 가격 후보 | F.CURRICULUM.price | 회차별 가격 후보 | VAL.PRICE | 0..1 |
| 회차 이미지 자료 | F.CURRICULUM.images | 회차 이미지 자료 | REL.MATERIAL_USE/IMAGE | 0..n |
| 회차 문서 자료 | F.CURRICULUM.documents | 회차 문서 자료 | REL.MATERIAL_USE/DOCUMENT | 0..n |

상태: 부모 내용의 편집/확정 수명에 귀속; 독립 생명주기 불필요 후보

미정의 의존 참조: REL.MATERIAL_USE/IMAGE, REL.MATERIAL_USE/DOCUMENT

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 자주 묻는 질문 항목

식별자: `OBJ.FAQ` · COMPONENT

레슨 내용에 귀속된 질문 및 답변 한 쌍의 항목.

식별/귀속: 정확 부모 내용 버전+항목 ID

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 부모 내 항목 식별값 | F.FAQ.id | 정확 부모·버전 안의 항목 식별; 순번 및 내용과 구별 | V.ID.FAQ | 1 |
| 질문 | F.FAQ.question | 질문 | V.L_FAQ_QUESTION | 1 |
| 답변 | F.FAQ.answer | 답변 | V.L_FAQ_ANSWER | 0..1 |

상태: 부모 내용의 편집/확정 수명에 귀속; 독립 생명주기 불필요 후보

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

### 포트폴리오 항목

식별자: `OBJ.PORTFOLIO` · COMPONENT

레슨 내용에 귀속된 자료 사용 관계 및 설명의 항목.

식별/귀속: 정확 부모 내용 버전+항목 ID

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 부모 내 항목 식별값 | F.PORTFOLIO.id | 정확 부모·버전 안의 항목 식별; 순번 및 내용과 구별 | V.ID.PORTFOLIO | 1 |
| 영상 설명 | F.PORTFOLIO.description | 영상 설명 | V.L_PORTFOLIO_VIDEO_DESCRIPTION | 0..1 |
| 이미지 | F.PORTFOLIO.images | 이미지 | REL.MATERIAL_USE/IMAGE | 0..n |
| 영상 | F.PORTFOLIO.videos | 영상 | REL.MATERIAL_USE/VIDEO | 0..n |
| 링크 | F.PORTFOLIO.links | 링크 | REL.MATERIAL_USE/URL | 0..n |

상태: 부모 내용의 편집/확정 수명에 귀속; 독립 생명주기 불필요 후보

미정의 의존 참조: REL.MATERIAL_USE/IMAGE, REL.MATERIAL_USE/VIDEO, REL.MATERIAL_USE/URL

검토 판정: PARTIAL — 전체 의미 및 조합 검증 미완료.

## 값의 상세 정의

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 레슨 편집 식별값 | V.LESSON_EDIT_ID | 특정 레슨 편집 발생을 식별하는 불투명한 값. 원본 레슨 식별값과 구별. | opaque-id | 재할당 금지; 구체 발급 방식 미결정 |
| 레슨 식별값 | V.ID.LESSON | 저장 레슨 정보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 버전 번호 | V.VERSION | 같은 객체의 변경 순서 | positive-integer | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 시각 | V.TIME | 시점 및 시간대 포함 날짜·시각 | offset-datetime | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 강사가 저장 레슨 정보에 부여한 모집용 제목 | V.L_TITLE | 강사가 저장 레슨 정보에 부여한 모집용 제목 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TITLE |
| 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | V.L_INSTRUCTOR_DISPLAY_NAME | 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INSTRUCTOR_DISPLAY_NAME |
| 레슨 제공 내용의 설명 | V.L_DESCRIPTION | 레슨 제공 내용의 설명 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.DESCRIPTION |
| 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | V.L_SUMMARY | 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SUMMARY |
| 레슨 제공자인 강사의 소개 | V.L_INSTRUCTOR_BIO | 레슨 제공자인 강사의 소개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INSTRUCTOR_BIO |
| 레슨을 모집하려는 수강생의 설명 | V.L_AUDIENCE_DESCRIPTION | 레슨을 모집하려는 수강생의 설명 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.AUDIENCE_DESCRIPTION |
| 실제 수업 장소의 명칭 | V.L_VENUE_NAME | 실제 수업 장소의 명칭 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.VENUE_NAME |
| 실제 수업 장소의 주소 | V.L_VENUE_ADDRESS | 실제 수업 장소의 주소 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.VENUE_ADDRESS |
| 참·거짓 값 | V.BOOL | 참 또는 거짓 | boolean | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 시간(분) | V.MINUTES | 1 이상의 분 단위 시간 길이. | positive-integer | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 양의 개수 | V.POS_COUNT | 1 이상의 개수 | positive-integer | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | V.L_DELIVERY_PROCEDURE | 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.DELIVERY_PROCEDURE |
| 수강생이 수업 전 준비할 사항 | V.L_STUDENT_PREPARATION | 수강생이 수업 전 준비할 사항 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.STUDENT_PREPARATION |
| 모집 문의용 전화번호 | V.CONTACT_PHONE | 모집 문의용 전화번호 | phone-text | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 웹 자원 주소 | V.URL | 웹 자원 주소 | uri | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | V.L_SEARCH_KEYWORD | 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SEARCH_KEYWORD |
| 모집 정보에 부여할 태그 후보 목록 | V.L_TAG | 모집 정보에 부여할 태그 후보 목록 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TAG |
| 수업 시작 전에 수강생에게 요구할 사항 | V.L_BEFORE_LESSON_REQUEST | 수업 시작 전에 수강생에게 요구할 사항 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.BEFORE_LESSON_REQUEST |
| 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | V.L_EDUCATION_TEXT | 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.EDUCATION_TEXT |
| 공개 소개용 경력 내용. 학력/자격과 별개 | V.L_CAREER_TEXT | 공개 소개용 경력 내용. 학력/자격과 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.CAREER_TEXT |
| 기본 레슨 가격에 포함된 제공 항목 | V.L_INCLUDED_ITEMS | 기본 레슨 가격에 포함된 제공 항목 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INCLUDED_ITEMS |
| 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | V.L_PRICE_NOTE | 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.PRICE_NOTE |
| 강사가 공개할 기술 설명. 레슨 분야와 별개 | V.L_SKILL_TEXT | 강사가 공개할 기술 설명. 레슨 분야와 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SKILL_TEXT |
| 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | V.L_QUALIFICATION_TEXT | 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.QUALIFICATION_TEXT |
| 공개할 교육 이수 내용. 학력/경력과 별개 | V.L_TRAINING_TEXT | 공개할 교육 이수 내용. 학력/경력과 별개 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TRAINING_TEXT |
| 금액 | V.AMOUNT | 통화 단위 금액 | nonnegative-decimal | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 통화 코드 | V.CURRENCY | 통화 코드 | iso-4217 | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 분류 체계 ID | V.TAXONOMY_KEY | 분류 체계 ID | opaque-id | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 분류 체계 내부의 분류 코드 | V.CATEGORY_CODE | 분류 체계 내부의 분류 코드 | opaque-id | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 지역 체계 내 코드 | V.REGION_CODE | 지역 체계 내 코드 | opaque-id | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 하루 중 현지 시각 | V.LOCAL_TIME | 하루 중 현지 시각 | hh:mm:ss | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 시간대 식별값 | V.TIME_ZONE | 시간대 식별값 | iana-zone | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| 커리큘럼 회차의 고유 식별값 | V.ID.CURRICULUM | 커리큘럼 회차의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | V.L_CURRICULUM_SESSION_TEXT | 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.CURRICULUM_SESSION_TEXT |
| 커리큘럼 단계 이름 | V.CURRICULUM_STAGE | 커리큘럼 단계 이름 | unicode-text | 별도 구체 제약 미확정; 형식과 의미를 적용 |
| FAQ 항목의 고유 식별값 | V.ID.FAQ | FAQ 항목의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | V.L_FAQ_QUESTION | 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.FAQ_QUESTION |
| 정확 질문 항목에 대응하는 답변 문구 | V.L_FAQ_ANSWER | 정확 질문 항목에 대응하는 답변 문구 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.FAQ_ANSWER |
| 포트폴리오 항목의 고유 식별값 | V.ID.PORTFOLIO | 포트폴리오 항목의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 지정 포트폴리오 영상에 대한 설명 | V.L_PORTFOLIO_VIDEO_DESCRIPTION | 지정 포트폴리오 영상에 대한 설명 | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.PORTFOLIO_VIDEO_DESCRIPTION |

### 수업 진행 방식 (`E.DELIVERY_MODE`)

수업 진행 방식

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 대면 | E.DELIVERY_MODE.IN_PERSON | 대면 |
| 비대면 | E.DELIVERY_MODE.REMOTE | 비대면 |
| 둘 다 | E.DELIVERY_MODE.HYBRID | 둘 다 |

### 모집 형태 (`E.GROUP_MODE`)

모집 형태

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 개인 | E.GROUP_MODE.INDIVIDUAL | 개인 |
| 그룹 | E.GROUP_MODE.GROUP | 그룹 |

### 가격 적용 단위 (`E.PRICE_BASIS`)

가격 적용 단위

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 회당 | E.PRICE_BASIS.PER_SESSION | 회당 |
| 시간당 | E.PRICE_BASIS.PER_HOUR | 시간당 |
| 과정 전체 | E.PRICE_BASIS.PER_COURSE | 과정 전체 |

### 요일 (`E.WEEKDAY`)

요일

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 월요일 | E.WEEKDAY.MON | 월요일 |
| 화요일 | E.WEEKDAY.TUE | 화요일 |
| 수요일 | E.WEEKDAY.WED | 수요일 |
| 목요일 | E.WEEKDAY.THU | 목요일 |
| 금요일 | E.WEEKDAY.FRI | 금요일 |
| 토요일 | E.WEEKDAY.SAT | 토요일 |
| 일요일 | E.WEEKDAY.SUN | 일요일 |

## 실제 검증 결과

| 검증 | 판정 | 근거 |
| --- | --- | --- |
| 정의 ID 유일성 | PASS | 66개 정의 |
| 구성 필드 식별자 유일성 | PASS | 136개 필드 |
| 한글 표제와 의미 필수 | PASS | 모든 수록 정의와 구성 필드 |
| 참조 누락 은폐 금지 | PASS | 12개 외부 의존 참조 명시 |
| 내용 슬롯 전수 43/43 | PASS | 확정/편집 각각 43개 |
| 가격/편집 가격 구성 분리 | PASS | 완성값은 금액·통화·단위 모두 필수, 편집은 각각 부재 가능 |
| 가격 부재 반례 | PASS | 금액 없음은 가격 완성 아님 |
| 가격 0 반례 | PASS | 0과 부재 구별, 실제 가격 허용 정책은 별도 |
| 가격 단위 부재 반례 | PASS | 금액만으로 과금 단위 추정 금지 |
| 신규/기존 편집 조건부 참조 | PASS | 기준 레슨/버전이 신규 편집에는 없음 |
| 편집 상태와 임시저장 분리 | PASS | OPEN/SAVED/DISCARDED; 임시저장 순서는 별도 |
| 확정 기록 불변성 | PASS | 현재 적용/보존은 별도 |

구조 검사 및 예시 반례 검사이며 제품 실행 시험/의미 전수 PASS가 아니다.

## 남은 의존 정의

| 식별자 | 미완료 사유 |
| --- | --- |
| OBJ.ACCOUNT | 계정·인증 묶음에서 구성 및 상태 재정의 |
| OP.CHANGE | 기본 동작 및 조합 계약 묶음에서 입력·출력·조건 확정 |
| OP.CREATE | 기본 동작 및 조합 계약 묶음에서 입력·출력·조건 확정 |
| OP.READ | 기본 동작 및 조합 계약 묶음에서 입력·출력·조건 확정 |
| REL.LESSON_LINK | 외부 식별 및 연결 묶음에서 정확 양 끝점/공유 영향 정의 |
| REL.MATERIAL_USE | 자료/권리 묶음에서 목적·부모·버전·권리 및 공개 결정 연결 정의 |
| REL.MATERIAL_USE/AUDIO | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |
| REL.MATERIAL_USE/DOCUMENT | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |
| REL.MATERIAL_USE/IMAGE | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |
| REL.MATERIAL_USE/TEXT | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |
| REL.MATERIAL_USE/URL | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |
| REL.MATERIAL_USE/VIDEO | 자료 사용 관계의 매체별 하위 정의 및 권리 참조 재정의 필요 |


## 이후 작업 순서

1. 레슨·레슨 내용·구성 요소
2. 자료·권리·공개·자료 사용 관계 및 근거
3. 주체·계정·인증·권한·세션
4. 외부 플랫폼·식별 및 연결
5. 업무·목표·입력안·검증·승인
6. 명령·실행·결과·오류
7. 권리 요청·운영·조건부 기능
8. 14 기본 동작/허용 조합과 상태 전이; 전체 서비스 범위 반례

이번 작업 범위 외 용어에 대한 정의 완료를 주장하지 않는다.
