# 세부 용어 정의 6차 — 명령·실행·결과·오류

검토 후보. 새 식별자는 명세 후보이며 구현·정본 변경 아님. 전체 의미 검증 및 구체 허용 조합 미완료.

### 내부 명령 확정 상태

식별자: `ST.COMMAND_COMMIT` · STATE_AXIS

수신 전 요청 기록 부재는 객체 부재, 실패가 아님. 실행 요청 COMMITTED는 수락 기록 생성까지이지 외부 효과 성공이 아님. UNKNOWN/DONE은 실제 커밋 상태가 아님.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 수신됨 | ST.COMMAND_COMMIT.RECEIVED | 정확 요청이 수신 기록됨 |
| 처리 중 | ST.COMMAND_COMMIT.PROCESSING | 해당 요청 검증/처리 진행 중 |
| 내부 효과 확정 | ST.COMMAND_COMMIT.COMMITTED | 그 명령의 정해진 내부 효과와 결과 기록이 확정됨 |
| 거절됨 | ST.COMMAND_COMMIT.REJECTED | 해당 명령이 거절됨; 효과/수락 없음 확인 |
| 미반영 및 지연 반영 차단 확인 | ST.COMMAND_COMMIT.NO_COMMIT_PROVEN | 미반영 및 지연 반영 불가가 확인되고 동일 키가 봉쇄됨 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| RECEIVED | PROCESSING | 동일 키/owner/입력 검증 및 처리 시작 |
| RECEIVED,PROCESSING | COMMITTED | 정확 내부 효과와 결과 원자적 확정 |
| RECEIVED,PROCESSING | REJECTED | 거절 및 미반영 확인 |
| RECEIVED,PROCESSING | NO_COMMIT_PROVEN | 미반영·지연 반영 불가 확인 및 동일 키 봉쇄 |

- 수신 전 요청 기록 부재는 객체 부재, 실패가 아님. 실행 요청 COMMITTED는 수락 기록 생성까지이지 외부 효과 성공이 아님. UNKNOWN/DONE은 실제 커밋 상태가 아님.

판정: PARTIAL

### 오류 정보값

식별자: `VAL.ERROR` · COMPOSITE_VALUE

정확 동작/요청의 오류 유형·비민감 설명·근거를 표현한 값. 효과 미발생과 결과 불명을 구별.

식별/귀속: 정확 동작 또는 처리 결과 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 오류 분류 | F.ERROR.code | 오류 분류 | 실패 분류 (E.ERROR) | 1 |
| 설명 | F.ERROR.detail | 설명 | 비밀 없는 오류 설명 (V.ERROR_DETAIL) | 1 |
| 근거 | F.ERROR.evidence | 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 입출력 오류만으로 외부 효과 미발생 단정 금지
- 비밀값 오류 내용/로그에 노출 금지

판정: PARTIAL

### 내부 명령 종류

식별자: `E.COMMAND_KIND` · ENUM

정확 내부 변경/수락 요청의 목적 구분. 기본 동작 또는 실제 효과 자체가 아니다.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 레슨 확정 저장 | E.COMMAND_KIND.SAVE_NEW | 신규 레슨 확정 저장 |
| 기존 레슨 확정 저장 | E.COMMAND_KIND.SAVE_EXISTING | 기존 레슨 확정 저장 |
| 레슨 임시저장 | E.COMMAND_KIND.DRAFT_SAVE | 레슨 임시저장 |
| 외부 관리 연결 생성 | E.COMMAND_KIND.CREATE_LINK | 외부 관리 연결 생성 |
| 업무 실행 수락 요청 | E.COMMAND_KIND.EXECUTE | 업무 실행 수락 요청 |

판정: PARTIAL

### 내부 명령 요청값

식별자: `VAL.COMMAND_REQUEST_DATA` · COMPOSITE_VALUE

사용자가 정확 내부 효과를 요청한 값. 명령 수신·처리 상태·확정 결과 및 외부 실제 효과와 별개.

