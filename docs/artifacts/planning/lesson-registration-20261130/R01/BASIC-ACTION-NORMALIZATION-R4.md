# R4 기본 동작 정규화 검토 — R01 TASK-058

2026-11-30 · PR #69 · 검토 후보. R2/R3 및 모든 원본 행동 ID 보존. 정본 채택·DB·팀 IF·정책·제품 구현·실제 외부 실행 승인 아님.

## 1. 검토 구조

**기본 동작** (의미적 효과) + **대상/입력** (exact selector/type) + **규칙/상황** (버전/상태/값/관계/근거) + **주체** → 구체 서비스 행동과 출력/효과/오류.

동작 이름이 다르더라도 효과가 동일하고 대상·조건·주체만 다르면 같은 기본형 사용. 원본 서비스 행동 ID를 없애지 않는다. 원자성은 내부 연산/필드 수가 아니라 분리 가능한 서비스 의미 및 실패/권한/재시도 경계에 따른다. 불가분 트랜잭션의 여러 쓰기는 atomic group으로 결합. 불확실한 외부 절차는 원자형 부여하지 않음.

## 2. 기본 동작 후보 전수

| 기본형 | 의미 | 입력 → 출력 | 기존 계열 | 원본 행동 |
|---|---|---|---:|---:|
| 요청 (OP.REQUEST) | 지정 상대에게 목적과 실행 의사를 전달 | 요청 대상/명령 종류/범위/입력/상관 키 → 요청값 또는 전달 결과 | 48 | 61 |
| 제공 (OP.PROVIDE) | 지정 상대에게 정보·자료·응답·진술을 전달 | 제공할 정확 값 또는 자료/수신 대상/목적 → 전달값 또는 전달 결과 | 15 | 180 |
| 수신 (OP.RECEIVE) | 전달된 정보를 정확 수신 문맥에 받아들이고 수신 여부 확정 | 송신자/전달값/수신 문맥/상관 키 → 수신 결과/접수 참조 | 4 | 10 |
| 조회 (OP.READ) | 이미 존재하는 정확 정보 또는 그 목록을 읽음 | 대상 selector/조회 범위/권한/필요 필터 → 기존 값·목록·부재·불명 | 45 | 115 |
| 관측 (OP.OBSERVE) | 정확 외부 대상 또는 자원의 시점별 증거를 확보 | 대상/세대/시점/허용된 관측 경로 → 관측값과 출처·시점·근거 또는 불명 | 2 | 2 |
| 추출 (OP.EXTRACT) | 비정형 원문에서 지정 의미값의 후보를 도출 | 자료 버전/원문 위치/목표 슬롯·타입/필요성/세대 → 값 후보와 근거 또는 후보 없음/불명 | 1 | 40 |
| 변환 (OP.TRANSFORM) | 기존 구조화 의미값을 목표 표현·단위·스키마에 맞춤 | 정확 출처 값/목표 selector/규칙 버전 → 변환 후보 및 출처·규칙 또는 불명 | 2 | 71 |
| 비교 (OP.COMPARE) | 둘 이상 정확 값의 관계 또는 차이를 도출 | 비교 가능한 값/대상·버전/비교 기준 → 차이값 또는 비교 불가 | 3 | 3 |
| 산출 (OP.DERIVE) | 값의 계산·집계·범위 산출 등 새로운 파생 정보를 구함 | 정확 피연산자/연산·집계 규칙/범위 → 파생값 또는 산출 불가 | 4 | 4 |
| 검증 (OP.VALIDATE) | 대상에 적용되는 명시 규칙의 충족 여부를 판정 | 존재하는 selector/정확 context snapshot/규칙 집합·버전/필요 근거; 값 부재 허용 → 조건별 결과값+종합 판정+근거 | 16 | 292 |
| 결정 (OP.DECIDE) | 권한 있는 주체가 정확 후보/범위에서 선택·동의·거절·보류 의사를 정함 | 결정 대상/선택지/정확 버전·범위/주체 → 결정값 및 필요 참조 | 21 | 190 |
| 생성 (OP.CREATE) | 존재하지 않는 정확 대상/기록/관계를 생성 | 생성 슬롯/부모·owner/생성 데이터/키 → 새 식별 참조 또는 생성 효과 | 23 | 35 |
| 변경 (OP.CHANGE) | 존재하는 정확 대상의 값·관계 참조·상태 또는 상호작용 문맥을 변경 | 대상/기대 버전/변경값 또는 상태 전이/guard → 변경 효과와 새 상태·참조 또는 미반영/불명 | 21 | 103 |
| 제거 (OP.REMOVE) | 정확 관계의 종료/제거 또는 자원·정보의 실제 제거를 수행 | 정확 대상·종류/범위/권한/제거 전제 → 제거 효과 또는 미반영/불명 | 3 | 14 |
| 미분해 HOLD | 공식 외부 직접 절차 | 원자 효과 미확정 | 3 | 3 |
| 합계 | | | 211 | 1123 |

