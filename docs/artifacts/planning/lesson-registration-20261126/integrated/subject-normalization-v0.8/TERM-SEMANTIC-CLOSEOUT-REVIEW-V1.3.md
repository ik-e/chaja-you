# 용어 정규화 V1.3 — 의미 보완·사용자 검토 원장

기준 커밋 `cccf713ecca997bafbc96b4a8c59a6fae2673cc2`. R01 검토 후보. **최종 승인 불가(정의/동작 개별 의미 검증 및 공식 근거 미완료)**. 기존 정본·DB·API·구현·실제 외부 실행 변경 없음.

## 1. 현재 상태 및 이번 작업
- V1.2의 155개 정의 프로필 및 V1.1의 228개 동작 의미 후보를 Markdown 원문에서 각각 전수 추출/ID 중복 검사; 60개 축(상태 23개), 58개 추가 동작, 330개 행동 추적, 34개 피처, 44개 플랫폼 업무, 258개 이전 계약은 V1.2 확인 자료에서 보존.
- 아래 R13-01~12는 의미 보완 계약 및 범위 처분 후보. 정확한 공통 유형화, 대상/값/판정 분리, 상태·권한·효과 검증 기준을 보완함. **1,123개 개별 동작 계약의 재바인딩이나 실행 검증을 완료한 것으로 보지 않음**.
- 2MB 안팎의 `term-action-contracts-v1.2.json` 및 `term-definition-contracts-v1.2.json`은 연결 도구가 빈 본문 또는 크기 제한 오류를 반환. 기계 정본의 원문 전수 의미 검사 불가. 원문을 불완전하게 읽고 수정하지 않음. 다음 검증은 기존 계약을 1MB 미만 단위로 분할 조회 가능한 환경에서 진행.
- 전수 목록: [검토 색인](./TERM-REVIEW-INDEX-V1.3.md). 기계 검토 후보: [검토 원장 JSON](./term-review-overlay-v1.3.json).

## 2. 검토 대상 분류
| 검토 그룹 | 기존 V1.2 프로필 수 |
|---|---|
| 01 자체 계정·인증 | 12 |
| 02 공통 근거·규칙·오류 | 3 |
| 03 자료·권리·공개 | 25 |
| 04 레슨 원본·편집 | 26 |
| 05 외부 계정·접근 | 12 |
| 06 외부 플랫폼별 참조 | 25 |
| 07 플랫폼 대상·규격·연결 | 7 |
| 08 업무 준비·입력안 | 11 |
| 09 승인·수락·실행 | 7 |
| 10 관측·결과·후속 | 8 |
| 11 권리 요청·운영 | 8 |
| 12 미채택·별도 확장 | 11 |

그룹은 탐색을 위한 의미별 색인이며 타입 재분류와 독립 객체/테이블 채택이 아니다. 155개의 기존 ID 및 정의 유지. 별도 신규 정의/문맥/관계 및 404 원자값·70 필드는 V1.2 원문 참조.

## 3. 의미 보완 계약 12개
### R13-01
- 대상: S.HUMAN, SYS.CHAJAYOU, SYS.EXTERNAL_PLATFORM, VAL.ACTOR_REF, REL.ROLE_ASSIGNMENT
- 기준: V01, V03, V07
- 권장: 유형 3개 유지. 강사/운영 담당자/대리인은 사람의 역할 부여 관계, 계정은 객체, 로그인/인증은 처리 문맥·판정. ACTOR_REF의 binding 자유 문자열을 실행 계약에서 금지.
- 계약: HUMAN(actor_ref, verified_owner_or_authority_context, role_binding); INTERNAL(system_id, service_authority); EXTERNAL(platform_id, system_id, official_evidence). 수행자 분류와 인증·역할·권한을 직교 분리. 역할은 사람이 단일 고정 상태값으로 갖는 것이 아니라 대상과 기간을 갖는 관계이며, 권한은 동작·대상·시점별 판정.

