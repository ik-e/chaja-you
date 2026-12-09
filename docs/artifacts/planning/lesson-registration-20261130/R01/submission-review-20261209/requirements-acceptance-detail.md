# 요구사항·수용 조건 상세

[기획서](./01-planning.md) 별첨. 12/3 공식 제출본의 48개 사용자 스토리와 수용 조건은 [원본](https://github.com/ik-e/chaja-you/blob/78606dca8e7798318b9d1b0346b2c42962d7cc9d/docs/step1/submission-rb03/기획서_제출본.md)의 「사용자 스토리 및 수용 기준」에 있다. 이전 US/API 번호, 9테이블, 일반 멱등키·revision 조건은 현행 계약으로 자동 승계하지 않는다.

## 1. 현행 요청의 목적과 확인 기준

[입출력 원본](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json)의 Q01–Q39 목적·의미 출력과 [writer 원본](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json)에 직접 명시된 request_definitions를 표시한다. 의미 계약의 확인 기준이며 공개 HTTP 성공 응답 또는 시험 통과가 아니다. writer 항목이 없는 일반 읽기에 새 기록을 요구하지 않는다.

| 요청 | 이름 | 목적 | 의미 출력 | 관련 writer 정의 |
| --- | --- | --- | --- | --- |
| Q01 | Google 로그인 | 검증된 Google 식별자에 대응하는 내부 계정 로그인 | SubjectContext, OnboardingRequired | CREATE_ACCOUNT |
| Q02 | 최초 이용 결정(동의/거절) | 정확한 결정 반영 | OnboardingDecision, SubjectContext? | CREATE_ACCOUNT |
| Q03 | Google 재인증 | 현재 사용자와 같은 주체 확인 | SubjectContext | 해당 전용 writer 항목 없음 |
| Q04 | 로그아웃 | 지정 현재 로그인 이용 종료 | SessionEnded | 해당 전용 writer 항목 없음 |
| Q05 | 자신의 계정/설정/연결 조회 | 정확한 본인 계정·설정·외부 연결 정보 | AccountView | 해당 전용 writer 항목 없음 |
| Q06 | 설정 수정 | 요청한 설정 값 반영 | AccountView | 해당 전용 writer 항목 없음 |
| Q07 | 외부 계정 연결 | 검증된 정확 외부 계정과 관리 연결 | AccountView, AccessEvaluation | CONNECT_PLATFORM |
| Q08 | 외부 계정 연결 해제 | 지정 연결 및 관련 승인·접근 종료 | AccountView, Impact | DISCONNECT_PLATFORM, TERMINATE_AUTHORITY, CONFIRM_AUTH_DISPOSAL |
| Q09 | 계정 삭제 | 본인 계정 이용 종료 및 필요한 정리 | AccountView, Impact | RETIRE_ACCOUNT, TERMINATE_AUTHORITY, EVALUATE_MATERIAL_CLEANUP, CONFIRM_AUTH_DISPOSAL |
| Q10 | 신규 레슨 임시저장 | 정확 신규 레슨 편집본 저장 | SaveEnd | SAVE_LESSON |
| Q11 | 신규 레슨 확정 저장 | 요청한 내용의 최신본 확정 | SaveEnd | SAVE_LESSON |
| Q12 | 레슨 목록 조회 | 본인 관리 레슨 목록 | LessonList | 해당 전용 writer 항목 없음 |
| Q13 | 레슨 저장본 조회 | 정확 레슨 및 편집/최신/반영본 정보 | LessonData | 해당 전용 writer 항목 없음 |
| Q14 | 기존 편집본 저장 | 서버 접수 순서의 정확 편집본 저장 | SaveEnd | SAVE_LESSON, EVALUATE_MATERIAL_CLEANUP |
| Q15 | 기존 레슨 최신본 확정 | 지정 변경 정보 최신본으로 확정 | SaveEnd | SAVE_LESSON, EVALUATE_MATERIAL_CLEANUP |
| Q16 | 외부 등록물 연결 | 정확 레슨과 검증된 외부 대상 연결 | TargetRef, ReflectionResult | LINK_EXTERNAL |
| Q17 | 외부 등록물 연결 해제 | 지정 관리 관계 종료 | BindingEnd | UNLINK_EXTERNAL |
| Q18 | 외부 등록물 재연결 | 새 정확 관계 연결 | TargetRef, ReflectionResult | LINK_EXTERNAL, UNLINK_EXTERNAL |
| Q19 | 편집본 삭제 | 정확 편집본 제거 | DraftDeleteEnd | DELETE_DRAFT, EVALUATE_MATERIAL_CLEANUP |
| Q20 | 레슨 삭제 | 정확 레슨 관리 종료와 필요한 정리 | Impact | RETIRE_LESSON, EVALUATE_MATERIAL_CLEANUP |
| Q21 | 다른 레슨/외부 정보 가져오기 | 정확 출처·범위의 가져온 정보 제공 | ImportCandidate | 해당 전용 writer 항목 없음 |
| Q22 | 외부 인증 | 정확 외부 계정의 허용 인증 상태 확보 | AccessRef, RuntimeContext | RESTORE_AUTH |
| Q23 | 외부 인증/접근/보존 종료 | 정확 접근 종료와 필요한 실제 폐기 | Impact | TERMINATE_AUTHORITY, CONFIRM_AUTH_DISPOSAL |
| Q24 | 외부 접근 권한 결정 | 정확 권한 승인 또는 거절의 수락 | GrantDecision | ACCEPT_AUTH_DECISION |
| Q25 | 인증 정보 보존 권한 결정 | 정확 보존 위치·목적·기간에 대한 결정 | GrantDecision | ACCEPT_AUTH_DECISION, CONFIRM_AUTH_PRESERVATION |
| Q26 | 인증 정보 전달 권한 결정 | 정확 출발/수신 환경·목적·업무 범위 결정 | GrantDecision | ACCEPT_AUTH_DECISION, TRANSFER_AUTH, CONFIRM_TRANSFER_CLEANUP |
| Q27 | 외부 변경 권한 결정 | 정확 대상·값·효과·범위에 대한 승인/거절 수락 | GrantDecision | ACCEPT_AUTH_DECISION |
| Q28 | 외부 업무 정보 준비 | 정확 목표의 검증된 적용 정보·영향·필요 권한 제시 | PreparationContinuation | PREPARE |
| Q29 | 외부 업무 정보 재준비 | 보완·변경된 조건으로 새 정확 준비 결과 | PreparationContinuation | PREPARE |
| Q30 | 플랫폼 지원/조건 조회 | 정확 확인된 지원 범위·조건 제공 | SupportInfo | 해당 전용 writer 항목 없음 |
| Q31 | 외부 대상 목록/상세/상태 조회 | 정확 계정·대상·범위의 확인된 정보 | Observation, QueryResult | 해당 전용 writer 항목 없음 |
| Q32 | 외부 변경 결과 확인 | 정확 기존 목표의 실제 효과 확인 | EffectVerdict, ReflectionResult? | LINK_EXTERNAL, VERIFY_EXTERNAL, REFLECT_EXTERNAL |
| Q33 | 외부 관리 대상 생성 | 승인된 대상·정확 내용·목표의 생성 | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | LINK_EXTERNAL, ACCEPT_EXTERNAL, EXECUTE_EXTERNAL, REFLECT_EXTERNAL, RESTORE_AUTH |
| Q34 | 외부 정보/상태 수정 | 승인된 정확 항목·상태 변경 | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | ACCEPT_EXTERNAL, EXECUTE_EXTERNAL, REFLECT_EXTERNAL, RESTORE_AUTH |
| Q35 | 외부 관리 대상 삭제 | 승인된 정확 대상 삭제 | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | ACCEPT_EXTERNAL, EXECUTE_EXTERNAL, REFLECT_EXTERNAL, RESTORE_AUTH |
| Q36 | 현재 처리 과정/기존 요청 결과 조회 | 정확 현재 요청의 진행 및 확인된 결과 제공 | ProgressView | 해당 전용 writer 항목 없음 |
| Q37 | 오류 대응 안내 조회 | 확인된 문제·영향·가능 대응 제공 | Impact, AllowedResponse | 해당 전용 writer 항목 없음 |
| Q38 | 후속 동작 전달 | 대응 대상에 필요한 유효한 새 요청 처리 | CommandDecision, RoutedResult | 해당 전용 writer 항목 없음 |
| Q39 | 의견 전달 | 정확 사용자 의견 접수 | FeedbackReceipt | 해당 전용 writer 항목 없음 |

## 2. 기록·변경의 수용 조건

하나의 요청에 여러 writer가 관련될 수 있으며 모두 항상 실행한다는 뜻은 아니다. 정확 분기·근거·수락 조건은 원본을 따른다.

| 작업 정의 | 관련 요청 | 기존 guard 원문 | 종료 타입 |
| --- | --- | --- | --- |
| SAVE_LESSON | Q10, Q11, Q14, Q15 | REQUEST exact lesson UUID, specified DRAFT/LATEST; same owner; CREATE existing same current values no change, different/current retired conflict, explicit UPDATE only; no implicit resurrection. Ordered admission, mutation and required facts atomic. | SaveEnd |
| DELETE_DRAFT | Q19 | Active exact lesson lock; when another copy remains remove only DRAFT; if DRAFT is last preserve it and set retired_at once. Before retirement check actual protected refs and necessary impact; no external deletion. Repeated deletion reports current exact fact without resurrecting. | DraftDeleteEnd |
| LINK_EXTERNAL | Q16, Q18, Q33, Q32 | Exact verified current external identity, allowed relationship and owner, requested or confirmed creation source; no implicit cross-owner link; retain other copies. | BindingEnd |
| UNLINK_EXTERNAL | Q17, Q18 | Exact binding anchor and current impact. Remove only specified relation; if explicit removal would eliminate last APPLIED and there are no other copies, preserve historical APPLIED and retire lesson after guard. Q18 re-link atomic replacement is not transient empty/delete; external target not deleted. | BindingEnd |
| CONNECT_PLATFORM | Q07 | Exact current verified account and owner connection ref, supported relationship; no authentication or retention inferred from link. | ConnectionEnd |
| DISCONNECT_PLATFORM | Q08 | Exact connection record and scope, revoke access before cleanup, preserve other connections, disposal only with exact evidence. | ConnectionEnd |
| RETIRE_LESSON | Q20 | Exact owner and current impact/refs, retire once, preserve copies and outstanding evidence; block new ordinary writes, no automatic external deletion. | RetireLessonEnd |
| RETIRE_ACCOUNT | Q09 | Same verified subject, current impact/reauth, exact dependent lessons and accepted work; logical block vs actual resource disposal separated. | RetireAccountEnd |
| ACCEPT_AUTH_DECISION | Q24, Q25, Q26, Q27 | Exact condition and decision record; verify owner, current scope/time/authority. Q26 contract retained but implementation deferred. Decision is not actual access/storage/transfer. Q27 approval record is not sufficient alone; actual accepted decision END must exist before acceptance. It remains separate from auth access/retention. Do not duplicate reviewed values. | AuthDecisionEnd |
| TERMINATE_AUTHORITY | Q23, Q08, Q09 | Exact scope and decision refs; block new use immediately; actual resource cleanup independently verified. | AuthTerminationEnd |
| CONFIRM_AUTH_PRESERVATION | Q25 | RETAIN APPROVE exact owner/connection/account/scope/current validity; reserve opaque resource ref, save encrypted state, verify actual result, publish exact private collection ref only on committed authority; failure cleanup without active ref. | PreserveAuthEnd |
| EVALUATE_MATERIAL_CLEANUP | Q19, Q20, Q09, Q14, Q15 | Exact lesson/material, all protected references resolved. Do not require actual disposal for logical deletion; eligibility and actual deletion separate. | CleanupEvaluationEnd |
| CONFIRM_AUTH_DISPOSAL | Q23, Q08, Q09 | Prior exact disconnect/termination END, exact connection and cleanup set; actual evidence. PENDING/UNKNOWN remain nonconfirmed. | ConfirmDisposalEnd |
| CREATE_ACCOUNT | Q01, Q02 | Verified provider subject; success account row and necessary record in same internal transaction; account_id FK cannot exist before account; preaccount failures stay in temporary auth context/nonsecret diagnostics, not fabricated rows. | CreateAccountEnd |
| TRANSFER_AUTH | Q26 | Exact transfer decision and source/destination instance/resource; HOLD implementation; existing safety contract retained. | TransferEnd |
| CONFIRM_TRANSFER_CLEANUP | Q26 | Exact prior transfer START/resource; actual proof; HOLD implementation. | TransferCleanupEnd |
| ACCEPT_EXTERNAL | Q33, Q34, Q35 | Exact requested goal partition and Q27 APPROVE item refs; validate source prep/actual current basis. Atomically prevent duplicate accepted same approval+goal; no effect on admission. Q27 decision must have exact confirmed ACCEPT_AUTH_DECISION END with accepted=true and APPROVE; matching REQUEST alone or denial cannot authorize. | AcceptanceEnd |
| EXECUTE_EXTERNAL | Q33, Q34, Q35 | Exact acceptance END accepted item index and approval ref. Recheck current permission/support/target, claim exact scope before handoff, no DB lock across I/O; if already exact desired state return no new effect with qualified evidence, ambiguous prior effect blocks. | ExecutionEnd |
| VERIFY_EXTERNAL | Q32 | Original exact START, qualified causal evidence, separate new observation, never re-send mutation. | VerificationEnd |
| REFLECT_EXTERNAL | Q32, Q33, Q34, Q35 | Exact observed END and active eligible relationship/current observation ordering; only confirmed facts, no stale overwrite; original effect unchanged. | ReflectionEnd |
| PREPARE | Q28, Q29 | Full exact Q input/typed correction; if Q29 previous immutable END and goal indices resolve; return exact output and terminate. Store necessary immutable output once. No WAIT; no external effect. Approval resolves this END. | PreparationEnd |
| RESTORE_AUTH | Q22, Q33, Q34, Q35 | Exact currently authorized retained resource and connection; fresh isolated context, restore and verify current actual external account; no effect before verify; short-lived nonsecret access ref, invalid -> reauth guidance and end. Record only needed fact. | RestoreAuthEnd |

## 3. 시험과 추적 범위

이전 F01–29 및 48개 US 조건·CD-01–08/KM-T01–10은 [12/3 제출본](https://github.com/ik-e/chaja-you/blob/78606dca8e7798318b9d1b0346b2c42962d7cc9d/docs/step1/submission-rb03/기획서_제출본.md)에서 확인한다. 신규 Q와 이전 US의 일대일 동등성은 미확정이다. 12/9 시연의 실제 TASK 원본 완료 조건 24개는 [WBS 상세](./wbs-schedule-evidence.md#3-현재-task의-원본-완료-기준)에 있다. 실제 7개 플랫폼 수용 및 기능별 독립 시험 연결은 미완료다.