식별/귀속: owner+kind+target/new slot+key+payload digest

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 요청 계정 | F.COMMAND_REQUEST_DATA.owner | 정확 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 명령 종류 | F.COMMAND_REQUEST_DATA.kind | 정확 요청 목적 | 내부 명령 종류 (E.COMMAND_KIND) | 1 |
| 요청 대상 또는 신규 슬롯 | F.COMMAND_REQUEST_DATA.target | 정확 요청 대상/범위 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 요청 키 | F.COMMAND_REQUEST_DATA.key | 중복 방지 상관 키 | 요청 키 (V.REQUEST_KEY) | 1 |
| 명령 내용 해시 | F.COMMAND_REQUEST_DATA.digest | 정확 입력 내용 대조 | 명령 내용 해시 (V.COMMAND_PAYLOAD_DIGEST) | 1 |
| 기대 확정 버전 | F.COMMAND_REQUEST_DATA.expected_revision | 기존 확정본 변경 시 비교 기준 | 버전 번호 (V.VERSION) | 0..1 |
| 기대 임시저장 세대 | F.COMMAND_REQUEST_DATA.expected_draft | 정확 초안/편집 비교 기준 | 처리 세대 (V.GENERATION) | 0..1 |
| 저장할 편집 내용 | F.COMMAND_REQUEST_DATA.edit_content | 저장 명령의 정확 입력 내용 | 레슨 편집 내용값 (VAL.LESSON_EDIT_CONTENT) | 0..1 / 저장 관련 종류에 필요 |
| 관리 연결 대상 | F.COMMAND_REQUEST_DATA.external_target | 연결 명령의 정확 외부 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 / CREATE_LINK에 필요 |
| 실행 승인 기록 | F.COMMAND_REQUEST_DATA.approval | 업무 수락 요청의 정확 승인 | 실행 승인 기록 (OBJ.EXEC_APPROVAL) | 0..1 / EXECUTE에 필요 |
| 요청 시각 | F.COMMAND_REQUEST_DATA.at | 사용자 요청 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 같은 owner/kind/target/key+동일 내용은 기존 결과 확인
- 같은 키·범위에 다른 내용은 충돌
- 응답 유실은 처리 실패 증명 아님

판정: PARTIAL

### 신규 확정 저장 요청값

식별자: `VAL.COMMAND_REQUEST_DATA/SAVE_NEW` · VARIANT

정확 신규 편집의 최초 확정 저장 요청

식별/귀속: VAL.COMMAND_REQUEST_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 내부 명령 요청값 (`VAL.COMMAND_REQUEST_DATA`); 구분: E.COMMAND_KIND.SAVE_NEW

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 기존 확정 저장 요청값

식별자: `VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING` · VARIANT

정확 기존 편집·기대 확정 버전의 저장 요청

식별/귀속: VAL.COMMAND_REQUEST_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 내부 명령 요청값 (`VAL.COMMAND_REQUEST_DATA`); 구분: E.COMMAND_KIND.SAVE_EXISTING

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 관리 연결 생성 요청값

식별자: `VAL.COMMAND_REQUEST_DATA/CREATE_LINK` · VARIANT

정확 레슨·외부 대상의 내부 연결 요청

식별/귀속: VAL.COMMAND_REQUEST_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 내부 명령 요청값 (`VAL.COMMAND_REQUEST_DATA`); 구분: E.COMMAND_KIND.CREATE_LINK

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 업무 실행 수락 요청값

식별자: `VAL.COMMAND_REQUEST_DATA/EXECUTE` · VARIANT

정확 업무·승인·범위의 수락 요청

식별/귀속: VAL.COMMAND_REQUEST_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 내부 명령 요청값 (`VAL.COMMAND_REQUEST_DATA`); 구분: E.COMMAND_KIND.EXECUTE

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 내부 임시저장 요청값

식별자: `VAL.INTERNAL_DRAFT_SAVE_COMMAND` · VARIANT

정확 편집 ID·기대 초안 세대·내용·키의 임시저장 요청. 확정 저장 아님.

식별/귀속: VAL.COMMAND_REQUEST_DATA의 정확 식별/귀속 규칙을 상속

상위 유형: 내부 명령 요청값 (`VAL.COMMAND_REQUEST_DATA`); 구분: E.COMMAND_KIND.DRAFT_SAVE

상태: 정확 소속 슬롯의 값; 독립 상태 없음

판정: PARTIAL

### 내부 명령 결과 구분

식별자: `E.COMMAND_RESULT_KIND` · ENUM

실제 내부 명령 효과에 대한 결과 구분. 호출자의 인지 상태와 별개.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 내부 효과 확정 | E.COMMAND_RESULT_KIND.COMMITTED | 정해진 효과와 결과 기록 원자 확정 |
| 명령 거절 | E.COMMAND_RESULT_KIND.REJECTED | 효과 없음이 확인된 거절 |
| 미반영 확인 | E.COMMAND_RESULT_KIND.NO_COMMIT_PROVEN | 지연 반영 불가 및 키 봉쇄 확인 |
| 결과 불명 | E.COMMAND_RESULT_KIND.UNKNOWN | 확정 효과를 알 수 없는 응답/관측; 실제 명령 상태값 아님 |

판정: PARTIAL

### 내부 명령 결과값

식별자: `VAL.COMMAND_RESULT_DATA` · COMPOSITE_VALUE

정확 명령 범위·키와 내부 반영 결과 및 근거를 연결한 값. 응답 인지 및 외부 효과와 구별.

