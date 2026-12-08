# API 설계 문서

찾아you · 2026.12.09

## 1. 공통 정보와 인증

7개 플랫폼의 지원 업무를 처리하기 위한 공통 REST API 목표 설계다. 현재 제품은 기존 v1 인터페이스를 기반으로 구현되어 있다. 재설계 v2 경로·DTO는 변경 후보이며 채택·동작 검증이 끝난 공개 API가 아니다. 구체적인 신규 준비·승인 스키마는 크몽·숨고의 모의 신규 등록에 한정된다.

| 버전 | 적용 범위 |
| --- | --- |
| 기존 v1 / RB03 | 기존 클라이언트·서버의 호환 기준. 아래 별도 표의 경로/입출력 명세는 기존 상세 설계 기준이며 실제 구현 전체를 보장하지 않음 |
| 신규 v2 후보 | 독립 요청·준비 결과·승인·수락·기록 조회 및 신규 저장/인증 정책 반영. 필요한 차이에 한해 도입; 실제 경로 채택·호환 시험 전 |
| 12/9 로컬 후보 | 마지막 DRAFT 보존·만료 및 기존 copies 비어 있음 방지 migration 검증. 신규 4테이블/공개 API 전체 이관 아님 |

| 공통 항목 | 명세 |
| --- | --- |
| 서비스 주소 | 운영 주소 미정 |
| 인증 | Google 자체 인증 및 검증된 서비스 세션; 구체 쿠키/헤더·callback·CSRF 미확정 |
| 데이터 형식 | JSON 요청·응답, 자료 업로드는 별도 형식 확정 필요 |
| 공통 오류 | 의미 타입 Error(code, message, 선택 field); 공개 HTTP envelope 및 매핑 미확정 |
| OpenAPI / 문서 주소 | 기존 v1 상세 교환 계약 별도 참조. 배포 서버 주소 및 신규 공개 OpenAPI·/docs 제공 여부 미정 |
| 변경 구분 | 12/2 RB03 기존 기준 → 12/8 독립 요청 기반 v2 후보 → 12/9 문서 정합성·기존 DB migration 증거 갱신 |

서버는 검증된 서비스 인증 주체에서 소유자를 유도한다. Google 자체 인증, 외부 인증, 접근 권한, 인증 보존 동의, 외부 변경 승인은 서로 다른 조건이다. 인증 비밀은 API 응답 및 로그에 포함하지 않는다.

## 2. API 목록 및 요구사항

### 재설계 목표 경로

아래 경로는 후보 목록이다. '기존 유지'는 v1 설계 계약을 유지한다는 의미이며 해당 경로의 배포/완료를 뜻하지 않는다. 입력·응답이 미정인 항목은 공개 HTTP 계약 확정 전 구현 완료로 판정하지 않는다. 전체 입력·출력 타입이 명시된 후보 6개도 실제 HTTP 수용 검증이 별도로 필요하다.

