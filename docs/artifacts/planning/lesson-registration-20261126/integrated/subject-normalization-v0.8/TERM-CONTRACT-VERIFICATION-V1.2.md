# 용어 정규화 V1.2 — 계약·전이·검증 보고

기준 66227820dafc57d36eb4b8ea5bfd23acfeaeeb5a. **부분 검증 완료 / 최종 승인 불가**. 실제 외부 수행 및 기존 정본 변경 없음.

## 1. 상태 전이 후보
| 축/귀속 | 허용값 | 전이 동작·조건 |
|---|---|---|
| `ST.VISIT_LIFECYCLE` CTX.VISIT | OPEN, CLOSED | OPEN→CLOSED: ACT.CLOSE_VISIT (접속 종료 또는 만료 근거) |
| `ST.ACCOUNT_LIFECYCLE` OBJ.ACCOUNT | OPEN, DELETION_PENDING, CLOSED | OPEN→DELETION_PENDING: ACT.BEGIN_ACCOUNT_DELETION (정확 권리 요청 접수·삭제 제한 적용); DELETION_PENDING→OPEN: ACT.RESTORE_ACCOUNT_POLICY (삭제 요청 불인정/정당한 종료 처리 불성립 및 종료 효과 없음 확인); DELETION_PENDING→CLOSED: ACT.CLOSE_ACCOUNT (계정 관리 종료 확인; 실제 물리 삭제와 별도) |
| `ST.ACCOUNT_ACCESS_POLICY` OBJ.ACCOUNT | ENABLED, LOCKED | ENABLED→LOCKED: ACT.SET_ACCOUNT_LOCK (정당한 계정 접근 제한 근거); LOCKED→ENABLED: ACT.CLEAR_ACCOUNT_LOCK (제한 해제 권한과 근거; CLOSED 계정 접근 불허) |
| `ST.CREDENTIAL_BINDING` REL.PASSWORD_BINDING \| REL.PROVIDER_BINDING | BOUND, REVOKED | BOUND→REVOKED: ACT.REVOKE_CREDENTIAL_BINDING (철회/교체/무효 확인; 조건부 인증 방식) |
| `ST.AUTH_ATTEMPT_PHASE` CTX.AUTH_ATTEMPT \| CTX.EXTERNAL_AUTH | STARTED, CHALLENGE_REQUIRED, ENDED | STARTED→CHALLENGE_REQUIRED: ACT.MARK_AUTH_CHALLENGE (정확 challenge); CHALLENGE_REQUIRED→CHALLENGE_REQUIRED: ACT.MARK_AUTH_CHALLENGE (새 challenge); STARTED/CHALLENGE_REQUIRED→ENDED: ACT.END_AUTH_CONTEXT (정확 결과 기록) |
| `ST.SESSION_GRANT` CTX.SESSION \| CTX.EXTERNAL_SESSION | ISSUED, BLOCKED | ISSUED→BLOCKED: B.REVOKE_SESSION/B.BLOCK_EXTERNAL_SESSION (로그아웃/종료/철회/만료/권한 상실/오류로 접근 차단) |
| `ST.LESSON_MANAGEMENT` OBJ.LESSON | MANAGED, RETIRED | MANAGED→RETIRED: B.DELETE_LESSON (정확 레슨 내부 관리 종료 확정; 외부 삭제 아님) |
| `ST.EDIT_LIFECYCLE` OBJ.NEW_EDIT \| OBJ.EXISTING_EDIT \| OBJ.INPUT_EDIT | OPEN, SAVED, DISCARDED | OPEN→SAVED: B.SAVE_NEW/B.SAVE_EXISTING (정확 저장/입력안 반영 COMMITTED 근거); OPEN→DISCARDED: B.DISCARD_NEW/B.DISCARD_EXISTING/B.DISCARD_INPUT_EDIT (명시 폐기 및 미해결 저장 요청/효과 없음 확인) |
| `ST.MATERIAL_RETENTION` O.MATERIAL_* | RETAINED, REMOVED | RETAINED→REMOVED: ACT.REMOVE_MATERIAL (자료 제거 조건·관계·권리·보존 근거 해소 및 정확 제거 확인) |
| `ST.SELECTION_LIFECYCLE` CTX.SELECTION | OPEN, REMOVED | OPEN→REMOVED: ACT.REMOVE_SELECTION (수락 전) |
| `ST.COMMAND_COMMIT` CTX.INTERNAL_COMMAND + 정확 요청 정보 | RECEIVED, PROCESSING, COMMITTED, REJECTED, NO_COMMIT_PROVEN | RECEIVED→PROCESSING: ACT.START_INTERNAL_COMMAND (동일 키/owner/입력 검증 및 처리 시작); RECEIVED/PROCESSING→COMMITTED: B.SAVE_NEW/B.SAVE_EXISTING/B.CREATE_LINK/B.ACCEPT_EXECUTION (정확 내부 효과와 결과 원자적 확정); RECEIVED/PROCESSING→REJECTED: ACT.REJECT_INTERNAL_COMMAND (거절 및 미반영 확인); RECEIVED/PROCESSING→NO_COMMIT_PROVEN: ACT.FINALIZE_NO_COMMIT (미반영·지연 반영 불가 확인 및 동일 키 봉쇄) |
| `ST.WORK_LIFECYCLE` CTX.WORK_EXECUTION | ACCEPTED, RUNNING, FENCING, ENDED | ACCEPTED→RUNNING: ACT.START_WORK_EXECUTION (최신 gate 검사); ACCEPTED/RUNNING→FENCING: ACT.FENCE_WORK_EXECUTION (안전 차단); ACCEPTED/RUNNING→ENDED: ACT.END_WORK_EXECUTION (모든 목표 종료/정리 의무 인계); FENCING→ENDED: ACT.END_WORK_EXECUTION (새 접근 차단 및 결과 불명 보존) |
| `ST.WRITE_ATTEMPT_PHASE` CTX.WRITE_ATTEMPT | RESERVED, IN_FLIGHT, ENDED | RESERVED→IN_FLIGHT: ACT.DISPATCH_EXTERNAL_WRITE (실행 직전 정확 승인/세션/충돌/정책 검사 통과); RESERVED→ENDED: ACT.END_WRITE_ATTEMPT (전송 전 차단 또는 제한 확정); IN_FLIGHT→ENDED: ACT.END_WRITE_ATTEMPT (해당 시도 새 쓰기 종료; 실제 효과 판정 별도) |
| `ST.READ_REQUEST_PHASE` CTX.READ_REQUEST | PENDING, ENDED | PENDING→ENDED: ACT.END_READ_REQUEST (처리 종료) |
| `ST.RIGHT_REQUEST_PHASE` CTX.RIGHT_PROCESS | RECEIVED, VERIFYING, PROCESSING, CLOSED | RECEIVED→VERIFYING: ACT.START_RIGHT_VERIFICATION (자격/범위 검증 시작); VERIFYING→PROCESSING: ACT.START_RIGHT_PROCESSING (정확 본인/대리권 및 처리 범위 검증); VERIFYING→CLOSED: ACT.CLOSE_RIGHT_REQUEST (자격 불인정/범위 제한 등 결과 기록); PROCESSING→CLOSED: ACT.CLOSE_RIGHT_REQUEST (처리 종료 근거 및 범위별 결과 기록; 미해결 의무 은폐 금지) |
| `ST.INCIDENT_LIFECYCLE` CTX.OPS_INCIDENT_RESPONSE | OPEN, CLOSED | OPEN→CLOSED: ACT.CLOSE_OPS_INCIDENT (정확 기준 미달 사건의 조치·종료 근거 확인) |
| `ST.MONITOR_LIFECYCLE` CTX.MONITOR_RUN | DRAFT, RUNNING, BLOCKED, STOPPED | DRAFT→RUNNING: 미채택 (별도 채택·공개 조회 허용·조건 충족; 기본 범위 아님); RUNNING→BLOCKED: 미채택 (정책·권한·오류로 새 조회 차단); DRAFT/RUNNING/BLOCKED→STOPPED: 미채택 (설정 종료, 정리 의무 확인; 재개는 새 설정) |
| `ST.WORKSPACE_LIFECYCLE` OBJ.WORKSPACE | MANAGED, RETIRED | MANAGED→RETIRED: 미채택 (조건부 작업 공간 관리 종료) |
| `ST.PREP_PHASE` CTX.JOB_PREPARATION | UNPREPARED, PREPARING, ASSESSED | UNPREPARED→PREPARING: ACT.START_PREPARATION (정확 준비 세대 처리 시작); PREPARING→ASSESSED: ACT.COMPLETE_PREPARATION (정확 검사 결과 기록 완료; 실패/불명 판정도 별도 보존) |
| `ST.EXTRACTION_PHASE` CTX.EXTRACTION_RUN | RECEIVED, RUNNING, ENDED | RECEIVED→RUNNING: ACT.START_EXTRACTION (정확 요청 시작); RECEIVED/RUNNING→ENDED: ACT.END_EXTRACTION (정확 후보 집합 또는 실패 근거) |
| `ST.MATERIAL_RECEIVE_PHASE` CTX.MATERIAL_RECEIVE | RECEIVING, ENDED | RECEIVING→ENDED: ACT.END_MATERIAL_RECEIVE (정확 생성/미생성/불명 근거) |
| `ST.EXTERNAL_ACCESS_PHASE` CTX.EXTERNAL_ACCESS | HUMAN, VERIFYING, VERIFIED, BLOCKED | HUMAN→VERIFYING: ACT.BEGIN_EXTERNAL_ACCESS_VERIFY (직접 공식 인증 후 정확 문맥 검증 개시); VERIFYING→VERIFIED: ACT.VERIFY_EXTERNAL_ACCESS (owner/account/job/generation/scope/만료 검증); HUMAN/VERIFYING/VERIFIED→BLOCKED: ACT.BLOCK_EXTERNAL_ACCESS (종료·오류·권한 상실·불일치/만료로 접근 차단) |
| `ST.VIEWER_GRANT_LIFECYCLE` CTX.VIEWER_GRANT | ISSUED, CONSUMED, REVOKED | ISSUED→CONSUMED: ACT.CONSUME_VIEWER_GRANT (정확 owner·generation·purpose·expiry 검증 및 원자적 1회 소비); ISSUED→REVOKED: ACT.REVOKE_VIEWER_GRANT (미사용 증표 접근 무효화) |