식별/귀속: owner+kind+target+key+exact request digest/result

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 명령 요청값 | F.COMMAND_RESULT_DATA.request | 정확 요청 상관 | 내부 명령 요청값 (VAL.COMMAND_REQUEST_DATA) | 1 |
| 내부 명령 결과 구분 | F.COMMAND_RESULT_DATA.code | 내부 효과 결과 | 내부 명령 결과 구분 (E.COMMAND_RESULT_KIND) | 1 |
| 내부 효과 참조 | F.COMMAND_RESULT_DATA.effect_ref | 확정 레슨 버전/초안/연결/수락 기록 | 대상 참조값 (V.TYPED_TARGET_REF) | 0..1 / COMMITTED일 때 정확 효과 참조 필요 |
| 오류 정보값 | F.COMMAND_RESULT_DATA.error | 정확 오류 | 오류 정보값 (VAL.ERROR) | 0..1 |
| 결과 근거 | F.COMMAND_RESULT_DATA.evidence | 정확 확정/미확정 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 결과 확인 시각 | F.COMMAND_RESULT_DATA.at | 확인 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- UNKNOWN은 COMMITTED/REJECTED로 추정 금지
- 명령 COMMITTED가 외부 효과 성공을 뜻하지 않음
- 영수증/결과 인지 계약 및 보존은 HOLD

판정: PARTIAL

### 내부 명령 처리 발생

식별자: `CTX.INTERNAL_COMMAND` · OCCURRENCE

정확 요청을 수신한 뒤 내부 효과를 원자 확정하거나 미반영을 확인하는 처리 발생. 요청값·응답값·호출자 인지와 구별.

식별/귀속: owner+kind+target/new slot+key; payload digest 별도

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 명령 요청값 | F.INTERNAL_COMMAND.request | 정확 요청 | 내부 명령 요청값 (VAL.COMMAND_REQUEST_DATA) | 1 |
| 내부 명령 확정 상태 | F.INTERNAL_COMMAND.phase | 실제 내부 처리 상태 | 내부 명령 확정 상태 (ST.COMMAND_COMMIT) | 1 |
| 처리 세대 | F.INTERNAL_COMMAND.generation | 정확 처리 세대 | 처리 세대 (V.GENERATION) | 1 |
| 명령 결과값 | F.INTERNAL_COMMAND.result | 정확 결과 | 내부 명령 결과값 (VAL.COMMAND_RESULT_DATA) | 0..1 |
| 수신 시각 | F.INTERNAL_COMMAND.at | 처리 기록 생성 | 시각 (V.TIME) | 1 |

상태: 내부 명령 확정 상태 (ST.COMMAND_COMMIT)

- 명령 기록 부재는 객체 부재; 실패가 아님
- 효과와 결과 기록 원자 확정
- 지연 반영 가능하면 미반영 확정 금지

판정: PARTIAL

### 실행 고정 입력값

식별자: `VAL.FROZEN_INPUT` · COMPOSITE_VALUE

수락된 정확 목표에서 사용할 정보 승인 입력값·규칙·범위를 고정한 참조값. 원본 최신 내용과 구별.

식별/귀속: accepted+goal+exact plan/version/digest

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 고정 목표 | F.FROZEN_INPUT.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 고정 입력안 버전 | F.FROZEN_INPUT.plan | 정확 입력 버전 | 플랫폼 입력안 버전 (OBJ.INPUT_PLAN) | 1 |
| 정보 승인 기록 | F.FROZEN_INPUT.info | 해당 목표 승인 근거 | 정보 승인 기록 (OBJ.INFO_APPROVAL) | 1 |
| 고정 입력 해시 | F.FROZEN_INPUT.digest | 정확 입력 검증 근거 | 지정 알고리즘으로 계산한 내용 해시 (V.DIGEST) | 1 |
| 고정 규칙 | F.FROZEN_INPUT.rules | 정확 적용 규칙 | 버전 있는 규칙 (RULE.RULE) | 0..n |
| 고정 범위 | F.FROZEN_INPUT.scope | 정확 목표 및 입력 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 수락 후 다른 입력/규칙/대상으로 무단 교체 금지

판정: PARTIAL

### 실행 수락 기록

식별자: `OBJ.ACCEPTED_EXECUTION` · RECORD

검증된 실행 승인 및 입력 버전·목표 범위를 받아들였음을 고정한 기록. 수락 이후 실제 실행 발생 및 외부 효과와 구별.

식별/귀속: accepted_id+job+request key+exact approval/input refs

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 수락 식별값 | F.ACCEPTED_EXECUTION.id | 정확 수락 기록 | 수락된 업무의 고유 식별값 (V.ID.ACCEPTED_EXECUTION) | 1 |
| 수락 업무 | F.ACCEPTED_EXECUTION.job | 정확 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 실행 승인 기록 | F.ACCEPTED_EXECUTION.approval | 정확 승인 | 실행 승인 기록 (OBJ.EXEC_APPROVAL) | 1 |
| 목표별 실행 고정 입력값 | F.ACCEPTED_EXECUTION.inputs | 수락 목표별 고정 입력 | 실행 고정 입력값 (VAL.FROZEN_INPUT) | 1..n |
| 요청 키 | F.ACCEPTED_EXECUTION.key | 정확 명령 상관 | 요청 키 (V.REQUEST_KEY) | 1 |
| 수락 시각 | F.ACCEPTED_EXECUTION.at | 정확 수락 시점 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 수락 목표 및 입력 범위 변경 금지
- 수락 후 실제 쓰기 성공 아님
- 정확 명령 결과와 수락 생성 원자적

판정: PARTIAL

### 수락 범위 고정 관계

