# 세부 용어 정의 4차 — 외부 플랫폼·식별·관리 연결

한글 용어 중심의 정의 후보. 신규 식별자·상태 전이·조건은 정본 확정 전이며 외부 실행 승인 아님. 관련 타입은 다른 세부 묶음과 동일 식별자로 연결. 전체 의미 검증 미완료.

### 외부 플랫폼

식별자: `E.PLATFORM` · ENUM

조사 대상으로 정의된 7개 외부 플랫폼 종류; 실제 지원/허용 여부 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 크몽 | E.PLATFORM.KMONG | 크몽 |
| 탈잉 | E.PLATFORM.TALING | 탈잉 |
| 숨고 | E.PLATFORM.SOOMGO | 숨고 |
| 프람피 | E.PLATFORM.PROMPIE | 프람피 |
| 뮬 | E.PLATFORM.MULE | 뮬 |
| 힙합플레이야 | E.PLATFORM.HIPHOPPLAYA | 힙합플레이야 |
| 힙합LE | E.PLATFORM.HIPHOPLE | 힙합LE |

판정: PARTIAL

### 외부 계정 참조값

식별자: `VAL.EXTERNAL_ACCOUNT_REF` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

공식 확인 가능한 외부 계정 식별 정보를 가리키는 값. 외부 계정 실체·소유권·세션 및 관측 기록과 구별.

식별/귀속: 플랫폼+공식 계정 식별값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 플랫폼 | F.EXTERNAL_ACCOUNT_REF.platform | 정확 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 외부 계정 식별값 | F.EXTERNAL_ACCOUNT_REF.key | 공식 계정 식별값 후보 | 공식 인증 뒤 관측한 외부 계정 식별값; 로그인 아이디 아님 (V.EXTERNAL_ACCOUNT_KEY) | 1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 공식 식별 근거·계정 동일성 미확인 시 외부 쓰기 금지
- 공개명은 공식 식별값 아님

판정: PARTIAL

### 외부 계정 식별 참조

식별자: `VAL.EXTERNAL_ACCOUNT_REF/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

외부 계정을 참조하는 값의 계정 유형.

식별/귀속: 부모 참조값의 플랫폼+공식 계정 키

상위 유형: 외부 계정 참조값 (`VAL.EXTERNAL_ACCOUNT_REF`); 구분: 정확 하위 유형

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

판정: PARTIAL

### 외부 관리 대상 참조값

식별자: `VAL.EXTERNAL_TARGET_REF` · COMPOSITE_VALUE · BLOCKED_EXTERNAL

특정 외부 플랫폼의 관리 대상에 대한 정확 참조값. 외부 실제 객체·현재 외부 상태·관측 근거와 구별.

식별/귀속: platform+native_type+공식 target key+필요한 account/parent

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 플랫폼 | F.EXTERNAL_TARGET_REF.platform | 정확 외부 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 외부 대상 유형 | F.EXTERNAL_TARGET_REF.native_type | 공식 유형 후보 | 플랫폼 고유 후보 유형 ID (V.NATIVE_TYPE_KEY) | 1 |
| 외부 대상 식별값 | F.EXTERNAL_TARGET_REF.key | 공식 대상 식별 후보 | 외부 객체 식별값 후보; 타입·계정·근거와 결합 (V.EXTERNAL_KEY) | 1 |
| 외부 계정 참조 | F.EXTERNAL_TARGET_REF.account | 계정 귀속이 필요한 유형의 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 부모 외부 대상 참조 | F.EXTERNAL_TARGET_REF.parent | 부모 귀속이 필요한 유형의 정확 부모 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 공식 native ID/부모/계정/권한 근거 없으면 유효 참조 및 외부 쓰기 확정 금지
- 대상 URL·표시명·순번만으로 동일성 확정 금지
- 내부 연결 해제/외부 삭제/비공개/모집 중단은 서로 다른 효과

판정: PARTIAL

### 크몽 서비스 상품 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/KMONG/PRODUCT/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

크몽 서비스 상품에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: KMONG/PRODUCT/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 상품 관리 경로 및 상품 ID 후보. 영구성·계정 권한 검증 전 쓰기 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 크몽 가격 패키지 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/KMONG/PACKAGE/EXT_KMONG_PRODUCT` · VARIANT · BLOCKED_EXTERNAL

