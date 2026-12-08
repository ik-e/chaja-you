# 찾아you · API 설계 문서

> DLV-03 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

## 1. 공통 계약

기존 제품 HTTP 계약과 새 domain 계약을 구분한다. 아래는 설계 변경 후보이며 실제 클라이언트/서버 전환이 완료되지 않았다. 모든 요청은 독립적으로 현재 계정·소유·권한·목표·입력 조건을 확인한다. 사용자 입력·승인 대기 중 실행 상태를 계속 유지하지 않는다. SSO 검증 후 서비스 계정이 생성/연결되며 외부 인증·보존·업무 승인은 별도다.

- 내부 일반 저장: 레슨 UUID와 대상 본, CREATE/UPDATE 명시. 신규 UUID 최초 유효 저장 시 DB 행 생성. CREATE가 기존 본과 동일하면 무변경, 다른 값/만료 레슨이면 충돌. UPDATE는 정확 owner·활성 본을 확인하고 접수 순서로 처리.
- 준비·보완: PREPARE END로 필요한 결과를 한 번 기록; 후속 보완과 승인에는 정확 END 및 항목/수정값 참조. 승인 화면은 실제 제출 대상·값·권리·자료 전체를 보여야 한다.
- 외부 변경: 정확한 승인·현재 조건·외부 목표를 검증한 뒤 단일 실행권을 확보한다. 외부 효과가 불명이면 추가 쓰기 차단 및 독립 조회.
- HTTP 401(인증 없음/만료), 타 소유 대상 비노출 및 404 정책은 기존 유효 경계. 새 응답별 HTTP 상태·DTO·오류 코드는 실제 전환 검증에서 확정. 내부 기록 전체와 비밀 저장 위치 참조를 공개하지 않는다.
- 기존 범용 키/영수증 기반 wire는 호환 어댑터와 전환 검증 전 삭제 금지. 새 후보의 기능별 정확 식별 보호는 유지한다.

## 2. 기존 40개 API 전수 변경표

