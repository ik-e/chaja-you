# 객체 구성값·용어·상태 전수 검토표 V1.0

[상위 검토 보고서](./OBJECT-SEMANTIC-REVIEW-V1.0.md) · 기준 5d63dee. 전수 매핑 155/155; 검토 단위 89.

이 문서는 각 검토 단위의 기존 정확 객체와 구성값을 보존한다. 공유 필드명이 같아도 타입이나 의미가 다르면 subtype 제약이 필요하다. `1`은 해당 객체가 존재할 때 필수, `0..1`은 선택, `0..n`은 목록; LF 후보의 cardinality는 저장 필수조건이 아님. 단일 물리 구조/DB 테이블을 의미하지 않는다.

## A. 계정·인증·접근

### A.01 서비스 접속 문맥 — 정의 수정

로그인 여부와 무관한 한 번의 서비스 접속 식별 단위.

식별: visit_id. 자연인 또는 계정 ID가 아니며 인증 시도와 세션을 별도로 연결. 접속 종료와 로그아웃 구별.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.VISIT` — 인증 이전 서비스 접속 문맥 (PROPOSED) | 접속 문맥 수명 | 결과 인지 상태; `C.RESULT_CHECK` | `id`: `V.ID.VISIT`; `started_at`: `V.TIME` |

### A.02 서비스 계정 — 유지

차자유 내 레슨 소유권과 접근 권한이 귀속되는 계정 하나.

식별: account_id. 로그인 아이디·인증 수단·자연인·외부 계정과 구별. 계정 자체 잠금 없음은 접근 허용과 다름. 삭제 처리/종료와 물리 삭제 별개.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.ACCOUNT` — 서비스 계정 — 내부 소유와 권한 귀속 단위 (PROPOSED) | 서비스 계정 존속 · 계정 접근 제한 | 없음 | `id`: `V.ID.ACCOUNT`; `state`: `E.ACCOUNT_STATE`; `created_at`: `V.TIME` |

### A.03 제공 인증 방식 목록 — 유지

현재 서비스가 제공하는 자체 인증 방식과 해당 규칙의 목록.

식별: 호출 시점·정책 버전의 값. 제공 방식은 계정의 인증 성공 상태가 아님. 채택된 방식만 노출.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.AUTH_METHOD_OFFER` — 채택된 인증 방식 목록과 근거 (PROPOSED) | 없음 | 없음 | `methods`: `E.AUTH_METHOD` (1..n); `rules`: `O.RULE` (1..n) |

### A.04 가입 신청 입력 — 유지

가입 시 접속 문맥, 선택 인증 방식, 약관 결정의 묶음.

식별: 가입 입력 슬롯. 인증 비밀 입력은 별도 일시값. 가입 신청만으로 계정 생성·권한 부여 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SIGNUP_INPUT` — 가입에 필요한 신청자 입력; 가입 전 계정이나 요청이 존재할 필요 없음 (PROPOSED) | 없음 | 없음 | `visit`: `O.VISIT`; `method`: `E.AUTH_METHOD`; `terms`: `O.TERMS_DECISION` |

### A.05 비밀번호 인증 입력 — 유형화 통합

로그인 식별 문자열과 해당 인증 제공자의 비밀번호를 결합한 일시 입력.

식별: 정확 인증 시도 + 입력 경로(SERVICE|EXTERNAL) + 슬롯. 경로는 필수 구분값. 외부 입력은 공식 외부 화면 한정, 차자유 수집·저장·로그 금지. 자체 비밀번호도 원문 저장 금지.

공유 필드명: `login_name`, `password`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SERVICE_PASSWORD_CREDENTIAL` — 자체 로그인 아이디·비밀번호 인증 입력 후보 (CONDITIONAL) | 없음 | 없음 | `login_name`: `V.SERVICE_LOGIN_NAME`; `password`: `V.SERVICE_PASSWORD` |
| `O.EXTERNAL_PASSWORD_CREDENTIAL` — 외부 공식 화면 전용 로그인 입력 후보 (EXTERNAL_DIRECT) | 없음 | 없음 | `login_name`: `V.EXTERNAL_LOGIN_NAME`; `password`: `V.EXTERNAL_PASSWORD` |

### A.06 일회 인증 코드 입력 — 유형화 통합

특정 인증 도전값과 그에 대한 일회 코드를 결합한 일시 입력.

식별: 정확 인증 시도 + 입력 경로 + challenge. 서로 다른 발급자·시도·challenge의 코드 교환 불가. 외부 코드는 공식 화면 한정.

공유 필드명: `challenge`, `code`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SERVICE_OTP_CREDENTIAL` — 서비스 일회 인증 코드 입력 후보 (CONDITIONAL) | 없음 | 없음 | `challenge`: `V.CHALLENGE`; `code`: `V.OTP` |
| `O.EXTERNAL_OTP_CREDENTIAL` — 외부 공식 추가 인증 입력 후보 (EXTERNAL_DIRECT) | 없음 | 없음 | `challenge`: `V.EXTERNAL_CHALLENGE`; `code`: `V.EXTERNAL_OTP` |

### A.07 외부 인증 제공자 응답 — 조건부 유지

채택된 자체 로그인 연계 제공자와 해당 제공자가 발급한 인증 응답 증명.

식별: 인증 제공자 + 인증 시도/응답 슬롯. 외부 모집 플랫폼 계정 위임과 별개. 서명/nonce/audience/expiry 검증 규칙 채택 시 확정.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.FEDERATED_CREDENTIAL` — 공식 인증 연계 응답 후보 (CONDITIONAL) | 없음 | 없음 | `provider`: `V.AUTH_PROVIDER_KEY`; `assertion`: `V.ASSERTION` |

### A.08 자체 인증 수단 연결 — 유형화 통합

서비스 계정에 연결된 정확 인증 수단 하나. 비밀번호 검증자 또는 제공자 내 인증 주체로 구분.

식별: binding_id + account_id + method; 방식별 유일성 키. PASSWORD는 로그인명과 검증자, FEDERATED는 제공자와 subject. 교체·철회 후 기존 연결 재활성화 금지. 방식 채택 전 실행 불가.

공유 필드명: `id`, `account`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.PASSWORD_BINDING` — 아이디 및 비밀번호 검증자 연결 후보 (CONDITIONAL) | 인증 수단 연결 유효성 | 없음 | `id`: `V.ID.PASSWORD_BINDING`; `account`: `O.ACCOUNT`; `login_name`: `V.SERVICE_LOGIN_NAME`; `verifier`: `V.PASSWORD_VERIFIER` |
| `O.PROVIDER_BINDING` — 공식 인증 주체-계정 연결 후보 (CONDITIONAL) | 인증 수단 연결 유효성 | 없음 | `id`: `V.ID.PROVIDER_BINDING`; `account`: `O.ACCOUNT`; `provider`: `V.AUTH_PROVIDER_KEY`; `subject`: `V.AUTH_SUBJECT_KEY` |

### A.09 인증 시도 — 공통 구조만 공유

하나의 인증 검증 시도. 자체 인증과 특정 외부 업무 인증은 별도 유형으로 유지.

식별: realm + attempt_id; 외부는 owner/job/platform/generation. 자체 인증의 purpose/method/visit와 외부의 공식 입력·예상 계정·업무 범위는 서로 바꿀 수 없다. 결과 불명은 인지 문맥.

공유 필드명: `id`, `state`, `started_at`, `expires_at`, `error`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.AUTH_ATTEMPT` — 서비스 인증 시도 (PROPOSED) | 인증 시도 처리 단계 | 결과 인지 상태 · 시간 유효성; `C.RESULT_CHECK` | `id`: `V.ID.AUTH_ATTEMPT`; `visit`: `O.VISIT`; `purpose`: `E.AUTH_PURPOSE`; `method`: `E.AUTH_METHOD`; `state`: `E.AUTH_STATE`; `account`: `O.ACCOUNT` (0..1); `started_at`: `V.TIME`; `expires_at`: `V.TIME`; `error`: `O.ERROR` (0..1) |
| `O.EXTERNAL_AUTH` — 외부 공식 인증 시도 (PROPOSED) | 인증 시도 처리 단계 | 결과 인지 상태 · 시간 유효성 · 외부 예상 계정 일치 판정; `C.RESULT_CHECK`, `C.EXTERNAL_ACCESS`, `C.VIEWER_GRANT` | `id`: `V.ID.EXTERNAL_AUTH`; `owner`: `O.ACCOUNT`; `platform`: `E.PLATFORM`; `job_key`: `V.JOB_KEY`; `state`: `E.AUTH_STATE`; `started_at`: `V.TIME`; `expires_at`: `V.TIME`; `expected_account`: `O.EXTERNAL_ACCOUNT` (0..1); `error`: `O.ERROR` (0..1) |

### A.10 인증 세션 — 공통 구조만 공유

검증된 인증 시도에서 만들어진 접근 문맥. 내부 서비스 로그인과 외부 업무용 세션을 분리.

식별: realm + session_id; 외부 owner/job/account/generation. 외부 증표는 메모리 한정·URL/로그/DB 금지. 발급·시간 유효·동작 권한·실제 폐기 별개. 증표를 계정 또는 비밀번호로 해석 금지.

공유 필드명: `id`, `account`, `attempt`, `token`, `state`, `issued_at`, `expires_at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SESSION` — 서비스 로그인 세션 (PROPOSED) | 세션 접근 부여 상태 | 시간 유효성 · 유효 세션 접근 판정 | `id`: `V.ID.SESSION`; `account`: `O.ACCOUNT`; `attempt`: `O.AUTH_ATTEMPT`; `token`: `V.SESSION_TOKEN`; `state`: `E.SESSION_STATE`; `issued_at`: `V.TIME`; `expires_at`: `V.TIME` |
| `O.EXTERNAL_SESSION` — 일회 업무용 외부 인증 세션 (EXTERNAL_BLOCKED) | 세션 접근 부여 상태 | 시간 유효성 · 유효 세션 접근 판정 · 외부 접근 자원 폐기 확인 · 외부 예상 계정 일치 판정; `C.EXTERNAL_ACCESS`, `C.VIEWER_GRANT` | `id`: `V.ID.EXTERNAL_SESSION`; `owner`: `O.ACCOUNT`; `account`: `O.EXTERNAL_ACCOUNT`; `attempt`: `O.EXTERNAL_AUTH`; `job_key`: `V.JOB_KEY`; `token`: `V.EXTERNAL_SESSION_TOKEN`; `state`: `E.SESSION_STATE`; `issued_at`: `V.TIME`; `expires_at`: `V.TIME` |

### A.11 외부 공식 자격 제출 입력 — 정의 수정

공식 외부 자격·사업자 검증 화면에서 제출하는 파일과 해당 요건의 조합.

식별: 정확 외부 인증/선행요건 문맥 + 제출 슬롯. 차자유의 일반 자료 저장·권리 자료와 섞지 않는다. 외부 공식 입력 내용 비수집. 명칭상 서비스 저장 객체가 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EXTERNAL_VERIFICATION_DOCUMENT` — 외부 공식 자격·사업자 인증용 제출 자료 후보 (EXTERNAL_DIRECT) | 없음 | 없음 | `file`: `O.FILE_CONTENT`; `rule`: `O.RULE` |

### A.12 외부 직접 수행 요건 — 정의 수정

사용자가 외부에서 직접 수행할 정확 업무와 선행 요건 규칙의 조합.

식별: job/goal + rule revision. 기존 필드에 실제 인증 시도 참조가 없음: 정의에서 '인증 시도' 삭제 또는 필요 경로에 명시 연결. 직접 수행 보고와 검증을 분리.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.DIRECT_PREREQUISITE_INPUT` — 외부 직접 선행 절차의 대상 요건 및 인증 시도 (EXTERNAL_DIRECT) | 없음 | 없음 | `job`: `O.JOB`; `rule`: `O.RULE` |

### A.13 약관 결정 — 통합 금지·공통 표현

자체 약관 동의 기록과 외부 공식 약관에 대한 사용자의 직접 결정 보고.

식별: 각 기록 ID + 적용 약관 버전 + 결정 주체/접속 또는 외부 계정. 자체 동의와 외부 제공자에게 유효하게 동의했는지는 동일하지 않음. 외부 보고만으로 공식 동의 확인 금지. 외부 실행 승인과도 별개.

공유 필드명: `id`, `rule`, `decision`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.TERMS_DECISION` — 서비스 약관에 대한 신청자 동의 결정 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.TERMS_DECISION`; `visit`: `O.VISIT`; `rule`: `O.RULE`; `decision`: `E.CHOICE`; `at`: `V.TIME` |
| `O.EXTERNAL_TERMS` — 외부 약관 직접 결정 보고 (EXTERNAL_DIRECT) | 없음 | 없음 | `id`: `V.ID.EXTERNAL_TERMS`; `account`: `O.EXTERNAL_ACCOUNT` (0..1); `rule`: `O.RULE`; `decision`: `E.CHOICE`; `evidence`: `O.EVIDENCE` (0..1); `at`: `V.TIME` |

## B. 규칙·근거·오류

### B.01 판정 근거 — 유지

어떤 출처의 어느 위치를 언제 확인했는지와 정확 근거 유형을 보유한 기록.

식별: evidence_id + 출처/위치/시점; digest는 보조. 근거는 반드시 정확 대상·판정에 연결; 조사 주장/사용자 보고/공식 근거/독립 재조회 구분. 비밀·개인정보 원문 로그 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EVIDENCE` — 근거 기록 — 출처·위치·시점으로 확인 가능 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.EVIDENCE`; `kind`: `E.EVIDENCE`; `source`: `V.SOURCE_KEY`; `locator`: `V.LOCATOR`; `position`: `V.SOURCE_POSITION` (0..1); `at`: `V.TIME`; `digest`: `V.DIGEST` (0..1); `hash_algorithm`: `V.HASH_ALGORITHM` (0..1) |

### B.02 규칙 버전 — 유지

대상·동작·필드·업무 범위의 판정 조건을 정의한 규칙의 정확 버전.

식별: rule_key + revision, 또는 이를 참조하는 고유 rule_id. 본문만으로 실행 가능 규칙이라고 보지 않음. 적용 대상, 조건, 검사 방법, 근거의 버전 연결 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RULE` — 규칙의 정확 버전 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.RULE`; `key`: `V.RULE_KEY`; `kind`: `E.RULE_KIND`; `version`: `V.VERSION`; `text`: `V.POLICY_TEXT`; `evidence`: `O.EVIDENCE` (1..n) |

### B.03 오류 정보 — 유지

정확 처리 문맥에서 반환할 비민감 오류 코드, 설명, 근거 참조.

식별: 오류가 속한 요청/시도/처리 슬롯. 실패·지연·결과 불명·미발생을 각각 구별. 문제 기록(ISSUE)은 지속 대응 대상이며 오류값 자체가 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.ERROR` — 비민감 오류 정보; 반영 불명과 단순 실패 구별 (PROPOSED) | 없음 | 없음 | `code`: `E.ERROR`; `detail`: `V.ERROR_DETAIL`; `evidence`: `O.EVIDENCE` (0..n) |

### B.04 조회 검색 조건 — 유지

특정 조회에서 적용할 검색 조건과 페이지 증표.

식별: 정확 조회 요청의 입력 슬롯. 페이지 토큰은 동일 검색/대상/권한 문맥에서만 재사용. 조회 결과나 외부 접근 증표가 아님. 조건부 경로.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SEARCH_FILTER` — 정확 조회의 검색·페이지 조건 후보 (CONDITIONAL) | 없음 | 없음 | `query`: `V.SEARCH_QUERY` (0..1); `page`: `V.PAGE_TOKEN` (0..1) |

## C. 레슨·편집·수업 조건

### C.01 시간 범위 — 정의 수정

같은 현지 시간대에서 의미가 확정된 시작·종료 시각의 범위.

식별: 소속 슬롯의 start/end/zone. 당일 범위는 start<end 권장. 자정 경계는 2개 구간으로 분리하거나 명시적인 일자 offset 규격이 채택될 때만 표현. 시간대 없는 비교 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.INTERVAL` — 현지 시간 범위 (PROPOSED) | 없음 | 개별 필드 검사 판정 | `start`: `V.LOCAL_TIME`; `end`: `V.LOCAL_TIME`; `zone`: `V.TIME_ZONE` |

### C.02 요일별 가능 시간 — 유지

요일과 현지 시간 범위를 결합한 반복 주간 시간 조건.

식별: 소속 목록 + 요일 + 시간 범위. 수업 제공 가능 시간과 연락 가능 시간은 다른 필드. 단발 실제 수업 일정과 구별. 중복/겹침 규칙 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.WEEKLY_SLOT` — 요일별 시간 범위 (PROPOSED) | 없음 | 개별 필드 검사 판정 | `day`: `E.WEEKDAY`; `interval`: `O.INTERVAL` |

### C.03 분류값 — 공통 구조만 공유

분류 체계와 그 안의 정확 코드로 표현되는 분야·지역·플랫폼 분류값.

식별: 분류 도메인 + taxonomy + code; 플랫폼 분류는 platform/rule 포함. 형식은 같지만 분야/지역/외부 분류의 코드 교환 금지. 플랫폼 분류 변환은 공식 매핑 근거를 요구.

공유 필드명: `taxonomy`, `code`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SUBJECT` — 레슨 공통 분야 분류 (PROPOSED) | 없음 | 없음 | `taxonomy`: `V.TAXONOMY_KEY`; `code`: `V.CATEGORY_CODE` |
| `O.REGION` — 수업 지역 분류 (PROPOSED) | 없음 | 없음 | `taxonomy`: `V.TAXONOMY_KEY`; `code`: `V.REGION_CODE` |
| `O.PLATFORM_CATEGORY` — 외부 분류값 후보 (EXTERNAL_BLOCKED) | 없음 | 없음 | `platform`: `E.PLATFORM`; `taxonomy`: `V.TAXONOMY_KEY`; `code`: `V.CATEGORY_CODE`; `rule`: `O.RULE` |

### C.04 가격 조건 — 유형화 통합

레슨 가격을 나타내는 금액, 통화, 적용 단위의 조합.

식별: 소속 가격 슬롯 + 표현 문맥(SAVED|EDIT). 저장된 가격 객체가 존재하면 3개 구성값 필수. 편집 중 각각 미입력 가능; 필드 삭제 의도와 미입력/0 구분. 금액 0 허용 여부는 실제 정책. 저장 레슨 자체에 가격이 없을 수 있음.

공유 필드명: `amount`, `currency`, `basis`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.PRICE` — 가격 조건 — 금액·통화·과금 기준 결합 (PROPOSED) | 없음 | 개별 필드 검사 판정 | `amount`: `V.AMOUNT`; `currency`: `V.CURRENCY`; `basis`: `E.PRICE_BASIS` |
| `O.PRICE_EDIT` — 가격 편집값 — 금액·통화·단위를 따로 입력하며 저장 전에는 일부 미입력 허용 (PROPOSED) | 없음 | 필드 값 존재 상태 · 필드 변경 의도 · 복합값 구성 완결성 · 개별 필드 검사 판정 | `amount`: `V.AMOUNT` (0..1); `currency`: `V.CURRENCY` (0..1); `basis`: `E.PRICE_BASIS` (0..1) |

### C.05 가격 환산 결과 — 유지

원 가격 조건을 특정 근거 규칙과 수업 시간/회차 조건에 따라 환산한 가격 조건.

식별: 정확 원 가격·대상 조건·규칙 버전의 결과 슬롯. 원 가격과 환산 가격을 별도 유지. 회차/시간/전체 기준 및 반올림 규칙을 명시; 근거 부족 시 확정값 생성 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.PRICE_CONVERSION` — 가격 환산 결과 (PROPOSED) | 없음 | 없음 | `source`: `O.PRICE`; `converted`: `O.PRICE`; `session_minutes`: `V.MINUTES` (0..1); `session_count`: `V.POS_COUNT` (0..1); `rule`: `O.RULE` |

### C.06 수강 인원 조건 — 정의 보완

레슨 제공 시 인원 수 관련 조건의 묶음.

