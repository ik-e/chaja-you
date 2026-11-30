# 세부 용어 정의 07차 — 권리 요청·운영·조건부 기능 및 누락 보완값

검토 후보. P2/작업 공간/인증 방식 등의 신규 기능을 채택하지 않는다. R2 141개 분류 외에 필요한 기존 정보값도 재정의한다. 전체 의미 검증 전.

### 개인정보 권리 처리 단계

`ST.RIGHT_REQUEST_PHASE` · STATE_AXIS

계정 보유 전제 없음. 처리 단계와 권리 행사 결과·호출자 인지 분리.

식별/귀속: 정확 귀속 인스턴스에 해당하는 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 접수됨 | ST.RIGHT_REQUEST_PHASE.RECEIVED | 권리 요청 접수 |
| 자격 검증 중 | ST.RIGHT_REQUEST_PHASE.VERIFYING | 본인/대리 관계 및 범위 검증 중 |
| 권리 처리 중 | ST.RIGHT_REQUEST_PHASE.PROCESSING | 검증된 범위의 권리 처리 중 |
| 처리 종료 | ST.RIGHT_REQUEST_PHASE.CLOSED | 해당 요청 처리 종료 |

| 이전 | 다음 | 조건 |
| --- | --- | --- |
| RECEIVED | VERIFYING | 자격/범위 검증 시작 |
| VERIFYING | PROCESSING | 정확 본인/대리권 및 처리 범위 검증 |
| VERIFYING | CLOSED | 자격 불인정/범위 제한 등 결과 기록 |
| PROCESSING | CLOSED | 처리 종료 근거 및 범위별 결과 기록; 미해결 의무 은폐 금지 |

- 계정 보유 전제 없음. 처리 단계와 권리 행사 결과·호출자 인지 분리.

### 개인정보 권리 범위값

`VAL.RIGHT_SCOPE` · COMPOSITE_VALUE

정보주체의 권리 행사 대상 정보 및 본인/대리권 근거를 구별하는 범위값. 서비스 계정 보유 전제 없음.

식별/귀속: 정보주체 참조+정확 정보 대상 및 근거

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 정보주체 참조 | F.RIGHT_SCOPE.subject | 정보주체 참조 | V.SUBJECT_KEY | 1 |
| 정확 대상 항목 | F.RIGHT_SCOPE.fields | 정확 대상 항목 | V.FIELD_KEY | 1..n |
| 자격 근거 | F.RIGHT_SCOPE.evidence | 자격 근거 | OBJ.EVIDENCE | 0..n |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 계정 없는 권리 요청 허용
- 권리 종류에 따라 대상 범위와 자격·보존 의무 검증 별도

### 개인정보 권리 요청 기록

`OBJ.RIGHT_REQUEST` · RECORD

정보주체 또는 적법한 대리인이 정확 개인정보에 대한 권리 행사를 요청한 불변 기록. 실제 처리 단계 및 결과와 구별.

식별/귀속: request_id+requester+subject+scope+kind

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 권리 요청 식별값 | F.RIGHT_REQUEST.id | 정확 요청 기록 | V.ID.RIGHT_REQUEST | 1 |
| 권리 행사 주체 | F.RIGHT_REQUEST.requester | 실제 신청자 또는 대리인 | V.ACTOR_REF | 1 |
| 정보주체 참조 | F.RIGHT_REQUEST.subject | 정확 권리 대상 정보주체 | V.SUBJECT_KEY | 1 |
| 관련 서비스 계정 | F.RIGHT_REQUEST.account | 계정이 있는 경우만 | OBJ.ACCOUNT | 0..1 |
| 권리 종류 | F.RIGHT_REQUEST.kind | 요청 권리의 종류 | E.RIGHT_KIND | 1 |
| 권리 범위값 | F.RIGHT_REQUEST.scope | 정확 권리 대상 정보 | VAL.RIGHT_SCOPE | 1 |
| 요청 시각 | F.RIGHT_REQUEST.at | 정확 접수 시각 | V.TIME | 1 |

상태: 기록 내용 불변; 처리 및 현재 적용/보존은 별도

- 계정 ID와 실제 정보주체 동일성 추정 금지
- 접수와 권리 인정 및 삭제 효과 구별

### 권리 처리 결과 구분

`E.RIGHT_PROCESS_OUTCOME` · ENUM

정확 권리 범위에서 확인된 처리 결과. 전체 처리 종료나 계정 상태와 구별.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 처리 확인 | E.RIGHT_PROCESS_OUTCOME.DONE | 정확 범위의 요청 효과 확인 |
| 처리 제한 | E.RIGHT_PROCESS_OUTCOME.RESTRICTED | 보존 의무 등 근거로 일부/전체 제한 |
| 권리 불인정 | E.RIGHT_PROCESS_OUTCOME.REJECTED | 정확 자격/범위의 불인정 근거 |
| 처리 결과 불명 | E.RIGHT_PROCESS_OUTCOME.UNKNOWN | 필요 효과 근거 부족 |

### 개인정보 권리 처리 결과값

`VAL.RIGHT_PROCESS_RESULT` · COMPOSITE_VALUE

권리 요청의 정확 처리 세대 및 범위에서 확인한 결과. 권리 요청 전체의 단계와 별개.

식별/귀속: request+process generation+scope+result key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 권리 요청 기록 | F.RIGHT_PROCESS_RESULT.request | 정확 원 요청 | OBJ.RIGHT_REQUEST | 1 |
| 처리 범위 | F.RIGHT_PROCESS_RESULT.scope | 정확 처리 대상 정보 | VAL.RIGHT_SCOPE | 1 |
| 권리 처리 결과 구분 | F.RIGHT_PROCESS_RESULT.outcome | 범위별 처리 판정 | E.RIGHT_PROCESS_OUTCOME | 1 |
| 보존 제한 사유 | F.RIGHT_PROCESS_RESULT.retention | 정확 제한 근거 | V.RETENTION_REASON | 0..1 |
| 결과 근거 | F.RIGHT_PROCESS_RESULT.evidence | 정확 처리/제한 확인 근거 | OBJ.EVIDENCE | 0..n |
| 처리 확인 시각 | F.RIGHT_PROCESS_RESULT.at | 결과 확인 시점 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 계정 관리 종료와 물리 삭제 확인 구별
- 제한 또는 불명을 완료 성공으로 숨기지 않음

### 개인정보 권리 처리 발생

`CTX.RIGHT_PROCESS` · OCCURRENCE

정확 권리 요청의 본인/대리권 및 범위 검증부터 처리 결과 확인까지의 특정 발생.