| ID | 기존 HTTP | 처분 | 후속 경로 후보 | 변경 사유 | 후속 상태 |
| --- | --- | --- | --- | --- | --- |
| W01 | POST /v1/works | CHANGE | POST /v2/preparations | 준비 요청 및 결과 종료. 기존 WorkCreate request_key 필수 제거 후보, 원래 WorkView compatibility. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| W02 | PATCH /v1/works/{work_id} | CHANGE | POST /v2/preparations/{preparation_end_id}/reprepare | 후속 입력/새 준비; exact basis 보호 유지, 단일 persistent PREPARING worker 아님. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| W03 | POST /v1/access-contexts/authentication | CHANGE | POST /v2/external-auth | 임시 원격 auth 기존 OPEN/FINISH/REFRESH/CLOSE/STATUS 유지; 보존 동의/복원/철회 타입 추가 검증, 범용 key 의무 대체. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| W04 | POST /v1/works/{work_id}/acceptance | CHANGE | POST /v2/preparations/{preparation_end_id}/acceptance | 정확 준비/승인+goal, 원자 수락/단일 수행권; no mandatory generic key, exact partition. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| W05 | GET /v1/works/{work_id} | PROJECTION | GET /v2/operations/{record_id} | work/record ref 기존 경로 유지 후보, 실제 실행 대기와 사용자 행동 필요 결과 구별. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| W06 | GET /v1/works | PROJECTION | GET /v2/operations | 목록/필터 기존 목적 유지, PREPARING 등 표현 검토. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A01 | POST /v1/accounts | REPLACE | GET /v2/auth/google/start | Google OIDC 시작/콜백/최초 이용 조건, 기존 ID/PW 가입 대체. 정확 경로 미확정. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A02 | POST /v1/sessions | REPLACE | GET /v2/auth/google/callback | Google 검증 subject와 서비스 세션, 구체 경로 미확정. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A03 | POST /v1/account-recovery | REPLACE | GET /v2/auth/google/start?purpose=REAUTH | 자체 복구 대체; Google 재인증/계정 이관 조건, 구체 경로 미확정. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A04 | DELETE /v1/sessions/current | KEEP | DELETE /v1/sessions/current | 서비스 세션 종료; 외부 보존 철회/업무 취소와 구분. | REUSE_VERIFY |
| A05 | GET /v1/account | PROJECTION | GET /v2/account | 설정/서비스 계정 view, 비밀 아닌 위치 범주만 노출. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A06 | PATCH /v1/account | HOLD | PATCH /v1/account | Q06 설정 변경 미정; 기존 지원 범위 확대 금지. | HOLD |
| A07 | GET /v1/lessons | PROJECTION | GET /v2/lessons | 목록/빈 레슨, 기존 DraftSummary 세대/ID 필드 호환. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A09 | GET /v1/lessons/{lesson_id} | PROJECTION | GET /v2/lessons/{lesson_id} | 3본과 자료/빈 레슨, 기존 응답 호환. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A10 | GET /v1/lessons/{lesson_id}/draft | PROJECTION | GET /v2/lessons/{lesson_id}/draft | DraftRead token/generation/basis 의존 제거 후보; wire adapter. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A11 | PUT /v1/lessons/{lesson_id}/draft | CHANGE | PUT /v2/lessons/{lesson_id}/draft | DRAFT 내용과 기존 lesson ID 또는 신규 식별 참조; 접수 순서. save_token 필수 제거 후보. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A12 | POST /v1/lessons/{lesson_id}/latest | CHANGE | POST /v2/lessons/{lesson_id}/latest | 명시 LATEST 입력/선택 본, 기존 FROM_DRAFT 등 정확 승인된 값 보존, key 제거 후보. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A13 | DELETE /v1/lessons/{lesson_id}/draft | CHANGE | DELETE /v2/lessons/{lesson_id}/draft | 정확 편집본 삭제, 빈 레슨 허용; 다른 본 유지. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A14 | POST /v1/materials | CHANGE | POST /v2/materials | 기존 자료 업로드/권리 확인 유지, 임시 업로드 refs와 최초 저장/immutable asset 연결, key 의무 재검토. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A15 | GET /v1/commands/{kind} | CHANGE | GET /v2/operations/{record_id} | 기존 kind/key lookup 호환 유지; 신규 operation ID/선택 기능별 ref 조회 대체 후보. 동일 저장을 재수행하지 않음. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A16 | GET /v1/platforms | KEEP | GET /v1/platforms | 플랫폼 지원 조회 목적 유지. | REUSE_VERIFY |
| A17 | GET /v1/lessons/{lesson_id}/work-summary | PROJECTION | GET /v2/lessons/{lesson_id}/work-summary | 작업/반영 summary는 필요한 기록/현재 상태에서 도출. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A18 | GET /v1/lessons/{lesson_id}/applied | PROJECTION | GET /v2/lessons/{lesson_id}/applied | 확인 시점 사실/대상, 현재 확인과 과거 사실 구별. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A19 | GET /v1/external-accounts | PROJECTION | GET /v2/external-accounts | 외부 연결 목록/정확 계정과 비밀 없는 접근 view; 단일 위치 ref와 관계 구별. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A20 | POST /v1/external-accounts | CHANGE | POST /v2/external-accounts | 실제 검증 계정/동의/현재 관계, key 의무 재검토. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A21 | POST /v1/external-accounts/{account_id}/disconnection | CHANGE | POST /v2/external-accounts/{connection_record_id}/disconnection | 정확 연결 해제와 실제 인증 차단/정리, 현재 영향 승인 및 기존 ref. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A22 | POST /v1/target-discovery | CHANGE | POST /v2/target-discovery | 발견/read exact scope, 불필요 key 의무 제거 후보. 조회는 외부 변경 아님. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A23 | POST /v1/lessons/{lesson_id}/targets | CHANGE | POST /v2/lessons/{lesson_id}/targets | 대상·정확 관계 식별/승인, 키 의무 제거 후보. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A24 | POST /v1/lessons/{lesson_id}/targets/{target_id}/disconnection | CHANGE | POST /v2/lessons/{lesson_id}/targets/disconnection | 정확 연결 해제 및 현재 영향, 키 의무 제거 후보. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A25 | GET /v1/works/{work_id}/history | PROJECTION | GET /v2/operations/{record_id}/history | 내부 참조 전부 노출 필요 없음; 기존 기록/결과 의미와 권한. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A26 | GET /v1/lessons/{lesson_id}/deletion-impact | KEEP | GET /v1/lessons/{lesson_id}/deletion-impact | 정확 레슨 삭제 영향 조회. | REUSE_VERIFY |
| A27 | POST /v1/lessons/{lesson_id}/retirement | CHANGE | POST /v2/lessons/{lesson_id}/retirement | 레슨 논리 종료와 보호 참조/현재 영향 승인, 키와 일반 base 의무 재검토. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A28 | GET /v1/account/deletion-impact | KEEP | GET /v1/account/deletion-impact | 계정 종료 영향 조회. | REUSE_VERIFY |
| A29 | POST /v1/account/retirement | CHANGE | POST /v2/account/retirement | 계정 종료, 접근 차단/보존 폐기 분리, 현재 영향 ref. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A30 | POST /v1/access-contexts/{access_id}/revocations | CHANGE | POST /v2/external-auth/revocations | 접근/보존 철회 종류 및 정확 ref, 폐기 확인 별도. | NEEDS_EXACT_HTTP_BINDING_AND_RUNTIME_TEST |
| A31 | GET /v1/targets/{target_id}/deletion-impact | KEEP | GET /v1/targets/{target_id}/deletion-impact | 외부 정확 삭제 영향 조회, 인증 유효/권리 재확인. | REUSE_VERIFY |
| A32 | GET /v1/targets/{target_id}/observations/latest | KEEP | GET /v1/targets/{target_id}/observations/latest | 저장된 관측 조회(현재 외부 확인과 구별). | REUSE_VERIFY |
| A33 | GET /v1/external-accounts/{account_id}/disconnection-impact | KEEP | GET /v1/external-accounts/{account_id}/disconnection-impact | 연결 해제 영향 조회. | REUSE_VERIFY |
| A34 | GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact | KEEP | GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact | 대상 해제 영향 조회. | REUSE_VERIFY |
| A35 | POST /v1/lesson-structure | KEEP | POST /v1/lesson-structure | 정보 구조화 결과 반환; 일시 작업, 반복 허용 및 부하 제한. | REUSE_VERIFY |

