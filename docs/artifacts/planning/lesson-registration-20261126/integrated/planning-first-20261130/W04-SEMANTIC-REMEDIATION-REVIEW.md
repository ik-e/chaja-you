# W04 원자 동작 및 의미 보완 검토

R01 기준: 구별해야 하는 객체 또는 값의 조회·변화가 원자 동작이며, 복합 동작은 원자 동작의 합이다. 물리 트랜잭션·UI·외부 요청 횟수와 독립.

## 보완 결과
- **W04-Q01 검증 입력/결과**: D-007 등 실제 대상/규칙 READ와 O29.result CHANGE로 분리; 비교 결과도 입력과 산출 분리. (addressed_in_logical_model)
- **W04-Q02 시도 판정 귀속**: ST02는 O48 수락 목표 실행 단위에 소속. O35 시도 증거는 0..N. N12는 O48#ST02 변경. (addressed_in_logical_model)
- **W04-Q03 승인 근거/효력**: G-009 정보 근거, G-010 범위 근거, N11 효력 상실 근거. VALID는 PX04 종합 파생 검증; 개별 승인에서 VALID 직접 기록하지 않음. (addressed_in_logical_model)
- **W04-Q04 실제 외부 상태/관측**: ST07/08은 O21, ST09/10은 O15 범위. 내부 I-007은 O38 관측 판정/값만 변경. 외부 실제 축의 변경 주체 X. (addressed_in_logical_model)
- **W04-Q05 원자성/복합 효과**: 314개 전수 조회·변화 발자국; 기존 33개 복합 후보를 포함해 원자 효과/조건부 재사용 명시. 한 트랜잭션과 의미 단위 분리. 실제 상태 전이 시험은 후속. (addressed_at_term_level)
- **W04-Q06 입력·조회·변경·산출/조건**: 314개 대상별 읽기·변경을 직접 지정, 원래 조건과 규칙 참조 유지, 핵심 7개 게이트 AND/조건부/실패 분기 구조화. 나머지 전수 Boolean 조건 및 런타임 계약 미완료. (partially_addressed_full_predicate_validation_pending)
- **W04-Q07 추가 축 최소성**: 9개 후보는 처리 결과 4, 사실 판정 2, 파생 확인/표시 3으로 분류. 기존 승인 상태 축 16/값 50 유지. (addressed_in_logical_model)
- **W04-Q08 범위/구성 독립**: scope_status와 form 분리, L-010 재사용도 조건부 비활성. 제외 1개는 실행 정의 없음. (addressed_in_logical_model)

## 공통 개념
| ID | 용어 | 의미 | 식별 |
|---|---|---|---|
| O01 | 자체 계정 | 자체 서비스의 안정적인 식별 및 소유 귀속 단위. 사람이나 로그인 상태가 아니다. | account_id |
| O02 | 자체 인증 수단 | 계정에 결합된 인증 또는 복구 검증 수단. 비밀번호 원문이나 외부 플랫폼 비밀과 구별. | account_id + method/ref |
| O03 | 인증 시도 | 자체/외부 인증의 한 시도 및 해당 증거·결과. 인증 성공과 세션 확보는 별개. | auth_attempt_ref + scope + subject |
| O04 | 인증 세션 | 실제로 확보된 자체 이용 또는 외부 업무용 접근 문맥. 별도 세션 종류와 소유/권한 범위. | session_ref + kind |
| O05 | 접근 권한 | 정확 주체·대상·동작·기간에 대한 허용 범위. 계정 식별·인증·연결·승인과 독립. | subject/target/action/scope/time |
| O06 | 이용 설정 | 자체 계정에 귀속된 이용 옵션. 현재 기본 후보는 미리보기 표시 여부. | account_id + setting_key |
| O07 | 레슨 | 사용자가 독립적으로 관리하는 하나의 레슨 제공 내용 단위. 과목명·플랫폼·저장본 종류와 별개. | lesson_id |
| O08 | 저장본 | 동일 레슨의 목적별 유효 정보 집합. 편집본·최신본·반영본은 종류이지 순차 상태가 아니다. | lesson_id + copy_kind |
| O09 | 편집 문맥 | 사용자가 신규 작성 또는 기존 레슨 편집에서 변경 중인 정보 범위. 아직 저장된 편집본과 동일하다고 가정하지 않음. | editing_context_ref; existing lesson_id if assigned |
| O10 | 레슨 정보 항목 | 제목·소개·가격·시간·회차·인원·지역 등 의미 있는 레슨 데이터의 키와 값. 동일 항목의 공통값과 플랫폼별 적용값 구별. | context/copy + field_key + application_scope |
| O11 | 자료 | 레슨 입력/등록/증빙에 참조되는 사진·파일 등의 자료. 참조 자체나 외부 업로드 결과와 별개. | material_ref |
| O12 | 자료 참조 | 편집 문맥·저장본·업무 등의 정확 대상에서 자료를 사용하는 관계. 제거는 자료 원문 파기 아님. | source_locator + material_ref + purpose |
| O13 | 외부 플랫폼 | 등록·조회 등의 외부 서비스를 제공하는 시스템의 식별 대상. 실행 주체 X와 대상 식별값 구별. | platform_id |
| O14 | 외부 계정 | 외부 플랫폼이 식별하는 계정. 자체 계정과 별개. 확인되지 않은 식별자는 후보만. | platform_id + verified_native_account_ref |
| O15 | 외부 관리 대상 | 플랫폼이 관리하는 상품·클래스·제공 서비스/분야 관계·프로필·게시물·필요한 하위 등록 대상. 정확 종류·부모 범위 포함. | platform_id + object_kind + native_target_ref + required_parent/account_scope |
| O16 | 외부 계정 연결 | 자체 계정이 검증된 외부 계정을 관리하도록 연결하는 논리 관계. 로그인 유지가 아니다. | account_id + external_account_locator |
| O17 | 레슨 관리 연결 | 내부 레슨과 정확 외부 관리 대상 사이의 관리 관계. 공유 대상이면 정확 영향 범위 필요. | lesson_id + external_target_locator |
| O18 | 반영 항목 집합 | 반영본 내부에서 외부 관리 대상별 실제 확인된 정보 및 근거의 유효 집합. | lesson_id + APPLIED + exact_external_target + fact_scope |
| O19 | 외부 대상 지정 | 기존 외부 대상의 정확 식별 또는 신규 생성의 계정·종류·상위 범위 지정. 실제 생성 대상 ID와 혼동 금지. | work_unit_ref + target_role |
| O20 | 플랫폼 업무 규칙 | 플랫폼·대상 종류·효과별 지원/허용 조건, 필수 정보·제약·완료 근거. 조사 사실과 실제 실행 지원 판정 구별. | platform + target_kind + effect + rule_ref |
| O21 | 외부 제출 건 | 외부 등록물의 정확 작성/변경 제출안 및 심사 건. 외부 등록 대상 자체와 독립. | target_locator + submission_ref |
| O22 | 요청 | 사용자 또는 시스템이 특정 동작과 대상·조건·의사를 전달하는 논리 입력. 실행 수락/효과 아님. 내부 요청과 외부 요청은 경로 구별. | request_ref + issuer + receiver + operation |
| O23 | 명령 처리 기록 | 내부 상태 변경 요청의 처리 및 재확인에 필요한 근거. 명령 응답 불명과 실제 실패 구별. | owner_scope + command_ref |
| O24 | 업무 선택 집합 | 사용자가 선택한 개별 업무 또는 일괄 적용 대상·목표 집합. 승인/수락 전 선택이며 미수락 후보 포함 가능. | selection_ref + owner |
| O25 | 개별 업무 | 하나의 정확한 외부 대상/생성 범위와 목표를 위한 준비·수락·실행 단위. 준비 후보와 수락된 업무를 단계로 구별. | work_ref (accepted stable ref after acceptance) |
| O26 | 업무 목표 | 사용자가 요청/승인한 외부 효과와 목표 달성 조건. 개별 업무에 귀속되며 접수·공개·활성 등 실제 요구 범위 구별. | work_ref + goal_key |
| O27 | 일괄 요청 | 명시 선택된 복수 개별 업무를 하나의 사용자 요청으로 묶는 관계/단위. 개별 결과의 집계는 파생. | request_ref + selected_work_refs |
| O28 | 업무 준비 정보 | 정확 목표의 수행에 필요한 최신본 기준값·플랫폼 값·업무 지정값·변환/보완과 근거. 업무용 값은 네번째 레슨 저장본 아님. | work_ref + preparation_ref + item_scope |
| O29 | 검증 결과 | 정확 검증 대상과 규칙 또는 조건을 입력으로 산출한 판정·문제·근거. 검증 대상 그 자체가 아니다. | check_ref + exact_target_locator + exact_rule_ref + scope |
| O30 | 보완안 | 부족·불확실·제약 충돌을 해결하기 위해 선택할 수 있는 정보 수정/대안. 사실 창작 금지. | preparation_ref + issue_ref + option_ref |
| O31 | 비교 결과 | 두 정확 범위의 정보 또는 관측값을 비교한 차이 및 영향. 값 자체의 변경 아님. | left_ref + right_ref + field_scope |
| O32 | 미리보기 | 실제 적용 예정 정보·변경 영향을 사용자에게 표시하는 표현. 공식 무변경 조회와 내부 예상 표시 구분. | preparation_ref + target_scope + representation_kind |
| O33 | 승인 | 사용자가 명시한 적용값 및 대상·목표·효과 범위에 관한 승인 근거. 정보 승인 근거와 실행 범위 승인 근거는 독립; 전체 유효성은 해당 업무의 필요한 근거와 실행 직전 조건을 종합해 판정. | approval_ref + owner + scope |
| O34 | 실행 근거 | 수락된 목표와 정확 승인된 최신본 기준/최종 적용값·대상·권한 범위·규칙의 고정 근거. 과거 레슨 전체 버전 이력 아님. | accepted_work_ref + immutable_input_ref |
| O35 | 실행 시도 | 실제로 확보한 정확 실행 시도 경계·시간·경로의 증거 기록. 미시도 또는 시도 불명은 O48의 판정이며, 없는 시도 기록을 만들 필요 없다. | accepted_work_ref + effect_or_query_key + attempt_ref |
| O36 | 외부 처리 응답 | 외부 요청/조회에 대해 수신한 반환 근거. 응답 자체가 실제 효과 성공의 충분 조건은 아님. | external_request_ref + response_ref |
| O37 | 조회 처리 | 정확 내부/외부 조회 목적·범위와 처리 결과. D07 query_result는 외부 관측 조회 단위에 적용. | query_ref + scope |
| O38 | 관측 사실 | 정확 조회·외부 사실의 출처, 확인 범위, 적용 여부, 관측 판정 및 실제 확보한 값. 외부 시스템의 실제 상태 자체가 아니라 내부에 확보한 관측 사실이다. | query_ref + exact_external_target_or_submission + fact_key + fact_scope + observation_ref |
| O39 | 업무 결과 | 수락 목표의 종료 판정 및 근거. 결과 미확인과 실행 미시도 구별. 후속 관측은 판정 갱신 가능, 실행 재개 아님. | accepted_work_ref + goal_key |
| O40 | 운영 기록 | 필요한 업무·승인·시도·관측·오류·삭제·정리의 비민감 근거. 전체 과거 레슨 본문이나 외부 비밀 아님. | record_ref + purpose + related_locator |
| O41 | 문제 | 검증 불충족·권한/처리/관측 오류·상충 근거의 정확 원인·영향 범위 및 후속 조치. 외부 목표 미달성과 동일 아님. | issue_ref + affected_scope |
| O42 | 제공 정보 | 정확 수신자에게 제공하는 정보 표현 또는 사용자가 전달하는 확인/입력/선택 의사. 일시적 교환 정보이며 독립 영구 객체·읽음 기록을 강제하지 않음. 제공·인지로 출처 객체가 자동 변경되지 않음. | view_kind + source_locator + recipient_scope |
| O43 | 증거 | 정확 사실·판정·권한·업무 효과를 입증하는 출처·시점·범위·내용 참조. 단순 사용자 주장/모의 결과와 실제 확인 구별. | evidence_ref + source + scope |
| O44 | 정리 대상 지정 | 삭제/해제/폐기/파기의 정확 대상, 필요한 참조·영향·보존 조건. 물리 파기와 논리 삭제 별개. | cleanup_request_ref + target_locator |
| O45 | 정리 처리 기록 | 논리 삭제·관계 해제·인증 실제 폐기·필요 물리 파기에서 처리 결과와 검증 근거. | cleanup_ref + exact_target |
| O46 | 모니터링 설정 | 조건부 외부 반복 조회의 대상·조건·기간·알림 및 인증 유지 승인 범위. 기본 비활성. | monitor_ref + owner |
| O47 | 모니터링 처리 | 조건부 반복 관측의 개별 실행/변화·알림·종료 확인 근거. 기본 외부 업무와 분리. | monitor_ref + run_ref |
| O48 | 목표 실행 단위 | 수락 목표에 귀속되는 구별 가능한 외부 변경 효과 또는 조회 실행 단위. 시도 기록이 없어도 시도 여부를 판정할 수 있다. 변경 효과의 종류와 실제 외부 결과는 독립. | accepted_work_ref + goal_key + effect_or_query_key + exact_target_scope |

