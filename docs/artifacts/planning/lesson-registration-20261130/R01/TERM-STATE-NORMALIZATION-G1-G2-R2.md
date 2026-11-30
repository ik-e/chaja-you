# G1·G2 R2 의미 유형·레슨 정보 정규화 검토

R01 TASK-058 · 2026-11-30 · 기존 PR #69. **후보이며 정본 채택/정책/팀 합의/구현 승인 아님.** 이전 G1/G2는 근거로 보존.
원본 101 OBJ, 21 CTX, 19 REL의 141개 항목 재판정. OBJ 중 48개를 값으로 재분류 후보. 독립 식별 대상 45 유형(미채택/조건부 포함), 부모 귀속 요소 12 유형. DB 테이블 수 아님.

## 분류 체계

업무 단계나 동작명을 객체 그룹으로 만들지 않는다. 동일성 기준 분류와 정보가 표현하는 대상 기준 내용 투영은 별개. 값의 구성 방식과 사용 역할도 별개.

| 동일성 분류 | 기준 | 원본 수 | 후보 타입 수 |
|---|---|---:|---:|
| 관리 대상 (ENTITY) | 독립적인 도메인 동일성. 상위 슬롯·실행 발생·자원·과거 기록 동일성으로 설명되지 않음. | 12 | 7 |
| 귀속 구성 요소 (COMPONENT) | 정확 부모/버전 안에서 선택·변경할 로컬 항목 주소. 부모 없는 독립 동일성/수명 없음 후보. | 12 | 12 |
| 동작 발생 (OCCURRENCE) | 동작 종류가 아닌 특정 편집·처리·시도·실행의 발생 ID/세대. | 20 | 19 |
| 사용 자원 (RESOURCE) | 특정 발급·사용·차단·회수 자원의 동일성 및 접근 세대. | 3 | 3 |
| 고정 참조 기록 (RECORD) | 다른 동작/시점에서 과거 내용·근거·결정을 정확하게 참조/비교/철회/고정할 필요가 있는 불변 기록. | 26 | 16 |
| 정보값 (VALUE) | 소속 슬롯의 타입과 내용으로 표현. 별도 관리 identity 없이 exact selector 또는 correlation은 보존. | 49 | 17 |
| 관계 (RELATION) | 정확 양 끝점과 역할·범위·버전의 연결 사실. binding 수명이 필요한 경우만 독립 상태. | 19 | 14 |

## 레슨 정보 연결

```mermaid
flowchart TD
  L[레슨 관리 ID] --> R[확정 버전 기록]
  R --> C[레슨 내용값]
  E[레슨 편집 발생] --> EC[편집 내용값]
  E -. 기존 편집 기준 .-> R
  C --> I[커리큘럼 FAQ 포트폴리오]
  EC --> I
  C -. 자료 사용 관계 .-> M[제공 자료]
  EC -. 자료 사용 관계 .-> M
  M --> Q[권리 진술 및 공개 결정 기록]
  M --> X[추출 후보]
  X -. 선택과 반영 별도 .-> EC
  R --> S[승인 실행용 스냅샷]
  S --> P[플랫폼 입력안 버전]
  J[업무] --> G[정확 목표]
  G -. 입력안 귀속 .-> P
  P --> V[필드 후보 패키지 옵션 보완 질문]
  PE[입력안 편집 발생] -. 기준 버전 .-> P
  P --> AP[정보 승인 기록]
  AP --> AE[실행 승인 기록]
  AE --> F[수락 및 목표별 고정 입력]
```

입력안은 레슨 정보의 파생 버전. 단 exact 업무/목표/플랫폼/규칙/스냅샷을 참조하므로 레슨 직접 소유 구성 요소가 아니다. 자료는 원본 정보의 출처이자 참조 대상이며 다른 레슨/버전과 공유 가능. 커리큘럼 등은 정확 부모에 귀속되는 구성 요소.

| 관계 | 출발 | 연결 | 도착 | 제약 |
|---|---|---|---|---|
| L01 | OBJ.ACCOUNT | OWNS | OBJ.LESSON | exact owner + lesson id; 최초 확정 후 존재 |
| L02 | OBJ.LESSON | LATEST_REFERENCE | OBJ.LESSON_REVISION | 최신 참조 및 새 불변 revision/명령 결과 원자 확정; D02 |
| L03 | OBJ.LESSON_REVISION | CONTAINS_VALUE | VAL.LESSON_CONTENT | 확정 내용과 관리 ID 분리 |
| L04 | OBJ.LESSON_EDIT | CONTAINS_VALUE | VAL.LESSON_EDIT_CONTENT | 편집값/저장 초안/확정 구별 |
| L05 | OBJ.LESSON_EDIT | BASE_IF_EXISTING | OBJ.LESSON_REVISION | NEW에는 기준 확정본 없음 |
| L06 | VAL.LESSON_CONTENT\|VAL.LESSON_EDIT_CONTENT | HAS_COMPONENT | OBJ.CURRICULUM\|OBJ.FAQ\|OBJ.PORTFOLIO | 정확 부모/버전/item ID; 가변 참조 공유 금지 |
| L07 | VAL.LESSON_CONTENT\|VAL.LESSON_EDIT_CONTENT\|OBJ.CURRICULUM\|OBJ.PORTFOLIO | USES_VIA_REL.MATERIAL_USE | OBJ.MATERIAL | 정확 부모/버전/목적; 다른 레슨도 동일 자료 사용 가능 |
| L08 | OBJ.MATERIAL | HAS_REFERENCED_DECISION | OBJ.MATERIAL_RIGHT_DECLARATION\|OBJ.MATERIAL_DISCLOSURE_DECISION | 결정/진술 기록과 현재 판정 구별 |
| L09 | CTX.EXTRACTION_RUN | PRODUCES | OBJ.EXTRACT | 정확 자료/편집 revision/LF; 확정본 자동 수정 금지 |
| L10 | OBJ.LESSON_REVISION | SOURCE_FOR | OBJ.SNAPSHOT | 정확 원본 버전/범위/digest |
| L11 | OBJ.JOB | CONTAINS | OBJ.GOAL | 목표의 정확 업무 귀속 |
| L12 | OBJ.SNAPSHOT | SOURCE_FOR_TRANSFORM | OBJ.INPUT_PLAN | exact job/goal/platform/rule/version; 파생 관계, 레슨 직접 소유 아님 |
| L13 | OBJ.INPUT_PLAN | HAS_COMPONENT | OBJ.INPUT\|OBJ.PACKAGE\|OBJ.EXTRA_OPTION\|OBJ.QUESTION | 정확 plan/version/field/parent/item |
| L14 | OBJ.INPUT_EDIT | BASE_REFERENCE | OBJ.INPUT_PLAN | 원본 수정은 별도 레슨 편집; SAVED 전이 HOLD |
| L15 | OBJ.QUESTION | HAS_COMPONENT | OBJ.ALTERNATIVE | 정확 질문/버전/필드/규칙 |
| L16 | OBJ.LESSON_EDIT | HAS_COMPARISON | OBJ.CONFLICT | base/current/edited exact slot |
| L17 | OBJ.INFO_APPROVAL | REFERENCES | OBJ.INPUT_PLAN | exact input/version/digest 및 승인 범위 |
| L18 | OBJ.EXEC_APPROVAL | REFERENCES | OBJ.INFO_APPROVAL\|OBJ.GOAL | 정보 승인과 실행 승인 효과 구별 |
| L19 | OBJ.ACCEPTED_EXECUTION | FREEZES | OBJ.EXEC_APPROVAL\|VAL.FROZEN_INPUT | 수락 후 입력 범위 변경 금지 |
| L20 | VAL.EXTERNAL_TARGET_REF | DENOTES | FOREIGN_REFERENT | 외부 실제 대상≠내부 식별 정보 |
| L21 | OBJ.LESSON | REL.LESSON_LINK | VAL.EXTERNAL_TARGET_REF | 관리 연결 해제≠외부 삭제 |
| L22 | CTX.INTERNAL_COMMAND | HAS_INPUT_OUTPUT | VAL.COMMAND_REQUEST_DATA\|VAL.COMMAND_RESULT_DATA | 요청값/결과값/상관 키/커밋 상태 분리 |
| L23 | OBJ.INPUT_PLAN\|OBJ.JOB\|CTX.SESSION\|CTX.EXTERNAL_SESSION | HAS_SCOPED_CHECK_RESULT | VAL.CHECK_RESULT_DATA | 필요 근거만 고정 기록, 현재 판정 별도 |
| L24 | OBJ.OBSERVATION | EVIDENCE_FOR | OBJ.EFFECT_RESULT | NOT_FOUND 단독으로 삭제 성공/재쓰기 판단 금지 |
| L25 | OBJ.RIGHT_REQUEST | PROCESSED_BY | CTX.RIGHT_PROCESS | 원 요청과 처리 단계 및 결과값 분리 |
| L26 | OBJ.OPS_INCIDENT | HAS_SCOPED_RESULT | VAL.OPS_RESPONSE_DATA\|VAL.OPS_NOTICE_DELIVERY_DATA | 사건 개폐와 개별 조치/전달 결과 구별 |

