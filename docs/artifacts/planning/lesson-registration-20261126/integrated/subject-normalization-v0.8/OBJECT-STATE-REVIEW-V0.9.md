# 객체 상태 정규화 V0.9 — R01 검토 확정안

- 기준: [e3d80a0](https://github.com/ik-e/chaja-you/commit/e3d80a062cf82da3c18a23e1fabc4782e0c3bd78) · OBJECT-STATE-NORMALIZATION-V0.8
- 판정: 사용자 검토 대기. 원본·DB·구현·외부 실행 권한 변경 없음.
- 기존 객체 155개 전체 매핑, 논리 문맥 8개, 기존 49개 개념 보존 + 11개 분리/보완 = 60개 상태 및 관련 개념, 221개 허용 코드.
- 자체 상태 객체 33개 / 자체 상태 없는 객체 122개. 분류·전이 코드 참조 검사: PASS.

## 1. 원칙
- 객체 상태는 동일 identity의 제어/수명 변화에만 귀속한다. 객체 부재는 상태값이 아니다.
- 자체 상태, 파생 판정, 불변 결정/관측/검사 값, 변경 명령값, 다른 객체 상태의 참조를 구별. 파생값 중복 정본 금지.
- 정확한 owner/대상/버전/시점/목적의 키 없이는 상태를 부여하지 않는다. 값 0/false/빈 목록/미입력/명시 제거 및 미관측은 서로 다르다.
- 모든 상태축과 허용값은 닫힌 집합으로 정의. 실제 전이 조건은 허용 규칙에 해당할 때만 실행, 사용자 승인 및 P04/P05 검증 전 구현 허용 아님.
- 자체 상태가 없는 객체는 관계 또는 파생값을 참조할 수 있음. 불변 기록 정정은 새 기록/버전, 현재 투영은 정본 근거에서 계산.
- 정상·오류 상태를 독립으로 구분: 실패 확정과 결과 불명은 절대로 동일 상태가 아니다.
- 외부 고유 상태값은 정확 플랫폼·객체·차원 공식 근거 필요. 25개 외부 후보에 일괄 상태 부여 금지.
- 조건부 기능 채택·자동 모니터링·장기 외부 인증 저장·DB 테이블 추가 없음.

## 2. 주요 정규화 결정
| 구분 | 결정 |
|---|---|
| 준비 | ST.PREPARATION은 기존 호환 투영으로만 유지. 준비 처리 단계, 대상 처분, 준비 충족, 기준 버전, 수락 관계로 분리. |
| 승인 | 결정 E.CHOICE는 불변, 철회는 수락 전 독립 상태, 적용 가능성은 파생. 동결은 정확 수락 관계. |
| 연결/문제 | 관계 상태는 정확 현재 관계에서 파생, 문제 해결은 판정 기록의 현재 투영. 동일 상태 중복 저장 금지. |
| 조회/추출/수신 | 별도 요청 문맥으로 정확 ID를 부여; 결과·자료·편집과 분리. |
| 외부 인증 | 직접 인증 시도, 업무 접근 문맥, 일회 뷰어 증표, 세션 수명, 만료, 권한, 폐기 확인 분리. |
| 효과 충돌 | 활성 쓰기 예약, 효과 불명, 증거 분쟁을 분리하고 정확 겹치는 영역으로 차단. |
| 결정·관측 | 필드 변경 의도와 결정/관측값은 자체 상태가 아님. 미결정/미관측은 기록 부재의 투영. |
| 조건부 | 모니터/보존 승인/워크스페이스 및 자체 인증 방식은 조건부로 유지; 기본 기능 추가 없음. |

## 3. 개념별 소유 대상과 모든 허용값
자체 상태와 논리 문맥 상태만 전이 정본이 될 수 있다. 나머지는 관계, 기록, 결정, 관측 또는 계산 결과로 연결한다. `UNKNOWN`은 실제 실패가 아니다.

### 자체 상태 (20)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.VISIT_LIFECYCLE` 접속 문맥 수명 | O.VISIT / 접속 문맥 한 건 | `OPEN` 현재 종료되지 않은 접속 문맥; `CLOSED` 종료·만료된 접속 문맥 | 인증 결과 및 자연인 동일성과 별개; 종료된 문맥 재개 금지. |
| `ST.ACCOUNT_LIFECYCLE` 서비스 계정 존속 | O.ACCOUNT / 서비스 계정 하나 | `OPEN` 관리 중인 계정; `DELETION_PENDING` 계정 종료/삭제 권리 요청 처리 중; `CLOSED` 서비스 계정 사용 종료 | 접근 제한 여부는 별도; CLOSED가 물리 삭제 완료를 의미하지 않음; 계정 ID 재할당 금지. |
| `ST.ACCOUNT_ACCESS_POLICY` 계정 접근 제한 | O.ACCOUNT / 서비스 계정 하나 | `ENABLED` 계정 자체에 별도 접근 잠금 없음; `LOCKED` 계정 정책에 의해 접근 잠금 | 계정이 ENABLED여도 인증·대상 권한이 필요; 종료/삭제 처리 제한은 별도 결합. CLOSED에 접근 허용 금지. |
| `ST.CREDENTIAL_BINDING` 인증 수단 연결 유효성 | O.PASSWORD_BINDING \| O.PROVIDER_BINDING / 공식 검증된 계정-인증 수단 연결 하나 | `BOUND` 채택된 방식의 유효 연결; `REVOKED` 연결 무효화 또는 교체 | 인증 방식 미채택 상태; 비밀번호 원문 저장 금지. 교체 시 새 유효 연결, 기존 연결 재사용 금지. |
| `ST.AUTH_ATTEMPT_PHASE` 인증 시도 처리 단계 | O.AUTH_ATTEMPT \| O.EXTERNAL_AUTH / 서비스 인증 시도 또는 업무용 외부 인증 시도 하나 | `STARTED` 정확 인증 시도 시작; `CHALLENGE_REQUIRED` 공식 추가 인증 입력 필요; `VERIFIED` 정확 시도의 인증 성공 검증; `REJECTED` 인증 실패 확정; `CANCELED` 해당 인증 시도의 취소 확인; `EXPIRED` 시도 만료 확인 | 차자유가 관리하는 정확 인증 시도 단계. 외부 공급자의 실제 상태는 공식 근거 관측으로만 판정. VERIFIED는 인증 확인이며 업무 접근 승인과 다름. 외부 비밀번호·OTP·본인인증 자료를 차자유가 수집·저장하지 않는다. UNKNOWN은 C.RESULT_CHECK 또는 관측에만 귀속. |
| `ST.SESSION_GRANT` 세션 접근 부여 상태 | O.SESSION \| O.EXTERNAL_SESSION / 서비스 또는 외부 업무용 세션 하나 | `ISSUED` 정확 인증 문맥에 세션 발급; `BLOCKED` 해당 세션의 새 접근 차단 | 발급 자체가 모든 권한을 의미하지 않음. 외부 업무는 owner·계정·job·generation·만료·허용 범위 필요; 차단 세션 재활성화 금지. |
| `ST.LESSON_MANAGEMENT` 저장 레슨 관리 상태 | O.LESSON / 저장 레슨 lineage 하나 | `MANAGED` 현재 서비스가 관리하는 저장 레슨; `RETIRED` 서비스의 해당 레슨 관리 종료 | 저장 전 O.LESSON 인스턴스 없음; RETIRED는 외부 공고 삭제/물리 삭제/과거 원본 보존을 의미하지 않음. |
| `ST.EDIT_LIFECYCLE` 편집 문맥 수명 | O.NEW_EDIT \| O.EXISTING_EDIT \| O.INPUT_EDIT / 신규 레슨·기존 레슨·입력안 편집 한 건 | `OPEN` 편집값 변경 가능 문맥; `SAVED` 해당 편집의 정확 저장/반영 결과가 성공으로 확인됨; `DISCARDED` 미반영 편집을 명시 폐기 | SAVED는 내부 명령 정본 COMMITTED 또는 정확 입력안 반영 버전의 확인 근거 필요. 호출자 인지 상태와 독립. 저장 요청 처리 중/결과 불명일 때 폐기 또는 새 키 재요청 금지; 동일 키 확인 우선. 화면 이탈은 전이 아님. |
| `ST.MATERIAL_RETENTION` 자료 보존 상태 | O.MATERIAL_* / 서비스가 수신한 개별 자료 하나 | `RETAINED` 서비스 내 자료 관리·보존 중; `REMOVED` 정확 자료의 내부 제거가 확인됨 | 사용 관계 존재/권리/보존 제한과 별개. REMOVED는 외부 공개물 삭제를 의미하지 않음; 실제 폐기 근거 필요. 삭제 이력 영구 보존을 강제하지 않음. |
| `ST.SELECTION_LIFECYCLE` 업무 범위 선택 문맥 | O.SELECTION / 정확 레슨·플랫폼·대상·업무 종류 선택 하나 | `OPEN` 수락 전 선택·대상 확정 가능; `REMOVED` 수락 전 선택 관계 해제; `FROZEN` 수락된 업무에 연결되어 범위 변경 금지 | 선택에서 제거와 준비된 업무 보류/제외를 구분; 수락 후 범위 변경 금지. |
| `ST.COMMAND_COMMIT` 내부 명령의 처리 정본 | O.SAVE_NEW_REQUEST \| O.SAVE_EXISTING_REQUEST \| O.LINK_REQUEST \| O.EXEC_REQUEST \| O.OPS_INQUIRY / owner·명령 종류·동일 요청 ID/멱등 키·정규 입력 하나 | `RECEIVED` 정확 요청이 수신 기록됨; `PROCESSING` 해당 요청 검증/처리 진행 중; `COMMITTED` 그 명령의 정해진 내부 효과와 결과 기록이 확정됨; `REJECTED` 해당 명령이 거절됨; 효과/수락 없음 확인; `NO_COMMIT_PROVEN` 미반영 및 지연 반영 불가가 확인되고 동일 키가 봉쇄됨 | 수신 전 요청 기록 부재는 객체 부재, 실패가 아님. 실행 요청 COMMITTED는 수락 기록 생성까지이지 외부 효과 성공이 아님. UNKNOWN/DONE은 실제 커밋 상태가 아님. |
| `ST.WORK_LIFECYCLE` 수락 대상 업무 수명 | O.JOB 수락·실행 축 / 정확 독립 대상별 업무 O.JOB | `NOT_ACCEPTED` 아직 수락되지 않음; `ACCEPTED` 승인된 범위로 수락됨; `RUNNING` 업무 진행 중; 시도/조회/검증 포함; `FENCING` 오류·권한 상실 등으로 새 접근 차단 및 안전 정리 중; `ENDED` 더 이상 해당 수락 업무를 실행하지 않음 | 종료와 성공을 분리. 사용자 일반 중단 버튼/실행 후 되돌림 없음. 종료된 업무 재개 금지; 별도 후속 업무 필요. |
| `ST.WRITE_ATTEMPT_PHASE` 외부 쓰기 시도 수명 | O.WRITE_ATTEMPT / 정확 수락 업무·개별 목표·시도 ID 하나 | `RESERVED` 외부 효과 전 정확 시도 기록/예약; `IN_FLIGHT` 외부 쓰기 호출 또는 처리 시도 진행 중; `ENDED` 해당 시도에서 새 외부 쓰기를 하지 않음 | 시도 기록과 외부 실제 반영 구분; 전송/반영 불명은 효과 판정 축에서 관리. ENDED라도 효과 불명 가능. |
| `ST.RIGHT_REQUEST_PHASE` 권리 요청 처리 단계 | O.RIGHT_REQUEST / 정확 권리 행사 요청 하나 | `RECEIVED` 권리 요청 접수; `VERIFYING` 본인/대리 관계 및 범위 검증 중; `PROCESSING` 검증된 범위의 권리 처리 중; `CLOSED` 해당 요청 처리 종료 | 계정 보유 전제 없음. 처리 단계와 권리 행사 결과·호출자 인지 분리. |
| `ST.INCIDENT_LIFECYCLE` 운영 사건 대응 상태 | O.OPS_INCIDENT / 정확 운영 기준 미달 사건 하나 | `OPEN` 운영 사건 발생 및 종료 미확인; `CLOSED` 정확 조치·종료 근거 확인 | 단순 담당자 응답은 종료 아님. closed_at은 근거 확인 후 설정. 운영 담당 역할 및 권한 별도. |
| `ST.MONITOR_LIFECYCLE` 조건부 자동 조회 설정 상태 | O.MONITOR / 조건부 모니터 설정 한 건 | `DRAFT` 채택된 경우 실행 전 설정; `RUNNING` 별도 채택/승인 후 조회 실행 중; `BLOCKED` 새 조회 실행 차단; `STOPPED` 해당 설정의 자동 조회 종료 | 기본 서비스 범위 자동 모니터링 미채택. 인증 유지/로그인 기반 자동 모니터링은 기본 제외; 외부 실행 허용 없음. 결과 인지 및 정리 확인 별도. |
| `ST.WORKSPACE_LIFECYCLE` 조건부 작업 공간 관리 상태 | O.WORKSPACE / 조건부 작업 공간 하나 | `MANAGED` 별도 채택된 작업 공간 관리 중; `RETIRED` 해당 작업 공간 관리 종료 | 별도 기능 채택 전 실행/상태 저장 없음. |
| `ST.PREP_PHASE` 준비 처리 단계 | O.JOB의 정확 준비 세대 / job_id + preparation_revision | `UNPREPARED` 해당 준비 세대 처리 전; `PREPARING` 변환·검사·보완 처리 중; `ASSESSED` 해당 세대의 준비 검사 결과 기록 완료 | 재처리/입력 변경은 새 준비 세대. ASSESSED는 READY나 수락 허가와 동일하지 않음. |
| `ST.PREP_DISPOSITION` 준비 대상 처분 | O.JOB의 정확 준비 세대 / job_id + preparation_revision | `INCLUDED` 이번 준비/수락 검토 대상에 포함; `HELD` 정확 대상/영향 영역 보류; `EXCLUDED` 이번 준비 세대에서 제외 | 보류는 정확 영향 영역만 제한. HELD 해제는 재검증 후 INCLUDED. EXCLUDED 후 추가 등록은 새 준비 세대/업무. 수락 뒤 처분 변경 금지. |
| `ST.APPROVAL_WITHDRAWAL` 수락 전 승인 철회 | O.INFO_APPROVAL \| O.EXEC_APPROVAL \| O.RETENTION_APPROVAL의 ACCEPT 결정 / approval_id + 승인 범위 | `NOT_WITHDRAWN` 정확 승인에 철회 기록 없음; `WITHDRAWN` 수락 전 정확 승인 철회가 확인됨 | ACCEPT 결정에만 적용. REJECT에는 미적용. 정보/실행 승인 수락 후 철회 전이 금지; 이후 권한 상실은 새 접근 차단으로 처리. 조건부 보존 승인 철회는 향후 접근 차단 및 정리 의무로 연결. |

### 문맥 상태 (6)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.KNOWLEDGE` 결과 인지 상태 | C.RESULT_CHECK / 호출자/관측 주체 + 정확 대상 ID/버전/요청 키 + 질문 + 확인 세대 | `NOT_CHECKED` 아직 해당 결과 확인을 시작하지 않음; `WAITING` 확인 요청 중; `UNKNOWN` 확인했으나 정확 결과를 확정할 수 없음; `KNOWN` 정확 결과와 그 근거가 확인됨 | NOT_CHECKED는 확인 시작 전의 투영, WAITING은 해당 확인 요청 중, UNKNOWN은 확인 근거 부족, KNOWN은 성공·실패 어느 쪽이든 정확 결과 근거 확보. 새 확인은 새 세대; 이미 확정된 결과 이력을 변경하지 않는다. |
| `ST.READ_REQUEST_PHASE` 외부 조회 요청 수명 | C.READ_REQUEST / 정확 대상·목적·조회 요청 ID 하나 | `PENDING` 정확 조회 요청 처리 중; `OBSERVED` 해당 요청의 유효 관측 확보; `UNAVAILABLE` 조회 불가/실패 종료 | 정확 조회 요청이 생성된 뒤 PENDING. OBSERVED는 해당 요청에 요구된 정확 관측의 확보 확인. UNAVAILABLE는 조회 종료/실패로 근거 확보 불충분; 일부 유효 관측값은 별도 보존. 재조회는 새 ID. 실제 외부 상태 전이 아님. |
| `ST.EXTRACTION_PHASE` 자료 정보 추출 처리 단계 | C.EXTRACTION_RUN / owner + edit_id + edit_revision + material_revision_set + extraction_request_id | `RECEIVED` 정확 추출 요청 수신; `RUNNING` 해당 요청의 추출 수행 중; `COMPLETED` 정확 후보 집합(0개 가능) 생성 종료 확인; `FAILED` 추출 종료 및 해당 요청의 성공 결과 부재 확인 | 후보 수와 추출 성공 여부는 별개. 편집/자료 기준이 바뀌면 과거 추출 결과를 변경하지 않고 VERSION_RELATION으로 적용 차단. 실행 결과 불명은 C.RESULT_CHECK. |
| `ST.MATERIAL_RECEIVE_PHASE` 자료 수신 처리 단계 | C.MATERIAL_RECEIVE / owner + 수신 요청 ID + 자료 유형 + 정확 파일/입력 digest(가능할 때) | `RECEIVING` 정확 자료 수신·저장 검증 진행; `RECEIVED` 필요 수신/형식 검증 및 자료 생성 확인; `REJECTED` 수신 실패/거절 및 해당 요청 자료 미생성 확인 | 부분 업로드/응답 유실은 수신 완료가 아님. 미확정 결과는 동일 요청 확인으로 처리; 새 자료의 ID와 첨부 관계는 별도. 외부 플랫폼 업로드는 O.WRITE_ATTEMPT의 효과로 처리. |
| `ST.EXTERNAL_ACCESS_PHASE` 업무 한정 외부 접근 문맥 | C.EXTERNAL_ACCESS / owner + job + platform + auth_attempt + generation | `HUMAN` 사용자 직접 외부 공식 인증 수행 구간; `VERIFYING` 공식 인증 완료 후 정확 계정/세대/목적/범위 확인 중; `VERIFIED` 정확 문맥과 허용 범위 검증 완료; `BLOCKED` 문맥 접근 차단 | VERIFIED도 개별 동작의 실행 허용과 다름. 잘못된 owner/account/generation, 만료, 종료, 권한 상실이면 차단. 차단 후 동일 문맥 재활성화 금지. 실제 비밀값 수집 금지. |
| `ST.VIEWER_GRANT_LIFECYCLE` 일회용 뷰어 접근 증표 수명 | C.VIEWER_GRANT / grant_id + owner + generation + purpose + expires_at | `ISSUED` 정확 owner/세대/목적에 일회 접근 증표 발급; `CONSUMED` 해당 증표 원자적 1회 사용 완료; `REVOKED` 미사용 증표 무효화 | 만료는 TIME_VALIDITY로 별도 판정. URL·로그·영구 저장에 증표 노출 금지, 메모리 전달, same-origin, owner/generation/expiry/single-use 확인. 소비 증표로 재접속 금지. 새 증표 발급은 동일 문맥 허용 조건 별도 검사. |

### 파생 판정/상태 (24)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.TIME_VALIDITY` 시간 유효성 | expires_at 또는 until에서 파생 / 만료시각을 갖는 정확 시도·세션·승인 범위와 평가 시점 | `WITHIN_LIMIT` 평가 시각이 허용 만료시각 이전; `EXPIRED` 평가 시각이 만료시각 이상 | 시간대 포함 비교; 시간 유효성이 접근·승인·인증 성공을 보장하지 않음. 갱신은 정확 새 문맥/승인으로만. |
| `ST.SESSION_ACCESS` 유효 세션 접근 판정 | 세션 부여·만료·권한 검사에서 파생 / 정확 세션과 동작·대상·시점 | `ALLOWED` 정확 동작/대상에 필요한 모든 접근 조건 충족; `DENIED` 하나 이상의 필요한 조건이 불충족; `UNKNOWN` 필요 근거 부족으로 허용 확정 불가 | UNKNOWN은 허용하지 않음; 발급/차단/폐기와 구분. 서비스 인증, 외부 인증 별개. |
| `ST.CLEANUP_KNOWLEDGE` 외부 접근 자원 폐기 확인 | 종료 조건·실제 자원 할당/폐기 근거·C.RESULT_CHECK에서 파생 / 정확 외부 업무용 세션/접근 자원 하나 | `NOT_REQUIRED` 해당 자원에 아직 종료/폐기 의무가 발생하지 않음; `PENDING` 차단·폐기 의무 발생; 완료 근거 대기; `CONFIRMED` 접근 차단과 실제 폐기 모두 검증됨; `UNKNOWN` 폐기 완료 확인에 필요한 근거 부족 | NOT_REQUIRED: 폐기 의무 미발생; PENDING: 의무 발생 후 아직 확인 중; CONFIRMED: 정확 자원 폐기와 접근 차단 모두 증명; UNKNOWN: 종료 확인 시도 후 근거 부족. 접근 차단만으로 폐기 증명 금지. 새 세션이 이전 폐기 불명을 해소하지 않는다. |
| `ST.EDIT_DIRTY` 편집 변경 여부 | 편집값 비교에서 파생 / 정확 편집 문맥과 기준 값/버전 | `UNCHANGED` 기준 내용과 같은 의미 값·관계; `CHANGED` 하나 이상의 실제 값·관계 차이; `UNKNOWN` 기준 또는 비교 근거 부족 | 신규 편집 기준은 최초 편집 초기값. 단순 입력 이벤트를 변경 확정으로 간주하지 않음. |
| `ST.FIELD_PRESENCE` 필드 값 존재 상태 | LF 및 정확 저장/편집 슬롯 / 정확 소유 객체·버전·필드·반복 항목 하나 | `UNSET` 값이 명시되지 않음; `PRESENT` 형식 검증 이전이라도 값이 명시적으로 제공됨; 0/false 포함; `EMPTY_COLLECTION` 다중값 필드에 빈 목록이 명시적으로 설정됨 | 빈 목록은 다중값 필드만, 원자값의 0/false와 미입력 구분; 값 존재가 유효성/필수 충족을 의미하지 않음. 외부 미관측은 별도 관측 축. |
| `ST.FIELD_CHECK_RESULT` 개별 필드 검사 판정 | O.INPUT_CHECK 및 기타 검사 근거에서 파생 / 정확 객체/입력안 버전·필드·반복 대상·검사 종류·규칙 버전·평가 시각 | `NOT_EVALUATED` 해당 조건에 대한 검사 기록 없음; `PASS` 해당 규칙 충족 확인; `FAIL` 해당 규칙 미충족 확인; `UNKNOWN` 검사했으나 근거 부족으로 판단 불가; `NOT_APPLICABLE` 규칙/공식 근거에 따라 해당 검사 적용 대상 아님 | 검사 종류 REQUIRED/FORMAT/SOURCE/CONFLICT 분리; 값·규칙·대상 버전 변경 시 이전 결과 재사용 금지. 실제 외부 규격 부족이면 UNKNOWN. |
| `ST.VALUE_COMPLETENESS` 복합값 구성 완결성 | 복합값 필수 구성에서 파생 / 정확 복합값 또는 편집값 하나와 필요한 구성 규칙 | `EMPTY` 구성 입력이 하나도 없음; `PARTIAL` 일부 구성 입력은 있으나 필수 구성 부족; `COMPLETE` 필요 구성 존재 조건 충족 | COMPLETE가 형식·범위·가격 정책의 유효성을 의미하지 않음; O.PRICE는 완결값, O.PRICE_EDIT는 부분 가능; 빈 구성 표현은 실제 타입 규격에 따름. |
| `ST.SCOPED_MEMBERSHIP` 부모-하위 항목 소속 | 실제 소속 관계에서 파생 / 정확 부모 객체/버전·하위 항목 하나 | `MEMBER` 정확 부모의 해당 목록에 소속; `NOT_MEMBER` 정확 부모의 해당 목록에 소속되지 않음 | 다른 부모·저장본·편집본으로 소속 추정 금지. 목록 항목 제거가 자료 자체/외부 객체 삭제 아님. |
| `ST.RELATION_LIFECYCLE` 관리·사용 연결 상태 | O.ACCOUNT_LINK \| O.LESSON_LINK \| O.USE_*의 현재 관계 정본 / 정확 부모/소유자-대상 간 하나의 내부 연결 | `LINKED` 정확 연결이 현재 유지됨; `UNLINKED` 정확 연결이 제거됨 | 현재 정확 관계의 존재와 연결 해제 근거로만 LINKED/UNLINKED를 판정. 별도 상태 정본을 두지 않는다. UNLINKED는 관계 해제이지 자료/외부 객체 삭제가 아니다. 관계가 생성된 적 없으면 객체 부재; 재연결은 새 관계 식별. 필요한 근거 외 영구 tombstone 강제 없음. |
| `ST.MATERIAL_USE_PERMISSION` 자료 이용 허용 판정 | 권리 진술·공개 결정·공식 정책에서 파생 / 정확 자료·목적·필드/플랫폼·공개 범위·시점 | `ALLOWED` 필요 근거와 제한 충족 확인; `DENIED` 권리/공개 범위/공식 제한 중 하나 불충족; `UNKNOWN` 필요 확인 근거 부족 | 권리 진술 PERMITTED가 법적 권리 확인을 보장하지 않음. 공개 범위 결정은 실제 공개 관측이 아님. |
| `ST.VERSION_RELATION` 기준 버전 정합 상태 | 현재 버전/참조 관계에서 파생 / 정확 참조 객체 버전과 현재 적용 기준 | `CURRENT` 요구되는 최신 기준과 일치; `STALE` 요구 기준과 불일치; `UNKNOWN` 기준 또는 현재 버전 확인 불가 | 불변 스냅샷이나 수락된 승인값은 STALE 표시 때문에 수정하지 않음. 최신 준비에 적용 가능한지와 과거 이력 유효성 구분. |
| `ST.PREPARATION_BLOCKERS` 준비/수락 차단 조건 집합 | 정확 준비/수락/실행 문맥의 필요한 검사에서 파생 / job_id + preparation_revision + 검사 gate(REVIEW\|ACCEPT\|EXECUTE) + 대상/필드/영향영역 + 평가시각 | `INPUT_MISSING` 필수 입력 누락; `INPUT_INVALID` 형식/제약 위반; `INPUT_UNCERTAIN` 입력값/근거 불명; `CONFLICT` 필드값·영향 범위 충돌; `IDENTITY_UNRESOLVED` 정확 외부 계정/대상 식별 미확정; `AUTH_REQUIRED` 필요 외부 인증 미완료/만료; `ACCOUNT_MISMATCH` 예상 계정 불일치; `PERMISSION_UNCONFIRMED` 필요 권한 불충분 또는 확인 불가; `POLICY_BLOCKED` 외부 허용 정책/규격/실행 범위 미충족; `APPROVAL_REQUIRED` 정확 승인 미확정/철회/낡은 버전; `STALE_VERSION` 준비 기준 버전 불일치; `EFFECT_DISPUTED` 동일 효과 영역의 불명/분쟁/중복 제한; `OTHER_VERIFIED_ISSUE` 정확 E.ISSUE와 근거를 지정하는 기타 차단 | 0..n 집합. REVIEW에는 그 단계 필수 검사만, ACCEPT/EXECUTE에는 정확 외부 권한·인증·승인·정책·충돌 등을 포함. 빈 집합은 필요 검사 완료·충족과 함께만 허용 근거. 영향 없는 채널/목표로 차단 전파 금지. OTHER는 정확 E.ISSUE와 근거 필수. |
| `ST.TARGET_RESOLUTION` 외부 작업 대상 식별 판정 | O.GOAL/O.SELECTION의 정확 목표·대상 판정 문맥 / 정확 준비 버전·플랫폼·계정·외부 객체/하위 객체 또는 신규 slot | `UNRESOLVED` 대상 근거 아직 확정되지 않음; `EXACT_NEW` 신규 생성 의도/slot 및 중복 검증 기준 확인; `EXACT_EXISTING` 정확 기존 객체/하위 객체 식별 및 필요한 관계 확인; `AMBIGUOUS` 후보 불일치 또는 정확 대상 판별 불가 | 계정 객체 자체의 상태가 아님. EXACT_NEW는 허용된 생성 slot 및 중복 확인 기준, EXACT_EXISTING은 정확 외부 대상/부모 식별. 공개 관측만으로 관리 권한 부여 금지. 외부 계정 동일성은 ST.ACCOUNT_MATCH에서 별도 평가. |
| `ST.APPROVAL_APPLICABILITY` 승인 적용 가능성 | 정확 승인 결정/현재 대상·버전·범위·평가시점 / 정확 정보/실행/조건부 보존 승인 결정과 기준 범위 | `VALID` 정확 ACCEPT 결정이 현재 범위·버전·시간에 적용 가능; `INVALID` 승인 부재·거절·철회·버전/시간/범위 불충족 중 하나 이상 확인; `UNKNOWN` 필요 근거 부족으로 유효 승인 확인 불가 | 결정값 E.CHOICE와 철회 축, 버전·시간·수락 관계에서 파생. FROZEN은 수락된 불변 승인 참조 관계이지 유효성 값 아님. INVALID 원인은 원인별 근거를 함께 보존. 정보/실행 승인에 만료 필드가 실제 정의된 때에만 TIME_VALIDITY 적용. |
| `ST.EFFECT_ASSESSMENT` 개별 외부 효과 판정 | 정확 목표·논리 효과·시도별 O.EFFECT_RESULT의 최신 근거 판정 / 정확 목표와 시도/논리 효과·검증 기준 | `NOT_ATTEMPTED` 해당 효과 시도가 없음을 확인; `CONFIRMED` 정확 효과와 대상의 독립 근거 확인; `NOT_OCCURRED` 미발생과 지연 반영 불가 확인; `UNKNOWN` 시도/전송/외부 효과 확정에 근거 부족 | NOT_ATTEMPTED는 시도 부재를 검증한 경우, NOT_OCCURRED는 미발생 및 지연 반영 불가를 확인한 경우. CONFIRMED는 독립 근거. UNKNOWN은 다른 시도 자동 생성 금지. 새 판정은 별도 기록; 증거 분쟁은 범위 차단. |
| `ST.NATIVE_STATE_KNOWLEDGE` 플랫폼 고유 상태 확인 | 공식 native 관측 기록/최신 투영 / 정확 외부 시스템·계정·객체/하위 객체·native 차원·시점 | `UNKNOWN` 확정된 native 상태 근거 없음; `OBSERVED` 공식 native 코드/라벨과 근거 확인; `DISPUTED` 공식/독립 근거 상충 | native 허용값 자체는 플랫폼별 공식 근거로만 확정. 25개 참조 후보에 공통 심사/공개 상태 강제 금지. 정확 코드/라벨·시점·출처 보존. |
| `ST.RECRUITMENT_GOAL_ASSESSMENT` 사용자 모집 목표 판정 | 개별 목표와 관측에서 파생 / 정확 모집 목표·대상·기준 버전·관측 시점 | `UNKNOWN` 목표 충족 여부 근거 부족; `NOT_REACHED` 해당 목표 미충족 확인; `CONFIRMED` 해당 목표 기준 충족 확인 | 업무 효과 및 접수/저장 결과와 독립. 실제 고객 확보 보장 아님. |
| `ST.JOB_RESULT_ASSESSMENT` 대상 업무 결과 판정 | O.JOB의 정확 승인 목표별 O.JOB_RESULT 최신 투영 / 정확 대상별 수락 업무 및 결과 판정 버전 | `PENDING` 업무 결과 판정 전; `COMPLETE` 승인된 필요한 효과 모두 확인; `NOT_EXECUTED` 실행되지 않음 확인; `NO_EFFECT` 실행 여부와 별개로 필요한 효과 미발생 확인; `PARTIAL_CONFIRMED` 필요 효과 중 일부만 확인되고 나머지 미발생/미시도 확정; `EFFECT_UNKNOWN` 하나 이상의 필요 효과가 불명; 확인된 일부 효과는 별도 수량 보존; `READ_OBSERVED` 읽기 목적의 유효 관측 확보; `READ_UNAVAILABLE` 읽기 목적 관측 실패/불가; `GUIDANCE_DELIVERED` 제한된 직접 수행 안내 제공; `RESTRICTED` 정책/권한 등으로 업무 제한 | PENDING은 결과 기록 부재/판정 대기 투영. 쓰기 목표: COMPLETE/NOT_EXECUTED/NO_EFFECT/PARTIAL_CONFIRMED/EFFECT_UNKNOWN, 읽기 목표: READ_OBSERVED/READ_UNAVAILABLE, 안내 목표: GUIDANCE_DELIVERED, 제한되어 효과가 없는 목표: RESTRICTED. 하나라도 효과 불명이면 EFFECT_UNKNOWN 우선, 이미 확인한 일부 효과 수와 근거 보존. 혼합 목표는 목표별 분리 판정과 집계 규칙 필요. ENDED가 성공 아님. RESTRICTED로 기존 외부 효과를 숨기지 않음. |
| `ST.EFFECT_DISPUTE` 외부 효과 충돌 영역 상태 | C.EFFECT_SCOPE의 활성 분쟁 episode / 정확 환경·플랫폼·검증 계정·객체/신규 slot·겹치는 변경 영역의 분쟁 episode | `CLEAR` 해당 영역에 확인된 활성 분쟁 없음; `DISPUTED` 효과 근거 또는 대상 binding 충돌로 새 쓰기 제한 | 정확 겹침 범위에 미해소 분쟁 episode가 있으면 DISPUTED. 독립 근거와 권한 있는 해소 기록 없이는 CLEAR 금지. 분쟁과 효과 불명 및 실행 중 claim을 각각 분리. 과거 확정 판정 자체를 덮어쓰지 않는다. |
| `ST.ISSUE_RESOLUTION` 문제 해결 여부 | O.ISSUE \| O.QUESTION의 현재 해결 판정; 불변 발생/검사 기록에서 파생 / 정확 문제 기록 및 적용 대상/버전 | `OPEN` 문제/보완 질문이 미해결; `RESOLVED` 정확 원인 해소를 재검증함; `SUPERSEDED` 기준 대상/버전 변경으로 해당 문제/질문이 대체됨 | OPEN/RESOLVED/SUPERSEDED는 최신 정확 판정으로서 원래 문제/질문 기록을 변경하지 않음. 답변 제출만으로 해결 아님. 버전 없는 운영 문제에 VERSION_RELATION 적용하지 않음. |
| `ST.PREP_READINESS` 검토 준비 충족 판정 | O.JOB 준비 세대의 검사 결과 / job_id + preparation_revision + rule_revision + 평가시점 | `NOT_EVALUATED` 필요 검사가 완료되지 않음; `READY` 검토 화면에 제시할 해당 버전의 필요 준비 검사 충족; `NOT_READY` 하나 이상의 필요 검사 미충족; `UNKNOWN` 완료된 검사 중 필수 근거 불충분 | READY는 정보 검토 준비 판정이며 외부 인증·실행 승인·실행 허용과 다름. 수락/실행은 별도 단계별 blocker가 없어야 한다. 현재 버전 불일치는 VERSION_RELATION으로 차단. |
| `ST.ACCOUNT_MATCH` 외부 예상 계정 일치 판정 | O.EXTERNAL_AUTH/O.EXTERNAL_SESSION/C.EXTERNAL_ACCESS의 예상 계정과 검증 근거 / owner + job + platform + generation + expected_account + 관측 계정 | `NOT_EVALUATED` 비교가 시작되지 않았음; `MATCH` 정확 예상 계정과 독립 식별 근거가 일치; `MISMATCH` 정확 예상 계정과 다름이 확인; `UNKNOWN` 계정 동일성 근거 부족; `NOT_APPLICABLE` 최초 연결 등 비교할 기존 예상 계정이 없음을 확인 | NOT_APPLICABLE은 인증·소유자 확인 생략이 아님. 최초 연결은 실제 계정 식별 및 기존 활성 연결 충돌 검사가 별도로 필요. |
| `ST.WRITE_CLAIM` 동일 효과 영역 실행 예약 | C.EFFECT_SCOPE의 활성 쓰기 예약 / 환경 + 플랫폼 + 검증 계정 + 정확 외부 대상 또는 신규 생성 slot + 겹치는 변경영역 | `UNCLAIMED` 해당 겹침 영역에 활성 쓰기 예약 없음; `CLAIMED` 해당 겹침 영역에 유효한 활성 쓰기 예약 존재 | 예약은 동시 쓰기 배제용. 예약 해제 후에도 효과 불명/분쟁 차단 유지. 동일 효과 영역 예약과 시도 생성은 원자적으로 검사. |
| `ST.EFFECT_WRITE_BLOCKERS` 정확 효과 영역 쓰기 차단 | C.EFFECT_SCOPE의 현재 검사 / 정확 효과 영역 + 새 쓰기 목표/승인 + 평가시점 | `ACTIVE_CLAIM` 다른 활성 쓰기 예약 존재; `UNKNOWN_EFFECT` 관련 기존 효과 미확정; `DISPUTED` 겹치는 영역의 근거 분쟁 미해소 | 0..n 집합. 활성 claim·효과 불명·분쟁은 별개. 차단 없음만으로 외부 쓰기 허가 아님. 정확 논리 효과 중복 방지 및 승인·권한·공식 허용 근거 필요. |

### 불변 관측값 (4)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.OBS_RECEIPT` 외부 접수 관측값 | O.OBSERVATION.receipt / 정확 외부 대상·제출/접수 단계·관측 시점 | `NOT_SUBMITTED` 정확 접수되지 않았음을 근거로 확인; `SUBMITTED` 정확 접수됨을 근거로 확인; `UNKNOWN` 해당 차원의 확인 근거 부족; `NOT_APPLICABLE` 공식 규격상 해당 접수 단계 미적용 | 미조회/null을 NOT_SUBMITTED로 간주 금지. 접수와 심사/공개/모집은 별도. |
| `ST.OBS_REVIEW` 외부 심사 관측값 | O.OBSERVATION.review / 정확 대상 및 심사 단계·관측 시점 | `NOT_APPLICABLE` 공식 규격상 심사 단계 미적용; `PENDING` 심사 대기/진행을 확인; `APPROVED` 해당 심사 승인 확인; `REJECTED` 해당 심사 반려 확인; `UNKNOWN` 해당 심사 상태 근거 부족 | 승인 범위/심사 버전을 정확히 지정; 외부 심사 변화는 외부 시스템 행동으로 관측. |
| `ST.OBS_PUBLICATION` 외부 공개 관측값 | O.OBSERVATION.publication / 정확 외부 대상 또는 필드·관측 시점 | `PUBLIC` 해당 공개 대상/필드 공개 확인; `NOT_PUBLIC` 해당 대상/필드 비공개 확인; `UNKNOWN` 공개 여부 근거 부족; `NOT_APPLICABLE` 공식 규격상 공개 차원 미적용 | 공개만으로 심사 승인·모집 가능 추정 금지. |
| `ST.OBS_RECRUITMENT` 외부 모집 가능 관측값 | O.OBSERVATION.recruitment / 정확 모집 대상·관측 시점 | `AVAILABLE` 해당 대상 모집 가능함을 확인; `UNAVAILABLE` 해당 대상 모집 불가함을 확인; `UNKNOWN` 모집 가능 여부 근거 부족; `NOT_APPLICABLE` 공식 규격상 모집 대상 아님 | 실제 신청/판매/문의 성공을 보장하지 않음. 조회 실패와 모집 불가 구분. |

### 관측 기록/투영 (1)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.OBSERVATION_QUALITY` 외부 관측 근거 품질 | O.OBSERVATION/O.TARGET_OBSERVATION의 정확 관측 기록과 C.READ_REQUEST 최신 시도 투영 / 정확 외부 대상·관측 차원·관측 시각 또는 최신 투영 | `UNOBSERVED` 해당 차원을 아직 관측하지 않음; `OBSERVED` 정확 대상/차원에 유효 근거 확보; `UNAVAILABLE` 해당 조회에서 근거 확보 불가; `DISPUTED` 관측 근거 상충; `IDENTITY_UNKNOWN` 대상 동일성 확인 불가 | UNOBSERVED는 정확 대상·차원의 관측 기록 부재에만 적용. OBSERVED/UNAVAILABLE/DISPUTED/IDENTITY_UNKNOWN은 시도별 근거에 귀속. 새 실패가 LAST_OBSERVATION의 마지막 유효값을 삭제하지 않는다. 관측 기록과 현재 투영을 독립 저장 정본으로 중복 관리하지 않는다. |

### 변경 명령값 (1)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.FIELD_EDIT_INTENT` 필드 변경 의도 | 편집 변경 명령의 정확 필드 슬롯; 객체 자체 상태 아님 / 정확 편집 문맥·필드·필요 시 하위 항목 하나 | `UNCHANGED` 해당 기준 값을 변경하지 않음; `SET_VALUE` 단일/복합값을 지정값으로 설정; `REMOVE_VALUE` 선택 필드 값을 명시 제거; `REPLACE_LIST` 정확 다중값 필드의 목록 전체를 교체; 빈 목록 포함; `ADD_ITEM` 정확 다중값 필드에 항목 추가; `REMOVE_ITEM` 정확 기존 항목을 제거 | 단일 필드는 목록 동작 금지; 필수값 제거는 해당 규칙 검증; 빈 목록과 미변경 구별. 일괄 교체/개별 추가·제거 채택 여부는 동작별 검증. |

### 결정값/현재 투영 (2)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.VALUE_DECISION` 후보값 사용 의사 | N.EXTRACT \| N.ALTERNATIVE / 정확 추출/대체 후보 ID 및 결정 문맥 | `UNDECIDED` 사용 여부 미결정; `USE` 해당 후보값 사용 선택; `REJECT` 해당 후보값 사용 거절; `DEFER` 사용 결정을 보류 | USE가 저장/반영 성공을 의미하지 않음. 원문/질문/버전 바뀌면 새 후보 또는 재검증. UNDECIDED는 결정 기록 부재의 투영. 새 결정은 정확 후보·기준 버전의 별도 기록이며 이전 기록을 덮지 않는다. |
| `ST.CONFLICT_CHOICE` 저장 버전 충돌 선택 | N.CONFLICT / 정확 충돌 ID·필드·현재 저장 버전 | `UNDECIDED` 해결값 미선택; `SAVED` 확인된 최신 저장값 선택; `EDIT` 편집값 선택; `DEFER` 선택 보류 | SAVED는 저장 실행이 아님; 기준 버전 변경 시 새 검증/충돌 판정. UNDECIDED는 결정 기록 부재의 투영. 새 결정은 정확 후보·기준 버전의 별도 기록이며 이전 기록을 덮지 않는다. |

### 불변 결과 판정값 (1)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.RIGHT_RESULT_ASSESSMENT` 권리 요청 처리 결과 | O.RIGHT_RESULT / 정확 권리 요청 및 처리 판정 버전 | `FULFILLED` 확인된 권리 범위의 처리 완료; `RESTRICTED` 일부/전체에 정당한 보존 등 제한 사유 확인; `REJECTED` 해당 요청의 권리/자격/범위 불인정 확인; `UNKNOWN` 처리 결과 확인 근거 부족 | RESTRICTED는 실제 처리한 범위와 제한 근거를 분리해야 함. UNKNOWN은 거절/삭제 완료 아님. |

### 기존 호환 투영 (1)
| ID / 이름 | 정확 귀속/단위 | 허용값과 의미 | 조건 |
|---|---|---|---|
| `ST.PREPARATION` 대상별 업무 준비 상태 | O.JOB의 준비 버전; 새 독립 축 및 참조 관계에서 파생 / 정확 대상별 업무 및 준비 버전 | `UNPREPARED` 선택 대상의 준비 시작 전; `PREPARING` 해당 준비 버전 처리 중; `ISSUES` 검증에서 해결해야 할 문제가 확인됨; `READY` 정확 준비 버전의 검토 조건 충족; `HELD` 해당 준비 대상 보류; `EXCLUDED` 해당 준비에서 대상 제외; `STALE` 준비 기준이 변경되어 재검증 필요; `CONSUMED` 수락된 업무에 준비값 고정 | 기존 8개 값을 독립 상태 정본으로 보유하지 않는다. CONSUMED=정확 수락 관계; EXCLUDED/HELD=처분 축; STALE=버전 관계; READY/ISSUES=준비 판정; UNPREPARED/PREPARING=준비 처리 단계. 여러 조건이 동시에 성립할 수 있어 UI 단일 라벨 우선순위는 별도 투영. |

## 4. 문맥 8개 — 객체가 없던 상태의 정확 귀속
논리 문맥은 별도 영구 DB 테이블을 뜻하지 않는다.
| 문맥 | 정확 식별 키 | 자체 상태 축 | 참조하는 판정/상태 | 연결 객체 | 범위 |
|---|---|---|---|---|---|
| `C.RESULT_CHECK` 결과 확인 문맥 | 확인 주체 + 정확 대상 ID 또는 멱등 키 + 질문/필드/목적 + 확인 세대 | ST.KNOWLEDGE | 없음 | O.VISIT, O.AUTH_ATTEMPT, O.EXTERNAL_AUTH, O.SAVE_NEW_REQUEST, O.SAVE_EXISTING_REQUEST, O.LINK_REQUEST, O.EXEC_REQUEST, O.JOB, O.RIGHT_REQUEST, O.OPS_INQUIRY, O.MONITOR | 기존 AX05/AX11: 결과 인지는 실제 객체 상태와 독립. 화면 응답 수신과 서버 처리 결과 분리. |
| `C.INTERNAL_COMMAND` 내부 명령 문맥 | owner + 명령 종류 + 정확 대상 + 멱등 키 + 정규 입력 digest | ST.COMMAND_COMMIT | ST.KNOWLEDGE | O.SAVE_NEW_REQUEST, O.SAVE_EXISTING_REQUEST, O.LINK_REQUEST, O.EXEC_REQUEST, O.OPS_INQUIRY | 기존 5개 요청 객체에 동일 계약 적용. 삭제/연결 제거/인라인 반영 등 다른 명령은 해당 동작 계약에서 키 적용을 확인한 경우에만 이 문맥에 연결. 새 DB 테이블 요구 아님. |
| `C.EXTRACTION_RUN` 원본 정보 추출 처리 문맥 | owner + 편집 ID + 편집 revision + 자료 ID/revision 집합 + 추출 요청 ID | ST.EXTRACTION_PHASE | ST.VERSION_RELATION, ST.KNOWLEDGE | O.NEW_EDIT, O.EXISTING_EDIT, O.LESSON_EDIT_CONTENT, N.EXTRACT | AX02 추출 수행과 편집 자체 수명 분리. |
| `C.MATERIAL_RECEIVE` 자료 수신 문맥 | owner + 수신 요청 ID + 자료 유형 + 입력 digest(가능 시) | ST.MATERIAL_RECEIVE_PHASE | ST.KNOWLEDGE | O.FILE_CONTENT, O.MATERIAL_TEXT, O.MATERIAL_IMAGE, O.MATERIAL_VIDEO, O.MATERIAL_AUDIO, O.MATERIAL_DOCUMENT, O.MATERIAL_URL | 자료 입력/업로드 오류와 생성 완료를 분리. 외부 플랫폼 쓰기는 이 문맥이 아니라 WRITE_ATTEMPT. |
| `C.READ_REQUEST` 외부 조회 요청 문맥 | 요청 ID + 정확 대상 ID/후보 + 목적/조회 차원 + 권한 문맥(해당 시) | ST.READ_REQUEST_PHASE | ST.KNOWLEDGE, ST.OBSERVATION_QUALITY | O.GOAL, O.TARGET_OBSERVATION, O.OBSERVATION, O.LAST_OBSERVATION | AX11 orphan 축 해결. 새 요청과 불변 관측 결과의 identity 분리. |
| `C.EFFECT_SCOPE` 외부 효과 충돌 범위 | 환경 + 플랫폼 + 검증 외부 계정 ID + 정확 외부 객체/신규 slot + 겹치는 변경 영역 + 분쟁 episode ID(해당 시) | 없음 | ST.EFFECT_DISPUTE, ST.WRITE_CLAIM, ST.EFFECT_WRITE_BLOCKERS, ST.EFFECT_ASSESSMENT | O.GOAL, O.WRITE_ATTEMPT, O.EFFECT_RESULT, O.ISSUE, O.JOB | AX17. 활성 예약·불명 효과·증거 분쟁을 각각 기록/투영. 범위 식별 불명은 안전 차단. |
| `C.EXTERNAL_ACCESS` 업무 한정 외부 접근 문맥 | owner + job + platform + auth_attempt + generation | ST.EXTERNAL_ACCESS_PHASE | ST.ACCOUNT_MATCH, ST.SESSION_ACCESS, ST.TIME_VALIDITY, ST.CLEANUP_KNOWLEDGE, ST.KNOWLEDGE | O.EXTERNAL_AUTH, O.EXTERNAL_ACCOUNT, O.EXTERNAL_SESSION, O.EXT_PERMISSION, O.EXEC_CHECK | AX14 직접 인증→검증→업무 접근 확인/차단. 인증·권한·세션 자원·폐기 분리. |
| `C.VIEWER_GRANT` 일회 뷰어 접근 증표 문맥 | grant_id + owner + generation + purpose + expires_at | ST.VIEWER_GRANT_LIFECYCLE | ST.TIME_VALIDITY | O.EXTERNAL_AUTH, O.EXTERNAL_SESSION, O.JOB | 기존 runtime AuthGrant 보안 계약의 논리 문맥; 장기 저장/URL 전달 없음. |

## 5. 155개 객체 전수 매핑
자체 상태가 없는 값, 관계, 불변 기록 및 외부 참조도 식별자와 상태 참조가 명확해야 한다. 기존 상태 후보와 관계의 원래 의미는 JSON 원장에 보존.
| # | 객체 / 정확 의미 | 자체 상태 축 | 관련 판정·관측·결정 | 연결 문맥 | 검토 주의점 |
|---:|---|---|---|---|---|
| 1 | `O.SERVICE_PASSWORD_CREDENTIAL` — 자체 로그인 아이디·비밀번호 인증 입력 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 2 | `O.EXTERNAL_PASSWORD_CREDENTIAL` — 외부 공식 화면 전용 로그인 입력 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 3 | `O.SERVICE_OTP_CREDENTIAL` — 서비스 일회 인증 코드 입력 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 4 | `O.FEDERATED_CREDENTIAL` — 공식 인증 연계 응답 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 5 | `O.VISIT` — 인증 이전 서비스 접속 문맥 | ST.VISIT_LIFECYCLE | ST.KNOWLEDGE | C.RESULT_CHECK | 종료/만료 근거 및 접근 문맥과의 관계 명세 필요 |
| 6 | `O.ACCOUNT` — 서비스 계정 — 내부 소유와 권한 귀속 단위 | ST.ACCOUNT_LIFECYCLE, ST.ACCOUNT_ACCESS_POLICY | 없음 | 없음 | 삭제 요청 처리 제한/물리 삭제 조건 별도 |
| 7 | `O.PASSWORD_BINDING` — 아이디 및 비밀번호 검증자 연결 후보 | ST.CREDENTIAL_BINDING | 없음 | 없음 | 자체 인증 방식 미확정 |
| 8 | `O.PROVIDER_BINDING` — 공식 인증 주체-계정 연결 후보 | ST.CREDENTIAL_BINDING | 없음 | 없음 | 자체 인증 방식 미확정 |
| 9 | `O.AUTH_ATTEMPT` — 서비스 인증 시도 | ST.AUTH_ATTEMPT_PHASE | ST.KNOWLEDGE, ST.TIME_VALIDITY | C.RESULT_CHECK | 외부 시도는 공식 근거의 관측; 실제 공급자 단계와 구분 |
| 10 | `O.SESSION` — 서비스 로그인 세션 | ST.SESSION_GRANT | ST.TIME_VALIDITY, ST.SESSION_ACCESS | 없음 | 별도 상태 없음/정의 유지 |
| 11 | `O.EVIDENCE` — 근거 기록 — 출처·위치·시점으로 확인 가능 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 12 | `O.RULE` — 규칙의 정확 버전 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 13 | `O.TERMS_DECISION` — 서비스 약관에 대한 신청자 동의 결정 | 없음 | 없음 | 없음 | 별도 상태 없음/정의 유지 |
| 14 | `O.SIGNUP_INPUT` — 가입에 필요한 신청자 입력; 가입 전 계정이나 요청이 존재할 필요 없음 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 15 | `O.ERROR` — 비민감 오류 정보; 반영 불명과 단순 실패 구별 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 16 | `O.INTERVAL` — 현지 시간 범위 | 없음 | ST.FIELD_CHECK_RESULT | 없음 | 금액/통화/시간·정원 상호 제약 검토 |
| 17 | `O.WEEKLY_SLOT` — 요일별 시간 범위 | 없음 | ST.FIELD_CHECK_RESULT | 없음 | 금액/통화/시간·정원 상호 제약 검토 |
| 18 | `O.SUBJECT` — 레슨 공통 분야 분류 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 19 | `O.REGION` — 수업 지역 분류 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 20 | `O.PRICE` — 가격 조건 — 금액·통화·과금 기준 결합 | 없음 | ST.FIELD_CHECK_RESULT | 없음 | 금액/통화/시간·정원 상호 제약 검토 |
| 21 | `O.PRICE_CONVERSION` — 가격 환산 결과 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 22 | `O.CAPACITY` — 수강 인원 조건 — 최소/최대/정원 분리 | 없음 | ST.FIELD_CHECK_RESULT | 없음 | 금액/통화/시간·정원 상호 제약 검토 |
| 23 | `O.FILE_CONTENT` — 파일 제공 내용 | 없음 | 없음 | C.MATERIAL_RECEIVE | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 24 | `O.MATERIAL_TEXT` — 제공 텍스트 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 25 | `O.USE_TEXT` — 텍스트 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 26 | `O.RIGHT_TEXT` — 텍스트 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 27 | `O.DISCLOSURE_TEXT` — 텍스트 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 28 | `O.MATERIAL_IMAGE` — 제공 이미지 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 29 | `O.USE_IMAGE` — 이미지 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 30 | `O.RIGHT_IMAGE` — 이미지 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 31 | `O.DISCLOSURE_IMAGE` — 이미지 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 32 | `O.MATERIAL_VIDEO` — 제공 영상 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 33 | `O.USE_VIDEO` — 영상 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 34 | `O.RIGHT_VIDEO` — 영상 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 35 | `O.DISCLOSURE_VIDEO` — 영상 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 36 | `O.MATERIAL_AUDIO` — 제공 음원 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 37 | `O.USE_AUDIO` — 음원 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 38 | `O.RIGHT_AUDIO` — 음원 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 39 | `O.DISCLOSURE_AUDIO` — 음원 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 40 | `O.MATERIAL_DOCUMENT` — 제공 문서 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 41 | `O.USE_DOCUMENT` — 문서 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 42 | `O.RIGHT_DOCUMENT` — 문서 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 43 | `O.DISCLOSURE_DOCUMENT` — 문서 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 44 | `O.MATERIAL_URL` — 제공 링크 하나; 사용 관계와 구분 | ST.MATERIAL_RETENTION | 없음 | C.MATERIAL_RECEIVE | 보존/폐기 정책 및 정확 자료 내용 범위 검토 |
| 45 | `O.USE_URL` — 링크 사용 관계; 정확 자료와 목적·순번 연결 | 없음 | ST.MATERIAL_USE_PERMISSION, ST.SCOPED_MEMBERSHIP, ST.RELATION_LIFECYCLE | 없음 | 부모/목적·순번·권리 범위 일치 조건 |
| 46 | `O.RIGHT_URL` — 링크 사용 권리 진술; 법적 권리 검증 아님 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 47 | `O.DISCLOSURE_URL` — 링크 공개 범위 결정 | 없음 | ST.MATERIAL_USE_PERMISSION | 없음 | 별도 상태 없음/정의 유지 |
| 48 | `O.CURRICULUM` — 커리큘럼 회차 — 하나의 회차 ID와 순번 | 없음 | ST.SCOPED_MEMBERSHIP, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 저장본/편집본 복제 또는 copy-on-write; 플랫폼 고유 부모 및 규격 별도 |
| 49 | `O.FAQ` — FAQ 항목 — 정확 질문과 답변 | 없음 | ST.SCOPED_MEMBERSHIP, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 저장본/편집본 복제 또는 copy-on-write; 플랫폼 고유 부모 및 규격 별도 |
| 50 | `O.PORTFOLIO` — 포트폴리오 항목 — 자료 관계와 설명 | 없음 | ST.SCOPED_MEMBERSHIP, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 저장본/편집본 복제 또는 copy-on-write; 플랫폼 고유 부모 및 규격 별도 |
| 51 | `O.PACKAGE` — 가격 패키지 조건 후보 | 없음 | ST.SCOPED_MEMBERSHIP, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 저장본/편집본 복제 또는 copy-on-write; 플랫폼 고유 부모 및 규격 별도 |
| 52 | `O.EXTRA_OPTION` — 추가 유료 옵션 조건 후보 | 없음 | ST.SCOPED_MEMBERSHIP, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 저장본/편집본 복제 또는 copy-on-write; 플랫폼 고유 부모 및 규격 별도 |
| 53 | `O.LESSON_CONTENT` — 공통 레슨 정보 내용 — 개별 필드 및 자료 관계; 미입력 가능 | 없음 | ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT, ST.SCOPED_MEMBERSHIP | 없음 | 별도 상태 없음/정의 유지 |
| 54 | `O.LESSON` — 저장 레슨 정보 — 하나의 레슨 최신 저장본 | ST.LESSON_MANAGEMENT | ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT | 없음 | 최신본만 관리; 업무 수락의 최소 동결 정보는 O.SNAPSHOT/수락 기록. 저장 가능/외부 등록 가능은 서로 다른 검사.; 저장 최소 조건/업무별 등록 준비 기준 미확정 |
| 55 | `O.NEW_EDIT` — 신규 레슨 편집 — 아직 저장 레슨 ID 없음 | ST.EDIT_LIFECYCLE | ST.EDIT_DIRTY, ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.FIELD_CHECK_RESULT | C.EXTRACTION_RUN | 저장 레슨 부재. 신규 편집에 기존 저장 기준 버전 축 미적용. 추출 문맥은 자체 편집과 분리.; INPUT_EDIT 실제 값 보유 위치 미정; 신규 편집에 기존 저장 버전 일치 적용하지 않음 |
| 56 | `O.EXISTING_EDIT` — 기존 레슨 편집 — 정확 저장 버전 기준 | ST.EDIT_LIFECYCLE | ST.EDIT_DIRTY, ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.FIELD_CHECK_RESULT, ST.VERSION_RELATION | C.EXTRACTION_RUN | INPUT_EDIT 실제 값 보유 위치 미정; 신규 편집에 기존 저장 버전 일치 적용하지 않음 |
| 57 | `O.SNAPSHOT` — 준비·승인용 레슨 정보 스냅샷 — 실제 적용한 정확 값 | 없음 | ST.VERSION_RELATION | 없음 | 필요 최소 동결값 및 보존 범위 검증 |
| 58 | `O.EXTERNAL_AUTH` — 외부 공식 인증 시도 | ST.AUTH_ATTEMPT_PHASE | ST.KNOWLEDGE, ST.TIME_VALIDITY, ST.ACCOUNT_MATCH | C.RESULT_CHECK, C.EXTERNAL_ACCESS, C.VIEWER_GRANT | 외부 시도는 공식 근거의 관측; 실제 공급자 단계와 구분 |
| 59 | `O.EXTERNAL_ACCOUNT` — 외부 계정 관측 참조 — 서비스 계정과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE, ST.ACCOUNT_MATCH | C.EXTERNAL_ACCESS | 공식 계정 식별 대상; 예상 계정 일치 여부는 요청/인증 문맥 귀속.; 공식 외부 계정 식별 근거 미확정 |
| 60 | `O.EXTERNAL_SESSION` — 일회 업무용 외부 인증 세션 | ST.SESSION_GRANT | ST.TIME_VALIDITY, ST.SESSION_ACCESS, ST.CLEANUP_KNOWLEDGE, ST.ACCOUNT_MATCH | C.EXTERNAL_ACCESS, C.VIEWER_GRANT | generation·scope binding 및 외부 공식 근거 확인; 실제 실행 미허용 |
| 61 | `O.ACCOUNT_LINK` — 서비스-외부 계정 관리 연결 후보 | 없음 | ST.RELATION_LIFECYCLE | 없음 | 연결 조건 및 소유·삭제 영향 검증 |
| 62 | `O.EXT_KMONG_PRODUCT` — 크몽 서비스 상품 참조 후보 — 독립 상품 후보; 가격 패키지와 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 63 | `O.EXT_KMONG_PACKAGE` — 크몽 가격 패키지 참조 후보 — 상품의 가격 구성 단위. 독립 객체인지 값 묶음인지 미확인 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 64 | `O.EXT_KMONG_OPTION` — 크몽 가격 옵션 참조 후보 — 상품 또는 패키지에 포함되는 추가 선택 항목. 소속 범위 미확인 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 65 | `O.EXT_KMONG_EXPERT_PROFILE` — 크몽 전문가 소개 프로필 참조 후보 — 전문가 소개·기술·경력·포트폴리오의 소속 대상 후보. 별개 외부 실체인지 미확인 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 66 | `O.EXT_TALING_CLASS` — 탈잉 클래스 참조 후보 — 수강료·회차·커리큘럼을 포함하는 클래스 심사 단위 후보 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 67 | `O.EXT_TALING_TUTOR_PROFILE` — 탈잉 튜터 프로필 참조 후보 — 튜터명·튜터 소개·프로필 사진 등의 소속 대상. 클래스와 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 68 | `O.EXT_TALING_CURRICULUM_SESSION` — 탈잉 커리큘럼 회차 참조 후보 — 클래스 내 회차별 제목·내용 후보. 일정과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 69 | `O.EXT_TALING_SCHEDULE` — 탈잉 클래스 일정 참조 후보 — 모집 신청을 받기 위한 날짜/협의 일정. 회차별 내용과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 70 | `O.EXT_SOOMGO_PROFILE` — 숨고 고수 프로필 참조 후보 — 활동명·소개·대표 서비스가 속할 수 있는 고수 프로필 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 71 | `O.EXT_SOOMGO_SERVICE_REL` — 숨고 제공 서비스 관계 참조 후보 — 정확 프로필에 속한 제공 서비스 분야 및 서비스별 세부 항목. 독립 객체 여부 미확인 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 72 | `O.EXT_PROMPIE_PROFILE` — 프람피 전문가 프로필 참조 후보 — 전문가 활동명·소개·주소 등 프로필 대상 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 73 | `O.EXT_PROMPIE_FIELD_REL` — 프람피 제공 레슨 분야 관계 참조 후보 — 프로필에 연결된 레슨 분야와 분야별 소개 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 74 | `O.EXT_PROMPIE_CURRICULUM` — 프람피 커리큘럼 참조 후보 — 레슨 계획 및 설명의 구성 단위 후보 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 75 | `O.EXT_PROMPIE_PRICE_ENTRY` — 프람피 시간별 비용 항목 참조 후보 — 1회 수업 시간과 1회 레슨 비용의 조합. 독립 객체 아님을 가정하지 않음 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 76 | `O.EXT_PROMPIE_PORTFOLIO_ITEM` — 프람피 포트폴리오 항목 참조 후보 — 이미지/영상 및 영상 설명의 소속 항목 후보 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 77 | `O.EXT_PROMPIE_FAQ_ANSWER` — 프람피 FAQ 답변 참조 후보 — 정확 질문에 대한 답변 항목 후보 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 78 | `O.EXT_PROMPIE_EDUCATION_ENTRY` — 프람피 학력 항목 참조 후보 — 대학교 학력 항목. 교육 이수·경력과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 79 | `O.EXT_PROMPIE_TRAINING_ENTRY` — 프람피 교육 이수 항목 참조 후보 — 교육 이수 이력 항목. 학력·경력과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 80 | `O.EXT_PROMPIE_CAREER_ENTRY` — 프람피 경력 항목 참조 후보 — 경력 이력 항목. 학력·교육 이수와 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 81 | `O.EXT_MULE_POST` — 뮬 개인레슨 게시글 참조 후보 — 개인레슨 게시판에 속한 개별 모집 게시글 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 82 | `O.EXT_MULE_BOARD` — 뮬 개인레슨 게시판 참조 후보 — 개별 글이 속한 게시판. 강사의 글과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 83 | `O.EXT_HIPHOPPLAYA_POST` — 힙합플레이야 홍보 게시글 참조 후보 — 홍보 게시판의 개별 레슨 글 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 84 | `O.EXT_HIPHOPPLAYA_BOARD` — 힙합플레이야 홍보 게시판 참조 후보 — 홍보 글이 속한 게시판 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 85 | `O.EXT_HIPHOPLE_POST` — 힙합LE 레슨 장터 게시글 참조 후보 — 장터에 표시되는 개별 레슨 모집 글 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 86 | `O.EXT_HIPHOPLE_CATEGORY` — 힙합LE 레슨 분류 참조 후보 — 장터 레슨 분류. 개별 글과 구분 | 없음 | ST.NATIVE_STATE_KNOWLEDGE | 없음 | 플랫폼 고유 허용값·전이·공식 식별은 외부 근거 없이는 미확정. 공통 상태 강제 금지.; native 상태 허용값 및 부모/식별 규격 미확정; 공통 심사·공개·모집을 모든 후보에 강제하지 않음 |
| 87 | `O.TARGET_OBSERVATION` — 외부 대상 식별 관측 — 실제 대상 동일성 확인의 근거 | 없음 | ST.OBSERVATION_QUALITY, ST.TARGET_RESOLUTION | C.READ_REQUEST | 관측 원본과 최신 투영 분리. 외부값은 공식 적용 차원에서만; UNKNOWN/미관측/미적용 구별. |
| 88 | `O.LESSON_LINK` — 저장 레슨-검증된 외부 모집 대상 내부 연결 | 없음 | ST.RELATION_LIFECYCLE | 없음 | 연결 조건 및 소유·삭제 영향 검증 |
| 89 | `O.SUPPORT_RULE` — 플랫폼별 업무 지원 판정 규칙 | 없음 | 없음 | 없음 | 공식 근거 및 실행 권한 미확정 |
| 90 | `O.NATIVE_FIELD_SPEC` — 플랫폼별 필드 규격 후보 — 실제 필드 타입 미채택 | 없음 | 없음 | 없음 | 공식 근거 및 실행 권한 미확정 |
| 91 | `O.SELECTION` — 업무 범위 선택 문맥 | ST.SELECTION_LIFECYCLE | ST.TARGET_RESOLUTION | 없음 | 제거/보류/제외와 수락 시점 관계 명세 |
| 92 | `O.JOB` — 대상별 업무 — 한 플랫폼의 정확 처리 단위 | ST.WORK_LIFECYCLE, ST.PREP_PHASE, ST.PREP_DISPOSITION | ST.PREPARATION_BLOCKERS, ST.TARGET_RESOLUTION, ST.JOB_RESULT_ASSESSMENT, ST.KNOWLEDGE, ST.PREP_READINESS, ST.PREPARATION, ST.VERSION_RELATION, ST.ACCOUNT_MATCH, ST.EFFECT_WRITE_BLOCKERS | C.RESULT_CHECK, C.EFFECT_SCOPE, C.VIEWER_GRANT | 준비 처리·처분·준비 판정·버전·승인·수락·업무 종료·실제 효과를 독립 정의. 준비 세대 구분 필수.; 기존 JOB_STATE 재투영은 P05; 진행 상태 불명으로 업무의 실제 단계를 대체 금지 |
| 93 | `O.GOAL` — 정확 외부 업무 목표 후보 | 없음 | ST.TARGET_RESOLUTION, ST.EFFECT_ASSESSMENT, ST.RECRUITMENT_GOAL_ASSESSMENT, ST.EFFECT_DISPUTE, ST.EFFECT_WRITE_BLOCKERS | C.READ_REQUEST, C.EFFECT_SCOPE | 조회/안내/내부 업무에는 쓰기 효과 판정 강제하지 않음 |
| 94 | `O.INPUT_PLAN` — 플랫폼별 입력안 버전 기준 | 없음 | ST.VERSION_RELATION, ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT, ST.PREPARATION_BLOCKERS | 없음 | 동일 버전 무단 변경 금지, 후보 생성/정정 시 버전 경계 확정 |
| 95 | `O.INPUT_EDIT` — 플랫폼 입력안 편집 | ST.EDIT_LIFECYCLE | ST.EDIT_DIRTY, ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.FIELD_CHECK_RESULT, ST.VERSION_RELATION | 없음 | 정확 base_version에 편집; 실제 편집값 소유 위치·CAS는 객체/동작 계약에서 확정.; INPUT_EDIT 실제 값 보유 위치 미정; 신규 편집에 기존 저장 버전 일치 적용하지 않음 |
| 96 | `O.INPUT_CHECK` — 정확 입력 필드 검증 결과 | 없음 | 없음 | 없음 | O.INPUT_CHECK 검사 종류 명시 및 후보 부재 검사; O.ACCESS_CHECK 정확 동작/대상/관계 결합 |
| 97 | `O.QUESTION` — 누락·불확실·충돌 정보 보완 질문 | 없음 | ST.VERSION_RELATION, ST.ISSUE_RESOLUTION | 없음 | 발생/질문 기록 불변, 정확 해결 판정 별도. 버전 관계는 기준이 존재할 때만.; 정확 버전과 해결 근거 결합; 해당 버전 없는 일반 운영 문제는 VERSION_RELATION 미적용 |
| 98 | `O.APPLY_DECISION` — 보완값 적용 범위 결정 | 없음 | 없음 | 없음 | 별도 상태 없음/정의 유지 |
| 99 | `O.ACCESS_CHECK` — 내부 접근 권한 검사 | 없음 | 없음 | 없음 | O.INPUT_CHECK 검사 종류 명시 및 후보 부재 검사; O.ACCESS_CHECK 정확 동작/대상/관계 결합 |
| 100 | `O.EXT_PERMISSION` — 외부 업무 권한 검사 | 없음 | ST.ACCOUNT_MATCH | C.EXTERNAL_ACCESS | O.INPUT_CHECK 검사 종류 명시 및 후보 부재 검사; O.ACCESS_CHECK 정확 동작/대상/관계 결합 |
| 101 | `O.PREREQUISITE` — 외부 선행 요건 검사 | 없음 | 없음 | 없음 | O.INPUT_CHECK 검사 종류 명시 및 후보 부재 검사; O.ACCESS_CHECK 정확 동작/대상/관계 결합 |
| 102 | `O.EXTERNAL_TERMS` — 외부 약관 직접 결정 보고 | 없음 | 없음 | 없음 | 별도 상태 없음/정의 유지 |
| 103 | `O.DIRECT_REPORT` — 공식 절차 직접 수행 보고 — 독립 검증 대체 불가 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 104 | `O.DIFF` — 기존 정보·변경안 비교 및 공유 정보 영향 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 105 | `O.INFO_APPROVAL` — 최종 정보 승인 결정 | ST.APPROVAL_WITHDRAWAL | ST.APPROVAL_APPLICABILITY, ST.VERSION_RELATION | 없음 | 명시 ACCEPT 결정만 철회 축 적용. 수락 관계로 동결; 결정 기록 불변. 만료 조건은 정의된 경우만 적용.; 조건부 보존 승인에 FROZEN 미적용; 수락 이후 승인/효과 이력 변경 금지 |
| 106 | `O.EXEC_APPROVAL` — 업무 실행 범위 승인 결정 | ST.APPROVAL_WITHDRAWAL | ST.APPROVAL_APPLICABILITY, ST.VERSION_RELATION | 없음 | 명시 ACCEPT 결정만 철회 축 적용. 수락 관계로 동결; 결정 기록 불변. 만료 조건은 정의된 경우만 적용.; 조건부 보존 승인에 FROZEN 미적용; 수락 이후 승인/효과 이력 변경 금지 |
| 107 | `O.EXEC_CHECK` — 정확 업무 수락·시도 조건 검사 | 없음 | ST.ACCOUNT_MATCH | C.EXTERNAL_ACCESS | O.INPUT_CHECK 검사 종류 명시 및 후보 부재 검사; O.ACCESS_CHECK 정확 동작/대상/관계 결합 |
| 108 | `O.ACCEPTED_EXECUTION` — 수락된 업무 — 변경 불가 승인과 입력 기준 | 없음 | ST.WORK_LIFECYCLE | 없음 | 동일 승인/입력 버전/멱등 키 근거 |
| 109 | `O.WRITE_ATTEMPT` — 외부 쓰기 시도 — 외부 응답과 실제 효과 구분 | ST.WRITE_ATTEMPT_PHASE | ST.EFFECT_ASSESSMENT, ST.EFFECT_DISPUTE, ST.EFFECT_WRITE_BLOCKERS | C.EFFECT_SCOPE | 실제 외부 실행 허용 없음; 늦은 효과/중복 방지 조건 |
| 110 | `O.OBSERVATION` — 외부 독립 관측 — 접수·심사·공개·모집 상태 분리 | 없음 | ST.OBSERVATION_QUALITY, ST.OBS_RECEIPT, ST.OBS_REVIEW, ST.OBS_PUBLICATION, ST.OBS_RECRUITMENT, ST.NATIVE_STATE_KNOWLEDGE | C.READ_REQUEST | 관측 원본과 최신 투영 분리. 외부값은 공식 적용 차원에서만; UNKNOWN/미관측/미적용 구별.; raw native 차원/라벨·출처 및 미관측/불명/미적용 구분 |
| 111 | `O.EFFECT_RESULT` — 개별 목표 외부 효과 판정 | 없음 | ST.EFFECT_ASSESSMENT, ST.EFFECT_DISPUTE, ST.EFFECT_WRITE_BLOCKERS | C.EFFECT_SCOPE | 별도 상태 없음/정의 유지 |
| 112 | `O.LAST_OBSERVATION` — 외부 대상의 마지막 유효 관측 참조 | 없음 | ST.OBSERVATION_QUALITY, ST.NATIVE_STATE_KNOWLEDGE, ST.OBS_RECEIPT, ST.OBS_REVIEW, ST.OBS_PUBLICATION, ST.OBS_RECRUITMENT | C.READ_REQUEST | 관측 원본과 최신 투영 분리. 외부값은 공식 적용 차원에서만; UNKNOWN/미관측/미적용 구별. |
| 113 | `O.OBS_CHANGE` — 동일 대상 이전·현재 유효 관측 비교 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 114 | `O.ISSUE` — 정확 업무에서 발생한 문제 기록 | 없음 | ST.VERSION_RELATION, ST.ISSUE_RESOLUTION | C.EFFECT_SCOPE | 발생/질문 기록 불변, 정확 해결 판정 별도. 버전 관계는 기준이 존재할 때만.; 정확 버전과 해결 근거 결합; 해당 버전 없는 일반 운영 문제는 VERSION_RELATION 미적용 |
| 115 | `O.FOLLOWUP` — 정확 문제에 대한 후속 조치 후보 | 없음 | ST.ISSUE_RESOLUTION, ST.TARGET_RESOLUTION, ST.PREPARATION_BLOCKERS | 없음 | 별도 상태 없음/정의 유지 |
| 116 | `O.JOB_RESULT` — 대상별 업무 종료 결과 — 각 효과 판정 보존 | 없음 | ST.JOB_RESULT_ASSESSMENT | 없음 | 별도 상태 없음/정의 유지 |
| 117 | `O.SESSION_CLEANUP` — 외부 접근 차단 및 세션 폐기 판정 | 없음 | ST.CLEANUP_KNOWLEDGE | 없음 | 별도 상태 없음/정의 유지 |
| 118 | `O.RIGHT_REQUEST` — 개인정보 권리 요청 — 계정 보유를 전제하지 않음 | ST.RIGHT_REQUEST_PHASE | ST.KNOWLEDGE | C.RESULT_CHECK | 정확 본인/대리권 및 대상 인스턴스 검증 |
| 119 | `O.RIGHT_RESULT` — 개인정보 권리 처리 결과 | 없음 | ST.RIGHT_RESULT_ASSESSMENT | 없음 | 처리 범위 및 제한 근거 분리 |
| 120 | `O.QUALITY_RULE` — 운영 품질 기준 | 없음 | 없음 | 없음 | 별도 상태 없음/정의 유지 |
| 121 | `O.QUALITY_SAMPLE` — 운영 지표 측정 결과 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 122 | `O.OPS_INCIDENT` — 서비스 장애 또는 운영 기준 미달 사건 | ST.INCIDENT_LIFECYCLE | 없음 | 없음 | 종료 근거와 알림/응답 연결 |
| 123 | `O.OPS_RESPONSE` — 운영 담당자의 조사·개선 기록 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 124 | `O.MONITOR` — 자동 조회 설정 후보 — 기본 범위 미채택 | ST.MONITOR_LIFECYCLE | ST.KNOWLEDGE, ST.CLEANUP_KNOWLEDGE | C.RESULT_CHECK | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님.; 기본 범위 미채택; 인증 유지 기반 자동 모니터링 제외 |
| 125 | `O.RETENTION_APPROVAL` — 조건부 인증 유지 승인 | ST.APPROVAL_WITHDRAWAL | ST.APPROVAL_APPLICABILITY, ST.VERSION_RELATION, ST.TIME_VALIDITY | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님.; 보존 종료시각에 따라 시간 유효성 평가; 수락 동결 미적용.; 조건부 보존 승인에 FROZEN 미적용; 수락 이후 승인/효과 이력 변경 금지 |
| 126 | `O.MONITOR_ALERT` — 조건부 상태 변화 알림 | 없음 | 없음 | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님.; 정확 기록 범위·보존/정정 방식 후속 검토 |
| 127 | `O.WORKSPACE` — 작업 공간 후보 | ST.WORKSPACE_LIFECYCLE | 없음 | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님. |
| 128 | `O.SEARCH_FILTER` — 정확 조회의 검색·페이지 조건 후보 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 129 | `O.PLATFORM_CATEGORY` — 외부 분류값 후보 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 130 | `O.PRICE_EDIT` — 가격 편집값 — 금액·통화·단위를 따로 입력하며 저장 전에는 일부 미입력 허용 | 없음 | ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.VALUE_COMPLETENESS, ST.FIELD_CHECK_RESULT | 없음 | 저장 전 부분 가격을 O.PRICE로 오인하지 않음 |
| 131 | `O.LESSON_EDIT_CONTENT` — 미저장 레슨 편집 내용 — 저장 내용과 격리; 개별 입력값과 부분 가격 편집 허용 | 없음 | ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.FIELD_CHECK_RESULT, ST.SCOPED_MEMBERSHIP, ST.VALUE_COMPLETENESS | C.EXTRACTION_RUN | 별도 상태 없음/정의 유지 |
| 132 | `O.EXTERNAL_OTP_CREDENTIAL` — 외부 공식 추가 인증 입력 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 133 | `O.EXTERNAL_VERIFICATION_DOCUMENT` — 외부 공식 자격·사업자 인증용 제출 자료 후보 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 134 | `O.DIRECT_PREREQUISITE_INPUT` — 외부 직접 선행 절차의 대상 요건 및 인증 시도 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 135 | `O.MONITOR_EDIT` — 자동 조회 설정의 미저장 후보값 | 없음 | ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, ST.FIELD_CHECK_RESULT | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님. |
| 136 | `O.MONITOR_ALERT_RULE` — 조건부 자동 조회 알림 조건 | 없음 | 없음 | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님.; 개별 값의 형식·범위·관계·단위 제약 검토 |
| 137 | `O.AUTH_METHOD_OFFER` — 채택된 인증 방식 목록과 근거 | 없음 | 없음 | 없음 | 입력값 또는 공식 외부 입력 문맥 자체는 인증 상태를 보유하지 않음.; 외부 공식 입력 서비스 수집 금지; 인증 방식 후보 |
| 138 | `O.RIGHT_SCOPE` — 정보주체의 권리 행사 대상 범위 | 없음 | 없음 | 없음 | 개별 값의 형식·범위·관계·단위 제약 검토 |
| 139 | `O.SAVE_NEW_REQUEST` — 신규 레슨 저장 요청 기록 | ST.COMMAND_COMMIT | ST.KNOWLEDGE | C.RESULT_CHECK, C.INTERNAL_COMMAND | 명령마다 COMMITTED 효과가 다름: 레슨 저장/내부 연결/업무 수락/운영 요청 접수; 운영 요청은 조건부 |
| 140 | `O.SAVE_EXISTING_REQUEST` — 기존 레슨 저장 요청 기록 | ST.COMMAND_COMMIT | ST.KNOWLEDGE | C.RESULT_CHECK, C.INTERNAL_COMMAND | 명령마다 COMMITTED 효과가 다름: 레슨 저장/내부 연결/업무 수락/운영 요청 접수; 운영 요청은 조건부 |
| 141 | `O.LINK_REQUEST` — 레슨-외부 대상 내부 연결 요청 기록 | ST.COMMAND_COMMIT | ST.KNOWLEDGE | C.RESULT_CHECK, C.INTERNAL_COMMAND | 명령마다 COMMITTED 효과가 다름: 레슨 저장/내부 연결/업무 수락/운영 요청 접수; 운영 요청은 조건부 |
| 142 | `O.EXEC_REQUEST` — 외부 업무 실행 요청 기록 — 수락과 실제 실행 분리 | ST.COMMAND_COMMIT | ST.KNOWLEDGE | C.RESULT_CHECK, C.INTERNAL_COMMAND | 명령마다 COMMITTED 효과가 다름: 레슨 저장/내부 연결/업무 수락/운영 요청 접수; 운영 요청은 조건부 |
| 143 | `O.LESSON_EDIT_DIFF` — 기존 저장 레슨과 변경 편집 비교 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 144 | `O.LESSON_DELETE_IMPACT` — 내부 레슨 삭제 영향 검사 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 145 | `O.LINK_REMOVE_IMPACT` — 내부 관리 연결 해제 영향 검사 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 146 | `O.RETENTION_NOTICE` — 자료 또는 정보 삭제·보존 제한 안내 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 147 | `O.JOB_HISTORY` — 정확 업무의 승인·수락·시도·관측·판정 조회 결과 | 없음 | 없음 | 없음 | 정확 기록 범위·보존/정정 방식 후속 검토 |
| 148 | `O.OPS_INQUIRY` — 운영 장애 확인 요청 후보 | ST.COMMAND_COMMIT | ST.KNOWLEDGE | C.RESULT_CHECK, C.INTERNAL_COMMAND | 운영 문의는 조건부; 기준선 미달 자동 전달과 별도 기능 채택 필요. 기존 요청에는 key 슬롯 없음: 적용 시 명령 키 계약 보완.; 명령마다 COMMITTED 효과가 다름: 레슨 저장/내부 연결/업무 수락/운영 요청 접수; 운영 요청은 조건부 |
| 149 | `O.DIRECT_DRAFT` — 제한 업무의 내부 직접 작성안 후보 | 없음 | ST.VERSION_RELATION | 없음 | 별도 상태 없음/정의 유지 |
| 150 | `O.MONITOR_RISK` — 조건부 인증 유지 위험 안내 후보 | 없음 | 없음 | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님.; 정확 기록 범위·보존/정정 방식 후속 검토 |
| 151 | `O.MONITOR_CLEANUP` — 조건부 자동 조회 종료·인증 정리 확인 후보 | 없음 | ST.CLEANUP_KNOWLEDGE | 없음 | 기본 서비스 미채택/조건부 기능. 실동작 추가 승인 아님. |
| 152 | `N.INPUT` — 하나의 입력안 버전에 속하는 특정 의미 필드의 플랫폼 입력 후보값 한 건. 실제 외부 필드 및 외부 반영과 별개. | 없음 | ST.FIELD_PRESENCE, ST.FIELD_CHECK_RESULT, ST.VERSION_RELATION | 없음 | 해당 입력안 버전·의미 필드·반복 항목별; 후보 부재는 객체 부재 및 해당 슬롯 검사로 표현.; 후보값 없음의 표현·상위 대상·공식 규격 |
| 153 | `N.EXTRACT` — 원문 근거로 추출된 특정 의미 필드의 값 후보 한 건. 저장값과 별개. | 없음 | ST.VALUE_DECISION, ST.VERSION_RELATION | C.EXTRACTION_RUN | 후보/충돌 자체에 가변 상태를 두지 않으며 결정은 별도 정확 문맥·기준 버전으로 연결.; UNDECIDED는 기존 null의 의미 정규화; 실제 결정 기록 연결 필요 |
| 154 | `N.CONFLICT` — 정확 편집과 최신 저장 버전 사이의 특정 필드 값 충돌 한 건. | 없음 | ST.CONFLICT_CHOICE, ST.VERSION_RELATION | 없음 | 후보/충돌 자체에 가변 상태를 두지 않으며 결정은 별도 정확 문맥·기준 버전으로 연결.; 기준 버전 및 정확 하위 항목 식별 |
| 155 | `N.ALTERNATIVE` — 정확 보완 질문의 제약에 대응하는 특정 필드 대체값 후보 한 건. | 없음 | ST.VALUE_DECISION, ST.VERSION_RELATION | 없음 | 후보/충돌 자체에 가변 상태를 두지 않으며 결정은 별도 정확 문맥·기준 버전으로 연결.; UNDECIDED는 기존 null의 의미 정규화; 실제 결정 기록 연결 필요 |

## 6. 자체/문맥 상태 전이 허용안
아래는 개념 수준 허용 전이이며 P04/P05 동작 계약·실제 이벤트·검사 대조 후 구현 확정한다. 나열하지 않은 변경은 허용하지 않는다. 새 객체/새 세대 생성은 기존 종결 객체의 재활성화가 아니다.
| 상태 축 | 초기 | 종료 | 허용 전이 및 조건 |
|---|---|---|---|
| ST.VISIT_LIFECYCLE | OPEN | CLOSED | OPEN → CLOSED: 접속 종료 또는 만료 근거 |
| ST.ACCOUNT_LIFECYCLE | OPEN | CLOSED | OPEN → DELETION_PENDING: 정확 권리 요청 접수·삭제 제한 적용; DELETION_PENDING → OPEN: 삭제 요청 불인정/정당한 종료 처리 불성립 및 종료 효과 없음 확인; DELETION_PENDING → CLOSED: 계정 관리 종료 확인; 실제 물리 삭제와 별도 |
| ST.ACCOUNT_ACCESS_POLICY | ENABLED | 없음 | ENABLED → LOCKED: 정당한 계정 접근 제한 근거; LOCKED → ENABLED: 제한 해제 권한과 근거; CLOSED 계정 접근 불허 |
| ST.CREDENTIAL_BINDING | BOUND | REVOKED | BOUND → REVOKED: 철회/교체/무효 확인; 조건부 인증 방식 |
| ST.AUTH_ATTEMPT_PHASE | STARTED | VERIFIED, REJECTED, CANCELED, EXPIRED | STARTED → CHALLENGE_REQUIRED: 정확 추가 인증 필요 확인; CHALLENGE_REQUIRED → CHALLENGE_REQUIRED: 공식 추가 challenge 갱신; 정확 문맥 일치; STARTED/CHALLENGE_REQUIRED → VERIFIED: 정확 인증 성공 근거; STARTED/CHALLENGE_REQUIRED → REJECTED: 실패 확정; STARTED/CHALLENGE_REQUIRED → CANCELED: 인증 시도 자체의 취소 확인; 수락 업무 취소 아님; STARTED/CHALLENGE_REQUIRED → EXPIRED: 해당 시도 만료 확인 |
| ST.KNOWLEDGE | NOT_CHECKED | 없음 | NOT_CHECKED → WAITING: 정확 결과 확인 시작; WAITING → KNOWN: 정확 결과 근거 확보; WAITING → UNKNOWN: 확인 결과 불명; UNKNOWN → WAITING: 동일 정확 대상/요청 키 재확인; 새 확인 세대 이력 연결 |
| ST.SESSION_GRANT | ISSUED | BLOCKED | ISSUED → BLOCKED: 로그아웃/종료/철회/만료/권한 상실/오류로 접근 차단 |
| ST.LESSON_MANAGEMENT | MANAGED | RETIRED | MANAGED → RETIRED: 정확 레슨 내부 관리 종료 확정; 외부 삭제 아님 |
| ST.EDIT_LIFECYCLE | OPEN | SAVED, DISCARDED | OPEN → SAVED: 정확 저장/입력안 반영 COMMITTED 근거; OPEN → DISCARDED: 명시 폐기 및 미해결 저장 요청/효과 없음 확인 |
| ST.MATERIAL_RETENTION | RETAINED | REMOVED | RETAINED → REMOVED: 자료 제거 조건·관계·권리·보존 근거 해소 및 정확 제거 확인 |
| ST.SELECTION_LIFECYCLE | OPEN | REMOVED, FROZEN | OPEN → REMOVED: 수락 전 정확 선택 해제; OPEN → FROZEN: 정확 수락 관계 생성과 동시에 범위 고정 |
| ST.COMMAND_COMMIT | RECEIVED | COMMITTED, REJECTED, NO_COMMIT_PROVEN | RECEIVED → PROCESSING: 동일 키/owner/입력 검증 및 처리 시작; RECEIVED/PROCESSING → COMMITTED: 정확 내부 효과와 결과 원자적 확정; RECEIVED/PROCESSING → REJECTED: 거절 및 미반영 확인; RECEIVED/PROCESSING → NO_COMMIT_PROVEN: 미반영·지연 반영 불가 확인 및 동일 키 봉쇄 |
| ST.WORK_LIFECYCLE | NOT_ACCEPTED | ENDED | NOT_ACCEPTED → ACCEPTED: 정확 수락/승인/입력 버전 및 필요 조건 확인; ACCEPTED → RUNNING: 정확 수락 업무 시작 및 최신 조건 검사; ACCEPTED/RUNNING → FENCING: 오류·권한 상실 등 안전 차단 필요; ACCEPTED/RUNNING → ENDED: 모든 목표 종료 조건 및 자원 차단 의무 인계 확인; 결과 판정 별도; FENCING → ENDED: 새 접근 차단 및 남은 정리 의무/결과 불명 기록 |
| ST.WRITE_ATTEMPT_PHASE | RESERVED | ENDED | RESERVED → IN_FLIGHT: 실행 직전 정확 승인/세션/충돌/정책 검사 통과; RESERVED → ENDED: 전송 전 차단 또는 제한 확정; IN_FLIGHT → ENDED: 해당 시도 새 쓰기 종료; 실제 효과 판정 별도 |
| ST.READ_REQUEST_PHASE | PENDING | OBSERVED, UNAVAILABLE | PENDING → OBSERVED: 정확 요청의 필요 독립 관측 확보; PENDING → UNAVAILABLE: 조회 종료/실패로 필요한 관측 불충분 |
| ST.RIGHT_REQUEST_PHASE | RECEIVED | CLOSED | RECEIVED → VERIFYING: 자격/범위 검증 시작; VERIFYING → PROCESSING: 정확 본인/대리권 및 처리 범위 검증; VERIFYING → CLOSED: 자격 불인정/범위 제한 등 결과 기록; PROCESSING → CLOSED: 처리 종료 근거 및 범위별 결과 기록; 미해결 의무 은폐 금지 |
| ST.INCIDENT_LIFECYCLE | OPEN | CLOSED | OPEN → CLOSED: 정확 기준 미달 사건의 조치·종료 근거 확인 |
| ST.MONITOR_LIFECYCLE | DRAFT | STOPPED | DRAFT → RUNNING: 별도 채택·공개 조회 허용·조건 충족; 기본 범위 아님; RUNNING → BLOCKED: 정책·권한·오류로 새 조회 차단; DRAFT/RUNNING/BLOCKED → STOPPED: 설정 종료, 정리 의무 확인; 재개는 새 설정 |
| ST.WORKSPACE_LIFECYCLE | MANAGED | RETIRED | MANAGED → RETIRED: 조건부 작업 공간 관리 종료 |
| ST.PREP_PHASE | UNPREPARED | ASSESSED | UNPREPARED → PREPARING: 정확 준비 세대 처리 시작; PREPARING → ASSESSED: 정확 검사 결과 기록 완료; 실패/불명 판정도 별도 보존 |
| ST.PREP_DISPOSITION | INCLUDED | EXCLUDED | INCLUDED → HELD: 수락 전 정확 영향 대상 보류; HELD → INCLUDED: 사용자 후속 진행 선택 및 필요한 재검사; INCLUDED/HELD → EXCLUDED: 수락 전 해당 준비에서 제외 |
| ST.APPROVAL_WITHDRAWAL | NOT_WITHDRAWN | WITHDRAWN | NOT_WITHDRAWN → WITHDRAWN: 정확 ACCEPT 승인 철회 가능 조건 충족; 수락 전 |
| ST.EXTRACTION_PHASE | RECEIVED | COMPLETED, FAILED | RECEIVED → RUNNING: 정확 추출 요청 시작; RUNNING → COMPLETED: 정확 추출 후보 집합 생성 완료; RECEIVED/RUNNING → FAILED: 해당 요청 실패·성공 결과 부재 확인 |
| ST.MATERIAL_RECEIVE_PHASE | RECEIVING | RECEIVED, REJECTED | RECEIVING → RECEIVED: 정확 자료 수신 및 자료 객체 생성 확정; RECEIVING → REJECTED: 수신 실패·해당 요청 자료 미생성 확정 |
| ST.EXTERNAL_ACCESS_PHASE | HUMAN | BLOCKED | HUMAN → VERIFYING: 직접 공식 인증 후 정확 문맥 검증 개시; VERIFYING → VERIFIED: owner/account/job/generation/scope/만료 검증; HUMAN/VERIFYING/VERIFIED → BLOCKED: 종료·오류·권한 상실·불일치/만료로 접근 차단 |
| ST.VIEWER_GRANT_LIFECYCLE | ISSUED | CONSUMED, REVOKED | ISSUED → CONSUMED: 정확 owner·generation·purpose·expiry 검증 및 원자적 1회 소비; ISSUED → REVOKED: 미사용 증표 접근 무효화 |

## 7. 교차 불변 조건
- O.LESSON 신규 저장 전 인스턴스 부재; O.NEW_EDIT.OPEN 상태는 저장 레슨 관리 상태 아님.
- O.NEW_EDIT/EXISTING_EDIT.SAVED는 정확 저장 명령 COMMITTED 근거 필요; 요청자의 KNOWLEDGE.UNKNOWN이면 동일 요청 확인, 새 키 재요청 금지.
- O.JOB.WORK_LIFECYCLE.ENDED는 결과 성공 아님. 결과의 일부 확인/불명/미실행 별도.
- O.EXTERNAL_SESSION 접근 차단·시간 만료·폐기 확인 구분. 외부 세션 자원 폐기 UNKNOWN이면 운영 확인; 새 인증으로 소거 금지.
- O.OBSERVATION 조회 실패·불명은 외부 공고 비공개/모집 불가/미발생 확정이 아님. LAST_OBSERVATION 유효 관측 보존.
- 외부 효과 UNKNOWN 또는 정확 변경 영역 DISPUTED이면 새 쓰기/자동 재시도 금지. 정확 근거에 따른 판정/새 승인만.
- E.CHOICE.ACCEPT/권리 진술/공개 결정은 실제 외부 반영 성공이 아님. 승인 유효성/실제 권한/실행 결과 각각 검증.
- 수락은 정확 준비 세대, INCLUDED, 필요한 검토 및 수락 blocker 없음, 유효 승인, 정확 대상과 권한 확인 및 멱등 키 검사와 결합. 수락 후 범위·승인값·입력 변경 금지.
- READY는 검토 준비만 의미; ACCEPT/EXECUTE gate에서 추가 검사 필요. HELD/EXCLUDED/STALE 상태는 각기 독립 원인으로 수락 차단.
- 계정 일치 판정 UNKNOWN/MISMATCH 및 접근 UNKNOWN/DENIED는 외부 쓰기 금지. 신규 계정은 공식 식별 및 활성 연결 중복 확인.
- 추출 결과 COMPLETED라도 후보 없음 가능; 자료/편집 revision 바뀌면 과거 추출 결과의 자동 적용 금지.
- 뷰어 증표 소비와 세션 인증/접근은 다른 상태. 차단된 문맥·종료된 세션 재활성화 금지.
- 자료 수신 실패와 첨부 실패, 외부 플랫폼 업로드 효과 실패는 구별. 결과 불명일 때 중복 생성/쓰기를 피한다.
- 조회 실패·근거 상충과 마지막 유효 관측은 독립. 결과 확인 불명과 실제 외부 상태 혼동 금지.

## 8. 검증과 남은 범위
| 검사 | 결과 |
|---|---|
| source_objects | 155 |
| reviewed_objects | 155 |
| unique_objects | 155 |
| objects_with_own_axes | 33 |
| objects_without_own_axes | 122 |
| object_mapping_missing | 0 |
| object_mapping_extra | 0 |
| old_axes | 49 |
| old_axes_missing | 0 |
| new_axes | 11 |
| total_concepts | 60 |
| total_values | 221 |
| class_counts | {"object_state":20,"context_state":6,"derived_assessment":24,"command_value":1,"legacy_composite_projection":1,"observation_projection":1,"immutable_observation_value":4,"decision_projection":2,"immutable_assessment_value":1} |
| unclassified_axes | 0 |
| unused_axes | 0 |
| unknown_refs | 0 |
| unknown_context_object_refs | 0 |
| invalid_own_refs | 0 |
| invalid_transition_codes | 0 |
| transition_defined | 26 |
| transition_missing | 0 |
| legacy_enum_types | 39 |
| legacy_slots | 2185 |
| prior_axes | 17 |
| conditional_external_refs | 25 |
| external_execution | 0 |

- 사용자 검토 및 확정 승인 필요; 동작 원장 203개 독립 동작/1,123개 계약과 모든 전이의 전수 P04/P05 대조는 아직 미수행.
- 외부 25개 후보별 실제 native 허용값/전이·공식 정책·정확 계정/부모 identity 미확정. 확인 전 실제 쓰기 금지.
- 기존 126개 객체의 세부 값·정확 관계·보존/권리·규격 등의 잔여 검토 사항은 객체별 보존. 상태 연결 검토 완료와 객체 전체 의미 확정은 다름.
- 신규 C.* 문맥 8개는 논리적으로 식별되는 실행/판정 범위. 기존 동작 및 필드의 실제 키/버전 연결은 동작 정규화에서 검증하고 필요 최소 구조만 DB에 반영.
- 조건부/비채택 기능은 기본 서비스 범위에 포함하지 않는다. 구형 혼합 코드의 실제 데이터 변환은 별도 검증. 기존 V0.7 참조 해시 불일치 해결도 별도 확인 필요.

## 9. 작업용 원장
[object-state-review-v0.9.json](./object-state-review-v0.9.json) — 모든 개념 정의·코드·객체 매핑·문맥·전이 후보·기존 추적 정보 포함.