## 상태 축
| ID | 축 | 귀속 | 값 |
|---|---|---|---|
| ST01 | work_phase | 개별 업무 | PREPARING, ACCEPTED, EXECUTING, VERIFYING, ENDED |
| ST02 | attempt_status | 목표 실행 단위 | NOT_ATTEMPTED, ATTEMPTED, UNKNOWN |
| ST03 | goal_result | 업무 결과 | UNDETERMINED, CONFIRMED, FAILED, UNKNOWN, NOT_REACHED |
| ST04 | query_result | 조회 처리 | UNDETERMINED, RETURNED, BLOCKED, ERROR, UNKNOWN, NOT_REACHED |
| ST05 | applicability | 관측 사실 | APPLICABLE, NOT_APPLICABLE, UNKNOWN |
| ST06 | observation_status | 관측 사실 | NOT_CHECKED, PRESENT, ABSENT, UNKNOWN |
| ST07 | external_submission | 외부 제출 건 | NOT_SUBMITTED, SUBMITTED, WITHDRAWN |
| ST08 | external_review | 외부 제출 건 | PENDING, APPROVED, REJECTED |
| ST09 | external_visibility | 외부 관리 대상 | VISIBLE, NOT_VISIBLE |
| ST10 | external_operation | 외부 관리 대상 | ACTIVE, INACTIVE |
| ST11 | account_lifecycle | 자체 계정 | ACTIVE, DELETING, DELETED |
| ST12 | lesson_lifecycle | 레슨 | ACTIVE, DELETING, DELETED |
| ST13 | copy_existence | 저장본 | PRESENT, ABSENT |
| ST14 | management_link | 외부 계정 연결, 레슨 관리 연결 | LINKED, UNLINKED |
| ST15 | session_usability | 인증 세션 | USABLE, UNUSABLE |
| ST16 | session_disposal | 인증 세션 | PENDING, DISPOSED |