확정 저장, 발급, 승인, 로그인, 종료, 검색, 외부 등록 등은 구체 행동/업무 또는 원자 그룹이며 기본형과 구별한다. 선택은 결정, 화면 이동은 상호작용 문맥 변경, 논리 관리 종료는 변경, 실제 관계/자료 제거는 제거. 조회/관측은 입력·근거의 차이, 검증은 판정 출력, 결정은 주체의 선택 출력. 산출은 단순 값 변환·비교·검증이 아닌 계산/집계/범위 파생에만 사용.

## 3. 검증의 정확한 계약

- 대상: 존재하는 정확 필드 selector 또는 객체/관계/상황. 해당 값/인스턴스는 없을 수 있다.
- 입력: 정확 대상·버전·부모·상황 snapshot, 적용 규칙 집합과 버전, 조건의 피연산자 및 근거. ABSENT/UNKNOWN/빈 목록/null은 구별.
- 출력: 조건별 결과·이유·근거, 종합 판정. 조건별 구체 코드 (MISSING/SATISFIED/NOT_REQUIRED 등) 보존. 종합 결과 후보 PASS/FAIL/UNKNOWN/NOT_APPLICABLE.
- 효과: 판정값 생성만. 변경·저장·승인·수락·외부 실행을 함의하지 않음. 필요한 기록은 별도 계약.
- 70 필드 × 4 기존 CHECK 계열의 280 행동 ID를 **OP.VALIDATE + 대상 selector + rule parameter**에 연결. 독립 조건 실행/재사용은 기본형 증가 없이 표현.
- 필수 가격이 없음: 존재 조건 MISSING/FAIL, 의존 형식 조건 NOT_RUN. 가격 숫자가 있어도 가격 단위 의미 불명/충돌이면 UNKNOWN/FAIL. 공식 규칙 미확인 시 성공 금지. 종합 규칙은 검토 후보이며 신규 정책 채택 아님.

| 조건 | 예시 |
|---|---|
| 적용 | 수업 방식에 지역 필드가 적용되는가 |
| 존재 | 필요한 가격값이 입력됐는가 (없어도 판정 가능) |
| 형식·범위 | 금액 자료형, 허용 범위, 단위 표현 |
| 의미 | 회당/총액, 대상 정보가 정확한 의미인가 |
| 출처 | 입력값이 정확 원본·변환 근거와 일치하는가 |
| 정합성 | 가격·횟수·시간·다른 목표가 충돌하는가 |

## 4. 원자성 사례

| 기존 행동 | 구별 |
|---|---|
| 비밀번호 검증 | OP.VALIDATE → 결과/시도 상태 처리 OP.CHANGE; 비밀 폐기 OP.REMOVE 의무는 모든 결과 경로에 적용 |
| 실행 조건 검증 | 동일 OP.VALIDATE에 다수 규칙. 수락/외부 전송/성공 효과 별도 |
| 승인 | OP.DECIDE 결정값; 기록 보존/효력 적용은 정확 계약, 외부 실행 별도 |
| 확정 저장 | 최초 CREATE 또는 기존 CHANGE; 확정 버전/최신 참조/편집 SAVED/명령 결과 불가분 원자 그룹 |
| 외부 결과 확인 | OP.OBSERVE → OP.VALIDATE (필요한 비교 OP.COMPARE); 결과 기록은 별도 |
| 내부 레슨 삭제 | OP.CHANGE 관리 종료, 외부 게시물 제거 아님 |
| 자료 수신 | OP.RECEIVE와 자료 생성/저장 OP.CREATE 구별 |
| 직접 외부 등록 | 복합 절차 HOLD; 공식 단계 및 실제 범위가 확인되지 않음 |

## 5. 계열 전수 대조

