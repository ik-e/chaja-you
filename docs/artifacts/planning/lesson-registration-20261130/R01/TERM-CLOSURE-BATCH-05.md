# 세부 용어 정의 5차 — 업무·입력안·검증·승인

검토 후보. 새 식별자는 명세 후보이며 구현·정본 변경 아님. 전체 의미 검증 및 구체 허용 조합 미완료.

### 신규 레슨 편집

식별자: `OBJ.LESSON_EDIT/NEW` · VARIANT

확정 레슨이 없는 상태에서 새 레슨을 작성하는 편집 발생.

식별/귀속: OBJ.LESSON_EDIT의 정확 식별/귀속 규칙을 상속

상위 유형: 레슨 편집 발생 (`OBJ.LESSON_EDIT`); 구분: E.LESSON_EDIT_KIND.NEW

상태: 부모 편집 상태를 상속

- 기존 레슨/기준 확정 버전 참조 없음

판정: PARTIAL

### 기존 레슨 편집

식별자: `OBJ.LESSON_EDIT/EXISTING` · VARIANT

존재하는 레슨의 특정 확정 버전을 기준으로 변경하는 편집 발생.

식별/귀속: OBJ.LESSON_EDIT의 정확 식별/귀속 규칙을 상속

상위 유형: 레슨 편집 발생 (`OBJ.LESSON_EDIT`); 구분: E.LESSON_EDIT_KIND.EXISTING

상태: 부모 편집 상태를 상속

- 대상 레슨과 기준 버전 둘 다 필수 및 동일 레슨 귀속

판정: PARTIAL

### 버전 있는 규칙

식별자: `RULE.RULE` · RULE

정확 적용 대상·조건과 판단 기준이 정의된 규칙 버전. 현재 검증 결과나 정책 시행 여부와 구별.

식별/귀속: rule_key+version

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 규칙 식별값 | F.RULE.key | 규칙 계열의 정확 식별 | 정확 규칙 식별값 (V.RULE_KEY) | 1 |
| 규칙 버전 | F.RULE.version | 검증에 사용한 정확 규칙 버전 | 버전 번호 (V.VERSION) | 1 |
| 규칙 종류 | F.RULE.kind | 입력/효과/권한 등의 의미 분류 | 규칙 종류 (E.RULE_KIND) | 1 |
| 규칙 적용 범위 | F.RULE.scope | 정확 대상/목적/범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 적용 판단식 | F.RULE.applicability | 규칙 적용 여부의 판정 기준; 미확정 시 불명 | 규칙 판단식 (V.RULE_EXPR) | 0..1 |
| 판정 판단식 | F.RULE.predicate | 충족 여부 판단 기준; 미확정 시 불명 | 규칙 판단식 (V.RULE_EXPR) | 0..1 |
| 규칙 설명 | F.RULE.text | 사람이 검토하는 규칙 내용 | 약관 또는 규칙 본문 (V.POLICY_TEXT) | 1 |
| 규칙 근거 | F.RULE.evidence | 출처와 버전 확인 근거 | 근거 기록 (OBJ.EVIDENCE) | 1..n |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 규칙 근거 없음/적용 기준 미확정은 PASS 금지
- 규칙 변경은 새 버전; 이전 판정의 근거 고정
- 구체 정책 값 및 공식 플랫폼 규칙 채택은 별도

판정: PARTIAL

### 업무 지원 범위값

식별자: `VAL.SUPPORT_RULE` · COMPOSITE_VALUE

특정 플랫폼·대상 유형·업무 종류의 지원 여부와 그 판단 규칙을 표현한 값. 실행 허용 또는 구현 완료와 별개.

식별/귀속: platform+native_type+work_kind+정확 규칙 버전

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 플랫폼 | F.SUPPORT_RULE.platform | 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 업무 종류 | F.SUPPORT_RULE.kind | 업무 종류 | 외부 업무 종류 (E.WORK_KIND) | 1 |
| 대상 유형 | F.SUPPORT_RULE.native_type | 대상 유형 | 플랫폼 고유 후보 유형 ID (V.NATIVE_TYPE_KEY) | 1 |
| 지원 상태 | F.SUPPORT_RULE.state | 지원 상태 | 지원 판정 (E.SUPPORT) | 1 |
| 적용 규칙 | F.SUPPORT_RULE.rules | 적용 규칙 | 버전 있는 규칙 (RULE.RULE) | 1..n |
| 판정 근거 | F.SUPPORT_RULE.evidence | 판정 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- MOCK_ONLY/PROPOSED를 실제 실행 허용으로 해석 금지

판정: PARTIAL

### 외부 필드 규격값

식별자: `VAL.NATIVE_FIELD_SPEC` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

플랫폼의 정확 대상 유형에 귀속된 외부 입력/조회 필드 식별 후보와 규칙. 화면 표시명과 공식 식별은 구별.

식별/귀속: platform+native_type+native_field_key+정확 규칙 버전

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 플랫폼 | F.NATIVE_FIELD_SPEC.platform | 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 대상 유형 | F.NATIVE_FIELD_SPEC.native_type | 대상 유형 | 플랫폼 고유 후보 유형 ID (V.NATIVE_TYPE_KEY) | 1 |
| 공식 필드 식별 후보 | F.NATIVE_FIELD_SPEC.key | 공식 필드 식별 후보 | 플랫폼 내 공식 필드 식별값 후보 (V.NATIVE_FIELD_KEY) | 1 |
| 표시명 | F.NATIVE_FIELD_SPEC.label | 표시명 | 외부 필드 표시명 후보; 동일성 근거 아님 (V.NATIVE_FIELD_LABEL) | 1 |
| 필수/형식/단위 규칙 | F.NATIVE_FIELD_SPEC.rules | 필수/형식/단위 규칙 | 버전 있는 규칙 (RULE.RULE) | 0..n |
| 공식 근거 | F.NATIVE_FIELD_SPEC.evidence | 공식 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 채택 상태 | F.NATIVE_FIELD_SPEC.state | 채택 상태 | 지원 판정 (E.SUPPORT) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 표시명만으로 동일성/규칙 확정 금지

판정: PARTIAL

### 외부 플랫폼 분류값

식별자: `VAL.PLATFORM_CATEGORY` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

정확 플랫폼·분류 체계의 외부 카테고리 코드. 공통 레슨 분야와 별개.

식별/귀속: 정확 플랫폼과 분류 규칙 버전·코드

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 플랫폼 | F.PLATFORM_CATEGORY.platform | 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 분류 체계 | F.PLATFORM_CATEGORY.taxonomy | 분류 체계 | 분류 체계 ID (V.TAXONOMY_KEY) | 1 |
| 외부 코드 | F.PLATFORM_CATEGORY.code | 외부 코드 | 분류 체계 내부의 분류 코드 (V.CATEGORY_CODE) | 1 |
| 규칙 | F.PLATFORM_CATEGORY.rule | 규칙 | 버전 있는 규칙 (RULE.RULE) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 가격 패키지

식별자: `OBJ.PACKAGE` · COMPONENT

정확 플랫폼 입력안 버전의 제공 조건 묶음. 레슨 가격 전체와 구별하고 패키지의 위치와 동일성을 구별.

식별/귀속: 정확 입력안/목표/버전+패키지 ID

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 패키지 식별값 | F.PACKAGE.id | 정확 부모 내 패키지 식별 | 가격 패키지 조건 후보의 고유 식별값 (V.ID.PACKAGE) | 1 |
| 패키지 이름 | F.PACKAGE.title | 패키지 이름 | 가격 패키지 이름 (V.PACKAGE_TITLE) | 1 |
| 가격 조건 | F.PACKAGE.price | 가격 조건 | 가격 조건값 (VAL.PRICE) | 0..1 |
| 패키지 설명 | F.PACKAGE.description | 패키지 설명 | 패키지별 제공 조건 설명 (V.PACKAGE_DESCRIPTION) | 0..1 |
| 작업 기간 | F.PACKAGE.work_days | 작업 기간 | 기간 일수 (V.DAYS) | 0..1 |
| 수정 가능 횟수 | F.PACKAGE.revision_count | 수정 가능 횟수 | 0 이상의 개수 (V.ZERO_COUNT) | 0..1 |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

- 플랫폼 규격/가격 단위와 범위 검증 별도
- 임의로 외부 패키지 존재 확정 금지

판정: PARTIAL

### 추가 유료 옵션

식별자: `OBJ.EXTRA_OPTION` · COMPONENT

정확 플랫폼 상품 또는 패키지의 추가 제공 조건 후보. 본 가격 패키지와 독립적인 추가 조건.

식별/귀속: 정확 부모 입력안/버전/패키지+option_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 옵션 식별값 | F.EXTRA_OPTION.id | 정확 부모 안 옵션 식별 | 추가 유료 옵션 조건 후보의 고유 식별값 (V.ID.EXTRA_OPTION) | 1 |
| 옵션 이름 | F.EXTRA_OPTION.title | 옵션 이름 | 추가 옵션 제목 (V.OPTION_TITLE) | 1 |
| 설명 | F.EXTRA_OPTION.description | 설명 | 추가 옵션 설명 (V.OPTION_DESCRIPTION) | 0..1 |
| 가격 | F.EXTRA_OPTION.price | 가격 | 가격 조건값 (VAL.PRICE) | 0..1 |
| 추가 작업일 | F.EXTRA_OPTION.extra_days | 추가 작업일 | 기간 일수 (V.DAYS) | 0..1 |
| 추가 수정 횟수 | F.EXTRA_OPTION.revision_count | 추가 수정 횟수 | 0 이상의 개수 (V.ZERO_COUNT) | 0..1 |
| 추가 레슨 시간 | F.EXTRA_OPTION.extra_minutes | 추가 레슨 시간 | 시간(분) (V.MINUTES) | 0..1 |
| 추가 레슨 횟수 | F.EXTRA_OPTION.extra_sessions | 추가 레슨 횟수 | 양의 개수 (V.POS_COUNT) | 0..1 |
| 추가 준비물 수량 | F.EXTRA_OPTION.extra_items | 추가 준비물 수량 | 양의 개수 (V.POS_COUNT) | 0..1 |
| 추가 강의실 이용 시간 | F.EXTRA_OPTION.room_minutes | 추가 강의실 이용 시간 | 시간(분) (V.MINUTES) | 0..1 |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

- 추가 시간·횟수·가격 의미를 서로 혼합하지 않음

판정: PARTIAL

### 정보 항목 주소

식별자: `VAL.FIELD_SELECTOR` · COMPOSITE_VALUE

값의 존재와 무관하게 정확 소속 문맥과 의미 필드 및 필요한 반복 부모를 지정하는 주소. 실제 후보값 ID가 아니다.

식별/귀속: host+정확 version+LF+필요한 부모/slot

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 소속 대상 | F.FIELD_SELECTOR.host | 입력안/편집 등 정확 부모 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 소속 버전 | F.FIELD_SELECTOR.version | 해당 부모의 정확 내용 버전 | 버전 번호 (V.VERSION) | 1 |
| 의미 필드 식별값 | F.FIELD_SELECTOR.field | 정의된 정확 의미 필드 | 의미 필드 식별값 (V.LF_ID) | 1 |
| 반복 항목 부모 | F.FIELD_SELECTOR.repeat_parent | 필드의 정확 반복 부모 또는 생성 슬롯 | 반복 항목 부모 참조값 (V.FIELD_PARENT_REF) | 0..1 / 반복 부모가 필요한 경우 필수 |
| 외부 필드 규격값 | F.FIELD_SELECTOR.native_field | 플랫폼 목표에 해당되는 외부 필드 규격 | 외부 필드 규격값 (VAL.NATIVE_FIELD_SPEC) | 0..1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 값 없음과 주소 없음 구별
- 부모 요구 필드는 반복 부모 정확히 확인
- 빈 목록/부재/불명/null 구별

판정: PARTIAL

### 정보값 존재 판정 구분

식별자: `E.FIELD_VALUE_PRESENCE` · ENUM

정확 정보 항목에서 값이 있는지, 비어 있는지, 알 수 없는지를 구별한다.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 값 존재 | E.FIELD_VALUE_PRESENCE.PRESENT | 값이 읽히고 타입이 지정됨; 0/false는 존재 |
| 값 부재 | E.FIELD_VALUE_PRESENCE.ABSENT | 정확 슬롯에 값이 없음 |
| 빈 목록 | E.FIELD_VALUE_PRESENCE.EMPTY_COLLECTION | 목록형 값이 존재하나 항목이 없음 |
| 명시적 널 | E.FIELD_VALUE_PRESENCE.NULL | 명시적으로 null이 제공됨; 허용 여부는 규칙 |
| 존재 여부 불명 | E.FIELD_VALUE_PRESENCE.UNKNOWN | 읽을 수 없거나 근거 부족 |

판정: PARTIAL

### 의미 필드 정보값

식별자: `VAL.FIELD_VALUE` · PARAMETERIZED_VALUE

정확 의미 필드의 선언된 타입과 수량을 따르는 값. 값 자체와 존재 판정, 출처 및 후보의 동일성을 구별.

식별/귀속: field ID + 정확 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 의미 필드 식별값 | F.FIELD_VALUE.field | 정확 의미 필드 | 의미 필드 식별값 (V.LF_ID) | 1 |
| 정보값 존재 판정 | F.FIELD_VALUE.presence | 존재·부재·빈 목록·널·불명 구분 | 정보값 존재 판정 구분 (E.FIELD_VALUE_PRESENCE) | 1 |
| 의미 필드 실제 값 | F.FIELD_VALUE.value | 필드 선언 타입 및 수량을 따르는 단일 값 또는 목록 | 필드별 제한 정보값 (VAL.LF_TYPED_VALUE) | 0..1 / PRESENT/EMPTY_COLLECTION/허용 NULL일 때; ABSENT/UNKNOWN에서는 구체 값 없음 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