### 결과값/판정 분리
| 원래 축 | 새 분류 | 의미 |
|---|---|---|
| `ST.KNOWLEDGE` | ASSESSMENT | 확인 기록 부재·진행·근거 부족·확인 결과의 인지 판정; 처리 세대 수명 분리 |
| `ST.TIME_VALIDITY` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.SESSION_ACCESS` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.CLEANUP_KNOWLEDGE` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EDIT_DIRTY` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.FIELD_PRESENCE` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.FIELD_EDIT_INTENT` | VALUE | 변경 요청 payload, 상태 및 동작 자체 아님 |
| `ST.FIELD_CHECK_RESULT` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VALUE_COMPLETENESS` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.SCOPED_MEMBERSHIP` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.RELATION_LIFECYCLE` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.MATERIAL_USE_PERMISSION` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VERSION_RELATION` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.PREPARATION` | ASSESSMENT | 기존 혼합 표시 호환 투영, 상태 정본 없음 |
| `ST.PREPARATION_BLOCKERS` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.TARGET_RESOLUTION` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.APPROVAL_APPLICABILITY` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EFFECT_ASSESSMENT` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.OBSERVATION_QUALITY` | ASSESSMENT | 실제 외부 상태와 조회/관측 품질 구별 |
| `ST.OBS_RECEIPT` | VALUE | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_REVIEW` | VALUE | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_PUBLICATION` | VALUE | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_RECRUITMENT` | VALUE | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.NATIVE_STATE_KNOWLEDGE` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.RECRUITMENT_GOAL_ASSESSMENT` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.JOB_RESULT_ASSESSMENT` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EFFECT_DISPUTE` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.ISSUE_RESOLUTION` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VALUE_DECISION` | VALUE | 사용/거절/보류 결정값. 미결정은 결정 부재 판정 |
| `ST.CONFLICT_CHOICE` | VALUE | 충돌 선택값; 저장값 선택은 저장 완료 아님 |
| `ST.RIGHT_RESULT_ASSESSMENT` | VALUE | 불변 결과 기록의 판정 결과값; 처리 단계 아님 |
| `ST.PREP_DISPOSITION` | VALUE | 정확 목표/영향 범위의 포함·보류·제외 결정값. 현재 처분은 결정에서 도출 |
| `ST.PREP_READINESS` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.ACCOUNT_MATCH` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.APPROVAL_WITHDRAWAL` | ASSESSMENT | 철회 사실의 현재 판정; 불변 승인 기록 직접 수정 금지 |
| `ST.WRITE_CLAIM` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EFFECT_WRITE_BLOCKERS` | ASSESSMENT | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |

## 2. 동작 후보 보완
기존 1,123 구체 계약의 타입·대상 후보·구성 경로·범위·오류 경계를 검토했다. 실제 권한/대상/전이 의미 검증 미완료. 신규 동작은 설계 후보이며 일부는 외부 공식 근거 차단.
| 신규 동작 | 주체·대상 | 조건 및 효과 |
|---|---|---|
| `ACT.OPEN_VISIT_CONTEXT` 접속 문맥을 개시한다 | SYS.CHAJAYOU → CTX.VISIT | 실제 접속 요청 귀속 확인 → OPEN 문맥 생성 |
| `ACT.OPEN_SIGNUP_CONTEXT` 가입 목적 인증 문맥을 개시한다 | SYS.CHAJAYOU → CTX.AUTH_ATTEMPT | 정확 가입 신청 정보/약관 결정/허용 인증 방식 → 새 인증 처리 세대 |
| `ACT.OPEN_RECOVERY_CONTEXT` 복구 인증 문맥을 개시한다 | SYS.CHAJAYOU → CTX.AUTH_ATTEMPT | 정확 복구 요청 및 공식 복구 경로 → 새 복구 세대 |
| `ACT.CREATE_JOB_INFO` 업무 정보를 생성한다 | SYS.CHAJAYOU → OBJ.JOB | 정확 선택 범위/소유자 → 새 업무 ID; 기존 재준비는 해당 업무 유지 |
| `ACT.START_PREPARATION` 업무 준비 세대를 개시한다 | SYS.CHAJAYOU → CTX.JOB_PREPARATION | 정확 업무/준비 세대/범위 → PREPARING |
| `ACT.COMPLETE_PREPARATION` 업무 준비 검사를 종료한다 | SYS.CHAJAYOU → CTX.JOB_PREPARATION | 필요 검사 결과 기록 → ASSESSED; READY 별도 판정 |
| `ACT.OBSERVE_EXTERNAL_AUTH` 외부 인증 결과를 관측한다 | SYS.CHAJAYOU → CTX.EXTERNAL_AUTH | 공식 결과 관측 허용; 실제 접근 미승인 → 정확 인증 결과값/근거 |
| `ACT.RECORD_AUTH_EVIDENCE` 인증 관측 근거를 기록한다 | SYS.CHAJAYOU → OBJ.EVIDENCE | 정확 결과와 문맥/비밀 제외 → 최소 불변 근거 |
| `ACT.VERIFY_EXTERNAL_ACCESS` 업무 한정 외부 접근 조건을 검증한다 | SYS.CHAJAYOU → CTX.EXTERNAL_ACCESS | owner/account/job/generation/expiry/scope 일치 및 공식 허용 → 검증 결과; 불명 차단 |
| `ACT.RESERVE_EFFECT` 정확 효과 영역을 예약한다 | SYS.CHAJAYOU → CTX.EFFECT_SCOPE | 수락·최신 권한/정책·멱등/겹침·불명/분쟁 검사 → 새 쓰기 시도 RESERVED; actual 차단 |
| `ACT.RECORD_ATTEMPT_EVIDENCE` 쓰기 시도 근거를 기록한다 | SYS.CHAJAYOU → CTX.WRITE_ATTEMPT | 정확 시도/상관키/비밀 제외 → 최소 근거; 실제 쓰기 아님 |
| `ACT.DISPATCH_EXTERNAL_WRITE` 승인된 외부 쓰기 요청을 전송한다 | SYS.CHAJAYOU → CTX.WRITE_ATTEMPT | 모든 실제 권한·공식 지원·정확 효과·최신 승인/세션/claim 검증 → IN_FLIGHT; 현재 actual 차단 |
| `ACT.END_WRITE_ATTEMPT` 쓰기 시도를 종료한다 | SYS.CHAJAYOU → CTX.WRITE_ATTEMPT | 새 전송 차단 및 해당 시도 처리 종료 → ENDED; 외부 효과 판정 별도 |
| `ACT.REQUEST_EXTERNAL_READ` 정확 외부 조회 요청을 전송한다 | SYS.CHAJAYOU → CTX.READ_REQUEST | 정확 대상·조회 목적·공식 허용·필요 인증·읽기 범위 → PENDING; actual 차단 |
| `ACT.RETURN_EXTERNAL_READ_RESPONSE` 외부 조회 응답을 반환한다 | SYS.EXTERNAL_PLATFORM → CTX.READ_REQUEST | 정확 외부 시스템 및 요청 상관키; 외부 동작 가정 후보 → 공식 응답값; 내부 독립 관측과 구별 |
| `ACT.RECORD_READ_OBSERVATION` 외부 조회 관측 근거를 기록한다 | SYS.CHAJAYOU → OBJ.OBSERVATION | 정확 target/차원/응답/시각/근거 → 새 불변 관측 기록; 미확인/미적용 구분 |
| `ACT.END_READ_REQUEST` 외부 조회 문맥을 종료한다 | SYS.CHAJAYOU → CTX.READ_REQUEST | 정확 조회 요청의 처리 종료 → ENDED; 조회 확보 결과 별도 |
| `ACT.END_WORK_EXECUTION` 업무 실행 문맥을 종료한다 | SYS.CHAJAYOU → CTX.WORK_EXECUTION | 모든 목표의 종료와 새 접근 차단·정리 의무 인계 → ENDED; 실제 등록 성공 아님 |
| `ACT.BUILD_GOAL_RESULT` 목표별 결과를 구성한다 | SYS.CHAJAYOU → OBJ.JOB_RESULT | 정확 목표·효과/조회/안내 근거 → 불변 업무 결과 근거 |
| `ACT.INVESTIGATE_INCIDENT` 운영 사건을 조사한다 | S.HUMAN → OBJ.OPS_INCIDENT | 정확 운영 역할/범위 및 최소 근거 → 조사 근거; 사용자 승인 대행 아님 |
| `ACT.REMEDIATE_INCIDENT` 허용된 운영 조치를 수행한다 | S.HUMAN → OBJ.OPS_INCIDENT | 정확 운영 권한·안전 범위 → 조치 결과; 외부 효과 성공 임의 판정 금지 |
| `ACT.RECORD_INCIDENT_ACTION` 운영 조치 근거를 기록한다 | SYS.CHAJAYOU → OBJ.OPS_RESPONSE | 정확 실제 수행자/사건/조치 결과 → 불변 대응 근거 |
| `ACT.DELIVER_OPS_NOTICE` 기준 미달 정보를 운영 담당자에게 전달한다 | SYS.CHAJAYOU → OBJ.OPS_INCIDENT | OB-06/07 안전 사건 또는 확정 기준 미달; 최소 정보/권한 있는 수신자 → 전달 결과 확인; 강사 대기 강제 없음 |
| `ACT.RECORD_OPS_NOTICE_RESULT` 운영 알림 전달 결과를 기록한다 | SYS.CHAJAYOU → OBJ.OPS_NOTICE_DELIVERY | 정확 incident/수신자/전달 시도 → DELIVERED/FAILED/UNKNOWN 근거 |
| `ACT.CREATE_ACCOUNT_LINK` 외부 계정 관리 관계를 생성한다 | SYS.CHAJAYOU → REL.ACCOUNT_LINK | 정확 요청/owner/공식 외부 계정 identity/활성 연결 충돌 검사 → 관계 생성; 장기 세션 부여 아님; 실제 근거 차단 |
| `ACT.REMOVE_ACCOUNT_LINK` 외부 계정 관리 관계를 해제한다 | SYS.CHAJAYOU → REL.ACCOUNT_LINK | 정확 본인 연결·진행 영향/권한 검사 → 내부 관계 해제; 외부 삭제 아님 |
| `ACT.START_WORK_EXECUTION` 수락 업무의 실행을 시작한다 | SYS.CHAJAYOU → CTX.WORK_EXECUTION | 정확 수락 기록 및 최신 gate 검사 → RUNNING |
| `ACT.FENCE_WORK_EXECUTION` 업무의 새 실행을 안전 차단한다 | SYS.CHAJAYOU → CTX.WORK_EXECUTION | 오류·권한 상실·정책 불명 등 안전 조건 → FENCING; 일반 취소/원복 아님 |
| `ACT.START_INTERNAL_COMMAND` 수신된 내부 명령을 처리하기 시작한다 | SYS.CHAJAYOU → CTX.INTERNAL_COMMAND | 동일 owner/키/payload와 대상 검사 → PROCESSING |
| `ACT.FINALIZE_NO_COMMIT` 내부 미반영을 확정한다 | SYS.CHAJAYOU → CTX.INTERNAL_COMMAND | 미반영 및 지연 반영 불가 근거; 키 봉쇄 → NO_COMMIT_PROVEN |
| `ACT.REJECT_INTERNAL_COMMAND` 내부 명령을 거절한다 | SYS.CHAJAYOU → CTX.INTERNAL_COMMAND | 정확 거절 사유 및 미반영 확인 → REJECTED |
| `ACT.APPLY_APPROVAL_WITHDRAWAL` 승인 철회 사실을 반영한다 | SYS.CHAJAYOU → OBJ.EXEC_APPROVAL | 정확 본인 승인 및 미수락 확인 → 불변 철회 근거; 승인 원기록 불변 |
| `ACT.OPEN_RESULT_CHECK` 동일 요청 결과 확인 문맥을 개시한다 | SYS.CHAJAYOU → CTX.RESULT_CHECK | 정확 요청/대상/키 및 소유자 → 새 확인 세대 |
| `ACT.END_RESULT_CHECK` 결과 확인 문맥을 종료한다 | SYS.CHAJAYOU → CTX.RESULT_CHECK | 정확 결과 근거 또는 불충분 기록 → 확인 완료/불명 판정 |
| `ACT.ISSUE_VIEWER_GRANT` 일회 뷰어 접근 증표를 발급한다 | SYS.CHAJAYOU → CTX.VIEWER_GRANT | owner/job/generation/purpose/expiry 검증 → ISSUED, 메모리 전달 |
| `ACT.CONSUME_VIEWER_GRANT` 일회 뷰어 접근 증표를 소비한다 | SYS.CHAJAYOU → CTX.VIEWER_GRANT | 정확 owner/generation/purpose/expiry, 원자적 1회 소비 → CONSUMED; URL/로그 노출 없음 |
| `ACT.REVOKE_VIEWER_GRANT` 일회 뷰어 접근 증표를 무효화한다 | SYS.CHAJAYOU → CTX.VIEWER_GRANT | 종료·만료·철회·세대 변경 → REVOKED |
| `ACT.START_EXTRACTION` 자료 추출 문맥을 개시한다 | SYS.CHAJAYOU → CTX.EXTRACTION_RUN | 정확 자료/편집 revision/요청 → RUNNING |
| `ACT.END_EXTRACTION` 자료 추출 문맥을 종료한다 | SYS.CHAJAYOU → CTX.EXTRACTION_RUN | 정확 후보 집합 또는 실패 근거 → ENDED; 결과값 별도 |
| `ACT.START_MATERIAL_RECEIVE` 자료 수신 문맥을 개시한다 | SYS.CHAJAYOU → CTX.MATERIAL_RECEIVE | 정확 owner/자료 제공 payload → RECEIVING |
| `ACT.END_MATERIAL_RECEIVE` 자료 수신 문맥을 종료한다 | SYS.CHAJAYOU → CTX.MATERIAL_RECEIVE | 정확 자료 생성 또는 미생성/불명 근거 → ENDED; 수신 결과 별도 |
| `ACT.CLOSE_VISIT` 접속 문맥을 종료한다 | SYS.CHAJAYOU → CTX.VISIT | 종료/만료 확인 → CLOSED; 로그아웃 또는 수락 업무 취소와 별개 |
| `ACT.BEGIN_ACCOUNT_DELETION` 계정 관리 종료 처리를 개시한다 | SYS.CHAJAYOU → OBJ.ACCOUNT | 정확 개인정보 권리 요청 및 제한/진행 영향 검사 → DELETION_PENDING |
| `ACT.CLOSE_ACCOUNT` 계정 관리를 종료한다 | SYS.CHAJAYOU → OBJ.ACCOUNT | 정확 처리 완료 근거 및 보존/정리 조건 → CLOSED; 물리 삭제와 구별 |
| `ACT.RESTORE_ACCOUNT_POLICY` 미성립한 계정 종료 처리를 해제한다 | SYS.CHAJAYOU → OBJ.ACCOUNT | 정확 거절/미성립 및 종료 효과 없음 → OPEN |
| `ACT.SET_ACCOUNT_LOCK` 계정 자체 접근 제한을 설정한다 | SYS.CHAJAYOU → OBJ.ACCOUNT | 정당 제한 근거 및 적용 권한 → LOCKED |
| `ACT.CLEAR_ACCOUNT_LOCK` 계정 자체 접근 제한을 해제한다 | SYS.CHAJAYOU → OBJ.ACCOUNT | 해제 권한/근거; CLOSED 계정 허용 금지 → ENABLED |
| `ACT.REVOKE_CREDENTIAL_BINDING` 인증 수단 연결을 철회한다 | SYS.CHAJAYOU → REL.PASSWORD_BINDING, REL.PROVIDER_BINDING | 채택 방식 및 정확 연결/교체/철회 근거 → REVOKED |
| `ACT.MARK_AUTH_CHALLENGE` 추가 인증 필요를 기록한다 | SYS.CHAJAYOU → CTX.AUTH_ATTEMPT, CTX.EXTERNAL_AUTH | 공식 정확 challenge/시도 → CHALLENGE_REQUIRED |
| `ACT.END_AUTH_CONTEXT` 인증 처리 문맥을 종료한다 | SYS.CHAJAYOU → CTX.AUTH_ATTEMPT, CTX.EXTERNAL_AUTH | 정확 성공/거절/취소/만료 근거 → ENDED; 결과값 별도 |
| `ACT.REMOVE_MATERIAL` 자료 관리를 종료한다 | SYS.CHAJAYOU → OBJ.MATERIAL_* | 정확 자료 및 참조/권리/보존 조건 해소 → REMOVED; 물리 폐기 확인 별도 |
| `ACT.REMOVE_SELECTION` 수락 전 선택 문맥을 제거한다 | SYS.CHAJAYOU → CTX.SELECTION | 정확 선택 및 미수락 확인 → REMOVED |
| `ACT.CLOSE_RIGHT_REQUEST` 권리 요청 처리를 종료한다 | SYS.CHAJAYOU → CTX.RIGHT_PROCESS | 범위별 결과 및 제한/남은 의무 근거 → CLOSED |
| `ACT.START_RIGHT_VERIFICATION` 권리 요청의 자격 검증을 시작한다 | SYS.CHAJAYOU → CTX.RIGHT_PROCESS | 정확 요청/권리자/범위 → VERIFYING |
| `ACT.START_RIGHT_PROCESSING` 권리 요청 처리를 시작한다 | SYS.CHAJAYOU → CTX.RIGHT_PROCESS | 본인/대리권 및 범위 확인 → PROCESSING |
| `ACT.CLOSE_OPS_INCIDENT` 운영 사건 대응을 종료한다 | SYS.CHAJAYOU → CTX.OPS_INCIDENT_RESPONSE | 정확 조사/조치 및 종료 근거 → CLOSED |
| `ACT.BEGIN_EXTERNAL_ACCESS_VERIFY` 외부 접근 문맥 검증을 시작한다 | SYS.CHAJAYOU → CTX.EXTERNAL_ACCESS | 공식 직접 인증 후 정확 문맥 → VERIFYING |
| `ACT.BLOCK_EXTERNAL_ACCESS` 외부 접근 문맥을 차단한다 | SYS.CHAJAYOU → CTX.EXTERNAL_ACCESS | 종료/오류/불일치/철회/만료 → BLOCKED; 자원 폐기 별도 |

## 3. 참조 경로와 오류 검증 명세
| 경로 | 기대 결과 |
|---|---|
| P01 신규 레슨 저장 | 신규 레슨 ID 및 revision 1 생성; 편집 SAVED |
| P02 기존 레슨 수정·저장 | 동일 레슨 ID, 기준 버전 검사, 새 revision; 미저장 값과 분리 |
| P03 저장 결과 불명 | 동일 키 확인; 새 저장 금지; 미반영 확정 후만 새 요청 |
| P04 저장 미반영 확인 후 재요청 | 지연 반영 불가 및 정확 기준 버전 검사 |
| P05 자료 수신·사용 | 자료 생성/첨부/추출 별도; 수신 실패·불명 구별; 실제 변형 N.B.RECEIVE_MATERIAL 등 연결 필요 |
| P06 준비·보완 | 정확 값·부모·규칙 검사, 준비 완료≠충족 |
| P07 외부 직접 인증 | 외부 비밀 미수집, 정확 계정·owner/job/generation/expiry; 실제 허용 차단 |
| P08 승인 및 수락 | 정보/실행 승인 분리, 요청별 수락 및 목표별 값 고정 |
| P09 정확 외部 쓰기와 확인 | actual 차단; 독립 관측이 있어야 실제 효과 확인 |
| P10 효과 불명 및 안전 차단 | 불명 영역 새 쓰기 금지; 독립 재조회, 다른 독립 목표에 영향 금지 |
| P11 외부 접근 정리 | 차단·폐기 각각 확인; 폐기 불명 접근 차단 유지 |
| P12 외부 계정 관리 연결 | 내부 관리 관계만; 외부 계정/권한 확인 필요 |
| P13 권리 요청 | 본인/대리권 및 범위별 결과; 미해결 의무 보존 |
| P14 운영 기준 미달 | 알림 실패·불명 보존; 강사 강제 대기/승인 대행 금지 |
| P15 뷰어 접근 | owner/generation/expiry/일회용; URL·로그 금지 |
| P16 공고 갱신 | 동일 기존 공고의 허용된 BUMP/EXTEND; 신규 등록·유료 갱신 아님; actual 차단 |

참조 경로는 action ID 존재 여부만 확인. 실제 의미·실행 도달 시험 아님.

## 4. 18개 기준 검증 결과
| 기준 | 판정 | 확보 근거 | 남은 검증 |
|---|---|---|---|
| V01 개념 독립성 | PARTIAL | 155개 주 분류·60개 축 분류; 인증/조회 처리와 결과 분리 추가 | 전체 의미 중복·복합 표현 재검증 |
| V02 최소 의미 단위 | PARTIAL | 9개 복합 동작 분리 후보 및 11개 유형화 제안 | 새 후보의 원자성 및 기존 변형 재바인딩 미완료 |
| V03 식별 가능성 | PARTIAL | 정확 대상 선택자/부모/세대 및 외부 안정 참조 계약 | 25개 native identity/반복 구분값 공식 근거 |
| V04 구성 완전성 | PARTIAL | 155개 정의·2,185 슬롯 추적·404 값 검증 조건·추가 복합값 | 정확 길이/외부 규격/필드 필수조건 및 polymorphic 슬롯의 실제 허용 집합 |
| V05 관계 정합성 | PARTIAL | 19개 관계 허용 타입/카디널리티 후보 | 정확 subtype 쌍·공유/권리/외부 관계 검증 |
| V06 생명주기 완전성 | PARTIAL | 상태 수명 및 종료 조건 후보, 상태/결과 분리 | 생성/정리/삭제·보존 및 모든 동작 연계 |
| V07 주체 권한 | BLOCKED | 주체 및 권한 바인딩 규칙, 외부 actual 차단 | 정확 개별 행위 권한 selector 및 공식 허용 |
| V08 동작 독립성 | PARTIAL | 228개 동작/1123 계약 검토, 복합 동작 분리 후보 | 실제 효과·입력/결과 역할 및 신규 후보의 독립 계약 |
| V09 대상 집합 폐쇄성 | PARTIAL | 구체 변형·타입 연결, 검사 슬롯/대상 추가 | 대상/근거/입력 역할 전수 확정, 정확 허용 조합 검증 |
| V10 상태 전이 | PARTIAL | 23개 상태 축의 전이 코드/도달 가능성 구조 검사 | 동작 전이의 실제 적용/정확 guard·동시성 검증 |
| V11 오류 완전성 | PARTIAL | 실패/불명/미발생/부분/권한/정리 경계 및 경로 참조 | 계약별 오류 전수 분기 및 효과 검증 |
| V12 도달 가능성 | PARTIAL | 상태 코드 그래프 및 16개 경로의 ID 확인 | 서비스 전체 객체/동작 그래프 및 실제 조건 도달 검증 |
| V13 행동 연결 | PARTIAL | 원래 계약·필드 경로 추적 및 주요 요청/수락/실행 연결 | 신규/기존 행동의 정확 입출력 상관키 및 전체 체인 검증 |
| V14 기획 추적성 | PARTIAL | 34 피처·330 행동 후보·44 업무·42 스토리 노드 추적 | 258 이전 계약 개별 의미 대조 및 전수 행동 동등성 |
| V15 서비스 범위 | PARTIAL | 승인 scope 8영역/44 업무 정본, 외부 계정 연결·직접 보고·운영 전달 정정 | 모든 동작 scope 판정/실제 플랫폼 허용·완료 근거 |
| V16 최소성 | PARTIAL | 31개 직접 생성/소비 없음 처분, 25 외부 참조 별도 저장 금지 | 독립 기록 보유 필요성/보존 기간 및 모든 개념 최소성 증명 |
| V17 의미 보존 | PARTIAL | 341 원래 객체·2185 슬롯·1124 동작 ID 추적, source diff 무변경/삭제 확인 | 통합/분리된 동작 효과·상태·제약의 의미 손실 검사 |
| V18 재현성 | PARTIAL | source hash·후보 원장·구조 검증 결과·미결 근거 기록 | 실행 가능한 독립 재현 검사기 및 전체 의미 검증 근거 |

## 5. 구조 검사
| 항목 | 결과 |
|---|---|
| source_action_contracts | 1123 |
| new_action_candidates | 58 |
| split_actions | 9 |
| unknown_transition_actions | 0 |
| bad_transitions | 0 |
| unreachable_state_codes | 0 |
| unbound_active_transitions | 0 |
| unbound_conditional_transitions | 4 |
| state_axes | 23 |
| other_axes | 37 |
| unknown_path_refs | 0 |
| reference_paths | 16 |
| test_specs | 18 |
| executed_runtime_tests | 0 |
| actual_external_execution | 0 |

### 계약별 위험 표지
| 표지 | 수 |
|---|---:|
| SPLIT_ACTION_CANDIDATE_NOT_REBOUND | 9 |
| TARGET_VS_CONTEXT_ROLE_UNCONFIRMED | 55 |
| LEGACY_WRITE_REQUIRES_TRANSITION_OR_VALUE_REBIND | 12 |
| TARGET_MISSING | 5 |
| OFFICIAL_EXTERNAL_EVIDENCE_REQUIRED | 98 |
| EXCLUDED_FROM_BASE | 27 |
| DIRECT_PROJECTION_WRITE_REVIEW | 6 |
| EXTERNAL_COMPOUND_BLOCKED | 3 |
| SOURCE_BINDING_PENDING | 320 |
| ABSENCE_OPERAND_CHANGE_REQUIRED | 70 |

## 6. 남은 검토
- 정확 대상 역할·권한·guard 및 오류 효과의 1,123 계약별 독립 의미 확정 미완료. 신규 동작 58개 내외는 필요 경로 보완 후보이며 실제 정본 승인 아님.
- V1.2 정의·관계 및 상태 코드 제안의 정합성 구조 검사와 참조 경로 ID 검사 수행. 참조 경로는 입출력/guard의 실제 검증 또는 실행 시험 아님.
- 기존 원장에 없는 입력안 저장 동작/자료 삭제·권리 처리/운영 전달/외부 쓰기 등의 정확 계약을 추가 검증해야 함. 사용자·시스템·외부 역할 경계 보존.
- 공식 외부 identity/규격/실행 허용/완료 근거 부족. 실제 외부 실행 0. 인증 공급자·보존 기간·품질 수치/채널 미결.
- 사용자 스토리 재작성 및 DB/API/정본 병합 미수행. G5 승인 차단.