| 기존 계열 | 수 | 기본형 | 분류 | 근거 |
|---|---:|---|---|---|
| ACT.VISIT | 1 | OP.REQUEST | SPLIT | 사람 접속 요청과 시스템 접속 발생 생성 분리. 사람을 발생 객체 생성자로 두지 않음. |
| ACT.READ_SUPPORT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CHOOSE_AUTH | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.DECIDE_TERMS | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.START_SIGNUP | 1 | OP.REQUEST | SPLIT | 가입 목적 인증 요청과 시스템 인증 시도 생성 분리. 실제 계정 생성 별도. |
| ACT.START_LOGIN | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.START_RECOVERY | 1 | OP.REQUEST | SPLIT | 복구 요청과 인증 시도 생성 분리. 복구 기능 채택 여부 유지. |
| ACT.SUBMIT_PASSWORD | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.SUBMIT_OTP | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.SUBMIT_FEDERATED | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.VERIFY_PASSWORD | 1 | OP.VALIDATE | SPLIT | 자격 검증 결과 생성, 시도 상태 전이, 비밀 폐기의 서로 다른 효과. 비밀은 성공/실패/불명 모두 폐기 조건 유지. |
| ACT.VERIFY_PROVIDER | 1 | OP.VALIDATE | BIND | 공급자 응답 규칙 검증과 인증 결과 고정/시도 종료를 분리하거나 불가분 기록으로 명시. |
| ACT.VERIFY_OTP | 1 | OP.VALIDATE | BIND | 코드 검증, 일회성 소비/시도 종료, 결과 고정의 원자 불변식 필요. |
| ACT.CREATE_ACCOUNT | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.BIND_PASSWORD | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.ISSUE_SESSION | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.READ_AUTH_ERROR | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.LOGOUT | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REVOKE_SESSION | 1 | OP.CHANGE | BIND | 정확 세션 grant 변경으로 접근 차단; 인증 증표 무효화와 실제 폐기 범위는 구별. 누락 target 복구 필요. |
| ACT.CHECK_ACCESS | 1 | OP.VALIDATE | MAP_CANDIDATE | 명시 조건 충족 여부 평가; 종류는 규칙 parameter; 다른 효과와 구별. |
| ACT.LIST_LESSONS | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_LESSONS | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.SELECT_LESSON | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.READ_LESSON | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CREATE_LESSON_EDIT_COPY | 2 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.REQUEST_LESSON_EDIT | 2 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_LESSON_SAVE | 2 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.SAVE_NEW | 1 | OP.CREATE | ATOMIC | 최초 레슨·확정 버전·최신 참조·편집 SAVED·명령 결과 원자 확정. 검증은 선행 결과/커밋 직전 재평가. |
| ACT.SAVE_EXISTING | 1 | OP.CHANGE | ATOMIC | 기준 버전 CAS 후 새 불변 버전·최신 참조·편집 SAVED·명령 결과 원자 확정. 이전 내용 직접 수정 금지. |
| ACT.DISCARD_LESSON_EDIT | 2 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.REQUEST_DELETE_LESSON | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.DELETE_LESSON | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.SNAPSHOT | 1 | OP.CREATE | BIND | 정확 승인 입력 범위 고정 기록. 단순 정확 원본 참조로 충분하면 별도 객체/복제 불필요; D02/IF HOLD. |
| ACT.READ_SUPPORT_AUTH | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CHOOSE_PLATFORM | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.CREATE_SELECTION | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.SELECT_ACCOUNT | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.SET_ACCOUNT | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.SELECT_TARGET | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.SET_TARGET | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.PREPARE_REQUEST | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.PREPARE_JOB | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.CREATE_GOAL | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.CREATE_INPUT_PLAN | 1 | OP.CREATE | BIND | 업무/목표별 exact 입력안 생성과 후보값 산출·변환·반영 구별. 전체 중간본 보존 미결. |
| ACT.READ_INPUT_PLAN | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_INPUT_CHECK | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CREATE_QUESTION | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.READ_QUESTION | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DECIDE_APPLY_SCOPE | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.PRICE_CONVERT | 1 | OP.TRANSFORM | MAP_CANDIDATE | 목표 표현 또는 단위로 값 매핑/변환; 저장과 구별. |
| ACT.READ_PRICE_CONVERSION | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.START_EXTERNAL_AUTH_REQUEST | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.START_EXTERNAL_AUTH | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.DIRECT_EXTERNAL_PASSWORD | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.DIRECT_EXTERNAL_OTP | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.CANCEL_EXTERNAL_AUTH | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.RECORD_EXTERNAL_AUTH | 1 | OP.VALIDATE | SPLIT | 외부 인증 결과 관측·검증과 인증 시도 상태 변경 구별. 공식 근거 미확정. |
| ACT.IDENTIFY_EXTERNAL_ACCOUNT | 1 | OP.DERIVE | BIND | 공식 식별 근거에서 참조값 산출; 동일 계정임을 규칙으로 검증하는 것은 별도. 외부 ID HOLD. |
| ACT.READ_EXTERNAL_ACCOUNT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REJECT_EXTERNAL_ACCOUNT | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.ISOLATE_EXTERNAL_SESSION | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.CHECK_EXTERNAL_PERMISSION | 1 | OP.VALIDATE | MAP_CANDIDATE | 명시 조건 충족 여부 평가; 종류는 규칙 parameter; 다른 효과와 구별. |
| ACT.READ_PERMISSION | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DIRECT_TERMS_READ | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DIRECT_TERMS_DECISION | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.DIRECT_VERIFICATION_DOCUMENT | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.REPORT_DIRECT | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.CHECK_PREREQUISITE | 1 | OP.VALIDATE | MAP_CANDIDATE | 명시 조건 충족 여부 평가; 종류는 규칙 parameter; 다른 효과와 구별. |
| ACT.REQUEST_TARGET_LOOKUP | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.OBSERVE_TARGET | 1 | OP.OBSERVE | MAP_CANDIDATE | 새로운 시점의 증거 확보; 독립 결과 검증과 구별. |
| ACT.READ_TARGET | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REJECT_TARGET | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.REQUEST_LINK | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.CREATE_LINK | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.REMOVE_LINK_REQUEST | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REMOVE_LINK | 1 | OP.REMOVE | MAP_CANDIDATE | 정확 대상 관계/자원 제거. 물리 삭제·관계 종료 범위 구분. |
| ACT.CREATE_DIFF | 1 | OP.COMPARE | BIND | 비교 결과 생성만 기본형. 독립 고정 비교 기록 필요성은 별도. |
| ACT.READ_DIFF | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_INFO_APPROVAL | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DECIDE_INFO | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.READ_EXEC_SCOPE | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DECIDE_EXEC | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.WITHDRAW_APPROVAL | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.INVALIDATE_APPROVAL | 1 | OP.VALIDATE | SPLIT | 버전 불일치에 따른 적용성 판정과 유효한 철회 기록/관계 변경 구별. 불변 승인 기록 직접 변경 금지. |
| ACT.CHECK_EXECUTION | 1 | OP.VALIDATE | RULE_SET | 권한/승인/중복/세대/정책/목표 규칙을 하나의 검증 기본형에 바인딩. 수락·실행 별도; 원자성은 검증 결과에 한정. |
| ACT.ACCEPT_EXECUTION | 1 | OP.CREATE | ATOMIC | 검증 통과 후 정확 승인/입력 고정 및 명령 수락 효과 원자 결합 후보. 외부 실행/성공 아님. |
| ACT.RECORD_ATTEMPT | 1 | OP.CREATE | BIND | 시도 기록 생성은 전송 또는 외부 효과 아님. 정확 예약/실제 전송 문맥과 결합 필요. |
| ACT.OBSERVE_STATUS | 1 | OP.OBSERVE | MAP_CANDIDATE | 새로운 시점의 증거 확보; 독립 결과 검증과 구별. |
| ACT.JUDGE_EFFECT | 1 | OP.VALIDATE | MAP_CANDIDATE | 명시 조건 충족 여부 평가; 종류는 규칙 parameter; 다른 효과와 구별. |
| ACT.UPDATE_LAST_OBS | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.CREATE_LAST_OBS | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.COMPARE_OBSERVATIONS | 1 | OP.COMPARE | MAP_CANDIDATE | 차이 또는 관계값 도출; 규칙 판정 별도. |
| ACT.READ_JOB | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_JOB_RESULT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_EFFECT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_LAST_OBS | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.OPEN_EXTERNAL_URL | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.REQUEST_STATUS_READ | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.READ_OBSERVATION | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CREATE_ISSUE | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.CREATE_FOLLOWUP | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.READ_ISSUE | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_FOLLOWUP | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_EFFECT_READ | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REMAINDER | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REJECTION_FIX | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REVIEW | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.HOLD_JOB | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.EXCLUDE_JOB | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.RECONSIDER_JOB | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.SET_HELD | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.SET_EXCLUDED | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.FINISH_JOB | 1 | OP.CHANGE | BIND | 종료 상태 전이와 결과 집계/기록의 불가분 여부 검토. 등록 성공과 작업 종료를 분리. |
| ACT.REQUEST_EXTERNAL_REVOKE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.BLOCK_EXTERNAL_SESSION | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.DISCARD_EXTERNAL_SESSION | 1 | OP.REMOVE | MAP_CANDIDATE | 정확 대상 관계/자원 제거. 물리 삭제·관계 종료 범위 구분. |
| ACT.VERIFY_CLEANUP | 1 | OP.VALIDATE | RULE_SET | 차단과 폐기 증거를 각각 조건으로 검증; 검증 자체는 차단/폐기 작업 수행 아님. |
| ACT.READ_CLEANUP | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_RIGHT_RESULT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.VERIFY_RIGHT_SCOPE | 1 | OP.VALIDATE | SPLIT | 자격·대리권·범위 검증 결과와 처리 상태 변경의 독립 효과. |
| ACT.MEASURE_QUALITY | 1 | OP.DERIVE | BIND | 정확 지표 계산 또는 관측에서 산출. 필요 기록 생성과 기준선 판정은 별도. |
| ACT.CREATE_OPS_INCIDENT | 1 | OP.CREATE | BIND | 운영 사건 생성과 기준선 검증/담당자 통지는 별도. 통지 성공 추정 금지. |
| ACT.OPS_RESPONSE | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.READ_OPS | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_WORKSPACE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.SELECT_WORKSPACE | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.SEARCH_LESSON | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.SEARCH_EXTERNAL | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.OPEN_DIRECT_PLATFORM | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.PROVIDE_MONITOR_CONFIG_VALUE | 8 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.RECEIVE_LESSON_SAVE | 2 | OP.RECEIVE | MAP_CANDIDATE | 전달값 접수/수신 사실; 처리 완료와 구별. |
| ACT.READ_LESSON_SAVE_RESULT | 2 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.RETRY_LESSON_SAVE | 2 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_LESSON_EDIT_DISCARD | 2 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.LEAVE_LESSON_EDIT | 2 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.CONTINUE_LESSON_EDIT | 2 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.BUILD_LESSON_EDIT_DIFF | 1 | OP.COMPARE | BIND | 기준/현재/편집 비교와 영향 범위 산출의 독립 출력 확인. |
| ACT.READ_LESSON_EDIT_DIFF | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_LIST_RETRY | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.DESELECT_PLATFORM | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.DIRECT_SIGNUP | 1 | HOLD | COMPOSITE_EXTERNAL_HOLD | 외부 직접 가입은 한 동작이 아닌 공식 절차. 사용자 요청/제공 및 외부 시스템 처리 분해 근거 미확정. |
| ACT.DIRECT_SETTLEMENT | 1 | HOLD | COMPOSITE_EXTERNAL_HOLD | 외부 정산 직접 절차는 공식 입력/단계 미확정. 결제 대행·민감값 수집 금지. |
| ACT.RECEIVE_LINK_REQUEST | 1 | OP.RECEIVE | MAP_CANDIDATE | 전달값 접수/수신 사실; 처리 완료와 구별. |
| ACT.READ_LINK_REQUEST | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_INPUT_EDIT | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.START_INPUT_EDIT | 1 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.RECEIVE_EXEC_REQUEST | 1 | OP.RECEIVE | MAP_CANDIDATE | 전달값 접수/수신 사실; 처리 완료와 구별. |
| ACT.READ_EXEC_REQUEST | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.BUILD_JOB_HISTORY | 1 | OP.READ | BIND | 기존 기록 조회와 새로운 집계 산출 구별. 대상 상태 변경 없음. |
| ACT.READ_JOB_HISTORY | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_DIRECT_DRAFT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.RETURN_DRAFT_JOB | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.CALCULATE_DELETE_IMPACT | 1 | OP.DERIVE | MAP_CANDIDATE | 계산·집계·범위 등 파생값 산출; 실제 변경 아님. |
| ACT.READ_DELETE_IMPACT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.CALCULATE_LINK_IMPACT | 1 | OP.DERIVE | MAP_CANDIDATE | 계산·집계·범위 등 파생값 산출; 실제 변경 아님. |
| ACT.READ_LINK_IMPACT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_ACCOUNT_LINK | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REMOVE_ACCOUNT_LINK | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.LEAVE_INPUT_EDIT | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.CONTINUE_INPUT_EDIT | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.DISCARD_INPUT_EDIT_REQUEST | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.DISCARD_INPUT_EDIT | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.READ_PRIVACY_RULE | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_ACCOUNT_LINK | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.RETURN_HOME | 1 | OP.CHANGE | MAP_CANDIDATE | 기존 정확 대상·상태·참조 또는 상호작용 문맥 변경; 외부 효과 추정 금지. |
| ACT.PROVIDE_IDENTITY_EVIDENCE | 1 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.REQUEST_DRAFT_SAVE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_DRAFT_READ | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_FIRST_SCHEDULE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REPRESENTATIVE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.READ_MONITOR_RISK | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.DECIDE_RETENTION | 1 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.READ_MONITOR_CONFIG | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_MONITOR_START | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_MONITOR_CHANGE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_MONITOR_EXCLUDE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.READ_MONITOR_ISSUE | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.READ_MONITOR_ALERT | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_MONITOR_STOP | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.WITHDRAW_RETENTION | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.READ_MONITOR_CLEANUP | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_OPS_INQUIRY | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.READ_RETENTION_NOTICE | 1 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.REQUEST_DRAFT_REVISION | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.REQUEST_REINCLUDE | 1 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.DIRECT_REGISTRATION | 1 | HOLD | COMPOSITE_EXTERNAL_HOLD | 직접 외부 등록 절차는 미채택 범위; 실제 외부 처리와 결과 확인 별도. 분해 근거 미확정. |
| ACT.FAMILY.PROVIDE_EDIT_VALUE | 80 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.FAMILY.SET_EDIT_VALUE | 80 | OP.CHANGE | BIND | 검증된 값 또는 선택된 후보를 exact 편집 슬롯에 반영. 확정본 직접 변경 아님. |
| ACT.FAMILY.EXTRACT_VALUE | 40 | OP.EXTRACT | BIND | 조건부 비정형 자료 후보 도출. 기존 입력에 결과값 존재 요구하는 오류 수정 후보. 정확 원문 및 edit generation 연결 G4. |
| ACT.FAMILY.DECIDE_EXTRACT_VALUE | 40 | OP.DECIDE | BIND | 사용/거절/보류의 결정과 편집 반영·확정 저장 분리. |
| ACT.FAMILY.PROVIDE_PLATFORM_VALUE | 70 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.FAMILY.BUILD_PLATFORM_VALUE | 70 | OP.TRANSFORM | CONDITIONAL_MODE | 동일 타입·표현이면 직접 바인딩/복사, 형식·단위 다르면 변환. 값을 입력안에 실제 반영하는 동작은 CHANGE/CREATE 별도. |
| ACT.FAMILY.READ_PLATFORM_VALUE | 70 | OP.READ | MAP_CANDIDATE | 기존 정보의 조회; 사용자/시스템 주체 및 정확 대상/범위 유지. |
| ACT.FAMILY.CHECK_REQUIRED | 70 | OP.VALIDATE | RULE_PARAMETER | 필수 조건은 검증 규칙의 변형. 정확 슬롯 selector 기준으로 값 부재도 판정. 기존 후보 필수 입력 오류 수정. |
| ACT.FAMILY.CHECK_FORMAT | 70 | OP.VALIDATE | RULE_PARAMETER | 형식·범위·단위·자료형은 명시 검증 규칙. 부재 슬롯에서 조건별 비적용/미실행/불명 구별. |
| ACT.FAMILY.CHECK_SOURCE | 70 | OP.VALIDATE | RULE_PARAMETER | 정확 값과 원본 근거·변환 규칙의 정합성. 새 원문 추출과 다름. |
| ACT.FAMILY.CHECK_CONFLICT | 70 | OP.VALIDATE | RULE_PARAMETER | 다른 정확 슬롯 값과 교차 조건. 비교값/규칙 분리, 실제 영향 범위만 결과. |
| ACT.FAMILY.CHOOSE_EDIT_SLOT | 40 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.FAMILY.DECIDE_CONFLICT | 40 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.FAMILY.DECIDE_ALTERNATIVE | 40 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.FAMILY.REQUEST_RIGHT | 3 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.FAMILY.SELECT_WORK_KIND | 4 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.FAMILY.REQUEST_EXECUTION | 3 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.FAMILY.PROVIDE_MATERIAL | 6 | OP.PROVIDE | MAP_CANDIDATE | 값·자료·진술을 상대에게 전달; 수신/저장/사실 검증과 분리. |
| ACT.FAMILY.RECEIVE_MATERIAL | 6 | OP.RECEIVE | SPLIT | 자료 수신 확인과 자료 객체 저장/생성 구별. 저장 실패·불명 가능. |
| ACT.FAMILY.ATTACH_MATERIAL | 12 | OP.CREATE | MAP_CANDIDATE | 정확 신규 대상/기록/관계 생성; 독립 식별 필요성 유지. |
| ACT.FAMILY.DETACH_MATERIAL | 12 | OP.REMOVE | MAP_CANDIDATE | 정확 대상 관계/자원 제거. 물리 삭제·관계 종료 범위 구분. |
| ACT.FAMILY.DECLARE_MATERIAL_RIGHT | 6 | OP.PROVIDE | BIND | 사용자의 권리 진술 제공과 시스템 기록/법적 권리 검증 구별. |
| ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | 6 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |
| ACT.FAMILY.REQUEST_MATERIAL_DETACH | 6 | OP.REQUEST | MAP_CANDIDATE | 실제 처리의 요청 의사/명령 전달; 수신·수락·효과와 분리. |
| ACT.FAMILY.SELECT_MATERIAL_PURPOSE | 6 | OP.DECIDE | MAP_CANDIDATE | 정확 후보/범위의 선택·동의·거절; 적용·저장과 구별. |

