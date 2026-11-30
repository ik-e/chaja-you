# 세부 용어 정의 3차 — 주체·계정·인증·권한

한글 용어 중심의 정의 후보. 신규 식별자·상태 전이·조건은 정본 확정 전이며 외부 실행 승인 아님. 관련 타입은 다른 세부 묶음과 동일 식별자로 연결. 전체 의미 검증 미완료.

### 사용자

식별자: `S.HUMAN` · SUBJECT

실제 동작을 직접 수행한 사람 한 명. 비인증 접속자, 강사, 운영 담당자, 권리 행사자 등은 역할·상태·관계이지 독립 주체 유형이 아니다.

식별/귀속: 행위자 자체의 자연인 식별은 서비스가 별도로 증명할 수 있는 범위로 제한. 실행 시 해당 상호작용/행위 문맥의 참조 및 관측 가능한 근거로 바인딩. 계정, 세션, 접속 ID는 그 문맥의 식별자이지 자연인 ID가 아님.

상태: 사람 자체의 상태로 계정·역할·인증을 혼합하지 않음

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 역할 관계 | REL.ROLE_ASSIGNMENT | 행위 문맥에서의 업무 역할 | 0..n |

- 계정/세션은 자연인 ID가 아님
- 강사·운영 담당자·권리 행사자는 별도 주체 종류 아님

판정: PARTIAL

### 시스템

식별자: `S.SYSTEM` · SUBJECT

정확한 논리 실행 주체. 찾아you 또는 외부 시스템의 동작을 수행한다.

식별/귀속: 실행 주체 종류+정확 서비스/행위 문맥

상태: 시스템 종류와 각 실행 문맥의 상태를 구별

- 에이전트·내부 모듈은 찾아you 내부 구성 요소; 새 실제 주체 아님

판정: PARTIAL

### 찾아you 시스템

식별자: `SYS.CHAJAYOU` · VARIANT

서비스의 논리 실행 주체

식별/귀속: S.SYSTEM의 실행 종류 및 정확 시스템/행위 문맥

상위 유형: 시스템 (`S.SYSTEM`); 구분: 정확 하위 유형

상태: 동작 발생 및 권한 판정은 별도

판정: PARTIAL

### 외부 플랫폼 시스템

식별자: `SYS.EXTERNAL_PLATFORM` · VARIANT

정확 외부 플랫폼의 논리 실행 주체. 외부 공식 경로/권한은 별도 확인

식별/귀속: S.SYSTEM의 실행 종류 및 정확 시스템/행위 문맥

상위 유형: 시스템 (`S.SYSTEM`); 구분: 정확 하위 유형

상태: 동작 발생 및 권한 판정은 별도

판정: PARTIAL

### 계정 생명주기

식별자: `ST.ACCOUNT_LIFECYCLE` · STATE_AXIS

접근 제한 여부는 별도; CLOSED가 물리 삭제 완료를 의미하지 않음; 계정 ID 재할당 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 관리 중 | ST.ACCOUNT_LIFECYCLE.OPEN | 관리 중인 계정 |
| 삭제 처리 중 | ST.ACCOUNT_LIFECYCLE.DELETION_PENDING | 계정 종료/삭제 권리 요청 처리 중 |
| 관리 종료 | ST.ACCOUNT_LIFECYCLE.CLOSED | 서비스 계정 사용 종료 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| OPEN | DELETION_PENDING | 정확 권리 요청 접수·삭제 제한 적용 |
| DELETION_PENDING | OPEN | 삭제 요청 불인정/정당한 종료 처리 불성립 및 종료 효과 없음 확인 |
| DELETION_PENDING | CLOSED | 계정 관리 종료 확인; 실제 물리 삭제와 별도 |

- 접근 제한 여부는 별도; CLOSED가 물리 삭제 완료를 의미하지 않음; 계정 ID 재할당 금지.

판정: PARTIAL

### 계정 접근 제한 상태

식별자: `ST.ACCOUNT_ACCESS_POLICY` · STATE_AXIS