허용 의미 필드: LF.TITLE, LF.INSTRUCTOR_DISPLAY_NAME, LF.SUBJECT, LF.DESCRIPTION, LF.SUMMARY, LF.INSTRUCTOR_BIO, LF.DELIVERY_MODE, LF.GROUP_MODE, LF.PARTICIPANT_COUNT, LF.AUDIENCE_DESCRIPTION, LF.REGION, LF.VENUE_NAME, LF.VENUE_ADDRESS, LF.VENUE_NEGOTIABLE, LF.PRICE_AMOUNT, LF.PRICE_BASIS, LF.PRICE_CURRENCY, LF.SESSION_DURATION, LF.SESSION_COUNT, LF.CURRICULUM_SESSION_TEXT, LF.DELIVERY_PROCEDURE, LF.STUDENT_PREPARATION, LF.AVAILABILITY, LF.CONTACT_AVAILABILITY, LF.CONTACT_PHONE, LF.CONTACT_PUBLIC, LF.WEBSITE_URL, LF.SEARCH_KEYWORD, LF.TAG, LF.FAQ_QUESTION, LF.FAQ_ANSWER, LF.BEFORE_LESSON_REQUEST, LF.EDUCATION_TEXT, LF.CAREER_TEXT, LF.PORTFOLIO_VIDEO_DESCRIPTION, LF.INCLUDED_ITEMS, LF.PRICE_NOTE, LF.SKILL_TEXT, LF.QUALIFICATION_TEXT, LF.TRAINING_TEXT, LF.PACKAGE_WORK_DAYS, LF.PACKAGE_REVISION_COUNT, LF.PACKAGE_PRICE, LF.PACKAGE_DESCRIPTION, LF.EXTRA_OPTION, LF.CLASS_SUMMARY, LF.CLASS_APPROVAL_MESSAGE, LF.CLASS_NOTICE, LF.LESSON_PURPOSE, LF.AGE_BAND, LF.GENDER_CONDITION, LF.EMPLOYEE_COUNT, LF.FAX, LF.PRICE_PUBLIC, LF.FIELD_BIO, LF.SERVICE_CONDITION, LF.TUTOR_CHANNEL, LF.PROFILE_EVENT, LF.ACTIVITY_AREA, LF.AGE_PUBLIC, LF.CAREER_CATEGORY, LF.CURRICULUM_STAGE, LF.CURRICULUM_DURATION, LF.CURRICULUM_PRICE, LF.OPEN_CHAT, LF.POST_PREFIX, LF.POST_TRACKBACK, LF.POST_NOTIFICATION, LF.POST_PUBLIC, LF.CATEGORY

- 0과 false는 부재가 아님
- 목록과 단일 값의 수량을 정확히 검증
- 부재/불명일 때 가짜 placeholder를 생성하지 않음

판정: PARTIAL

### 필드별 제한 정보값

식별자: `VAL.LF_TYPED_VALUE` · PARAMETERIZED_VALUE

의미 필드 식별값에 따라 실제 값의 타입과 수량이 결정되는 제한된 값 집합. 모든 값의 무제한 합집합이 아니다.

식별/귀속: 정확 LF에 종속

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 필드와 값 타입의 조합은 70개 명시적 바인딩으로 제한

판정: PARTIAL

### 승인·실행 기준 스냅샷

식별자: `OBJ.SNAPSHOT` · RECORD

정확 원본 버전에서 특정 준비/승인 범위에 필요한 값과 근거를 고정하는 참조 기록 후보. 원본 전체 복제나 독립 테이블을 강제하지 않는다.

식별/귀속: snapshot_id+lesson revision+scope+digest

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 스냅샷 식별값 | F.SNAPSHOT.id | 정확 고정 참조 | 준비·승인용 레슨 정보 스냅샷의 고유 식별값 (V.ID.SNAPSHOT) | 1 |
| 원본 확정 버전 | F.SNAPSHOT.source | 정확 레슨 확정 버전 | 레슨 확정 버전 (OBJ.LESSON_REVISION) | 1 |
| 고정 범위 | F.SNAPSHOT.scope | 필요 목표/필드 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 고정 정보값 | F.SNAPSHOT.content | 범위 내 정확 값; 구현상 원본 참조 재사용 가능 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 0..n |
| 고정 내용 해시 | F.SNAPSHOT.digest | 정확 승인값 비교 근거 | 지정 알고리즘으로 계산한 내용 해시 (V.DIGEST) | 1 |
| 근거 | F.SNAPSHOT.evidence | 값 및 자료/권리 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 고정 시각 | F.SNAPSHOT.at | 고정 기준 시각 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- D02 보존 기본 유지
- 별도 저장/독립 ID 필요성 최종 반례 검증 HOLD
- 변경 원본으로 승인값 자동 대체 금지

판정: PARTIAL

### 업무 선택 생명주기

식별자: `ST.SELECTION_LIFECYCLE` · STATE_AXIS

수락 범위 고정은 불변 수락 관계이며 선택 상태의 별도 FROZEN 값으로 혼합하지 않음. R2 기준.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 선택 중 | ST.SELECTION_LIFECYCLE.OPEN | 수락 전 선택 및 변경 가능 |
| 선택 해제 | ST.SELECTION_LIFECYCLE.REMOVED | 정확 수락 전 선택이 제거됨 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| OPEN | REMOVED | 수락 전 선택 해제; 수락된 업무 범위 변경 금지 |

- 수락 범위 고정은 불변 수락 관계이며 선택 상태의 별도 FROZEN 값으로 혼합하지 않음. R2 기준.

판정: PARTIAL

### 업무 선택 발생

식별자: `CTX.SELECTION` · OCCURRENCE

특정 레슨에서 사용자에게 선택 가능한 업무 대상과 목적을 구성하는 발생. 수락된 업무 범위와 구별.

식별/귀속: owner+selection_id+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 선택 식별값 | F.SELECTION.id | 정확 선택 | 업무 범위 선택 문맥의 고유 식별값 (V.ID.SELECTION) | 1 |
| 소유 계정 | F.SELECTION.owner | 선택 권한 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 대상 레슨 | F.SELECTION.lesson | 정확 레슨 | 레슨 (OBJ.LESSON) | 1 |
| 선택 플랫폼 | F.SELECTION.platform | 대상 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 업무 종류 | F.SELECTION.kind | 의도한 효과/조회 | 외부 업무 종류 (E.WORK_KIND) | 1 |
| 선택 외부 계정 | F.SELECTION.account | 확인된 경우 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 선택 외부 대상 | F.SELECTION.target | 기존 대상일 때 정확 참조 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 |
| 선택 세대 | F.SELECTION.generation | 선택 변경 구분 | 처리 세대 (V.GENERATION) | 1 |
| 선택 생명주기 | F.SELECTION.phase | 선택 발생 상태 | 업무 선택 생명주기 (ST.SELECTION_LIFECYCLE) | 1 |

상태: 업무 선택 생명주기 (ST.SELECTION_LIFECYCLE)

- 미확정 외부 대상을 존재하는 대상으로 가정 금지
- 수락된 목표 및 입력 범위는 수락 기록에 고정

판정: PARTIAL

### 플랫폼별 업무

식별자: `OBJ.JOB` · ENTITY

사용자가 특정 레슨에 대해 한 플랫폼에서 준비·수행·확인하려는 독립 관리 단위. 실제 실행 발생과 개별 목표 및 결과값과 구별.

식별/귀속: owner+job_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 업무 식별값 | F.JOB.id | 업무의 독립 동일성 | 대상별 업무의 고유 식별값 (V.ID.JOB) | 1 |
| 업무 소유 계정 | F.JOB.owner | 업무 귀속 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 대상 레슨 | F.JOB.lesson | 정확 내부 관리 레슨 | 레슨 (OBJ.LESSON) | 1 |
| 대상 플랫폼 | F.JOB.platform | 하나의 대상 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 기준 선택 발생 | F.JOB.selection | 업무 생성의 선택 근거 | 업무 선택 발생 (CTX.SELECTION) | 1 |
| 원본 기준 스냅샷 | F.JOB.snapshot | 정확 준비 원본 고정 참조 | 승인·실행 기준 스냅샷 (OBJ.SNAPSHOT) | 0..1 |
| 업무 목표 | F.JOB.goals | 부모 업무에 귀속된 개별 목표 후보 | 업무 목표 (OBJ.GOAL) | 0..n |
| 업무 생성 시각 | F.JOB.at | 업무 관리 시작 시각 | 시각 (V.TIME) | 1 |

상태: 준비·수락·실행·결과와 처분에서 현재 업무 표시를 파생; 하나의 혼합 JOB_STATE 축으로 정의하지 않음

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 목표 귀속 | OBJ.GOAL | 정확 목표는 업무에 귀속 | 0..n |
| 준비 발생 | CTX.JOB_PREPARATION | 준비 세대와 상태 | 0..n |
| 실행 수락 | OBJ.ACCEPTED_EXECUTION | 정확 승인/입력 범위의 수락 기록 | 0..n |

- 수락 전 준비 상태와 실행 상태 구별
- 목표별 성공 보존, 영향 범위만 보류
- 준비 변경이 수락된 업무 범위를 변경하지 않음

판정: PARTIAL

### 목표 대상 종류

식별자: `E.GOAL_TARGET_KIND` · ENUM

목표가 신규 생성 슬롯인지 기존 외부 대상인지 구별.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 생성 슬롯 | E.GOAL_TARGET_KIND.NEW_SLOT | 아직 존재하지 않는 생성 대상의 정확 슬롯 |
| 기존 대상 | E.GOAL_TARGET_KIND.EXISTING | 정확 공식 식별/관계가 확인된 기존 대상 |

판정: PARTIAL

### 외부 효과 범위값

식별자: `VAL.EFFECT_SCOPE` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

정확 목표의 외부 효과 충돌·예약·독립 확인을 구분할 수 있는 범위. 효과 자체나 쓰기 시도의 상태가 아니다.

식별/귀속: platform+account+target/new slot+effect

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 플랫폼 | F.EFFECT_SCOPE.platform | 정확 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 외부 계정 | F.EFFECT_SCOPE.account | 정확 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 1 |
| 목표 대상 종류 | F.EFFECT_SCOPE.target_kind | 기존/신규 구별 | 목표 대상 종류 (E.GOAL_TARGET_KIND) | 1 |
| 기존 외부 대상 | F.EFFECT_SCOPE.target | 기존 대상 참조 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 / EXISTING에만 1 |
| 신규 생성 슬롯 | F.EFFECT_SCOPE.new_slot | 신규 효과 대상 | 외부 신규 생성 슬롯 주소 (V.NEW_TARGET_SLOT) | 0..1 / NEW_SLOT에만 1 |
| 업무 효과 종류 | F.EFFECT_SCOPE.effect | 구별되는 목표 효과 | 외부 업무 종류 (E.WORK_KIND) | 1 |
| 정확 영향 범위 | F.EFFECT_SCOPE.scope | 정확 필드/관계/공유 영향 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 기존과 신규 슬롯을 동시에 채우지 않음
- 공유 프로필 영향 및 중복 효과 범위 판정 근거 필요

판정: PARTIAL

### 외부 효과 범위

식별자: `VAL.EFFECT_SCOPE/EFFECT_SCOPE` · VARIANT · BLOCKED_EXTERNAL

정확 외부 효과를 구별하는 범위값.

식별/귀속: VAL.EFFECT_SCOPE의 정확 식별/귀속 규칙을 상속

상위 유형: 외부 효과 범위값 (`VAL.EFFECT_SCOPE`); 구분: 하위 유형

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 외부 삭제 범위값

식별자: `VAL.EXTERNAL_DELETE_SCOPE` · COMPOSITE_VALUE · P1_BLOCKED_EXTERNAL

기존 외부 관리 대상의 정확 삭제 효과 범위. 비공개·모집 중단·내부 연결 제거와 다른 효과.

식별/귀속: 정확 기존 목표 및 효과 범위

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 삭제 대상 | F.EXTERNAL_DELETE_SCOPE.target | 정확 기존 외부 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 1 |
| 삭제 영향 범위 | F.EXTERNAL_DELETE_SCOPE.scope | 공유 영향 및 대상/계정/부모가 확정된 삭제 효과 범위 | 외부 효과 범위값 (VAL.EFFECT_SCOPE) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 실제 삭제 허용 및 독립 효과 근거 미확인
- 신규 슬롯에 대한 삭제 금지

판정: PARTIAL

### 업무 목표

식별자: `OBJ.GOAL` · COMPONENT

특정 업무가 수행·확인하려는 하나의 구별되는 외부 효과 또는 조회 목적. 업무 전체와 시도/판정의 동일성 아님.

식별/귀속: job_id+goal_id+정확 대상/슬롯/효과 범위

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 목표 식별값 | F.GOAL.id | 정확 업무 내 목표 | 정확 외부 업무 목표 후보의 고유 식별값 (V.ID.GOAL) | 1 |
| 귀속 업무 | F.GOAL.job | 정확 플랫폼별 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 업무 종류 | F.GOAL.kind | 목표 효과 또는 조회 종류 | 외부 업무 종류 (E.WORK_KIND) | 1 |
| 외부 대상 유형 | F.GOAL.native_type | 정확 대상 유형 후보 | 플랫폼 고유 후보 유형 ID (V.NATIVE_TYPE_KEY) | 1 |
| 목표 대상 종류 | F.GOAL.target_kind | 신규/기존 구별 | 목표 대상 종류 (E.GOAL_TARGET_KIND) | 1 |
| 기존 외부 대상 | F.GOAL.target | 기존 대상 정확 참조 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 / EXISTING에만 1 |
| 신규 생성 슬롯 | F.GOAL.new_slot | 신규 생성 목표 슬롯 | 외부 신규 생성 슬롯 주소 (V.NEW_TARGET_SLOT) | 0..1 / NEW_SLOT에만 1 |
| 외부 효과 범위 | F.GOAL.effect_scope | 계정·대상 확정된 효과 범위; 쓰기 전 필수 | 외부 효과 범위값 (VAL.EFFECT_SCOPE) | 0..1 |
| 외부 필드 규격 | F.GOAL.fields | 적용되는 필드와 규칙 | 외부 필드 규격값 (VAL.NATIVE_FIELD_SPEC) | 0..n |
| 업무 지원 범위값 | F.GOAL.support | 정확 목표 지원 규칙 | 업무 지원 범위값 (VAL.SUPPORT_RULE) | 1 |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