식별/귀속: requester/owner context+right_request_id+generation

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 권리 요청 | F.RIGHT_PROCESS.request | 정확 요청 | OBJ.RIGHT_REQUEST | 1 |
| 처리 세대 | F.RIGHT_PROCESS.generation | 정확 처리 발생 | V.GENERATION | 1 |
| 처리 주체 | F.RIGHT_PROCESS.actor | 정확 역할과 권한 근거가 있는 행위자 | V.ACTOR_REF | 1 |
| 처리 범위 | F.RIGHT_PROCESS.scope | 정확 검증 범위 | VAL.RIGHT_SCOPE | 1 |
| 자격/권한 검증 | F.RIGHT_PROCESS.authority | 정확 처리 권한 확인 | VAL.CHECK_RESULT_DATA | 0..1 |
| 권리 처리 단계 | F.RIGHT_PROCESS.phase | 처리 수명 | ST.RIGHT_REQUEST_PHASE | 1 |
| 범위별 처리 결과값 | F.RIGHT_PROCESS.results | 범위별 정확 결과 | VAL.RIGHT_PROCESS_RESULT | 0..n |

상태: ST.RIGHT_REQUEST_PHASE

- 요청 기록의 내용 직접 변경 금지
- 미해결 권리·보존 의무 기록 없이 완료 처리 금지

### 운영 품질 기준값

`VAL.QUALITY_RULE` · COMPOSITE_VALUE

정확 서비스 품질 기준 규칙과 측정 단위·기준선 값. 실제 측정/미달 판정과 별개.

식별/귀속: 정확 규칙 버전+측정 단위

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 기준 규칙 | F.QUALITY_RULE.rule | 기준 규칙 | RULE.RULE | 1 |
| 단위 | F.QUALITY_RULE.unit | 단위 | V.UNIT | 1 |
| 기준선 | F.QUALITY_RULE.threshold | 기준선 | V.MEASUREMENT | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 구체 기준 수치·측정 주기는 별도 정책; 미결정 기준을 실제 적용하지 않음

### 운영 지표 측정 기록

`OBJ.QUALITY_SAMPLE` · RECORD

특정 품질 규칙과 측정 대상·구간·시점의 측정값 및 근거를 고정한 기록. 미달 판정이나 사건 발생과 구별.

식별/귀속: sample_id+rule revision+scope/window+time

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.QUALITY_SAMPLE.id | 정확 객체 식별값 | V.ID.QUALITY_SAMPLE | 1 |
| 기준 | F.QUALITY_SAMPLE.rule | 기준 | VAL.QUALITY_RULE | 1 |
| 측정값 | F.QUALITY_SAMPLE.value | 측정값 | V.MEASUREMENT | 1 |
| 측정 시각 | F.QUALITY_SAMPLE.at | 측정 시각 | V.TIME | 1 |
| 측정 근거 | F.QUALITY_SAMPLE.evidence | 측정 근거 | OBJ.EVIDENCE | 1 |
| 측정 대상 범위 | F.QUALITY_SAMPLE.scope | 정확 측정 대상과 목적 | V.AUTHORITY_SCOPE | 1 |
| 측정 구간 시작 | F.QUALITY_SAMPLE.window_start | 구간 측정인 경우 시작 | V.TIME | 0..1 |
| 측정 구간 종료 | F.QUALITY_SAMPLE.window_end | 구간 측정인 경우 종료 | V.TIME | 0..1 |

상태: 기록 내용 불변; 처리 및 현재 적용/보존은 별도

- 측정값과 기준 미달 판정 별도; 정확 단위 일치 필요

### 운영 사건 생명주기

`ST.INCIDENT_LIFECYCLE` · STATE_AXIS

단순 담당자 응답은 종료 아님. closed_at은 근거 확인 후 설정. 운영 담당 역할 및 권한 별도.

식별/귀속: 정확 귀속 인스턴스에 해당하는 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 사건 진행 중 | ST.INCIDENT_LIFECYCLE.OPEN | 운영 사건 발생 및 종료 미확인 |
| 사건 종료 확인 | ST.INCIDENT_LIFECYCLE.CLOSED | 정확 조치·종료 근거 확인 |

| 이전 | 다음 | 조건 |
| --- | --- | --- |
| OPEN | CLOSED | 정확 기준 미달 사건의 조치·종료 근거 확인 |

- 단순 담당자 응답은 종료 아님. closed_at은 근거 확인 후 설정. 운영 담당 역할 및 권한 별도.

### 운영 사건

`OBJ.OPS_INCIDENT` · ENTITY

서비스 장애 또는 정확 운영 기준 미달이 확인된 독립 대응 단위. 개별 측정·문제 기록·알림 전달과 구별.

식별/귀속: incident_id+exact rule/sample/affected scope

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.OPS_INCIDENT.id | 정확 객체 식별값 | V.ID.OPS_INCIDENT | 1 |
| 측정값 | F.OPS_INCIDENT.sample | 측정값 | OBJ.QUALITY_SAMPLE | 0..1 |
| 장애 | F.OPS_INCIDENT.issue | 장애 | OBJ.ISSUE | 0..1 |
| 발견 | F.OPS_INCIDENT.opened_at | 발견 | V.TIME | 1 |
| 종료 | F.OPS_INCIDENT.closed_at | 종료 | V.TIME | 0..1 |
| 사건 영향 범위 | F.OPS_INCIDENT.scope | 정확 기준 미달 또는 장애 영향 범위 | V.AUTHORITY_SCOPE | 1 |
| 운영 사건 생명주기 | F.OPS_INCIDENT.state | 사건 개폐 | ST.INCIDENT_LIFECYCLE | 1 |

상태: ST.INCIDENT_LIFECYCLE

- 운영 담당자 응답·알림 전송 자체가 사건 종료 아님
- 사용자 정상 업무를 관리자 승인 대기로 강제하지 않음

### 운영 대응 결과값

`VAL.OPS_RESPONSE_DATA` · COMPOSITE_VALUE

운영 사건에 대해 확인된 조사 또는 개선 대응 내용과 근거. 사건 상태 자체와 구별.

식별/귀속: incident+response generation/result key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 사건 | F.OPS_RESPONSE_DATA.incident | 사건 | OBJ.OPS_INCIDENT | 1 |
| 담당자 | F.OPS_RESPONSE_DATA.operator | 담당자 | V.OPERATOR_KEY | 1 |
| 대응 내용 | F.OPS_RESPONSE_DATA.summary | 대응 내용 | V.NOTICE_TEXT | 1 |
| 근거 | F.OPS_RESPONSE_DATA.evidence | 근거 | OBJ.EVIDENCE | 0..n |
| 시각 | F.OPS_RESPONSE_DATA.at | 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 조치 내용 및 사건 종료 확인 별개

