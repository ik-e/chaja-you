# 공통 용어 변경분 및 정의 규칙

기존 [DEF](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-definition-contracts-v1.2.json), [ACT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json), [AXIS](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-contract-verification-v1.2.json), [REVIEW](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-review-overlay-v1.3.json) 보존. 현재 변경분은 D02~D05와 직접 충돌하는 표현만 대체하며 개별 의미 확인 후보다. [RULE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/TERM-NORMALIZATION-VALIDATION-V1.1.md) 18 규칙 적용.

| 분류 | 정의 |
| --- | --- |
| 주체 | S.HUMAN / SYS.CHAJAYOU / SYS.EXTERNAL_PLATFORM. 역할·계정·인증·권한 독립. |
| 객체 | 정확 독립 식별/관리 또는 근거가 필요한 대상. 물리 테이블 수와 동일하지 않음. |
| 값 | 정확 소속 슬롯의 구성/요청 데이터. 독립 ID 강제 없음. |
| 관계 | 양 끝·범위·방향·수명. 소유/역할/관리 연결 구별. |
| 문맥 | 접속·인증·실행의 처리 문맥. 접속·입력·수정 등 행위 자체는 객체 아님. |
| 동작 | 주체 하나, 정확 대상 타입/id 또는 생성 슬롯, 입력·조건·효과·출력·오류. 요청/수신/효과/관측/판정 구별. |
| 상태 | 정확 귀속과 전이. 종료 여부와 결과 판정 별개. |
| 판정/규칙 | 관측·근거에 의한 결론과 적용 규칙/버전. 성공 표시 직접 SET 금지. |
| 값 편집 | 부재·빈값·0·빈 목록·CLEAR 구별. 반복 항목 parent+item ID, 수정 revision 별개. |

