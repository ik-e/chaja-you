# 단계 2 — 객체·상태·관계와 정확 위치·조회 분리

> R01 검토 후보. 기존 정책 및 실제 실행 범위 변경 없음. 구조/국소 반례 검증이며 전체 동작 의미·실제 제품 시험·V01~V18 최종 PASS 아님. 이전 단계 1 원장과 과거 식별자를 추적 보존한다.

기준선 `c6ee49eed55f3c4f26253b9082465a3ffb33295f` · [단계 2 통합 원장](term-state-relation-completeness-s2.json) · [단계 1](TERM-DEFINITION-COMPLETENESS-S1-R2.md)

## 결과

| 항목 | 수치 |
|---|---:|
| 정의 후보 | 550 → 560 |
| 객체별 상태·귀속 대조 | 71 |
| 관계 방향/수량/제약 후보 | 14 |
| 귀속 구성 항목 | 12 |
| 전체 상태축 / 그래프 후보 / 비활성 | 27 / 23 / 4 |
| 활성 후보 그래프 간선 | 53 |
| 기존 전이 추적 | 52 (기존 미연결 5) |
| 의미 필드 위치 후보 | 70 (내부 경로 40, 외부 전용 30 보류) |
| 외부 관측 차원 | 9 |
| 직접 참조/미정의 | 1778/0 |
| 구조 검사 | 19 PASS / 0 FAIL |
| 국소 반례 | 42 PASS / 0 FAIL |

## 1. 독립 상태/판정

계정 관리 상태, 접근 잠금, 권리 처리, 인증/권한은 독립이다. 외부 접근 준비 처리 단계, 검증 결과, 새 접근 차단, 세션 유효성, 폐기 결과 역시 별개다. 준비 평가에서는 정보·인증·권한·승인 등 독립 조건의 복수 미충족 및 종합 PASS와 명시 보류의 병존을 표현한다. 조회는 상태 변경 전이가 아니며 임시저장은 OPEN을 유지하며 내용과 저장 번호를 변경한다.

## 2. 정확 정보 위치

소속 대상 + 정확 버전 또는 내용 세대 + 의미 필드 + 필요한 반복 부모/항목 및 공식 필드 규격 + 전체 필드/기존 원소/신규 삽입 위치를 결합한다. 값 부재와 주소 부재, 권한과 위치 식별, 목록 순번과 항목 ID를 구별한다. 확정 버전은 불변이고 가변 편집은 정확 현재 내용 세대 필요. 외부 주소에는 가상의 내부 버전을 발급하지 않는다. 실제 개별 원소/삽입 동작의 제품 지원 여부는 후속 검증이다.

| 소속 대상 | 위치 식별 조건 |
|---|---|
| OBJ.LESSON_REVISION | REQUIRED_MATCH; NONE; stored_slot; 불변 확정본; 직접 수정/삭제 금지 |
| OBJ.LESSON_EDIT | OPTIONAL_BASE_MATCH; REQUIRED_CONTENT_GENERATION; edit_slot; 정확 OPEN 편집; NEW에는 기존 레슨 ID 없음 |
| OBJ.INPUT_PLAN | REQUIRED_MATCH; NONE; 정확 계획/목표 및 LF/native binding; 불변 버전 |
| OBJ.INPUT_EDIT | REQUIRED_BASE_MATCH; REQUIRED_MATCH; 기준 계획/목표 및 LF/native binding; 정확 편집 세대 |
| VAL.EXTERNAL_TARGET_REF | NO_SYNTHETIC_VERSION; NO_SYNTHETIC_GENERATION; 정확 VAL.NATIVE_FIELD_SPEC; 공식 동일성/부모/계정/경로·권한 확인 전 실제 차단 |
| V.NEW_TARGET_SLOT | NO_SYNTHETIC_VERSION; NO_SYNTHETIC_GENERATION; 정확 신규 슬롯 및 공식 규격; 신규 슬롯 후보; 기존 외부 ID 또는 조회 결과 가정 금지 |

## 3. 조회·값·관측 유효성 독립

| 구분 | 의미 |
|---|---|
| 조회 처리 단계 | PENDING / ENDED; 종료는 성공 아님 |
| 위치별 조회 결과 | RETURNED / DENIED / FAILED / NOT_EXECUTED / UNKNOWN |
| 동일성 판정 | 미평가 또는 정확 검증 결과 |
| 관측값 존재 | PRESENT / ABSENT / EMPTY_COLLECTION / NULL / UNKNOWN |
| 값 | 해당 차원 및 정확 정보 주소에 제한된 타입 |
| 유효성 | 정확 규칙·근거의 검증 결과 |
| 최근 표시 | 최근 위치별 조회 결과와 최근 유효 관측을 각각 참조 |
| 효과 확인 | 정확 목표의 독립 효과 판정 |

