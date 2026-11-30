# 8~9차 — 정규화 용어와 구체 동작 계약 연결·잔여 의미 검증

> **검토 후보 / 부분 완료**. 원장 1~7차 및 8차 기본 동작을 기준으로 실제 동작의 타입·역할·조건과 정규화 용어를 대조했다. 사용자 승인 전 정본/구현/정책/DB 변경 금지. 이전 ID와의 연결은 검증 추적용이며 사람 검토의 중심은 정의·조건·효과다.

기준선: `f04c84b74546e4bb6d6ef63244b4f2ddec445ad9` · [기본 동작 정의](TERM-CLOSURE-BATCH-08-BASE.md) · [자동 대조 원장 및 결함](term-closure-batch-08-09.json)

## 실제 작업 결과

| 항목 | 결과 |
|---|---:|
| 기존 용어 정의 (기본 동작 14개 포함) | 535 |
| 신규 정의 후보 | 4 |
| 전체 정의 후보 | 539 |
| 구체 행동 전수 후보 대조 | 1123/1123 |
| 원본 행동의 대상·입력·결과 슬롯 | 4768 |
| 직접 정의 연결 | 3545 |
| 기존 정규화 후보 재결합 | 1060 |
| 추가 타입 재결합 후보 | 163 |
| 미정의 타입 참조 | 0 |
| 정의 직접 참조 문제 있는 후보 | 29 |
| 필드 조건 검증 계약 후보 | 280 |
| 상태 전이 | 52 (미연결 5) |
| 구조·국소 반례 검사 | 20 PASS / 0 FAIL |
| V01~V18 전수 의미 완료 | 0; 완료 아님 |

## 1. 새 용어의 직접 정의

### 편집 충돌 해결 선택

`E.CONFLICT_CHOICE` · ENUM

정확 충돌 항목에서 최신 저장값 유지, 편집값 선택 또는 해결 보류를 선택한 의사. 실제 반영·저장·충돌 해소 판정과 구별.

식별/귀속: 정확 OBJ.CONFLICT 및 편집 세대의 결정 슬롯

- **저장값 유지** (`E.CONFLICT_CHOICE.KEEP_SAVED`): 충돌 당시 확인한 최신 확정값을 선택
- **편집값 선택** (`E.CONFLICT_CHOICE.USE_EDITED`): 정확 편집 후보값을 선택
- **해결 보류** (`E.CONFLICT_CHOICE.DEFER`): 결정을 보류; 확정 저장 가능하다고 간주하지 않음



- 기존 B.DECIDE_CONFLICT 40건의 저장값/편집값/보류 의미 보존 후보
- 결정 당시 기준 버전 이후 최신 변경이면 다시 검증

판정: PARTIAL

### 동작 계약 식별값

`V.ACTION_CONTRACT_KEY` · ATOMIC_VALUE

정확 기본 동작과 허용 조합 계약을 지정하는 키. 동작 발생 ID·권한 자체와 구별.

식별/귀속: 확정된 동작 계약 레지스트리의 버전과 키

등록되지 않은 임의 동작 허용 금지; 최종 계약 키 집합 승인 전 보류



판정: PARTIAL

### 내부 접근 검증 대상 범위값

`VAL.ACCESS_CHECK_SCOPE` · COMPOSITE_VALUE

정확 행위자·대상/신규 슬롯·예정 동작·권한 규칙이 적용되는 내부 접근 검증 문맥. 검증 판정이나 권한 부여 자체 아님.

식별/귀속: 정확 평가 문맥+행위자+대상+동작 계약+규칙 버전

| 구성 정보 | 식별자 | 값 타입 | 수량 | 의미 |
|---|---|---|---|---|
| 실제 행위자 참조 | `F.ACCESS_CHECK_SCOPE.actor` | `V.ACTOR_REF` | 1 | 권한을 검사할 실제 행위자 |
| 검증 대상 참조 | `F.ACCESS_CHECK_SCOPE.target` | `V.TYPED_TARGET_REF` | 1 | 기존 대상 또는 정확 신규 슬롯; 대상 존재 강제 없음 |
| 예정 동작 계약 | `F.ACCESS_CHECK_SCOPE.action` | `V.ACTION_CONTRACT_KEY` | 1 | 권한을 확인할 정확 허용 조합 |
| 요구 권한 범위 | `F.ACCESS_CHECK_SCOPE.authority` | `V.AUTHORITY_SCOPE` | 1 | 필요 대상·목적·동작 범위 |
| 접근 규칙 | `F.ACCESS_CHECK_SCOPE.rule` | `RULE.RULE` | 1 | 적용할 정확 규칙 버전 |