## 용어 변경 (15)
| ID | 종류/범위 | 정의 | 식별 | 연결 |
| --- | --- | --- | --- | --- |
| OBJ.LESSON | OBJECT / P1 | 레슨 관리 식별 단위, 최신 확정 버전 참조 및 관리 상태. 확정 내용과 관리 ID 분리. | owner+lesson_id | OBJ.LESSON_REVISION; REL.LESSON_LINK; ST.LESSON_MANAGEMENT |
| OBJ.LESSON_REVISION | OBJECT / P1 | 불변 확정 내용·생성 시각·자료/필요 권리 참조. 편집값과 독립. 버전 개수 정책과 승인 근거 별개. | lesson_id+revision | VAL.LESSON_CONTENT; V.VERSION; OBJ.LESSON |
| OBJ.NEW_EDIT | OBJECT / P1 | 임시저장 가능한 신규 편집 데이터, 초안 revision. 확정 저장 전 확정 레슨 없음; OPEN/SAVED/DISCARDED. | owner+edit_id+NEW | OBJ.LESSON_REVISION; ST.EDIT_LIFECYCLE |
| OBJ.EXISTING_EDIT | OBJECT / P1 | 기준 확정 revision과 편집 내용/초안 revision. 임시저장 시 확정본 미변경; 충돌 별도. | owner+edit_id+EXISTING+lesson_id | OBJ.LESSON_REVISION; ST.EDIT_LIFECYCLE |
| RULE.LESSON_REVISION_RETENTION | RULE / P1 | ALL_COMMITTED 기본, LAST_5_PREVIOUS(최신+이전 최대5) 미활성 대안. 권리 삭제/업무 근거 제한 포함. | policy_id+rule_version | OBJ.LESSON_REVISION; OBJ.SNAPSHOT |
| VAL.INTERNAL_DRAFT_SAVE_COMMAND | VALUE / P1 | edit_id, expected draft_revision, payload, key; 검증 owner 문맥. 명령 반영 여부 별도. | 정확 요청 슬롯 | OBJ.NEW_EDIT; OBJ.EXISTING_EDIT; CTX.INTERNAL_COMMAND |
| OBJ.SNAPSHOT | OBJECT / P1 | 승인에 필요한 정확 값/자료/규칙 고정. 과거 원본의 보존/축소와 독립적으로 수락 업무 근거 유지. | snapshot_id+lesson_id+source_revision+scope+digest | OBJ.LESSON_REVISION; VAL.FROZEN_INPUT |
| VAL.EXTERNAL_DELETE_SCOPE | VALUE / P1_BLOCKED_EXTERNAL | 정확 기존 관리 대상 subtype/id/parent/account, DELETE 효과 및 공유 영향. 비공개/모집 중단/연결 해제와 구별. | 정확 goal scope | VAL.EXTERNAL_TARGET_REF; VAL.EFFECT_SCOPE; OBJ.GOAL |
| VAL.OBS_EXISTENCE | VALUE / P1_BLOCKED_EXTERNAL | PRESENT/NOT_FOUND/ACCESS_DENIED/UNAVAILABLE/UNKNOWN 후보. NOT_FOUND 단독 삭제 성공 증거 아님. | observation_id+dimension | OBJ.OBSERVATION; OBJ.EFFECT_RESULT |
| OBJ.MONITOR | OBJECT / P2_CONDITIONAL | 정확 조회 범위·주기/기간·읽기 경로·동의/권한 참조. 설정과 개별 실행 문맥 독립. P2 비활성. | owner+monitor_id+config_version | OBJ.RETENTION_APPROVAL; CTX.MONITOR_RUN |
| OBJ.RETENTION_APPROVAL | OBJECT / P2_CONDITIONAL | 인증 유지 목적/기간/계정/범위 동의·거절 및 별도 철회 근거. 외부 허용 또는 인증 유효성 보장 아님. | approval_id+owner+scope+version+time | CTX.EXTERNAL_SESSION; OBJ.MONITOR |
| VAL.MONITOR_READ_SCOPE | VALUE / P2_CONDITIONAL | 정확 관리 대상과 읽을 차원 MANAGED_LISTING_STATE/LINKED_APPLICATIONS. 타인/임의 수강생·쓰기 권한 금지. | monitor_id+config_version+scope slot | OBJ.MONITOR; VAL.EXTERNAL_TARGET_REF |
| OBJ.EXTERNAL_APPLICATION_REF | OBJECT / P2_CONDITIONAL | 정확 관리 공고에 연결된 신청 식별. 학생 자체 계정·상담 객체 아님. 공식 식별/관계/읽기 권한 근거 필수. | platform+external account+native application id+공식 parent | OBJ.MONITOR; OBJ.OBSERVATION |
| VAL.APPLICATION_OBSERVED_FIELDS | VALUE / P2_CONDITIONAL | 신청 식별/공고 관계/신청 상태·시각 등 최소 필드 후보. 실제 허용/보존/공개 범위 확인 전 미채택. | application_ref+observation dimension | OBJ.EXTERNAL_APPLICATION_REF; OBJ.OBSERVATION |
| CTX.MONITOR_RUN | CONTEXT / P2_CONDITIONAL | 개별 실행과 목표별 읽기/관측. 설정 수명과 실행 수명 독립; ST.MONITOR_LIFECYCLE 귀속 및 세부 코드 재검토. | monitor_id+config_version+run_id | OBJ.MONITOR; OBJ.OBSERVATION |

## 동작 변경 (24)
### ACT.CD_REQUEST_INTERNAL_DRAFT_SAVE (P1)
- 주체: S.HUMAN; 대상: OBJ.NEW_EDIT | OBJ.EXISTING_EDIT
- 입력: VAL.INTERNAL_DRAFT_SAVE_COMMAND; 출력: 저장 의도
- 조건: 본인 OPEN 편집·정확 키/초안 revision
- 효과: 임시저장 요청만; 확정본 미변경
- 오류: 동일 요청 확인
- 근거/기존 ID: D03 / 신규