식별자: `REL.ACCEPTANCE_FREEZE` · RELATION

정확 실행 수락 기록에서 승인·목표·요청·입력안 버전을 고정 참조하는 관계 사실.

식별/귀속: accepted_id+reference role+exact target/version

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 실행 수락 | F.ACCEPTANCE_FREEZE.acceptance | 정확 수락 | 실행 수락 기록 (OBJ.ACCEPTED_EXECUTION) | 1 |
| 고정 대상 참조 | F.ACCEPTANCE_FREEZE.target | 정확 승인/목표/요청/입력 버전 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 고정 참조 목적 | F.ACCEPTANCE_FREEZE.role | 정확 참조 역할 | 정확 요청·결정 사유 (V.REASON) | 1 |

상태: 불변 수락 범위의 연결 사실; 변경은 새 준비/승인

판정: PARTIAL

### 수락 업무 실행 생명주기

식별자: `ST.WORK_LIFECYCLE` · STATE_AXIS

수락 전 실행 발생 부재; 사용자의 일반 중단 버튼 및 실행 후 원복 없음.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 수락됨 | ST.WORK_LIFECYCLE.ACCEPTED | 정확 수락 기록에 근거한 실행 발생 |
| 실행 중 | ST.WORK_LIFECYCLE.RUNNING | 정확 목표의 시도/관측/검증 처리 |
| 추가 실행 차단 중 | ST.WORK_LIFECYCLE.FENCING | 안전 차단 및 남은 정리 의무 처리 |
| 실행 종료 | ST.WORK_LIFECYCLE.ENDED | 추가 실행 없음; 성공과 별개 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| ACCEPTED | RUNNING | 정확 수락/최신 조건 검증 |
| ACCEPTED,RUNNING | FENCING | 오류·권한 상실 등 안전 차단 필요 |
| ACCEPTED,RUNNING | ENDED | 모든 목표 종료 조건 및 정리 의무 인계 확인 |
| FENCING | ENDED | 새 접근 차단·남은 의무/불명 기록 |

- 수락 전 실행 발생 부재; 사용자의 일반 중단 버튼 및 실행 후 원복 없음.

판정: PARTIAL

### 수락 업무 실행 발생

식별자: `CTX.WORK_EXECUTION` · OCCURRENCE

정확 수락 기록의 목표 범위를 실행하는 특정 세대. 개별 쓰기 시도·실행 종료 결과·효과 판정과 구별.

식별/귀속: owner+accepted target work+execution generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 실행 소유 계정 | F.WORK_EXECUTION.owner | 정확 소유자 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 실행 수락 기록 | F.WORK_EXECUTION.accepted | 정확 수락 범위 | 실행 수락 기록 (OBJ.ACCEPTED_EXECUTION) | 1 |
| 실행 목표 | F.WORK_EXECUTION.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 실행 세대 | F.WORK_EXECUTION.generation | 정확 실행 발생 | 처리 세대 (V.GENERATION) | 1 |
| 실행 생명주기 | F.WORK_EXECUTION.phase | 실행 단계 | 수락 업무 실행 생명주기 (ST.WORK_LIFECYCLE) | 1 |
| 세션 정리 결과값 | F.WORK_EXECUTION.cleanup | 정확 세션 차단·폐기 결과 | 세션 정리 결과값 (VAL.SESSION_CLEANUP_RESULT) | 0..1 |

상태: 수락 업무 실행 생명주기 (ST.WORK_LIFECYCLE)

- 종료와 효과 성공 구별
- 종료 후 재활성화 금지; 필요한 경우 새 준비/승인/후속 업무
- 성공 목표 보존, 문제 영향 범위만 차단

판정: PARTIAL

### 외부 쓰기 시도 단계

식별자: `ST.WRITE_ATTEMPT_PHASE` · STATE_AXIS

시도 기록과 외부 실제 반영 구분; 전송/반영 불명은 효과 판정 축에서 관리. ENDED라도 효과 불명 가능.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 시도 예약됨 | ST.WRITE_ATTEMPT_PHASE.RESERVED | 외부 효과 전 정확 시도 기록/예약 |
| 외부 쓰기 진행 중 | ST.WRITE_ATTEMPT_PHASE.IN_FLIGHT | 외부 쓰기 호출 또는 처리 시도 진행 중 |
| 시도 종료 | ST.WRITE_ATTEMPT_PHASE.ENDED | 해당 시도에서 새 외부 쓰기를 하지 않음 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| RESERVED | IN_FLIGHT | 실행 직전 정확 승인/세션/충돌/정책 검사 통과 |
| RESERVED | ENDED | 전송 전 차단 또는 제한 확정 |
| IN_FLIGHT | ENDED | 해당 시도 새 쓰기 종료; 실제 효과 판정 별도 |

- 시도 기록과 외부 실제 반영 구분; 전송/반영 불명은 효과 판정 축에서 관리. ENDED라도 효과 불명 가능.

판정: PARTIAL

### 외부 쓰기 시도

식별자: `CTX.WRITE_ATTEMPT` · OCCURRENCE · MOCK_ONLY_EXTERNAL

