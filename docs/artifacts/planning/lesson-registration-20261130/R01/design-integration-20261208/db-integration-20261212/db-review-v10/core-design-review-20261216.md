# DB V10 — 계정·레슨·플랫폼 통합 상세 검토

기준 0b7e3d4a3b56d92e12ef7c313f8c11998caa6c28. 검토 범위 3개 테이블 24컬럼. operations 8컬럼은 API 설계 후 상세 확정; 기존 DDL 잠정 보존. 4테이블 32컬럼 유지. 아래 예시는 합성값.

## 물리 테이블 상세

### accounts

| 필드 | 타입 | 필수/제약 | 예시 | 역할·근거 |
| --- | --- | --- | --- | --- |
| id | BIGINT | 필수; identity PK | 1 | 내부 계정 식별; Google sub와 분리, 안전 정수 범위 1~2^53-1 |
| version | INTEGER | 필수; 양수 | 1 | 테이블 정의 릴리스, 행 수정 횟수 아님 |
| google_sub | TEXT | 필수; UNIQUE, ASCII 1~255 | synthetic-sub-1 | Google 단일 인증의 검증된 주체 식별자; 이메일/토큰 저장 아님 |
| created_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:00:00+09:00 | 최초 생성 시각; 불변 |
| updated_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:10:00+09:00 | 실제 변경 시각; writer가 업데이트 |
| retired_at | TIMESTAMPTZ | 선택; NULL | NULL | 논리 종료 시각; 재가입 시 기존 계정 복원 후보 |

### lessons