- 정확 업무 목표와 외부 실행/관측/효과 판정 분리
- 외부 삭제 목표는 D04 P1 후보이며 공식 허용 전 차단

판정: PARTIAL

### 업무 준비 단계

식별자: `ST.PREP_PHASE` · STATE_AXIS

입력 수정은 새 준비 세대; 완료와 준비 가능 판정 별개.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 준비 전 | ST.PREP_PHASE.UNPREPARED | 정확 준비 발생 처리 전 |
| 준비 중 | ST.PREP_PHASE.PREPARING | 변환·검증·보완 처리 중 |
| 준비 평가 완료 | ST.PREP_PHASE.ASSESSED | 정확 준비 세대의 검증 결과 기록 완료; READY 아님 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| UNPREPARED | PREPARING | 정확 준비 세대 시작 |
| PREPARING | ASSESSED | 검증 결과 기록 완료; 실패/불명 포함 |

- 입력 수정은 새 준비 세대; 완료와 준비 가능 판정 별개.

판정: PARTIAL

### 목표 준비 처분 구분

식별자: `E.PREP_DISPOSITION` · ENUM

정확 목표와 준비 세대에 대한 진행/보완/보류/제외 구분 후보.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 정보 보완 필요 | E.PREP_DISPOSITION.NEEDS_INPUT | 정보 보완 필요 |
| 인증 필요 | E.PREP_DISPOSITION.NEEDS_AUTH | 인증 필요 |
| 승인 필요 | E.PREP_DISPOSITION.NEEDS_APPROVAL | 승인 필요 |
| 수락 조건 검토 가능 | E.PREP_DISPOSITION.READY | 수락 조건 검토 가능 |
| 보류 | E.PREP_DISPOSITION.HELD | 보류 |
| 제외 | E.PREP_DISPOSITION.EXCLUDED | 제외 |
| 판정 불명 | E.PREP_DISPOSITION.UNKNOWN | 판정 불명 |

판정: PARTIAL

### 목표 준비 처분값

식별자: `VAL.PREP_DISPOSITION` · COMPOSITE_VALUE

해당 목표와 준비 세대의 준비 처분. 준비 실행 단계나 실제 수락과 구별.

식별/귀속: goal+generation+정확 입력/규칙 버전

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 목표 | F.PREP_DISPOSITION.goal | 처분 대상 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 준비 세대 | F.PREP_DISPOSITION.generation | 정확 준비 세대 | 처리 세대 (V.GENERATION) | 1 |
| 준비 처분 구분 | F.PREP_DISPOSITION.code | 해당 목표에 적용되는 결과 | 목표 준비 처분 구분 (E.PREP_DISPOSITION) | 1 |
| 검증 결과값 | F.PREP_DISPOSITION.checks | 판정의 정확 검증 근거 | 검증 결과값 (VAL.CHECK_RESULT_DATA) | 0..n |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 가격/조건 충돌은 실제 영향 목표만 보류
- READY가 승인 또는 외부 실행 허용을 함의하지 않음

판정: PARTIAL

### 업무 준비 발생

식별자: `CTX.JOB_PREPARATION` · OCCURRENCE

정확 업무 목표·원본·규칙 버전을 기준으로 입력안 준비와 검증을 수행한 발생.

식별/귀속: owner+preparation_id+generation+goal

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 업무 소유 계정 | F.JOB_PREPARATION.owner | 정확 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 준비 발생 식별값 | F.JOB_PREPARATION.id | 정확 준비 발생 | 요청 키 (V.REQUEST_KEY) | 1 |
| 준비 세대 | F.JOB_PREPARATION.generation | 새 준비/재평가 구분 | 처리 세대 (V.GENERATION) | 1 |
| 대상 목표 | F.JOB_PREPARATION.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 기준 스냅샷 | F.JOB_PREPARATION.snapshot | 정확 원본 기준 | 승인·실행 기준 스냅샷 (OBJ.SNAPSHOT) | 1 |
| 입력안 버전 | F.JOB_PREPARATION.input_plan | 준비된 정확 입력안 | 플랫폼 입력안 버전 (OBJ.INPUT_PLAN) | 0..1 |
| 적용 규칙 | F.JOB_PREPARATION.rules | 정확 적용 버전 | 버전 있는 규칙 (RULE.RULE) | 0..n |
| 업무 준비 단계 | F.JOB_PREPARATION.phase | 준비 수명 | 업무 준비 단계 (ST.PREP_PHASE) | 1 |
| 준비 처분값 | F.JOB_PREPARATION.disposition | 정확 준비 처분 후보 | 목표 준비 처분값 (VAL.PREP_DISPOSITION) | 0..1 |

상태: 업무 준비 단계 (ST.PREP_PHASE)

- 정확 세대·규칙·원본 변경 시 이전 결과를 현재에 적용 금지

판정: PARTIAL

### 플랫폼 입력안 버전

식별자: `OBJ.INPUT_PLAN` · RECORD

정확 목표·원본 스냅샷·규칙 버전으로 준비된 플랫폼별 입력 후보와 그 근거를 고정한 버전 기록 후보. 수정 중 값 및 실제 외부 입력과 구별.

식별/귀속: job+goal+input_plan_id+version

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 입력안 식별값 | F.INPUT_PLAN.id | 동일 입력안 계열 | 플랫폼별 입력안 버전 기준의 고유 식별값 (V.ID.INPUT_PLAN) | 1 |
| 입력안 버전 | F.INPUT_PLAN.version | 정확 고정 버전 | 버전 번호 (V.VERSION) | 1 |
| 귀속 업무 | F.INPUT_PLAN.job | 정확 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 귀속 목표 | F.INPUT_PLAN.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 기준 스냅샷 | F.INPUT_PLAN.snapshot | 고정 원본 | 승인·실행 기준 스냅샷 (OBJ.SNAPSHOT) | 1 |
| 적용 규칙 | F.INPUT_PLAN.rules | 정확 규칙 버전 | 버전 있는 규칙 (RULE.RULE) | 0..n |
| 플랫폼 입력 후보 | F.INPUT_PLAN.inputs | 정확 필드·부모별 후보 | 플랫폼 입력 후보 (OBJ.INPUT) | 0..n |
| 가격 패키지 | F.INPUT_PLAN.packages | 정확 플랫폼 패키지 후보 | 가격 패키지 (OBJ.PACKAGE) | 0..n |
| 추가 유료 옵션 | F.INPUT_PLAN.options | 정확 부모의 옵션 후보 | 추가 유료 옵션 (OBJ.EXTRA_OPTION) | 0..n |
| 고정 시각 | F.INPUT_PLAN.at | 버전 생성 시각 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 정확 승인 버전은 불변
- 승인되기 전 모든 중간본을 보존하는 정책은 미결정
- 입력안과 원본은 별도; 자동 외부 반영 아님

판정: PARTIAL

### 입력안 편집 생명주기

식별자: `ST.INPUT_EDIT_LIFECYCLE` · STATE_AXIS

R2 SAVED 미연결 유지. 원본 레슨 확정 저장과 별도.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 입력안 편집 중 | ST.INPUT_EDIT_LIFECYCLE.OPEN | 입력안 편집 중 |
| 입력안 저장 완료 | ST.INPUT_EDIT_LIFECYCLE.SAVED | 정확 입력안 버전 고정에 성공한 경우의 후보 상태 |
| 입력안 편집 폐기 | ST.INPUT_EDIT_LIFECYCLE.DISCARDED | 입력안 편집 폐기 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| OPEN | SAVED | HOLD: 입력안 저장의 원자 효과/계약 미연결 |
| OPEN | DISCARDED | 정확 편집 폐기 및 미확정 저장 효과 차단 확인 |

- R2 SAVED 미연결 유지. 원본 레슨 확정 저장과 별도.

판정: PARTIAL

### 입력안 편집 발생

식별자: `OBJ.INPUT_EDIT` · OCCURRENCE

플랫폼별 입력안의 정확 기준 버전에서 보완값을 변경하는 편집 발생. 원본 레슨 편집 및 승인 버전과 구별.

식별/귀속: owner+edit_id+exact plan/base version

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 입력안 편집 식별값 | F.INPUT_EDIT.id | 정확 편집 발생 | 플랫폼 입력안 편집의 고유 식별값 (V.ID.INPUT_EDIT) | 1 |
| 편집 소유 계정 | F.INPUT_EDIT.owner | 권한 귀속 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 기준 입력안 버전 | F.INPUT_EDIT.base | 정확 기준 버전 | 플랫폼 입력안 버전 (OBJ.INPUT_PLAN) | 1 |
| 편집 중 필드값 | F.INPUT_EDIT.changes | 정확 슬롯별 보완 후보 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 0..n |
| 편집 세대 | F.INPUT_EDIT.generation | 현재 편집 내용 세대 | 처리 세대 (V.GENERATION) | 1 |
| 입력안 편집 생명주기 | F.INPUT_EDIT.phase | 편집 상태 | 입력안 편집 생명주기 (ST.INPUT_EDIT_LIFECYCLE) | 1 |
| 편집 시각 | F.INPUT_EDIT.at | 시작 시각 | 시각 (V.TIME) | 1 |

상태: 입력안 편집 생명주기 (ST.INPUT_EDIT_LIFECYCLE)

- SAVED 효과 계약 미확정; 구현 전 HOLD
- 원본 적용 선택 시 레슨 편집 저장의 별도 경로 필요

판정: PARTIAL

### 플랫폼 입력 후보

식별자: `OBJ.INPUT` · COMPONENT

정확 목표 입력안의 필드/반복 부모에 귀속된 변환 또는 직접 바인딩 값 후보. 실제 외부 반영 및 검증 결과와 별개.

식별/귀속: plan/version+field/parent+candidate_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 후보 식별값 | F.INPUT.id | 정확 부모 내 후보 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 정보 항목 주소 | F.INPUT.selector | 정확 계획·버전·필드·부모 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 의미 필드 정보값 | F.INPUT.value | 정확 필드에 제한된 후보값 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 1 |
| 정보 출처 구분 | F.INPUT.origin | 사용자/추출/변환/관측/정정 | 항목값 출처 (E.ORIGIN) | 1 |
| 값의 근거 | F.INPUT.evidence | 정확 원본/변환/사용자 제공 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

허용 의미 필드: LF.TITLE, LF.INSTRUCTOR_DISPLAY_NAME, LF.SUBJECT, LF.DESCRIPTION, LF.SUMMARY, LF.INSTRUCTOR_BIO, LF.DELIVERY_MODE, LF.GROUP_MODE, LF.PARTICIPANT_COUNT, LF.AUDIENCE_DESCRIPTION, LF.REGION, LF.VENUE_NAME, LF.VENUE_ADDRESS, LF.VENUE_NEGOTIABLE, LF.PRICE_AMOUNT, LF.PRICE_BASIS, LF.PRICE_CURRENCY, LF.SESSION_DURATION, LF.SESSION_COUNT, LF.CURRICULUM_SESSION_TEXT, LF.DELIVERY_PROCEDURE, LF.STUDENT_PREPARATION, LF.AVAILABILITY, LF.CONTACT_AVAILABILITY, LF.CONTACT_PHONE, LF.CONTACT_PUBLIC, LF.WEBSITE_URL, LF.SEARCH_KEYWORD, LF.TAG, LF.FAQ_QUESTION, LF.FAQ_ANSWER, LF.BEFORE_LESSON_REQUEST, LF.EDUCATION_TEXT, LF.CAREER_TEXT, LF.PORTFOLIO_VIDEO_DESCRIPTION, LF.INCLUDED_ITEMS, LF.PRICE_NOTE, LF.SKILL_TEXT, LF.QUALIFICATION_TEXT, LF.TRAINING_TEXT, LF.PACKAGE_WORK_DAYS, LF.PACKAGE_REVISION_COUNT, LF.PACKAGE_PRICE, LF.PACKAGE_DESCRIPTION, LF.EXTRA_OPTION, LF.CLASS_SUMMARY, LF.CLASS_APPROVAL_MESSAGE, LF.CLASS_NOTICE, LF.LESSON_PURPOSE, LF.AGE_BAND, LF.GENDER_CONDITION, LF.EMPLOYEE_COUNT, LF.FAX, LF.PRICE_PUBLIC, LF.FIELD_BIO, LF.SERVICE_CONDITION, LF.TUTOR_CHANNEL, LF.PROFILE_EVENT, LF.ACTIVITY_AREA, LF.AGE_PUBLIC, LF.CAREER_CATEGORY, LF.CURRICULUM_STAGE, LF.CURRICULUM_DURATION, LF.CURRICULUM_PRICE, LF.OPEN_CHAT, LF.POST_PREFIX, LF.POST_TRACKBACK, LF.POST_NOTIFICATION, LF.POST_PUBLIC, LF.CATEGORY

- 후보 없음은 주소의 값 부재로 표현; 가짜 후보 ID 금지
- 후보가 있어도 규칙 충족/외부 쓰기 성공 아님

판정: PARTIAL

### 자료 추출 처리 단계

식별자: `ST.EXTRACTION_PHASE` · STATE_AXIS