소속 평가의 정보값; 독립 가변 상태 없음

- 인증 성공을 권한 성공으로 간주하지 않음
- 권한을 증명할 근거가 없으면 불명/차단; 실제 접근 효과 없음

판정: PARTIAL

### 차원별 최근 유효 외부 관측 결과값

`VAL.LATEST_OBSERVATION_RESULT` · COMPOSITE_VALUE

정확 외부 대상 및 관측 차원에서 기준 시점까지의 유효 관측 중 최근 기록을 선택한 파생 결과. 최신 조회 시도의 품질과 별개.

식별/귀속: 정확 외부 대상+관측 차원+기준 시각+검증 규칙 버전

| 구성 정보 | 식별자 | 값 타입 | 수량 | 의미 |
|---|---|---|---|---|
| 외부 대상 | `F.LATEST_OBSERVATION_RESULT.target` | `VAL.EXTERNAL_TARGET_REF` | 1 | 공식 동일성이 확인된 정확 대상 |
| 관측 차원 식별값 | `F.LATEST_OBSERVATION_RESULT.dimension` | `V.FIELD_KEY` | 1 | 정확 관측 차원의 등록 필드; 적용 차원 레지스트리 검증 필요 |
| 기준 시각 | `F.LATEST_OBSERVATION_RESULT.as_of` | `V.TIME` | 1 | 조회/선택 기준 시각 |
| 최근 유효 관측 | `F.LATEST_OBSERVATION_RESULT.valid` | `OBJ.OBSERVATION` | 0..1 | 동일 대상·차원의 유효 관측; 없음 허용 |
| 최근 조회 발생 | `F.LATEST_OBSERVATION_RESULT.attempt` | `CTX.READ_REQUEST` | 0..1 | 동일 차원의 최근 조회 시도; 유효 관측과 별개 |
| 선택 규칙 | `F.LATEST_OBSERVATION_RESULT.rule` | `RULE.RULE` | 1 | 유효성 및 최신 선택 기준 버전 |

파생 결과값. 독립 상태·정본·직접 SET 없음

- 최근 조회 실패가 과거 유효 관측을 삭제하지 않음
- 권한 제한 시 공개 금지; 실제 외부 상태를 추정하지 않음
- 동일 시각 상충 시 임의 우선순위 금지

판정: PARTIAL

## 2. 구체 동작 계약 교정 후보

### 접속 요청과 접속 발생 생성

`B.VISIT` · CANDIDATE_SPLIT_NOT_ACTIVATED

- S.HUMAN · OP.REQUEST · SYS.CHAJAYOU: 접속 의사 전달; 결과 정확 요청 상관 정보; 접속 발생 생성 아님
- SYS.CHAJAYOU · OP.CREATE · CTX.VISIT 신규 발생 슬롯: 정확 접속 발생 생성; 결과 CTX.VISIT



### 최초 확정 저장 요청

`B.SAVE_NEW_REQUEST` · CANDIDATE

주체: S.HUMAN / 동작: OP.REQUEST

대상: OBJ.LESSON_EDIT/NEW

입력: 정확 편집 ID 및 기대 초안 버전 / V.REQUEST_KEY / 확정 요청 내용

조건: 본인 OPEN 신규 편집; 최초 레슨 인스턴스 없음

효과: 확정 저장 의도 전달; 레슨 미생성

결과: VAL.COMMAND_REQUEST_DATA/SAVE_NEW

오류: 별도 구체 오류 계약 검증 필요



### 기존 레슨 확정 저장 요청

`B.SAVE_EXISTING_REQUEST` · CANDIDATE

주체: S.HUMAN / 동작: OP.REQUEST

대상: OBJ.LESSON_EDIT/EXISTING

입력: 정확 편집 ID / 기대 최신 확정 버전 / V.REQUEST_KEY / 확정 요청 내용

조건: 본인 OPEN 기존 편집

효과: 확정 저장 의도 전달; 확정본 미변경

