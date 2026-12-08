# API 설계 문서

찾아you · 2026.12.08

## 1. 공통 정보와 인증

웹 화면의 독립 요청을 REST API로 처리한다. 아래는 목표 계약이며 기존 /v1과 호환 전환 중이다. 

| 공통 항목 | 명세 |
| --- | --- |
| 서비스 주소 | 운영 주소 미정; 기존 제품은 격리 MOCK 환경에서 검증 |
| 인증 | Google 자체 인증 및 검증된 서비스 세션; 구체 쿠키/헤더·callback·CSRF 미확정 |
| 데이터 형식 | JSON 요청·응답, 자료 업로드는 별도 형식 확정 필요 |
| 공통 오류 | 의미 타입 Error(code, message, 선택 field); 공개 HTTP envelope 및 매핑 미확정 |
| API 문서 | 새 OpenAPI 미생성; 개발 환경 /docs 제공 및 운영 공개 범위 확정 필요 |
| 설계 변경 | 일반 저장 명시 CREATE/UPDATE, 독립 준비·승인, 정확 업무 기록 참조, 인증 보존 분리 |

문서 버전: 2026.12.08 목표 설계. 실제 HTTP 전환 완료를 의미하지 않는다.

서버는 검증된 서비스 인증 주체에서 소유자를 유도한다. Google 자체 인증, 외부 인증, 접근 권한, 인증 보존 동의, 외부 변경 승인은 서로 다른 조건이다. 인증 비밀은 API 응답 및 로그에 포함하지 않는다.

## 2. API 목록 및 요구사항

| 경로 | 기능 | 요구 연결 | 인증 | 요청 / 응답 타입 | 상태 |
| --- | --- | --- | --- | --- | --- |
| POST /v2/preparations | 준비 요청 및 결과 종료 | Q28 | 서비스 세션 | PrepareWireInput / — | 입력 후보·응답 미확정 |
| POST /v2/preparations/{preparation_end_id}/reprepare | 후속 입력/새 준비 | Q29 | 서비스 세션 | ReprepareWireInput / — | 입력 후보·응답 미확정 |
| POST /v2/external-auth | 외부 인증 열기·완료·갱신·닫기·조회·복원 | Q22, Q23, Q24(의미 연계; 결정 DTO 미확정) | 서비스 세션 | AuthActionWireInput / PublicAuthResponse | 입출력 후보 |
| POST /v2/preparations/{preparation_end_id}/acceptance | 정확 준비/승인+goal, 원자 수락/단일 수행권 | Q27, Q33, Q34, Q35 | 서비스 세션 | AcceptWireInput / PublicAcceptanceResponse | 입출력 후보 |
| GET /v2/operations/{record_id} | 진행·결과 기록 조회(사용자 행동 필요 결과와 실행 대기 구분) | Q36 | 서비스 세션 | 경로 record_id / — | 입력 후보·응답 미확정 |
| GET /v2/operations | 목록/필터 기존 목적 유지, PREPARING 등 표현 검토. | Q36의 목록 조회 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/auth/google/start | Google OIDC 시작, 재인증은 purpose=REAUTH 쿼리 후보 | Q01, Q03 | Google 인증 문맥 | — / — | 세부 명세 미확정 |
| GET /v2/auth/google/callback | Google 검증 subject와 서비스 세션, 구체 경로 미확정. | Q01 / Q03 | Google 인증 문맥 | — / — | 세부 명세 미확정 |