식별: 소속 레슨의 인원 조건 슬롯. minimum/maximum은 허용 인원 범위, capacity는 모집 정원으로 후보 정의. 둘이 항상 같은 의미인지 플랫폼별 근거 필요. min<=max; 빈 구성은 값 미설정, 개인/그룹 제약 별도. 의미 확인 전 임의 환산 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.CAPACITY` — 수강 인원 조건 — 최소/최대/정원 분리 (PROPOSED) | 없음 | 개별 필드 검사 판정 | `minimum`: `V.POS_COUNT` (0..1); `maximum`: `V.POS_COUNT` (0..1); `capacity`: `V.POS_COUNT` (0..1) |

### C.07 저장 레슨 — 유지

서비스 계정이 관리하는 하나의 레슨에 대한 최신 저장 정보 단위.

식별: lesson_id + owner; 수정은 동일 ID와 revision 증가. 최초 저장 전 객체 없음. 외부 게시글과 구별. 내부 관리 종료는 외부 삭제 아님. 과거 전체 원본 버전 유지 요구 없음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LESSON` — 저장 레슨 정보 — 하나의 레슨 최신 저장본 (PROPOSED) | 저장 레슨 관리 상태 | 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.LESSON`; `owner`: `O.ACCOUNT`; `version`: `V.VERSION`; `content`: `O.LESSON_CONTENT`; `saved_at`: `V.TIME` |

### C.08 레슨 내용 — 유형화 통합

저장 레슨 또는 그 편집에 포함된 제목·제공 조건·소개·자료 사용 관계 등 의미 필드의 묶음.

식별: 정확 소유자 객체/편집 + version/revision + 슬롯. 공통 필드 스키마를 사용하고 가격/입력 제약은 context별. 저장본은 일부 필드 미설정 가능; 편집 값과 저장 값을 격리. 반복 항목은 부모 및 revision binding. 저장 최소조건과 외부 필수조건 별도.

공유 필드명: `title`, `instructor_display_name`, `subject`, `description`, `summary`, `instructor_bio`, `delivery_mode`, `group_mode`, `participant_count`, `audience_description`, `region`, `venue_name`, `venue_address`, `venue_negotiable`, `session_duration`, `session_count`, `delivery_procedure`, `student_preparation`, `availability`, `contact_availability`, `contact_phone`, `contact_public`, `website_url`, `search_keyword`, `tag`, `before_lesson_request`, `education_text`, `career_text`, `included_items`, `price_note`, `skill_text`, `qualification_text`, `training_text`, `price`, `curricula`, `faq`, `portfolios`, `text_uses`, `image_uses`, `video_uses`, `audio_uses`, `document_uses`, `url_uses`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LESSON_CONTENT` — 공통 레슨 정보 내용 — 개별 필드 및 자료 관계; 미입력 가능 (PROPOSED) | 없음 | 필드 값 존재 상태 · 개별 필드 검사 판정 · 부모-하위 항목 소속 | `title`: `V.L_TITLE` (0..1); `instructor_display_name`: `V.L_INSTRUCTOR_DISPLAY_NAME` (0..1); `subject`: `O.SUBJECT` (0..1); `description`: `V.L_DESCRIPTION` (0..1); `summary`: `V.L_SUMMARY` (0..1); `instructor_bio`: `V.L_INSTRUCTOR_BIO` (0..1); `delivery_mode`: `E.DELIVERY_MODE` (0..1); `group_mode`: `E.GROUP_MODE` (0..1); `participant_count`: `O.CAPACITY` (0..1); `audience_description`: `V.L_AUDIENCE_DESCRIPTION` (0..1); `region`: `O.REGION` (0..1); `venue_name`: `V.L_VENUE_NAME` (0..1); `venue_address`: `V.L_VENUE_ADDRESS` (0..1); `venue_negotiable`: `V.BOOL` (0..1); `session_duration`: `V.MINUTES` (0..1); `session_count`: `V.POS_COUNT` (0..1); `delivery_procedure`: `V.L_DELIVERY_PROCEDURE` (0..1); `student_preparation`: `V.L_STUDENT_PREPARATION` (0..1); `availability`: `O.WEEKLY_SLOT` (0..n); `contact_availability`: `O.WEEKLY_SLOT` (0..n); `contact_phone`: `V.CONTACT_PHONE` (0..1); `contact_public`: `V.BOOL` (0..1); `website_url`: `V.URL` (0..1); `search_keyword`: `V.L_SEARCH_KEYWORD` (0..n); `tag`: `V.L_TAG` (0..n); `before_lesson_request`: `V.L_BEFORE_LESSON_REQUEST` (0..1); `education_text`: `V.L_EDUCATION_TEXT` (0..1); `career_text`: `V.L_CAREER_TEXT` (0..1); `included_items`: `V.L_INCLUDED_ITEMS` (0..n); `price_note`: `V.L_PRICE_NOTE` (0..1); `skill_text`: `V.L_SKILL_TEXT` (0..1); `qualification_text`: `V.L_QUALIFICATION_TEXT` (0..1); `training_text`: `V.L_TRAINING_TEXT` (0..1); `price`: `O.PRICE` (0..1); `curricula`: `O.CURRICULUM` (0..n); `faq`: `O.FAQ` (0..n); `portfolios`: `O.PORTFOLIO` (0..n); `text_uses`: `O.USE_TEXT` (0..n); `image_uses`: `O.USE_IMAGE` (0..n); `video_uses`: `O.USE_VIDEO` (0..n); `audio_uses`: `O.USE_AUDIO` (0..n); `document_uses`: `O.USE_DOCUMENT` (0..n); `url_uses`: `O.USE_URL` (0..n) |
| `O.LESSON_EDIT_CONTENT` — 미저장 레슨 편집 내용 — 저장 내용과 격리; 개별 입력값과 부분 가격 편집 허용 (PROPOSED) | 없음 | 필드 값 존재 상태 · 필드 변경 의도 · 개별 필드 검사 판정 · 부모-하위 항목 소속 · 복합값 구성 완결성; `C.EXTRACTION_RUN` | `title`: `V.L_TITLE` (0..1); `instructor_display_name`: `V.L_INSTRUCTOR_DISPLAY_NAME` (0..1); `subject`: `O.SUBJECT` (0..1); `description`: `V.L_DESCRIPTION` (0..1); `summary`: `V.L_SUMMARY` (0..1); `instructor_bio`: `V.L_INSTRUCTOR_BIO` (0..1); `delivery_mode`: `E.DELIVERY_MODE` (0..1); `group_mode`: `E.GROUP_MODE` (0..1); `participant_count`: `O.CAPACITY` (0..1); `audience_description`: `V.L_AUDIENCE_DESCRIPTION` (0..1); `region`: `O.REGION` (0..1); `venue_name`: `V.L_VENUE_NAME` (0..1); `venue_address`: `V.L_VENUE_ADDRESS` (0..1); `venue_negotiable`: `V.BOOL` (0..1); `session_duration`: `V.MINUTES` (0..1); `session_count`: `V.POS_COUNT` (0..1); `delivery_procedure`: `V.L_DELIVERY_PROCEDURE` (0..1); `student_preparation`: `V.L_STUDENT_PREPARATION` (0..1); `availability`: `O.WEEKLY_SLOT` (0..n); `contact_availability`: `O.WEEKLY_SLOT` (0..n); `contact_phone`: `V.CONTACT_PHONE` (0..1); `contact_public`: `V.BOOL` (0..1); `website_url`: `V.URL` (0..1); `search_keyword`: `V.L_SEARCH_KEYWORD` (0..n); `tag`: `V.L_TAG` (0..n); `before_lesson_request`: `V.L_BEFORE_LESSON_REQUEST` (0..1); `education_text`: `V.L_EDUCATION_TEXT` (0..1); `career_text`: `V.L_CAREER_TEXT` (0..1); `included_items`: `V.L_INCLUDED_ITEMS` (0..n); `price_note`: `V.L_PRICE_NOTE` (0..1); `skill_text`: `V.L_SKILL_TEXT` (0..1); `qualification_text`: `V.L_QUALIFICATION_TEXT` (0..1); `training_text`: `V.L_TRAINING_TEXT` (0..1); `price`: `O.PRICE_EDIT` (0..1); `curricula`: `O.CURRICULUM` (0..n); `faq`: `O.FAQ` (0..n); `portfolios`: `O.PORTFOLIO` (0..n); `text_uses`: `O.USE_TEXT` (0..n); `image_uses`: `O.USE_IMAGE` (0..n); `video_uses`: `O.USE_VIDEO` (0..n); `audio_uses`: `O.USE_AUDIO` (0..n); `document_uses`: `O.USE_DOCUMENT` (0..n); `url_uses`: `O.USE_URL` (0..n) |

### C.09 레슨 편집 — 유형화 통합

하나의 저장 레슨을 최초 생성하거나 수정하기 위해 분리된 편집 작업 문맥.

식별: edit_id + kind(NEW|EXISTING) + owner. NEW에는 저장 레슨/base_version 없음. EXISTING은 정확 lesson_id/base_version 필수, CAS. 입력안 편집은 대상과 결과가 달라 별도 유지. 편집 revision 필요.

공유 필드명: `id`, `content`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.NEW_EDIT` — 신규 레슨 편집 — 아직 저장 레슨 ID 없음 (PROPOSED) | 편집 문맥 수명 | 편집 변경 여부 · 필드 값 존재 상태 · 필드 변경 의도 · 개별 필드 검사 판정; `C.EXTRACTION_RUN` | `id`: `V.ID.NEW_EDIT`; `owner`: `O.ACCOUNT`; `content`: `O.LESSON_EDIT_CONTENT`; `at`: `V.TIME` |
| `O.EXISTING_EDIT` — 기존 레슨 편집 — 정확 저장 버전 기준 (PROPOSED) | 편집 문맥 수명 | 편집 변경 여부 · 필드 값 존재 상태 · 필드 변경 의도 · 개별 필드 검사 판정 · 기준 버전 정합 상태; `C.EXTRACTION_RUN` | `id`: `V.ID.EXISTING_EDIT`; `lesson`: `O.LESSON`; `base_version`: `V.VERSION`; `content`: `O.LESSON_EDIT_CONTENT`; `at`: `V.TIME` |

### C.10 승인·실행용 고정 입력 — 구성 수정

정확 레슨 버전에서 특정 준비/승인/실행에 사용한 값·자료 참조·변환 규칙의 불변 집합.

식별: snapshot_id + lesson_id + source_revision + 목적/범위/digest. 전체 LESSON_CONTENT 복사 강제 제거 권장. 승인된 정확 필드값, 자료 내용 식별/해시, 적용 규칙과 근거만 필요한 기간 보존. 후보 준비용과 수락 후 고정값의 수명 분리. 최신본 참조만으로 값 재현 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SNAPSHOT` — 준비·승인용 레슨 정보 스냅샷 — 실제 적용한 정확 값 (PROPOSED) | 없음 | 기준 버전 정합 상태 | `id`: `V.ID.SNAPSHOT`; `lesson`: `O.LESSON`; `version`: `V.VERSION`; `content`: `O.LESSON_CONTENT`; `at`: `V.TIME` |

### C.11 커리큘럼 회차 — 유지

정확 레슨의 회차 순번과 해당 회차 제공 내용·조건·자료 사용의 묶음.

식별: parent content scope + curriculum_id/회차 순번 + revision. 같은 ID가 편집본과 저장본에서 가변 참조를 공유하면 안 됨. 회차 순번 변경과 회차 identity 변경을 구분. 단계/시간/가격의 외부 지원 여부 별도.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.CURRICULUM` — 커리큘럼 회차 — 하나의 회차 ID와 순번 (PROPOSED) | 없음 | 부모-하위 항목 소속 · 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.CURRICULUM`; `sequence`: `V.POS_COUNT`; `content`: `V.L_CURRICULUM_SESSION_TEXT` (0..1); `stage`: `V.CURRICULUM_STAGE` (0..1); `minutes`: `V.MINUTES` (0..1); `price`: `O.PRICE` (0..1); `images`: `O.USE_IMAGE` (0..n); `documents`: `O.USE_DOCUMENT` (0..n) |

### C.12 자주 묻는 질문 항목 — 유지

정확 부모 레슨의 하나의 공개 FAQ 질문과 그에 대응하는 답변.

식별: parent content scope + faq_id + revision. 업무 보완 QUESTION과 구별. 질문/답변은 같은 항목의 서로 다른 필드; 답변 미설정 허용 여부는 기준별 검사.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.FAQ` — FAQ 항목 — 정확 질문과 답변 (PROPOSED) | 없음 | 부모-하위 항목 소속 · 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.FAQ`; `question`: `V.L_FAQ_QUESTION`; `answer`: `V.L_FAQ_ANSWER` (0..1) |

### C.13 포트폴리오 항목 — 유지

레슨 소개에 포함하는 하나의 작업 사례, 설명 및 그 자료 사용 관계.

식별: parent content scope + portfolio_id + revision. 영상 설명을 이미지·링크에 자동 동일시하지 않음. 자료 이용권·공개 범위와 정확 부모 연결. 여러 레슨/프로필 공유는 명시 관계 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.PORTFOLIO` — 포트폴리오 항목 — 자료 관계와 설명 (PROPOSED) | 없음 | 부모-하위 항목 소속 · 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.PORTFOLIO`; `description`: `V.L_PORTFOLIO_VIDEO_DESCRIPTION` (0..1); `images`: `O.USE_IMAGE` (0..n); `videos`: `O.USE_VIDEO` (0..n); `links`: `O.USE_URL` (0..n) |

### C.14 가격 패키지 — 조건부 유지

플랫폼이 요구하는 하나의 가격 패키지 제목, 가격, 설명과 제공 조건 후보.

식별: 정확 플랫폼 입력안/목표 + package_id 또는 검증된 native 구분값. 추가 옵션과 동일하지 않음. 작업 기간·수정 횟수는 실제 레슨 제공과 의미 일치 검증. 공통 레슨 원본 필드로 자동 채택 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.PACKAGE` — 가격 패키지 조건 후보 (CONDITIONAL) | 없음 | 부모-하위 항목 소속 · 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.PACKAGE`; `title`: `V.PACKAGE_TITLE`; `price`: `O.PRICE` (0..1); `description`: `V.PACKAGE_DESCRIPTION` (0..1); `work_days`: `V.DAYS` (0..1); `revision_count`: `V.ZERO_COUNT` (0..1) |

### C.15 추가 유료 옵션 — 조건부 유지

정확 기본 제공 조건에 덧붙는 추가 서비스/가격의 한 항목.

식별: 정확 부모 패키지 또는 상품/입력안 + option_id. 시간/회차/개수/수정 횟수 중 허용된 옵션 구성만 허용. 모든 추가량 필드를 무조건 허용하지 않음. 정확 부모는 외부 근거 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EXTRA_OPTION` — 추가 유료 옵션 조건 후보 (CONDITIONAL) | 없음 | 부모-하위 항목 소속 · 필드 값 존재 상태 · 개별 필드 검사 판정 | `id`: `V.ID.EXTRA_OPTION`; `title`: `V.OPTION_TITLE`; `description`: `V.OPTION_DESCRIPTION` (0..1); `price`: `O.PRICE` (0..1); `extra_days`: `V.DAYS` (0..1); `revision_count`: `V.ZERO_COUNT` (0..1); `extra_minutes`: `V.MINUTES` (0..1); `extra_sessions`: `V.POS_COUNT` (0..1); `extra_items`: `V.POS_COUNT` (0..1); `room_minutes`: `V.MINUTES` (0..1) |

### C.16 레슨 변경 비교 — 유지

정확 저장 레슨 기준 버전과 편집값의 차이 및 영향 업무를 비교한 결과.

식별: lesson + base/current revision + edit/revision + 비교 시점. 비교 자체가 저장/실행 승인 아님. 최신 버전 변경 시 재비교. 저장 전 정확 충돌 및 영향 범위를 표시.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LESSON_EDIT_DIFF` — 기존 저장 레슨과 변경 편집 비교 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.LESSON_EDIT_DIFF`; `lesson`: `O.LESSON`; `edit`: `O.EXISTING_EDIT`; `base_version`: `V.VERSION`; `changed_fields`: `V.FIELD_KEY` (0..n); `impacted_jobs`: `O.JOB` (0..n); `at`: `V.TIME` |

### C.17 내부 삭제·연결 해제 영향 — 통합 금지·공통 표현

레슨 내부 관리 종료와 관리 연결 해제 각각의 영향 대상과 제한 근거를 표시하는 검사 결과.

식별: 정확 대상/버전 + 명령 종류 + 판정 시점. 삭제 대상과 연결 해제 대상이 다름. 외부 객체 삭제 아님. 진행 중 작업/권리 보존 제한을 근거에 연결. 공통 비교 패턴만 공유.

공유 필드명: `id`, `jobs`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LESSON_DELETE_IMPACT` — 내부 레슨 삭제 영향 검사 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.LESSON_DELETE_IMPACT`; `lesson`: `O.LESSON`; `links`: `O.LESSON_LINK` (0..n); `jobs`: `O.JOB` (0..n); `retention`: `V.RETENTION_REASON` (0..1); `at`: `V.TIME` |
| `O.LINK_REMOVE_IMPACT` — 내부 관리 연결 해제 영향 검사 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.LINK_REMOVE_IMPACT`; `link`: `O.LESSON_LINK`; `jobs`: `O.JOB` (0..n); `at`: `V.TIME` |

## D. 자료·이용·공개

### D.01 파일 내용 — 유지

파일 이름, 내용 바이트, 미디어 형식, 바이트 수의 묶음.

식별: 정확 수신 슬롯 + 내용 digest(필요 시). 파일명이나 MIME 신고만으로 동일성·실제 형식 검증 금지. bytes와 size 일치. 일반 자료와 외부 공식 인증용 파일 경로 분리.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.FILE_CONTENT` — 파일 제공 내용 (PROPOSED) | 없음 | 없음; `C.MATERIAL_RECEIVE` | `name`: `V.FILE_NAME`; `bytes`: `V.BINARY`; `mime`: `V.MIME`; `size`: `V.BYTE_COUNT` |

### D.02 제공 자료 — 유형화 통합

서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료.

식별: kind + material_id + owner. kind=TEXT: TEXT, URL: URL, IMAGE/VIDEO/AUDIO/DOCUMENT: FILE_CONTENT. 자료 수신과 자료 첨부는 별개. 동일 내용이라도 다른 소유/권리/자료 ID를 자동 병합 금지.

공유 필드명: `id`, `owner`, `content`, `at`, `source`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MATERIAL_TEXT` — 제공 텍스트 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_TEXT`; `owner`: `O.ACCOUNT`; `content`: `V.TEXT`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |
| `O.MATERIAL_IMAGE` — 제공 이미지 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_IMAGE`; `owner`: `O.ACCOUNT`; `content`: `O.FILE_CONTENT`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |
| `O.MATERIAL_VIDEO` — 제공 영상 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_VIDEO`; `owner`: `O.ACCOUNT`; `content`: `O.FILE_CONTENT`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |
| `O.MATERIAL_AUDIO` — 제공 음원 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_AUDIO`; `owner`: `O.ACCOUNT`; `content`: `O.FILE_CONTENT`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |
| `O.MATERIAL_DOCUMENT` — 제공 문서 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_DOCUMENT`; `owner`: `O.ACCOUNT`; `content`: `O.FILE_CONTENT`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |
| `O.MATERIAL_URL` — 제공 링크 하나; 사용 관계와 구분 (PROPOSED) | 자료 보존 상태 | 없음; `C.MATERIAL_RECEIVE` | `id`: `V.ID.MATERIAL_URL`; `owner`: `O.ACCOUNT`; `content`: `V.URL`; `at`: `V.TIME`; `source`: `O.EVIDENCE` |

### D.03 자료 사용 관계 — 유형화 통합·구성 수정

정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결.

식별: kind + use_id + material_id + parent_scope + purpose + position. 기존 모든 USE에 parent가 명시되지 않음. 소유자·부모(저장/편집/회차/포트폴리오)·revision·슬롯/순번 필수 연결. 관계 해제와 자료 삭제 구별. 권리/공개 결정은 동일 자료·목적·범위 일치.

공유 필드명: `id`, `material`, `purpose`, `position`, `right`, `disclosure`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.USE_TEXT` — 텍스트 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_TEXT`; `material`: `O.MATERIAL_TEXT`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_TEXT` (0..1); `disclosure`: `O.DISCLOSURE_TEXT` (0..1) |
| `O.USE_IMAGE` — 이미지 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_IMAGE`; `material`: `O.MATERIAL_IMAGE`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_IMAGE` (0..1); `disclosure`: `O.DISCLOSURE_IMAGE` (0..1) |
| `O.USE_VIDEO` — 영상 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_VIDEO`; `material`: `O.MATERIAL_VIDEO`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_VIDEO` (0..1); `disclosure`: `O.DISCLOSURE_VIDEO` (0..1) |
| `O.USE_AUDIO` — 음원 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_AUDIO`; `material`: `O.MATERIAL_AUDIO`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_AUDIO` (0..1); `disclosure`: `O.DISCLOSURE_AUDIO` (0..1) |
| `O.USE_DOCUMENT` — 문서 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_DOCUMENT`; `material`: `O.MATERIAL_DOCUMENT`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_DOCUMENT` (0..1); `disclosure`: `O.DISCLOSURE_DOCUMENT` (0..1) |
| `O.USE_URL` — 링크 사용 관계; 정확 자료와 목적·순번 연결 (PROPOSED) | 없음 | 자료 이용 허용 판정 · 부모-하위 항목 소속 · 관리·사용 연결 상태 | `id`: `V.ID.USE_URL`; `material`: `O.MATERIAL_URL`; `purpose`: `E.PURPOSE`; `position`: `V.POSITION`; `right`: `O.RIGHT_URL` (0..1); `disclosure`: `O.DISCLOSURE_URL` (0..1) |

### D.04 자료 이용 권리 진술 — 유형화 통합·구성 수정

정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록.

식별: kind + statement_id + material_id + declarant + purpose + scope. 허용/불허/불명 진술은 법적 권리 확인과 다름. 기존 선언 주체·정확 범위 누락 보완. 외부 이용 허용 판정은 공식 제한과 증거를 함께 검사.

