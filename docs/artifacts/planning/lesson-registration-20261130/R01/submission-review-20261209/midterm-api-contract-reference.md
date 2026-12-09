# API 상세 기술 참조

찾아you · 2026.12.09

API 설계서의 기존 v1 및 목표 의미 계약을 조회하기 위한 보조 자료. 별도 교육 산출물이나 채택된 신규 명세가 아니다. 의미 계약은 공개 HTTP 응답이 아니며 과거 경로의 설계는 실동작 보장이 아니다.

### 사용자 요청별 의미 계약

*는 필수 필드, Q는 사용자 요청 ID. 출력은 서비스 내부 의미 타입이다.

| 요청 ID | 사용자 요청 | 상태 | 입력 | 출력 |
| --- | --- | --- | --- | --- |
| Q01 | Google 로그인 | 정의 후보 | object | SubjectContext / OnboardingRequired |
| Q02 | 최초 이용 결정(동의/거절) | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | OnboardingDecision / SubjectContext? |
| Q03 | Google 재인증 | 정의 후보 | purpose*: string (최소 길이 1) | SubjectContext |
| Q04 | 로그아웃 | 정의 후보 | object | SessionEnded |
| Q05 | 자신의 계정/설정/연결 조회 | 정의 후보 | object | AccountView |
| Q06 | 설정 수정 | 보류 | 미정 | AccountView |
| Q07 | 외부 계정 연결 | 정의 후보 | platform_id*: PlatformId; connection_ref*: OpaqueRef | AccountView / AccessEvaluation |
| Q08 | 외부 계정 연결 해제 | 정의 후보 | platform_id*: PlatformId; connection_record_id*: Id; impact_ref: OpaqueRef | AccountView / Impact |
| Q09 | 계정 삭제 | 정의 후보 | confirm*: true; impact_ref: OpaqueRef | AccountView / Impact |
| Q10 | 신규 레슨 임시저장 | 정의 후보 | content*: Content; upload_refs: `array<string (최소 길이 1)>` (최소 개수 0, 중복 없음); lesson_id*: LessonId | SaveEnd |
| Q11 | 신규 레슨 확정 저장 | 정의 후보 | content*: Content; upload_refs: `array<string (최소 길이 1)>` (최소 개수 0, 중복 없음); lesson_id*: LessonId | SaveEnd |
| Q12 | 레슨 목록 조회 | 정의 후보 | object | LessonList |
| Q13 | 레슨 저장본 조회 | 정의 후보 | lesson_id*: LessonId; copy: Copy | LessonData |
| Q14 | 기존 편집본 저장 | 정의 후보 | lesson_id*: LessonId; content*: Content; upload_refs: `array<string (최소 길이 1)>` (최소 개수 0, 중복 없음) | SaveEnd |
| Q15 | 기존 레슨 최신본 확정 | 정의 후보 | lesson_id*: LessonId; content*: Content; upload_refs: `array<string (최소 길이 1)>` (최소 개수 0, 중복 없음) | SaveEnd |
| Q16 | 외부 등록물 연결 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | TargetRef / ReflectionResult |
| Q17 | 외부 등록물 연결 해제 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | BindingEnd |
| Q18 | 외부 등록물 재연결 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | TargetRef / ReflectionResult |
| Q19 | 편집본 삭제 | 정의 후보 | lesson_id*: LessonId; impact_ref: OpaqueRef | DraftDeleteEnd |
| Q20 | 레슨 삭제 | 정의 후보 | lesson_id*: LessonId; impact_ref: OpaqueRef | Impact |
| Q21 | 다른 레슨/외부 정보 가져오기 | 정의 후보 | source*: ImportSource; fields: `array<string (최소 길이 1)>` (최소 개수 1, 중복 없음) | ImportCandidate |
| Q22 | 외부 인증 | 정의 후보 | platform_id*: PlatformId; connection_record_id: Id | AccessRef / RuntimeContext |
| Q23 | 외부 인증/접근/보존 종료 | 정의 후보 | platform_id*: PlatformId; approval_record_ids: `array<integer (최소 1, 최대 9007199254740991)>` (최소 개수 1, 중복 없음); access_ref: OpaqueRef; connection_record_id: Id | Impact |
| Q24 | 외부 접근 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q25 | 인증 정보 보존 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q26 | 인증 정보 전달 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q27 | 외부 변경 권한 결정 | 정의 후보 | preparation_end_id*: Id; item_indices*: `array<integer (최소 0, 최대 9007199254740991)>` (최소 개수 1, 중복 없음); decision*: Decision; consent_refs: `array<OpaqueRef>` (최소 개수 0, 중복 없음) | GrantDecision |
| Q28 | 외부 업무 정보 준비 | 정의 후보 | goals*: GoalList | PreparationContinuation |
| Q29 | 외부 업무 정보 재준비 | 정의 후보 | preparation_end_id*: Id; corrections: `array<GoalCorrection>` (최소 개수 1, 중복 없음) | PreparationContinuation |
| Q30 | 플랫폼 지원/조건 조회 | 의미 정의; 공개 query 매핑 미정 | platform_id*: PlatformId; action*: READ / CREATE / UPDATE / DELETE | SupportInfo |
| Q31 | 외부 대상 목록/상세/상태 조회 | 정의 후보 | kind*: LIST; platform_id*: PlatformId; object_kind*: string (최소 길이 1) 또는 kind*: ITEM; target*: ExternalTarget | Observation / QueryResult |
| Q32 | 외부 변경 결과 확인 | 정의 후보 | original_start_id*: integer (최소 1, 최대 9007199254740991) | EffectVerdict / ReflectionResult? |
| Q33 | 외부 관리 대상 생성 | 정의 후보 | goals*: `array<CreateGoal>` (최소 개수 1, 중복 없음); approvals: `array<ApprovalItem>` (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / `EffectVerdict[]` / `ReflectionResult[]` |
| Q34 | 외부 정보/상태 수정 | 변경 실행 보류 | goals*: `array<UpdateGoal>` (최소 개수 1, 중복 없음); approvals: `array<ApprovalItem>` (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / `EffectVerdict[]` / `ReflectionResult[]` |
| Q35 | 외부 관리 대상 삭제 | 변경 실행 보류 | goals*: `array<DeleteGoal>` (최소 개수 1, 중복 없음); approvals: `array<ApprovalItem>` (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / `EffectVerdict[]` / `ReflectionResult[]` |
| Q36 | 현재 처리 과정/기존 요청 결과 조회 | 정의 후보 | record_id*: integer (최소 1, 최대 9007199254740991) | ProgressView |
| Q37 | 오류 대응 안내 조회 | 정의 후보 | record_id*: integer (최소 1, 최대 9007199254740991) | Impact / AllowedResponse |
| Q38 | 후속 동작 전달 | 정의 후보 | original_record_id*: Id; next_request_ref*: OpaqueRef | CommandDecision / RoutedResult |
| Q39 | 의견 전달 | 보류 | 미정 | FeedbackReceipt |

### 기존 v1 명세 및 호환 경계

아래 40개 항목은 RB03의 원래 API 상세 설계다. 이 표는 현재 제품의 모든 경로 실동작 확인표가 아니다. 각 요청의 path/query/body와 정상 응답 타입 및 상태를 기존 상세 계약에서 그대로 대조했다. 기존 필수 request_key·generation 등은 v1 호환 시험 전 삭제하지 않는다. v2 후보는 앞선 목록과 같은 동작에 대한 변경 방향이며 중복 구현 지시가 아니다.

| 기존 ID·경로 | Path / Query / Body | 정상 상태·응답 | 전환 |
| --- | --- | --- | --- |
| W01 POST /v1/works | — / — / WorkCreate | 201/200/202 · WorkCommandView | CHANGE |
| W02 PATCH /v1/works/{work_id} | W02Path / — / WorkEdit | 200/202 · WorkCommandView | CHANGE |
| W03 POST /v1/access-contexts/authentication | — / — / AuthRequest | 200/202 · AuthResponse | CHANGE |
| W04 POST /v1/works/{work_id}/acceptance | W04Path / — / AcceptRequest | 200/202 · AcceptanceResult | CHANGE |
| W05 GET /v1/works/{work_id} | W05Path / WorkDetailQuery / — | 200 · WorkView | PROJECTION |
| W06 GET /v1/works | — / WorkPageQuery / — | 200 · WorkPage | PROJECTION |
| A01 POST /v1/accounts | — / — / SignupRequest | 201 · AccountView | REPLACE |
| A02 POST /v1/sessions | — / — / LoginRequest | 200 · OwnSessionView | REPLACE |
| A03 POST /v1/account-recovery | — / — / RecoveryRequest | 200 · RecoveryView | REPLACE |
| A04 DELETE /v1/sessions/current | — / — / — | 204 · 204 | KEEP |
| A05 GET /v1/account | — / — / — | 200 · AccountView | PROJECTION |
| A06 PATCH /v1/account | — / — / SettingsPatch | 200/202 · SettingsUpdateResult | HOLD |
| A07 GET /v1/lessons | — / LessonListQueryV10 / — | 200 · LessonListV10 | PROJECTION |
| A09 GET /v1/lessons/{lesson_id} | A09Path / LessonDetailQuery / — | 200 · LessonDetail | PROJECTION |
| A10 GET /v1/lessons/{lesson_id}/draft | A10Path / — / — | 200 · DraftRead | PROJECTION |
| A11 PUT /v1/lessons/{lesson_id}/draft | A11Path / — / DraftSave | 200/202 · DraftSaveResult | CHANGE |
| A12 POST /v1/lessons/{lesson_id}/latest | A12Path / — / LatestCommit | 200/202 · LatestCommitResult | CHANGE |
| A13 DELETE /v1/lessons/{lesson_id}/draft | A13Path / DraftDiscard / — | 200/202 · DraftDiscardResult | CHANGE |
| A14 POST /v1/materials | — / — / MaterialManifest | 200/201/202 · MaterialCommandResult | CHANGE |
| A15 GET /v1/commands/{kind} | A15Path / A15Query / — | 200/202/410 · CommandResult | CHANGE |
| A16 GET /v1/platforms | — / CapabilityQuery / — | 200 · CapabilityList | KEEP |
| A17 GET /v1/lessons/{lesson_id}/work-summary | A17Path / LessonGoalSummaryQuery / — | 200 · GoalSummary | PROJECTION |
| A18 GET /v1/lessons/{lesson_id}/applied | A18Path / AppliedQuery / — | 200 · AppliedProjectionV09 | PROJECTION |
| A19 GET /v1/external-accounts | — / ExternalAccountQuery / — | 200 · ExternalAccountList | PROJECTION |
| A20 POST /v1/external-accounts | — / — / LinkAccountRequest | 200/201/202 · LinkAccountResult | CHANGE |
| A21 POST /v1/external-accounts/{account_id}/disconnection | A21Path / — / ImpactApproval | 200/202 · AccountUnlinkResult | CHANGE |
| A22 POST /v1/target-discovery | — / — / DiscoveryRequest | 200/202 · DiscoveryResult | CHANGE |
| A23 POST /v1/lessons/{lesson_id}/targets | A23Path / — / TargetLinkRequest | 200/201/202 · LinkResult | CHANGE |
| A24 POST /v1/lessons/{lesson_id}/targets/{target_id}/disconnection | A24Path / — / TargetUnlinkRequest | 200/202 · TargetUnlinkResult | CHANGE |
| A25 GET /v1/works/{work_id}/history | A25Path / HistoryQuery / — | 200 · HistoryView | PROJECTION |
| A26 GET /v1/lessons/{lesson_id}/deletion-impact | A26Path / — / — | 200 · LessonDeletionView | KEEP |
| A27 POST /v1/lessons/{lesson_id}/retirement | A27Path / — / LessonRetireRequest | 200/202 · LessonRetireResult | CHANGE |
| A28 GET /v1/account/deletion-impact | — / — / — | 200 · AccountRetireImpactView | KEEP |
| A29 POST /v1/account/retirement | — / — / ImpactApproval | 200/202 · AccountRetireResult | CHANGE |
| A30 POST /v1/access-contexts/{access_id}/revocations | A30Path / — / RevokeRequest | 200/202 · RevokeResult | CHANGE |
| A31 GET /v1/targets/{target_id}/deletion-impact | A31Path / — / — | 200 · ExternalDeleteImpactView | KEEP |
| A32 GET /v1/targets/{target_id}/observations/latest | A32Path / StoredObservationQuery / — | 200 · ObservationProjection | KEEP |
| A33 GET /v1/external-accounts/{account_id}/disconnection-impact | A33Path / — / — | 200 · AccountUnlinkImpactView | KEEP |
| A34 GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact | A34Path / — / — | 200 · TargetUnlinkImpactView | KEEP |
| A35 POST /v1/lesson-structure | — / — / StructureRequest | 200 · StructureResponse | KEEP |

각 타입의 정확 중첩 필드·조건부 제약 및 기존 오류는 [v1 상세 교환 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) 및 [경로·응답·권한 명세](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)에 정의되어 있다. 기존 로컬 제품은 [레슨/업무 HTTP 구현](https://github.com/ik-e/chaja-you/blob/182c0a5eaed3c9b21fa47e333007907dad3dbf9a/product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py)과 [기존 HTTP 구성](https://github.com/ik-e/chaja-you/blob/182c0a5eaed3c9b21fa47e333007907dad3dbf9a/product/lesson-registration/src/lesson_registration/app/http/api.py)으로 구분하여 확인한다. 신규 OpenAPI, 오류·인증 wire, 7개 플랫폼 구체 검토 타입과 v1→v2 호환 시험은 남아 있다.

최신 설계 기준: [신규 타입](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [경로 전환](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json) · [기존 교환 명세](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json).

## 엔드포인트별 상세 구조

[API 상세 명세 목차](./api-detail-index.md): 기존 경로별 정확 스키마 및 합성 예시, 신규 후보별 정의된 입출력과 잔여 사항, 실제 HTTP 코드 경계. 기존 39개 의미 요청 목록과 구별한다.