| DELETE /v1/sessions/current | 서비스 세션 종료 | Q04 | 서비스 세션 | — / — | 기존 유지 |
| GET /v2/account | 설정/서비스 계정 view, 비밀 아닌 위치 범주만 노출. | Q05 | 서비스 세션 | — / — | 세부 명세 미확정 |
| PATCH /v1/account | Q06 설정 변경 미정 | Q06 | 서비스 세션 | — / — | 보류 |
| GET /v2/lessons | 활성 레슨 목록 조회; 최초 유효 저장 전 행 없음, 만료 레슨 제외 | Q12 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/lessons/{lesson_id} | 활성 레슨의 3본·자료 조회; 만료 레슨 제외 | Q13 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/lessons/{lesson_id}/draft | DraftRead token/generation/basis 의존 제거 후보 | Q13 | 서비스 세션 | — / — | 세부 명세 미확정 |
| PUT /v2/lessons/{lesson_id}/draft | DRAFT 내용과 기존 lesson ID 또는 신규 식별 참조 | Q10, Q14 | 서비스 세션 | SaveWireInput / PublicSaveResponse | 입출력 후보 |
| POST /v2/lessons/{lesson_id}/latest | 명시 LATEST 입력/선택 본, 기존 FROM_DRAFT 등 정확 승인된 값 보존, key 제거 후보. | Q11, Q15 | 서비스 세션 | SaveWireInput / PublicSaveResponse | 입출력 후보 |
| DELETE /v2/lessons/{lesson_id}/draft | 편집본 삭제; 다른 본 유지, 마지막 본이면 본을 보존하고 논리 만료 | Q19 | 서비스 세션 | DeleteWireInput / PublicDeleteResponse | 입출력 후보 |
| POST /v2/materials | 기존 자료 업로드/권리 확인 유지, 임시 업로드 refs와 최초 저장/immutable asset 연결, key 의무 재검토. | F01/F05 (자료 업로드) | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v1/platforms | 플랫폼 지원 조회 목적 유지. | Q30 | 서비스 세션 | — / — | 기존 유지 |
| GET /v2/lessons/{lesson_id}/work-summary | 작업/반영 summary는 필요한 기록/현재 상태에서 도출. | Q13 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/lessons/{lesson_id}/applied | 확인 시점 사실/대상, 현재 확인과 과거 사실 구별. | Q13 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/external-accounts | 외부 연결 목록/정확 계정과 비밀 없는 접근 view | Q05 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/external-accounts | 실제 검증 계정/동의/현재 관계, key 의무 재검토. | Q07 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/external-accounts/{connection_record_id}/disconnection | 정확 연결 해제와 실제 인증 차단/정리, 현재 영향 승인 및 기존 ref. | Q08 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/target-discovery | 발견/read exact scope, 불필요 key 의무 제거 후보 | Q31 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/lessons/{lesson_id}/targets | 대상·정확 관계 식별/승인, 키 의무 제거 후보. | Q16, Q18 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/lessons/{lesson_id}/targets/disconnection | 정확 연결 해제 및 현재 영향, 키 의무 제거 후보. | Q17 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v2/operations/{record_id}/history | 내부 참조 전부 노출 필요 없음 | Q36 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v1/lessons/{lesson_id}/deletion-impact | 정확 레슨 삭제 영향 조회. | Q20의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/lessons/{lesson_id}/retirement | 레슨 논리 종료와 보호 참조/현재 영향 승인, 키와 일반 base 의무 재검토. | Q20 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v1/account/deletion-impact | 계정 종료 영향 조회. | Q09의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/account/retirement | 계정 종료, 접근 차단/보존 폐기 분리, 현재 영향 ref. | Q09 | 서비스 세션 | — / — | 세부 명세 미확정 |
| POST /v2/external-auth/revocations | 접근/보존 철회 종류 및 정확 ref, 폐기 확인 별도. | Q23 | 서비스 세션 | — / — | 세부 명세 미확정 |
| GET /v1/targets/{target_id}/deletion-impact | 외부 정확 삭제 영향 조회, 인증 유효/권리 재확인. | Q35의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/targets/{target_id}/observations/latest | 저장된 관측 조회(현재 외부 확인과 구별). | Q31/Q32의 저장 관측 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/external-accounts/{account_id}/disconnection-impact | 연결 해제 영향 조회. | Q08의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact | 대상 해제 영향 조회. | Q17의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v1/lesson-structure | 정보 구조화 결과 반환 | F03 (정보 구조화) | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/auth/google/onboarding | 최초 이용 결정 | Q02 | Google 인증 문맥 | — / — | 세부 HTTP 계약 미확정 |
| POST /v2/external-auth/retention-decisions | 인증 정보 보존 결정 | Q25 | 서비스 세션 | Q25Input / PublicRetentionResponse | 입출력 후보 |