## 6. 추가 계약 및 상태 연결

24 공통 delta 동작 (기존 SAVE 두 ID 중복은 원장 구분), 6 검증 조건 정의, 26 상태 축의 52 전이 참조를 대조. 5 전이 미연결 보류. 동일 ID 중복 source를 원본 계약으로 연결하고 단순 합산하지 않음. READ self-loop는 상태 쓰기 금지. 구체 상태 guard/도달성/모든 write 연결은 G3/G4/G5에서 검증.

## 7. 검증 결과

기존 211개 계열 / 1123개 행동의 ID·주체·범위·정확 대상/입력/출력 signature·guard/effect/write·flag 전수 보존. 기본형 연결 208 계열/1120 행동, 복합 절차 3 계열/3 행동 HOLD.
기존 flag 495행 보존; 해결 완료로 간주하지 않음. 구조 및 별도 논리 모형 검증 43/43 PASS, 제품 시험·외부 실행·팀 ACK 및 전체 의미 PASS 0.

| ID | 기준 | 결과 |
|---|---|---|
| AN-S01 | 211개 계열 전수·유일 매핑 | PASS |
| AN-S02 | 1123 행동 ID 전수·유일 매핑 | PASS |
| AN-S03 | 기본형 정의와 분류 참조 유효 | PASS |
| AN-S04 | 계열별 원본 행동 수 합계 | PASS |
| AN-S05 | 원본 주체/범위/guard/effect/write slots 보존 | PASS |
| AN-S06 | 대상/입력/출력 exact source signature 보존 | PASS |
| AN-S07 | 모든 495개 문제 flag 보존 | PASS |
| AN-S08 | 검증 4계열 70개씩 모두 같은 기본형 | PASS |
| AN-S09 | 검증 조건별 70 LF 정확 식별 | PASS |
| AN-S10 | 24 delta·6 검증 조건 연결 | PASS |
| AN-S11 | R2의 모든 상태 전이 row 참조 유지 | PASS |
| AN-S12 | 미연결 상태 전이 보류 유지 | PASS |
| AN-S13 | OPEN 조회 self-loop는 쓰기 아님 | PASS |
| AN-S14 | 필수값 없음: 정확 selector 검증 | PASS |
| AN-S15 | 필수값 존재: 존재조건만 충족 | PASS |
| AN-N01 | 필수값 조회 불명과 부재 구별 | PASS |
| AN-N02 | 다른 부모/버전 selector로 성공 판정 금지 | PASS |
| AN-S16 | 선택 필드의 필수 조건은 NOT_REQUIRED | PASS |
| AN-S17 | 적용되지 않는 규칙 | PASS |
| AN-N03 | 적용성/공식 규칙 불명 시 성공 금지 | PASS |
| AN-N04 | 값 없음: 의존 형식 조건 가짜 값 생성 금지 | PASS |
| AN-N05 | 값 존재 및 형식 통과여도 의미 불충족 가능 | PASS |
| AN-N06 | 출처 근거 부족은 정합성 PASS 아님 | PASS |
| AN-N07 | 필수 부재와 다른 불명 조건 모두 기록, 종합 실패 | PASS |
| AN-N08 | 적용되는 필수 조건 불명은 PASS 아님 | PASS |
| AN-S18 | 모든 적용 필수 조건 통과 | PASS |
| AN-S19 | 비적용만이면 PASS와 구별 | PASS |
| AN-N09 | 필수 의존 미실행은 종합 PASS 아님 | PASS |
| AN-S20 | 명시적 비필수 미실행 조건은 보존하되 통과 조건과 구별 | PASS |
| AN-N10 | 검증과 편집 변경은 독립 효과 | PASS |
| AN-N11 | 요청 수신/외부 효과를 원자 트랜잭션으로 가정 금지 | PASS |
| AN-S21 | 확정 버전·참조·명령 결과 단일 불가분 커밋 모델 | PASS |
| AN-N12 | 외부 관측과 효과 판정 구별 | PASS |
| AN-N13 | 사용자 후보 결정과 실제 반영 구별 | PASS |
| AN-N14 | 요청과 수신·수락 구별 | PASS |
| AN-N15 | 관계 제거와 내부 레슨 종료 구별 | PASS |
| AN-N16 | 조회와 검증 구별 | PASS |
| AN-N17 | 외부 복합 미채택 행을 임의 원자형으로 분류 금지 | PASS |
| AN-N18 | 기존 5 대상 누락 보류 보존 | PASS |
| AN-N19 | 기존 70 부재 operand flag 보존 | PASS |
| AN-S22 | 추출·변환 분리 | PASS |
| AN-N20 | 동작 분해 후보를 단일 완료로 처리하지 않음 | PASS |
| AN-N21 | 공식 외부 scope 보존 | PASS |

