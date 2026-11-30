# 찾아you 서비스 용어 정의서 — 검토 후보

사람이 사용하는 용어 → 설계 식별자 → 의미 → 하위 정의 순서. 기존 매핑 표는 제외했다. 한글 표제와 상태명은 이번 검토용 명칭 제안이며 사용자 확정 전이다. R2/R3/R4 기준을 우선하며 이전 원장의 구성 필드는 재검토 후보로만 표시한다. 미정의는 추정하지 않는다.

## 1. 주체

### 사용자

- 식별자: `S.HUMAN`
- 의미: 실제 동작을 직접 수행한 사람 한 명. 비인증 접속자, 강사, 운영 담당자, 권리 행사자 등은 역할·상태·관계이지 독립 주체 유형이 아니다.
- 식별: 행위자 자체의 자연인 식별은 서비스가 별도로 증명할 수 있는 범위로 제한. 실행 시 해당 상호작용/행위 문맥의 참조 및 관측 가능한 근거로 바인딩. 계정, 세션, 접속 ID는 그 문맥의 식별자이지 자연인 ID가 아님.
- 제외: 계정, 세션, 역할, 권한, 인증 상태, 조직 자체

### 실행 시스템

- 식별자: `S.SYSTEM`
- 의미: 자신의 논리적 책임 경계에서 동작을 직접 수행하는 소프트웨어 서비스 하나.
- 식별: 명시된 논리 시스템 식별자 및 실행/요청/관측 문맥. 다른 운영 시스템과 동일시 금지.
- 제외: 기능 이름, 내부 도구, 실행 권한, 조사 대상 플랫폼이라는 범주, 응답 데이터 객체

| 시스템 용어·의미 | 식별자 | 범위 |
| --- | --- | --- |
| 찾아you 제품의 논리 실행 시스템 | SYS.CHAJAYOU | PRODUCT_DESIGN_SUBJECT |
| 크몽의 논리 실행 시스템 | SYS.KMONG | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 탈잉의 논리 실행 시스템 | SYS.TALING | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 숨고의 논리 실행 시스템 | SYS.SOOMGO | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 프람피의 논리 실행 시스템 | SYS.PROMPIE | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 뮬의 논리 실행 시스템 | SYS.MULE | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 힙합플레이야의 논리 실행 시스템 | SYS.HIPHOPPLAYA | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| 힙합LE의 논리 실행 시스템 | SYS.HIPHOPLE | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |

| 주체의 별도 관련 개념·의미 | 식별자 | 제약 |
| --- | --- | --- |
| 사람/시스템과 도메인 대상 사이의 업무상 관계 또는 배정; 레슨 제공·계정 사용·운영 담당·권리 대리·자료 권리 귀속 등. | D.ROLE_RELATION | 정확 관계 유형과 근거는 P02 검토. 독립된 역할 테이블/RBAC 도입을 뜻하지 않음. |
| 접속·서비스 인증 시도·세션·외부 인증 시도·본인확인 등 관측 가능한 인증 문맥과 상태. | D.AUTH_CONTEXT | 주체 종류가 아니며 자연인 동일성의 자동 증명 아님. |
| 정확 동작과 대상에 대한 허용 여부 및 허용 조건. | D.PERMISSION | P04에서 계약별 검증. 역할 단독으로 권한 부여하지 않음. |
| 서비스 내부, 서비스의 승인된 외부 요청, 사람의 공식 외부 화면 직접 수행, 외부 시스템의 처리/관측 등. | D.EXECUTION_BOUNDARY | 동작의 성격과 책임 경계이며 별도 주체 타입 아님. |
| 기본 설계, 조건부, 외부 직접, 외부 실행 차단, 제외 등 채택/근거 상태. | D.PARTICIPATION_SCOPE | 실제 서비스 제공 범위 또는 실행 허가와 구별. |

## 독립 관리 대상

### 서비스 계정

- 설계 식별자: `OBJ.ACCOUNT`
- 의미: 서비스 내부에서 소유와 권한이 귀속되는 관리 단위. 실제 사람 및 접속·인증 세션과 구별한다.
- 식별: `account_id`
- 구성 후보: 계정 식별값(`F.ACCOUNT.id`), 가입 완료 시각(`F.ACCOUNT.created_at`). 기존 단일 상태 필드는 아래 두 상태 축으로 분리 검토한다.

| 상태 축 | 식별자 | 상태 용어 및 식별값 |
|---|---|---|
| 계정 생명주기 | ST.ACCOUNT_LIFECYCLE | 열림 OPEN, 삭제 대기 DELETION_PENDING, 종료 CLOSED |
| 계정 접근 정책 | ST.ACCOUNT_ACCESS_POLICY | 접근 허용 ENABLED, 접근 제한 LOCKED |

- 관계: 레슨을 소유하는 계정(REL.OWNER); 외부 계정 관리 연결(REL.ACCOUNT_LINK); 인증 수단 연결(REL.PASSWORD_BINDING, REL.PROVIDER_BINDING).
- 허용 동작·전이 조건·오류의 전수 계약: 미확정.

### 제공 자료

- 설계 식별자: `OBJ.MATERIAL`
- 의미: 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.
- 식별 범위: owner + material_kind + material_id
- 의미 보완: 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**자료 보유 상태** (`ST.MATERIAL_RETENTION`)

| 상태 용어 | 식별값 |
| --- | --- |
| 보유 중 | ST.MATERIAL_RETENTION.RETAINED |
| 제거됨 | ST.MATERIAL_RETENTION.REMOVED |

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 텍스트 제공 자료 | OBJ.MATERIAL/TEXT | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 이미지 제공 자료 | OBJ.MATERIAL/IMAGE | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 영상 제공 자료 | OBJ.MATERIAL/VIDEO | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 음원 제공 자료 | OBJ.MATERIAL/AUDIO | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 문서 제공 자료 | OBJ.MATERIAL/DOCUMENT | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 링크 제공 자료 | OBJ.MATERIAL/URL | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.MATERIAL_TEXT.id | V.ID.MATERIAL_TEXT | 1 |
| 소유 계정 | F.MATERIAL_TEXT.owner | O.ACCOUNT | 1 |
| 제공 내용 | F.MATERIAL_TEXT.content | V.TEXT | 1 |
| 제공 시각 | F.MATERIAL_TEXT.at | V.TIME | 1 |
| 제공 근거 | F.MATERIAL_TEXT.source | O.EVIDENCE | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L07 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT\\|OBJ.CURRICULUM\\|OBJ.PORTFOLIO | USES_VIA_REL.MATERIAL_USE | OBJ.MATERIAL | 정확 부모/버전/목적; 다른 레슨도 동일 자료 사용 가능 |
| L08 | OBJ.MATERIAL | HAS_REFERENCED_DECISION | OBJ.MATERIAL_RIGHT_DECLARATION\\|OBJ.MATERIAL_DISCLOSURE_DECISION | 결정/진술 기록과 현재 판정 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 레슨

- 설계 식별자: `OBJ.LESSON`
- 의미: 최초 확정 이후 독립적으로 관리하는 레슨의 동일성. 최신 내용·편집 발생·과거 버전과 구별.
- 식별 범위: owner + lesson_id
- 의미 보완: 독립 관리 ID; 최초 확정 이전 부재, 편집이나 최신/과거 버전은 별개. 내부 관리 종료와 외부 삭제 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**레슨 관리 상태** (`ST.LESSON_MANAGEMENT`)

| 상태 용어 | 식별값 |
| --- | --- |
| 관리 중 | ST.LESSON_MANAGEMENT.MANAGED |
| 관리 종료 | ST.LESSON_MANAGEMENT.RETIRED |