수락된 정확 목표의 효과 범위에 대해 예약되고 전송·실행되는 하나의 시도. 외부 실제 효과 성공과 별개.

식별/귀속: attempt_id+acceptance+goal+session/generation+effect scope

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 쓰기 시도 식별값 | F.WRITE_ATTEMPT.id | 정확 시도 | 외부 쓰기 시도의 고유 식별값 (V.ID.WRITE_ATTEMPT) | 1 |
| 업무 실행 발생 | F.WRITE_ATTEMPT.execution | 정확 실행 세대 | 수락 업무 실행 발생 (CTX.WORK_EXECUTION) | 1 |
| 실행 수락 | F.WRITE_ATTEMPT.accepted | 정확 수락 근거 | 실행 수락 기록 (OBJ.ACCEPTED_EXECUTION) | 1 |
| 목표 | F.WRITE_ATTEMPT.goal | 정확 효과 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 업무 외부 세션 | F.WRITE_ATTEMPT.session | 정확 세션·계정·세대 | 업무 한정 외부 인증 세션 (CTX.EXTERNAL_SESSION) | 1 |
| 외부 효과 범위값 | F.WRITE_ATTEMPT.scope | 정확 예약 효과 범위 | 외부 효과 범위값 (VAL.EFFECT_SCOPE) | 1 |
| 쓰기 시도 단계 | F.WRITE_ATTEMPT.phase | 예약/진행/종료 | 외부 쓰기 시도 단계 (ST.WRITE_ATTEMPT_PHASE) | 1 |
| 시작 시각 | F.WRITE_ATTEMPT.started_at | 정확 시작 | 시각 (V.TIME) | 1 |
| 종료 시각 | F.WRITE_ATTEMPT.ended_at | 시도 종료 | 시각 (V.TIME) | 0..1 |
| 응답 근거 | F.WRITE_ATTEMPT.response | 외부 응답 관측; 성공 단정 아님 | 근거 기록 (OBJ.EVIDENCE) | 0..1 |
| 오류 정보값 | F.WRITE_ATTEMPT.error | 정확 오류 | 오류 정보값 (VAL.ERROR) | 0..1 |

상태: 외부 쓰기 시도 단계 (ST.WRITE_ATTEMPT_PHASE)

- 성공/불명 같은 효과 재쓰기 금지
- 미발생 및 지연 반영 불가 확인 뒤 별도 재진행 허용 검토
- 전송 종료와 효과 확인 구별

판정: PARTIAL

### 조회 요청 단계

식별자: `ST.READ_REQUEST_PHASE` · STATE_AXIS

조회 실행 단계와 관측의 품질 및 실제 외부 상태 분리.

식별/귀속: 정확 귀속 인스턴스의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 조회 처리 중 | ST.READ_REQUEST_PHASE.PENDING | 조회 처리 중 |
| 조회 처리 종료 | ST.READ_REQUEST_PHASE.ENDED | 조회 실행 종료; 관측 확보/불가와 구별 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| PENDING | ENDED | 정확 조회 처리 종료 및 관측 결과/오류 기록 |

- 조회 실행 단계와 관측의 품질 및 실제 외부 상태 분리.

판정: PARTIAL

### 외부 조회 요청 발생

식별자: `CTX.READ_REQUEST` · OCCURRENCE · BLOCKED_EXTERNAL

정확 외부 대상·조회 목적·차원에 대한 허용된 특정 조회 처리 발생. 관측 기록과 실제 외부 상태 별개.

식별/귀속: owner+read_request_id+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 조회 소유 계정 | F.READ_REQUEST.owner | 정확 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 조회 요청 키 | F.READ_REQUEST.id | 정확 조회 발생 | 요청 키 (V.REQUEST_KEY) | 1 |
| 조회 세대 | F.READ_REQUEST.generation | 정확 조회 세대 | 처리 세대 (V.GENERATION) | 1 |
| 조회 대상 | F.READ_REQUEST.target | 정확 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 1 |
| 조회 범위 | F.READ_REQUEST.scope | 허용된 차원·필드 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |
| 권한 검증 결과 | F.READ_REQUEST.authority | 정확 권한 근거 | 외부 권한 검증 결과값 (VAL.CHECK_RESULT_DATA/EXTERNAL_PERMISSION) | 1 |
| 조회 요청 단계 | F.READ_REQUEST.phase | 조회 수명 | 조회 요청 단계 (ST.READ_REQUEST_PHASE) | 1 |
| 외부 관측 기록 | F.READ_REQUEST.observations | 확보한 유효 관측 | 외부 독립 관측 기록 (OBJ.OBSERVATION) | 0..n |

상태: 조회 요청 단계 (ST.READ_REQUEST_PHASE)

- 새 조회는 새 세대
- 실패/불명/빈 결과와 실제 대상 부재 구별

판정: PARTIAL

### 외부 존재 관측값

식별자: `VAL.OBS_EXISTENCE` · ENUM

