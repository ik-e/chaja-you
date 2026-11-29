# 용어 검토 색인 V1.3 — 전수 후보 탐색용

기준 `cccf713ecca997bafbc96b4a8c59a6fae2673cc2`. [의미 보완 및 승인 차단 보고](./TERM-SEMANTIC-CLOSEOUT-REVIEW-V1.3.md). 이 색인은 기존 후보를 보기 쉽게 묶었으며 개별 의미 확정/실행 승인 결과가 아니다. 전체 정의 필드와 제약은 V1.2 원문 및 JSON 참조.

## 1. 정의 프로필 155개
### 01 자체 계정·인증 (12)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| VAL.SERVICE_PASSWORD_CREDENTIAL | 자체 비밀번호 인증 정보 | VALUE | CONDITIONAL |
| VAL.SERVICE_OTP_CREDENTIAL | 자체 일회 인증 정보 | VALUE | CONDITIONAL |
| VAL.FEDERATED_CREDENTIAL | 연계 인증 응답 데이터 | VALUE | CONDITIONAL |
| CTX.VISIT | 서비스 접속 문맥 | CONTEXT | PROPOSED |
| OBJ.ACCOUNT | 서비스 계정 | OBJECT | PROPOSED |
| REL.PASSWORD_BINDING | 계정-비밀번호 검증자 연결 | RELATION | CONDITIONAL |
| REL.PROVIDER_BINDING | 계정-연계 인증 주체 연결 | RELATION | CONDITIONAL |
| CTX.AUTH_ATTEMPT | 자체 인증 처리 문맥 | CONTEXT | PROPOSED |
| CTX.SESSION | 자체 인증 세션 문맥 | CONTEXT | PROPOSED |
| OBJ.TERMS_DECISION | 자체 약관 결정 근거 기록 | OBJECT | PROPOSED |
| VAL.SIGNUP_INPUT | 가입 신청 정보 | VALUE | PROPOSED |
| VAL.AUTH_METHOD_OFFER | 제공 인증 방식 목록값 | VALUE | PROPOSED |

### 02 공통 근거·규칙·오류 (3)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.EVIDENCE | 판정 근거 정보 | OBJECT | PROPOSED |
| RULE.RULE | 규칙 버전 | RULE | PROPOSED |
| VAL.ERROR | 오류 정보값 | VALUE | PROPOSED |

### 03 자료·권리·공개 (25)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| VAL.FILE_CONTENT | 파일 내용값 | VALUE | PROPOSED |
| OBJ.MATERIAL_TEXT | 텍스트 제공 자료 | OBJECT | PROPOSED |
| REL.USE_TEXT | 텍스트 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_TEXT | 텍스트 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_TEXT | 텍스트 공개 범위 결정 기록 | OBJECT | PROPOSED |
| OBJ.MATERIAL_IMAGE | 이미지 제공 자료 | OBJECT | PROPOSED |
| REL.USE_IMAGE | 이미지 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_IMAGE | 이미지 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_IMAGE | 이미지 공개 범위 결정 기록 | OBJECT | PROPOSED |
| OBJ.MATERIAL_VIDEO | 영상 제공 자료 | OBJECT | PROPOSED |
| REL.USE_VIDEO | 영상 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_VIDEO | 영상 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_VIDEO | 영상 공개 범위 결정 기록 | OBJECT | PROPOSED |
| OBJ.MATERIAL_AUDIO | 음원 제공 자료 | OBJECT | PROPOSED |
| REL.USE_AUDIO | 음원 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_AUDIO | 음원 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_AUDIO | 음원 공개 범위 결정 기록 | OBJECT | PROPOSED |
| OBJ.MATERIAL_DOCUMENT | 문서 제공 자료 | OBJECT | PROPOSED |
| REL.USE_DOCUMENT | 문서 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_DOCUMENT | 문서 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_DOCUMENT | 문서 공개 범위 결정 기록 | OBJECT | PROPOSED |
| OBJ.MATERIAL_URL | 링크 제공 자료 | OBJECT | PROPOSED |
| REL.USE_URL | 링크 사용 관계 | RELATION | PROPOSED |
| OBJ.RIGHT_URL | 링크 이용 권리 진술 기록 | OBJECT | PROPOSED |
| OBJ.DISCLOSURE_URL | 링크 공개 범위 결정 기록 | OBJECT | PROPOSED |

### 04 레슨 원본·편집 (26)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| VAL.INTERVAL | 현지 시간 범위값 | VALUE | PROPOSED |
| VAL.WEEKLY_SLOT | 요일별 가능 시간값 | VALUE | PROPOSED |
| VAL.SUBJECT | 레슨 분야 분류값 | VALUE | PROPOSED |
| VAL.REGION | 지역 분류값 | VALUE | PROPOSED |
| VAL.PRICE | 저장 가격 조건값 | VALUE | PROPOSED |
| VAL.PRICE_CONVERSION | 가격 환산 결과값 | VALUE | PROPOSED |
| VAL.CAPACITY | 수강 인원 조건값 | VALUE | PROPOSED |
| OBJ.CURRICULUM | 커리큘럼 회차 정보 | OBJECT | PROPOSED |
| OBJ.FAQ | FAQ 항목 정보 | OBJECT | PROPOSED |
| OBJ.PORTFOLIO | 포트폴리오 항목 정보 | OBJECT | PROPOSED |
| OBJ.PACKAGE | 가격 패키지 정보 후보 | OBJECT | PLATFORM_CANDIDATE_BLOCKED |
| OBJ.EXTRA_OPTION | 추가 옵션 정보 후보 | OBJECT | PLATFORM_CANDIDATE_BLOCKED |
| VAL.LESSON_CONTENT | 저장 레슨 내용값 | VALUE | PROPOSED |
| OBJ.LESSON | 저장 레슨 | OBJECT | PROPOSED |
| OBJ.NEW_EDIT | 신규 레슨 편집본 | OBJECT | PROPOSED |
| OBJ.EXISTING_EDIT | 기존 레슨 편집본 | OBJECT | PROPOSED |
| VAL.SEARCH_FILTER | 조회 검색 조건값 | VALUE | CONDITIONAL |
| VAL.PRICE_EDIT | 편집 가격 조건값 | VALUE | PROPOSED |
| VAL.LESSON_EDIT_CONTENT | 레슨 편집 내용값 | VALUE | PROPOSED |
| OBJ.SAVE_NEW_REQUEST | 신규 레슨 저장 요청 정보 | OBJECT | PROPOSED |
| OBJ.SAVE_EXISTING_REQUEST | 기존 레슨 저장 요청 정보 | OBJECT | PROPOSED |
| VAL.LESSON_EDIT_DIFF | 레슨 변경 차이값 | VALUE | PROPOSED |
| VAL.LESSON_DELETE_IMPACT | 레슨 관리 종료 영향값 | VALUE | PROPOSED |
| OBJ.EXTRACT | 추출 후보값 정보 | OBJECT | PARAMETERIZED_CANDIDATE |
| OBJ.CONFLICT | 편집 충돌 정보 | OBJECT | PARAMETERIZED_CANDIDATE |
| OBJ.ALTERNATIVE | 대체 후보값 정보 | OBJECT | PARAMETERIZED_CANDIDATE |

### 05 외부 계정·접근 (12)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| VAL.EXTERNAL_PASSWORD_CREDENTIAL | 외부 비밀번호 인증 정보 | VALUE | EXTERNAL_DIRECT |
| CTX.EXTERNAL_AUTH | 외부 인증 처리 문맥 | CONTEXT | PROPOSED |
| OBJ.EXTERNAL_ACCOUNT | 외부 계정 식별 정보 | OBJECT | EXTERNAL_BLOCKED |
| CTX.EXTERNAL_SESSION | 업무용 외부 인증 세션 문맥 | CONTEXT | EXTERNAL_BLOCKED |
| REL.ACCOUNT_LINK | 계정 관리 연결 | RELATION | INCLUDED_RELATION_ACTUAL_EXTERNAL_BLOCKED |
| OBJ.ACCESS_CHECK | 내부 접근 검사 근거 기록 | OBJECT | PROPOSED |
| OBJ.EXT_PERMISSION | 외부 권한 검사 근거 기록 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.PREREQUISITE | 외부 선행 요건 검사 근거 기록 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.SESSION_CLEANUP | 외부 세션 정리 근거 기록 | OBJECT | PROPOSED |
| VAL.EXTERNAL_OTP_CREDENTIAL | 외부 일회 인증 정보 | VALUE | EXTERNAL_DIRECT |
| VAL.EXTERNAL_VERIFICATION_DOCUMENT | 외부 공식 자격 제출 정보 | VALUE | EXTERNAL_DIRECT |
| VAL.DIRECT_PREREQUISITE_INPUT | 외부 직접 수행 요건 참조값 | VALUE | EXTERNAL_DIRECT |

### 06 외부 플랫폼별 참조 (25)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.EXT_KMONG_PRODUCT | 크몽 서비스 상품 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_KMONG_PACKAGE | 크몽 가격 패키지 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_KMONG_OPTION | 크몽 가격 옵션 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_KMONG_EXPERT_PROFILE | 크몽 전문가 소개 프로필 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_TALING_CLASS | 탈잉 클래스 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_TALING_TUTOR_PROFILE | 탈잉 튜터 프로필 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_TALING_CURRICULUM_SESSION | 탈잉 커리큘럼 회차 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_TALING_SCHEDULE | 탈잉 클래스 일정 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_SOOMGO_PROFILE | 숨고 고수 프로필 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_SOOMGO_SERVICE_REL | 숨고 제공 서비스 관계 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_PROFILE | 프람피 전문가 프로필 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_FIELD_REL | 프람피 제공 레슨 분야 관계 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_CURRICULUM | 프람피 커리큘럼 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_PRICE_ENTRY | 프람피 시간별 비용 항목 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_PORTFOLIO_ITEM | 프람피 포트폴리오 항목 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_FAQ_ANSWER | 프람피 FAQ 답변 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_EDUCATION_ENTRY | 프람피 학력 항목 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_TRAINING_ENTRY | 프람피 교육 이수 항목 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_PROMPIE_CAREER_ENTRY | 프람피 경력 항목 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_MULE_POST | 뮬 개인레슨 게시글 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_MULE_BOARD | 뮬 개인레슨 게시판 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_HIPHOPPLAYA_POST | 힙합플레이야 홍보 게시글 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_HIPHOPPLAYA_BOARD | 힙합플레이야 홍보 게시판 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_HIPHOPLE_POST | 힙합LE 레슨 장터 게시글 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EXT_HIPHOPLE_CATEGORY | 힙합LE 레슨 분류 식별 정보 후보 | OBJECT | EXTERNAL_BLOCKED |

### 07 플랫폼 대상·규격·연결 (7)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.TARGET_OBSERVATION | 외부 대상 식별 근거 기록 | OBJECT | EXTERNAL_BLOCKED |
| REL.LESSON_LINK | 레슨 관리 관계 | RELATION | EXTERNAL_BLOCKED |
| RULE.SUPPORT_RULE | 플랫폼 업무 지원 규칙 | RULE | PROPOSED |
| RULE.NATIVE_FIELD_SPEC | 외부 필드 규격 | RULE | EXTERNAL_BLOCKED |
| VAL.PLATFORM_CATEGORY | 플랫폼 분류값 | VALUE | EXTERNAL_BLOCKED |
| OBJ.LINK_REQUEST | 레슨 관리 연결 요청 정보 | OBJECT | PROPOSED |
| VAL.LINK_REMOVE_IMPACT | 관리 관계 해제 영향값 | VALUE | PROPOSED |

### 08 업무 준비·입력안 (11)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| VAL.SELECTION | 업무 범위 정보 | VALUE | PROPOSED |
| OBJ.JOB | 업무 정보 | OBJECT | PROPOSED |
| OBJ.GOAL | 업무 목표 정보 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.INPUT_PLAN | 플랫폼 입력안 | OBJECT | PROPOSED |
| OBJ.INPUT_EDIT | 플랫폼 입력안 편집본 | OBJECT | PROPOSED |
| OBJ.INPUT_CHECK | 필드 검사 근거 기록 | OBJECT | PROPOSED |
| OBJ.QUESTION | 정보 보완 질문 정보 | OBJECT | PROPOSED |
| OBJ.APPLY_DECISION | 보완값 적용 범위 결정 기록 | OBJECT | PROPOSED |
| VAL.DIFF | 외부 정보 변경 차이값 | VALUE | PROPOSED |
| OBJ.DIRECT_DRAFT | 직접 수행용 작성안 | OBJECT | INCLUDED_INTERNAL_ONLY_IF_VERIFIED |
| OBJ.INPUT | 플랫폼 입력 후보값 정보 | OBJECT | PARAMETERIZED_CANDIDATE |

### 09 승인·수락·실행 (7)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.SNAPSHOT | 승인·실행용 고정 입력 정보 | OBJECT | PROPOSED |
| OBJ.INFO_APPROVAL | 정보 승인 결정 기록 | OBJECT | PROPOSED |
| OBJ.EXEC_APPROVAL | 실행 승인 결정 기록 | OBJECT | PROPOSED |
| OBJ.EXEC_CHECK | 업무 조건 검사 근거 기록 | OBJECT | PROPOSED |
| OBJ.ACCEPTED_EXECUTION | 업무 수락 근거 기록 | OBJECT | PROPOSED |
| CTX.WRITE_ATTEMPT | 외부 쓰기 처리 문맥 | CONTEXT | EXTERNAL_BLOCKED |
| OBJ.EXEC_REQUEST | 업무 실행 요청 정보 | OBJECT | PROPOSED |