계정 설정·의견 전달의 입력 미정, 신규 수정/삭제의 승인·지원 검증 전에는 해당 범위를 활성화하지 않는다. 동일 기능의 기존 경로는 호환 검증 전 유지한다.

| 별도 공개 HTTP 연결이 남은 요청 | 현재 구분 |
| --- | --- |
| Q21 다른 레슨/외부 정보 가져오기 | 의미 정의와 공개 계약의 구체 연결 미확정 |
| Q24 외부 접근 권한 결정 | 인증과 별도 권한 결정; 결정 DTO·경로 미확정 |
| Q26 인증 정보 전달 권한 결정 | 후속 실행환경 지원; 별도 권한·공개 경로 미확정 |
| Q32 외부 변경 결과 확인 | 저장 관측 조회와 새로운 독립 읽기 작업을 구별; 정확 실행 요청 매핑 미확정 |
| Q37 오류 대응 안내 조회 / Q38 후속 동작 전달 | 의미 계약 있음; 공개 HTTP 연결 미확정 |
| Q39 의견 전달 | 입력 보류 |

39개 사용자 요청의 의미 명세가 존재한다는 사실은 모든 공개 HTTP 엔드포인트의 명세가 확정되었다는 뜻이 아니다. 쿼리 변형은 동일 메서드·경로의 옵션으로 센다.

## 3. 엔드포인트별 상세 계약

### 대표 등록 요청 순서

저장 → 정보 준비 → 필요한 사용자 보완 및 외부 인증 → 정확 승인 및 수락 → 실행 → 별도 결과 확인. 사용자 행동이 필요하면 현재 요청은 종료한다.

| API | 요청 | 응답 및 의미 |
| --- | --- | --- |
| PUT /v2/lessons/{lesson_id}/draft | UUID path; SaveWireInput | PublicSaveResponse, 지정 편집본 변경 여부 |
| POST /v2/lessons/{lesson_id}/latest | UUID path; SaveWireInput | PublicSaveResponse, 최신본 변경 여부 |
| POST /v2/preparations | PrepareWireInput | PreparationContinuation은 내부 의미 타입; 공개 응답 미확정 |
| POST /v2/preparations/{preparation_end_id}/reprepare | 정확 준비 결과 ID 및 ReprepareWireInput | 새 준비 결과; 공개 응답 미확정 |
| POST /v2/external-auth | AuthActionWireInput | PublicAuthResponse |
| POST /v2/preparations/{preparation_end_id}/acceptance | 정확 준비 결과 ID 및 AcceptWireInput | PublicAcceptanceResponse, 승인과 수락 구별 |
| GET /v2/operations/{record_id} | 경로 record_id (Id), 요청 본문 없음 | 진행·판정 조회 공개 응답 미확정 |

### 대표 요청·응답 예시 (목표 DTO)

```json
{"mode":"CREATE","content":{"profile":{},"lesson":{"title":"기타 레슨"}}}
```

```json
{"lesson_id":"550e8400-e29b-41d4-a716-446655440000","copy":"DRAFT","changed":true}
```

위 저장 예시는 해당 UUID 경로의 형식 예시다. 실제 최초 저장은 소유권 및 자료 조건을 만족해야 한다. 저장 자체는 등록 준비 완료가 아니다.

```json
{"item_indices":[0],"decision":"APPROVE"}
```

```json
{"decision_record_id":101,"decision":"APPROVE","acceptance_record_id":102,"admissions":[{"goal_index":0,"status":"ACCEPTED"}]}
```

수락된 요청은 외부 접수 성공을 의미하지 않는다. 해당 준비 결과와 선택 항목·권리·자료를 정확히 검증한다.

### 핵심 API의 실행 및 오류 계약