정확 외부 대상 존재를 관측한 값. NOT_FOUND 하나만으로 삭제 성공 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 존재 관측 | VAL.OBS_EXISTENCE.PRESENT | 존재 관측 |
| 조회상 찾지 못함 | VAL.OBS_EXISTENCE.NOT_FOUND | 조회상 찾지 못함 |
| 접근 거절 | VAL.OBS_EXISTENCE.ACCESS_DENIED | 접근 거절 |
| 조회 불가 | VAL.OBS_EXISTENCE.UNAVAILABLE | 조회 불가 |
| 존재 여부 불명 | VAL.OBS_EXISTENCE.UNKNOWN | 존재 여부 불명 |

판정: PARTIAL

### 외부 독립 관측 기록

식별자: `OBJ.OBSERVATION` · RECORD · BLOCKED_EXTERNAL

정확 외부 대상/조회 요청·시점·차원의 관측값 및 근거를 고정한 기록. 실제 외부 상태 자체나 목표 효과 판정과 구별.

식별/귀속: observation_id+read request+target+dimension/time

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 관측 식별값 | F.OBSERVATION.id | 정확 관측 | 외부 독립 관측의 고유 식별값 (V.ID.OBSERVATION) | 1 |
| 조회 요청 발생 | F.OBSERVATION.request | 정확 독립 조회 문맥 | 외부 조회 요청 발생 (CTX.READ_REQUEST) | 1 |
| 외부 관리 대상 | F.OBSERVATION.target | 공식 동일성이 확인된 정확 대상 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 |
| 관측 품질 구분 | F.OBSERVATION.quality | 관측 확보/불가/상충/식별 불명 | 외부 조회 상태 (E.OBSERVATION) | 1 |
| 외부 존재 관측값 | F.OBSERVATION.existence | 존재 차원의 관측 | 외부 존재 관측값 (VAL.OBS_EXISTENCE) | 0..1 |
| 접수 관측값 | F.OBSERVATION.receipt | 접수 확인 구분 | 접수 상태 (E.RECEIPT) | 0..1 |
| 심사 관측값 | F.OBSERVATION.review | 심사 진행/승인/반려 | 심사 상태 (E.REVIEW) | 0..1 |
| 공개 관측값 | F.OBSERVATION.publication | 외부 공개 여부 | 공개 상태 (E.PUBLICATION) | 0..1 |
| 모집 관측값 | F.OBSERVATION.recruitment | 모집 가능 여부 | 모집 가능 상태 (E.RECRUITMENT) | 0..1 |
| 게시 시각 | F.OBSERVATION.published_at | 관측된 게시 시각 | 시각 (V.TIME) | 0..1 |
| 갱신 시각 | F.OBSERVATION.updated_at | 관측된 갱신 시각 | 시각 (V.TIME) | 0..1 |
| 관측 게시 링크 | F.OBSERVATION.url | 외부 관측 링크 | 웹 자원 주소 (V.URL) | 0..1 |
| 관측 시각 | F.OBSERVATION.at | 관측 당시 시점 | 시각 (V.TIME) | 1 |
| 관측 근거 | F.OBSERVATION.evidence | 정확 출처 및 관측 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 오류 정보값 | F.OBSERVATION.error | 조회 오류 | 오류 정보값 (VAL.ERROR) | 0..1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 접수와 심사 승인·공개·모집은 별도 차원
- 권한 거절/불명/찾지 못함은 삭제 성공이 아님
- 동일성 및 독립 관측 근거 없으면 효과 성공 판정 금지

판정: PARTIAL

### 관측 대상 관계

식별자: `REL.OBSERVATION_TARGET` · RELATION · BLOCKED_EXTERNAL

특정 관측 기록과 공식 동일성이 확인되는 정확 외부 대상의 연결 사실.

식별/귀속: observation_id+stable exact external target

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 관측 기록 | F.OBSERVATION_TARGET.observation | 정확 관측 | 외부 독립 관측 기록 (OBJ.OBSERVATION) | 1 |
| 관측된 외부 대상 | F.OBSERVATION_TARGET.target | 확인된 정확 대상; 불명 시 없음 | 외부 관리 대상 참조값 (VAL.EXTERNAL_TARGET_REF) | 0..1 |

상태: 기록의 연결 사실; 현재 외부 상태 아님

판정: PARTIAL

### 외부 효과 판정 기록

식별자: `OBJ.EFFECT_RESULT` · RECORD · BLOCKED_EXTERNAL

정확 목표와 쓰기 시도/효과 범위에 대해 독립 관측 근거가 증명하는 효과 판정을 고정한 기록.

