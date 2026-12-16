# 기능별 데이터 계약 V03 — TASK-071
2026-12-17 · R01 · 상세 설계 후보. V02의 책임·예외 및 보안 규칙 유지. [V02](FUNCTION-IO-V02.md), [요청 분기](REQUEST-BRANCHES-V01.md). 필드명은 논리명이며 HTTP 표현 확정 아님.
## 표기 및 공통 타입
필드:Type = 필수, ? = 선택, 조건부는 행에 명시. 배열은 원소 타입[]; 빈 배열 허용 여부는 의미에 따름. 누락과 null 구별. DB V10/V09/V06.3 규격을 재정의하지 않는다.
| 타입 | 필드 및 제약 |
|---|---|
| AccountId/PlatformId/RecordId | 양의 안전 정수, DB V10 범위 |
| LessonId | UUID |
| Instant | 시간대 포함 시각; wire 형식 후속 |
| Content/Materials/Applied | V09 JSON Schema 직접 참조 |
| Reference | V06.3 JSON Schema 직접 참조 |
| SnapshotKind | draft/latest/applied; 사용자 저장은 draft/latest |
| Purpose | CREATE/UPDATE/DELETE/READ; 해당 기능 허용값 제한 |
| Resource | kind:계정/레슨/플랫폼/작업/실행자원, id?:해당 식별자; 목록은 허용 범위 |
| Principal | kind:USER/SYSTEM, account_id?:AccountId, authority_ref:Opaque; USER 계정 필수, SYSTEM 제한 권한 필수; 서버 생성 |
| Grant | principal:Principal, resource:Resource, action:허용 행위, validity:유효 조건; 서버 검증, 호출자 임의 생성 금지 |
| Opaque | 비어 있지 않은 불투명 참조; 생성·수명·길이 구현 후속 |
| GoogleProof/OwnSession | 자체 인증 증명/세션 불투명 값; 비밀, 로그 금지 |
| WorkRef/ExecutionRef | Opaque; 주체·목적·유효 범위 검증; 외부 인증/세션 참조 아님 |
| ChangeBasis | 대상 식별 + 비교 기준 Opaque; DB version 사용 금지; 원자 비교 방식 후속 |
| AccountView | account_id:AccountId, created_at:Instant, updated_at:Instant, retired_at?:Instant; Google 증명 제외 |
| LessonView | lesson_id:LessonId, snapshots:선택된 V09 저장본 집합, materials:Materials, created_at:Instant, updated_at:Instant, basis:대상별 ChangeBasis; 부재 본은 합성 금지 |
| PlatformView | platform_id:PlatformId, name:string, is_supported:boolean, homepage_url:URL; DB 제약 참조 |
| ReferenceSnapshot | platform_id:PlatformId, reference:Reference, basis:ChangeBasis; 내용 기준과 정의 버전 구별 |
| Target | platform_id:PlatformId, url?:URL, external_id?:string; 기존 대상은 확인 가능한 식별 근거 필수, 신규는 허용 위치/목적 필수; origin/path/redirect 검증 |
| Evidence | observed_at:Instant, target?:Target, facts:안전한 관측 사실[], refs?:Opaque[]; 비밀 제외, 사실과 판단 분리 |
| PreparedInput | purpose:Purpose, target:Target, reference_basis:ChangeBasis, values:플랫폼 입력 후보, validation:제약 검증 결과, impact:예상 영향; R04 값 구조 상세 연계; 실행 가능 후보는 필수 제약 충족 |
| ApprovalScope | principal:Principal, purpose:Purpose, target:Target, input_basis?:정확 후보 식별 기준, reference_basis:ChangeBasis, impact:승인 영향, validity:유효 조건; CREATE/UPDATE 입력 기준 필수; DELETE 정확 대상/영향 필수 |
| AttemptEvidence | attempted:boolean, approval:ApprovalScope, target?:Target, evidence:Evidence[], attempt_error?:안전한 오류; 실제 시도와 효과 판단 구별 |
| VerifiedEffect | outcome:CONFIRMED/PARTIAL/NOT_OCCURRED/UNKNOWN, target?:Target, confirmed_scope?:확인 범위, confirmed_content?:Content, evidence:Evidence[]; 확인/부분은 범위와 근거 필수; L6 소비 시 V09 표현 및 외부 참조 필요 |
| Result<T> | 정상 분기 데이터 T 또는 기능별 예외 분기와 안전한 원인/영향/후속 조치; 효과·저장 불명 구별; 공통 오류 코드 후속 |
| ListQuery | 허용 필터, 범위 제한; 정렬/페이지 방식 후속; 소유 범위 강제 |
| CleanupResult | 자체 권한 차단/자원 정리 각각 확인/실패/불명; 외부 세션 변경 없음 |
## 기능별 필드 계약
각 행 입력은 호출자가 제공하되 Grant/Principal/WorkRef 등 신뢰 값은 요청 제어 또는 내부 생산자만 발급한다. 출력은 Result 분기이며 V02 예외를 유지한다.
| ID | 입력 필드 | 정상 출력 필드 | 조건부 및 소비 주체 |
|---|---|---|---|
| A1 | proof:GoogleProof | account:AccountView, session:OwnSession | 증명 검증 및 계정 확인 후만 발급; UI/요청 제어 |
| A2 | principal:Principal, resource:Resource, action:허용 행위 | grant:Grant | 대상/행위별 인가; 보호 기능 |
| A3 | grant:Grant | account:AccountView | 본인 범위; UI |
| A4 | session:OwnSession | revoked:차단 확인 결과, cleanup:CleanupResult | 이미 종료 구별; 요청 제어/UI |
| A5 | grant:Grant, confirm:boolean | account:AccountView, cleanup:CleanupResult | confirm=true 및 영향 확인; 요청 제어/UI |
| L1 | grant:Grant, content:Content, materials:Materials, kind:SnapshotKind | lesson:LessonView | draft/latest만, 최초 본 원자 생성; UI |
| L2 | grant:Grant, lesson_id?:LessonId, query?:ListQuery, kinds?:SnapshotKind[] | lesson:LessonView 또는 lessons:LessonView[] | ID/목록 조건 중 하나; UI/D2/Q08 |
| L3 | grant:Grant, lesson_id:LessonId, content:Content, materials:Materials, basis:ChangeBasis | lesson:LessonView | draft 및 자료 참조 원자 정합; UI |
| L4 | grant:Grant, lesson_id:LessonId, content:Content, basis:ChangeBasis | lesson:LessonView | 명시 latest 저장, 기존 자료와 정합; UI |
| L5 | grant:Grant, lesson_id:LessonId, scope:SnapshotKind 또는 ALL, basis:ChangeBasis, confirm:boolean | deleted_scope:삭제 범위, retired:boolean | 명시 삭제, 마지막 본 논리폐기; UI |
| L6 | grant:Grant, lesson_id:LessonId, effect:VerifiedEffect, basis:ChangeBasis | lesson:LessonView | 내부 권한, 확인된 효과/외부 참조만; 삭제/부분 표현 미확정; Q13/Q15 |
| L7 | grant:Grant, lesson_id:LessonId, action:ADD/UPDATE/REMOVE, material:V09 자료 참조, basis:ChangeBasis | materials:Materials, basis:ChangeBasis | 변경/삭제 기존 참조 식별 필수; 물리 파일 계약 후속; UI |
| P1 | query:ListQuery, grant?:Grant | platforms:PlatformView[] | 공개 범위만 무인가; UI |
| P2 | platform_id:PlatformId, purpose:Purpose, target?:Target | snapshot:ReferenceSnapshot | 목적별 대상 필요 시 필수; D2/D3/D1/P3 |
| P3 | grant:Grant, snapshot:ReferenceSnapshot, observation_scope:허용 관측 범위 | changed:boolean, candidate?:Reference, evidence:Evidence[] | 변경 시 후보/근거 필수; R03 연계; 자동 적용 금지 |
| P4 | grant:Grant, platform_id:PlatformId, candidate:Reference, evidence:Evidence[], basis:ChangeBasis | snapshot:ReferenceSnapshot | 검증/승인된 후보, 권한 미확정; P2 |
| D1 | grant:Grant, platform_id:PlatformId, target:Target, execution:ExecutionRef, snapshot:ReferenceSnapshot | target:Target, observations:Evidence[] | 기존 대상 확인 및 허용 읽기; UI/후속 준비 |
| D2 | grant:Grant, content:Content, materials:Materials, snapshot:ReferenceSnapshot, purpose:Purpose, target:Target | prepared:PreparedInput | CREATE/UPDATE 입력 변환; 보완 분기는 부족 정보/제약 근거 반환; D3 |
| D3 | grant:Grant, prepared?:PreparedInput, target:Target, purpose:Purpose, confirm:boolean, reference_basis:ChangeBasis, impact:승인 영향 | approval:ApprovalScope | CREATE/UPDATE prepared 필수, DELETE 영향 필수; confirm=true; D4~6 |
| D4 | grant:Grant, work:WorkRef, approval:ApprovalScope, prepared:PreparedInput, execution:ExecutionRef | attempt:AttemptEvidence | CREATE 및 수락 범위 일치; D7 |
| D5 | grant:Grant, work:WorkRef, approval:ApprovalScope, prepared:PreparedInput, target:Target, execution:ExecutionRef | attempt:AttemptEvidence | UPDATE 및 정확 기존 대상; D7 |
| D6 | grant:Grant, work:WorkRef, approval:ApprovalScope, target:Target, execution:ExecutionRef | attempt:AttemptEvidence | DELETE 및 정확 영향; D7 |
| D7 | grant:Grant, target?:Target, approval?:ApprovalScope, attempt?:AttemptEvidence, observation_scope:허용 관측 범위, execution:ExecutionRef | effect:VerifiedEffect | target 또는 확인 가능한 승인 범위 필수; 시도 오류에도 확보 사실 전달; L6/Q13/Q15 |
| D8 | grant:Grant, platform_id:PlatformId, work:WorkRef, purpose:Purpose, execution?:ExecutionRef | availability:AVAILABLE/USER_AUTH_REQUIRED | 확인 불가/거절 별도; 인증 비밀 전달 없음; D1/D4~7/요청 제어 |
| O1 | grant:Grant, event_type:REQUEST/RESPONSE/TASK/END, facts:안전한 사건 데이터, record_refs:RecordId[] | record_id:RecordId | DB V10 참조 제약; 세부 data/action은 operations 후속; 요청 제어 |
| O2 | grant:Grant, query:ListQuery, record_id?:RecordId | records:권한 필터된 작업기록[] | 민감정보 제거; Q08/Q14/Q15 |
| N1 | grant:Grant, event_class:운영 사건 분류, occurred_at:Instant, impact:영향 범위, evidence:Evidence[], work?:WorkRef, record_id?:RecordId | delivery:CONFIRMED/FAILED/UNKNOWN | 시스템 권한, 기록 실패 시 ID 불필요; 재귀 금지; 운영 대응 |
## 공통 연결 제약
- A2 Grant는 보호 기능 입력에 일치해야 한다. A1/A4 자체 인증과 D8 외부 인증 조건은 별개.
- D2 후보/규격/영향과 D3 승인 및 D4~6 실행 입력이 동일해야 한다. 변경 시 재검증/재승인. 후보 보존 방식 미확정.
- D4~6은 시도 사실 생산자, D7은 효과 판단 생산자. 오류 분기에도 확보한 시도 근거를 잃지 않는다. D7 확인 범위만 L6에 전달; V09 표현 불가 시 임의 갱신 금지.
- O1 기록 ID와 WorkRef 구별. 기록/응답 실패는 외부 효과를 바꾸지 않는다. N1은 원래 업무 결과와 독립.
- 입력 크기, URL 허용 범위, 자료 제한, 권한, AI 데이터/명령 분리, 민감정보 제외는 V02 유지. 외부 인증정보 서버 미전송, 자체 실행 자원만 정리.
## 미결
PreparedInput.values/validation/impact, 관측 범위, 안전한 사실, 승인 비교 및 참조 수명은 R03~05 및 프로토콜 교차 검증 대상. ListQuery 페이지 방식, 수치 제한, 오류 코드, operations data, 활성 상태 출처, G03/G04/G07/G09 미확정. 논리 필드 후보이며 wire schema 또는 구현 검증 완료 아님. DB/main 변경 없음.