| 경로 | 기능 | 요구 연결 | 인증 | 요청 / 응답 타입 | 상태 |
| --- | --- | --- | --- | --- | --- |
| POST /v2/preparations | 등록·변경 정보 준비 | Q28 | 서비스 세션 | PrepareWireInput / — | 입력 초안·응답 미정 |
| POST /v2/preparations/{preparation_end_id}/reprepare | 사용자 보완값을 반영한 정보 재준비 | Q29 | 서비스 세션 | ReprepareWireInput / — | 입력 초안·응답 미정 |
| POST /v2/external-auth | 외부 인증 열기·완료·갱신·닫기·조회·복원 | Q22; Q23 종료 일부, Q24 접근 권한 결정은 별도 미확정 | 서비스 세션 | AuthActionWireInput / PublicAuthResponse | 입출력 초안 |
| POST /v2/preparations/{preparation_end_id}/acceptance | 준비 항목에 대한 사용자 결정·승인 검증·업무 수락(실제 수행권은 후속 실행 경계) | Q27, Q33, Q34, Q35 | 서비스 세션 | AcceptWireInput / PublicAcceptanceResponse | 입출력 초안 |
| GET /v2/operations/{record_id} | 지정 업무 진행·결과 조회 | Q36 | 서비스 세션 | 경로 record_id / — | 입력 초안·응답 미정 |
| GET /v2/operations | 업무 기록 목록 조회 | Q36의 목록 조회 | 서비스 세션 | — / — | 미정 |
| GET /v2/auth/google/start | Google 인증 시작·재인증(purpose=REAUTH) | Q01, Q03 | Google 인증 문맥 | — / — | 미정 |
| GET /v2/auth/google/callback | Google 인증 결과 확인 및 서비스 세션 처리 | Q01 / Q03 | Google 인증 문맥 | — / — | 미정 |
| DELETE /v1/sessions/current | 서비스 세션 종료 | Q04 | 서비스 세션 | — / — | 기존 유지 |
| GET /v2/account | 계정·설정·외부 연결 조회 | Q05 | 서비스 세션 | — / — | 미정 |
| PATCH /v1/account | 계정 설정 변경 | Q06 | 서비스 세션 | — / — | 보류 |
| GET /v2/lessons | 활성 레슨 목록 조회 | Q12 | 서비스 세션 | — / — | 미정 |
| GET /v2/lessons/{lesson_id} | 활성 레슨의 3본·자료 조회 | Q13 | 서비스 세션 | — / — | 미정 |
| GET /v2/lessons/{lesson_id}/draft | 지정 레슨의 편집본 조회 | Q13 | 서비스 세션 | — / — | 미정 |
| PUT /v2/lessons/{lesson_id}/draft | 편집본 신규 생성 또는 수정 | Q10, Q14 | 서비스 세션 | SaveWireInput / PublicSaveResponse | 입출력 초안 |
| POST /v2/lessons/{lesson_id}/latest | 최신본 신규 생성 또는 수정 | Q11, Q15 | 서비스 세션 | SaveWireInput / PublicSaveResponse | 입출력 초안 |
| DELETE /v2/lessons/{lesson_id}/draft | 편집본 삭제; 마지막 본이면 논리 만료 | Q19 | 서비스 세션 | DeleteWireInput / PublicDeleteResponse | 입출력 초안 |
| POST /v2/materials | 자료 업로드 및 권리 확인 | F01/F05 (자료 업로드) | 서비스 세션 | — / — | 미정 |
| GET /v1/platforms | 지원 플랫폼 조회 | Q30 | 서비스 세션 | 기존 CapabilityQuery / CapabilityList; 신규 Q30 필수 platform_id·action의 query 매핑 미확정 | 기존 유지 |
| GET /v2/lessons/{lesson_id}/work-summary | 레슨별 업무·반영 요약 조회 | Q13 | 서비스 세션 | — / — | 미정 |
| GET /v2/lessons/{lesson_id}/applied | 마지막 확인된 외부 반영 사실 조회 | Q13 | 서비스 세션 | — / — | 미정 |
| GET /v2/external-accounts | 외부 계정 연결 목록 조회 | Q05 | 서비스 세션 | — / — | 미정 |
| POST /v2/external-accounts | 검증된 외부 계정 연결 | Q07 | 서비스 세션 | — / — | 미정 |
| POST /v2/external-accounts/{connection_record_id}/disconnection | 연결 해제·인증 접근 차단 | Q08 | 서비스 세션 | — / — | 미정 |
| POST /v2/target-discovery | 외부 관리 대상 조회 | Q31 | 서비스 세션 | — / — | 미정 |
| POST /v2/lessons/{lesson_id}/targets | 등록물 연결·재연결 | Q16, Q18 | 서비스 세션 | — / — | 미정 |
| POST /v2/lessons/{lesson_id}/targets/disconnection | 등록물 연결 해제 | Q17 | 서비스 세션 | — / — | 미정 |
| GET /v2/operations/{record_id}/history | 업무 이력 조회 | Q36 | 서비스 세션 | — / — | 미정 |
| GET /v1/lessons/{lesson_id}/deletion-impact | 레슨 삭제 영향 확인 | Q20의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/lessons/{lesson_id}/retirement | 레슨 논리 삭제 | Q20 | 서비스 세션 | — / — | 미정 |
| GET /v1/account/deletion-impact | 계정 종료 영향 확인 | Q09의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/account/retirement | 계정 논리 종료·인증 접근 차단 | Q09 | 서비스 세션 | — / — | 미정 |
| POST /v2/external-auth/revocations | 외부 인증·접근·보존 철회 | Q23 | 서비스 세션 | — / — | 미정 |
| GET /v1/targets/{target_id}/deletion-impact | 외부 등록물 삭제 영향 확인 | Q35의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/targets/{target_id}/observations/latest | 마지막 저장된 외부 관측 조회 | Q31/Q32의 저장 관측 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/external-accounts/{account_id}/disconnection-impact | 외부 계정 연결 해제 영향 확인 | Q08의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact | 등록물 연결 해제 영향 확인 | Q17의 영향 확인 | 서비스 세션 | — / — | 기존 유지 |
| POST /v1/lesson-structure | 레슨 원본 구조화 | F03 (정보 구조화) | 서비스 세션 | — / — | 기존 유지 |
| POST /v2/auth/google/onboarding | 최초 이용 결정 | Q02 | Google 인증 문맥 | — / — | 미정 |
| POST /v2/external-auth/retention-decisions | 인증 정보 보존 결정 | Q25 | 서비스 세션 | Q25Input / PublicRetentionResponse | 입출력 초안 |