크몽 가격 패키지에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: KMONG/PACKAGE/EXT_KMONG_PRODUCT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 정확 상품과 패키지 구분값 필요; 구분값 검증 전 변경 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 크몽 가격 옵션 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE` · VARIANT · BLOCKED_EXTERNAL

크몽 가격 옵션에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 정확 소속 대상 및 옵션 구분값 필요; 독립 ID 미확인
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 크몽 전문가 소개 프로필 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

크몽 전문가 소개 프로필에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 상품 소개와 구별 가능한 공식 관리 경로 및 식별 근거 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 탈잉 클래스 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/TALING/CLASS/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

탈잉 클래스에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: TALING/CLASS/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 정확 클래스 식별 및 튜터 계정 필요; 클래스명만으로 식별 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 탈잉 튜터 프로필 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

탈잉 튜터 프로필에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 튜터 프로필 독립 식별·클래스 공유 영향 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 탈잉 커리큘럼 회차 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/TALING/CURRICULUM_SESSION/EXT_TALING_CLASS` · VARIANT · BLOCKED_EXTERNAL

탈잉 커리큘럼 회차에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: TALING/CURRICULUM_SESSION/EXT_TALING_CLASS

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 클래스 및 회차 구분 방식 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 탈잉 클래스 일정 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/TALING/SCHEDULE/EXT_TALING_CLASS` · VARIANT · BLOCKED_EXTERNAL

탈잉 클래스 일정에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: TALING/SCHEDULE/EXT_TALING_CLASS

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 정확 클래스와 일정 구분 방식 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 숨고 고수 프로필 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/SOOMGO/PROFILE/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

숨고 고수 프로필에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: SOOMGO/PROFILE/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 본인 프로필 관리 경로 및 계정 식별 근거 필요; 표시명만으로 식별 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 숨고 제공 서비스 관계 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE` · VARIANT · BLOCKED_EXTERNAL

숨고 제공 서비스 관계에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필과 제공 서비스 구분 근거 및 관계 유일성 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 전문가 프로필 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/PROFILE/EXTERNAL_ACCOUNT` · VARIANT · BLOCKED_EXTERNAL

프람피 전문가 프로필에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/PROFILE/EXTERNAL_ACCOUNT

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 본인 프로필 및 계정별 정확 식별 규칙 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 제공 레슨 분야 관계 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 제공 레슨 분야 관계에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 정확 분야 구분 근거 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 커리큘럼 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 커리큘럼에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 소속 분야 및 커리큘럼 구분 근거 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 시간별 비용 항목 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 시간별 비용 항목에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 소속 커리큘럼 및 가격 행 구분 규칙 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 포트폴리오 항목 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 포트폴리오 항목에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 포트폴리오 항목 구분 근거 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 FAQ 답변 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 FAQ 답변에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 질문 식별 근거 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 학력 항목 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 학력 항목에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 학력 행 구분 방식 미확인
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 교육 이수 항목 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 교육 이수 항목에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 교육 행 구분 방식 미확인
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 프람피 경력 항목 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE` · VARIANT · BLOCKED_EXTERNAL

프람피 경력 항목에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 프로필 및 경력 행 구분 방식 미확인
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 뮬 개인레슨 게시글 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/MULE/POST/EXT_MULE_BOARD` · VARIANT · BLOCKED_EXTERNAL

뮬 개인레슨 게시글에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: MULE/POST/EXT_MULE_BOARD

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 게시글 idx 및 URL 관측 보고 있음; 소유/영구성/갱신 동일성 검증 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 뮬 개인레슨 게시판 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/MULE/BOARD/PLATFORM` · VARIANT · BLOCKED_EXTERNAL

뮬 개인레슨 게시판에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: MULE/BOARD/PLATFORM

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 게시판 경로 식별; 게시글 수정/갱신 대상 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 힙합플레이야 홍보 게시글 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD` · VARIANT · BLOCKED_EXTERNAL

힙합플레이야 홍보 게시글에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 게시판 경로와 글 식별값 관측; 소유권·유일성 검증 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 힙합플레이야 홍보 게시판 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/BOARD/PLATFORM` · VARIANT · BLOCKED_EXTERNAL

힙합플레이야 홍보 게시판에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: HIPHOPPLAYA/BOARD/PLATFORM

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 정확 게시판 분류 경로; 글 수정/갱신 대상 금지
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 힙합LE 레슨 장터 게시글 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY` · VARIANT · BLOCKED_EXTERNAL

힙합LE 레슨 장터 게시글에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 공개 상세 경로 식별값 관측; 소유권·영구성 검증 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 힙합LE 레슨 분류 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/HIPHOPLE/CATEGORY/PLATFORM` · VARIANT · BLOCKED_EXTERNAL