### 10 관측·결과·후속 (8)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.OBSERVATION | 외부 관측 근거 기록 | OBJECT | EXTERNAL_BLOCKED |
| OBJ.EFFECT_RESULT | 개별 외부 효과 판정 기록 | OBJECT | PROPOSED |
| JDG.LAST_OBSERVATION | 최근 유효 관측 선택 판정 | ASSESSMENT | PROPOSED |
| VAL.OBS_CHANGE | 외부 관측 차이값 | VALUE | PROPOSED |
| OBJ.ISSUE | 업무 문제 정보 | OBJECT | PROPOSED |
| VAL.FOLLOWUP | 후속 조치 후보값 | VALUE | PROPOSED |
| OBJ.JOB_RESULT | 업무 결과 근거 기록 | OBJECT | PROPOSED |
| VAL.JOB_HISTORY | 업무 이력 조회값 | VALUE | PROPOSED |

### 11 권리 요청·운영 (8)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.RIGHT_REQUEST | 개인정보 권리 요청 정보 | OBJECT | PROPOSED |
| OBJ.RIGHT_RESULT | 개인정보 권리 처리 근거 기록 | OBJECT | PROPOSED |
| RULE.QUALITY_RULE | 운영 품질 기준 | RULE | PROPOSED |
| OBJ.QUALITY_SAMPLE | 운영 지표 측정 근거 기록 | OBJECT | PROPOSED |
| OBJ.OPS_INCIDENT | 운영 사건 정보 | OBJECT | PROPOSED |
| OBJ.OPS_RESPONSE | 운영 조치 근거 기록 | OBJECT | PROPOSED |
| VAL.RIGHT_SCOPE | 개인정보 권리 범위값 | VALUE | PROPOSED |
| VAL.RETENTION_NOTICE | 보존 제한 안내 정보 | VALUE | PROPOSED |

### 12 미채택·별도 확장 (11)
| ID | 정확 용어 | 분류 | 범위 |
|---|---|---|---|
| OBJ.EXTERNAL_TERMS | 외부 약관 결정 보고 기록 | OBJECT | NOT_ADOPTED_DIRECT_REPORT_RECORD |
| OBJ.DIRECT_REPORT | 외부 직접 수행 보고 기록 | OBJECT | NOT_ADOPTED_DIRECT_REPORT_RECORD |
| OBJ.MONITOR | 자동 조회 설정 정보 | OBJECT | NOT_ADOPTED |
| OBJ.RETENTION_APPROVAL | 인증 유지 승인 결정 기록 | OBJECT | NOT_ADOPTED |
| OBJ.MONITOR_ALERT | 자동 조회 알림 전달 기록 | OBJECT | NOT_ADOPTED |
| OBJ.WORKSPACE | 작업 공간 정보 | OBJECT | NOT_ADOPTED |
| VAL.MONITOR_EDIT | 자동 조회 편집 내용값 | VALUE | NOT_ADOPTED |
| RULE.MONITOR_ALERT_RULE | 자동 조회 알림 조건 규칙 | RULE | NOT_ADOPTED |
| OBJ.OPS_INQUIRY | 운영 문의 요청 정보 | OBJECT | NOT_ADOPTED_ADMIN_PRODUCT_FEATURE |
| VAL.MONITOR_RISK | 인증 유지 위험 안내 정보 | VALUE | NOT_ADOPTED |
| OBJ.MONITOR_CLEANUP | 자동 조회 정리 근거 기록 | OBJECT | NOT_ADOPTED |

## 2. 상태·값·판정 60개
| 축 | 분류 | 귀속 | 허용값/결과 |
|---|---|---|---|
| ST.VISIT_LIFECYCLE | STATE | CTX.VISIT | OPEN, CLOSED |
| ST.ACCOUNT_LIFECYCLE | STATE | OBJ.ACCOUNT | OPEN, DELETION_PENDING, CLOSED |
| ST.ACCOUNT_ACCESS_POLICY | STATE | OBJ.ACCOUNT | ENABLED, LOCKED |
| ST.CREDENTIAL_BINDING | STATE | REL.PASSWORD_BINDING \| REL.PROVIDER_BINDING | BOUND, REVOKED |
| ST.AUTH_ATTEMPT_PHASE | STATE | CTX.AUTH_ATTEMPT \| CTX.EXTERNAL_AUTH | STARTED, CHALLENGE_REQUIRED, ENDED |
| JDG.KNOWLEDGE | ASSESSMENT | CTX.RESULT_CHECK | "" |
| ST.SESSION_GRANT | STATE | CTX.SESSION \| CTX.EXTERNAL_SESSION | ISSUED, BLOCKED |
| JDG.TIME_VALIDITY | ASSESSMENT | expires_at 또는 until에서 파생 | "" |
| JDG.SESSION_ACCESS | ASSESSMENT | 세션 부여·만료·권한 검사에서 파생 | "" |
| JDG.CLEANUP_KNOWLEDGE | ASSESSMENT | 종료 조건·실제 자원 할당/폐기 근거·CTX.RESULT_CHECK에서 파생 | "" |
| ST.LESSON_MANAGEMENT | STATE | OBJ.LESSON | MANAGED, RETIRED |
| ST.EDIT_LIFECYCLE | STATE | OBJ.NEW_EDIT \| OBJ.EXISTING_EDIT \| OBJ.INPUT_EDIT | OPEN, SAVED, DISCARDED |
| JDG.EDIT_DIRTY | ASSESSMENT | 편집값 비교에서 파생 | "" |
| JDG.FIELD_PRESENCE | ASSESSMENT | LF 및 정확 저장/편집 슬롯 | "" |
| VAL.FIELD_EDIT_INTENT | VALUE | 편집 변경 명령의 정확 필드 슬롯; 객체 자체 상태 아님 | "" |
| JDG.FIELD_CHECK_RESULT | ASSESSMENT | OBJ.INPUT_CHECK 및 기타 검사 근거에서 파생 | "" |
| JDG.VALUE_COMPLETENESS | ASSESSMENT | 복합값 필수 구성에서 파생 | "" |
| JDG.SCOPED_MEMBERSHIP | ASSESSMENT | 실제 소속 관계에서 파생 | "" |
| ST.MATERIAL_RETENTION | STATE | O.MATERIAL_* | RETAINED, REMOVED |
| JDG.RELATION_LIFECYCLE | ASSESSMENT | REL.ACCOUNT_LINK \| REL.LESSON_LINK \| O.USE_*의 현재 관계 정본 | "" |
| JDG.MATERIAL_USE_PERMISSION | ASSESSMENT | 권리 진술·공개 결정·공식 정책에서 파생 | "" |
| JDG.VERSION_RELATION | ASSESSMENT | 현재 버전/참조 관계에서 파생 | "" |
| ST.SELECTION_LIFECYCLE | STATE | CTX.SELECTION | OPEN, REMOVED |
| JDG.PREPARATION | ASSESSMENT | OBJ.JOB의 준비 버전; 새 독립 축 및 참조 관계에서 파생 | "" |
| JDG.PREPARATION_BLOCKERS | ASSESSMENT | 정확 준비/수락/실행 문맥의 필요한 검사에서 파생 | "" |
| JDG.TARGET_RESOLUTION | ASSESSMENT | OBJ.GOAL/VAL.SELECTION의 정확 목표·대상 판정 문맥 | "" |
| JDG.APPROVAL_APPLICABILITY | ASSESSMENT | 정확 승인 결정/현재 대상·버전·범위·평가시점 | "" |
| ST.COMMAND_COMMIT | STATE | CTX.INTERNAL_COMMAND + 정확 요청 정보 | RECEIVED, PROCESSING, COMMITTED, REJECTED, NO_COMMIT_PROVEN |
| ST.WORK_LIFECYCLE | STATE | CTX.WORK_EXECUTION | ACCEPTED, RUNNING, FENCING, ENDED |
| ST.WRITE_ATTEMPT_PHASE | STATE | CTX.WRITE_ATTEMPT | RESERVED, IN_FLIGHT, ENDED |
| JDG.EFFECT_ASSESSMENT | ASSESSMENT | 정확 목표·논리 효과·시도별 OBJ.EFFECT_RESULT의 최신 근거 판정 | "" |
| ST.READ_REQUEST_PHASE | STATE | CTX.READ_REQUEST | PENDING, ENDED |
| JDG.OBSERVATION_QUALITY | ASSESSMENT | OBJ.OBSERVATION/OBJ.TARGET_OBSERVATION의 정확 관측 기록과 CTX.READ_REQUEST 최신 시도 투영 | "" |
| VAL.OBS_RECEIPT | VALUE | OBJ.OBSERVATION.receipt | "" |
| VAL.OBS_REVIEW | VALUE | OBJ.OBSERVATION.review | "" |
| VAL.OBS_PUBLICATION | VALUE | OBJ.OBSERVATION.publication | "" |
| VAL.OBS_RECRUITMENT | VALUE | OBJ.OBSERVATION.recruitment | "" |
| JDG.NATIVE_STATE_KNOWLEDGE | ASSESSMENT | 공식 native 관측 기록/최신 투영 | "" |
| JDG.RECRUITMENT_GOAL_ASSESSMENT | ASSESSMENT | 개별 목표와 관측에서 파생 | "" |
| JDG.JOB_RESULT_ASSESSMENT | ASSESSMENT | OBJ.JOB의 정확 승인 목표별 OBJ.JOB_RESULT 최신 투영 | "" |
| JDG.EFFECT_DISPUTE | ASSESSMENT | CTX.EFFECT_SCOPE의 활성 분쟁 episode | "" |
| JDG.ISSUE_RESOLUTION | ASSESSMENT | OBJ.ISSUE \| OBJ.QUESTION의 현재 해결 판정; 불변 발생/검사 기록에서 파생 | "" |
| VAL.VALUE_DECISION | VALUE | OBJ.EXTRACT \| OBJ.ALTERNATIVE | "" |
| VAL.CONFLICT_CHOICE | VALUE | OBJ.CONFLICT | "" |
| ST.RIGHT_REQUEST_PHASE | STATE | CTX.RIGHT_PROCESS | RECEIVED, VERIFYING, PROCESSING, CLOSED |
| VAL.RIGHT_RESULT_ASSESSMENT | VALUE | OBJ.RIGHT_RESULT | "" |
| ST.INCIDENT_LIFECYCLE | STATE | CTX.OPS_INCIDENT_RESPONSE | OPEN, CLOSED |
| ST.MONITOR_LIFECYCLE | STATE | CTX.MONITOR_RUN | DRAFT, RUNNING, BLOCKED, STOPPED |
| ST.WORKSPACE_LIFECYCLE | STATE | OBJ.WORKSPACE | MANAGED, RETIRED |
| ST.PREP_PHASE | STATE | CTX.JOB_PREPARATION | UNPREPARED, PREPARING, ASSESSED |
| VAL.PREP_DISPOSITION | VALUE | 정확 목표/영향 범위의 처분 결정, CTX.JOB_PREPARATION | "" |
| JDG.PREP_READINESS | ASSESSMENT | OBJ.JOB 준비 세대의 검사 결과 | "" |
| JDG.ACCOUNT_MATCH | ASSESSMENT | CTX.EXTERNAL_AUTH/CTX.EXTERNAL_SESSION/CTX.EXTERNAL_ACCESS의 예상 계정과 검증 근거 | "" |
| JDG.APPROVAL_WITHDRAWAL | ASSESSMENT | 정확 승인 기록+CTX.APPROVAL_REVOCATION | "" |
| JDG.WRITE_CLAIM | ASSESSMENT | CTX.EFFECT_SCOPE의 활성 쓰기 예약 | "" |
| JDG.EFFECT_WRITE_BLOCKERS | ASSESSMENT | CTX.EFFECT_SCOPE의 현재 검사 | "" |
| ST.EXTRACTION_PHASE | STATE | CTX.EXTRACTION_RUN | RECEIVED, RUNNING, ENDED |
| ST.MATERIAL_RECEIVE_PHASE | STATE | CTX.MATERIAL_RECEIVE | RECEIVING, ENDED |
| ST.EXTERNAL_ACCESS_PHASE | STATE | CTX.EXTERNAL_ACCESS | HUMAN, VERIFYING, VERIFIED, BLOCKED |
| ST.VIEWER_GRANT_LIFECYCLE | STATE | CTX.VIEWER_GRANT | ISSUED, CONSUMED, REVOKED |


## 3. 기존 동작 개념 228개 (효과별 분류)
### ACCEPT_REQUEST (1)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.ACCEPT_EXECUTION | 승인된 업무 수락 | TARGET_GAP | 실행 요청·목표별 승인 입력·멱등키 연결 |

### CREATE_DATA (11)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.CREATE_ACCOUNT | 검증된 가입 계정 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.START_NEW_EDIT | 신규 레슨 편집 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.START_EXISTING_EDIT | 기존 레슨 편집 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SAVE_NEW | 신규 레슨 최초 저장 | TARGET_GAP | 정확 신규 저장 요청·멱등키 연결 |
| B.SNAPSHOT | 준비·승인에 필요한 레슨 값 고정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_GOAL | 정확 외부 업무 목표 구성 | TARGET_GAP | 신규 slot과 기존 대상 구별 |
| B.CREATE_INPUT_PLAN | 플랫폼 입력안 버전 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_QUESTION | 보완 질문 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_ISSUE | 업무 문제 기록 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_OPS_INCIDENT | 운영 기준 미달 사건 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.START_INPUT_EDIT | 입력안 편집 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |

### CREATE_RELATION (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.BIND_PASSWORD | 가입 계정의 비밀번호 검증자 연결 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_LINK | 레슨-외부 모집 대상 내부 연결 생성 | TARGET_GAP | 연결 요청과 안정 외부 대상 identity 연결 |
| N.B.ATTACH_MATERIAL | 자료 사용 관계 추가 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### DERIVE_CANDIDATE (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.CREATE_FOLLOWUP | 허용된 후속 조치 후보 구성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.EXTRACT_VALUE | 추출 후보 생성 | KEEP_TYPED_PENDING_CONTRACT | 정확 자료·추출 세대·필드·편집 버전 연결; 후보 결정과 저장 분리. |
| N.B.BUILD_PLATFORM_VALUE | 플랫폼 입력 후보 생성 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### DERIVE_PROJECTION (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.UPDATE_LAST_OBS | 마지막 유효 관측 참조 갱신 | PROJECTION_REVIEW | 차원별 최신 유효 관측 재계산; 직접 정본 갱신 제거 후보 |
| B.CREATE_LAST_OBS | 최초 유효 관측 참조 생성 | PROJECTION_REVIEW | 최근 유효 관측 파생 선택; 별도 영구 생성 제거 후보 |
| B.BUILD_JOB_HISTORY | 업무 이력 조회 구성 | PROJECTION_REVIEW | 업무 이력 조회값 구성; 영구 이력 객체 아님 |

### DIRECT_EXTERNAL_PROCEDURE (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.DIRECT_SIGNUP | 외부 공식 계정 가입 절차 직접 수행 | BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |
| B.DIRECT_SETTLEMENT | 외부 공식 정산 설정 직접 수행 | BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |
| B.DIRECT_REGISTRATION | 내부 작성안으로 직접 등록 후보 | BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |

### DISPOSE_RESOURCE (1)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.DISCARD_EXTERNAL_SESSION | 업무용 외부 세션 폐기 | BOUNDARY | 정확 자원 generation과 폐기 확인 |

### END_CONTEXT (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.REVOKE_SESSION | 서비스 세션 무효화 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.FINISH_JOB | 대상별 업무 종료 결과 생성 | SPLIT | 실행 문맥 종료 / 목표별 결과 기록 및 집계 분리. 등록 성공과 구별. |
| B.BLOCK_EXTERNAL_SESSION | 업무용 외부 세션 접근 차단 | BOUNDARY | 접근 차단과 폐기 구별 |

### END_OBJECT (4)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.DISCARD_NEW | 신규 편집 폐기 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DISCARD_EXISTING | 기존 미저장 편집 폐기 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DELETE_LESSON | 저장 레슨 내부 삭제 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DISCARD_INPUT_EDIT | 미저장 입력안 편집 폐기 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |

### EVALUATE (23)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.VERIFY_PASSWORD | 자체 로그인 자격 검증 | BOUNDARY | 자격 검증과 비밀 폐기 안전 경계 |
| B.VERIFY_PROVIDER | 공식 인증 응답 검증 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.VERIFY_OTP | 서비스 일회 인증 코드 검증 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CHECK_ACCESS | 서비스 계정 접근 권한 판정 | TARGET_GAP | 정확 동작 ID·대상·슬롯·범위 추가 |
| B.PRICE_CONVERT | 가격 조건 환算 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RECORD_EXTERNAL_AUTH | 외부 인증 결과 확인 | SPLIT | 외부 인증 결과를 관측한다 / 근거를 기록한다 / 업무 접근 조건을 검증한다. |
| B.IDENTIFY_EXTERNAL_ACCOUNT | 공식 외부 계정 식별 | BOUNDARY | 계정 관측과 안정 식별 판정 분리 |
| B.CHECK_EXTERNAL_PERMISSION | 외부 업무 권한 검증 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CHECK_PREREQUISITE | 공식 외부 선행 요건 판정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_DIFF | 외부 기존 정보와 변경 예정 정보 비교 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.INVALIDATE_APPROVAL | 승인 적용 불가 상태 반영 | PROJECTION_REVIEW | 승인 적용 가능성 재판정; 승인 원기록 state 직접 수정 제거 후보 |
| B.CHECK_EXECUTION | 정확 업무 실행 조건 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.JUDGE_EFFECT | 목표 외부 효과 발생 여부 판정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.COMPARE_OBSERVATIONS | 동일 대상 상태 변화 비교 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.VERIFY_CLEANUP | 접근 차단 및 세션 폐기 검증 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.VERIFY_RIGHT_SCOPE | 정보 권리 요청 범위 및 자격 판정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.BUILD_LESSON_EDIT_DIFF | 레슨 저장본·편집 및 준비 영향 비교 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CALCULATE_DELETE_IMPACT | 저장 레슨 삭제 영향 검사 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CALCULATE_LINK_IMPACT | 관리 연결 해제 영향 검사 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.CHECK_REQUIRED | 필수값 검사 | KEEP_TYPED_PENDING_CONTRACT | 후보 부재도 검사 대상. 정확 필드 슬롯·규칙·검사 종류 연결. |
| N.B.CHECK_FORMAT | 형식 검사 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.CHECK_SOURCE | 근거 검사 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.CHECK_CONFLICT | 충돌 검사 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### MAKE_DECISION (14)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.DECIDE_TERMS | 서비스 약관 동의 결정 | BOUNDARY | 사용자 의사와 내부 결정 기록 반영 분리 |
| B.DECIDE_APPLY_SCOPE | 보완값 적용 범위 결정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REJECT_EXTERNAL_ACCOUNT | 외부 계정 후보 거절 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DIRECT_TERMS_DECISION | 외부 공식 약관 동의 결정 | BOUNDARY | 외부 의사 전달과 공식 효력·내부 보고 구별 |
| B.REJECT_TARGET | 외부 등록 대상 후보 거절 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DECIDE_INFO | 최종 등록·변경 정보 승인 결정 | BOUNDARY | 사용자 승인 의사와 내부 기록 확정 분리 |
| B.DECIDE_EXEC | 실행 범위 승인 결정 | BOUNDARY | 사용자 승인 의사·내부 반영·수락 분리 |
| B.SET_HELD | 업무 보류 상태 반영 | PROJECTION_REVIEW | 정확 영향 범위의 처분 적용; JOB 혼합 state 직접 갱신 제거 |
| B.SET_EXCLUDED | 수락 전 업무 제외 상태 반영 | PROJECTION_REVIEW | 정확 영향 범위의 처분 적용; 수락 후 금지 |
| B.DECIDE_RETENTION | 인증 유지 승인 결정 후보 | BOUNDARY | 조건부 결정과 실제 인증 유지 분리 |
| N.B.DECIDE_EXTRACT_VALUE | 추출 후보 사용 결정 | KEEP_TYPED_PENDING_CONTRACT | 정확 자료·추출 세대·필드·편집 버전 연결; 후보 결정과 저장 분리. |
| N.B.DECIDE_CONFLICT | 저장 버전 충돌 해결값 선택 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.DECIDE_ALTERNATIVE | 대체 후보 사용 결정 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.DECIDE_MATERIAL_DISCLOSURE | 자료 공개 범위 결정 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### MODIFY_DATA (4)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.SAVE_EXISTING | 기존 레슨 변경 저장 | TARGET_GAP | 정확 기존 저장 요청·기준 버전·멱등키 연결 |
| B.SET_ACCOUNT | 수락 전 업무 선택 계정 반영 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_TARGET | 수락 전 업무 기존 대상 반영 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.SET_EDIT_VALUE | 편집값 반영 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### MULTI_EFFECT_REVIEW (1)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.OPS_RESPONSE | 운영 사건 조사·조치 기록 | SPLIT | 운영 사건을 조사한다 / 조치한다 / 근거를 기록한다. |

### NAVIGATE (11)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.VISIT | 서비스 접속 | SPLIT | 사용자가 서비스에 접속한다 / 내부 시스템이 접속 문맥을 개시한다. |
| B.OPEN_EXTERNAL_URL | 확인된 외부 게시 주소 열기 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.OPEN_DIRECT_PLATFORM | 외부 공식 화면 이동 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.LEAVE_NEW_EDIT | 레슨 편집 문맥 이탈 — NEW | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CONTINUE_NEW_EDIT | 미저장 레슨 편집 계속 — NEW | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.LEAVE_EXISTING_EDIT | 레슨 편집 문맥 이탈 — EXISTING | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CONTINUE_EXISTING_EDIT | 미저장 레슨 편집 계속 — EXISTING | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RETURN_DRAFT_JOB | 직접 작성안에서 준비 문맥 복귀 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.LEAVE_INPUT_EDIT | 입력안 편집 문맥 이탈 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CONTINUE_INPUT_EDIT | 입력안 편집 계속 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RETURN_HOME | 서비스 홈 문맥 복귀 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |

### OBSERVE (3)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.OBSERVE_TARGET | 기존 외부 대상 식별 관측 생성 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.OBSERVE_STATUS | 정확 외부 대상 최신 상태 독립 조회 | SPLIT | 내부 조회 요청 / 외부 응답 / 내부 관측 근거 기록 및 판정 분리. |
| B.MEASURE_QUALITY | 운영 품질 지표 측정 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |

### PROVIDE_DATA (22)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.SUBMIT_PASSWORD | 자체 로그인 인증 정보 제출 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SUBMIT_OTP | 서비스 일회 코드 제출 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SUBMIT_FEDERATED | 공식 인증 연계 응답 전달 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DIRECT_EXTERNAL_PASSWORD | 외부 공식 로그인 입력 | BOUNDARY | 공식 외부 입력; 내부 비밀 수신 없음 |
| B.DIRECT_EXTERNAL_OTP | 외부 공식 추가 인증 입력 | BOUNDARY | 공식 외부 입력; 내부 코드 수신 없음 |
| B.DIRECT_VERIFICATION_DOCUMENT | 공식 외부 증빙 제출 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REPORT_DIRECT | 외부 공식 직접 수행 사실 보고 | BOUNDARY | 보고 전달과 기록 생성, 독립 확인 구별 |
| B.SEARCH_LESSON | 레슨 목록 검색 조건 전달 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SEARCH_EXTERNAL | 외부 대상 검색 조건 전달 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_TARGET | 조건부 MONITOR_TARGET 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_FIELDS | 조건부 MONITOR_FIELDS 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_START | 조건부 MONITOR_START 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_END | 조건부 MONITOR_END 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_INTERVAL | 조건부 MONITOR_INTERVAL 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_ALERT_RULE | 조건부 MONITOR_ALERT_RULE 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_CHANNEL | 조건부 MONITOR_CHANNEL 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SET_MONITOR_METHOD | 조건부 MONITOR_METHOD 설정 의도 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.PROVIDE_IDENTITY_EVIDENCE | 비민감 대상 확인 자료 제공 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.PROVIDE_EDIT_VALUE | 편집값 제공 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.PROVIDE_PLATFORM_VALUE | 플랫폼 입력 후보값 제공 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.PROVIDE_MATERIAL | 자료 제공 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.DECLARE_MATERIAL_RIGHT | 자료 이용 권리 진술 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### READ_DATA (45)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.READ_SUPPORT | 서비스 이용 안내 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_AUTH_ERROR | 인증 실패 사유 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.LIST_LESSONS | 소유 레슨 목록 조회 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_LESSONS | 저장 레슨 목록 확인 | TARGET_GAP | 목록 조회값과 레슨 인스턴스 및 빈 목록 구별 |
| B.READ_LESSON | 저장 레슨 내용 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_SUPPORT_AUTH | 플랫폼 지원 범위와 제약 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_INPUT_PLAN | 플랫폼 입력안 검토 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_INPUT_CHECK | 입력 검증 문제 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_QUESTION | 보완 질문 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_PRICE_CONVERSION | 가격 단위·환산 결과 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_EXTERNAL_ACCOUNT | 인증된 외부 계정 식별 정보 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_PERMISSION | 외부 권한 제한 판정 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DIRECT_TERMS_READ | 외부 공식 약관 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_TARGET | 외부 대상 후보 및 식별 근거 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_DIFF | 변경 전후 차이 및 영향 검토 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_INFO_APPROVAL | 최종 정보 승인 대상 검토 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_EXEC_SCOPE | 최종 업무 범위 및 확인 읽기 범위 검토 | BOUNDARY | 정확 목표·입력 버전·계정·읽기 범위 |
| B.READ_JOB | 대상별 업무 진행 상태 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_JOB_RESULT | 업무 결과 확인 | BOUNDARY | 목표 종류별 결과; 종료와 성공 구별 |
| B.READ_EFFECT | 업무 외부 효과 근거 검토 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_LAST_OBS | 마지막 유효 외부 조회 정보 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_OBSERVATION | 외부 조회 결과 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_ISSUE | 업무 문제 및 제한 사유 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_FOLLOWUP | 후속 조치 후보 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_CLEANUP | 외부 세션 정리 결과 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_RIGHT_RESULT | 정보 권리 처리 결과 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_OPS | 운영 문의 처리 상태 확인 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_SAVE_NEW | 레슨 저장 요청 처리 결과 확인 — NEW | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_SAVE_EXISTING | 레슨 저장 요청 처리 결과 확인 — EXISTING | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_LESSON_EDIT_DIFF | 레슨 변경 차이·준비 영향 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_LINK_REQUEST | 내부 연결 요청 처리 결과 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_EXEC_REQUEST | 실행 요청 수락 상태 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_JOB_HISTORY | 업무 이력 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_DIRECT_DRAFT | 제한 업무 직접 작성안 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_DELETE_IMPACT | 레슨 삭제 영향 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_LINK_IMPACT | 관리 연결 해제 영향 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_PRIVACY_RULE | 서비스 설정·권리 안내 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_ACCOUNT_LINK | 외부 계정 관리 정보 열람 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_MONITOR_RISK | 인증 유지 위험·기간 확인 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_MONITOR_CONFIG | 자동 조회 설정·운영 상태 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_MONITOR_ISSUE | 자동 조회 실패·종료 제한 사유 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_MONITOR_ALERT | 상태 변화 알림과 관측 근거 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_MONITOR_CLEANUP | 자동 조회 종료 및 인증 정리 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.READ_RETENTION_NOTICE | 자료·계정·개인정보 보존 제한 확인 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.READ_PLATFORM_VALUE | 플랫폼 입력 후보 조회 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### RECEIVE_DATA (1)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| N.B.RECEIVE_MATERIAL | 자료 수신 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### RECEIVE_REQUEST (4)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.RECEIVE_SAVE_NEW | 레슨 저장 요청 수신 — NEW | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RECEIVE_SAVE_EXISTING | 레슨 저장 요청 수신 — EXISTING | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RECEIVE_LINK_REQUEST | 내부 연결 요청 수신 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RECEIVE_EXEC_REQUEST | 실행 요청 수신 기록 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |

### REMOVE_RELATION (2)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.REMOVE_LINK | 내부 관리 연결 해제 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.DETACH_MATERIAL | 자료 사용 관계 제거 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### REQUEST (49)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.START_SIGNUP | 가입 요청 전달 | SPLIT | 가입 신청 정보를 전달한다 / 가입 목적 인증 문맥을 개시한다. |
| B.START_RECOVERY | 계정 복구 인증 시작 | SPLIT | 복구 요청을 전달한다 / 복구 인증 문맥을 개시한다. |
| B.LOGOUT | 서비스 로그아웃 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_NEW_EDIT | 신규 레슨 작성 시작 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_EXISTING_EDIT | 기존 레슨 편집 시작 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SAVE_NEW_REQUEST | 신규 레슨 저장 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SAVE_EXISTING_REQUEST | 기존 레슨 저장 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_DELETE_LESSON | 저장 레슨 삭제 의사 전달 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.PREPARE_REQUEST | 대상별 업무 준비 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.START_EXTERNAL_AUTH_REQUEST | 업무용 외부 인증 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CANCEL_EXTERNAL_AUTH | 진행 중 외부 인증 취소 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_TARGET_LOOKUP | 기존 외부 대상 식별 조회 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_LINK | 레슨-외부 모집 대상 내부 연결 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REMOVE_LINK_REQUEST | 정확 내부 관리 연결 해제 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.WITHDRAW_APPROVAL | 수락 전 실행 승인 철회 요청 | BOUNDARY | 사용자 철회 요청과 실제 철회 사실 반영 분리 |
| B.REQUEST_STATUS_READ | 정확 등록 대상 최신 상태 조회 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_EFFECT_READ | 효과 불명 목표 독립 확인 조회 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REMAINDER | 미발생 잔여 목표 새 준비 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REJECTION_FIX | 반려 외부 모집 대상 수정 준비 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REVIEW | 변경안 재심사 준비 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.HOLD_JOB | 대상별 업무 보류 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.EXCLUDE_JOB | 수락 전 대상별 업무 제외 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RECONSIDER_JOB | 보류 대상 조건 재검토 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_EXTERNAL_REVOKE | 업무용 외부 접근 철회 요청 | BOUNDARY | 접근 철회 요청, 업무 취소/원복 아님 |
| B.REQUEST_WORKSPACE | 작업 공간 생성 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RETRY_SAVE_NEW | 미반영 확인된 레슨 저장 새 요청 — NEW | BOUNDARY | 미반영 및 지연 반영 불가 근거 필요 |
| B.REQUEST_DISCARD_NEW | 미저장 레슨 편집 폐기 선택 — NEW | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.RETRY_SAVE_EXISTING | 미반영 확인된 레슨 저장 새 요청 — EXISTING | BOUNDARY | 미반영 및 지연 반영 불가 근거, 기준 버전 재검사 |
| B.REQUEST_DISCARD_EXISTING | 미저장 레슨 편집 폐기 선택 — EXISTING | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_LIST_RETRY | 레슨 목록 재조회 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_INPUT_EDIT | 최종 입력안 수정 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_ACCOUNT_LINK | 외부 계정 관리 연결 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REMOVE_ACCOUNT_LINK | 외부 계정 연결 해제 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DISCARD_INPUT_EDIT_REQUEST | 미저장 입력안 폐기 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_DRAFT_SAVE | 외부 임시저장 업무 준비 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_DRAFT_READ | 외부 임시저장 조회 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_FIRST_SCHEDULE | 최초 모집 일정 설정 준비 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REPRESENTATIVE | 대표 서비스 지정 준비 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_MONITOR_START | 자동 조회 시작 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_MONITOR_CHANGE | 자동 조회 설정 변경 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_MONITOR_EXCLUDE | 제한 자동 조회 대상 제외 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_MONITOR_STOP | 자동 조회 종료 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.WITHDRAW_RETENTION | 인증 유지 승인 철회 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_OPS_INQUIRY | 운영 장애 확인 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_DRAFT_REVISION | 직접 작성안 보완 요청 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.REQUEST_REINCLUDE | 제외 등록 대상 재포함 요청 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.REQUEST_RIGHT | 정보 권리 행사 요청 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.REQUEST_EXECUTION | 승인 업무 실행 요청 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.REQUEST_MATERIAL_DETACH | 자료 사용 관계 제거 요청 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### SELECT_SCOPE (10)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.CHOOSE_AUTH | 서비스 인증 방식 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SELECT_LESSON | 저장 레슨 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CHOOSE_PLATFORM | 업무 대상 플랫폼 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SELECT_ACCOUNT | 업무 외부 계정 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SELECT_TARGET | 기존 외부 모집 대상 선택 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.SELECT_WORKSPACE | 작업 공간 선택 후보 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.DESELECT_PLATFORM | 수락 전 대상 플랫폼 선택 해제 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| N.B.CHOOSE_EDIT_SLOT | 수정 항목 선택 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.SELECT_WORK_KIND | 업무 종류 선택 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| N.B.SELECT_MATERIAL_PURPOSE | 자료 사용 목적 선택 | KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### START_CONTEXT (7)
| 기존 동작 ID | 용어 | 처분 후보 | 검토 근거 |
|---|---|---|---|
| B.START_LOGIN | 로그인 인증 시도 시작 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.ISSUE_SESSION | 로그인 세션 발급 | KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| B.CREATE_SELECTION | 대상별 업무 선택 문맥 생성 | RENAME | 범위값과 선택 문맥 개시를 분리 |
| B.PREPARE_JOB | 대상별 업무 준비 생성 | SPLIT | 업무 정보를 생성한다(필요 시) / 정확 준비 세대를 개시한다. |
| B.START_EXTERNAL_AUTH | 공식 외부 인증 시도 생성 | TARGET_GAP | 미확인 외부 계정 선행 요구 금지 |
| B.ISOLATE_EXTERNAL_SESSION | 업무용 외부 세션 생성 및 격리 | BOUNDARY | 격리는 필수 불변식, 접근 부여·정리 검증 별도 |
| B.RECORD_ATTEMPT | 외부 쓰기 시도 기록 생성 | SPLIT | 쓰기 문맥을 예약한다 / 시도 근거를 기록한다 / 실제 외부 쓰기 요청을 보낸다. 외부 쓰기 차단 유지. |