## 동작과 값의 구별

| 동작 | 입력/대상 | 출력값 | 식별 객체 필요성 |
|---|---|---|---|
| 검증하다 | 정확 대상/규칙/범위 | VAL.CHECK_RESULT_DATA | 다섯 검사의 독립 객체 승격 금지. 필요한 근거만 고정 기록에 포함. exact check correlation 유지. |
| 승인/거절하다 | 정확 대상 버전/범위 | 승인 결정값(E.CHOICE 등) | 정보/실행/인증 유지 승인은 이후 참조/철회가 필요한 기록 후보로 유지. |
| 저장/연결/실행 요청하다 | VAL.COMMAND_REQUEST_DATA | VAL.COMMAND_RESULT_DATA | CTX.INTERNAL_COMMAND의 상태 별도. source request ID/receipt 상관관계 HOLD. |
| 관측하다 | 외부 대상 참조값 | 관측값 | 비교 및 독립 효과 판정에서 참조하는 관측 기록 유지. |
| 적용 범위를 결정하다 | 정확 입력 버전/후보 | VAL.APPLY_SCOPE_DECISION | 값이며 저장 반영 동작 아님. |

## 내용 기준 전수 검토 투영

### 계정·인증 (17개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.ACCOUNT | OBJ.ACCOUNT | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.TERMS_DECISION | VAL.TERMS_DECISION_DATA | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.EXTERNAL_ACCOUNT | VAL.EXTERNAL_ACCOUNT_REF/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.ACCESS_CHECK | VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.SESSION_CLEANUP | VAL.SESSION_CLEANUP_RESULT | VALUE | DESIGN_CANDIDATE_ONLY |
| CTX.VISIT | CTX.VISIT | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.AUTH_ATTEMPT | CTX.AUTH_ATTEMPT | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.SESSION | CTX.SESSION | RESOURCE | DESIGN_CANDIDATE_ONLY |
| CTX.EXTERNAL_AUTH | CTX.EXTERNAL_AUTH | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.EXTERNAL_SESSION | CTX.EXTERNAL_SESSION | RESOURCE | BLOCKED |
| CTX.EXTERNAL_ACCESS | CTX.EXTERNAL_ACCESS | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.VIEWER_GRANT | CTX.VIEWER_GRANT | RESOURCE | DESIGN_CANDIDATE_ONLY |
| REL.ROLE_ASSIGNMENT | REL.ROLE_ASSIGNMENT | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.AUTH_SCOPE | REL.AUTH_SCOPE | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.PASSWORD_BINDING | REL.PASSWORD_BINDING | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.PROVIDER_BINDING | REL.PROVIDER_BINDING | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.ACCOUNT_LINK | REL.ACCOUNT_LINK | RELATION | DESIGN_CANDIDATE_ONLY |

### 레슨 및 레슨 정보 (48개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.MATERIAL_TEXT | OBJ.MATERIAL/TEXT | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_TEXT | OBJ.MATERIAL_RIGHT_DECLARATION/TEXT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_TEXT | OBJ.MATERIAL_DISCLOSURE_DECISION/TEXT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.MATERIAL_IMAGE | OBJ.MATERIAL/IMAGE | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_IMAGE | OBJ.MATERIAL_RIGHT_DECLARATION/IMAGE | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_IMAGE | OBJ.MATERIAL_DISCLOSURE_DECISION/IMAGE | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.MATERIAL_VIDEO | OBJ.MATERIAL/VIDEO | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_VIDEO | OBJ.MATERIAL_RIGHT_DECLARATION/VIDEO | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_VIDEO | OBJ.MATERIAL_DISCLOSURE_DECISION/VIDEO | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.MATERIAL_AUDIO | OBJ.MATERIAL/AUDIO | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_AUDIO | OBJ.MATERIAL_RIGHT_DECLARATION/AUDIO | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_AUDIO | OBJ.MATERIAL_DISCLOSURE_DECISION/AUDIO | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.MATERIAL_DOCUMENT | OBJ.MATERIAL/DOCUMENT | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_DOCUMENT | OBJ.MATERIAL_RIGHT_DECLARATION/DOCUMENT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_DOCUMENT | OBJ.MATERIAL_DISCLOSURE_DECISION/DOCUMENT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.MATERIAL_URL | OBJ.MATERIAL/URL | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_URL | OBJ.MATERIAL_RIGHT_DECLARATION/URL | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.DISCLOSURE_URL | OBJ.MATERIAL_DISCLOSURE_DECISION/URL | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.CURRICULUM | OBJ.CURRICULUM | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.FAQ | OBJ.FAQ | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.PORTFOLIO | OBJ.PORTFOLIO | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.PACKAGE | OBJ.PACKAGE | COMPONENT | BLOCKED |
| OBJ.EXTRA_OPTION | OBJ.EXTRA_OPTION | COMPONENT | BLOCKED |
| OBJ.LESSON | OBJ.LESSON | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.NEW_EDIT | OBJ.LESSON_EDIT/NEW | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| OBJ.EXISTING_EDIT | OBJ.LESSON_EDIT/EXISTING | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| OBJ.SNAPSHOT | OBJ.SNAPSHOT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.INPUT_PLAN | OBJ.INPUT_PLAN | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.INPUT_EDIT | OBJ.INPUT_EDIT | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| OBJ.INPUT_CHECK | VAL.CHECK_RESULT_DATA/FIELD | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.QUESTION | OBJ.QUESTION | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.APPLY_DECISION | VAL.APPLY_SCOPE_DECISION | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.SAVE_NEW_REQUEST | VAL.COMMAND_REQUEST_DATA/SAVE_NEW | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.SAVE_EXISTING_REQUEST | VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.DIRECT_DRAFT | OBJ.DIRECT_DRAFT | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.INPUT | OBJ.INPUT | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.EXTRACT | OBJ.EXTRACT | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.CONFLICT | OBJ.CONFLICT | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.ALTERNATIVE | OBJ.ALTERNATIVE | COMPONENT | DESIGN_CANDIDATE_ONLY |
| OBJ.LESSON_REVISION | OBJ.LESSON_REVISION | RECORD | DESIGN_CANDIDATE_ONLY |
| CTX.EXTRACTION_RUN | CTX.EXTRACTION_RUN | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.MATERIAL_RECEIVE | CTX.MATERIAL_RECEIVE | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| REL.USE_TEXT | REL.MATERIAL_USE/TEXT | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.USE_IMAGE | REL.MATERIAL_USE/IMAGE | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.USE_VIDEO | REL.MATERIAL_USE/VIDEO | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.USE_AUDIO | REL.MATERIAL_USE/AUDIO | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.USE_DOCUMENT | REL.MATERIAL_USE/DOCUMENT | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.USE_URL | REL.MATERIAL_USE/URL | RELATION | DESIGN_CANDIDATE_ONLY |