### R13-02
- 대상: OBJ.MATERIAL_*, REL.USE_*, OBJ.RIGHT_*, OBJ.DISCLOSURE_*
- 기준: V01, V02, V04, V05, V16, V17
- 권장: 자료 6종×4개 개념을 4개 유형화 후보로 묶고 24개 기존 ID 보존. 개념 병합이 자료 종류 간 교환이나 테이블 수 확정을 뜻하지 않음.
- 계약: MATERIAL(kind, material_id, owner, content, source, created_at); USE(kind, use_id, material_ref, parent_scope, slot, purpose, position); RIGHT_STATEMENT(kind, statement_id, material_ref, actor_ref, purpose, scope, statement, at); DISCLOSURE_DECISION(kind, decision_id, material_ref, actor_ref, purpose, scope, decision, at). kind=TEXT|IMAGE|VIDEO|AUDIO|DOCUMENT|URL. TEXT→text, URL→url, 나머지→검사된 해당 file payload. REL.USE의 material/right/disclosure kind 일치 및 scope/owner 일치. 권리 진술≠법적 허용, 공개 결정≠실제 공개, 연결 해제≠자료 제거. 기존 24개 세부 제약을 subtype별 상속; 매핑 전 동작 확정 금지.

### R13-03
- 대상: OBJ.CURRICULUM, OBJ.FAQ, OBJ.PORTFOLIO, OBJ.PACKAGE, OBJ.EXTRA_OPTION, REL.CONTAINS, VAL.TARGET_SELECTOR
- 기준: V03, V04, V05, V09
- 권장: 반복 항목의 순번·내용·revision을 독립 identity로 사용하지 않는다. 부모 및 item id 식별, revision은 동시성 확인값.
- 계약: parent_scope(type, owner, parent_id) + item_type + item_id; version은 해당 값 조회/수정 조건, position/sequence는 변경 가능 데이터. 신규 항목은 정확 부모와 생성 요청/slot; 실제 생성 후 item_id 부여. 공식 외부 native identity 미확정 시 내부 추정 id로 외부 쓰기 금지.

### R13-04
- 대상: VAL.TARGET_SELECTOR, VAL.NEW_TARGET_SLOT, VAL.FIELD_SELECTOR, VAL.SCOPED_FIELD_VALUE, VAL.CHECK_SCOPE
- 기준: V03, V04, V07, V09, V11
- 권장: 동작의 대상과 입력·근거·문맥·규칙·출력을 분리하고 정확 대상의 타입 합집합을 동작 변형마다 열거. 기존 대상이 없는 생성에는 생성 위치/요청을 사용.
- 계약: existing_target = discriminated(type, exact identity, revision if mutation); create_target = discriminated(new_internal_request|new_external_slot, parent/owner, exact type, request_key); field_target = exact parent selector + field id + optional repeat item selector + applicable spec version. target selector에 generic text만 사용 금지. evidence는 대상과 분리; mutation target 및 guard에 권한/버전 명시. 대상 집합이 비어 있는 계약은 승인 금지.

### R13-05
- 대상: VAL.SCOPED_FIELD_VALUE, ST.FIELD_PRESENCE, ST.FIELD_EDIT_INTENT, N.B.CHECK_REQUIRED, N.B.CHECK_FORMAT, N.B.SET_EDIT_VALUE
- 기준: V01, V04, V08, V09, V11
- 권장: 후보/입력값 부재에 대한 동작은 존재하는 필드 슬롯을 대상으로 함. 값 부재·빈 목록·0·빈 문자열·제거 의도를 혼합하지 않는다.
- 계약: Presence = ABSENT|PRESENT(typed_value); Edit = KEEP | SET(typed_value) | CLEAR (nullable/removable only) | REPLACE_LIST(list, including []) | ADD_ITEM(item or exact slot) | REMOVE_ITEM(item_id). no implicit null-delete; required check reads ABSENT and can emit MISSING without creating value; format check on absent yields SKIPPED/NOT_APPLICABLE by rule, not fabricated valid value. 조건·목록 의미는 필드별 공식 규격. 70개 absence flag에 적용할 검증 템플릿이며 개별 재바인딩 미완료.