## 4. 추가 동작 후보 58개
| ID | 동작 | 수행자 | 대상 | 조건 | 효과 |
|---|---|---|---|---|---|
| ACT.OPEN_VISIT_CONTEXT | 접속 문맥을 개시한다 | SYS.CHAJAYOU | CTX.VISIT | 실제 접속 요청 귀속 확인 | OPEN 문맥 생성 |
| ACT.OPEN_SIGNUP_CONTEXT | 가입 목적 인증 문맥을 개시한다 | SYS.CHAJAYOU | CTX.AUTH_ATTEMPT | 정확 가입 신청 정보/약관 결정/허용 인증 방식 | 새 인증 처리 세대 |
| ACT.OPEN_RECOVERY_CONTEXT | 복구 인증 문맥을 개시한다 | SYS.CHAJAYOU | CTX.AUTH_ATTEMPT | 정확 복구 요청 및 공식 복구 경로 | 새 복구 세대 |
| ACT.CREATE_JOB_INFO | 업무 정보를 생성한다 | SYS.CHAJAYOU | OBJ.JOB | 정확 선택 범위/소유자 | 새 업무 ID; 기존 재준비는 해당 업무 유지 |
| ACT.START_PREPARATION | 업무 준비 세대를 개시한다 | SYS.CHAJAYOU | CTX.JOB_PREPARATION | 정확 업무/준비 세대/범위 | PREPARING |
| ACT.COMPLETE_PREPARATION | 업무 준비 검사를 종료한다 | SYS.CHAJAYOU | CTX.JOB_PREPARATION | 필요 검사 결과 기록 | ASSESSED; READY 별도 판정 |
| ACT.OBSERVE_EXTERNAL_AUTH | 외부 인증 결과를 관측한다 | SYS.CHAJAYOU | CTX.EXTERNAL_AUTH | 공식 결과 관측 허용; 실제 접근 미승인 | 정확 인증 결과값/근거 |
| ACT.RECORD_AUTH_EVIDENCE | 인증 관측 근거를 기록한다 | SYS.CHAJAYOU | OBJ.EVIDENCE | 정확 결과와 문맥/비밀 제외 | 최소 불변 근거 |
| ACT.VERIFY_EXTERNAL_ACCESS | 업무 한정 외부 접근 조건을 검증한다 | SYS.CHAJAYOU | CTX.EXTERNAL_ACCESS | owner/account/job/generation/expiry/scope 일치 및 공식 허용 | 검증 결과; 불명 차단 |
| ACT.RESERVE_EFFECT | 정확 효과 영역을 예약한다 | SYS.CHAJAYOU | CTX.EFFECT_SCOPE | 수락·최신 권한/정책·멱등/겹침·불명/분쟁 검사 | 새 쓰기 시도 RESERVED; actual 차단 |
| ACT.RECORD_ATTEMPT_EVIDENCE | 쓰기 시도 근거를 기록한다 | SYS.CHAJAYOU | CTX.WRITE_ATTEMPT | 정확 시도/상관키/비밀 제외 | 최소 근거; 실제 쓰기 아님 |
| ACT.DISPATCH_EXTERNAL_WRITE | 승인된 외부 쓰기 요청을 전송한다 | SYS.CHAJAYOU | CTX.WRITE_ATTEMPT | 모든 실제 권한·공식 지원·정확 효과·최신 승인/세션/claim 검증 | IN_FLIGHT; 현재 actual 차단 |
| ACT.END_WRITE_ATTEMPT | 쓰기 시도를 종료한다 | SYS.CHAJAYOU | CTX.WRITE_ATTEMPT | 새 전송 차단 및 해당 시도 처리 종료 | ENDED; 외부 효과 판정 별도 |
| ACT.REQUEST_EXTERNAL_READ | 정확 외부 조회 요청을 전송한다 | SYS.CHAJAYOU | CTX.READ_REQUEST | 정확 대상·조회 목적·공식 허용·필요 인증·읽기 범위 | PENDING; actual 차단 |
| ACT.RETURN_EXTERNAL_READ_RESPONSE | 외부 조회 응답을 반환한다 | SYS.EXTERNAL_PLATFORM | CTX.READ_REQUEST | 정확 외부 시스템 및 요청 상관키; 외부 동작 가정 후보 | 공식 응답값; 내부 독립 관측과 구별 |
| ACT.RECORD_READ_OBSERVATION | 외부 조회 관측 근거를 기록한다 | SYS.CHAJAYOU | OBJ.OBSERVATION | 정확 target/차원/응답/시각/근거 | 새 불변 관측 기록; 미확인/미적용 구분 |
| ACT.END_READ_REQUEST | 외부 조회 문맥을 종료한다 | SYS.CHAJAYOU | CTX.READ_REQUEST | 정확 조회 요청의 처리 종료 | ENDED; 조회 확보 결과 별도 |
| ACT.END_WORK_EXECUTION | 업무 실행 문맥을 종료한다 | SYS.CHAJAYOU | CTX.WORK_EXECUTION | 모든 목표의 종료와 새 접근 차단·정리 의무 인계 | ENDED; 실제 등록 성공 아님 |
| ACT.BUILD_GOAL_RESULT | 목표별 결과를 구성한다 | SYS.CHAJAYOU | OBJ.JOB_RESULT | 정확 목표·효과/조회/안내 근거 | 불변 업무 결과 근거 |
| ACT.INVESTIGATE_INCIDENT | 운영 사건을 조사한다 | S.HUMAN | OBJ.OPS_INCIDENT | 정확 운영 역할/범위 및 최소 근거 | 조사 근거; 사용자 승인 대행 아님 |
| ACT.REMEDIATE_INCIDENT | 허용된 운영 조치를 수행한다 | S.HUMAN | OBJ.OPS_INCIDENT | 정확 운영 권한·안전 범위 | 조치 결과; 외부 효과 성공 임의 판정 금지 |
| ACT.RECORD_INCIDENT_ACTION | 운영 조치 근거를 기록한다 | SYS.CHAJAYOU | OBJ.OPS_RESPONSE | 정확 실제 수행자/사건/조치 결과 | 불변 대응 근거 |
| ACT.DELIVER_OPS_NOTICE | 기준 미달 정보를 운영 담당자에게 전달한다 | SYS.CHAJAYOU | OBJ.OPS_INCIDENT | OB-06/07 안전 사건 또는 확정 기준 미달; 최소 정보/권한 있는 수신자 | 전달 결과 확인; 강사 대기 강제 없음 |
| ACT.RECORD_OPS_NOTICE_RESULT | 운영 알림 전달 결과를 기록한다 | SYS.CHAJAYOU | OBJ.OPS_NOTICE_DELIVERY | 정확 incident/수신자/전달 시도 | DELIVERED/FAILED/UNKNOWN 근거 |
| ACT.CREATE_ACCOUNT_LINK | 외부 계정 관리 관계를 생성한다 | SYS.CHAJAYOU | REL.ACCOUNT_LINK | 정확 요청/owner/공식 외부 계정 identity/활성 연결 충돌 검사 | 관계 생성; 장기 세션 부여 아님; 실제 근거 차단 |
| ACT.REMOVE_ACCOUNT_LINK | 외부 계정 관리 관계를 해제한다 | SYS.CHAJAYOU | REL.ACCOUNT_LINK | 정확 본인 연결·진행 영향/권한 검사 | 내부 관계 해제; 외부 삭제 아님 |
| ACT.START_WORK_EXECUTION | 수락 업무의 실행을 시작한다 | SYS.CHAJAYOU | CTX.WORK_EXECUTION | 정확 수락 기록 및 최신 gate 검사 | RUNNING |
| ACT.FENCE_WORK_EXECUTION | 업무의 새 실행을 안전 차단한다 | SYS.CHAJAYOU | CTX.WORK_EXECUTION | 오류·권한 상실·정책 불명 등 안전 조건 | FENCING; 일반 취소/원복 아님 |
| ACT.START_INTERNAL_COMMAND | 수신된 내부 명령을 처리하기 시작한다 | SYS.CHAJAYOU | CTX.INTERNAL_COMMAND | 동일 owner/키/payload와 대상 검사 | PROCESSING |
| ACT.FINALIZE_NO_COMMIT | 내부 미반영을 확정한다 | SYS.CHAJAYOU | CTX.INTERNAL_COMMAND | 미반영 및 지연 반영 불가 근거; 키 봉쇄 | NO_COMMIT_PROVEN |
| ACT.REJECT_INTERNAL_COMMAND | 내부 명령을 거절한다 | SYS.CHAJAYOU | CTX.INTERNAL_COMMAND | 정확 거절 사유 및 미반영 확인 | REJECTED |
| ACT.APPLY_APPROVAL_WITHDRAWAL | 승인 철회 사실을 반영한다 | SYS.CHAJAYOU | OBJ.EXEC_APPROVAL | 정확 본인 승인 및 미수락 확인 | 불변 철회 근거; 승인 원기록 불변 |
| ACT.OPEN_RESULT_CHECK | 동일 요청 결과 확인 문맥을 개시한다 | SYS.CHAJAYOU | CTX.RESULT_CHECK | 정확 요청/대상/키 및 소유자 | 새 확인 세대 |
| ACT.END_RESULT_CHECK | 결과 확인 문맥을 종료한다 | SYS.CHAJAYOU | CTX.RESULT_CHECK | 정확 결과 근거 또는 불충분 기록 | 확인 완료/불명 판정 |
| ACT.ISSUE_VIEWER_GRANT | 일회 뷰어 접근 증표를 발급한다 | SYS.CHAJAYOU | CTX.VIEWER_GRANT | owner/job/generation/purpose/expiry 검증 | ISSUED, 메모리 전달 |
| ACT.CONSUME_VIEWER_GRANT | 일회 뷰어 접근 증표를 소비한다 | SYS.CHAJAYOU | CTX.VIEWER_GRANT | 정확 owner/generation/purpose/expiry, 원자적 1회 소비 | CONSUMED; URL/로그 노출 없음 |
| ACT.REVOKE_VIEWER_GRANT | 일회 뷰어 접근 증표를 무효화한다 | SYS.CHAJAYOU | CTX.VIEWER_GRANT | 종료·만료·철회·세대 변경 | REVOKED |
| ACT.START_EXTRACTION | 자료 추출 문맥을 개시한다 | SYS.CHAJAYOU | CTX.EXTRACTION_RUN | 정확 자료/편집 revision/요청 | RUNNING |
| ACT.END_EXTRACTION | 자료 추출 문맥을 종료한다 | SYS.CHAJAYOU | CTX.EXTRACTION_RUN | 정확 후보 집합 또는 실패 근거 | ENDED; 결과값 별도 |
| ACT.START_MATERIAL_RECEIVE | 자료 수신 문맥을 개시한다 | SYS.CHAJAYOU | CTX.MATERIAL_RECEIVE | 정확 owner/자료 제공 payload | RECEIVING |
| ACT.END_MATERIAL_RECEIVE | 자료 수신 문맥을 종료한다 | SYS.CHAJAYOU | CTX.MATERIAL_RECEIVE | 정확 자료 생성 또는 미생성/불명 근거 | ENDED; 수신 결과 별도 |
| ACT.CLOSE_VISIT | 접속 문맥을 종료한다 | SYS.CHAJAYOU | CTX.VISIT | 종료/만료 확인 | CLOSED; 로그아웃 또는 수락 업무 취소와 별개 |
| ACT.BEGIN_ACCOUNT_DELETION | 계정 관리 종료 처리를 개시한다 | SYS.CHAJAYOU | OBJ.ACCOUNT | 정확 개인정보 권리 요청 및 제한/진행 영향 검사 | DELETION_PENDING |
| ACT.CLOSE_ACCOUNT | 계정 관리를 종료한다 | SYS.CHAJAYOU | OBJ.ACCOUNT | 정확 처리 완료 근거 및 보존/정리 조건 | CLOSED; 물리 삭제와 구별 |
| ACT.RESTORE_ACCOUNT_POLICY | 미성립한 계정 종료 처리를 해제한다 | SYS.CHAJAYOU | OBJ.ACCOUNT | 정확 거절/미성립 및 종료 효과 없음 | OPEN |
| ACT.SET_ACCOUNT_LOCK | 계정 자체 접근 제한을 설정한다 | SYS.CHAJAYOU | OBJ.ACCOUNT | 정당 제한 근거 및 적용 권한 | LOCKED |
| ACT.CLEAR_ACCOUNT_LOCK | 계정 자체 접근 제한을 해제한다 | SYS.CHAJAYOU | OBJ.ACCOUNT | 해제 권한/근거; CLOSED 계정 허용 금지 | ENABLED |
| ACT.REVOKE_CREDENTIAL_BINDING | 인증 수단 연결을 철회한다 | SYS.CHAJAYOU | REL.PASSWORD_BINDING, REL.PROVIDER_BINDING | 채택 방식 및 정확 연결/교체/철회 근거 | REVOKED |
| ACT.MARK_AUTH_CHALLENGE | 추가 인증 필요를 기록한다 | SYS.CHAJAYOU | CTX.AUTH_ATTEMPT, CTX.EXTERNAL_AUTH | 공식 정확 challenge/시도 | CHALLENGE_REQUIRED |
| ACT.END_AUTH_CONTEXT | 인증 처리 문맥을 종료한다 | SYS.CHAJAYOU | CTX.AUTH_ATTEMPT, CTX.EXTERNAL_AUTH | 정확 성공/거절/취소/만료 근거 | ENDED; 결과값 별도 |
| ACT.REMOVE_MATERIAL | 자료 관리를 종료한다 | SYS.CHAJAYOU | OBJ.MATERIAL_* | 정확 자료 및 참조/권리/보존 조건 해소 | REMOVED; 물리 폐기 확인 별도 |
| ACT.REMOVE_SELECTION | 수락 전 선택 문맥을 제거한다 | SYS.CHAJAYOU | CTX.SELECTION | 정확 선택 및 미수락 확인 | REMOVED |
| ACT.CLOSE_RIGHT_REQUEST | 권리 요청 처리를 종료한다 | SYS.CHAJAYOU | CTX.RIGHT_PROCESS | 범위별 결과 및 제한/남은 의무 근거 | CLOSED |
| ACT.START_RIGHT_VERIFICATION | 권리 요청의 자격 검증을 시작한다 | SYS.CHAJAYOU | CTX.RIGHT_PROCESS | 정확 요청/권리자/범위 | VERIFYING |
| ACT.START_RIGHT_PROCESSING | 권리 요청 처리를 시작한다 | SYS.CHAJAYOU | CTX.RIGHT_PROCESS | 본인/대리권 및 범위 확인 | PROCESSING |
| ACT.CLOSE_OPS_INCIDENT | 운영 사건 대응을 종료한다 | SYS.CHAJAYOU | CTX.OPS_INCIDENT_RESPONSE | 정확 조사/조치 및 종료 근거 | CLOSED |
| ACT.BEGIN_EXTERNAL_ACCESS_VERIFY | 외부 접근 문맥 검증을 시작한다 | SYS.CHAJAYOU | CTX.EXTERNAL_ACCESS | 공식 직접 인증 후 정확 문맥 | VERIFYING |
| ACT.BLOCK_EXTERNAL_ACCESS | 외부 접근 문맥을 차단한다 | SYS.CHAJAYOU | CTX.EXTERNAL_ACCESS | 종료/오류/불일치/철회/만료 | BLOCKED; 자원 폐기 별도 |