**편집 생명주기** (`ST.EDIT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.EDIT_LIFECYCLE.OPEN |
| 저장됨 | ST.EDIT_LIFECYCLE.SAVED |
| 폐기됨 | ST.EDIT_LIFECYCLE.DISCARDED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.LESSON.id | V.ID.LESSON | 1 |
| 소유 계정 | F.LESSON.owner | O.ACCOUNT | 1 |
| 저장 버전 | F.LESSON.version | V.VERSION | 1 |
| 현재 저장 내용 | F.LESSON.content | O.LESSON_CONTENT | 1 |
| 저장 시각 | F.LESSON.saved_at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L01 | OBJ.ACCOUNT | OWNS | OBJ.LESSON | exact owner + lesson id; 최초 확정 후 존재 |
| L02 | OBJ.LESSON | LATEST_REFERENCE | OBJ.LESSON_REVISION | 최신 참조 및 새 불변 revision/명령 결과 원자 확정; D02 |
| L03 | OBJ.LESSON_REVISION | CONTAINS_VALUE | VAL.LESSON_CONTENT | 확정 내용과 관리 ID 분리 |
| L04 | OBJ.LESSON_EDIT | CONTAINS_VALUE | VAL.LESSON_EDIT_CONTENT | 편집값/저장 초안/확정 구별 |
| L05 | OBJ.LESSON_EDIT | BASE_IF_EXISTING | OBJ.LESSON_REVISION | NEW에는 기준 확정본 없음 |
| L10 | OBJ.LESSON_REVISION | SOURCE_FOR | OBJ.SNAPSHOT | 정확 원본 버전/범위/digest |
| L16 | OBJ.LESSON_EDIT | HAS_COMPARISON | OBJ.CONFLICT | base/current/edited exact slot |
| L21 | OBJ.LESSON | REL.LESSON_LINK | VAL.EXTERNAL_TARGET_REF | 관리 연결 해제≠외부 삭제 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 플랫폼별 업무

- 설계 식별자: `OBJ.JOB`
- 의미: 업무 ID는 귀속 루트. 선택/준비/수락/실행/결과 생명주기를 한 축으로 합치지 않음.
- 식별 범위: owner + job_id; selection/preparation generation is binding, not ID
- 의미 보완: 업무 ID는 귀속 루트. 선택/준비/수락/실행/결과 생명주기를 한 축으로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.JOB.id | V.ID.JOB | 1 |
| 업무 ID | F.JOB.key | V.JOB_KEY | 1 |
| 선택 범위 | F.JOB.selection | O.SELECTION | 1 |
| 적용 원본 | F.JOB.snapshot | O.SNAPSHOT | 1 |
| 내부 상태 | F.JOB.state | E.JOB_STATE | 1 |
| 준비 생성 시각 | F.JOB.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L11 | OBJ.JOB | CONTAINS | OBJ.GOAL | 목표의 정확 업무 귀속 |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 사건

- 설계 식별자: `OBJ.OPS_INCIDENT`
- 의미: 동일 사건은 여러 조치 발생을 가질 수 있다. 사건 개폐는 사건에 귀속하는 후보; 조치별 응답은 별개.
- 식별 범위: incident_id + exact rule/sample/affected scope
- 의미 보완: 동일 사건은 여러 조치 발생을 가질 수 있다. 사건 개폐는 사건에 귀속하는 후보; 조치별 응답은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**운영 사건 생명주기** (`ST.INCIDENT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.INCIDENT_LIFECYCLE.OPEN |
| 종료 | ST.INCIDENT_LIFECYCLE.CLOSED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.OPS_INCIDENT.id | V.ID.OPS_INCIDENT | 1 |
| 측정값 | F.OPS_INCIDENT.sample | O.QUALITY_SAMPLE | 0..1 |
| 장애 | F.OPS_INCIDENT.issue | O.ISSUE | 0..1 |
| 발견 | F.OPS_INCIDENT.opened_at | V.TIME | 1 |
| 종료 | F.OPS_INCIDENT.closed_at | V.TIME | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L26 | OBJ.OPS_INCIDENT | HAS_SCOPED_RESULT | VAL.OPS_RESPONSE_DATA\\|VAL.OPS_NOTICE_DELIVERY_DATA | 사건 개폐와 개별 조치/전달 결과 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자동 조회 설정

- 설계 식별자: `OBJ.MONITOR`
- 의미: 설정과 개별 읽기 실행 분리. P2 비활성; 기존 상태 코드의 정확 귀속 미확정.
- 식별 범위: owner + monitor_id + config_version
- 의미 보완: 설정과 개별 읽기 실행 분리. P2 비활성; 기존 상태 코드의 정확 귀속 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**자동 조회 설정 생명주기** (`ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 미정 | ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE.미정 |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.MONITOR.id | V.ID.MONITOR | 1 |
| 계정 | F.MONITOR.owner | O.ACCOUNT | 1 |
| 대상 | F.MONITOR.target | O.TARGET_OBSERVATION | 1 |
| 조회 필드 | F.MONITOR.fields | O.NATIVE_FIELD_SPEC | 1..n |
| 방식 | F.MONITOR.method | E.MONITOR_METHOD | 1 |
| 시작 | F.MONITOR.starts_at | V.TIME | 1 |
| 종료 | F.MONITOR.ends_at | V.TIME | 1 |
| 주기 | F.MONITOR.interval | V.SECONDS | 1 |
| 채널 | F.MONITOR.channel | V.ALERT_CHANNEL | 0..1 |
| 수신자 | F.MONITOR.destination | V.ALERT_DESTINATION | 0..1 |
| 상태 | F.MONITOR.state | E.MONITOR_STATE | 1 |
| 버전 | F.MONITOR.version | V.VERSION | 1 |
| 알림 조건 | F.MONITOR.alert_rule | O.MONITOR_ALERT_RULE | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 작업 공간

- 설계 식별자: `OBJ.WORKSPACE`
- 의미: 독립 작업 공간 미채택. 기존 후보 ID/정의만 보존.
- 식별 범위: owner + workspace_id
- 의미 보완: 독립 작업 공간 미채택. 기존 후보 ID/정의만 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**작업 공간 관리 상태** (`ST.WORKSPACE_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 관리 중 | ST.WORKSPACE_LIFECYCLE.MANAGED |
| 관리 종료 | ST.WORKSPACE_LIFECYCLE.RETIRED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.WORKSPACE.id | V.ID.WORKSPACE | 1 |
| 소유 계정 | F.WORKSPACE.owner | O.ACCOUNT | 1 |
| 표시명 | F.WORKSPACE.name | V.WORKSPACE_NAME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 귀속 구성 요소

### 커리큘럼 회차

- 설계 식별자: `OBJ.CURRICULUM`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.
- 식별 범위: exact parent content revision + curriculum_id; sequence is position
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.CURRICULUM.id | V.ID.CURRICULUM | 1 |
| 회차 번호 | F.CURRICULUM.sequence | V.POS_COUNT | 1 |
| 회차 내용 | F.CURRICULUM.content | V.L_CURRICULUM_SESSION_TEXT | 0..1 |
| 단계 후보 | F.CURRICULUM.stage | V.CURRICULUM_STAGE | 0..1 |
| 회차 길이 | F.CURRICULUM.minutes | V.MINUTES | 0..1 |
| 회차별 가격 후보 | F.CURRICULUM.price | O.PRICE | 0..1 |
| 회차 이미지 자료 | F.CURRICULUM.images | O.USE_IMAGE | 0..n |
| 회차 문서 자료 | F.CURRICULUM.documents | O.USE_DOCUMENT | 0..n |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L06 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT | HAS_COMPONENT | OBJ.CURRICULUM\\|OBJ.FAQ\\|OBJ.PORTFOLIO | 정확 부모/버전/item ID; 가변 참조 공유 금지 |
| L07 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT\\|OBJ.CURRICULUM\\|OBJ.PORTFOLIO | USES_VIA_REL.MATERIAL_USE | OBJ.MATERIAL | 정확 부모/버전/목적; 다른 레슨도 동일 자료 사용 가능 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자주 묻는 질문 항목

- 설계 식별자: `OBJ.FAQ`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.
- 식별 범위: parent content scope + faq_id + revision
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.FAQ.id | V.ID.FAQ | 1 |
| 질문 | F.FAQ.question | V.L_FAQ_QUESTION | 1 |
| 답변 | F.FAQ.answer | V.L_FAQ_ANSWER | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L06 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT | HAS_COMPONENT | OBJ.CURRICULUM\\|OBJ.FAQ\\|OBJ.PORTFOLIO | 정확 부모/버전/item ID; 가변 참조 공유 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 포트폴리오 항목

- 설계 식별자: `OBJ.PORTFOLIO`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.
- 식별 범위: parent content scope + portfolio_id + revision
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.PORTFOLIO.id | V.ID.PORTFOLIO | 1 |
| 영상 설명 | F.PORTFOLIO.description | V.L_PORTFOLIO_VIDEO_DESCRIPTION | 0..1 |
| 이미지 | F.PORTFOLIO.images | O.USE_IMAGE | 0..n |
| 영상 | F.PORTFOLIO.videos | O.USE_VIDEO | 0..n |
| 링크 | F.PORTFOLIO.links | O.USE_URL | 0..n |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L06 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT | HAS_COMPONENT | OBJ.CURRICULUM\\|OBJ.FAQ\\|OBJ.PORTFOLIO | 정확 부모/버전/item ID; 가변 참조 공유 금지 |
| L07 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT\\|OBJ.CURRICULUM\\|OBJ.PORTFOLIO | USES_VIA_REL.MATERIAL_USE | OBJ.MATERIAL | 정확 부모/버전/목적; 다른 레슨도 동일 자료 사용 가능 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 가격 패키지

- 설계 식별자: `OBJ.PACKAGE`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.
- 식별 범위: 정확 플랫폼 입력안/목표 + package_id 또는 검증된 native 구분값
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.PACKAGE.id | V.ID.PACKAGE | 1 |
| 패키지 이름 | F.PACKAGE.title | V.PACKAGE_TITLE | 1 |
| 가격 조건 | F.PACKAGE.price | O.PRICE | 0..1 |
| 패키지 설명 | F.PACKAGE.description | V.PACKAGE_DESCRIPTION | 0..1 |
| 작업 기간 | F.PACKAGE.work_days | V.DAYS | 0..1 |
| 수정 가능 횟수 | F.PACKAGE.revision_count | V.ZERO_COUNT | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\\|OBJ.PACKAGE\\|OBJ.EXTRA_OPTION\\|OBJ.QUESTION | 정확 plan/version/field/parent/item |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 추가 유료 옵션

- 설계 식별자: `OBJ.EXTRA_OPTION`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.
- 식별 범위: 정확 부모 패키지 또는 상품/입력안 + option_id
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXTRA_OPTION.id | V.ID.EXTRA_OPTION | 1 |
| 옵션 이름 | F.EXTRA_OPTION.title | V.OPTION_TITLE | 1 |
| 설명 | F.EXTRA_OPTION.description | V.OPTION_DESCRIPTION | 0..1 |
| 가격 | F.EXTRA_OPTION.price | O.PRICE | 0..1 |
| 추가 작업일 | F.EXTRA_OPTION.extra_days | V.DAYS | 0..1 |
| 추가 수정 횟수 | F.EXTRA_OPTION.revision_count | V.ZERO_COUNT | 0..1 |
| 추가 레슨 시간 | F.EXTRA_OPTION.extra_minutes | V.MINUTES | 0..1 |
| 추가 레슨 횟수 | F.EXTRA_OPTION.extra_sessions | V.POS_COUNT | 0..1 |
| 추가 준비물 수량 | F.EXTRA_OPTION.extra_items | V.POS_COUNT | 0..1 |
| 추가 강의실 이용 시간 | F.EXTRA_OPTION.room_minutes | V.MINUTES | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\\|OBJ.PACKAGE\\|OBJ.EXTRA_OPTION\\|OBJ.QUESTION | 정확 plan/version/field/parent/item |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 목표

- 설계 식별자: `OBJ.GOAL`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 목표별 영향·결과·시도를 독립 참조. 상태는 준비/효과 판정으로 투영.
- 식별 범위: job_id + goal_id; exact work kind, target/new slot, effect scope
- 의미 보완: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 목표별 영향·결과·시도를 독립 참조. 상태는 준비/효과 판정으로 투영.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.GOAL.id | V.ID.GOAL | 1 |
| 업무 | F.GOAL.job | O.JOB | 1 |
| 효과 종류 | F.GOAL.kind | E.WORK_KIND | 1 |
| 대상 유형 | F.GOAL.native_type | V.NATIVE_TYPE_KEY | 1 |
| 기존 대상 | F.GOAL.existing | O.TARGET_OBSERVATION | 0..1 |
| 적용 필드 | F.GOAL.fields | O.NATIVE_FIELD_SPEC | 0..n |
| 지원 규칙 | F.GOAL.support | O.SUPPORT_RULE | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L11 | OBJ.JOB | CONTAINS | OBJ.GOAL | 목표의 정확 업무 귀속 |
| L18 | OBJ.EXEC_APPROVAL | REFERENCES | OBJ.INFO_APPROVAL\\|OBJ.GOAL | 정보 승인과 실행 승인 효과 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 정보 보완 질문

- 설계 식별자: `OBJ.QUESTION`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 질문 내용과 발생 버전은 기록; 해결 여부는 답변/재검사/대체 근거의 투영.
- 식별 범위: question_id + input_plan/version + field/parent + check
- 의미 보완: 부재/미확정/규칙 충돌과 정확 보완값을 연결하는 질문. 검증 결과 자체와 구별.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.QUESTION.id | V.ID.QUESTION | 1 |
| 입력안 | F.QUESTION.input | O.INPUT_PLAN | 1 |
| 기준 버전 | F.QUESTION.version | V.VERSION | 1 |
| 정확 항목 | F.QUESTION.field | V.FIELD_KEY | 1 |
| 검사 근거 | F.QUESTION.check | O.INPUT_CHECK | 1 |
| 질문 | F.QUESTION.prompt | V.NOTICE_TEXT | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\\|OBJ.PACKAGE\\|OBJ.EXTRA_OPTION\\|OBJ.QUESTION | 정확 plan/version/field/parent/item |
| L15 | OBJ.QUESTION | HAS_COMPONENT | OBJ.ALTERNATIVE | 정확 질문/버전/필드/규칙 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 직접 수행 작성안

- 설계 식별자: `OBJ.DIRECT_DRAFT`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 내부 작성안 값/버전, 사용자 직접 외부 수행이나 성공 근거 아님. 지원 규칙 확인 전 효과 금지.
- 식별 범위: job + exact input/version + support rule
- 의미 보완: 입력안에서 파생하는 직접 수행용 값/작성안. 서비스 내 값 준비와 사용자 외부 실행의 효과 구별.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 객체 식별값 | F.DIRECT_DRAFT.id | V.ID.DIRECT_DRAFT | 1 |
| 준비 업무 | F.DIRECT_DRAFT.job | O.JOB | 1 |
| 입력안 | F.DIRECT_DRAFT.input | O.INPUT_PLAN | 1 |
| 입력 버전 | F.DIRECT_DRAFT.version | V.VERSION | 1 |
| 허용 범위 | F.DIRECT_DRAFT.rule | O.SUPPORT_RULE | 1 |
| 생성 시각 | F.DIRECT_DRAFT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 플랫폼 필드 입력 후보

- 설계 식별자: `OBJ.INPUT`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 입력안 슬롯의 후보값으로 식별. 후보 자체와 검사 결과, 후보 부재를 구별. 목록 전체 후보 제안은 아래 PV02 참고.
- 식별 범위: input_plan/version + exact LF/parent + candidate_id
- 의미 보완: 정확 플랫폼 입력안/버전/필드/반복 부모에 귀속된 입력 후보값. 후보 존재, 자료 출처, 검증 결과 구별.

**입력안 편집 생명주기** (`ST.INPUT_EDIT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.INPUT_EDIT_LIFECYCLE.OPEN |
| 저장됨 | ST.INPUT_EDIT_LIFECYCLE.SAVED |
| 폐기됨 | ST.INPUT_EDIT_LIFECYCLE.DISCARDED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L12 | OBJ.SNAPSHOT | SOURCE_FOR_TRANSFORM | OBJ.INPUT_PLAN | exact job/goal/platform/rule/version; 파생 관계, 레슨 직접 소유 아님 |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\\|OBJ.PACKAGE\\|OBJ.EXTRA_OPTION\\|OBJ.QUESTION | 정확 plan/version/field/parent/item |
| L14 | OBJ.INPUT_EDIT | BASE_REFERENCE | OBJ.INPUT_PLAN | 원본 수정은 별도 레슨 편집; SAVED 전이 HOLD |
| L17 | OBJ.INFO_APPROVAL | REFERENCES | OBJ.INPUT_PLAN | exact input/version/digest 및 승인 범위 |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 추출 후보

- 설계 식별자: `OBJ.EXTRACT`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 추출 발생의 후보값; 확정 레슨·사용자 선택 결과 아님.
- 식별 범위: extraction_run + source/revision + edit_revision + LF + candidate_id
- 의미 보완: 비정형 자료→정확 LF 후보. 부모=정확 추출 발생·편집 세대·자료/버전; 선택값과 후보 실제 반영 분리. 정형 입력에는 후보 없음.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L09 | CTX.EXTRACTION_RUN | PRODUCES | OBJ.EXTRACT | 정확 자료/편집 revision/LF; 확정본 자동 수정 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 정보 충돌 항목

- 설계 식별자: `OBJ.CONFLICT`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 기준/현재/편집값 차이 기록. 선택은 별도 결정값; 동시 저장 충돌 방지.
- 식별 범위: edit/revision + base/current revision + exact LF/parent + conflict_id
- 의미 보완: 정확 비교/검증 근거와 연결된 충돌 정보. 비교 자체·판정·사용자 해소 선택·저장 구별.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L16 | OBJ.LESSON_EDIT | HAS_COMPARISON | OBJ.CONFLICT | base/current/edited exact slot |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 보완 대안

- 설계 식별자: `OBJ.ALTERNATIVE`
- 의미: 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 질문과 규칙 버전이 정하는 대체 후보값; 후보와 선택/실제 반영 분리.
- 식별 범위: question + rule revision + exact field/parent + candidate_id
- 의미 보완: 정확 질문/버전/필드의 대안값 후보. 사용 결정/반영 분리.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L15 | OBJ.QUESTION | HAS_COMPONENT | OBJ.ALTERNATIVE | 정확 질문/버전/필드/규칙 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 동작 발생

### 레슨 편집 발생

- 설계 식별자: `OBJ.LESSON_EDIT`
- 의미: 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.
- 식별 범위: owner + legacy namespace(kind) + edit_id; EXISTING requires lesson and base revision
- 의미 보완: 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**편집 생명주기** (`ST.EDIT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.EDIT_LIFECYCLE.OPEN |
| 저장됨 | ST.EDIT_LIFECYCLE.SAVED |
| 폐기됨 | ST.EDIT_LIFECYCLE.DISCARDED |

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 레슨 편집 발생 | OBJ.LESSON_EDIT/NEW | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 기존 레슨 편집 발생 | OBJ.LESSON_EDIT/EXISTING | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.NEW_EDIT.id | V.ID.NEW_EDIT | 1 |
| 소유 계정 | F.NEW_EDIT.owner | O.ACCOUNT | 1 |
| 작성 내용 | F.NEW_EDIT.content | O.LESSON_EDIT_CONTENT | 1 |
| 편집 시각 | F.NEW_EDIT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L04 | OBJ.LESSON_EDIT | CONTAINS_VALUE | VAL.LESSON_EDIT_CONTENT | 편집값/저장 초안/확정 구별 |
| L05 | OBJ.LESSON_EDIT | BASE_IF_EXISTING | OBJ.LESSON_REVISION | NEW에는 기준 확정본 없음 |
| L16 | OBJ.LESSON_EDIT | HAS_COMPARISON | OBJ.CONFLICT | base/current/edited exact slot |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 입력안 편집 발생

- 설계 식별자: `OBJ.INPUT_EDIT`
- 의미: 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.
- 식별 범위: owner + edit_id; exact input_plan and base_version
- 의미 보완: 정확 입력안 기반 편집 발생. 레슨 편집과 별도 범위; SAVED의 원자 효과와 편집 저장 계약 HOLD.

**입력안 편집 생명주기** (`ST.INPUT_EDIT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.INPUT_EDIT_LIFECYCLE.OPEN |
| 저장됨 | ST.INPUT_EDIT_LIFECYCLE.SAVED |
| 폐기됨 | ST.INPUT_EDIT_LIFECYCLE.DISCARDED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.INPUT_EDIT.id | V.ID.INPUT_EDIT | 1 |
| 입력안 | F.INPUT_EDIT.input | O.INPUT_PLAN | 1 |
| 기준 버전 | F.INPUT_EDIT.base_version | V.VERSION | 1 |
| 편집 시각 | F.INPUT_EDIT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L14 | OBJ.INPUT_EDIT | BASE_REFERENCE | OBJ.INPUT_PLAN | 원본 수정은 별도 레슨 편집; SAVED 전이 HOLD |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 서비스 접속 발생

- 설계 식별자: `CTX.VISIT`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 접속 발생 ID; 접속 행위·브라우저 상태·인증은 별개.
- 식별 범위: visit_id
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 접속 발생 ID; 접속 행위·브라우저 상태·인증은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
**접속 생명주기** (`ST.VISIT_LIFECYCLE`)

| 상태 용어 | 식별값 | 의미 |
|---|---|---|
| 열림 | ST.VISIT_LIFECYCLE.OPEN | 접속 문맥이 열려 있음 |
| 종료 | ST.VISIT_LIFECYCLE.CLOSED | 접속 문맥이 종료됨 |


**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.VISIT.id | V.ID.VISIT | 1 |
| 접속 시각 | F.VISIT.started_at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 서비스 인증 시도

- 설계 식별자: `CTX.AUTH_ATTEMPT`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 서비스 인증 시도. 정확 realm/attempt; 로그인 입력과 결과 분리.
- 식별 범위: realm + attempt_id; 외부는 owner/job/platform/generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 서비스 인증 시도. 정확 realm/attempt; 로그인 입력과 결과 분리.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**인증 시도 단계** (`ST.AUTH_ATTEMPT_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 시작됨 | ST.AUTH_ATTEMPT_PHASE.STARTED |
| 추가 인증 필요 | ST.AUTH_ATTEMPT_PHASE.CHALLENGE_REQUIRED |
| 종료됨 | ST.AUTH_ATTEMPT_PHASE.ENDED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.AUTH_ATTEMPT.id | V.ID.AUTH_ATTEMPT | 1 |
| 접속 문맥 | F.AUTH_ATTEMPT.visit | O.VISIT | 1 |
| 인증 목적 | F.AUTH_ATTEMPT.purpose | E.AUTH_PURPOSE | 1 |
| 인증 방식 | F.AUTH_ATTEMPT.method | E.AUTH_METHOD | 1 |
| 상태 | F.AUTH_ATTEMPT.state | E.AUTH_STATE | 1 |
| 검증된 계정 | F.AUTH_ATTEMPT.account | O.ACCOUNT | 0..1 |
| 시작 시각 | F.AUTH_ATTEMPT.started_at | V.TIME | 1 |
| 만료 시각 | F.AUTH_ATTEMPT.expires_at | V.TIME | 1 |
| 실패 | F.AUTH_ATTEMPT.error | O.ERROR | 0..1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 인증 시도

- 설계 식별자: `CTX.EXTERNAL_AUTH`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 외부 인증 시도. owner/job/platform/generation의 엄격한 격리; 자체 인증과 통합하지 않음.
- 식별 범위: realm + attempt_id; 외부는 owner/job/platform/generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 외부 인증 시도. owner/job/platform/generation의 엄격한 격리; 자체 인증과 통합하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**인증 시도 단계** (`ST.AUTH_ATTEMPT_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 시작됨 | ST.AUTH_ATTEMPT_PHASE.STARTED |
| 추가 인증 필요 | ST.AUTH_ATTEMPT_PHASE.CHALLENGE_REQUIRED |
| 종료됨 | ST.AUTH_ATTEMPT_PHASE.ENDED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXTERNAL_AUTH.id | V.ID.EXTERNAL_AUTH | 1 |
| 서비스 계정 | F.EXTERNAL_AUTH.owner | O.ACCOUNT | 1 |
| 플랫폼 | F.EXTERNAL_AUTH.platform | E.PLATFORM | 1 |
| 목적 업무 | F.EXTERNAL_AUTH.job_key | V.JOB_KEY | 1 |
| 상태 | F.EXTERNAL_AUTH.state | E.AUTH_STATE | 1 |
| 시작 | F.EXTERNAL_AUTH.started_at | V.TIME | 1 |
| 만료 | F.EXTERNAL_AUTH.expires_at | V.TIME | 1 |
| 예상 계정 | F.EXTERNAL_AUTH.expected_account | O.EXTERNAL_ACCOUNT | 0..1 |
| 실패 | F.EXTERNAL_AUTH.error | O.ERROR | 0..1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 쓰기 시도

- 설계 식별자: `CTX.WRITE_ATTEMPT`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 예약된 외부 쓰기 한 시도. 종료와 외부 효과 발생 여부 독립.
- 식별 범위: attempt_id + accepted + goal + session/generation + effect scope
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 예약된 외부 쓰기 한 시도. 종료와 외부 효과 발생 여부 독립.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**외부 쓰기 시도 단계** (`ST.WRITE_ATTEMPT_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 예약됨 | ST.WRITE_ATTEMPT_PHASE.RESERVED |
| 전송 진행 중 | ST.WRITE_ATTEMPT_PHASE.IN_FLIGHT |
| 종료됨 | ST.WRITE_ATTEMPT_PHASE.ENDED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.WRITE_ATTEMPT.id | V.ID.WRITE_ATTEMPT | 1 |
| 수락 요청 | F.WRITE_ATTEMPT.accepted | O.ACCEPTED_EXECUTION | 1 |
| 목표 | F.WRITE_ATTEMPT.goal | O.GOAL | 1 |
| 업무 세션 | F.WRITE_ATTEMPT.session | O.EXTERNAL_SESSION | 1 |
| 시작 | F.WRITE_ATTEMPT.started_at | V.TIME | 1 |
| 종료 | F.WRITE_ATTEMPT.ended_at | V.TIME | 0..1 |
| 응답 근거 | F.WRITE_ATTEMPT.response | O.EVIDENCE | 0..1 |
| 오류 | F.WRITE_ATTEMPT.error | O.ERROR | 0..1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 내부 명령 처리 발생

- 설계 식별자: `CTX.INTERNAL_COMMAND`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 키/대상/내용에 대한 내부 커밋 처리. 요청 payload·응답 인지 독립.
- 식별 범위: owner+kind+request key+exact target/new slot; 요청 digest 별도
- 의미 보완: 내부 처리 발생 ID/멱등 키/세대와 요청·응답 값 분리. 처리 수명과 사용자가 결과를 알았는지 분리.

**명령 확정 상태** (`ST.COMMAND_COMMIT`)

| 상태 용어 | 식별값 |
| --- | --- |
| 수신됨 | ST.COMMAND_COMMIT.RECEIVED |
| 처리 중 | ST.COMMAND_COMMIT.PROCESSING |
| 확정됨 | ST.COMMAND_COMMIT.COMMITTED |
| 거절됨 | ST.COMMAND_COMMIT.REJECTED |
| 미확정 효과 입증 | ST.COMMAND_COMMIT.NO_COMMIT_PROVEN |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L22 | CTX.INTERNAL_COMMAND | HAS_INPUT_OUTPUT | VAL.COMMAND_REQUEST_DATA\\|VAL.COMMAND_RESULT_DATA | 요청값/결과값/상관 키/커밋 상태 분리 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 결과 확인 시도

- 설계 식별자: `CTX.RESULT_CHECK`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 확인 시도는 독립 check ID가 필요한 경우만 식별; 현재 결과 인지 판정과 구별. 별도 가변 수명 필요성 미확인.
- 식별 범위: owner+check_id+exact command/attempt/resource ref
- 의미 보완: 독립 조회 시도/상관 ID가 필요한 경우에만 유지. 단순 조회, 외부 관측, 규칙 검증, 현재 결과 인지 판정을 구별.
- 독립 상태: 별도 상태 정의 확인 필요

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 범위 선택 발생

- 설계 식별자: `CTX.SELECTION`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 변경 가능한 선택 발생; 수락된 범위는 불변 별도.
- 식별 범위: owner+selection_id+generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 변경 가능한 선택 발생; 수락된 범위는 불변 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**선택 생명주기** (`ST.SELECTION_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 열림 | ST.SELECTION_LIFECYCLE.OPEN |
| 제거됨 | ST.SELECTION_LIFECYCLE.REMOVED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.SELECTION.id | V.ID.SELECTION | 1 |
| 소유 계정 | F.SELECTION.owner | O.ACCOUNT | 1 |
| 레슨 | F.SELECTION.lesson | O.LESSON | 1 |
| 플랫폼 | F.SELECTION.platform | E.PLATFORM | 1 |
| 업무 종류 | F.SELECTION.kind | E.WORK_KIND | 1 |
| 선택 외부 계정 | F.SELECTION.account | O.EXTERNAL_ACCOUNT | 0..1 |
| 선택 기존 대상 | F.SELECTION.target | O.TARGET_OBSERVATION | 0..1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 실행 발생

- 설계 식별자: `CTX.WORK_EXECUTION`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 수락된 목표/업무의 실행 세대; 종료와 목표 성공 구별.
- 식별 범위: owner+accepted_target_work_id+execution_generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 수락된 목표/업무의 실행 세대; 종료와 목표 성공 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**업무 실행 생명주기** (`ST.WORK_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 수락됨 | ST.WORK_LIFECYCLE.ACCEPTED |
| 실행 중 | ST.WORK_LIFECYCLE.RUNNING |
| 추가 실행 차단 중 | ST.WORK_LIFECYCLE.FENCING |
| 종료됨 | ST.WORK_LIFECYCLE.ENDED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 조회 요청 발생

- 설계 식별자: `CTX.READ_REQUEST`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 조회 요청 세대. 관측 기록 및 실제 외부 상태와 독립.
- 식별 범위: owner+read_request_id+generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 조회 요청 세대. 관측 기록 및 실제 외부 상태와 독립.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**조회 요청 단계** (`ST.READ_REQUEST_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 대기 중 | ST.READ_REQUEST_PHASE.PENDING |
| 종료됨 | ST.READ_REQUEST_PHASE.ENDED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 개인정보 권리 처리 발생

- 설계 식별자: `CTX.RIGHT_PROCESS`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 권리 요청 한 처리 발생. 원 요청과 범위별 처리 결과 별개.
- 식별 범위: owner+right_request_id+process_generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 권리 요청 한 처리 발생. 원 요청과 범위별 처리 결과 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**권리 요청 처리 단계** (`ST.RIGHT_REQUEST_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 수신됨 | ST.RIGHT_REQUEST_PHASE.RECEIVED |
| 검증 중 | ST.RIGHT_REQUEST_PHASE.VERIFYING |
| 처리 중 | ST.RIGHT_REQUEST_PHASE.PROCESSING |
| 종료 | ST.RIGHT_REQUEST_PHASE.CLOSED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L25 | OBJ.RIGHT_REQUEST | PROCESSED_BY | CTX.RIGHT_PROCESS | 원 요청과 처리 단계 및 결과값 분리 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 사건 대응 발생

- 설계 식별자: `CTX.OPS_INCIDENT_RESPONSE`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 사건 조치 발생 세대; 사건 개폐를 이 발생마다 복제하지 않음. 조치 처리 수명 필요성 미확인.
- 식별 범위: incident_id+response_generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 사건 조치 발생 세대; 사건 개폐를 이 발생마다 복제하지 않음. 조치 처리 수명 필요성 미확인.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 준비 발생

- 설계 식별자: `CTX.JOB_PREPARATION`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 준비 세대/목표에 대한 검사 실행. 준비 완료와 준비 가능 판정 구별.
- 식별 범위: owner+preparation_id+generation+goal_ref
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 준비 세대/목표에 대한 검사 실행. 준비 완료와 준비 가능 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**업무 준비 단계** (`ST.PREP_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 준비 전 | ST.PREP_PHASE.UNPREPARED |
| 준비 중 | ST.PREP_PHASE.PREPARING |
| 평가됨 | ST.PREP_PHASE.ASSESSED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 접근 처리 발생

- 설계 식별자: `CTX.EXTERNAL_ACCESS`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 직접 인증→검증→차단의 외부 접근 발생/세대. 권한 판정 별도.
- 식별 범위: owner+platform+account_ref or expected_account_slot+work_ref+generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 직접 인증→검증→차단의 외부 접근 발생/세대. 권한 판정 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**외부 접근 단계** (`ST.EXTERNAL_ACCESS_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 사용자 제어 중 | ST.EXTERNAL_ACCESS_PHASE.HUMAN |
| 검증 중 | ST.EXTERNAL_ACCESS_PHASE.VERIFYING |
| 검증됨 | ST.EXTERNAL_ACCESS_PHASE.VERIFIED |
| 차단됨 | ST.EXTERNAL_ACCESS_PHASE.BLOCKED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 승인 철회 발생

- 설계 식별자: `CTX.APPROVAL_REVOCATION`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 철회 요청 발생 및 적용 근거. 승인 자체 상태나 기존 효과 원복 아님; 처리 수명 필요성 미확인.
- 식별 범위: owner+revocation_request_id+approval_ref
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 철회 요청 발생 및 적용 근거. 승인 자체 상태나 기존 효과 원복 아님; 처리 수명 필요성 미확인.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 정보 추출 발생

- 설계 식별자: `CTX.EXTRACTION_RUN`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 추출 실행; 후보와 적용 결과 구별, 늦은 세대 반영 금지.
- 식별 범위: owner+edit_id+extraction_request_id+generation
- 의미 보완: 비정형 자료로부터 후보를 도출할 독립 실행 필요 시에만 생성. 정형 입력/단순 변환에는 발생 및 상태 없음; 독립 수명 필요성 R02/R03 확인.

**추출 실행 단계** (`ST.EXTRACTION_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 수신됨 | ST.EXTRACTION_PHASE.RECEIVED |
| 실행 중 | ST.EXTRACTION_PHASE.RUNNING |
| 종료됨 | ST.EXTRACTION_PHASE.ENDED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L09 | CTX.EXTRACTION_RUN | PRODUCES | OBJ.EXTRACT | 정확 자료/편집 revision/LF; 확정본 자동 수정 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자료 수신 발생

- 설계 식별자: `CTX.MATERIAL_RECEIVE`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 수신 항목별 시도; 자료 객체 존재와 결과 인지 구별.
- 식별 범위: owner+receive_request_id+item_slot+generation
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 수신 항목별 시도; 자료 객체 존재와 결과 인지 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**자료 수신 단계** (`ST.MATERIAL_RECEIVE_PHASE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 수신 중 | ST.MATERIAL_RECEIVE_PHASE.RECEIVING |
| 종료됨 | ST.MATERIAL_RECEIVE_PHASE.ENDED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자동 조회 실행 발생

- 설계 식별자: `CTX.MONITOR_RUN`
- 의미: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. P2 설정 버전에 귀속한 개별 조회 실행. 설정 수명과 실행 수명 분리, 미활성.
- 식별 범위: monitor_id+config_version+run_id
- 의미 보완: 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. P2 설정 버전에 귀속한 개별 조회 실행. 설정 수명과 실행 수명 분리, 미활성.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**자동 조회 실행 생명주기** (`ST.MONITOR_RUN_LIFECYCLE_CANDIDATE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 미정 | ST.MONITOR_RUN_LIFECYCLE_CANDIDATE.미정 |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 사용 자원

### 서비스 인증 세션

- 설계 식별자: `CTX.SESSION`
- 의미: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 서비스 접근 부여 세대. 인증 결과·토큰 원문·실제 권한 별도.
- 식별 범위: realm + session_id; 외부 owner/job/account/generation
- 의미 보완: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 서비스 접근 부여 세대. 인증 결과·토큰 원문·실제 권한 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**세션 접근 허용 상태** (`ST.SESSION_GRANT`)

| 상태 용어 | 식별값 |
| --- | --- |
| 발급됨 | ST.SESSION_GRANT.ISSUED |
| 차단됨 | ST.SESSION_GRANT.BLOCKED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.SESSION.id | V.ID.SESSION | 1 |
| 인증 계정 | F.SESSION.account | O.ACCOUNT | 1 |
| 인증 성공 시도 | F.SESSION.attempt | O.AUTH_ATTEMPT | 1 |
| 접근 증표 | F.SESSION.token | V.SESSION_TOKEN | 1 |
| 상태 | F.SESSION.state | E.SESSION_STATE | 1 |
| 발급 | F.SESSION.issued_at | V.TIME | 1 |
| 만료 | F.SESSION.expires_at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 인증 세션

- 설계 식별자: `CTX.EXTERNAL_SESSION`
- 의미: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 외부 접근 세션 자원. owner/job/account/generation 및 정리 의무; 비밀 보존 금지.
- 식별 범위: realm + session_id; 외부 owner/job/account/generation
- 의미 보완: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 외부 접근 세션 자원. owner/job/account/generation 및 정리 의무; 비밀 보존 금지.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**세션 접근 허용 상태** (`ST.SESSION_GRANT`)

| 상태 용어 | 식별값 |
| --- | --- |
| 발급됨 | ST.SESSION_GRANT.ISSUED |
| 차단됨 | ST.SESSION_GRANT.BLOCKED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXTERNAL_SESSION.id | V.ID.EXTERNAL_SESSION | 1 |
| 서비스 계정 | F.EXTERNAL_SESSION.owner | O.ACCOUNT | 1 |
| 외부 계정 | F.EXTERNAL_SESSION.account | O.EXTERNAL_ACCOUNT | 1 |
| 인증 시도 | F.EXTERNAL_SESSION.attempt | O.EXTERNAL_AUTH | 1 |
| 업무 | F.EXTERNAL_SESSION.job_key | V.JOB_KEY | 1 |
| 일시 접근 증표 | F.EXTERNAL_SESSION.token | V.EXTERNAL_SESSION_TOKEN | 1 |
| 상태 | F.EXTERNAL_SESSION.state | E.SESSION_STATE | 1 |
| 발급 | F.EXTERNAL_SESSION.issued_at | V.TIME | 1 |
| 만료 | F.EXTERNAL_SESSION.expires_at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 원격 화면 접근 증표

- 설계 식별자: `CTX.VIEWER_GRANT`
- 의미: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 원격 viewer 1회 부여 자원. 토큰 원문·소비 이후 접근 권한 별도.
- 식별 범위: owner+grant_id+access_generation+purpose
- 의미 보완: 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 원격 viewer 1회 부여 자원. 토큰 원문·소비 이후 접근 권한 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**화면 접근 증표 생명주기** (`ST.VIEWER_GRANT_LIFECYCLE`)

| 상태 용어 | 식별값 |
| --- | --- |
| 발급됨 | ST.VIEWER_GRANT_LIFECYCLE.ISSUED |
| 사용됨 | ST.VIEWER_GRANT_LIFECYCLE.CONSUMED |
| 철회됨 | ST.VIEWER_GRANT_LIFECYCLE.REVOKED |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 고정 참조 기록

### 근거 기록

- 설계 식별자: `OBJ.EVIDENCE`
- 의미: 여러 판단과 업무가 동일 출처·위치·시점의 근거를 참조(REL.EVIDENCE_REFERENCE).
- 식별 범위: evidence_id + 출처/위치/시점; digest는 보조
- 의미 보완: 여러 판단과 업무가 동일 출처·위치·시점의 근거를 참조(REL.EVIDENCE_REFERENCE).; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EVIDENCE.id | V.ID.EVIDENCE | 1 |
| 근거 종류 | F.EVIDENCE.kind | E.EVIDENCE | 1 |
| 자료 ID | F.EVIDENCE.source | V.SOURCE_KEY | 1 |
| 자료 참조 | F.EVIDENCE.locator | V.LOCATOR | 1 |
| 자료 내 위치 | F.EVIDENCE.position | V.SOURCE_POSITION | 0..1 |
| 확인 시각 | F.EVIDENCE.at | V.TIME | 1 |
| 내용 해시 | F.EVIDENCE.digest | V.DIGEST | 0..1 |
| 해시 알고리즘 | F.EVIDENCE.hash_algorithm | V.HASH_ALGORITHM | 0..1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자료 사용 권리 진술 기록

- 설계 식별자: `OBJ.MATERIAL_RIGHT_DECLARATION`
- 의미: 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.
- 식별 범위: material_kind + statement_id + exact material/declarant/purpose/scope
- 의미 보완: 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 텍스트 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/TEXT | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 이미지 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/IMAGE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 영상 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/VIDEO | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 음원 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/AUDIO | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 문서 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/DOCUMENT | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 링크 자료 사용 권리 진술 기록 | OBJ.MATERIAL_RIGHT_DECLARATION/URL | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.RIGHT_TEXT.id | V.ID.RIGHT_TEXT | 1 |
| 자료 | F.RIGHT_TEXT.material | O.MATERIAL_TEXT | 1 |
| 목적 | F.RIGHT_TEXT.purpose | E.PURPOSE | 1 |
| 진술 | F.RIGHT_TEXT.statement | E.RIGHTS | 1 |
| 시각 | F.RIGHT_TEXT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L08 | OBJ.MATERIAL | HAS_REFERENCED_DECISION | OBJ.MATERIAL_RIGHT_DECLARATION\\|OBJ.MATERIAL_DISCLOSURE_DECISION | 결정/진술 기록과 현재 판정 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자료 공개 결정 기록

- 설계 식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION`
- 의미: 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.
- 식별 범위: material_kind + decision_id + exact material/decider/purpose/scope
- 의미 보완: 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 텍스트 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/TEXT | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 이미지 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/IMAGE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 영상 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/VIDEO | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 음원 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/AUDIO | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 문서 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/DOCUMENT | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 링크 자료 공개 결정 기록 | OBJ.MATERIAL_DISCLOSURE_DECISION/URL | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.DISCLOSURE_TEXT.id | V.ID.DISCLOSURE_TEXT | 1 |
| 자료 | F.DISCLOSURE_TEXT.material | O.MATERIAL_TEXT | 1 |
| 목적 | F.DISCLOSURE_TEXT.purpose | E.PURPOSE | 1 |
| 공개 범위 | F.DISCLOSURE_TEXT.scope | E.DISCLOSURE | 1 |
| 승인 플랫폼 | F.DISCLOSURE_TEXT.platform | E.PLATFORM | 0..1 |
| 승인 필드 | F.DISCLOSURE_TEXT.field | V.NATIVE_FIELD_KEY | 0..1 |
| 결정 시각 | F.DISCLOSURE_TEXT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L08 | OBJ.MATERIAL | HAS_REFERENCED_DECISION | OBJ.MATERIAL_RIGHT_DECLARATION\\|OBJ.MATERIAL_DISCLOSURE_DECISION | 결정/진술 기록과 현재 판정 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 실행 기준 스냅샷

- 설계 식별자: `OBJ.SNAPSHOT`
- 의미: 승인/실행 고정 입력은 원본 변경 이후에도 독립 참조.
- 식별 범위: snapshot_id + exact source revision + scope + digest
- 의미 보완: 승인/실행의 정확 값 고정 참조; 레슨 revision과 별도 객체/복제 필요성은 범위·digest·재현 반례로 판단.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.SNAPSHOT.id | V.ID.SNAPSHOT | 1 |
| 레슨 | F.SNAPSHOT.lesson | O.LESSON | 1 |
| 적용 버전 | F.SNAPSHOT.version | V.VERSION | 1 |
| 적용 내용 | F.SNAPSHOT.content | O.LESSON_CONTENT | 1 |
| 기준 시각 | F.SNAPSHOT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L10 | OBJ.LESSON_REVISION | SOURCE_FOR | OBJ.SNAPSHOT | 정확 원본 버전/범위/digest |
| L12 | OBJ.SNAPSHOT | SOURCE_FOR_TRANSFORM | OBJ.INPUT_PLAN | exact job/goal/platform/rule/version; 파생 관계, 레슨 직접 소유 아님 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 대상 식별 관측 기록

- 설계 식별자: `OBJ.TARGET_OBSERVATION`
- 의미: 대상 선택/관리 연결이 동일성 근거의 특정 관측을 참조.
- 식별 범위: observation_id + 정확 후보/대상 + 조회 시점
- 의미 보완: 외부 식별 근거의 특정 관측. 공식 native ID 미확정.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.TARGET_OBSERVATION.id | V.ID.TARGET_OBSERVATION | 1 |
| 외부 계정 | F.TARGET_OBSERVATION.account | O.EXTERNAL_ACCOUNT | 1 |
| 외부 후보 유형 | F.TARGET_OBSERVATION.native_type | V.NATIVE_TYPE_KEY | 1 |
| 관측 식별값 | F.TARGET_OBSERVATION.key | V.EXTERNAL_KEY | 1 |
| 관측 주소 | F.TARGET_OBSERVATION.url | V.URL | 0..1 |
| 관측 상태 | F.TARGET_OBSERVATION.state | E.OBSERVATION | 1 |
| 식별 근거 | F.TARGET_OBSERVATION.evidence | O.EVIDENCE | 1..n |
| 시각 | F.TARGET_OBSERVATION.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 플랫폼 입력안 버전

- 설계 식별자: `OBJ.INPUT_PLAN`
- 의미: 정보 승인/수락이 exact 변환 데이터 버전과 digest를 참조. 새 변환 이후에도 기존 버전과 구별.
- 식별 범위: job_id + goal_id + input_plan_id + version
- 의미 보완: 정확 목표·원본 버전·규칙·입력안 버전. 변경 가능한 준비값과 승인 고정본 구별; 불변 승인 참조 필요성은 유지하되 전체 중간본 보존 결정하지 않음.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.INPUT_PLAN.id | V.ID.INPUT_PLAN | 1 |
| 업무 | F.INPUT_PLAN.job | O.JOB | 1 |
| 목표 | F.INPUT_PLAN.goal | O.GOAL | 1 |
| 원본 기준 | F.INPUT_PLAN.snapshot | O.SNAPSHOT | 1 |
| 입력안 버전 | F.INPUT_PLAN.version | V.VERSION | 1 |
| 생성 시각 | F.INPUT_PLAN.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L12 | OBJ.SNAPSHOT | SOURCE_FOR_TRANSFORM | OBJ.INPUT_PLAN | exact job/goal/platform/rule/version; 파생 관계, 레슨 직접 소유 아님 |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\\|OBJ.PACKAGE\\|OBJ.EXTRA_OPTION\\|OBJ.QUESTION | 정확 plan/version/field/parent/item |
| L14 | OBJ.INPUT_EDIT | BASE_REFERENCE | OBJ.INPUT_PLAN | 원본 수정은 별도 레슨 편집; SAVED 전이 HOLD |
| L17 | OBJ.INFO_APPROVAL | REFERENCES | OBJ.INPUT_PLAN | exact input/version/digest 및 승인 범위 |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 정보 승인 기록

- 설계 식별자: `OBJ.INFO_APPROVAL`
- 의미: B.DECIDE_EXEC가 exact 정보 승인 버전 및 범위를 참조.
- 식별 범위: approval_id + kind + decider + 정확 scope/version + decision time
- 의미 보완: 사용자 정보 승인 결정값과 이후 실행 승인에서 참조하는 불변 기록을 구별. 독립 테이블 결정 아님.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 정보 정보 승인 기록 | OBJ.INFO_APPROVAL/INFO | 사용자 정보 승인 결정값과 이후 실행 승인에서 참조하는 불변 기록을 구별. 독립 테이블 결정 아님. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.INFO_APPROVAL.id | V.ID.INFO_APPROVAL | 1 |
| 승인자 | F.INFO_APPROVAL.owner | O.ACCOUNT | 1 |
| 입력안 | F.INFO_APPROVAL.input | O.INPUT_PLAN | 1 |
| 승인 버전 | F.INFO_APPROVAL.version | V.VERSION | 1 |
| 승인/거절 | F.INFO_APPROVAL.decision | E.CHOICE | 1 |
| 유효성 | F.INFO_APPROVAL.state | E.APPROVAL | 1 |
| 시각 | F.INFO_APPROVAL.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L17 | OBJ.INFO_APPROVAL | REFERENCES | OBJ.INPUT_PLAN | exact input/version/digest 및 승인 범위 |
| L18 | OBJ.EXEC_APPROVAL | REFERENCES | OBJ.INFO_APPROVAL\\|OBJ.GOAL | 정보 승인과 실행 승인 효과 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 실행 승인 기록

- 설계 식별자: `OBJ.EXEC_APPROVAL`
- 의미: 수락/검사/철회가 exact 실행 승인 ID/범위를 참조.
- 식별 범위: approval_id + kind + decider + 정확 scope/version + decision time
- 의미 보완: 실행 승인 결정값 및 exact scope/version 참조 기록. 철회/유효성은 현재 판정이나 별도 사건; 기록 변경 금지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 실행 실행 승인 기록 | OBJ.EXEC_APPROVAL/EXECUTION | 실행 승인 결정값 및 exact scope/version 참조 기록. 철회/유효성은 현재 판정이나 별도 사건; 기록 변경 금지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXEC_APPROVAL.id | V.ID.EXEC_APPROVAL | 1 |
| 승인자 | F.EXEC_APPROVAL.owner | O.ACCOUNT | 1 |
| 업무 | F.EXEC_APPROVAL.job | O.JOB | 1 |
| 승인 목표 | F.EXEC_APPROVAL.goals | O.GOAL | 1..n |
| 정확 계정 | F.EXEC_APPROVAL.account | O.EXTERNAL_ACCOUNT | 1 |
| 정보 승인 | F.EXEC_APPROVAL.info | O.INFO_APPROVAL | 1 |
| 확인 읽기 범위 | F.EXEC_APPROVAL.read_fields | O.NATIVE_FIELD_SPEC | 0..n |
| 승인/거절 | F.EXEC_APPROVAL.decision | E.CHOICE | 1 |
| 유효성 | F.EXEC_APPROVAL.state | E.APPROVAL | 1 |
| 시각 | F.EXEC_APPROVAL.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L18 | OBJ.EXEC_APPROVAL | REFERENCES | OBJ.INFO_APPROVAL\\|OBJ.GOAL | 정보 승인과 실행 승인 효과 구별 |
| L19 | OBJ.ACCEPTED_EXECUTION | FREEZES | OBJ.EXEC_APPROVAL\\|VAL.FROZEN_INPUT | 수락 후 입력 범위 변경 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 실행 수락 기록

- 설계 식별자: `OBJ.ACCEPTED_EXECUTION`
- 의미: 복수 실행/시도가 동일 수락 기록과 고정 목표별 입력을 참조.
- 식별 범위: accepted_id + job + request key + exact approvals/input versions
- 의미 보완: 복수 실행/시도가 동일 수락 기록과 고정 목표별 입력을 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.ACCEPTED_EXECUTION.id | V.ID.ACCEPTED_EXECUTION | 1 |
| 업무 | F.ACCEPTED_EXECUTION.job | O.JOB | 1 |
| 승인 | F.ACCEPTED_EXECUTION.approval | O.EXEC_APPROVAL | 1 |
| 입력안 | F.ACCEPTED_EXECUTION.input | O.INPUT_PLAN | 1 |
| 적용 버전 | F.ACCEPTED_EXECUTION.version | V.VERSION | 1 |
| 중복 방지 키 | F.ACCEPTED_EXECUTION.key | V.IDEMPOTENCY_KEY | 1 |
| 수락 시각 | F.ACCEPTED_EXECUTION.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L19 | OBJ.ACCEPTED_EXECUTION | FREEZES | OBJ.EXEC_APPROVAL\\|VAL.FROZEN_INPUT | 수락 후 입력 범위 변경 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 독립 관측 기록

- 설계 식별자: `OBJ.OBSERVATION`
- 의미: 전후 비교 및 효과 판정이 특정 외부 관측을 참조.
- 식별 범위: observation_id + read_request + stable target + dimension/field + time
- 의미 보완: 외부 관측 시점/대상/근거 값, 후속 독립 비교/판정용 기록. 실제 외부 상태와 동일시 금지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.OBSERVATION.id | V.ID.OBSERVATION | 1 |
| 외부 대상 | F.OBSERVATION.target | O.TARGET_OBSERVATION | 1 |
| 조회 상태 | F.OBSERVATION.state | E.OBSERVATION | 1 |
| 접수 | F.OBSERVATION.receipt | E.RECEIPT | 0..1 |
| 심사 | F.OBSERVATION.review | E.REVIEW | 0..1 |
| 공개 | F.OBSERVATION.publication | E.PUBLICATION | 0..1 |
| 모집 | F.OBSERVATION.recruitment | E.RECRUITMENT | 0..1 |
| 게시 시점 | F.OBSERVATION.published_at | V.TIME | 0..1 |
| 갱신 시점 | F.OBSERVATION.updated_at | V.TIME | 0..1 |
| 게시 링크 | F.OBSERVATION.url | V.URL | 0..1 |
| 관측 시각 | F.OBSERVATION.at | V.TIME | 1 |
| 근거 | F.OBSERVATION.evidence | O.EVIDENCE | 0..n |
| 오류 | F.OBSERVATION.error | O.ERROR | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L24 | OBJ.OBSERVATION | EVIDENCE_FOR | OBJ.EFFECT_RESULT | NOT_FOUND 단독으로 삭제 성공/재쓰기 판단 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 효과 판정 기록

- 설계 식별자: `OBJ.EFFECT_RESULT`
- 의미: 개별 효과/시도별 판정을 후속 조회·나머지 처리에서 참조.
- 식별 범위: result_id + goal + attempt/effect identity + 판정 버전
- 의미 보완: 개별 효과/시도별 판정을 후속 조회·나머지 처리에서 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EFFECT_RESULT.id | V.ID.EFFECT_RESULT | 1 |
| 정확 목표 | F.EFFECT_RESULT.goal | O.GOAL | 1 |
| 쓰기 시도 | F.EFFECT_RESULT.attempt | O.WRITE_ATTEMPT | 0..1 |
| 독립 관측 | F.EFFECT_RESULT.observations | O.OBSERVATION | 0..n |
| 효과 판정 | F.EFFECT_RESULT.result | E.EFFECT | 1 |
| 판정 근거 | F.EFFECT_RESULT.evidence | O.EVIDENCE | 0..n |
| 시각 | F.EFFECT_RESULT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L24 | OBJ.OBSERVATION | EVIDENCE_FOR | OBJ.EFFECT_RESULT | NOT_FOUND 단독으로 삭제 성공/재쓰기 판단 금지 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 문제 기록

- 설계 식별자: `OBJ.ISSUE`
- 의미: 후속 조치·문제 조회가 동일 문제 발생/영향 범위를 참조. 부모 귀속 대안 검토.
- 식별 범위: issue_id + affected scope/version + evidence
- 의미 보완: 후속 조치·문제 조회가 동일 문제 발생/영향 범위를 참조. 부모 귀속 대안 검토.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.ISSUE.id | V.ID.ISSUE | 1 |
| 업무 | F.ISSUE.job | O.JOB | 0..1 |
| 문제 종류 | F.ISSUE.kind | E.ISSUE | 1 |
| 비민감 상세 | F.ISSUE.detail | V.ERROR_DETAIL | 1 |
| 관련 필드 | F.ISSUE.field | V.FIELD_KEY | 0..1 |
| 근거 | F.ISSUE.evidence | O.EVIDENCE | 0..n |
| 시각 | F.ISSUE.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 개인정보 권리 요청

- 설계 식별자: `OBJ.RIGHT_REQUEST`
- 의미: 계정 없는 권리자 요청도 독립 식별. 처리 및 결과가 원 요청을 참조.
- 식별 범위: request_id + requester + exact subject/scope/kind
- 의미 보완: 계정 없는 권리자 요청도 독립 식별. 처리 및 결과가 원 요청을 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.RIGHT_REQUEST.id | V.ID.RIGHT_REQUEST | 1 |
| 정보주체 | F.RIGHT_REQUEST.subject | V.SUBJECT_KEY | 1 |
| 관련 계정 | F.RIGHT_REQUEST.account | O.ACCOUNT | 0..1 |
| 권리 종류 | F.RIGHT_REQUEST.kind | E.RIGHT_KIND | 1 |
| 정확 정보 항목 | F.RIGHT_REQUEST.scope | V.FIELD_KEY | 0..n |
| 본인/대리권 근거 | F.RIGHT_REQUEST.identity_evidence | O.EVIDENCE | 0..n |
| 처리 상태 | F.RIGHT_REQUEST.state | E.RIGHT_STATE | 1 |
| 요청 시각 | F.RIGHT_REQUEST.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L25 | OBJ.RIGHT_REQUEST | PROCESSED_BY | CTX.RIGHT_PROCESS | 원 요청과 처리 단계 및 결과값 분리 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 지표 측정 기록

- 설계 식별자: `OBJ.QUALITY_SAMPLE`
- 의미: 정확 기간/범위/기준 버전 측정 근거를 사건 생성에서 참조.
- 식별 범위: sample_id + rule revision + measurement scope/window + time
- 의미 보완: 정확 기간/범위/기준 버전 측정 근거를 사건 생성에서 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.QUALITY_SAMPLE.id | V.ID.QUALITY_SAMPLE | 1 |
| 기준 | F.QUALITY_SAMPLE.rule | O.QUALITY_RULE | 1 |
| 측정값 | F.QUALITY_SAMPLE.value | V.MEASUREMENT | 1 |
| 측정 시각 | F.QUALITY_SAMPLE.at | V.TIME | 1 |
| 측정 근거 | F.QUALITY_SAMPLE.evidence | O.EVIDENCE | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 인증 유지 승인 기록

- 설계 식별자: `OBJ.RETENTION_APPROVAL`
- 의미: P2 조건부 설정 버전과 철회 대상의 정확 참조.
- 식별 범위: approval_id+owner+scope+version+time
- 의미 보완: P2 조건부 설정 버전과 철회 대상의 정확 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 인증 유지 인증 유지 승인 기록 | OBJ.RETENTION_APPROVAL/RETENTION | P2 조건부 설정 버전과 철회 대상의 정확 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.RETENTION_APPROVAL.id | V.ID.RETENTION_APPROVAL | 1 |
| 설정 | F.RETENTION_APPROVAL.monitor | O.MONITOR | 1 |
| 설정 버전 | F.RETENTION_APPROVAL.version | V.VERSION | 1 |
| 승인 | F.RETENTION_APPROVAL.decision | E.CHOICE | 1 |
| 유지 종료 | F.RETENTION_APPROVAL.until | V.TIME | 1 |
| 유효성 | F.RETENTION_APPROVAL.state | E.APPROVAL | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 레슨 확정 버전

- 설계 식별자: `OBJ.LESSON_REVISION`
- 의미: 기준 확정 버전과 스냅샷이 정확 과거 내용을 독립 참조. D02 보존.
- 식별 범위: owner + lesson_id + revision
- 의미 보완: 최신 확정 레슨 내용과 정확 과거 참조를 구별. 모든 과거 원본 무조건 보존 결정 아님; D02/R02 계약 유지.
- 독립 상태: 고정 기록 자체는 불변; 현재 적용 및 보존은 별도

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L02 | OBJ.LESSON | LATEST_REFERENCE | OBJ.LESSON_REVISION | 최신 참조 및 새 불변 revision/명령 결과 원자 확정; D02 |
| L03 | OBJ.LESSON_REVISION | CONTAINS_VALUE | VAL.LESSON_CONTENT | 확정 내용과 관리 ID 분리 |
| L05 | OBJ.LESSON_EDIT | BASE_IF_EXISTING | OBJ.LESSON_REVISION | NEW에는 기준 확정본 없음 |
| L10 | OBJ.LESSON_REVISION | SOURCE_FOR | OBJ.SNAPSHOT | 정확 원본 버전/범위/digest |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 정보값

### 약관 동의값

- 설계 식별자: `VAL.TERMS_DECISION_DATA`
- 의미: 가입 결정 근거값; 계정 생성 별도. 기존 결정 ID 보존.
- 식별 범위: visit/account + exact rule/version + decision key
- 의미 보완: 가입 결정 근거값; 계정 생성 별도. 기존 결정 ID 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.TERMS_DECISION.id | V.ID.TERMS_DECISION | 1 |
| 접속 문맥 | F.TERMS_DECISION.visit | O.VISIT | 1 |
| 서비스 약관 버전 | F.TERMS_DECISION.rule | O.RULE | 1 |
| 동의/거절 | F.TERMS_DECISION.decision | E.CHOICE | 1 |
| 결정 시각 | F.TERMS_DECISION.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 계정 참조값

- 설계 식별자: `VAL.EXTERNAL_ACCOUNT_REF`
- 의미: 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.
- 식별 범위: platform + verified official account key
- 의미 보완: 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 외부 계정 외부 계정 참조값 | VAL.EXTERNAL_ACCOUNT_REF/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXTERNAL_ACCOUNT.id | V.ID.EXTERNAL_ACCOUNT | 1 |
| 플랫폼 | F.EXTERNAL_ACCOUNT.platform | E.PLATFORM | 1 |
| 공식 계정 식별 후보 | F.EXTERNAL_ACCOUNT.key | V.EXTERNAL_ACCOUNT_KEY | 1 |
| 공개명 | F.EXTERNAL_ACCOUNT.display_name | V.PUBLIC_NAME | 0..1 |
| 식별 근거 | F.EXTERNAL_ACCOUNT.evidence | O.EVIDENCE | 1..n |
| 관측 시각 | F.EXTERNAL_ACCOUNT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 대상 참조값

- 설계 식별자: `VAL.EXTERNAL_TARGET_REF`
- 의미: 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.
- 식별 범위: platform + native_type + verified official key + account/parent when applicable
- 의미 보완: 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 크몽 서비스 상품 참조값 | VAL.EXTERNAL_TARGET_REF/KMONG/PRODUCT/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 크몽 가격 패키지 참조값 | VAL.EXTERNAL_TARGET_REF/KMONG/PACKAGE/EXT_KMONG_PRODUCT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 크몽 가격 옵션 참조값 | VAL.EXTERNAL_TARGET_REF/KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 크몽 전문가 소개 프로필 참조값 | VAL.EXTERNAL_TARGET_REF/KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 탈잉 클래스 참조값 | VAL.EXTERNAL_TARGET_REF/TALING/CLASS/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 탈잉 튜터 프로필 참조값 | VAL.EXTERNAL_TARGET_REF/TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 탈잉 커리큘럼 회차 참조값 | VAL.EXTERNAL_TARGET_REF/TALING/CURRICULUM_SESSION/EXT_TALING_CLASS | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 탈잉 클래스 일정 참조값 | VAL.EXTERNAL_TARGET_REF/TALING/SCHEDULE/EXT_TALING_CLASS | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 숨고 고수 프로필 참조값 | VAL.EXTERNAL_TARGET_REF/SOOMGO/PROFILE/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 숨고 제공 서비스 관계 참조값 | VAL.EXTERNAL_TARGET_REF/SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 전문가 프로필 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/PROFILE/EXTERNAL_ACCOUNT | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 제공 레슨 분야 관계 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 커리큘럼 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 시간별 비용 항목 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 포트폴리오 항목 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 FAQ 답변 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 학력 항목 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 교육 이수 항목 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 프람피 경력 항목 참조값 | VAL.EXTERNAL_TARGET_REF/PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 뮬 개인레슨 게시글 참조값 | VAL.EXTERNAL_TARGET_REF/MULE/POST/EXT_MULE_BOARD | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 뮬 개인레슨 게시판 참조값 | VAL.EXTERNAL_TARGET_REF/MULE/BOARD/PLATFORM | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 힙합플레이야 홍보 게시글 참조값 | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 힙합플레이야 홍보 게시판 참조값 | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/BOARD/PLATFORM | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 힙합LE 레슨 장터 게시글 참조값 | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 힙합LE 레슨 분류 참조값 | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/CATEGORY/PLATFORM | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| VARIABLE / APPLICATION / MANAGED_LISTING 외부 대상 참조값 | VAL.EXTERNAL_TARGET_REF/VARIABLE/APPLICATION/MANAGED_LISTING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 플랫폼 | F.EXT_KMONG_PRODUCT.platform | E.PLATFORM | 1 |
| 외부 계정 | F.EXT_KMONG_PRODUCT.account | O.EXTERNAL_ACCOUNT | 1 |
| 관측 식별값 | F.EXT_KMONG_PRODUCT.key | V.EXTERNAL_KEY | 1 |
| 관리/게시 주소 | F.EXT_KMONG_PRODUCT.locator | V.URL | 0..1 |
| 식별 근거 | F.EXT_KMONG_PRODUCT.evidence | O.EVIDENCE | 1..n |
| 관측 시각 | F.EXT_KMONG_PRODUCT.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L20 | VAL.EXTERNAL_TARGET_REF | DENOTES | FOREIGN_REFERENT | 외부 실제 대상≠내부 식별 정보 |
| L21 | OBJ.LESSON | REL.LESSON_LINK | VAL.EXTERNAL_TARGET_REF | 관리 연결 해제≠외부 삭제 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 검증 결과값

- 설계 식별자: `VAL.CHECK_RESULT_DATA`
- 의미: 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만.
- 식별 범위: input_plan/version + exact field/parent + rule + evaluation/check_key
- 의미 보완: 필드 검증 결과값. host=exact plan revision/field/parent/rule/check kind; 후보가 없을 수 있음. 독립 가변 상태 없음.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 필드 검증 결과값 | VAL.CHECK_RESULT_DATA/FIELD | 필드 검증 결과값. host=exact plan revision/field/parent/rule/check kind; 후보가 없을 수 있음. 독립 가변 상태 없음. |
| 내부 접근 검증 결과값 | VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS | 내부 접근 권한 검증 결과값. 세션/계정/규칙/시점 일치; 별도 가변 상태 없음. |
| 외부 권한 검증 결과값 | VAL.CHECK_RESULT_DATA/EXTERNAL_PERMISSION | 외부 권한 검증 결과값. 공식 근거 및 exact account/target/scope HOLD. |
| 선행 요건 검증 결과값 | VAL.CHECK_RESULT_DATA/PREREQUISITE | 요건 검증 결과값. 규칙과 관측 근거 분리. |
| 실행 조건 검증 결과값 | VAL.CHECK_RESULT_DATA/EXECUTION_GATE | 실행 조건 검증 결과값. 세부 predicate와 gate 판정 분리. 실제 실행 권한 확정 아님. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.INPUT_CHECK.id | V.ID.INPUT_CHECK | 1 |
| 입력안 | F.INPUT_CHECK.input | O.INPUT_PLAN | 1 |
| 기준 버전 | F.INPUT_CHECK.version | V.VERSION | 1 |
| 개별 필드 | F.INPUT_CHECK.field | V.FIELD_KEY | 1 |
| 검사 규칙 | F.INPUT_CHECK.rule | O.RULE | 1 |
| 판정 | F.INPUT_CHECK.result | E.CHECK | 1 |
| 문제 유형 | F.INPUT_CHECK.issue | E.ISSUE | 0..1 |
| 검사 시각 | F.INPUT_CHECK.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L23 | OBJ.INPUT_PLAN\\|OBJ.JOB\\|CTX.SESSION\\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 보완값 적용 범위 결정값

- 설계 식별자: `VAL.APPLY_SCOPE_DECISION`
- 의미: 적용 범위 결정 결과값; 실제 원본/업무 입력안 저장과 구별.
- 식별 범위: input/version/field/candidate + actor + decision key
- 의미 보완: 적용 범위 결정 결과값; 실제 원본/업무 입력안 저장과 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.APPLY_DECISION.id | V.ID.APPLY_DECISION | 1 |
| 입력안 | F.APPLY_DECISION.input | O.INPUT_PLAN | 1 |
| 기준 버전 | F.APPLY_DECISION.version | V.VERSION | 1 |
| 정확 필드 | F.APPLY_DECISION.field | V.FIELD_KEY | 1 |
| 범위 | F.APPLY_DECISION.scope | E.APPLY_SCOPE | 1 |
| 결정 시각 | F.APPLY_DECISION.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 약관 직접 결정 보고값

- 설계 식별자: `VAL.EXTERNAL_TERMS_REPORT_DATA`
- 의미: 외부 약관 보고값; 공식 동의 아님, 미채택.
- 식별 범위: account/rule + report key
- 의미 보완: 외부 약관 보고값; 공식 동의 아님, 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.EXTERNAL_TERMS.id | V.ID.EXTERNAL_TERMS | 1 |
| 외부 계정 | F.EXTERNAL_TERMS.account | O.EXTERNAL_ACCOUNT | 0..1 |
| 약관 버전 | F.EXTERNAL_TERMS.rule | O.RULE | 1 |
| 직접 결정 | F.EXTERNAL_TERMS.decision | E.CHOICE | 1 |
| 공식 근거 | F.EXTERNAL_TERMS.evidence | O.EVIDENCE | 0..1 |
| 시각 | F.EXTERNAL_TERMS.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 직접 수행 보고값

- 설계 식별자: `VAL.DIRECT_REPORT_DATA`
- 의미: 직접 수행 보고값; 실제 효과 근거 아님, 미채택.
- 식별 범위: job/goal + exact procedure/rule/report key
- 의미 보완: 직접 수행 보고값; 실제 효과 근거 아님, 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.DIRECT_REPORT.id | V.ID.DIRECT_REPORT | 1 |
| 업무 | F.DIRECT_REPORT.job | O.JOB | 1 |
| 선행 요건 | F.DIRECT_REPORT.rule | O.RULE | 0..1 |
| 보고 근거 | F.DIRECT_REPORT.evidence | O.EVIDENCE | 0..1 |
| 보고 시각 | F.DIRECT_REPORT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 업무 종료 결과값

- 설계 식별자: `VAL.JOB_RESULT_DATA`
- 의미: 정확 목표별 결과 묶음. 부모 내 과거 결과 참조 보존.
- 식별 범위: job_id + result version/legacy key
- 의미 보완: 정확 목표별 결과 묶음. 부모 내 과거 결과 참조 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.JOB_RESULT.id | V.ID.JOB_RESULT | 1 |
| 업무 | F.JOB_RESULT.job | O.JOB | 1 |
| 효과 판정 | F.JOB_RESULT.effects | O.EFFECT_RESULT | 0..n |
| 문제 | F.JOB_RESULT.issues | O.ISSUE | 0..n |
| 후속 조치 | F.JOB_RESULT.followups | O.FOLLOWUP | 0..n |
| 종료 시각 | F.JOB_RESULT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 세션 정리 결과값

- 설계 식별자: `VAL.SESSION_CLEANUP_RESULT`
- 의미: 차단과 실제 폐기 확인값을 분리; 세션 수명과 구별.
- 식별 범위: session_id/generation + cleanup attempt/result key
- 의미 보완: 차단과 실제 폐기 확인값을 분리; 세션 수명과 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.SESSION_CLEANUP.id | V.ID.SESSION_CLEANUP | 1 |
| 대상 세션 | F.SESSION_CLEANUP.session | O.EXTERNAL_SESSION | 1 |
| 접근 차단 | F.SESSION_CLEANUP.blocked | E.CHECK | 1 |
| 폐기 확인 | F.SESSION_CLEANUP.discarded | E.CHECK | 1 |
| 근거 | F.SESSION_CLEANUP.evidence | O.EVIDENCE | 0..n |
| 시각 | F.SESSION_CLEANUP.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 개인정보 권리 처리 결과값

- 설계 식별자: `VAL.RIGHT_PROCESS_RESULT`
- 의미: 범위별 권리 처리 결과. 요청 및 처리 발생 별도.
- 식별 범위: right_request_id + process generation/result key
- 의미 보완: 범위별 권리 처리 결과. 요청 및 처리 발생 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.RIGHT_RESULT.id | V.ID.RIGHT_RESULT | 1 |
| 권리 요청 | F.RIGHT_RESULT.request | O.RIGHT_REQUEST | 1 |
| 결과 | F.RIGHT_RESULT.state | E.RIGHT_STATE | 1 |
| 제한 이유 | F.RIGHT_RESULT.retention | V.RETENTION_REASON | 0..1 |
| 처리 근거 | F.RIGHT_RESULT.evidence | O.EVIDENCE | 0..n |
| 처리 시각 | F.RIGHT_RESULT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 조치 결과값

- 설계 식별자: `VAL.OPS_RESPONSE_DATA`
- 의미: 조치 내용 및 근거값. 독립 응답 발생 수명은 HOLD.
- 식별 범위: incident_id + response generation/legacy key
- 의미 보완: 조치 내용 및 근거값. 독립 응답 발생 수명은 HOLD.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.OPS_RESPONSE.id | V.ID.OPS_RESPONSE | 1 |
| 사건 | F.OPS_RESPONSE.incident | O.OPS_INCIDENT | 1 |
| 담당자 | F.OPS_RESPONSE.operator | V.OPERATOR_KEY | 1 |
| 대응 내용 | F.OPS_RESPONSE.summary | V.NOTICE_TEXT | 1 |
| 근거 | F.OPS_RESPONSE.evidence | O.EVIDENCE | 0..n |
| 시각 | F.OPS_RESPONSE.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L26 | OBJ.OPS_INCIDENT | HAS_SCOPED_RESULT | VAL.OPS_RESPONSE_DATA\\|VAL.OPS_NOTICE_DELIVERY_DATA | 사건 개폐와 개별 조치/전달 결과 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자동 조회 알림값

- 설계 식별자: `VAL.MONITOR_ALERT_DATA`
- 의미: 자동 조회 알림 후보 미채택.
- 식별 범위: monitor/version + delivery key
- 의미 보완: 자동 조회 알림 후보 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.MONITOR_ALERT.id | V.ID.MONITOR_ALERT | 1 |
| 설정 | F.MONITOR_ALERT.monitor | O.MONITOR | 1 |
| 관측 변화 | F.MONITOR_ALERT.change | O.OBS_CHANGE | 1 |
| 채널 | F.MONITOR_ALERT.channel | V.ALERT_CHANNEL | 1 |
| 시각 | F.MONITOR_ALERT.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 명령 요청값

- 설계 식별자: `VAL.COMMAND_REQUEST_DATA`
- 의미: 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.
- 식별 범위: exact command correlation + legacy request id + owner/kind/key/target + digest; receipt correlation HOLD
- 의미 보완: 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 신규 저장 명령 요청값 | VAL.COMMAND_REQUEST_DATA/SAVE_NEW | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 기존 저장 명령 요청값 | VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 연결 생성 명령 요청값 | VAL.COMMAND_REQUEST_DATA/CREATE_LINK | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 실행 명령 요청값 | VAL.COMMAND_REQUEST_DATA/EXECUTE | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 객체 식별값 | F.SAVE_NEW_REQUEST.id | V.ID.SAVE_NEW_REQUEST | 1 |
| 요청자 | F.SAVE_NEW_REQUEST.owner | O.ACCOUNT | 1 |
| 정확 신규 편집 | F.SAVE_NEW_REQUEST.edit | O.NEW_EDIT | 1 |
| 중복 방지 키 | F.SAVE_NEW_REQUEST.key | V.IDEMPOTENCY_KEY | 1 |
| 요청 상태 | F.SAVE_NEW_REQUEST.state | E.REQUEST_STATE | 1 |
| 반영된 레슨 | F.SAVE_NEW_REQUEST.lesson | O.LESSON | 0..1 |
| 오류 | F.SAVE_NEW_REQUEST.error | O.ERROR | 0..1 |
| 수신 시각 | F.SAVE_NEW_REQUEST.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L22 | CTX.INTERNAL_COMMAND | HAS_INPUT_OUTPUT | VAL.COMMAND_REQUEST_DATA\\|VAL.COMMAND_RESULT_DATA | 요청값/결과값/상관 키/커밋 상태 분리 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 확인 요청값

- 설계 식별자: `VAL.OPS_INQUIRY_DATA`
- 의미: 운영 문의 기능 미채택; 요청 내용 후보만.
- 식별 범위: requester/affected incident + legacy request key
- 의미 보완: 운영 문의 기능 미채택; 요청 내용 후보만.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 운영 확인 운영 확인 요청값 | VAL.OPS_INQUIRY_DATA/OPS_INQUIRY | 운영 문의 기능 미채택; 요청 내용 후보만.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 객체 식별값 | F.OPS_INQUIRY.id | V.ID.OPS_INQUIRY | 1 |
| 요청 계정 | F.OPS_INQUIRY.owner | O.ACCOUNT | 1 |
| 서비스 장애 | F.OPS_INQUIRY.issue | O.ISSUE | 1 |
| 처리 상태 | F.OPS_INQUIRY.state | E.REQUEST_STATE | 1 |
| 운영 사건 | F.OPS_INQUIRY.incident | O.OPS_INCIDENT | 0..1 |
| 요청 시각 | F.OPS_INQUIRY.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자동 조회 종료 정리값

- 설계 식별자: `VAL.MONITOR_CLEANUP_DATA`
- 의미: 자동 조회 정리 후보 미채택.
- 식별 범위: monitor/version + cleanup key
- 의미 보완: 자동 조회 정리 후보 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 객체 식별값 | F.MONITOR_CLEANUP.id | V.ID.MONITOR_CLEANUP | 1 |
| 설정 | F.MONITOR_CLEANUP.monitor | O.MONITOR | 1 |
| 종료 확인 | F.MONITOR_CLEANUP.stopped | E.CHECK | 1 |
| 접근 차단 확인 | F.MONITOR_CLEANUP.access_blocked | E.CHECK | 1 |
| 폐기 확인 | F.MONITOR_CLEANUP.discarded | E.CHECK | 1 |
| 근거 | F.MONITOR_CLEANUP.evidence | O.EVIDENCE | 0..n |
| 시각 | F.MONITOR_CLEANUP.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 운영 알림 전달 결과값

- 설계 식별자: `VAL.OPS_NOTICE_DELIVERY_DATA`
- 의미: 운영 전달 결과값, 실패/불명 보존.
- 식별 범위: incident_id + delivery attempt/recipient/result key
- 의미 보완: 운영 전달 결과값, 실패/불명 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L26 | OBJ.OPS_INCIDENT | HAS_SCOPED_RESULT | VAL.OPS_RESPONSE_DATA\\|VAL.OPS_NOTICE_DELIVERY_DATA | 사건 개폐와 개별 조치/전달 결과 구별 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 효과 범위값

- 설계 식별자: `VAL.EFFECT_SCOPE`
- 의미: 효과 범위는 정확 복합 참조/충돌 조건; 예약 및 분쟁 발생은 별도. 범위 자체의 상태 없음.
- 식별 범위: platform+external_account+exact target/new slot+effect_scope; attempt ref 별도
- 의미 보완: 효과 범위는 정확 복합 참조/충돌 조건; 예약 및 분쟁 발생은 별도. 범위 자체의 상태 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 효과 범위 효과 범위값 | VAL.EFFECT_SCOPE/EFFECT_SCOPE | 효과 범위는 정확 복합 참조/충돌 조건; 예약 및 분쟁 발생은 별도. 범위 자체의 상태 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 관계

### 소유 관계

- 설계 식별자: `REL.OWNER`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: account_id + exact target_type + target_id; target owner 1
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 포함 관계

- 설계 식별자: `REL.CONTAINS`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: exact parent_type/id/revision + child_type/id or exact repeat slot
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 역할 배정 관계

- 설계 식별자: `REL.ROLE_ASSIGNMENT`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: actor identity + target_type/id + role + scope + assignment reference (when independently identified)
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 인증 권한 범위 관계

- 설계 식별자: `REL.AUTH_SCOPE`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: realm + session_id/generation + exact account/job/scope
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 승인 대상 연결 관계

- 설계 식별자: `REL.APPROVAL_BINDING`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: approval_id + exact subtype + target_type/id/version + scope
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 수락 입력 고정 관계

- 설계 식별자: `REL.ACCEPTANCE_FREEZE`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: accepted_id + reference_role + exact request/approval/goal/input_plan version
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 근거 참조 관계

- 설계 식별자: `REL.EVIDENCE_REFERENCE`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: record_type/id/version + evidence_id + reference_role
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 시도 상관 관계

- 설계 식별자: `REL.ATTEMPT_CORRELATION`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: exact request_type/id or accepted_id + occurrence_type/id/generation + role
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 관측 대상 관계

- 설계 식별자: `REL.OBSERVATION_TARGET`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: observation_id + stable exact platform/account/native target key (0 when unresolved)
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 없음

- 구성 필드: 정규 유형 기준 상세 정의 미확인.

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 비밀번호 인증 연결 관계

- 설계 식별자: `REL.PASSWORD_BINDING`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: binding_id + account_id + PASSWORD + exact verifier reference
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**인증수단 연결 상태** (`ST.CREDENTIAL_BINDING`)

| 상태 용어 | 식별값 |
| --- | --- |
| 연결됨 | ST.CREDENTIAL_BINDING.BOUND |
| 철회됨 | ST.CREDENTIAL_BINDING.REVOKED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.PASSWORD_BINDING.id | V.ID.PASSWORD_BINDING | 1 |
| 귀속 계정 | F.PASSWORD_BINDING.account | O.ACCOUNT | 1 |
| 로그인 아이디 | F.PASSWORD_BINDING.login_name | V.SERVICE_LOGIN_NAME | 1 |
| 검증자 | F.PASSWORD_BINDING.verifier | V.PASSWORD_VERIFIER | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 인증 공급자 연결 관계

- 설계 식별자: `REL.PROVIDER_BINDING`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: binding_id + account_id + provider + provider subject key
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.

**인증수단 연결 상태** (`ST.CREDENTIAL_BINDING`)

| 상태 용어 | 식별값 |
| --- | --- |
| 연결됨 | ST.CREDENTIAL_BINDING.BOUND |
| 철회됨 | ST.CREDENTIAL_BINDING.REVOKED |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.PROVIDER_BINDING.id | V.ID.PROVIDER_BINDING | 1 |
| 계정 | F.PROVIDER_BINDING.account | O.ACCOUNT | 1 |
| 공급자 | F.PROVIDER_BINDING.provider | V.AUTH_PROVIDER_KEY | 1 |
| 공급자 주체 | F.PROVIDER_BINDING.subject | V.AUTH_SUBJECT_KEY | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 자료 사용 관계

- 설계 식별자: `REL.MATERIAL_USE`
- 의미: 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.
- 식별 범위: exact parent scope/revision + material_kind + use_id + exact material/purpose/position
- 의미 보완: 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

**하위 유형**

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 텍스트 자료 사용 관계 | REL.MATERIAL_USE/TEXT | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 이미지 자료 사용 관계 | REL.MATERIAL_USE/IMAGE | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 영상 자료 사용 관계 | REL.MATERIAL_USE/VIDEO | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 음원 자료 사용 관계 | REL.MATERIAL_USE/AUDIO | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 문서 자료 사용 관계 | REL.MATERIAL_USE/DOCUMENT | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| 링크 자료 사용 관계 | REL.MATERIAL_USE/URL | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.USE_TEXT.id | V.ID.USE_TEXT | 1 |
| 정확 자료 | F.USE_TEXT.material | O.MATERIAL_TEXT | 1 |
| 사용 목적 | F.USE_TEXT.purpose | E.PURPOSE | 1 |
| 표시 순번 | F.USE_TEXT.position | V.POSITION | 1 |
| 권리 진술 | F.USE_TEXT.right | O.RIGHT_TEXT | 0..1 |
| 공개 결정 | F.USE_TEXT.disclosure | O.DISCLOSURE_TEXT | 0..1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L07 | VAL.LESSON_CONTENT\\|VAL.LESSON_EDIT_CONTENT\\|OBJ.CURRICULUM\\|OBJ.PORTFOLIO | USES_VIA_REL.MATERIAL_USE | OBJ.MATERIAL | 정확 부모/버전/목적; 다른 레슨도 동일 자료 사용 가능 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 외부 계정 관리 연결 관계

- 설계 식별자: `REL.ACCOUNT_LINK`
- 의미: 양 끝점 정확 식별. 외부 계정 활성 owner 최대 1은 미확정 정책(D10).
- 식별 범위: link_id + service account_id + platform + verified official external account key
- 의미 보완: 양 끝점 정확 식별. 외부 계정 활성 owner 최대 1은 미확정 정책(D10).; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.ACCOUNT_LINK.id | V.ID.ACCOUNT_LINK | 1 |
| 서비스 계정 | F.ACCOUNT_LINK.owner | O.ACCOUNT | 1 |
| 외부 계정 | F.ACCOUNT_LINK.external | O.EXTERNAL_ACCOUNT | 1 |
| 연결 시각 | F.ACCOUNT_LINK.at | V.TIME | 1 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

### 레슨 외부 등록물 연결 관계

- 설계 식별자: `REL.LESSON_LINK`
- 의미: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.
- 식별 범위: link_id + exact lesson owner/id + platform/account/native type/native key/parent
- 의미 보완: 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지.
- 독립 상태: 별도 상태 정의 확인 필요

**구성 정보 후보 (이전 원장 정의; 정규 유형 재귀속 검토 필요)**

| 용어·의미 | 설계 필드 식별자 | 값 타입 | 수량 |
| --- | --- | --- | --- |
| 정확 객체 식별값 | F.LESSON_LINK.id | V.ID.LESSON_LINK | 1 |
| 저장 레슨 | F.LESSON_LINK.lesson | O.LESSON | 1 |
| 외부 대상 | F.LESSON_LINK.target | O.TARGET_OBSERVATION | 1 |
| 동일성 근거 | F.LESSON_LINK.evidence | O.EVIDENCE | 1..n |
| 연결 시각 | F.LESSON_LINK.at | V.TIME | 1 |

**연결 관계**

| 관계 식별자 | 출발 대상 | 연결 의미 | 도착 대상 | 제약 |
| --- | --- | --- | --- | --- |
| L21 | OBJ.LESSON | REL.LESSON_LINK | VAL.EXTERNAL_TARGET_REF | 관리 연결 해제≠외부 삭제 |

- 허용 동작·조건·출력·오류: G4 개별 계약 확정 전. 기본 동작 정의와 구별.

## 레슨 내용 정보

레슨 확정 내용값 `VAL.LESSON_CONTENT` 및 레슨 편집 내용값 `VAL.LESSON_EDIT_CONTENT`의 의미 항목. 아래는 원장에 정의된 70개 필드이며 직접 슬롯 및 파생 하위 슬롯을 함께 포함한다.

| 용어 | 식별자 | 의미 | 값 타입 | 슬롯 |
| --- | --- | --- | --- | --- |
| 레슨 제목 | LF.TITLE | 강사가 저장 레슨 정보에 부여한 모집용 제목 | V.L_TITLE | title |
| 강사 활동명 | LF.INSTRUCTOR_DISPLAY_NAME | 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | V.L_INSTRUCTOR_DISPLAY_NAME | instructor_display_name |
| 레슨 분야 | LF.SUBJECT | 수업에서 가르치는 분야. 플랫폼 카테고리값과 별개 | O.SUBJECT | subject |
| 레슨 상세 소개 | LF.DESCRIPTION | 레슨 제공 내용의 설명 | V.L_DESCRIPTION | description |
| 레슨 요약 | LF.SUMMARY | 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | V.L_SUMMARY | summary |
| 강사 소개 | LF.INSTRUCTOR_BIO | 레슨 제공자인 강사의 소개 | V.L_INSTRUCTOR_BIO | instructor_bio |
| 수업 진행 방식 | LF.DELIVERY_MODE | 대면/비대면 등 수업 제공 방식. 모집 형태와 별개 | E.DELIVERY_MODE | delivery_mode |
| 모집 형태 | LF.GROUP_MODE | 개인/그룹 등 모집 단위 형태 | E.GROUP_MODE | group_mode |
| 수강 인원 | LF.PARTICIPANT_COUNT | 해당 수업의 참여 수강생 수. 최소/최대/정원 구분 추가 확인 | O.CAPACITY | participant_count |
| 대상 수강생 설명 | LF.AUDIENCE_DESCRIPTION | 레슨을 모집하려는 수강생의 설명 | V.L_AUDIENCE_DESCRIPTION | audience_description |
| 수업 가능 지역 | LF.REGION | 강사가 수업 가능한 지리 영역 | O.REGION | region |
| 수업 장소명 | LF.VENUE_NAME | 실제 수업 장소의 명칭 | V.L_VENUE_NAME | venue_name |
| 수업 장소 주소 | LF.VENUE_ADDRESS | 실제 수업 장소의 주소 | V.L_VENUE_ADDRESS | venue_address |
| 수업 장소 협의 가능 여부 | LF.VENUE_NEGOTIABLE | 수강생과 수업 장소 협의가 가능한지 여부 | V.BOOL | venue_negotiable |
| 레슨 가격 금액 | LF.PRICE_AMOUNT | 정확 가격 적용 단위와 결합한 레슨 제공 금액. 금액만으로 변환 불가 | V.AMOUNT | price.amount |
| 레슨 가격 적용 단위 | LF.PRICE_BASIS | PRICE_AMOUNT가 적용되는 과금 기준. 실제 필요 단위 추가 확인 | E.PRICE_BASIS | price.basis |
| 레슨 가격 통화 | LF.PRICE_CURRENCY | 가격 금액의 통화. 국내 서비스에서 통화 선택 UI 채택 미정 | V.CURRENCY | price.currency |
| 회당 수업 시간 | LF.SESSION_DURATION | 한 회 수업에 제공하는 시간 | V.MINUTES | session_duration |
| 총 수업 횟수 | LF.SESSION_COUNT | 전체 수업 과정에 포함되는 회차 수 | V.POS_COUNT | session_count |
| 회차별 커리큘럼 설명 | LF.CURRICULUM_SESSION_TEXT | 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | V.L_CURRICULUM_SESSION_TEXT | curricula.content |
| 레슨 제공 절차 설명 | LF.DELIVERY_PROCEDURE | 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | V.L_DELIVERY_PROCEDURE | delivery_procedure |
| 수강생 준비사항 | LF.STUDENT_PREPARATION | 수강생이 수업 전 준비할 사항 | V.L_STUDENT_PREPARATION | student_preparation |
| 수업 제공 가능 시간 | LF.AVAILABILITY | 강사가 수업을 제공할 수 있는 시간 범위. 외부 최초 일정과 별개 | O.WEEKLY_SLOT* | availability |
| 연락 가능 시간 | LF.CONTACT_AVAILABILITY | 문의 연락을 받을 수 있는 시간 범위 | O.WEEKLY_SLOT* | contact_availability |
| 모집 연락용 전화번호 | LF.CONTACT_PHONE | 강사가 모집 정보에 제공할 전화번호. 로그인/인증 번호와 별개 | V.CONTACT_PHONE | contact_phone |
| 연락처 공개 여부 | LF.CONTACT_PUBLIC | 해당 모집 연락처를 공개할지의 결정. 실제 플랫폼 허용 별도 | V.BOOL | contact_public |
| 공개 소개 웹사이트 링크 | LF.WEBSITE_URL | 강사/레슨을 소개하기 위해 공개할 웹사이트 URL | V.URL | website_url |
| 검색 키워드 | LF.SEARCH_KEYWORD | 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | V.L_SEARCH_KEYWORD* | search_keyword |
| 레슨 태그 | LF.TAG | 모집 정보에 부여할 태그 후보 목록 | V.L_TAG* | tag |
| FAQ 질문 | LF.FAQ_QUESTION | 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | V.L_FAQ_QUESTION | faq.question |
| FAQ 답변 | LF.FAQ_ANSWER | 정확 질문 항목에 대응하는 답변 문구 | V.L_FAQ_ANSWER | faq.answer |
| 수강 전 요청사항 | LF.BEFORE_LESSON_REQUEST | 수업 시작 전에 수강생에게 요구할 사항 | V.L_BEFORE_LESSON_REQUEST | before_lesson_request |
| 강사 학력 소개 | LF.EDUCATION_TEXT | 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | V.L_EDUCATION_TEXT | education_text |
| 강사 경력 소개 | LF.CAREER_TEXT | 공개 소개용 경력 내용. 학력/자격과 별개 | V.L_CAREER_TEXT | career_text |
| 포트폴리오 영상 설명 | LF.PORTFOLIO_VIDEO_DESCRIPTION | 지정 포트폴리오 영상에 대한 설명 | V.L_PORTFOLIO_VIDEO_DESCRIPTION | portfolios.description |
| 레슨 기본 포함 항목 | LF.INCLUDED_ITEMS | 기본 레슨 가격에 포함된 제공 항목 | V.L_INCLUDED_ITEMS* | included_items |
| 가격 참고 설명 | LF.PRICE_NOTE | 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | V.L_PRICE_NOTE | price_note |
| 강사 보유 기술 소개 | LF.SKILL_TEXT | 강사가 공개할 기술 설명. 레슨 분야와 별개 | V.L_SKILL_TEXT | skill_text |
| 강사 자격 소개 | LF.QUALIFICATION_TEXT | 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | V.L_QUALIFICATION_TEXT | qualification_text |
| 강사 교육 이수 소개 | LF.TRAINING_TEXT | 공개할 교육 이수 내용. 학력/경력과 별개 | V.L_TRAINING_TEXT | training_text |
| 크몽 작업 기간 후보 | LF.PACKAGE_WORK_DAYS | 크몽 작업 기간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.DAYS | 미정의 |
| 수정 가능 횟수 후보 | LF.PACKAGE_REVISION_COUNT | 수정 가능 횟수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.ZERO_COUNT | 미정의 |
| 패키지별 가격 후보 | LF.PACKAGE_PRICE | 패키지별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | O.PRICE | 미정의 |
| 패키지 설명 후보 | LF.PACKAGE_DESCRIPTION | 패키지 설명 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.PACKAGE_DESCRIPTION | 미정의 |
| 추가 옵션 조건 후보 | LF.EXTRA_OPTION | 추가 옵션 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | O.EXTRA_OPTION | 미정의 |
| 클래스 요약 후보 | LF.CLASS_SUMMARY | 클래스 요약 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.CLASS_SUMMARY | 미정의 |
| 클래스 승인 메시지 후보 | LF.CLASS_APPROVAL_MESSAGE | 클래스 승인 메시지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.CLASS_APPROVAL_MESSAGE | 미정의 |
| 클래스 공지 후보 | LF.CLASS_NOTICE | 클래스 공지 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.CLASS_NOTICE | 미정의 |
| 레슨 목적 후보 | LF.LESSON_PURPOSE | 레슨 목적 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.LESSON_PURPOSE | 미정의 |
| 대상 연령대 후보 | LF.AGE_BAND | 대상 연령대 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.AGE_BAND | 미정의 |
| 대상 성별 조건 후보 | LF.GENDER_CONDITION | 대상 성별 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.GENDER_CONDITION | 미정의 |
| 직원 수 후보 | LF.EMPLOYEE_COUNT | 직원 수 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.ZERO_COUNT | 미정의 |
| 팩스 연락처 후보 | LF.FAX | 팩스 연락처 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.FAX | 미정의 |
| 가격 공개 여부 후보 | LF.PRICE_PUBLIC | 가격 공개 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.BOOL | 미정의 |
| 분야별 프로필 소개 후보 | LF.FIELD_BIO | 분야별 프로필 소개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.FIELD_BIO | 미정의 |
| 제공 서비스 상세 조건 후보 | LF.SERVICE_CONDITION | 제공 서비스 상세 조건 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.TEXT | 미정의 |
| 튜터 채널 후보 | LF.TUTOR_CHANNEL | 튜터 채널 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.TUTOR_CHANNEL | 미정의 |
| 프로필 이벤트 문구 후보 | LF.PROFILE_EVENT | 프로필 이벤트 문구 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.PROFILE_EVENT | 미정의 |
| 활동 가능 범위 후보 | LF.ACTIVITY_AREA | 활동 가능 범위 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.ACTIVITY_AREA | 미정의 |
| 인증 연령대 공개 후보 | LF.AGE_PUBLIC | 인증 연령대 공개 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.BOOL | 미정의 |
| 이력 분류 후보 | LF.CAREER_CATEGORY | 이력 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.CAREER_CATEGORY | 미정의 |
| 커리큘럼 단계 후보 | LF.CURRICULUM_STAGE | 커리큘럼 단계 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.CURRICULUM_STAGE | 미정의 |
| 커리큘럼별 시간 후보 | LF.CURRICULUM_DURATION | 커리큘럼별 시간 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.MINUTES | 미정의 |
| 커리큘럼별 가격 후보 | LF.CURRICULUM_PRICE | 커리큘럼별 가격 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | O.PRICE | 미정의 |
| 오픈채팅 공개 링크 후보 | LF.OPEN_CHAT | 오픈채팅 공개 링크 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.OPEN_CHAT | 미정의 |
| 게시물 말머리 후보 | LF.POST_PREFIX | 게시물 말머리 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.POST_PREFIX | 미정의 |
| 엮인글 허용 여부 후보 | LF.POST_TRACKBACK | 엮인글 허용 여부 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.BOOL | 미정의 |
| 게시글 알림 설정 후보 | LF.POST_NOTIFICATION | 게시글 알림 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.BOOL | 미정의 |
| 게시물 공개 설정 후보 | LF.POST_PUBLIC | 게시물 공개 설정 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | V.BOOL | 미정의 |
| 플랫폼별 분류 후보 | LF.CATEGORY | 플랫폼별 분류 후보; 공식 외부 소속·규격과 기본 기능 채택 미확정 | O.PLATFORM_CATEGORY | 미정의 |

## 기본 동작

### 요청

- 식별자: `OP.REQUEST`
- 의미: 지정 상대에게 목적과 실행 의사를 전달한다.
- 입력 → 출력: 요청 대상·명령 종류·범위·입력·상관 키 → 요청값 또는 전달 결과.
- 요청의 수신, 수락 및 실제 수행은 별개다.
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 제공

- 식별자: `OP.PROVIDE`
- 의미: 지정 상대에게 정보·자료·응답·진술을 전달
- 입력 → 출력: 제공할 정확 값 또는 자료/수신 대상/목적 → 전달값 또는 전달 결과
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 수신

- 식별자: `OP.RECEIVE`
- 의미: 전달된 정보를 정확 수신 문맥에 받아들이고 수신 여부 확정
- 입력 → 출력: 송신자/전달값/수신 문맥/상관 키 → 수신 결과/접수 참조
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 조회

- 식별자: `OP.READ`
- 의미: 이미 존재하는 정확 정보 또는 그 목록을 읽음
- 입력 → 출력: 대상 selector/조회 범위/권한/필요 필터 → 기존 값·목록·부재·불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 관측

- 식별자: `OP.OBSERVE`
- 의미: 정확 외부 대상 또는 자원의 시점별 증거를 확보
- 입력 → 출력: 대상/세대/시점/허용된 관측 경로 → 관측값과 출처·시점·근거 또는 불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 추출

- 식별자: `OP.EXTRACT`
- 의미: 비정형 원문에서 지정 의미값의 후보를 도출
- 입력 → 출력: 자료 버전/원문 위치/목표 슬롯·타입/필요성/세대 → 값 후보와 근거 또는 후보 없음/불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 변환

- 식별자: `OP.TRANSFORM`
- 의미: 기존 구조화 의미값을 목표 표현·단위·스키마에 맞춤
- 입력 → 출력: 정확 출처 값/목표 selector/규칙 버전 → 변환 후보 및 출처·규칙 또는 불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 비교

- 식별자: `OP.COMPARE`
- 의미: 둘 이상 정확 값의 관계 또는 차이를 도출
- 입력 → 출력: 비교 가능한 값/대상·버전/비교 기준 → 차이값 또는 비교 불가
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 산출

- 식별자: `OP.DERIVE`
- 의미: 값의 계산·집계·범위 산출 등 새로운 파생 정보를 구함
- 입력 → 출력: 정확 피연산자/연산·집계 규칙/범위 → 파생값 또는 산출 불가
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 검증

- 식별자: `OP.VALIDATE`
- 의미: 대상에 적용되는 명시 규칙의 충족 여부를 판정
- 입력 → 출력: 존재하는 selector/정확 context snapshot/규칙 집합·버전/필요 근거; 값 부재 허용 → 조건별 결과값+종합 판정+근거
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 결정

- 식별자: `OP.DECIDE`
- 의미: 권한 있는 주체가 정확 후보/범위에서 선택·동의·거절·보류 의사를 정함
- 입력 → 출력: 결정 대상/선택지/정확 버전·범위/주체 → 결정값 및 필요 참조
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 생성

- 식별자: `OP.CREATE`
- 의미: 존재하지 않는 정확 대상/기록/관계를 생성
- 입력 → 출력: 생성 슬롯/부모·owner/생성 데이터/키 → 새 식별 참조 또는 생성 효과
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 변경

- 식별자: `OP.CHANGE`
- 의미: 존재하는 정확 대상의 값·관계 참조·상태 또는 상호작용 문맥을 변경
- 입력 → 출력: 대상/기대 버전/변경값 또는 상태 전이/guard → 변경 효과와 새 상태·참조 또는 미반영/불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

### 제거

- 식별자: `OP.REMOVE`
- 의미: 정확 관계의 종료/제거 또는 자원·정보의 실제 제거를 수행
- 입력 → 출력: 정확 대상·종류/범위/권한/제거 전제 → 제거 효과 또는 미반영/불명
- 수행 주체·허용 대상·구체 조건·오류: 개별 조합 검증 미완료.

## 검증 조건 및 상황

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 적용 조건 | 미정의 | 규칙이 대상에 적용되는가 |
| 존재 조건 | 미정의 | 필요한 값이 존재하는가; 부재 자체는 판정 가능 |
| 형식·범위 조건 | 미정의 | 자료형·표현·허용 범위를 충족하는가 |
| 의미 조건 | 미정의 | 정확 요구 의미를 충족하는가 |
| 출처 조건 | 미정의 | 출처와 변환 근거가 일치하는가 |
| 정합 조건 | 미정의 | 관련 정보 사이에 충돌이 없는가 |

| 판정 용어 | 식별값 | 의미 |
| --- | --- | --- |
| 충족 | PASS | 적용 규칙 충족 |
| 미충족 | FAIL | 적용 규칙 미충족 |
| 판정 불명 | UNKNOWN | 근거 부족으로 판단 불가 |
| 적용 제외 | NOT_APPLICABLE | 해당 규칙이 적용되지 않음 |

검증은 판정만 생성하며 변경·저장·승인·실행을 함의하지 않는다. 구체 상황 조합은 미확정.

## 값과 열거형 보충 사전

정규 유형에서 참조하는 값의 의미 검토용. 이전 원장에 있는 값 정의이며 사용 여부 및 정규 귀속은 별도 확인한다.

| 용어·의미 | 식별자 | 형식 | 규칙 |
| --- | --- | --- | --- |
| 일반 문자열 | V.TEXT | unicode-text | 미정의 |
| 공백만이 아닌 문자열 | V.NONEMPTY | unicode-text | 미정의 |
| 자체 서비스 로그인 아이디; 계정 ID와 다름 | V.SERVICE_LOGIN_NAME | nonempty-text | 미정의 |
| 자체 서비스 인증용 원문 비밀번호; 저장·로그 금지 | V.SERVICE_PASSWORD | secret-text | 미정의 |
| 비밀번호 일치 여부 검증 자료; 원문 비밀번호 아님 | V.PASSWORD_VERIFIER | secret-opaque | 미정의 |
| 외부 공식 로그인 아이디; 찾아you 전달 금지 | V.EXTERNAL_LOGIN_NAME | nonempty-text | 미정의 |
| 외부 공식 로그인 비밀번호; 찾아you 수집·저장·로그 금지 | V.EXTERNAL_PASSWORD | secret-text | 미정의 |
| 전자메일 주소 | V.EMAIL | email-text | 미정의 |
| 공식 인증용 전화번호; 공개 연락처와 구분 | V.AUTH_PHONE | phone-text | 미정의 |
| 모집 문의용 전화번호 | V.CONTACT_PHONE | phone-text | 미정의 |
| 공식 일회 인증 코드; 외부 코드 서비스 수집 금지 | V.OTP | secret-text | 미정의 |
| 일회 인증 도전값 | V.CHALLENGE | secret-opaque | 미정의 |
| 공식 인증 응답 증명 | V.ASSERTION | secret-opaque | 미정의 |
| 인증 제공자 식별값 | V.AUTH_PROVIDER_KEY | opaque-id | 미정의 |
| 해당 제공자 내 인증 주체 식별값 | V.AUTH_SUBJECT_KEY | opaque-id | 미정의 |
| 서비스 로그인 세션 접근 증표; URL·로그 금지 | V.SESSION_TOKEN | secret-opaque | 미정의 |
| 격리 업무용 외부 접근 증표; 메모리 한정, URL·로그·DB 금지 | V.EXTERNAL_SESSION_TOKEN | secret-opaque | 미정의 |
| 운영 담당자 식별값 | V.OPERATOR_KEY | opaque-id | 미정의 |
| 권리 요청 대상 정보주체 제한 참조값 | V.SUBJECT_KEY | opaque-id | 미정의 |
| 파일 내용 바이트 | V.BINARY | bytes | 미정의 |
| 제공 파일 이름; 파일 동일성 자체 아님 | V.FILE_NAME | nonempty-text | 미정의 |
| 파일 내용 미디어 형식 | V.MIME | mime-type | 미정의 |
| 파일 바이트 수 | V.BYTE_COUNT | nonnegative-integer | 미정의 |
| 지정 알고리즘으로 계산한 내용 해시 | V.DIGEST | opaque-text | 미정의 |
| 해시 알고리즘 이름 | V.HASH_ALGORITHM | nonempty-text | 미정의 |
| 웹 자원 주소 | V.URL | uri | 미정의 |
| 외부 객체 식별값 후보; 타입·계정·근거와 결합 | V.EXTERNAL_KEY | opaque-text | 미정의 |
| 공식 인증 뒤 관측한 외부 계정 식별값; 로그인 아이디 아님 | V.EXTERNAL_ACCOUNT_KEY | opaque-text | 미정의 |
| 시점 및 시간대 포함 날짜·시각 | V.TIME | offset-datetime | 미정의 |
| 달력 날짜 | V.DATE | iso-date | 미정의 |
| 하루 중 현지 시각 | V.LOCAL_TIME | hh:mm:ss | 미정의 |
| 시간대 식별값 | V.TIME_ZONE | iana-zone | 미정의 |
| 기간 초수 | V.SECONDS | positive-integer | 미정의 |
| 기간 분수 | V.MINUTES | positive-integer | 미정의 |
| 기간 일수 | V.DAYS | positive-integer | 미정의 |
| 1 이상의 개수 | V.POS_COUNT | positive-integer | 미정의 |
| 0 이상의 개수 | V.ZERO_COUNT | nonnegative-integer | 미정의 |
| 통화 단위 금액 | V.AMOUNT | nonnegative-decimal | 미정의 |
| 통화 코드 | V.CURRENCY | iso-4217 | 미정의 |
| 참 또는 거짓 | V.BOOL | boolean | 미정의 |
| 같은 객체의 변경 순서 | V.VERSION | positive-integer | 미정의 |
| 동일 요청 중복 수락 방지 키 | V.IDEMPOTENCY_KEY | opaque-id | 미정의 |
| 분류 체계 내부의 분류 코드 | V.CATEGORY_CODE | opaque-id | 미정의 |
| 분류 체계 ID | V.TAXONOMY_KEY | opaque-id | 미정의 |
| 지역 체계 내 코드 | V.REGION_CODE | opaque-id | 미정의 |
| 정의된 정확 개별 필드 ID; 임의 문자열 금지 | V.FIELD_KEY | registry-id | 미정의 |
| 정확 규칙 식별값 | V.RULE_KEY | opaque-id | 미정의 |
| 근거 출처 식별값 | V.SOURCE_KEY | opaque-id | 미정의 |
| 비밀 없는 오류 설명 | V.ERROR_DETAIL | unicode-text | 미정의 |
| 운영 지표 측정값 | V.MEASUREMENT | decimal | 미정의 |
| 정확 측정 단위 | V.UNIT | nonempty-text | 미정의 |
| 목록 내 순번 | V.POSITION | nonnegative-integer | 미정의 |
| 공개 표시명 | V.PUBLIC_NAME | unicode-text | 미정의 |
| 근거 자료 내 위치 | V.SOURCE_POSITION | unicode-text | 미정의 |
| 약관 또는 규칙 본문 | V.POLICY_TEXT | unicode-text | 미정의 |
| 비밀 없는 안내 문구; 상태나 근거 대체 금지 | V.NOTICE_TEXT | unicode-text | 미정의 |
| 정확 조회 대상에 적용하는 검색 조건 | V.SEARCH_QUERY | unicode-text | 미정의 |
| 동일 조회의 다음 페이지 증표 | V.PAGE_TOKEN | opaque-text | 미정의 |
| 조건부 알림 채널 참조 | V.ALERT_CHANNEL | opaque-id | 미정의 |
| 조건부 승인 수신 대상 참조 | V.ALERT_DESTINATION | opaque-id | 미정의 |
| 보존 의무와 제한 사유 | V.RETENTION_REASON | unicode-text | 미정의 |
| 정확 요청·결정 사유 | V.REASON | unicode-text | 미정의 |
| 검토 가능한 근거 위치; 비밀 제외 | V.LOCATOR | unicode-text | 미정의 |
| 플랫폼 내 공식 필드 식별값 후보 | V.NATIVE_FIELD_KEY | opaque-id | 미정의 |
| 외부 필드 표시명 후보; 동일성 근거 아님 | V.NATIVE_FIELD_LABEL | unicode-text | 미정의 |
| 플랫폼 고유 후보 유형 ID | V.NATIVE_TYPE_KEY | registry-id | 미정의 |
| 팀원 조사 주장 ID; 공식 필드 ID 아님 | V.CLAIM_KEY | opaque-id | 미정의 |
| 대상별 업무 식별값 | V.JOB_KEY | opaque-id | 미정의 |
| 가격 패키지 이름 | V.PACKAGE_TITLE | unicode-text | 미정의 |
| 패키지별 제공 조건 설명 | V.PACKAGE_DESCRIPTION | unicode-text | 미정의 |
| 추가 옵션 제목 | V.OPTION_TITLE | unicode-text | 미정의 |
| 추가 옵션 설명 | V.OPTION_DESCRIPTION | unicode-text | 미정의 |
| 모집용 팩스 연락처 | V.FAX | phone-text | 미정의 |
| 외부 클래스 요약 후보 | V.CLASS_SUMMARY | unicode-text | 미정의 |
| 클래스 승인 메시지 후보 | V.CLASS_APPROVAL_MESSAGE | unicode-text | 미정의 |
| 클래스 공지 후보 | V.CLASS_NOTICE | unicode-text | 미정의 |
| 수강 목적 후보 | V.LESSON_PURPOSE | unicode-text | 미정의 |
| 대상 연령대 후보 | V.AGE_BAND | unicode-text | 미정의 |
| 대상 성별 조건 후보; 기본 범위 미채택 | V.GENDER_CONDITION | unicode-text | 미정의 |
| 튜터 채널 후보; 공식 의미 미확정 | V.TUTOR_CHANNEL | unicode-text | 미정의 |
| 게시물 말머리 후보 | V.POST_PREFIX | unicode-text | 미정의 |
| 프로필 이벤트 문구 후보 | V.PROFILE_EVENT | unicode-text | 미정의 |
| 분야별 프로필 소개 후보 | V.FIELD_BIO | unicode-text | 미정의 |
| 서비스 활동 가능 범위 후보 | V.ACTIVITY_AREA | unicode-text | 미정의 |
| 공개 모집 오픈채팅 링크 | V.OPEN_CHAT | uri | 미정의 |
| 경력 항목 분류 후보 | V.CAREER_CATEGORY | unicode-text | 미정의 |
| 커리큘럼 단계 이름 | V.CURRICULUM_STAGE | unicode-text | 미정의 |
| 별도 작업 공간 표시명 | V.WORKSPACE_NAME | unicode-text | 미정의 |
| 인증 이전 서비스 접속 문맥의 고유 식별값 | V.ID.VISIT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 계정의 고유 식별값 | V.ID.ACCOUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 아이디 및 비밀번호 검증자 연결 후보의 고유 식별값 | V.ID.PASSWORD_BINDING | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 공식 인증 주체-계정 연결 후보의 고유 식별값 | V.ID.PROVIDER_BINDING | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 인증 시도의 고유 식별값 | V.ID.AUTH_ATTEMPT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 로그인 세션의 고유 식별값 | V.ID.SESSION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 근거 기록의 고유 식별값 | V.ID.EVIDENCE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 규칙의 정확 버전의 고유 식별값 | V.ID.RULE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 약관에 대한 신청자 동의 결정의 고유 식별값 | V.ID.TERMS_DECISION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 텍스트 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 텍스트 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 텍스트 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 텍스트 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 이미지 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_IMAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 이미지 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_IMAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 이미지 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_IMAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 이미지 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_IMAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 영상 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_VIDEO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 영상 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_VIDEO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 영상 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_VIDEO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 영상 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_VIDEO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 음원 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_AUDIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 음원 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_AUDIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 음원 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_AUDIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 음원 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_AUDIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 문서 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_DOCUMENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 문서 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_DOCUMENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 문서 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_DOCUMENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 문서 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_DOCUMENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 제공 링크 하나; 사용 관계와 구분의 고유 식별값 | V.ID.MATERIAL_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 링크 사용 관계; 정확 자료와 목적·순번 연결의 고유 식별값 | V.ID.USE_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 링크 사용 권리 진술; 법적 권리 검증 아님의 고유 식별값 | V.ID.RIGHT_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 링크 공개 범위 결정의 고유 식별값 | V.ID.DISCLOSURE_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 강사가 저장 레슨 정보에 부여한 모집용 제목 | V.L_TITLE | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TITLE |
| 수강생에게 공개할 강사 활동명. 서비스 계정 로그인 이름과 별개 | V.L_INSTRUCTOR_DISPLAY_NAME | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INSTRUCTOR_DISPLAY_NAME |
| 레슨 제공 내용의 설명 | V.L_DESCRIPTION | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.DESCRIPTION |
| 레슨 자체의 짧은 요약. 강사 프로필 한 줄 소개와 별개 | V.L_SUMMARY | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SUMMARY |
| 레슨 제공자인 강사의 소개 | V.L_INSTRUCTOR_BIO | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INSTRUCTOR_BIO |
| 레슨을 모집하려는 수강생의 설명 | V.L_AUDIENCE_DESCRIPTION | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.AUDIENCE_DESCRIPTION |
| 실제 수업 장소의 명칭 | V.L_VENUE_NAME | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.VENUE_NAME |
| 실제 수업 장소의 주소 | V.L_VENUE_ADDRESS | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.VENUE_ADDRESS |
| 지정 회차에서 진행할 수업 내용. 회차 번호 필수 | V.L_CURRICULUM_SESSION_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.CURRICULUM_SESSION_TEXT |
| 레슨을 제공하기까지의 절차 안내. 실제 플랫폼 입력 의미 검증 필요 | V.L_DELIVERY_PROCEDURE | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.DELIVERY_PROCEDURE |
| 수강생이 수업 전 준비할 사항 | V.L_STUDENT_PREPARATION | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.STUDENT_PREPARATION |
| 검색용 키워드 목록. 플랫폼 태그와 자동 동일시하지 않음 | V.L_SEARCH_KEYWORD | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SEARCH_KEYWORD |
| 모집 정보에 부여할 태그 후보 목록 | V.L_TAG | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TAG |
| 강사가 제공하는 자주 묻는 질문 하나의 문구. 답변과 구분 | V.L_FAQ_QUESTION | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.FAQ_QUESTION |
| 정확 질문 항목에 대응하는 답변 문구 | V.L_FAQ_ANSWER | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.FAQ_ANSWER |
| 수업 시작 전에 수강생에게 요구할 사항 | V.L_BEFORE_LESSON_REQUEST | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.BEFORE_LESSON_REQUEST |
| 공개 소개용 학력 내용. 인증 증빙 자체와 별개 | V.L_EDUCATION_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.EDUCATION_TEXT |
| 공개 소개용 경력 내용. 학력/자격과 별개 | V.L_CAREER_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.CAREER_TEXT |
| 지정 포트폴리오 영상에 대한 설명 | V.L_PORTFOLIO_VIDEO_DESCRIPTION | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.PORTFOLIO_VIDEO_DESCRIPTION |
| 기본 레슨 가격에 포함된 제공 항목 | V.L_INCLUDED_ITEMS | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.INCLUDED_ITEMS |
| 가격의 적용 조건에 관한 설명. 금액/단위와 별개 | V.L_PRICE_NOTE | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.PRICE_NOTE |
| 강사가 공개할 기술 설명. 레슨 분야와 별개 | V.L_SKILL_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.SKILL_TEXT |
| 공개할 자격에 관한 설명. 공식 증빙 제출과 별개 | V.L_QUALIFICATION_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.QUALIFICATION_TEXT |
| 공개할 교육 이수 내용. 학력/경력과 별개 | V.L_TRAINING_TEXT | unicode-text | 단위: 없음; 기존 규격 FIELD.LESSON.TRAINING_TEXT |
| 커리큘럼 회차의 고유 식별값 | V.ID.CURRICULUM | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| FAQ 항목의 고유 식별값 | V.ID.FAQ | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 포트폴리오 항목의 고유 식별값 | V.ID.PORTFOLIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 가격 패키지 조건 후보의 고유 식별값 | V.ID.PACKAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추가 유료 옵션 조건 후보의 고유 식별값 | V.ID.EXTRA_OPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 저장 레슨 정보의 고유 식별값 | V.ID.LESSON | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 신규 레슨 편집의 고유 식별값 | V.ID.NEW_EDIT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 기존 레슨 편집의 고유 식별값 | V.ID.EXISTING_EDIT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 준비·승인용 레슨 정보 스냅샷의 고유 식별값 | V.ID.SNAPSHOT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 공식 인증 시도의 고유 식별값 | V.ID.EXTERNAL_AUTH | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 계정 관측 참조의 고유 식별값 | V.ID.EXTERNAL_ACCOUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 일회 업무용 외부 인증 세션의 고유 식별값 | V.ID.EXTERNAL_SESSION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스-외부 계정 관리 연결 후보의 고유 식별값 | V.ID.ACCOUNT_LINK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 대상 식별 관측의 고유 식별값 | V.ID.TARGET_OBSERVATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 저장 레슨-검증된 외부 모집 대상 내부 연결의 고유 식별값 | V.ID.LESSON_LINK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼별 업무 지원 판정 규칙의 고유 식별값 | V.ID.SUPPORT_RULE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼별 필드 규격 후보의 고유 식별값 | V.ID.NATIVE_FIELD_SPEC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 업무 범위 선택 문맥의 고유 식별값 | V.ID.SELECTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 대상별 업무의 고유 식별값 | V.ID.JOB | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 외부 업무 목표 후보의 고유 식별값 | V.ID.GOAL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼별 입력안 버전 기준의 고유 식별값 | V.ID.INPUT_PLAN | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력안 편집의 고유 식별값 | V.ID.INPUT_EDIT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 입력 필드 검증 결과의 고유 식별값 | V.ID.INPUT_CHECK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 누락·불확실·충돌 정보 보완 질문의 고유 식별값 | V.ID.QUESTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 보완값 적용 범위 결정의 고유 식별값 | V.ID.APPLY_DECISION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 내부 접근 권한 검사의 고유 식별값 | V.ID.ACCESS_CHECK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 업무 권한 검사의 고유 식별값 | V.ID.EXT_PERMISSION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 선행 요건 검사의 고유 식별값 | V.ID.PREREQUISITE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 약관 직접 결정 보고의 고유 식별값 | V.ID.EXTERNAL_TERMS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 공식 절차 직접 수행 보고의 고유 식별값 | V.ID.DIRECT_REPORT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 기존 정보·변경안 비교 및 공유 정보 영향의 고유 식별값 | V.ID.DIFF | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 최종 정보 승인 결정의 고유 식별값 | V.ID.INFO_APPROVAL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 업무 실행 범위 승인 결정의 고유 식별값 | V.ID.EXEC_APPROVAL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 업무 수락·시도 조건 검사의 고유 식별값 | V.ID.EXEC_CHECK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 수락된 업무의 고유 식별값 | V.ID.ACCEPTED_EXECUTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 쓰기 시도의 고유 식별값 | V.ID.WRITE_ATTEMPT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 독립 관측의 고유 식별값 | V.ID.OBSERVATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 개별 목표 외부 효과 판정의 고유 식별값 | V.ID.EFFECT_RESULT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 대상의 마지막 유효 관측 참조의 고유 식별값 | V.ID.LAST_OBSERVATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 동일 대상 이전·현재 유효 관측 비교의 고유 식별값 | V.ID.OBS_CHANGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 업무에서 발생한 문제 기록의 고유 식별값 | V.ID.ISSUE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 정확 문제에 대한 후속 조치 후보의 고유 식별값 | V.ID.FOLLOWUP | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 대상별 업무 종료 결과의 고유 식별값 | V.ID.JOB_RESULT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 접근 차단 및 세션 폐기 판정의 고유 식별값 | V.ID.SESSION_CLEANUP | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 개인정보 권리 요청의 고유 식별값 | V.ID.RIGHT_REQUEST | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 개인정보 권리 처리 결과의 고유 식별값 | V.ID.RIGHT_RESULT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 운영 품질 기준의 고유 식별값 | V.ID.QUALITY_RULE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 운영 지표 측정 결과의 고유 식별값 | V.ID.QUALITY_SAMPLE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 장애 또는 운영 기준 미달 사건의 고유 식별값 | V.ID.OPS_INCIDENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 운영 담당자의 조사·개선 기록의 고유 식별값 | V.ID.OPS_RESPONSE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 자동 조회 설정 후보의 고유 식별값 | V.ID.MONITOR | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 조건부 인증 유지 승인의 고유 식별값 | V.ID.RETENTION_APPROVAL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 조건부 상태 변화 알림의 고유 식별값 | V.ID.MONITOR_ALERT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 작업 공간 후보의 고유 식별값 | V.ID.WORKSPACE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_TITLE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_TITLE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_INSTRUCTOR_DISPLAY_NAME | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_INSTRUCTOR_DISPLAY_NAME | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SUBJECT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SUBJECT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SUMMARY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SUMMARY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_INSTRUCTOR_BIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_INSTRUCTOR_BIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_DELIVERY_MODE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_DELIVERY_MODE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_GROUP_MODE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_GROUP_MODE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PARTICIPANT_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PARTICIPANT_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_AUDIENCE_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_AUDIENCE_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_REGION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_REGION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_VENUE_NAME | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_VENUE_NAME | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_VENUE_ADDRESS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_VENUE_ADDRESS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_VENUE_NEGOTIABLE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_VENUE_NEGOTIABLE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PRICE_AMOUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PRICE_AMOUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PRICE_BASIS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PRICE_BASIS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PRICE_CURRENCY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PRICE_CURRENCY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SESSION_DURATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SESSION_DURATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SESSION_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SESSION_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CURRICULUM_SESSION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_CURRICULUM_SESSION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_DELIVERY_PROCEDURE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_DELIVERY_PROCEDURE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_STUDENT_PREPARATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_STUDENT_PREPARATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_AVAILABILITY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_AVAILABILITY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CONTACT_AVAILABILITY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_CONTACT_AVAILABILITY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CONTACT_PHONE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_CONTACT_PHONE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CONTACT_PUBLIC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_CONTACT_PUBLIC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_WEBSITE_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_WEBSITE_URL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SEARCH_KEYWORD | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SEARCH_KEYWORD | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_TAG | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_TAG | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_FAQ_QUESTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_FAQ_QUESTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_FAQ_ANSWER | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_FAQ_ANSWER | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_BEFORE_LESSON_REQUEST | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_BEFORE_LESSON_REQUEST | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_EDUCATION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_EDUCATION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CAREER_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_CAREER_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PORTFOLIO_VIDEO_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PORTFOLIO_VIDEO_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_INCLUDED_ITEMS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_INCLUDED_ITEMS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PRICE_NOTE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_PRICE_NOTE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SKILL_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_SKILL_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_QUALIFICATION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_QUALIFICATION_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_TRAINING_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 추출 후보값의 고유 식별값 | V.ID.EXTRACT_TRAINING_TEXT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PACKAGE_WORK_DAYS | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PACKAGE_REVISION_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PACKAGE_PRICE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PACKAGE_DESCRIPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_EXTRA_OPTION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CLASS_SUMMARY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CLASS_APPROVAL_MESSAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CLASS_NOTICE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_LESSON_PURPOSE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_AGE_BAND | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_GENDER_CONDITION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_EMPLOYEE_COUNT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_FAX | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PRICE_PUBLIC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_FIELD_BIO | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_SERVICE_CONDITION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_TUTOR_CHANNEL | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_PROFILE_EVENT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_ACTIVITY_AREA | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_AGE_PUBLIC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CAREER_CATEGORY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CURRICULUM_STAGE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CURRICULUM_DURATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CURRICULUM_PRICE | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_OPEN_CHAT | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_POST_PREFIX | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_POST_TRACKBACK | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_POST_NOTIFICATION | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_POST_PUBLIC | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 플랫폼 입력 후보값의 고유 식별값 | V.ID.INPUT_CATEGORY | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 외부 공식 추가 인증용 일회 코드 | V.EXTERNAL_OTP | secret-text | 외부 공식 화면에서만 입력; 찾아you 수집·저장·로그 금지 |
| 외부 공식 추가 인증 도전값 | V.EXTERNAL_CHALLENGE | secret-opaque | 공식 외부 인증 문맥 한정 |
| 신규 레슨 저장 요청 기록 고유 식별값 | V.ID.SAVE_NEW_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 기존 레슨 저장 요청 기록 고유 식별값 | V.ID.SAVE_EXISTING_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨-외부 대상 내부 연결 요청 기록 고유 식별값 | V.ID.LINK_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 외부 업무 실행 요청 기록 — 수락과 실제 실행 분리 고유 식별값 | V.ID.EXEC_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 기존 저장 레슨과 변경 편집 비교 고유 식별값 | V.ID.LESSON_EDIT_DIFF | opaque-id | 유형 내 유일, 재할당 금지 |
| 내부 레슨 삭제 영향 검사 고유 식별값 | V.ID.LESSON_DELETE_IMPACT | opaque-id | 유형 내 유일, 재할당 금지 |
| 내부 관리 연결 해제 영향 검사 고유 식별값 | V.ID.LINK_REMOVE_IMPACT | opaque-id | 유형 내 유일, 재할당 금지 |
| 자료 또는 정보 삭제·보존 제한 안내 고유 식별값 | V.ID.RETENTION_NOTICE | opaque-id | 유형 내 유일, 재할당 금지 |
| 정확 업무의 승인·수락·시도·관측·판정 조회 결과 고유 식별값 | V.ID.JOB_HISTORY | opaque-id | 유형 내 유일, 재할당 금지 |
| 운영 장애 확인 요청 후보 고유 식별값 | V.ID.OPS_INQUIRY | opaque-id | 유형 내 유일, 재할당 금지 |
| 제한 업무의 내부 직접 작성안 후보 고유 식별값 | V.ID.DIRECT_DRAFT | opaque-id | 유형 내 유일, 재할당 금지 |
| 조건부 인증 유지 위험 안내 후보 고유 식별값 | V.ID.MONITOR_RISK | opaque-id | 유형 내 유일, 재할당 금지 |
| 조건부 자동 조회 종료·인증 정리 확인 후보 고유 식별값 | V.ID.MONITOR_CLEANUP | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 제목 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_TITLE | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 제목 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_TITLE | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 활동명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_INSTRUCTOR_DISPLAY_NAME | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 활동명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_INSTRUCTOR_DISPLAY_NAME | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 분야 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SUBJECT | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 분야 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SUBJECT | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 상세 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 상세 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 요약 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SUMMARY | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 요약 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SUMMARY | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_INSTRUCTOR_BIO | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_INSTRUCTOR_BIO | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 진행 방식 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_DELIVERY_MODE | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 진행 방식 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_DELIVERY_MODE | opaque-id | 유형 내 유일, 재할당 금지 |
| 모집 형태 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_GROUP_MODE | opaque-id | 유형 내 유일, 재할당 금지 |
| 모집 형태 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_GROUP_MODE | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강 인원 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PARTICIPANT_COUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강 인원 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PARTICIPANT_COUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 대상 수강생 설명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_AUDIENCE_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 대상 수강생 설명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_AUDIENCE_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 가능 지역 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_REGION | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 가능 지역 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_REGION | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_VENUE_NAME | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_VENUE_NAME | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소 주소 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_VENUE_ADDRESS | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소 주소 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_VENUE_ADDRESS | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소 협의 가능 여부 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_VENUE_NEGOTIABLE | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 장소 협의 가능 여부 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_VENUE_NEGOTIABLE | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 금액 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PRICE_AMOUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 금액 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PRICE_AMOUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 적용 단위 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PRICE_BASIS | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 적용 단위 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PRICE_BASIS | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 통화 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PRICE_CURRENCY | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 가격 통화 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PRICE_CURRENCY | opaque-id | 유형 내 유일, 재할당 금지 |
| 회당 수업 시간 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SESSION_DURATION | opaque-id | 유형 내 유일, 재할당 금지 |
| 회당 수업 시간 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SESSION_DURATION | opaque-id | 유형 내 유일, 재할당 금지 |
| 총 수업 횟수 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SESSION_COUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 총 수업 횟수 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SESSION_COUNT | opaque-id | 유형 내 유일, 재할당 금지 |
| 회차별 커리큘럼 설명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_CURRICULUM_SESSION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 회차별 커리큘럼 설명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_CURRICULUM_SESSION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 제공 절차 설명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_DELIVERY_PROCEDURE | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 제공 절차 설명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_DELIVERY_PROCEDURE | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강생 준비사항 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_STUDENT_PREPARATION | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강생 준비사항 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_STUDENT_PREPARATION | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 제공 가능 시간 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_AVAILABILITY | opaque-id | 유형 내 유일, 재할당 금지 |
| 수업 제공 가능 시간 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_AVAILABILITY | opaque-id | 유형 내 유일, 재할당 금지 |
| 연락 가능 시간 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_CONTACT_AVAILABILITY | opaque-id | 유형 내 유일, 재할당 금지 |
| 연락 가능 시간 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_CONTACT_AVAILABILITY | opaque-id | 유형 내 유일, 재할당 금지 |
| 모집 연락용 전화번호 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_CONTACT_PHONE | opaque-id | 유형 내 유일, 재할당 금지 |
| 모집 연락용 전화번호 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_CONTACT_PHONE | opaque-id | 유형 내 유일, 재할당 금지 |
| 연락처 공개 여부 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_CONTACT_PUBLIC | opaque-id | 유형 내 유일, 재할당 금지 |
| 연락처 공개 여부 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_CONTACT_PUBLIC | opaque-id | 유형 내 유일, 재할당 금지 |
| 공개 소개 웹사이트 링크 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_WEBSITE_URL | opaque-id | 유형 내 유일, 재할당 금지 |
| 공개 소개 웹사이트 링크 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_WEBSITE_URL | opaque-id | 유형 내 유일, 재할당 금지 |
| 검색 키워드 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SEARCH_KEYWORD | opaque-id | 유형 내 유일, 재할당 금지 |
| 검색 키워드 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SEARCH_KEYWORD | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 태그 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_TAG | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 태그 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_TAG | opaque-id | 유형 내 유일, 재할당 금지 |
| FAQ 질문 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_FAQ_QUESTION | opaque-id | 유형 내 유일, 재할당 금지 |
| FAQ 질문 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_FAQ_QUESTION | opaque-id | 유형 내 유일, 재할당 금지 |
| FAQ 답변 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_FAQ_ANSWER | opaque-id | 유형 내 유일, 재할당 금지 |
| FAQ 답변 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_FAQ_ANSWER | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강 전 요청사항 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_BEFORE_LESSON_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 수강 전 요청사항 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_BEFORE_LESSON_REQUEST | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 학력 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_EDUCATION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 학력 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_EDUCATION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 경력 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_CAREER_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 경력 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_CAREER_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 포트폴리오 영상 설명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PORTFOLIO_VIDEO_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 포트폴리오 영상 설명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PORTFOLIO_VIDEO_DESCRIPTION | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 기본 포함 항목 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_INCLUDED_ITEMS | opaque-id | 유형 내 유일, 재할당 금지 |
| 레슨 기본 포함 항목 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_INCLUDED_ITEMS | opaque-id | 유형 내 유일, 재할당 금지 |
| 가격 참고 설명 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_PRICE_NOTE | opaque-id | 유형 내 유일, 재할당 금지 |
| 가격 참고 설명 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_PRICE_NOTE | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 보유 기술 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_SKILL_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 보유 기술 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_SKILL_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 자격 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_QUALIFICATION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 자격 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_QUALIFICATION_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 교육 이수 소개 저장 버전 충돌 — 실제 두 후보값과 정확 기준 고유 식별값 | V.ID.CONFLICT_TRAINING_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |
| 강사 교육 이수 소개 제약 충돌 대체 조건 후보 고유 식별값 | V.ID.ALTERNATIVE_TRAINING_TEXT | opaque-id | 유형 내 유일, 재할당 금지 |

### 조사 대상 플랫폼

`E.PLATFORM`

| 용어·의미 | 식별자 |
| --- | --- |
| 크몽 | E.PLATFORM.KMONG |
| 탈잉 | E.PLATFORM.TALING |
| 숨고 | E.PLATFORM.SOOMGO |
| 프람피 | E.PLATFORM.PROMPIE |
| 뮬 | E.PLATFORM.MULE |
| 힙합플레이야 | E.PLATFORM.HIPHOPPLAYA |
| 힙합LE | E.PLATFORM.HIPHOPLE |

### 서비스 인증 방식 후보

`E.AUTH_METHOD`

| 용어·의미 | 식별자 |
| --- | --- |
| 아이디/비밀번호 | E.AUTH_METHOD.PASSWORD |
| 일회 코드 | E.AUTH_METHOD.OTP |
| 공식 인증 연계 | E.AUTH_METHOD.FEDERATED |

### 서비스 인증 목적

`E.AUTH_PURPOSE`

| 용어·의미 | 식별자 |
| --- | --- |
| 가입 | E.AUTH_PURPOSE.SIGNUP |
| 로그인 | E.AUTH_PURPOSE.LOGIN |
| 복구 | E.AUTH_PURPOSE.RECOVERY |

### 인증 시도 상태

`E.AUTH_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 시작 | E.AUTH_STATE.STARTED |
| 추가 인증 필요 | E.AUTH_STATE.CHALLENGE_REQUIRED |
| 검증 성공 | E.AUTH_STATE.VERIFIED |
| 실패 확인 | E.AUTH_STATE.REJECTED |
| 취소 | E.AUTH_STATE.CANCELED |
| 만료 | E.AUTH_STATE.EXPIRED |
| 결과 불명 | E.AUTH_STATE.UNKNOWN |

### 서비스 계정 상태

`E.ACCOUNT_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 사용 가능 | E.ACCOUNT_STATE.ACTIVE |
| 접근 제한 | E.ACCOUNT_STATE.LOCKED |
| 삭제 중 | E.ACCOUNT_STATE.DELETION_PENDING |
| 종료 | E.ACCOUNT_STATE.CLOSED |

### 세션 접근 상태

`E.SESSION_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 접근 가능 | E.SESSION_STATE.ACTIVE |
| 접근 차단 | E.SESSION_STATE.BLOCKED |
| 만료 | E.SESSION_STATE.EXPIRED |
| 폐기 확인 | E.SESSION_STATE.DISCARDED |
| 결과 불명 | E.SESSION_STATE.UNKNOWN |

### 승인 또는 동의 결정

`E.CHOICE`

| 용어·의미 | 식별자 |
| --- | --- |
| 명시 승인 | E.CHOICE.ACCEPT |
| 명시 거절 | E.CHOICE.REJECT |

### 요청 처리 상태

`E.REQUEST_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 수신 | E.REQUEST_STATE.RECEIVED |
| 수락 | E.REQUEST_STATE.ACCEPTED |
| 거절 | E.REQUEST_STATE.REJECTED |
| 반영 확인 | E.REQUEST_STATE.APPLIED |
| 미반영 확인 | E.REQUEST_STATE.NOT_APPLIED |
| 반영 불명 | E.REQUEST_STATE.UNKNOWN |
| 종료 | E.REQUEST_STATE.DONE |

### 검사 판정

`E.CHECK`

| 용어·의미 | 식별자 |
| --- | --- |
| 조건 충족 | E.CHECK.PASS |
| 조건 불충족 | E.CHECK.FAIL |
| 근거 부족 | E.CHECK.UNKNOWN |
| 해당 없음 | E.CHECK.NOT_APPLICABLE |

### 수업 진행 방식

`E.DELIVERY_MODE`

| 용어·의미 | 식별자 |
| --- | --- |
| 대면 | E.DELIVERY_MODE.IN_PERSON |
| 비대면 | E.DELIVERY_MODE.REMOTE |
| 둘 다 | E.DELIVERY_MODE.HYBRID |

### 모집 형태

`E.GROUP_MODE`

| 용어·의미 | 식별자 |
| --- | --- |
| 개인 | E.GROUP_MODE.INDIVIDUAL |
| 그룹 | E.GROUP_MODE.GROUP |

### 가격 적용 단위

`E.PRICE_BASIS`

| 용어·의미 | 식별자 |
| --- | --- |
| 회당 | E.PRICE_BASIS.PER_SESSION |
| 시간당 | E.PRICE_BASIS.PER_HOUR |
| 과정 전체 | E.PRICE_BASIS.PER_COURSE |

### 자료 이용 목적

`E.PURPOSE`

| 용어·의미 | 식별자 |
| --- | --- |
| 대표 이미지 | E.PURPOSE.COVER |
| 프로필 이미지 | E.PURPOSE.PROFILE |
| 본문 자료 | E.PURPOSE.BODY |
| 포트폴리오 | E.PURPOSE.PORTFOLIO |
| 커리큘럼 자료 | E.PURPOSE.CURRICULUM |
| 추출 원문 | E.PURPOSE.SOURCE |
| 레슨 영상 | E.PURPOSE.VIDEO |
| 레슨 음원 | E.PURPOSE.AUDIO |

### 자료 공개 범위

`E.DISCLOSURE`

| 용어·의미 | 식별자 |
| --- | --- |
| 서비스 내부 이용 | E.DISCLOSURE.PRIVATE |
| 승인된 플랫폼 필드 | E.DISCLOSURE.TARGET_PLATFORM |
| 승인 모집 내용 공개 | E.DISCLOSURE.PUBLIC_RECRUITMENT |

### 자료 권리 진술

`E.RIGHTS`

| 용어·의미 | 식별자 |
| --- | --- |
| 사용 권한 보유 진술 | E.RIGHTS.PERMITTED |
| 불허 | E.RIGHTS.DENIED |
| 근거 불명 | E.RIGHTS.UNKNOWN |

### 항목값 출처

`E.ORIGIN`

| 용어·의미 | 식별자 |
| --- | --- |
| 사용자 제공 | E.ORIGIN.USER |
| 추출 | E.ORIGIN.EXTRACTED |
| 변환 | E.ORIGIN.CONVERTED |
| 외부 관측 | E.ORIGIN.OBSERVED |
| 사용자 정정 | E.ORIGIN.CORRECTED |

### 후보값 사용 결정

`E.VALUE_DECISION`

| 용어·의미 | 식별자 |
| --- | --- |
| 사용 | E.VALUE_DECISION.USE |
| 거절 | E.VALUE_DECISION.REJECT |
| 보류 | E.VALUE_DECISION.DEFER |

### 외부 업무 종류

`E.WORK_KIND`

| 용어·의미 | 식별자 |
| --- | --- |
| 신규 객체 생성 | E.WORK_KIND.CREATE |
| 모집 관계 추가 | E.WORK_KIND.ADD_RELATION |
| 기존 정보 변경 | E.WORK_KIND.UPDATE |
| 동일 공고 노출 최신화 | E.WORK_KIND.BUMP |
| 유효기간 연장 후보 | E.WORK_KIND.EXTEND |
| 최초 심사 제출 | E.WORK_KIND.FIRST_REVIEW |
| 재심사 | E.WORK_KIND.REVISION_REVIEW |
| 식별 조회 | E.WORK_KIND.READ_IDENTITY |
| 내용 조회 | E.WORK_KIND.READ_CONTENT |
| 상태 조회 | E.WORK_KIND.READ_STATUS |
| 효과 확인 | E.WORK_KIND.VERIFY_EFFECT |
| 임시저장 후보 | E.WORK_KIND.DRAFT |
| 최초 일정 후보 | E.WORK_KIND.FIRST_SCHEDULE |
| 대표 서비스 지정 후보 | E.WORK_KIND.REPRESENTATIVE |

### 대상 업무 내부 상태

`E.JOB_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 준비 | E.JOB_STATE.PREPARING |
| 보완 | E.JOB_STATE.NEEDS_INPUT |
| 인증 | E.JOB_STATE.NEEDS_AUTH |
| 승인 | E.JOB_STATE.NEEDS_APPROVAL |
| 수락 가능 | E.JOB_STATE.READY |
| 보류 | E.JOB_STATE.HELD |
| 제외 | E.JOB_STATE.EXCLUDED |
| 수락 | E.JOB_STATE.ACCEPTED |
| 시도 | E.JOB_STATE.EXECUTING |
| 효과 확인 | E.JOB_STATE.VERIFYING |
| 종료 | E.JOB_STATE.FINISHED |
| 진행 불명 | E.JOB_STATE.UNKNOWN |

### 개별 외부 효과 판정

`E.EFFECT`

| 용어·의미 | 식별자 |
| --- | --- |
| 독립 확인 | E.EFFECT.CONFIRMED |
| 미발생 확인 | E.EFFECT.NOT_OCCURRED |
| 효과 불명 | E.EFFECT.UNKNOWN |
| 미시도 | E.EFFECT.NOT_ATTEMPTED |

### 외부 조회 상태

`E.OBSERVATION`

| 용어·의미 | 식별자 |
| --- | --- |
| 관측 확보 | E.OBSERVATION.OBSERVED |
| 조회 불가 | E.OBSERVATION.UNAVAILABLE |
| 상충 | E.OBSERVATION.CONFLICTING |
| 대상 불명 | E.OBSERVATION.IDENTITY_UNKNOWN |

### 접수 상태

`E.RECEIPT`

| 용어·의미 | 식별자 |
| --- | --- |
| 미접수 확인 | E.RECEIPT.NOT_SUBMITTED |
| 접수 확인 | E.RECEIPT.SUBMITTED |
| 미확인 | E.RECEIPT.UNKNOWN |

### 심사 상태

`E.REVIEW`

| 용어·의미 | 식별자 |
| --- | --- |
| 심사 없음 | E.REVIEW.NOT_APPLICABLE |
| 심사 중 | E.REVIEW.PENDING |
| 승인 | E.REVIEW.APPROVED |
| 반려 | E.REVIEW.REJECTED |
| 미확인 | E.REVIEW.UNKNOWN |

### 공개 상태

`E.PUBLICATION`

| 용어·의미 | 식별자 |
| --- | --- |
| 공개 | E.PUBLICATION.PUBLIC |
| 비공개 | E.PUBLICATION.NOT_PUBLIC |
| 미확인 | E.PUBLICATION.UNKNOWN |

### 모집 가능 상태

`E.RECRUITMENT`

| 용어·의미 | 식별자 |
| --- | --- |
| 모집 가능 | E.RECRUITMENT.AVAILABLE |
| 모집 불가 | E.RECRUITMENT.UNAVAILABLE |
| 미확인 | E.RECRUITMENT.UNKNOWN |

### 승인 유효성

`E.APPROVAL`

| 용어·의미 | 식별자 |
| --- | --- |
| 현재 버전과 범위에 유효 | E.APPROVAL.VALID |
| 수락 전 철회 | E.APPROVAL.WITHDRAWN |
| 불일치 | E.APPROVAL.STALE |
| 거절 | E.APPROVAL.REJECTED |

### 문제 종류

`E.ISSUE`

| 용어·의미 | 식별자 |
| --- | --- |
| 누락 | E.ISSUE.MISSING |
| 값 불확실 | E.ISSUE.UNCERTAIN |
| 규격 위반 | E.ISSUE.FORMAT |
| 제약 충돌 | E.ISSUE.CONFLICT |
| 인증 실패/만료 | E.ISSUE.AUTH |
| 계정 불일치 | E.ISSUE.ACCOUNT_MISMATCH |
| 권한 부족 | E.ISSUE.PERMISSION |
| 대행 허용 미확인 | E.ISSUE.POLICY |
| 식별 불명 | E.ISSUE.IDENTITY |
| 승인 무효 | E.ISSUE.APPROVAL |
| 중복 위험 | E.ISSUE.DUPLICATE |
| 지연 실행 위험 | E.ISSUE.DELAY |
| 내부 결과 불명 | E.ISSUE.INTERNAL_UNKNOWN |
| 효과 미발생 | E.ISSUE.EFFECT_NOT_OCCURRED |
| 효과 불명 | E.ISSUE.EFFECT_UNKNOWN |
| 반려 | E.ISSUE.REVIEW_REJECTED |
| 조회 불가 | E.ISSUE.READ_FAILED |
| 세션 정리 불명 | E.ISSUE.SESSION_UNKNOWN |
| 내부 장애 | E.ISSUE.SERVICE_FAILURE |
| 버전 충돌 | E.ISSUE.STALE_VERSION |
| 보존 제한 | E.ISSUE.RETENTION |

### 실패 분류

`E.ERROR`

| 용어·의미 | 식별자 |
| --- | --- |
| 인증 없음/만료 | E.ERROR.UNAUTHENTICATED |
| 권한 없음 | E.ERROR.FORBIDDEN |
| 정확 대상 없음 | E.ERROR.NOT_FOUND |
| 값/구성 오류 | E.ERROR.INVALID_VALUE |
| 버전 불일치 | E.ERROR.STALE_VERSION |
| 동일 처리 위험 | E.ERROR.DUPLICATE |
| 전제 미충족 | E.ERROR.PRECONDITION |
| 정책·범위 미충족 | E.ERROR.POLICY_BLOCKED |
| 입출력 실패 | E.ERROR.IO_FAILURE |
| 반영/효과 불명 | E.ERROR.OUTCOME_UNKNOWN |
| 상충 | E.ERROR.CONFLICT |
| 만료 | E.ERROR.EXPIRED |
| 사용자 거절 | E.ERROR.USER_REJECTED |

### 근거 유형

`E.EVIDENCE`

| 용어·의미 | 식별자 |
| --- | --- |
| 사용자 제공 | E.EVIDENCE.USER |
| 추출 | E.EVIDENCE.EXTRACTION |
| 공식 규칙 | E.EVIDENCE.OFFICIAL_RULE |
| 조사 주장 | E.EVIDENCE.RESEARCH_CLAIM |
| 식별 관측 | E.EVIDENCE.IDENTITY |
| 권한 검증 | E.EVIDENCE.PERMISSION |
| 외부 응답 | E.EVIDENCE.EXTERNAL_RESPONSE |
| 독립 재조회 | E.EVIDENCE.INDEPENDENT_READBACK |
| 내부 처리 | E.EVIDENCE.INTERNAL_RECEIPT |
| 세션 정리 | E.EVIDENCE.SESSION |
| 운영 기록 | E.EVIDENCE.OPERATIONS |

### 규칙 종류

`E.RULE_KIND`

| 용어·의미 | 식별자 |
| --- | --- |
| 입력 규격 | E.RULE_KIND.FIELD |
| 절차 | E.RULE_KIND.WORKFLOW |
| 효과 증거 | E.RULE_KIND.EFFECT |
| 대행 허용 | E.RULE_KIND.POLICY |
| 제공 범위 | E.RULE_KIND.SCOPE |
| 개인정보 | E.RULE_KIND.PRIVACY |
| 세션 | E.RULE_KIND.SESSION |
| 식별 | E.RULE_KIND.IDENTITY |
| 중복 방지 | E.RULE_KIND.DUPLICATE |
| 품질 | E.RULE_KIND.QUALITY |

### 지원 판정

`E.SUPPORT`

| 용어·의미 | 식별자 |
| --- | --- |
| 기획 후보 | E.SUPPORT.PROPOSED |
| 모의 시험 | E.SUPPORT.MOCK_ONLY |
| 외부 실행 차단 | E.SUPPORT.BLOCKED |
| 범위 제외 | E.SUPPORT.OUT |
| 별도 결정 | E.SUPPORT.CONDITIONAL |

### 정보 권리 종류

`E.RIGHT_KIND`

| 용어·의미 | 식별자 |
| --- | --- |
| 열람 | E.RIGHT_KIND.READ |
| 정정 | E.RIGHT_KIND.CORRECT |
| 삭제 | E.RIGHT_KIND.DELETE |

### 권리 요청 상태

`E.RIGHT_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 접수 | E.RIGHT_STATE.RECEIVED |
| 자격 검증 | E.RIGHT_STATE.VERIFYING |
| 처리 | E.RIGHT_STATE.PROCESSING |
| 완료 | E.RIGHT_STATE.DONE |
| 보존 제한 | E.RIGHT_STATE.RESTRICTED |
| 권리 불인정 | E.RIGHT_STATE.REJECTED |
| 불명 | E.RIGHT_STATE.UNKNOWN |

### 자동 조회 방식 후보

`E.MONITOR_METHOD`

| 용어·의미 | 식별자 |
| --- | --- |
| 공개 정보 읽기 | E.MONITOR_METHOD.PUBLIC |
| 인증 유지 | E.MONITOR_METHOD.AUTHENTICATED |

### 자동 조회 설정 상태

`E.MONITOR_STATE`

| 용어·의미 | 식별자 |
| --- | --- |
| 작성 | E.MONITOR_STATE.DRAFT |
| 실행 | E.MONITOR_STATE.RUNNING |
| 제한 | E.MONITOR_STATE.BLOCKED |
| 종료 | E.MONITOR_STATE.STOPPED |
| 정리 불명 | E.MONITOR_STATE.UNKNOWN |

### 요일

`E.WEEKDAY`

| 용어·의미 | 식별자 |
| --- | --- |
| 월요일 | E.WEEKDAY.MON |
| 화요일 | E.WEEKDAY.TUE |
| 수요일 | E.WEEKDAY.WED |
| 목요일 | E.WEEKDAY.THU |
| 금요일 | E.WEEKDAY.FRI |
| 토요일 | E.WEEKDAY.SAT |
| 일요일 | E.WEEKDAY.SUN |

### 변경 적용 범위

`E.APPLY_SCOPE`

| 용어·의미 | 식별자 |
| --- | --- |
| 이번 업무 | E.APPLY_SCOPE.TASK |
| 원본 편집 | E.APPLY_SCOPE.LESSON |
| 재사용 적용값 후보 | E.APPLY_SCOPE.REUSABLE |

### 후속 조치 종류

`E.FOLLOWUP`

| 용어·의미 | 식별자 |
| --- | --- |
| 보완 | E.FOLLOWUP.SUPPLEMENT |
| 인증 | E.FOLLOWUP.AUTHENTICATE |
| 재검토 | E.FOLLOWUP.REVIEW |
| 기존 효과 확인 | E.FOLLOWUP.CHECK_EXISTING |
| 잔여 업무 준비 | E.FOLLOWUP.PREPARE_REMAINDER |
| 보류 | E.FOLLOWUP.HOLD |
| 제외 | E.FOLLOWUP.EXCLUDE |
| 종료 | E.FOLLOWUP.STOP |
| 공식 직접 절차 | E.FOLLOWUP.DIRECT |

### 동시 수정 충돌 시 정확 값 선택

`E.VERSION_CHOICE`

| 용어·의미 | 식별자 |
| --- | --- |
| 최신 저장값 유지 | E.VERSION_CHOICE.SAVED |
| 편집값을 새 기준에서 다시 적용 | E.VERSION_CHOICE.EDIT |
| 선택 보류 | E.VERSION_CHOICE.DEFER |

## 검토 한계

정규 유형별 완전한 구성 및 개별 동작 계약은 아직 검증되지 않았다. R2 상태 축의 전체 상태값 의미 및 전이 조건은 이름 후보를 넘어 확정할 필요가 있다. 조건 식별자도 미정의. 이 문서는 정본 채택이 아니다.