계정 설정과 의견 전달의 입력 형식은 미정이다. 외부 수정·삭제는 지원 여부와 변경 권한이 확인된 경우에만 실행한다.

| 별도 공개 HTTP 연결이 남은 요청 | 현재 구분 |
| --- | --- |
| Q21 다른 레슨/외부 정보 가져오기 | 의미 정의와 공개 계약의 구체 연결 미확정 |
| Q24 외부 접근 권한 결정 | 인증과 별도 권한 결정; 결정 DTO·경로 미확정 |
| Q26 인증 정보 전달 권한 결정 | 후속 실행환경 지원; 별도 권한·공개 경로 미확정 |
| Q32 외부 변경 결과 확인 | 저장 관측 조회와 새로운 독립 읽기 작업을 구별; 정확 실행 요청 매핑 미확정 |
| Q37 오류 대응 안내 조회 / Q38 후속 동작 전달 | 의미 계약 있음; 공개 HTTP 연결 미확정 |
| Q39 의견 전달 | 입력 보류 |

## 3. 엔드포인트별 상세 계약

### 대표 등록 요청 순서

편집본 작성/임시 저장(선택) → 사용자가 명시 확정한 LATEST 저장 → 정보 준비(Q28) → 필요한 사용자 보완·외부 인증(새 요청 Q29 등) → 정확한 준비 결과와 현재 조건 확인 → 사용자 결정(Q27) → 승인 결정의 유효성 확인 → 업무 수락(Q33/34/35) → 실제 수행권 및 START 확보 → 외부 실행 → 별도 관측(Q32) 및 결과 판정.

정보가 필요한 외부 변경에는 LATEST 및 승인된 고정 적용값을 사용하고 DRAFT를 직접 실행하지 않는다. 기존 외부 대상만 필요한 조회·삭제는 목적에 필요한 정확 대상과 권한을 확인하며 불필요한 레슨을 강제하지 않는다. 조회는 변경 권한/실행을 뜻하지 않는다. 사용자 행동이 필요하면 현재 요청은 종료한다.