힙합LE 레슨 분류에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: HIPHOPLE/CATEGORY/PLATFORM

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 분류 링크 관측; 외부 객체인지 값인지 확인 필요
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 외부 수강 신청 참조값

식별자: `VAL.EXTERNAL_TARGET_REF/VARIABLE/APPLICATION/MANAGED_LISTING` · VARIANT · P2_CONDITIONAL_NOT_ACTIVATED

외부 수강 신청에 대한 정확 외부 식별 참조. 공식 대상 자체나 현재 상태가 아니다.

식별/귀속: 부모 참조값의 정확 플랫폼·유형·계정/부모·공식 키

상위 유형: 외부 관리 대상 참조값 (`VAL.EXTERNAL_TARGET_REF`); 구분: VARIABLE/APPLICATION/MANAGED_LISTING

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 외부 관리 공고와 신청의 공식 관계 미확인
- 공식 부모와 권한 근거 확인 전 실제 접근/쓰기 금지

판정: PARTIAL

### 외부 대상 식별 관측 기록

식별자: `OBJ.TARGET_OBSERVATION` · RECORD · BLOCKED_EXTERNAL

정확 외부 대상의 식별 후보와 관측 시점/근거를 고정한 기록. 공식 동일성 확정과 별개.

식별/귀속: target_observation_id+출처/시점

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 대상 관측 식별값 | F.TARGET_OBSERVATION.id | 정확 관측 기록 | 외부 대상 식별 관측의 고유 식별값 (V.ID.TARGET_OBSERVATION) | 1 |
| 외부 대상 참조 | F.TARGET_OBSERVATION.target | 공식 근거로 확인되는 정확 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 / 불명일 때 부재 허용 |
| 관측 외부 계정 | F.TARGET_OBSERVATION.account | 관측 계정 문맥 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 관측 주소 | F.TARGET_OBSERVATION.url | 관측 경로; 동일성 보장 아님 | 웹 자원 주소 (V.URL) | 0..1 |
| 식별 근거 | F.TARGET_OBSERVATION.evidence | 출처·위치·시점 근거 | 근거 기록 (OBJ.EVIDENCE) | 1..n |
| 관측 시각 | F.TARGET_OBSERVATION.at | 해당 관측 시각 | 시각 (V.TIME) | 1 |

상태: 기록 내용 자체는 불변; 현재 적용·권리·보존은 별도

- 공식 대상 식별 불명과 대상 실제 부재 구별

판정: PARTIAL

### 외부 계정 관리 연결

식별자: `REL.ACCOUNT_LINK` · RELATION · BLOCKED_EXTERNAL

찾아you 서비스 계정과 정확 외부 계정 참조의 관리상 연결. 외부 로그인 상태 및 실제 소유권과 별개.

식별/귀속: link_id+service account+platform+official account key

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.ACCOUNT_LINK.id | 정확 객체 식별값 | 서비스-외부 계정 관리 연결 후보의 고유 식별값 (V.ID.ACCOUNT_LINK) | 1 |
| 서비스 계정 | F.ACCOUNT_LINK.owner | 서비스 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 외부 계정 | F.ACCOUNT_LINK.external | 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 1 |
| 연결 시각 | F.ACCOUNT_LINK.at | 연결 시각 | 시각 (V.TIME) | 1 |

상태: 관계의 연결 존재 여부; 현재 권한 및 세션은 별도 판정

- D10 활성 외부 계정 연결 소유자 제한은 후보, 확정 아님
- 연결 해제는 외부 계정 삭제/세션 폐기와 다른 효과

판정: PARTIAL

### 레슨 외부 관리 연결

식별자: `REL.LESSON_LINK` · RELATION · BLOCKED_EXTERNAL

내부 레슨과 정확 외부 관리 대상 참조의 대응 관계. 같은 레슨에 여러 외부 관리 대상 연결 가능. 외부 효과 수행과 구별.

식별/귀속: link_id+lesson owner/id+external target ref

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 연결 식별값 | F.LESSON_LINK.id | 정확 관리 연결 | 저장 레슨-검증된 외부 모집 대상 내부 연결의 고유 식별값 (V.ID.LESSON_LINK) | 1 |
| 내부 레슨 | F.LESSON_LINK.lesson | 귀속 레슨 | 레슨 (OBJ.LESSON) | 1 |
| 외부 대상 참조값 | F.LESSON_LINK.target | 정확 외부 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 1 |
| 식별 근거 | F.LESSON_LINK.evidence | 동일성 및 연결 근거 | 근거 기록 (OBJ.EVIDENCE) | 1..n |
| 연결 시각 | F.LESSON_LINK.at | 연결 생성 시각 | 시각 (V.TIME) | 1 |