접수 조회가 실패하고 심사 조회가 성공할 수 있다. 최근 접수 조회 실패 때문에 과거 유효 접수값을 삭제하지 않는다. 응답을 받아도 값이 없거나 비어 있을 수 있다. 거절·실패·불명은 부재와 구별한다. 다른 위치 또는 유효하지 않은 관측의 비교 결과는 NOT_COMPARABLE. 조회상 대상 미발견은 실제 삭제 성공이 아니다.

## 4. 상태축과 관계

| 상태축 | 활성 후보 값 | 판정 |
|---|---|---|
| 레슨 관리 상태 (`ST.LESSON_MANAGEMENT`) | MANAGED, RETIRED | GRAPH_CANDIDATE |
| 편집 생명주기 (`ST.EDIT_LIFECYCLE`) | OPEN, SAVED, DISCARDED | GRAPH_CANDIDATE |
| 자료 보유 상태 (`ST.MATERIAL_RETENTION`) | RETAINED, REMOVED | GRAPH_CANDIDATE |
| 자료 수신 단계 (`ST.MATERIAL_RECEIVE_PHASE`) | RECEIVING, ENDED | GRAPH_CANDIDATE |
| 계정 생명주기 (`ST.ACCOUNT_LIFECYCLE`) | OPEN, CLOSED | GRAPH_CANDIDATE |
| 계정 접근 제한 상태 (`ST.ACCOUNT_ACCESS_POLICY`) | ENABLED, LOCKED | GRAPH_CANDIDATE |
| 접속 생명주기 (`ST.VISIT_LIFECYCLE`) | OPEN, CLOSED | GRAPH_CANDIDATE |
| 인증 수단 연결 상태 (`ST.CREDENTIAL_BINDING`) | BOUND, REVOKED | GRAPH_CANDIDATE |
| 인증 시도 단계 (`ST.AUTH_ATTEMPT_PHASE`) | STARTED, CHALLENGE_REQUIRED, ENDED | GRAPH_CANDIDATE |
| 세션 접근 부여 상태 (`ST.SESSION_GRANT`) | ISSUED, BLOCKED | GRAPH_CANDIDATE |
| 외부 접근 처리 단계 (`ST.EXTERNAL_ACCESS_PHASE`) | HUMAN, VERIFYING, ENDED | GRAPH_CANDIDATE |
| 원격 화면 접근 증표 상태 (`ST.VIEWER_GRANT_LIFECYCLE`) | ISSUED, CONSUMED, REVOKED | GRAPH_CANDIDATE |
| 업무 선택 생명주기 (`ST.SELECTION_LIFECYCLE`) | OPEN, REMOVED | GRAPH_CANDIDATE |
| 업무 준비 단계 (`ST.PREP_PHASE`) | UNPREPARED, PREPARING, ASSESSED | GRAPH_CANDIDATE |
| 입력안 편집 생명주기 (`ST.INPUT_EDIT_LIFECYCLE`) | OPEN, SAVED, DISCARDED | GRAPH_CANDIDATE |
| 자료 추출 처리 단계 (`ST.EXTRACTION_PHASE`) | RECEIVED, RUNNING, ENDED | GRAPH_CANDIDATE |
| 내부 명령 확정 상태 (`ST.COMMAND_COMMIT`) | RECEIVED, PROCESSING, COMMITTED, REJECTED, NO_COMMIT_PROVEN | GRAPH_CANDIDATE |
| 수락 업무 실행 생명주기 (`ST.WORK_LIFECYCLE`) | ACCEPTED, RUNNING, FENCING, ENDED | GRAPH_CANDIDATE |
| 외부 쓰기 시도 단계 (`ST.WRITE_ATTEMPT_PHASE`) | RESERVED, IN_FLIGHT, ENDED | GRAPH_CANDIDATE |
| 조회 요청 단계 (`ST.READ_REQUEST_PHASE`) | PENDING, ENDED | GRAPH_CANDIDATE |
| 개인정보 권리 처리 단계 (`ST.RIGHT_REQUEST_PHASE`) | RECEIVED, VERIFYING, PROCESSING, CLOSED | GRAPH_CANDIDATE |
| 운영 사건 생명주기 (`ST.INCIDENT_LIFECYCLE`) | OPEN, CLOSED | GRAPH_CANDIDATE |
| 자동 조회 혼합 수명(미채택) (`ST.MONITOR_LIFECYCLE`) | 미채택 | INACTIVE_HOLD |
| 자동 조회 설정 생명주기 후보 (`ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE`) | 미채택 | INACTIVE_HOLD |
| 자동 조회 실행 생명주기 후보 (`ST.MONITOR_RUN_LIFECYCLE_CANDIDATE`) | 미채택 | INACTIVE_HOLD |
| 작업 공간 관리 상태 (`ST.WORKSPACE_LIFECYCLE`) | MANAGED, RETIRED | INACTIVE_HOLD |
| 외부 접근 차단 상태 (`ST.EXTERNAL_ACCESS_FENCE`) | UNBLOCKED, BLOCKED | GRAPH_CANDIDATE |