| API | 헤더·경로·본문 | 정상 및 오류 | 실행 규칙 |
| --- | --- | --- | --- |
| 편집본/최신본 저장 | 서비스 세션, JSON, UUID 경로, SaveWireInput | 200/201 후보; 입력 오류·소유자 불일치·CREATE 충돌은 거부 | 정확 본·소유권 확인, 유효 접수 순서, 동일값 무변경 |
| 편집본 삭제 | 서비스 세션, UUID 경로, 선택 impact_ref | PublicDeleteResponse; 만료/권한/영향 조건 위반 시 거부 | 마지막 본 데이터 보존 후 논리 만료 |
| 정보 준비/재준비 | 서비스 세션, goals 또는 정확 준비 END ID·typed corrections | 검토 후보·질문·오류; 공개 HTTP 응답 미확정 | 모델 제한시간 확정 필요, 사용자 응답은 새 요청 |
| 외부 인증 | 서비스 세션, OPEN/FINISH/REFRESH/CLOSE/STATUS/RESTORE 및 해당 필드 | HUMAN_REQUIRED/VERIFIED/REAUTH_REQUIRED/CLOSED/INVALID/UNKNOWN | 정확 access_ref·generation 또는 연결 ID; 실제 인증 확인 |
| 업무 승인/수락 | 서비스 세션, preparation_end_id 경로·선택 항목·결정 | DENY 또는 APPROVE+수락 분류; 외부 성공 아님 | 정확한 권한·값·자료와 단일 수락/효과 수행권 검사 |
| 기록 조회 | 서비스 세션, record_id 경로, GET 본문 없음 | 권한 있는 기록의 진행·결과; 공개 projection 미확정 | 읽기 전용, 기존 기록을 새 작업으로 재실행하지 않음 |

정확 상태 코드와 오류 응답 필드는 기존 구현과의 호환 검증이 완료되기 전에는 확정하지 않는다. 목록의 나머지 엔드포인트별 상세 HTTP 계약, 페이지 처리, 예외별 상태 코드 및 JSON 예시는 미완성이다.

### 정의된 공개 DTO와 관련 핵심 타입