공유 필드명: `id`, `material`, `purpose`, `statement`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RIGHT_TEXT` — 텍스트 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_TEXT`; `material`: `O.MATERIAL_TEXT`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |
| `O.RIGHT_IMAGE` — 이미지 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_IMAGE`; `material`: `O.MATERIAL_IMAGE`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |
| `O.RIGHT_VIDEO` — 영상 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_VIDEO`; `material`: `O.MATERIAL_VIDEO`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |
| `O.RIGHT_AUDIO` — 음원 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_AUDIO`; `material`: `O.MATERIAL_AUDIO`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |
| `O.RIGHT_DOCUMENT` — 문서 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_DOCUMENT`; `material`: `O.MATERIAL_DOCUMENT`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |
| `O.RIGHT_URL` — 링크 사용 권리 진술; 법적 권리 검증 아님 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.RIGHT_URL`; `material`: `O.MATERIAL_URL`; `purpose`: `E.PURPOSE`; `statement`: `E.RIGHTS`; `at`: `V.TIME` |

### D.05 자료 공개 범위 결정 — 유형화 통합·구성 수정

정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정.

식별: kind + decision_id + material_id + decider + purpose + scope + platform/field(해당 시). PRIVATE, TARGET_PLATFORM, PUBLIC_RECRUITMENT의 값별 필수 플랫폼/필드 범위를 정의. 결정 주체 필요. 실제 외부 공개 상태/이용 권리와 구별.

공유 필드명: `id`, `material`, `purpose`, `scope`, `platform`, `field`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.DISCLOSURE_TEXT` — 텍스트 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_TEXT`; `material`: `O.MATERIAL_TEXT`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |
| `O.DISCLOSURE_IMAGE` — 이미지 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_IMAGE`; `material`: `O.MATERIAL_IMAGE`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |
| `O.DISCLOSURE_VIDEO` — 영상 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_VIDEO`; `material`: `O.MATERIAL_VIDEO`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |
| `O.DISCLOSURE_AUDIO` — 음원 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_AUDIO`; `material`: `O.MATERIAL_AUDIO`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |
| `O.DISCLOSURE_DOCUMENT` — 문서 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_DOCUMENT`; `material`: `O.MATERIAL_DOCUMENT`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |
| `O.DISCLOSURE_URL` — 링크 공개 범위 결정 (PROPOSED) | 없음 | 자료 이용 허용 판정 | `id`: `V.ID.DISCLOSURE_URL`; `material`: `O.MATERIAL_URL`; `purpose`: `E.PURPOSE`; `scope`: `E.DISCLOSURE`; `platform`: `E.PLATFORM` (0..1); `field`: `V.NATIVE_FIELD_KEY` (0..1); `at`: `V.TIME` |

## E. 외부 대상·연결·규격

### E.01 외부 계정 식별 참조 — 외부 근거 대기

정확 플랫폼에서 공식 인증·관측 근거로 구별되는 외부 계정의 참조.

식별: platform + 공식 account key + 검증 근거; 내부 참조 ID. 로그인명/표시명/비밀번호와 다름. 동일 외부 계정의 활성 관리 연결 중복 제한은 별도 내부 관계 규칙. 관측 대상 계정과 사용 권한을 동일시하지 않음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EXTERNAL_ACCOUNT` — 외부 계정 관측 참조 — 서비스 계정과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 · 외부 예상 계정 일치 판정; `C.EXTERNAL_ACCESS` | `id`: `V.ID.EXTERNAL_ACCOUNT`; `platform`: `E.PLATFORM`; `key`: `V.EXTERNAL_ACCOUNT_KEY`; `display_name`: `V.PUBLIC_NAME` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |

### E.02 계정 관리 연결 — 조건부 유지

서비스 계정과 검증된 외부 계정 사이의 내부 관리 연결.

식별: link_id + service account + verified external account. 한 외부 계정의 동시 활성 연결은 초기 한 서비스 계정으로 제한하는 기존 정책. 연결만으로 세션·장기 위임 권한 생성 금지. 해제는 외부 계정 삭제 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.ACCOUNT_LINK` — 서비스-외부 계정 관리 연결 후보 (CONDITIONAL) | 없음 | 관리·사용 연결 상태 | `id`: `V.ID.ACCOUNT_LINK`; `owner`: `O.ACCOUNT`; `external`: `O.EXTERNAL_ACCOUNT`; `at`: `V.TIME` |

### E.03 외부 대상 참조 — 유형화 통합·외부 근거 대기

정확 플랫폼과 고유 대상 유형의 관측된 식별값을 표현하는 참조. 아직 공식 identity/실제 객체 여부는 미검증일 수 있음.

식별: platform + native_type + 공식 식별값 또는 부모/하위 구분값 + 관측 근거; 계정 범위는 유형에 따라. 25개 subtype의 정확 이름과 역할·부모·키 규격 보존. 게시판/분류는 계정 소유 대상이 아닐 수 있음; 관측 계정과 소유자 구별. 종속 구성/값 묶음을 독립 ID로 가정하지 않음. 공통 상태/동작 강제 금지.

공유 필드명: `platform`, `account`, `key`, `locator`, `evidence`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EXT_KMONG_PRODUCT` — 크몽 서비스 상품 참조 후보 — 독립 상품 후보; 가격 패키지와 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_KMONG_PACKAGE` — 크몽 가격 패키지 참조 후보 — 상품의 가격 구성 단위. 독립 객체인지 값 묶음인지 미확인 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_KMONG_OPTION` — 크몽 가격 옵션 참조 후보 — 상품 또는 패키지에 포함되는 추가 선택 항목. 소속 범위 미확인 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_KMONG_EXPERT_PROFILE` — 크몽 전문가 소개 프로필 참조 후보 — 전문가 소개·기술·경력·포트폴리오의 소속 대상 후보. 별개 외부 실체인지 미확인 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_TALING_CLASS` — 탈잉 클래스 참조 후보 — 수강료·회차·커리큘럼을 포함하는 클래스 심사 단위 후보 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_TALING_TUTOR_PROFILE` — 탈잉 튜터 프로필 참조 후보 — 튜터명·튜터 소개·프로필 사진 등의 소속 대상. 클래스와 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_TALING_CURRICULUM_SESSION` — 탈잉 커리큘럼 회차 참조 후보 — 클래스 내 회차별 제목·내용 후보. 일정과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_TALING_SCHEDULE` — 탈잉 클래스 일정 참조 후보 — 모집 신청을 받기 위한 날짜/협의 일정. 회차별 내용과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_SOOMGO_PROFILE` — 숨고 고수 프로필 참조 후보 — 활동명·소개·대표 서비스가 속할 수 있는 고수 프로필 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_SOOMGO_SERVICE_REL` — 숨고 제공 서비스 관계 참조 후보 — 정확 프로필에 속한 제공 서비스 분야 및 서비스별 세부 항목. 독립 객체 여부 미확인 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_PROFILE` — 프람피 전문가 프로필 참조 후보 — 전문가 활동명·소개·주소 등 프로필 대상 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_FIELD_REL` — 프람피 제공 레슨 분야 관계 참조 후보 — 프로필에 연결된 레슨 분야와 분야별 소개 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_CURRICULUM` — 프람피 커리큘럼 참조 후보 — 레슨 계획 및 설명의 구성 단위 후보 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_PRICE_ENTRY` — 프람피 시간별 비용 항목 참조 후보 — 1회 수업 시간과 1회 레슨 비용의 조합. 독립 객체 아님을 가정하지 않음 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_PORTFOLIO_ITEM` — 프람피 포트폴리오 항목 참조 후보 — 이미지/영상 및 영상 설명의 소속 항목 후보 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_FAQ_ANSWER` — 프람피 FAQ 답변 참조 후보 — 정확 질문에 대한 답변 항목 후보 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_EDUCATION_ENTRY` — 프람피 학력 항목 참조 후보 — 대학교 학력 항목. 교육 이수·경력과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_TRAINING_ENTRY` — 프람피 교육 이수 항목 참조 후보 — 교육 이수 이력 항목. 학력·경력과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_PROMPIE_CAREER_ENTRY` — 프람피 경력 항목 참조 후보 — 경력 이력 항목. 학력·교육 이수와 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_MULE_POST` — 뮬 개인레슨 게시글 참조 후보 — 개인레슨 게시판에 속한 개별 모집 게시글 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_MULE_BOARD` — 뮬 개인레슨 게시판 참조 후보 — 개별 글이 속한 게시판. 강사의 글과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_HIPHOPPLAYA_POST` — 힙합플레이야 홍보 게시글 참조 후보 — 홍보 게시판의 개별 레슨 글 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_HIPHOPPLAYA_BOARD` — 힙합플레이야 홍보 게시판 참조 후보 — 홍보 글이 속한 게시판 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_HIPHOPLE_POST` — 힙합LE 레슨 장터 게시글 참조 후보 — 장터에 표시되는 개별 레슨 모집 글 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |
| `O.EXT_HIPHOPLE_CATEGORY` — 힙합LE 레슨 분류 참조 후보 — 장터 레슨 분류. 개별 글과 구분 (EXTERNAL_BLOCKED) | 없음 | 플랫폼 고유 상태 확인 | `platform`: `E.PLATFORM`; `account`: `O.EXTERNAL_ACCOUNT`; `key`: `V.EXTERNAL_KEY`; `locator`: `V.URL` (0..1); `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |

| 외부 유형 | 역할 | 공식 식별 확인 필요사항 |
|---|---|---|
| `O.EXT_KMONG_PRODUCT` | 모집 대상 | 상품 관리 경로 및 상품 ID 후보. 영구성·계정 권한 검증 전 쓰기 금지 |
| `O.EXT_KMONG_PACKAGE` | 종속 구성 | 정확 상품과 패키지 구분값 필요; 구분값 검증 전 변경 금지 |
| `O.EXT_KMONG_OPTION` | 종속 구성 | 정확 소속 대상 및 옵션 구분값 필요; 독립 ID 미확인 |
| `O.EXT_KMONG_EXPERT_PROFILE` | 공유 후보 | 상품 소개와 구별 가능한 공식 관리 경로 및 식별 근거 필요 |
| `O.EXT_TALING_CLASS` | 모집 대상 | 정확 클래스 식별 및 튜터 계정 필요; 클래스명만으로 식별 금지 |
| `O.EXT_TALING_TUTOR_PROFILE` | 공유 후보 | 튜터 프로필 독립 식별·클래스 공유 영향 확인 필요 |
| `O.EXT_TALING_CURRICULUM_SESSION` | 종속 구성 | 클래스 및 회차 구분 방식 확인 필요 |
| `O.EXT_TALING_SCHEDULE` | 종속 구성 | 정확 클래스와 일정 구분 방식 확인 필요 |
| `O.EXT_SOOMGO_PROFILE` | 공유 대상 | 본인 프로필 관리 경로 및 계정 식별 근거 필요; 표시명만으로 식별 금지 |
| `O.EXT_SOOMGO_SERVICE_REL` | 모집 관계 후보 | 프로필과 제공 서비스 구분 근거 및 관계 유일성 확인 필요 |
| `O.EXT_PROMPIE_PROFILE` | 공유 대상 | 본인 프로필 및 계정별 정확 식별 규칙 필요 |
| `O.EXT_PROMPIE_FIELD_REL` | 모집 관계 후보 | 프로필 및 정확 분야 구분 근거 필요 |
| `O.EXT_PROMPIE_CURRICULUM` | 종속 구성 | 소속 분야 및 커리큘럼 구분 근거 필요 |
| `O.EXT_PROMPIE_PRICE_ENTRY` | 종속 값 묶음 후보 | 소속 커리큘럼 및 가격 행 구분 규칙 확인 필요 |
| `O.EXT_PROMPIE_PORTFOLIO_ITEM` | 종속 구성 | 프로필 및 포트폴리오 항목 구분 근거 필요 |
| `O.EXT_PROMPIE_FAQ_ANSWER` | 종속 구성 | 프로필 및 질문 식별 근거 필요 |
| `O.EXT_PROMPIE_EDUCATION_ENTRY` | 종속 구성 후보 | 프로필 및 학력 행 구분 방식 미확인 |
| `O.EXT_PROMPIE_TRAINING_ENTRY` | 종속 구성 후보 | 프로필 및 교육 행 구분 방식 미확인 |
| `O.EXT_PROMPIE_CAREER_ENTRY` | 종속 구성 후보 | 프로필 및 경력 행 구분 방식 미확인 |
| `O.EXT_MULE_POST` | 모집 대상 | 게시글 idx 및 URL 관측 보고 있음; 소유/영구성/갱신 동일성 검증 필요 |
| `O.EXT_MULE_BOARD` | 게시 위치 | 게시판 경로 식별; 게시글 수정/갱신 대상 금지 |
| `O.EXT_HIPHOPPLAYA_POST` | 모집 대상 | 게시판 경로와 글 식별값 관측; 소유권·유일성 검증 필요 |
| `O.EXT_HIPHOPPLAYA_BOARD` | 게시 위치 | 정확 게시판 분류 경로; 글 수정/갱신 대상 금지 |
| `O.EXT_HIPHOPLE_POST` | 모집 대상 | 공개 상세 경로 식별값 관측; 소유권·영구성 검증 필요 |
| `O.EXT_HIPHOPLE_CATEGORY` | 분류 값/참조 후보 | 분류 링크 관측; 외부 객체인지 값인지 확인 필요 |

### E.04 외부 대상 식별 관측 — 정의 보완

외부 대상의 정확 키·부모·계정 등 동일성 근거를 특정 시점에 관측한 기록.

식별: observation_id + 정확 후보/대상 + 조회 시점. 외부 대상 참조는 identity, 식별 관측은 그에 대한 증거. 새 조회가 동일 대상의 ID를 자동 재할당하지 않음. 대상 미확정이면 쓰기 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.TARGET_OBSERVATION` — 외부 대상 식별 관측 — 실제 대상 동일성 확인의 근거 (EXTERNAL_BLOCKED) | 없음 | 외부 관측 근거 품질 · 외부 작업 대상 식별 판정; `C.READ_REQUEST` | `id`: `V.ID.TARGET_OBSERVATION`; `account`: `O.EXTERNAL_ACCOUNT`; `native_type`: `V.NATIVE_TYPE_KEY`; `key`: `V.EXTERNAL_KEY`; `url`: `V.URL` (0..1); `state`: `E.OBSERVATION`; `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |

### E.05 레슨 관리 연결 — 구성 수정

저장 레슨과 정확하게 식별·검증된 외부 모집 대상 사이의 내부 관리 관계.

식별: link_id + lesson_id + 정확 외부 대상 identity. 현재 구조의 target observation ID를 관계의 실체로 사용하면 재관측마다 연결 변경 위험. 안정된 외부 대상 참조 + 근거 관측을 분리. 연결 해제는 외부 삭제 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LESSON_LINK` — 저장 레슨-검증된 외부 모집 대상 내부 연결 (EXTERNAL_BLOCKED) | 없음 | 관리·사용 연결 상태 | `id`: `V.ID.LESSON_LINK`; `lesson`: `O.LESSON`; `target`: `O.TARGET_OBSERVATION`; `evidence`: `O.EVIDENCE` (1..n); `at`: `V.TIME` |

### E.06 플랫폼 업무 지원 규칙 — 유지

정확 플랫폼·대상 유형·업무 종류에 대해 지원/차단/직접 수행 범위를 정한 버전 규칙.

식별: platform + native_type + work_kind + rule revision. PROPOSED/MOCK_ONLY/BLOCKED 등은 설계 채택/지원 분류이지 외부 객체의 실행 상태 아님. 공식 허용 및 실제 권한 별도.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SUPPORT_RULE` — 플랫폼별 업무 지원 판정 규칙 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.SUPPORT_RULE`; `platform`: `E.PLATFORM`; `kind`: `E.WORK_KIND`; `native_type`: `V.NATIVE_TYPE_KEY`; `state`: `E.SUPPORT`; `rules`: `O.RULE` (1..n); `evidence`: `O.EVIDENCE` (0..n) |

### E.07 외부 필드 규격 — 구성 수정·외부 근거 대기

특정 플랫폼과 대상 유형에서 쓰기/조회하는 정확 외부 필드의 이름, 식별 키와 규칙.

식별: platform + native_type + native_field_key + rule revision. 필드 라벨과 공식 identity 구별. 부모/반복 항목·값 타입·cardinality·적용 조건·수행 권한·근거 필요. 의미 필드 LF와 같지 않음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.NATIVE_FIELD_SPEC` — 플랫폼별 필드 규격 후보 — 실제 필드 타입 미채택 (EXTERNAL_BLOCKED) | 없음 | 없음 | `id`: `V.ID.NATIVE_FIELD_SPEC`; `platform`: `E.PLATFORM`; `native_type`: `V.NATIVE_TYPE_KEY`; `key`: `V.NATIVE_FIELD_KEY`; `label`: `V.NATIVE_FIELD_LABEL`; `rules`: `O.RULE` (0..n); `evidence`: `O.EVIDENCE` (0..n); `state`: `E.SUPPORT` |

## F. 업무 준비·입력안

### F.01 업무 범위 선택 — 유지

사용자가 정확 레슨·플랫폼·업무 종류·대상 후보를 이번 요청 범위로 선택한 단위.

식별: selection_id + owner + lesson + platform + kind + target intent. 수락 전 변경 가능; 수락 뒤 정확 범위 고정은 수락 기록과 연계. 준비 대상 처분과 구별. 변경 이력/버전 최소 연결 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SELECTION` — 업무 범위 선택 문맥 (PROPOSED) | 업무 범위 선택 문맥 | 외부 작업 대상 식별 판정 | `id`: `V.ID.SELECTION`; `owner`: `O.ACCOUNT`; `lesson`: `O.LESSON`; `platform`: `E.PLATFORM`; `kind`: `E.WORK_KIND`; `account`: `O.EXTERNAL_ACCOUNT` (0..1); `target`: `O.TARGET_OBSERVATION` (0..1) |

### F.02 대상별 업무 — 정의 보완

정확 선택 범위를 기준으로 준비·수락·실행·결과를 관리하는 업무 하나.

식별: job_id/job_key + selection + 준비 세대. 단순 플랫폼 하나가 아니라 목표·영향 영역·선택 범위로 구별. 재준비 세대와 새 수락 업무 ID를 분리. 수락 후 범위 변경 없음, 오류 안전 차단 외 일반 중단 기능 없음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.JOB` — 대상별 업무 — 한 플랫폼의 정확 처리 단위 (PROPOSED) | 수락 대상 업무 수명 · 준비 처리 단계 · 준비 대상 처분 | 준비/수락 차단 조건 집합 · 외부 작업 대상 식별 판정 · 대상 업무 결과 판정 · 결과 인지 상태 · 검토 준비 충족 판정 · 대상별 업무 준비 상태 · 기준 버전 정합 상태 · 외부 예상 계정 일치 판정 · 정확 효과 영역 쓰기 차단; `C.RESULT_CHECK`, `C.EFFECT_SCOPE`, `C.VIEWER_GRANT` | `id`: `V.ID.JOB`; `key`: `V.JOB_KEY`; `selection`: `O.SELECTION`; `snapshot`: `O.SNAPSHOT`; `state`: `E.JOB_STATE`; `at`: `V.TIME` |

### F.03 업무 목표 — 유지

하나의 업무에서 정확 외부 대상/신규 slot에 대해 달성해야 하는 구체적인 처리 또는 조회·안내 목표.

식별: job + goal_id + work_kind + 정확 target/parent + effect/read scope. 목표가 무엇인지와 달성 여부는 별개. 기존 규격·권한·공식 실행 허용 근거 필수. 생성/갱신/읽기/안내 목표의 검사 계약을 구분.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.GOAL` — 정확 외부 업무 목표 후보 (EXTERNAL_BLOCKED) | 없음 | 외부 작업 대상 식별 판정 · 개별 외부 효과 판정 · 사용자 모집 목표 판정 · 외부 효과 충돌 영역 상태 · 정확 효과 영역 쓰기 차단; `C.READ_REQUEST`, `C.EFFECT_SCOPE` | `id`: `V.ID.GOAL`; `job`: `O.JOB`; `kind`: `E.WORK_KIND`; `native_type`: `V.NATIVE_TYPE_KEY`; `existing`: `O.TARGET_OBSERVATION` (0..1); `fields`: `O.NATIVE_FIELD_SPEC` (0..n); `support`: `O.SUPPORT_RULE` |

### F.04 플랫폼 입력안 — 구성 수정

정확 업무 목표와 고정 원본 입력에 기초해 변환한 플랫폼 입력 후보들의 버전 집합.

식별: input_plan_id + version + job + goal + snapshot. 후보 필드/반복 대상 참조 집합이 기존 필드에 빠져 있음. 소속 후보를 정확 정의하고 같은 버전 변경 금지. 새 버전은 승인 재검사.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.INPUT_PLAN` — 플랫폼별 입력안 버전 기준 (PROPOSED) | 없음 | 기준 버전 정합 상태 · 필드 값 존재 상태 · 개별 필드 검사 판정 · 준비/수락 차단 조건 집합 | `id`: `V.ID.INPUT_PLAN`; `job`: `O.JOB`; `goal`: `O.GOAL`; `snapshot`: `O.SNAPSHOT`; `version`: `V.VERSION`; `at`: `V.TIME` |

### F.05 입력안 편집 — 구성 수정

정확 입력안 버전에 대해 수정할 값 또는 변경 명령을 관리하는 편집 단위.

식별: edit_id + input_plan/base_version + owner + edit_revision. 기존 구조에 실제 편집값/patch 슬롯 누락. 레슨 원본 편집과 다른 대상이며 원본을 자동 변경하지 않음. 적용 범위 결정으로 원본 저장이 필요하면 별도 명령.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.INPUT_EDIT` — 플랫폼 입력안 편집 (PROPOSED) | 편집 문맥 수명 | 편집 변경 여부 · 필드 값 존재 상태 · 필드 변경 의도 · 개별 필드 검사 판정 · 기준 버전 정합 상태 | `id`: `V.ID.INPUT_EDIT`; `input`: `O.INPUT_PLAN`; `base_version`: `V.VERSION`; `at`: `V.TIME` |

### F.06 검사 결과 — 유형화 통합·구성 수정

정확 검사 종류와 대상·기준 버전·적용 규칙에 대해 얻은 하나의 검사 판정 기록.

식별: check_id + kind + 대상/동작/버전 + rule + evaluation time. INPUT_FIELD는 슬롯·반복 항목·검사 유형, INTERNAL_ACCESS는 account/session/action/object, EXTERNAL_PERMISSION은 job/goal/account/session/scope, PREREQUISITE는 요건/직접 보고/독립 근거, EXEC_GATE는 REVIEW/ACCEPT/EXECUTE 단계와 승인/권한 연결. 결과 PASS의 의미는 종류별로 제한. 하나의 범용 권한 PASS로 대체 금지.

공유 필드명: `id`, `rule`, `result`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.INPUT_CHECK` — 정확 입력 필드 검증 결과 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.INPUT_CHECK`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `field`: `V.FIELD_KEY`; `rule`: `O.RULE`; `result`: `E.CHECK`; `issue`: `E.ISSUE` (0..1); `at`: `V.TIME` |
| `O.ACCESS_CHECK` — 내부 접근 권한 검사 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.ACCESS_CHECK`; `account`: `O.ACCOUNT`; `session`: `O.SESSION`; `rule`: `O.RULE`; `result`: `E.CHECK`; `at`: `V.TIME` |
| `O.EXT_PERMISSION` — 외부 업무 권한 검사 (EXTERNAL_BLOCKED) | 없음 | 외부 예상 계정 일치 판정; `C.EXTERNAL_ACCESS` | `id`: `V.ID.EXT_PERMISSION`; `job`: `O.JOB`; `account`: `O.EXTERNAL_ACCOUNT`; `session`: `O.EXTERNAL_SESSION`; `rule`: `O.RULE`; `result`: `E.CHECK`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |
| `O.PREREQUISITE` — 외부 선행 요건 검사 (EXTERNAL_BLOCKED) | 없음 | 없음 | `id`: `V.ID.PREREQUISITE`; `job`: `O.JOB`; `rule`: `O.RULE`; `result`: `E.CHECK`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |
| `O.EXEC_CHECK` — 정확 업무 수락·시도 조건 검사 (PROPOSED) | 없음 | 외부 예상 계정 일치 판정; `C.EXTERNAL_ACCESS` | `id`: `V.ID.EXEC_CHECK`; `job`: `O.JOB`; `approval`: `O.EXEC_APPROVAL`; `permission`: `O.EXT_PERMISSION` (0..1); `rule`: `O.RULE`; `result`: `E.CHECK`; `issue`: `E.ISSUE` (0..1); `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### F.07 정보 보완 질문 — 유지

정확 입력안 버전에서 누락·불확실·충돌 등의 검사를 해결하기 위해 사용자에게 요구하는 구체적인 정보 요청.

식별: question_id + input/version + 정확 field/반복 대상 + check. FAQ 질문과 구별. 답변·대체 후보와 해결 판정을 각각 연결. 질문 자체가 수정되면 새 버전 또는 기록.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.QUESTION` — 누락·불확실·충돌 정보 보완 질문 (PROPOSED) | 없음 | 기준 버전 정합 상태 · 문제 해결 여부 | `id`: `V.ID.QUESTION`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `field`: `V.FIELD_KEY`; `check`: `O.INPUT_CHECK`; `prompt`: `V.NOTICE_TEXT` |