상태: 관계 존재로 표현. 외부 실제 상태는 별도

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 연결 레슨 | OBJ.LESSON | 레슨은 0..n개의 관리 연결을 가질 수 있음 | 1 |
| 연결 외부 대상 | VAL.EXTERNAL_TARGET_REF | 각 연결의 정확 외부 참조 | 1 |

| 연결 동작 후보 | 효과 |
| --- | --- |
| OP.CREATE | 정확 연결 생성 |
| OP.READ | 현재 관리 연결 조회 |
| OP.REMOVE | 내부 연결 제거; 외부 삭제 아님 |

- 공유 프로필 영향 범위는 별도 검증
- 동일 레슨과 정확 외부 관리 대상 1:N 유지
- 공식 권한 근거 불명인 상태에서 외부 실행 불가

판정: PARTIAL · 미정의 참조: OP.CREATE, OP.READ, OP.REMOVE

### 외부 공식 인증 시도

식별자: `CTX.EXTERNAL_AUTH` · OCCURRENCE · MOCK_ONLY_EXTERNAL

사용자가 공식 외부 인증 경로에서 직접 수행하는 특정 인증 시도. 찾아you 자체 인증과 구분.

식별/귀속: owner+platform+job+attempt_id+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 인증 시도 식별값 | F.EXTERNAL_AUTH.id | 정확 인증 시도 | 외부 공식 인증 시도의 고유 식별값 (V.ID.EXTERNAL_AUTH) | 1 |
| 서비스 계정 | F.EXTERNAL_AUTH.owner | 정확 내부 소유자 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 외부 플랫폼 | F.EXTERNAL_AUTH.platform | 인증 대상 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 업무 참조 | F.EXTERNAL_AUTH.job | 정확 목적 업무 | 미정의 참조 (OBJ.JOB) | 1 |
| 인증 세대 | F.EXTERNAL_AUTH.generation | 정확 인증 세대 | 처리 세대 (V.GENERATION) | 1 |
| 예상 외부 계정 | F.EXTERNAL_AUTH.expected_account | 이미 알려진 계정이 있는 경우 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 인증 시도 단계 | F.EXTERNAL_AUTH.phase | 시도 단계 | 인증 시도 단계 (ST.AUTH_ATTEMPT_PHASE) | 1 |
| 시작 시각 | F.EXTERNAL_AUTH.started_at | 정확 시도 시작 | 시각 (V.TIME) | 1 |
| 만료 시각 | F.EXTERNAL_AUTH.expires_at | 정확 만료 시각 | 시각 (V.TIME) | 1 |
| 인증 결과값 | F.EXTERNAL_AUTH.result | 공식 근거에 따른 결과 | 인증 결과값 (VAL.AUTH_RESULT) | 0..1 |

상태: 인증 시도 단계 (ST.AUTH_ATTEMPT_PHASE)

- 외부 비밀번호·OTP·본인인증 입력 원문 수집/저장 금지
- 사용자 직접 인증과 시스템 권한 확인 구별

판정: PARTIAL · 미정의 참조: OBJ.JOB

### 업무 한정 외부 인증 세션

식별자: `CTX.EXTERNAL_SESSION` · RESOURCE · MOCK_ONLY_EXTERNAL

정확 외부 계정·업무·세대에 한정된 임시 접근 자원. 외부 로그인 결과나 현재 권한과 별개.