| 타입 | 필드 | 형식·제약 | 필수 여부 |
| --- | --- | --- | --- |
| PrepareWireInput | goals | GoalList | 필수 |
| ReprepareWireInput | corrections | array<GoalCorrection> (최소 개수 1, 중복 없음) | 선택 |
| AuthActionWireInput | 분기 1 · action | OPEN | 필수 |
| AuthActionWireInput | 분기 1 · platform_id | PlatformId | 필수 |
| AuthActionWireInput | 분기 1 · connection_record_id | Id | 선택 |
| AuthActionWireInput | 분기 2 · action | FINISH / REFRESH / CLOSE / STATUS | 필수 |
| AuthActionWireInput | 분기 2 · access_ref | OpaqueRef | 필수 |
| AuthActionWireInput | 분기 2 · generation | integer (최소 1, 최대 9007199254740991) | 필수 |
| AuthActionWireInput | 분기 3 · action | RESTORE | 필수 |
| AuthActionWireInput | 분기 3 · platform_id | PlatformId | 필수 |
| AuthActionWireInput | 분기 3 · connection_record_id | Id | 필수 |
| PublicAuthResponse | 분기 1 · state | HUMAN_REQUIRED | 필수 |
| PublicAuthResponse | 분기 1 · access_ref | OpaqueRef | 필수 |
| PublicAuthResponse | 분기 1 · generation | Id | 필수 |
| PublicAuthResponse | 분기 1 · viewer_grant | OpaqueRef | 필수 |
| PublicAuthResponse | 분기 1 · expires_at | string (date-time) | 필수 |
| PublicAuthResponse | 분기 2 · state | VERIFIED | 필수 |
| PublicAuthResponse | 분기 2 · access_ref | OpaqueRef | 필수 |
| PublicAuthResponse | 분기 2 · generation | Id | 필수 |
| PublicAuthResponse | 분기 2 · account_hint | Text | 선택 |
| PublicAuthResponse | 분기 2 · retention_condition_ref | OpaqueRef | 선택 |
| PublicAuthResponse | 분기 3 · state | REAUTH_REQUIRED / CLOSED / INVALID / UNKNOWN | 필수 |
| PublicAuthResponse | 분기 3 · reason | Error | 선택 |
| AcceptWireInput | item_indices | array<integer (최소 0, 최대 9007199254740991)> (최소 개수 1, 중복 없음) | 필수 |
| AcceptWireInput | decision | Decision | 필수 |
| AcceptWireInput | consent_refs | array<OpaqueRef> (최소 개수 0, 중복 없음) | 선택 |
| PublicAcceptanceResponse | 분기 1 · decision_record_id | Id | 필수 |
| PublicAcceptanceResponse | 분기 1 · decision | DENY | 필수 |
| PublicAcceptanceResponse | 분기 2 · decision_record_id | Id | 필수 |
| PublicAcceptanceResponse | 분기 2 · decision | APPROVE | 필수 |
| PublicAcceptanceResponse | 분기 2 · acceptance_record_id | Id | 필수 |
| PublicAcceptanceResponse | 분기 2 · admissions | array<PublicAdmission> (최소 개수 1, 중복 없음) | 필수 |
| PublicOperationQuery | record_id (경로) | Id | 필수 |
| SaveWireInput | mode | CREATE / UPDATE | 필수 |
| SaveWireInput | content | Content | 필수 |
| SaveWireInput | upload_refs | array<OpaqueRef> (최소 개수 0, 중복 없음) | 선택 |
| PublicSaveResponse | lesson_id | LessonId | 필수 |
| PublicSaveResponse | copy | DRAFT / LATEST | 필수 |
| PublicSaveResponse | changed | boolean | 필수 |
| DeleteWireInput | impact_ref | OpaqueRef | 선택 |
| PublicDeleteResponse | lesson_id | LessonId | 필수 |
| PublicDeleteResponse | draft_removed | boolean | 필수 |
| PublicDeleteResponse | lesson_retired | boolean | 필수 |
| PublicDeleteResponse | changed | boolean | 필수 |
| Q25Input | condition_ref | OpaqueRef | 필수 |
| Q25Input | decision | Decision | 필수 |
| PublicRetentionResponse | decision | Decision | 필수 |
| PublicRetentionResponse | decision_accepted | boolean 또는 null | 필수 |
| PublicRetentionResponse | preserved | boolean 또는 null | 필수 |
| PublicRetentionResponse | cleanup | NOT_REQUIRED / CONFIRMED / PENDING / UNKNOWN | 필수 |
| Content | profile | Profile | 필수 |
| Content | lesson | Lesson | 필수 |
| Profile | display_name | string (최소 길이 1) | 선택 |
| Profile | introduction | string | 선택 |
| Profile | credentials | array<Credential> (최소 개수 0) | 선택 |
| Profile | links | array<Link> (최소 개수 0) | 선택 |
| Profile | material_refs | array<MaterialRef> (최소 개수 0) | 선택 |
| Lesson | title | string (최소 길이 1) | 선택 |
| Lesson | description | string | 선택 |
| Lesson | summary | string | 선택 |
| Lesson | recruitment | array<string (최소 길이 1)> (최소 개수 0, 중복 없음) | 선택 |
| Lesson | delivery | array<ONLINE / OFFLINE / TRAVEL> (최소 개수 0, 중복 없음) | 선택 |
| Lesson | locations | array<Location> (최소 개수 0) | 선택 |
| Lesson | audience | array<string (최소 길이 1)> (최소 개수 0, 중복 없음) | 선택 |
| Lesson | participants | object | 선택 |
| Lesson | packages | array<Package> (최소 개수 0) | 선택 |
| Lesson | price_conditions | array<string (최소 길이 1)> (최소 개수 0) | 선택 |
| Lesson | curriculum | array<object> (최소 개수 0) | 선택 |
| Lesson | preparations | array<string (최소 길이 1)> (최소 개수 0) | 선택 |
| Lesson | links | array<Link> (최소 개수 0) | 선택 |
| Lesson | material_refs | array<MaterialRef> (최소 개수 0) | 선택 |
| PreparationContinuation | preparation_end_id | Id | 필수 |
| PreparationContinuation | items | array<PreparedItem> (최소 개수 1, 중복 없음) | 필수 |
| PreparedItem | 분기 1 · goal_index | integer (최소 0, 최대 9007199254740991) | 필수 |
| PreparedItem | 분기 1 · status | READY | 필수 |
| PreparedItem | 분기 1 · reviewed_goal | MockReviewedGoal | 필수 |
| PreparedItem | 분기 1 · basis | PreparedBasis | 필수 |
| PreparedItem | 분기 1 · shared_impact_refs | array<OpaqueRef> (최소 개수 0, 중복 없음) | 필수 |
| PreparedItem | 분기 1 · required_consents | array<RB_ReviewConsent> (최소 개수 0, 중복 없음) | 필수 |
| PreparedItem | 분기 2 · goal_index | integer (최소 0, 최대 9007199254740991) | 필수 |
| PreparedItem | 분기 2 · status | INPUT_REQUIRED / AUTH_REQUIRED / UNSUPPORTED / FAILED / UNKNOWN | 필수 |
| PreparedItem | 분기 2 · issues | array<Error> (최소 개수 1) | 필수 |
| PreparedItem | 분기 2 · requirements | array<RB_FieldRequirement> (최소 개수 0, 중복 없음) | 필수 |
| PreparedItem | 분기 2 · condition_ref | OpaqueRef | 선택 |
| PreparedBasis | latest_content_digest | Digest | 필수 |
| PreparedBasis | scope_digest | Digest | 필수 |
| PreparedBasis | review_digest | Digest | 필수 |
| PreparedBasis | valid_until | string (date-time) | 필수 |
| GoalCorrection | goal_index | integer (최소 0, 최대 9007199254740991) | 필수 |
| GoalCorrection | answers | RB_InputFields | 선택 |
| GoalCorrection | inherit_fields | array<string (최소 길이 1)> (최소 개수 1, 중복 없음) | 선택 |
| PublicAdmission | 분기 1 · goal_index | integer (최소 0, 최대 9007199254740991) | 필수 |
| PublicAdmission | 분기 1 · status | ACCEPTED | 필수 |
| PublicAdmission | 분기 2 · goal_index | integer (최소 0, 최대 9007199254740991) | 필수 |
| PublicAdmission | 분기 2 · status | NOT_ACCEPTED | 필수 |
| PublicAdmission | 분기 2 · reason | object | 필수 |
| Error | code | string (최소 길이 1) | 필수 |
| Error | message | string (최소 길이 1) | 필수 |
| Error | field | string (최소 길이 1) | 선택 |
| ResultFrame | outcome | Outcome | 필수 |
| ResultFrame | errors | array<Error> (최소 개수 0) | 필수 |
| ResultFrame | effects | array<Effect> (최소 개수 0) | 필수 |
| ResultFrame | evidence | array<Evidence> (최소 개수 0) | 필수 |