### R13-06
- 대상: OBJ.EXT_*, VAL.EXTERNAL_TARGET_REF, OBJ.TARGET_OBSERVATION, REL.LESSON_LINK
- 기준: V01, V03, V05, V15, V16
- 권장: 25개 외부 후보를 독립 내부 저장 객체로 계산하지 않고 외부 참조 subtype으로 보존. 상품/프로필/게시물, 관계, 반복 항목, 게시판/분류 역할을 구별.
- 계약: Reference=(platform, native_type, official identity, required parent, applicable account, evidence). external owner 필수 여부는 subtype별 규칙. 기존 외부 대상 식별 불명 시 target_observation만 기록, stable reference 생성/등록물 연결/쓰기 금지. 게시판/분류는 destination selector로 사용하며 강사 소유 등록물 아님. native identity/관계 cardinality 25건 공식 근거 대기.

### R13-07
- 대상: OBJ.LESSON, OBJ.NEW_EDIT, OBJ.EXISTING_EDIT, OBJ.SNAPSHOT, VAL.FROZEN_INPUT, OBJ.ACCEPTED_EXECUTION
- 기준: V04, V06, V13, V16
- 권장: 최신 저장 원본과 현재 편집만 관리. 승인 입력의 고정 정보는 수락 업무에 필요한 부분으로만 보존. 이력 조회용 별도 전체 과거본 금지.
- 계약: lesson_id 불변, revision은 증가 버전; 편집 id/base_revision/owner 격리. 승인·수락은 정확 목표별 입력 값, 사용 자료의 안정 참조/버전·digest, 규칙 버전 및 승인·요청 키를 고정. 동일 고정 정보 중복 정본 금지(보유 구조는 DB 단계에서 결정). 원본 수정과 기존 수락 목표의 승인 입력은 독립.

### R13-08
- 대상: ST.COMMAND_COMMIT, ST.WORK_LIFECYCLE, ST.WRITE_ATTEMPT_PHASE, ST.PREP_PHASE, ST.EXTERNAL_ACCESS_PHASE, ST.VIEWER_GRANT_LIFECYCLE
- 기준: V06, V10, V11, V12, V13
- 권장: 처리 종료와 결과 판정의 분리 유지. 실제 효과 불명에서 임의 실패·미발생 확정·새 요청 금지.
- 계약: command key=owner+kind+target/new slot+idempotency key+payload digest. COMMITTED only verified effect; REJECTED only rejection and no effect confirmed; NO_COMMIT_PROVEN only delayed commit fenced. WORK ENDED≠all goals succeeded. WRITE ENDED≠external effect. PREP ASSESSED≠READY. Grant CONSUMED≠session valid; 접근 차단과 자원 폐기 판정 분리. 조건부 미채택 전이 4개는 기본 그래프에서 제외.

### R13-09
- 대상: OBJ.OBSERVATION, OBJ.EFFECT_RESULT, JDG.LAST_OBSERVATION, VAL.GOAL_RESULT, OBJ.JOB_RESULT
- 기준: V01, V08, V10, V11, V13
- 권장: 관측 기록과 효과 판정, 업무 결과, 최근 관측 파생값을 분리; 성공 상태를 직접 SET 하지 않음.
- 계약: goal_result discriminated by work kind: WRITE→exact attempt/effect evidence, READ→observation set, GUIDANCE→verified internal draft/guide. Keep explicit not attempted, blocked, unknown, confirmed no effect, confirmed effect (partial only when independent steps assessed); official receipt/review/publication/recruitment values separate. User report cannot substitute independent observation. No new write for successful/unknown effect area.

### R13-10
- 대상: UA-223, UA-267, F05, F23, F24, SC-04
- 기준: V14, V15, V16
- 권장: 두 미매핑 행위의 범위 처분 권장: UA-223 기본 제외(전체 과거 원본 이력 별도 열람); UA-267 조건부 보류(이력 다운로드).
- 계약: 저장·현재 revision·정확 수락 업무 이력 조회는 기본 유지. 원본 전체 과거 버전 보존 및 다운로드는 정본에서 필수 아님. 권리 요청에 필요한 별도 데이터 제공 경로와 일반 업무 이력 다운로드 기능을 혼동하지 않음. 사용자 승인 전 2건 disposition 원장을 변경하지 않음.