계정이 ENABLED여도 인증·대상 권한이 필요; 종료/삭제 처리 제한은 별도 결합. CLOSED에 접근 허용 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 잠금 없음 | ST.ACCOUNT_ACCESS_POLICY.ENABLED | 계정 자체에 별도 접근 잠금 없음 |
| 접근 잠김 | ST.ACCOUNT_ACCESS_POLICY.LOCKED | 계정 정책에 의해 접근 잠금 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| ENABLED | LOCKED | 정당한 계정 접근 제한 근거 |
| LOCKED | ENABLED | 제한 해제 권한과 근거; CLOSED 계정 접근 불허 |

- 계정이 ENABLED여도 인증·대상 권한이 필요; 종료/삭제 처리 제한은 별도 결합. CLOSED에 접근 허용 금지.

판정: PARTIAL

### 서비스 계정

식별자: `OBJ.ACCOUNT` · ENTITY

찾아you 내부 데이터의 소유와 권한 귀속 단위. 실제 사람, 인증 수단, 세션과 구별.

식별/귀속: 계정 식별값; 재할당 금지

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 계정 식별값 | F.ACCOUNT.id | 계정의 내부 동일성 | 서비스 계정의 고유 식별값 (V.ID.ACCOUNT) | 1 |
| 계정 생성 시각 | F.ACCOUNT.created_at | 가입 확정 시각 | 시각 (V.TIME) | 1 |
| 계정 생명주기 | F.ACCOUNT.lifecycle | 계정 관리 수명 | 계정 생명주기 (ST.ACCOUNT_LIFECYCLE) | 1 |
| 계정 접근 제한 상태 | F.ACCOUNT.access_policy | 계정 자체 잠금 여부 | 계정 접근 제한 상태 (ST.ACCOUNT_ACCESS_POLICY) | 1 |

상태: 계정 생명주기 (ST.ACCOUNT_LIFECYCLE), 계정 접근 제한 상태 (ST.ACCOUNT_ACCESS_POLICY)

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 소유 관계 | REL.OWNER | 내부 레슨·자료 등 소유 귀속 | 0..n |
| 인증 수단 연결 | REL.PASSWORD_BINDING | 조건부 비밀번호 인증 연결 | 0..n |
| 외부 인증 공급자 연결 | REL.PROVIDER_BINDING | 조건부 공식 인증 연결 | 0..n |
| 외부 계정 연결 | REL.ACCOUNT_LINK | 외부 계정과 내부 관리 연결 | 0..n |

| 연결 동작 후보 | 효과 |
| --- | --- |
| OP.CREATE | 가입 검증 뒤 계정 생성 |
| OP.READ | 권한에 따라 계정 조회 |
| OP.CHANGE | 계정 접근 제한 또는 관리 종료 전이 |

- 잠금 없음은 인증 성공/대상 권한 보장 아님
- 계정 종료는 물리 삭제 완료 아님
- 계정 식별값은 자연인 식별값 아님

판정: PARTIAL · 미정의 참조: OP.CREATE, OP.READ, OP.CHANGE

### 소유 관계

식별자: `REL.OWNER` · RELATION

정확 계정에 내부 관리 대상의 소유가 귀속되는 관계 사실. 현재 권한 판정과 별개.

식별/귀속: account+정확 대상 유형/ID

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 소유 계정 | F.OWNER.account | 내부 귀속 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 소유 대상 참조 | F.OWNER.target | 정확 내부 관리 대상 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |

상태: 관계의 존재 및 유효 여부는 대상/계정에 따라 확인

- 대상별 소유 계정 하나
- 외부 실제 소유권을 내부 소유 관계로 추정 금지
- 소유 관계가 모든 동작의 권한을 의미하지 않음

판정: PARTIAL

### 역할 관계

식별자: `REL.ROLE_ASSIGNMENT` · RELATION

실제 주체와 정확 대상 사이의 업무 역할 관계. 역할과 권한, 인증 성공을 동일시하지 않음.

식별/귀속: actor+target+role+scope; 독립 참조가 필요할 때 배정 참조

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 역할 주체 | F.ROLE_ASSIGNMENT.actor | 정확 실제 행위자 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 역할 대상 | F.ROLE_ASSIGNMENT.target | 정확 대상 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 업무 역할 구분값 | F.ROLE_ASSIGNMENT.role | 해당 문맥의 역할 | 업무 역할 구분값 (V.ROLE_KEY) | 1 |
| 역할 범위 | F.ROLE_ASSIGNMENT.scope | 업무 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 관계 존재 사실 및 현재 권한 판정 구별