## 추가 값 분류
- **PX01 내부 명령 처리 단계 (derived_view)**: 수신·처리·종료가 확인된 사건을 구별. 실제 단계의 별도 지속 상태 도입 불필요; 미확인은 증거 부족으로 표시. 기술적 예약/영수증 세부 W06.
- **PX02 내부 명령 결과 확인 (result_value)**: 내부 명령의 결과값. UNDETERMINED/UNKNOWN 구별, 응답 유실은 실패 아님. REJECTED는 거부 확인, FAILED는 실패 근거, SUCCEEDED는 효과 확인. 저장/수락/정리 명령의 종류를 별도로 지정.
- **PX03 인증 시도 결과 (result_value)**: 인증 시도 결과값. 세션 사용 가능/존재와 독립. 추가 인증 필요는 해당 시도의 처리 결과/후속 조건. 실제 플랫폼 표시값 유지.
- **PX04 승인 효력 (derived_check)**: 승인 근거가 있는 경우에만 평가. VALID = 필요한 정보 승인(적용 시) AND 실행 범위 승인 AND 정확 적용값/효과/대상 일치 AND 효력 상실 없음 AND 필요한 현재 권한/조건 확인. INVALID는 명시 불일치/철회/조건 상실 확인, UNKNOWN은 판단 근거 부족. 미승인/부분 승인으로 VALID 금지. 조건 세부 W06.
- **PX05 검증 규칙 결과 (result_value)**: 규칙별 충족·불충족·미확인·근거 있는 비적용. 누락/형식/의미/권리 등은 불충족 원인. 종합 준비 완료는 파생 판단.
- **PX06 지원 확인 (fact_assessment)**: 플랫폼×대상 종류×업무 효과×경로의 지원 근거 판정. 미지원과 미확인 구별. 자동 대행 허용/권한과 별개.
- **PX07 권한·허용 확인 (fact_assessment)**: 사용자 관리 권한 판정(O05)과 플랫폼 허용 판정(O20)을 각각 정확 범위·근거에서 독립 평가. ALLOWED/DENIED/UNKNOWN 공통 값 유형을 재사용하되 두 값의 곱/동시 충족 필요. 하나의 허용 판정으로 대체 금지.
- **PX08 정리 처리 결과 (result_value)**: 정확 정리 처리별 결과값. 계정/레슨 생애주기와 실제 세션 폐기 상태와 독립. 실패/불명에서 완료 금지.
- **PX09 자료 확보 결과 (derived_view)**: 자료 확보 요청·처리 근거와 실제 확보된 자료의 존재를 사용해 표시. 미확보 자료에 유효 자료 객체/상태 생성 금지. 권리/형식 검증은 별도.

## 전체 원자 효과
원래 조건 및 정확 선택 범위는 원장 참조. 각 행은 논리 조회/변화 위치를 표현하며 전체 런타임 조건을 증명하지 않는다.