| 관계 | 방향 | 수량 및 제약 |
|---|---|---|
| REL.MATERIAL_USE | 부모 내용 버전/편집 세대 → 자료 | 각 관계 부모 1, 자료 1; 자료 재사용 가능; 동일 자료·목적의 권리/공개 근거; 확정본 불변; 관계 해제와 자료 제거 별개 |
| REL.OWNER | 계정 → 내부 관리 대상 | 대상별 계정 1, 계정은 여러 대상; 직접 owner 참조와 이중 정본 금지; 소유≠권한/자연인 동일성 |
| REL.ROLE_ASSIGNMENT | 실제 주체 → 정확 업무 대상 | 주체·대상·역할·범위 조합; 역할/인증/권한 별개; 허용 역할 정책 후속 |
| REL.PASSWORD_BINDING | 비밀번호 인증 수단 → 서비스 계정 | 연결당 계정 1; 조건부 방식; 원문 금지; 철회 연결 재사용 금지 |
| REL.PROVIDER_BINDING | 공식 제공자·주체 → 계정 | 정확 제공자·주체·계정 연결; 공식 claim 확인; 활성 유일성 정책 별도 |
| REL.AUTH_SCOPE | 정확 세션 → 계정/권한 범위 | 정확 세션·계정·세대; 외부는 업무/계정 일치; 범위 존재≠현재 접근 허용 |
| REL.ACCOUNT_LINK | 내부 계정 → 외부 계정 | 연결 양 끝점 정확; D10 활성 유일성 미확정; 해제≠외부 계정 삭제/세션 폐기 |
| REL.LESSON_LINK | 레슨 → 외부 대상 | 레슨 0..n; 연결당 레슨/대상 각 1; 공유 프로필 영향; 공식 권한 전 실제 차단 |
| REL.APPROVAL_BINDING | 승인 기록 → 정확 승인 대상/버전 | 승인·정확 버전·목표·범위; 승인 기록 불변; 적용/철회 별도 |
| REL.CONTAINS | 부모 버전 → 귀속 구성 항목 | 부모 0..n; 정확 항목은 해당 부모/버전에 귀속; 다른 부모의 같은 ID/순번 혼동 및 순환 금지 |
| REL.EVIDENCE_REFERENCE | 정확 대상/기록 → 근거 기록 | 두 끝점 및 역할; 여러 근거 가능; 근거 존재≠판정 충족 |
| REL.ACCEPTANCE_FREEZE | 수락 기록 → 고정 대상/버전 | 정확 수락·대상·역할; 수락 뒤 임의 교체 금지 |
| REL.OBSERVATION_TARGET | 조회 결과 기록 → 공식 확인 대상 | 관계 존재 시 끝점 각 1; 불명 대상이면 관계 없음; 실제 효과 별도 |
| REL.ATTEMPT_CORRELATION | 요청/수락 → 정확 처리 시도 | 요청·시도·역할·세대 조합; 상관 존재≠효과; 늦은 세대 구별 |

객체별 상태축·상태 부재 사유·구성·관계 및 부모 후보는 AI용 원장에 전수 보존. P2의 활성 슬롯이 없는 2개 선언은 비활성 placeholder로 구별했으며 상태축을 실제 활성화하지 않았다.

## 5. 독립 차원 조합과 검증