### 운영 사건 대응 발생

`CTX.OPS_INCIDENT_RESPONSE` · OCCURRENCE · DESIGN_HOLD

정확 운영 사건에 대한 개별 대응 문맥. 대응자 역할과 사건 자체의 수명을 구별.

식별/귀속: incident_id+response generation

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 운영 사건 | F.OPS_INCIDENT_RESPONSE.incident | 정확 사건 | OBJ.OPS_INCIDENT | 1 |
| 대응 세대 | F.OPS_INCIDENT_RESPONSE.generation | 개별 대응 | V.GENERATION | 1 |
| 대응 주체 | F.OPS_INCIDENT_RESPONSE.actor | 권한 있는 실제 행위자 | V.ACTOR_REF | 1 |
| 대응 범위 | F.OPS_INCIDENT_RESPONSE.scope | 정확 영향 범위 | V.AUTHORITY_SCOPE | 1 |
| 운영 대응 결과값 | F.OPS_INCIDENT_RESPONSE.result | 해당 대응 결과 | VAL.OPS_RESPONSE_DATA | 0..1 |

상태: 독립 수명 필요성 HOLD; 사건의 OPEN/CLOSED를 복제하지 않음

### 운영 장애 확인 요청값

`VAL.OPS_INQUIRY_DATA` · COMPOSITE_VALUE · CONDITIONAL

사용자가 정확 서비스 장애에 대한 확인을 요청한 값. 운영 사건 생성 또는 조치 종료와 구별.

식별/귀속: requester+affected issue+request key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 요청 계정 | F.OPS_INQUIRY_DATA.owner | 정확 계정 | OBJ.ACCOUNT | 1 |
| 업무 문제 기록 | F.OPS_INQUIRY_DATA.issue | 관련 서비스 문제 | OBJ.ISSUE | 1 |
| 요청 키 | F.OPS_INQUIRY_DATA.key | 정확 문의 상관 | V.REQUEST_KEY | 1 |
| 요청 시각 | F.OPS_INQUIRY_DATA.at | 문의 요청 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 운영 확인 요청

`VAL.OPS_INQUIRY_DATA/OPS_INQUIRY` · VARIANT · CONDITIONAL

운영 문제의 정확 확인 요청값.

식별/귀속: VAL.OPS_INQUIRY_DATA의 정확 식별·귀속 규칙 상속

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 알림 전달 결과 구분

`E.DELIVERY_OUTCOME` · ENUM

정확 알림 전달 시도의 결과. 실제 수신자의 인지 및 사건 종료와 별개.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 전달 확인 | E.DELIVERY_OUTCOME.DELIVERED | 전달 확인 |
| 미전달 확인 | E.DELIVERY_OUTCOME.NOT_DELIVERED | 미전달 확인 |
| 전달 결과 불명 | E.DELIVERY_OUTCOME.UNKNOWN | 전달 결과 불명 |

### 운영 알림 전달 결과값

`VAL.OPS_NOTICE_DELIVERY_DATA` · COMPOSITE_VALUE

운영 기준 미달 사건의 정확 수신 대상과 전달 시도 결과를 표현하는 값. 수신자의 읽음·대응·사건 종료와 구별.

식별/귀속: incident+delivery attempt+recipient+result key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 운영 사건 | F.OPS_NOTICE_DELIVERY_DATA.incident | 정확 알림 대상 사건 | OBJ.OPS_INCIDENT | 1 |
| 알림 수신 대상 | F.OPS_NOTICE_DELIVERY_DATA.recipient | 허용된 정확 수신 대상 | V.ALERT_DESTINATION | 1 |
| 전달 시도 키 | F.OPS_NOTICE_DELIVERY_DATA.key | 정확 전달 시도 | V.REQUEST_KEY | 1 |
| 알림 전달 결과 구분 | F.OPS_NOTICE_DELIVERY_DATA.outcome | 전달 효과 판정 | E.DELIVERY_OUTCOME | 1 |
| 전달 근거 | F.OPS_NOTICE_DELIVERY_DATA.evidence | 정확 전달 근거 | OBJ.EVIDENCE | 0..n |
| 전달 확인 시각 | F.OPS_NOTICE_DELIVERY_DATA.at | 정확 확인 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 알림 채널·수신자·기준선은 정책 미결정
- 전달 결과와 운영 사건 해결 구별

### 자동 조회 혼합 수명(미채택)

`ST.MONITOR_LIFECYCLE` · STATE_AXIS_HOLD · P2_CONDITIONAL_NOT_ACTIVATED

기존 설정과 실행이 혼재되어 활성 상태축으로 채택하지 않음

식별/귀속: 활성 귀속 없음

보류: R2 P2_UNDEFINED / 미활성; 가상의 코드·전이 확정 금지

### 자동 조회 설정 생명주기 후보

`ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE` · STATE_AXIS_HOLD · P2_CONDITIONAL_NOT_ACTIVATED

P2 설정 상태 및 전이 미정

식별/귀속: 정확 귀속 후보: OBJ.MONITOR

보류: R2 P2_UNDEFINED / 미활성; 가상의 코드·전이 확정 금지

### 자동 조회 실행 생명주기 후보

`ST.MONITOR_RUN_LIFECYCLE_CANDIDATE` · STATE_AXIS_HOLD · P2_CONDITIONAL_NOT_ACTIVATED

P2 개별 실행 상태 및 전이 미정

식별/귀속: 정확 귀속 후보: CTX.MONITOR_RUN

보류: R2 P2_UNDEFINED / 미활성; 가상의 코드·전이 확정 금지

### 자동 조회 알림 조건값

`RULE.MONITOR_ALERT_RULE` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

허용된 자동 조회 결과의 접수·심사·공개·모집 차원 변화에 알림을 적용할지 구별하는 조건값. P2 미활성.

식별/귀속: 정확 설정 버전의 알림 규칙 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 접수 상태 변화 알림 여부 | F.MONITOR_ALERT_RULE.receipt_changed | 접수 상태 변화 알림 여부 | V.BOOL | 1 |
| 심사 상태 변화 알림 여부 | F.MONITOR_ALERT_RULE.review_changed | 심사 상태 변화 알림 여부 | V.BOOL | 1 |
| 공개 상태 변화 알림 여부 | F.MONITOR_ALERT_RULE.publication_changed | 공개 상태 변화 알림 여부 | V.BOOL | 1 |
| 모집 가능 변화 알림 여부 | F.MONITOR_ALERT_RULE.recruitment_changed | 모집 가능 변화 알림 여부 | V.BOOL | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 자동 조회 범위값

`VAL.MONITOR_READ_SCOPE` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