### ACT.CD_PERSIST_INTERNAL_DRAFT (P1)
- 주체: SYS.CHAJAYOU; 대상: OBJ.NEW_EDIT | OBJ.EXISTING_EDIT
- 입력: VAL.INTERNAL_DRAFT_SAVE_COMMAND; CTX.INTERNAL_COMMAND; 출력: 동일 편집+초안 revision+명령 결과
- 조건: owner·기준 초안·키 검사
- 효과: 편집만 저장, OPEN 유지; 확정 버전 미생성
- 오류: 충돌/실패/불명 구별
- 근거/기존 ID: D03 / 신규

### ACT.CD_REQUEST_INTERNAL_DRAFT_READ (P1)
- 주체: S.HUMAN; 대상: OBJ.NEW_EDIT | OBJ.EXISTING_EDIT
- 입력: edit_id; 출력: 조회 의도
- 조건: 본인 편집
- 효과: 읽기 요청
- 오류: 접근/부재/불명 구별
- 근거/기존 ID: D03 / 신규

### ACT.CD_READ_INTERNAL_DRAFT (P1)
- 주체: SYS.CHAJAYOU; 대상: OBJ.NEW_EDIT | OBJ.EXISTING_EDIT
- 입력: edit_id+verified owner; 출력: 편집값+기준 확정 revision+초안 revision
- 조건: 정확 소유권·편집 수명
- 효과: 읽기만
- 오류: 거절/부재/불명
- 근거/기존 ID: D03 / 신규

### B.SAVE_NEW (P1)
- 주체: SYS.CHAJAYOU; 대상: OBJ.NEW_EDIT
- 입력: OBJ.SAVE_NEW_REQUEST; edit; key; access check; 출력: OBJ.LESSON+OBJ.LESSON_REVISION(1)
- 조건: owner·값·명령 검사
- 효과: 원자적 레슨+최초 확정 버전+최신 참조 생성, 편집 SAVED
- 오류: 실패/불명 동일 키 조회
- 근거/기존 ID: D02,D03 / B.SAVE_NEW

### B.SAVE_EXISTING (P1)
- 주체: SYS.CHAJAYOU; 대상: OBJ.LESSON
- 입력: OBJ.EXISTING_EDIT; OBJ.SAVE_EXISTING_REQUEST; expected revision; key; 출력: OBJ.LESSON+새 OBJ.LESSON_REVISION
- 조건: owner·기준 버전·값·명령 검사
- 효과: 새 확정 버전+최신 참조 원자 갱신, 이전본 불변, 편집 SAVED; no-op 정책 합의
- 오류: 충돌/미반영/불명 구별
- 근거/기존 ID: D02,D03 / B.SAVE_EXISTING

### ACT.CD_REQUEST_REVISION_LIST (P1_UI_CANDIDATE)
- 주체: S.HUMAN; 대상: OBJ.LESSON
- 입력: lesson_id; 출력: 버전 목록 조회 의도
- 조건: 본인·UI 채택 별도
- 효과: 읽기 요청
- 오류: 빈 목록/실패 구별
- 근거/기존 ID: D09 / UA-223

### ACT.CD_LIST_REVISIONS (P1_UI_CANDIDATE)
- 주체: SYS.CHAJAYOU; 대상: OBJ.LESSON
- 입력: lesson_id+owner; 출력: 보존 revision 목록
- 조건: 소유권·보존 규칙
- 효과: 읽기만
- 오류: 부분/실패/불명
- 근거/기존 ID: D09 / UA-223

### ACT.CD_REQUEST_REVISION_READ (P1_UI_CANDIDATE)
- 주체: S.HUMAN; 대상: OBJ.LESSON_REVISION
- 입력: lesson_id+revision; 출력: 정확 버전 조회 의도
- 조건: 본인·UI 채택 별도
- 효과: 읽기 요청
- 오류: 부재/삭제/불명
- 근거/기존 ID: D09 / UA-223