## 8. 검토 기준 및 보류

- AN01 기본 동작은 구별되는 단일 의미적 효과/정보 산출을 표현한다. 주체/대상/필드/규칙/버전/단계/플랫폼만 다른 경우 새로운 기본 동작을 만들지 않는다.
- AN02 구체 서비스 행동은 주체, 정확 대상/신규 슬롯, 기본 동작, 입력 역할/타입/카디널리티, 규칙/상황, 결과/효과, 오류, scope의 조합. 기존 ID는 행동 추적 ID로 보존.
- AN03 판정 조건은 동작이 아니라 규칙 데이터 또는 상황 predicate. 여러 조건의 평가가 하나의 검증 결과를 낸다면 단일 기본 동작의 실행 가능. 개별 결과의 독립 재사용/비동기 증거 확보는 실행 구성 계약으로 표현.
- AN04 대상 selector가 존재하는지와 값/인스턴스가 존재하는지는 다름. 명시된 필수 슬롯의 값 부재는 검증 가능한 정보. unreadable/unknown/empty/null/absent를 임의 동일시 금지.
- AN05 읽기/관측/비교/산출/추출/변환/검증/결정은 도메인 대상 변경을 암묵적으로 발생시키지 않는다. 결과값을 영속 기록하는 경우 필요한 정확 기록 경계를 선언.
- AN06 요청/제공/수신은 서로 다른 주체와 실패 경계를 가진다. 의도/전달/접수/수락/실제 수행/독립 효과 판정을 구별. 비밀값 처리 제한 유지.
- AN07 독립 성공·실패·시간·권한·재시도·관측·상태/효과가 있는 동작은 분리한다. 여러 필드/대상 변경이 동일 트랜잭션에서 all-or-none이어야 불변식이 성립하면 atomic group으로 함께 보존. 외부 분산 작업은 같은 트랜잭션으로 가정 금지.
- AN08 현재 판정은 근거로 파생하며 불변 승인/관측/버전 기록을 직접 수정하지 않는다. 관계 제거/논리적 종료/물리 삭제와 상태 변경 구별.
- AN09 구조화 값에는 추출 불필요. 목표값이 비정형 자료로부터 필요할 때만 추출. 이미 동일 형식이면 변환 연산 강제 금지. 후보 선택/반영/확정 저장 분리.
- AN10 공식 근거/외부 허용/팀 IF/정책 미확정은 HOLD. 기존 scope 및 모든 원본 ID·guard·write·오류 근거 유지; 이름 정규화가 기능 승인 또는 구현 재개를 의미하지 않는다.