정확 관리 공고와 연결된 신청에 한정된 읽기 차원 범위. 타인·임의 수강생·쓰기 권한은 포함하지 않음.

식별/귀속: monitor/config version+scope slot

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 관리 공고 참조 | F.MONITOR_READ_SCOPE.target | 정확 관리 공고 | VAL.EXTERNAL_TARGET_REF | 1 |
| 읽기 범위 종류 | F.MONITOR_READ_SCOPE.dimension | 관리 공고 상태 또는 연결 신청 | E.MONITOR_READ_DIMENSION | 1 |
| 허용 읽기 범위 | F.MONITOR_READ_SCOPE.scope | 최소 필요 데이터 범위 | V.AUTHORITY_SCOPE | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 학생 자체 계정·상담·신청 처리·결제 기능 아님
- 공식 식별·읽기 허용 및 최소 보존 근거 미확인

### 자동 조회 대상 차원

`E.MONITOR_READ_DIMENSION` · ENUM

조건부 2차 목표에 한정된 읽기 범위.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 관리 공고 상태 | E.MONITOR_READ_DIMENSION.MANAGED_LISTING_STATE | 관리 공고 상태 |
| 관리 공고에 연결된 수강 신청 | E.MONITOR_READ_DIMENSION.LINKED_APPLICATIONS | 관리 공고에 연결된 수강 신청 |

### 자동 조회 설정

`OBJ.MONITOR` · ENTITY · P2_CONDITIONAL_NOT_ACTIVATED

정확 관리 대상에 대한 조건부 반복 읽기 설정 후보. 개별 조회 실행 및 인증 유지 승인과 구별. 1차 미채택.

식별/귀속: owner+monitor_id+config_version

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.MONITOR.id | 정확 객체 식별값 | V.ID.MONITOR | 1 |
| 계정 | F.MONITOR.owner | 계정 | OBJ.ACCOUNT | 1 |
| 방식 | F.MONITOR.method | 방식 | E.MONITOR_METHOD | 1 |
| 시작 | F.MONITOR.starts_at | 시작 | V.TIME | 1 |
| 종료 | F.MONITOR.ends_at | 종료 | V.TIME | 1 |
| 주기 | F.MONITOR.interval | 주기 | V.SECONDS | 1 |
| 채널 | F.MONITOR.channel | 채널 | V.ALERT_CHANNEL | 0..1 |
| 수신자 | F.MONITOR.destination | 수신자 | V.ALERT_DESTINATION | 0..1 |
| 버전 | F.MONITOR.version | 버전 | V.VERSION | 1 |
| 자동 조회 범위 | F.MONITOR.scope | 정확 허용 읽기 차원 | VAL.MONITOR_READ_SCOPE | 1 |
| 외부 필드 규격 | F.MONITOR.rules | 최소 필요 허용 필드 | VAL.NATIVE_FIELD_SPEC | 0..n |
| 알림 조건값 | F.MONITOR.alert_rule | 조건부 알림 규칙 | RULE.MONITOR_ALERT_RULE | 0..1 |
| 인증 유지 승인 기록 | F.MONITOR.retention_approval | 로그인 기반 유지가 별도 허용될 경우 | OBJ.RETENTION_APPROVAL | 0..1 |

상태: ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE

- 기능 채택 및 공식 읽기/인증 유지 허용 전 실행하지 않음
- 설정 버전과 실행 발생 분리

### 인증 유지 승인 기록

`OBJ.RETENTION_APPROVAL` · RECORD · P2_CONDITIONAL_NOT_ACTIVATED

정확 목적·외부 계정·설정 버전·기간·범위에 대한 조건부 인증 유지 선택의 고정 기록. 외부 정책 허용 및 세션 유효성 자체와 별개.

식별/귀속: approval_id+owner+exact monitor version/scope/time

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 인증 유지 승인 식별값 | F.RETENTION_APPROVAL.id | 정확 승인 기록 | V.ID.RETENTION_APPROVAL | 1 |
| 승인 계정 | F.RETENTION_APPROVAL.owner | 정확 소유 계정 | OBJ.ACCOUNT | 1 |
| 승인 주체 | F.RETENTION_APPROVAL.actor | 실제 행위자 | V.ACTOR_REF | 1 |
| 자동 조회 설정 | F.RETENTION_APPROVAL.monitor | 정확 설정 버전 | OBJ.MONITOR | 1 |
| 외부 계정 참조 | F.RETENTION_APPROVAL.account | 정확 외부 계정 | VAL.EXTERNAL_ACCOUNT_REF | 1 |
| 승인 범위 | F.RETENTION_APPROVAL.scope | 읽기 목적에 한정 | VAL.MONITOR_READ_SCOPE | 1 |
| 승인 결정값 | F.RETENTION_APPROVAL.decision | 승인/거절 | E.CHOICE | 1 |
| 유지 승인 종료 시각 | F.RETENTION_APPROVAL.until | 정확 기간 종료 | V.TIME | 1 |
| 결정 시각 | F.RETENTION_APPROVAL.at | 승인 시각 | V.TIME | 1 |

상태: 기록 내용 불변; 처리 및 현재 적용/보존은 별도

- 외부 실제 허용·최소 권한·철회·격리·폐기 근거 별도 필요

### 인증 유지 승인

`OBJ.RETENTION_APPROVAL/RETENTION` · VARIANT · P2_CONDITIONAL_NOT_ACTIVATED

조건부 인증 유지 범위를 대상으로 하는 승인 기록.

식별/귀속: OBJ.RETENTION_APPROVAL의 정확 식별·귀속 규칙 상속

상태: 기록 내용 불변; 처리 및 현재 적용/보존은 별도

### 자동 조회 실행 발생

`CTX.MONITOR_RUN` · OCCURRENCE · P2_CONDITIONAL_NOT_ACTIVATED

정확 조건부 설정 버전에서 개별 읽기/관측을 수행하는 발생 후보. 설정 자체 상태와 구별.

식별/귀속: monitor_id+config_version+run_id

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 자동 조회 설정 | F.MONITOR_RUN.monitor | 정확 설정 버전 | OBJ.MONITOR | 1 |
| 실행 요청 키 | F.MONITOR_RUN.id | 개별 실행 | V.REQUEST_KEY | 1 |
| 실행 세대 | F.MONITOR_RUN.generation | 정확 실행 세대 | V.GENERATION | 1 |
| 외부 조회 발생 | F.MONITOR_RUN.reads | 정확 허용 조회 | CTX.READ_REQUEST | 0..n |
| 외부 관측 기록 | F.MONITOR_RUN.observations | 독립 관측 근거 | OBJ.OBSERVATION | 0..n |