## 5. 기존 사용자 행동 330개 (검토 구분)
### CANDIDATE_SEMANTIC_CONTRACT_PENDING
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-001 | 강사는 서비스 이용 안내를 읽는다. | F06 | ACT.READ_SUPPORT |
| UA-002 | 강사는 서비스 로그인 방법을 선택한다. | F02, F23 | ACT.CHOOSE_AUTH |
| UA-003 | 강사는 서비스 본인 인증을 수행한다. | F02, F23 | ACT.SUBMIT_PASSWORD, ACT.SUBMIT_OTP, ACT.SUBMIT_FEDERATED |
| UA-004 | 강사는 서비스 가입을 요청한다. | F02, F23 | ACT.START_SIGNUP |
| UA-005 | 강사는 서비스 필수 동의 여부를 선택한다. | F02, F23 | ACT.DECIDE_TERMS |
| UA-006 | 강사는 서비스 계정 복구 방법을 선택한다. | F02, F23 | ACT.START_RECOVERY |
| UA-007 | 강사는 서비스 인증 실패 사유를 확인한다. | F02 | ACT.READ_AUTH_ERROR |
| UA-009 | 강사는 저장된 레슨 목록을 확인한다. | F02, F25 | ACT.READ_LESSONS |
| UA-010 | 강사는 새 레슨 작성 기능을 선택한다. | F01 | ACT.REQUEST_LESSON_EDIT |
| UA-011 | 강사는 저장된 레슨 원본을 선택한다. | F02 | ACT.SELECT_LESSON |
| UA-012 | 강사는 불러온 원본 레슨 정보를 확인한다. | F02, F04 | ACT.READ_LESSON |
| UA-013 | 강사는 기존 레슨 소개글을 제공한다. | F01 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-014 | 강사는 보유한 레슨 자료 파일을 첨부한다. | F01 | ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL |
| UA-015 | 강사는 레슨 정보를 직접 작성하는 방식을 선택한다. | F01 | ACT.REQUEST_LESSON_EDIT |
| UA-016 | 강사는 레슨 제목을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-017 | 강사는 강사 활동명을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-018 | 강사는 레슨 분야를 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-019 | 강사는 레슨 상세 소개를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-020 | 강사는 한 줄 소개를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-021 | 강사는 강사 소개를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-022 | 강사는 레슨 진행 방식을 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-023 | 강사는 레슨 모집 형태를 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-024 | 강사는 참여 인원을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-025 | 강사는 대상 수강생 정보를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-026 | 강사는 레슨 지역을 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-027 | 강사는 수업 장소를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-028 | 강사는 수업 상세 주소를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-029 | 강사는 장소 상호 협의 여부를 선택한다. | F01, F10, F11 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-030 | 강사는 레슨 가격을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-031 | 강사는 가격 적용 단위를 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-032 | 강사는 가격 통화를 선택한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-033 | 강사는 회당 수업 시간을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-034 | 강사는 총 수업 횟수를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-035 | 강사는 회차별 커리큘럼을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-036 | 강사는 서비스 진행 절차를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-037 | 강사는 수강생 준비사항을 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-038 | 강사는 대표 공고 이미지를 첨부한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-039 | 강사는 프로필 사진을 첨부한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-040 | 강사는 본문 이미지를 첨부한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-041 | 강사는 레슨 동영상을 첨부한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-042 | 강사는 레슨 음원 파일을 첨부한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-043 | 강사는 외부 미디어 링크를 입력한다. | F01, F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-044 | 강사는 첨부 자료 사용 권리를 확인한다. | F01, F09 | ACT.FAMILY.DECLARE_MATERIAL_RIGHT, ACT.FAMILY.DECLARE_MATERIAL_RIGHT, ACT.FAMILY.DECLARE_MATERIAL_RIGHT, ACT.FAMILY.DECLARE_MATERIAL_RIGHT, ACT.FAMILY.DECLARE_MATERIAL_RIGHT, ACT.FAMILY.DECLARE_MATERIAL_RIGHT |
| UA-045 | 강사는 첨부 자료 공개 범위를 선택한다. | F01, F09, F16 | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE |
| UA-046 | 강사는 문제 있는 첨부 자료를 교체한다. | F01, F09, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-047 | 강사는 불필요한 첨부 자료를 제거한다. | F04, F10 | ACT.FAMILY.REQUEST_MATERIAL_DETACH, ACT.FAMILY.REQUEST_MATERIAL_DETACH, ACT.FAMILY.REQUEST_MATERIAL_DETACH, ACT.FAMILY.REQUEST_MATERIAL_DETACH, ACT.FAMILY.REQUEST_MATERIAL_DETACH, ACT.FAMILY.REQUEST_MATERIAL_DETACH |
| UA-048 | 강사는 추출된 레슨 사실을 확인한다. | F03, F09, F10 | ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE |
| UA-049 | 강사는 추출된 사실의 원문 근거를 확인한다. | F03, F09, F10 | ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE |
| UA-050 | 강사는 잘못 추출된 레슨 사실을 정정한다. | F04, F10 | ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE, ACT.FAMILY.DECIDE_EXTRACT_VALUE |
| UA-051 | 강사는 누락된 공통 레슨 사실을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-052 | 강사는 기존 원본의 수정할 항목을 선택한다. | F04 | ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT, ACT.FAMILY.CHOOSE_EDIT_SLOT |
| UA-053 | 강사는 선택한 원본 항목의 값을 수정한다. | F04 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-054 | 강사는 원본 변경 전후 차이를 비교한다. | F04, F05 | ACT.READ_LESSON_EDIT_DIFF |
| UA-055 | 강사는 원본 변경이 다른 준비 작업에 미치는 영향을 확인한다. | F04, F05, F18 | ACT.READ_LESSON_EDIT_DIFF |
| UA-056 | 강사는 현재 레슨 원본의 저장을 요청한다. | F05 | ACT.REQUEST_LESSON_SAVE, ACT.REQUEST_LESSON_SAVE |
| UA-057 | 강사는 원본 저장 후 등록 준비를 요청한다. | F05, F07 | ACT.PREPARE_REQUEST |
| UA-058 | 강사는 원본 저장 결과를 확인한다. | F05 | ACT.READ_LESSON_SAVE_RESULT, ACT.READ_LESSON_SAVE_RESULT |
| UA-059 | 강사는 실패가 확정된 원본 저장을 다시 요청한다. | F05 | ACT.RETRY_LESSON_SAVE, ACT.RETRY_LESSON_SAVE |
| UA-060 | 강사는 저장 결과가 불명인 기존 요청 기록을 연다. | F05, F23 | ACT.READ_LESSON_SAVE_RESULT, ACT.READ_LESSON_SAVE_RESULT |
| UA-061 | 강사는 조회 실패한 레슨 목록의 재조회를 요청한다. | F02 | ACT.REQUEST_LIST_RETRY |
| UA-062 | 강사는 플랫폼별 지원 업무를 확인한다. | F06 | ACT.READ_SUPPORT_AUTH |
| UA-063 | 강사는 플랫폼별 업무 제약을 확인한다. | F06 | ACT.READ_SUPPORT_AUTH |
| UA-064 | 강사는 신규 등록할 플랫폼을 선택한다. | F07, F19 | ACT.CHOOSE_PLATFORM |
| UA-065 | 강사는 기존 원본의 추가 등록 업무를 선택한다. | F02, F07, F19 | ACT.FAMILY.SELECT_WORK_KIND |
| UA-066 | 강사는 기존 게시물 수정 업무를 선택한다. | F07, F20 | ACT.FAMILY.SELECT_WORK_KIND |
| UA-067 | 강사는 기존 공고 갱신 업무를 선택한다. | F07, F21 | ACT.FAMILY.SELECT_WORK_KIND |
| UA-068 | 강사는 이번 작업의 대상 플랫폼 선택을 해제한다. | F07 | ACT.DESELECT_PLATFORM |
| UA-069 | 강사는 업무에 사용할 외부 계정을 선택한다. | F07, F12, F13 | ACT.SELECT_ACCOUNT |
| UA-070 | 강사는 선택 대상의 작업 준비를 요청한다. | F07, F08 | ACT.PREPARE_REQUEST |
| UA-071 | 강사는 플랫폼별 변환 입력안을 검토한다. | F08, F09, F16 | ACT.READ_INPUT_PLAN |
| UA-072 | 강사는 입력 정보의 검증 문제를 확인한다. | F09, F10 | ACT.READ_INPUT_CHECK |
| UA-073 | 강사는 누락된 플랫폼 전용 값을 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-074 | 강사는 잘못된 플랫폼 전용 값을 정정한다. | F09, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-075 | 강사는 플랫폼별 적용 조건을 지정한다. | F10, F11 | ACT.DECIDE_APPLY_SCOPE |
| UA-076 | 강사는 플랫폼별 가격의 단위와 환산 결과를 확인한다. | F09, F10, F11, F16 | ACT.READ_PRICE_CONVERSION |
| UA-077 | 강사는 가격·시간·회차 충돌 내용을 확인한다. | F09, F11 | ACT.READ_INPUT_CHECK |
| UA-078 | 강사는 실제로 제공 가능한 대체 조건을 선택한다. | F11 | ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE |
| UA-079 | 강사는 제시된 대체 조건을 거절한다. | F11 | ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE, ACT.FAMILY.DECIDE_ALTERNATIVE |
| UA-080 | 강사는 변경의 적용 범위를 선택한다. | F04, F10, F11 | ACT.DECIDE_APPLY_SCOPE |
| UA-081 | 강사는 작업 준비 중 필요한 공통 사실을 수정한다. | F04, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-082 | 강사는 보완한 공통 원본 사실의 저장을 요청한다. | F05, F10 | ACT.REQUEST_LESSON_SAVE |
| UA-083 | 강사는 실패한 내부 입력안 준비의 재수행을 요청한다. | F08, F09, F10 | ACT.PREPARE_REQUEST |
| UA-084 | 강사는 실행할 수 없는 대상을 보류한다. | F06, F11, F18, F29 | ACT.HOLD_JOB |
| UA-085 | 강사는 이번 요청에서 실행 불가 대상을 제외한다. | F06, F07, F11 | ACT.EXCLUDE_JOB |
| UA-086 | 강사는 보류한 대상의 재검토를 요청한다. | F06, F07, F18 | ACT.RECONSIDER_JOB |
| UA-087 | 강사는 필요한 외부 플랫폼 인증을 요청한다. | F12 | ACT.START_EXTERNAL_AUTH_REQUEST |
| UA-088 | 강사는 외부 플랫폼 공식 로그인 정보를 입력한다. | F12 | ACT.DIRECT_EXTERNAL_PASSWORD |
| UA-089 | 강사는 외부 플랫폼의 추가 본인인증을 수행한다. | F12 | ACT.DIRECT_EXTERNAL_OTP |
| UA-090 | 강사는 실패하거나 만료된 대상의 재인증을 요청한다. | F12, F13 | ACT.START_EXTERNAL_AUTH_REQUEST |
| UA-091 | 강사는 인증된 외부 계정의 식별 정보를 확인한다. | F13 | ACT.READ_EXTERNAL_ACCOUNT |
| UA-092 | 강사는 확인된 외부 계정의 이번 업무 사용 여부를 선택한다. | F13, F17 | ACT.SELECT_ACCOUNT |
| UA-093 | 강사는 기대 계정과 다른 인증 계정을 거절한다. | F13 | ACT.REJECT_EXTERNAL_ACCOUNT |
| UA-094 | 강사는 진행 중인 외부 인증을 취소한다. | F12, F13 | ACT.CANCEL_EXTERNAL_AUTH |
| UA-095 | 강사는 접근 권한 제한 사유를 확인한다. | F13, F29 | ACT.READ_PERMISSION |
| UA-101 | 강사는 공식 인증 또는 선행 절차의 완료 신호를 전달한다. | F12, F13 | ACT.REPORT_DIRECT |
| UA-102 | 강사는 기존 외부 등록물 찾기를 요청한다. | F14 | ACT.REQUEST_TARGET_LOOKUP |
| UA-103 | 강사는 조회된 기존 등록물 후보를 확인한다. | F14 | ACT.READ_TARGET |
| UA-104 | 강사는 관리할 기존 등록물을 선택한다. | F14, F20, F21 | ACT.SELECT_TARGET |
| UA-105 | 강사는 작업할 하위 객체를 선택한다. | F14, F15 | ACT.SELECT_TARGET |
| UA-106 | 강사는 잘못 식별된 등록물을 거절한다. | F14 | ACT.REJECT_TARGET |
| UA-107 | 강사는 기존 등록 여부의 확인 결과를 검토한다. | F14, F19 | ACT.READ_TARGET |
| UA-108 | 강사는 기존 등록물과 원본의 내부 관리 연결을 요청한다. | F14 | ACT.REQUEST_LINK |
| UA-109 | 강사는 내부 관리 연결 결과를 확인한다. | F14, F23 | ACT.READ_LINK_REQUEST |
| UA-110 | 강사는 결과가 불명인 내부 연결 요청 기록을 연다. | F14, F23 | ACT.READ_LINK_REQUEST |
| UA-111 | 강사는 기존 게시 정보와 변경 예정 정보를 비교한다. | F15, F20 | ACT.READ_DIFF |
| UA-112 | 강사는 수정할 게시 정보 항목을 선택한다. | F15, F20 | ACT.SELECT_TARGET |
| UA-113 | 강사는 선택한 게시 정보의 변경값을 입력한다. | F15, F20 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-114 | 강사는 다른 등록물에 미칠 공유 정보 변경 영향을 확인한다. | F15, F17, F20 | ACT.READ_DIFF |
| UA-115 | 강사는 공고 갱신 가능 시점과 조건을 확인한다. | F06, F21 | ACT.READ_SUPPORT_AUTH |
| UA-116 | 강사는 공고 갱신 방식과 예상 효과를 확인한다. | F17, F21 | ACT.READ_SUPPORT_AUTH |
| UA-117 | 강사는 작업에 발생할 비용을 확인한다. | F06, F17, F18 | ACT.READ_SUPPORT_AUTH |
| UA-118 | 강사는 최종 등록·변경 정보를 검토한다. | F16 | ACT.READ_INPUT_PLAN, ACT.READ_INFO_APPROVAL |
| UA-119 | 강사는 최종 작업 대상 및 실행 범위를 검토한다. | F17 | ACT.READ_EXEC_SCOPE |
| UA-120 | 강사는 결과 확인을 위한 외부 읽기 범위를 확인한다. | F17, F22 | ACT.READ_EXEC_SCOPE |
| UA-121 | 강사는 변경된 실행 조건을 확인한다. | F18 | ACT.READ_EXEC_SCOPE |
| UA-122 | 강사는 최종 등록·변경 정보의 승인 여부를 선택한다. | F16 | ACT.DECIDE_INFO |
| UA-123 | 강사는 업무 실행 범위의 승인 여부를 선택한다. | F17 | ACT.DECIDE_EXEC |
| UA-124 | 강사는 최종 입력안의 수정을 요청한다. | F10, F16 | ACT.REQUEST_INPUT_EDIT |
| UA-125 | 강사는 수락 전 업무 승인을 철회한다. | F16, F17, F18 | ACT.WITHDRAW_APPROVAL |
| UA-126 | 강사는 승인된 신규 등록의 실행을 요청한다. | F16, F17, F19 | ACT.FAMILY.REQUEST_EXECUTION |
| UA-127 | 강사는 승인된 기존 정보 수정의 실행을 요청한다. | F16, F17, F20 | ACT.FAMILY.REQUEST_EXECUTION |
| UA-128 | 강사는 승인된 기존 공고 갱신의 실행을 요청한다. | F16, F17, F21 | ACT.FAMILY.REQUEST_EXECUTION |
| UA-129 | 강사는 수락 결과가 불명인 기존 작업 요청 기록을 연다. | F18, F23, F24 | ACT.READ_EXEC_REQUEST |
| UA-130 | 강사는 플랫폼별 작업 진행 상태를 확인한다. | F24 | ACT.READ_JOB |
| UA-131 | 강사는 플랫폼별 업무 결과를 확인한다. | F22, F24 | ACT.READ_JOB_RESULT |
| UA-132 | 강사는 업무 결과의 독립 확인 근거를 검토한다. | F22, F24 | ACT.READ_EFFECT |
| UA-133 | 강사는 결과별 가능한 후속 조치를 확인한다. | F24, F29 | ACT.READ_FOLLOWUP |
| UA-134 | 강사는 이전 업무 이력 기록을 연다. | F23, F24, F25 | ACT.READ_JOB_HISTORY |
| UA-135 | 강사는 저장된 플랫폼별 마지막 확인 상태를 확인한다. | F25 | ACT.READ_LAST_OBS |
| UA-136 | 강사는 마지막 확인 시점을 확인한다. | F25, F28 | ACT.READ_LAST_OBS |
| UA-137 | 강사는 확인된 외부 게시물 링크를 연다. | F25 | ACT.OPEN_EXTERNAL_URL |
| UA-138 | 강사는 최신 상태를 조회할 등록물을 선택한다. | F26 | ACT.SELECT_TARGET |
| UA-139 | 강사는 선택한 등록물의 최신 상태 조회를 요청한다. | F26, F27 | ACT.REQUEST_STATUS_READ |
| UA-140 | 강사는 최신 상태 조회 결과를 확인한다. | F27, F28 | ACT.READ_OBSERVATION |
| UA-141 | 강사는 상태 조회 실패 사유를 확인한다. | F28, F29 | ACT.READ_ISSUE |
| UA-142 | 강사는 실패 또는 반려의 확인된 사유를 확인한다. | F29 | ACT.READ_ISSUE |
| UA-143 | 강사는 미실행·부분 성공·효과 불명 대상의 상세를 확인한다. | F22, F24, F29 | ACT.READ_JOB_RESULT |
| UA-144 | 강사는 후속 조치가 필요한 정확한 대상을 선택한다. | F29 | ACT.SELECT_TARGET |
| UA-145 | 강사는 결과 불명인 기존 외부 효과의 확인 조회를 요청한다. | F22, F26, F29 | ACT.REQUEST_EFFECT_READ |
| UA-146 | 강사는 미발생이 확인된 잔여 업무의 재준비를 요청한다. | F29, F16, F17 | ACT.REQUEST_REMAINDER |
| UA-147 | 강사는 반려된 기존 게시물의 보완 수정을 요청한다. | F20, F29 | ACT.REQUEST_REJECTION_FIX |
| UA-148 | 강사는 보완된 기존 게시물의 재심사 요청을 선택한다. | F20, F29, F16, F17 | ACT.REQUEST_REVIEW |
| UA-149 | 강사는 해결되지 않은 대상의 후속 업무를 보류한다. | F29 | ACT.HOLD_JOB |
| UA-150 | 강사는 심사 이후 모집 가능 상태를 확인한다. | F22, F25, F29 | ACT.READ_OBSERVATION |
| UA-153 | 강사는 작성안 이용 후 원래 준비 내용을 연다. | F07, F29 | ACT.RETURN_DRAFT_JOB |
| UA-154 | 강사는 보관된 원본의 삭제를 요청한다. | F04, F05 | ACT.REQUEST_DELETE_LESSON |
| UA-155 | 강사는 원본 삭제가 미치는 영향을 확인한다. | F05 | ACT.READ_DELETE_IMPACT |
| UA-156 | 강사는 원본 삭제 요청의 최종 의사를 선택한다. | F05 | ACT.REQUEST_DELETE_LESSON |
| UA-157 | 강사는 외부 등록물 관리 연결의 해제를 요청한다. | F14 | ACT.REMOVE_LINK_REQUEST |
| UA-158 | 강사는 관리 연결 해제의 영향을 확인한다. | F14 | ACT.READ_LINK_IMPACT |
| UA-159 | 강사는 외부 계정의 관리 연결을 요청한다. | F12, F13, F14 | ACT.REQUEST_ACCOUNT_LINK |
| UA-160 | 강사는 외부 계정 관리 연결의 해제를 요청한다. | F13, F14 | ACT.REQUEST_REMOVE_ACCOUNT_LINK |
| UA-161 | 강사는 업무용 외부 접근 권한의 철회를 요청한다. | F13, F18 | ACT.REQUEST_EXTERNAL_REVOKE |
| UA-162 | 강사는 작업용 접근 차단과 세션 폐기 결과를 확인한다. | F13, F23, F24 | ACT.READ_CLEANUP |
| UA-163 | 강사는 본인 데이터 열람 권리 행사를 요청한다. | F02, F23 | ACT.FAMILY.REQUEST_RIGHT |
| UA-164 | 강사는 본인 데이터 정정 권리 행사를 요청한다. | F04 | ACT.FAMILY.REQUEST_RIGHT |
| UA-165 | 강사는 본인 데이터 삭제 권리 행사를 요청한다. | F05 | ACT.FAMILY.REQUEST_RIGHT |
| UA-166 | 강사는 권리 행사 요청의 처리 상태를 확인한다. | F23 | ACT.READ_RIGHT_RESULT |
| UA-167 | 강사는 서비스 로그아웃을 요청한다. | F12, F13, F23 | ACT.LOGOUT |
| UA-168 | 강사는 현재 작성 또는 준비 화면에서 나가기를 선택한다. | F05, F07, F23 | ACT.LEAVE_LESSON_EDIT, ACT.LEAVE_LESSON_EDIT, ACT.LEAVE_INPUT_EDIT |
| UA-169 | 강사는 미저장 변경의 계속 편집을 선택한다. | F04, F05 | ACT.CONTINUE_LESSON_EDIT, ACT.CONTINUE_LESSON_EDIT, ACT.CONTINUE_INPUT_EDIT |
| UA-170 | 강사는 미저장 변경의 폐기를 선택한다. | F04, F05 | ACT.REQUEST_LESSON_EDIT_DISCARD, ACT.REQUEST_LESSON_EDIT_DISCARD, ACT.DISCARD_INPUT_EDIT_REQUEST |
| UA-171 | 강사는 미완료한 기존 준비 기록을 연다. | F07, F23 | ACT.READ_JOB |
| UA-172 | 강사는 이전 수락 작업의 진행·결과 기록을 연다. | F23, F24 | ACT.READ_JOB |
| UA-173 | 강사는 서비스 설정·권리 안내를 연다. | F13, F23 | ACT.READ_PRIVACY_RULE |
| UA-174 | 강사는 외부 계정 관리 정보를 연다. | F13, F14 | ACT.READ_ACCOUNT_LINK |
| UA-175 | 강사는 서비스 홈으로 돌아가기를 선택한다. | F02, F23 | ACT.RETURN_HOME |
| UA-176 | 강사는 기존 원본 편집 업무를 선택한다. | F04 | ACT.REQUEST_LESSON_EDIT |
| UA-177 | 강사는 최신 저장본과 자신의 편집값 중 사용할 값을 선택한다. | F04, F05 | ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT, ACT.FAMILY.DECIDE_CONFLICT |
| UA-178 | 강사는 플랫폼별 카테고리를 선택한다. | F08, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-179 | 강사는 플랫폼 전용 제목·소개 표현을 수정한다. | F08, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE, ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-180 | 강사는 업무에 필요한 자료의 공개 범위를 승인한다. | F16, F17 | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE, ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE |
| UA-181 | 강사는 저장하지 않은 보완 내용의 취소를 선택한다. | F04, F10 | ACT.REQUEST_LESSON_EDIT_DISCARD, ACT.REQUEST_LESSON_EDIT_DISCARD, ACT.DISCARD_INPUT_EDIT_REQUEST |
| UA-182 | 강사는 필요한 원본 또는 등록물의 추가 자료를 제공한다. | F01, F10 | ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL |
| UA-183 | 강사는 플랫폼별 사진의 용도와 규격을 확인한다. | F09, F10 | ACT.READ_SUPPORT_AUTH |
| UA-184 | 강사는 사진의 적용 용도를 선택한다. | F01, F10 | ACT.FAMILY.SELECT_MATERIAL_PURPOSE, ACT.FAMILY.SELECT_MATERIAL_PURPOSE, ACT.FAMILY.SELECT_MATERIAL_PURPOSE, ACT.FAMILY.SELECT_MATERIAL_PURPOSE, ACT.FAMILY.SELECT_MATERIAL_PURPOSE, ACT.FAMILY.SELECT_MATERIAL_PURPOSE |
| UA-185 | 강사는 크몽 작업 기간을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-186 | 강사는 크몽 수정 횟수를 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-187 | 강사는 가격 패키지 구성을 선택한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-188 | 강사는 패키지별 가격을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-189 | 강사는 레슨 제공 가능 일정을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-190 | 강사는 연락 가능 시간을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-191 | 강사는 연락용 전화번호를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-192 | 강사는 연락처의 공개 여부를 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-193 | 강사는 홈페이지 또는 외부 소개 링크를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-194 | 강사는 검색 키워드를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-195 | 강사는 태그를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-196 | 강사는 자주 묻는 질문 내용을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-197 | 강사는 수강 전 요청사항을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-198 | 강사는 강사 학력을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-199 | 강사는 강사 경력·이력을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-200 | 강사는 포트폴리오 자료를 첨부한다. | F01, F10 | ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL |
| UA-201 | 강사는 포트폴리오 영상 설명을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-202 | 강사는 클래스 요약을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-205 | 강사는 레슨 서비스 상세 분류를 선택한다. | F10, F14 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-211 | 강사는 레슨 기본 포함 항목을 입력한다. | F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-215 | 강사는 플랫폼의 등록 가능 수 또는 요청 제한을 확인한다. | F06, F18 | ACT.READ_SUPPORT_AUTH |
| UA-216 | 강사는 프로필 등록과 유료 견적 발송의 차이를 확인한다. | F06 | ACT.READ_SUPPORT_AUTH |
| UA-217 | 강사는 플랫폼의 등록 단계와 남은 선행 요건을 확인한다. | F06, F13, F29 | ACT.READ_SUPPORT_AUTH |
| UA-258 | 강사는 문제가 해결된 현재 대상의 새 준비를 요청한다. | F10, F18, F29 | ACT.PREPARE_REQUEST |
| UA-259 | 강사는 외부 플랫폼 공식 화면으로 이동하기를 선택한다. | F12, F13, F29 | ACT.OPEN_DIRECT_PLATFORM |
| UA-260 | 강사는 자료 보존 여부 안내를 확인한다. | F05 | ACT.READ_RETENTION_NOTICE |
| UA-261 | 강사는 재접속한 서비스의 기존 기록 확인을 요청한다. | F02, F23 | ACT.READ_JOB_HISTORY |
| UA-262 | 강사는 기존 확인 근거의 재조회를 요청한다. | F22, F26, F29 | ACT.REQUEST_EFFECT_READ |
| UA-263 | 강사는 프로필 분야별 소개를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-264 | 강사는 가격의 참고 설명을 입력한다. | F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-265 | 강사는 제공 서비스 상세 조건을 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-266 | 강사는 기존 원본의 추가 자료를 첨부한다. | F04, F10 | ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL, ACT.FAMILY.PROVIDE_MATERIAL |
| UA-269 | 강사는 계정·개인정보 삭제의 보존 제한을 확인한다. | F05, F23 | ACT.READ_RETENTION_NOTICE |
| UA-270 | 강사는 서비스 계정 삭제 권리 요청을 제출한다. | F05, F23 | ACT.FAMILY.REQUEST_RIGHT |
| UA-271 | 강사는 공통 레슨 가격·시간 사실의 변경 의사를 선택한다. | F04, F10, F11 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-273 | 강사는 플랫폼별 보류·제외 사유를 확인한다. | F06, F24, F29 | ACT.READ_ISSUE |
| UA-274 | 강사는 외부 객체의 조회 목적과 범위를 선택한다. | F14, F26 | ACT.REQUEST_TARGET_LOOKUP |
| UA-275 | 강사는 외부 계정과 등록물의 관리 관계 확인 결과를 확인한다. | F13, F14 | ACT.READ_EXTERNAL_ACCOUNT |
| UA-276 | 강사는 공식 인증 후 원래 작업으로 돌아가기를 선택한다. | F12, F13 | ACT.OPEN_DIRECT_PLATFORM |
| UA-277 | 강사는 이미 입력된 원본의 전체 편집을 선택한다. | F04, F10 | ACT.REQUEST_LESSON_EDIT |
| UA-278 | 강사는 제외한 등록 대상의 재포함을 요청한다. | F07, F18 | ACT.REQUEST_REINCLUDE |
| UA-279 | 강사는 플랫폼별 미확인 입력 규칙을 확인한다. | F06, F09 | ACT.READ_SUPPORT_AUTH |
| UA-281 | 강사는 찾아you 서비스에 접속한다. | F02, F06 | ACT.VISIT |
| UA-284 | 강사는 가격 패키지 설명을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-296 | 강사는 회차별 커리큘럼 자료를 첨부한다. | F01, F10 | ACT.FAMILY.PROVIDE_MATERIAL |
| UA-298 | 강사는 서비스 활동 가능 범위를 선택한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-315 | 강사는 외부 등록물의 접수 상태를 확인한다. | F22, F24, F25 | ACT.READ_OBSERVATION |
| UA-316 | 강사는 외부 등록물의 심사 상태를 확인한다. | F22, F24, F25 | ACT.READ_OBSERVATION |
| UA-317 | 강사는 외부 등록물의 공개 상태를 확인한다. | F22, F24, F25 | ACT.READ_OBSERVATION |
| UA-318 | 강사는 승인된 등록 내용과 관측된 게시 내용을 비교한다. | F22, F25, F29 | ACT.READ_DIFF |
| UA-319 | 강사는 외부 등록물의 식별 정보를 확인한다. | F14, F25 | ACT.READ_TARGET |
| UA-320 | 강사는 확인된 외부 등록물의 게시·갱신 시점을 확인한다. | F21, F25, F28 | ACT.READ_OBSERVATION |
| UA-326 | 강사는 현재 원본의 저장 후 이탈을 요청한다. | F05 | ACT.REQUEST_LESSON_SAVE, ACT.REQUEST_LESSON_SAVE |
| UA-327 | 강사는 신규 등록 업무를 선택한다. | F07, F19 | ACT.FAMILY.SELECT_WORK_KIND |
| UA-328 | 강사는 검증된 현재 입력안의 재생성을 요청한다. | F08, F09 | ACT.PREPARE_REQUEST |
| UA-330 | 강사는 플랫폼별 실제 모집 가능 여부의 확인 근거를 확인한다. | F22, F25 | ACT.READ_EFFECT |