식별/귀속: owner+platform+account+job+session id+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 외부 세션 식별값 | F.EXTERNAL_SESSION.id | 정확 임시 자원 | 일회 업무용 외부 인증 세션의 고유 식별값 (V.ID.EXTERNAL_SESSION) | 1 |
| 서비스 계정 | F.EXTERNAL_SESSION.owner | 정확 소유자 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 외부 계정 참조 | F.EXTERNAL_SESSION.account | 검증된 정확 외부 계정 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 1 |
| 외부 인증 시도 | F.EXTERNAL_SESSION.attempt | 정확 공식 인증 시도 | 외부 공식 인증 시도 (CTX.EXTERNAL_AUTH) | 1 |
| 업무 참조 | F.EXTERNAL_SESSION.job | 목적 업무 | 미정의 참조 (OBJ.JOB) | 1 |
| 세션 세대 | F.EXTERNAL_SESSION.generation | 정확 접근 세대 | 처리 세대 (V.GENERATION) | 1 |
| 세션 접근 부여 상태 | F.EXTERNAL_SESSION.state | 접근 자원 상태 | 세션 접근 부여 상태 (ST.SESSION_GRANT) | 1 |
| 발급 시각 | F.EXTERNAL_SESSION.issued_at | 접근 자원 발급 | 시각 (V.TIME) | 1 |
| 만료 시각 | F.EXTERNAL_SESSION.expires_at | 접근 유효 기한 | 시각 (V.TIME) | 1 |

상태: 세션 접근 부여 상태 (ST.SESSION_GRANT)

- 업무 종료 뒤 차단/폐기 확인 의무; 유지 기능 P2 미활성
- 세션 비밀 로그·영구 보존 금지
- 다른 owner/account/job/generation으로 이전 금지

판정: PARTIAL · 미정의 참조: OBJ.JOB

### 외부 접근 처리 단계

식별자: `ST.EXTERNAL_ACCESS_PHASE` · STATE_AXIS

VERIFIED도 개별 동작의 실행 허용과 다름. 잘못된 owner/account/generation, 만료, 종료, 권한 상실이면 차단. 차단 후 동일 문맥 재활성화 금지. 실제 비밀값 수집 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사용자 직접 인증 | ST.EXTERNAL_ACCESS_PHASE.HUMAN | 사용자 직접 외부 공식 인증 수행 구간 |
| 접근 문맥 검증 중 | ST.EXTERNAL_ACCESS_PHASE.VERIFYING | 공식 인증 완료 후 정확 계정/세대/목적/범위 확인 중 |
| 접근 문맥 검증 완료 | ST.EXTERNAL_ACCESS_PHASE.VERIFIED | 정확 문맥과 허용 범위 검증 완료 |
| 접근 차단 | ST.EXTERNAL_ACCESS_PHASE.BLOCKED | 문맥 접근 차단 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| HUMAN | VERIFYING | 직접 공식 인증 후 정확 문맥 검증 개시 |
| VERIFYING | VERIFIED | owner/account/job/generation/scope/만료 검증 |
| HUMAN,VERIFYING,VERIFIED | BLOCKED | 종료·오류·권한 상실·불일치/만료로 접근 차단 |

- VERIFIED도 개별 동작의 실행 허용과 다름. 잘못된 owner/account/generation, 만료, 종료, 권한 상실이면 차단. 차단 후 동일 문맥 재활성화 금지. 실제 비밀값 수집 금지.

판정: PARTIAL

### 외부 접근 처리 발생

식별자: `CTX.EXTERNAL_ACCESS` · OCCURRENCE · MOCK_ONLY_EXTERNAL

사용자 직접 인증, 정확 외부 계정 및 권한 범위 확인, 접근 차단을 구별하는 특정 업무 접근 문맥.

식별/귀속: owner+platform+account or slot+job+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 서비스 계정 | F.EXTERNAL_ACCESS.owner | 내부 소유자 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 외부 플랫폼 | F.EXTERNAL_ACCESS.platform | 정확 플랫폼 | 외부 플랫폼 (E.PLATFORM) | 1 |
| 예상/확인 외부 계정 참조 | F.EXTERNAL_ACCESS.account | 정확 외부 계정 참조; 확인 전 부재 가능 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 업무 참조 | F.EXTERNAL_ACCESS.job | 정확 업무 | 미정의 참조 (OBJ.JOB) | 1 |
| 접근 세대 | F.EXTERNAL_ACCESS.generation | 정확 세대 | 처리 세대 (V.GENERATION) | 1 |
| 권한 범위값 | F.EXTERNAL_ACCESS.scope | 업무 목적 한정 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 만료 시각 | F.EXTERNAL_ACCESS.expiry | 정확 접근 유효 기간 | 시각 (V.TIME) | 1 |
| 권한 근거 | F.EXTERNAL_ACCESS.evidence | 공식 확인 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 외부 접근 처리 단계 | F.EXTERNAL_ACCESS.phase | 현재 처리 단계 | 외부 접근 처리 단계 (ST.EXTERNAL_ACCESS_PHASE) | 1 |

상태: 외부 접근 처리 단계 (ST.EXTERNAL_ACCESS_PHASE)