- 사용자 유형을 역할별로 증식시키지 않음
- 구체 역할/권한 조합 정책 미확정

판정: PARTIAL

### 접속 생명주기

식별자: `ST.VISIT_LIFECYCLE` · STATE_AXIS

인증 결과 및 자연인 동일성과 별개; 종료된 문맥 재개 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 열림 | ST.VISIT_LIFECYCLE.OPEN | 현재 종료되지 않은 접속 문맥 |
| 종료 | ST.VISIT_LIFECYCLE.CLOSED | 종료·만료된 접속 문맥 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| OPEN | CLOSED | 접속 종료 또는 만료 근거 |

- 인증 결과 및 자연인 동일성과 별개; 종료된 문맥 재개 금지.

판정: PARTIAL

### 서비스 접속 발생

식별자: `CTX.VISIT` · OCCURRENCE

로그인 여부와 무관한 특정 서비스 접속 문맥. 계정·자연인·세션과 구별.

식별/귀속: visit_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 접속 식별값 | F.VISIT.id | 정확 접속 문맥 | 인증 이전 서비스 접속 문맥의 고유 식별값 (V.ID.VISIT) | 1 |
| 접속 시작 시각 | F.VISIT.started_at | 시작 시각 | 시각 (V.TIME) | 1 |
| 접속 생명주기 | F.VISIT.state | 접속 종료 여부 | 접속 생명주기 (ST.VISIT_LIFECYCLE) | 1 |

상태: 접속 생명주기 (ST.VISIT_LIFECYCLE)

- 접속 종료와 로그아웃은 다른 효과
- 종료 접속을 재활성화하지 않음

판정: PARTIAL

### 인증 수단 연결 상태

식별자: `ST.CREDENTIAL_BINDING` · STATE_AXIS

인증 방식 미채택 상태; 비밀번호 원문 저장 금지. 교체 시 새 유효 연결, 기존 연결 재사용 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 유효 연결 | ST.CREDENTIAL_BINDING.BOUND | 채택된 방식의 유효 연결 |
| 연결 무효 | ST.CREDENTIAL_BINDING.REVOKED | 연결 무효화 또는 교체 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| BOUND | REVOKED | 철회/교체/무효 확인; 조건부 인증 방식 |

- 인증 방식 미채택 상태; 비밀번호 원문 저장 금지. 교체 시 새 유효 연결, 기존 연결 재사용 금지.

판정: PARTIAL

### 서비스 로그인 입력값

식별자: `VAL.SERVICE_PASSWORD_CREDENTIAL` · COMPOSITE_VALUE · CONDITIONAL

자체 비밀번호 방식이 채택된 경우의 로그인 아이디·비밀번호 입력. 외부 플랫폼 자격증명과 구별.

식별/귀속: 정확 서비스 인증 시도의 일시 입력 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 로그인 아이디 | F.SERVICE_PASSWORD_CREDENTIAL.login_name | 로그인 아이디 | 자체 서비스 로그인 아이디; 계정 ID와 다름 (V.SERVICE_LOGIN_NAME) | 1 |
| 비밀번호 | F.SERVICE_PASSWORD_CREDENTIAL.password | 비밀번호 | 자체 서비스 인증용 원문 비밀번호; 저장·로그 금지 (V.SERVICE_PASSWORD) | 1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 비밀번호 원문 보존·로그 금지
- 성공·실패·불명 모두 사용 종료 후 비밀값 폐기
- 외부 플랫폼 공식 인증 입력은 찾아you가 수집하지 않음

판정: PARTIAL

### 비밀번호 인증 수단 연결

식별자: `REL.PASSWORD_BINDING` · RELATION · CONDITIONAL

조건부 자체 인증 방식에서 계정에 로그인 아이디와 검증자 참조를 연결하는 관계. 원문 비밀번호를 연결하지 않음.