### 외부 플랫폼 대상 (38개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.EXT_KMONG_PRODUCT | VAL.EXTERNAL_TARGET_REF/KMONG/PRODUCT/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_KMONG_PACKAGE | VAL.EXTERNAL_TARGET_REF/KMONG/PACKAGE/EXT_KMONG_PRODUCT | VALUE | BLOCKED |
| OBJ.EXT_KMONG_OPTION | VAL.EXTERNAL_TARGET_REF/KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE | VALUE | BLOCKED |
| OBJ.EXT_KMONG_EXPERT_PROFILE | VAL.EXTERNAL_TARGET_REF/KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_TALING_CLASS | VAL.EXTERNAL_TARGET_REF/TALING/CLASS/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_TALING_TUTOR_PROFILE | VAL.EXTERNAL_TARGET_REF/TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_TALING_CURRICULUM_SESSION | VAL.EXTERNAL_TARGET_REF/TALING/CURRICULUM_SESSION/EXT_TALING_CLASS | VALUE | BLOCKED |
| OBJ.EXT_TALING_SCHEDULE | VAL.EXTERNAL_TARGET_REF/TALING/SCHEDULE/EXT_TALING_CLASS | VALUE | BLOCKED |
| OBJ.EXT_SOOMGO_PROFILE | VAL.EXTERNAL_TARGET_REF/SOOMGO/PROFILE/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_SOOMGO_SERVICE_REL | VAL.EXTERNAL_TARGET_REF/SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_PROFILE | VAL.EXTERNAL_TARGET_REF/PROMPIE/PROFILE/EXTERNAL_ACCOUNT | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_FIELD_REL | VAL.EXTERNAL_TARGET_REF/PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_CURRICULUM | VAL.EXTERNAL_TARGET_REF/PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_PRICE_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_PORTFOLIO_ITEM | VAL.EXTERNAL_TARGET_REF/PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_FAQ_ANSWER | VAL.EXTERNAL_TARGET_REF/PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_EDUCATION_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_TRAINING_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_PROMPIE_CAREER_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE | VALUE | BLOCKED |
| OBJ.EXT_MULE_POST | VAL.EXTERNAL_TARGET_REF/MULE/POST/EXT_MULE_BOARD | VALUE | BLOCKED |
| OBJ.EXT_MULE_BOARD | VAL.EXTERNAL_TARGET_REF/MULE/BOARD/PLATFORM | VALUE | BLOCKED |
| OBJ.EXT_HIPHOPPLAYA_POST | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD | VALUE | BLOCKED |
| OBJ.EXT_HIPHOPPLAYA_BOARD | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/BOARD/PLATFORM | VALUE | BLOCKED |
| OBJ.EXT_HIPHOPLE_POST | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY | VALUE | BLOCKED |
| OBJ.EXT_HIPHOPLE_CATEGORY | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/CATEGORY/PLATFORM | VALUE | BLOCKED |
| OBJ.TARGET_OBSERVATION | OBJ.TARGET_OBSERVATION | RECORD | BLOCKED |
| OBJ.EXTERNAL_TERMS | VAL.EXTERNAL_TERMS_REPORT_DATA | VALUE | NOT_ADOPTED |
| OBJ.OBSERVATION | OBJ.OBSERVATION | RECORD | BLOCKED |
| OBJ.MONITOR | OBJ.MONITOR | ENTITY | P2_HOLD |
| OBJ.RETENTION_APPROVAL | OBJ.RETENTION_APPROVAL/RETENTION | RECORD | P2_HOLD |
| OBJ.MONITOR_ALERT | VAL.MONITOR_ALERT_DATA | VALUE | NOT_ADOPTED |
| OBJ.LINK_REQUEST | VAL.COMMAND_REQUEST_DATA/CREATE_LINK | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.MONITOR_CLEANUP | VAL.MONITOR_CLEANUP_DATA | VALUE | NOT_ADOPTED |
| OBJ.EXTERNAL_APPLICATION_REF | VAL.EXTERNAL_TARGET_REF/VARIABLE/APPLICATION/MANAGED_LISTING | VALUE | P2_HOLD |
| CTX.READ_REQUEST | CTX.READ_REQUEST | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.MONITOR_RUN | CTX.MONITOR_RUN | OCCURRENCE | P2_HOLD |
| REL.OBSERVATION_TARGET | REL.OBSERVATION_TARGET | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.LESSON_LINK | REL.LESSON_LINK | RELATION | DESIGN_CANDIDATE_ONLY |

### 업무·효과 (21개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.JOB | OBJ.JOB | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.GOAL | OBJ.GOAL | COMPONENT | BLOCKED |
| OBJ.EXT_PERMISSION | VAL.CHECK_RESULT_DATA/EXTERNAL_PERMISSION | VALUE | BLOCKED |
| OBJ.PREREQUISITE | VAL.CHECK_RESULT_DATA/PREREQUISITE | VALUE | BLOCKED |
| OBJ.DIRECT_REPORT | VAL.DIRECT_REPORT_DATA | VALUE | NOT_ADOPTED |
| OBJ.INFO_APPROVAL | OBJ.INFO_APPROVAL/INFO | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.EXEC_APPROVAL | OBJ.EXEC_APPROVAL/EXECUTION | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.EXEC_CHECK | VAL.CHECK_RESULT_DATA/EXECUTION_GATE | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.ACCEPTED_EXECUTION | OBJ.ACCEPTED_EXECUTION | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.EFFECT_RESULT | OBJ.EFFECT_RESULT | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.ISSUE | OBJ.ISSUE | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.JOB_RESULT | VAL.JOB_RESULT_DATA | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.EXEC_REQUEST | VAL.COMMAND_REQUEST_DATA/EXECUTE | VALUE | DESIGN_CANDIDATE_ONLY |
| CTX.WRITE_ATTEMPT | CTX.WRITE_ATTEMPT | OCCURRENCE | BLOCKED |
| CTX.SELECTION | CTX.SELECTION | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.WORK_EXECUTION | CTX.WORK_EXECUTION | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.EFFECT_SCOPE | VAL.EFFECT_SCOPE/EFFECT_SCOPE | VALUE | DESIGN_CANDIDATE_ONLY |
| CTX.JOB_PREPARATION | CTX.JOB_PREPARATION | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.APPROVAL_REVOCATION | CTX.APPROVAL_REVOCATION | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| REL.APPROVAL_BINDING | REL.APPROVAL_BINDING | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.ACCEPTANCE_FREEZE | REL.ACCEPTANCE_FREEZE | RELATION | DESIGN_CANDIDATE_ONLY |

### 개인정보 권리 (3개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.RIGHT_REQUEST | OBJ.RIGHT_REQUEST | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.RIGHT_RESULT | VAL.RIGHT_PROCESS_RESULT | VALUE | DESIGN_CANDIDATE_ONLY |
| CTX.RIGHT_PROCESS | CTX.RIGHT_PROCESS | OCCURRENCE | DESIGN_CANDIDATE_ONLY |

### 서비스 운영 (6개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.QUALITY_SAMPLE | OBJ.QUALITY_SAMPLE | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.OPS_INCIDENT | OBJ.OPS_INCIDENT | ENTITY | DESIGN_CANDIDATE_ONLY |
| OBJ.OPS_RESPONSE | VAL.OPS_RESPONSE_DATA | VALUE | DESIGN_CANDIDATE_ONLY |
| OBJ.OPS_INQUIRY | VAL.OPS_INQUIRY_DATA/OPS_INQUIRY | VALUE | NOT_ADOPTED |
| OBJ.OPS_NOTICE_DELIVERY | VAL.OPS_NOTICE_DELIVERY_DATA | VALUE | DESIGN_CANDIDATE_ONLY |
| CTX.OPS_INCIDENT_RESPONSE | CTX.OPS_INCIDENT_RESPONSE | OCCURRENCE | DESIGN_CANDIDATE_ONLY |

### 공통 데이터·처리 (8개 source)

| 원본 | 정규 유형/variant | 동일성 분류 | 범위 |
|---|---|---|---|
| OBJ.EVIDENCE | OBJ.EVIDENCE | RECORD | DESIGN_CANDIDATE_ONLY |
| OBJ.WORKSPACE | OBJ.WORKSPACE | ENTITY | NOT_ADOPTED |
| CTX.INTERNAL_COMMAND | CTX.INTERNAL_COMMAND | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| CTX.RESULT_CHECK | CTX.RESULT_CHECK | OCCURRENCE | DESIGN_CANDIDATE_ONLY |
| REL.OWNER | REL.OWNER | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.CONTAINS | REL.CONTAINS | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.EVIDENCE_REFERENCE | REL.EVIDENCE_REFERENCE | RELATION | DESIGN_CANDIDATE_ONLY |
| REL.ATTEMPT_CORRELATION | REL.ATTEMPT_CORRELATION | RELATION | DESIGN_CANDIDATE_ONLY |

## 141개 항목 개별 판정