상태: ST.MONITOR_RUN_LIFECYCLE_CANDIDATE

- 설정 실행 상태·결과·관측 구별
- 자동 실행 활성화 금지

### 외부 신청 최소 관측값

`VAL.APPLICATION_OBSERVED_FIELDS` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

관리 공고에 공식 연결된 신청의 최소 식별·상태·시각 후보. 실제 허용/보존 범위 미채택.

식별/귀속: exact application ref+observation dimension

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 외부 신청 참조 | F.APPLICATION_OBSERVED_FIELDS.application | 정확 공고에 연결된 신청 식별 | VAL.EXTERNAL_TARGET_REF/VARIABLE/APPLICATION/MANAGED_LISTING | 1 |
| 신청 상태 관측값 | F.APPLICATION_OBSERVED_FIELDS.status | 공식 허용 상태 표현 후보; 코드 미확정 | V.TEXT | 0..1 |
| 관측 시각 | F.APPLICATION_OBSERVED_FIELDS.at | 관측 시점 | V.TIME | 1 |
| 관측 근거 | F.APPLICATION_OBSERVED_FIELDS.evidence | 공식 식별/관계/허용 근거 | OBJ.EVIDENCE | 0..n |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 외부 관측 차이값

`VAL.OBS_CHANGE` · COMPOSITE_VALUE

동일 외부 대상의 이전/새 유효 관측에서 비교 가능한 차원들의 차이를 표현한 값. 상태 자체 및 효과 판정 아님.

식별/귀속: exact comparable before/after observations+dimension scope

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 이전 관측 | F.OBS_CHANGE.before | 이전 관측 | OBJ.OBSERVATION | 1 |
| 새 관측 | F.OBS_CHANGE.after | 새 관측 | OBJ.OBSERVATION | 1 |
| 접수 변화 | F.OBS_CHANGE.receipt_changed | 접수 변화 | V.BOOL | 1 |
| 심사 변화 | F.OBS_CHANGE.review_changed | 심사 변화 | V.BOOL | 1 |
| 공개 변화 | F.OBS_CHANGE.publication_changed | 공개 변화 | V.BOOL | 1 |
| 모집 변화 | F.OBS_CHANGE.recruitment_changed | 모집 변화 | V.BOOL | 1 |
| 비교 시각 | F.OBS_CHANGE.at | 비교 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 동일 대상 및 비교 가능 차원 근거 필요
- 불명이나 조회 실패를 실제 변화로 추정 금지

### 자동 조회 알림 전달값

`VAL.MONITOR_ALERT_DATA` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

조건부 조회에서 정확 관측 변화에 대해 알림을 전달한 결과값. 조회·관측 변화 판정 자체와 별개.

식별/귀속: monitor/version+delivery key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 설정 | F.MONITOR_ALERT_DATA.monitor | 설정 | OBJ.MONITOR | 1 |
| 관측 변화 | F.MONITOR_ALERT_DATA.change | 관측 변화 | VAL.OBS_CHANGE | 1 |
| 채널 | F.MONITOR_ALERT_DATA.channel | 채널 | V.ALERT_CHANNEL | 1 |
| 시각 | F.MONITOR_ALERT_DATA.at | 시각 | V.TIME | 1 |
| 알림 전달 결과 구분 | F.MONITOR_ALERT_DATA.result | 전달 결과 | E.DELIVERY_OUTCOME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 자동 조회 종료 정리값

`VAL.MONITOR_CLEANUP_DATA` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

정확 조건부 설정에서 추가 조회 차단 및 인증·세션 자원 정리 확인을 표현하는 값.

식별/귀속: monitor/version+cleanup key

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 설정 | F.MONITOR_CLEANUP_DATA.monitor | 설정 | OBJ.MONITOR | 1 |
| 종료 확인 | F.MONITOR_CLEANUP_DATA.stopped | 종료 확인 | E.CHECK | 1 |
| 접근 차단 확인 | F.MONITOR_CLEANUP_DATA.access_blocked | 접근 차단 확인 | E.CHECK | 1 |
| 폐기 확인 | F.MONITOR_CLEANUP_DATA.discarded | 폐기 확인 | E.CHECK | 1 |
| 근거 | F.MONITOR_CLEANUP_DATA.evidence | 근거 | OBJ.EVIDENCE | 0..n |
| 시각 | F.MONITOR_CLEANUP_DATA.at | 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 설정 종료·접근 차단·폐기 확인을 별도로 기록

### 작업 공간 관리 상태

`ST.WORKSPACE_LIFECYCLE` · STATE_AXIS · HOLD_NOT_ADOPTED

별도 기능 채택 전 실행/상태 저장 없음.

식별/귀속: 정확 귀속 인스턴스에 해당하는 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 관리 중 | ST.WORKSPACE_LIFECYCLE.MANAGED | 별도 채택된 작업 공간 관리 중 |
| 관리 종료 | ST.WORKSPACE_LIFECYCLE.RETIRED | 해당 작업 공간 관리 종료 |

| 이전 | 다음 | 조건 |
| --- | --- | --- |
| MANAGED | RETIRED | 조건부 작업 공간 관리 종료 |

- 별도 기능 채택 전 실행/상태 저장 없음.

### 작업 공간

`OBJ.WORKSPACE` · ENTITY · HOLD_NOT_ADOPTED

별도 작업 공간 관리 기능을 채택하는 경우의 관리 단위 후보. 1차 범위에서 추가 독립 관리가 필요하다고 확정되지 않음.

식별/귀속: owner+workspace_id

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.WORKSPACE.id | 정확 객체 식별값 | V.ID.WORKSPACE | 1 |
| 소유 계정 | F.WORKSPACE.owner | 소유 계정 | OBJ.ACCOUNT | 1 |
| 표시명 | F.WORKSPACE.name | 표시명 | V.WORKSPACE_NAME | 1 |
| 작업 공간 관리 상태 | F.WORKSPACE.state | 조건부 관리 수명 | ST.WORKSPACE_LIFECYCLE | 1 |

상태: ST.WORKSPACE_LIFECYCLE

### 가입 신청 정보

`VAL.SIGNUP_INPUT` · COMPOSITE_VALUE · CONDITIONAL

계정 생성 전 가입 접속·인증 방식·약관 결정의 입력값. 가입 완료나 계정 참조가 필수 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 가입 접속 문맥 | F.SIGNUP_INPUT.visit | 가입 접속 문맥 | CTX.VISIT | 1 |
| 인증 방식 | F.SIGNUP_INPUT.method | 인증 방식 | E.AUTH_METHOD | 1 |
| 약관 결정 | F.SIGNUP_INPUT.terms | 약관 결정 | VAL.TERMS_DECISION_DATA | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 서비스 일회 인증 입력값