| 구분 | 반환/보존하는 사실 | 보장하지 않는 것 |
| --- | --- | --- |
| PREPARE END | 실제 기록된 준비 항목과 goal_index·basis | 승인·수락·실행 |
| Q27 결정 | 사용자 선택 및 해당 REQUEST 기록 | 유효 승인으로의 확정 |
| ACCEPT_AUTH_DECISION END | 정확 PREPARE END/항목과 승인 유효성 검사; 실제 accepted=true 및 APPROVE | 업무 수락·실행 |
| ACCEPT_EXTERNAL END | Q33/34/35 정확 요청 및 승인 근거별 ACCEPTED/NOT_ACCEPTED 분류 | 수행권·전송·외부 성공 |
| EXECUTE_EXTERNAL START | 정확 수락 END·item_index와 현재 권한에 따른 수행권의 사실 | 외부 제출 또는 성공 |
| VERIFY_EXTERNAL END | 별도 허용 읽기와 정확 근거로 목표 판정 | 심사 승인·공개 등 확인하지 않은 상태 |

한 HTTP 승인 요청에서 결정 검증과 업무 수락을 연결하는 후보는 있으나 내부 사건은 독립이다. 복수 목표의 CREATE/UPDATE/DELETE 분류 및 public acceptance_record_id의 표현은 확정 전 검증 대상이다. 수락되지 않은 목표에 실행 결과를 만들지 않는다.

### 대표 요청·응답 예시

**편집본 저장 — PUT /v2/lessons/{lesson_id}/draft**

요청

```json
{"mode":"CREATE","content":{"profile":{},"lesson":{"title":"기타 레슨"}}}
```

응답

```json
{"lesson_id":"550e8400-e29b-41d4-a716-446655440000","copy":"DRAFT","changed":true}
```

저장과 등록 준비 완료는 별개다.

**업무 승인 — POST /v2/preparations/{preparation_end_id}/acceptance**

요청

```json
{"item_indices":[0],"decision":"APPROVE"}
```

응답

```json
{"decision_record_id":101,"decision":"APPROVE","acceptance_record_id":102,"admissions":[{"goal_index":0,"status":"ACCEPTED"}]}
```

위 예시는 단일 모의 신규 등록의 후보 wire 형식이다. APPROVE 요청만으로 권한을 부여하지 않는다. decision_record_id는 결정 참조이며 실제 승인 검증 END와 수락 기록을 서버가 해결해야 한다. acceptance_record_id는 실제 수락 근거의 공개 참조 후보이지 실행권·START·외부 결과가 아니다. DENY 분기에는 수락 정보가 없다. 복수 종류 목표의 응답 표현·후속 조회·HTTP 상태는 미확정이다.

### 핵심 API의 실행 및 오류 계약

| API | 헤더·경로·본문 | 정상 및 오류 | 실행 규칙 |
| --- | --- | --- | --- |
| 편집본/최신본 저장 | 서비스 세션, JSON, UUID 경로, SaveWireInput | 200/201 후보; 입력 오류·소유자 불일치·CREATE 충돌은 거부 | 정확 본·소유권 확인, 유효 접수 순서, 동일값 무변경 |
| 편집본 삭제 | 서비스 세션, UUID 경로, 선택 impact_ref | PublicDeleteResponse; 만료/권한/영향 조건 위반 시 거부 | 마지막 본 데이터 보존 후 논리 만료 |
| 정보 준비/재준비 | 서비스 세션, goals 또는 정확 준비 END ID·typed corrections | 검토 후보·질문·오류; 공개 HTTP 응답 미확정 | 모델 제한시간 확정 필요, 사용자 응답은 새 요청 |
| 외부 인증 | 서비스 세션, OPEN/FINISH/REFRESH/CLOSE/STATUS/RESTORE 및 해당 필드 | HUMAN_REQUIRED/VERIFIED/REAUTH_REQUIRED/CLOSED/INVALID/UNKNOWN | 정확 access_ref·generation 또는 연결 ID; 실제 인증 확인 |
| 업무 승인/수락 | 서비스 세션, preparation_end_id 경로·선택 항목·결정 | DENY 또는 APPROVE+수락 분류; 외부 성공 아님 | 정확한 권한·값·자료로 승인 검증 후 목표별 수락; 실제 실행 전 수행권·현재 권한 별도 확인 |
| 기록 조회 | 서비스 세션, record_id 경로, GET 본문 없음 | 권한 있는 기록의 진행·결과; 공개 projection 미확정 | 읽기 전용, 기존 기록을 새 작업으로 재실행하지 않음 |