| 기존 ID | 정규 타입/variant | 유형 | 정확 주소 | 상태 처리 | 근거 |
|---|---|---|---|---|---|
| OBJ.ACCOUNT | OBJ.ACCOUNT | ENTITY | account_id | ST.ACCOUNT_LIFECYCLE, ST.ACCOUNT_ACCESS_POLICY | 계정과 사람·역할·접속은 다른 단위. 계정의 생명주기와 접근 제한 축을 유지. |
| OBJ.EVIDENCE | OBJ.EVIDENCE | RECORD | evidence_id + 출처/위치/시점; digest는 보조 | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 여러 판단과 업무가 동일 출처·위치·시점의 근거를 참조(REL.EVIDENCE_REFERENCE). |
| OBJ.TERMS_DECISION | VAL.TERMS_DECISION_DATA | VALUE | visit/account + exact rule/version + decision key | NO_INDEPENDENT_STATE | 가입 결정 근거값; 계정 생성 별도. 기존 결정 ID 보존. |
| OBJ.MATERIAL_TEXT | OBJ.MATERIAL/TEXT | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_TEXT | OBJ.MATERIAL_RIGHT_DECLARATION/TEXT | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_TEXT | OBJ.MATERIAL_DISCLOSURE_DECISION/TEXT | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.MATERIAL_IMAGE | OBJ.MATERIAL/IMAGE | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_IMAGE | OBJ.MATERIAL_RIGHT_DECLARATION/IMAGE | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_IMAGE | OBJ.MATERIAL_DISCLOSURE_DECISION/IMAGE | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.MATERIAL_VIDEO | OBJ.MATERIAL/VIDEO | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_VIDEO | OBJ.MATERIAL_RIGHT_DECLARATION/VIDEO | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_VIDEO | OBJ.MATERIAL_DISCLOSURE_DECISION/VIDEO | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.MATERIAL_AUDIO | OBJ.MATERIAL/AUDIO | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_AUDIO | OBJ.MATERIAL_RIGHT_DECLARATION/AUDIO | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_AUDIO | OBJ.MATERIAL_DISCLOSURE_DECISION/AUDIO | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.MATERIAL_DOCUMENT | OBJ.MATERIAL/DOCUMENT | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_DOCUMENT | OBJ.MATERIAL_RIGHT_DECLARATION/DOCUMENT | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_DOCUMENT | OBJ.MATERIAL_DISCLOSURE_DECISION/DOCUMENT | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.MATERIAL_URL | OBJ.MATERIAL/URL | ENTITY | owner + material_kind + material_id | ST.MATERIAL_RETENTION | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음. |
| OBJ.RIGHT_URL | OBJ.MATERIAL_RIGHT_DECLARATION/URL | RECORD | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.DISCLOSURE_URL | OBJ.MATERIAL_DISCLOSURE_DECISION/URL | RECORD | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생. |
| OBJ.CURRICULUM | OBJ.CURRICULUM | COMPONENT | exact parent content revision + curriculum_id; sequence is position | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음. |
| OBJ.FAQ | OBJ.FAQ | COMPONENT | parent content scope + faq_id + revision | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음. |
| OBJ.PORTFOLIO | OBJ.PORTFOLIO | COMPONENT | parent content scope + portfolio_id + revision | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음. |
| OBJ.PACKAGE | OBJ.PACKAGE | COMPONENT | 정확 플랫폼 입력안/목표 + package_id 또는 검증된 native 구분값 | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음. |
| OBJ.EXTRA_OPTION | OBJ.EXTRA_OPTION | COMPONENT | 정확 부모 패키지 또는 상품/입력안 + option_id | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음. |
| OBJ.LESSON | OBJ.LESSON | ENTITY | owner + lesson_id | ST.LESSON_MANAGEMENT | 독립 관리 ID; 최초 확정 이전 부재, 편집이나 최신/과거 버전은 별개. 내부 관리 종료와 외부 삭제 구별. |
| OBJ.NEW_EDIT | OBJ.LESSON_EDIT/NEW | OCCURRENCE | owner + legacy namespace(kind) + edit_id; EXISTING requires lesson and base revision | ST.EDIT_LIFECYCLE | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개. |
| OBJ.EXISTING_EDIT | OBJ.LESSON_EDIT/EXISTING | OCCURRENCE | owner + legacy namespace(kind) + edit_id; EXISTING requires lesson and base revision | ST.EDIT_LIFECYCLE | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개. |
| OBJ.SNAPSHOT | OBJ.SNAPSHOT | RECORD | snapshot_id + exact source revision + scope + digest | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 승인/실행 고정 입력은 원본 변경 이후에도 독립 참조. |
| OBJ.EXTERNAL_ACCOUNT | VAL.EXTERNAL_ACCOUNT_REF/EXTERNAL_ACCOUNT | VALUE | platform + verified official account key | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_KMONG_PRODUCT | VAL.EXTERNAL_TARGET_REF/KMONG/PRODUCT/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_KMONG_PACKAGE | VAL.EXTERNAL_TARGET_REF/KMONG/PACKAGE/EXT_KMONG_PRODUCT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_KMONG_OPTION | VAL.EXTERNAL_TARGET_REF/KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_KMONG_EXPERT_PROFILE | VAL.EXTERNAL_TARGET_REF/KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_TALING_CLASS | VAL.EXTERNAL_TARGET_REF/TALING/CLASS/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_TALING_TUTOR_PROFILE | VAL.EXTERNAL_TARGET_REF/TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_TALING_CURRICULUM_SESSION | VAL.EXTERNAL_TARGET_REF/TALING/CURRICULUM_SESSION/EXT_TALING_CLASS | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_TALING_SCHEDULE | VAL.EXTERNAL_TARGET_REF/TALING/SCHEDULE/EXT_TALING_CLASS | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_SOOMGO_PROFILE | VAL.EXTERNAL_TARGET_REF/SOOMGO/PROFILE/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_SOOMGO_SERVICE_REL | VAL.EXTERNAL_TARGET_REF/SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_PROFILE | VAL.EXTERNAL_TARGET_REF/PROMPIE/PROFILE/EXTERNAL_ACCOUNT | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_FIELD_REL | VAL.EXTERNAL_TARGET_REF/PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_CURRICULUM | VAL.EXTERNAL_TARGET_REF/PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_PRICE_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_PORTFOLIO_ITEM | VAL.EXTERNAL_TARGET_REF/PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_FAQ_ANSWER | VAL.EXTERNAL_TARGET_REF/PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_EDUCATION_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_TRAINING_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_PROMPIE_CAREER_ENTRY | VAL.EXTERNAL_TARGET_REF/PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_MULE_POST | VAL.EXTERNAL_TARGET_REF/MULE/POST/EXT_MULE_BOARD | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_MULE_BOARD | VAL.EXTERNAL_TARGET_REF/MULE/BOARD/PLATFORM | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_HIPHOPPLAYA_POST | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_HIPHOPPLAYA_BOARD | VAL.EXTERNAL_TARGET_REF/HIPHOPPLAYA/BOARD/PLATFORM | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_HIPHOPLE_POST | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.EXT_HIPHOPLE_CATEGORY | VAL.EXTERNAL_TARGET_REF/HIPHOPLE/CATEGORY/PLATFORM | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| OBJ.TARGET_OBSERVATION | OBJ.TARGET_OBSERVATION | RECORD | observation_id + 정확 후보/대상 + 조회 시점 | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 대상 선택/관리 연결이 동일성 근거의 특정 관측을 참조. |
| OBJ.JOB | OBJ.JOB | ENTITY | owner + job_id; selection/preparation generation is binding, not ID | DERIVED_FROM_CHILD_OCCURRENCES | 업무 ID는 귀속 루트. 선택/준비/수락/실행/결과 생명주기를 한 축으로 합치지 않음. |
| OBJ.GOAL | OBJ.GOAL | COMPONENT | job_id + goal_id; exact work kind, target/new slot, effect scope | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 목표별 영향·결과·시도를 독립 참조. 상태는 준비/효과 판정으로 투영. |
| OBJ.INPUT_PLAN | OBJ.INPUT_PLAN | RECORD | job_id + goal_id + input_plan_id + version | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정보 승인/수락이 exact 변환 데이터 버전과 digest를 참조. 새 변환 이후에도 기존 버전과 구별. |
| OBJ.INPUT_EDIT | OBJ.INPUT_EDIT | OCCURRENCE | owner + edit_id; exact input_plan and base_version | ST.INPUT_EDIT_LIFECYCLE | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개. |
| OBJ.INPUT_CHECK | VAL.CHECK_RESULT_DATA/FIELD | VALUE | input_plan/version + exact field/parent + rule + evaluation/check_key | NO_INDEPENDENT_STATE | 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만. |
| OBJ.QUESTION | OBJ.QUESTION | COMPONENT | question_id + input_plan/version + field/parent + check | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 질문 내용과 발생 버전은 기록; 해결 여부는 답변/재검사/대체 근거의 투영. |
| OBJ.APPLY_DECISION | VAL.APPLY_SCOPE_DECISION | VALUE | input/version/field/candidate + actor + decision key | NO_INDEPENDENT_STATE | 적용 범위 결정 결과값; 실제 원본/업무 입력안 저장과 구별. |
| OBJ.ACCESS_CHECK | VAL.CHECK_RESULT_DATA/INTERNAL_ACCESS | VALUE | actor/account/session + action/target/scope + rule + evaluation/check_key | NO_INDEPENDENT_STATE | 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만. |
| OBJ.EXT_PERMISSION | VAL.CHECK_RESULT_DATA/EXTERNAL_PERMISSION | VALUE | job/goal + account/session/generation + scope/rule + evaluation/check_key | NO_INDEPENDENT_STATE | 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만. |
| OBJ.PREREQUISITE | VAL.CHECK_RESULT_DATA/PREREQUISITE | VALUE | job/goal + prerequisite scope/rule + evaluation/check_key | NO_INDEPENDENT_STATE | 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만. |
| OBJ.EXTERNAL_TERMS | VAL.EXTERNAL_TERMS_REPORT_DATA | VALUE | account/rule + report key | NO_INDEPENDENT_STATE | 외부 약관 보고값; 공식 동의 아님, 미채택. |
| OBJ.DIRECT_REPORT | VAL.DIRECT_REPORT_DATA | VALUE | job/goal + exact procedure/rule/report key | NO_INDEPENDENT_STATE | 직접 수행 보고값; 실제 효과 근거 아님, 미채택. |
| OBJ.INFO_APPROVAL | OBJ.INFO_APPROVAL/INFO | RECORD | approval_id + kind + decider + 정확 scope/version + decision time | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | B.DECIDE_EXEC가 exact 정보 승인 버전 및 범위를 참조. |
| OBJ.EXEC_APPROVAL | OBJ.EXEC_APPROVAL/EXECUTION | RECORD | approval_id + kind + decider + 정확 scope/version + decision time | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 수락/검사/철회가 exact 실행 승인 ID/범위를 참조. |
| OBJ.EXEC_CHECK | VAL.CHECK_RESULT_DATA/EXECUTION_GATE | VALUE | job/goal + approval/scope/rule + evaluation/check_key | NO_INDEPENDENT_STATE | 원본 minimum_retention: 검사 결과값 기본, 필요한 검사 근거만 고정 기록에 보존. 정확 check_key 및 host를 유지하여 읽기·보완 질문·실행 검사에 참조; 별도 검사 객체 승격은 독립 참조/보존 근거가 입증될 때만. |
| OBJ.ACCEPTED_EXECUTION | OBJ.ACCEPTED_EXECUTION | RECORD | accepted_id + job + request key + exact approvals/input versions | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 복수 실행/시도가 동일 수락 기록과 고정 목표별 입력을 참조. |
| OBJ.OBSERVATION | OBJ.OBSERVATION | RECORD | observation_id + read_request + stable target + dimension/field + time | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 전후 비교 및 효과 판정이 특정 외부 관측을 참조. |
| OBJ.EFFECT_RESULT | OBJ.EFFECT_RESULT | RECORD | result_id + goal + attempt/effect identity + 판정 버전 | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 개별 효과/시도별 판정을 후속 조회·나머지 처리에서 참조. |
| OBJ.ISSUE | OBJ.ISSUE | RECORD | issue_id + affected scope/version + evidence | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 후속 조치·문제 조회가 동일 문제 발생/영향 범위를 참조. 부모 귀속 대안 검토. |
| OBJ.JOB_RESULT | VAL.JOB_RESULT_DATA | VALUE | job_id + result version/legacy key | NO_INDEPENDENT_STATE | 정확 목표별 결과 묶음. 부모 내 과거 결과 참조 보존. |
| OBJ.SESSION_CLEANUP | VAL.SESSION_CLEANUP_RESULT | VALUE | session_id/generation + cleanup attempt/result key | NO_INDEPENDENT_STATE | 차단과 실제 폐기 확인값을 분리; 세션 수명과 구별. |
| OBJ.RIGHT_REQUEST | OBJ.RIGHT_REQUEST | RECORD | request_id + requester + exact subject/scope/kind | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 계정 없는 권리자 요청도 독립 식별. 처리 및 결과가 원 요청을 참조. |
| OBJ.RIGHT_RESULT | VAL.RIGHT_PROCESS_RESULT | VALUE | right_request_id + process generation/result key | NO_INDEPENDENT_STATE | 범위별 권리 처리 결과. 요청 및 처리 발생 별도. |
| OBJ.QUALITY_SAMPLE | OBJ.QUALITY_SAMPLE | RECORD | sample_id + rule revision + measurement scope/window + time | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 정확 기간/범위/기준 버전 측정 근거를 사건 생성에서 참조. |
| OBJ.OPS_INCIDENT | OBJ.OPS_INCIDENT | ENTITY | incident_id + exact rule/sample/affected scope | ST.INCIDENT_LIFECYCLE | 동일 사건은 여러 조치 발생을 가질 수 있다. 사건 개폐는 사건에 귀속하는 후보; 조치별 응답은 별개. |
| OBJ.OPS_RESPONSE | VAL.OPS_RESPONSE_DATA | VALUE | incident_id + response generation/legacy key | NO_INDEPENDENT_STATE | 조치 내용 및 근거값. 독립 응답 발생 수명은 HOLD. |
| OBJ.MONITOR | OBJ.MONITOR | ENTITY | owner + monitor_id + config_version | ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE | 설정과 개별 읽기 실행 분리. P2 비활성; 기존 상태 코드의 정확 귀속 미확정. |
| OBJ.RETENTION_APPROVAL | OBJ.RETENTION_APPROVAL/RETENTION | RECORD | approval_id+owner+scope+version+time | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | P2 조건부 설정 버전과 철회 대상의 정확 참조. |
| OBJ.MONITOR_ALERT | VAL.MONITOR_ALERT_DATA | VALUE | monitor/version + delivery key | NO_INDEPENDENT_STATE | 자동 조회 알림 후보 미채택. |
| OBJ.WORKSPACE | OBJ.WORKSPACE | ENTITY | owner + workspace_id | ST.WORKSPACE_LIFECYCLE | 독립 작업 공간 미채택. 기존 후보 ID/정의만 보존. |
| OBJ.SAVE_NEW_REQUEST | VAL.COMMAND_REQUEST_DATA/SAVE_NEW | VALUE | exact command correlation + legacy request id + owner/kind/key/target + digest; receipt correlation HOLD | NO_INDEPENDENT_STATE | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음. |
| OBJ.SAVE_EXISTING_REQUEST | VAL.COMMAND_REQUEST_DATA/SAVE_EXISTING | VALUE | exact command correlation + legacy request id + owner/kind/key/target + digest; receipt correlation HOLD | NO_INDEPENDENT_STATE | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음. |
| OBJ.LINK_REQUEST | VAL.COMMAND_REQUEST_DATA/CREATE_LINK | VALUE | exact command correlation + legacy request id + owner/kind/key/target + digest; receipt correlation HOLD | NO_INDEPENDENT_STATE | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음. |
| OBJ.EXEC_REQUEST | VAL.COMMAND_REQUEST_DATA/EXECUTE | VALUE | exact command correlation + legacy request id + owner/kind/key/target + digest; receipt correlation HOLD | NO_INDEPENDENT_STATE | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음. |
| OBJ.OPS_INQUIRY | VAL.OPS_INQUIRY_DATA/OPS_INQUIRY | VALUE | requester/affected incident + legacy request key | NO_INDEPENDENT_STATE | 운영 문의 기능 미채택; 요청 내용 후보만. |
| OBJ.DIRECT_DRAFT | OBJ.DIRECT_DRAFT | COMPONENT | job + exact input/version + support rule | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 내부 작성안 값/버전, 사용자 직접 외부 수행이나 성공 근거 아님. 지원 규칙 확인 전 효과 금지. |
| OBJ.MONITOR_CLEANUP | VAL.MONITOR_CLEANUP_DATA | VALUE | monitor/version + cleanup key | NO_INDEPENDENT_STATE | 자동 조회 정리 후보 미채택. |
| OBJ.INPUT | OBJ.INPUT | COMPONENT | input_plan/version + exact LF/parent + candidate_id | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 입력안 슬롯의 후보값으로 식별. 후보 자체와 검사 결과, 후보 부재를 구별. 목록 전체 후보 제안은 아래 PV02 참고. |
| OBJ.EXTRACT | OBJ.EXTRACT | COMPONENT | extraction_run + source/revision + edit_revision + LF + candidate_id | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 추출 발생의 후보값; 확정 레슨·사용자 선택 결과 아님. |
| OBJ.CONFLICT | OBJ.CONFLICT | COMPONENT | edit/revision + base/current revision + exact LF/parent + conflict_id | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 기준/현재/편집값 차이 기록. 선택은 별도 결정값; 동시 저장 충돌 방지. |
| OBJ.ALTERNATIVE | OBJ.ALTERNATIVE | COMPONENT | question + rule revision + exact field/parent + candidate_id | PARENT_VERSION_LOCAL_SELECTOR_NO_INDEPENDENT_AXIS | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 질문과 규칙 버전이 정하는 대체 후보값; 후보와 선택/실제 반영 분리. |
| OBJ.OPS_NOTICE_DELIVERY | VAL.OPS_NOTICE_DELIVERY_DATA | VALUE | incident_id + delivery attempt/recipient/result key | NO_INDEPENDENT_STATE | 운영 전달 결과값, 실패/불명 보존. |
| OBJ.LESSON_REVISION | OBJ.LESSON_REVISION | RECORD | owner + lesson_id + revision | IMMUTABLE_CONTENT_CURRENT_APPLICABILITY_RETENTION_SEPARATE | 기준 확정 버전과 스냅샷이 정확 과거 내용을 독립 참조. D02 보존. |
| OBJ.EXTERNAL_APPLICATION_REF | VAL.EXTERNAL_TARGET_REF/VARIABLE/APPLICATION/MANAGED_LISTING | VALUE | platform + native_type + verified official key + account/parent when applicable | NO_INDEPENDENT_STATE | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정. |
| CTX.VISIT | CTX.VISIT | OCCURRENCE | visit_id | ST.VISIT_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 접속 발생 ID; 접속 행위·브라우저 상태·인증은 별개. |
| CTX.AUTH_ATTEMPT | CTX.AUTH_ATTEMPT | OCCURRENCE | realm + attempt_id; 외부는 owner/job/platform/generation | ST.AUTH_ATTEMPT_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 서비스 인증 시도. 정확 realm/attempt; 로그인 입력과 결과 분리. |
| CTX.SESSION | CTX.SESSION | RESOURCE | realm + session_id; 외부 owner/job/account/generation | ST.SESSION_GRANT | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 서비스 접근 부여 세대. 인증 결과·토큰 원문·실제 권한 별도. |
| CTX.EXTERNAL_AUTH | CTX.EXTERNAL_AUTH | OCCURRENCE | realm + attempt_id; 외부는 owner/job/platform/generation | ST.AUTH_ATTEMPT_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 외부 인증 시도. owner/job/platform/generation의 엄격한 격리; 자체 인증과 통합하지 않음. |
| CTX.EXTERNAL_SESSION | CTX.EXTERNAL_SESSION | RESOURCE | realm + session_id; 외부 owner/job/account/generation | ST.SESSION_GRANT | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 외부 접근 세션 자원. owner/job/account/generation 및 정리 의무; 비밀 보존 금지. |
| CTX.WRITE_ATTEMPT | CTX.WRITE_ATTEMPT | OCCURRENCE | attempt_id + accepted + goal + session/generation + effect scope | ST.WRITE_ATTEMPT_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 예약된 외부 쓰기 한 시도. 종료와 외부 효과 발생 여부 독립. |
| CTX.INTERNAL_COMMAND | CTX.INTERNAL_COMMAND | OCCURRENCE | owner+kind+request key+exact target/new slot; 요청 digest 별도 | ST.COMMAND_COMMIT | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 키/대상/내용에 대한 내부 커밋 처리. 요청 payload·응답 인지 독립. |
| CTX.RESULT_CHECK | CTX.RESULT_CHECK | OCCURRENCE | owner+check_id+exact command/attempt/resource ref | HOLD_INDEPENDENT_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 확인 시도는 독립 check ID가 필요한 경우만 식별; 현재 결과 인지 판정과 구별. 별도 가변 수명 필요성 미확인. |
| CTX.SELECTION | CTX.SELECTION | OCCURRENCE | owner+selection_id+generation | ST.SELECTION_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 변경 가능한 선택 발생; 수락된 범위는 불변 별도. |
| CTX.WORK_EXECUTION | CTX.WORK_EXECUTION | OCCURRENCE | owner+accepted_target_work_id+execution_generation | ST.WORK_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 수락된 목표/업무의 실행 세대; 종료와 목표 성공 구별. |
| CTX.READ_REQUEST | CTX.READ_REQUEST | OCCURRENCE | owner+read_request_id+generation | ST.READ_REQUEST_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 조회 요청 세대. 관측 기록 및 실제 외부 상태와 독립. |
| CTX.EFFECT_SCOPE | VAL.EFFECT_SCOPE/EFFECT_SCOPE | VALUE | platform+external_account+exact target/new slot+effect_scope; attempt ref 별도 | NO_INDEPENDENT_STATE | 효과 범위는 정확 복합 참조/충돌 조건; 예약 및 분쟁 발생은 별도. 범위 자체의 상태 없음. |
| CTX.RIGHT_PROCESS | CTX.RIGHT_PROCESS | OCCURRENCE | owner+right_request_id+process_generation | ST.RIGHT_REQUEST_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 권리 요청 한 처리 발생. 원 요청과 범위별 처리 결과 별개. |
| CTX.OPS_INCIDENT_RESPONSE | CTX.OPS_INCIDENT_RESPONSE | OCCURRENCE | incident_id+response_generation | HOLD_INDEPENDENT_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 사건 조치 발생 세대; 사건 개폐를 이 발생마다 복제하지 않음. 조치 처리 수명 필요성 미확인. |
| CTX.JOB_PREPARATION | CTX.JOB_PREPARATION | OCCURRENCE | owner+preparation_id+generation+goal_ref | ST.PREP_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 준비 세대/목표에 대한 검사 실행. 준비 완료와 준비 가능 판정 구별. |
| CTX.EXTERNAL_ACCESS | CTX.EXTERNAL_ACCESS | OCCURRENCE | owner+platform+account_ref or expected_account_slot+work_ref+generation | ST.EXTERNAL_ACCESS_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 직접 인증→검증→차단의 외부 접근 발생/세대. 권한 판정 별도. |
| CTX.APPROVAL_REVOCATION | CTX.APPROVAL_REVOCATION | OCCURRENCE | owner+revocation_request_id+approval_ref | HOLD_INDEPENDENT_LIFECYCLE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 철회 요청 발생 및 적용 근거. 승인 자체 상태나 기존 효과 원복 아님; 처리 수명 필요성 미확인. |
| CTX.EXTRACTION_RUN | CTX.EXTRACTION_RUN | OCCURRENCE | owner+edit_id+extraction_request_id+generation | ST.EXTRACTION_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 추출 실행; 후보와 적용 결과 구별, 늦은 세대 반영 금지. |
| CTX.MATERIAL_RECEIVE | CTX.MATERIAL_RECEIVE | OCCURRENCE | owner+receive_request_id+item_slot+generation | ST.MATERIAL_RECEIVE_PHASE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 수신 항목별 시도; 자료 객체 존재와 결과 인지 구별. |
| CTX.VIEWER_GRANT | CTX.VIEWER_GRANT | RESOURCE | owner+grant_id+access_generation+purpose | ST.VIEWER_GRANT_LIFECYCLE | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 원격 viewer 1회 부여 자원. 토큰 원문·소비 이후 접근 권한 별도. |
| CTX.MONITOR_RUN | CTX.MONITOR_RUN | OCCURRENCE | monitor_id+config_version+run_id | ST.MONITOR_RUN_LIFECYCLE_CANDIDATE | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. P2 설정 버전에 귀속한 개별 조회 실행. 설정 수명과 실행 수명 분리, 미활성. |
| REL.OWNER | REL.OWNER | RELATION | account_id + exact target_type + target_id; target owner 1 | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.CONTAINS | REL.CONTAINS | RELATION | exact parent_type/id/revision + child_type/id or exact repeat slot | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.ROLE_ASSIGNMENT | REL.ROLE_ASSIGNMENT | RELATION | actor identity + target_type/id + role + scope + assignment reference (when independently identified) | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.AUTH_SCOPE | REL.AUTH_SCOPE | RELATION | realm + session_id/generation + exact account/job/scope | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.APPROVAL_BINDING | REL.APPROVAL_BINDING | RELATION | approval_id + exact subtype + target_type/id/version + scope | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.ACCEPTANCE_FREEZE | REL.ACCEPTANCE_FREEZE | RELATION | accepted_id + reference_role + exact request/approval/goal/input_plan version | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.EVIDENCE_REFERENCE | REL.EVIDENCE_REFERENCE | RELATION | record_type/id/version + evidence_id + reference_role | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.ATTEMPT_CORRELATION | REL.ATTEMPT_CORRELATION | RELATION | exact request_type/id or accepted_id + occurrence_type/id/generation + role | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.OBSERVATION_TARGET | REL.OBSERVATION_TARGET | RELATION | observation_id + stable exact platform/account/native target key (0 when unresolved) | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.PASSWORD_BINDING | REL.PASSWORD_BINDING | RELATION | binding_id + account_id + PASSWORD + exact verifier reference | ST.CREDENTIAL_BINDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.PROVIDER_BINDING | REL.PROVIDER_BINDING | RELATION | binding_id + account_id + provider + provider subject key | ST.CREDENTIAL_BINDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |
| REL.USE_TEXT | REL.MATERIAL_USE/TEXT | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.USE_IMAGE | REL.MATERIAL_USE/IMAGE | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.USE_VIDEO | REL.MATERIAL_USE/VIDEO | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.USE_AUDIO | REL.MATERIAL_USE/AUDIO | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.USE_DOCUMENT | REL.MATERIAL_USE/DOCUMENT | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.USE_URL | REL.MATERIAL_USE/URL | RELATION | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | RELATION_EXISTENCE_DERIVED | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개. |
| REL.ACCOUNT_LINK | REL.ACCOUNT_LINK | RELATION | link_id + service account_id + platform + verified official external account key | RELATION_EXISTENCE_DERIVED | 양 끝점 정확 식별. 외부 계정 활성 owner 최대 1은 미확정 정책(D10). |
| REL.LESSON_LINK | REL.LESSON_LINK | RELATION | link_id + exact lesson owner/id + platform/account/native type/native key/parent | RELATION_EXISTENCE_DERIVED | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별. |