### R13-11
- 대상: E01, E02, E03, E04, E05, SC-08, OBJ.OPS_NOTICE_DELIVERY
- 기준: V07, V14, V15
- 권장: 자동 모니터링/장기 인증 22개 조건부 확장 행동을 기본 실행 그래프에서 제외. 내부 운영 기준 미달 전달은 별개 기본 안전·품질 경로.
- 계약: 운영 담당자는 별도 주체 타입 아님. 최소 사건·근거·수신 범위 전달, 전달 성공/실패/불명 기록. 운영자 응답을 강사 진행의 강제 gate로 설정하지 않음; 외부 사용자 상태 자동 알림 도입하지 않음.

### R13-12
- 대상: B.VISIT, B.START_SIGNUP, B.START_RECOVERY, B.PREPARE_JOB, B.RECORD_EXTERNAL_AUTH, B.RECORD_ATTEMPT, B.OBSERVE_STATUS, B.FINISH_JOB, B.OPS_RESPONSE
- 기준: V02, V08, V09, V13, V17
- 권장: 9개 복합 동작 분리 방향 유지. 기존 ID는 추적용으로만 보존하고 실제 실행 계약은 요청/수신/효과/관측/판정/기록으로 나눔.
- 계약: 하나의 사용자 UI 조작이 여러 내부 동작을 유발할 수 있으나 한 동작으로 다중 독립 효과를 숨기지 않음. 새 58개 후보는 각 주체/대상/입력/guard/출력/상태/오류/근거가 확정된 뒤 기존 1,123 변형에 연결. 후보 58개 자동 추가 확정 아님.

## 4. 개별 계약의 승인 규칙
정확한 계약 = 수행자 유형/실제 수행자 참조 + 동작 ID + 주대상(허용 타입/정확 identity 또는 생성 위치) + 입력/근거/규칙/문맥/출력 별도 + 권한·상태 guard + 독립 효과 + 정상/오류/불명/부분 결과 + 실제 전이 + 기획·원장 참조. 외부 직접 행위와 내부 실행을 분리. 일반 CRUD 또는 타입 이름 일치만으로 통과 금지.

| 검사 | 승인 요구 |
|---|---|
| 대상/역할 | 주대상이 정확하고 다른 operands의 역할 명시; 5 TARGET_MISSING, 55 TARGET_VS_CONTEXT_ROLE_UNCONFIRMED 우선 |
| 값 부재 | 70 ABSENCE_OPERAND_CHANGE_REQUIRED 전수 재바인딩 |
| 상태/효과 | 12 LEGACY_WRITE_REQUIRES_TRANSITION_OR_VALUE_REBIND, 6 DIRECT_PROJECTION_WRITE_REVIEW 검토 |
| 복합 동작 | 9 SPLIT_ACTION_CANDIDATE_NOT_REBOUND 및 3 EXTERNAL_COMPOUND_BLOCKED 검토 |
| 출처/범위 | 320 SOURCE_BINDING_PENDING, 98 OFFICIAL_EXTERNAL_EVIDENCE_REQUIRED, 27 EXCLUDED_FROM_BASE 처리; 44 플랫폼 실제 업무는 모두 허용 unknown/blocked_mock_only |

플래그 수는 V1.2 기록이며 중복 가능. 이번 작업에서 각 계약을 수정해 줄인 수량 없음.