`VAL.SERVICE_OTP_CREDENTIAL` · COMPOSITE_VALUE · CONDITIONAL

조건부 자체 일회 인증의 정확 challenge 및 코드; 원문 비밀은 임시 처리 후 폐기.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 도전값 | F.SERVICE_OTP_CREDENTIAL.challenge | 도전값 | V.CHALLENGE | 1 |
| 일회 코드 | F.SERVICE_OTP_CREDENTIAL.code | 일회 코드 | V.OTP | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 비밀 원문 영구 보존·로그·URL 노출 금지

### 연계 인증 응답값

`VAL.FEDERATED_CREDENTIAL` · COMPOSITE_VALUE · CONDITIONAL

조건부 공식 공급자 응답의 정확 증명값; 내부 인증 성공 판정 별도.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 제공자 | F.FEDERATED_CREDENTIAL.provider | 제공자 | V.AUTH_PROVIDER_KEY | 1 |
| 인증 증명 | F.FEDERATED_CREDENTIAL.assertion | 인증 증명 | V.ASSERTION | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 비밀 원문 영구 보존·로그·URL 노출 금지

### 외부 공식 화면 로그인 입력값

`VAL.EXTERNAL_PASSWORD_CREDENTIAL` · COMPOSITE_VALUE · OFFICIAL_DIRECT_ONLY_BLOCKED_EXTERNAL

사용자가 외부 공식 화면에 직접 제공하는 비밀번호 입력값. 찾아you 서비스 수집·보존·로그 대상 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 외부 아이디 | F.EXTERNAL_PASSWORD_CREDENTIAL.login_name | 외부 아이디 | V.EXTERNAL_LOGIN_NAME | 1 |
| 외부 비밀번호 | F.EXTERNAL_PASSWORD_CREDENTIAL.password | 외부 비밀번호 | V.EXTERNAL_PASSWORD | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 비밀 원문 영구 보존·로그·URL 노출 금지
- 사용자 공식 화면에서만 제공; 서비스의 수집 금지

### 외부 공식 화면 일회 인증 입력값

`VAL.EXTERNAL_OTP_CREDENTIAL` · COMPOSITE_VALUE · OFFICIAL_DIRECT_ONLY_BLOCKED_EXTERNAL

사용자가 외부 공식 화면에서 직접 제공하는 일회 코드 입력값. 서비스의 수집·보존 대상 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 외부 도전값 | F.EXTERNAL_OTP_CREDENTIAL.challenge | 외부 도전값 | V.EXTERNAL_CHALLENGE | 1 |
| 외부 일회 인증 코드 | F.EXTERNAL_OTP_CREDENTIAL.code | 외부 일회 인증 코드 | V.EXTERNAL_OTP | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 비밀 원문 영구 보존·로그·URL 노출 금지
- 사용자 공식 화면에서만 제공; 서비스의 수집 금지

### 외부 공식 인증 제출 자료값

`VAL.EXTERNAL_VERIFICATION_DOCUMENT` · COMPOSITE_VALUE · OFFICIAL_DIRECT_ONLY_BLOCKED_EXTERNAL

외부 공식 경로에서 사용자 직접 제출하는 자격 확인 자료값. 서비스의 자격증명 파일 수집·보존 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 공식 제출 파일 | F.EXTERNAL_VERIFICATION_DOCUMENT.file | 공식 제출 파일 | VAL.FILE_CONTENT | 1 |
| 정확 선행 인증 규칙 | F.EXTERNAL_VERIFICATION_DOCUMENT.rule | 정확 선행 인증 규칙 | RULE.RULE | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

- 비밀 원문 영구 보존·로그·URL 노출 금지
- 사용자 공식 화면에서만 제공; 서비스의 수집 금지

### 가격 환산 결과값

`VAL.PRICE_CONVERSION` · COMPOSITE_VALUE

정확 원 가격·환산 가격·회차/시간 근거·환산 규칙의 조합. 새 가격의 사용자 승인 및 적용 별도.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 변환 전 | F.PRICE_CONVERSION.source | 변환 전 | VAL.PRICE | 1 |
| 변환 후 | F.PRICE_CONVERSION.converted | 변환 후 | VAL.PRICE | 1 |
| 회당 시간 | F.PRICE_CONVERSION.session_minutes | 회당 시간 | V.MINUTES | 0..1 |
| 총 회차 | F.PRICE_CONVERSION.session_count | 총 회차 | V.POS_COUNT | 0..1 |
| 환산 규칙 | F.PRICE_CONVERSION.rule | 환산 규칙 | RULE.RULE | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 외부 정보 차이값

`VAL.DIFF` · COMPOSITE_VALUE

정확 관측 정보와 입력안 버전 사이 차이 및 공유 대상 영향. 비교 결과이며 외부 변경 효과 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 업무 | F.DIFF.job | 업무 | OBJ.JOB | 1 |
| 기존 대상 | F.DIFF.target | 기존 대상 | OBJ.TARGET_OBSERVATION | 1 |
| 입력안 | F.DIFF.input | 입력안 | OBJ.INPUT_PLAN | 1 |
| 입력안 버전 | F.DIFF.version | 입력안 버전 | V.VERSION | 1 |
| 변경 필드 | F.DIFF.fields | 변경 필드 | VAL.NATIVE_FIELD_SPEC | 0..n |
| 영향 대상 | F.DIFF.impacted | 영향 대상 | OBJ.TARGET_OBSERVATION | 0..n |
| 비교 근거 | F.DIFF.evidence | 비교 근거 | OBJ.EVIDENCE | 0..n |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 조회 검색 조건값

`VAL.SEARCH_FILTER` · COMPOSITE_VALUE

정확 조회 대상의 검색·페이지 조건값. 조회 행위와 결과 구별.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 검색어 | F.SEARCH_FILTER.query | 검색어 | V.SEARCH_QUERY | 0..1 |
| 다음 페이지 | F.SEARCH_FILTER.page | 다음 페이지 | V.PAGE_TOKEN | 0..1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 직접 수행 요건 참조값

`VAL.DIRECT_PREREQUISITE_INPUT` · COMPOSITE_VALUE

외부 공식 선행 절차의 정확 업무 및 규칙 참조. 수행/충족 증거 별도.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 업무 | F.DIRECT_PREREQUISITE_INPUT.job | 업무 | OBJ.JOB | 1 |
| 공식 요건 규칙 | F.DIRECT_PREREQUISITE_INPUT.rule | 공식 요건 규칙 | RULE.RULE | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 자동 조회 편집 내용값

`VAL.MONITOR_EDIT` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