- **계정**: 관리 상태 × 잠금 × 인증/권한 × 권리 처리. CLOSED는 접근 금지; 삭제 요청 자체는 종료·잠금과 별개.
- **레슨 편집**: 편집 종류 × 편집 상태 × 정확 버전/세대 × 임시저장 여부. NEW 기존 레슨 없음; EXISTING 정확 기준 필요; OPEN에서만 수정.
- **외부 접근**: 처리 단계 × 판정 × 차단 × 세션/세대/만료 × 정책. 미차단이나 검증 성공만으로 허용 금지; 차단과 폐기 별개.
- **준비**: 처리 단계 × 개별 조건 × 종합 판정 × 처분. ASSESSED≠PASS; 복수 실패 병존; PASS+HOLD 가능.
- **내부 명령**: 확정 상태 × 요청 키/내용 × 결과 인지. COMMITTED와 호출자 결과 불명 병존; 지연 반영 가능이면 미반영 확정 금지.
- **외부 실행**: 수락 × 실행/시도 단계 × 효과 판정 × 조회 × 정리. 종료≠성공; 성공/불명 동일 효과 재쓰기 금지.
- **조회**: 처리 단계 × 위치별 결과 × 존재 × 동일성/유효성 × 실제 효과. 조회 성공≠값 존재≠유효 관측≠효과 확인.
- **자료**: 종류 × 내용 × 보존 × 사용 관계 × 권리/공개. 관계 해제≠자료 제거≠외부 삭제.
- **증표**: 발급/소비/철회 × owner/generation/expiry × 서버 차단. 일회 증표 재사용 금지; URL/로그 노출 금지.
- **관리 연결**: 내부 관계 존재 × 외부 동일성/존재 × 권한/세션 × 효과. 내부 연결 해제≠외부 삭제; 공유 영향 검증.
- **승인**: 불변 승인 기록 × 적용 범위/버전 × 현재 적용 × 수락. 기록 존재≠유효 승인; 고정 범위 임의 교체 금지.
- **권리 처리**: 권리 요청 × 처리 단계 × 범위별 결과 × 보존/계정 종료. 종료≠물리 삭제 확인; 제한/불명 보존.

| 구조 검사 | 판정 |
|---|---|
| 기존 정의 및 코드 추적 보존 | PASS |
| 정의/명칭/구성/코드 유일 | PASS |
| 정확 참조 존재 | PASS |
| 활성 객체 상태축과 필드 역참조 | PASS |
| 비활성 placeholder는 활성 상태 필드 요구 제외 | PASS |
| 활성 상태축 귀속별 상태 필드 1개 | PASS |
| 활성 상태 그래프 초기/종료/구조 도달성 | PASS |
| 기존 전이 52개 추적 보존 | PASS |
| 조회는 상태 변경 없음 | PASS |
| 14개 관계 방향/수량/제약 후보 | PASS |
| 관계 끝점과 관계 부재 분리 | PASS |
| 70 LF 정확 위치 후보 및 타입 | PASS |
| 9개 관측 차원 값 바인딩 | PASS |
| 외부 차단/P2 보존 | PASS |
| 혼합 코드 소비 필드 제거 | PASS |
| 준비 조건/처분/종합 독립 | PASS |
| 외부 접근 단계·판정·차단 독립 | PASS |
| 위치별 조회·존재·값·유효성 독립 | PASS |
| 최근 조회 결과/유효 관측 독립 | PASS |

| 국소 반례 | 판정 |
|---|---|
| 준비: 복수 실패 | PASS |
| 준비: PASS와 보류 | PASS |
| 준비: 조건 집합 불명 | PASS |
| 준비: 조건 미평가 | PASS |
| 위치: 값 없는 주소 | PASS |
| 위치: 반복 부모 없음 | PASS |
| 위치: 반복 부모 있음 | PASS |
| 위치: 오래된 편집 세대 | PASS |
| 위치: 확정 버전 없음 | PASS |
| 위치: 목록 끝 기존 원소 없음 | PASS |
| 위치: 목록 끝 삽입 위치 | PASS |
| 위치: 단일 필드에 목록 원소 | PASS |
| 위치: 외부 규격 없음 | PASS |
| 위치: 외부 가상 내부 버전 | PASS |
| 조회: 응답 확보+유효 부재 | PASS |
| 조회: false 존재 | PASS |
| 조회: 0 존재 | PASS |
| 조회: 빈 목록 | PASS |
| 조회: 거절을 부재로 처리 금지 | PASS |
| 조회: 조회 실패·값 불명 | PASS |
| 조회: 동일성 불명인데 유효 PASS | PASS |
| 조회: 응답과 값 불명 병존 | PASS |
| 조회: 불명에 가짜 값 | PASS |
| 조회: null 허용 근거 없이 PASS | PASS |
| 조회: 최근 실패에도 이전 유효값 보존 | PASS |
| 조회: 다른 차원 성공 독립 | PASS |
| 조회: 미조회 위치 | PASS |
| 조회: 동률 상충 임의 유효값 금지 | PASS |
| 조회: 다른 차원 비교 | PASS |
| 조회: 실패 비교 | PASS |
| 조회: 동일값 | PASS |
| 조회: 변경값 | PASS |
| 상태: 가상 접근 조건 충족(실제 실행 아님) | PASS |
| 상태: 독립 금지 조건 account | PASS |
| 상태: 독립 금지 조건 lock | PASS |
| 상태: 독립 금지 조건 phase | PASS |
| 상태: 독립 금지 조건 verification | PASS |
| 상태: 독립 금지 조건 fence | PASS |
| 상태: 독립 금지 조건 session | PASS |
| 상태: 독립 금지 조건 expiry | PASS |
| 상태: 독립 금지 조건 matched | PASS |
| 상태: 독립 금지 조건 permitted | PASS |