식별/귀속: binding_id+account+PASSWORD

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.PASSWORD_BINDING.id | 정확 객체 식별값 | 아이디 및 비밀번호 검증자 연결 후보의 고유 식별값 (V.ID.PASSWORD_BINDING) | 1 |
| 귀속 계정 | F.PASSWORD_BINDING.account | 귀속 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 로그인 아이디 | F.PASSWORD_BINDING.login_name | 로그인 아이디 | 자체 서비스 로그인 아이디; 계정 ID와 다름 (V.SERVICE_LOGIN_NAME) | 1 |
| 검증자 | F.PASSWORD_BINDING.verifier | 검증자 | 비밀번호 일치 여부 검증 자료; 원문 비밀번호 아님 (V.PASSWORD_VERIFIER) | 1 |
| 인증 수단 연결 상태 | F.PASSWORD_BINDING.state | 연결 유효 상태 | 인증 수단 연결 상태 (ST.CREDENTIAL_BINDING) | 1 |

상태: 인증 수단 연결 상태 (ST.CREDENTIAL_BINDING)

- 원문 비밀번호 보관 금지
- 교체는 새로운 유효 연결; 철회 연결 재사용 금지

판정: PARTIAL

### 공식 인증 공급자 연결

식별자: `REL.PROVIDER_BINDING` · RELATION · CONDITIONAL

조건부 공식 인증 공급자의 정확 주체 식별값과 찾아you 계정 사이의 인증 연결.

식별/귀속: binding_id+account+provider+provider subject

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.PROVIDER_BINDING.id | 정확 객체 식별값 | 공식 인증 주체-계정 연결 후보의 고유 식별값 (V.ID.PROVIDER_BINDING) | 1 |
| 계정 | F.PROVIDER_BINDING.account | 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 공급자 | F.PROVIDER_BINDING.provider | 공급자 | 인증 제공자 식별값 (V.AUTH_PROVIDER_KEY) | 1 |
| 공급자 주체 | F.PROVIDER_BINDING.subject | 공급자 주체 | 해당 제공자 내 인증 주체 식별값 (V.AUTH_SUBJECT_KEY) | 1 |
| 인증 수단 연결 상태 | F.PROVIDER_BINDING.state | 연결 유효 상태 | 인증 수단 연결 상태 (ST.CREDENTIAL_BINDING) | 1 |

상태: 인증 수단 연결 상태 (ST.CREDENTIAL_BINDING)

- 공급자 ID와 자연인·내부 계정 ID 동일시 금지
- 방식 채택 및 공식 검증 근거 별도

판정: PARTIAL

### 인증 시도 단계

식별자: `ST.AUTH_ATTEMPT_PHASE` · STATE_AXIS

R2의 시도 단계와 결과값 분리. 종료가 성공 또는 접근 허용을 함의하지 않음.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 인증 시도 시작 | ST.AUTH_ATTEMPT_PHASE.STARTED | 정확 인증 시도가 시작됨 |
| 추가 인증 필요 | ST.AUTH_ATTEMPT_PHASE.CHALLENGE_REQUIRED | 공식 추가 인증 입력이 필요함 |
| 인증 시도 종료 | ST.AUTH_ATTEMPT_PHASE.ENDED | 해당 시도 종료; 인증 성공/실패 등의 결과값 별도 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| STARTED | CHALLENGE_REQUIRED | 정확 추가 인증 요구 확인 |
| CHALLENGE_REQUIRED | CHALLENGE_REQUIRED | 정확 공식 challenge 갱신 |
| STARTED,CHALLENGE_REQUIRED | ENDED | 해당 인증 시도 처리 종료; 정확 결과와 근거 별도 |

- R2의 시도 단계와 결과값 분리. 종료가 성공 또는 접근 허용을 함의하지 않음.

판정: PARTIAL

### 인증 결과 구분

식별자: `E.AUTH_OUTCOME` · ENUM

정확 인증 시도의 확인 결과. 실제 실행 권한 및 시도 단계와 구별.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 인증 성공 확인 | E.AUTH_OUTCOME.VERIFIED | 인증 성공 확인 |
| 인증 실패 확인 | E.AUTH_OUTCOME.REJECTED | 인증 실패 확인 |
| 인증 시도 취소 확인 | E.AUTH_OUTCOME.CANCELED | 인증 시도 취소 확인 |
| 인증 시도 만료 확인 | E.AUTH_OUTCOME.EXPIRED | 인증 시도 만료 확인 |
| 인증 결과 불명 | E.AUTH_OUTCOME.UNKNOWN | 인증 결과 불명 |