### CONDITIONAL_NOT_ADOPTED_NO_BASE_EXECUTION
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-234 | 강사는 자동 모니터링 대상을 선택한다. | E01 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-235 | 강사는 자동 모니터링 조회 범위를 지정한다. | E01 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-236 | 강사는 자동 모니터링 기간을 설정한다. | E01 | ACT.PROVIDE_MONITOR_CONFIG_VALUE, ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-237 | 강사는 자동 모니터링 조회 주기를 설정한다. | E01 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-238 | 강사는 상태 변화 알림 조건을 설정한다. | E01, E04 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-239 | 강사는 알림 수신 채널을 선택한다. | E01, E04 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-240 | 강사는 공개 정보 또는 인증 기반 조회 방식을 선택한다. | E01, E02 | ACT.PROVIDE_MONITOR_CONFIG_VALUE |
| UA-241 | 강사는 인증 유지 위험과 기간·범위를 확인한다. | E02 | ACT.READ_MONITOR_RISK |
| UA-242 | 강사는 모니터링 인증 유지의 승인 여부를 선택한다. | E02 | ACT.DECIDE_RETENTION |
| UA-243 | 강사는 자동 모니터링 최종 설정을 검토한다. | E01, E02 | ACT.READ_MONITOR_CONFIG |
| UA-244 | 강사는 자동 모니터링 시작을 요청한다. | E01, E02, E03 | ACT.REQUEST_MONITOR_START |
| UA-245 | 강사는 자동 모니터링 설정 변경을 요청한다. | E01, E02 | ACT.REQUEST_MONITOR_CHANGE |
| UA-246 | 강사는 자동 모니터링의 제한 대상을 제외한다. | E01, E03 | ACT.REQUEST_MONITOR_EXCLUDE |
| UA-247 | 강사는 자동 모니터링 운영 상태를 확인한다. | E03, E04 | ACT.READ_MONITOR_CONFIG |
| UA-248 | 강사는 자동 조회 실패 사유를 확인한다. | E03, E04 | ACT.READ_MONITOR_ISSUE |
| UA-249 | 강사는 자동 모니터링 상태 변화 알림을 확인한다. | E04 | ACT.READ_MONITOR_ALERT |
| UA-250 | 강사는 상태 변화 알림의 관측 근거를 확인한다. | E04 | ACT.READ_MONITOR_ALERT |
| UA-251 | 강사는 자동 모니터링 종료를 요청한다. | E05 | ACT.REQUEST_MONITOR_STOP |
| UA-252 | 강사는 모니터링 인증 유지 권한을 철회한다. | E02, E05 | ACT.WITHDRAW_RETENTION |
| UA-253 | 강사는 모니터링 종료 및 인증 폐기 상태를 확인한다. | E05 | ACT.READ_MONITOR_CLEANUP |
| UA-254 | 강사는 모니터링 종료 제한 사유를 확인한다. | E05 | ACT.READ_MONITOR_ISSUE |
| UA-255 | 강사는 종료된 모니터링의 새 시작을 요청한다. | E01, E02, E05 | ACT.REQUEST_MONITOR_START |