식별/귀속: result_id+goal+attempt/effect scope+판정 버전

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 효과 판정 식별값 | F.EFFECT_RESULT.id | 정확 판정 기록 | 개별 목표 외부 효과 판정의 고유 식별값 (V.ID.EFFECT_RESULT) | 1 |
| 판정 목표 | F.EFFECT_RESULT.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 1 |
| 쓰기 시도 | F.EFFECT_RESULT.attempt | 실제 관련 시도; 미시도일 때 없음 | 외부 쓰기 시도 (CTX.WRITE_ATTEMPT) | 0..1 |
| 판정 효과 범위 | F.EFFECT_RESULT.scope | 정확 효과 범위; 쓰기 목표에서 필요 | 외부 효과 범위값 (VAL.EFFECT_SCOPE) | 0..1 |
| 독립 관측 기록 | F.EFFECT_RESULT.observations | 정확 독립 관측 | 외부 독립 관측 기록 (OBJ.OBSERVATION) | 0..n |
| 효과 증명 규칙 | F.EFFECT_RESULT.rule | 정확 효과 판정 기준 | 버전 있는 규칙 (RULE.RULE) | 1 |
| 외부 효과 판정값 | F.EFFECT_RESULT.result | 확인/미발생/불명/미시도 | 개별 외부 효과 판정 (E.EFFECT) | 1 |
| 판정 근거 | F.EFFECT_RESULT.evidence | 정확 판정 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 판정 시각 | F.EFFECT_RESULT.at | 해당 판정 시점 | 시각 (V.TIME) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- CONFIRMED는 정확 목표에 대한 독립 증거 필요
- NOT_OCCURRED은 실제 미발생 및 지연 효과 차단 검증과 구별; 재쓰기에는 둘 다 필요
- 후속 판정은 새 기록; 기존 성공 기록 변경 금지

판정: PARTIAL

### 업무 문제 기록

식별자: `OBJ.ISSUE` · RECORD

정확 문제 종류·영향 범위 및 근거를 고정한 기록. 오류 정보값이나 가변 실행 상태와 별개.

식별/귀속: issue_id+affected scope/version+evidence

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.ISSUE.id | 정확 객체 식별값 | 정확 업무에서 발생한 문제 기록의 고유 식별값 (V.ID.ISSUE) | 1 |
| 업무 | F.ISSUE.job | 업무 | 플랫폼별 업무 (OBJ.JOB) | 0..1 |
| 문제 종류 | F.ISSUE.kind | 문제 종류 | 문제 종류 (E.ISSUE) | 1 |
| 비민감 상세 | F.ISSUE.detail | 비민감 상세 | 비밀 없는 오류 설명 (V.ERROR_DETAIL) | 1 |
| 관련 필드 | F.ISSUE.field | 관련 필드 | 정의된 정확 개별 필드 ID; 임의 문자열 금지 (V.FIELD_KEY) | 0..1 |
| 근거 | F.ISSUE.evidence | 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 시각 | F.ISSUE.at | 시각 | 시각 (V.TIME) | 1 |
| 문제 영향 범위 | F.ISSUE.scope | 해당 문제로 실제 영향을 받는 정확 범위 | 권한 범위값 (V.AUTHORITY_SCOPE) | 1 |

상태: 내용 불변; 현재 적용/보존/권한은 별도 판정

- 문제의 실제 영향 범위만 보류; 독립 목표 일괄 보류 금지

판정: PARTIAL

### 후속 행동 선택지

식별자: `VAL.FOLLOWUP` · COMPOSITE_VALUE

특정 문제·목표에 대해 검토 가능한 후속 행동과 그 허용 조건. 선택 및 실제 수행과 구별.

식별/귀속: issue+goal+followup kind+rule

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 문제 | F.FOLLOWUP.issue | 문제 | 업무 문제 기록 (OBJ.ISSUE) | 1 |
| 조치 종류 | F.FOLLOWUP.kind | 조치 종류 | 후속 조치 종류 (E.FOLLOWUP) | 1 |
| 정확 목표 | F.FOLLOWUP.goal | 정확 목표 | 업무 목표 (OBJ.GOAL) | 0..1 |
| 허용 조건 | F.FOLLOWUP.rule | 허용 조건 | 버전 있는 규칙 (RULE.RULE) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 효과 불명은 확인 경로 우선; 재쓰기 허용 아님
- 일반 중단/실행 원복 기능 추가 아님

판정: PARTIAL

### 업무 종료 결과값

식별자: `VAL.JOB_RESULT_DATA` · COMPOSITE_VALUE

정확 업무 또는 수락 범위의 목표별 효과 판정·문제·후속 선택지를 묶어 나타낸 값. 업무 실행 종료를 성공으로 통합하지 않음.

식별/귀속: job+accepted scope+result version

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 업무 | F.JOB_RESULT_DATA.job | 귀속 업무 | 플랫폼별 업무 (OBJ.JOB) | 1 |
| 수락 범위 | F.JOB_RESULT_DATA.acceptance | 수락된 경우 정확 참조 | 실행 수락 기록 (OBJ.ACCEPTED_EXECUTION) | 0..1 |
| 목표별 효과 판정 | F.JOB_RESULT_DATA.effects | 개별 목표 효과 판정 | 외부 효과 판정 기록 (OBJ.EFFECT_RESULT) | 0..n |
| 업무 문제 기록 | F.JOB_RESULT_DATA.issues | 정확 문제/영향 | 업무 문제 기록 (OBJ.ISSUE) | 0..n |
| 후속 행동 선택지 | F.JOB_RESULT_DATA.followups | 목표별 허용 후속 조치 | 후속 행동 선택지 (VAL.FOLLOWUP) | 0..n |
| 결과 기준 시각 | F.JOB_RESULT_DATA.at | 정확 결과 조회 시점 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 부분 성공의 각 효과 보존
- 실행 종료/성공/사용자 결과 인지/정리 결과 분리