- 계정 불일치/만료/종료에서 차단
- 접근 검증 완료와 실제 외부 쓰기 허용 별개

판정: PARTIAL · 미정의 참조: OBJ.JOB

### 원격 화면 접근 증표 상태

식별자: `ST.VIEWER_GRANT_LIFECYCLE` · STATE_AXIS

만료는 TIME_VALIDITY로 별도 판정. URL·로그·영구 저장에 증표 노출 금지, 메모리 전달, same-origin, owner/generation/expiry/single-use 확인. 소비 증표로 재접속 금지. 새 증표 발급은 동일 문맥 허용 조건 별도 검사.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 발급됨 | ST.VIEWER_GRANT_LIFECYCLE.ISSUED | 정확 owner/세대/목적에 일회 접근 증표 발급 |
| 일회 사용 완료 | ST.VIEWER_GRANT_LIFECYCLE.CONSUMED | 해당 증표 원자적 1회 사용 완료 |
| 철회됨 | ST.VIEWER_GRANT_LIFECYCLE.REVOKED | 미사용 증표 무효화 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| ISSUED | CONSUMED | 정확 owner·generation·purpose·expiry 검증 및 원자적 1회 소비 |
| ISSUED | REVOKED | 미사용 증표 접근 무효화 |

- 만료는 TIME_VALIDITY로 별도 판정. URL·로그·영구 저장에 증표 노출 금지, 메모리 전달, same-origin, owner/generation/expiry/single-use 확인. 소비 증표로 재접속 금지. 새 증표 발급은 동일 문맥 허용 조건 별도 검사.

판정: PARTIAL

### 원격 화면 접근 증표

식별자: `CTX.VIEWER_GRANT` · RESOURCE · MOCK_ONLY_EXTERNAL

정확 사용자·접근 세대·목적에 한정된 일회용 원격 화면 접근 부여 자원. 세션 자체와 별개.

식별/귀속: owner+grant_id+access generation+purpose

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 서비스 계정 | F.VIEWER_GRANT.owner | 정확 소유자 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 화면 접근 증표 식별값 | F.VIEWER_GRANT.id | 정확 접근 부여 자원 | 화면 접근 증표 식별값 (V.VIEWER_GRANT_ID) | 1 |
| 외부 접근 처리 발생 | F.VIEWER_GRANT.access | 정확 접근 문맥 | 외부 접근 처리 발생 (CTX.EXTERNAL_ACCESS) | 1 |
| 접근 세대 | F.VIEWER_GRANT.generation | 접근 세대 | 처리 세대 (V.GENERATION) | 1 |
| 사용 목적 | F.VIEWER_GRANT.purpose | 허용된 목적 | 자료 이용 목적 (E.PURPOSE) | 1 |
| 만료 시각 | F.VIEWER_GRANT.expiry | 만료 | 시각 (V.TIME) | 1 |
| 원격 화면 접근 증표 상태 | F.VIEWER_GRANT.state | 일회 소비/철회 상태 | 원격 화면 접근 증표 상태 (ST.VIEWER_GRANT_LIFECYCLE) | 1 |

상태: 원격 화면 접근 증표 상태 (ST.VIEWER_GRANT_LIFECYCLE)

- URL·로그에 증표 원문 노출 금지, 메모리 전달, same-origin
- owner/generation/expiry/single-use 검증 및 원자 소비
- finish 이후 입력 차단은 서버 상태와 연동

판정: PARTIAL

### 근거 유형

식별자: `E.EVIDENCE` · ENUM

근거 유형

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사용자 제공 | E.EVIDENCE.USER | 사용자 제공 |
| 추출 | E.EVIDENCE.EXTRACTION | 추출 |
| 공식 규칙 | E.EVIDENCE.OFFICIAL_RULE | 공식 규칙 |
| 조사 주장 | E.EVIDENCE.RESEARCH_CLAIM | 조사 주장 |
| 식별 관측 | E.EVIDENCE.IDENTITY | 식별 관측 |
| 권한 검증 | E.EVIDENCE.PERMISSION | 권한 검증 |
| 외부 응답 | E.EVIDENCE.EXTERNAL_RESPONSE | 외부 응답 |
| 독립 재조회 | E.EVIDENCE.INDEPENDENT_READBACK | 독립 재조회 |
| 내부 처리 | E.EVIDENCE.INTERNAL_RECEIPT | 내부 처리 |
| 세션 정리 | E.EVIDENCE.SESSION | 세션 정리 |
| 운영 기록 | E.EVIDENCE.OPERATIONS | 운영 기록 |