### EXCLUDED_BASE_CONFIRMED_SCOPE_TRACE
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-226 | 강사는 실행 중인 외부 업무의 일반 중단을 요청한다. | F18, F29 |  |
| UA-227 | 강사는 중단된 외부 업무의 자동 재개를 요청한다. | F18, F29 |  |
| UA-228 | 강사는 외부 심사 접수 취소를 요청한다. | F20, F29 |  |
| UA-229 | 강사는 기존 글을 유지한 채 동일 공고의 새 글 등록을 요청한다. | F19, F21 |  |
| UA-230 | 강사는 외부 게시물의 삭제를 요청한다. | F20, F21 |  |
| UA-231 | 강사는 유료 갱신 결제를 요청한다. | F21 |  |
| UA-232 | 강사는 수강생 유료 견적 발송을 요청한다. | F06 |  |
| UA-233 | 강사는 수업 일정 운영을 요청한다. | F06 |  |
| UA-301 | 강사는 외부 플랫폼 결제 수단을 설정한다. | F12, F13 |  |
| UA-302 | 강사는 외부 플랫폼의 세금계산서 발행 설정을 선택한다. | F12, F13 |  |
| UA-323 | 강사는 수강생 결제 업무를 요청한다. | F06 |  |
| UA-324 | 강사는 수강생 상담을 요청한다. | F06 |  |
| UA-325 | 강사는 별도 후기·영상 마케팅 제작을 요청한다. | F06 |  |

### HUMAN_OFFICIAL_PROCEDURE_NOT_SYSTEM_EXECUTION
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-096 | 강사는 외부 플랫폼의 계정 가입 절차를 수행한다. | F12, F13 | ACT.DIRECT_SIGNUP |
| UA-097 | 강사는 외부 플랫폼의 전문가 자격 인증을 수행한다. | F12, F13 | ACT.DIRECT_VERIFICATION_DOCUMENT |
| UA-098 | 강사는 외부 플랫폼의 필수 약관을 읽는다. | F12, F13 | ACT.DIRECT_TERMS_READ |
| UA-099 | 강사는 외부 플랫폼의 필수 약관 동의 여부를 선택한다. | F12, F13 | ACT.DIRECT_TERMS_DECISION |
| UA-100 | 강사는 외부 플랫폼의 정산 설정을 수행한다. | F12, F13 | ACT.DIRECT_SETTLEMENT |
| UA-299 | 강사는 외부 플랫폼 공식 사업자등록 증빙을 제출한다. | F12, F13 | ACT.DIRECT_VERIFICATION_DOCUMENT |
| UA-300 | 강사는 외부 플랫폼 공식 자격 증빙을 제출한다. | F12, F13 | ACT.DIRECT_VERIFICATION_DOCUMENT |

### PROPOSE_DEFER_HISTORY_EXPORT
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-267 | 강사는 작업 이력 다운로드를 요청한다. | F23, F24 |  |

### PROPOSE_EXCLUDE_SEPARATE_FULL_SOURCE_HISTORY
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-223 | 강사는 원본 변경 이력을 별도로 열람한다. | F05 |  |

### SCOPE_AND_CONTRACT_REVIEW_REQUIRED
| ID | SVO | 피처 | 정규화 동작 후보 |
|---|---|---|---|
| UA-008 | 강사는 자신의 작업 공간을 선택한다. | F02, F23 | ACT.SELECT_WORKSPACE |
| UA-151 | 강사는 제한 업무의 내부 작성안을 연다. | F06, F08, F29 | ACT.READ_DIRECT_DRAFT |
| UA-152 | 강사는 내부 직접 작성안을 검토한다. | F08, F29 | ACT.READ_INPUT_PLAN |
| UA-203 | 강사는 클래스 승인 메시지를 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-204 | 강사는 클래스 공지사항을 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-206 | 강사는 레슨 목적을 선택한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-207 | 강사는 대상 수강생 연령대를 선택한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-208 | 강사는 대상 수강생 성별 조건을 선택한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-209 | 강사는 직원 수를 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-210 | 강사는 팩스 연락처를 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-212 | 강사는 추가 유료 레슨 옵션 조건을 지정한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-213 | 강사는 추가 옵션 금액을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-214 | 강사는 플랫폼별 가격 공개 여부를 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-218 | 강사는 정확 대상의 비민감 확인 자료를 제공한다. | F13, F14 | ACT.PROVIDE_IDENTITY_EVIDENCE |
| UA-219 | 강사는 외부 임시 저장을 별도 업무로 요청한다. | F19 | ACT.REQUEST_DRAFT_SAVE |
| UA-220 | 강사는 외부 임시 저장 글을 연다. | F14, F25 | ACT.REQUEST_DRAFT_READ |
| UA-221 | 강사는 최초 모집 일정 설정을 요청한다. | F19, F29 | ACT.REQUEST_FIRST_SCHEDULE |
| UA-222 | 강사는 대표 서비스로 표시할 등록물을 지정한다. | F14, F20 | ACT.REQUEST_REPRESENTATIVE |
| UA-224 | 강사는 저장된 원본 목록의 검색 조건을 입력한다. | F02 | ACT.SEARCH_LESSON |
| UA-225 | 강사는 자신이 직접 처리한 외부 업무 결과를 보고한다. | F22, F29 | ACT.REPORT_DIRECT |
| UA-256 | 강사는 운영 장애 확인 요청을 제출한다. | F29 | ACT.REQUEST_OPS_INQUIRY |
| UA-257 | 강사는 운영 확인 요청의 처리 상태를 확인한다. | F29 | ACT.READ_OPS |
| UA-268 | 강사는 외부 등록물 검색 조건을 입력한다. | F14 | ACT.SEARCH_EXTERNAL |
| UA-272 | 강사는 내부 작성안의 보완을 요청한다. | F08, F10, F29 | ACT.REQUEST_DRAFT_REVISION |
| UA-280 | 강사는 서비스 작업 공간의 새 구성을 요청한다. | F02 | ACT.REQUEST_WORKSPACE |
| UA-282 | 강사는 보유 기술을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-283 | 강사는 보유 자격의 공개 소개를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-285 | 강사는 추가 레슨 옵션 종류를 선택한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-286 | 강사는 빠른 작업 가능 일수를 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-287 | 강사는 추가 수정 횟수를 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-288 | 강사는 추가 레슨 시간을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-289 | 강사는 추가 레슨 횟수를 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-290 | 강사는 추가 준비물 제공 수량을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-291 | 강사는 추가 강의실 제공 시간을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-292 | 강사는 맞춤 옵션 제목을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-293 | 강사는 맞춤 옵션 설명을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-294 | 강사는 맞춤 옵션 추가 작업일을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-295 | 강사는 튜터 채널을 선택한다. | F10, F14 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-297 | 강사는 프로필 이벤트 문구를 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-303 | 강사는 인증 연령대의 공개 여부를 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-304 | 강사는 전문가 이력의 분류를 선택한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-305 | 강사는 교육 이수 이력을 입력한다. | F01, F10 | ACT.FAMILY.PROVIDE_EDIT_VALUE, ACT.FAMILY.PROVIDE_EDIT_VALUE |
| UA-306 | 강사는 레슨 계획의 단계를 입력한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-307 | 강사는 커리큘럼별 수업 시간을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-308 | 강사는 커리큘럼별 레슨 가격을 입력한다. | F10, F11 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-309 | 강사는 공개할 외부 오픈채팅 링크를 입력한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-310 | 강사는 게시물 말머리를 선택한다. | F10 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-311 | 강사는 게시글 엮인글 허용 여부를 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-312 | 강사는 게시글 알림 설정을 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-313 | 강사는 게시물 공개 설정을 선택한다. | F10, F16 | ACT.FAMILY.PROVIDE_PLATFORM_VALUE |
| UA-314 | 강사는 추가 고유 입력 항목의 의미를 확인한다. | F06, F10 | ACT.READ_SUPPORT_AUTH |
| UA-321 | 강사는 내부 작성안을 활용한 외부 등록을 직접 수행한다. | F06, F08, F29 | ACT.DIRECT_REGISTRATION |
| UA-322 | 강사는 기존 게시물 검색 결과의 다음 페이지를 연다. | F14 | ACT.SEARCH_EXTERNAL |
| UA-329 | 강사는 외부 직접 작성에 필요한 등록 규격을 확인한다. | F06, F08 | ACT.READ_SUPPORT_AUTH |

## 6. 44개 플랫폼 업무
| ID | 플랫폼 | 업무 | 범위 | 실행 허용 |
|---|---|---|---|---|
| PS-PL01-CREATE | 크몽 | CREATE | included_priority | blocked_mock_only |
| PS-PL01-READ | 크몽 | READ | included_priority | blocked_mock_only |
| PS-PL01-UPDATE | 크몽 | UPDATE | included_priority | blocked_mock_only |
| PS-PL01-RENEW | 크몽 | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL01-STATUS | 크몽 | STATUS | included_priority | blocked_mock_only |
| PS-PL01-RESPOND | 크몽 | RESPOND | included_priority | blocked_mock_only |
| PS-PL02-CREATE | 탈잉 | CREATE | included_priority | blocked_mock_only |
| PS-PL02-READ | 탈잉 | READ | included_priority | blocked_mock_only |
| PS-PL02-UPDATE | 탈잉 | UPDATE | included_priority | blocked_mock_only |
| PS-PL02-RENEW | 탈잉 | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL02-STATUS | 탈잉 | STATUS | included_priority | blocked_mock_only |
| PS-PL02-RESPOND | 탈잉 | RESPOND | included_priority | blocked_mock_only |
| PS-PL03-CREATE | 숨고 | CREATE | included_priority | blocked_mock_only |
| PS-PL03-READ | 숨고 | READ | included_priority | blocked_mock_only |
| PS-PL03-UPDATE | 숨고 | UPDATE | included_priority | blocked_mock_only |
| PS-PL03-RENEW | 숨고 | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL03-STATUS | 숨고 | STATUS | included_priority | blocked_mock_only |
| PS-PL03-RESPOND | 숨고 | RESPOND | included_priority | blocked_mock_only |
| PS-PL04-CREATE | 프람피 | CREATE | included_later | blocked_mock_only |
| PS-PL04-READ | 프람피 | READ | included_later | blocked_mock_only |
| PS-PL04-UPDATE | 프람피 | UPDATE | included_later | blocked_mock_only |
| PS-PL04-RENEW | 프람피 | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL04-STATUS | 프람피 | STATUS | included_later | blocked_mock_only |
| PS-PL04-RESPOND | 프람피 | RESPOND | included_internal_only | blocked_mock_only |
| PS-PL05-CREATE | 뮬 | CREATE | included_later | blocked_mock_only |
| PS-PL05-READ | 뮬 | READ | included_later | blocked_mock_only |
| PS-PL05-UPDATE | 뮬 | UPDATE | included_later | blocked_mock_only |
| PS-PL05-RENEW | 뮬 | RENEW | included_later | blocked_mock_only |
| PS-PL05-STATUS | 뮬 | STATUS | included_later | blocked_mock_only |
| PS-PL05-RESPOND | 뮬 | RESPOND | included_internal_only | blocked_mock_only |
| PS-PL06-CREATE | 힙합플레이야 | CREATE | included_later | blocked_mock_only |
| PS-PL06-READ | 힙합플레이야 | READ | included_later | blocked_mock_only |
| PS-PL06-UPDATE | 힙합플레이야 | UPDATE | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL06-RENEW | 힙합플레이야 | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL06-STATUS | 힙합플레이야 | STATUS | included_later | blocked_mock_only |
| PS-PL06-RESPOND | 힙합플레이야 | RESPOND | included_internal_only | blocked_mock_only |
| PS-PL07-CREATE | 힙합LE | CREATE | included_later | blocked_mock_only |
| PS-PL07-READ | 힙합LE | READ | included_later | blocked_mock_only |
| PS-PL07-UPDATE | 힙합LE | UPDATE | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL07-RENEW | 힙합LE | RENEW | hold_unverified_or_unsupported | blocked_mock_only |
| PS-PL07-STATUS | 힙합LE | STATUS | included_later | blocked_mock_only |
| PS-PL07-RESPOND | 힙합LE | RESPOND | included_internal_only | blocked_mock_only |
| PS-PL02-FIRST-OPEN-SCHEDULE | 탈잉 | FIRST_OPEN_SCHEDULE | conditional_not_adopted | blocked_mock_only |
| PS-PL03-REPRESENTATIVE-SERVICE | 숨고 | REPRESENTATIVE_SERVICE | conditional_not_adopted | blocked_mock_only |


## 7. 258개 이전 동작 계약
개별 의미 동등성 대조는 미수행. 이전 계약 ID/라벨은 기계 원장 `term-source-trace-v1.2.json`의 prior_operations에서 보존. 