| 필드 | 타입 | 필수/제약 | 예시 | 역할·근거 |
| --- | --- | --- | --- | --- |
| id | UUID | 필수; PK | 00000000-0000-4000-8000-000000000001 | 레슨의 생성 시점부터 안정적인 식별자 |
| version | INTEGER | 필수; 양수 | 1 | 레슨 정의 릴리스 |
| account_id | BIGINT | 필수; FK accounts.id | 1 | 소유자; 변경 불가 |
| draft | JSONB | 선택; SQL NULL | {"lesson":{"title":"보컬 레슨"}} | 편집 중인 본; NULL은 없음 |
| latest | JSONB | 선택; SQL NULL | {"lesson":{"title":"보컬 레슨"}} | 사용자가 확정한 등록 대상 내용; 편집본과 독립 |
| applied | JSONB | 선택; SQL NULL | {"content":{},"applied_refs":[{"platform_id":1,"url":"https://example.invalid/post/1","record_id":7}]} | 실제 반영 관계 및 모든 연결 대상에서 공통 확인된 내용 |
| materials | JSONB | 필수; 기본 [] | [{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson"]}] | 소유 파일의 불변 URL과 대상 연결; 공개 링크와 구분 |
| created_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:00:00+09:00 | 최초 생성 시각; 불변 |
| updated_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:10:00+09:00 | 실제 저장본/자료/상태 변경 시각 |
| retired_at | TIMESTAMPTZ | 선택; NULL | NULL | 논리 종료 시각; 마지막 저장본 보호, 외부 삭제와 다름 |

### platforms

| 필드 | 타입 | 필수/제약 | 예시 | 역할·근거 |
| --- | --- | --- | --- | --- |
| id | BIGINT | 필수; identity PK | 1 | 불변 플랫폼 PK; 표시명이나 URL로 관계 식별하지 않음 |
| version | INTEGER | 필수; 양수 | 1 | 테이블 공통 정의 릴리스 중 해당 행의 pin; 과거 정의 불변 보존 |
| name | TEXT | 필수; 공백만 입력 금지 | 크몽 | 표시명; 유일성 요구 없으므로 별도 UNIQUE 없음 |
| is_supported | BOOLEAN | 필수; 기본 false | false | 서비스 차원의 지원 여부; 개별 행동 승인 아님 |
| homepage_url | TEXT | 필수; 실제 HTTP(S) 최소 형식 | https://kmong.com/ | 대표 주소; 대상 위치/권한 증거 아님 |
| reference | JSONB | 선택; SQL NULL | [{"page_url":"https://kmong.com/","items":[]}] | 현재 플랫폼의 위치·요소·행동·입력·조회 규격 |
| created_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:00:00+09:00 | 최초 등록 시각; 불변 |
| updated_at | TIMESTAMPTZ | 필수; 기본 현재 시각 | 2026-12-16T07:10:00+09:00 | 정의 또는 메타의 실제 변경 시각 |

공통 version은 양의 정의 릴리스 번호(1~2147483647), 문서 버전/데이터 수정 횟수 아님. 실제 변경과 논리 종료 시 writer가 updated_at을 갱신한다. Google sub 검증은 인증 서버 응답 기준; settings, 영속 외부 인증정보 없음.

## 레슨 JSONB 상세 — V09 유지

Content는 부분 작성본을 표현하며 전체 플랫폼 등록 필수 조건과 다르다. SQL NULL과 JSON null을 구분한다. 활성 레슨은 세 본 중 하나 이상 존재해야 한다. 빈 객체도 작성 중/공통 확인값 없음 등 현재 계약상 허용하되 준비 완료로 간주하지 않는다.

### Content

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| profile | Profile | 선택 | 공통 강사 정보 | {} |
| lesson | Lesson | 선택 | 공통 레슨 정보 | {"title":"보컬 레슨"} |

### Profile

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| description | string; 비어 있지 않음 | 선택 | 강사 상세 소개 | 보컬 지도 경력 |
| summary | string; 비어 있지 않음 | 선택 | 한 줄 소개 | 맞춤 발성 지도 |
| credentials | array<Credential> | 선택 | 경력·학력·교육 이력 | [{"type":"EDUCATION","description":"음악 전공"}] |
| contacts | array<Contact>; 항목 중복 금지 | 선택 | 공개용 연락처 후보 | [{"type":"PHONE","value":"01000000000"}] |
| activity_name | string; 비어 있지 않음 | 선택 | 활동명 | 보컬쌤 |
| headline | string; 비어 있지 않음 | 선택 | 프로필 제목 | 보컬 전문 강사 |

### Credential

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| type | string; 비어 있지 않음 | 필수 | 이력 유형 | EDUCATION |
| description | string; 비어 있지 않음 | 필수 | 이력 설명 | 음악 전공 |
| start_month | string; YYYY-MM | 선택 | 시작 연월 | 2020-03 |
| end_month | string; YYYY-MM | 선택 | 종료 연월 | 2024-02 |
| ongoing | boolean | 선택 | 진행 중 여부 | false |

### Contact

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| type | string (PHONE / FAX) | 필수 | 연락 수단 | PHONE |
| value | string; 비어 있지 않음 | 필수 | 연락처 원문; 인증용 아님 | 01000000000 |
| public | boolean | 선택 | 공개 의사; 생략 미확인 | false |

### Lesson

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| title | string; 비어 있지 않음 | 선택 | 공통 제목 | 기초 보컬 |
| description | string; 비어 있지 않음 | 선택 | 전체 설명 | 발성 및 호흡 지도 |
| summary | string; 비어 있지 않음 | 선택 | 요약 | 기초 발성 |
| keywords | array<string; 비어 있지 않음>; 항목 중복 금지 | 선택 | 검색·분류 키워드 | ["보컬"] |
| packages | array<Package> | 선택 | 독립 판매 옵션 | [{"title":"4회 과정"}] |

### Package

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| title | string; 비어 있지 않음 | 선택 | 옵션 제목 | 4회 과정 |
| description | string; 비어 있지 않음 | 선택 | 옵션 내용 및 명시 특수 조건 | 1:1 발성 지도 |
| curriculum | Curriculum | 선택 | 학습 내용 | {"items":[{"title":"호흡"}]} |
| participants | Participants | 선택 | 모집 범위 | {"min":1,"max":1} |
| schedule | array<Schedule> | 선택 | 장소와 반복 가능 시간 조합 | [{"location":{"mode":"ONLINE"}}] |
| preparations | array<string; 비어 있지 않음>; 항목 중복 금지 | 선택 | 수강생 준비물 | ["노트"] |
| pricing | Pricing | 선택 | 가격·회당 시간·총 횟수·청구 조건 | {"amount":40000,"price_time_unit":"PER_HOUR"} |

### Curriculum

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| items | array<Item> | 선택 | 재사용할 수 있는 학습 항목 | [{"title":"호흡"}] |
| stages | array<CurriculumGroup> | 선택 | 학습 단계 | [{"title":"기초","item_indices":[0]}] |
| classes | array<CurriculumGroup> | 선택 | 실제 수업 회차 | [{"item_indices":[0]}] |

### Item

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| title | string; 비어 있지 않음 | 선택 | 학습 항목 제목 | 호흡 |
| description | string; 비어 있지 않음 | 선택 | 학습 항목 설명 | 복식호흡 연습 |

### CurriculumGroup

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| title | string; 비어 있지 않음 | 선택 | 단계/회차 제목 | 기초 |
| item_indices | array<integer; 0~9007199254740991> | 필수 | 같은 package의 items 0 기반 위치; 순서·반복 보존 | [0,1,0] |

### Participants

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| description | string; 비어 있지 않음 | 선택 | 대상·수준 등 모집 설명 | 초보자 |
| min | integer; 1~9007199254740991 | 선택 | 최소 인원 | 1 |
| max | integer; 1~9007199254740991 또는 null | 선택 | 최대 인원; null=명시 상한 없음, 생략=미확인 | 4 |

### Schedule

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| location | Location | 선택 | 장소 조건 | {"mode":"IN_PERSON","region":"서울"} |
| available_times | array<Slot>; 항목 중복 금지 | 선택 | 주간 가능 시간; 날짜별 예약 아님 | [{"day":"MON","start":"10:00","end":"12:00"}] |

### Location

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| mode | string (ONLINE / IN_PERSON) | 선택 | 수업 방식 | IN_PERSON |
| venue_type | string (INSTRUCTOR_SITE / PARTICIPANT_SITE / OTHER_SITE) | 선택 | 대면 장소 유형 | INSTRUCTOR_SITE |
| region | string; 비어 있지 않음 | 선택 | 지역 | 서울 |
| address | string; 비어 있지 않음 | 선택 | 실제 주소 | 예시로 1 |
| negotiable | boolean | 선택 | 협의 가능 여부 | true |
| address_visibility | string (HIDDEN / REGION_ONLY / FULL_ADDRESS) | 선택 | 주소 공개 범위 | REGION_ONLY |
| online_meeting_place | string; 비어 있지 않음 | 선택 | 공개 가능한 온라인 서비스/장소; 비밀 접속정보 제외 | Zoom |

### Slot

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| day | string (MON / TUE / WED / THU / FRI / SAT / SUN) | 필수 | 주간 요일 | MON |
| start | string; HH:mm | 필수 | 같은 요일 시작 시각 | 10:00 |
| end | string; HH:mm | 필수 | 종료 시각; 24:00 허용 | 12:00 |

### Pricing

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| minutes_per_class | integer; 1~9007199254740991 | 선택 | 회당 수업 분 | 90 |
| class_count | integer; 1~9007199254740991 또는 null | 선택 | 총 횟수; null=명시 미정, 생략=미확인 | 4 |
| amount | integer; 0~9007199254740991 | 선택 | 확정 정수 KRW | 40000 |
| tax_included | boolean | 선택 | 세금 포함 여부 | true |
| price_time_unit | string (TOTAL / PER_CLASS / PER_HOUR) | 선택 | 금액 시간 기준 | PER_HOUR |
| price_group_scope | string (PER_PERSON / PER_GROUP) | 선택 | 인당/그룹 청구 범위 | PER_PERSON |

### Applied

| 필드 | 타입·범위 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| content | Content | 필수 | 모든 현재 관계에서 공통 확인된 내용 | {} |
| applied_refs | array<object>; 최소 1; 항목 중복 금지 | 필수 | 실제 반영 위치와 기록 참조 | [{"platform_id":1,"url":"https://example.invalid/post/1","record_id":7}] |

의미 검증: amount와 price_time_unit은 함께 존재; participants.max 정수이면 min 이상; credential 시작/종료 순서 및 ongoing; Slot start<end; venue_type는 IN_PERSON, online_meeting_place는 ONLINE; 연락처/주소 공개 승인; item_indices 실제 같은 옵션 내 객체 해석 및 회차 수 일치. 중첩 관계와 값 의미는 writer/변환에서 검증하며 단순 JSON Schema 모양 검증만으로 완료되지 않는다.

### applied_refs[]

| 필드 | 타입·제약 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| platform_id | 양의 안전 정수 | 필수 | 내부 platforms PK | 1 |
| url | 실제 HTTP(S) 위치 | 필수 | 실제 관측된 등록 위치; 템플릿/비밀 금지 | https://example.invalid/post/1 |
| record_id | 양의 안전 정수 | 필수 | 정확한 반영 기록 참조; 상세 로그 계약 API 이후 | 7 |

최소 1개, 동일 객체 중복 금지. 같은 URL이 여러 실제 자원을 나타낼 수 있으므로 URL만으로 유일성 강제하지 않음. applied=NULL은 현재 반영 관계 없음; content={}는 공통 확인값 없음. 실제 PK/기록/소유 및 외부 대상 동일성 확인 후 커밋.

### materials[]

| 필드 | 타입·제약 | 필수 | 역할 | 예시 |
| --- | --- | --- | --- | --- |
| url | HTTPS string; URL 자체 중복 금지 | 필수 | 소유한 불변 파일 위치 | https://storage.example.invalid/a.png |
| targets | JSON Pointer string[]; 중복 금지; [] 허용 | 필수 | 정확 본의 객체 연결 | ["/draft/lesson/packages/0"] |

대상 prefix /draft, /latest, /applied/content 이후 /profile 또는 /lesson. 객체까지 해석하며, 배열 재정렬·삭제 및 첨부 연결 변경은 원자적이어야 함. 파일 권한/소유/실제 bytes 및 공개 승인은 별도. 실제 외부 공개 링크는 materials에 저장하지 않음.

## 플랫폼 reference 상세 — V06.2 유지

| 위치 | 필드 | 타입 | 필수 | 역할·예시 |
| --- | --- | --- | --- | --- |
| page | page_url | string | 필수 | 정확 URL 또는 관측 패턴; 동일 문자열 중복 금지 |
| page | access | string[] | 조건부 | 관측 접근 조건 예: LOGIN, SELLER; 생략은 미확인 |
| page | items | object[] | 필수 | 화면 내부 요소; []는 주소 목록 |
| item | locator | {fixed:string} 또는 {pattern:string} | 필수 | DOM 식별자/패턴 |
| item | requires | expectation[] | 조건부 | 요소 공통 조건 AND |
| item | actions | action[] | 조건부 | 가능 행동, 없으면 식별만 관측 |
| action | type | INPUT / READ / CLICK / HOVER / PRESS | 필수 | 행동 종류, 업무 절차 저장 아님 |
| INPUT | value_type | string/integer/number/boolean/file/object, 각 배열 또는 null | 필수 | 입력 타입; null=미확인 |
| INPUT | constraints | constraint[] 또는 null | 필수 | 입력 제한; null=미확인 |
| INPUT | value | string/number/boolean/null | 조건부 | 관측된 고정값, 예 false |
| READ | property | text/value/checked/visible/enabled/exists/count/attribute | 필수 | 독립 조회 속성 |
| READ | attribute | string | attribute 조회일 때 필수 | 실제 속성명, 예 data-code |
| PRESS | key | string | 필수 | 키, 예 Enter |
| action | requires | expectation[] | 조건부 | 행동 고유 조건 |
| action | to | string | 조건부 | 도착 URL |
| action | tab | new | 조건부 | 새 탭일 때만, to 필수 |
| action | changes | expectation[] | 조건부 | 같은 화면의 의미 있는 변화 등 |
| action | effect | {operation,target,scope?} | 조건부 | 예상 CREATE/UPDATE/DELETE, 실제 결과 아님 |
| expectation | target | {page_url?,locator,property,attribute?} | 필수 | 관측 위치 및 속성 |
| expectation | expected | string/number/boolean/null | 필수 | 관측 기대값 |
| constraint | kind | enum | 필수 | 제약 종류 |
| constraint | value | kind별 타입 | 필수 | 제약 범위 |
| constraint | when | expectation[] 또는 null | 조건부 | 적용 조건; 불명확하면 보류 |

### 입력 제약 종류

| kind | 값 형식 | 역할/예시 |
| --- | --- | --- |
| value_required | boolean | 필수 여부 |
| string_length | {min?,max?,exclude_html_tags?} | 10~30자 |
| number_limits | {min?,max?,unit?,step?,base?} | 5,000원 이상·1,000원 단위; base는 step 필요 |
| array_count | {min?,max?} | 배열 항목 수 |
| value_choices | {values:[{label?,value?},...]} 또는 {from:target} | 선택지 또는 조회 위치 |
| string_format | string | 관측 형식 |
| string_allowed | {scope,values[]} | 허용 문자/문장부호 |
| string_forbidden | {match,values[]} | 금지 prefix 또는 포함 문자열 |
| file_formats | string[] | 형식 |
| file_size | {each_max?,total_max?,unit} | 파일별/전체 한도 |
| file_dimensions | {width?,height?} | 각 min/max 픽셀 |

## 검증 책임

- DB: 물리 타입/키/일반 FK/기본 제약, 불변 ID, JSONB 최소 형식, 자료 객체 대상, 정확 page_url 중복 방지. 실제 applied URL 및 homepage URL 최소 형식, 공백만인 플랫폼명 보완. URL 패턴이 허용되는 reference에는 concrete URL 제한을 적용하지 않는다.
- 표준 JSON Schema: 전체 nested 구조, 필수 및 조건부 값. 행 version에 대응하는 정의 필요.
- API/writer: 인증/권한/owner, 저장본 상태, 값 의미/범위, 자료 소유·보존, 실제 반영/관측, 정확 버전 등록과 동시성. 현재 DB CHECK만으로 강제되지 않는 부분은 실제 업무 계약을 설계한 뒤 검증한다.

## 다음 설계 경계

4/32 유지, Lesson V09 및 Reference V06.2의 JSON 정의·199개 변환 규칙 변경 없음. reference 7개 부분 후보는 REVIEW_ONLY. 실제 지원 판정/외부 실행 승인 분리. 날짜별 실제 일정과 가변 회당 시간은 제품 범위 확인 후 판단. operations 8컬럼 상세 설계는 API 이후. 현재 V09의 선택적 세 저장본 정책 유지(전부 NOT NULL로 바꾸지 않음). 초기/변경/이전 정의 등록, 실제 결과 및 대상의 정확한 기록 참조는 API 설계에서 이어서 결정.

core-static-validation-20261216.json: 정적 근거. verify-core.sql: 격리 PostgreSQL 합성 제약 시험. verify-core-json.py: 표준 Draft 2020-12 검사. 실제 엔진 결과는 별도 증거를 확인해야 함. 운영 DB/실제 외부 플랫폼/제품 구현 변경 없음.