판정: PARTIAL

### 자료 이용 목적

식별자: `E.PURPOSE` · ENUM

자료 이용 목적

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 대표 이미지 | E.PURPOSE.COVER | 대표 이미지 |
| 프로필 이미지 | E.PURPOSE.PROFILE | 프로필 이미지 |
| 본문 자료 | E.PURPOSE.BODY | 본문 자료 |
| 포트폴리오 | E.PURPOSE.PORTFOLIO | 포트폴리오 |
| 커리큘럼 자료 | E.PURPOSE.CURRICULUM | 커리큘럼 자료 |
| 추출 원문 | E.PURPOSE.SOURCE | 추출 원문 |
| 레슨 영상 | E.PURPOSE.VIDEO | 레슨 영상 |
| 레슨 음원 | E.PURPOSE.AUDIO | 레슨 음원 |

판정: PARTIAL

### 자료 권리 진술

식별자: `E.RIGHTS` · ENUM

자료 권리 진술

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사용 권한 보유 진술 | E.RIGHTS.PERMITTED | 사용 권한 보유 진술 |
| 불허 | E.RIGHTS.DENIED | 불허 |
| 근거 불명 | E.RIGHTS.UNKNOWN | 근거 불명 |

판정: PARTIAL

### 자료 공개 범위

식별자: `E.DISCLOSURE` · ENUM

자료 공개 범위

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 서비스 내부 이용 | E.DISCLOSURE.PRIVATE | 서비스 내부 이용 |
| 승인된 플랫폼 필드 | E.DISCLOSURE.TARGET_PLATFORM | 승인된 플랫폼 필드 |
| 승인 모집 내용 공개 | E.DISCLOSURE.PUBLIC_RECRUITMENT | 승인 모집 내용 공개 |

판정: PARTIAL

### 서비스 인증 목적

식별자: `E.AUTH_PURPOSE` · ENUM

서비스 인증 목적

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 가입 | E.AUTH_PURPOSE.SIGNUP | 가입 |
| 로그인 | E.AUTH_PURPOSE.LOGIN | 로그인 |
| 복구 | E.AUTH_PURPOSE.RECOVERY | 복구 |

판정: PARTIAL

### 서비스 인증 방식 후보

식별자: `E.AUTH_METHOD` · ENUM

서비스 인증 방식 후보

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 아이디/비밀번호 | E.AUTH_METHOD.PASSWORD | 아이디/비밀번호 |
| 일회 코드 | E.AUTH_METHOD.OTP | 일회 코드 |
| 공식 인증 연계 | E.AUTH_METHOD.FEDERATED | 공식 인증 연계 |

판정: PARTIAL

### 승인 또는 동의 결정

식별자: `E.CHOICE` · ENUM

승인 또는 동의 결정

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 명시 승인 | E.CHOICE.ACCEPT | 명시 승인 |
| 명시 거절 | E.CHOICE.REJECT | 명시 거절 |