### ACT.CD_READ_REVISION (P1_UI_CANDIDATE)
- 주체: SYS.CHAJAYOU; 대상: OBJ.LESSON_REVISION
- 입력: lesson_id+revision+owner; 출력: 허용 버전 내용
- 조건: 권리·보존·공개 범위
- 효과: 읽기만; 최신본 미변경
- 오류: 미보존/거절/불명
- 근거/기존 ID: D09 / UA-223

### ACT.CD_REQUEST_EXTERNAL_DELETE (P1_BLOCKED_EXTERNAL)
- 주체: S.HUMAN; 대상: VAL.EXTERNAL_DELETE_SCOPE
- 입력: 정확 기존 대상+삭제 의도; 출력: VAL.SELECTION
- 조건: 관리 권한·영향 안내
- 효과: 삭제 준비 요청만
- 오류: 불명/비지원 보류
- 근거/기존 ID: D04 / UA-230; B.PREPARE_REQUEST

### ACT.CD_ASSESS_DELETE_SCOPE (P1_BLOCKED_EXTERNAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.GOAL
- 입력: VAL.EXTERNAL_DELETE_SCOPE; RULE.SUPPORT_RULE; OBJ.TARGET_OBSERVATION; 출력: 검사/영향 판정
- 조건: 정확 대상·공유 영향·지원/허용 근거
- 효과: 효과 범위 판정만; 대체 효과 선택 금지
- 오류: 근거 불명 HOLD
- 근거/기존 ID: D04 / B.CREATE_GOAL

### ACT.CD_DISPATCH_APPROVED_DELETE (P1_BLOCKED_EXTERNAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.GOAL
- 입력: OBJ.ACCEPTED_EXECUTION; delete scope; effect claim; auth; 출력: CTX.WRITE_ATTEMPT
- 조건: 정확 승인·허용·세션·효과 예약; mock-only
- 효과: 삭제 시도만, 성공 아님
- 오류: 효과 불명 재쓰기 금지
- 근거/기존 ID: D04 / ACT.DISPATCH_EXTERNAL_WRITE

### ACT.CD_EXTERNAL_PROCESS_DELETE (P1_BLOCKED_EXTERNAL)
- 주체: SYS.EXTERNAL_PLATFORM; 대상: 정확 외부 관리 대상 subtype
- 입력: 공식 삭제 요청; 출력: 외부 응답/효과
- 조건: 공식 조건 미검증
- 효과: 외부 시스템 실제 삭제 처리(모델만)
- 오류: 응답≠독립 효과 근거
- 근거/기존 ID: D04 / 신규

### ACT.CD_ASSESS_DELETE_EFFECT (P1_BLOCKED_EXTERNAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.GOAL
- 입력: attempt+observation+VAL.OBS_EXISTENCE+rule; 출력: OBJ.EFFECT_RESULT
- 조건: 동일 계정/대상/효과 독립 증거
- 효과: 확인/미발생/불명 판정
- 오류: 404 단독 성공 금지; 불명 차단
- 근거/기존 ID: D04 / B.JUDGE_EFFECT

### ACT.CD_REQUEST_MONITOR_CONFIG (P2_CONDITIONAL)
- 주체: S.HUMAN; 대상: OBJ.MONITOR 또는 신규 설정 슬롯
- 입력: VAL.MONITOR_READ_SCOPE; 기간/주기; 출력: 설정 의도
- 조건: 별도 P2 승인·본인 범위
- 효과: 설정 요청만
- 오류: 조건 부족 보류
- 근거/기존 ID: D05 / B.SET_MONITOR_TARGET

### ACT.CD_SAVE_MONITOR_CONFIG (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.MONITOR 또는 신규 설정 슬롯
- 입력: config+owner+key; 출력: OBJ.MONITOR
- 조건: 설정 권한·범위 검사
- 효과: 설정 버전 저장; 활성화 아님
- 오류: 범위 확대 재검토
- 근거/기존 ID: D05 / 신규