## 원본 레슨 정보 구성 필드

### VAL.LESSON_CONTENT (43개)

| 필드 | 기존 타입 | 수량 | 후보 |
|---|---|---|---|
| title | V.L_TITLE | 0..1 | V.L_TITLE |
| instructor_display_name | V.L_INSTRUCTOR_DISPLAY_NAME | 0..1 | V.L_INSTRUCTOR_DISPLAY_NAME |
| subject | VAL.SUBJECT | 0..1 | VAL.SUBJECT |
| description | V.L_DESCRIPTION | 0..1 | V.L_DESCRIPTION |
| summary | V.L_SUMMARY | 0..1 | V.L_SUMMARY |
| instructor_bio | V.L_INSTRUCTOR_BIO | 0..1 | V.L_INSTRUCTOR_BIO |
| delivery_mode | E.DELIVERY_MODE | 0..1 | E.DELIVERY_MODE |
| group_mode | E.GROUP_MODE | 0..1 | E.GROUP_MODE |
| participant_count | VAL.CAPACITY | 0..1 | VAL.CAPACITY |
| audience_description | V.L_AUDIENCE_DESCRIPTION | 0..1 | V.L_AUDIENCE_DESCRIPTION |
| region | VAL.REGION | 0..1 | VAL.REGION |
| venue_name | V.L_VENUE_NAME | 0..1 | V.L_VENUE_NAME |
| venue_address | V.L_VENUE_ADDRESS | 0..1 | V.L_VENUE_ADDRESS |
| venue_negotiable | V.BOOL | 0..1 | V.BOOL |
| session_duration | V.MINUTES | 0..1 | V.MINUTES |
| session_count | V.POS_COUNT | 0..1 | V.POS_COUNT |
| delivery_procedure | V.L_DELIVERY_PROCEDURE | 0..1 | V.L_DELIVERY_PROCEDURE |
| student_preparation | V.L_STUDENT_PREPARATION | 0..1 | V.L_STUDENT_PREPARATION |
| availability | VAL.WEEKLY_SLOT | 0..n | VAL.WEEKLY_SLOT |
| contact_availability | VAL.WEEKLY_SLOT | 0..n | VAL.WEEKLY_SLOT |
| contact_phone | V.CONTACT_PHONE | 0..1 | V.CONTACT_PHONE |
| contact_public | V.BOOL | 0..1 | V.BOOL |
| website_url | V.URL | 0..1 | V.URL |
| search_keyword | V.L_SEARCH_KEYWORD | 0..n | V.L_SEARCH_KEYWORD |
| tag | V.L_TAG | 0..n | V.L_TAG |
| before_lesson_request | V.L_BEFORE_LESSON_REQUEST | 0..1 | V.L_BEFORE_LESSON_REQUEST |
| education_text | V.L_EDUCATION_TEXT | 0..1 | V.L_EDUCATION_TEXT |
| career_text | V.L_CAREER_TEXT | 0..1 | V.L_CAREER_TEXT |
| included_items | V.L_INCLUDED_ITEMS | 0..n | V.L_INCLUDED_ITEMS |
| price_note | V.L_PRICE_NOTE | 0..1 | V.L_PRICE_NOTE |
| skill_text | V.L_SKILL_TEXT | 0..1 | V.L_SKILL_TEXT |
| qualification_text | V.L_QUALIFICATION_TEXT | 0..1 | V.L_QUALIFICATION_TEXT |
| training_text | V.L_TRAINING_TEXT | 0..1 | V.L_TRAINING_TEXT |
| price | VAL.PRICE | 0..1 | VAL.PRICE |
| curricula | OBJ.CURRICULUM | 0..n | OBJ.CURRICULUM |
| faq | OBJ.FAQ | 0..n | OBJ.FAQ |
| portfolios | OBJ.PORTFOLIO | 0..n | OBJ.PORTFOLIO |
| text_uses | REL.USE_TEXT | 0..n | REL.MATERIAL_USE/TEXT |
| image_uses | REL.USE_IMAGE | 0..n | REL.MATERIAL_USE/IMAGE |
| video_uses | REL.USE_VIDEO | 0..n | REL.MATERIAL_USE/VIDEO |
| audio_uses | REL.USE_AUDIO | 0..n | REL.MATERIAL_USE/AUDIO |
| document_uses | REL.USE_DOCUMENT | 0..n | REL.MATERIAL_USE/DOCUMENT |
| url_uses | REL.USE_URL | 0..n | REL.MATERIAL_USE/URL |