- 14 기본형은 최소 후보이며 사용자 검토 후 조정. 이름 통합을 구현/API 통합으로 간주 금지.
- 3 외부 직접 복합 행은 실제 절차 및 원자 효과 미확정; 미채택/차단 유지.
- 기존 495개 flagged는 해결 완료로 처리하지 않음. 정확 source binding, 부재 operand, target/guard/write/effect/error G3/G4 보완.
- 26 상태 축/52 전이의 원본 참조 보존; 미연결 5개 포함 실제 도달성과 원자성 미검증. 읽기 invariant와 변경 분리.
- R02 규칙/값/DB, R03 명령/원자 실행, R04 UI 행동, R05 공식 외부 경로 검토/ACK 필요.
- 조건별 판정 및 종합 규칙은 검토 후보; 신규 정책·키 보존·DB·P2·외부 실행 활성 없음.
- 이전 SV 기준 원문 전문 일부 미복원; AN 기준은 새 사용자 방향을 반영한 보완안, 기존 V01~18/TN01~07 대체 아님.

[기계 원장](./basic-action-normalization-r4.json) · [R3 의미 검토](./TERM-SEMANTIC-NECESSITY-R3.md) · [R2 객체/상태 검토](./TERM-STATE-NORMALIZATION-G1-G2-R2.md).