전체 중첩 타입·조건부 필드의 정의는 [JSON Schema](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)를 따른다. PreparationContinuation·PreparedItem·ResultFrame은 내부 의미 타입으로, 공개 HTTP 응답과 동일하다고 가정하지 않는다. 예를 들어 INPUT_REQUIRED는 issues·requirements를 포함하지만 실제 화면에 전달할 공개 projection은 확정해야 한다.

### 주요 공통 식별자

| 타입 | 제약 |
| --- | --- |
| LessonId | UUID 문자열; 작성 시 생성, 최초 유효 저장 시 행 생성 |
| Id | 정수 1~9007199254740991 |
| OpaqueRef | 길이 1~256 문자열; 인증 토큰 자체와 구별 |
| GoalList | Goal 배열, 1개 이상, 중복 없음 |
| Outcome | CONFIRMED / FAILED / NOT_REACHED / UNKNOWN |

### 사용자 요청별 의미 입출력

*는 정의상 필수 필드. Q 번호는 사용자 요청 식별자이다. 출력은 의미 타입이며 미정인 HTTP 응답을 대신하지 않는다.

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
| Q10 | 신규 레슨 임시저장 | 정의 후보 | content*: Content; upload_refs: array<string (최소 길이 1)> (최소 개수 0, 중복 없음); lesson_id*: LessonId | SaveEnd |
| Q11 | 신규 레슨 확정 저장 | 정의 후보 | content*: Content; upload_refs: array<string (최소 길이 1)> (최소 개수 0, 중복 없음); lesson_id*: LessonId | SaveEnd |
| Q12 | 레슨 목록 조회 | 정의 후보 | object | LessonList |
| Q13 | 레슨 저장본 조회 | 정의 후보 | lesson_id*: LessonId; copy: Copy | LessonData |
| Q14 | 기존 편집본 저장 | 정의 후보 | lesson_id*: LessonId; content*: Content; upload_refs: array<string (최소 길이 1)> (최소 개수 0, 중복 없음) | SaveEnd |
| Q15 | 기존 레슨 최신본 확정 | 정의 후보 | lesson_id*: LessonId; content*: Content; upload_refs: array<string (최소 길이 1)> (최소 개수 0, 중복 없음) | SaveEnd |
| Q16 | 외부 등록물 연결 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | TargetRef / ReflectionResult |
| Q17 | 외부 등록물 연결 해제 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | BindingEnd |
| Q18 | 외부 등록물 재연결 | 정의 후보 | lesson_id*: LessonId; target*: ExternalTarget | TargetRef / ReflectionResult |
| Q19 | 편집본 삭제 | 정의 후보 | lesson_id*: LessonId; impact_ref: OpaqueRef | DraftDeleteEnd |
| Q20 | 레슨 삭제 | 정의 후보 | lesson_id*: LessonId; impact_ref: OpaqueRef | Impact |
| Q21 | 다른 레슨/외부 정보 가져오기 | 정의 후보 | source*: ImportSource; fields: array<string (최소 길이 1)> (최소 개수 1, 중복 없음) | ImportCandidate |
| Q22 | 외부 인증 | 정의 후보 | platform_id*: PlatformId; connection_record_id: Id | AccessRef / RuntimeContext |
| Q23 | 외부 인증/접근/보존 종료 | 정의 후보 | platform_id*: PlatformId; approval_record_ids: array<integer (최소 1, 최대 9007199254740991)> (최소 개수 1, 중복 없음); access_ref: OpaqueRef; connection_record_id: Id | Impact |
| Q24 | 외부 접근 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q25 | 인증 정보 보존 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q26 | 인증 정보 전달 권한 결정 | 정의 후보 | condition_ref*: OpaqueRef; decision*: Decision | GrantDecision |
| Q27 | 외부 변경 권한 결정 | 정의 후보 | preparation_end_id*: Id; item_indices*: array<integer (최소 0, 최대 9007199254740991)> (최소 개수 1, 중복 없음); decision*: Decision; consent_refs: array<OpaqueRef> (최소 개수 0, 중복 없음) | GrantDecision |
| Q28 | 외부 업무 정보 준비 | 정의 후보 | goals*: GoalList | PreparationContinuation |
| Q29 | 외부 업무 정보 재준비 | 정의 후보 | preparation_end_id*: Id; corrections: array<GoalCorrection> (최소 개수 1, 중복 없음) | PreparationContinuation |
| Q30 | 플랫폼 지원/조건 조회 | 정의 후보 | platform_id*: PlatformId; action*: READ / CREATE / UPDATE / DELETE | SupportInfo |
| Q31 | 외부 대상 목록/상세/상태 조회 | 정의 후보 | kind*: LIST; platform_id*: PlatformId; object_kind*: string (최소 길이 1) 또는 kind*: ITEM; target*: ExternalTarget | Observation / QueryResult |
| Q32 | 외부 변경 결과 확인 | 정의 후보 | original_start_id*: integer (최소 1, 최대 9007199254740991) | EffectVerdict / ReflectionResult? |
| Q33 | 외부 관리 대상 생성 | 정의 후보 | goals*: array<CreateGoal> (최소 개수 1, 중복 없음); approvals: array<ApprovalItem> (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / EffectVerdict[] / ReflectionResult[] |
| Q34 | 외부 정보/상태 수정 | 변경 실행 보류 | goals*: array<UpdateGoal> (최소 개수 1, 중복 없음); approvals: array<ApprovalItem> (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / EffectVerdict[] / ReflectionResult[] |
| Q35 | 외부 관리 대상 삭제 | 변경 실행 보류 | goals*: array<DeleteGoal> (최소 개수 1, 중복 없음); approvals: array<ApprovalItem> (최소 개수 0, 중복 없음) | Admission / AcceptedGoals / EffectVerdict[] / ReflectionResult[] |
| Q36 | 현재 처리 과정/기존 요청 결과 조회 | 정의 후보 | record_id*: integer (최소 1, 최대 9007199254740991) | ProgressView |
| Q37 | 오류 대응 안내 조회 | 정의 후보 | record_id*: integer (최소 1, 최대 9007199254740991) | Impact / AllowedResponse |
| Q38 | 후속 동작 전달 | 정의 후보 | original_record_id*: Id; next_request_ref*: OpaqueRef | CommandDecision / RoutedResult |
| Q39 | 의견 전달 | 보류 | 미정 | FeedbackReceipt |

## 4. 입력·권한 검증 및 공통 오류

| 조건 | 처리 |
| --- | --- |
| 세션 없음·만료 | 기존 보호 정책: 401, 실행하지 않음 |
| 타 소유 대상 | 기존 보호 정책: 404로 비노출, 목록에서도 제외 |
| 입력 형식 오류 | 스키마 검증; 422 등 정확 상태 매핑은 전환 검증 |
| 권한·승인 부족 | 해당 외부 변경 차단; 403 등 공용 매핑 검증 |
| 저장 충돌 | CREATE 기존 상이값/만료 또는 잘못된 본·권리 차단 |
| 가격 충돌·누락 | 입력 요구 및 문제 반환, 임의 확정 금지 |
| 외부 결과 불명 | 읽기 전용 확인, 불명일 때 추가 쓰기 금지 |

오류의 의미 데이터는 code·message, 선택 field이며, 공개 공통 오류 envelope와 HTTP 상태는 실제 호환 시험 후 확정한다.

## 5. Tool 정의 및 실행 계약

| 도구/호출 책임 | 입력 | 성공·실패 및 제한 |
| --- | --- | --- |
| 정보 추출·변환 | 허용 원본·규칙 | 근거 후보 / 모델 오류; 정본 쓰기 없음 |
| 결정적 정보 검증 | 후보·필수값·가격·자료 | 검토안 또는 문제·질문; 사용자 승인 없음 |
| 외부 인증 | 정확 계정·연결·권한 | 검증된 접근 또는 직접 인증 요구; 비밀 노출 없음 |
| 외부 실행 | 수락된 정확 목표·승인·현재 인증 | 시도와 결과 근거; 임의 범위 확대 금지 |
| 결과 확인 | 정확 대상·작업 근거 | 확인/실패/미도달/불명; 조회 중 외부 변경 금지 |

시스템 코드가 권한과 현재 조건을 결정한다. AI 모델은 인증·DB 정본 변경·제출 도구에 접근하지 않는다.

## 6. Timeout·재시도·멱등성과 검증

모델·브라우저 호출의 제한시간은 실제 구현·시험에서 고정한다(기존 준비 30초 조건의 호환·실패 응답 재검증 필요). 자동 재시도는 0회로 한다. 사용자 응답은 새 요청이며, 정확한 준비 결과·승인·현재 조건을 다시 확인한다. 일반 내부 저장은 UUID·본·명시 CREATE/UPDATE 및 접수 순서로 처리한다. 외부 효과는 정확 목표별 단일 수행권을 확보하며, 실제 진입 전 필요한 START를 커밋하고 DB 트랜잭션 밖에서 실행한다. 불명 효과는 재실행하지 않는다.

새 HTTP·공개 DTO·Google callback·목록 응답·오류 매핑 및 실제 권한·경합은 추가 검증 대상이다. 기존 PG14와 MOCK 경로의 통과는 신규 계약의 제품 수용과 다르다.

명세: [JSON Schema](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [경로 및 호환 명세](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json).