### F.08 보완값 적용 범위 결정 — 구성 수정

사용자가 특정 보완값을 이번 업무에만, 저장 레슨에도, 또는 재사용 범위에 적용할지 결정한 기록.

식별: decision_id + exact candidate/value + field target + input/version + actor. 기존 scope만 존재하고 정확 값·결정 주체·재사용 대상 범위가 빠짐. 결정을 저장/외부 반영 효과로 취급 금지. 공통 레슨 저장 후 재선택 없이 준비 재검증 가능하게 연결.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.APPLY_DECISION` — 보완값 적용 범위 결정 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.APPLY_DECISION`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `field`: `V.FIELD_KEY`; `scope`: `E.APPLY_SCOPE`; `at`: `V.TIME` |

### F.09 플랫폼 입력 후보값 — 유지

정확 입력안 버전의 특정 의미 필드에 대응하는 하나의 플랫폼 입력 후보.

식별: input/version + LF + 반복 대상/부모 + 후보 ID + native binding(확정 시). 70개 필드 허용 집합, 의미 필드와 실제 플랫폼 필드를 구별. 후보의 존재는 검증·승인·반영 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `N.INPUT` — 하나의 입력안 버전에 속하는 특정 의미 필드의 플랫폼 입력 후보값 한 건. 실제 외부 필드 및 외부 반영과 별개. (PARAMETERIZED_CANDIDATE) | 없음 | 필드 값 존재 상태 · 개별 필드 검사 판정 · 기준 버전 정합 상태 | `semantic_field`: `LF.REGISTRY_ID`; `id`: `typed_candidate_id`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `native_field`: `O.NATIVE_FIELD_SPEC` (0..1); `value`: `VALUE_TYPE_OF(semantic_field)` (CARDINALITY_OF(semantic_field)); `origin`: `E.ORIGIN`; `evidence`: `O.EVIDENCE` (0..n) |

허용 의미 필드: `LF.TITLE`, `LF.INSTRUCTOR_DISPLAY_NAME`, `LF.SUBJECT`, `LF.DESCRIPTION`, `LF.SUMMARY`, `LF.INSTRUCTOR_BIO`, `LF.DELIVERY_MODE`, `LF.GROUP_MODE`, `LF.PARTICIPANT_COUNT`, `LF.AUDIENCE_DESCRIPTION`, `LF.REGION`, `LF.VENUE_NAME`, `LF.VENUE_ADDRESS`, `LF.VENUE_NEGOTIABLE`, `LF.PRICE_AMOUNT`, `LF.PRICE_BASIS`, `LF.PRICE_CURRENCY`, `LF.SESSION_DURATION`, `LF.SESSION_COUNT`, `LF.CURRICULUM_SESSION_TEXT`, `LF.DELIVERY_PROCEDURE`, `LF.STUDENT_PREPARATION`, `LF.AVAILABILITY`, `LF.CONTACT_AVAILABILITY`, `LF.CONTACT_PHONE`, `LF.CONTACT_PUBLIC`, `LF.WEBSITE_URL`, `LF.SEARCH_KEYWORD`, `LF.TAG`, `LF.FAQ_QUESTION`, `LF.FAQ_ANSWER`, `LF.BEFORE_LESSON_REQUEST`, `LF.EDUCATION_TEXT`, `LF.CAREER_TEXT`, `LF.PORTFOLIO_VIDEO_DESCRIPTION`, `LF.INCLUDED_ITEMS`, `LF.PRICE_NOTE`, `LF.SKILL_TEXT`, `LF.QUALIFICATION_TEXT`, `LF.TRAINING_TEXT`, `LF.PACKAGE_WORK_DAYS`, `LF.PACKAGE_REVISION_COUNT`, `LF.PACKAGE_PRICE`, `LF.PACKAGE_DESCRIPTION`, `LF.EXTRA_OPTION`, `LF.CLASS_SUMMARY`, `LF.CLASS_APPROVAL_MESSAGE`, `LF.CLASS_NOTICE`, `LF.LESSON_PURPOSE`, `LF.AGE_BAND`, `LF.GENDER_CONDITION`, `LF.EMPLOYEE_COUNT`, `LF.FAX`, `LF.PRICE_PUBLIC`, `LF.FIELD_BIO`, `LF.SERVICE_CONDITION`, `LF.TUTOR_CHANNEL`, `LF.PROFILE_EVENT`, `LF.ACTIVITY_AREA`, `LF.AGE_PUBLIC`, `LF.CAREER_CATEGORY`, `LF.CURRICULUM_STAGE`, `LF.CURRICULUM_DURATION`, `LF.CURRICULUM_PRICE`, `LF.OPEN_CHAT`, `LF.POST_PREFIX`, `LF.POST_TRACKBACK`, `LF.POST_NOTIFICATION`, `LF.POST_PUBLIC`, `LF.CATEGORY`.

### F.10 추출 후보값 — 구성 수정

제공 자료에서 추출된 특정 의미 필드의 후보값 한 건.

식별: extraction_run + material/revision/evidence + edit_revision + LF + 후보 ID. 기존 owner만으로 정확 추출 작업/자료/편집 대상 연결 부족. 후보 없음은 정상 추출 완료일 수 있음. 사용 선택과 저장은 별개.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `N.EXTRACT` — 원문 근거로 추출된 특정 의미 필드의 값 후보 한 건. 저장값과 별개. (PARAMETERIZED_CANDIDATE) | 없음 | 후보값 사용 의사 · 기준 버전 정합 상태; `C.EXTRACTION_RUN` | `semantic_field`: `LF.REGISTRY_ID`; `id`: `typed_candidate_id`; `owner`: `O.ACCOUNT`; `value`: `VALUE_TYPE_OF(semantic_field)` (CARDINALITY_OF(semantic_field)); `evidence`: `O.EVIDENCE` (1..n); `decision`: `E.VALUE_DECISION` (0..1); `at`: `V.TIME` |

허용 의미 필드: `LF.TITLE`, `LF.INSTRUCTOR_DISPLAY_NAME`, `LF.SUBJECT`, `LF.DESCRIPTION`, `LF.SUMMARY`, `LF.INSTRUCTOR_BIO`, `LF.DELIVERY_MODE`, `LF.GROUP_MODE`, `LF.PARTICIPANT_COUNT`, `LF.AUDIENCE_DESCRIPTION`, `LF.REGION`, `LF.VENUE_NAME`, `LF.VENUE_ADDRESS`, `LF.VENUE_NEGOTIABLE`, `LF.PRICE_AMOUNT`, `LF.PRICE_BASIS`, `LF.PRICE_CURRENCY`, `LF.SESSION_DURATION`, `LF.SESSION_COUNT`, `LF.CURRICULUM_SESSION_TEXT`, `LF.DELIVERY_PROCEDURE`, `LF.STUDENT_PREPARATION`, `LF.AVAILABILITY`, `LF.CONTACT_AVAILABILITY`, `LF.CONTACT_PHONE`, `LF.CONTACT_PUBLIC`, `LF.WEBSITE_URL`, `LF.SEARCH_KEYWORD`, `LF.TAG`, `LF.FAQ_QUESTION`, `LF.FAQ_ANSWER`, `LF.BEFORE_LESSON_REQUEST`, `LF.EDUCATION_TEXT`, `LF.CAREER_TEXT`, `LF.PORTFOLIO_VIDEO_DESCRIPTION`, `LF.INCLUDED_ITEMS`, `LF.PRICE_NOTE`, `LF.SKILL_TEXT`, `LF.QUALIFICATION_TEXT`, `LF.TRAINING_TEXT`.

### F.11 편집 충돌 — 구성 수정

정확 편집 기준과 현재 저장 버전에서 하나의 의미 필드/반복 항목의 서로 다른 값이 충돌한 기록.

식별: edit/revision + lesson + base/current revision + LF + 반복 대상 + conflict ID. 기존/편집/미설정/명시 제거 의미 보존. 현재 저장값 선택과 편집값 선택은 저장 성공 아님. 최신 버전 바뀌면 재평가.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `N.CONFLICT` — 정확 편집과 최신 저장 버전 사이의 특정 필드 값 충돌 한 건. (PARAMETERIZED_CANDIDATE) | 없음 | 저장 버전 충돌 선택 · 기준 버전 정합 상태 | `semantic_field`: `LF.REGISTRY_ID`; `id`: `typed_candidate_id`; `edit`: `O.EXISTING_EDIT`; `lesson`: `O.LESSON`; `latest_version`: `V.VERSION`; `current`: `VALUE_TYPE_OF(semantic_field)` (CARDINALITY_OF(semantic_field)); `edited`: `VALUE_TYPE_OF(semantic_field)` (CARDINALITY_OF(semantic_field)); `choice`: `E.VERSION_CHOICE` (0..1) |

허용 의미 필드: `LF.TITLE`, `LF.INSTRUCTOR_DISPLAY_NAME`, `LF.SUBJECT`, `LF.DESCRIPTION`, `LF.SUMMARY`, `LF.INSTRUCTOR_BIO`, `LF.DELIVERY_MODE`, `LF.GROUP_MODE`, `LF.PARTICIPANT_COUNT`, `LF.AUDIENCE_DESCRIPTION`, `LF.REGION`, `LF.VENUE_NAME`, `LF.VENUE_ADDRESS`, `LF.VENUE_NEGOTIABLE`, `LF.PRICE_AMOUNT`, `LF.PRICE_BASIS`, `LF.PRICE_CURRENCY`, `LF.SESSION_DURATION`, `LF.SESSION_COUNT`, `LF.CURRICULUM_SESSION_TEXT`, `LF.DELIVERY_PROCEDURE`, `LF.STUDENT_PREPARATION`, `LF.AVAILABILITY`, `LF.CONTACT_AVAILABILITY`, `LF.CONTACT_PHONE`, `LF.CONTACT_PUBLIC`, `LF.WEBSITE_URL`, `LF.SEARCH_KEYWORD`, `LF.TAG`, `LF.FAQ_QUESTION`, `LF.FAQ_ANSWER`, `LF.BEFORE_LESSON_REQUEST`, `LF.EDUCATION_TEXT`, `LF.CAREER_TEXT`, `LF.PORTFOLIO_VIDEO_DESCRIPTION`, `LF.INCLUDED_ITEMS`, `LF.PRICE_NOTE`, `LF.SKILL_TEXT`, `LF.QUALIFICATION_TEXT`, `LF.TRAINING_TEXT`.

### F.12 대체 후보값 — 유지

정확 보완 질문의 제약을 충족하기 위해 제안된 하나의 대체 의미값.

식별: question + rule revision + exact field target + candidate ID. 원 추출 후보/플랫폼 변환 후보와 의미가 다름. 사용자 선택 후 반영은 별도 정확 명령. 허용 필드 집합 보존.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `N.ALTERNATIVE` — 정확 보완 질문의 제약에 대응하는 특정 필드 대체값 후보 한 건. (PARAMETERIZED_CANDIDATE) | 없음 | 후보값 사용 의사 · 기준 버전 정합 상태 | `semantic_field`: `LF.REGISTRY_ID`; `id`: `typed_candidate_id`; `question`: `O.QUESTION`; `value`: `VALUE_TYPE_OF(semantic_field)` (CARDINALITY_OF(semantic_field)); `rule`: `O.RULE`; `evidence`: `O.EVIDENCE` (0..n); `decision`: `E.VALUE_DECISION` (0..1) |

허용 의미 필드: `LF.TITLE`, `LF.INSTRUCTOR_DISPLAY_NAME`, `LF.SUBJECT`, `LF.DESCRIPTION`, `LF.SUMMARY`, `LF.INSTRUCTOR_BIO`, `LF.DELIVERY_MODE`, `LF.GROUP_MODE`, `LF.PARTICIPANT_COUNT`, `LF.AUDIENCE_DESCRIPTION`, `LF.REGION`, `LF.VENUE_NAME`, `LF.VENUE_ADDRESS`, `LF.VENUE_NEGOTIABLE`, `LF.PRICE_AMOUNT`, `LF.PRICE_BASIS`, `LF.PRICE_CURRENCY`, `LF.SESSION_DURATION`, `LF.SESSION_COUNT`, `LF.CURRICULUM_SESSION_TEXT`, `LF.DELIVERY_PROCEDURE`, `LF.STUDENT_PREPARATION`, `LF.AVAILABILITY`, `LF.CONTACT_AVAILABILITY`, `LF.CONTACT_PHONE`, `LF.CONTACT_PUBLIC`, `LF.WEBSITE_URL`, `LF.SEARCH_KEYWORD`, `LF.TAG`, `LF.FAQ_QUESTION`, `LF.FAQ_ANSWER`, `LF.BEFORE_LESSON_REQUEST`, `LF.EDUCATION_TEXT`, `LF.CAREER_TEXT`, `LF.PORTFOLIO_VIDEO_DESCRIPTION`, `LF.INCLUDED_ITEMS`, `LF.PRICE_NOTE`, `LF.SKILL_TEXT`, `LF.QUALIFICATION_TEXT`, `LF.TRAINING_TEXT`.

### F.13 외부 정보 변경 비교 — 구성 수정

기존 외부 대상의 관측값과 플랫폼 입력안의 변경값, 공유 정보 영향 범위를 비교한 결과.

식별: job/goal + exact target/observation + input/version + field scope. 단순 필드 목록만으로는 실제 차이 표현 불충분. 정확 이전/제안값·영향 대상·근거 연결; 가격 정책 등은 영향을 받는 변경만 제한.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.DIFF` — 기존 정보·변경안 비교 및 공유 정보 영향 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.DIFF`; `job`: `O.JOB`; `target`: `O.TARGET_OBSERVATION`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `fields`: `O.NATIVE_FIELD_SPEC` (0..n); `impacted`: `O.TARGET_OBSERVATION` (0..n); `evidence`: `O.EVIDENCE` (0..n) |

### F.14 직접 수행용 작성안 — 조건부 유지

서비스 대행이 허용되지 않는 범위에서 사용자가 직접 활용할 수 있는 작성 후보.

식별: job + input/version + 적용 지원 규칙. 실제 외부 실행 및 제출 성공으로 표시 금지. 사용자 직접 행동의 범위와 정책 별도. 자동화 우회 허용 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.DIRECT_DRAFT` — 제한 업무의 내부 직접 작성안 후보 (CONDITIONAL) | 없음 | 기준 버전 정합 상태 | `id`: `V.ID.DIRECT_DRAFT`; `job`: `O.JOB`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `rule`: `O.SUPPORT_RULE`; `at`: `V.TIME` |

## G. 승인·명령·수락

### G.01 승인 결정 — 유형화 통합·구성 수정

정확 버전·목표·범위에 대한 승인 또는 거절의 사용자 결정 기록.

식별: approval_id + kind + decider + 정확 scope/version + decision time. INFO는 입력값 버전, EXEC은 정확 목표/계정/읽기·쓰기 범위와 INFO 참조, RETENTION은 조건부 설정 버전/종료시각. EXEC에는 승인된 정확 각 목표의 input version/digest 연결. RETENTION 기존 주체/시점 필드 누락. 결정값·철회·유효성·수락 동결 분리.

공유 필드명: `id`, `decision`, `state`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.INFO_APPROVAL` — 최종 정보 승인 결정 (PROPOSED) | 수락 전 승인 철회 | 승인 적용 가능성 · 기준 버전 정합 상태 | `id`: `V.ID.INFO_APPROVAL`; `owner`: `O.ACCOUNT`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `decision`: `E.CHOICE`; `state`: `E.APPROVAL`; `at`: `V.TIME` |
| `O.EXEC_APPROVAL` — 업무 실행 범위 승인 결정 (PROPOSED) | 수락 전 승인 철회 | 승인 적용 가능성 · 기준 버전 정합 상태 | `id`: `V.ID.EXEC_APPROVAL`; `owner`: `O.ACCOUNT`; `job`: `O.JOB`; `goals`: `O.GOAL` (1..n); `account`: `O.EXTERNAL_ACCOUNT`; `info`: `O.INFO_APPROVAL`; `read_fields`: `O.NATIVE_FIELD_SPEC` (0..n); `decision`: `E.CHOICE`; `state`: `E.APPROVAL`; `at`: `V.TIME` |
| `O.RETENTION_APPROVAL` — 조건부 인증 유지 승인 (CONDITIONAL) | 수락 전 승인 철회 | 승인 적용 가능성 · 기준 버전 정합 상태 · 시간 유효성 | `id`: `V.ID.RETENTION_APPROVAL`; `monitor`: `O.MONITOR`; `version`: `V.VERSION`; `decision`: `E.CHOICE`; `until`: `V.TIME`; `state`: `E.APPROVAL` |

### G.02 내부 처리 요청 — 유형화 통합·구성 수정

내부 서비스가 정확 입력을 처리하고 정해진 결과를 반환하는 명령 요청 기록.

식별: owner + command_kind + idempotency_key + exact payload digest + request_id. 신규 저장→레슨 생성, 기존 저장→동일 레슨 revision 갱신, 연결→내부 link 생성, 실행→업무 수락(외부 효과 아님), 운영 문의→조건부 접수. 기존 LINK/EXEC에 owner 직접 귀속/검증 연결, OPS에 key 없음. 멱등 계약 적용 대상부터 확인; 다른 명령은 P04/P05에서 추가 확인. C.INTERNAL_COMMAND는 공통 계약이지 중복 인스턴스 아님.

공유 필드명: `id`, `state`, `at`. 기존 subtype별 필드와 상태를 아래에 남김.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SAVE_NEW_REQUEST` — 신규 레슨 저장 요청 기록 (PROPOSED) | 내부 명령의 처리 정본 | 결과 인지 상태; `C.RESULT_CHECK`, `C.INTERNAL_COMMAND` | `id`: `V.ID.SAVE_NEW_REQUEST`; `owner`: `O.ACCOUNT`; `edit`: `O.NEW_EDIT`; `key`: `V.IDEMPOTENCY_KEY`; `state`: `E.REQUEST_STATE`; `lesson`: `O.LESSON` (0..1); `error`: `O.ERROR` (0..1); `at`: `V.TIME` |
| `O.SAVE_EXISTING_REQUEST` — 기존 레슨 저장 요청 기록 (PROPOSED) | 내부 명령의 처리 정본 | 결과 인지 상태; `C.RESULT_CHECK`, `C.INTERNAL_COMMAND` | `id`: `V.ID.SAVE_EXISTING_REQUEST`; `owner`: `O.ACCOUNT`; `edit`: `O.EXISTING_EDIT`; `base_version`: `V.VERSION`; `key`: `V.IDEMPOTENCY_KEY`; `state`: `E.REQUEST_STATE`; `lesson`: `O.LESSON` (0..1); `error`: `O.ERROR` (0..1); `at`: `V.TIME` |
| `O.LINK_REQUEST` — 레슨-외부 대상 내부 연결 요청 기록 (PROPOSED) | 내부 명령의 처리 정본 | 결과 인지 상태; `C.RESULT_CHECK`, `C.INTERNAL_COMMAND` | `id`: `V.ID.LINK_REQUEST`; `lesson`: `O.LESSON`; `target`: `O.TARGET_OBSERVATION`; `key`: `V.IDEMPOTENCY_KEY`; `state`: `E.REQUEST_STATE`; `link`: `O.LESSON_LINK` (0..1); `error`: `O.ERROR` (0..1); `at`: `V.TIME` |
| `O.EXEC_REQUEST` — 외부 업무 실행 요청 기록 — 수락과 실제 실행 분리 (PROPOSED) | 내부 명령의 처리 정본 | 결과 인지 상태; `C.RESULT_CHECK`, `C.INTERNAL_COMMAND` | `id`: `V.ID.EXEC_REQUEST`; `job`: `O.JOB`; `approval`: `O.EXEC_APPROVAL`; `key`: `V.IDEMPOTENCY_KEY`; `state`: `E.REQUEST_STATE`; `accepted`: `O.ACCEPTED_EXECUTION` (0..1); `error`: `O.ERROR` (0..1); `at`: `V.TIME` |
| `O.OPS_INQUIRY` — 운영 장애 확인 요청 후보 (CONDITIONAL) | 내부 명령의 처리 정본 | 결과 인지 상태; `C.RESULT_CHECK`, `C.INTERNAL_COMMAND` | `id`: `V.ID.OPS_INQUIRY`; `owner`: `O.ACCOUNT`; `issue`: `O.ISSUE`; `state`: `E.REQUEST_STATE`; `incident`: `O.OPS_INCIDENT` (0..1); `at`: `V.TIME` |

### G.03 업무 수락 기록 — 구성 수정

내부 실행 요청을 승인된 정확 대상·목표·입력 버전·권한 범위로 수락했음을 보존한 기록.

식별: accepted_id + job + request key + exact approvals/input versions. 수락 자체가 외부 실행 완료 아님. 다중 목표에 입력안 하나만 참조하는 기존 구조 보완: 목표별 정확 입력안/승인값/읽기 범위를 고정. 요청 키 동일 범위의 중복 수락 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.ACCEPTED_EXECUTION` — 수락된 업무 — 변경 불가 승인과 입력 기준 (PROPOSED) | 없음 | 수락 대상 업무 수명 | `id`: `V.ID.ACCEPTED_EXECUTION`; `job`: `O.JOB`; `approval`: `O.EXEC_APPROVAL`; `input`: `O.INPUT_PLAN`; `version`: `V.VERSION`; `key`: `V.IDEMPOTENCY_KEY`; `at`: `V.TIME` |