기존 route를 새로 40개 별도 구현하라는 뜻이 아니다. 경로/메서드 및 public wire DTO는 저자 후보이며 채택 전. 상세 필수 필드/응답·transaction·adapter rule: [api-transition-v02.json](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json).

## 3. 39개 사용자 요청과 입력·출력

* = 해당 registry의 최상위 required. 출력은 의미 타입이며 HTTP 응답 스키마와 동일하다고 간주하지 않는다. Q06·Q39의 HOLD 유지.

| 요청 | 행동 | 입력 필드 후보 | 출력 의미 타입 | 상태 |
| --- | --- | --- | --- | --- |
| Q01 | Google 로그인 |  | SubjectContext, OnboardingRequired | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q02 | 최초 이용 결정(동의/거절) |  | OnboardingDecision, SubjectContext? | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q03 | Google 재인증 | purpose* | SubjectContext | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q04 | 로그아웃 |  | SessionEnded | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q05 | 자신의 계정/설정/연결 조회 |  | AccountView | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q06 | 설정 수정 | — | AccountView | HOLD_NO_DEFINED_PAYLOAD |
| Q07 | 외부 계정 연결 | platform_id*, connection_ref* | AccountView, AccessEvaluation | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q08 | 외부 계정 연결 해제 | platform_id*, connection_record_id*, impact_ref | AccountView, Impact | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q09 | 계정 삭제 | confirm*, impact_ref | AccountView, Impact | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q10 | 신규 레슨 임시저장 | content*, upload_refs, lesson_id* | LessonSaveReceipt | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q11 | 신규 레슨 확정 저장 | content*, upload_refs, lesson_id* | LessonSaveReceipt | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q12 | 레슨 목록 조회 |  | LessonList | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q13 | 레슨 저장본 조회 | lesson_id*, copy | LessonData | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q14 | 기존 편집본 저장 | lesson_id*, content*, upload_refs | LessonSaveReceipt | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q15 | 기존 레슨 최신본 확정 | lesson_id*, content*, upload_refs | LessonSaveReceipt | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q16 | 외부 등록물 연결 |  | TargetRef, ReflectionResult | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q17 | 외부 등록물 연결 해제 |  | BindingEnd | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q18 | 외부 등록물 재연결 |  | TargetRef, ReflectionResult | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q19 | 편집본 삭제 | lesson_id*, impact_ref | DraftDeleteEnd | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q20 | 레슨 삭제 | lesson_id*, impact_ref | Impact | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q21 | 다른 레슨/외부 정보 가져오기 | source*, fields | ImportCandidate | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q22 | 외부 인증 | platform_id*, connection_record_id | AccessRef, RuntimeContext | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q23 | 외부 인증/접근/보존 종료 | platform_id*, approval_record_ids, access_ref, connection_record_id | Impact | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q24 | 외부 접근 권한 결정 |  | GrantDecision | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q25 | 인증 정보 보존 권한 결정 |  | GrantDecision | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q26 | 인증 정보 전달 권한 결정 |  | GrantDecision | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q27 | 외부 변경 권한 결정 | preparation_end_id*, item_indices*, decision*, consent_refs | GrantDecision | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q28 | 외부 업무 정보 준비 | goals* | PreparationContinuation | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q29 | 외부 업무 정보 재준비 | preparation_end_id*, corrections* | PreparationContinuation | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q30 | 플랫폼 지원/조건 조회 | platform_id*, action* | SupportInfo | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q31 | 외부 대상 목록/상세/상태 조회 |  | Observation, QueryResult | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q32 | 외부 변경 결과 확인 | original_start_id* | EffectVerdict, ReflectionResult? | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q33 | 외부 관리 대상 생성 | goals*, approvals | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q34 | 외부 정보/상태 수정 | goals*, approvals | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | INPUT_DEFINED_BUT_NEW_TYPED_MUTATION_APPROVAL_SUPPORT_HOLD |
| Q35 | 외부 관리 대상 삭제 | goals*, approvals | Admission, AcceptedGoals, EffectVerdict[], ReflectionResult[] | INPUT_DEFINED_BUT_NEW_TYPED_MUTATION_APPROVAL_SUPPORT_HOLD |
| Q36 | 현재 처리 과정/기존 요청 결과 조회 | record_id* | ProgressView | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q37 | 오류 대응 안내 조회 | record_id* | Impact, AllowedResponse | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q38 | 후속 동작 전달 | original_record_id*, next_request_ref* | CommandDecision, RoutedResult | CANDIDATE_INPUT_SHAPE; output semantic signature; runtime guards required |
| Q39 | 의견 전달 | — | FeedbackReceipt | HOLD_NO_DEFINED_PAYLOAD |