판정: PARTIAL

### 세션 정리 결과값

식별자: `VAL.SESSION_CLEANUP_RESULT` · COMPOSITE_VALUE

정확 외부 세션의 새 접근 차단과 실제 비밀/자원 폐기 확인을 각각 표현하는 판정값.

식별/귀속: session+generation+cleanup result key

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 대상 세션 | F.SESSION_CLEANUP_RESULT.session | 대상 세션 | 업무 한정 외부 인증 세션 (CTX.EXTERNAL_SESSION) | 1 |
| 접근 차단 | F.SESSION_CLEANUP_RESULT.blocked | 접근 차단 | 검사 판정 (E.CHECK) | 1 |
| 폐기 확인 | F.SESSION_CLEANUP_RESULT.discarded | 폐기 확인 | 검사 판정 (E.CHECK) | 1 |
| 근거 | F.SESSION_CLEANUP_RESULT.evidence | 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 시각 | F.SESSION_CLEANUP_RESULT.at | 시각 | 시각 (V.TIME) | 1 |

상태: 정확 소속 슬롯의 값; 독립 상태 없음

- 차단 성공과 폐기 확인은 별개
- 폐기 불명은 완료 성공으로 표시 금지
- 1차 임시 세션 정리 의무 유지

판정: PARTIAL

### 처리 결과 인지 구분

식별자: `E.RESULT_KNOWLEDGE` · ENUM

호출자 또는 확인자가 실제 처리 결과를 어느 정도 확인했는지 구별. 명령/외부 효과 자체 상태 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 정확 결과 확인 | E.RESULT_KNOWLEDGE.KNOWN | 정확 결과 확인 |
| 결과 인지 불명 | E.RESULT_KNOWLEDGE.UNKNOWN | 결과 인지 불명 |
| 미확인 | E.RESULT_KNOWLEDGE.NOT_CHECKED | 확인 근거 부재에서 파생; 가짜 처리 발생 생성 금지 |

판정: PARTIAL

### 정확 결과 확인 시도

식별자: `CTX.RESULT_CHECK` · OCCURRENCE

정확 명령·외부 효과·세션 결과에 대한 독립 상관/확인 시도가 필요한 경우에만 존재하는 처리 문맥. 단순 조회나 검증의 기본형과 구별.

식별/귀속: owner+check key+exact target/request/attempt+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 확인 소유 계정 | F.RESULT_CHECK.owner | 정확 계정 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 확인 요청 키 | F.RESULT_CHECK.id | 정확 확인 시도 | 요청 키 (V.REQUEST_KEY) | 1 |
| 확인 대상 | F.RESULT_CHECK.target | 정확 명령/시도/자원 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 확인 세대 | F.RESULT_CHECK.generation | 정확 확인 발생 | 처리 세대 (V.GENERATION) | 1 |
| 결과 인지 구분 | F.RESULT_CHECK.knowledge | 정확 근거에 따른 인지값 | 처리 결과 인지 구분 (E.RESULT_KNOWLEDGE) | 0..1 |
| 결과 확인 근거 | F.RESULT_CHECK.evidence | 정확 결과 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 확인 시각 | F.RESULT_CHECK.at | 확인 시점 | 시각 (V.TIME) | 1 |

상태: 독립 가변 수명 필요성 HOLD; 결과 인지값 별도

- 단순 조회에서 독립 확인 ID를 강제하지 않음
- 결과 불명에서 새 실행으로 우회 금지

판정: PARTIAL

### 처리 시도 상관 관계

식별자: `REL.ATTEMPT_CORRELATION` · RELATION

정확 요청 또는 수락과 그 처리 시도·세대 간 연결 사실.

식별/귀속: request/accepted ref+occurrence+generation+role

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 요청 또는 수락 참조 | F.ATTEMPT_CORRELATION.request | 정확 원인 요청/수락 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 처리 시도 참조 | F.ATTEMPT_CORRELATION.attempt | 정확 발생과 세대 | 대상 참조값 (V.TYPED_TARGET_REF) | 1 |
| 상관 관계 목적 | F.ATTEMPT_CORRELATION.role | 원인/후속 확인 등 구분 | 정확 요청·결정 사유 (V.REASON) | 1 |

상태: 상관 사실; 현재 처리 상태와 별개

판정: PARTIAL

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 명령 내용 해시 | V.COMMAND_PAYLOAD_DIGEST | 동일 키의 의미상 동일 요청 내용을 대조하기 위한 정확 정규화 입력의 해시값. | digest | 정규화 방식/키 범위/보존 기간은 IF 합의 필요; 해시만으로 다른 scope 동일시 금지 |

공통 검증: [05~06 검증 기록](./TERM-CLOSURE-VALIDATION-05-06.md)