## H. 실행·관측·결과

### H.01 외부 쓰기 시도 — 유지

수락된 업무의 하나의 정확 변경 목표를 외부에서 실행하려는 한 번의 시도.

식별: attempt_id + accepted + goal + session/generation + effect scope. 시도 예약·실행·종료와 실제 효과 분리. 독립 조회 없이 응답만으로 성공 금지. 늦은 효과/중복 방지. 승인되지 않은 외부 쓰기 없음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.WRITE_ATTEMPT` — 외부 쓰기 시도 — 외부 응답과 실제 효과 구분 (EXTERNAL_BLOCKED) | 외부 쓰기 시도 수명 | 개별 외부 효과 판정 · 외부 효과 충돌 영역 상태 · 정확 효과 영역 쓰기 차단; `C.EFFECT_SCOPE` | `id`: `V.ID.WRITE_ATTEMPT`; `accepted`: `O.ACCEPTED_EXECUTION`; `goal`: `O.GOAL`; `session`: `O.EXTERNAL_SESSION`; `started_at`: `V.TIME`; `ended_at`: `V.TIME` (0..1); `response`: `O.EVIDENCE` (0..1); `error`: `O.ERROR` (0..1) |

### H.02 외부 직접 수행 보고 — 구성 수정

사용자가 외부 공식 절차에서 직접 행동했다는 보고.

식별: report_id + job/goal + 정확 절차/규칙 + reporter + time. 기존 주체/목표/절차 구체 키 보완. 사용자 보고와 공식 증거 및 독립 확인을 구분. 직접 수행 완료 주장만으로 등록 성공 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.DIRECT_REPORT` — 공식 절차 직접 수행 보고 — 독립 검증 대체 불가 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.DIRECT_REPORT`; `job`: `O.JOB`; `rule`: `O.RULE` (0..1); `evidence`: `O.EVIDENCE` (0..1); `at`: `V.TIME` |

### H.03 외부 상태·내용 관측 — 구성 수정

정확 외부 대상의 특정 차원 또는 필드 값을 조회 시점에 독립적으로 관측한 기록.

식별: observation_id + read_request + stable target + dimension/field + time. 실제 native 코드/라벨·출처·시점 및 적용 가능한 공통 차원을 보존. 조회 불명과 외부 실제 상태 분리. 외부 미관측/미적용은 실제 미반영 아님. 대상 식별 관측과 목적 구별.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.OBSERVATION` — 외부 독립 관측 — 접수·심사·공개·모집 상태 분리 (EXTERNAL_BLOCKED) | 없음 | 외부 관측 근거 품질 · 외부 접수 관측값 · 외부 심사 관측값 · 외부 공개 관측값 · 외부 모집 가능 관측값 · 플랫폼 고유 상태 확인; `C.READ_REQUEST` | `id`: `V.ID.OBSERVATION`; `target`: `O.TARGET_OBSERVATION`; `state`: `E.OBSERVATION`; `receipt`: `E.RECEIPT` (0..1); `review`: `E.REVIEW` (0..1); `publication`: `E.PUBLICATION` (0..1); `recruitment`: `E.RECRUITMENT` (0..1); `published_at`: `V.TIME` (0..1); `updated_at`: `V.TIME` (0..1); `url`: `V.URL` (0..1); `at`: `V.TIME`; `evidence`: `O.EVIDENCE` (0..n); `error`: `O.ERROR` (0..1) |

### H.04 개별 외부 효과 판정 — 유지

정확 수락 목표의 외부 효과 발생 여부를 시도 및 독립 증거로 판정한 기록.

식별: result_id + goal + attempt/effect identity + 판정 버전. CONFIRMED는 정확 효과, NOT_OCCURRED는 미발생과 지연 발생 불가 확인, UNKNOWN은 근거 부족. 이전 판정 덮어쓰기 금지; 후속 근거는 새 판정. 충돌 영역 제한 별도.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.EFFECT_RESULT` — 개별 목표 외부 효과 판정 (PROPOSED) | 없음 | 개별 외부 효과 판정 · 외부 효과 충돌 영역 상태 · 정확 효과 영역 쓰기 차단; `C.EFFECT_SCOPE` | `id`: `V.ID.EFFECT_RESULT`; `goal`: `O.GOAL`; `attempt`: `O.WRITE_ATTEMPT` (0..1); `observations`: `O.OBSERVATION` (0..n); `result`: `E.EFFECT`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### H.05 최근 유효 외부 관측 — 정의 수정

정확 대상 및 차원별 마지막 유효 관측을 가리키는 참조.

식별: target identity + dimension/field + 관측 기준. 기존 target 전체에 관측 1개만 참조하면 일부 차원 조회 실패 시 값 소실. 차원별 유효값 보존 및 최신 시도 품질을 별도 표시. 별도 영구 레코드 ID 필수 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.LAST_OBSERVATION` — 외부 대상의 마지막 유효 관측 참조 (PROPOSED) | 없음 | 외부 관측 근거 품질 · 플랫폼 고유 상태 확인 · 외부 접수 관측값 · 외부 심사 관측값 · 외부 공개 관측값 · 외부 모집 가능 관측값; `C.READ_REQUEST` | `id`: `V.ID.LAST_OBSERVATION`; `target`: `O.TARGET_OBSERVATION`; `observation`: `O.OBSERVATION`; `at`: `V.TIME` |

### H.06 외부 관측 변화 비교 — 구성 수정

같은 외부 대상의 비교 가능한 이전·현재 관측값 사이의 변화.

식별: target + comparable dimension + before/after observation IDs. 고정 4개 bool만으로 native 차원/부분 관측 처리 불가. 비교 불가를 false로 표시 금지. 정확 차원별 비교 결과와 근거를 유지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.OBS_CHANGE` — 동일 대상 이전·현재 유효 관측 비교 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.OBS_CHANGE`; `before`: `O.OBSERVATION`; `after`: `O.OBSERVATION`; `receipt_changed`: `V.BOOL`; `review_changed`: `V.BOOL`; `publication_changed`: `V.BOOL`; `recruitment_changed`: `V.BOOL`; `at`: `V.TIME` |

### H.07 업무 문제 기록 — 유지

정확 처리 또는 운영 문맥에서 발견된 해결이 필요한 문제 한 건.

식별: issue_id + affected target/version/context + kind + evidence. 오류값과 달리 대응 범위를 식별. 동일 코드도 대상/시점이 다르면 다른 문제. 원래 발생 기록은 불변; 해결·대체는 현재 근거 투영. job 없는 운영 문제도 정확 문맥 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.ISSUE` — 정확 업무에서 발생한 문제 기록 (PROPOSED) | 없음 | 기준 버전 정합 상태 · 문제 해결 여부; `C.EFFECT_SCOPE` | `id`: `V.ID.ISSUE`; `job`: `O.JOB` (0..1); `kind`: `E.ISSUE`; `detail`: `V.ERROR_DETAIL`; `field`: `V.FIELD_KEY` (0..1); `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### H.08 후속 조치 후보 — 유지

정확 문제와 결과에 대해 적용 가능한 후속 행동의 후보.

식별: issue + goal/scope + followup kind + rule. 후속 후보의 존재는 실행 요청 또는 승인 아님. 보류/제외 후 추가 등록·대기·종료 등 정확 조건에서 제시. 미확정 효과 자동 재실행 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.FOLLOWUP` — 정확 문제에 대한 후속 조치 후보 (PROPOSED) | 없음 | 문제 해결 여부 · 외부 작업 대상 식별 판정 · 준비/수락 차단 조건 집합 | `id`: `V.ID.FOLLOWUP`; `issue`: `O.ISSUE`; `kind`: `E.FOLLOWUP`; `goal`: `O.GOAL` (0..1); `rule`: `O.RULE` |

### H.09 업무 결과 — 구성 수정

정확 수락 업무의 개별 목표 결과와 문제·후속 후보를 연결한 결과 보고 단위.

식별: job + result version + goal-wise result refs. 기존 effects만으로 읽기/안내 목표를 설명하지 못함. 목표별 쓰기 효과/조회 관측/안내 제공/제한 근거를 구분; 혼합 목표 집계는 세부 결과 보존. 종료/성공/모집 목표 구분.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.JOB_RESULT` — 대상별 업무 종료 결과 — 각 효과 판정 보존 (PROPOSED) | 없음 | 대상 업무 결과 판정 | `id`: `V.ID.JOB_RESULT`; `job`: `O.JOB`; `effects`: `O.EFFECT_RESULT` (0..n); `issues`: `O.ISSUE` (0..n); `followups`: `O.FOLLOWUP` (0..n); `at`: `V.TIME` |

### H.10 외부 세션 정리 판정 — 유지

정확 외부 세션의 새 접근 차단과 실제 자원 폐기가 확인되었는지의 검사 기록.

식별: session/generation + cleanup result ID/time. 차단 성공과 폐기 성공을 각각 판정. 이전 폐기 불명은 새 인증으로 사라지지 않음. 자원에 대한 실제 정리 근거 필요.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.SESSION_CLEANUP` — 외부 접근 차단 및 세션 폐기 판정 (PROPOSED) | 없음 | 외부 접근 자원 폐기 확인 | `id`: `V.ID.SESSION_CLEANUP`; `session`: `O.EXTERNAL_SESSION`; `blocked`: `E.CHECK`; `discarded`: `E.CHECK`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### H.11 업무 이력 조회 결과 — 정의 수정

정확 업무의 요청·승인·수락·시도·관측·판정 기록을 조회한 결과.

식별: job_id + 조회 요청/시점 + 조회 범위. 별도 영구 이력 객체/복제 테이블 강제 없음. 기존 결과 필드에 관측 참조 누락 보완. 보존 범위 내 실제 원기록에서 조회.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.JOB_HISTORY` — 정확 업무의 승인·수락·시도·관측·판정 조회 결과 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.JOB_HISTORY`; `job`: `O.JOB`; `approvals`: `O.EXEC_APPROVAL` (0..n); `requests`: `O.EXEC_REQUEST` (0..n); `accepted`: `O.ACCEPTED_EXECUTION` (0..n); `attempts`: `O.WRITE_ATTEMPT` (0..n); `results`: `O.EFFECT_RESULT` (0..n); `at`: `V.TIME` |

## I. 개인정보 권리·서비스 운영

### I.01 개인정보 권리 범위 — 구성 수정

정확 정보주체의 특정 정보 인스턴스·처리 목적 또는 필드에 대해 행사하려는 권리의 범위.

식별: subject + object instance + field/scope + 필요한 대리권 근거. 필드 ID만으로 대상 개인과 구체 자료가 특정되지 않음. 개인정보 권리 종류와 요청자/권리자 구분. 권한 없는 데이터 제공 금지.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RIGHT_SCOPE` — 정보주체의 권리 행사 대상 범위 (PROPOSED) | 없음 | 없음 | `subject`: `V.SUBJECT_KEY`; `fields`: `V.FIELD_KEY` (1..n); `evidence`: `O.EVIDENCE` (0..n) |

### I.02 개인정보 권리 요청 — 구성 수정

본인 또는 검증된 대리인이 특정 권리와 대상 범위를 행사하는 하나의 요청.

식별: right_request_id + requester + subject + kind + exact scope. 계정 보유 전제 없음. 요청 주체·대리권·정확 RIGHT_SCOPE 참조 보완. 권리 요청 단계와 실제 결과, 호출자 인지 분리.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RIGHT_REQUEST` — 개인정보 권리 요청 — 계정 보유를 전제하지 않음 (PROPOSED) | 권리 요청 처리 단계 | 결과 인지 상태; `C.RESULT_CHECK` | `id`: `V.ID.RIGHT_REQUEST`; `subject`: `V.SUBJECT_KEY`; `account`: `O.ACCOUNT` (0..1); `kind`: `E.RIGHT_KIND`; `scope`: `V.FIELD_KEY` (0..n); `identity_evidence`: `O.EVIDENCE` (0..n); `state`: `E.RIGHT_STATE`; `at`: `V.TIME` |

### I.03 개인정보 권리 처리 결과 — 구성 수정

정확 권리 요청의 처리된 범위, 제한된 범위 및 그 근거를 확인한 기록.

식별: request_id + result_id/version + 범위별 판정. 기존 state/retention 단일 필드로 부분 처리 범위 부족. 범위별 결과와 정당한 제한 근거·실제 삭제 확인 분리. 요청 종료가 모든 데이터 물리 삭제를 의미하지 않음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RIGHT_RESULT` — 개인정보 권리 처리 결과 (PROPOSED) | 없음 | 권리 요청 처리 결과 | `id`: `V.ID.RIGHT_RESULT`; `request`: `O.RIGHT_REQUEST`; `state`: `E.RIGHT_STATE`; `retention`: `V.RETENTION_REASON` (0..1); `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### I.04 보존 제한 안내 — 정의 수정

특정 자료/정보 삭제 요청에 대한 제한 규칙과 사유의 사용자 안내.

식별: 정확 요청/대상 + rule revision + 제한 scope + 안내 시점. 안내 자체는 보존 의무 증명이나 삭제 처리 결과가 아님. 필요한 근거·대상 연결.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.RETENTION_NOTICE` — 자료 또는 정보 삭제·보존 제한 안내 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.RETENTION_NOTICE`; `rule`: `O.RULE`; `fields`: `V.FIELD_KEY` (0..n); `reason`: `V.RETENTION_REASON`; `at`: `V.TIME` |

### I.05 운영 품질 기준 — 구성 수정

정확 서비스 운영 지표에 대해 정상/미달을 판정하는 기준.

식별: quality rule ID + metric + unit + comparator + threshold + version. 기존 threshold/unit만으로 방향(상한/하한), 측정 범위·집계 구간·최소 표본 부족. 자동 알림은 이 규칙과 검사 결과에 연결.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.QUALITY_RULE` — 운영 품질 기준 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.QUALITY_RULE`; `rule`: `O.RULE`; `unit`: `V.UNIT`; `threshold`: `V.MEASUREMENT` |

### I.06 운영 지표 측정값 — 구성 수정

정확 품질 기준이 지정한 측정 범위/기간에서 얻은 지표 값.

식별: sample_id + rule revision + measurement scope/window + time. 측정값/단위·표본·근거 명시. 측정 불능을 0으로 취급 금지. 측정값 자체는 운영 사건이나 대응 완료 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.QUALITY_SAMPLE` — 운영 지표 측정 결과 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.QUALITY_SAMPLE`; `rule`: `O.QUALITY_RULE`; `value`: `V.MEASUREMENT`; `at`: `V.TIME`; `evidence`: `O.EVIDENCE` |

### I.07 운영 기준 미달 사건 — 유지

정확 운영 기준 미달 또는 장애의 발생과 해결을 관리하는 사건.

식별: incident_id + rule/sample/issue + affected scope. 기준 미달 알림은 정확 사건·근거·대응 연결. 같은 원인 중복 알림 조건은 별도. 운영 전담 화면 추가를 필수화하지 않음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.OPS_INCIDENT` — 서비스 장애 또는 운영 기준 미달 사건 (PROPOSED) | 운영 사건 대응 상태 | 없음 | `id`: `V.ID.OPS_INCIDENT`; `sample`: `O.QUALITY_SAMPLE` (0..1); `issue`: `O.ISSUE` (0..1); `opened_at`: `V.TIME`; `closed_at`: `V.TIME` (0..1) |

### I.08 운영 조사·조치 기록 — 구성 수정

정확 운영 사건에 대해 담당 주체가 수행한 조사 또는 조치를 기록한 사건.

식별: response_id + incident + actor + action_kind + time. 조사/조치/종료 확인의 종류와 근거를 분리; 자유 서술만으로 종료 처리 금지. 별도 관리자 주체를 추가하지 않고 기존 사용자 역할/권한 또는 내부 시스템으로 귀속.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.OPS_RESPONSE` — 운영 담당자의 조사·개선 기록 (PROPOSED) | 없음 | 없음 | `id`: `V.ID.OPS_RESPONSE`; `incident`: `O.OPS_INCIDENT`; `operator`: `V.OPERATOR_KEY`; `summary`: `V.NOTICE_TEXT`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

## J. 조건부 기능

### J.01 자동 조회 설정 — 조건부 유지

정확 외부 조회 대상·차원·시간 범위·빈도 및 알림 조건의 설정 후보.

식별: monitor_id + owner + target + version. 기본 범위 미채택. 별도 채택 시 공개 정보 조회만 기본 후보; 인증 유지 방식 제외. 실제 외부 실행 허용 아님.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR` — 자동 조회 설정 후보 — 기본 범위 미채택 (CONDITIONAL) | 조건부 자동 조회 설정 상태 | 결과 인지 상태 · 외부 접근 자원 폐기 확인; `C.RESULT_CHECK` | `id`: `V.ID.MONITOR`; `owner`: `O.ACCOUNT`; `target`: `O.TARGET_OBSERVATION`; `fields`: `O.NATIVE_FIELD_SPEC` (1..n); `method`: `E.MONITOR_METHOD`; `starts_at`: `V.TIME`; `ends_at`: `V.TIME`; `interval`: `V.SECONDS`; `channel`: `V.ALERT_CHANNEL` (0..1); `destination`: `V.ALERT_DESTINATION` (0..1); `state`: `E.MONITOR_STATE`; `version`: `V.VERSION`; `alert_rule`: `O.MONITOR_ALERT_RULE` |

### J.02 자동 조회 편집 내용 — 조건부 유지

자동 조회 설정을 생성/수정하기 전 편집값의 묶음.

식별: 정확 편집 슬롯 + 대상 설정/version(기존 수정 시). MONITOR는 설정의 식별·상태 정본; EDIT는 부분값. 기본 범위 미채택.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR_EDIT` — 자동 조회 설정의 미저장 후보값 (CONDITIONAL) | 없음 | 필드 값 존재 상태 · 필드 변경 의도 · 개별 필드 검사 판정 | `owner`: `O.ACCOUNT`; `target`: `O.TARGET_OBSERVATION` (0..1); `fields`: `O.NATIVE_FIELD_SPEC` (0..n); `method`: `E.MONITOR_METHOD` (0..1); `starts_at`: `V.TIME` (0..1); `ends_at`: `V.TIME` (0..1); `interval`: `V.SECONDS` (0..1); `channel`: `V.ALERT_CHANNEL` (0..1); `destination`: `V.ALERT_DESTINATION` (0..1); `alert_rule`: `O.MONITOR_ALERT_RULE` (0..1) |

### J.03 자동 조회 알림 조건 — 조건부 유지

관측 변화 중 알림을 발생시킬 차원과 조건.

식별: 소속 monitor 설정/버전의 rule 슬롯. 4개 공통 bool만으로 native 차원 강제 금지. 정확 허용 차원별 조건을 채택 시 확정.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR_ALERT_RULE` — 조건부 자동 조회 알림 조건 (CONDITIONAL) | 없음 | 없음 | `receipt_changed`: `V.BOOL`; `review_changed`: `V.BOOL`; `publication_changed`: `V.BOOL`; `recruitment_changed`: `V.BOOL` |

### J.04 자동 조회 변화 알림 — 조건부 유지

자동 조회 설정이 허용한 정확 변화가 확인되었을 때의 전달 기록.

식별: alert_id + monitor/version + change + destination/channel + time. 실제 전달 성공과 발생 조건 구분. 기본 서비스 범위 아님. 운영 기준 미달 알림과 목적이 다름.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR_ALERT` — 조건부 상태 변화 알림 (CONDITIONAL) | 없음 | 없음 | `id`: `V.ID.MONITOR_ALERT`; `monitor`: `O.MONITOR`; `change`: `O.OBS_CHANGE`; `channel`: `V.ALERT_CHANNEL`; `at`: `V.TIME` |

### J.05 인증 유지 위험 안내 — 조건부 유지

조건부 인증 유지 범위와 만료·위험을 설명하는 안내.

식별: monitor/version + rule + until + notice. 위험 안내는 인증 유지 승인 자체나 법적 허용 근거 아님. 인증 유지 자동 모니터링 기본 제외.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR_RISK` — 조건부 인증 유지 위험 안내 후보 (CONDITIONAL) | 없음 | 없음 | `id`: `V.ID.MONITOR_RISK`; `monitor`: `O.MONITOR`; `rule`: `O.RULE`; `until`: `V.TIME`; `notice`: `V.NOTICE_TEXT` |

### J.06 자동 조회 종료 정리 결과 — 조건부 유지

조건부 자동 조회의 실행 종료, 접근 차단, 자원 폐기 판정을 각각 기록한 결과.