### VAL.LESSON_EDIT_CONTENT (43개)

| 필드 | 기존 타입 | 수량 | 후보 |
|---|---|---|---|
| title | V.L_TITLE | 0..1 | V.L_TITLE |
| instructor_display_name | V.L_INSTRUCTOR_DISPLAY_NAME | 0..1 | V.L_INSTRUCTOR_DISPLAY_NAME |
| subject | VAL.SUBJECT | 0..1 | VAL.SUBJECT |
| description | V.L_DESCRIPTION | 0..1 | V.L_DESCRIPTION |
| summary | V.L_SUMMARY | 0..1 | V.L_SUMMARY |
| instructor_bio | V.L_INSTRUCTOR_BIO | 0..1 | V.L_INSTRUCTOR_BIO |
| delivery_mode | E.DELIVERY_MODE | 0..1 | E.DELIVERY_MODE |
| group_mode | E.GROUP_MODE | 0..1 | E.GROUP_MODE |
| participant_count | VAL.CAPACITY | 0..1 | VAL.CAPACITY |
| audience_description | V.L_AUDIENCE_DESCRIPTION | 0..1 | V.L_AUDIENCE_DESCRIPTION |
| region | VAL.REGION | 0..1 | VAL.REGION |
| venue_name | V.L_VENUE_NAME | 0..1 | V.L_VENUE_NAME |
| venue_address | V.L_VENUE_ADDRESS | 0..1 | V.L_VENUE_ADDRESS |
| venue_negotiable | V.BOOL | 0..1 | V.BOOL |
| session_duration | V.MINUTES | 0..1 | V.MINUTES |
| session_count | V.POS_COUNT | 0..1 | V.POS_COUNT |
| delivery_procedure | V.L_DELIVERY_PROCEDURE | 0..1 | V.L_DELIVERY_PROCEDURE |
| student_preparation | V.L_STUDENT_PREPARATION | 0..1 | V.L_STUDENT_PREPARATION |
| availability | VAL.WEEKLY_SLOT | 0..n | VAL.WEEKLY_SLOT |
| contact_availability | VAL.WEEKLY_SLOT | 0..n | VAL.WEEKLY_SLOT |
| contact_phone | V.CONTACT_PHONE | 0..1 | V.CONTACT_PHONE |
| contact_public | V.BOOL | 0..1 | V.BOOL |
| website_url | V.URL | 0..1 | V.URL |
| search_keyword | V.L_SEARCH_KEYWORD | 0..n | V.L_SEARCH_KEYWORD |
| tag | V.L_TAG | 0..n | V.L_TAG |
| before_lesson_request | V.L_BEFORE_LESSON_REQUEST | 0..1 | V.L_BEFORE_LESSON_REQUEST |
| education_text | V.L_EDUCATION_TEXT | 0..1 | V.L_EDUCATION_TEXT |
| career_text | V.L_CAREER_TEXT | 0..1 | V.L_CAREER_TEXT |
| included_items | V.L_INCLUDED_ITEMS | 0..n | V.L_INCLUDED_ITEMS |
| price_note | V.L_PRICE_NOTE | 0..1 | V.L_PRICE_NOTE |
| skill_text | V.L_SKILL_TEXT | 0..1 | V.L_SKILL_TEXT |
| qualification_text | V.L_QUALIFICATION_TEXT | 0..1 | V.L_QUALIFICATION_TEXT |
| training_text | V.L_TRAINING_TEXT | 0..1 | V.L_TRAINING_TEXT |
| price | VAL.PRICE_EDIT | 0..1 | VAL.PRICE_EDIT |
| curricula | OBJ.CURRICULUM | 0..n | OBJ.CURRICULUM |
| faq | OBJ.FAQ | 0..n | OBJ.FAQ |
| portfolios | OBJ.PORTFOLIO | 0..n | OBJ.PORTFOLIO |
| text_uses | REL.USE_TEXT | 0..n | REL.MATERIAL_USE/TEXT |
| image_uses | REL.USE_IMAGE | 0..n | REL.MATERIAL_USE/IMAGE |
| video_uses | REL.USE_VIDEO | 0..n | REL.MATERIAL_USE/VIDEO |
| audio_uses | REL.USE_AUDIO | 0..n | REL.MATERIAL_USE/AUDIO |
| document_uses | REL.USE_DOCUMENT | 0..n | REL.MATERIAL_USE/DOCUMENT |
| url_uses | REL.USE_URL | 0..n | REL.MATERIAL_USE/URL |