공개 HTTP 계약 미정 항목은 2절에 표시했다. 세부 페이지 처리와 오류 매핑은 미정이다.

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
| GoalCorrection | answers | RB_InputFields (1개 이상 키) | 조건부: answers 또는 inherit_fields 중 하나 이상 필수 |
| GoalCorrection | inherit_fields | array<string (최소 길이 1)> (최소 개수 1, 중복 없음) | 조건부: answers 또는 inherit_fields 중 하나 이상 필수 |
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

전체 중첩 타입·조건부 필드: [JSON Schema](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json). PreparationContinuation·PreparedItem·ResultFrame은 내부 의미 타입이며 공개 응답 형식은 미정이다.

### 주요 공통 식별자

| 타입 | 제약 |
| --- | --- |
| LessonId | UUID 문자열; 작성 시 생성, 최초 유효 저장 시 행 생성 |
| Id | 정수 1~9007199254740991 |
| OpaqueRef | 길이 1~256 문자열; 인증 토큰 자체와 구별 |
| GoalList | Goal 배열, 1개 이상, 중복 없음; goal_index는 해당 요청 배열 위치 |
| Outcome | CONFIRMED / FAILED / NOT_REACHED / UNKNOWN |

### 플랫폼별 업무 계약

| 업무 | 공통 입력 | 구체 준비·승인 및 결과 |
| --- | --- | --- |
| 등록 | CreateGoal: action=CREATE, platform_id, object_kind, lesson_id (모두 필수) | MockReviewedGoal의 크몽·숨고 CREATE 2종; 나머지 5개 플랫폼의 구체 프로필 미정 |
| 수정·갱신 | UpdateGoal: action=UPDATE, target 필수, lesson_id 선택 | 수정값·정확 목표·승인·관측 계약 미완성; 실행 보류 |
| 삭제 | DeleteGoal: action=DELETE, target 필수, lesson_id 선택 | 삭제 대상·영향·승인·관측 계약 미완성; 실행 보류 |
| 조회·확인 | ExternalRead, Q32Input | 정확 조회 대상·독립 관측의 공통 입력; 신규 공개 HTTP 응답 및 플랫폼별 관측 계약 미정 |

ExternalTarget의 platform_id, object_kind, external_id는 모두 필수이며 외부 계정은 검증된 서버 문맥에서 해결한다. GoalCorrection은 goal_index 필수이고 answers(비어 있지 않은 객체) 또는 inherit_fields(비어 있지 않은 배열) 중 하나 이상이 있어야 한다. 배열의 uniqueItems만으로 동일 goal_index 중복을 막지 못하므로 원 요청의 범위·정확 인덱스·중복·충돌을 서버에서 확인한다. Q30Input은 platform_id와 action(READ/CREATE/UPDATE/DELETE) 모두 필수다. Q30의 기존 CapabilityQuery와 신규 필수 필드 연결은 미정이다.