결과: VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING

오류: 별도 구체 오류 계약 검증 필요



### 최초 레슨 확정 저장

`B.SAVE_NEW` · CANDIDATE_ATOMIC

주체: SYS.CHAJAYOU / 동작: OP.CREATE

대상: 본인 신규 레슨 생성 슬롯 및 CTX.INTERNAL_COMMAND

입력: OBJ.LESSON_EDIT/NEW / VAL.COMMAND_REQUEST_DATA/SAVE_NEW / VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS / 정확 확정 내용과 검증 근거

조건: OPEN; 같은 소유자; 요청 키/내용·편집 세대 일치; 최초 레슨 부재; 필수/의미 규칙 충족

효과: OBJ.LESSON 생성 → OBJ.LESSON_REVISION 최초 확정 버전 생성 → F.LESSON.latest_revision 설정 → 편집 OPEN→SAVED → 명령 COMMITTED 및 결과 기록 원자 확정

결과: OBJ.LESSON / OBJ.LESSON_REVISION / VAL.COMMAND_RESULT_DATA

오류: 충돌/거절은 신규 생성 및 편집 종료 없음; 불명 시 동일 키 조회 우선; 새 키 재실행 금지



### 기존 레슨 확정 저장

`B.SAVE_EXISTING` · CANDIDATE_ATOMIC

주체: SYS.CHAJAYOU / 동작: OP.CHANGE

대상: OBJ.LESSON 및 CTX.INTERNAL_COMMAND

입력: OBJ.LESSON_EDIT/EXISTING / VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING / VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS / 기대 확정 버전과 정확 확정 내용 및 검증 근거

조건: 같은 owner·lesson; MANAGED; 편집 OPEN; 기대 버전 일치; 키/내용 및 필수·의미 규칙 충족

효과: 새 OBJ.LESSON_REVISION 생성 → F.LESSON.latest_revision 변경 → 기존 확정 버전 내용 불변 → 편집 OPEN→SAVED → 명령 COMMITTED 및 결과 기록 원자 확정

결과: OBJ.LESSON / OBJ.LESSON_REVISION / VAL.COMMAND_RESULT_DATA

오류: 버전 충돌이면 기존 확정본 불변·has_open_draft 필수; 불명은 동일 키 조회 우선



### 차원별 최근 유효 외부 관측 결과 산출

`B.CREATE_LAST_OBS` · CANDIDATE_CONSOLIDATE

주체: SYS.CHAJAYOU / 동작: OP.DERIVE

대상: VAL.EXTERNAL_TARGET_REF + 정확 차원 + 기준 시각

입력: OBJ.OBSERVATION (0..n) / CTX.READ_REQUEST (0..n) / RULE.RULE

조건: 정확 공식 동일성·차원·시각·유효 근거 및 조회 권한

효과: VAL.LATEST_OBSERVATION_RESULT 산출; 독립 관측 projection 생성/상태 SET 없음

결과: VAL.LATEST_OBSERVATION_RESULT

오류: 관측 부재와 접근 불가 구별; 최근 조회 실패로 이전 유효 관측 소실 금지



### 차원별 최근 유효 외부 관측 결과 재산출

`B.UPDATE_LAST_OBS` · CANDIDATE_CONSOLIDATE

주체: SYS.CHAJAYOU / 동작: OP.DERIVE

대상: 같은 대상/차원의 정확 기준 시각

입력: OBJ.OBSERVATION (0..n) / CTX.READ_REQUEST (0..n) / RULE.RULE

조건: 정확 동일 대상·차원·관측 근거 및 권한

효과: 최근 유효 관측 선택 결과 재산출; 상태 변경 아님

결과: VAL.LATEST_OBSERVATION_RESULT

오류: 실패·상충·불명은 최신 시도 품질 별도; 유효값 임의 덮어쓰기 금지



### 플랫폼 입력안 편집 확정

`ACT.CD_COMMIT_INPUT_PLAN_EDIT_CANDIDATE` · DESIGN_HOLD

주체: SYS.CHAJAYOU / 동작: OP.CHANGE

대상: OBJ.INPUT_EDIT의 정확 OPEN 발생과 기준 OBJ.INPUT_PLAN

입력: 동일 owner/goal/base version / 편집 보완값 / 규칙/검증 근거 / 정확 승인 및 미수락 확인