### ACT.CD_ACTIVATE_MONITOR (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.MONITOR
- 입력: config+공식 허용+동의+보안 근거; 출력: 조회 가능 판정
- 조건: P2 별도 승인·최소 권한·철회
- 효과: 승인 범위만 실행 예약 허용; 현재 비활성
- 오류: 유지 불명/철회 차단
- 근거/기존 ID: D05 / B.REQUEST_MONITOR_START

### ACT.CD_START_MONITOR_RUN (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.MONITOR
- 입력: config version+권한+기한+trigger; 출력: CTX.MONITOR_RUN
- 조건: 실행 시 승인·scope 재검사
- 효과: 개별 실행 문맥 생성
- 오류: 유효성 불명 차단
- 근거/기존 ID: D05 / 신규

### ACT.CD_REQUEST_APPLICATION_READ (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: 정확 관리 외부 공고/서비스 subtype
- 입력: scope+읽기 권한+run_id; 출력: 읽기 요청 문맥
- 조건: 공식 신청 목록 관계·허용·최소 필드
- 효과: 외부 읽기 시도만
- 오류: 없음/조회 실패 구별
- 근거/기존 ID: D05 / 신규

### ACT.CD_EXTERNAL_RETURN_APPLICATIONS (P2_CONDITIONAL)
- 주체: SYS.EXTERNAL_PLATFORM; 대상: 정확 외부 공고의 신청 목록
- 입력: 공식 읽기 요청; 출력: 공식 응답/허용 항목
- 조건: 공식 경로·권한 미확인
- 효과: 응답만, 신청 변경 없음
- 오류: 권한 거절/실패/불명
- 근거/기존 ID: D05 / 신규

### ACT.CD_RECORD_APPLICATION_OBSERVATION (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.EXTERNAL_APPLICATION_REF
- 입력: 응답+VAL.APPLICATION_OBSERVED_FIELDS+근거; 출력: OBJ.OBSERVATION
- 조건: 정확 신청/공고 관계·허용 필드
- 효과: 최소 관측 기록; 신청 처리/응답 없음
- 오류: 불확실 식별/과수집 차단
- 근거/기존 ID: D05 / 신규

### ACT.CD_COMPARE_MONITOR_OBSERVATIONS (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.OBSERVATION
- 입력: 동일 대상/차원 과거+새 관측; 출력: VAL.OBS_CHANGE
- 조건: 동일 식별·시각·품질 검사
- 효과: 변화 판정; 이전 사실 보존
- 오류: 실패를 삭제/신청없음으로 판정 금지
- 근거/기존 ID: D05 / 신규

### ACT.CD_STOP_MONITOR_ACCESS (P2_CONDITIONAL)
- 주체: SYS.CHAJAYOU; 대상: OBJ.MONITOR
- 입력: 종료/철회/만료 근거+config; 출력: 차단·정리 참조
- 조건: 정확 설정·권한
- 효과: 신규 실행 차단; 세션 폐기 별도
- 오류: 정리 불명 차단 유지
- 근거/기존 ID: D05 / B.REQUEST_MONITOR_STOP; B.WITHDRAW_RETENTION

## 충돌/추적

R13-07 최신본만 보존→D02; R13-10 UA-223 제외→D09 UI 후보, UA-267 내보내기 보류; UA-230 제외→D04 1차 삭제 목표(실제 차단); R13-11 자동 조회 미채택→D05 P2 조건부 비활성. UA-219/220 외부 임시저장 후보와 내부 임시저장 신규 ID 혼동 금지. ST.MONITOR_LIFECYCLE 설정/실행 귀속은 P2 상세 재검토. 기존 9 복합 동작 분리·58 추가 후보·70 부재 operand 및 기타 flags의 미해결 상태 유지. 새로운 ACT.CD_*는 신규 논리 동작 후보 ID(공통 기존 ID 충돌 검사 통과), 기존 계약에 재바인딩할 때 중복/대상 집합 검증 필요.