판정: PARTIAL

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 화면 접근 증표 식별값 | V.VIEWER_GRANT_ID | 원격 화면 접근의 정확 일회 자원 식별자. 원문 토큰이나 URL 아님. | opaque-id | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |
| 제공 파일 이름; 파일 동일성 자체 아님 | V.FILE_NAME | 제공 파일 이름; 파일 동일성 자체 아님 | nonempty-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 파일 내용 바이트 | V.BINARY | 파일 내용 바이트 | bytes | 값 형식과 의미 적용; 정책 제약 별도 |
| 파일 내용 미디어 형식 | V.MIME | 파일 내용 미디어 형식 | mime-type | 값 형식과 의미 적용; 정책 제약 별도 |
| 파일 바이트 수 | V.BYTE_COUNT | 파일 바이트 수 | nonnegative-integer | 값 형식과 의미 적용; 정책 제약 별도 |
| 근거 기록의 고유 식별값 | V.ID.EVIDENCE | 근거 기록의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 근거 출처 식별값 | V.SOURCE_KEY | 근거 출처 식별값 | opaque-id | 값 형식과 의미 적용; 정책 제약 별도 |
| 검토 가능한 근거 위치; 비밀 제외 | V.LOCATOR | 검토 가능한 근거 위치; 비밀 제외 | unicode-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 근거 자료 내 위치 | V.SOURCE_POSITION | 근거 자료 내 위치 | unicode-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 지정 알고리즘으로 계산한 내용 해시 | V.DIGEST | 지정 알고리즘으로 계산한 내용 해시 | opaque-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 해시 알고리즘 이름 | V.HASH_ALGORITHM | 해시 알고리즘 이름 | nonempty-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 일반 문자열 | V.TEXT | 일반 문자열 | unicode-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 플랫폼 내 공식 필드 식별값 후보 | V.NATIVE_FIELD_KEY | 플랫폼 내 공식 필드 식별값 후보 | opaque-id | 값 형식과 의미 적용; 정책 제약 별도 |
| 목록 내 순번 | V.POSITION | 목록 내 순번 | nonnegative-integer | 값 형식과 의미 적용; 정책 제약 별도 |
| 정확 요청·결정 사유 | V.REASON | 정확 요청·결정 사유 | unicode-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 서비스 계정의 고유 식별값 | V.ID.ACCOUNT | 서비스 계정의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 인증 이전 서비스 접속 문맥의 고유 식별값 | V.ID.VISIT | 인증 이전 서비스 접속 문맥의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 자체 서비스 로그인 아이디; 계정 ID와 다름 | V.SERVICE_LOGIN_NAME | 자체 서비스 로그인 아이디; 계정 ID와 다름 | nonempty-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 자체 서비스 인증용 원문 비밀번호; 저장·로그 금지 | V.SERVICE_PASSWORD | 자체 서비스 인증용 원문 비밀번호; 저장·로그 금지 | secret-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 아이디 및 비밀번호 검증자 연결 후보의 고유 식별값 | V.ID.PASSWORD_BINDING | 아이디 및 비밀번호 검증자 연결 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 비밀번호 일치 여부 검증 자료; 원문 비밀번호 아님 | V.PASSWORD_VERIFIER | 비밀번호 일치 여부 검증 자료; 원문 비밀번호 아님 | secret-opaque | 값 형식과 의미 적용; 정책 제약 별도 |
| 공식 인증 주체-계정 연결 후보의 고유 식별값 | V.ID.PROVIDER_BINDING | 공식 인증 주체-계정 연결 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 인증 제공자 식별값 | V.AUTH_PROVIDER_KEY | 인증 제공자 식별값 | opaque-id | 값 형식과 의미 적용; 정책 제약 별도 |
| 해당 제공자 내 인증 주체 식별값 | V.AUTH_SUBJECT_KEY | 해당 제공자 내 인증 주체 식별값 | opaque-id | 값 형식과 의미 적용; 정책 제약 별도 |
| 서비스 인증 시도의 고유 식별값 | V.ID.AUTH_ATTEMPT | 서비스 인증 시도의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 로그인 세션의 고유 식별값 | V.ID.SESSION | 서비스 로그인 세션의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 공식 인증 뒤 관측한 외부 계정 식별값; 로그인 아이디 아님 | V.EXTERNAL_ACCOUNT_KEY | 공식 인증 뒤 관측한 외부 계정 식별값; 로그인 아이디 아님 | opaque-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 플랫폼 고유 후보 유형 ID | V.NATIVE_TYPE_KEY | 플랫폼 고유 후보 유형 ID | registry-id | 값 형식과 의미 적용; 정책 제약 별도 |
| 외부 객체 식별값 후보; 타입·계정·근거와 결합 | V.EXTERNAL_KEY | 외부 객체 식별값 후보; 타입·계정·근거와 결합 | opaque-text | 값 형식과 의미 적용; 정책 제약 별도 |
| 외부 대상 식별 관측의 고유 식별값 | V.ID.TARGET_OBSERVATION | 외부 대상 식별 관측의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스-외부 계정 관리 연결 후보의 고유 식별값 | V.ID.ACCOUNT_LINK | 서비스-외부 계정 관리 연결 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 저장 레슨-검증된 외부 모집 대상 내부 연결의 고유 식별값 | V.ID.LESSON_LINK | 저장 레슨-검증된 외부 모집 대상 내부 연결의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 공식 인증 시도의 고유 식별값 | V.ID.EXTERNAL_AUTH | 외부 공식 인증 시도의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 일회 업무용 외부 인증 세션의 고유 식별값 | V.ID.EXTERNAL_SESSION | 일회 업무용 외부 인증 세션의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |

## 관련 검증

공통 검증 및 남은 의존 항목은 [정형 원장](./term-closure-batch-02-04.json) 참조.