조건: OPEN; 최신 기준 입력안과 동일; 미수락; 규칙·필요 검증 근거 충족

효과: 새 불변 OBJ.INPUT_PLAN 버전 생성 → 정확 준비 대상에 새 버전 참조 → 동일 편집 OPEN→SAVED → 이전 승인 및 수락된 입력 범위 임의 변경 금지

결과: 새 OBJ.INPUT_PLAN 및 확정 결과

오류: 충돌/거절 시 새 버전과 SAVED 상태 없음; 결과 불명은 확인 우선; 원본 레슨 보완 저장은 별도

입력안 최신 참조·명령 종류/키·결과 계약·원자 경계와 R02/R03/R04 협의 미확정; 기존 미연결 전이를 완료로 처리하지 않음

## 3. 검증 동작의 구체 허용 조합

주체: 찾아you 시스템 (`SYS.CHAJAYOU`) · 기본 동작: 검증 (`OP.VALIDATE`) · 대상: 정보 항목 주소 (`VAL.FIELD_SELECTOR`). 값이 없어도 대상 슬롯은 존재할 수 있다. 조건 종류는 독립 기본 동작이 아니라 규칙 매개변수다.

| 조건 | 입력과 조건 | 결과 | 효과 |
|---|---|---|---|
| REQUIRED | rule: RULE.RULE (1); applicability: JDG.CD_FIELD_APPLICABILITY (1); presence: E.FIELD_VALUE_PRESENCE (1); candidate: OBJ.INPUT (0..1); 정확 슬롯·부모·버전·규칙·평가 문맥 동일; 실제 후보값 부재 허용; 적용/존재 불명→UNKNOWN | JDG.CD_REQUIRED_PRESENCE | 필수 존재 조건만 판정; 값의 의미 타당성·외부 승인과 구별 |
| FORMAT | rule: RULE.RULE (1); applicability: JDG.CD_FIELD_APPLICABILITY (1); presence: E.FIELD_VALUE_PRESENCE (1); candidate: OBJ.INPUT (0..1); 적용 및 PRESENT일 때만 정확 후보 규칙 평가; 부재→NOT_RUN; 읽을 수 없음/규칙 불명→UNKNOWN; NULL/EMPTY는 정확 규칙에 따라 해석 | E.VALIDATION_CONDITION_OUTCOME | 자료형·길이·범위·단위만 평가 |
| SOURCE | rule: RULE.RULE (1); applicability: JDG.CD_FIELD_APPLICABILITY (1); presence: E.FIELD_VALUE_PRESENCE (1); candidate: OBJ.INPUT (0..1); source_evidence: OBJ.EVIDENCE (0..n); transform_rule: RULE.RULE (0..1); 적용 및 정확 후보 존재; 출처·규칙 버전 일치; 근거 부족→UNKNOWN(명시 규칙 위반이 증명된 경우 FAIL); 부재→NOT_RUN | E.VALIDATION_CONDITION_OUTCOME | 후보값과 원본 근거·변환 규칙 정합성 평가 |
| CONFLICT | rule: RULE.RULE (1); applicability: JDG.CD_FIELD_APPLICABILITY (1); comparison_slots: VAL.FIELD_SELECTOR (1..n); comparison_values: OBJ.INPUT (0..n); affected_scope: V.AUTHORITY_SCOPE (1..n); 정확 비교 슬롯/버전·규칙·실제 영향 범위 일치; 미확인 피연산자→UNKNOWN/NOT_RUN, 부재 자체를 검사하는 규칙이면 존재 판정 사용 | E.VALIDATION_CONDITION_OUTCOME | 정확 비교 규칙에 따른 충돌 여부 및 실제 영향 범위; 플랫폼 일괄 보류 금지 |

70개 의미 필드에 네 조건을 결합한 280개 구체 후보를 원장에 기록했다. 의미 검증은 `SEMANTIC` 조건으로 표현할 수 있으나 정확 플랫폼 규칙/적용 근거 및 집계 계약이 없어 모든 필드에 임의 강제하지 않는다. 결과 기록과 실제 값 변경은 별개. 필수값이 없으면 MISSING, 불명은 UNKNOWN, NULL·빈 목록은 규칙에 의해서만 의미 확정한다.