이 검사는 실제 소프트웨어 테스트가 아닌 후보 원장의 구조/제약과 작은 입력 조합을 검사하는 국소 검증이다. 그래프 도달은 구조적 도달 가능성이며 실제 guard/권한/효과의 도달성 증명이 아니다.

## 6. 이관 및 보류

| ID | 대상 | 잔여 검증 |
|---|---|---|
| S2-H01 | 입력안 편집 SAVED | 원자 저장·최신 참조·충돌/명령/불명 계약 미확정; STEP3 R02/R03/R04 |
| S2-H02 | 외부 위치/탐색 | 대상 미식별 조회에 확정된 외부 ID를 강제하지 않을 탐색 locator 및 OBJ.TARGET_OBSERVATION 계약 필요. 26개 외부 변형의 공식 식별·관계 미확인; STEP3 R02/R05 |
| S2-H03 | 정확 위치의 허용 동작 | 70 LF 주소 후보 중 내부 경로 40, 외부 전용 30 보류. 목록 원소/삽입 표현은 주소 개념이며 실제 기능 채택 아님; STEP3 동작 계약 |
| S2-H04 | 준비 종합/처분 권한 | 조건별 독립 구조 완성 후보; 정확 적용 조건·종합 규칙·처분 권한 미확정; STEP3 기존 근거 |
| S2-H05 | H6 외부 접근/정리 및 증표 | 처리·검증·차단 분리 후보. 실제 서버 finish/폐기/상태 쓰기 연결 필요. VIEWER_GRANT.purpose가 자료 이용 E.PURPOSE를 참조하는 혼합 오류는 실제 H6 목적 계약 확인 후 교정; STEP3 R03/R04/R05 |
| S2-H06 | 계정 삭제/자료 보존 | 관리 종료와 권리 처리 분리 후보. 실제 종료 효과·잠금·물리 삭제/보존, 자료 REMOVED vs 레코드 부재 의미 후속 검증; STEP3/정책 |
| S2-H07 | P2/작업 공간 | P2 상태축 3개 및 작업 공간 1개 비활성; 상태 필드 없는 P2 선언 2건은 의도된 비활성 placeholder로 검증. 실제 동작 미활성; 미채택 유지 |
| S2-H08 | 오류/시간 구간 | D06 오류 원인/인지/복구 및 자정 통과·시간 경계 의미 상세화 남음; STEP3/4; 새 정책만 R01 |
| S2-H09 | 관계·상태 없는 객체 | 정확 소비 계약/관계 필요성/실제 도달성·삭제/보존·결과 확인 및 운영 대응 독립 수명 필요성 검증; STEP3/4 |
| S2-H10 | 1123개 동작 | 혼합 코드·구성 필드·상태축 변경을 1123개 기존 구체 계약과 52개 전이에 재연결. 실제 쓰기 집합/정상·오류 계약/기획 전수 검증 미완료; STEP3~5 |

신규 정책 승인 대기는 필요하지 않다. 이전 동작 계약을 즉시 활성 사용하지 않고, 3단계에서 기존 1123개 구체 동작과 기존 52개 전이의 정확 대상·입출력·조건·효과·오류 및 상태 쓰기 집합을 재연결한다. 공식 외부 규격과 P2 미채택 정책은 계속 보류한다.