[39 요청별 분기·기록·입출력](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json) 및 [JSON Schema 정의 레지스트리](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)에 상세 타입·제약. 37 입력 후보, Q06/Q39 HOLD. Q별 입력·출력 JSON Schema 전수 검증/실제 HTTP DTO 합치 검증은 미완료다.

## 4. 대표 입출력 예시

다음은 개별 domain 데이터 예시이지 공개 HTTP wire 확정이나 실제 관측값이 아니다.

```json
{"preparation_end_id":123,"item_indices":[0],"decision":"APPROVE"}
```
Q27: 준비 END 123의 첫 항목 승인. 실제 ready, 계정·목표·자료·승인 범위 일치 및 수락을 별도 확인. 임의 승인 ID나 데이터로 실행하지 않는다.

```json
{"outcome":"UNKNOWN","errors":[],"effects":[],"evidence":[]}
```
ResultFrame의 구조 예시; 관측 근거가 없는 불명 결과로 외부 성공을 단정하지 않는다. 실제 업무별 필수 근거/오류/효과 타입과 일치해야 한다.

| 의미 타입 | 필드 및 타입 |
| --- | --- |
| Q10Input | content*: Content; upload_refs: array; lesson_id*: LessonId |
| Q11Input | content*: Content; upload_refs: array; lesson_id*: LessonId |
| Q14Input | lesson_id*: LessonId; content*: Content; upload_refs: array |
| Q15Input | lesson_id*: LessonId; content*: Content; upload_refs: array |
| Q27Input | preparation_end_id*: Id; item_indices*: array; decision*: Decision; consent_refs: array |
| Q28Input | goals*: GoalList |
| Q29Input | preparation_end_id*: Id; corrections*: array |
| PreparationContinuation | preparation_end_id*: Id; items*: array |
| ResultFrame | outcome*: Outcome; errors*: array; effects*: array; evidence*: array |
| Error | code*: string; message*: string; field: string |

## 5. 도구·트랜잭션·오류

도구 호출은 목적별 포트로 제한한다: 정보 준비/검증, 인증 확인, 외부 조회 및 승인된 변경, 독립 관측. 모델의 후보는 정본 쓰기·인증·제출 권한이 아니다. DB 트랜잭션 밖에서 모델·브라우저 I/O 수행. 실제 외부 진입 전에 최소 durable START/claim을 커밋하고 불명 시 실행 금지. 모델 오류·시간 제한·충돌은 원인 및 필요한 후속 행동을 반환. 자동 재시도 0(신규 후보 정책), 복구 읽기와 신규 변경 분리; 오래된 30초 등 구체 시간 제한은 유효한 기존 실행 계약 및 신규 실제 구현 검증에서 확인.

## 6. 검증 경계

과거 RB-03 40개 API 설계는 [기존 상세 API 설계서](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/step2/submission-rb03/API_%EC%84%A4%EA%B3%84_%EB%AC%B8%EC%84%9C.md) 참조. 현재 분류·정확한 후속 HTTP 바인딩, Google callback/session, pagination, 공용 error status, schema instance 및 구제품 호환·회귀는 검증 필요. 현행 MOCK 경로의 통과를 새 API 수용으로 간주하지 않는다.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