구조화 입력/단순 첨부에 추출 발생을 강제하지 않음; 늦은 세대 반영 금지.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 추출 요청 수신 | ST.EXTRACTION_PHASE.RECEIVED | 추출 요청 수신 |
| 추출 중 | ST.EXTRACTION_PHASE.RUNNING | 추출 중 |
| 추출 처리 종료 | ST.EXTRACTION_PHASE.ENDED | 실행 종료; 후보 생성 결과와 구별 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| RECEIVED | RUNNING | 필요성·접근 권한·정확 자료/편집 세대 검증 |
| RECEIVED,RUNNING | ENDED | 정확 추출 처리 종료 및 결과값 기록 |

- 구조화 입력/단순 첨부에 추출 발생을 강제하지 않음; 늦은 세대 반영 금지.

판정: PARTIAL

### 추출 결과 구분

식별자: `E.EXTRACTION_OUTCOME` · ENUM

정확 추출 수행 결과. 성공 시 후보가 0개일 수도 있음.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 추출 완료 | E.EXTRACTION_OUTCOME.COMPLETED | 정확 후보 집합 도출 처리 완료; 후보 없음도 가능 |
| 추출 실패 | E.EXTRACTION_OUTCOME.FAILED | 정확 처리 실패 확인 |
| 추출 결과 불명 | E.EXTRACTION_OUTCOME.UNKNOWN | 근거 부족 |

판정: PARTIAL

### 정보 추출 발생

식별자: `CTX.EXTRACTION_RUN` · OCCURRENCE

비정형 원문에서 정확 의미 필드 후보가 필요한 경우에만 생성하는 특정 추출 수행 문맥.

식별/귀속: owner+edit_id+request+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 편집 소유 계정 | F.EXTRACTION_RUN.owner | 정확 권한 범위 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 레슨 편집 발생 | F.EXTRACTION_RUN.edit | 대상 편집 | 레슨 편집 발생 (OBJ.LESSON_EDIT) | 1 |
| 추출 요청 키 | F.EXTRACTION_RUN.request | 정확 요청 | 요청 키 (V.REQUEST_KEY) | 1 |
| 추출 세대 | F.EXTRACTION_RUN.generation | 실행 세대 | 처리 세대 (V.GENERATION) | 1 |
| 원문 자료 | F.EXTRACTION_RUN.materials | 정확 허용 자료 | 제공 자료 (OBJ.MATERIAL) | 1..n |
| 기준 편집 세대 | F.EXTRACTION_RUN.base_edit_revision | 늦은 결과 반영 방지 | 처리 세대 (V.GENERATION) | 1 |
| 목표 정보 항목 주소 | F.EXTRACTION_RUN.selectors | 정확 도출 목적 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1..n |
| 추출 단계 | F.EXTRACTION_RUN.phase | 실행 수명 | 자료 추출 처리 단계 (ST.EXTRACTION_PHASE) | 1 |
| 추출 결과 구분 | F.EXTRACTION_RUN.outcome | 처리 결과 | 추출 결과 구분 (E.EXTRACTION_OUTCOME) | 0..1 |
| 추출 후보 | F.EXTRACTION_RUN.candidates | 정확 후보 집합 | 정보 추출 후보 (OBJ.EXTRACT) | 0..n |

상태: 자료 추출 처리 단계 (ST.EXTRACTION_PHASE)

- 이미 도출해야 할 값은 입력 전제 아님
- 정형 입력/단순 첨부에는 추출 발생 없음
- 후보 생성과 선택/반영/확정 저장 분리

판정: PARTIAL

### 정보 추출 후보

식별자: `OBJ.EXTRACT` · COMPONENT

비정형 자료 원문의 근거에서 도출된 특정 의미 필드값 후보. 사용 결정이나 레슨 편집 반영 자체와 구별.

식별/귀속: 정확 추출 발생+자료/버전+편집 세대+field+candidate_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 추출 후보 식별값 | F.EXTRACT.id | 정확 후보 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 추출 발생 | F.EXTRACT.run | 정확 부모 발생 | 정보 추출 발생 (CTX.EXTRACTION_RUN) | 1 |
| 목표 정보 항목 주소 | F.EXTRACT.selector | 정확 의미 필드/편집 세대 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 도출된 정보값 | F.EXTRACT.value | 원문에서 도출된 값 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 1 |
| 원문 근거 | F.EXTRACT.evidence | 자료 출처 및 위치/시점 | 근거 기록 (OBJ.EVIDENCE) | 1..n |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

허용 의미 필드: LF.TITLE, LF.INSTRUCTOR_DISPLAY_NAME, LF.SUBJECT, LF.DESCRIPTION, LF.SUMMARY, LF.INSTRUCTOR_BIO, LF.DELIVERY_MODE, LF.GROUP_MODE, LF.PARTICIPANT_COUNT, LF.AUDIENCE_DESCRIPTION, LF.REGION, LF.VENUE_NAME, LF.VENUE_ADDRESS, LF.VENUE_NEGOTIABLE, LF.PRICE_AMOUNT, LF.PRICE_BASIS, LF.PRICE_CURRENCY, LF.SESSION_DURATION, LF.SESSION_COUNT, LF.CURRICULUM_SESSION_TEXT, LF.DELIVERY_PROCEDURE, LF.STUDENT_PREPARATION, LF.AVAILABILITY, LF.CONTACT_AVAILABILITY, LF.CONTACT_PHONE, LF.CONTACT_PUBLIC, LF.WEBSITE_URL, LF.SEARCH_KEYWORD, LF.TAG, LF.FAQ_QUESTION, LF.FAQ_ANSWER, LF.BEFORE_LESSON_REQUEST, LF.EDUCATION_TEXT, LF.CAREER_TEXT, LF.PORTFOLIO_VIDEO_DESCRIPTION, LF.INCLUDED_ITEMS, LF.PRICE_NOTE, LF.SKILL_TEXT, LF.QUALIFICATION_TEXT, LF.TRAINING_TEXT

- 원문 및 근거 없는 값 생성 금지
- 사용 결정과 실제 반영 별도

판정: PARTIAL

### 검증 종류

식별자: `E.VALIDATION_KIND` · ENUM

정확 규칙에 따라 결과를 내는 검증 범위의 구분. 기본 동작 자체는 OP.VALIDATE 하나.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 정보 항목 검증 | E.VALIDATION_KIND.FIELD | 정보 항목 검증 |
| 내부 접근 권한 검증 | E.VALIDATION_KIND.INTERNAL_ACCESS | 내부 접근 권한 검증 |
| 외부 권한 검증 | E.VALIDATION_KIND.EXTERNAL_PERMISSION | 외부 권한 검증 |
| 선행 요건 검증 | E.VALIDATION_KIND.PREREQUISITE | 선행 요건 검증 |
| 실행 조건 검증 | E.VALIDATION_KIND.EXECUTION_GATE | 실행 조건 검증 |

판정: PARTIAL

### 검증 조건 종류

식별자: `E.VALIDATION_CONDITION_KIND` · ENUM

검증이 평가하는 구별되는 규칙 종류.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 적용 조건 | E.VALIDATION_CONDITION_KIND.APPLICABILITY | 규칙이 정확 대상에 적용되는지 |
| 존재 조건 | E.VALIDATION_CONDITION_KIND.PRESENCE | 필수값이 존재하는지; 0/false는 존재 |
| 형식 및 범위 조건 | E.VALIDATION_CONDITION_KIND.FORMAT_RANGE | 값의 자료형·길이·단위·허용 범위 |
| 의미 조건 | E.VALIDATION_CONDITION_KIND.SEMANTIC | 값이 요구되는 의미를 충족하는지 |
| 출처 조건 | E.VALIDATION_CONDITION_KIND.SOURCE | 정확 출처·규칙과 값의 정합성 |
| 정합 조건 | E.VALIDATION_CONDITION_KIND.CONSISTENCY | 관련 값/목표 간 충돌 여부 |
| 권한 조건 | E.VALIDATION_CONDITION_KIND.AUTHORITY | 정확 주체·대상·범위에서 허용되는지 |
| 효과 증거 조건 | E.VALIDATION_CONDITION_KIND.EFFECT_EVIDENCE | 독립 근거가 정확 목표 효과를 증명하는지 |

판정: PARTIAL

### 검증 조건별 판정 구분

식별자: `E.VALIDATION_CONDITION_OUTCOME` · ENUM

조건별 결과의 의미를 통합하지 않고 코드별 구별. NOT_RUN은 실패가 아니다.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 적용됨 | E.VALIDATION_CONDITION_OUTCOME.APPLICABLE | 적용됨 |
| 적용 제외 | E.VALIDATION_CONDITION_OUTCOME.NOT_APPLICABLE | 적용 제외 |
| 존재 조건 충족 | E.VALIDATION_CONDITION_OUTCOME.SATISFIED | 존재 조건 충족 |
| 필수값 부재 | E.VALIDATION_CONDITION_OUTCOME.MISSING | 필수값 부재 |
| 필수 아님 | E.VALIDATION_CONDITION_OUTCOME.NOT_REQUIRED | 필수 아님 |
| 조건 충족 | E.VALIDATION_CONDITION_OUTCOME.PASS | 조건 충족 |
| 조건 미충족 | E.VALIDATION_CONDITION_OUTCOME.FAIL | 조건 미충족 |
| 판정 불명 | E.VALIDATION_CONDITION_OUTCOME.UNKNOWN | 판정 불명 |
| 조건 미평가 | E.VALIDATION_CONDITION_OUTCOME.NOT_RUN | 선행 조건 부재 등으로 해당 조건을 실행하지 않음 |

판정: PARTIAL

### 검증 조건별 결과값

식별자: `VAL.VALIDATION_CONDITION_RESULT` · COMPOSITE_VALUE

정확 검증 범위 안에서 특정 규칙 조건 하나를 평가한 결과와 근거.

식별/귀속: 정확 검증 범위+rule/version+condition

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 검증 조건 종류 | F.VALIDATION_CONDITION_RESULT.kind | 정확 평가 조건 | 검증 조건 종류 (E.VALIDATION_CONDITION_KIND) | 1 |
| 검증 규칙 | F.VALIDATION_CONDITION_RESULT.rule | 정확 버전 규칙 | 버전 있는 규칙 (RULE.RULE) | 1 |
| 조건별 판정 구분 | F.VALIDATION_CONDITION_RESULT.code | 조건에 허용되는 코드 | 검증 조건별 판정 구분 (E.VALIDATION_CONDITION_OUTCOME) | 1 |
| 판정 근거 | F.VALIDATION_CONDITION_RESULT.evidence | 정확 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 판정 사유 | F.VALIDATION_CONDITION_RESULT.reason | 불명·미평가·미충족 등의 이유 | 정확 요청·결정 사유 (V.REASON) | 0..1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 조건 종류별 허용 결과 코드가 다름
- 적용: APPLICABLE/NOT_APPLICABLE/UNKNOWN; 존재: SATISFIED/MISSING/NOT_REQUIRED/NOT_APPLICABLE/UNKNOWN; 기타: PASS/FAIL/UNKNOWN/NOT_RUN/NOT_APPLICABLE
- 실제 정책별 종합 판정 규칙은 별도

판정: PARTIAL

### 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA` · COMPOSITE_VALUE

정확 대상·규칙 버전·시점의 검증 조건별 결과 및 종합 판정을 표현하는 값. 검증 행위 및 가변 업무 상태와 구별.

식별/귀속: host+정확 selector+rule version+kind+correlation+시점

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 검증 종류 | F.CHECK_RESULT_DATA.kind | 정확 검증 문맥 구분 | 검증 종류 (E.VALIDATION_KIND) | 1 |
| 검증 대상 | F.CHECK_RESULT_DATA.target | 정확 대상 또는 존재 가능한 슬롯 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 정보 항목 주소 | F.CHECK_RESULT_DATA.selector | 필드 검증에서 정확 주소 필수 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 0..1 / FIELD일 때 1 |
| 검증 규칙 | F.CHECK_RESULT_DATA.rules | 정확 적용 규칙 집합 | 버전 있는 규칙 (RULE.RULE) | 1..n |
| 검증 상관 키 | F.CHECK_RESULT_DATA.correlation | 정확 평가 구별 | 요청 키 (V.REQUEST_KEY) | 1 |
| 조건별 결과값 | F.CHECK_RESULT_DATA.conditions | 개별 규칙 조건 결과 | 검증 조건별 결과값 (VAL.VALIDATION_CONDITION_RESULT) | 1..n |
| 종합 검증 판정 | F.CHECK_RESULT_DATA.result | 정확 규칙 집합 충족/미충족/불명/제외 | 검사 판정 (E.CHECK) | 1 |
| 검증 근거 | F.CHECK_RESULT_DATA.evidence | 정확 판정 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 문제 종류 | F.CHECK_RESULT_DATA.issue | 관련 문제 구분 | 문제 종류 (E.ISSUE) | 0..1 |
| 검증 시각 | F.CHECK_RESULT_DATA.at | 평가 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 값 부재 시에도 주소를 대상으로 존재 검증 가능
- 검증은 판정만 생성, 대상 변경·승인·수락·외부 실행 아님
- 미검증은 결과 부재; UNKNOWN/FAIL/NOT_RUN 구별
- 필드 종합 판정과 외부 실행 게이트 판정 범위 분리

판정: PARTIAL

### 정보 항목 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA/FIELD` · VARIANT · DESIGN_CANDIDATE

정확 입력안/버전/필드/반복 부모/규칙의 결과

식별/귀속: VAL.CHECK_RESULT_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 검증 결과값 (`VAL.CHECK_RESULT_DATA`); 구분: E.VALIDATION_KIND.FIELD

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 내부 접근 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS` · VARIANT · DESIGN_CANDIDATE

정확 actor/account/session+action/target/scope/규칙 결과

식별/귀속: VAL.CHECK_RESULT_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 검증 결과값 (`VAL.CHECK_RESULT_DATA`); 구분: E.VALIDATION_KIND.INTERNAL_ACCESS

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 외부 권한 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA/EXTERNAL_PERMISSION` · VARIANT · BLOCKED_EXTERNAL