## 상태 귀속

| 상태 축 | 귀속 유형/대상 | 값 | 상태 |
|---|---|---|---|
| ST.VISIT_LIFECYCLE | OCCURRENCE:CTX.VISIT | OPEN, CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.ACCOUNT_LIFECYCLE | ENTITY:OBJ.ACCOUNT | OPEN, DELETION_PENDING, CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.ACCOUNT_ACCESS_POLICY | ENTITY:OBJ.ACCOUNT | ENABLED, LOCKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.CREDENTIAL_BINDING | RELATION:REL.PASSWORD_BINDING, RELATION:REL.PROVIDER_BINDING | BOUND, REVOKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.AUTH_ATTEMPT_PHASE | OCCURRENCE:CTX.AUTH_ATTEMPT, OCCURRENCE:CTX.EXTERNAL_AUTH | STARTED, CHALLENGE_REQUIRED, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.SESSION_GRANT | RESOURCE:CTX.SESSION, RESOURCE:CTX.EXTERNAL_SESSION | ISSUED, BLOCKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.LESSON_MANAGEMENT | ENTITY:OBJ.LESSON | MANAGED, RETIRED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EDIT_LIFECYCLE | OCCURRENCE:OBJ.LESSON_EDIT | OPEN, SAVED, DISCARDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.MATERIAL_RETENTION | ENTITY:OBJ.MATERIAL | RETAINED, REMOVED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.SELECTION_LIFECYCLE | OCCURRENCE:CTX.SELECTION | OPEN, REMOVED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.COMMAND_COMMIT | OCCURRENCE:CTX.INTERNAL_COMMAND | RECEIVED, PROCESSING, COMMITTED, REJECTED, NO_COMMIT_PROVEN | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.WORK_LIFECYCLE | OCCURRENCE:CTX.WORK_EXECUTION | ACCEPTED, RUNNING, FENCING, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.WRITE_ATTEMPT_PHASE | OCCURRENCE:CTX.WRITE_ATTEMPT | RESERVED, IN_FLIGHT, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.READ_REQUEST_PHASE | OCCURRENCE:CTX.READ_REQUEST | PENDING, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.RIGHT_REQUEST_PHASE | OCCURRENCE:CTX.RIGHT_PROCESS | RECEIVED, VERIFYING, PROCESSING, CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.INCIDENT_LIFECYCLE | ENTITY:OBJ.OPS_INCIDENT | OPEN, CLOSED | CANDIDATE_OWNER_CHANGE_IF_PENDING |
| ST.MONITOR_LIFECYCLE | HOLD | DRAFT, RUNNING, BLOCKED, STOPPED | HOLD_LEGACY_SPLIT_NO_ACTIVE_OWNER |
| ST.WORKSPACE_LIFECYCLE | ENTITY:OBJ.WORKSPACE | MANAGED, RETIRED | HOLD_NOT_ADOPTED |
| ST.PREP_PHASE | OCCURRENCE:CTX.JOB_PREPARATION | UNPREPARED, PREPARING, ASSESSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EXTRACTION_PHASE | OCCURRENCE:CTX.EXTRACTION_RUN | RECEIVED, RUNNING, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.MATERIAL_RECEIVE_PHASE | OCCURRENCE:CTX.MATERIAL_RECEIVE | RECEIVING, ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EXTERNAL_ACCESS_PHASE | OCCURRENCE:CTX.EXTERNAL_ACCESS | HUMAN, VERIFYING, VERIFIED, BLOCKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.VIEWER_GRANT_LIFECYCLE | RESOURCE:CTX.VIEWER_GRANT | ISSUED, CONSUMED, REVOKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.INPUT_EDIT_LIFECYCLE | OCCURRENCE:OBJ.INPUT_EDIT | OPEN, SAVED, DISCARDED | HOLD_SAVED_TRANSITION_UNBOUND |
| ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE | ENTITY:OBJ.MONITOR | 미정 | HOLD_P2_UNDEFINED |
| ST.MONITOR_RUN_LIFECYCLE_CANDIDATE | OCCURRENCE:CTX.MONITOR_RUN | 미정 | HOLD_P2_UNDEFINED |