## 5. V01~V18 상태
| 규칙 | V1.2 판정 | V1.3 보완 관련 | 남은 승인 근거 |
|---|---|---|---|
| V01 개념 독립성 | PARTIAL | R13-01, R13-02, R13-05, R13-06, R13-09 | 전체 의미 중복·복합 표현 재검증 |
| V02 최소 의미 단위 | PARTIAL | R13-02, R13-12 | 새 후보의 원자성 및 기존 변형 재바인딩 미완료 |
| V03 식별 가능성 | PARTIAL | R13-01, R13-03, R13-04, R13-06 | 25개 native identity/반복 구분값 공식 근거 |
| V04 구성 완전성 | PARTIAL | R13-02, R13-03, R13-04, R13-05, R13-07 | 정확 길이/외부 규격/필드 필수조건 및 polymorphic 슬롯의 실제 허용 집합 |
| V05 관계 정합성 | PARTIAL | R13-02, R13-03, R13-06 | 정확 subtype 쌍·공유/권리/외부 관계 검증 |
| V06 생명주기 완전성 | PARTIAL | R13-07, R13-08 | 생성/정리/삭제·보존 및 모든 동작 연계 |
| V07 주체 권한 | BLOCKED | R13-01, R13-04, R13-11 | 정확 개별 행위 권한 selector 및 공식 허용 |
| V08 동작 독립성 | PARTIAL | R13-05, R13-09, R13-12 | 실제 효과·입력/결과 역할 및 신규 후보의 독립 계약 |
| V09 대상 집합 폐쇄성 | PARTIAL | R13-03, R13-04, R13-05, R13-12 | 대상/근거/입력 역할 전수 확정, 정확 허용 조합 검증 |
| V10 상태 전이 | PARTIAL | R13-08, R13-09 | 동작 전이의 실제 적용/정확 guard·동시성 검증 |
| V11 오류 완전성 | PARTIAL | R13-04, R13-05, R13-08, R13-09 | 계약별 오류 전수 분기 및 효과 검증 |
| V12 도달 가능성 | PARTIAL | R13-08 | 서비스 전체 객체/동작 그래프 및 실제 조건 도달 검증 |
| V13 행동 연결 | PARTIAL | R13-07, R13-08, R13-09, R13-12 | 신규/기존 행동의 정확 입출력 상관키 및 전체 체인 검증 |
| V14 기획 추적성 | PARTIAL | R13-10, R13-11 | 258 이전 계약 개별 의미 대조 및 전수 행동 동등성 |
| V15 서비스 범위 | PARTIAL | R13-06, R13-10, R13-11 | 모든 동작 scope 판정/실제 플랫폼 허용·완료 근거 |
| V16 최소성 | PARTIAL | R13-02, R13-06, R13-07, R13-10 | 독립 기록 보유 필요성/보존 기간 및 모든 개념 최소성 증명 |
| V17 의미 보존 | PARTIAL | R13-02, R13-12 | 통합/분리된 동작 효과·상태·제약의 의미 손실 검사 |
| V18 재현성 | PARTIAL | 전수 검증 필요 | 실행 가능한 독립 재현 검사기 및 전체 의미 검증 근거 |

18개 의미 전수 통과 0. 23개 상태 축의 구조적 코드 도달성은 기존 V1.2 결과이며 실제 동작 guard 검증은 별도. 16개 참조 경로와 18개 테스트 명세는 실행하지 않음.

## 6. 사용자 검토 사항
1. 자료 6종을 4개 유형화 개념으로 표현하되 세부 subtype·필드·권리 규칙 유지(R13-02).
2. 별도 과거 원본 전체 이력 열람은 기본 제외, 일반 이력 다운로드는 조건부 보류(R13-10); 기존 업무 이력 조회·권리 대응은 유지.
3. 외부 25개 대상은 참조 subtype만; 공식 identity/허용/완료 증거 확인 전 실제 실행 차단(R13-06).
4. 정본 채택은 개별 1,123 계약, 신규 58 후보, 330 행동 및 258 이전 계약의 의미 동등성·18 규칙 검증이 끝난 뒤. 외부 미확정은 근거 미확정/차단으로 분리, 구현 요구로 자동 전환하지 않음.

## 7. 검증 로그
```json
{
  "profile_rows": 155,
  "profile_unique": 155,
  "action_concept_rows": 228,
  "action_concept_unique": 228,
  "state_axes": 23,
  "all_axes": 60,
  "new_action_candidates": 58,
  "candidate_rows": 330,
  "candidate_unique": 330,
  "features": 34,
  "platform_rows": 44,
  "prior_operations": 258,
  "missing_profile_columns": [],
  "semantic_full_contracts_verified": 0,
  "external_actual": 0
}
```