조건부 설정 편집의 미확정 입력값; 저장된 설정·실행과 구별.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 소유 계정 | F.MONITOR_EDIT.owner | 소유 계정 | OBJ.ACCOUNT | 1 |
| 대상 | F.MONITOR_EDIT.target | 대상 | OBJ.TARGET_OBSERVATION | 0..1 |
| 조회 필드 | F.MONITOR_EDIT.fields | 조회 필드 | VAL.NATIVE_FIELD_SPEC | 0..n |
| 조회 방식 | F.MONITOR_EDIT.method | 조회 방식 | E.MONITOR_METHOD | 0..1 |
| 시작 시각 | F.MONITOR_EDIT.starts_at | 시작 시각 | V.TIME | 0..1 |
| 종료 시각 | F.MONITOR_EDIT.ends_at | 종료 시각 | V.TIME | 0..1 |
| 주기 | F.MONITOR_EDIT.interval | 주기 | V.SECONDS | 0..1 |
| 채널 | F.MONITOR_EDIT.channel | 채널 | V.ALERT_CHANNEL | 0..1 |
| 수신 대상 | F.MONITOR_EDIT.destination | 수신 대상 | V.ALERT_DESTINATION | 0..1 |
| 알림 조건 | F.MONITOR_EDIT.alert_rule | 알림 조건 | RULE.MONITOR_ALERT_RULE | 0..1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 제공 인증 방식 목록값

`VAL.AUTH_METHOD_OFFER` · COMPOSITE_VALUE

현재 채택·허용된 인증 방식과 규칙 근거를 나타내는 값. 어떤 방식의 채택을 새로 결정하지 않음.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 허용 인증 방법 | F.AUTH_METHOD_OFFER.methods | 허용 인증 방법 | E.AUTH_METHOD | 1..n |
| 방식 근거 | F.AUTH_METHOD_OFFER.rules | 방식 근거 | RULE.RULE | 1..n |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 레슨 편집 차이값

`VAL.LESSON_EDIT_DIFF` · COMPOSITE_VALUE

정확 기존 레슨·편집 기준의 변경 차이 및 영향 업무를 나타내는 값. 충돌 판정/확정 저장 별도.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 저장 레슨 | F.LESSON_EDIT_DIFF.lesson | 저장 레슨 | OBJ.LESSON | 1 |
| 편집 | F.LESSON_EDIT_DIFF.edit | 편집 | OBJ.LESSON_EDIT/EXISTING | 1 |
| 비교 기준 버전 | F.LESSON_EDIT_DIFF.base_version | 비교 기준 버전 | V.VERSION | 1 |
| 변경 필드 | F.LESSON_EDIT_DIFF.changed_fields | 변경 필드 | V.FIELD_KEY | 0..n |
| 영향 업무 | F.LESSON_EDIT_DIFF.impacted_jobs | 영향 업무 | OBJ.JOB | 0..n |
| 비교 시각 | F.LESSON_EDIT_DIFF.at | 비교 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 레슨 관리 종료 영향값

`VAL.LESSON_DELETE_IMPACT` · COMPOSITE_VALUE

정확 레슨 관리 종료가 내부 연결·업무·보존 의무에 미치는 영향 정보. 외부 삭제 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 레슨 | F.LESSON_DELETE_IMPACT.lesson | 레슨 | OBJ.LESSON | 1 |
| 영향 연결 | F.LESSON_DELETE_IMPACT.links | 영향 연결 | REL.LESSON_LINK | 0..n |
| 영향 업무 | F.LESSON_DELETE_IMPACT.jobs | 영향 업무 | OBJ.JOB | 0..n |
| 보존 제한 | F.LESSON_DELETE_IMPACT.retention | 보존 제한 | V.RETENTION_REASON | 0..1 |
| 검사 시각 | F.LESSON_DELETE_IMPACT.at | 검사 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 관리 연결 해제 영향값

`VAL.LINK_REMOVE_IMPACT` · COMPOSITE_VALUE

정확 관리 연결 제거의 관련 업무 영향 정보. 외부 대상 삭제 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 연결 | F.LINK_REMOVE_IMPACT.link | 연결 | REL.LESSON_LINK | 1 |
| 관련 업무 | F.LINK_REMOVE_IMPACT.jobs | 관련 업무 | OBJ.JOB | 0..n |
| 검사 시각 | F.LINK_REMOVE_IMPACT.at | 검사 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 보존 제한 안내값

`VAL.RETENTION_NOTICE` · COMPOSITE_VALUE

정확 보존 규칙과 대상 정보에 대한 제한 사유 안내값. 권리 처리 완료 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 보존 규칙 | F.RETENTION_NOTICE.rule | 보존 규칙 | RULE.RULE | 1 |
| 관련 정보 항목 | F.RETENTION_NOTICE.fields | 관련 정보 항목 | V.FIELD_KEY | 0..n |
| 제한 사유 | F.RETENTION_NOTICE.reason | 제한 사유 | V.RETENTION_REASON | 1 |
| 안내 시각 | F.RETENTION_NOTICE.at | 안내 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 업무 이력 조회값

`VAL.JOB_HISTORY` · COMPOSITE_VALUE

정확 업무의 승인·요청·수락·쓰기·효과 판정 조회값. 새 실행이 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 업무 | F.JOB_HISTORY.job | 업무 | OBJ.JOB | 1 |
| 승인 | F.JOB_HISTORY.approvals | 승인 | OBJ.EXEC_APPROVAL | 0..n |
| 요청 | F.JOB_HISTORY.requests | 요청 | VAL.COMMAND_REQUEST_DATA/EXECUTE | 0..n |
| 수락 | F.JOB_HISTORY.accepted | 수락 | OBJ.ACCEPTED_EXECUTION | 0..n |
| 시도 | F.JOB_HISTORY.attempts | 시도 | CTX.WRITE_ATTEMPT | 0..n |
| 효과 판정 | F.JOB_HISTORY.results | 효과 판정 | OBJ.EFFECT_RESULT | 0..n |
| 조회 시각 | F.JOB_HISTORY.at | 조회 시각 | V.TIME | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 인증 유지 위험 안내값

`VAL.MONITOR_RISK` · COMPOSITE_VALUE · P2_CONDITIONAL_NOT_ACTIVATED

조건부 인증 유지 목적·기간·규칙에 대한 위험 안내값. 실제 동의나 외부 허용 아님.

식별/귀속: 정확 요청/비교/조회/편집 소속 슬롯