판정: PARTIAL

### 인증 결과값

식별자: `VAL.AUTH_RESULT` · COMPOSITE_VALUE

정확 시도 및 세대에서 확인된 인증 결과와 근거. 내/외부 인증 결과의 계정 타입은 각각 구별한다.

식별/귀속: 정확 인증 시도의 결과 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 인증 결과 구분 | F.AUTH_RESULT.outcome | 인증 확인 결과 | 인증 결과 구분 (E.AUTH_OUTCOME) | 1 |
| 검증된 서비스 계정 | F.AUTH_RESULT.internal_account | 자체 인증에서 정확 계정 확인 | 서비스 계정 (OBJ.ACCOUNT) | 0..1 |
| 검증된 외부 계정 | F.AUTH_RESULT.external_account | 외부 인증에서 정확 계정 참조 확인 | 외부 계정 참조값 (VAL.EXTERNAL_ACCOUNT_REF) | 0..1 |
| 인증 근거 | F.AUTH_RESULT.evidence | 비밀 없는 확인 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 결과 사유 | F.AUTH_RESULT.reason | 실패/불명 등 사유 | 정확 요청·결정 사유 (V.REASON) | 0..1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 내부 인증과 외부 인증 계정 참조를 혼합하지 않음
- 성공 결과가 개별 동작 권한을 보장하지 않음
- 공식 근거 부족 시 UNKNOWN 유지

판정: PARTIAL

### 서비스 인증 시도

식별자: `CTX.AUTH_ATTEMPT` · OCCURRENCE

찾아you 자체 계정 가입·로그인·복구 등의 정확 인증 시도. 인증 입력과 세션 발급, 결과 구별.

식별/귀속: realm+attempt_id

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 인증 시도 식별값 | F.AUTH_ATTEMPT.id | 정확 시도 | 서비스 인증 시도의 고유 식별값 (V.ID.AUTH_ATTEMPT) | 1 |
| 접속 발생 | F.AUTH_ATTEMPT.visit | 접속 문맥 | 서비스 접속 발생 (CTX.VISIT) | 1 |
| 인증 목적 | F.AUTH_ATTEMPT.purpose | 시도 목적 | 서비스 인증 목적 (E.AUTH_PURPOSE) | 1 |
| 인증 방식 | F.AUTH_ATTEMPT.method | 채택된 방식 | 서비스 인증 방식 후보 (E.AUTH_METHOD) | 1 |
| 인증 시도 단계 | F.AUTH_ATTEMPT.phase | 처리 수명 | 인증 시도 단계 (ST.AUTH_ATTEMPT_PHASE) | 1 |
| 시작 시각 | F.AUTH_ATTEMPT.started_at | 인증 시작 | 시각 (V.TIME) | 1 |
| 만료 시각 | F.AUTH_ATTEMPT.expires_at | 시도 유효 기간의 종료 시각 | 시각 (V.TIME) | 1 |
| 인증 결과값 | F.AUTH_ATTEMPT.result | 해당 시도 결과 | 인증 결과값 (VAL.AUTH_RESULT) | 0..1 |

상태: 인증 시도 단계 (ST.AUTH_ATTEMPT_PHASE)

- 종료 상태와 결과 인지 구별
- 외부 공식 인증 시도와 동일시 금지

판정: PARTIAL

### 세션 접근 부여 상태

식별자: `ST.SESSION_GRANT` · STATE_AXIS

발급 자체가 모든 권한을 의미하지 않음. 외부 업무는 owner·계정·job·generation·만료·허용 범위 필요; 차단 세션 재활성화 금지.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 접근 부여됨 | ST.SESSION_GRANT.ISSUED | 정확 인증 문맥에 세션 발급 |
| 새 접근 차단됨 | ST.SESSION_GRANT.BLOCKED | 해당 세션의 새 접근 차단 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| ISSUED | BLOCKED | 로그아웃/종료/철회/만료/권한 상실/오류로 접근 차단 |

- 발급 자체가 모든 권한을 의미하지 않음. 외부 업무는 owner·계정·job·generation·만료·허용 범위 필요; 차단 세션 재활성화 금지.

판정: PARTIAL

### 서비스 인증 세션