정확 job/goal/account/session/generation+scope의 권한 결과

식별/귀속: VAL.CHECK_RESULT_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 검증 결과값 (`VAL.CHECK_RESULT_DATA`); 구분: E.VALIDATION_KIND.EXTERNAL_PERMISSION

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 선행 요건 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA/PREREQUISITE` · VARIANT · BLOCKED_EXTERNAL

정확 목표 및 외부 선행 요건 규칙 결과

식별/귀속: VAL.CHECK_RESULT_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 검증 결과값 (`VAL.CHECK_RESULT_DATA`); 구분: E.VALIDATION_KIND.PREREQUISITE

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 실행 조건 검증 결과값

식별자: `VAL.CHECK_RESULT_DATA/EXECUTION_GATE` · VARIANT · BLOCKED_EXTERNAL

정확 승인·목표·버전·범위·세션·중복/정책 규칙 결과

식별/귀속: VAL.CHECK_RESULT_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 검증 결과값 (`VAL.CHECK_RESULT_DATA`); 구분: E.VALIDATION_KIND.EXECUTION_GATE

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 규칙 적용 판정

식별자: `JDG.CD_FIELD_APPLICABILITY` · ENUM

정확 입력안·필드·규칙 버전·평가 문맥의 조건 판정값; 독립 상태 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 적용됨 | JDG.CD_FIELD_APPLICABILITY.APPLICABLE | 적용됨 |
| 적용 제외 | JDG.CD_FIELD_APPLICABILITY.NOT_APPLICABLE | 적용 제외 |
| 판정 불명 | JDG.CD_FIELD_APPLICABILITY.UNKNOWN | 판정 불명 |

판정: PARTIAL

### 필수 존재 조건 판정

식별자: `JDG.CD_REQUIRED_PRESENCE` · ENUM

정확 입력안·필드·규칙 버전·평가 문맥의 조건 판정값; 독립 상태 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 필수 존재 충족 | JDG.CD_REQUIRED_PRESENCE.SATISFIED | 필수 존재 충족 |
| 필수값 부재 | JDG.CD_REQUIRED_PRESENCE.MISSING | 필수값 부재 |
| 필수 아님 | JDG.CD_REQUIRED_PRESENCE.NOT_REQUIRED | 필수 아님 |
| 적용 제외 | JDG.CD_REQUIRED_PRESENCE.NOT_APPLICABLE | 적용 제외 |
| 판정 불명 | JDG.CD_REQUIRED_PRESENCE.UNKNOWN | 판정 불명 |

판정: PARTIAL

### 정보 보완 질문

식별자: `OBJ.QUESTION` · COMPONENT

정확 필드의 부재·불확실·충돌 및 그 근거를 보완하도록 묻는 항목. 검증 결과와 사용자 답변/반영 구별.

식별/귀속: 정확 입력안 버전+selector+question_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 질문 식별값 | F.QUESTION.id | 정확 부모 안 보완 질문 | 누락·불확실·충돌 정보 보완 질문의 고유 식별값 (V.ID.QUESTION) | 1 |
| 보완 정보 항목 주소 | F.QUESTION.selector | 정확 필드/부모 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 관련 검증 결과 | F.QUESTION.check | 누락/불명/충돌 근거 | 정보 항목 검증 결과값 (VAL.CHECK_RESULT_DATA/FIELD) | 1 |
| 보완 질문 문구 | F.QUESTION.prompt | 사람이 읽을 질문 | 비밀 없는 안내 문구; 상태나 근거 대체 금지 (V.NOTICE_TEXT) | 1 |
| 보완 대안 | F.QUESTION.alternatives | 정확 질문에 귀속한 대안값 | 정보 보완 대안 (OBJ.ALTERNATIVE) | 0..n |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

- 질문을 만든 것과 보완값을 적용한 것은 별개

판정: PARTIAL

### 정보 보완 대안

식별자: `OBJ.ALTERNATIVE` · COMPONENT

정확 질문·필드에 대한 제약 해결 후보값. 선택이나 저장 효과를 포함하지 않음.

식별/귀속: question+rule revision+field/parent+candidate_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 대안 식별값 | F.ALTERNATIVE.id | 정확 대안 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 귀속 보완 질문 | F.ALTERNATIVE.question | 정확 부모 질문 | 정보 보완 질문 (OBJ.QUESTION) | 1 |
| 대안 정보값 | F.ALTERNATIVE.value | 정확 필드 타입에 제한된 값 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 1 |
| 대안 근거 규칙 | F.ALTERNATIVE.rule | 정확 조건 규칙 | 버전 있는 규칙 (RULE.RULE) | 1 |
| 근거 | F.ALTERNATIVE.evidence | 값 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

허용 의미 필드: LF.TITLE, LF.INSTRUCTOR_DISPLAY_NAME, LF.SUBJECT, LF.DESCRIPTION, LF.SUMMARY, LF.INSTRUCTOR_BIO, LF.DELIVERY_MODE, LF.GROUP_MODE, LF.PARTICIPANT_COUNT, LF.AUDIENCE_DESCRIPTION, LF.REGION, LF.VENUE_NAME, LF.VENUE_ADDRESS, LF.VENUE_NEGOTIABLE, LF.PRICE_AMOUNT, LF.PRICE_BASIS, LF.PRICE_CURRENCY, LF.SESSION_DURATION, LF.SESSION_COUNT, LF.CURRICULUM_SESSION_TEXT, LF.DELIVERY_PROCEDURE, LF.STUDENT_PREPARATION, LF.AVAILABILITY, LF.CONTACT_AVAILABILITY, LF.CONTACT_PHONE, LF.CONTACT_PUBLIC, LF.WEBSITE_URL, LF.SEARCH_KEYWORD, LF.TAG, LF.FAQ_QUESTION, LF.FAQ_ANSWER, LF.BEFORE_LESSON_REQUEST, LF.EDUCATION_TEXT, LF.CAREER_TEXT, LF.PORTFOLIO_VIDEO_DESCRIPTION, LF.INCLUDED_ITEMS, LF.PRICE_NOTE, LF.SKILL_TEXT, LF.QUALIFICATION_TEXT, LF.TRAINING_TEXT

- 선택과 반영 구별; 규칙 충족 별도 검증

판정: PARTIAL

### 정보 충돌 항목

식별자: `OBJ.CONFLICT` · COMPONENT

정확 편집의 기준/최신/편집 값 또는 규칙 충돌을 표현하는 항목. 해결 선택이나 저장과 구별.

식별/귀속: exact edit/base/current/field+conflict_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 충돌 항목 식별값 | F.CONFLICT.id | 정확 충돌 항목 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 기존 레슨 편집 | F.CONFLICT.edit | 정확 편집 | 기존 레슨 편집 (OBJ.LESSON_EDIT/EXISTING) | 1 |
| 충돌 정보 항목 주소 | F.CONFLICT.selector | 정확 필드/반복 부모 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 기준 확정 버전 | F.CONFLICT.base | 비교 기준 | 레슨 확정 버전 (OBJ.LESSON_REVISION) | 1 |
| 최신 확정 버전 | F.CONFLICT.current | 현재 최신 버전 | 레슨 확정 버전 (OBJ.LESSON_REVISION) | 1 |
| 최신 정보값 | F.CONFLICT.saved_value | 최신 슬롯의 존재/값 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 1 |
| 편집 정보값 | F.CONFLICT.edited_value | 편집 슬롯의 존재/값 | 의미 필드 정보값 (VAL.FIELD_VALUE) | 1 |
| 충돌 근거 | F.CONFLICT.evidence | 정확 비교 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

허용 의미 필드: LF.TITLE, LF.INSTRUCTOR_DISPLAY_NAME, LF.SUBJECT, LF.DESCRIPTION, LF.SUMMARY, LF.INSTRUCTOR_BIO, LF.DELIVERY_MODE, LF.GROUP_MODE, LF.PARTICIPANT_COUNT, LF.AUDIENCE_DESCRIPTION, LF.REGION, LF.VENUE_NAME, LF.VENUE_ADDRESS, LF.VENUE_NEGOTIABLE, LF.PRICE_AMOUNT, LF.PRICE_BASIS, LF.PRICE_CURRENCY, LF.SESSION_DURATION, LF.SESSION_COUNT, LF.CURRICULUM_SESSION_TEXT, LF.DELIVERY_PROCEDURE, LF.STUDENT_PREPARATION, LF.AVAILABILITY, LF.CONTACT_AVAILABILITY, LF.CONTACT_PHONE, LF.CONTACT_PUBLIC, LF.WEBSITE_URL, LF.SEARCH_KEYWORD, LF.TAG, LF.FAQ_QUESTION, LF.FAQ_ANSWER, LF.BEFORE_LESSON_REQUEST, LF.EDUCATION_TEXT, LF.CAREER_TEXT, LF.PORTFOLIO_VIDEO_DESCRIPTION, LF.INCLUDED_ITEMS, LF.PRICE_NOTE, LF.SKILL_TEXT, LF.QUALIFICATION_TEXT, LF.TRAINING_TEXT

- 비교 결과와 충돌 규칙 판정, 사용자 선택, 저장을 분리

판정: PARTIAL

### 후보 사용 결정값

식별자: `VAL.CANDIDATE_DECISION` · COMPOSITE_VALUE

권한 있는 사용자가 정확 후보와 버전에 대해 사용/거절/보류를 결정한 값. 편집 반영·저장과 구별.

식별/귀속: actor+selector+candidate+decision correlation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 결정 주체 | F.CANDIDATE_DECISION.actor | 실제 행위자 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 대상 정보 항목 주소 | F.CANDIDATE_DECISION.selector | 정확 후보의 소속 주소 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 후보 식별값 | F.CANDIDATE_DECISION.candidate | 정확 후보 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 후보 선택값 | F.CANDIDATE_DECISION.choice | 사용/거절/보류 | 후보값 사용 결정 (E.VALUE_DECISION) | 1 |
| 결정 시각 | F.CANDIDATE_DECISION.at | 결정 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 결정 자체는 슬롯 변경 없음

판정: PARTIAL

### 보완값 적용 범위 결정값

식별자: `VAL.APPLY_SCOPE_DECISION` · COMPOSITE_VALUE

정확 보완값을 이번 업무, 원본 편집 또는 재사용 후보 중 어디에 적용할지 선택한 값. 실제 변경 아님.

식별/귀속: actor+input/version/field+candidate+decision correlation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 결정 주체 | F.APPLY_SCOPE_DECISION.actor | 실제 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 보완 항목 주소 | F.APPLY_SCOPE_DECISION.selector | 정확 필드 및 버전 | 정보 항목 주소 (VAL.FIELD_SELECTOR) | 1 |
| 보완 후보 식별값 | F.APPLY_SCOPE_DECISION.candidate | 정확 보완 후보 | 정보 후보 식별값 (V.CANDIDATE_ID) | 1 |
| 적용 범위 | F.APPLY_SCOPE_DECISION.scope | 선택한 범위 | 변경 적용 범위 (E.APPLY_SCOPE) | 1 |
| 결정 시각 | F.APPLY_SCOPE_DECISION.at | 선택 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 원본 적용은 별도 레슨 편집 저장
- 보완 저장 결과가 불명일 때 같은 키로 결과 확인

판정: PARTIAL

### 외부 약관 결정 보고값

식별자: `VAL.EXTERNAL_TERMS_REPORT_DATA` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

사용자가 외부 공식 경로에서 약관 동의 여부를 직접 결정했다고 보고한 값. 공식 동의 증명이나 외부 권한 보장 아님.

식별/귀속: exact account/rule+report key

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 계정 | F.EXTERNAL_TERMS_REPORT_DATA.account | 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 약관 버전 | F.EXTERNAL_TERMS_REPORT_DATA.rule | 약관 버전 | 버전 있는 규칙 (RULE.RULE) | 1 |
| 직접 결정 | F.EXTERNAL_TERMS_REPORT_DATA.decision | 직접 결정 | 승인 또는 동의 결정 (E.CHOICE) | 1 |
| 공식 근거 | F.EXTERNAL_TERMS_REPORT_DATA.evidence | 공식 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..1 |
| 시각 | F.EXTERNAL_TERMS_REPORT_DATA.at | 시각 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 직접 절차 수행 보고값

식별자: `VAL.DIRECT_REPORT_DATA` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

사용자가 외부 공식 절차를 직접 수행했다고 전달하는 보고값. 독립 결과 검증을 대체하지 않는다.

식별/귀속: job/goal+procedure+report key

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 업무 | F.DIRECT_REPORT_DATA.job | 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 선행 요건 | F.DIRECT_REPORT_DATA.rule | 선행 요건 | 버전 있는 규칙 (RULE.RULE) | 0..1 |
| 보고 근거 | F.DIRECT_REPORT_DATA.evidence | 보고 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..1 |
| 보고 시각 | F.DIRECT_REPORT_DATA.at | 보고 시각 | 시각 (V.TIME) | 1 |
| 정확 목표 | F.DIRECT_REPORT_DATA.goal | 관련 목표 | 업무 목표 (OBJ.GOAL) | 0..1 |
| 보고 주체 | F.DIRECT_REPORT_DATA.actor | 실제 수행/보고 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 직접 수행용 작성안

식별자: `OBJ.DIRECT_DRAFT` · COMPONENT · BLOCKED_EXTERNAL

공식 절차를 사용자 스스로 수행할 때 사용할 정확 입력안 파생 작성값. 직접 외부 수행과 구별.

식별/귀속: job+input version+support rule

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 준비 업무 | F.DIRECT_DRAFT.job | 준비 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 입력안 | F.DIRECT_DRAFT.input | 입력안 | 플랫폼 입력안 버전 (OBJ.INPUT_PLAN) | 1 |
| 입력 버전 | F.DIRECT_DRAFT.version | 입력 버전 | 버전 번호 (V.VERSION) | 1 |
| 허용 범위 | F.DIRECT_DRAFT.rule | 허용 범위 | 업무 지원 범위값 (VAL.SUPPORT_RULE) | 1 |
| 생성 시각 | F.DIRECT_DRAFT.at | 생성 시각 | 시각 (V.TIME) | 1 |

상태: 부모 및 정확 버전·항목에 귀속; 독립 수명 없음 후보

- 내부 작성안 준비를 외부 등록/실행 성공으로 표현 금지

판정: PARTIAL

### 정보 승인 기록

식별자: `OBJ.INFO_APPROVAL` · RECORD

사용자가 정확 입력안 버전 및 정보 범위에 대해 승인/거절한 고정 결정 기록. 현재 유효성·실행 승인과 구별.

식별/귀속: approval_id+actor+input/version/scope+time

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정보 승인 식별값 | F.INFO_APPROVAL.id | 정확 승인 기록 | 최종 정보 승인 결정의 고유 식별값 (V.ID.INFO_APPROVAL) | 1 |
| 승인 주체 | F.INFO_APPROVAL.actor | 실제 승인 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 승인 계정 | F.INFO_APPROVAL.owner | 권한 귀속 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 승인 입력안 버전 | F.INFO_APPROVAL.input | 정확 고정 입력안 | 플랫폼 입력안 버전 (OBJ.INPUT_PLAN) | 1 |
| 정보 승인 범위 | F.INFO_APPROVAL.scope | 정확 필드/목표 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 승인 정보 해시 | F.INFO_APPROVAL.digest | 정확 승인값 검증 근거 | 지정 알고리즘으로 계산한 내용 해시 (V.DIGEST) | 1 |
| 승인 결정값 | F.INFO_APPROVAL.decision | 승인/거절 | 승인 또는 동의 결정 (E.CHOICE) | 1 |
| 결정 시각 | F.INFO_APPROVAL.at | 결정 시점 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 기록을 변경하지 않음
- 현재 버전/범위/철회 근거로 유효성 별도 판정

판정: PARTIAL

### 정보 승인

식별자: `OBJ.INFO_APPROVAL/INFO` · VARIANT

정보의 정확 값 및 범위를 대상으로 하는 승인 기록.

식별/귀속: OBJ.INFO_APPROVAL의 정확 식별/귀속 규칙을 상속

상위 유형: 정보 승인 기록 (`OBJ.INFO_APPROVAL`); 구분: 하위 유형

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

판정: PARTIAL

### 실행 승인 기록

식별자: `OBJ.EXEC_APPROVAL` · RECORD

권한 있는 사용자가 정확 외부 계정·업무 목표·범위 및 정보 승인 버전을 대상으로 실행 여부를 결정한 고정 기록. 수락/외부 실행과 구별.

식별/귀속: approval_id+actor+job+exact goals/input refs/account/scope+time

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 실행 승인 식별값 | F.EXEC_APPROVAL.id | 정확 승인 기록 | 업무 실행 범위 승인 결정의 고유 식별값 (V.ID.EXEC_APPROVAL) | 1 |
| 승인 주체 | F.EXEC_APPROVAL.actor | 실제 승인 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 승인 계정 | F.EXEC_APPROVAL.owner | 권한 귀속 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 승인 업무 | F.EXEC_APPROVAL.job | 정확 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 승인 목표 | F.EXEC_APPROVAL.goals | 정확 승인 대상 목표 | 업무 목표 (OBJ.GOAL) | 1..n |
| 승인 외부 계정 | F.EXEC_APPROVAL.account | 정확 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 1 |
| 정보 승인 기록 | F.EXEC_APPROVAL.info | 정확 목표별 승인 입력안 | 정보 승인 기록 (OBJ.INFO_APPROVAL) | 1..n |
| 실행 승인 범위 | F.EXEC_APPROVAL.scope | 허용 목적/범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 실행 승인 결정값 | F.EXEC_APPROVAL.decision | 승인/거절 | 승인 또는 동의 결정 (E.CHOICE) | 1 |
| 결정 시각 | F.EXEC_APPROVAL.at | 승인 시점 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 정보 승인·실행 승인·실행 수락·외부 효과 분리
- 승인 기록이 공식 대행 허용 근거 아님
- 수락 후 범위 변경 금지

판정: PARTIAL

### 실행 승인

식별자: `OBJ.EXEC_APPROVAL/EXECUTION` · VARIANT

정확 외부 업무 실행 범위를 대상으로 하는 승인 기록.

식별/귀속: OBJ.EXEC_APPROVAL의 정확 식별/귀속 규칙을 상속

상위 유형: 실행 승인 기록 (`OBJ.EXEC_APPROVAL`); 구분: 하위 유형

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

판정: PARTIAL

### 승인 철회 발생

식별자: `CTX.APPROVAL_REVOCATION` · OCCURRENCE · HOLD

권한 있는 주체가 정확 승인 기록의 현재 적용 효력을 철회하려는 특정 처리 발생. 승인 원기록 변경 및 외부 효과 원복 아님.

식별/귀속: owner+request key+approval reference

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 승인 계정 | F.APPROVAL_REVOCATION.owner | 권한 귀속 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 철회 요청 키 | F.APPROVAL_REVOCATION.request | 정확 철회 요청 | 요청 키 (V.REQUEST_KEY) | 1 |
| 철회 대상 승인 | F.APPROVAL_REVOCATION.approval | 정확 승인 기록 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 철회 범위 | F.APPROVAL_REVOCATION.scope | 정확 철회 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 철회 주체 | F.APPROVAL_REVOCATION.actor | 실제 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 철회 시각 | F.APPROVAL_REVOCATION.at | 정확 시점 | 시각 (V.TIME) | 1 |
| 철회 처리 근거 | F.APPROVAL_REVOCATION.evidence | 수락 전 철회/효력 차단 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 독립 처리 수명 필요성 미확인; 현재 승인 적용 판정과 구별

- 일반 사용자 중단 버튼/실행 후 되돌리기 기능 추가 아님
- 수락 전 철회 및 정확 효력 확인 계약 필요

판정: PARTIAL

### 승인 대상 관계

식별자: `REL.APPROVAL_BINDING` · RELATION

특정 승인 기록과 정확 승인 대상 버전 및 범위의 연결 사실.

식별/귀속: approval+target/version+scope

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 승인 기록 참조 | F.APPROVAL_BINDING.approval | 정확 정보/실행 승인 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 승인 대상 참조 | F.APPROVAL_BINDING.target | 정확 대상·버전 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 승인 범위 | F.APPROVAL_BINDING.scope | 승인된 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 기록에 귀속된 고정 관계; 현재 적용 별도

판정: PARTIAL

### 부모 포함 관계

식별자: `REL.CONTAINS` · RELATION

정확 부모/버전이 특정 구성 요소 또는 소속 슬롯을 포함하는 연결 사실.

식별/귀속: parent type/id/version+child type/id 또는 selector

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 부모 | F.CONTAINS.parent | 부모 및 버전 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 정확 구성 요소 | F.CONTAINS.child | 소속 항목 또는 주소 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |

상태: 부모 버전의 구성 사실로 표현

- 항목 순번·내용은 독립 동일성 아님
- 부모 없는 독립 구성 요소를 가정하지 않음

판정: PARTIAL

### 근거 참조 관계

식별자: `REL.EVIDENCE_REFERENCE` · RELATION

정확 기록 또는 판단 범위에서 특정 근거 기록을 참조하는 연결 사실.

식별/귀속: record/type/id/version+evidence_id+reference_role

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 근거 사용 대상 | F.EVIDENCE_REFERENCE.target | 정확 판단·기록 및 버전 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 근거 기록 | F.EVIDENCE_REFERENCE.evidence | 정확 근거 | 근거 기록 (OBJ.EVIDENCE) | 1 |
| 근거 참조 목적 | F.EVIDENCE_REFERENCE.role | 해당 근거를 사용하는 이유/역할 | 정확 요청·결정 사유 (V.REASON) | 1 |

상태: 참조의 존재 사실; 근거 적용 판정은 별도

판정: PARTIAL

### 규칙 종류

식별자: `E.RULE_KIND` · ENUM

규칙 종류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 입력 규격 | E.RULE_KIND.FIELD | 입력 규격 |
| 절차 | E.RULE_KIND.WORKFLOW | 절차 |
| 효과 증거 | E.RULE_KIND.EFFECT | 효과 증거 |
| 대행 허용 | E.RULE_KIND.POLICY | 대행 허용 |
| 제공 범위 | E.RULE_KIND.SCOPE | 제공 범위 |
| 개인정보 | E.RULE_KIND.PRIVACY | 개인정보 |
| 세션 | E.RULE_KIND.SESSION | 세션 |
| 식별 | E.RULE_KIND.IDENTITY | 식별 |
| 중복 방지 | E.RULE_KIND.DUPLICATE | 중복 방지 |
| 품질 | E.RULE_KIND.QUALITY | 품질 |

판정: PARTIAL

### 외부 업무 종류

식별자: `E.WORK_KIND` · ENUM

외부 업무 종류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 객체 생성 | E.WORK_KIND.CREATE | 신규 객체 생성 |
| 모집 관계 추가 | E.WORK_KIND.ADD_RELATION | 모집 관계 추가 |
| 기존 정보 변경 | E.WORK_KIND.UPDATE | 기존 정보 변경 |
| 동일 공고 노출 최신화 | E.WORK_KIND.BUMP | 동일 공고 노출 최신화 |
| 유효기간 연장 후보 | E.WORK_KIND.EXTEND | 유효기간 연장 후보 |
| 최초 심사 제출 | E.WORK_KIND.FIRST_REVIEW | 최초 심사 제출 |
| 재심사 | E.WORK_KIND.REVISION_REVIEW | 재심사 |
| 식별 조회 | E.WORK_KIND.READ_IDENTITY | 식별 조회 |
| 내용 조회 | E.WORK_KIND.READ_CONTENT | 내용 조회 |
| 상태 조회 | E.WORK_KIND.READ_STATUS | 상태 조회 |
| 효과 확인 | E.WORK_KIND.VERIFY_EFFECT | 효과 확인 |
| 임시저장 후보 | E.WORK_KIND.DRAFT | 임시저장 후보 |
| 최초 일정 후보 | E.WORK_KIND.FIRST_SCHEDULE | 최초 일정 후보 |
| 대표 서비스 지정 후보 | E.WORK_KIND.REPRESENTATIVE | 대표 서비스 지정 후보 |

판정: PARTIAL

### 지원 판정

식별자: `E.SUPPORT` · ENUM

지원 판정

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 기획 후보 | E.SUPPORT.PROPOSED | 기획 후보 |
| 모의 시험 | E.SUPPORT.MOCK_ONLY | 모의 시험 |
| 외부 실행 차단 | E.SUPPORT.BLOCKED | 외부 실행 차단 |
| 범위 제외 | E.SUPPORT.OUT | 범위 제외 |
| 별도 결정 | E.SUPPORT.CONDITIONAL | 별도 결정 |

판정: PARTIAL

### 항목값 출처

식별자: `E.ORIGIN` · ENUM

항목값 출처

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사용자 제공 | E.ORIGIN.USER | 사용자 제공 |
| 추출 | E.ORIGIN.EXTRACTED | 추출 |
| 변환 | E.ORIGIN.CONVERTED | 변환 |
| 외부 관측 | E.ORIGIN.OBSERVED | 외부 관측 |
| 사용자 정정 | E.ORIGIN.CORRECTED | 사용자 정정 |

판정: PARTIAL

### 검사 판정

식별자: `E.CHECK` · ENUM

검사 판정

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 조건 충족 | E.CHECK.PASS | 조건 충족 |
| 조건 불충족 | E.CHECK.FAIL | 조건 불충족 |
| 근거 부족 | E.CHECK.UNKNOWN | 근거 부족 |
| 해당 없음 | E.CHECK.NOT_APPLICABLE | 해당 없음 |

판정: PARTIAL

### 문제 종류

식별자: `E.ISSUE` · ENUM

문제 종류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 누락 | E.ISSUE.MISSING | 누락 |
| 값 불확실 | E.ISSUE.UNCERTAIN | 값 불확실 |
| 규격 위반 | E.ISSUE.FORMAT | 규격 위반 |
| 제약 충돌 | E.ISSUE.CONFLICT | 제약 충돌 |
| 인증 실패/만료 | E.ISSUE.AUTH | 인증 실패/만료 |
| 계정 불일치 | E.ISSUE.ACCOUNT_MISMATCH | 계정 불일치 |
| 권한 부족 | E.ISSUE.PERMISSION | 권한 부족 |
| 대행 허용 미확인 | E.ISSUE.POLICY | 대행 허용 미확인 |
| 식별 불명 | E.ISSUE.IDENTITY | 식별 불명 |
| 승인 무효 | E.ISSUE.APPROVAL | 승인 무효 |
| 중복 위험 | E.ISSUE.DUPLICATE | 중복 위험 |
| 지연 실행 위험 | E.ISSUE.DELAY | 지연 실행 위험 |
| 내부 결과 불명 | E.ISSUE.INTERNAL_UNKNOWN | 내부 결과 불명 |
| 효과 미발생 | E.ISSUE.EFFECT_NOT_OCCURRED | 효과 미발생 |
| 효과 불명 | E.ISSUE.EFFECT_UNKNOWN | 효과 불명 |
| 반려 | E.ISSUE.REVIEW_REJECTED | 반려 |
| 조회 불가 | E.ISSUE.READ_FAILED | 조회 불가 |
| 세션 정리 불명 | E.ISSUE.SESSION_UNKNOWN | 세션 정리 불명 |
| 내부 장애 | E.ISSUE.SERVICE_FAILURE | 내부 장애 |
| 버전 충돌 | E.ISSUE.STALE_VERSION | 버전 충돌 |
| 보존 제한 | E.ISSUE.RETENTION | 보존 제한 |

판정: PARTIAL

### 후보값 사용 결정

식별자: `E.VALUE_DECISION` · ENUM

후보값 사용 결정

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사용 | E.VALUE_DECISION.USE | 사용 |
| 거절 | E.VALUE_DECISION.REJECT | 거절 |
| 보류 | E.VALUE_DECISION.DEFER | 보류 |

판정: PARTIAL

### 변경 적용 범위

식별자: `E.APPLY_SCOPE` · ENUM

변경 적용 범위

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 이번 업무 | E.APPLY_SCOPE.TASK | 이번 업무 |
| 원본 편집 | E.APPLY_SCOPE.LESSON | 원본 편집 |
| 재사용 적용값 후보 | E.APPLY_SCOPE.REUSABLE | 재사용 적용값 후보 |

판정: PARTIAL

### 실패 분류

식별자: `E.ERROR` · ENUM

실패 분류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 인증 없음/만료 | E.ERROR.UNAUTHENTICATED | 인증 없음/만료 |
| 권한 없음 | E.ERROR.FORBIDDEN | 권한 없음 |
| 정확 대상 없음 | E.ERROR.NOT_FOUND | 정확 대상 없음 |
| 값/구성 오류 | E.ERROR.INVALID_VALUE | 값/구성 오류 |
| 버전 불일치 | E.ERROR.STALE_VERSION | 버전 불일치 |
| 동일 처리 위험 | E.ERROR.DUPLICATE | 동일 처리 위험 |
| 전제 미충족 | E.ERROR.PRECONDITION | 전제 미충족 |
| 정책·범위 미충족 | E.ERROR.POLICY_BLOCKED | 정책·범위 미충족 |
| 입출력 실패 | E.ERROR.IO_FAILURE | 입출력 실패 |
| 반영/효과 불명 | E.ERROR.OUTCOME_UNKNOWN | 반영/효과 불명 |
| 상충 | E.ERROR.CONFLICT | 상충 |
| 만료 | E.ERROR.EXPIRED | 만료 |
| 사용자 거절 | E.ERROR.USER_REJECTED | 사용자 거절 |

판정: PARTIAL

### 외부 조회 상태

식별자: `E.OBSERVATION` · ENUM

외부 조회 상태

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 관측 확보 | E.OBSERVATION.OBSERVED | 관측 확보 |
| 조회 불가 | E.OBSERVATION.UNAVAILABLE | 조회 불가 |
| 상충 | E.OBSERVATION.CONFLICTING | 상충 |
| 대상 불명 | E.OBSERVATION.IDENTITY_UNKNOWN | 대상 불명 |

판정: PARTIAL

### 접수 상태

식별자: `E.RECEIPT` · ENUM

접수 상태

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 미접수 확인 | E.RECEIPT.NOT_SUBMITTED | 미접수 확인 |
| 접수 확인 | E.RECEIPT.SUBMITTED | 접수 확인 |
| 미확인 | E.RECEIPT.UNKNOWN | 미확인 |

판정: PARTIAL

### 심사 상태

식별자: `E.REVIEW` · ENUM

심사 상태

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 심사 없음 | E.REVIEW.NOT_APPLICABLE | 심사 없음 |
| 심사 중 | E.REVIEW.PENDING | 심사 중 |
| 승인 | E.REVIEW.APPROVED | 승인 |
| 반려 | E.REVIEW.REJECTED | 반려 |
| 미확인 | E.REVIEW.UNKNOWN | 미확인 |

판정: PARTIAL

### 공개 상태

식별자: `E.PUBLICATION` · ENUM

공개 상태

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 공개 | E.PUBLICATION.PUBLIC | 공개 |
| 비공개 | E.PUBLICATION.NOT_PUBLIC | 비공개 |
| 미확인 | E.PUBLICATION.UNKNOWN | 미확인 |

판정: PARTIAL

### 모집 가능 상태

식별자: `E.RECRUITMENT` · ENUM

모집 가능 상태

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 모집 가능 | E.RECRUITMENT.AVAILABLE | 모집 가능 |
| 모집 불가 | E.RECRUITMENT.UNAVAILABLE | 모집 불가 |
| 미확인 | E.RECRUITMENT.UNKNOWN | 미확인 |

판정: PARTIAL

### 개별 외부 효과 판정

식별자: `E.EFFECT` · ENUM

개별 외부 효과 판정

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 독립 확인 | E.EFFECT.CONFIRMED | 독립 확인 |
| 미발생 확인 | E.EFFECT.NOT_OCCURRED | 미발생 확인 |
| 효과 불명 | E.EFFECT.UNKNOWN | 효과 불명 |
| 미시도 | E.EFFECT.NOT_ATTEMPTED | 미시도 |

판정: PARTIAL

### 후속 조치 종류

식별자: `E.FOLLOWUP` · ENUM

후속 조치 종류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 보완 | E.FOLLOWUP.SUPPLEMENT | 보완 |
| 인증 | E.FOLLOWUP.AUTHENTICATE | 인증 |
| 재검토 | E.FOLLOWUP.REVIEW | 재검토 |
| 기존 효과 확인 | E.FOLLOWUP.CHECK_EXISTING | 기존 효과 확인 |
| 잔여 업무 준비 | E.FOLLOWUP.PREPARE_REMAINDER | 잔여 업무 준비 |
| 보류 | E.FOLLOWUP.HOLD | 보류 |
| 제외 | E.FOLLOWUP.EXCLUDE | 제외 |
| 종료 | E.FOLLOWUP.STOP | 종료 |
| 공식 직접 절차 | E.FOLLOWUP.DIRECT | 공식 직접 절차 |

판정: PARTIAL

## 의미 필드 정의 (70개)

| 한글 용어 | 식별자 | 의미 | 값 타입 | 수량 | 반복 부모 | 플랫폼 부모 |
| --- | --- | --- | --- | --- | --- | --- |
| 레슨 제목 | LF.TITLE | 강사가 저장 레슨 정보에 부여한 모집용 제목 | 강사가 저장 레슨 정보에 부여한 모집용 제목 (V.L_TITLE) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 활동명 | LF.INSTRUCTOR_DISPLAY_NAME | 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 (V.L_INSTRUCTOR_DISPLAY_NAME) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 분야 | LF.SUBJECT | 수업에서 가르치는 분야. 플랫폼 카테고리값과 별개 | 레슨 분야값 (VAL.SUBJECT) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 상세 소개 | LF.DESCRIPTION | 레슨 제공 내용의 설명 | 레슨 제공 내용의 설명 (V.L_DESCRIPTION) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 요약 | LF.SUMMARY | 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 (V.L_SUMMARY) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 소개 | LF.INSTRUCTOR_BIO | 레슨 제공자인 강사의 소개 | 레슨 제공자인 강사의 소개 (V.L_INSTRUCTOR_BIO) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 진행 방식 | LF.DELIVERY_MODE | 대면/비대면 등 수업 제공 방식. 모집 형태와 별개 | 수업 진행 방식 (E.DELIVERY_MODE) | 1 | 불필요 후보 | 불필요 후보 |
| 모집 형태 | LF.GROUP_MODE | 개인/그룹 등 모집 단위 형태 | 모집 형태 (E.GROUP_MODE) | 1 | 불필요 후보 | 불필요 후보 |
| 수강 인원 | LF.PARTICIPANT_COUNT | 해당 수업의 참여 수강생 수. 최소/최대/정원 구분 추가 확인 | 수강 인원 조건값 (VAL.CAPACITY) | 1 | 불필요 후보 | 불필요 후보 |
| 대상 수강생 설명 | LF.AUDIENCE_DESCRIPTION | 레슨을 모집하려는 수강생의 설명 | 레슨을 모집하려는 수강생의 설명 (V.L_AUDIENCE_DESCRIPTION) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 가능 지역 | LF.REGION | 강사가 수업 가능한 지리 영역 | 수업 지역값 (VAL.REGION) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 장소명 | LF.VENUE_NAME | 실제 수업 장소의 명칭 | 실제 수업 장소의 명칭 (V.L_VENUE_NAME) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 장소 주소 | LF.VENUE_ADDRESS | 실제 수업 장소의 주소 | 실제 수업 장소의 주소 (V.L_VENUE_ADDRESS) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 장소 협의 가능 여부 | LF.VENUE_NEGOTIABLE | 수강생과 수업 장소 협의가 가능한지 여부 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 가격 금액 | LF.PRICE_AMOUNT | 정확 가격 적용 단위와 결합한 레슨 제공 금액. 금액만으로 변환 불가 | 금액 (V.AMOUNT) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 가격 적용 단위 | LF.PRICE_BASIS | PRICE_AMOUNT가 적용되는 과금 기준. 실제 필요 단위 추가 확인 | 가격 적용 단위 (E.PRICE_BASIS) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 가격 통화 | LF.PRICE_CURRENCY | 가격 금액의 통화. 국내 서비스에서 통화 선택 UI 채택 미정 | 통화 코드 (V.CURRENCY) | 1 | 불필요 후보 | 불필요 후보 |
| 회당 수업 시간 | LF.SESSION_DURATION | 한 회 수업에 제공하는 시간 | 시간(분) (V.MINUTES) | 1 | 불필요 후보 | 불필요 후보 |
| 총 수업 횟수 | LF.SESSION_COUNT | 전체 수업 과정에 포함되는 회차 수 | 양의 개수 (V.POS_COUNT) | 1 | 불필요 후보 | 불필요 후보 |
| 회차별 커리큘럼 설명 | LF.CURRICULUM_SESSION_TEXT | 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | 지정 회차에서 진행할 수업 내용. 회차 번호 필수 (V.L_CURRICULUM_SESSION_TEXT) | 1 | 필요 | 불필요 후보 |
| 레슨 제공 절차 설명 | LF.DELIVERY_PROCEDURE | 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 (V.L_DELIVERY_PROCEDURE) | 1 | 불필요 후보 | 불필요 후보 |
| 수강생 준비사항 | LF.STUDENT_PREPARATION | 수강생이 수업 전 준비할 사항 | 수강생이 수업 전 준비할 사항 (V.L_STUDENT_PREPARATION) | 1 | 불필요 후보 | 불필요 후보 |
| 수업 제공 가능 시간 | LF.AVAILABILITY | 강사가 수업을 제공할 수 있는 시간 범위. 외부 최초 일정과 별개 | 요일별 가능 시간값 (VAL.WEEKLY_SLOT) | 0..n | 불필요 후보 | 불필요 후보 |
| 연락 가능 시간 | LF.CONTACT_AVAILABILITY | 문의 연락을 받을 수 있는 시간 범위 | 요일별 가능 시간값 (VAL.WEEKLY_SLOT) | 0..n | 불필요 후보 | 불필요 후보 |
| 모집 연락용 전화번호 | LF.CONTACT_PHONE | 강사가 모집 정보에 제공할 전화번호. 로그인/인증 번호와 별개 | 모집 문의용 전화번호 (V.CONTACT_PHONE) | 1 | 불필요 후보 | 불필요 후보 |
| 연락처 공개 여부 | LF.CONTACT_PUBLIC | 해당 모집 연락처를 공개할지의 결정. 실제 플랫폼 허용 별도 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 공개 소개 웹사이트 링크 | LF.WEBSITE_URL | 강사/레슨을 소개하기 위해 공개할 웹사이트 URL | 웹 자원 주소 (V.URL) | 1 | 불필요 후보 | 불필요 후보 |
| 검색 키워드 | LF.SEARCH_KEYWORD | 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 (V.L_SEARCH_KEYWORD) | 0..n | 불필요 후보 | 불필요 후보 |
| 레슨 태그 | LF.TAG | 모집 정보에 부여할 태그 후보 목록 | 모집 정보에 부여할 태그 후보 목록 (V.L_TAG) | 0..n | 불필요 후보 | 불필요 후보 |
| FAQ 질문 | LF.FAQ_QUESTION | 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 (V.L_FAQ_QUESTION) | 1 | 필요 | 불필요 후보 |
| FAQ 답변 | LF.FAQ_ANSWER | 정확 질문 항목에 대응하는 답변 문구 | 정확 질문 항목에 대응하는 답변 문구 (V.L_FAQ_ANSWER) | 1 | 필요 | 불필요 후보 |
| 수강 전 요청사항 | LF.BEFORE_LESSON_REQUEST | 수업 시작 전에 수강생에게 요구할 사항 | 수업 시작 전에 수강생에게 요구할 사항 (V.L_BEFORE_LESSON_REQUEST) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 학력 소개 | LF.EDUCATION_TEXT | 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | 공개 소개용 학력 내용. 인증 증빙 자체와 별개 (V.L_EDUCATION_TEXT) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 경력 소개 | LF.CAREER_TEXT | 공개 소개용 경력 내용. 학력/자격과 별개 | 공개 소개용 경력 내용. 학력/자격과 별개 (V.L_CAREER_TEXT) | 1 | 불필요 후보 | 불필요 후보 |
| 포트폴리오 영상 설명 | LF.PORTFOLIO_VIDEO_DESCRIPTION | 지정 포트폴리오 영상에 대한 설명 | 지정 포트폴리오 영상에 대한 설명 (V.L_PORTFOLIO_VIDEO_DESCRIPTION) | 1 | 필요 | 불필요 후보 |
| 레슨 기본 포함 항목 | LF.INCLUDED_ITEMS | 기본 레슨 가격에 포함된 제공 항목 | 기본 레슨 가격에 포함된 제공 항목 (V.L_INCLUDED_ITEMS) | 0..n | 불필요 후보 | 불필요 후보 |
| 가격 참고 설명 | LF.PRICE_NOTE | 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | 가격의 적용 조건에 관한 설명. 금액/단위와 별개 (V.L_PRICE_NOTE) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 보유 기술 소개 | LF.SKILL_TEXT | 강사가 공개할 기술 설명. 레슨 분야와 별개 | 강사가 공개할 기술 설명. 레슨 분야와 별개 (V.L_SKILL_TEXT) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 자격 소개 | LF.QUALIFICATION_TEXT | 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 (V.L_QUALIFICATION_TEXT) | 1 | 불필요 후보 | 불필요 후보 |
| 강사 교육 이수 소개 | LF.TRAINING_TEXT | 공개할 교육 이수 내용. 학력/경력과 별개 | 공개할 교육 이수 내용. 학력/경력과 별개 (V.L_TRAINING_TEXT) | 1 | 불필요 후보 | 불필요 후보 |
| 크몽 작업 기간 후보 | LF.PACKAGE_WORK_DAYS | 크몽 작업 기간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 기간 일수 (V.DAYS) | 1 | 불필요 후보 | 필요 |
| 수정 가능 횟수 후보 | LF.PACKAGE_REVISION_COUNT | 수정 가능 횟수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 0 이상의 개수 (V.ZERO_COUNT) | 1 | 불필요 후보 | 필요 |
| 패키지별 가격 후보 | LF.PACKAGE_PRICE | 패키지별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 가격 조건값 (VAL.PRICE) | 1 | 불필요 후보 | 필요 |
| 패키지 설명 후보 | LF.PACKAGE_DESCRIPTION | 패키지 설명 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 패키지별 제공 조건 설명 (V.PACKAGE_DESCRIPTION) | 1 | 불필요 후보 | 필요 |
| 추가 옵션 조건 후보 | LF.EXTRA_OPTION | 추가 옵션 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 추가 유료 옵션 (OBJ.EXTRA_OPTION) | 1 | 불필요 후보 | 필요 |
| 클래스 요약 후보 | LF.CLASS_SUMMARY | 클래스 요약 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 외부 클래스 요약 후보 (V.CLASS_SUMMARY) | 1 | 불필요 후보 | 불필요 후보 |
| 클래스 승인 메시지 후보 | LF.CLASS_APPROVAL_MESSAGE | 클래스 승인 메시지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 클래스 승인 메시지 후보 (V.CLASS_APPROVAL_MESSAGE) | 1 | 불필요 후보 | 불필요 후보 |
| 클래스 공지 후보 | LF.CLASS_NOTICE | 클래스 공지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 클래스 공지 후보 (V.CLASS_NOTICE) | 1 | 불필요 후보 | 불필요 후보 |
| 레슨 목적 후보 | LF.LESSON_PURPOSE | 레슨 목적 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 수강 목적 후보 (V.LESSON_PURPOSE) | 1 | 불필요 후보 | 불필요 후보 |
| 대상 연령대 후보 | LF.AGE_BAND | 대상 연령대 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 대상 연령대 후보 (V.AGE_BAND) | 1 | 불필요 후보 | 불필요 후보 |
| 대상 성별 조건 후보 | LF.GENDER_CONDITION | 대상 성별 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 대상 성별 조건 후보; 기본 범위 미채택 (V.GENDER_CONDITION) | 1 | 불필요 후보 | 불필요 후보 |
| 직원 수 후보 | LF.EMPLOYEE_COUNT | 직원 수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 0 이상의 개수 (V.ZERO_COUNT) | 1 | 불필요 후보 | 불필요 후보 |
| 팩스 연락처 후보 | LF.FAX | 팩스 연락처 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 모집용 팩스 연락처 (V.FAX) | 1 | 불필요 후보 | 불필요 후보 |
| 가격 공개 여부 후보 | LF.PRICE_PUBLIC | 가격 공개 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 분야별 프로필 소개 후보 | LF.FIELD_BIO | 분야별 프로필 소개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 분야별 프로필 소개 후보 (V.FIELD_BIO) | 1 | 불필요 후보 | 필요 |
| 제공 서비스 상세 조건 후보 | LF.SERVICE_CONDITION | 제공 서비스 상세 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 일반 문자열 (V.TEXT) | 1 | 불필요 후보 | 필요 |
| 튜터 채널 후보 | LF.TUTOR_CHANNEL | 튜터 채널 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 튜터 채널 후보; 공식 의미 미확정 (V.TUTOR_CHANNEL) | 1 | 불필요 후보 | 불필요 후보 |
| 프로필 이벤트 문구 후보 | LF.PROFILE_EVENT | 프로필 이벤트 문구 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 프로필 이벤트 문구 후보 (V.PROFILE_EVENT) | 1 | 불필요 후보 | 필요 |
| 활동 가능 범위 후보 | LF.ACTIVITY_AREA | 활동 가능 범위 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 서비스 활동 가능 범위 후보 (V.ACTIVITY_AREA) | 1 | 불필요 후보 | 필요 |
| 인증 연령대 공개 후보 | LF.AGE_PUBLIC | 인증 연령대 공개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 이력 분류 후보 | LF.CAREER_CATEGORY | 이력 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 경력 항목 분류 후보 (V.CAREER_CATEGORY) | 1 | 불필요 후보 | 필요 |
| 커리큘럼 단계 후보 | LF.CURRICULUM_STAGE | 커리큘럼 단계 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 커리큘럼 단계 이름 (V.CURRICULUM_STAGE) | 1 | 불필요 후보 | 필요 |
| 커리큘럼별 시간 후보 | LF.CURRICULUM_DURATION | 커리큘럼별 시간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 시간(분) (V.MINUTES) | 1 | 불필요 후보 | 필요 |
| 커리큘럼별 가격 후보 | LF.CURRICULUM_PRICE | 커리큘럼별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 가격 조건값 (VAL.PRICE) | 1 | 불필요 후보 | 필요 |
| 오픈채팅 공개 링크 후보 | LF.OPEN_CHAT | 오픈채팅 공개 링크 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 공개 모집 오픈채팅 링크 (V.OPEN_CHAT) | 1 | 불필요 후보 | 불필요 후보 |
| 게시물 말머리 후보 | LF.POST_PREFIX | 게시물 말머리 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 게시물 말머리 후보 (V.POST_PREFIX) | 1 | 불필요 후보 | 불필요 후보 |
| 엮인글 허용 여부 후보 | LF.POST_TRACKBACK | 엮인글 허용 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 게시글 알림 설정 후보 | LF.POST_NOTIFICATION | 게시글 알림 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 게시물 공개 설정 후보 | LF.POST_PUBLIC | 게시물 공개 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 참·거짓 값 (V.BOOL) | 1 | 불필요 후보 | 불필요 후보 |
| 플랫폼별 분류 후보 | LF.CATEGORY | 플랫폼별 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | 외부 플랫폼 분류값 (VAL.PLATFORM_CATEGORY) | 1 | 불필요 후보 | 불필요 후보 |

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 규칙 판단식 | V.RULE_EXPR | 규칙의 적용 조건과 판정 기준을 명시하는 정확 표현. 자연어 설명만으로 실행 가능한 규칙이라고 간주하지 않는다. | typed-predicate | 구체 연산자·피연산자 형식은 R02/IF 합의 전 후보; 실행 불가면 UNKNOWN |
| 의미 필드 식별값 | V.LF_ID | 정의된 70개 레슨/플랫폼 의미 필드 중 정확 하나의 식별값. | registry-id | 등록된 LF 집합으로 제한 |
| 반복 항목 부모 참조값 | V.FIELD_PARENT_REF | 정확 입력안/편집 버전에서 반복 항목의 부모 유형과 ID를 가리키는 값. 표시 순번만으로 식별하지 않는다. | typed-reference | 반복 항목의 정확 부모 유형/ID/버전 필요; 플랫폼별 항목 규격 확인 전 HOLD |
| 정보 후보 식별값 | V.CANDIDATE_ID | 정확 부모 버전·필드·반복 항목에서 후보를 구별하는 값. | opaque-id | 정확 소속 문맥에서만 해석 |
| 외부 신규 생성 슬롯 주소 | V.NEW_TARGET_SLOT | 정확 플랫폼·계정·유형·필요한 부모 및 업무 목표를 묶어 신규 효과 범위를 식별한다. | typed-selector | 기존 target ID와 구별; 예약/중복 차단 규칙 연결 |
| 정확 규칙 식별값 | V.RULE_KEY | 정확 규칙 식별값 | opaque-id | 형식 및 의미 제약; 구체 정책 별도 |
| 약관 또는 규칙 본문 | V.POLICY_TEXT | 약관 또는 규칙 본문 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 외부 필드 표시명 후보; 동일성 근거 아님 | V.NATIVE_FIELD_LABEL | 외부 필드 표시명 후보; 동일성 근거 아님 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 가격 패키지 조건 후보의 고유 식별값 | V.ID.PACKAGE | 가격 패키지 조건 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 가격 패키지 이름 | V.PACKAGE_TITLE | 가격 패키지 이름 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 패키지별 제공 조건 설명 | V.PACKAGE_DESCRIPTION | 패키지별 제공 조건 설명 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 기간 일수 | V.DAYS | 기간 일수 | positive-integer | 형식 및 의미 제약; 구체 정책 별도 |
| 0 이상의 개수 | V.ZERO_COUNT | 0 이상의 개수 | nonnegative-integer | 형식 및 의미 제약; 구체 정책 별도 |
| 추가 유료 옵션 조건 후보의 고유 식별값 | V.ID.EXTRA_OPTION | 추가 유료 옵션 조건 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추가 옵션 제목 | V.OPTION_TITLE | 추가 옵션 제목 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 추가 옵션 설명 | V.OPTION_DESCRIPTION | 추가 옵션 설명 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 외부 클래스 요약 후보 | V.CLASS_SUMMARY | 외부 클래스 요약 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 클래스 승인 메시지 후보 | V.CLASS_APPROVAL_MESSAGE | 클래스 승인 메시지 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 클래스 공지 후보 | V.CLASS_NOTICE | 클래스 공지 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 수강 목적 후보 | V.LESSON_PURPOSE | 수강 목적 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 대상 연령대 후보 | V.AGE_BAND | 대상 연령대 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 대상 성별 조건 후보; 기본 범위 미채택 | V.GENDER_CONDITION | 대상 성별 조건 후보; 기본 범위 미채택 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 모집용 팩스 연락처 | V.FAX | 모집용 팩스 연락처 | phone-text | 형식 및 의미 제약; 구체 정책 별도 |
| 분야별 프로필 소개 후보 | V.FIELD_BIO | 분야별 프로필 소개 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 튜터 채널 후보; 공식 의미 미확정 | V.TUTOR_CHANNEL | 튜터 채널 후보; 공식 의미 미확정 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 프로필 이벤트 문구 후보 | V.PROFILE_EVENT | 프로필 이벤트 문구 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 서비스 활동 가능 범위 후보 | V.ACTIVITY_AREA | 서비스 활동 가능 범위 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 경력 항목 분류 후보 | V.CAREER_CATEGORY | 경력 항목 분류 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 공개 모집 오픈채팅 링크 | V.OPEN_CHAT | 공개 모집 오픈채팅 링크 | uri | 형식 및 의미 제약; 구체 정책 별도 |
| 게시물 말머리 후보 | V.POST_PREFIX | 게시물 말머리 후보 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 준비·승인용 레슨 정보 스냅샷의 고유 식별값 | V.ID.SNAPSHOT | 준비·승인용 레슨 정보 스냅샷의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 업무 범위 선택 문맥의 고유 식별값 | V.ID.SELECTION | 업무 범위 선택 문맥의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 대상별 업무의 고유 식별값 | V.ID.JOB | 대상별 업무의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 외부 업무 목표 후보의 고유 식별값 | V.ID.GOAL | 정확 외부 업무 목표 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼별 입력안 버전 기준의 고유 식별값 | V.ID.INPUT_PLAN | 플랫폼별 입력안 버전 기준의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력안 편집의 고유 식별값 | V.ID.INPUT_EDIT | 플랫폼 입력안 편집의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 누락·불확실·충돌 정보 보완 질문의 고유 식별값 | V.ID.QUESTION | 누락·불확실·충돌 정보 보완 질문의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 비밀 없는 안내 문구; 상태나 근거 대체 금지 | V.NOTICE_TEXT | 비밀 없는 안내 문구; 상태나 근거 대체 금지 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 최종 정보 승인 결정의 고유 식별값 | V.ID.INFO_APPROVAL | 최종 정보 승인 결정의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 업무 실행 범위 승인 결정의 고유 식별값 | V.ID.EXEC_APPROVAL | 업무 실행 범위 승인 결정의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 비밀 없는 오류 설명 | V.ERROR_DETAIL | 비밀 없는 오류 설명 | unicode-text | 형식 및 의미 제약; 구체 정책 별도 |
| 수락된 업무의 고유 식별값 | V.ID.ACCEPTED_EXECUTION | 수락된 업무의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 쓰기 시도의 고유 식별값 | V.ID.WRITE_ATTEMPT | 외부 쓰기 시도의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 독립 관측의 고유 식별값 | V.ID.OBSERVATION | 외부 독립 관측의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 개별 목표 외부 효과 판정의 고유 식별값 | V.ID.EFFECT_RESULT | 개별 목표 외부 효과 판정의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 업무에서 발생한 문제 기록의 고유 식별값 | V.ID.ISSUE | 정확 업무에서 발생한 문제 기록의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정의된 정확 개별 필드 ID; 임의 문자열 금지 | V.FIELD_KEY | 정의된 정확 개별 필드 ID; 임의 문자열 금지 | registry-id | 형식 및 의미 제약; 구체 정책 별도 |

공통 검증: [05~06 검증 기록](./TERM-CLOSURE-VALIDATION-05-06.md)