기존 67 코드 의미·전이·생성 조건 보존. 값에 독립 상태 없음. 외부 실제 상태 및 P2 미정, 입력안 SAVED 연결 HOLD. 모든 guard 의미·실제 도달성은 G3~G5에서 검증.

## 검증 결과

R2 27/27 (구조 19, 결함 주입 8). 기존 35개 결과는 참조. 1123개 원본 동작의 대상·입력·결과 3109개 슬롯 참조 인덱싱, 변경 타입에 연결된 336개 동작은 G4 재결합 후보.
첫 검사에서 42개라는 수동 가정 오류로 저장 중단. 원본 각각 43개이며 필드명/타입/수량 직접 대조로 수정해 통과.

| ID | 검사 | 결과 |
|---|---|---|
| R2-S01 | 101 객체+21 문맥+19 관계 원본 ID 전수 | PASS |
| R2-S02 | 동일성 분류 및 독립 내용 anchor 각각 하나 | PASS |
| R2-S03 | 정규 타입+variant 역매핑 충돌 없음 | PASS |
| R2-S04 | 값 독립 상태/ID 강제 없음, exact address 유지 | PASS |
| R2-S05 | 고정 기록의 독립 참조 이유와 상태 없음 명시 | PASS |
| R2-S06 | 상태 축 owner 양방향 연결 유지 | PASS |
| R2-S07 | 5 검사 결과값 원본 필드/종류 및 근거 보존 | PASS |
| R2-S08 | 4 요청 원본 필드의 요청/상관/결과 역할 분리 및 보존 | PASS |
| R2-S09 | 외부 실제 referent와 내부 ref 분리, 상태 미확정 | PASS |
| R2-S10 | 155 프로필, 404 원자값, 70 LF, 17 추가값, 10 enum, 15 delta 보존 | PASS |
| R2-S11 | 원본 객체 필드명/타입/수량 전수 보존 | PASS |
| R2-S12 | 1123 동작 ID와 대상/입력/결과 슬롯 source type 참조 보존 | PASS |
| R2-S13 | 19 관계 양 끝점 source 및 후보 mapping 보존 | PASS |
| R2-S14 | 기존 P2/외부/미채택 보류 유지 | PASS |
| R2-S15 | 67 코드 의미 및 owner type 유지 | PASS |
| R2-S16 | 레슨 내용/편집 내용 원본의 모든 필드명·타입·수량 직접 대조 | PASS |
| R2-S17 | 5 목록형 필드 카디널리티 및 부재/빈 목록 구별 | PASS |
| R2-S18 | 레슨 정보 투영에 원본·자료·파생·구성 요소 모두 포함 | PASS |
| R2-S19 | 결함 주입 검증기의 정상 원장 검사 | PASS |
| R2-N01 | 값에 독립 상태 축 추가 검출 | PASS |
| R2-N02 | 업무 단계 그룹 혼입 검출 | PASS |
| R2-N03 | NEW/EXISTING 역매핑 충돌 검출 | PASS |
| R2-N04 | 요청 결과 필드 소실 검출 | PASS |
| R2-N05 | 검사 결과값을 독립 기록으로 강제 승격 검출 | PASS |
| R2-N06 | 외부 실제 대상과 참조값 동일시 검출 | PASS |
| R2-N07 | 입력안 편집 상태 축 오귀속 검출 | PASS |
| R2-N08 | 레슨 파생 입력안의 내용 anchor 분리 오류 검출 | PASS |

## 보류 및 미완료

- PV01 (PARTIAL): 레슨 편집/입력안 편집 분리 완료 후보. 입력안 SAVED 실제 동작과 원자 효과 미연결; R02/R03/IF-03/07 HOLD.
- PV02 (CANDIDATE): 5개 목록 전체 후보 0..1 제안. 원본 cardinality와 정확 item selector 보존; 실제 입력안/외부 item mapping과 반영 계약 G4/R02 확인 필요.
- PV03 (HOLD): P2 자동조회 3개·미채택 작업공간 1개 미연결 유지. 입력안 편집 SAVED 전이 추가 1개 미연결 발견.
- PV04 (DEFERRED_G4): 대상 부재 5개/legacy state write 12개 원자 동작 단계 재결합. G1/G2 완료로 간주 금지.
- PV05 (PARTIAL): 101 객체/21 문맥/19 관계 모든 행에 축 또는 불적용/보류 명시. 의미 전수 증명은 G3~G5/팀 IF 검증 필요.
- G2-H06 (HOLD): 사건 상태의 귀속 변경 후보. 개별 조치 실행 수명, CTX.RESULT_CHECK/APPROVAL_REVOCATION 독립 생명주기 필요성 검증.
- G2-H07 (HOLD): 실제 native ID/부모/계정/권한/상태 공식 근거 미확정. 외부 실행 및 P2 활성 금지.
- G2-H08 (HOLD): 원자 동작, 적용 guard, 생성/삭제/복구/물리 보존 정책 및 모든 상태 조합의 실제 도달성 의미 검증 미완료.
- R2-H01 (HOLD): 검사 결과값 exact host/check_key/ref와 기존 읽기/질문/실행 소비자 G4 재결합. 독립 기록 필요성 반례 검토.
- R2-H02 (HOLD): 4 요청 ID→명령/영수증/결과 정확 상관관계, 키 범위 및 보존 R02/R03 IF 확인.
- R2-H03 (HOLD): 외부 참조값과 실제 native target adapter, 공식 ID/부모/계정/상태·허용 근거 R05 미확인.
- R2-H04 (HOLD): 부모 귀속 구성 요소 및 결과값 exact version/item/selector, 독립 과거 참조 필요성 반례. 기존 ID 폐기·가변 참조 공유 금지.
- R2-H05 (HOLD): G3/G4/G5에서 원자 동작 target/guard/write/result/error, 실제 상태 전이 의미·도달성 및 팀 IF 검증. 정본/DB 변경 금지.

전체 의미 PASS 0, 팀 ACK 0, 제품/DB 시험·외부 실행 0. 정책/기존 canonical ID/팀 IF/제품 코드 변경 없음.

[기계 원장](./term-state-normalization-g1-g2-r2.json) · [동작 타입 연결 원장](./term-state-normalization-g1-g2-r2-action-bindings.json) · [이전 검토](./TERM-STATE-NORMALIZATION-G1-G2.md)