식별: monitor/version + 정확 자원 + cleanup result. 세션 정리 판정과 공통 검사 구조를 가질 수 있으나 조회 스케줄 종료와 세션 폐기는 다른 효과. 기본 범위 미채택.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.MONITOR_CLEANUP` — 조건부 자동 조회 종료·인증 정리 확인 후보 (CONDITIONAL) | 없음 | 외부 접근 자원 폐기 확인 | `id`: `V.ID.MONITOR_CLEANUP`; `monitor`: `O.MONITOR`; `stopped`: `E.CHECK`; `access_blocked`: `E.CHECK`; `discarded`: `E.CHECK`; `evidence`: `O.EVIDENCE` (0..n); `at`: `V.TIME` |

### J.07 작업 공간 — 조건부 유지

별도 채택되는 작업 공간의 관리 단위.

식별: workspace_id + owner. 기존 레슨/계정만으로 MVP 수행 가능. 별도 작업 공간 기능 필요성 미입증; 기본 범위에 추가하지 않음.

| 기존 정확 용어 / 의미 | 자체 상태 | 관련 판정·관측·문맥 | 구성 필드 및 값 타입 |
|---|---|---|---|
| `O.WORKSPACE` — 작업 공간 후보 (CONDITIONAL) | 조건부 작업 공간 관리 상태 | 없음 | `id`: `V.ID.WORKSPACE`; `owner`: `O.ACCOUNT`; `name`: `V.WORKSPACE_NAME` |

## K. 논리 문맥 8개
| 문맥 | 정확 키 | 연결 상태 | 의미 검토 |
|---|---|---|---|
| `C.RESULT_CHECK` 결과 확인 문맥 | 확인 주체 + 정확 대상 ID 또는 멱등 키 + 질문/필드/목적 + 확인 세대 | 결과 인지 상태 | 확인 기록은 호출자/대상/질문/세대별. NOT_CHECKED는 기록 부재 투영, UNKNOWN 후 재확인은 새 세대. |
| `C.INTERNAL_COMMAND` 내부 명령 문맥 | owner + 명령 종류 + 정확 대상 + 멱등 키 + 정규 입력 digest | 내부 명령의 처리 정본 · 결과 인지 상태 | 공통 명령 처리 계약이며 기존 요청 객체와 중복 상태 정본을 만들지 않는다. |
| `C.EXTRACTION_RUN` 원본 정보 추출 처리 문맥 | owner + 편집 ID + 편집 revision + 자료 ID/revision 집합 + 추출 요청 ID | 자료 정보 추출 처리 단계 · 기준 버전 정합 상태 · 결과 인지 상태 | 추출 요청 식별과 정확 편집·자료 revision·후보 집합을 연결. 후보 없음과 실패 구별. |
| `C.MATERIAL_RECEIVE` 자료 수신 문맥 | owner + 수신 요청 ID + 자료 유형 + 입력 digest(가능 시) | 자료 수신 처리 단계 · 결과 인지 상태 | 수신 요청과 수신된 자료 ID 및 첨부 관계의 별도 결과를 연결. |
| `C.READ_REQUEST` 외부 조회 요청 문맥 | 요청 ID + 정확 대상 ID/후보 + 목적/조회 차원 + 권한 문맥(해당 시) | 외부 조회 요청 수명 · 결과 인지 상태 · 외부 관측 근거 품질 | 조회 요청 수명과 조회 판정 및 외부 관측값을 분리. 조회 실패가 외부 상태가 아님. |
| `C.EFFECT_SCOPE` 외부 효과 충돌 범위 | 환경 + 플랫폼 + 검증 외부 계정 ID + 정확 외부 객체/신규 slot + 겹치는 변경 영역 + 분쟁 episode ID(해당 시) | 외부 효과 충돌 영역 상태 · 동일 효과 영역 실행 예약 · 정확 효과 영역 쓰기 차단 · 개별 외부 효과 판정 | 플랫폼·공식 계정·대상/신규 slot·겹치는 변경 영역으로 식별. 활성 claim·불명 효과·분쟁 분리. |
| `C.EXTERNAL_ACCESS` 업무 한정 외부 접근 문맥 | owner + job + platform + auth_attempt + generation | 업무 한정 외부 접근 문맥 · 외부 예상 계정 일치 판정 · 유효 세션 접근 판정 · 시간 유효성 · 외부 접근 자원 폐기 확인 · 결과 인지 상태 | 외부 직접 인증 후 문맥 검증·허용 범위 확정/차단. 계정·job·generation·scope 일치 필요. |
| `C.VIEWER_GRANT` 일회 뷰어 접근 증표 문맥 | grant_id + owner + generation + purpose + expires_at | 일회용 뷰어 접근 증표 수명 · 시간 유효성 | 일회용 메모리 증표의 정확 소유자·세대·목적·만료·소비. 별도 세션/권한으로 취급하지 않음. |

## L. 70개 의미 필드 — 공통 40개·플랫폼 후보 30개
저장 및 편집 내용은 공통 스키마이고 구체 표현 문맥은 구별한다. 저장값/편집값/후보/외부 필드 규격은 별도 역할이다.

### 공통 레슨·모집 소개 (8)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.TITLE` 레슨 제목 — 강사가 저장 레슨 정보에 부여한 모집용 제목 | `V.L_TITLE` (1) | `F.LESSON_CONTENT.title` / `F.LESSON_EDIT_CONTENT.title` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SUBJECT` 레슨 분야 — 수업에서 가르치는 분야. 플랫폼 카테고리값과 별개 | `O.SUBJECT` (1) | `F.LESSON_CONTENT.subject` / `F.LESSON_EDIT_CONTENT.subject` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.DESCRIPTION` 레슨 상세 소개 — 레슨 제공 내용의 설명 | `V.L_DESCRIPTION` (1) | `F.LESSON_CONTENT.description` / `F.LESSON_EDIT_CONTENT.description` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SUMMARY` 레슨 요약 — 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | `V.L_SUMMARY` (1) | `F.LESSON_CONTENT.summary` / `F.LESSON_EDIT_CONTENT.summary` | 레슨 요약(공통)과 클래스/강사 프로필 요약(외부 규격)은 의미 대조 후 매핑, 자동 동일시 금지. |
| `LF.DELIVERY_MODE` 수업 진행 방식 — 대면/비대면 등 수업 제공 방식. 모집 형태와 별개 | `E.DELIVERY_MODE` (1) | `F.LESSON_CONTENT.delivery_mode` / `F.LESSON_EDIT_CONTENT.delivery_mode` | 대면/비대면/혼합 제공 방식; 모집 형태와 별개. |
| `LF.GROUP_MODE` 모집 형태 — 개인/그룹 등 모집 단위 형태 | `E.GROUP_MODE` (1) | `F.LESSON_CONTENT.group_mode` / `F.LESSON_EDIT_CONTENT.group_mode` | 개인/그룹 모집 형태; 수강 인원 조건과 검사 연결. |
| `LF.PARTICIPANT_COUNT` 수강 인원 — 해당 수업의 참여 수강생 수. 최소/최대/정원 구분 추가 확인 | `O.CAPACITY` (1) | `F.LESSON_CONTENT.participant_count` / `F.LESSON_EDIT_CONTENT.participant_count` | 인원 복합값. min/max/정원의 정확 의미를 구별. |
| `LF.AUDIENCE_DESCRIPTION` 대상 수강생 설명 — 레슨을 모집하려는 수강생의 설명 | `V.L_AUDIENCE_DESCRIPTION` (1) | `F.LESSON_CONTENT.audience_description` / `F.LESSON_EDIT_CONTENT.audience_description` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |

### 강사 공개 소개 (7)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.INSTRUCTOR_DISPLAY_NAME` 강사 활동명 — 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | `V.L_INSTRUCTOR_DISPLAY_NAME` (1) | `F.LESSON_CONTENT.instructor_display_name` / `F.LESSON_EDIT_CONTENT.instructor_display_name` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.INSTRUCTOR_BIO` 강사 소개 — 레슨 제공자인 강사의 소개 | `V.L_INSTRUCTOR_BIO` (1) | `F.LESSON_CONTENT.instructor_bio` / `F.LESSON_EDIT_CONTENT.instructor_bio` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.EDUCATION_TEXT` 강사 학력 소개 — 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | `V.L_EDUCATION_TEXT` (1) | `F.LESSON_CONTENT.education_text` / `F.LESSON_EDIT_CONTENT.education_text` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.CAREER_TEXT` 강사 경력 소개 — 공개 소개용 경력 내용. 학력/자격과 별개 | `V.L_CAREER_TEXT` (1) | `F.LESSON_CONTENT.career_text` / `F.LESSON_EDIT_CONTENT.career_text` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SKILL_TEXT` 강사 보유 기술 소개 — 강사가 공개할 기술 설명. 레슨 분야와 별개 | `V.L_SKILL_TEXT` (1) | `F.LESSON_CONTENT.skill_text` / `F.LESSON_EDIT_CONTENT.skill_text` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.QUALIFICATION_TEXT` 강사 자격 소개 — 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | `V.L_QUALIFICATION_TEXT` (1) | `F.LESSON_CONTENT.qualification_text` / `F.LESSON_EDIT_CONTENT.qualification_text` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.TRAINING_TEXT` 강사 교육 이수 소개 — 공개할 교육 이수 내용. 학력/경력과 별개 | `V.L_TRAINING_TEXT` (1) | `F.LESSON_CONTENT.training_text` / `F.LESSON_EDIT_CONTENT.training_text` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |

### 장소·수업 조건 (9)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.REGION` 수업 가능 지역 — 강사가 수업 가능한 지리 영역 | `O.REGION` (1) | `F.LESSON_CONTENT.region` / `F.LESSON_EDIT_CONTENT.region` | 지역 분류, 실제 장소 주소 또는 협의 여부와 별개. |
| `LF.VENUE_NAME` 수업 장소명 — 실제 수업 장소의 명칭 | `V.L_VENUE_NAME` (1) | `F.LESSON_CONTENT.venue_name` / `F.LESSON_EDIT_CONTENT.venue_name` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.VENUE_ADDRESS` 수업 장소 주소 — 실제 수업 장소의 주소 | `V.L_VENUE_ADDRESS` (1) | `F.LESSON_CONTENT.venue_address` / `F.LESSON_EDIT_CONTENT.venue_address` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.VENUE_NEGOTIABLE` 수업 장소 협의 가능 여부 — 수강생과 수업 장소 협의가 가능한지 여부 | `V.BOOL` (1) | `F.LESSON_CONTENT.venue_negotiable` / `F.LESSON_EDIT_CONTENT.venue_negotiable` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SESSION_DURATION` 회당 수업 시간 — 한 회 수업에 제공하는 시간 | `V.MINUTES` (1) | `F.LESSON_CONTENT.session_duration` / `F.LESSON_EDIT_CONTENT.session_duration` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SESSION_COUNT` 총 수업 횟수 — 전체 수업 과정에 포함되는 회차 수 | `V.POS_COUNT` (1) | `F.LESSON_CONTENT.session_count` / `F.LESSON_EDIT_CONTENT.session_count` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.DELIVERY_PROCEDURE` 레슨 제공 절차 설명 — 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | `V.L_DELIVERY_PROCEDURE` (1) | `F.LESSON_CONTENT.delivery_procedure` / `F.LESSON_EDIT_CONTENT.delivery_procedure` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.STUDENT_PREPARATION` 수강생 준비사항 — 수강생이 수업 전 준비할 사항 | `V.L_STUDENT_PREPARATION` (1) | `F.LESSON_CONTENT.student_preparation` / `F.LESSON_EDIT_CONTENT.student_preparation` | 수강 준비 물품/조건의 의미를 수강 전 요청과 구별; 플랫폼 매핑 근거 필요. |
| `LF.BEFORE_LESSON_REQUEST` 수강 전 요청사항 — 수업 시작 전에 수강생에게 요구할 사항 | `V.L_BEFORE_LESSON_REQUEST` (1) | `F.LESSON_CONTENT.before_lesson_request` / `F.LESSON_EDIT_CONTENT.before_lesson_request` | 수강 전 요청사항. 준비사항과 실제 규격이 동일할 때에만 명시 매핑. |

### 가격·기본 제공 (5)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.PRICE_AMOUNT` 레슨 가격 금액 — 정확 가격 적용 단위와 결합한 레슨 제공 금액. 금액만으로 변환 불가 | `V.AMOUNT` (1) | `F.PRICE.amount` / `F.PRICE_EDIT.amount` | 가격 복합값의 하위 슬롯. 가격 기준/통화 없는 단독 금액으로 저장 가격 확정 금지. |
| `LF.PRICE_BASIS` 레슨 가격 적용 단위 — PRICE_AMOUNT가 적용되는 과금 기준. 실제 필요 단위 추가 확인 | `E.PRICE_BASIS` (1) | `F.PRICE.basis` / `F.PRICE_EDIT.basis` | 정확 가격 슬롯 및 수업 시간/횟수에 결합. |
| `LF.PRICE_CURRENCY` 레슨 가격 통화 — 가격 금액의 통화. 국내 서비스에서 통화 선택 UI 채택 미정 | `V.CURRENCY` (1) | `F.PRICE.currency` / `F.PRICE_EDIT.currency` | 정확 가격 슬롯의 통화 코드. |
| `LF.INCLUDED_ITEMS` 레슨 기본 포함 항목 — 기본 레슨 가격에 포함된 제공 항목 | `V.L_INCLUDED_ITEMS` (0..n) | `F.LESSON_CONTENT.included_items` / `F.LESSON_EDIT_CONTENT.included_items` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.PRICE_NOTE` 가격 참고 설명 — 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | `V.L_PRICE_NOTE` (1) | `F.LESSON_CONTENT.price_note` / `F.LESSON_EDIT_CONTENT.price_note` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |

### 시간·연락·검색 (7)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.AVAILABILITY` 수업 제공 가능 시간 — 강사가 수업을 제공할 수 있는 시간 범위. 외부 최초 일정과 별개 | `O.WEEKLY_SLOT` (0..n) | `F.LESSON_CONTENT.availability` / `F.LESSON_EDIT_CONTENT.availability` | 수업 제공 가능 주간 시간. 실제 일정과 다름. |
| `LF.CONTACT_AVAILABILITY` 연락 가능 시간 — 문의 연락을 받을 수 있는 시간 범위 | `O.WEEKLY_SLOT` (0..n) | `F.LESSON_CONTENT.contact_availability` / `F.LESSON_EDIT_CONTENT.contact_availability` | 연락 가능한 주간 시간. 수업 시간과 다름. |
| `LF.CONTACT_PHONE` 모집 연락용 전화번호 — 강사가 모집 정보에 제공할 전화번호. 로그인/인증 번호와 별개 | `V.CONTACT_PHONE` (1) | `F.LESSON_CONTENT.contact_phone` / `F.LESSON_EDIT_CONTENT.contact_phone` | 공개 모집 연락처. 인증 전화번호와 별개. |
| `LF.CONTACT_PUBLIC` 연락처 공개 여부 — 해당 모집 연락처를 공개할지의 결정. 실제 플랫폼 허용 별도 | `V.BOOL` (1) | `F.LESSON_CONTENT.contact_public` / `F.LESSON_EDIT_CONTENT.contact_public` | 공개 결정값이지 외부 공개 확인 상태 아님. |
| `LF.WEBSITE_URL` 공개 소개 웹사이트 링크 — 강사/레슨을 소개하기 위해 공개할 웹사이트 URL | `V.URL` (1) | `F.LESSON_CONTENT.website_url` / `F.LESSON_EDIT_CONTENT.website_url` | 정확 소속 슬롯의 의미값. 동일 표현 형식이나 유사 라벨만으로 다른 의미 필드와 합치지 않음. |
| `LF.SEARCH_KEYWORD` 검색 키워드 — 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | `V.L_SEARCH_KEYWORD` (0..n) | `F.LESSON_CONTENT.search_keyword` / `F.LESSON_EDIT_CONTENT.search_keyword` | 검색용 키워드, 표시 태그와 자동 통합 금지. |
| `LF.TAG` 레슨 태그 — 모집 정보에 부여할 태그 후보 목록 | `V.L_TAG` (0..n) | `F.LESSON_CONTENT.tag` / `F.LESSON_EDIT_CONTENT.tag` | 모집 태그, 검색 키워드와 자동 통합 금지. |

### 반복 항목 내용 (4)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.CURRICULUM_SESSION_TEXT` 회차별 커리큘럼 설명 — 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | `V.L_CURRICULUM_SESSION_TEXT` (1) | `F.CURRICULUM.content` / `F.CURRICULUM.content`; 반복 항목 필수 | 회차 ID·부모 revision 필수. |
| `LF.FAQ_QUESTION` FAQ 질문 — 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | `V.L_FAQ_QUESTION` (1) | `F.FAQ.question` / `F.FAQ.question`; 반복 항목 필수 | 정확 FAQ 항목 ID 필수, 보완 질문과 다름. |
| `LF.FAQ_ANSWER` FAQ 답변 — 정확 질문 항목에 대응하는 답변 문구 | `V.L_FAQ_ANSWER` (1) | `F.FAQ.answer` / `F.FAQ.answer`; 반복 항목 필수 | 정확 FAQ 항목 ID 필수. |
| `LF.PORTFOLIO_VIDEO_DESCRIPTION` 포트폴리오 영상 설명 — 지정 포트폴리오 영상에 대한 설명 | `V.L_PORTFOLIO_VIDEO_DESCRIPTION` (1) | `F.PORTFOLIO.description` / `F.PORTFOLIO.description`; 반복 항목 필수 | 정확 포트폴리오/영상 사용 관계 ID와 함께 지정. |

### 플랫폼 패키지·옵션 후보 (5)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.PACKAGE_WORK_DAYS` 크몽 작업 기간 후보 — 크몽 작업 기간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.DAYS` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.PACKAGE_REVISION_COUNT` 수정 가능 횟수 후보 — 수정 가능 횟수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.ZERO_COUNT` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.PACKAGE_PRICE` 패키지별 가격 후보 — 패키지별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `O.PRICE` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 정확 패키지 부모/가격 슬롯 필수. |
| `LF.PACKAGE_DESCRIPTION` 패키지 설명 후보 — 패키지 설명 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.PACKAGE_DESCRIPTION` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.EXTRA_OPTION` 추가 옵션 조건 후보 — 추가 옵션 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `O.EXTRA_OPTION` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 정확 옵션 및 부모 상품/패키지와 옵션 구성 규칙. |

### 플랫폼 클래스·대상 조건 후보 (6)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.CLASS_SUMMARY` 클래스 요약 후보 — 클래스 요약 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.CLASS_SUMMARY` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.CLASS_APPROVAL_MESSAGE` 클래스 승인 메시지 후보 — 클래스 승인 메시지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.CLASS_APPROVAL_MESSAGE` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.CLASS_NOTICE` 클래스 공지 후보 — 클래스 공지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.CLASS_NOTICE` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.LESSON_PURPOSE` 레슨 목적 후보 — 레슨 목적 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.LESSON_PURPOSE` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.AGE_BAND` 대상 연령대 후보 — 대상 연령대 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.AGE_BAND` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.GENDER_CONDITION` 대상 성별 조건 후보 — 대상 성별 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.GENDER_CONDITION` (1) | 플랫폼 후보; 공통 저장 없음 | 외부 후보; 실제 서비스 범위/필요성 별도 검증. |

### 플랫폼 프로필·공개 조건 후보 (10)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.EMPLOYEE_COUNT` 직원 수 후보 — 직원 수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.ZERO_COUNT` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.FAX` 팩스 연락처 후보 — 팩스 연락처 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.FAX` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.PRICE_PUBLIC` 가격 공개 여부 후보 — 가격 공개 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.BOOL` (1) | 플랫폼 후보; 공통 저장 없음 | 가격 공개 선택이지 외부 실제 공개 관측 아님. |
| `LF.FIELD_BIO` 분야별 프로필 소개 후보 — 분야별 프로필 소개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.FIELD_BIO` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 정확 분야/프로필 부모를 지정해야 함. |
| `LF.SERVICE_CONDITION` 제공 서비스 상세 조건 후보 — 제공 서비스 상세 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.TEXT` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.TUTOR_CHANNEL` 튜터 채널 후보 — 튜터 채널 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.TUTOR_CHANNEL` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.PROFILE_EVENT` 프로필 이벤트 문구 후보 — 프로필 이벤트 문구 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.PROFILE_EVENT` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.ACTIVITY_AREA` 활동 가능 범위 후보 — 활동 가능 범위 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.ACTIVITY_AREA` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.AGE_PUBLIC` 인증 연령대 공개 후보 — 인증 연령대 공개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.BOOL` (1) | 플랫폼 후보; 공통 저장 없음 | 연령 공개 선택이지 외부 실제 공개 관측 아님. |
| `LF.CAREER_CATEGORY` 이력 분류 후보 — 이력 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.CAREER_CATEGORY` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |

### 플랫폼 커리큘럼 후보 (3)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.CURRICULUM_STAGE` 커리큘럼 단계 후보 — 커리큘럼 단계 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.CURRICULUM_STAGE` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.CURRICULUM_DURATION` 커리큘럼별 시간 후보 — 커리큘럼별 시간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.MINUTES` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.CURRICULUM_PRICE` 커리큘럼별 가격 후보 — 커리큘럼별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `O.PRICE` (1) | 플랫폼 후보; 공통 저장 없음; 플랫폼 부모 필수 | 정확 커리큘럼 부모와 가격 조건의 단위 지정. |