## 4. 실제 남은 결함

| ID | 발견 | 잔여 조치 |
|---|---|---|
| D08-01 | 권한 검증 범위값·충돌 해결 선택·최근 유효 관측 결과값 누락 | 4개 새 정의 및 적용 후보; 코드/차원·권한 레지스트리 승인 필요 |
| D08-02 | VAL.NATIVE_FIELD_SPEC 구성에서 값 타입·카디널리티·부모 유형·정확 슬롯 경로 누락 | R02/R05 공식 규격 및 의미 필드 연결; 임의 타입/경로 금지 |
| D08-03 | VAL.QUALITY_RULE 구성에서 지표·비교 방향·측정 구간·최소 표본 누락 | 기존 명세의 구성 필요성 보존; 실제 기준치·알림 정책 미결정 |
| D08-04 | VAL.SUPPORT_RULE의 scope_row_id 및 규칙 버전 동일성 보존 근거 부족 | 정확 플랫폼·대상 유형·업무·규칙 및 출처 식별 확인 |
| D08-05 | 직접 projection 쓰기 및 최신 전체 관측 1개 가정 | 파생 결과 산출로 교정 후보; 정확 차원·권한·유효성 기준 미확정 |
| D08-06 | 최초/기존 레슨 확정 저장 효과·명령 결과 및 버전 참조 불일치 | 원자 계약 후보 2개; 키/영수증 정책 및 IF/DB 합의 필요 |
| D08-07 | 입력안 SAVED 전이 미연결 | 신규 구체 동작 후보 작성, 정확 최신 참조·명령·오류 계약 합의 전 HOLD |
| D08-08 | 70필드 검증 280계약의 조건·대상 재결합과 실제 외부 규칙 근거 구별 | 후보 280 작성; SEMANTIC 등 추가 적용 조건·종합 판정 및 원천 근거 검증 남음 |
| D08-09 | 원자값 형식으로만 정의된 typed-scope/typed-reference의 내부 구조와 허용 집합 | 실제 필요한 참조 속성과 값 제약 재귀 정의 필요; 무한 임의 타입 금지 |
| D08-10 | 모든 구체 계약별 실제 권한·대상/입력/근거/결과·정상/오류 도달성 | 구조 및 후보 대조 1123개; 개별 의미 검사 전수 완료 아님 |

직접 미연결 상태전이 5개: `ST.MONITOR_LIFECYCLE#1`, `ST.MONITOR_LIFECYCLE#2`, `ST.MONITOR_LIFECYCLE#3`, `ST.WORKSPACE_LIFECYCLE#1`, `ST.INPUT_EDIT_LIFECYCLE#2`. P2 자동 조회 3개 및 작업 공간 1개는 활성화하지 않음. 입력안 SAVED 후보는 실제 계약 합의 전 HOLD.

## 5. V01~V18 검증 판정

| 기준 | 이번 증거 및 남은 조건 | 판정 |
|---|---|---|
| V01 개념 분류·독립성 | 539 정의의 종류와 기본 의미 구성 확인; 복합 표현 독립성 의미 확인 미완료 | PARTIAL |
| V02 최소 의미 | 14 기본 동작·복합 분해 후보; 전체 효과 원자성 미완료 | PARTIAL |
| V03 식별 | 대상·주체·타입 참조 검사; 정확 인스턴스·부모·버전 계약 미완료 | PARTIAL |
| V04 구성 | 필드 및 참조 검사; 제약·단위·NULL/빈 목록·보안/경로 검증 남음 | PARTIAL |
| V05 관계 | 참조 확인; 수량·관계 수명/영향 전수 미완료 | PARTIAL |
| V06 생명주기 | 26 축/52 전이 후보 대조; 정확 생성·정리·상호 배타 미완료 | PARTIAL |
| V07 권한 | 권한 검증 범위 후보 보완; 구체 계약 guard 미완료 | PARTIAL |
| V08 동작 독립성 | 1123 후보 효과·동작 분리 대조, 280 검증 조건 및 8 보완 후보; 원자성·역할 전수 미완료 | PARTIAL |
| V09 대상 집합 | 입출력 타입 재결합; 정확 타입 변형·부모·역할 폐쇄 미완료 | PARTIAL |
| V10 상태 전이 | 52 전이 후보; 5 미연결, 실제 write-set·guard 검증 미완료 | PARTIAL |
| V11 오류 | 원본 오류 계약 보존, 개별 결과 불명·재시도 정책 확인 미완료 | PARTIAL |
| V12 도달성 | 필수 슬롯 부재 반례와 특정 오류 분기; 전체 흐름 그래프 미완료 | PARTIAL |
| V13 행동 연결 | 280 조건 결과 결합 및 저장 결과 후보; 생산/소비 상관관계 전수 미완료 | PARTIAL |
| V14 기획 추적 | 원본 ID·scope·source_refs 보존; 기획/플랫폼 근거 전수 미확인 | PARTIAL |
| V15 서비스 범위 | 범위 보존; 조건부/차단 기능 미활성; 공식 외부 경로 확인 미완료 | PARTIAL |
| V16 최소성 | 관측 projection 직접 쓰기 제거 후보; 필요성과 물리 보존 검증 미완료 | PARTIAL |
| V17 의미 보존 | 정규화 재결합 후보의 타입/종류·상관 추적; 구성 및 의미 손실 검증 미완료 | PARTIAL |
| V18 재현성 | 고정 기준선·검사 결과 및 결함 기록; 전체 의미 검증·정본 승인 아님 | PARTIAL |

