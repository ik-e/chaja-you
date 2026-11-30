# G1·G2 공통 용어 및 객체 상태 검토안

2026-11-30 · R01 · TASK-058 · 기존 PR #69에서 검토. **후보 원장 — 최종 정본 채택/정책 변경/팀 합의/구현 재개 아님.**

## 요약

객체 101개 → 정규 유형 후보 85개, 문맥 21개, 관계 19개 → 관계 유형 후보 14개. 주체 3종. 기존 프로필 155개·원자값 404개·필드 70개·추가값 17개·enum 10개·기존 슬롯 2185개 연결.
기존 23 상태 축 보존; 별도 입력안 편집 축 1개와 P2 분리 보류 placeholder 2개. 구조/대표 모델 및 결함 주입 35/35 통과. 전체 의미 PASS 0, 팀 ACK 0, 제품 시험/실제 외부 실행 0.

### 검토 시 우선 판단할 항목

1. 신규/기존 레슨 편집을 공통 타입 + NEW/EXISTING으로 구성하되 과거 ID namespace, 최초 생성/추가 확정 효과, 기준 버전 및 소유권 보존.
2. 6종 자료·권리 기록·공개 기록·사용 관계를 각각 공통 타입 family로 표현. 권리와 공개를 합치지 않음. 외부 native 대상, 승인 종류, 요청 종류는 구조만 재사용.
3. 입력안 편집 상태를 분리. SAVED에 필요한 정확 시스템 반영 동작은 미연결이므로 HOLD.
4. 업무 ID와 실행 발생, 문제/질문과 해결 판정, 자료·버전·스냅샷을 구별. 사건 개폐는 사건 소유로 변경 후보(개별 응답 수명 별도).
5. 목록 필드 5개는 전체 목록을 한 후보값으로 제안: 부재, 빈 목록, 목록 교체, 개별 추가/삭제 구별. IF 검토 필요.
6. 외부 계정/대상 참조의 실제 상태는 관측 근거와 구분. P2 설정/실행 상태 및 미채택 항목은 HOLD.

## 주체 (3)

| ID | 식별·상태 처리 |
|---|---|
| S.HUMAN | actual human actor + verified account/visit binding when required; 사람의 역할·인증·권한은 REL.ROLE_ASSIGNMENT, CTX.AUTH_ATTEMPT, CTX.SESSION 및 판정에서 표현; 익명 접속과 계정 객체 구별 |
| SYS.CHAJAYOU | system actor + component/operation instance when needed; 구성요소와 에이전트는 수행 내부 경계; 시스템 종류의 상태가 아님. 실행 발생에 상태 귀속 |
| SYS.EXTERNAL_PLATFORM | platform + exact external service actor; 서비스 동작 여부와 외부 대상 상태는 관측으로만 확인. 주체 종류에 로그인 상태 부여 금지 |

## 객체 전수 검토 (원본 101개)

MERGE는 식별 discriminator를 포함한 공통 유형 후보, KEEP은 독립 의미 보존, HOLD는 미채택/미확정. 가변 상태 없음은 해당 내용의 상태가 없다는 뜻이며 보존/권리 정책과 별개.