### 플랫폼 게시글·분류 후보 (6)
| LF ID / 뜻 | 정확 값 형식 | 소속 저장/편집 슬롯 | 후보 의미 검토 |
|---|---|---|---|
| `LF.OPEN_CHAT` 오픈채팅 공개 링크 후보 — 오픈채팅 공개 링크 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.OPEN_CHAT` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.POST_PREFIX` 게시물 말머리 후보 — 게시물 말머리 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.POST_PREFIX` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.POST_TRACKBACK` 엮인글 허용 여부 후보 — 엮인글 허용 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.BOOL` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.POST_NOTIFICATION` 게시글 알림 설정 후보 — 게시글 알림 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.BOOL` (1) | 플랫폼 후보; 공통 저장 없음 | 공식 플랫폼 규격 후보; exact native type/field/parent 및 변환·지원 근거 확인 전 공통 저장 필드로 승격 금지. |
| `LF.POST_PUBLIC` 게시물 공개 설정 후보 — 게시물 공개 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `V.BOOL` (1) | 플랫폼 후보; 공통 저장 없음 | 게시글 공개 설정 후보, 실제 외부 공개와 별개. |
| `LF.CATEGORY` 플랫폼별 분류 후보 — 플랫폼별 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | `O.PLATFORM_CATEGORY` (1) | 플랫폼 후보; 공통 저장 없음 | 정확 플랫폼 분류 체계·코드·공식 규칙; 공통 레슨 분야와 별개. |

## M. 상태·판정·관측 관련 개념 전체 60개
| 상태 ID / 이름 | 종류·정확 귀속 | V0.9 허용 코드 (의미 수정안은 별도) | 검토 연결 |
|---|---|---|---|
| `ST.VISIT_LIFECYCLE` 접속 문맥 수명 | object_state; O.VISIT | `OPEN`, `CLOSED` | A.01 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.ACCOUNT_LIFECYCLE` 서비스 계정 존속 | object_state; O.ACCOUNT | `OPEN`, `DELETION_PENDING`, `CLOSED` | A.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.ACCOUNT_ACCESS_POLICY` 계정 접근 제한 | object_state; O.ACCOUNT | `ENABLED`, `LOCKED` | A.02 ; ENABLED를 '접근 허용'으로 번역하지 않고 '계정 자체 잠금 없음'으로 정의. 실제 접근은 인증·권한·세션 검사에서 계산. |
| `ST.CREDENTIAL_BINDING` 인증 수단 연결 유효성 | object_state; O.PASSWORD_BINDING \| O.PROVIDER_BINDING | `BOUND`, `REVOKED` | A.08 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.AUTH_ATTEMPT_PHASE` 인증 시도 처리 단계 | object_state; O.AUTH_ATTEMPT \| O.EXTERNAL_AUTH | `STARTED`, `CHALLENGE_REQUIRED`, `VERIFIED`, `REJECTED`, `CANCELED`, `EXPIRED` | A.09 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.KNOWLEDGE` 결과 인지 상태 | context_state; C.RESULT_CHECK | `NOT_CHECKED`, `WAITING`, `UNKNOWN`, `KNOWN` | A.01, A.09, F.02, G.02, I.02, J.01 C.RESULT_CHECK, C.INTERNAL_COMMAND, C.EXTRACTION_RUN, C.MATERIAL_RECEIVE, C.READ_REQUEST, C.EXTERNAL_ACCESS; NOT_CHECKED는 확인 기록 부재의 투영. 한 확인 세대의 UNKNOWN 뒤 새 확인은 새 세대 WAITING; 동일 기록의 UNKNOWN→WAITING 전이로 보존하지 않음. |
| `ST.SESSION_GRANT` 세션 접근 부여 상태 | object_state; O.SESSION \| O.EXTERNAL_SESSION | `ISSUED`, `BLOCKED` | A.10 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.TIME_VALIDITY` 시간 유효성 | derived_assessment; expires_at 또는 until에서 파생 | `WITHIN_LIMIT`, `EXPIRED` | A.09, A.10, G.01 C.EXTERNAL_ACCESS, C.VIEWER_GRANT; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.SESSION_ACCESS` 유효 세션 접근 판정 | derived_assessment; 세션 부여·만료·권한 검사에서 파생 | `ALLOWED`, `DENIED`, `UNKNOWN` | A.10 C.EXTERNAL_ACCESS; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.CLEANUP_KNOWLEDGE` 외부 접근 자원 폐기 확인 | derived_assessment; 종료 조건·실제 자원 할당/폐기 근거·C.RESULT_CHECK에서 파생 | `NOT_REQUIRED`, `PENDING`, `CONFIRMED`, `UNKNOWN` | A.10, H.10, J.01, J.06 C.EXTERNAL_ACCESS; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.LESSON_MANAGEMENT` 저장 레슨 관리 상태 | object_state; O.LESSON | `MANAGED`, `RETIRED` | C.07 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EDIT_LIFECYCLE` 편집 문맥 수명 | object_state; O.NEW_EDIT \| O.EXISTING_EDIT \| O.INPUT_EDIT | `OPEN`, `SAVED`, `DISCARDED` | C.09, F.05 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EDIT_DIRTY` 편집 변경 여부 | derived_assessment; 편집값 비교에서 파생 | `UNCHANGED`, `CHANGED`, `UNKNOWN` | C.09, F.05 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.FIELD_PRESENCE` 필드 값 존재 상태 | derived_assessment; LF 및 정확 저장/편집 슬롯 | `UNSET`, `PRESENT`, `EMPTY_COLLECTION` | C.04, C.07, C.08, C.09, C.11, C.12, C.13, C.14, C.15, F.04, F.05, F.09, J.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.FIELD_EDIT_INTENT` 필드 변경 의도 | command_value; 편집 변경 명령의 정확 필드 슬롯; 객체 자체 상태 아님 | `UNCHANGED`, `SET_VALUE`, `REMOVE_VALUE`, `REPLACE_LIST`, `ADD_ITEM`, `REMOVE_ITEM` | C.04, C.08, C.09, F.05, J.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.FIELD_CHECK_RESULT` 개별 필드 검사 판정 | derived_assessment; O.INPUT_CHECK 및 기타 검사 근거에서 파생 | `NOT_EVALUATED`, `PASS`, `FAIL`, `UNKNOWN`, `NOT_APPLICABLE` | C.01, C.02, C.04, C.06, C.07, C.08, C.09, C.11, C.12, C.13, C.14, C.15, F.04, F.05, F.09, J.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.VALUE_COMPLETENESS` 복합값 구성 완결성 | derived_assessment; 복합값 필수 구성에서 파생 | `EMPTY`, `PARTIAL`, `COMPLETE` | C.04, C.08 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.SCOPED_MEMBERSHIP` 부모-하위 항목 소속 | derived_assessment; 실제 소속 관계에서 파생 | `MEMBER`, `NOT_MEMBER` | C.08, C.11, C.12, C.13, C.14, C.15, D.03 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.MATERIAL_RETENTION` 자료 보존 상태 | object_state; O.MATERIAL_* | `RETAINED`, `REMOVED` | D.02 ; REMOVED는 정확 자료 제거 확인. 접근 차단/이용 관계 제거와 물리 삭제·보존 제한을 구분. 필요 보존 근거 외 자료 삭제 tombstone 강제 없음. |
| `ST.RELATION_LIFECYCLE` 관리·사용 연결 상태 | derived_assessment; O.ACCOUNT_LINK \| O.LESSON_LINK \| O.USE_*의 현재 관계 정본 | `LINKED`, `UNLINKED` | D.03, E.02, E.05 ; 관계 존재/해제는 관계 정본에서 파생. 생성 전은 객체 부재, 해제는 관계 종료이며 자료/외부 대상 삭제 아님. |
| `ST.MATERIAL_USE_PERMISSION` 자료 이용 허용 판정 | derived_assessment; 권리 진술·공개 결정·공식 정책에서 파생 | `ALLOWED`, `DENIED`, `UNKNOWN` | D.03, D.04, D.05 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.VERSION_RELATION` 기준 버전 정합 상태 | derived_assessment; 현재 버전/참조 관계에서 파생 | `CURRENT`, `STALE`, `UNKNOWN` | C.09, C.10, F.02, F.04, F.05, F.07, F.09, F.10, F.11, F.12, F.14, G.01, H.07 C.EXTRACTION_RUN; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.SELECTION_LIFECYCLE` 업무 범위 선택 문맥 | object_state; O.SELECTION | `OPEN`, `REMOVED`, `FROZEN` | F.01 ; FROZEN은 정확 수락 관계 및 범위 고정에서 결정. 독립적으로 상태값을 변경하여 승인 고정으로 만들지 않는다. |
| `ST.PREPARATION` 대상별 업무 준비 상태 | legacy_composite_projection; O.JOB의 준비 버전; 새 독립 축 및 참조 관계에서 파생 | `UNPREPARED`, `PREPARING`, `ISSUES`, `READY`, `HELD`, `EXCLUDED`, `STALE`, `CONSUMED` | F.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.PREPARATION_BLOCKERS` 준비/수락 차단 조건 집합 | derived_assessment; 정확 준비/수락/실행 문맥의 필요한 검사에서 파생 | `INPUT_MISSING`, `INPUT_INVALID`, `INPUT_UNCERTAIN`, `CONFLICT`, `IDENTITY_UNRESOLVED`, `AUTH_REQUIRED`, `ACCOUNT_MISMATCH`, `PERMISSION_UNCONFIRMED`, `POLICY_BLOCKED`, `APPROVAL_REQUIRED`, `STALE_VERSION`, `EFFECT_DISPUTED`, `OTHER_VERIFIED_ISSUE` | F.02, F.04, H.08 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.TARGET_RESOLUTION` 외부 작업 대상 식별 판정 | derived_assessment; O.GOAL/O.SELECTION의 정확 목표·대상 판정 문맥 | `UNRESOLVED`, `EXACT_NEW`, `EXACT_EXISTING`, `AMBIGUOUS` | E.04, F.01, F.02, F.03, H.08 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.APPROVAL_APPLICABILITY` 승인 적용 가능성 | derived_assessment; 정확 승인 결정/현재 대상·버전·범위·평가시점 | `VALID`, `INVALID`, `UNKNOWN` | G.01 ; 거절/철회/버전 불일치/시간 만료 각각은 원인. VALID/INVALID/UNKNOWN은 정확 현재 scope 판정이고 과거 수락의 불변 기록을 재평가해 덮지 않음. |
| `ST.COMMAND_COMMIT` 내부 명령의 처리 정본 | object_state; O.SAVE_NEW_REQUEST \| O.SAVE_EXISTING_REQUEST \| O.LINK_REQUEST \| O.EXEC_REQUEST \| O.OPS_INQUIRY | `RECEIVED`, `PROCESSING`, `COMMITTED`, `REJECTED`, `NO_COMMIT_PROVEN` | G.02 C.INTERNAL_COMMAND; 명령 종류별 COMMITTED의 효과를 정의. 실행 요청의 수락과 외부 쓰기 효과 분리. 기존 요청에 owner/key/payload binding이 없는 부분 보완. |
| `ST.WORK_LIFECYCLE` 수락 대상 업무 수명 | object_state; O.JOB 수락·실행 축 | `NOT_ACCEPTED`, `ACCEPTED`, `RUNNING`, `FENCING`, `ENDED` | F.02, G.03 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.WRITE_ATTEMPT_PHASE` 외부 쓰기 시도 수명 | object_state; O.WRITE_ATTEMPT | `RESERVED`, `IN_FLIGHT`, `ENDED` | H.01 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EFFECT_ASSESSMENT` 개별 외부 효과 판정 | derived_assessment; 정확 목표·논리 효과·시도별 O.EFFECT_RESULT의 최신 근거 판정 | `NOT_ATTEMPTED`, `CONFIRMED`, `NOT_OCCURRED`, `UNKNOWN` | F.03, H.01, H.04 C.EFFECT_SCOPE; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.READ_REQUEST_PHASE` 외부 조회 요청 수명 | context_state; C.READ_REQUEST | `PENDING`, `OBSERVED`, `UNAVAILABLE` |  C.READ_REQUEST; PENDING/OBSERVED/UNAVAILABLE에는 처리와 관측 결과가 섞임. 요청의 자체 수명 PENDING/ENDED 및 정확 조회 판정(필요 관측 확보/미확보/부분 확보)으로 분리 권장. V0.9 코드 유지 후 P05에서 정합성 대조. |
| `ST.OBSERVATION_QUALITY` 외부 관측 근거 품질 | observation_projection; O.OBSERVATION/O.TARGET_OBSERVATION의 정확 관측 기록과 C.READ_REQUEST 최신 시도 투영 | `UNOBSERVED`, `OBSERVED`, `UNAVAILABLE`, `DISPUTED`, `IDENTITY_UNKNOWN` | E.04, H.03, H.05 C.READ_REQUEST; 관측 원기록과 마지막 조회 시도 품질의 현재 투영을 분리. 각 차원별 최근 유효 관측 유지. |
| `ST.OBS_RECEIPT` 외부 접수 관측값 | immutable_observation_value; O.OBSERVATION.receipt | `NOT_SUBMITTED`, `SUBMITTED`, `UNKNOWN`, `NOT_APPLICABLE` | H.03, H.05 ; UNKNOWN/NOT_APPLICABLE은 native 접수 상태가 아니라 인지/적용 여부. 실제 상태 코드와 증거·적용 판정 분리. 기존 표현은 표시 호환 투영으로만. |
| `ST.OBS_REVIEW` 외부 심사 관측값 | immutable_observation_value; O.OBSERVATION.review | `NOT_APPLICABLE`, `PENDING`, `APPROVED`, `REJECTED`, `UNKNOWN` | H.03, H.05 ; PENDING/APPROVED/REJECTED는 외부 확인된 적용 차원 값. UNKNOWN/NOT_APPLICABLE은 근거 또는 적용 판정으로 분리. 공식 native 허용값 강제 금지. |
| `ST.OBS_PUBLICATION` 외부 공개 관측값 | immutable_observation_value; O.OBSERVATION.publication | `PUBLIC`, `NOT_PUBLIC`, `UNKNOWN`, `NOT_APPLICABLE` | H.03, H.05 ; PUBLIC/NOT_PUBLIC과 미확인/미적용 구분. 사용자의 공개 범위 결정은 실제 관측 상태 아님. |
| `ST.OBS_RECRUITMENT` 외부 모집 가능 관측값 | immutable_observation_value; O.OBSERVATION.recruitment | `AVAILABLE`, `UNAVAILABLE`, `UNKNOWN`, `NOT_APPLICABLE` | H.03, H.05 ; 모집 가능/불가능 관측과 조회 미확인/미적용 분리. 실사용자 문의·판매 성공 보장 아님. |
| `ST.NATIVE_STATE_KNOWLEDGE` 플랫폼 고유 상태 확인 | derived_assessment; 공식 native 관측 기록/최신 투영 | `UNKNOWN`, `OBSERVED`, `DISPUTED` | E.01, E.03, H.03, H.05 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.RECRUITMENT_GOAL_ASSESSMENT` 사용자 모집 목표 판정 | derived_assessment; 개별 목표와 관측에서 파생 | `UNKNOWN`, `NOT_REACHED`, `CONFIRMED` | F.03 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.JOB_RESULT_ASSESSMENT` 대상 업무 결과 판정 | derived_assessment; O.JOB의 정확 승인 목표별 O.JOB_RESULT 최신 투영 | `PENDING`, `COMPLETE`, `NOT_EXECUTED`, `NO_EFFECT`, `PARTIAL_CONFIRMED`, `EFFECT_UNKNOWN`, `READ_OBSERVED`, `READ_UNAVAILABLE`, `GUIDANCE_DELIVERED`, `RESTRICTED` | F.02, H.09 ; 종료 업무의 결과를 목표 종류별 판정으로 표현. 혼합 목표를 단일 성공/실패 상태에 넣지 않는다. 확인된 효과 수·불명/미발생/미시도 근거 보존. |
| `ST.EFFECT_DISPUTE` 외부 효과 충돌 영역 상태 | derived_assessment; C.EFFECT_SCOPE의 활성 분쟁 episode | `CLEAR`, `DISPUTED` | F.03, H.01, H.04 C.EFFECT_SCOPE; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.ISSUE_RESOLUTION` 문제 해결 여부 | derived_assessment; O.ISSUE \| O.QUESTION의 현재 해결 판정; 불변 발생/검사 기록에서 파생 | `OPEN`, `RESOLVED`, `SUPERSEDED` | F.07, H.07, H.08 ; SUPERSEDED는 버전 대체로 현재 문제의 적용이 종료됨을 뜻하며 해결 성공(RESOLVED)과 구분. |
| `ST.VALUE_DECISION` 후보값 사용 의사 | decision_projection; N.EXTRACT \| N.ALTERNATIVE | `UNDECIDED`, `USE`, `REJECT`, `DEFER` | F.10, F.12 ; 후보값의 불변 사용 결정과 현재 결정 투영 구분. UNDECIDED는 결정 기록 부재. USE와 반영 완료 분리. |
| `ST.CONFLICT_CHOICE` 저장 버전 충돌 선택 | decision_projection; N.CONFLICT | `UNDECIDED`, `SAVED`, `EDIT`, `DEFER` | F.11 ; 선택 SAVED를 '현재 저장값 선택'으로 정확히 번역. 저장 완료(SAVED)와 같은 코드 문자열이라도 다른 타입. |
| `ST.RIGHT_REQUEST_PHASE` 권리 요청 처리 단계 | object_state; O.RIGHT_REQUEST | `RECEIVED`, `VERIFYING`, `PROCESSING`, `CLOSED` | I.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.RIGHT_RESULT_ASSESSMENT` 권리 요청 처리 결과 | immutable_assessment_value; O.RIGHT_RESULT | `FULFILLED`, `RESTRICTED`, `REJECTED`, `UNKNOWN` | I.03 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.INCIDENT_LIFECYCLE` 운영 사건 대응 상태 | object_state; O.OPS_INCIDENT | `OPEN`, `CLOSED` | I.07 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.MONITOR_LIFECYCLE` 조건부 자동 조회 설정 상태 | object_state; O.MONITOR | `DRAFT`, `RUNNING`, `BLOCKED`, `STOPPED` | J.01 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.WORKSPACE_LIFECYCLE` 조건부 작업 공간 관리 상태 | object_state; O.WORKSPACE | `MANAGED`, `RETIRED` | J.07 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.PREP_PHASE` 준비 처리 단계 | object_state; O.JOB의 정확 준비 세대 | `UNPREPARED`, `PREPARING`, `ASSESSED` | F.02 ; 준비 처리와 검사 판정은 별도. ASSESSED가 READY 아님. 입력 변경/새 처리는 준비 세대 구분. |
| `ST.PREP_DISPOSITION` 준비 대상 처분 | object_state; O.JOB의 정확 준비 세대 | `INCLUDED`, `HELD`, `EXCLUDED` | F.02 ; 보류·제외의 최소 적용 단위는 정확 영향받는 목표/필드/변경 영역이다. JOB 단위는 필요한 경우 집계. 모든 플랫폼 또는 모든 목표 일괄 차단 금지. |
| `ST.PREP_READINESS` 검토 준비 충족 판정 | derived_assessment; O.JOB 준비 세대의 검사 결과 | `NOT_EVALUATED`, `READY`, `NOT_READY`, `UNKNOWN` | F.02 ; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.ACCOUNT_MATCH` 외부 예상 계정 일치 판정 | derived_assessment; O.EXTERNAL_AUTH/O.EXTERNAL_SESSION/C.EXTERNAL_ACCESS의 예상 계정과 검증 근거 | `NOT_EVALUATED`, `MATCH`, `MISMATCH`, `UNKNOWN`, `NOT_APPLICABLE` | A.09, A.10, E.01, F.02, F.06 C.EXTERNAL_ACCESS; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.APPROVAL_WITHDRAWAL` 수락 전 승인 철회 | object_state; O.INFO_APPROVAL \| O.EXEC_APPROVAL \| O.RETENTION_APPROVAL의 ACCEPT 결정 | `NOT_WITHDRAWN`, `WITHDRAWN` | G.01 ; 이름을 '승인 철회 여부'로 조정. INFO/EXEC는 수락 전만 철회, RETENTION은 별도 채택 시 유효 기간 내 철회·후속 접근 차단 가능. |
| `ST.WRITE_CLAIM` 동일 효과 영역 실행 예약 | derived_assessment; C.EFFECT_SCOPE의 활성 쓰기 예약 | `UNCLAIMED`, `CLAIMED` |  C.EFFECT_SCOPE; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EFFECT_WRITE_BLOCKERS` 정확 효과 영역 쓰기 차단 | derived_assessment; C.EFFECT_SCOPE의 현재 검사 | `ACTIVE_CLAIM`, `UNKNOWN_EFFECT`, `DISPUTED` | F.02, F.03, H.01, H.04 C.EFFECT_SCOPE; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EXTRACTION_PHASE` 자료 정보 추출 처리 단계 | context_state; C.EXTRACTION_RUN | `RECEIVED`, `RUNNING`, `COMPLETED`, `FAILED` |  C.EXTRACTION_RUN; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.MATERIAL_RECEIVE_PHASE` 자료 수신 처리 단계 | context_state; C.MATERIAL_RECEIVE | `RECEIVING`, `RECEIVED`, `REJECTED` |  C.MATERIAL_RECEIVE; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.EXTERNAL_ACCESS_PHASE` 업무 한정 외부 접근 문맥 | context_state; C.EXTERNAL_ACCESS | `HUMAN`, `VERIFYING`, `VERIFIED`, `BLOCKED` |  C.EXTERNAL_ACCESS; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |
| `ST.VIEWER_GRANT_LIFECYCLE` 일회용 뷰어 접근 증표 수명 | context_state; C.VIEWER_GRANT | `ISSUED`, `CONSUMED`, `REVOKED` |  C.VIEWER_GRANT; 기존 V0.9의 정확 귀속·값·독립성 기준 유지. 해당 객체/문맥 및 적용 조건은 정의와 함께 검토. |

## N. 원자값 표현 유형별 묶음
404개 원자값을 형식별로 정리한다. 이 묶음은 의미가 다른 문자열·숫자·ID의 자동 통합을 뜻하지 않는다. 290개 typed ID는 기존 namespace와 legacy trace 유지. 세부 값 검증 규격은 플랫폼/동작 근거 후 확정.
| 표현 유형 | 수량 | 정확 타입 |
|---|---:|---|
| unicode-text | 54 | `V.TEXT` 일반 문자열; `V.NONEMPTY` 공백만이 아닌 문자열; `V.ERROR_DETAIL` 비밀 없는 오류 설명; `V.PUBLIC_NAME` 공개 표시명; `V.SOURCE_POSITION` 근거 자료 내 위치; `V.POLICY_TEXT` 약관 또는 규칙 본문; `V.NOTICE_TEXT` 비밀 없는 안내 문구; 상태나 근거 대체 금지; `V.SEARCH_QUERY` 정확 조회 대상에 적용하는 검색 조건; `V.RETENTION_REASON` 보존 의무와 제한 사유; `V.REASON` 정확 요청·결정 사유; `V.LOCATOR` 검토 가능한 근거 위치; 비밀 제외; `V.NATIVE_FIELD_LABEL` 외부 필드 표시명 후보; 동일성 근거 아님; `V.PACKAGE_TITLE` 가격 패키지 이름; `V.PACKAGE_DESCRIPTION` 패키지별 제공 조건 설명; `V.OPTION_TITLE` 추가 옵션 제목; `V.OPTION_DESCRIPTION` 추가 옵션 설명; `V.CLASS_SUMMARY` 외부 클래스 요약 후보; `V.CLASS_APPROVAL_MESSAGE` 클래스 승인 메시지 후보; `V.CLASS_NOTICE` 클래스 공지 후보; `V.LESSON_PURPOSE` 수강 목적 후보; `V.AGE_BAND` 대상 연령대 후보; `V.GENDER_CONDITION` 대상 성별 조건 후보; 기본 범위 미채택; `V.TUTOR_CHANNEL` 튜터 채널 후보; 공식 의미 미확정; `V.POST_PREFIX` 게시물 말머리 후보; `V.PROFILE_EVENT` 프로필 이벤트 문구 후보; `V.FIELD_BIO` 분야별 프로필 소개 후보; `V.ACTIVITY_AREA` 서비스 활동 가능 범위 후보; `V.CAREER_CATEGORY` 경력 항목 분류 후보; `V.CURRICULUM_STAGE` 커리큘럼 단계 이름; `V.WORKSPACE_NAME` 별도 작업 공간 표시명; `V.L_TITLE` 강사가 저장 레슨 정보에 부여한 모집용 제목; `V.L_INSTRUCTOR_DISPLAY_NAME` 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개; `V.L_DESCRIPTION` 레슨 제공 내용의 설명; `V.L_SUMMARY` 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개; `V.L_INSTRUCTOR_BIO` 레슨 제공자인 강사의 소개; `V.L_AUDIENCE_DESCRIPTION` 레슨을 모집하려는 수강생의 설명; `V.L_VENUE_NAME` 실제 수업 장소의 명칭; `V.L_VENUE_ADDRESS` 실제 수업 장소의 주소; `V.L_CURRICULUM_SESSION_TEXT` 지정 회차에서 진행할 수업 내용. 회차 번호 필수; `V.L_DELIVERY_PROCEDURE` 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요; `V.L_STUDENT_PREPARATION` 수강생이 수업 전 준비할 사항; `V.L_SEARCH_KEYWORD` 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음; `V.L_TAG` 모집 정보에 부여할 태그 후보 목록; `V.L_FAQ_QUESTION` 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분; `V.L_FAQ_ANSWER` 정확 질문 항목에 대응하는 답변 문구; `V.L_BEFORE_LESSON_REQUEST` 수업 시작 전에 수강생에게 요구할 사항; `V.L_EDUCATION_TEXT` 공개 소개용 학력 내용. 인증 증빙 자체와 별개; `V.L_CAREER_TEXT` 공개 소개용 경력 내용. 학력/자격과 별개; `V.L_PORTFOLIO_VIDEO_DESCRIPTION` 지정 포트폴리오 영상에 대한 설명; `V.L_INCLUDED_ITEMS` 기본 레슨 가격에 포함된 제공 항목; `V.L_PRICE_NOTE` 가격의 적용 조건에 관한 설명. 금액/단위와 별개; `V.L_SKILL_TEXT` 강사가 공개할 기술 설명. 레슨 분야와 별개; `V.L_QUALIFICATION_TEXT` 공개할 자격에 관한 설명. 공식 증빙 제출과 별개; `V.L_TRAINING_TEXT` 공개할 교육 이수 내용. 학력/경력과 별개 |
| nonempty-text | 5 | `V.SERVICE_LOGIN_NAME` 자체 서비스 로그인 아이디; 계정 ID와 다름; `V.EXTERNAL_LOGIN_NAME` 외부 공식 로그인 아이디; 찾아you 전달 금지; `V.FILE_NAME` 제공 파일 이름; 파일 동일성 자체 아님; `V.HASH_ALGORITHM` 해시 알고리즘 이름; `V.UNIT` 정확 측정 단위 |
| secret-text | 4 | `V.SERVICE_PASSWORD` 자체 서비스 인증용 원문 비밀번호; 저장·로그 금지; `V.EXTERNAL_PASSWORD` 외부 공식 로그인 비밀번호; 찾아you 수집·저장·로그 금지; `V.OTP` 공식 일회 인증 코드; 외부 코드 서비스 수집 금지; `V.EXTERNAL_OTP` 외부 공식 추가 인증용 일회 코드 |
| secret-opaque | 6 | `V.PASSWORD_VERIFIER` 비밀번호 일치 여부 검증 자료; 원문 비밀번호 아님; `V.CHALLENGE` 일회 인증 도전값; `V.ASSERTION` 공식 인증 응답 증명; `V.SESSION_TOKEN` 서비스 로그인 세션 접근 증표; URL·로그 금지; `V.EXTERNAL_SESSION_TOKEN` 격리 업무용 외부 접근 증표; 메모리 한정, URL·로그·DB 금지; `V.EXTERNAL_CHALLENGE` 외부 공식 추가 인증 도전값 |
| email-text | 1 | `V.EMAIL` 전자메일 주소 |
| phone-text | 3 | `V.AUTH_PHONE` 공식 인증용 전화번호; 공개 연락처와 구분; `V.CONTACT_PHONE` 모집 문의용 전화번호; `V.FAX` 모집용 팩스 연락처 |
| opaque-id | 15 | `V.AUTH_PROVIDER_KEY` 인증 제공자 식별값; `V.AUTH_SUBJECT_KEY` 해당 제공자 내 인증 주체 식별값; `V.OPERATOR_KEY` 운영 담당자 식별값; `V.SUBJECT_KEY` 권리 요청 대상 정보주체 제한 참조값; `V.IDEMPOTENCY_KEY` 동일 요청 중복 수락 방지 키; `V.CATEGORY_CODE` 분류 체계 내부의 분류 코드; `V.TAXONOMY_KEY` 분류 체계 ID; `V.REGION_CODE` 지역 체계 내 코드; `V.RULE_KEY` 정확 규칙 식별값; `V.SOURCE_KEY` 근거 출처 식별값; `V.ALERT_CHANNEL` 조건부 알림 채널 참조; `V.ALERT_DESTINATION` 조건부 승인 수신 대상 참조; `V.NATIVE_FIELD_KEY` 플랫폼 내 공식 필드 식별값 후보; `V.CLAIM_KEY` 팀원 조사 주장 ID; 공식 필드 ID 아님; `V.JOB_KEY` 대상별 업무 식별값 |
| bytes | 1 | `V.BINARY` 파일 내용 바이트 |
| mime-type | 1 | `V.MIME` 파일 내용 미디어 형식 |
| nonnegative-integer | 3 | `V.BYTE_COUNT` 파일 바이트 수; `V.ZERO_COUNT` 0 이상의 개수; `V.POSITION` 목록 내 순번 |
| opaque-text | 4 | `V.DIGEST` 지정 알고리즘으로 계산한 내용 해시; `V.EXTERNAL_KEY` 외부 객체 식별값 후보; 타입·계정·근거와 결합; `V.EXTERNAL_ACCOUNT_KEY` 공식 인증 뒤 관측한 외부 계정 식별값; 로그인 아이디 아님; `V.PAGE_TOKEN` 동일 조회의 다음 페이지 증표 |
| uri | 2 | `V.URL` 웹 자원 주소; `V.OPEN_CHAT` 공개 모집 오픈채팅 링크 |
| offset-datetime | 1 | `V.TIME` 시점 및 시간대 포함 날짜·시각 |
| iso-date | 1 | `V.DATE` 달력 날짜 |
| hh:mm:ss | 1 | `V.LOCAL_TIME` 하루 중 현지 시각 |
| iana-zone | 1 | `V.TIME_ZONE` 시간대 식별값 |
| positive-integer | 5 | `V.SECONDS` 기간 초수; `V.MINUTES` 기간 분수; `V.DAYS` 기간 일수; `V.POS_COUNT` 1 이상의 개수; `V.VERSION` 같은 객체의 변경 순서 |
| nonnegative-decimal | 1 | `V.AMOUNT` 통화 단위 금액 |
| iso-4217 | 1 | `V.CURRENCY` 통화 코드 |
| boolean | 1 | `V.BOOL` 참 또는 거짓 |
| registry-id | 2 | `V.FIELD_KEY` 정의된 정확 개별 필드 ID; 임의 문자열 금지; `V.NATIVE_TYPE_KEY` 플랫폼 고유 후보 유형 ID |
| decimal | 1 | `V.MEASUREMENT` 운영 지표 측정값 |
| typed-object-id | 290 | JSON 원장 전수 목록 참조 |

## O. 열거값 39개 — 상태·설정·업무 종류·결정·판정 구별
| 타입 | 의미 | 분류 | 코드값 |
|---|---|---|---|
| `E.PLATFORM` | 조사 대상 플랫폼 | classification | `KMONG`: 크몽; `TALING`: 탈잉; `SOOMGO`: 숨고; `PROMPIE`: 프람피; `MULE`: 뮬; `HIPHOPPLAYA`: 힙합플레이야; `HIPHOPLE`: 힙합LE |
| `E.AUTH_METHOD` | 서비스 인증 방식 후보 | configuration | `PASSWORD`: 아이디/비밀번호; `OTP`: 일회 코드; `FEDERATED`: 공식 인증 연계 |
| `E.AUTH_PURPOSE` | 서비스 인증 목적 | classification | `SIGNUP`: 가입; `LOGIN`: 로그인; `RECOVERY`: 복구 |
| `E.AUTH_STATE` | 인증 시도 상태 | mixed_legacy_state | `STARTED`: 시작; `CHALLENGE_REQUIRED`: 추가 인증 필요; `VERIFIED`: 검증 성공; `REJECTED`: 실패 확인; `CANCELED`: 취소; `EXPIRED`: 만료; `UNKNOWN`: 결과 불명 |
| `E.ACCOUNT_STATE` | 서비스 계정 상태 | mixed_legacy_state | `ACTIVE`: 사용 가능; `LOCKED`: 접근 제한; `DELETION_PENDING`: 삭제 중; `CLOSED`: 종료 |
| `E.SESSION_STATE` | 세션 접근 상태 | mixed_legacy_state | `ACTIVE`: 접근 가능; `BLOCKED`: 접근 차단; `EXPIRED`: 만료; `DISCARDED`: 폐기 확인; `UNKNOWN`: 결과 불명 |
| `E.CHOICE` | 승인 또는 동의 결정 | decision_value | `ACCEPT`: 명시 승인; `REJECT`: 명시 거절 |
| `E.REQUEST_STATE` | 요청 처리 상태 | mixed_legacy_state | `RECEIVED`: 수신; `ACCEPTED`: 수락; `REJECTED`: 거절; `APPLIED`: 반영 확인; `NOT_APPLIED`: 미반영 확인; `UNKNOWN`: 반영 불명; `DONE`: 종료 |
| `E.CHECK` | 검사 판정 | immutable_assessment | `PASS`: 조건 충족; `FAIL`: 조건 불충족; `UNKNOWN`: 근거 부족; `NOT_APPLICABLE`: 해당 없음 |
| `E.DELIVERY_MODE` | 수업 진행 방식 | configuration | `IN_PERSON`: 대면; `REMOTE`: 비대면; `HYBRID`: 둘 다 |
| `E.GROUP_MODE` | 모집 형태 | configuration | `INDIVIDUAL`: 개인; `GROUP`: 그룹 |
| `E.PRICE_BASIS` | 가격 적용 단위 | value_component | `PER_SESSION`: 회당; `PER_HOUR`: 시간당; `PER_COURSE`: 과정 전체 |
| `E.PURPOSE` | 자료 이용 목적 | relation_attribute | `COVER`: 대표 이미지; `PROFILE`: 프로필 이미지; `BODY`: 본문 자료; `PORTFOLIO`: 포트폴리오; `CURRICULUM`: 커리큘럼 자료; `SOURCE`: 추출 원문; `VIDEO`: 레슨 영상; `AUDIO`: 레슨 음원 |
| `E.DISCLOSURE` | 자료 공개 범위 | decision_value | `PRIVATE`: 서비스 내부 이용; `TARGET_PLATFORM`: 승인된 플랫폼 필드; `PUBLIC_RECRUITMENT`: 승인 모집 내용 공개 |
| `E.RIGHTS` | 자료 권리 진술 | statement_value | `PERMITTED`: 사용 권한 보유 진술; `DENIED`: 불허; `UNKNOWN`: 근거 불명 |
| `E.ORIGIN` | 항목값 출처 | provenance | `USER`: 사용자 제공; `EXTRACTED`: 추출; `CONVERTED`: 변환; `OBSERVED`: 외부 관측; `CORRECTED`: 사용자 정정 |
| `E.VALUE_DECISION` | 후보값 사용 결정 | decision_value | `USE`: 사용; `REJECT`: 거절; `DEFER`: 보류 |
| `E.WORK_KIND` | 외부 업무 종류 | classification | `CREATE`: 신규 객체 생성; `ADD_RELATION`: 모집 관계 추가; `UPDATE`: 기존 정보 변경; `BUMP`: 동일 공고 노출 최신화; `EXTEND`: 유효기간 연장 후보; `FIRST_REVIEW`: 최초 심사 제출; `REVISION_REVIEW`: 재심사; `READ_IDENTITY`: 식별 조회; `READ_CONTENT`: 내용 조회; `READ_STATUS`: 상태 조회; `VERIFY_EFFECT`: 효과 확인; `DRAFT`: 임시저장 후보; `FIRST_SCHEDULE`: 최초 일정 후보; `REPRESENTATIVE`: 대표 서비스 지정 후보 |
| `E.JOB_STATE` | 대상 업무 내부 상태 | mixed_legacy_state | `PREPARING`: 준비; `NEEDS_INPUT`: 보완; `NEEDS_AUTH`: 인증; `NEEDS_APPROVAL`: 승인; `READY`: 수락 가능; `HELD`: 보류; `EXCLUDED`: 제외; `ACCEPTED`: 수락; `EXECUTING`: 시도; `VERIFYING`: 효과 확인; `FINISHED`: 종료; `UNKNOWN`: 진행 불명 |
| `E.EFFECT` | 개별 외부 효과 판정 | assessment_value | `CONFIRMED`: 독립 확인; `NOT_OCCURRED`: 미발생 확인; `UNKNOWN`: 효과 불명; `NOT_ATTEMPTED`: 미시도 |
| `E.OBSERVATION` | 외부 조회 상태 | mixed_legacy_observation | `OBSERVED`: 관측 확보; `UNAVAILABLE`: 조회 불가; `CONFLICTING`: 상충; `IDENTITY_UNKNOWN`: 대상 불명 |
| `E.RECEIPT` | 접수 상태 | observed_value | `NOT_SUBMITTED`: 미접수 확인; `SUBMITTED`: 접수 확인; `UNKNOWN`: 미확인 |
| `E.REVIEW` | 심사 상태 | observed_value | `NOT_APPLICABLE`: 심사 없음; `PENDING`: 심사 중; `APPROVED`: 승인; `REJECTED`: 반려; `UNKNOWN`: 미확인 |
| `E.PUBLICATION` | 공개 상태 | observed_value | `PUBLIC`: 공개; `NOT_PUBLIC`: 비공개; `UNKNOWN`: 미확인 |
| `E.RECRUITMENT` | 모집 가능 상태 | observed_value | `AVAILABLE`: 모집 가능; `UNAVAILABLE`: 모집 불가; `UNKNOWN`: 미확인 |
| `E.APPROVAL` | 승인 유효성 | mixed_legacy_state | `VALID`: 현재 버전과 범위에 유효; `WITHDRAWN`: 수락 전 철회; `STALE`: 불일치; `REJECTED`: 거절 |
| `E.ISSUE` | 문제 종류 | classification | `MISSING`: 누락; `UNCERTAIN`: 값 불확실; `FORMAT`: 규격 위반; `CONFLICT`: 제약 충돌; `AUTH`: 인증 실패/만료; `ACCOUNT_MISMATCH`: 계정 불일치; `PERMISSION`: 권한 부족; `POLICY`: 대행 허용 미확인; `IDENTITY`: 식별 불명; `APPROVAL`: 승인 무효; `DUPLICATE`: 중복 위험; `DELAY`: 지연 실행 위험; `INTERNAL_UNKNOWN`: 내부 결과 불명; `EFFECT_NOT_OCCURRED`: 효과 미발생; `EFFECT_UNKNOWN`: 효과 불명; `REVIEW_REJECTED`: 반려; `READ_FAILED`: 조회 불가; `SESSION_UNKNOWN`: 세션 정리 불명; `SERVICE_FAILURE`: 내부 장애; `STALE_VERSION`: 버전 충돌; `RETENTION`: 보존 제한 |
| `E.ERROR` | 실패 분류 | classification | `UNAUTHENTICATED`: 인증 없음/만료; `FORBIDDEN`: 권한 없음; `NOT_FOUND`: 정확 대상 없음; `INVALID_VALUE`: 값/구성 오류; `STALE_VERSION`: 버전 불일치; `DUPLICATE`: 동일 처리 위험; `PRECONDITION`: 전제 미충족; `POLICY_BLOCKED`: 정책·범위 미충족; `IO_FAILURE`: 입출력 실패; `OUTCOME_UNKNOWN`: 반영/효과 불명; `CONFLICT`: 상충; `EXPIRED`: 만료; `USER_REJECTED`: 사용자 거절 |
| `E.EVIDENCE` | 근거 유형 | classification | `USER`: 사용자 제공; `EXTRACTION`: 추출; `OFFICIAL_RULE`: 공식 규칙; `RESEARCH_CLAIM`: 조사 주장; `IDENTITY`: 식별 관측; `PERMISSION`: 권한 검증; `EXTERNAL_RESPONSE`: 외부 응답; `INDEPENDENT_READBACK`: 독립 재조회; `INTERNAL_RECEIPT`: 내부 처리; `SESSION`: 세션 정리; `OPERATIONS`: 운영 기록 |
| `E.RULE_KIND` | 규칙 종류 | classification | `FIELD`: 입력 규격; `WORKFLOW`: 절차; `EFFECT`: 효과 증거; `POLICY`: 대행 허용; `SCOPE`: 제공 범위; `PRIVACY`: 개인정보; `SESSION`: 세션; `IDENTITY`: 식별; `DUPLICATE`: 중복 방지; `QUALITY`: 품질 |
| `E.SUPPORT` | 지원 판정 | design_scope_classification | `PROPOSED`: 기획 후보; `MOCK_ONLY`: 모의 시험; `BLOCKED`: 외부 실행 차단; `OUT`: 범위 제외; `CONDITIONAL`: 별도 결정 |
| `E.RIGHT_KIND` | 정보 권리 종류 | classification | `READ`: 열람; `CORRECT`: 정정; `DELETE`: 삭제 |
| `E.RIGHT_STATE` | 권리 요청 상태 | mixed_legacy_state | `RECEIVED`: 접수; `VERIFYING`: 자격 검증; `PROCESSING`: 처리; `DONE`: 완료; `RESTRICTED`: 보존 제한; `REJECTED`: 권리 불인정; `UNKNOWN`: 불명 |
| `E.MONITOR_METHOD` | 자동 조회 방식 후보 | configuration | `PUBLIC`: 공개 정보 읽기; `AUTHENTICATED`: 인증 유지 |
| `E.MONITOR_STATE` | 자동 조회 설정 상태 | mixed_legacy_state | `DRAFT`: 작성; `RUNNING`: 실행; `BLOCKED`: 제한; `STOPPED`: 종료; `UNKNOWN`: 정리 불명 |
| `E.WEEKDAY` | 요일 | value_component | `MON`: 월요일; `TUE`: 화요일; `WED`: 수요일; `THU`: 목요일; `FRI`: 금요일; `SAT`: 토요일; `SUN`: 일요일 |
| `E.APPLY_SCOPE` | 변경 적용 범위 | decision_value | `TASK`: 이번 업무; `LESSON`: 원본 편집; `REUSABLE`: 재사용 적용값 후보 |
| `E.FOLLOWUP` | 후속 조치 종류 | classification | `SUPPLEMENT`: 보완; `AUTHENTICATE`: 인증; `REVIEW`: 재검토; `CHECK_EXISTING`: 기존 효과 확인; `PREPARE_REMAINDER`: 잔여 업무 준비; `HOLD`: 보류; `EXCLUDE`: 제외; `STOP`: 종료; `DIRECT`: 공식 직접 절차 |
| `E.VERSION_CHOICE` | 동시 수정 충돌 시 정확 값 선택 | decision_value | `SAVED`: 최신 저장값 유지; `EDIT`: 편집값을 새 기준에서 다시 적용; `DEFER`: 선택 보류 |

## P. 추적 무결성
기존 341개 legacy 객체 → 155개 정규화 객체 → 89개 검토 단위의 정확 매핑은 JSON 원장에 있다. 기존 후보별 review_flags와 V0.9 잔여 검토도 member_profiles에 보존했다. 누락/중복은 0건.