| 용어 | 식별자 | 의미 | 값 타입 | 수량 |
| --- | --- | --- | --- | --- |
| 설정 | F.MONITOR_RISK.monitor | 설정 | OBJ.MONITOR | 1 |
| 유지 규칙 | F.MONITOR_RISK.rule | 유지 규칙 | RULE.RULE | 1 |
| 유지 종료 | F.MONITOR_RISK.until | 유지 종료 | V.TIME | 1 |
| 위험 안내 | F.MONITOR_RISK.notice | 위험 안내 | V.NOTICE_TEXT | 1 |

상태: 정확 소속 슬롯의 값; 독립 가변 상태 없음

### 정보 권리 종류

`E.RIGHT_KIND` · ENUM

정보 권리 종류

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 열람 | E.RIGHT_KIND.READ | 열람 |
| 정정 | E.RIGHT_KIND.CORRECT | 정정 |
| 삭제 | E.RIGHT_KIND.DELETE | 삭제 |

### 자동 조회 방식 후보

`E.MONITOR_METHOD` · ENUM

자동 조회 방식 후보

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 공개 정보 읽기 | E.MONITOR_METHOD.PUBLIC | 공개 정보 읽기 |
| 인증 유지 | E.MONITOR_METHOD.AUTHENTICATED | 인증 유지 |

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 권리 요청 대상 정보주체 제한 참조값 | V.SUBJECT_KEY | 권리 요청 대상 정보주체 제한 참조값 | opaque-id | 정확 형식 및 의미; 정책 제약 별도 |
| 개인정보 권리 요청의 고유 식별값 | V.ID.RIGHT_REQUEST | 개인정보 권리 요청의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 보존 의무와 제한 사유 | V.RETENTION_REASON | 보존 의무와 제한 사유 | unicode-text | 정확 형식 및 의미; 정책 제약 별도 |
| 정확 측정 단위 | V.UNIT | 정확 측정 단위 | nonempty-text | 정확 형식 및 의미; 정책 제약 별도 |
| 운영 지표 측정값 | V.MEASUREMENT | 운영 지표 측정값 | decimal | 정확 형식 및 의미; 정책 제약 별도 |
| 운영 지표 측정 결과의 고유 식별값 | V.ID.QUALITY_SAMPLE | 운영 지표 측정 결과의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 서비스 장애 또는 운영 기준 미달 사건의 고유 식별값 | V.ID.OPS_INCIDENT | 서비스 장애 또는 운영 기준 미달 사건의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 운영 담당자 식별값 | V.OPERATOR_KEY | 운영 담당자 식별값 | opaque-id | 정확 형식 및 의미; 정책 제약 별도 |
| 조건부 승인 수신 대상 참조 | V.ALERT_DESTINATION | 조건부 승인 수신 대상 참조 | opaque-id | 정확 형식 및 의미; 정책 제약 별도 |
| 자동 조회 설정 후보의 고유 식별값 | V.ID.MONITOR | 자동 조회 설정 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 기간 초수 | V.SECONDS | 기간 초수 | positive-integer | 정확 형식 및 의미; 정책 제약 별도 |
| 조건부 알림 채널 참조 | V.ALERT_CHANNEL | 조건부 알림 채널 참조 | opaque-id | 정확 형식 및 의미; 정책 제약 별도 |
| 조건부 인증 유지 승인의 고유 식별값 | V.ID.RETENTION_APPROVAL | 조건부 인증 유지 승인의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 작업 공간 후보의 고유 식별값 | V.ID.WORKSPACE | 작업 공간 후보의 고유 식별값 | opaque-id | 동일 유형 내 유일, 재할당 금지 |
| 별도 작업 공간 표시명 | V.WORKSPACE_NAME | 별도 작업 공간 표시명 | unicode-text | 정확 형식 및 의미; 정책 제약 별도 |
| 일회 인증 도전값 | V.CHALLENGE | 일회 인증 도전값 | secret-opaque | 정확 형식 및 의미; 정책 제약 별도 |
| 공식 일회 인증 코드; 외부 코드 서비스 수집 금지 | V.OTP | 공식 일회 인증 코드; 외부 코드 서비스 수집 금지 | secret-text | 정확 형식 및 의미; 정책 제약 별도 |
| 공식 인증 응답 증명 | V.ASSERTION | 공식 인증 응답 증명 | secret-opaque | 정확 형식 및 의미; 정책 제약 별도 |
| 외부 공식 로그인 아이디; 찾아you 전달 금지 | V.EXTERNAL_LOGIN_NAME | 외부 공식 로그인 아이디; 찾아you 전달 금지 | nonempty-text | 정확 형식 및 의미; 정책 제약 별도 |
| 외부 공식 로그인 비밀번호; 찾아you 수집·저장·로그 금지 | V.EXTERNAL_PASSWORD | 외부 공식 로그인 비밀번호; 찾아you 수집·저장·로그 금지 | secret-text | 정확 형식 및 의미; 정책 제약 별도 |
| 외부 공식 추가 인증 도전값 | V.EXTERNAL_CHALLENGE | 외부 공식 추가 인증 도전값 | secret-opaque | 공식 외부 인증 문맥 한정 |
| 외부 공식 추가 인증용 일회 코드 | V.EXTERNAL_OTP | 외부 공식 추가 인증용 일회 코드 | secret-text | 외부 공식 화면에서만 입력; 찾아you 수집·저장·로그 금지 |
| 정확 조회 대상에 적용하는 검색 조건 | V.SEARCH_QUERY | 정확 조회 대상에 적용하는 검색 조건 | unicode-text | 정확 형식 및 의미; 정책 제약 별도 |
| 동일 조회의 다음 페이지 증표 | V.PAGE_TOKEN | 동일 조회의 다음 페이지 증표 | opaque-text | 정확 형식 및 의미; 정책 제약 별도 |

## 검증 결과

| 검증 | 판정 | 근거 |
| --- | --- | --- |
| 누적 식별자 유일 | PASS | 535개 정의 |
| 누적 구성 필드 식별자 유일 | PASS | 850개 필드 |
| 한글 표제 및 의미 존재 | PASS | 신규 전수 |
| 권리 요청 기록과 처리 상태 분리 | PASS | 계정 보유 필수 아님 |
| 계정 없는 권리 요청 | PASS | 정확 자격/권한 검증은 별도 |
| P2 활성화 금지 | PASS | P2 정책 및 공식 근거 미확정 |
| P2 설정/실행 상태 임의 확정 금지 | PASS | 미정 축 명시 |
| 운영 사건과 알림 전달 구별 | PASS | 알림 전달 성공이 사건 종료 아님 |
| 외부 공식 자격정보 직접 제공 한정 | PASS | 공식 화면 직접 입력; 실제 외부 실행 금지 |
| 직접 참조 누락 공개 | PASS | 수록 범위 내 없음 |

미정의 직접 참조: 없음