식별자: `CTX.SESSION` · RESOURCE

자체 인증 이후 정확 계정에 발급된 접근 자원. 현재 권한 판정과 실제 토큰 원문은 별개.

식별/귀속: realm+session_id+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 세션 식별값 | F.SESSION.id | 정확 접근 자원 | 서비스 로그인 세션의 고유 식별값 (V.ID.SESSION) | 1 |
| 인증 계정 | F.SESSION.account | 세션 귀속 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 인증 시도 | F.SESSION.attempt | 정확 자체 인증 시도 | 서비스 인증 시도 (CTX.AUTH_ATTEMPT) | 1 |
| 발급 세대 | F.SESSION.generation | 정확 접근 세대 | 처리 세대 (V.GENERATION) | 1 |
| 세션 접근 부여 상태 | F.SESSION.state | 발급/차단 구분 | 세션 접근 부여 상태 (ST.SESSION_GRANT) | 1 |
| 발급 시각 | F.SESSION.issued_at | 발급 시각 | 시각 (V.TIME) | 1 |
| 만료 시각 | F.SESSION.expires_at | 유효 기간 종료 | 시각 (V.TIME) | 1 |

상태: 세션 접근 부여 상태 (ST.SESSION_GRANT)

- 토큰 원문을 논리 영속 구성으로 강제하지 않음
- 계정·세대·만료·권한 조건 별도 검증
- 차단 세션 재활성화 금지

판정: PARTIAL

### 약관 동의 결정값

식별자: `VAL.TERMS_DECISION_DATA` · COMPOSITE_VALUE

정확 신청 주체의 특정 서비스 약관 버전에 대한 동의/거절 선택값. 계정 생성 또는 법적 효력 판정과 구별.

식별/귀속: 정확 접속/계정·규칙 버전의 결정 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 접속 발생 | F.TERMS_DECISION_DATA.visit | 결정 문맥 | 서비스 접속 발생 (CTX.VISIT) | 1 |
| 약관 규칙 참조 | F.TERMS_DECISION_DATA.rule | 정확 약관 버전 | 미정의 참조 (RULE.RULE) | 1 |
| 동의 결정값 | F.TERMS_DECISION_DATA.decision | 선택 | 승인 또는 동의 결정 (E.CHOICE) | 1 |
| 결정 시각 | F.TERMS_DECISION_DATA.at | 정확 결정 시각 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 동의 여부와 계정 생성은 다른 효과

판정: PARTIAL · 미정의 참조: RULE.RULE

### 인증 권한 범위 관계

식별자: `REL.AUTH_SCOPE` · RELATION

정확 세션·계정·업무에 부여된 접근 범위의 연결 사실. 개별 동작 권한 검증의 입력이지 판정 자체 아님.

식별/귀속: realm+session+generation+account/job+scope

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 인증 세션 참조 | F.AUTH_SCOPE.session | 정확 내부 또는 외부 세션 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 서비스 계정 | F.AUTH_SCOPE.account | 내부 소유 범위 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 권한 범위값 | F.AUTH_SCOPE.scope | 허용 후보 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 정확 범위 관계; 현재 적용은 세션·권한·만료 조건 검증

- 외부 업무 범위는 정확 외부 계정·목표·세대 필요

판정: PARTIAL

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 대상 참조값 | V.TYPED_TARGET_REF | 대상 유형·식별값·필요한 버전/부모/범위를 정확 지정하는 참조. | typed-reference | 허용 대상 집합 및 각 동작의 타입 조합은 G4 전수 확인 |
| 업무 역할 구분값 | V.ROLE_KEY | 실제 행위자와 정확 대상/업무의 역할 관계를 나타내는 코드. | role-code | 강사·운영 담당·권리 대리 등의 정확 허용 코드/조건은 역할 계약 후보; 역할 자체는 주체 아님 |
| 권한 범위값 | V.AUTHORITY_SCOPE | 행위자가 지정 대상·목적·동작에 대해 수행할 수 있는 범위를 나타내는 값. | typed-scope | 대상, 목적, 동작, 계정/세대의 정확 범위 필요; 권한 판정과 구별 |

## 관련 검증

공통 검증 및 남은 의존 항목은 [정형 원장](./term-closure-batch-02-04.json) 참조.