| 원본 객체 | 정규 타입 / 유형 | 판정 | 식별 | 상태 귀속·처리 |
|---|---|---|---|---|
| OBJ.ACCOUNT (서비스 계정) | OBJ.ACCOUNT · IDENTIFIED_RESOURCE | KEEP | account_id | ST.ACCOUNT_LIFECYCLE, ST.ACCOUNT_ACCESS_POLICY |
| OBJ.EVIDENCE (판정 근거 정보) | OBJ.EVIDENCE · IMMUTABLE_RECORD | KEEP | evidence_id + 출처/위치/시점; digest는 보조 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.TERMS_DECISION (자체 약관 결정 근거 기록) | OBJ.TERMS_DECISION · IMMUTABLE_RECORD | KEEP | 각 기록 ID + 적용 약관 버전 + 결정 주체/접속 또는 외부 계정 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.MATERIAL_TEXT (텍스트 제공 자료) | OBJ.MATERIAL / TEXT · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_TEXT (텍스트 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / TEXT · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_TEXT (텍스트 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / TEXT · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.MATERIAL_IMAGE (이미지 제공 자료) | OBJ.MATERIAL / IMAGE · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_IMAGE (이미지 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / IMAGE · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_IMAGE (이미지 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / IMAGE · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.MATERIAL_VIDEO (영상 제공 자료) | OBJ.MATERIAL / VIDEO · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_VIDEO (영상 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / VIDEO · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_VIDEO (영상 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / VIDEO · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.MATERIAL_AUDIO (음원 제공 자료) | OBJ.MATERIAL / AUDIO · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_AUDIO (음원 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / AUDIO · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_AUDIO (음원 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / AUDIO · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.MATERIAL_DOCUMENT (문서 제공 자료) | OBJ.MATERIAL / DOCUMENT · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_DOCUMENT (문서 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / DOCUMENT · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_DOCUMENT (문서 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / DOCUMENT · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.MATERIAL_URL (링크 제공 자료) | OBJ.MATERIAL / URL · IDENTIFIED_RESOURCE | MERGE | owner + material_kind + material_id | ST.MATERIAL_RETENTION |
| OBJ.RIGHT_URL (링크 이용 권리 진술 기록) | OBJ.MATERIAL_RIGHT_DECLARATION / URL · IMMUTABLE_RECORD | MERGE | material_kind + statement_id + exact material/declarant/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.DISCLOSURE_URL (링크 공개 범위 결정 기록) | OBJ.MATERIAL_DISCLOSURE_DECISION / URL · IMMUTABLE_RECORD | MERGE | material_kind + decision_id + exact material/decider/purpose/scope | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.MATERIAL_USE_PERMISSION |
| OBJ.CURRICULUM (커리큘럼 회차 정보) | OBJ.CURRICULUM · OWNED_COMPONENT | KEEP | exact parent content revision + curriculum_id; sequence is position | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.FAQ (FAQ 항목 정보) | OBJ.FAQ · OWNED_COMPONENT | KEEP | parent content scope + faq_id + revision | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.PORTFOLIO (포트폴리오 항목 정보) | OBJ.PORTFOLIO · OWNED_COMPONENT | KEEP | parent content scope + portfolio_id + revision | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.PACKAGE (가격 패키지 정보 후보) | OBJ.PACKAGE · OWNED_COMPONENT | KEEP | 정확 플랫폼 입력안/목표 + package_id 또는 검증된 native 구분값 | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.EXTRA_OPTION (추가 옵션 정보 후보) | OBJ.EXTRA_OPTION · OWNED_COMPONENT | KEEP | 정확 부모 패키지 또는 상품/입력안 + option_id | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.LESSON (저장 레슨) | OBJ.LESSON · IDENTIFIED_RESOURCE | KEEP | owner + lesson_id | ST.LESSON_MANAGEMENT |
| OBJ.NEW_EDIT (신규 레슨 편집본) | OBJ.LESSON_EDIT / NEW · IDENTIFIED_EDIT | MERGE | owner + legacy namespace(kind) + edit_id; EXISTING requires lesson and base revision | ST.EDIT_LIFECYCLE |
| OBJ.EXISTING_EDIT (기존 레슨 편집본) | OBJ.LESSON_EDIT / EXISTING · IDENTIFIED_EDIT | MERGE | owner + legacy namespace(kind) + edit_id; EXISTING requires lesson and base revision | ST.EDIT_LIFECYCLE |
| OBJ.SNAPSHOT (승인·실행 고정 입력) | OBJ.SNAPSHOT · IMMUTABLE_RECORD | KEEP | snapshot_id + exact source revision + scope + digest | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.APPROVAL_APPLICABILITY |
| OBJ.EXTERNAL_ACCOUNT (외부 계정 식별 정보) | OBJ.EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + verified official account key | EXTERNAL_OBSERVATION_ONLY; JDG.ACCOUNT_MATCH |
| OBJ.EXT_KMONG_PRODUCT (크몽 서비스 상품 식별 정보 후보) | OBJ.EXT_KMONG_PRODUCT / KMONG/PRODUCT/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_KMONG_PACKAGE (크몽 가격 패키지 식별 정보 후보) | OBJ.EXT_KMONG_PACKAGE / KMONG/PACKAGE/EXT_KMONG_PRODUCT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_KMONG_OPTION (크몽 가격 옵션 식별 정보 후보) | OBJ.EXT_KMONG_OPTION / KMONG/OPTION/EXT_KMONG_PRODUCT_OR_PACKAGE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_KMONG_EXPERT_PROFILE (크몽 전문가 소개 프로필 식별 정보 후보) | OBJ.EXT_KMONG_EXPERT_PROFILE / KMONG/EXPERT_PROFILE/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_TALING_CLASS (탈잉 클래스 식별 정보 후보) | OBJ.EXT_TALING_CLASS / TALING/CLASS/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_TALING_TUTOR_PROFILE (탈잉 튜터 프로필 식별 정보 후보) | OBJ.EXT_TALING_TUTOR_PROFILE / TALING/TUTOR_PROFILE/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_TALING_CURRICULUM_SESSION (탈잉 커리큘럼 회차 식별 정보 후보) | OBJ.EXT_TALING_CURRICULUM_SESSION / TALING/CURRICULUM_SESSION/EXT_TALING_CLASS · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_TALING_SCHEDULE (탈잉 클래스 일정 식별 정보 후보) | OBJ.EXT_TALING_SCHEDULE / TALING/SCHEDULE/EXT_TALING_CLASS · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_SOOMGO_PROFILE (숨고 고수 프로필 식별 정보 후보) | OBJ.EXT_SOOMGO_PROFILE / SOOMGO/PROFILE/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_SOOMGO_SERVICE_REL (숨고 제공 서비스 관계 식별 정보 후보) | OBJ.EXT_SOOMGO_SERVICE_REL / SOOMGO/SERVICE_REL/EXT_SOOMGO_PROFILE · EXTERNAL_RELATION_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_PROFILE (프람피 전문가 프로필 식별 정보 후보) | OBJ.EXT_PROMPIE_PROFILE / PROMPIE/PROFILE/EXTERNAL_ACCOUNT · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_FIELD_REL (프람피 제공 레슨 분야 관계 식별 정보 후보) | OBJ.EXT_PROMPIE_FIELD_REL / PROMPIE/FIELD_REL/EXT_PROMPIE_PROFILE · EXTERNAL_RELATION_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_CURRICULUM (프람피 커리큘럼 식별 정보 후보) | OBJ.EXT_PROMPIE_CURRICULUM / PROMPIE/CURRICULUM/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_PRICE_ENTRY (프람피 시간별 비용 항목 식별 정보 후보) | OBJ.EXT_PROMPIE_PRICE_ENTRY / PROMPIE/PRICE_ENTRY/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_PORTFOLIO_ITEM (프람피 포트폴리오 항목 식별 정보 후보) | OBJ.EXT_PROMPIE_PORTFOLIO_ITEM / PROMPIE/PORTFOLIO_ITEM/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_FAQ_ANSWER (프람피 FAQ 답변 식별 정보 후보) | OBJ.EXT_PROMPIE_FAQ_ANSWER / PROMPIE/FAQ_ANSWER/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_EDUCATION_ENTRY (프람피 학력 항목 식별 정보 후보) | OBJ.EXT_PROMPIE_EDUCATION_ENTRY / PROMPIE/EDUCATION_ENTRY/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_TRAINING_ENTRY (프람피 교육 이수 항목 식별 정보 후보) | OBJ.EXT_PROMPIE_TRAINING_ENTRY / PROMPIE/TRAINING_ENTRY/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_PROMPIE_CAREER_ENTRY (프람피 경력 항목 식별 정보 후보) | OBJ.EXT_PROMPIE_CAREER_ENTRY / PROMPIE/CAREER_ENTRY/EXT_PROMPIE_PROFILE · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_MULE_POST (뮬 개인레슨 게시글 식별 정보 후보) | OBJ.EXT_MULE_POST / MULE/POST/EXT_MULE_BOARD · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_MULE_BOARD (뮬 개인레슨 게시판 식별 정보 후보) | OBJ.EXT_MULE_BOARD / MULE/BOARD/PLATFORM · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_HIPHOPPLAYA_POST (힙합플레이야 홍보 게시글 식별 정보 후보) | OBJ.EXT_HIPHOPPLAYA_POST / HIPHOPPLAYA/POST/EXT_HIPHOPPLAYA_BOARD · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_HIPHOPPLAYA_BOARD (힙합플레이야 홍보 게시판 식별 정보 후보) | OBJ.EXT_HIPHOPPLAYA_BOARD / HIPHOPPLAYA/BOARD/PLATFORM · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_HIPHOPLE_POST (힙합LE 레슨 장터 게시글 식별 정보 후보) | OBJ.EXT_HIPHOPLE_POST / HIPHOPLE/POST/EXT_HIPHOPLE_CATEGORY · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.EXT_HIPHOPLE_CATEGORY (힙합LE 레슨 분류 식별 정보 후보) | OBJ.EXT_HIPHOPLE_CATEGORY / HIPHOPLE/CATEGORY/PLATFORM · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |
| OBJ.TARGET_OBSERVATION (외부 대상 식별 근거 기록) | OBJ.TARGET_OBSERVATION · IMMUTABLE_RECORD | KEEP | observation_id + 정확 후보/대상 + 조회 시점 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.OBSERVATION_QUALITY |
| OBJ.JOB (업무 정보) | OBJ.JOB · IDENTIFIED_AGGREGATE | KEEP | owner + job_id; selection/preparation generation is binding, not ID | DERIVED_FROM_CHILD_OCCURRENCES; JDG.PREPARATION, JDG.PREP_READINESS, JDG.JOB_RESULT_ASSESSMENT |
| OBJ.GOAL (업무 목표 정보) | OBJ.GOAL · IDENTIFIED_COMPONENT | KEEP | job_id + goal_id; exact work kind, target/new slot, effect scope | DERIVED_FROM_GOAL_PREPARATION_EFFECT; JDG.TARGET_RESOLUTION, JDG.EFFECT_ASSESSMENT, JDG.RECRUITMENT_GOAL_ASSESSMENT |
| OBJ.INPUT_PLAN (플랫폼 입력안) | OBJ.INPUT_PLAN · VERSIONED_COMPONENT | KEEP | job_id + goal_id + input_plan_id + version | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE; JDG.VERSION_RELATION, JDG.PREP_READINESS, JDG.APPROVAL_APPLICABILITY |
| OBJ.INPUT_EDIT (플랫폼 입력안 편집본) | OBJ.INPUT_EDIT · IDENTIFIED_EDIT | KEEP | owner + edit_id; exact input_plan and base_version | ST.INPUT_EDIT_LIFECYCLE |
| OBJ.INPUT_CHECK (필드 검사 근거 기록) | OBJ.INPUT_CHECK · IMMUTABLE_RECORD | KEEP | check_id + kind + 대상/동작/버전 + rule + evaluation time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.QUESTION (정보 보완 질문 정보) | OBJ.QUESTION · IMMUTABLE_EPISODE_CANDIDATE | KEEP | question_id + input_plan/version + field/parent + check | DERIVED_RESOLUTION; JDG.ISSUE_RESOLUTION |
| OBJ.APPLY_DECISION (보완값 적용 범위 결정 기록) | OBJ.APPLY_DECISION · IMMUTABLE_RECORD | KEEP | decision_id + exact candidate/value + field target + input/version + actor | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.ACCESS_CHECK (내부 접근 검사 근거 기록) | OBJ.ACCESS_CHECK · IMMUTABLE_RECORD | KEEP | check_id + kind + 대상/동작/버전 + rule + evaluation time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.EXT_PERMISSION (외부 권한 검사 근거 기록) | OBJ.EXT_PERMISSION · IMMUTABLE_RECORD | KEEP | check_id + exact account/session/generation/goal/rule/time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.FIELD_CHECK_RESULT |
| OBJ.PREREQUISITE (외부 선행 요건 검사 근거 기록) | OBJ.PREREQUISITE · IMMUTABLE_RECORD | KEEP | check_id + kind + 대상/동작/버전 + rule + evaluation time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.EXTERNAL_TERMS (외부 약관 결정 보고 기록) | OBJ.EXTERNAL_TERMS · IMMUTABLE_RECORD | KEEP | 각 기록 ID + 적용 약관 버전 + 결정 주체/접속 또는 외부 계정 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.DIRECT_REPORT (외부 직접 수행 보고 기록) | OBJ.DIRECT_REPORT · IMMUTABLE_RECORD | KEEP | report_id + job/goal + 정확 절차/규칙 + reporter + time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.INFO_APPROVAL (정보 승인 결정 기록) | OBJ.INFO_APPROVAL / INFO · IMMUTABLE_RECORD | KEEP | approval_id + kind + decider + 정확 scope/version + decision time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.APPROVAL_APPLICABILITY, JDG.APPROVAL_WITHDRAWAL |
| OBJ.EXEC_APPROVAL (실행 승인 결정 기록) | OBJ.EXEC_APPROVAL / EXECUTION · IMMUTABLE_RECORD | KEEP | approval_id + kind + decider + 정확 scope/version + decision time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.APPROVAL_APPLICABILITY, JDG.APPROVAL_WITHDRAWAL |
| OBJ.EXEC_CHECK (업무 조건 검사 근거 기록) | OBJ.EXEC_CHECK · IMMUTABLE_RECORD | KEEP | check_id + kind + 대상/동작/버전 + rule + evaluation time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.ACCEPTED_EXECUTION (업무 수락 근거 기록) | OBJ.ACCEPTED_EXECUTION · IMMUTABLE_RECORD | KEEP | accepted_id + job + request key + exact approvals/input versions | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.OBSERVATION (외부 관측 근거 기록) | OBJ.OBSERVATION · IMMUTABLE_RECORD | KEEP | observation_id + read_request + stable target + dimension/field + time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.OBSERVATION_QUALITY, JDG.NATIVE_STATE_KNOWLEDGE |
| OBJ.EFFECT_RESULT (개별 외부 효과 판정 기록) | OBJ.EFFECT_RESULT · IMMUTABLE_RECORD | KEEP | result_id + goal + attempt/effect identity + 판정 버전 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.EFFECT_ASSESSMENT |
| OBJ.ISSUE (업무 문제 정보) | OBJ.ISSUE · IMMUTABLE_EPISODE_CANDIDATE | KEEP | issue_id + affected scope/version + evidence | DERIVED_RESOLUTION; JDG.ISSUE_RESOLUTION |
| OBJ.JOB_RESULT (업무 결과 근거 기록) | OBJ.JOB_RESULT · IMMUTABLE_RECORD | KEEP | job + result version + goal-wise result refs | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.JOB_RESULT_ASSESSMENT |
| OBJ.SESSION_CLEANUP (외부 세션 정리 근거 기록) | OBJ.SESSION_CLEANUP · IMMUTABLE_RECORD | KEEP | session/generation + cleanup result ID/time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.RIGHT_REQUEST (개인정보 권리 요청 정보) | OBJ.RIGHT_REQUEST · REQUEST_RECORD | KEEP | request_id + requester + exact subject/scope/kind | PROCESS_STATE_SEPARATE; CTX.RIGHT_PROCESS |
| OBJ.RIGHT_RESULT (개인정보 권리 처리 근거 기록) | OBJ.RIGHT_RESULT · IMMUTABLE_RECORD | KEEP | request_id + result_id/version + 범위별 판정 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.QUALITY_SAMPLE (운영 지표 측정 근거 기록) | OBJ.QUALITY_SAMPLE · IMMUTABLE_RECORD | KEEP | sample_id + rule revision + measurement scope/window + time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.OPS_INCIDENT (운영 사건 정보) | OBJ.OPS_INCIDENT · IDENTIFIED_RESOURCE | KEEP | incident_id + exact rule/sample/affected scope | ST.INCIDENT_LIFECYCLE; ST.INCIDENT_LIFECYCLE |
| OBJ.OPS_RESPONSE (운영 조치 근거 기록) | OBJ.OPS_RESPONSE · IMMUTABLE_RECORD | KEEP | response_id + incident + actor + action_kind + time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.MONITOR (자동 조회 설정) | OBJ.MONITOR · VERSIONED_CONFIG | HOLD | owner + monitor_id + config_version | ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE |
| OBJ.RETENTION_APPROVAL (지속 인증 사용 승인 기록) | OBJ.RETENTION_APPROVAL / RETENTION · IMMUTABLE_RECORD | KEEP | approval_id+owner+scope+version+time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.APPROVAL_APPLICABILITY, JDG.APPROVAL_WITHDRAWAL |
| OBJ.MONITOR_ALERT (자동 조회 알림 전달 기록) | OBJ.MONITOR_ALERT · IMMUTABLE_RECORD | KEEP | alert_id + monitor/version + change + destination/channel + time | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.WORKSPACE (작업 공간 정보) | OBJ.WORKSPACE · IDENTIFIED_RESOURCE | HOLD | owner + workspace_id | ST.WORKSPACE_LIFECYCLE |
| OBJ.SAVE_NEW_REQUEST (신규 레슨 저장 요청 정보) | OBJ.SAVE_NEW_REQUEST / SAVE_NEW · REQUEST_RECORD | KEEP | owner + command_kind + idempotency_key + exact payload digest + request_id | PROCESS_STATE_SEPARATE |
| OBJ.SAVE_EXISTING_REQUEST (기존 레슨 저장 요청 정보) | OBJ.SAVE_EXISTING_REQUEST / SAVE_EXISTING · REQUEST_RECORD | KEEP | owner + command_kind + idempotency_key + exact payload digest + request_id | PROCESS_STATE_SEPARATE |
| OBJ.LINK_REQUEST (레슨 관리 연결 요청 정보) | OBJ.LINK_REQUEST / LINK · REQUEST_RECORD | KEEP | owner + command_kind + idempotency_key + exact payload digest + request_id | PROCESS_STATE_SEPARATE |
| OBJ.EXEC_REQUEST (업무 실행 요청 정보) | OBJ.EXEC_REQUEST / EXECUTE · REQUEST_RECORD | KEEP | owner + command_kind + idempotency_key + exact payload digest + request_id | PROCESS_STATE_SEPARATE |
| OBJ.OPS_INQUIRY (운영 문의 요청 정보) | OBJ.OPS_INQUIRY / OPS_INQUIRY · REQUEST_RECORD | HOLD | owner + command_kind + idempotency_key + exact payload digest + request_id | PROCESS_STATE_SEPARATE |
| OBJ.DIRECT_DRAFT (직접 수행용 작성안) | OBJ.DIRECT_DRAFT · VERSIONED_COMPONENT | KEEP | job + exact input/version + support rule | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE |
| OBJ.MONITOR_CLEANUP (자동 조회 정리 근거 기록) | OBJ.MONITOR_CLEANUP · IMMUTABLE_RECORD | KEEP | monitor/version + 정확 자원 + cleanup result | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.INPUT (플랫폼 입력 후보값 정보) | OBJ.INPUT · VERSIONED_COMPONENT | KEEP | input_plan/version + exact LF/parent + candidate_id | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE; JDG.FIELD_PRESENCE, JDG.FIELD_CHECK_RESULT |
| OBJ.EXTRACT (추출 후보값 정보) | OBJ.EXTRACT · VERSIONED_COMPONENT | KEEP | extraction_run + source/revision + edit_revision + LF + candidate_id | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE; VAL.VALUE_DECISION |
| OBJ.CONFLICT (편집 충돌 정보) | OBJ.CONFLICT · VERSIONED_COMPONENT | KEEP | edit/revision + base/current revision + exact LF/parent + conflict_id | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE; VAL.CONFLICT_CHOICE |
| OBJ.ALTERNATIVE (대체 후보값 정보) | OBJ.ALTERNATIVE · VERSIONED_COMPONENT | KEEP | question + rule revision + exact field/parent + candidate_id | PARENT_VERSION_SCOPE_NO_INDEPENDENT_AXIS_CANDIDATE; VAL.VALUE_DECISION |
| OBJ.OPS_NOTICE_DELIVERY (운영 기준 미달 알림 전달 근거) | OBJ.OPS_NOTICE_DELIVERY · IMMUTABLE_RECORD | KEEP | 정확 incident_id + 전달 attempt/recipient + 시각 | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS |
| OBJ.LESSON_REVISION (확정 저장 레슨 버전) | OBJ.LESSON_REVISION · IMMUTABLE_RECORD | KEEP | owner + lesson_id + revision | IMMUTABLE_CONTENT_NO_MUTABLE_AXIS; JDG.VERSION_RELATION |
| OBJ.EXTERNAL_APPLICATION_REF (외부 수강 신청 식별 참조) | OBJ.EXTERNAL_APPLICATION_REF / VARIABLE/APPLICATION/MANAGED_LISTING · EXTERNAL_REFERENCE | KEEP | platform + native_type + verified official key + account/parent when applicable | EXTERNAL_OBSERVATION_ONLY |

## 객체 그룹별 통합 및 분리 근거

- **CG01 레슨 편집**: 하나의 편집 타입 + kind(NEW/EXISTING) + 조건부 target/base 참조 + 독립 편집 상태축 / 통합 후보; 각 타입의 과거 ID namespace 유지. 신규 생성과 기존 수정 효과가 동일하다고 합치지 않음.
- **CG02 자료와 자료 사용**: 자료 유형을 kind로 표시하는 공통 family 후보; 개별 값 타입·권리·공개·사용 관계 구별 / 통합 후보; 6종 유형별 검증 조건과 권한/자료 효과 보존.
- **CG03 자료 권리 및 공개 결정**: 권리 진술 record와 공개 결정 record는 의미 별개; 각 material kind는 값으로 표시하는 family 검토 / 유형 중복 정리 후보; 권리와 공개를 한 판정으로 통합 금지.
- **CG04 명령 요청**: 요청 데이터 kind 및 정확 target과 독립 명령 발생 상태를 분리 / 통합 여부 검토; OPS_INQUIRY 미채택 유지. 키 유일 범위·보존 정책은 후속.
- **CG05 승인**: 승인 기록의 공통 구조 후보 + kind·적용 범위·고정 입력; 현재 유효 여부는 파생 판정 / 구조 재사용만 검토. INFO/EXEC/RETENTION 권한 효과 혼합 금지; P2 비활성.
- **CG06 레슨/버전/스냅샷**: 독립 식별 보존; 현재/과거/승인용의 표시 조건을 관계·참조로 표현 / 강제 통합 금지. 동시에 여러 확정본과 승인 근거가 독립적으로 참조됨.
- **CG07 외부 대상**: 공통 외부 참조 identity + platform/native type/parent/account; 공식 근거별 외부 상태 차원 / 공통 shape 검토만; 게시판/게시글·서비스 관계/프로필을 같은 동작 대상으로 강제하지 않음.
- **CG08 업무·입력안·실행 발생**: 업무/목표/입력 버전 참조, 편집 수명, 처리 발생, 후보값/판정 분리 / 독립 객체 필요성·단위 재검토; 일괄 통합 금지.

## 처리 문맥 전수 검토 (21)

| 원본 | 분류 | 식별 | 상태 | 근거 |
|---|---|---|---|---|
| CTX.VISIT | OCCURRENCE (KEEP) | visit_id | ST.VISIT_LIFECYCLE | 접속 발생 ID; 접속 행위·브라우저 상태·인증은 별개. |
| CTX.AUTH_ATTEMPT | OCCURRENCE (KEEP) | realm + attempt_id; 외부는 owner/job/platform/generation | ST.AUTH_ATTEMPT_PHASE | 서비스 인증 시도. 정확 realm/attempt; 로그인 입력과 결과 분리. |
| CTX.SESSION | RESOURCE (KEEP) | realm + session_id; 외부 owner/job/account/generation | ST.SESSION_GRANT | 서비스 접근 부여 세대. 인증 결과·토큰 원문·실제 권한 별도. |
| CTX.EXTERNAL_AUTH | OCCURRENCE (KEEP) | realm + attempt_id; 외부는 owner/job/platform/generation | ST.AUTH_ATTEMPT_PHASE | 외부 인증 시도. owner/job/platform/generation의 엄격한 격리; 자체 인증과 통합하지 않음. |
| CTX.EXTERNAL_SESSION | RESOURCE (KEEP) | realm + session_id; 외부 owner/job/account/generation | ST.SESSION_GRANT | 외부 접근 세션 자원. owner/job/account/generation 및 정리 의무; 비밀 보존 금지. |
| CTX.WRITE_ATTEMPT | OCCURRENCE (KEEP) | attempt_id + accepted + goal + session/generation + effect scope | ST.WRITE_ATTEMPT_PHASE | 예약된 외부 쓰기 한 시도. 종료와 외부 효과 발생 여부 독립. |
| CTX.INTERNAL_COMMAND | OCCURRENCE (KEEP) | owner+kind+request key+exact target/new slot; 요청 digest 별도 | ST.COMMAND_COMMIT | 정확 키/대상/내용에 대한 내부 커밋 처리. 요청 payload·응답 인지 독립. |
| CTX.RESULT_CHECK | OCCURRENCE_CANDIDATE (HOLD) | owner+check_id+exact command/attempt/resource ref | HOLD_INDEPENDENT_LIFECYCLE | 확인 시도는 독립 check ID가 필요한 경우만 식별; 현재 결과 인지 판정과 구별. 별도 가변 수명 필요성 미확인. |
| CTX.SELECTION | OCCURRENCE (KEEP) | owner+selection_id+generation | ST.SELECTION_LIFECYCLE | 변경 가능한 선택 발생; 수락된 범위는 불변 별도. |
| CTX.WORK_EXECUTION | OCCURRENCE (KEEP) | owner+accepted_target_work_id+execution_generation | ST.WORK_LIFECYCLE | 수락된 목표/업무의 실행 세대; 종료와 목표 성공 구별. |
| CTX.READ_REQUEST | OCCURRENCE (KEEP) | owner+read_request_id+generation | ST.READ_REQUEST_PHASE | 정확 조회 요청 세대. 관측 기록 및 실제 외부 상태와 독립. |
| CTX.EFFECT_SCOPE | PREDICATE_KEY (SPLIT) | platform+external_account+exact target/new slot+effect_scope; attempt ref 별도 | PREDICATE_NO_MUTABLE_AXIS | 효과 범위 자체는 식별 가능한 복합 키/조건. 예약/분쟁 episode는 독립 식별 가능; 범위 자체에 처리 상태 부여 금지. |
| CTX.RIGHT_PROCESS | OCCURRENCE (KEEP) | owner+right_request_id+process_generation | ST.RIGHT_REQUEST_PHASE | 권리 요청 한 처리 발생. 원 요청과 범위별 처리 결과 별개. |
| CTX.OPS_INCIDENT_RESPONSE | OCCURRENCE_CANDIDATE (HOLD) | incident_id+response_generation | HOLD_INDEPENDENT_LIFECYCLE | 사건 조치 발생 세대; 사건 개폐를 이 발생마다 복제하지 않음. 조치 처리 수명 필요성 미확인. |
| CTX.JOB_PREPARATION | OCCURRENCE (KEEP) | owner+preparation_id+generation+goal_ref | ST.PREP_PHASE | 정확 준비 세대/목표에 대한 검사 실행. 준비 완료와 준비 가능 판정 구별. |
| CTX.EXTERNAL_ACCESS | RESOURCE_OCCURRENCE (KEEP) | owner+platform+account_ref or expected_account_slot+work_ref+generation | ST.EXTERNAL_ACCESS_PHASE | 직접 인증→검증→차단의 외부 접근 발생/세대. 권한 판정 별도. |
| CTX.APPROVAL_REVOCATION | OCCURRENCE_CANDIDATE (HOLD) | owner+revocation_request_id+approval_ref | HOLD_INDEPENDENT_LIFECYCLE | 철회 요청 발생 및 적용 근거. 승인 자체 상태나 기존 효과 원복 아님; 처리 수명 필요성 미확인. |
| CTX.EXTRACTION_RUN | OCCURRENCE (KEEP) | owner+edit_id+extraction_request_id+generation | ST.EXTRACTION_PHASE | 자료 추출 실행; 후보와 적용 결과 구별, 늦은 세대 반영 금지. |
| CTX.MATERIAL_RECEIVE | OCCURRENCE (KEEP) | owner+receive_request_id+item_slot+generation | ST.MATERIAL_RECEIVE_PHASE | 자료 수신 항목별 시도; 자료 객체 존재와 결과 인지 구별. |
| CTX.VIEWER_GRANT | RESOURCE (KEEP) | owner+grant_id+access_generation+purpose | ST.VIEWER_GRANT_LIFECYCLE | 원격 viewer 1회 부여 자원. 토큰 원문·소비 이후 접근 권한 별도. |
| CTX.MONITOR_RUN | OCCURRENCE_CANDIDATE (HOLD) | monitor_id+config_version+run_id | ST.MONITOR_RUN_LIFECYCLE_CANDIDATE | P2 설정 버전에 귀속한 개별 조회 실행. 설정 수명과 실행 수명 분리, 미활성. |

## 관계 전수 검토 (19)

| 원본 | 정규 유형 | 양 끝점 | cardinality | 상태 처리 |
|---|---|---|---|---|
| REL.OWNER | REL.OWNER | OBJ.ACCOUNT → OBJ.LESSON, OBJ.MATERIAL_TEXT, OBJ.MATERIAL_IMAGE, OBJ.MATERIAL_VIDEO, OBJ.MATERIAL_AUDIO, OBJ.MATERIAL_DOCUMENT, OBJ.MATERIAL_URL | owner 1 : 대상 0..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.CONTAINS | REL.CONTAINS | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.INPUT_PLAN, OBJ.INPUT_EDIT → OBJ.CURRICULUM, OBJ.FAQ, OBJ.PORTFOLIO, OBJ.PACKAGE, OBJ.EXTRA_OPTION, OBJ.INPUT, OBJ.CONFLICT, OBJ.ALTERNATIVE | 정확 parent scope/revision 1 : 하위 0..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.ROLE_ASSIGNMENT | REL.ROLE_ASSIGNMENT | S.HUMAN, SYS.CHAJAYOU → OBJ.ACCOUNT, OBJ.JOB, OBJ.OPS_INCIDENT, OBJ.RIGHT_REQUEST | 대상/역할별 0..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.AUTH_SCOPE | REL.AUTH_SCOPE | CTX.SESSION, CTX.EXTERNAL_SESSION → OBJ.ACCOUNT, OBJ.EXTERNAL_ACCOUNT, OBJ.JOB | 자체 session→계정 1; 외부 session→owner/account/job 각 1 | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.APPROVAL_BINDING | REL.APPROVAL_BINDING | OBJ.INFO_APPROVAL, OBJ.EXEC_APPROVAL, OBJ.RETENTION_APPROVAL → OBJ.INPUT_PLAN, OBJ.GOAL, OBJ.MONITOR | 정확 subtype 및 버전별 1..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.ACCEPTANCE_FREEZE | REL.ACCEPTANCE_FREEZE | OBJ.ACCEPTED_EXECUTION → OBJ.EXEC_APPROVAL, OBJ.EXEC_REQUEST, OBJ.INPUT_PLAN, OBJ.GOAL | 수락 1→정확 요청 1/실행 승인 1/목표별 고정 입력 1..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.EVIDENCE_REFERENCE | REL.EVIDENCE_REFERENCE | OBJ.TARGET_OBSERVATION, OBJ.OBSERVATION, OBJ.EFFECT_RESULT, OBJ.INFO_APPROVAL, OBJ.EXEC_APPROVAL, OBJ.JOB_RESULT, RULE.RULE, OBJ.SESSION_CLEANUP, OBJ.OPS_INCIDENT, OBJ.RIGHT_RESULT → OBJ.EVIDENCE | 정확 기록→0..n; 공식/독립 판정의 필요 근거는 1..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.ATTEMPT_CORRELATION | REL.ATTEMPT_CORRELATION | OBJ.SAVE_NEW_REQUEST, OBJ.SAVE_EXISTING_REQUEST, OBJ.LINK_REQUEST, OBJ.EXEC_REQUEST, OBJ.ACCEPTED_EXECUTION, OBJ.RIGHT_REQUEST → CTX.INTERNAL_COMMAND, CTX.WORK_EXECUTION, CTX.WRITE_ATTEMPT, CTX.RIGHT_PROCESS | 요청 1→정확 명령 문맥 1; 수락 업무→시도 0..n | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.OBSERVATION_TARGET | REL.OBSERVATION_TARGET | OBJ.TARGET_OBSERVATION, OBJ.OBSERVATION → VAL.EXTERNAL_TARGET_REF | 유효 관측→안정 참조 1; identity 미확정 관측 0 | VERSIONED_RELATION_FACT_NO_INDEPENDENT_AXIS |
| REL.PASSWORD_BINDING | REL.PASSWORD_BINDING | OBJ.ACCOUNT → V.PASSWORD_VERIFIER | 계정별 채택된 비밀번호 인증 연결 0..1; 로그인명 유일성 공급자 규칙 | ST.CREDENTIAL_BINDING |
| REL.PROVIDER_BINDING | REL.PROVIDER_BINDING | OBJ.ACCOUNT → V.AUTH_SUBJECT_KEY | provider+subject 활성 연결은 계정 최대 1 | ST.CREDENTIAL_BINDING |
| REL.USE_TEXT | REL.MATERIAL_USE / TEXT | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_TEXT | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.USE_IMAGE | REL.MATERIAL_USE / IMAGE | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_IMAGE | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.USE_VIDEO | REL.MATERIAL_USE / VIDEO | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_VIDEO | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.USE_AUDIO | REL.MATERIAL_USE / AUDIO | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_AUDIO | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.USE_DOCUMENT | REL.MATERIAL_USE / DOCUMENT | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_DOCUMENT | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.USE_URL | REL.MATERIAL_USE / URL | OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.CURRICULUM, OBJ.PORTFOLIO → OBJ.MATERIAL_URL | 각 사용 관계→부모 1, 자료 1; 부모/자료→0..n | RELATION_EXISTENCE_DERIVED |
| REL.ACCOUNT_LINK | REL.ACCOUNT_LINK | OBJ.ACCOUNT → OBJ.EXTERNAL_ACCOUNT | 서비스 계정 1→외부 계정 0..n, 외부 계정 동시 활성 owner 최대 1 | RELATION_EXISTENCE_DERIVED |
| REL.LESSON_LINK | REL.LESSON_LINK | OBJ.LESSON → VAL.EXTERNAL_TARGET_REF | 정확 레슨/외부 대상 조합 0..1 활성 관계; 공유 프로필 관계는 영향 범위 검증 | RELATION_EXISTENCE_DERIVED |

## 상태 축 및 전이

원본 축의 코드 유지와 owner 구체화. 기존 축 23개, 입력안 편집 후보 1개, P2 미정 placeholder 2개. 종료/생성/관측은 별도. 동작 연결이 있는 그래프 도달성만 검사했고 guard 의미 증명은 G3~G5.

| 상태 축 | 정규 owner | 값 | 초기 / 종료 | 검토 |
|---|---|---|---|---|
| ST.VISIT_LIFECYCLE | CTX.VISIT | OPEN, CLOSED | OPEN / CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.ACCOUNT_LIFECYCLE | OBJ.ACCOUNT | OPEN, DELETION_PENDING, CLOSED | OPEN / CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.ACCOUNT_ACCESS_POLICY | OBJ.ACCOUNT | ENABLED, LOCKED | ENABLED / — | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.CREDENTIAL_BINDING | REL.PASSWORD_BINDING, REL.PROVIDER_BINDING | BOUND, REVOKED | BOUND / REVOKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.AUTH_ATTEMPT_PHASE | CTX.AUTH_ATTEMPT, CTX.EXTERNAL_AUTH | STARTED, CHALLENGE_REQUIRED, ENDED | STARTED / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.SESSION_GRANT | CTX.SESSION, CTX.EXTERNAL_SESSION | ISSUED, BLOCKED | ISSUED / BLOCKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.LESSON_MANAGEMENT | OBJ.LESSON | MANAGED, RETIRED | MANAGED / RETIRED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EDIT_LIFECYCLE | OBJ.LESSON_EDIT | OPEN, SAVED, DISCARDED | OPEN / SAVED, DISCARDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.MATERIAL_RETENTION | OBJ.MATERIAL | RETAINED, REMOVED | RETAINED / REMOVED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.SELECTION_LIFECYCLE | CTX.SELECTION | OPEN, REMOVED | OPEN / REMOVED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.COMMAND_COMMIT | CTX.INTERNAL_COMMAND | RECEIVED, PROCESSING, COMMITTED, REJECTED, NO_COMMIT_PROVEN | RECEIVED / COMMITTED, REJECTED, NO_COMMIT_PROVEN | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.WORK_LIFECYCLE | CTX.WORK_EXECUTION | ACCEPTED, RUNNING, FENCING, ENDED | ACCEPTED / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.WRITE_ATTEMPT_PHASE | CTX.WRITE_ATTEMPT | RESERVED, IN_FLIGHT, ENDED | RESERVED / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.READ_REQUEST_PHASE | CTX.READ_REQUEST | PENDING, ENDED | PENDING / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.RIGHT_REQUEST_PHASE | CTX.RIGHT_PROCESS | RECEIVED, VERIFYING, PROCESSING, CLOSED | RECEIVED / CLOSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.INCIDENT_LIFECYCLE | OBJ.OPS_INCIDENT | OPEN, CLOSED | OPEN / CLOSED | CANDIDATE_OWNER_CHANGE_IF_PENDING |
| ST.MONITOR_LIFECYCLE | HOLD | DRAFT, RUNNING, BLOCKED, STOPPED | DRAFT / STOPPED | HOLD_LEGACY_SPLIT_NO_ACTIVE_OWNER |
| ST.WORKSPACE_LIFECYCLE | OBJ.WORKSPACE | MANAGED, RETIRED | MANAGED / RETIRED | HOLD_NOT_ADOPTED |
| ST.PREP_PHASE | CTX.JOB_PREPARATION | UNPREPARED, PREPARING, ASSESSED | UNPREPARED / ASSESSED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EXTRACTION_PHASE | CTX.EXTRACTION_RUN | RECEIVED, RUNNING, ENDED | RECEIVED / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.MATERIAL_RECEIVE_PHASE | CTX.MATERIAL_RECEIVE | RECEIVING, ENDED | RECEIVING / ENDED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.EXTERNAL_ACCESS_PHASE | CTX.EXTERNAL_ACCESS | HUMAN, VERIFYING, VERIFIED, BLOCKED | HUMAN / BLOCKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.VIEWER_GRANT_LIFECYCLE | CTX.VIEWER_GRANT | ISSUED, CONSUMED, REVOKED | ISSUED / CONSUMED, REVOKED | CANDIDATE_G4_GUARD_REVIEW_PENDING |
| ST.INPUT_EDIT_LIFECYCLE | OBJ.INPUT_EDIT | OPEN, SAVED, DISCARDED | OPEN / SAVED, DISCARDED | HOLD_SAVED_TRANSITION_UNBOUND |
| ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE | OBJ.MONITOR | 미정 | 미정 / — | HOLD_P2_UNDEFINED |
| ST.MONITOR_RUN_LIFECYCLE_CANDIDATE | CTX.MONITOR_RUN | 미정 | 미정 / — | HOLD_P2_UNDEFINED |

### ST.VISIT_LIFECYCLE
생성=접속 발생 식별; CLOSED는 접근 종료, 계정 종료 아님.

- OPEN → CLOSED : ACT.CLOSE_VISIT — 접속 종료 또는 만료 근거

### ST.ACCOUNT_LIFECYCLE
CLOSED 이후 접근 금지, DELETION_PENDING과 물리 삭제/법적 제한 구별.

- OPEN → DELETION_PENDING : ACT.BEGIN_ACCOUNT_DELETION — 정확 권리 요청 접수·삭제 제한 적용
- DELETION_PENDING → OPEN : ACT.RESTORE_ACCOUNT_POLICY — 삭제 요청 불인정/정당한 종료 처리 불성립 및 종료 효과 없음 확인
- DELETION_PENDING → CLOSED : ACT.CLOSE_ACCOUNT — 계정 관리 종료 확인; 실제 물리 삭제와 별도

### ST.ACCOUNT_ACCESS_POLICY
계정 관리 상태와 독립. ENABLED라도 인증/세션/권한 판정이 통과해야 접근 가능. CLOSED이면 접근 불가.

- ENABLED → LOCKED : ACT.SET_ACCOUNT_LOCK — 정당한 계정 접근 제한 근거
- LOCKED → ENABLED : ACT.CLEAR_ACCOUNT_LOCK — 제한 해제 권한과 근거; CLOSED 계정 접근 불허

### ST.CREDENTIAL_BINDING
철회된 인증 연결을 재활성화하지 않고 새 연결로 표현; 실제 방식은 채택 조건 유지.

- BOUND → REVOKED : ACT.REVOKE_CREDENTIAL_BINDING — 철회/교체/무효 확인; 조건부 인증 방식

### ST.AUTH_ATTEMPT_PHASE
종료 결과값은 정확 시도의 결과 기록; 인증 성공도 권한 보장 아님.

- STARTED → CHALLENGE_REQUIRED : ACT.MARK_AUTH_CHALLENGE — 정확 challenge
- CHALLENGE_REQUIRED → CHALLENGE_REQUIRED : ACT.MARK_AUTH_CHALLENGE — 새 challenge
- STARTED/CHALLENGE_REQUIRED → ENDED : ACT.END_AUTH_CONTEXT — 정확 결과 기록

### ST.SESSION_GRANT
시간 만료는 파생 판정; ISSUED라도 만료/권한 상실이면 접근 불가. BLOCKED와 정리 완료 구별.

- ISSUED → BLOCKED : B.REVOKE_SESSION, B.BLOCK_EXTERNAL_SESSION — 로그아웃/종료/철회/만료/권한 상실/오류로 접근 차단

### ST.LESSON_MANAGEMENT
최초 확정 전 레슨 부재; RETIRED는 내부 관리 종료, 외부 삭제/물리 삭제 아님.

- MANAGED → RETIRED : B.DELETE_LESSON — 정확 레슨 내부 관리 종료 확정; 외부 삭제 아님

### ST.EDIT_LIFECYCLE
NEW와 EXISTING 동일 수명. 저장 초안 참조·접근 활성·dirty는 별도 조건. SAVED는 확정 저장만.

- OPEN → OPEN : ACT.CD_PERSIST_INTERNAL_DRAFT — owner, exact edit/revision, command commit; draft only
- OPEN → OPEN : ACT.CD_READ_INTERNAL_DRAFT — same owner, authorized persisted draft; no mutation
- OPEN → SAVED : B.SAVE_NEW — NEW edit, atomic first revision and command result
- OPEN → SAVED : B.SAVE_EXISTING — EXISTING edit, base revision CAS, atomic new revision and command result
- OPEN → DISCARDED : B.DISCARD_NEW, B.DISCARD_EXISTING — explicit discard, unresolved save fenced/known, retention rights checked; may discard persisted draft

### ST.MATERIAL_RETENTION
제거 전 정확 사용 관계/권리/보존 검토. 자료 사용 해제는 자료 제거 아님.

- RETAINED → REMOVED : ACT.REMOVE_MATERIAL — 자료 제거 조건·관계·권리·보존 근거 해소 및 정확 제거 확인

### ST.SELECTION_LIFECYCLE
FROZEN은 수락 관계로 계산. 수락 범위 변경 금지.

- OPEN → REMOVED : ACT.REMOVE_SELECTION — 수락 전

### ST.COMMAND_COMMIT
응답 불명과 커밋 상태를 구별. NO_COMMIT_PROVEN은 지연 반영 봉쇄 근거 필요. 키/보존 정책 미확정.

- RECEIVED → PROCESSING : ACT.START_INTERNAL_COMMAND — 동일 키/owner/입력 검증 및 처리 시작
- RECEIVED/PROCESSING → COMMITTED : B.SAVE_NEW, B.SAVE_EXISTING, B.CREATE_LINK, B.ACCEPT_EXECUTION, ACT.CD_PERSIST_INTERNAL_DRAFT — 정확 내부 효과와 결과 원자적 확정
- RECEIVED/PROCESSING → REJECTED : ACT.REJECT_INTERNAL_COMMAND — 거절 및 미반영 확인
- RECEIVED/PROCESSING → NO_COMMIT_PROVEN : ACT.FINALIZE_NO_COMMIT — 미반영·지연 반영 불가 확인 및 동일 키 봉쇄

### ST.WORK_LIFECYCLE
수락 전 실행 발생 부재. ENDED와 목표 성공/정리 여부 독립. 일반 사용자 취소 추가 금지.

- ACCEPTED → RUNNING : ACT.START_WORK_EXECUTION — 최신 gate 검사
- ACCEPTED/RUNNING → FENCING : ACT.FENCE_WORK_EXECUTION — 안전 차단
- ACCEPTED/RUNNING → ENDED : ACT.END_WORK_EXECUTION — 모든 목표 종료/정리 의무 인계
- FENCING → ENDED : ACT.END_WORK_EXECUTION — 새 접근 차단 및 결과 불명 보존

### ST.WRITE_ATTEMPT_PHASE
전송 후 종료와 효과 발생/불명은 독립. 결과 불명 또는 부재 관측 단독 재쓰기 금지.

- RESERVED → IN_FLIGHT : ACT.DISPATCH_EXTERNAL_WRITE — 실행 직전 정확 승인/세션/충돌/정책 검사 통과
- RESERVED → ENDED : ACT.END_WRITE_ATTEMPT — 전송 전 차단 또는 제한 확정
- IN_FLIGHT → ENDED : ACT.END_WRITE_ATTEMPT — 해당 시도 새 쓰기 종료; 실제 효과 판정 별도

### ST.READ_REQUEST_PHASE
이전 관측을 새 실패로 덮어쓰지 않음. 종료와 관측 확보 결과 분리.

- PENDING → ENDED : ACT.END_READ_REQUEST — 처리 종료

### ST.RIGHT_REQUEST_PHASE
요청 내용·범위별 권리 처리 결과 별개. CLOSED가 미해결 법적 의무 소멸 뜻 아님.

- RECEIVED → VERIFYING : ACT.START_RIGHT_VERIFICATION — 자격/범위 검증 시작
- VERIFYING → PROCESSING : ACT.START_RIGHT_PROCESSING — 정확 본인/대리권 및 처리 범위 검증
- VERIFYING → CLOSED : ACT.CLOSE_RIGHT_REQUEST — 자격 불인정/범위 제한 등 결과 기록
- PROCESSING → CLOSED : ACT.CLOSE_RIGHT_REQUEST — 처리 종료 근거 및 범위별 결과 기록; 미해결 의무 은폐 금지

### ST.INCIDENT_LIFECYCLE
사건 단위 개폐. 여러 응답 세대가 동일 사건 상태를 복제하지 않음; R03 확인 필요.

- OPEN → CLOSED : ACT.CLOSE_OPS_INCIDENT — 정확 기준 미달 사건의 조치·종료 근거 확인

### ST.MONITOR_LIFECYCLE
기존 코드가 설정과 실행을 혼합. P2 비활성이므로 새로운 의미의 전이 채택 금지.

- DRAFT → RUNNING : **미연결 HOLD** — 별도 채택·공개 조회 허용·조건 충족; 기본 범위 아님
- RUNNING → BLOCKED : **미연결 HOLD** — 정책·권한·오류로 새 조회 차단
- DRAFT/RUNNING/BLOCKED → STOPPED : **미연결 HOLD** — 설정 종료, 정리 의무 확인; 재개는 새 설정

### ST.WORKSPACE_LIFECYCLE
작업 공간 미채택. 동작 미연결 전이 유지 보류.

- MANAGED → RETIRED : **미연결 HOLD** — 조건부 작업 공간 관리 종료

### ST.PREP_PHASE
ASSESSED는 검사가 완료됐다는 단계; READY 또는 성공과 독립. 목표별 범위와 정확 세대.

- UNPREPARED → PREPARING : ACT.START_PREPARATION — 정확 준비 세대 처리 시작
- PREPARING → ASSESSED : ACT.COMPLETE_PREPARATION — 정확 검사 결과 기록 완료; 실패/불명 판정도 별도 보존

### ST.EXTRACTION_PHASE
후보 0개 완료 가능. 추출 완료≠확정값 반영; 늦은 결과의 적용 차단.

- RECEIVED → RUNNING : ACT.START_EXTRACTION — 정확 요청 시작
- RECEIVED/RUNNING → ENDED : ACT.END_EXTRACTION — 정확 후보 집합 또는 실패 근거

### ST.MATERIAL_RECEIVE_PHASE
ENDED는 처리 종료. UNKNOWN은 수신 결과 인지 불충분이지 실제 자료 상태 아님.

- RECEIVING → ENDED : ACT.END_MATERIAL_RECEIVE — 정확 생성/미생성/불명 근거

### ST.EXTERNAL_ACCESS_PHASE
VERIFIED는 해당 접근 검증 단계. 현재 권한 및 session/grant expiry와 별개.

- HUMAN → VERIFYING : ACT.BEGIN_EXTERNAL_ACCESS_VERIFY — 직접 공식 인증 후 정확 문맥 검증 개시
- VERIFYING → VERIFIED : ACT.VERIFY_EXTERNAL_ACCESS — owner/account/job/generation/scope/만료 검증
- HUMAN/VERIFYING/VERIFIED → BLOCKED : ACT.BLOCK_EXTERNAL_ACCESS — 종료·오류·권한 상실·불일치/만료로 접근 차단

### ST.VIEWER_GRANT_LIFECYCLE
발급→원자 1회 소비 또는 폐기. 만료 판정 및 소비 후 세션 권한은 별도; grant 원문 비밀.

- ISSUED → CONSUMED : ACT.CONSUME_VIEWER_GRANT — 정확 owner·generation·purpose·expiry 검증 및 원자적 1회 소비
- ISSUED → REVOKED : ACT.REVOKE_VIEWER_GRANT — 미사용 증표 접근 무효화

### ST.INPUT_EDIT_LIFECYCLE
B.START_INPUT_EDIT 생성 OPEN; B.LEAVE_INPUT_EDIT/B.CONTINUE_INPUT_EDIT는 이탈/재개로 상태 변경 아님. 실제 저장 계약 미연결 PV01. SAVED는 후보값이며 구현 허용 아님.

- OPEN → DISCARDED : B.DISCARD_INPUT_EDIT — 정확 owner/base version, 미해결 저장 영향 확인, 명시 폐기; 승인 입력안/레슨 확정본 불변
- OPEN → SAVED : **미연결 HOLD** — 정확 기준 입력안 버전·미수락 확인, 새 입력안 버전의 원자 반영 근거; 원본 보완은 별도 레슨 저장 경로

### ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE
설정과 실행 분리 요구만 기록; DRAFT/RUNNING/BLOCKED/STOPPED의 의미 귀속 P2 승인 전 확정 금지.


### ST.MONITOR_RUN_LIFECYCLE_CANDIDATE
개별 실행 수명은 설정과 분리; 공식 허용과 P2 활성 전 값 및 전이 미확정.


## 각 상태값의 의미 및 생성 조건

| 상태 축 | 값 | 의미 |
|---|---|---|
| ST.VISIT_LIFECYCLE | OPEN | 해당 접속 발생이 열려 있음; 인증 여부와 독립. |
| ST.VISIT_LIFECYCLE | CLOSED | 해당 접속 발생 종료; 계정 종료 아님. |
| ST.ACCOUNT_LIFECYCLE | OPEN | 계정의 내부 관리가 유지됨. |
| ST.ACCOUNT_LIFECYCLE | DELETION_PENDING | 정확 삭제 권리 요청이 접수되어 처리/접근 제한을 검토 중. |
| ST.ACCOUNT_LIFECYCLE | CLOSED | 계정 관리 종료 확정; 인증 접근 불가, 물리 삭제 여부는 별도. |
| ST.ACCOUNT_ACCESS_POLICY | ENABLED | 독립 접근 제한이 설정되지 않음; 인증 및 실제 권한 보장 아님. |
| ST.ACCOUNT_ACCESS_POLICY | LOCKED | 정당한 근거에 따라 계정 접근 제한 상태. |
| ST.CREDENTIAL_BINDING | BOUND | 정확 인증 수단 연결이 존재. |
| ST.CREDENTIAL_BINDING | REVOKED | 해당 연결 철회/교체/무효화 확정; 재활성화하지 않음. |
| ST.AUTH_ATTEMPT_PHASE | STARTED | 정확 인증 시도 시작. |
| ST.AUTH_ATTEMPT_PHASE | CHALLENGE_REQUIRED | 해당 시도에서 추가 인증 도전값 처리가 필요. |
| ST.AUTH_ATTEMPT_PHASE | ENDED | 해당 인증 처리 발생 종료; 성공/거절 등 결과값 별도. |
| ST.SESSION_GRANT | ISSUED | 정확 세션 세대에 접근 부여됨; expiry/권한 판정 별도. |
| ST.SESSION_GRANT | BLOCKED | 해당 세대의 신규 접근 차단; 자원 정리 완료 아님. |
| ST.LESSON_MANAGEMENT | MANAGED | 최초 확정 저장 후 내부 관리 대상임. |
| ST.LESSON_MANAGEMENT | RETIRED | 내부 레슨 관리 종료 확정; 외부 삭제/물리 제거 아님. |
| ST.EDIT_LIFECYCLE | OPEN | 정확 편집 발생에 대해 변경/임시저장/확정/폐기 조건을 평가할 수 있음. |
| ST.EDIT_LIFECYCLE | SAVED | 정확 편집 내용의 확정 저장 성공 및 편집 종료. |
| ST.EDIT_LIFECYCLE | DISCARDED | 정확 편집 폐기 확정 및 편집 종료; 확정 레슨과 분리. |
| ST.MATERIAL_RETENTION | RETAINED | 정확 자료가 내부 보유 대상으로 유지됨; 사용 가능 여부 별도. |
| ST.MATERIAL_RETENTION | REMOVED | 정확 자료의 제거 확인; 참조 해제와 구별. |
| ST.SELECTION_LIFECYCLE | OPEN | 해당 선택 발생 유지; 수락 고정 여부는 별도 관계 판정. |
| ST.SELECTION_LIFECYCLE | REMOVED | 해당 선택 제거 확정; 외부 효과 아님. |
| ST.COMMAND_COMMIT | RECEIVED | 정확 내부 명령 수신/식별됨; 실제 반영 전. |
| ST.COMMAND_COMMIT | PROCESSING | 정확 명령 처리 시작, 확정 반영 여부 아직 결정되지 않음. |
| ST.COMMAND_COMMIT | COMMITTED | 해당 명령의 효과와 결과 원자적 확정. |
| ST.COMMAND_COMMIT | REJECTED | 정확 명령 거절 및 미반영 확인. |
| ST.COMMAND_COMMIT | NO_COMMIT_PROVEN | 미반영 및 늦은 반영 불가 근거와 해당 키 봉쇄 확보. |
| ST.WORK_LIFECYCLE | ACCEPTED | 정확 목표/입력/승인 수락으로 실행 발생 생성. |
| ST.WORK_LIFECYCLE | RUNNING | 최신 실행 gate 검증 후 실행 진행. |
| ST.WORK_LIFECYCLE | FENCING | 새 실행/접근을 봉쇄하고 남은 효과/정리 확인 중. |
| ST.WORK_LIFECYCLE | ENDED | 실행 발생 종료 및 필요한 인계; 목표 성공/실제 외부 효과 확정과 독립. |
| ST.WRITE_ATTEMPT_PHASE | RESERVED | 정확 효과 범위에 대해 한 쓰기 시도 예약, 전송 전. |
| ST.WRITE_ATTEMPT_PHASE | IN_FLIGHT | 정확 쓰기 전송 발생 후 해당 시도의 처리 진행. |
| ST.WRITE_ATTEMPT_PHASE | ENDED | 해당 시도 새 쓰기 종료; 외부 효과 발생 여부 별도. |
| ST.READ_REQUEST_PHASE | PENDING | 정확 외부 조회 요청의 처리 대기/진행. |
| ST.READ_REQUEST_PHASE | ENDED | 해당 조회 처리 종료; 관측 결과/품질 별도. |
| ST.RIGHT_REQUEST_PHASE | RECEIVED | 정확 개인정보 권리 요청 처리 발생 접수. |
| ST.RIGHT_REQUEST_PHASE | VERIFYING | 요청 자격·대리권·범위 검증 중. |
| ST.RIGHT_REQUEST_PHASE | PROCESSING | 검증된 범위의 권리 처리 진행. |
| ST.RIGHT_REQUEST_PHASE | CLOSED | 해당 처리 발생 종료와 범위별 결과 기록; 미해결 의무 소멸 아님. |
| ST.INCIDENT_LIFECYCLE | OPEN | 해당 운영 기준 미달 사건의 조치/종료 검토 필요. |
| ST.INCIDENT_LIFECYCLE | CLOSED | 정확 사건의 종료 근거 확인; 다른 사건/외부 효과와 독립. |
| ST.MONITOR_LIFECYCLE | DRAFT | 기존 후보 코드: 자동 조회 설정 초안; 실행 상태로 사용 금지. |
| ST.MONITOR_LIFECYCLE | RUNNING | 기존 후보 코드: 조회 수행/활성의 혼합 표현; 실제 의미 미확정. |
| ST.MONITOR_LIFECYCLE | BLOCKED | 기존 후보 코드: 새 조회 차단; 설정/실행 귀속 미확정. |
| ST.MONITOR_LIFECYCLE | STOPPED | 기존 후보 코드: 설정 종료; 개별 run 종료 의미 미확정. |
| ST.WORKSPACE_LIFECYCLE | MANAGED | 미채택 작업 공간 관리 유지 후보. |
| ST.WORKSPACE_LIFECYCLE | RETIRED | 미채택 작업 공간 관리 종료 후보. |
| ST.PREP_PHASE | UNPREPARED | 정확 준비 발생/세대 존재, 검사 실행 시작 전. |
| ST.PREP_PHASE | PREPARING | 해당 세대 준비 검사 실행 중. |
| ST.PREP_PHASE | ASSESSED | 정확 검사 결과 기록 완료; 준비 가능/성공 여부 별도. |
| ST.EXTRACTION_PHASE | RECEIVED | 정확 추출 요청 발생 수신. |
| ST.EXTRACTION_PHASE | RUNNING | 해당 요청의 추출 실행 진행. |
| ST.EXTRACTION_PHASE | ENDED | 해당 추출 발생 종료; 완료/실패 결과 및 후보 수 별도. |
| ST.MATERIAL_RECEIVE_PHASE | RECEIVING | 정확 자료 항목의 수신/검증 처리 중. |
| ST.MATERIAL_RECEIVE_PHASE | ENDED | 해당 수신 발생 종료; 자료 생성/거절/실패/인지 불명은 결과 및 근거 별도. |
| ST.EXTERNAL_ACCESS_PHASE | HUMAN | 정확 외부 접근 발생에서 사람이 공식 인증 수행 가능한 단계. |
| ST.EXTERNAL_ACCESS_PHASE | VERIFYING | 계정·세대·범위·권한 및 만료 검증 진행. |
| ST.EXTERNAL_ACCESS_PHASE | VERIFIED | 해당 시점 정확 접근 검증 완료; 현재 접근 권한 별도. |
| ST.EXTERNAL_ACCESS_PHASE | BLOCKED | 해당 접근 발생의 새 접근 차단; 정리 여부 별도. |
| ST.VIEWER_GRANT_LIFECYCLE | ISSUED | 정확 원격 화면 접근 증표 발급; 미소비, expiry 별도. |
| ST.VIEWER_GRANT_LIFECYCLE | CONSUMED | 정확 증표가 단 한 번 원자 소비됨; 세션 접근/정리 별도. |
| ST.VIEWER_GRANT_LIFECYCLE | REVOKED | 미사용 증표 폐기/무효화; 더 이상 소비 불가. |
| ST.INPUT_EDIT_LIFECYCLE | OPEN | 정확 입력안 기준 버전의 편집 발생이 열려 있음. |
| ST.INPUT_EDIT_LIFECYCLE | SAVED | 정확 새 입력안 반영 성공에 의해 편집 종료되는 후보값; 동작 미연결 HOLD. |
| ST.INPUT_EDIT_LIFECYCLE | DISCARDED | 정확 입력안 편집 폐기 및 종료; 레슨 및 승인 입력안 불변. |

| 상태 축 | 최초 생성 조건 (정확 동작 G4 확인) |
|---|---|
| ST.VISIT_LIFECYCLE | 정확 접속 발생의 개시 |
| ST.ACCOUNT_LIFECYCLE | 정확 가입/계정 생성 확정 |
| ST.ACCOUNT_ACCESS_POLICY | 계정 생성 시 접근 정책의 초기값 |
| ST.CREDENTIAL_BINDING | 정확 인증 연결 검증/생성 |
| ST.AUTH_ATTEMPT_PHASE | 정확 realm 인증 발생 개시 |
| ST.SESSION_GRANT | 정확 세션/세대의 접근 부여 |
| ST.LESSON_MANAGEMENT | NEW 레슨 최초 확정 저장 원자 효과 |
| ST.EDIT_LIFECYCLE | NEW 신규 슬롯 또는 EXISTING 정확 관리 레슨/base version의 편집 개시 |
| ST.MATERIAL_RETENTION | 정확 자료 수신/검증 및 자료 생성 확인 |
| ST.SELECTION_LIFECYCLE | 정확 선택 발생 생성 |
| ST.COMMAND_COMMIT | 정확 owner/key/kind/target/digest 명령 수신 식별 |
| ST.WORK_LIFECYCLE | 정확 승인/목표/입력 수락 원자 기록 |
| ST.WRITE_ATTEMPT_PHASE | 정확 효과 scope 쓰기 예약 |
| ST.READ_REQUEST_PHASE | 정확 조회 요청/세대 수신 |
| ST.RIGHT_REQUEST_PHASE | 정확 권리 요청에 귀속한 처리 발생 접수 |
| ST.INCIDENT_LIFECYCLE | 정확 운영 기준/표본/영향 범위의 사건 생성 |
| ST.MONITOR_LIFECYCLE | 미정/비활성 |
| ST.WORKSPACE_LIFECYCLE | 미채택 |
| ST.PREP_PHASE | 정확 준비 세대/목표 생성 |
| ST.EXTRACTION_PHASE | 정확 추출 요청 발생 생성 |
| ST.MATERIAL_RECEIVE_PHASE | 정확 자료 항목 수신 시작 |
| ST.EXTERNAL_ACCESS_PHASE | 정확 owner/platform/account slot/work/generation의 외부 접근 발생 |
| ST.VIEWER_GRANT_LIFECYCLE | 정확 owner/generation/purpose의 증표 발급 |
| ST.INPUT_EDIT_LIFECYCLE | B.START_INPUT_EDIT: 정확 미수락 기준 입력안 버전 |
| ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE | P2 미정 |
| ST.MONITOR_RUN_LIFECYCLE_CANDIDATE | P2 미정 |

## 관계 식별자 및 상태 처리 근거

| 관계 | 정확 식별 후보 | 상태 처리 근거 |
|---|---|---|
| REL.OWNER | account_id + exact target_type + target_id; target owner 1 | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.CONTAINS | exact parent_type/id/revision + child_type/id or exact repeat slot | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.ROLE_ASSIGNMENT | actor identity + target_type/id + role + scope + assignment reference (when independently identified) | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.AUTH_SCOPE | realm + session_id/generation + exact account/job/scope | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.APPROVAL_BINDING | approval_id + exact subtype + target_type/id/version + scope | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.ACCEPTANCE_FREEZE | accepted_id + reference_role + exact request/approval/goal/input_plan version | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.EVIDENCE_REFERENCE | record_type/id/version + evidence_id + reference_role | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.ATTEMPT_CORRELATION | exact request_type/id or accepted_id + occurrence_type/id/generation + role | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.OBSERVATION_TARGET | observation_id + stable exact platform/account/native target key (0 when unresolved) | 정확 버전/대상/역할의 연결 사실. 별도 가변 상태가 필요하다는 증거 없음; 적용·권한·정정·보존 별도 검증. |
| REL.PASSWORD_BINDING | binding_id + account_id + PASSWORD + exact verifier reference | 연결 자체는 독립 binding ID와 철회 이력을 가지므로 축 적용. |
| REL.PROVIDER_BINDING | binding_id + account_id + provider + provider subject key | 연결 자체는 독립 binding ID와 철회 이력을 가지므로 축 적용. |
| REL.USE_TEXT | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.USE_IMAGE | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.USE_VIDEO | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.USE_AUDIO | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.USE_DOCUMENT | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.USE_URL | exact parent scope/revision + material_kind + use_id + exact material/purpose/position | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.ACCOUNT_LINK | link_id + service account_id + platform + verified official external account key | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |
| REL.LESSON_LINK | link_id + exact lesson owner/id + platform/account/native type/native key/parent | 정확 관계 존재/종료 기록으로 현재 연결을 판단. 별도 정본 상태 필드 불필요 후보. |

## 상태 불변 조건

- **G2-I01** 존재하는 적용 대상의 각 상태 축은 정확히 한 값. 객체 부재는 상태 아님.
- **G2-I02** 레슨 최초 확정 전 NEW 편집은 존재할 수 있으나 확정 레슨/기준본은 부재. EXISTING 편집은 정확 lesson/base revision 필수.
- **G2-I03** OPEN 편집의 저장 초안/접근/dirty는 독립 조건. 확정 저장과 폐기 이후 새 임시저장 금지. 임시저장은 확정본 변경 아님.
- **G2-I04** 확정 저장: 새 불변 revision, 최신 참조, 편집 종료, 명령 결과가 함께 확정; 실패 시 모두 이전 상태.
- **G2-I05** INPUT_EDIT는 정확 input plan/base version 및 미수락 검증. INPUT_EDIT의 효과로 레슨 확정본을 변경하지 않음.
- **G2-I06** 계정 CLOSED, 세션 BLOCKED, 만료, 계정/세대 불일치는 접근 허용 근거가 아님; 인증 시도 종료/성공≠세션 권한.
- **G2-I07** 자료 use 관계 해제는 material 제거 아님; 제거 시 참조·권리·보존 조건 검증. 권리/공개 기록은 서로 독립.
- **G2-I08** 수락 기록은 정확 목표/입력/승인 고정. selection/plan 재편집은 수락된 값 변경 아님. 실행 종료≠효과 확인.
- **G2-I09** 명령 커밋과 호출자 인지는 별개. 같은 키/내용은 기존 결과 조회, 다른 내용은 충돌 후보. 키 범위/보존 세부 정책 미확정.
- **G2-I10** 외부 실제 효과 불명 또는 NOT_FOUND 관측 단독으로 새 쓰기/삭제 성공 판단 금지. 미발생+지연 반영 불가의 정확 근거 필요.
- **G2-I11** 권리 요청 처리 종료와 권리 충족/물리 제거는 독립; 권리·법적 제한 우선.
- **G2-I12** 사건 개폐는 사건에, 조치는 응답 발생에 귀속 후보. 사건 종료가 다른 미해결 사건/외부 효과의 해결 뜻 아님.
- **G2-I13** P2 설정/실행, 미채택 workspace에 활성 전이 허용하지 않음. 외부 P1도 실제 실행 금지 유지.
- **G2-I14** 외부 viewer grant 발급·소비·폐기와 실제 세션 접근을 분리. owner/generation/purpose/expiry 정확 검증 및 단회 소비.
- **G2-I15** 보완 문제/질문의 OPEN/RESOLVED/SUPERSEDED는 정확 대상 버전·재검사/대체 근거에서 계산; 단순 SET 금지.
- **G2-I16** 동일 상태 축에 처리 단계와 값/관측/판정/유형을 혼합하지 않음. 후보 부재와 empty/0/false는 구별.

## 필드·값 검토

원본 155 프로필·404 원자값·70 LF는 기계 원장에 개별 매핑/타입·카디널리티/범위/미확인 사항을 보존했다. 독립 타입 변경은 승인 전 적용하지 않는다.

| 목록 필드 | 후보 방식 |
|---|---|
| LF.AVAILABILITY (수업 제공 가능 시간) | 전체 목록 후보 0..1, 값 VAL.WEEKLY_SLOT 0..n; 부재/빈 목록/명시 제거 구별. |
| LF.CONTACT_AVAILABILITY (연락 가능 시간) | 전체 목록 후보 0..1, 값 VAL.WEEKLY_SLOT 0..n; 부재/빈 목록/명시 제거 구별. |
| LF.SEARCH_KEYWORD (검색 키워드) | 전체 목록 후보 0..1, 값 V.L_SEARCH_KEYWORD 0..n; 부재/빈 목록/명시 제거 구별. |
| LF.TAG (레슨 태그) | 전체 목록 후보 0..1, 값 V.L_TAG 0..n; 부재/빈 목록/명시 제거 구별. |
| LF.INCLUDED_ITEMS (레슨 기본 포함 항목) | 전체 목록 후보 0..1, 값 V.L_INCLUDED_ITEMS 0..n; 부재/빈 목록/명시 제거 구별. |

## 검증 결과

| ID | 검증 | 결과 |
|---|---|---|
| S01 | 101 객체 원장 ID 1:1 매핑 | PASS |
| S02 | 21 문맥·19 관계 원장 전수 대응 | PASS |
| S03 | 155 프로필, 404 원자값, 70 LF 원본 ID 보존 | PASS |
| S04 | 통합 후보의 discriminator 역매핑 충돌 없음 | PASS |
| S05 | 모든 축 owner가 정확한 canonical ID | PASS |
| S06 | 모든 객체/문맥/관계의 상태 처리 분류 및 축 양방향 귀속 | PASS |
| S07 | 정의된 코드 집합·전이 endpoint 및 종료 상태 유효성 | PASS |
| S08 | 기존 축 23개의 ID/코드 손실 없음 | PASS |
| S09 | 미연결 전이가 있는 축의 HOLD 표시 | PASS |
| S10 | PV02 다섯 목록 필드 후보 및 부재 표현 | PASS |
| S11 | 외부·P2·미채택 범위 보류 유지 | PASS |
| S12 | INPUT_EDIT에 레슨 저장 전이 귀속 금지 | PASS |
| M01 | 신규 편집+임시저장에 확정 레슨 부재 | PASS |
| M02 | 초안 이탈·재접속은 편집 생명주기 전이 아님 | PASS |
| M03 | 기존 확정본과 열린 편집 동시 존재 | PASS |
| M04 | 기존 확정은 같은 레슨 ID, 새 불변 버전, 편집 종료 | PASS |
| M05 | 신규 최초 확정/기존 추가 확정 효과 구별 | PASS |
| M06 | 폐기는 기존 확정 레슨 불변 | PASS |
| M07 | 오래된 기준 버전 차단 | PASS |
| M08 | 다른 owner 편집 금지 | PASS |
| M09 | 미해결 명령에서 새 확정/폐기 보류 | PASS |
| M10 | 실패 주입시 확정 효과 원자 롤백 | PASS |
| M11 | 종료 편집 재저장 금지 | PASS |
| M12 | 부재·0·false·빈 목록·빈 문자열 구별 | PASS |
| M13 | 외부 효과 불명/부재 단독 재쓰기 금지 | PASS |
| M14 | 통합 discriminator 동시 존재/역매핑 보존 | PASS |
| M15 | 독립 승인 범위 및 권리/공개 유형 보존 | PASS |
| M16 | 계정 폐쇄/세션 차단/만료/세대 불일치 접근 금지 | PASS |
| M17 | 대표 편집 상황 48 조합 분류 | PASS |
| S13 | 모든 관계의 식별자와 정규 endpoint/discriminator 명시 | PASS |
| S14 | 정의된 모든 상태 코드에 의미·생성 조건·부재 규칙 명시 | PASS |
| S15 | 상태 축과 owner 양방향 연결 및 비활성 범위 | PASS |
| N01 | 결함 주입: 입력안 편집을 레슨 편집 축에 귀속하면 검출 | PASS |
| N02 | 결함 주입: NEW/EXISTING 역매핑 충돌 검출 | PASS |
| N03 | 결함 주입: 종료 상태에서 재진입 전이 검출 | PASS |

대표 편집 상황 48개: 후보 모델에서 허용 12개, 금지 36개. 단일 편집의 현재 시점 모델이고 이후 레슨 삭제·다른 편집·권리 정책은 포함하지 않는다.

## 보류/미완료

- **PV01 PARTIAL** — 레슨 편집/입력안 편집 분리 완료 후보. 입력안 SAVED 실제 동작과 원자 효과 미연결; R02/R03/IF-03/07 HOLD.
- **PV02 CANDIDATE** — 5개 목록 전체 후보 0..1 제안. 원본 cardinality와 정확 item selector 보존; 실제 입력안/외부 item mapping과 반영 계약 G4/R02 확인 필요.
- **PV03 HOLD** — P2 자동조회 3개·미채택 작업공간 1개 미연결 유지. 입력안 편집 SAVED 전이 추가 1개 미연결 발견.
- **PV04 DEFERRED_G4** — 대상 부재 5개/legacy state write 12개 원자 동작 단계 재결합. G1/G2 완료로 간주 금지.
- **PV05 PARTIAL** — 101 객체/21 문맥/19 관계 모든 행에 축 또는 불적용/보류 명시. 의미 전수 증명은 G3~G5/팀 IF 검증 필요.
- **G2-H06 HOLD** — 사건 상태의 귀속 변경 후보. 개별 조치 실행 수명, CTX.RESULT_CHECK/APPROVAL_REVOCATION 독립 생명주기 필요성 검증.
- **G2-H07 HOLD** — 실제 native ID/부모/계정/권한/상태 공식 근거 미확정. 외부 실행 및 P2 활성 금지.
- **G2-H08 HOLD** — 원자 동작, 적용 guard, 생성/삭제/복구/물리 보존 정책 및 모든 상태 조합의 실제 도달성 의미 검증 미완료.

G3/G4/G5 및 IF-01~08 협의 이후 의미 검증. R05 대리 ACK 없음. 팀 파일·제품 코드·기존 원장 ID·서비스 정책 변경하지 않음.

[기계 판독 원장](./term-state-normalization-g1-g2.json) · [기존 변경 계획](./agreement-and-validation.json) · [공통 통합 설계](./integrated-design.json)