| 프로필 | 주체 | 조회 | 변화 | 조건부 재사용 | 범위 |
|---|---|---|---|---|---|
| A-001 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-002 | I | 요청 (O22.payload); 자체 계정 (O01); 자체 인증 수단 (O02.method) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-003 | I | 요청 (O22.payload); 검증 결과 (O29.result) | 자체 계정 (O01)=specified_by_profile_effect [profile_condition_and_applicable_target]; 자체 계정 (O01#ST11)=ACTIVE [profile_condition_and_applicable_target] |  | B |
| A-004 | U | 자체 인증 수단 (O02.method) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-005 | I | 인증 시도 (O03.evidence); 자체 인증 수단 (O02.credential_verifier) | 인증 시도 (O03.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-006 | I | 자체 계정 (O01); 인증 시도 (O03.result); 접근 권한 (O05) | 인증 세션 (O04)=specified_by_profile_effect [profile_condition_and_applicable_target]; 인증 세션 (O04#ST15)=USABLE [profile_condition_and_applicable_target] |  | B |
| A-007 | I | 검증 결과 (O29.result); 인증 시도 (O03.result); 요청 (O22) | 명령 처리 기록 (O23.result)=REJECTED [profile_condition_and_applicable_target]; 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-008 | I | 자체 계정 (O01); 접근 권한 (O05); 인증 세션 (O04#ST15) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-009 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-010 | I | 자체 계정 (O01.identity/profile) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-011 | U | 자체 계정 (O01.identity/profile) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-012 | I | 요청 (O22.payload); 자체 계정 (O01.identity/profile); 인증 시도 (O03.result) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-013 | I | 요청 (O22.payload); 검증 결과 (O29.result) | 자체 계정 (O01.identity/profile)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-014 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-015 | I | 자체 인증 수단 (O02.recovery_evidence); 인증 시도 (O03.evidence) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-016 | I | 검증 결과 (O29.result); 요청 (O22.payload) | 자체 인증 수단 (O02.credential_verifier)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-017 | U | 인증 세션 (O04) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-018 | I | 인증 세션 (O04#ST15) | 인증 세션 (O04#ST15)=UNUSABLE [profile_condition_and_applicable_target] |  | B |
| A-019 | U | 이용 설정 (O06.preview_enabled) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-020 | I | 요청 (O22.payload); 검증 결과 (O29.result) | 이용 설정 (O06.preview_enabled)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-021 | I | 이용 설정 (O06.preview_enabled) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N26 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-101 | I | 명령 처리 기록 (O23.result); 명령 처리 기록 (O23.result_evidence) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| A-102 | I | 명령 처리 기록 (O23.result); 이용 설정 (O06.preview_enabled) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-001 | U |  | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-002 | U |  | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-004 | I | 자료 (O11.media_type); 자료 (O11.content_ref); 자료 (O11.rights_evidence) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-005 | U | 자료 (O11.rights_evidence) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-006 | I | 자료 (O11.acquisition_evidence); 편집 문맥 (O09.material_intent); 자료 참조 (O12) | 자료 참조 (O12)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-007 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-008 | I | 레슨 (O07#ST12); 레슨 (O07.owner_ref) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-009 | U | 레슨 (O07); 저장본 (O08.copy_kind) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-010 | I | 저장본 (O08#ST13); 저장본 (O08.content) |  |  | B |
| B-011 | I | 저장본 (O08#ST13); 저장본 (O08.content); 명령 처리 기록 (O23.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-012 | U | 편집 문맥 (O09.common_values) | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-013 | U | 편집 문맥 (O09.platform_values) | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-014 | U | 편집 문맥 (O09.selected_values); 레슨 정보 항목 (O10.field_key) | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-015 | U | 자료 참조 (O12); 자료 (O11) | 제공 정보 (O42.material_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-016 | U | 자료 참조 (O12) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-017 | I | 제공 정보 (O42.payload); 편집 문맥 (O09); 레슨 정보 항목 (O10.field_key) | 레슨 정보 항목 (O10.value_presence)=specified_by_profile_effect [profile_condition_and_applicable_target]; 레슨 정보 항목 (O10.value)=specified_by_profile_effect [VALUE_PRESENT] |  | B |
| B-018 | U | 편집 문맥 (O09); 저장본 (O08.copy_kind) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-019 | I | 요청 (O22.payload); 레슨 (O07.owner_ref); 저장본 (O08.change_ref); 자료 참조 (O12) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-020 | I | 검증 결과 (O29.result); 요청 (O22.payload) | 레슨 (O07)=specified_by_profile_effect [profile_condition_and_applicable_target]; 레슨 (O07.owner_ref)=specified_by_profile_effect [profile_condition_and_applicable_target]; 레슨 (O07#ST12)=ACTIVE [profile_condition_and_applicable_target] |  | B |
| B-021 | I | 편집 문맥 (O09); 검증 결과 (O29.result); 레슨 (O07); 저장본 (O08#ST13) | 저장본 (O08.content)=specified_by_profile_effect [profile_condition_and_applicable_target]; 저장본 (O08#ST13)=PRESENT [profile_condition_and_applicable_target]; 저장본 (O08.change_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-022 | U | 편집 문맥 (O09); 저장본 (O08.copy_kind) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-023 | I | 편집 문맥 (O09); 검증 결과 (O29.result); 레슨 (O07); 저장본 (O08#ST13) | 저장본 (O08.content)=specified_by_profile_effect [profile_condition_and_applicable_target]; 저장본 (O08#ST13)=PRESENT [profile_condition_and_applicable_target]; 저장본 (O08.change_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-024 | I | 명령 처리 기록 (O23.result); 명령 처리 기록 (O23.result_evidence); 저장본 (O08.change_ref) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-025 | I | 요청 (O22); 저장본 (O08.change_ref); 검증 결과 (O29.result) | 명령 처리 기록 (O23.result)=REJECTED [profile_condition_and_applicable_target]; 명령 처리 기록 (O23.conflict_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-026 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-027 | I | 명령 처리 기록 (O23.result); 명령 처리 기록 (O23.result_evidence); 저장본 (O08.change_ref) |  |  | B |
| B-028 | U | 저장본 (O08.content); 편집 문맥 (O09.base_ref) | 편집 문맥 (O09.editing_basis)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-029 | I | 자료 참조 (O12); 저장본 (O08); 실행 근거 (O34) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-030 | I | 편집 문맥 (O09.material_refs); 검증 결과 (O29.result); 자료 참조 (O12) | 자료 참조 (O12)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-031 | U | 저장본 (O08.copy_kind) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-032 | I | 저장본 (O08#ST13); 검증 결과 (O29.result) | 저장본 (O08#ST13)=ABSENT [profile_condition_and_applicable_target] |  | B |
| B-033 | I | 저장본 (O08#ST13); 정리 처리 기록 (O45.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N01 | I | 제공 정보 (O42.payload) | 자료 (O11)=specified_by_profile_effect [AVAILABLE]; 명령 처리 기록 (O23.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-101 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-102 | I | 저장본 (O08#ST13); 저장본 (O08.content); 레슨 (O07.owner_ref) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| B-103 | I | 편집 문맥 (O09); 검증 결과 (O29.result); 저장본 (O08.change_ref) |  | B-021 [same_contract] | B |
| C-001 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-002 | I | 플랫폼 업무 규칙 (O20.support_check); 플랫폼 업무 규칙 (O20.permission_check); 플랫폼 업무 규칙 (O20.field_rule); 플랫폼 업무 규칙 (O20.completion_condition) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-003 | U | 레슨 (O07); 저장본 (O08.copy_kind) | 업무 선택 집합 (O24.selected_lessons)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-004 | U | 외부 플랫폼 (O13); 업무 목표 (O26.effect_kind) | 업무 선택 집합 (O24.selected_platforms)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_goals)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-005 | U | 외부 대상 지정 (O19.existing_target); 외부 대상 지정 (O19.new_creation_scope) | 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-006 | U | 업무 목표 (O26); 외부 대상 지정 (O19.shared_scope) | 업무 선택 집합 (O24.selected_goals)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-007 | U | 업무 선택 집합 (O24.selected_lessons); 업무 선택 집합 (O24.selected_platforms); 업무 선택 집합 (O24.selected_targets); 업무 선택 집합 (O24.selected_goals) | 업무 선택 집합 (O24)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-008 | U | 업무 선택 집합 (O24); 승인 (O33) | 업무 선택 집합 (O24)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-009 | I | 업무 선택 집합 (O24); 요청 (O22); 업무 목표 (O26); 외부 대상 지정 (O19) | 개별 업무 (O25)=specified_by_profile_effect [profile_condition_and_applicable_target]; 개별 업무 (O25.target_designation)=specified_by_profile_effect [profile_condition_and_applicable_target]; 개별 업무 (O25.goal_ref)=specified_by_profile_effect [profile_condition_and_applicable_target]; 개별 업무 (O25#ST01)=PREPARING [profile_condition_and_applicable_target] |  | B |
| C-010 | I | 플랫폼 업무 규칙 (O20.source); 외부 대상 지정 (O19); 업무 목표 (O26); 접근 권한 (O05.evidence) | 플랫폼 업무 규칙 (O20.relevance_check)=specified_by_profile_effect [profile_condition_and_applicable_target]; 플랫폼 업무 규칙 (O20.support_check)=specified_by_profile_effect [profile_condition_and_applicable_target]; 플랫폼 업무 규칙 (O20.permission_check)=specified_by_profile_effect [profile_condition_and_applicable_target]; 플랫폼 업무 규칙 (O20.completion_check)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-011 | I | 문제 (O41); 검증 결과 (O29.result); 플랫폼 업무 규칙 (O20.support_check) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-012 | U | 업무 선택 집합 (O24) | 업무 선택 집합 (O24.excluded_targets)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-013 | U | 업무 선택 집합 (O24); 저장본 (O08#ST13); 저장본 (O08.copy_kind) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| C-014 | I | 개별 업무 (O25#ST01) | 개별 업무 (O25#ST01)=ENDED [profile_condition_and_applicable_target] |  | B |
| C-101 | I | 플랫폼 업무 규칙 (O20.field_rule); 플랫폼 업무 규칙 (O20.support_check); 문제 (O41) | 제공 정보 (O42.guide_content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N22-P | U | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 (O24.selected_goals)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| N22-R | U | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 (O24.selected_goals)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| N22-O | U | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 (O24.selected_goals)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| D-001 | I | 플랫폼 업무 규칙 (O20.field_rule); 업무 목표 (O26); 저장본 (O08.content) | 업무 준비 정보 (O28.required_fields)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-003 | I | 제공 정보 (O42.payload); 자료 (O11); 증거 (O43) | 레슨 정보 항목 (O10)=specified_by_profile_effect [profile_condition_and_applicable_target]; 레슨 정보 항목 (O10.provenance)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-004 | I | 저장본 (O08.content); 레슨 정보 항목 (O10); 업무 준비 정보 (O28.required_fields); 보완안 (O30.candidate_value); 플랫폼 업무 규칙 (O20.field_rule) | 업무 준비 정보 (O28.mapped_values)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 준비 정보 (O28.source_copy_ref)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 준비 정보 (O28.rule_ref)=specified_by_profile_effect [profile_condition_and_applicable_target]; 업무 준비 정보 (O28.provenance)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-005 | I | 업무 준비 정보 (O28.mapped_values); 플랫폼 업무 규칙 (O20.field_rule) | 업무 준비 정보 (O28.mapped_values)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-006 | I | 자료 (O11); 플랫폼 업무 규칙 (O20.field_rule) | 업무 준비 정보 (O28.media_representation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-007 | I | 업무 준비 정보 (O28); 플랫폼 업무 규칙 (O20.field_rule); 자료 (O11.rights_evidence); 외부 대상 지정 (O19.shared_scope); 증거 (O43) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-013 | I | 검증 결과 (O29.result); 개별 업무 (O25#ST01) | 개별 업무 (O25.preparation_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| D-014 | I | 검증 결과 (O29.result); 문제 (O41) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-015 | U | 보완안 (O30.candidate_value) | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-016 | I | 업무 준비 정보 (O28.mapped_values); 플랫폼 업무 규칙 (O20.field_rule); 증거 (O43) | 업무 준비 정보 (O28.mapped_values)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-017 | I | 검증 결과 (O29.result); 보완안 (O30); 비교 결과 (O31) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-018 | U | 보완안 (O30) | 보완안 (O30.selected_option)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-019 | U | 보완안 (O30) | 보완안 (O30.decision)=REFUSE [profile_condition_and_applicable_target] |  | B |
| D-020 | I | 보완안 (O30.selected_option); 제공 정보 (O42.payload); 업무 준비 정보 (O28.mapped_values) | 업무 준비 정보 (O28.mapped_values)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-021 | U | 보완안 (O30.candidate_value); 저장본 (O08.copy_kind) | 보완안 (O30.save_scope)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-022 | I | 보완안 (O30.save_scope); 보완안 (O30.candidate_value); 검증 결과 (O29.result) |  | B-021 [DRAFT]; B-023 [LATEST] | B |
| D-024 | I | 검증 결과 (O29.result); 검증 결과 (O29.issue_refs); 증거 (O43) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-025 | I | 검증 결과 (O29.result); 보완안 (O30); 개별 업무 (O25#ST01) | 개별 업무 (O25.preparation_gate)=BLOCK [profile_condition_and_applicable_target]; 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N02 | U | 레슨 정보 항목 (O10); 증거 (O43) |  |  | B |
| N03 | U | 레슨 정보 항목 (O10); 증거 (O43) | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N04 | U | 검증 결과 (O29.result); 업무 준비 정보 (O28) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| D-101 | I | 플랫폼 업무 규칙 (O20.source); 플랫폼 업무 규칙 (O20.field_rule); 외부 대상 지정 (O19); 업무 목표 (O26) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-001 | I | 플랫폼 업무 규칙 (O20.permission_condition); 외부 대상 지정 (O19); 업무 목표 (O26); 접근 권한 (O05) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-002 | I | 검증 결과 (O29.result); 플랫폼 업무 규칙 (O20.permission_condition) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-003 | U | 요청 (O22.scope) | 인증 시도 (O03)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-004 | X | 인증 시도 (O03.evidence) | 인증 시도 (O03.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-005 | U | 인증 시도 (O03.challenge) | 인증 시도 (O03)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-006 | I | 외부 처리 응답 (O36); 증거 (O43) | 인증 시도 (O03.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-007 | I | 인증 세션 (O04); 외부 계정 (O14); 개별 업무 (O25); 접근 권한 (O05) | 인증 세션 (O04.access_scope)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-009 | I | 외부 처리 응답 (O36); 증거 (O43); 외부 플랫폼 (O13) | 외부 계정 (O14.native_account_ref)=specified_by_profile_effect [profile_condition_and_applicable_target]; 외부 계정 (O14.verification_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-010 | I | 외부 계정 (O14); 접근 권한 (O05.evidence); 플랫폼 업무 규칙 (O20.permission_condition) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-011 | I | 인증 시도 (O03.result); 외부 계정 (O14.verification_evidence); 검증 결과 (O29.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-012 | U | 외부 계정 (O14.verification_evidence) | 업무 선택 집합 (O24.selected_accounts)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-013 | I | 검증 결과 (O29.result); 접근 권한 (O05) | 개별 업무 (O25.execution_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| E-014 | U | 외부 계정 (O14.verification_evidence) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-015 | I | 외부 계정 연결 (O16); 외부 계정 (O14); 자체 계정 (O01); 접근 권한 (O05); 플랫폼 업무 규칙 (O20) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| E-016 | I | 검증 결과 (O29.result); 자체 계정 (O01); 외부 계정 (O14) | 외부 계정 연결 (O16#ST14)=LINKED [profile_condition_and_applicable_target] |  | V |
| E-017 | I | 외부 계정 연결 (O16#ST14); 명령 처리 기록 (O23.result); 검증 결과 (O29.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-018 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-019 | I | 외부 계정 연결 (O16#ST14); 인증 세션 (O04#ST15) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| E-020 | U | 인증 시도 (O03.result); 개별 업무 (O25#ST01) | 인증 시도 (O03)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| E-021 | I | 검증 결과 (O29.result); 개별 업무 (O25#ST01); 목표 실행 단위 (O48.attempt_status) | 개별 업무 (O25.execution_gate)=BLOCK [profile_condition_and_applicable_target] | C-014 [UNACCEPTED]; J-004 [ACCEPTED_END] | B |
| E-022 | I | 플랫폼 업무 규칙 (O20.permission_condition); 접근 권한 (O05); 개별 업무 (O25) | 인증 세션 (O04)=specified_by_profile_effect [AUTHORIZED] |  | V |
| N06 | I | 인증 시도 (O03.result); 외부 처리 응답 (O36); 플랫폼 업무 규칙 (O20.permission_condition) | 인증 세션 (O04)=specified_by_profile_effect [AVAILABLE] |  | V |
| E-101 | I | 인증 세션 (O04.access_scope); 인증 세션 (O04.expiry); 접근 권한 (O05); 인증 시도 (O03.result) | 인증 세션 (O04#ST15)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N07 | U | 외부 계정 (O14.verification_evidence) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-003 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 처리 응답 (O36)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| F-004 | I | 외부 대상 지정 (O19); 증거 (O43) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-005 | U | 외부 대상 지정 (O19) | 외부 대상 지정 (O19.selection)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-006 | U |  | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-008 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 처리 응답 (O36)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| F-009 | I | 외부 처리 응답 (O36); 증거 (O43); 외부 대상 지정 (O19) | 외부 대상 지정 (O19.existing_target)=specified_by_profile_effect [profile_condition_and_applicable_target]; 외부 대상 지정 (O19.identity_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| F-010 | I | 외부 관리 대상 (O15); 접근 권한 (O05.evidence); 플랫폼 업무 규칙 (O20.permission_condition) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| F-011 | I | 외부 대상 지정 (O19); 레슨 관리 연결 (O17); 업무 결과 (O39); 목표 실행 단위 (O48) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-012 | I | 외부 대상 지정 (O19.identity_evidence); 문제 (O41) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-013 | U | 외부 대상 지정 (O19); 증거 (O43) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-014 | U | 레슨 (O07); 외부 대상 지정 (O19) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| F-015 | I | 레슨 (O07); 외부 관리 대상 (O15); 레슨 관리 연결 (O17); 접근 권한 (O05); 외부 대상 지정 (O19.shared_scope); 플랫폼 업무 규칙 (O20) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-016 | I | 검증 결과 (O29.result); 레슨 (O07); 외부 대상 지정 (O19) | 레슨 관리 연결 (O17#ST14)=LINKED [profile_condition_and_applicable_target] |  | V |
| F-017 | I | 레슨 관리 연결 (O17#ST14); 명령 처리 기록 (O23.result); 검증 결과 (O29.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-018 | U | 외부 관리 대상 (O15); 관측 사실 (O38) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-019 | U | 레슨 (O07); 외부 관리 대상 (O15); 관측 사실 (O38) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-020 | I | 관측 사실 (O38); 증거 (O43); 요청 (O22.target_scope) | 편집 문맥 (O09.selected_values)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-021 | U | 레슨 정보 항목 (O10); 증거 (O43) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| F-023 | I | 검증 결과 (O29.result); 외부 대상 지정 (O19); 요청 (O22) | 명령 처리 기록 (O23.result)=REJECTED [profile_condition_and_applicable_target]; 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N08 | U | 외부 대상 지정 (O19) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N09 | U |  | 제공 정보 (O42.payload)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| G-001 | I | 업무 준비 정보 (O28.mapped_values); 관측 사실 (O38.observed_value); 외부 대상 지정 (O19.shared_scope) | 비교 결과 (O31.comparison_result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-002 | I | 비교 결과 (O31) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-003 | I | 업무 준비 정보 (O28.mapped_values); 업무 준비 정보 (O28.media_representation) | 미리보기 (O32.content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-004 | I | 플랫폼 업무 규칙 (O20.permission_condition); 조회 처리 (O37.target_scope); 외부 처리 응답 (O36) | 미리보기 (O32.content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| G-005 | I | 미리보기 (O32) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-006 | U | 미리보기 (O32); 비교 결과 (O31) |  |  | B |
| G-007 | U | 업무 준비 정보 (O28) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-008 | I | 업무 준비 정보 (O28); 외부 대상 지정 (O19); 업무 목표 (O26); 비교 결과 (O31) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-009 | U | 업무 준비 정보 (O28.mapped_values); 업무 준비 정보 (O28.media_representation); 저장본 (O08.copy_kind) | 승인 (O33.value_approval_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-010 | U | 업무 선택 집합 (O24); 외부 대상 지정 (O19); 업무 목표 (O26); 비교 결과 (O31) | 승인 (O33.scope_approval_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-011 | U | 승인 (O33); 업무 준비 정보 (O28); 업무 선택 집합 (O24) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-012 | I | 승인 (O33.value_approval_evidence); 승인 (O33.scope_approval_evidence); 저장본 (O08.change_ref); 업무 준비 정보 (O28); 외부 대상 지정 (O19); 업무 목표 (O26); 플랫폼 업무 규칙 (O20) | 실행 근거 (O34.fixed_basis)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-013 | I | 이용 설정 (O06.preview_enabled); 미리보기 (O32); 플랫폼 업무 규칙 (O20) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-014 | I | 승인 (O33.scope_approval_evidence); 외부 대상 지정 (O19.shared_scope); 업무 목표 (O26) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-015 | I | 조회 처리 (O37.target_scope); 접근 권한 (O05); 플랫폼 업무 규칙 (O20.permission_condition) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-016 | I | 실행 근거 (O34); 승인 (O33); 접근 권한 (O05); 플랫폼 업무 규칙 (O20); 저장본 (O08.change_ref); 개별 업무 (O25#ST01); 목표 실행 단위 (O48.execution_gate) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-017 | I | 요청 (O22.request_key); 명령 처리 기록 (O23); 목표 실행 단위 (O48); 실행 시도 (O35); 업무 결과 (O39) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-018 | I | 검증 결과 (O29.result); 요청 (O22) | 명령 처리 기록 (O23.result)=REJECTED [profile_condition_and_applicable_target]; 개별 업무 (O25.execution_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| G-019 | I | 승인 (O33.invalidation_evidence); 업무 준비 정보 (O28); 업무 선택 집합 (O24); 문제 (O41) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-021 | I | 요청 (O22); 검증 결과 (O29.result); 실행 근거 (O34); 개별 업무 (O25#ST01); 업무 목표 (O26) | 개별 업무 (O25.acceptance_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target]; 개별 업무 (O25#ST01)=ACCEPTED [profile_condition_and_applicable_target]; 업무 결과 (O39#ST03)=UNDETERMINED [profile_condition_and_applicable_target] |  | B |
| G-022 | I | 실행 근거 (O34); 개별 업무 (O25.acceptance_evidence) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-023 | I | 명령 처리 기록 (O23.result); 명령 처리 기록 (O23.result_evidence) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-024 | I | 요청 (O22.request_key); 명령 처리 기록 (O23.conflict_ref); 검증 결과 (O29.result) | 명령 처리 기록 (O23.result)=REJECTED [profile_condition_and_applicable_target]; 명령 처리 기록 (O23.conflict_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| G-101 | U | 업무 선택 집합 (O24); 승인 (O33); 개별 업무 (O25) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N10 | U | 승인 (O33) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| N11 | I | 승인 (O33); 검증 결과 (O29.result); 요청 (O22) | 승인 (O33.invalidation_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| H-001 | I | 개별 업무 (O25#ST01); 검증 결과 (O29.result); 실행 근거 (O34) | 개별 업무 (O25#ST01)=EXECUTING [profile_condition_and_applicable_target] |  | B |
| H-002 | I | 목표 실행 단위 (O48); 증거 (O43) | 실행 시도 (O35)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| H-003 | I | 실행 근거 (O34); 목표 실행 단위 (O48.approved_inputs); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-004 | I | 실행 근거 (O34); 목표 실행 단위 (O48.approved_inputs); 자료 (O11); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-005 | I | 실행 근거 (O34); 외부 대상 지정 (O19); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-006 | I | 실행 근거 (O34); 외부 대상 지정 (O19); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-007 | I | 실행 근거 (O34); 목표 실행 단위 (O48.approved_inputs); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-008 | I | 실행 근거 (O34); 외부 제출 건 (O21); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-009 | I | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-010 | I | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-011 | I | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-012 | I | 실행 근거 (O34); 플랫폼 업무 규칙 (O20); 목표 실행 단위 (O48) | 제공 정보 (O42.guide_content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-013 | U | 실행 근거 (O34); 목표 실행 단위 (O48); 제공 정보 (O42.guide_content) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-014 | X | 요청 (O22.payload); 플랫폼 업무 규칙 (O20) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-015 | X | 요청 (O22.payload); 외부 대상 지정 (O19) | 외부 관리 대상 (O15)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-016 | X | 요청 (O22.payload); 외부 관리 대상 (O15.parent_scope) | 외부 관리 대상 (O15.external_relation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-017 | X | 요청 (O22.payload); 외부 관리 대상 (O15) | 외부 관리 대상 (O15.content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-018 | X | 요청 (O22.payload); 외부 제출 건 (O21) | 외부 제출 건 (O21#ST07)=SUBMITTED [profile_condition_and_applicable_target] |  | V |
| H-019 | X | 외부 제출 건 (O21#ST07); 외부 제출 건 (O21.submission_content) | 외부 제출 건 (O21#ST08)=APPROVED [profile_condition_and_applicable_target] |  | V |
| H-020 | X | 외부 제출 건 (O21#ST07); 외부 제출 건 (O21.submission_content) | 외부 제출 건 (O21#ST08)=REJECTED [profile_condition_and_applicable_target] |  | V |
| H-021 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 관리 대상 (O15#ST09)=VISIBLE [profile_condition_and_applicable_target] |  | V |
| H-022 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 관리 대상 (O15#ST09)=specified_by_profile_effect [VISIBILITY_EFFECT]; 외부 관리 대상 (O15#ST10)=specified_by_profile_effect [OPERATION_EFFECT] |  | V |
| H-023 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 관리 대상 (O15.exposure_effect)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-024 | X | 외부 관리 대상 (O15); 요청 (O22.target_scope) | 외부 관리 대상 (O15)=REMOVE_EXTERNAL [profile_condition_and_applicable_target] |  | V |
| H-025 | X | 요청 (O22); 검증 결과 (O29.result) | 외부 처리 응답 (O36)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-026 | X | 요청 (O22); 외부 관리 대상 (O15); 외부 제출 건 (O21) | 외부 처리 응답 (O36)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-027 | I | 외부 처리 응답 (O36) | 외부 처리 응답 (O36)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| H-028 | I | 문제 (O41); 목표 실행 단위 (O48); 접근 권한 (O05) | 목표 실행 단위 (O48.execution_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| H-029 | I | 개별 업무 (O25#ST01); 실행 시도 (O35); 목표 실행 단위 (O48); 문제 (O41) | 개별 업무 (O25#ST01)=VERIFYING [profile_condition_and_applicable_target] |  | B |
| N20-S | U | 업무 목표 (O26); 외부 대상 지정 (O19); 플랫폼 업무 규칙 (O20) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| N21 | U | 외부 제출 건 (O21); 업무 목표 (O26); 플랫폼 업무 규칙 (O20) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| M-001 | I | 실행 근거 (O34); 외부 제출 건 (O21); 목표 실행 단위 (O48); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| M-002 | I | 실행 근거 (O34); 목표 실행 단위 (O48); 외부 제출 건 (O21); 검증 결과 (O29.result) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| I-001 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-002 | I | 요청 (O22.target_scope); 외부 대상 지정 (O19); 업무 목표 (O26) | 조회 처리 (O37.target_scope)=specified_by_profile_effect [profile_condition_and_applicable_target]; 조회 처리 (O37.requested_facts)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-003 | I | 조회 처리 (O37.target_scope); 조회 처리 (O37.requested_facts); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 조회 처리 (O37.response_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| I-005 | I | 조회 처리 (O37.response_ref); 증거 (O43) | 조회 처리 (O37#ST04)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-006 | I | 플랫폼 업무 규칙 (O20); 조회 처리 (O37.requested_facts); 증거 (O43) | 관측 사실 (O38#ST05)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-007 | I | 조회 처리 (O37.response_ref); 관측 사실 (O38#ST05); 증거 (O43) | 관측 사실 (O38#ST06)=specified_by_profile_effect [profile_condition_and_applicable_target]; 관측 사실 (O38.observed_value)=specified_by_profile_effect [PRESENT_APPLICABLE] |  | B |
| I-014 | I | 승인 (O33.approved_values); 관측 사실 (O38.observed_value); 관측 사실 (O38#ST06); 관측 사실 (O38#ST05) | 비교 결과 (O31.comparison_result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-017 | I | 목표 실행 단위 (O48); 실행 시도 (O35); 증거 (O43); 관측 사실 (O38) | 목표 실행 단위 (O48.effect_assessment)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-018 | I | 관측 사실 (O38); 증거 (O43) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-019 | I | 업무 목표 (O26.completion_predicates); 목표 실행 단위 (O48#ST02); 목표 실행 단위 (O48.effect_assessment); 관측 사실 (O38); 검증 결과 (O29.result) | 업무 결과 (O39.completion_evaluation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-020 | I | 외부 대상 지정 (O19); 증거 (O43); 승인 (O33.scope_approval_evidence); 검증 결과 (O29.result) | 레슨 관리 연결 (O17#ST14)=LINKED [profile_condition_and_applicable_target] |  | V |
| I-021 | I | 관측 사실 (O38.observed_value); 관측 사실 (O38#ST06); 관측 사실 (O38#ST05); 관측 사실 (O38.evidence); 반영 항목 집합 (O18.confirmed_evidence); 레슨 관리 연결 (O17#ST14) | 반영 항목 집합 (O18.confirmed_fact)=specified_by_profile_effect [profile_condition_and_applicable_target]; 반영 항목 집합 (O18.confirmed_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target]; 저장본 (O08#ST13)=PRESENT [FIRST_APPLIED] |  | B |
| I-023 | I | 관측 사실 (O38#ST06); 레슨 관리 연결 (O17#ST14); 반영 항목 집합 (O18); 증거 (O43) | 반영 항목 집합 (O18.active_scope)=specified_by_profile_effect [profile_condition_and_applicable_target]; 저장본 (O08#ST13)=ABSENT [NO_APPLIED_REMAINS] |  | B |
| I-024 | I | 관측 사실 (O38); 반영 항목 집합 (O18.confirmed_fact); 반영 항목 집합 (O18.confirmed_evidence) | 비교 결과 (O31.comparison_result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-025 | I | 저장본 (O08.content); 반영 항목 집합 (O18.confirmed_fact); 플랫폼 업무 규칙 (O20.field_rule) | 비교 결과 (O31.comparison_result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-026 | I | 조회 처리 (O37#ST04); 관측 사실 (O38); 증거 (O43) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-027 | I | 조회 처리 (O37#ST04); 관측 사실 (O38); 반영 항목 집합 (O18.confirmed_evidence) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N12 | I | 실행 시도 (O35); 외부 처리 응답 (O36); 증거 (O43); 목표 실행 단위 (O48) | 목표 실행 단위 (O48#ST02)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-101 | I | 조회 처리 (O37.requested_facts); 관측 사실 (O38#ST05); 관측 사실 (O38#ST06); 관측 사실 (O38.observed_value) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-102 | I | 외부 대상 지정 (O19); 실행 근거 (O34); 관측 사실 (O38); 증거 (O43) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| I-103 | I | 목표 실행 단위 (O48.effect_assessment); 실행 시도 (O35); 관측 사실 (O38); 증거 (O43) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N20-Q | U | 외부 제출 건 (O21); 플랫폼 업무 규칙 (O20) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| J-001 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-002 | I | 개별 업무 (O25#ST01); 업무 결과 (O39); 문제 (O41) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-003 | I | 실행 시도 (O35); 외부 처리 응답 (O36); 업무 결과 (O39); 관측 사실 (O38); 문제 (O41) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-004 | I | 개별 업무 (O25#ST01); 업무 결과 (O39.completion_evaluation); 목표 실행 단위 (O48#ST02); 증거 (O43) | 업무 결과 (O39#ST03)=FINAL_RESULT [profile_condition_and_applicable_target]; 개별 업무 (O25#ST01)=ENDED [profile_condition_and_applicable_target] |  | B |
| J-005 | I | 일괄 요청 (O27.accepted_subset); 개별 업무 (O25#ST01); 업무 결과 (O39#ST03) | 일괄 요청 (O27.summary)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-006 | I | 업무 결과 (O39); 일괄 요청 (O27.summary); 관측 사실 (O38); 문제 (O41) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-007 | U | 제공 정보 (O42); 업무 결과 (O39); 일괄 요청 (O27.summary) |  |  | B |
| J-008 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-009 | I | 운영 기록 (O40) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-010 | U |  | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-011 | I | 레슨 관리 연결 (O17#ST14); 반영 항목 집합 (O18); 관측 사실 (O38); 증거 (O43) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-012 | I | 문제 (O41); 실행 시도 (O35); 업무 결과 (O39); 관측 사실 (O38) | 문제 (O41.classification)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-013 | I | 문제 (O41); 플랫폼 업무 규칙 (O20); 업무 준비 정보 (O28); 업무 결과 (O39) | 제공 정보 (O42.guide_content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-014 | U | 문제 (O41); 관측 사실 (O38); 업무 결과 (O39) |  |  | B |
| J-017 | I | 업무 결과 (O39#ST03); 관측 사실 (O38); 목표 실행 단위 (O48.effect_assessment); 증거 (O43) | 업무 결과 (O39#ST03)=FROM_NEW_EVIDENCE [profile_condition_and_applicable_target]; 업무 결과 (O39.final_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-018 | I | 목표 실행 단위 (O48.effect_assessment); 업무 결과 (O39#ST03); 증거 (O43) | 목표 실행 단위 (O48.execution_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| J-019 | U | 업무 결과 (O39); 문제 (O41); 업무 선택 집합 (O24) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-020 | I | 플랫폼 업무 규칙 (O20); 접근 권한 (O05); 승인 (O33); 목표 실행 단위 (O48); 업무 결과 (O39) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| J-021 | I | 문제 (O41); 목표 실행 단위 (O48#ST02); 목표 실행 단위 (O48.effect_assessment); 개별 업무 (O25#ST01) | 문제 (O41.retry_check)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| J-022 | I | 문제 (O41.retry_check); 개별 업무 (O25#ST01) |  | SAFE_INTERNAL_STEP [RETRY_ALLOWED] | P |
| J-023 | I | 문제 (O41); 일괄 요청 (O27); 개별 업무 (O25); 목표 실행 단위 (O48) | 문제 (O41.affected_scope)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| J-025 | I | 문제 (O41); 정리 처리 기록 (O45); 운영 기록 (O40) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | O |
| N13 | U | 증거 (O43); 관측 사실 (O38); 업무 결과 (O39) |  |  | B |
| N14 | U | 증거 (O43.content_ref); 접근 권한 (O05) |  |  | B |
| N15 | U | 업무 결과 (O39); 업무 선택 집합 (O24) | 업무 선택 집합 (O24.selected_targets)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N23 | U | 문제 (O41); 플랫폼 업무 규칙 (O20) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| M-003 | I | 문제 (O41); 플랫폼 업무 규칙 (O20); 업무 준비 정보 (O28); 검증 결과 (O29.result) | 제공 정보 (O42.guide_content)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-001 | U | 레슨 (O07) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-002 | I | 레슨 (O07); 저장본 (O08); 자료 참조 (O12); 레슨 관리 연결 (O17); 실행 근거 (O34); 접근 권한 (O05) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-003 | I | 정리 대상 지정 (O44); 검증 결과 (O29.result); 레슨 관리 연결 (O17) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-004 | U | 정리 대상 지정 (O44); 제공 정보 (O42) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-005 | I | 요청 (O22); 검증 결과 (O29.result); 레슨 (O07#ST12) | 명령 처리 기록 (O23.result)=ACCEPTED [profile_condition_and_applicable_target]; 레슨 (O07#ST12)=DELETING [profile_condition_and_applicable_target] |  | B |
| K-006 | I | 레슨 (O07#ST12); 검증 결과 (O29.result); 정리 처리 기록 (O45.result) | 레슨 (O07#ST12)=DELETED [profile_condition_and_applicable_target] |  | B |
| K-007 | I | 레슨 관리 연결 (O17#ST14); 정리 대상 지정 (O44); 검증 결과 (O29.result) | 레슨 관리 연결 (O17#ST14)=UNLINKED [profile_condition_and_applicable_target] |  | B |
| K-008 | I | 정리 대상 지정 (O44); 정리 처리 기록 (O45.result); 저장본 (O08#ST13); 레슨 관리 연결 (O17#ST14); 자료 참조 (O12) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-009 | I | 레슨 (O07#ST12); 정리 처리 기록 (O45.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-010 | U | 외부 계정 연결 (O16) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-011 | I | 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 인증 세션 (O04); 개별 업무 (O25); 실행 근거 (O34) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-012 | I | 외부 계정 연결 (O16#ST14); 검증 결과 (O29.result); 인증 세션 (O04); 접근 권한 (O05) | 외부 계정 연결 (O16#ST14)=UNLINKED [profile_condition_and_applicable_target] | K-030 [DEPENDENT_EXTERNAL_SESSION] | B |
| K-013 | U | 레슨 관리 연결 (O17) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-014 | I | 레슨 관리 연결 (O17); 외부 대상 지정 (O19.shared_scope); 개별 업무 (O25); 실행 근거 (O34) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-015 | I | 레슨 관리 연결 (O17#ST14); 검증 결과 (O29.result) | 레슨 관리 연결 (O17#ST14)=UNLINKED [profile_condition_and_applicable_target] | I-023 [LINKED_APPLIED_SCOPE] | B |
| K-016 | I | 레슨 관리 연결 (O17#ST14); 외부 계정 연결 (O16#ST14); 정리 처리 기록 (O45.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-017 | U | 외부 계정 연결 (O16); 레슨 관리 연결 (O17) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| K-018 | I | 외부 대상 지정 (O19); 외부 계정 (O14); 외부 관리 대상 (O15); 접근 권한 (O05); 플랫폼 업무 규칙 (O20); 증거 (O43) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| K-019 | U | 자체 계정 (O01) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-020 | I | 자체 계정 (O01); 접근 권한 (O05); 레슨 (O07); 개별 업무 (O25); 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 정리 대상 지정 (O44) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-021 | I | 정리 대상 지정 (O44); 검증 결과 (O29.result); 운영 기록 (O40) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-022 | U | 정리 대상 지정 (O44); 제공 정보 (O42) | 제공 정보 (O42.confirmation)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-023 | I | 요청 (O22); 검증 결과 (O29.result); 자체 계정 (O01#ST11) | 명령 처리 기록 (O23.result)=ACCEPTED [profile_condition_and_applicable_target]; 자체 계정 (O01#ST11)=DELETING [profile_condition_and_applicable_target] |  | B |
| K-024 | I | 자체 계정 (O01#ST11); 레슨 (O07#ST12); 외부 계정 연결 (O16#ST14); 레슨 관리 연결 (O17#ST14); 접근 권한 (O05) | 접근 권한 (O05.access_gate)=BLOCK [profile_condition_and_applicable_target]; 개별 업무 (O25.execution_gate)=BLOCK [AFFECTED_NEW_WORK] |  | B |
| K-025 | I | 정리 대상 지정 (O44); 개별 업무 (O25); 실행 근거 (O34); 접근 권한 (O05) | 정리 대상 지정 (O44.conflict_plan)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| K-026 | I | 정리 대상 지정 (O44.cleanup_scope); 레슨 (O07); 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 자료 참조 (O12); 개별 업무 (O25); 실행 근거 (O34) |  | K-005 [OWNED_ACTIVE_LESSON]; K-101 [VALID_COPY_IN_DELETE_SCOPE]; K-007 [VALID_LESSON_LINK]; K-102 [VALID_REFERENCE_IN_DELETE_SCOPE]; K-008 [LESSON_CLEANUP_READY]; K-006 [LESSON_CLEANUP_VERIFIED]; K-012 [VALID_ACCOUNT_LINK]; K-015 [REMAINING_VALID_TARGET_LINK] | B |
| K-027 | I | 인증 세션 (O04#ST15); 접근 권한 (O05); 자체 계정 (O01#ST11) | 인증 세션 (O04#ST15)=UNUSABLE [profile_condition_and_applicable_target]; 접근 권한 (O05.access_gate)=BLOCK [profile_condition_and_applicable_target] |  | B |
| K-028 | I | 정리 대상 지정 (O44); 정리 처리 기록 (O45.result); 레슨 (O07#ST12); 외부 계정 연결 (O16#ST14); 인증 세션 (O04#ST15) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-029 | I | 자체 계정 (O01#ST11); 정리 처리 기록 (O45.result) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-030 | I | 인증 세션 (O04#ST15); 개별 업무 (O25#ST01); 접근 권한 (O05) | 인증 세션 (O04#ST15)=UNUSABLE [profile_condition_and_applicable_target]; 목표 실행 단위 (O48.execution_gate)=BLOCK [DEPENDENT_EFFECT] |  | B |
| K-031 | I | 인증 세션 (O04.disposal_required); 인증 세션 (O04#ST15) | 인증 세션 (O04#ST16)=PENDING [profile_condition_and_applicable_target]; 인증 세션 (O04.secret_material_ref)=PURGE [profile_condition_and_applicable_target] |  | B |
| K-032 | I | 인증 세션 (O04); 플랫폼 업무 규칙 (O20.permission_condition) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| K-033 | X | 요청 (O22); 접근 권한 (O05) | 접근 권한 (O05.revocation_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | V |
| K-034 | I | 인증 세션 (O04#ST16); 정리 처리 기록 (O45.disposal_evidence); 증거 (O43) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target]; 인증 세션 (O04#ST16)=DISPOSED [DISPOSAL_VERIFIED] |  | B |
| K-035 | I | 정리 처리 기록 (O45.result); 정리 처리 기록 (O45.disposal_evidence); 증거 (O43) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-037 | I | 자료 참조 (O12); 저장본 (O08); 실행 근거 (O34); 운영 기록 (O40) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-038 | I | 정리 대상 지정 (O44.retention_basis); 자료 참조 (O12); 운영 기록 (O40); 검증 결과 (O29.result) | 정리 대상 지정 (O44.cleanup_scope)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| K-039 | I | 정리 대상 지정 (O44.cleanup_scope); 검증 결과 (O29.result); 자료 참조 (O12) | 정리 대상 지정 (O44.target)=PURGE_EXACT_TARGET [profile_condition_and_applicable_target] |  | P |
| K-040 | I | 정리 대상 지정 (O44.cleanup_scope); 정리 처리 기록 (O45.physical_purge_evidence); 증거 (O43) | 정리 처리 기록 (O45.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| K-043 | I | 운영 기록 (O40); 정리 대상 지정 (O44.retention_basis); 검증 결과 (O29.result) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| K-044 | I | 정리 처리 기록 (O45); 증거 (O43) | 운영 기록 (O40)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| K-101 | I | 저장본 (O08#ST13); 정리 대상 지정 (O44); 검증 결과 (O29.result) | 저장본 (O08#ST13)=ABSENT [profile_condition_and_applicable_target] |  | B |
| K-102 | I | 자료 참조 (O12); 정리 대상 지정 (O44); 검증 결과 (O29.result) | 자료 참조 (O12)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N16 | I | 자체 계정 (O01#ST11); 검증 결과 (O29.result); 정리 처리 기록 (O45.result) | 자체 계정 (O01#ST11)=DELETED [profile_condition_and_applicable_target] |  | B |
| N17 | U | 접근 권한 (O05); 인증 세션 (O04) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | B |
| N18 | I | 인증 세션 (O04#ST15); 인증 세션 (O04.disposal_required) | 인증 세션 (O04#ST16)=PENDING [profile_condition_and_applicable_target]; 인증 세션 (O04.secret_material_ref)=PURGE [profile_condition_and_applicable_target] |  | P |
| N19 | I | 정리 처리 기록 (O45.result); 정리 처리 기록 (O45.evidence) |  |  | P |
| L-001 | U |  | 모니터링 설정 (O46)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-002 | I | 모니터링 설정 (O46); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 검증 결과 (O29.result)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-003 | I | 모니터링 설정 (O46); 검증 결과 (O29.result); 문제 (O41) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-004 | U | 모니터링 설정 (O46) | 승인 (O33.scope_approval_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-005 | I | 모니터링 설정 (O46); 승인 (O33); 검증 결과 (O29.result) | 모니터링 설정 (O46.activation_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-006 | I | 모니터링 설정 (O46); 접근 권한 (O05); 플랫폼 업무 규칙 (O20) | 조회 처리 (O37.response_ref)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-007 | I | 모니터링 처리 (O47.change_ref); 증거 (O43) | 제공 정보 (O42)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-008 | U | 모니터링 설정 (O46); 모니터링 처리 (O47) | 요청 (O22)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| L-009 | I | 모니터링 설정 (O46); 모니터링 처리 (O47); 접근 권한 (O05) | 모니터링 처리 (O47.termination_evidence)=specified_by_profile_effect [profile_condition_and_applicable_target]; 접근 권한 (O05.access_gate)=BLOCK [profile_condition_and_applicable_target] |  | C |
| L-010 | I | 인증 세션 (O04#ST15); 모니터링 설정 (O46); 모니터링 처리 (O47) |  | K-031 [MONITOR_DISPOSAL_REQUIRED]; K-034 [MONITOR_DISPOSAL_CHECK] | C |
| N24 | U | 모니터링 설정 (O46); 승인 (O33) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | C |
| N25 | U | 모니터링 처리 (O47); 제공 정보 (O42) |  |  | C |
| B-104 | U | 편집 문맥 (O09); 저장본 (O08) | 제공 정보 (O42.selection_intent)=specified_by_profile_effect [profile_condition_and_applicable_target] |  | P |
| B-105 | U |  |  |  | Z |

## 검증 한계
17개 참조/경계 검사. 원래 조건/효과에 대한 발자국 전수 작성. 24개 통합 변형은 원 정의 보존, 개별 원자 발자국 미전개. 7개 핵심 게이트만 명시 구조화; 전체 조건 Boolean 전개, 실제 원자 위치의 필드 단위 최소성, W05 상태 전이/도달성·W06 정책, 팀원 전수 계약 및 제품 시험 미완료. 33개 구성 후보에 대한 구조적 표현 확인이지 의미 완전성 보증 아님.

[개념 원장](w04-semantic-concepts.json) · [원자 효과 원장](w04-atomic-logical-effects.json)