검사 상세: 기존 동작 후보 1123개 일대일 포함: PASS (1123) · 원본 동작/범위 일치: PASS (범위 승격 없음) · 원본 후보 535개 및 새 정의 4개 식별자 유일: PASS (539) · 기본 동작 14개: PASS (기존 원장 535에 포함) · 동작의 모든 타입 후보 존재: PASS ({}) · 280개 검증 계약의 필드별 재결합: PASS (70×4) · 필수검증 대상이 후보 객체가 아닌 슬롯: PASS (70개 값 부재 허용) · 280 계약 입력/출력 정규화 타입 존재: PASS (규칙 조건 결과 타입 포함) · 기존 플래그 유지: PASS (의미 PASS로 승격하지 않음) · 미연결 5개 상태전이 보존: PASS (P2 3·workspace 1·입력안 1) · P2/외부 실행 미활성: PASS (실행 없음) · 검증 반례: 필수값 부재: PASS (MISSING / MISSING) · 검증 반례: 숫자 0: PASS (SATISFIED / SATISFIED) · 검증 반례: false: PASS (SATISFIED / SATISFIED) · 검증 반례: 적용 제외: PASS (NOT_APPLICABLE / NOT_APPLICABLE) · 검증 반례: 선택값 부재: PASS (NOT_REQUIRED / NOT_REQUIRED) · 검증 반례: 접근 불가: PASS (UNKNOWN / UNKNOWN) · 검증 반례: 규칙 불명: PASS (UNKNOWN / UNKNOWN) · 검증 반례: 빈 목록 의미 미확정: PASS (UNKNOWN / UNKNOWN) · 검증 반례: null 의미 미확정: PASS (UNKNOWN / UNKNOWN).

## 6. 전수 검토 경로

- [정의 01차](TERM-CLOSURE-BATCH-01.md) · [02차](TERM-CLOSURE-BATCH-02.md) · [03차](TERM-CLOSURE-BATCH-03.md) · [04차](TERM-CLOSURE-BATCH-04.md) · [05차](TERM-CLOSURE-BATCH-05.md) · [06차](TERM-CLOSURE-BATCH-06.md) · [07차](TERM-CLOSURE-BATCH-07.md) · [기본 동작](TERM-CLOSURE-BATCH-08-BASE.md)
- [정의 전수 대조, 결함 및 검사 원장](term-closure-batch-08-09.json)
- [구체 행동 계약 1 (300건)](term-closure-batch-08-action-contracts-1.json)
- [구체 행동 계약 2 (300건)](term-closure-batch-08-action-contracts-2.json)
- [구체 행동 계약 3 (300건)](term-closure-batch-08-action-contracts-3.json)
- [구체 행동 계약 4 (223건)](term-closure-batch-08-action-contracts-4.json)

전체 의미 검증 완료 및 최종 사용자 검토판으로 표시하지 않는다. 팀 IF/DB·정책/실행에 반영하지 않는다. 자동 검사로 증명한 항목과 실제 설계 의미 판단은 분리한다.