서버는 플랫폼 등록 여부, 플랫폼 ID와 프로필·업무·대상 종류의 일치, 현재 외부 계정·권한, 승인 근거를 확인한다. PlatformId의 문자열 형식 검사만으로 플랫폼 지원을 보장하지 않으며, MockReviewedGoal의 프로필 참조와 플랫폼 ID도 별도로 대조해야 한다. 계약이 미정인 업무는 승인·실행하지 않는다.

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
| Q30 | 플랫폼 지원/조건 조회 | 의미 정의; 공개 query 매핑 미정 | platform_id*: PlatformId; action*: READ / CREATE / UPDATE / DELETE | SupportInfo |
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
| 입력 형식 오류 | 스키마 검증, 오류 반환(HTTP 상태 미정) |
| 미등록 플랫폼·프로필/대상 불일치 | 준비·승인·실행 차단 |
| 구체 업무 계약 미정 | 미지원 또는 미확인 결과 반환, 외부 변경 차단 |
| 권한·승인 부족 | 외부 변경 차단, 오류 반환(HTTP 상태 미정) |
| 저장 충돌 | CREATE 기존 상이값/만료 또는 잘못된 본·권리 차단 |
| 가격 충돌·누락 | 입력 요구 및 문제 반환, 임의 확정 금지 |
| 외부 결과 불명 | 읽기 전용 확인, 불명일 때 추가 쓰기 금지 |

오류 데이터: code, message, 선택 field. 공개 HTTP 오류 응답은 미정이다. 다음은 기존 보호 결과와 가이드의 HTTP 구분을 대조하기 위한 후보 매핑으로, 신규 경로의 채택된 status/envelope가 아니다.

| 조건 | HTTP 매핑 검토안 |
| --- | --- |
| 미인증·만료 | 401 (기존 보호 정책) |
| 인증된 주체의 권한·승인 거부 | 403 후보; 타 소유 대상은 404 비노출 유지 |
| JSON 구문/전송 형식 오류 | 400 후보 |
| 필드·형식·의미 검증 오류 | 422 후보; 정상 처리된 INPUT_REQUIRED 등의 준비 결과와 구별 |
| 현재 조건/저장·승인 기준 충돌 | 409 후보 |
| 시스템 장애·서비스 일시 불가 | 5xx 후보; 외부 결과 UNKNOWN은 HTTP 오류와 별도 업무 결과 |
| 성공·수락 | 200/201 또는 202 후보; 202를 채택할 경우 정확 수락/업무 참조와 진행·종료·실패 조회 계약 선행 |

HTTP 성공과 목표 결과의 성공을 동일시하지 않는다. 공개 projection 확정 전 내부 Error/END/인증 저장소 참조를 그대로 응답하지 않는다.

## 5. Tool 정의 및 실행 계약

| 도구/호출 책임 | 입력 | 성공·실패 및 제한 |
| --- | --- | --- |
| 정보 추출·변환 | 허용 원본·규칙 | 근거 후보 / 모델 오류; 정본 쓰기 없음 |
| 결정적 정보 검증 | 후보·필수값·가격·자료 | 검토안 또는 문제·질문; 사용자 승인 없음 |
| 외부 인증 | 정확 계정·연결·권한 | 검증된 접근 또는 직접 인증 요구; 비밀 노출 없음 |
| 외부 실행 | 수락된 정확 목표·승인·현재 인증 | 시도와 결과 근거; 임의 범위 확대 금지 |
| 결과 확인 | 정확 대상·작업 근거 | 확인/실패/미도달/불명; 조회 중 외부 변경 금지 |

시스템 코드가 권한과 현재 조건을 결정한다. AI 모델은 인증·DB 정본 변경·제출 도구에 접근하지 않는다.

## 6. Timeout·재시도·멱등성

모델·브라우저 호출 제한시간은 미정이다. 기존 모델 비교 시험은 30초 제한으로 수행했다. 자동 재시도는 0회다. 사용자 응답은 새로운 요청으로 처리하며 준비 결과·승인·현재 조건을 재검증한다. 내부 저장은 UUID·본·CREATE/UPDATE 및 접수 순서에 따라 처리한다. 외부 효과는 목표별 단일 수행권과 START 기록을 확정한 후 DB 트랜잭션 밖에서 실행한다. 결과가 불명인 동일 외부 변경은 재실행하지 않는다.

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

명세: [JSON Schema](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [경로 및 호환 명세](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json).
