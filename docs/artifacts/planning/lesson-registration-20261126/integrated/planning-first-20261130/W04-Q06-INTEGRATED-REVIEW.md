# W04 Q06 통합 용어 보완 검토서 — 2026-12-01

> **후속 기준 변경(2026-12-01):** R01 지시에 따라 용어 완료 기준은 계획·구현에서 필요한 의미적 구별과 영향 경계이다. 아래 원래 검토 시점의 잔여 상세 필드·실행 비교식은 일률적 W04 종료 차단 조건이 아니다. 최신 [구별 가능성 검토 및 F01~F04 명시 보완](w04-distinguishability-closeout.json)이 충돌하는 해석보다 우선한다. 기존 상세 내용은 이력 및 전수 검토 입력으로 유지한다.

상태: **보완 후보 작성 및 구조/핵심 논리 검증 완료, 전수 의미 검증 미완료**. R01 사용자 최종 검토 및 main 병합 전.

## 범위와 결과

- 원본 314개 프로필과 통합 변형 24개를 모두 연결하였다. 변형은 추가 외부 실행이 아닌 기존 정의의 정확 범위 특수화이다.
- 원본 프로필 조회 822개, 변화 365개; 변형 조회 97개, 변화 30개. 추가 외부 맥락 후보 4개는 별도 집계한다.
- 기존 원장에 대한 직접 보완 24개 프로필과 후속 H-017 저장 대상 분리, 외부 실제 효과 맥락 후보 4개를 기록하였다.
- 새 구조/경계 검사 17/17 및 핵심 7개 논리 게이트 31/31, 종료 판정 6/6 통과. 이는 제품 검증 또는 전체 조건 증거 바인딩의 검증이 아니다.
- 조건부 12개 및 제외 1개 그대로 유지. 실제 지원·MVP·실행 권한·팀원 기존 계약 변경 승인 없음.

## 실제 수정한 의미 결함

| 프로필 | 문제/보완 |
|---|---|
| A-003 | 가입 후 인증 수단 귀속 누락 |
| B-017 | 명시 제거 시 값 처리 누락 |
| B-021 | DRAFT 범위 및 집합 원자성 |
| B-023 | LATEST 범위 및 집합 원자성 |
| A-007 | 거절과 불명 구별 |
| G-018 | 수락 후 수락 기록 변경 금지 |
| K-005 | ACCEPTED는 PX02 결과값이 아님 |
| K-023 | ACCEPTED는 PX02 결과값이 아님 |
| H-027 | 응답 미수신 상태에서 응답 객체 생성 금지 |
| K-039 | 정리 대상 지정자는 실제 파기 대상 아님 |
| K-031 | 파기 시도와 실제 파기 확인 구별 |
| N18 | 파기 시도와 실제 파기 확인 구별 |
| E-101 | 세션 상태 열거 및 부재 방지 |
| H-022 | 외부 공개와 운영 독립 |
| I-005 | 조회 결과 정확 열거 |
| I-006 | 적용 여부 독립 |
| I-007 | 관측 값과 상태 독립 |
| N12 | 시도 상태 근거별 판정 |
| J-004 | 종료 판정별 정확 조건 |
| J-017 | 종료 UNKNOWN 후속 근거 갱신 |
| I-021 | 반영본 값과 증거의 범위 고정 |
| I-023 | 마지막 활성 반영 범위 종료에만 부재 |
| K-034 | 폐기 성공 증거 필요 |
| H-018 | 제출 상태와 심사 상태의 초기화 구별 |
| H-017 | 관리 대상 자체 저장값과 제출안/외부 초안 저장값을 다른 위치에 기록 |
| XQ06-01~04 | 제출 철회, 대표 서비스, 첨부, 외부 초안의 외부 실제 효과를 외부 주체 맥락 후보로 보완 |

## 남은 작업과 판정

1. O01.identity/profile, O08.content, O28.mapped_values 등의 집합형 슬롯과 정확 정보 항목·값·범위의 전수 정의/최소성. R02의 실제 계약과 플랫폼별 필드 근거를 대조해야 한다. 가격의 금액·통화·기준·회차·시간·인원, 자료의 식별·목적·가시성·권리 판정 등이 서로 구별되어야 함은 확인했지만 전체 항목 전수 완료로 보지 않는다.
2. 모든 조건의 자연어 leaf는 사람이 검토할 수 있는 명시 표현으로 보완했으나 모든 leaf를 정확 객체·속성·값·증거 비교식으로 바인딩하지는 않았다. 24개 술어/7개 핵심 게이트 모델 외에는 실행 가능한 조건 판정기가 아니다.
3. 상태 전이/도달성 및 정상·오류·반복·불명 흐름 전수 검증은 W05, 정책 미결은 W06, 플랫폼/팀원 상세 계약 교차검증은 W07이다. W04의 미결 의미 사항을 완료로 표시하거나 단순 후속 단계로 넘기지 않는다.

## 재현 근거

- [통합 원장](w04-q06-consolidated.json) — blob b036ba35c99f4219b57a1d185c7a0dddb19cec32
- [핵심 게이트 논리 사례](w04-q06-gate-replay.json) — blob c27993aa2a0edb3e64111f06ecf5dafff162f9d6
- [개념 및 상태 사전](w04-semantic-concepts.json) — blob c259f57ba237f8c6a4b84d446e0d41244dfd8099
- [24개 직접 보완 원장](w04-q06-corrections.json) — blob bc30a56ab79bc0092f77ba367a39ed9dedfceafa
- [기존 의미 검토](W04-SEMANTIC-REMEDIATION-REVIEW.md)

## 전수 검토: 주체와 객체·상태 축

주체: U 사용자 — 자체 계정과 인증/권한을 갖거나 가입·인증을 시도하는 사람; 강사는 역할이지 주체 종류가 아님.; I 내부 시스템 — 차자유의 논리적 처리 주체. 브라우저/UI/서버/DB/에이전트 분할은 구현 책임.; X 외부 시스템 — 외부 플랫폼의 실제 처리 및 응답 주체; 해당 외부 동작을 차자유 구현 의무로 취급하지 않음..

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

| 축 | 명칭 | 귀속 | 값 |
|---|---|---|---|
| ST01 | 업무 진행 상태 | 개별 업무 | PREPARING, ACCEPTED, EXECUTING, VERIFYING, ENDED |
| ST02 | 목표별 실행 시도 확인 | 목표 실행 단위 | NOT_ATTEMPTED, ATTEMPTED, UNKNOWN |
| ST03 | 목표 달성 결과 | 업무 결과 | UNDETERMINED, CONFIRMED, FAILED, UNKNOWN, NOT_REACHED |
| ST04 | 조회 처리 결과 | 조회 처리 | UNDETERMINED, RETURNED, BLOCKED, ERROR, UNKNOWN, NOT_REACHED |
| ST05 | 관측 항목 적용 여부 | 관측 사실 | APPLICABLE, NOT_APPLICABLE, UNKNOWN |
| ST06 | 관측 사실의 판정 | 관측 사실 | NOT_CHECKED, PRESENT, ABSENT, UNKNOWN |
| ST07 | 외부 제출 상태 | 외부 제출 건 | NOT_SUBMITTED, SUBMITTED, WITHDRAWN |
| ST08 | 외부 심사 상태 | 외부 제출 건 | PENDING, APPROVED, REJECTED |
| ST09 | 외부 공개 여부 | 외부 관리 대상 | VISIBLE, NOT_VISIBLE |
| ST10 | 외부 운영 여부 | 외부 관리 대상 | ACTIVE, INACTIVE |
| ST11 |  | 자체 계정 | ACTIVE, DELETING, DELETED |
| ST12 |  | 레슨 | ACTIVE, DELETING, DELETED |
| ST13 |  | 저장본 | PRESENT, ABSENT |
| ST14 |  | 외부 계정 연결, 레슨 관리 연결 | LINKED, UNLINKED |
| ST15 |  | 인증 세션 | USABLE, UNUSABLE |
| ST16 |  | 인증 세션 | PENDING, DISPOSED |

## 전수 검토: 기본 314개 프로필

표의 조회와 변화는 논리 위치이며, 객체 전체의 암묵적인 쓰기 권한이나 플랫폼 요청 횟수를 의미하지 않는다. 정책/범위/근거 미확인은 실제 실행을 허용하지 않는다.

| ID | 주체 | 범위 | 조건 | 조회 대상 | 변화 대상·값 | 재사용 |
|---|---|---|---|---|---|---|
| A-001 | U | base_design | 가입 의사 명시 | — | 요청 (O22) ← 가입 요청: 선택 자체 인증 수단과 가입 입력을 정확 가입 문맥에 전달 | — |
| A-002 | I | base_design | 가입 요청 수신 | 요청 · payload (O22.payload); 자체 계정 (O01); 자체 인증 수단 · method (O02.method) | 검증 결과 · result (O29.result) ← 가입 필수 항목 존재, 계정 식별 중복, 인증 수단 요건 각각 PX05 판정 | — |
| A-003 | I | base_design | 가입 필수 검증 모두 충족 AND 새 계정 식별 중복 없음 AND 인증 수단 결합 조건 충족 | 요청 · payload (O22.payload); 검증 결과 · result (O29.result) | 자체 계정 (O01) ← 새 자체 계정 식별과 계정 정보 성립, O02 인증 수단 결합 필요; 자체 계정 · ST11 (O01#ST11) ← ACTIVE; 자체 인증 수단 (O02) ← 정확 account_id와 method/ref에 인증 수단 성립 [가입 수단 결합 조건 충족]; 자체 인증 수단 · credential_verifier (O02.credential_verifier) ← 선택 인증 방식에 대응하는 검증자 참조 [검증자 방식에 해당; 원문 비밀 제외] | — |
| A-004 | U | base_design | 기존 계정 접근 의사 AND 인증 수단 선택 | 자체 인증 수단 · method (O02.method) | 요청 (O22) ← 자체 인증 요청: 계정 단서·선택 인증 수단과 인증 입력 | — |
| A-005 | I | base_design | 자체 인증 요청 수신 | 인증 시도 · evidence (O03.evidence); 자체 인증 수단 · credential_verifier (O02.credential_verifier) | 인증 시도 · result (O03.result) ← 정확 인증 시도의 PX03 성공/거절/추가 요구/오류/불명 | — |
| A-006 | I | base_design | 자체 인증 SUCCEEDED AND 정확 계정 ACTIVE AND 자체 이용 권한 확인 AND 실제 세션 확보 | 자체 계정 (O01); 인증 시도 · result (O03.result); 접근 권한 (O05) | 인증 세션 (O04) ← 해당 계정 범위 OWN 세션 식별 및 접근 범위 성립; 인증 세션 · ST15 (O04#ST15) ← USABLE | — |
| A-007 | I | base_design | (자체 인증 거절 확인 OR 계정 이용 불가 확인 OR 접근 조건 미확인) | 검증 결과 · result (O29.result); 인증 시도 · result (O03.result); 요청 (O22) | 명령 처리 기록 · result (O23.result) ← 거부 확인 REJECTED, 불명 UNKNOWN 구별; 제공 정보 (O42) ← 정확 차단 이유 및 허용 복구 경로, 인증 비밀 제외 | — |
| A-008 | I | base_design | 자체 조회/변경/실행 요청 수신 | 자체 계정 (O01); 접근 권한 (O05); 인증 세션 · ST15 (O04#ST15) | 검증 결과 · result (O29.result) ← 요청 주체·대상·동작의 계정 소유·세션 사용 가능·권한 일치 각각 PX05 | — |
| A-009 | U | base_design | 본인 계정 조회 의사 AND 자체 세션 사용 가능 AND 조회 접근 허용 | — | 요청 (O22) ← 계정 정보 조회 요청: account_id와 항목 | — |
| A-010 | I | base_design | 계정 조회 요청 수신 AND 조회 권한 확인 | 자체 계정 · identity/profile (O01.identity/profile) | 제공 정보 (O42) ← 허용된 계정 프로필 항목 값, 인증 비밀 제외 | — |
| A-011 | U | base_design | 계정 변경 의사 AND 관리 가능한 필드 지정 | 자체 계정 · identity/profile (O01.identity/profile) | 요청 (O22) ← 계정 정보 변경 요청: account_id, 필드 키와 새 값 | — |
| A-012 | I | base_design | 계정 변경 요청 수신 | 요청 · payload (O22.payload); 자체 계정 · identity/profile (O01.identity/profile); 인증 시도 · result (O03.result) | 검증 결과 · result (O29.result) ← 소유·필드 유효성·고유값 중복·필요 재인증 각각 PX05 | — |
| A-013 | I | base_design | 계정 정보 변경 검증 충족 AND 계정 ACTIVE | 요청 · payload (O22.payload); 검증 결과 · result (O29.result) | 자체 계정 · identity/profile (O01.identity/profile) ← 요청된 관리 가능 필드별 새 값; account_id 유지 | — |
| A-014 | U | base_design | 자체 접근 불가 AND 복구 경로 존재 AND 복구 의사 | — | 요청 (O22) ← 복구 요청: 계정 단서·수단·본인 확인 의사 | — |
| A-015 | I | base_design | 복구 요청 수신 | 자체 인증 수단 · recovery_evidence (O02.recovery_evidence); 인증 시도 · evidence (O03.evidence) | 검증 결과 · result (O29.result) ← 복구 요건과 본인 확인 근거 각각 PX05 | — |
| A-016 | I | base_design | 복구 검증 충족 AND 정확 계정과 새 수단 일치 | 검증 결과 · result (O29.result); 요청 · payload (O22.payload) | 자체 인증 수단 · credential_verifier (O02.credential_verifier) ← 해당 O02 검증자 교체 또는 허용 새 수단 결합, 원문 비밀 제외 | — |
| A-017 | U | base_design | 본인 OWN 세션 이용 중 AND 로그아웃 의사 | 인증 세션 (O04) | 요청 (O22) ← 자체 세션 종료 요청: session_ref | — |
| A-018 | I | base_design | (로그아웃 수락 OR 만료 확인 OR 권한 철회 확인) | 인증 세션 · ST15 (O04#ST15) | 인증 세션 · ST15 (O04#ST15) ← UNUSABLE | — |
| A-019 | U | base_design | 설정 접근 허용 AND 변경 의사 | 이용 설정 · preview_enabled (O06.preview_enabled) | 요청 (O22) ← 설정 변경 요청: account_id, preview_enabled Boolean | — |
| A-020 | I | base_design | 설정 변경 요청 수신 AND 소유·값 유효성 검증 충족 | 요청 · payload (O22.payload); 검증 결과 · result (O29.result) | 이용 설정 · preview_enabled (O06.preview_enabled) ← 해당 계정 preview_enabled 요청값 | — |
| A-021 | I | base_design | 설정 조회 요청 수신 AND 접근 허용 | 이용 설정 · preview_enabled (O06.preview_enabled) | 제공 정보 (O42) ← 현재 계정 preview_enabled 값 | — |
| N26 | U | base_design | 유효 계정 AND 설정 조회 권한 AND 조회 의사 | — | 요청 (O22) ← 설정 조회 요청: account_id, preview_enabled | — |
| A-101 | I | base_design | 정확 계정 처리 기록과 반환 범위 확인 | 명령 처리 기록 · result (O23.result); 명령 처리 기록 · result_evidence (O23.result_evidence) | 제공 정보 (O42) ← 해당 명령 결과·근거·조치, 비밀 제외 | — |
| A-102 | I | base_design | (설정 저장 처리 결과 확보 OR 결과 미확인 확인) | 명령 처리 기록 · result (O23.result); 이용 설정 · preview_enabled (O06.preview_enabled) | 제공 정보 (O42) ← 현재 설정값과 해당 저장 명령 결과 독립 표시 | — |
| B-001 | U | base_design | 새 레슨 작성 의사 | — | 제공 정보 · payload (O42.payload) ← 작성 문맥에 입력한 필드 키·값·범위 전달 | — |
| B-002 | U | base_design | 사진/파일 제공 의사 AND 자료 선택 | — | 제공 정보 · payload (O42.payload) ← 자료 원문/참조·목적·문맥·사용권 근거 전달 | — |
| B-004 | I | base_design | (자료 추가 요청 OR 자료 변경 요청) | 자료 · media_type (O11.media_type); 자료 · content_ref (O11.content_ref); 자료 · rights_evidence (O11.rights_evidence) | 검증 결과 · result (O29.result) ← 정확 자료 형식/크기/접근/사용권 각각 PX05 | — |
| B-005 | U | base_design | 제3자 권리 확인 필요 AND 사용자 답변 의사 | 자료 · rights_evidence (O11.rights_evidence) | 제공 정보 · confirmation (O42.confirmation) ← 해당 자료·사용 목적에 대한 사용자 권리 확인 근거 | — |
| B-006 | I | base_design | 자료 추가/교체/제거 의사 AND 편집 문맥 및 참조 지정 AND 추가/교체이면 자료 확보 확인 | 자료 · acquisition_evidence (O11.acquisition_evidence); 편집 문맥 · material_intent (O09.material_intent); 자료 참조 (O12) | 자료 참조 (O12) ← 정확 편집 문맥 자료 참조만 추가/교체/제거 | — |
| B-007 | U | base_design | 본인 레슨 목록 조회 의사 AND 자체 접근 허용 | — | 요청 (O22) ← 레슨 목록 조회 요청: account_id, 유효 레슨 범위 | — |
| B-008 | I | base_design | 본인 목록 요청 수신 AND 접근 허용 | 레슨 · ST12 (O07#ST12); 레슨 · owner_ref (O07.owner_ref) | 제공 정보 (O42) ← 소유 일치, 이용 가능한 레슨 목록; 삭제 레슨 제외 | — |
| B-009 | U | base_design | 기존 레슨 재사용 의사 AND 레슨 및 저장본 종류 선택 | 레슨 (O07); 저장본 · copy_kind (O08.copy_kind) | 제공 정보 · selection_intent (O42.selection_intent) ← lesson_id와 DRAFT/LATEST/APPLIED 중 정확 조회/편집 기준 선택; APPLIED 직접 편집 금지 | — |
| B-010 | I | base_design | 레슨 소유·조회 접근 허용 AND 저장본 종류 선택 AND 업무 정보 기준이면 LATEST 명시 확정 확인 | 저장본 · ST13 (O08#ST13); 저장본 · content (O08.content) | — | — |
| B-011 | I | base_design | 저장본 조회 처리 종료 | 저장본 · ST13 (O08#ST13); 저장본 · content (O08.content); 명령 처리 기록 · result (O23.result) | 제공 정보 (O42) ← 선택 저장본의 값/근거 있는 부재/오류/불명 분리 | — |
| B-012 | U | base_design | (신규 작성 문맥 존재 OR 기존 편집 문맥 선택) AND 공통 필드 변경 의사 | 편집 문맥 · common_values (O09.common_values) | 제공 정보 · payload (O42.payload) ← COMMON 필드 키·새 값·편집 문맥 | — |
| B-013 | U | base_design | 플랫폼/대상별 값 지정 의사 AND 적용 범위 식별 | 편집 문맥 · platform_values (O09.platform_values) | 제공 정보 · payload (O42.payload) ← PLATFORM 범위·플랫폼/대상 키·필드 키·값 | — |
| B-014 | U | base_design | 정확 입력 항목 제거 의사 | 편집 문맥 · selected_values (O09.selected_values); 레슨 정보 항목 · field_key (O10.field_key) | 제공 정보 · payload (O42.payload) ← 문맥·범위·필드 키 및 CLEAR 의도, UNSET과 구별 | — |
| B-015 | U | base_design | 자료 교체 의사 AND 기존 참조와 새 자료 선택 | 자료 참조 (O12); 자료 (O11) | 제공 정보 · material_intent (O42.material_intent) ← 정확 교체 참조·새 자료·목적 | — |
| B-016 | U | base_design | 자료 참조 제거 의사 AND 정확 참조 지정 | 자료 참조 (O12) | 제공 정보 · selection_intent (O42.selection_intent) ← 편집 문맥의 참조 제거 의도; 원문 파기 아님 | — |
| B-017 | I | base_design | (입력 제공 OR 변경 제공 OR 명시 제거 OR 확인된 외부 정보 명시 적용) AND 작성 문맥·필드·범위 식별 | 제공 정보 · payload (O42.payload); 편집 문맥 (O09); 레슨 정보 항목 · field_key (O10.field_key) | 레슨 정보 항목 · value_presence (O10.value_presence) ← V05 VALUE/CLEAR/UNSET 구별; 레슨 정보 항목 · value (O10.value) ← 정확 편집 문맥/범위/필드의 제공 또는 확인된 값 [V05 = VALUE]; 레슨 정보 항목 · value (O10.value) ← 유효 값 제거; CLEAR 의도 유지 [V05 = CLEAR] | — |
| B-018 | U | base_design | 작성 정보 임시저장 의사 | 편집 문맥 (O09); 저장본 · copy_kind (O08.copy_kind) | 요청 (O22) ← DRAFT 저장 요청: 문맥/lesson_id, 변경 기준, 내용 범위 | — |
| B-019 | I | base_design | DRAFT/LATEST 저장 요청 수신 | 요청 · payload (O22.payload); 레슨 · owner_ref (O07.owner_ref); 저장본 · change_ref (O08.change_ref); 자료 참조 (O12) | 검증 결과 · result (O29.result) ← 소유·대상·저장 형식·충돌 각각 PX05; DRAFT 미완성 허용, LATEST 확정과 외부 필수값 구별 | — |
| B-020 | I | base_design | 최초 저장 수락 AND 해당 레슨 미생성 확인 AND 최초 저장본과 동일 논리 커밋 | 검증 결과 · result (O29.result); 요청 · payload (O22.payload) | 레슨 (O07) ← 새 lesson_id 성립; 레슨 · owner_ref (O07.owner_ref) ← 정확 자체 account_id 소유 관계; 레슨 · ST12 (O07#ST12) ← ACTIVE | — |
| B-021 | I | base_design | (자동 임시저장 조건 충족 OR 명시 임시저장 요청) AND 소유·대상·충돌·저장 검증 통과 AND 최초이면 B-020과 정합 | 편집 문맥 (O09); 검증 결과 · result (O29.result); 레슨 (O07); 저장본 · ST13 (O08#ST13) | 레슨 정보 항목 · value (O10.value) ← DRAFT 내 정확 필드별 값 반영 [필드별 VALUE; DRAFT only]; 저장본 · ST13 (O08#ST13) ← PRESENT; 저장본 · change_ref (O08.change_ref) ← 새 DRAFT 변경 기준; 레슨 정보 항목 · value_presence (O10.value_presence) ← V05 입력 의도 [정확 DRAFT 필드별]; 레슨 정보 항목 · value (O10.value) ← 유효값 제거 [DRAFT 필드 CLEAR]; 자료 참조 (O12) ← 정확 DRAFT 자료 참조 변경 [자료 참조 변경 포함] | — |
| B-022 | U | base_design | 확정할 편집 범위 선택 AND LATEST 저장 명시 의사 | 편집 문맥 (O09); 저장본 · copy_kind (O08.copy_kind) | 요청 (O22) ← LATEST 저장 요청: 문맥/lesson_id·내용 범위·변경 기준 | — |
| B-023 | I | base_design | LATEST 확정 저장 명시 AND 소유·대상·충돌·확정 저장 검증 충족 AND 최초이면 B-020과 정합 | 편집 문맥 (O09); 검증 결과 · result (O29.result); 레슨 (O07); 저장본 · ST13 (O08#ST13) | 레슨 정보 항목 · value (O10.value) ← LATEST 내 정확 필드별 확정값 반영 [필드별 VALUE; LATEST only]; 저장본 · ST13 (O08#ST13) ← PRESENT; 저장본 · change_ref (O08.change_ref) ← 새 LATEST 변경 기준; 레슨 정보 항목 · value_presence (O10.value_presence) ← V05 입력 의도 [정확 LATEST 필드별]; 레슨 정보 항목 · value (O10.value) ← 유효값 제거 [LATEST 필드 CLEAR]; 자료 참조 (O12) ← 정확 LATEST 자료 참조 변경 [자료 참조 변경 포함] | — |
| B-024 | I | base_design | (저장 결과 확보 OR 응답 불명 확인) | 명령 처리 기록 · result (O23.result); 명령 처리 기록 · result_evidence (O23.result_evidence); 저장본 · change_ref (O08.change_ref) | 제공 정보 (O42) ← 정확 DRAFT/LATEST 및 변경 기준의 저장 결과/근거/조치 | — |
| B-025 | I | base_design | (동일 저장 대상 충돌 확인 OR 저장 부적합 확인) | 요청 (O22); 저장본 · change_ref (O08.change_ref); 검증 결과 · result (O29.result) | 명령 처리 기록 · result (O23.result) ← REJECTED; 명령 처리 기록 · conflict_ref (O23.conflict_ref) ← 정확 충돌 기준 또는 위반 근거 | — |
| B-026 | U | base_design | (저장 응답 불명 OR 충돌 확인) AND 결과 확인 의사 | — | 요청 (O22) ← 저장 요청 식별 및 해당 저장본 결과 조회 요청 | — |
| B-027 | I | base_design | (저장 결과 불명 OR 동일 명령 반복) AND 정확 명령·저장본 식별 | 명령 처리 기록 · result (O23.result); 명령 처리 기록 · result_evidence (O23.result_evidence); 저장본 · change_ref (O08.change_ref) | — | — |
| B-028 | U | base_design | (충돌 해소 의사 OR 작업 재개 의사) AND 유효 저장본 및 범위 선택 | 저장본 · content (O08.content); 편집 문맥 · base_ref (O09.base_ref) | 편집 문맥 · editing_basis (O09.editing_basis) ← 선택 저장본 종류·변경 기준·복귀 범위 | — |
| B-029 | I | base_design | 자료 참조 추가/교체/제거 요청 수신 | 자료 참조 (O12); 저장본 (O08); 실행 근거 (O34) | 검증 결과 · result (O29.result) ← 참조 소유·다른 저장본/레슨/업무 보호 조건 각각 PX05 | — |
| B-030 | I | base_design | 명시 저장에 자료 변경 포함 AND 참조·소유 검증 통과 | 편집 문맥 · material_refs (O09.material_refs); 검증 결과 · result (O29.result); 자료 참조 (O12) | 자료 참조 (O12) ← 선택 저장본·목적별 자료 참조만 추가/교체/해제 | — |
| B-031 | U | base_design | DRAFT 삭제 의사 AND 정확 DRAFT 지정 | 저장본 · copy_kind (O08.copy_kind) | 요청 (O22) ← 편집본 논리 삭제 요청: lesson_id, DRAFT | — |
| B-032 | I | base_design | DRAFT 소유·삭제 권한·참조 조건 충족 | 저장본 · ST13 (O08#ST13); 검증 결과 · result (O29.result) | 저장본 · ST13 (O08#ST13) ← ABSENT | — |
| B-033 | I | base_design | DRAFT 삭제 처리 판정 확보 | 저장본 · ST13 (O08#ST13); 정리 처리 기록 · result (O45.result) | 제공 정보 (O42) ← 해당 편집본 존재 여부·정리 결과·필요 조치 | — |
| N01 | I | base_design | 자료 제공/접근 요청 수신 AND 허용된 확보 절차 적용 | 제공 정보 · payload (O42.payload) | 자료 (O11) ← 실제 확보 시 O11 식별·내용 참조·목적·근거 성립 [실제 해당 자료 또는 세션 확보 확인]; 명령 처리 기록 · result (O23.result) ← 확보 처리 PX02 및 PX09 근거 | — |
| B-101 | U | base_design | 저장 DRAFT 복귀 의사 AND 조회 접근 허용 | — | 요청 (O22) ← DRAFT 목록 또는 지정 편집본 조회 요청 | — |
| B-102 | I | base_design | 편집본 조회 요청 AND 소유·접근 확인 | 저장본 · ST13 (O08#ST13); 저장본 · content (O08.content); 레슨 · owner_ref (O07.owner_ref) | 제공 정보 (O42) ← PRESENT DRAFT 목록/내용·부재/불명 구분 | — |
| B-103 | I | base_design | 작성 문맥 변경 AND 자동저장 조건 충족 AND 소유·대상·충돌 검증 통과 | 편집 문맥 (O09); 검증 결과 · result (O29.result); 저장본 · change_ref (O08.change_ref) | — | B-021 [same_contract] |
| C-001 | U | base_design | 업무 계획 의사 | — | 요청 (O22) ← 플랫폼 업무 지원 범위 조회 요청: 플랫폼·대상·효과 후보 | — |
| C-002 | I | base_design | 지원 범위 조회 요청 수신 | 플랫폼 업무 규칙 · support_check (O20.support_check); 플랫폼 업무 규칙 · permission_check (O20.permission_check); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 플랫폼 업무 규칙 · completion_condition (O20.completion_condition) | 제공 정보 (O42) ← 정확 플랫폼·대상·효과·경로 관련성/지원/허용/필수·완료 규칙 | — |
| C-003 | U | base_design | 레슨 기반 준비 의사 AND 레슨 선택 | 레슨 (O07); 저장본 · copy_kind (O08.copy_kind) | 업무 선택 집합 · selected_lessons (O24.selected_lessons) ← 선택 lesson_id, 정보 변경 시 LATEST 기준 | — |
| C-004 | U | base_design | 지원 후보 범위 확인 AND 플랫폼·업무 종류 선택 | 외부 플랫폼 (O13); 업무 목표 · effect_kind (O26.effect_kind) | 업무 선택 집합 · selected_platforms (O24.selected_platforms) ← 선택 platform_id 집합; 업무 선택 집합 · selected_goals (O24.selected_goals) ← REGISTER/UPDATE/DELETE/READ 및 효과 후보 | — |
| C-005 | U | base_design | 업무 대상 지정 필요 AND 기존/신규 범위 선택 | 외부 대상 지정 · existing_target (O19.existing_target); 외부 대상 지정 · new_creation_scope (O19.new_creation_scope) | 업무 선택 집합 · selected_targets (O24.selected_targets) ← EXISTING 대상 참조 또는 NEW 플랫폼·계정·종류·부모 범위 | — |
| C-006 | U | base_design | 정확 목표/조회 항목 지정 의사 | 업무 목표 (O26); 외부 대상 지정 · shared_scope (O19.shared_scope) | 업무 선택 집합 · selected_goals (O24.selected_goals) ← 목표별 effect_kind·사실 범위; 업무 선택 집합 · selected_targets (O24.selected_targets) ← 대상 지정·공유 영향 범위 | — |
| C-007 | U | base_design | 하나 이상 지원 후보 선택 AND 레슨/계정/플랫폼/대상/목표 대응 식별 | 업무 선택 집합 · selected_lessons (O24.selected_lessons); 업무 선택 집합 · selected_platforms (O24.selected_platforms); 업무 선택 집합 · selected_targets (O24.selected_targets); 업무 선택 집합 · selected_goals (O24.selected_goals) | 업무 선택 집합 (O24) ← 명시 선택 후보 집합 성립, 수락·승인 아님 | — |
| C-008 | U | base_design | 선택 집합 변경 의사 AND 미수락 | 업무 선택 집합 (O24); 승인 (O33) | 업무 선택 집합 (O24) ← 해당 후보 집합 추가/제거/변경, 실질 승인 변경 N11 연결 | — |
| C-009 | I | base_design | 선택 업무 수신 AND 정확 목표·대상 확인 | 업무 선택 집합 (O24); 요청 (O22); 업무 목표 (O26); 외부 대상 지정 (O19) | 개별 업무 (O25) ← 후보별 준비 work_ref 성립; 개별 업무 · target_designation (O25.target_designation) ← 외부 대상 지정 참조; 개별 업무 · goal_ref (O25.goal_ref) ← goal_key 참조; 개별 업무 · 업무 진행 상태 (O25#ST01) ← PREPARING | — |
| C-010 | I | base_design | 플랫폼·대상·효과·경로 선택 AND (조사 근거 검토 가능 OR 근거 부족 확인) | 플랫폼 업무 규칙 · source (O20.source); 외부 대상 지정 (O19); 업무 목표 (O26); 접근 권한 · evidence (O05.evidence) | 플랫폼 업무 규칙 · relevance_check (O20.relevance_check) ← 레슨 핵심 업무 관련성 확인/미관련/불명; 플랫폼 업무 규칙 · support_check (O20.support_check) ← PX06 지원 판정; 플랫폼 업무 규칙 · permission_check (O20.permission_check) ← PX07 플랫폼 허용, 사용자 권한과 분리; 플랫폼 업무 규칙 · completion_check (O20.completion_check) ← 완료 근거 확보 가능/불가/불명 | — |
| C-011 | I | base_design | (지원 불충족 OR 지원 미확인 OR 필수 조건 불충족 OR 필수 조건 미확인) | 문제 (O41); 검증 결과 · result (O29.result); 플랫폼 업무 규칙 · support_check (O20.support_check) | 제공 정보 (O42) ← 영향 후보·제한 근거·조치/가이드 | — |
| C-012 | U | base_design | 실행 전 제외 의사 AND 정확 후보 지정 | 업무 선택 집합 (O24) | 업무 선택 집합 · excluded_targets (O24.excluded_targets) ← 제외 후보 참조 추가; 업무 선택 집합 · selected_targets (O24.selected_targets) ← 선택 집합에서 해당 후보만 제거 | — |
| C-013 | U | base_design | 정확 업무·대상 선택 AND 등록/정보 변경이면 LATEST 명시 확정 확인 AND 그 외 업무 필요한 정보 범위 지정 | 업무 선택 집합 (O24); 저장본 · ST13 (O08#ST13); 저장본 · copy_kind (O08.copy_kind) | 요청 (O22) ← 준비 요청: 업무 후보·대상·목표·필요 시 LATEST 기준 | — |
| C-014 | I | base_design | 업무 PREPARING 및 미수락 AND (사용자 제외/거절 OR 준비 불가) | 개별 업무 · 업무 진행 상태 (O25#ST01) | 개별 업무 · 업무 진행 상태 (O25#ST01) ← ENDED | — |
| C-101 | I | base_design | (레슨 등록 관련 선행 조건 존재 OR 선행 조건 미확인) | 플랫폼 업무 규칙 · field_rule (O20.field_rule); 플랫폼 업무 규칙 · support_check (O20.support_check); 문제 (O41) | 제공 정보 · guide_content (O42.guide_content) ← 최초 프로필·필수값·선행 절차·지원/허용/권한·직접 조치 안내 | — |
| N22-P | U | external_support_unverified | 최초 프로필 구성 등록 관련 AND 대상/정보·지원·권한 확인 AND 선택 의사 | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 · selected_goals (O24.selected_goals) ← PROFILE CREATE 또는 SAVE 정확 목표; 업무 선택 집합 · selected_targets (O24.selected_targets) ← 플랫폼·계정·프로필·공유 범위 | — |
| N22-R | U | external_support_unverified | 대표 서비스 지정 등록/갱신 관련 AND 지원·권한·공유 영향 확인 AND 선택 의사 | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 · selected_goals (O24.selected_goals) ← SET_PRIMARY 목표; 업무 선택 집합 · selected_targets (O24.selected_targets) ← 프로필 및 정확 대표 서비스 참조 | — |
| N22-O | U | external_support_unverified | 공개/모집 개시/제공 활성 레슨 업무 관련 AND 지원·권한·완료 조건 확인 AND 선택 의사 | 플랫폼 업무 규칙 (O20); 외부 대상 지정 (O19); 업무 목표 (O26) | 업무 선택 집합 · selected_goals (O24.selected_goals) ← PUBLISH 또는 ACTIVATE 정확 목표; 업무 선택 집합 · selected_targets (O24.selected_targets) ← 정확 대상·공개/운영 범위 | — |
| D-001 | I | base_design | 목표·플랫폼·대상 선택 | 플랫폼 업무 규칙 · field_rule (O20.field_rule); 업무 목표 (O26); 저장본 · content (O08.content) | 업무 준비 정보 · required_fields (O28.required_fields) ← 규칙별 필수/선택 필드·자료·조건·범위 | — |
| D-003 | I | base_design | 비구조화 입력 제공 AND 구조화 필요 | 제공 정보 · payload (O42.payload); 자료 (O11); 증거 (O43) | 레슨 정보 항목 (O10) ← 문맥별 해석 필드 키·범위·후보값; 레슨 정보 항목 · provenance (O10.provenance) ← 원문 위치와 근거, 사실 창작 금지 | — |
| D-004 | I | base_design | 업무 필수 정보 범위 확보 AND 등록/정보 변경이면 명시 확정 LATEST AND 기타 업무는 필요 정보만 | 저장본 · content (O08.content); 레슨 정보 항목 (O10); 업무 준비 정보 · required_fields (O28.required_fields); 보완안 · candidate_value (O30.candidate_value); 플랫폼 업무 규칙 · field_rule (O20.field_rule) | 업무 준비 정보 · mapped_values (O28.mapped_values) ← WORK 지정값 > PLATFORM 적용값 > COMMON 값, VALUE/CLEAR/UNSET 구분; 업무 준비 정보 · source_copy_ref (O28.source_copy_ref) ← 필요 시 LATEST change_ref; 업무 준비 정보 · rule_ref (O28.rule_ref) ← 필드별 규칙 참조; 업무 준비 정보 · provenance (O28.provenance) ← 값 선택 출처·근거 | — |
| D-005 | I | base_design | 형식/단위 변환 필요 AND 의미 보존 대응 규칙 확인 | 업무 준비 정보 · mapped_values (O28.mapped_values); 플랫폼 업무 규칙 · field_rule (O20.field_rule) | 업무 준비 정보 · mapped_values (O28.mapped_values) ← 정확 필드 형식/단위 변환값, 의미 변경 후보는 별도 보완 | — |
| D-006 | I | base_design | 자료 규격 차이 확인 AND 변환 가능·권리 조건 확인 | 자료 (O11); 플랫폼 업무 규칙 · field_rule (O20.field_rule) | 업무 준비 정보 · media_representation (O28.media_representation) ← 정확 자료의 허용 표현·규격·원문 연결 | — |
| D-007 | I | base_design | 검증 정보/규칙 식별 AND (최초 검증 OR 변경 영향 재검증) | 업무 준비 정보 (O28); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 자료 · rights_evidence (O11.rights_evidence); 외부 대상 지정 · shared_scope (O19.shared_scope); 증거 (O43) | 검증 결과 · result (O29.result) ← 정확 필드/규칙별 PX05 판정과 근거; 필수·형식·범위·의미·출처·공유·제약 구분 | — |
| D-013 | I | base_design | (필수 누락 OR 위반 OR 필수 의미 불명) AND 업무 영향 확인 | 검증 결과 · result (O29.result); 개별 업무 · 업무 진행 상태 (O25#ST01) | 개별 업무 · preparation_gate (O25.preparation_gate) ← BLOCK | — |
| D-014 | I | base_design | 사용자 사실 결정 필요 확인 | 검증 결과 · result (O29.result); 문제 (O41) | 요청 (O22) ← 업무/필드/문제별 보완 요청: 질문·사유 | — |
| D-015 | U | base_design | (보완 요청 수신 OR 사용자 보완 판단) AND 정확 대상 지정 | 보완안 · candidate_value (O30.candidate_value) | 제공 정보 · payload (O42.payload) ← 업무/필드별 값·자료·확인 근거 | — |
| D-016 | I | base_design | 자동 보완 허용 AND 근거 확보 AND 의미 보존 확인 | 업무 준비 정보 · mapped_values (O28.mapped_values); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 증거 (O43) | 업무 준비 정보 · mapped_values (O28.mapped_values) ← 정확 필드의 근거 있는 자동 보완 후보값 | — |
| D-017 | I | base_design | 검증 문제 확인 AND 허용 대안 존재 | 검증 결과 · result (O29.result); 보완안 (O30); 비교 결과 (O31) | 제공 정보 (O42) ← 대안·차이·공유 영향·불가 가능성 | — |
| D-018 | U | base_design | 대안 검토 AND 선택 의사 | 보완안 (O30) | 보완안 · selected_option (O30.selected_option) ← option_ref·적용 값/범위 또는 제외 | — |
| D-019 | U | base_design | 사용자 제안 거절 AND 보완안 지정 | 보완안 (O30) | 보완안 · decision (O30.decision) ← REFUSE | — |
| D-020 | I | base_design | (사용자 선택/확인 OR 의미 보존 보완 완료) AND 업무/필드 확인 | 보완안 · selected_option (O30.selected_option); 제공 정보 · payload (O42.payload); 업무 준비 정보 · mapped_values (O28.mapped_values) | 업무 준비 정보 · mapped_values (O28.mapped_values) ← 해당 업무 필드의 선택 보완값, 저장본 불변 | — |
| D-021 | U | base_design | 보완 재사용 의사 AND 업무만 사용 또는 DRAFT/LATEST·범위 선택 | 보완안 · candidate_value (O30.candidate_value); 저장본 · copy_kind (O08.copy_kind) | 보완안 · save_scope (O30.save_scope) ← 명시 저장 범위 또는 업무만 사용 선택 | — |
| D-022 | I | base_design | 명시 내부 저장 요청 AND DRAFT 또는 LATEST 선택 AND 해당 검증 충족 | 보완안 · save_scope (O30.save_scope); 보완안 · candidate_value (O30.candidate_value); 검증 결과 · result (O29.result) | — | B-021 [DRAFT]; B-023 [LATEST] |
| D-024 | I | base_design | (검증 완료 OR 필요 사실 확인 불가) | 검증 결과 · result (O29.result); 검증 결과 · issue_refs (O29.issue_refs); 증거 (O43) | 제공 정보 (O42) ← 업무/필드별 확인·위반·미확인·비적용·조치 | — |
| D-025 | I | base_design | 필수 제약 해소 불가 확인 | 검증 결과 · result (O29.result); 보완안 (O30); 개별 업무 · 업무 진행 상태 (O25#ST01) | 개별 업무 · preparation_gate (O25.preparation_gate) ← BLOCK; 제공 정보 (O42) ← 해당 업무 미실행/미수락 및 이유 | — |
| N02 | U | base_design | 구조화/검증 결과 제공 AND 사용자 검토 필요 | 레슨 정보 항목 (O10); 증거 (O43) | — | — |
| N03 | U | base_design | 잘못된 해석/값 확인 AND 정정 의사 | 레슨 정보 항목 (O10); 증거 (O43) | 제공 정보 · payload (O42.payload) ← 정확 필드·범위 정정 값과 근거 | — |
| N04 | U | base_design | (외부 효과 전 준비 실패 OR 준비 조건 변경) AND 기존 효과 불명 여부 확인 AND 새 준비 의사 | 검증 결과 · result (O29.result); 업무 준비 정보 (O28) | 요청 (O22) ← 새 준비 요청, 종료 실행 재개 아님 | — |
| D-101 | I | base_design | 플랫폼·대상·효과별 규칙 적용 검토 | 플랫폼 업무 규칙 · source (O20.source); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 외부 대상 지정 (O19); 업무 목표 (O26) | 검증 결과 · result (O29.result) ← 출처별 신뢰·충돌·영향 범위 PX05, 모의 근거 실제 확정 금지 | — |
| E-001 | I | base_design | 플랫폼·목표·경로 확정 | 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 외부 대상 지정 (O19); 업무 목표 (O26); 접근 권한 (O05) | 검증 결과 · result (O29.result) ← 공개 조회인지 계정·관리 권한 필요인지 판정, 근거 부족 UNKNOWN | — |
| E-002 | I | base_design | (필요 외부 권한 부재 OR 미확인) | 검증 결과 · result (O29.result); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 요청 (O22) ← 플랫폼/계정/업무별 사용자 인증/근거 요청 | — |
| E-003 | U | external_support_unverified | 직접 외부 인증 요구 AND 정확 플랫폼·계정 범위 확인 | 요청 · scope (O22.scope) | 인증 시도 (O03) ← EXTERNAL_WORK 인증 시도 식별·범위 성립; 비밀 기록 금지 | — |
| E-004 | X | external_context | 외부 플랫폼 인증 정보 수신 | 인증 시도 · evidence (O03.evidence) | 인증 시도 · result (O03.result) ← 해당 시도의 플랫폼 PX03 판정 | — |
| E-005 | U | external_support_unverified | 외부 추가 인증 요구 AND 사용자 직접 수행 | 인증 시도 · challenge (O03.challenge) | 인증 시도 (O03) ← 해당 인증 시도에 추가 응답/근거 연결; OTP 원문 기록 금지 | — |
| E-006 | I | external_support_unverified | (사용자 직접 인증 동작 종료 OR 플랫폼 인증 반환 확보 OR 인증 처리 오류/불명 확인) | 외부 처리 응답 (O36); 증거 (O43) | 인증 시도 · result (O03.result) ← 정확 외부 인증 시도 PX03 판정과 근거, 세션 확보/사용 가능과 별개 | — |
| E-007 | I | external_support_unverified | 정확 업무용 세션 확보 AND 계정·소유자·업무 범위 확인 AND 접근 허용 조건 충족 | 인증 세션 (O04); 외부 계정 (O14); 개별 업무 (O25); 접근 권한 (O05) | 인증 세션 · access_scope (O04.access_scope) ← EXTERNAL_WORK 세션의 정확 account/work/operation/expiry 범위, 비밀 로그 제외 | — |
| E-009 | I | external_support_unverified | 외부 인증 반환 또는 관측 근거 확보 | 외부 처리 응답 (O36); 증거 (O43); 외부 플랫폼 (O13) | 외부 계정 · native_account_ref (O14.native_account_ref) ← 확인된 안정 native_account_ref, 미확인이면 확정 금지; 외부 계정 · verification_evidence (O14.verification_evidence) ← 플랫폼·계정 범위·출처/시점의 검증 근거 | — |
| E-010 | I | external_support_unverified | 정확 계정·업무 후보 지정 | 외부 계정 (O14); 접근 권한 · evidence (O05.evidence); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 검증 결과 · result (O29.result) ← 각 효과/조회 경로의 O05 사용자 관리 권한 PX07, O20 허용과 독립 | — |
| E-011 | I | base_design | 인증·계정 검증 결과 확보 | 인증 시도 · result (O03.result); 외부 계정 · verification_evidence (O14.verification_evidence); 검증 결과 · result (O29.result) | 제공 정보 (O42) ← 정확 계정 일치/불일치 및 인증 결과/권한 판정·조치 | — |
| E-012 | U | base_design | (잘못된 계정 OR 복수 가능 계정) AND 사용자 선택 의사 | 외부 계정 · verification_evidence (O14.verification_evidence) | 업무 선택 집합 · selected_accounts (O24.selected_accounts) ← 업무에 사용할 검증 대상 외부 계정 참조, 권한 확정 아님 | — |
| E-013 | I | base_design | (필요 권한 불충족 OR 정확 계정 미확인 OR 플랫폼 허용 미확인) | 검증 결과 · result (O29.result); 접근 권한 (O05) | 개별 업무 · execution_gate (O25.execution_gate) ← BLOCK | — |
| E-014 | U | external_support_unverified | 검증된 계정과 연결 의사 | 외부 계정 · verification_evidence (O14.verification_evidence) | 요청 (O22) ← 외부 계정 연결 요청: 자체 계정·정확 플랫폼/native_account_ref | — |
| E-015 | I | external_support_unverified | 외부 계정 연결 요청 수신 | 외부 계정 연결 (O16); 외부 계정 (O14); 자체 계정 (O01); 접근 권한 (O05); 플랫폼 업무 규칙 (O20) | 검증 결과 · result (O29.result) ← 안정 식별·소유·허용·기존 활성 연결 중복/권한 조건 각각 PX05 | — |
| E-016 | I | external_support_unverified | 명시 연결 요청 AND 정확 계정·소유 및 연결 조건 충족 | 검증 결과 · result (O29.result); 자체 계정 (O01); 외부 계정 (O14) | 외부 계정 연결 · ST14 (O16#ST14) ← LINKED | — |
| E-017 | I | base_design | (연결 처리 결과 확보 OR 결과 불명 확인) | 외부 계정 연결 · ST14 (O16#ST14); 명령 처리 기록 · result (O23.result); 검증 결과 · result (O29.result) | 제공 정보 (O42) ← 해당 연결 상태·명령 결과·제한 사유와 조치 | — |
| E-018 | U | base_design | 자체 계정 소유 및 접근 허용 AND 연결 목록 조회 의사 | — | 요청 (O22) ← 자체 계정의 외부 연결 목록 조회 요청; 외부 로그인 요구 없음 | — |
| E-019 | I | base_design | 자체 계정 소유 및 조회 허용 AND 연결 조회 요청 수신 | 외부 계정 연결 · ST14 (O16#ST14); 인증 세션 · ST15 (O04#ST15) | 제공 정보 (O42) ← 검증된 내부 LINKED 관계와 현재 세션 사용 가능 여부 독립 표시 | — |
| E-020 | U | policy_pending | (인증 실패 OR 만료 확인) AND 새 인증 허용 AND 사용자 재인증 의사 AND 종료 업무 재개 아님 | 인증 시도 · result (O03.result); 개별 업무 · 업무 진행 상태 (O25#ST01) | 인증 시도 (O03) ← 정확 새 외부 인증 시도 식별·계정/업무 범위, 이전 시도와 분리 | — |
| E-021 | I | base_design | (인증 필수 조건 해소 불가 OR 안전 종료 필요) | 검증 결과 · result (O29.result); 개별 업무 · 업무 진행 상태 (O25#ST01); 목표 실행 단위 · attempt_status (O48.attempt_status) | 개별 업무 · execution_gate (O25.execution_gate) ← BLOCK | C-014 [UNACCEPTED]; J-004 [ACCEPTED_END] |
| E-022 | I | external_support_unverified | 공식 위임 경로 허용 확인 AND 별도 정책/보안/범위/폐기 승인 AND 정확 권한 확인 | 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 접근 권한 (O05); 개별 업무 (O25) | 인증 세션 (O04) ← 공식 승인 범위에 한정된 업무 세션 성립; 기본 직접 인증 대체 아님 [별도 공식 위임 정책 승인 및 정확 권한 확보 확인] | — |
| N06 | I | external_support_unverified | (직접 인증 성공 확인 OR 별도 승인된 공식 위임 인증 성공) AND 실제 임시 세션 확보 | 인증 시도 · result (O03.result); 외부 처리 응답 (O36); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 인증 세션 (O04) ← EXTERNAL_WORK session_ref 및 정확 계정·소유자·업무 범위 성립; 사용 가능 검증 별도 [실제 해당 자료 또는 세션 확보 확인] | — |
| E-101 | I | base_design | 정확 확보 세션 식별 AND 권한·범위·만료·인증 근거 검토 | 인증 세션 · access_scope (O04.access_scope); 인증 세션 · expiry (O04.expiry); 접근 권한 (O05); 인증 시도 · result (O03.result) | 인증 세션 · ST15 (O04#ST15) ← 모두 확인 충족이면 USABLE, 아니면 UNUSABLE; 존재하지 않는 세션 생성 금지 | — |
| N07 | U | base_design | 정확 계정·권한 확인 결과 제공 AND 사용자 확인 의사 | 외부 계정 · verification_evidence (O14.verification_evidence) | 제공 정보 · confirmation (O42.confirmation) ← 요청 계정과 실제 확인 계정의 사용자 일치/불일치 확인 근거 | — |
| F-003 | X | external_context | 외부 플랫폼에 목록 조회 요청 도달 AND 플랫폼 조회 권한·경로 허용 | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 처리 응답 (O36) ← 요청 계정/범위에 대한 플랫폼 목록 반환 또는 플랫폼이 제공한 오류 | — |
| F-004 | I | base_design | 목록 조회 응답 또는 오류 확보 | 외부 대상 지정 (O19); 증거 (O43) | 제공 정보 (O42) ← 확인된 후보별 정확 대상 단서, 목록 범위·미확인·오류 | — |
| F-005 | U | base_design | 목록 또는 직접 참조 후보 확인 AND 사용자 대상 지정 의사 | 외부 대상 지정 (O19) | 외부 대상 지정 · selection (O19.selection) ← 선택한 정확 대상 후보 참조; 검증 전 확정 아님 | — |
| F-006 | U | base_design | 기존 등록물 참조 알고 있음 AND 사용자 제공 의사 | — | 제공 정보 · payload (O42.payload) ← 플랫폼·링크/관리 참조·계정/부모 범위 단서 | — |
| F-008 | X | external_context | 외부 플랫폼에 상세/공개 조회 도달 AND 해당 경로 허용 | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 처리 응답 (O36) ← 정확 대상·요청 범위의 플랫폼 반환값/오류 | — |
| F-009 | I | external_support_unverified | 목록/상세/반환 참조와 출처 확보 | 외부 처리 응답 (O36); 증거 (O43); 외부 대상 지정 (O19) | 외부 대상 지정 · existing_target (O19.existing_target) ← 정확 플랫폼·종류·native_target_ref·계정/부모 범위, 불완전하면 후보로 유지; 외부 대상 지정 · identity_evidence (O19.identity_evidence) ← 식별 대응 검증 근거 | — |
| F-010 | I | external_support_unverified | 정확 대상과 계정 확보 AND 관리 권한 근거 평가 | 외부 관리 대상 (O15); 접근 권한 · evidence (O05.evidence); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 검증 결과 · result (O29.result) ← 정확 대상·효과별 권한 PX07 및 확인 근거; 사용자 진술만으로 ALLOWED 금지 | — |
| F-011 | I | base_design | (신규 등록 준비 OR 관리 연결 확인) AND 관련 기존 연결 및 불명 효과 증거 조회 | 외부 대상 지정 (O19); 레슨 관리 연결 (O17); 업무 결과 (O39); 목표 실행 단위 (O48) | 검증 결과 · result (O29.result) ← 기존 정확 연결/유사 후보/불명 동일 효과·중복 위험 각각 판정 | — |
| F-012 | I | base_design | (정확 대상 식별 근거 부족 OR 권한 근거 부족) | 외부 대상 지정 · identity_evidence (O19.identity_evidence); 문제 (O41) | 요청 (O22) ← 정확 업무/대상 후보의 필요한 식별·소유 단서 요청 | — |
| F-013 | U | base_design | 후보·차이 안내 제공 AND 사용자 선택/확인 의사 | 외부 대상 지정 (O19); 증거 (O43) | 제공 정보 · confirmation (O42.confirmation) ← 정확 후보에 대한 명시 확인; 소유/권한 판정 별도 | — |
| F-014 | U | external_support_unverified | 정확 대상·레슨·권한 확인 AND 명시 연결 의사 | 레슨 (O07); 외부 대상 지정 (O19) | 요청 (O22) ← 레슨 관리 연결 요청: lesson_id 및 정확 external_target_locator | — |
| F-015 | I | base_design | 관리 연결 수락 전 AND 요청 대상 및 관계 범위 식별 | 레슨 (O07); 외부 관리 대상 (O15); 레슨 관리 연결 (O17); 접근 권한 (O05); 외부 대상 지정 · shared_scope (O19.shared_scope); 플랫폼 업무 규칙 (O20) | 검증 결과 · result (O29.result) ← 소유·정확 대상·중복/공유 영향·허용 조건 각각 PX05 | — |
| F-016 | I | external_support_unverified | 명시 연결 승인 AND 정확 레슨/외부 대상·소유·연결 조건 모두 충족 | 검증 결과 · result (O29.result); 레슨 (O07); 외부 대상 지정 (O19) | 레슨 관리 연결 · ST14 (O17#ST14) ← LINKED | — |
| F-017 | I | base_design | (관리 연결 처리 결과 확보 OR 결과 불명 확인) | 레슨 관리 연결 · ST14 (O17#ST14); 명령 처리 기록 · result (O23.result); 검증 결과 · result (O29.result) | 제공 정보 (O42) ← 정확 관계 상태, 명령 처리 결과, 제한/미확인 범위 | — |
| F-018 | U | base_design | 외부 정보 재사용 의사 AND 출처 및 가져올 범위 선택 | 외부 관리 대상 (O15); 관측 사실 (O38) | 요청 (O22) ← 외부 정보 가져오기 요청: 정확 대상·관측 항목·범위 | — |
| F-019 | U | base_design | 외부 정보의 레슨 편집 적용 의사 AND 정확 편집 대상·정보 선택 | 레슨 (O07); 외부 관리 대상 (O15); 관측 사실 (O38) | 요청 (O22) ← 가져온 정보 적용 요청: lesson_id/편집 문맥, 관측 출처·필드 범위 | — |
| F-020 | I | base_design | 명시 가져오기 요청 수신 AND 선택한 외부 관측값과 근거 확보 | 관측 사실 (O38); 증거 (O43); 요청 · target_scope (O22.target_scope) | 편집 문맥 · selected_values (O09.selected_values) ← 편집 문맥에 확인된 선택 필드의 작성 후보값 및 출처; 미확인 값은 확정하지 않음 | — |
| F-021 | U | base_design | 외부 값/차이/미확인 근거 제공 AND 사용자 검토 의사 | 레슨 정보 항목 (O10); 증거 (O43) | 제공 정보 · confirmation (O42.confirmation) ← 선택 사실·차이·불확실 항목에 대한 사용자 명시 확인 | — |
| F-023 | I | base_design | (정확 ID 불충족 OR 권한 불충족 OR 지원 불충족 OR 필수 검증 미확인) | 검증 결과 · result (O29.result); 외부 대상 지정 (O19); 요청 (O22) | 명령 처리 기록 · result (O23.result) ← REJECTED; 제공 정보 (O42) ← 정확 연결 차단 이유 및 필요한 조치 | — |
| N08 | U | base_design | (시스템 제시 대상 부정확 확인 OR 대상 불일치 의심) AND 사용자 제외/재확인 의사 | 외부 대상 지정 (O19) | 제공 정보 · selection_intent (O42.selection_intent) ← 정확 후보 제외 또는 식별 재확인 요청 의도 | — |
| N09 | U | external_support_unverified | 허용된 최소 식별·소유 근거 필요 AND 사용자 제공 의사 | — | 제공 정보 · payload (O42.payload) ← 정확 대상의 최소 비민감 단서, 비밀번호/OTP 제외 | — |
| G-001 | I | base_design | 확인된 기존값 및 적용 예정값 확보 AND 같은 의미·대상 범위 지정 | 업무 준비 정보 · mapped_values (O28.mapped_values); 관측 사실 · observed_value (O38.observed_value); 외부 대상 지정 · shared_scope (O19.shared_scope) | 비교 결과 · comparison_result (O31.comparison_result) ← 필드별 일치/차이/비교 불가 및 공유 영향, 값 자체 불변 | — |
| G-002 | I | base_design | 정확 비교 결과 준비 | 비교 결과 (O31) | 제공 정보 (O42) ← 대상별 비교 전후값·차이·불명·공유 영향 | — |
| G-003 | I | base_design | 등록/정보 갱신 준비 AND 예상 미리보기 적용 필요 또는 설정상 제공 | 업무 준비 정보 · mapped_values (O28.mapped_values); 업무 준비 정보 · media_representation (O28.media_representation) | 미리보기 · content (O32.content) ← EXPECTED 표현: 정확 예정 필드값/자료 표현, 외부 저장 없음 | — |
| G-004 | I | external_support_unverified | 공식 미리보기 경로가 실제 외부 변경 없음을 확인 AND 조회 허용·필요 권한 확인 | 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 조회 처리 · target_scope (O37.target_scope); 외부 처리 응답 (O36) | 미리보기 · content (O32.content) ← OFFICIAL_READ 표현 및 출처, 외부 효과 없음을 확인한 정확 응답 | — |
| G-005 | I | base_design | 미리보기 단계 적용 AND 표현 확보 | 미리보기 (O32) | 제공 정보 (O42) ← EXPECTED/OFFICIAL_READ 종류와 정확 적용 예정 값/자료 | — |
| G-006 | U | base_design | 정보/비교/미리보기 제공 AND 사용자 검토 의사 | 미리보기 (O32); 비교 결과 (O31) | — | — |
| G-007 | U | base_design | 적용 예정값 변경 의사 AND 정확 업무/필드 지정 | 업무 준비 정보 (O28) | 요청 (O22) ← 재준비 요청: 변경할 정확 적용 정보/범위 | — |
| G-008 | I | base_design | 외부 변경 준비 AND 정확 대상·효과 및 적용 예정 정보 확보 | 업무 준비 정보 (O28); 외부 대상 지정 (O19); 업무 목표 (O26); 비교 결과 (O31) | 요청 (O22) ← 명시 승인 요청: 업무·계정·대상·효과·적용값·공유 영향 | — |
| G-009 | U | base_design | 실제 적용 예정값 제공 및 확인 AND 등록/정보 변경이면 명시 확정 LATEST 기준 AND 사용자 정보 승인 명시 | 업무 준비 정보 · mapped_values (O28.mapped_values); 업무 준비 정보 · media_representation (O28.media_representation); 저장본 · copy_kind (O08.copy_kind) | 승인 · value_approval_evidence (O33.value_approval_evidence) ← 정확 준비 기준 및 실제 적용 필드/자료 값에 대한 정보 승인 근거; 실행 범위 승인 별도 | — |
| G-010 | U | base_design | 정확 선택 업무·대상·목표·효과 및 영향 확인 AND 사용자 범위 승인 명시 | 업무 선택 집합 (O24); 외부 대상 지정 (O19); 업무 목표 (O26); 비교 결과 (O31) | 승인 · scope_approval_evidence (O33.scope_approval_evidence) ← 명시 승인한 업무/대상/효과/공유 영향 근거; 실행 요청 별도 | — |
| G-011 | U | base_design | 승인 불가 또는 거절할 업무/값 확인 AND 사용자 제외/재준비 의사 | 승인 (O33); 업무 준비 정보 (O28); 업무 선택 집합 (O24) | 제공 정보 · selection_intent (O42.selection_intent) ← 정확 정보/범위 승인 거절 및 제외 또는 재준비 의도 | — |
| G-012 | I | base_design | 필요 정보/범위 승인 근거 모두 확보 AND 정보 변경이면 확정 LATEST 기준 및 필요한 저장 성공 확인 AND 정확 적용값·대상·효과·규칙 일치 | 승인 · value_approval_evidence (O33.value_approval_evidence); 승인 · scope_approval_evidence (O33.scope_approval_evidence); 저장본 · change_ref (O08.change_ref); 업무 준비 정보 (O28); 외부 대상 지정 (O19); 업무 목표 (O26); 플랫폼 업무 규칙 (O20) | 실행 근거 · fixed_basis (O34.fixed_basis) ← 정확 승인 입력·대상·효과·기준 change_ref·규칙을 수락 기준으로 고정; 최신본 이후 변경으로 대체 금지 | — |
| G-013 | I | base_design | 미리보기 이용 설정 및 필요한 동일 정보·범위 확인 | 이용 설정 · preview_enabled (O06.preview_enabled); 미리보기 (O32); 플랫폼 업무 규칙 (O20) | 검증 결과 · result (O29.result) ← 화면 생략 가능 여부와 필수 명시 승인 유지 조건 판정, 승인 생략 금지 | — |
| G-014 | I | base_design | (파괴적 효과 OR 공유 영향 있는 효과) AND 정확 대상·영향·승인 근거 평가 | 승인 · scope_approval_evidence (O33.scope_approval_evidence); 외부 대상 지정 · shared_scope (O19.shared_scope); 업무 목표 (O26) | 검증 결과 · result (O29.result) ← 대상/삭제 효과/영향 범위의 명시 승인 충족/위반/미확인 PX05 | — |
| G-015 | I | base_design | 명시 읽기 요청 AND 정확 조회 범위·경로·권한 조건 평가 | 조회 처리 · target_scope (O37.target_scope); 접근 권한 (O05); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 검증 결과 · result (O29.result) ← 조회 허용 PX05; 외부 변경 승인 불필요, 조회 권한은 필요 시 확인 | — |
| G-016 | I | base_design | (업무 수락 전 OR 수락 후 첫 외부 효과 직전 OR 필요 단계별 재검증) AND 정확 요청/대상/목표 식별 | 실행 근거 (O34); 승인 (O33); 접근 권한 (O05); 플랫폼 업무 규칙 (O20); 저장본 · change_ref (O08.change_ref); 개별 업무 · 업무 진행 상태 (O25#ST01); 목표 실행 단위 · execution_gate (O48.execution_gate) | 검증 결과 · result (O29.result) ← 고정 입력 일치·지원·플랫폼 허용·사용자 관리 권한·필수 조건·중복 위험·필요 명시 승인·LATEST 기준을 독립 평가, UNKNOWN 통과 금지 | — |
| G-017 | I | base_design | (실행 수락 전 OR 실행 시작 전) AND 정확 요청·효과 식별 | 요청 · request_key (O22.request_key); 명령 처리 기록 (O23); 목표 실행 단위 (O48); 실행 시도 (O35); 업무 결과 (O39) | 검증 결과 · result (O29.result) ← 같은 키/같은 내용, 같은 키/다른 내용, 동일 효과 불명, 상충 대상 위험 독립 판정 | — |
| G-018 | I | base_design | (승인 거절 OR 실질 대상/조건 변경 OR 권한 상실 OR 필수 실행 조건 불충족/미확인) | 검증 결과 · result (O29.result); 요청 (O22) | 명령 처리 기록 · result (O23.result) ← REJECTED [업무 미수락 및 명령 거절 확인]; 개별 업무 · execution_gate (O25.execution_gate) ← BLOCK | — |
| G-019 | I | base_design | 실질 승인값/대상/효과/영향 변경 확인 AND 추가 효과 시작 전 | 승인 · invalidation_evidence (O33.invalidation_evidence); 업무 준비 정보 (O28); 업무 선택 집합 (O24); 문제 (O41) | 요청 (O22) ← 변경된 정확 정보/조건에 대한 명시 재확인·재승인 요청, 수락 범위 자동 변경 금지 | — |
| G-021 | I | base_design | 정확 실행/조회 요청 수신 AND 필요한 승인 및 G-016/G-017 검증 충족 AND 고정 근거 확보 AND 미수락 업무 PREPARING | 요청 (O22); 검증 결과 · result (O29.result); 실행 근거 (O34); 개별 업무 · 업무 진행 상태 (O25#ST01); 업무 목표 (O26) | 개별 업무 · acceptance_evidence (O25.acceptance_evidence) ← 정확 업무·목표 식별 및 수락 근거(고정 입력과 연결); 개별 업무 · 업무 진행 상태 (O25#ST01) ← ACCEPTED; 업무 결과 · 목표 달성 결과 (O39#ST03) ← UNDETERMINED | — |
| G-022 | I | base_design | (업무 수락 시 OR 외부 효과 시작 전) AND 정확 고정 근거 확보 | 실행 근거 (O34); 개별 업무 · acceptance_evidence (O25.acceptance_evidence) | 운영 기록 (O40) ← 수락 업무·목표·대상·효과·승인 입력 참조의 비민감 운영 기록 | — |
| G-023 | I | base_design | 동일 명령 키 재수신 AND 요청 내용 정확 일치 | 명령 처리 기록 · result (O23.result); 명령 처리 기록 · result_evidence (O23.result_evidence) | 제공 정보 (O42) ← 기존 수락/처리/결과 및 근거 반환, 새 외부 효과 없음 | — |
| G-024 | I | base_design | 동일 명령 키 재수신 AND 내용 불일치 확인 | 요청 · request_key (O22.request_key); 명령 처리 기록 · conflict_ref (O23.conflict_ref); 검증 결과 · result (O29.result) | 명령 처리 기록 · result (O23.result) ← REJECTED; 명령 처리 기록 · conflict_ref (O23.conflict_ref) ← 키·기존 내용 식별·요청 내용 불일치 근거 | — |
| G-101 | U | base_design | 외부 변경이면 정확 업무/효과 명시 승인 AND 조회이면 정확 조회 요청 AND 수락 요청 의사 | 업무 선택 집합 (O24); 승인 (O33); 개별 업무 (O25) | 요청 (O22) ← 정확 선택 업무의 수락 요청: 요청 식별·범위·승인 근거, 승인과 논리 구별 | — |
| N10 | U | policy_pending | 실행 전 철회 정책 별도 확정 및 해당 허용 시점 확인 AND 사용자 철회 의사 | 승인 (O33) | 요청 (O22) ← 정확 기존 승인 철회 요청; 수락 후 일반 실행 취소 아님 | — |
| N11 | I | base_design | (실질 승인 내용 변경 OR 필수 조건 상실 OR 정책상 허용된 명시 철회) AND 추가 효과 시작 전 | 승인 (O33); 검증 결과 · result (O29.result); 요청 (O22) | 승인 · invalidation_evidence (O33.invalidation_evidence) ← 정확 승인에 대한 무효화 근거·사유/범위, 기존 승인 근거 보존 | — |
| H-001 | I | base_design | 수락 업무 ACCEPTED AND 시작 조건 G-016/G-017 충족 | 개별 업무 · 업무 진행 상태 (O25#ST01); 검증 결과 · result (O29.result); 실행 근거 (O34) | 개별 업무 · 업무 진행 상태 (O25#ST01) ← EXECUTING | — |
| H-002 | I | base_design | 정확 목표 실행 단위의 실제 시도 경계 도달 확인 | 목표 실행 단위 (O48); 증거 (O43) | 실행 시도 (O35) ← 해당 효과/조회 단위 attempt_ref·경계·시점·경로·근거 기록, 효과 성공 아님 | — |
| H-003 | I | external_support_unverified | 정확 수락 효과·승인 필드값 일치 AND G-016/G-017 충족 AND 실제 입력의 외부 저장 효과 경계 확인 | 실행 근거 (O34); 목표 실행 단위 · approved_inputs (O48.approved_inputs); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 요청 (O22) ← 승인 필드별 정확 외부 입력/저장 요청, SAVE 효과 포함 여부 명시 | — |
| H-004 | I | external_support_unverified | 정확 수락 효과·승인 자료 일치 AND G-016/G-017 충족 AND 업로드의 외부 효과 경계 확인 | 실행 근거 (O34); 목표 실행 단위 · approved_inputs (O48.approved_inputs); 자료 (O11); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 요청 (O22) ← 승인 자료별 UPLOAD 요청: 정확 대상·자료 표현·목적 | — |
| H-005 | I | external_support_unverified | CREATE 목표 수락 AND 정확 신규 범위·승인값 일치 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 외부 대상 지정 (O19); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← CREATE 외부 요청: 플랫폼/계정/종류/부모 범위·승인 입력, 중복 금지 | — |
| H-006 | I | external_support_unverified | ADD_RELATION 목표 수락 AND 정확 상위 프로필·관계/승인값 일치 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 외부 대상 지정 (O19); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← ADD_RELATION 외부 요청: 정확 프로필·서비스/분야 관계·승인값 | — |
| H-007 | I | external_support_unverified | SAVE 목표 수락 AND 정확 신규/기존 대상·승인값 일치 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 목표 실행 단위 · approved_inputs (O48.approved_inputs); 검증 결과 · result (O29.result) | 요청 (O22) ← SAVE 외부 요청: 정확 관리/제출 범위의 승인 필드/자료 | — |
| H-008 | I | external_support_unverified | SUBMIT 목표 수락 AND 정확 제출안·권한·승인 일치 AND 지원/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 외부 제출 건 (O21); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← SUBMIT 외부 요청: 정확 제출안/심사 범위·승인된 내용 | — |
| H-009 | I | external_support_unverified | PUBLISH 신규 게시 목표 수락 AND 정확 게시 범위·승인값 일치 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← PUBLISH 외부 요청: 정확 게시물 또는 생성 범위·공개 내용 | — |
| H-010 | I | external_support_unverified | BUMP 목표 수락 AND 동일 정확 기존 게시물 확인 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← BUMP 외부 요청: 동일 게시물·정확 노출 갱신 효과, 새 글 생성 금지 | — |
| H-011 | I | external_support_unverified | DELETE 목표 수락 AND 정확 대상/관계·파괴 효과 승인 AND 지원/권한/허용 및 G-016/G-017 통과 | 실행 근거 (O34); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← DELETE 외부 요청: 정확 관리 대상 또는 관계 범위, 타 대상 불변 | — |
| H-012 | I | external_support_unverified | 수락된 정확 효과에 사용자 직접 수행 필요 AND 허용 경로·범위 확인 | 실행 근거 (O34); 플랫폼 업무 규칙 (O20); 목표 실행 단위 (O48) | 제공 정보 · guide_content (O42.guide_content) ← 해당 효과의 직접 수행 절차·필요 정보·주의, 시스템 중복 요청 차단 | — |
| H-013 | U | external_support_unverified | 정확 수락·승인 효과에 사용자 직접 수행 요구 AND 지원/권한/허용·중복 차단 조건 확인 | 실행 근거 (O34); 목표 실행 단위 (O48); 제공 정보 · guide_content (O42.guide_content) | 요청 (O22) ← 사용자 직접 수행의 정확 외부 요청, 시스템 동일 효과 요청 금지 | — |
| H-014 | X | external_context | 외부 플랫폼에 변경 요청 도달 | 요청 · payload (O22.payload); 플랫폼 업무 규칙 (O20) | 검증 결과 · result (O29.result) ← 플랫폼 자체 정확 대상 권한·필수값·정책·처리 가능 조건 판정, 내부 판정과 분리 | — |
| H-015 | X | external_context | 외부 플랫폼이 정확 신규 생성 요청 수락 및 실제 생성 처리 | 요청 · payload (O22.payload); 외부 대상 지정 (O19) | 외부 관리 대상 (O15) ← 플랫폼·종류·native_target_ref·부모/계정 범위의 새 외부 대상 성립 | — |
| H-016 | X | external_context | 외부 플랫폼이 정확 서비스/분야 관계 요청 수락 및 실제 처리 | 요청 · payload (O22.payload); 외부 관리 대상 · parent_scope (O15.parent_scope) | 외부 관리 대상 · external_relation (O15.external_relation) ← 상위 프로필의 정확 서비스/분야 관계 성립 | — |
| H-017 | X | external_context | 외부 플랫폼의 저장 조건 충족 및 실제 저장 처리 | 요청 · payload (O22.payload); 외부 관리 대상 (O15) | 외부 관리 대상 · content (O15.content) ← O15의 정확 필드별 실제 저장값 [정확 외부 관리 대상 O15 자체 정보의 실제 저장]; 외부 제출 건 · submission_content (O21.submission_content) ← 정확 외부 제출안/초안의 필드별 실제 저장값 [저장 효과의 대상이 O21 제출안/초안인 경우; O15 공개값 자동 변경 아님] | — |
| H-018 | X | external_context | 외부 플랫폼의 심사 접수 조건 충족 및 접수 사실 성립 | 요청 · payload (O22.payload); 외부 제출 건 (O21) | 외부 제출 건 · 외부 제출 상태 (O21#ST07) ← SUBMITTED; 외부 제출 건 · 외부 심사 상태 (O21#ST08) ← PENDING [플랫폼이 정확 제출안의 심사 대기 상태를 실제 성립시킨 경우] | — |
| H-019 | X | external_context | 외부 플랫폼이 정확 제출안 심사 승인 | 외부 제출 건 · 외부 제출 상태 (O21#ST07); 외부 제출 건 · submission_content (O21.submission_content) | 외부 제출 건 · 외부 심사 상태 (O21#ST08) ← APPROVED | — |
| H-020 | X | external_context | 외부 플랫폼이 정확 제출안 심사 반려 | 외부 제출 건 · 외부 제출 상태 (O21#ST07); 외부 제출 건 · submission_content (O21.submission_content) | 외부 제출 건 · 외부 심사 상태 (O21#ST08) ← REJECTED | — |
| H-021 | X | external_context | 외부 플랫폼의 정확 공개 범위 실제 노출 성립 | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 관리 대상 · 외부 공개 여부 (O15#ST09) ← VISIBLE | — |
| H-022 | X | external_context | (외부 규칙/행위로 정확 공개 효과 발생 OR 외부 규칙/행위로 정확 운영 효과 발생) | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 관리 대상 · 외부 공개 여부 (O15#ST09) ← 실제 공개 효과에 따라 VISIBLE/NOT_VISIBLE [정확 공개 범위의 실제 변경]; 외부 관리 대상 · 외부 운영 여부 (O15#ST10) ← 실제 운영 효과에 따라 ACTIVE/INACTIVE [정확 운영 범위의 실제 변경] | — |
| H-023 | X | external_context | 외부 플랫폼이 허용된 갱신 요청 실제 처리 | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 관리 대상 · exposure_effect (O15.exposure_effect) ← 동일 정확 게시물의 플랫폼 고유 노출 갱신 사실, 내용/생성 효과와 구별 | — |
| H-024 | X | external_context | 외부 플랫폼이 정확 삭제 요청 수락 및 실제 처리 | 외부 관리 대상 (O15); 요청 · target_scope (O22.target_scope) | 외부 관리 대상 (O15) ← REMOVE_EXTERNAL: 정확 대상 또는 관계 제거, 타 대상 불변 | — |
| H-025 | X | external_context | (외부 규격 위반 OR 권한 불충족 OR 정책 위반 OR 처리 불가 확인) | 요청 (O22); 검증 결과 · result (O29.result) | 외부 처리 응답 (O36) ← 해당 외부 요청의 실제 거절/오류 응답과 제공된 사유 | — |
| H-026 | X | external_context | (외부 플랫폼 변경 처리 OR 거절/오류 발생) | 요청 (O22); 외부 관리 대상 (O15); 외부 제출 건 (O21) | 외부 처리 응답 (O36) ← 정확 외부 요청에 대한 반환 참조·접수/저장/삭제 등 응답 또는 오류 | — |
| H-027 | I | external_support_unverified | 외부 요청 수행 이후 AND (반환 수신 OR 오류 확인 OR 응답 미확인) | 외부 처리 응답 (O36) | 외부 처리 응답 (O36) ← 수신한 실제 응답 및 정확 요청 대응 근거 [실제 응답 수신 확인]; 운영 기록 (O40) ← 미수신/오류/불명 근거 기록 [응답 미수신 또는 오류 확인] | — |
| H-028 | I | base_design | (실행 오류 확인 OR 안전 조건 상실 OR 필수 조건 불명) AND 영향 효과 식별 | 문제 (O41); 목표 실행 단위 (O48); 접근 권한 (O05) | 목표 실행 단위 · execution_gate (O48.execution_gate) ← BLOCK | — |
| H-029 | I | base_design | 업무 EXECUTING AND 추가 외부 효과 시도 단계 종료/중단 AND 필요 추가 결과 확인 가능 | 개별 업무 · 업무 진행 상태 (O25#ST01); 실행 시도 (O35); 목표 실행 단위 (O48); 문제 (O41) | 개별 업무 · 업무 진행 상태 (O25#ST01) ← VERIFYING | — |
| N20-S | U | external_support_unverified | 외부 초안 저장이 레슨 등록/갱신 관련 AND 정확 대상·지원/허용/권한/완료 조건 확인 AND 사용자 요청 의사 | 업무 목표 (O26); 외부 대상 지정 (O19); 플랫폼 업무 규칙 (O20) | 요청 (O22) ← 외부 초안 SAVE 목표 요청: 외부 초안 범위·LATEST 기준 승인 정보, 내부 DRAFT와 독립 | — |
| N21 | U | external_support_unverified | 외부 제출 철회가 레슨 등록/갱신 관련 AND 정확 제출안·지원/허용/권한/완료 조건 확인 AND 사용자 요청 의사 | 외부 제출 건 (O21); 업무 목표 (O26); 플랫폼 업무 규칙 (O20) | 요청 (O22) ← WITHDRAW 목표 요청: 정확 외부 제출안, 내부 실행 일반 취소 아님 | — |
| M-001 | I | external_support_unverified | WITHDRAW 목표 수락 AND 정확 제출안과 승인 범위 일치 AND G-016/G-017 및 지원/권한/허용/완료 조건 확인 | 실행 근거 (O34); 외부 제출 건 (O21); 목표 실행 단위 (O48); 검증 결과 · result (O29.result) | 요청 (O22) ← WITHDRAW 외부 요청: 정확 제출안과 철회 효과, 중복 금지 | — |
| M-002 | I | external_support_unverified | 외부 초안 SAVE 목표 수락 AND LATEST 기준 승인 입력·정확 초안 범위 일치 AND G-016/G-017 및 지원/권한/허용/완료 조건 확인 | 실행 근거 (O34); 목표 실행 단위 (O48); 외부 제출 건 (O21); 검증 결과 · result (O29.result) | 요청 (O22) ← SAVE 외부 요청: 정확 외부 초안·승인값/자료 | — |
| I-001 | U | base_design | 외부 조회 의사 AND 정확 조회 목적 및 범위 지정 | — | 요청 (O22) ← 조회 요청: DISCOVERY/REFRESH/UNCONFIRMED_EFFECT 중 정확 목적, 플랫폼·계정/대상·항목 | — |
| I-002 | I | base_design | (사용자 조회 요청 OR 수락 업무 결과 확인 필요) AND 정확 목적·대상 식별 | 요청 · target_scope (O22.target_scope); 외부 대상 지정 (O19); 업무 목표 (O26) | 조회 처리 · target_scope (O37.target_scope) ← 조회 단위의 정확 target_scope 및 경로 후보; 조회 처리 · requested_facts (O37.requested_facts) ← 요청 사실별 fact_key·범위·필요 증거 | — |
| I-003 | I | external_support_unverified | 정확 조회 목적·대상·항목 범위 식별 AND 해당 경로 허용 및 필요한 접근 권한 확인 | 조회 처리 · target_scope (O37.target_scope); 조회 처리 · requested_facts (O37.requested_facts); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 조회 처리 · response_ref (O37.response_ref) ← 정확 조회 경로의 반환 응답/증거 참조; 허용 대안/조합만 수행 | — |
| I-005 | I | base_design | 정확 조회 처리 종료 AND 응답/차단/오류/미도달 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 증거 (O43) | 조회 처리 · 조회 처리 결과 (O37#ST04) ← RETURNED/BLOCKED/ERROR/UNKNOWN/NOT_REACHED 중 근거 있는 결과 | — |
| I-006 | I | base_design | 정확 대상·항목 의미·범위 지정 AND 적용 여부 근거 평가 | 플랫폼 업무 규칙 (O20); 조회 처리 · requested_facts (O37.requested_facts); 증거 (O43) | 관측 사실 · 관측 항목 적용 여부 (O38#ST05) ← APPLICABLE/NOT_APPLICABLE/UNKNOWN | — |
| I-007 | I | base_design | 정확 대상/항목/범위·출처·시점 식별 AND 적용 여부와 관측 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← NOT_CHECKED/PRESENT/ABSENT/UNKNOWN 판정, 오류로 ABSENT 금지; 관측 사실 · observed_value (O38.observed_value) ← 확인된 해당 사실의 정확 값 [ST05 = APPLICABLE AND ST06 = PRESENT] | — |
| I-014 | I | base_design | 확인된 관측 항목과 승인 고정값 확보 AND 동일 대상/필드/단위/범위 대응 평가 | 승인 · approved_values (O33.approved_values); 관측 사실 · observed_value (O38.observed_value); 관측 사실 · 관측 사실의 판정 (O38#ST06); 관측 사실 · 관측 항목 적용 여부 (O38#ST05) | 비교 결과 · comparison_result (O31.comparison_result) ← 필드별 일치/차이/비교 불가, 값 자체 불변 | — |
| I-017 | I | base_design | 정확 업무/목표/대상/효과 식별 AND 시도·응답·관측 근거 평가 | 목표 실행 단위 (O48); 실행 시도 (O35); 증거 (O43); 관측 사실 (O38) | 목표 실행 단위 · effect_assessment (O48.effect_assessment) ← 효과 발생 확인/미발생 확인/미확인 및 인과 근거, 현재 상태만으로 과거 효과 추정 금지 | — |
| I-018 | I | base_design | 정확 조회/관측 처리 종료 | 관측 사실 (O38); 증거 (O43) | 운영 기록 (O40) ← 관측 대상·범위·시점·출처·원문 상태·판정의 비민감 기록 | — |
| I-019 | I | base_design | 수락 목표의 종료 조건 평가 필요 AND 시도·효과·관측·검증 근거 평가 | 업무 목표 · completion_predicates (O26.completion_predicates); 목표 실행 단위 · 목표별 실행 시도 확인 (O48#ST02); 목표 실행 단위 · effect_assessment (O48.effect_assessment); 관측 사실 (O38); 검증 결과 · result (O29.result) | 업무 결과 · completion_evaluation (O39.completion_evaluation) ← 목표 완료 조건별 판정 및 종료 결과 후보, 종료 확정 아님 | — |
| I-020 | I | external_support_unverified | 정확 신규 대상과 수락 효과 대응 확인 AND 관리 연결 명시 승인 AND 중복·공유 영향·권한 검증 충족 | 외부 대상 지정 (O19); 증거 (O43); 승인 · scope_approval_evidence (O33.scope_approval_evidence); 검증 결과 · result (O29.result) | 레슨 관리 연결 · ST14 (O17#ST14) ← LINKED | — |
| I-021 | I | base_design | 정확 활성 관리 대상 및 필드 범위 확인 AND APPLICABLE AND (실제 반영값 확인 OR 명시 부재 확인) AND 충분한 최신 근거 AND 기존 근거와 정합 | 관측 사실 · observed_value (O38.observed_value); 관측 사실 · 관측 사실의 판정 (O38#ST06); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 관측 사실 · evidence (O38.evidence); 반영 항목 집합 · confirmed_evidence (O18.confirmed_evidence); 레슨 관리 연결 · ST14 (O17#ST14) | 반영 항목 집합 · confirmed_fact (O18.confirmed_fact) ← 해당 APPLIED 대상별 정확 필드 값 또는 확인된 부재 [APPLIED 정확 대상·필드; 실제 반영값 또는 명시 부재 독립 확인, 최신 근거 정합]; 반영 항목 집합 · confirmed_evidence (O18.confirmed_evidence) ← 그 값에 대응하는 출처·범위·시점·증거 [동일 정확 대상·필드의 확인값과 동일 논리 커밋]; 저장본 · ST13 (O08#ST13) ← PRESENT [최초 유효 APPLIED 확인값 성립] | — |
| I-023 | I | base_design | (정확 대상/관계 부재 확인 OR 내부 관리 관계 종료) AND 해당 활성 반영 범위 및 영향 확인 | 관측 사실 · 관측 사실의 판정 (O38#ST06); 레슨 관리 연결 · ST14 (O17#ST14); 반영 항목 집합 (O18); 증거 (O43) | 반영 항목 집합 · active_scope (O18.active_scope) ← 해당 대상의 활성 반영 관리 범위 종료, 다른 대상과 저장본 불변; 저장본 · ST13 (O08#ST13) ← ABSENT [정확 lesson_id의 활성 APPLIED 대상이 0개] | — |
| I-024 | I | base_design | (동일 대상·항목·범위의 새로운 관측 확보 OR 조회 결과 미확인 확인) | 관측 사실 (O38); 반영 항목 집합 · confirmed_fact (O18.confirmed_fact); 반영 항목 집합 · confirmed_evidence (O18.confirmed_evidence) | 비교 결과 · comparison_result (O31.comparison_result) ← 기존 확인값과 새 관측의 일치/차이/비교 불가 및 시점; 기존값 자동 변경 금지 | — |
| I-025 | I | base_design | LATEST 및 대상별 APPLIED 값/존재 근거 평가 AND 의미·단위·범위 대응 확인 | 저장본 · content (O08.content); 반영 항목 집합 · confirmed_fact (O18.confirmed_fact); 플랫폼 업무 규칙 · field_rule (O20.field_rule) | 비교 결과 · comparison_result (O31.comparison_result) ← 같은 대상 범위의 최신 예정값과 반영값의 일치/차이/비교 불가 및 시점 | — |
| I-026 | I | base_design | 정확 조회·관측 판정 완료 | 조회 처리 · 조회 처리 결과 (O37#ST04); 관측 사실 (O38); 증거 (O43) | 제공 정보 (O42) ← 요청 항목별 확인값/부재/부분 확인/미확인·출처·시점 | — |
| I-027 | I | base_design | (해당 조회 BLOCKED OR ERROR OR UNKNOWN) | 조회 처리 · 조회 처리 결과 (O37#ST04); 관측 사실 (O38); 반영 항목 집합 · confirmed_evidence (O18.confirmed_evidence) | 제공 정보 (O42) ← 현재 미확인 및 이전 확인값/시점 분리 안내, 이전값을 현재값으로 확정 금지 | — |
| N12 | I | base_design | 정확 목표 실행 단위 식별 AND 시도/미도달/장애 근거 평가 | 실행 시도 (O35); 외부 처리 응답 (O36); 증거 (O43); 목표 실행 단위 (O48) | 목표 실행 단위 · 목표별 실행 시도 확인 (O48#ST02) ← NOT_ATTEMPTED/ATTEMPTED/UNKNOWN, 로그 부재만으로 미시도 확정 금지 | — |
| I-101 | I | base_design | 정확 조회 요청 항목 집합 식별 AND 조회·적용 여부·관측 판정 확보 | 조회 처리 · requested_facts (O37.requested_facts); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 관측 사실 · 관측 사실의 판정 (O38#ST06); 관측 사실 · observed_value (O38.observed_value) | 검증 결과 · result (O29.result) ← 요청 항목별 값/부재/비적용/미확인 및 전체 충족 여부 PX05; 부분 확인은 전체 성공 아님 | — |
| I-102 | I | base_design | (신규 반환 참조 확보 OR 정확 기존 대상 관측 확보) AND 승인 범위 및 대응 근거 평가 | 외부 대상 지정 (O19); 실행 근거 (O34); 관측 사실 (O38); 증거 (O43) | 검증 결과 · result (O29.result) ← 플랫폼·계정·종류·정확 ID/생성 범위·공유 영향·목표 대응의 PX05 판정 | — |
| I-103 | I | base_design | (복합 효과 일부 확인 OR 증거 충돌 확인) | 목표 실행 단위 · effect_assessment (O48.effect_assessment); 실행 시도 (O35); 관측 사실 (O38); 증거 (O43) | 운영 기록 (O40) ← 개별 효과별 확인/미달성/미확인과 충돌 증거 기록, 전체 성공 추정 금지 | — |
| N20-Q | U | external_support_unverified | 외부 초안 조회가 레슨 등록/갱신/조회 관련 AND 정확 대상·허용 경로·필요 권한 확인 AND 조회 의사 | 외부 제출 건 (O21); 플랫폼 업무 규칙 (O20) | 요청 (O22) ← 외부 초안 조회 요청: 정확 제출/관리 범위, 내부 DRAFT와 독립 | — |
| J-001 | U | base_design | (수락 업무 존재 OR 업무 진행 확인 필요) AND 사용자 조회 의사 | — | 요청 (O22) ← 업무 진행 조회 요청: 정확 work_ref/목표 범위 | — |
| J-002 | I | base_design | (진행 정보 조회 요청 OR 업무 상태 변화) AND 정확 업무·목표 범위 식별 | 개별 업무 · 업무 진행 상태 (O25#ST01); 업무 결과 (O39); 문제 (O41) | 제공 정보 (O42) ← 현재 업무 단계·목표 결과·사용자 필요 조치, 서로 다른 축 유지 | — |
| J-003 | I | base_design | (실행 경계 OR 확인 경계 OR 오류 경계) AND 정확 업무/효과 식별 | 실행 시도 (O35); 외부 처리 응답 (O36); 업무 결과 (O39); 관측 사실 (O38); 문제 (O41) | 운영 기록 (O40) ← 해당 시도·응답·결과·관측·오류의 비민감 운영 근거 | — |
| J-004 | I | base_design | 수락 업무 존재 AND 실행 처리 종료 AND 목표별 시도·완료 근거 평가 | 개별 업무 · 업무 진행 상태 (O25#ST01); 업무 결과 · completion_evaluation (O39.completion_evaluation); 목표 실행 단위 · 목표별 실행 시도 확인 (O48#ST02); 증거 (O43) | 업무 결과 · 목표 달성 결과 (O39#ST03) ← CONFIRMED/FAILED/UNKNOWN/NOT_REACHED 중 근거 있는 종료 판정; 개별 업무 · 업무 진행 상태 (O25#ST01) ← ENDED | — |
| J-005 | I | base_design | 일괄 요청의 수락 목표 집합 확보 AND 개별 업무 단계/결과 평가 | 일괄 요청 · accepted_subset (O27.accepted_subset); 개별 업무 · 업무 진행 상태 (O25#ST01); 업무 결과 · 목표 달성 결과 (O39#ST03) | 일괄 요청 · summary (O27.summary) ← 종료 수락 목표별 판정 집계, 미종료·미수락·제외 별도 | — |
| J-006 | I | base_design | (정확 개별 결과 OR 일괄 집계 확보) | 업무 결과 (O39); 일괄 요청 · summary (O27.summary); 관측 사실 (O38); 문제 (O41) | 제공 정보 (O42) ← 목표별 실제 확인 효과·결과·미확인·제한 및 필요한 조치 | — |
| J-007 | U | base_design | 개별/일괄 결과 제공 AND 사용자 검토 의사 | 제공 정보 (O42); 업무 결과 (O39); 일괄 요청 · summary (O27.summary) | — | — |
| J-008 | U | base_design | 본인 운영 기록 조회 의사 AND 허용된 조회 범위 지정 | — | 요청 (O22) ← 운영 기록 조회 요청: account_id·관련 업무/기간/기록 종류 | — |
| J-009 | I | base_design | 정확 운영 기록 요청 AND 소유·접근·보존 조건 충족 | 운영 기록 (O40) | 제공 정보 (O42) ← 허용 범위의 승인·시도·결과·관측 기록, 비밀 제외 | — |
| J-010 | U | base_design | (레슨별 OR 플랫폼별 상태 확인 의사) AND 정확 관리 범위 지정 | — | 요청 (O22) ← 관리 상태 조회 요청: lesson_id 또는 platform/account/target 범위 | — |
| J-011 | I | base_design | 정확 관리 조회 요청 AND 자체 소유·접근 허용 | 레슨 관리 연결 · ST14 (O17#ST14); 반영 항목 집합 (O18); 관측 사실 (O38); 증거 (O43) | 제공 정보 (O42) ← 대상별 관리 관계·반영 정보·마지막 관측·현재 확인 여부·검증된 참조 | — |
| J-012 | I | base_design | (실행 오류 OR 심사 반려 OR 정보 불일치 OR 조회 불가) | 문제 (O41); 실행 시도 (O35); 업무 결과 (O39); 관측 사실 (O38) | 문제 · classification (O41.classification) ← 문제 발생 단계·정확 영향 대상·원인·시도/효과/확인 가능성 분류 | — |
| J-013 | I | base_design | 정확 문제 분류 및 확인 근거 확보 | 문제 (O41); 플랫폼 업무 규칙 (O20); 업무 준비 정보 (O28); 업무 결과 (O39) | 제공 정보 · guide_content (O42.guide_content) ← 대행 불가/보류/불명 이유와 확인된 직접 절차·필요 정보·후속 조치 | — |
| J-014 | U | base_design | 문제/관측 결과 제공 AND 사용자 검토 의사 | 문제 (O41); 관측 사실 (O38); 업무 결과 (O39) | — | — |
| J-017 | I | base_design | 기존 수락 업무 ENDED 및 결과 UNKNOWN AND 새 근거가 정확 원래 목표의 결과를 입증 | 업무 결과 · 목표 달성 결과 (O39#ST03); 관측 사실 (O38); 목표 실행 단위 · effect_assessment (O48.effect_assessment); 증거 (O43) | 업무 결과 · 목표 달성 결과 (O39#ST03) ← 새 근거로 확정 가능한 종료 결과, 실행 상태 ENDED 유지 [기존 ST03 UNKNOWN 및 ST01 ENDED; 충분한 새 증거]; 업무 결과 · final_evidence (O39.final_evidence) ← 새 판정 근거·시점 및 이전 결과 이력 보존 | — |
| J-018 | I | base_design | (동일 외부 효과 발생 여부 불명 OR 상충 근거 존재) AND 정확 영향 효과 식별 | 목표 실행 단위 · effect_assessment (O48.effect_assessment); 업무 결과 · 목표 달성 결과 (O39#ST03); 증거 (O43) | 목표 실행 단위 · execution_gate (O48.execution_gate) ← BLOCK | — |
| J-019 | U | base_design | 개별 종료 결과 확인 AND 새 독립 목표 선택 의사 AND 불명 효과이면 먼저 근거 조회 | 업무 결과 (O39); 문제 (O41); 업무 선택 집합 (O24) | 요청 (O22) ← 새 요청: 정확 목표·대상·기존 결과 참조, 종료 실행 재개 아님 | — |
| J-020 | I | base_design | 새 요청 수신 AND 관련 과거 결과 근거 조회 | 플랫폼 업무 규칙 (O20); 접근 권한 (O05); 승인 (O33); 목표 실행 단위 (O48); 업무 결과 (O39) | 검증 결과 · result (O29.result) ← 현재 지원·권한·허용·승인·정확 대상·중복 위험 각각 PX05 | — |
| J-021 | I | policy_pending | 복구 가능성 평가 대상 오류 발생 AND 정확 외부 효과 경계와 업무 단계 확인 | 문제 (O41); 목표 실행 단위 · 목표별 실행 시도 확인 (O48#ST02); 목표 실행 단위 · effect_assessment (O48.effect_assessment); 개별 업무 · 업무 진행 상태 (O25#ST01) | 문제 · retry_check (O41.retry_check) ← 내부 안전 재시도 가능/불가/미확인 판정, 정책 미확정이면 실행 금지 | — |
| J-022 | I | policy_pending | 내부 재시도 정책 별도 승인 AND 정확 내부 단계 허용 확인 AND 외부 추가 효과 없음 AND 업무 ENDED 아님 | 문제 · retry_check (O41.retry_check); 개별 업무 · 업무 진행 상태 (O25#ST01) | — | SAFE_INTERNAL_STEP [RETRY_ALLOWED] |
| J-023 | I | policy_pending | 개별 업무 오류 확인 AND 정확 의존 관계 평가 | 문제 (O41); 일괄 요청 (O27); 개별 업무 (O25); 목표 실행 단위 (O48) | 문제 · affected_scope (O41.affected_scope) ← 오류 영향 목표/공유 의존 범위, 전체 계속/중단 정책과 구별 | — |
| J-025 | I | policy_pending | 운영 알림 정책 별도 확정 AND 정확 보안/정리/운영 알림 기준 충족 | 문제 (O41); 정리 처리 기록 (O45); 운영 기록 (O40) | 제공 정보 (O42) ← 허용 수신자에게 비민감 오류·영향·미완료 정리 범위 전달 | — |
| N13 | U | base_design | 결과 및 증거 제공 AND 사용자 검토 의사 | 증거 (O43); 관측 사실 (O38); 업무 결과 (O39) | — | — |
| N14 | U | base_design | 확인된 참조 제공 AND 접근 허용 AND 사용자 조회 의사 | 증거 · content_ref (O43.content_ref); 접근 권한 (O05) | — | — |
| N15 | U | base_design | 개별 목표 종료 결과 제공 AND 후속 목표 선택 의사 AND 불명 효과이면 조회 우선 | 업무 결과 (O39); 업무 선택 집합 (O24) | 업무 선택 집합 · selected_targets (O24.selected_targets) ← 정확 실패/미실행/새 독립 목표 및 대상 선택 | — |
| N23 | U | base_design | (대행 불가/보류 확인 OR 직접 절차 필요) AND 사용자 가이드 요청 의사 | 문제 (O41); 플랫폼 업무 규칙 (O20) | 요청 (O22) ← 정확 업무/문제의 직접 절차 가이드 요청, 외부 실행 승인 아님 | — |
| M-003 | I | base_design | 정확 불가/보류 사유·필요 조치 확인 AND 정보보호·접근 조건 충족 | 문제 (O41); 플랫폼 업무 규칙 (O20); 업무 준비 정보 (O28); 검증 결과 · result (O29.result) | 제공 정보 · guide_content (O42.guide_content) ← 확인된 직접 절차·필요 입력·미확인 범위; 외부 효과 및 대행 완료 없음 | — |
| K-001 | U | base_design | 본인 레슨 제거 의사 AND 정확 레슨 지정 | 레슨 (O07) | 요청 (O22) ← 내부 레슨 논리 삭제 요청: lesson_id | — |
| K-002 | I | base_design | 레슨 삭제 요청 수신 AND 정확 대상 및 소유 관계 평가 | 레슨 (O07); 저장본 (O08); 자료 참조 (O12); 레슨 관리 연결 (O17); 실행 근거 (O34); 접근 권한 (O05) | 검증 결과 · result (O29.result) ← 소유/권한·세 저장본·공유/업무/자료 참조·연결 영향 각각 PX05 | — |
| K-003 | I | base_design | 정확 삭제 영향 검토 완료 | 정리 대상 지정 (O44); 검증 결과 · result (O29.result); 레슨 관리 연결 (O17) | 제공 정보 (O42) ← 내부 레슨 삭제·연결 종료·외부 등록물 삭제의 독립 효과와 영향 | — |
| K-004 | U | base_design | 정확 삭제 영향 제공 AND 사용자 삭제 확인 의사 | 정리 대상 지정 (O44); 제공 정보 (O42) | 제공 정보 · confirmation (O42.confirmation) ← 정확 내부 삭제 확인 및 별도 외부 삭제 의사 구별 | — |
| K-005 | I | base_design | 정확 레슨 ACTIVE AND 명시 삭제 요청 및 필요한 확인 AND 소유·권한·필수 사전 조건 충족 | 요청 (O22); 검증 결과 · result (O29.result); 레슨 · ST12 (O07#ST12) | 명령 처리 기록 · accepted_evidence (O23.accepted_evidence) ← 삭제 수락의 정확 명령 식별과 시점; 레슨 · ST12 (O07#ST12) ← DELETING | — |
| K-006 | I | base_design | 정확 레슨 DELETING AND 필수 저장본/관계/자료 참조 정리 완료 확인 AND 보호 참조 처리 조건 충족 | 레슨 · ST12 (O07#ST12); 검증 결과 · result (O29.result); 정리 처리 기록 · result (O45.result) | 레슨 · ST12 (O07#ST12) ← DELETED | — |
| K-007 | I | base_design | 정확 레슨 논리 삭제 수락 AND 해당 유효 관리 관계가 삭제 범위 내 | 레슨 관리 연결 · ST14 (O17#ST14); 정리 대상 지정 (O44); 검증 결과 · result (O29.result) | 레슨 관리 연결 · ST14 (O17#ST14) ← UNLINKED | — |
| K-008 | I | base_design | 정확 삭제 범위 및 필수 정리 조건 평가 | 정리 대상 지정 (O44); 정리 처리 기록 · result (O45.result); 저장본 · ST13 (O08#ST13); 레슨 관리 연결 · ST14 (O17#ST14); 자료 참조 (O12) | 검증 결과 · result (O29.result) ← 정확 저장본/관계/참조 정리 충족·위반·미확인 PX05, 완료 확정과 분리 | — |
| K-009 | I | base_design | (정확 레슨 삭제 처리 결과 확보 OR 미완료/불명 확인) | 레슨 · ST12 (O07#ST12); 정리 처리 기록 · result (O45.result) | 제공 정보 (O42) ← 현재 논리 삭제 상태·정리 처리 결과·잔여 조치 | — |
| K-010 | U | base_design | 본인 외부 계정 연결 해제 의사 AND 정확 관계 및 영향 범위 확인 | 외부 계정 연결 (O16) | 요청 (O22) ← 외부 계정 논리 연결 해제 요청: account_id + external_account_locator | — |
| K-011 | I | base_design | 정확 외부 계정 연결 해제 요청 수신 | 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 인증 세션 (O04); 개별 업무 (O25); 실행 근거 (O34) | 검증 결과 · result (O29.result) ← 의존 세션·업무·외부 등록물 관리 관계 영향 및 해제 조건 PX05 | — |
| K-012 | I | base_design | 명시 계정 연결 해제 요청 AND 정확 LINKED 관계·소유·권한 및 영향 조건 충족 | 외부 계정 연결 · ST14 (O16#ST14); 검증 결과 · result (O29.result); 인증 세션 (O04); 접근 권한 (O05) | 외부 계정 연결 · ST14 (O16#ST14) ← UNLINKED | K-030 [DEPENDENT_EXTERNAL_SESSION] |
| K-013 | U | base_design | 특정 외부 대상 관리 제외 의사 AND 정확 레슨 관리 관계 지정 | 레슨 관리 연결 (O17) | 요청 (O22) ← 정확 레슨-외부 대상 관계 해제 요청 | — |
| K-014 | I | base_design | 정확 레슨 관리 관계 해제 요청 수신 | 레슨 관리 연결 (O17); 외부 대상 지정 · shared_scope (O19.shared_scope); 개별 업무 (O25); 실행 근거 (O34) | 검증 결과 · result (O29.result) ← 공유·수락 업무·정확 관계 해제 조건 각각 PX05 | — |
| K-015 | I | base_design | 명시 관리 관계 해제 요청 AND 정확 LINKED 관계 및 해제 조건 충족 | 레슨 관리 연결 · ST14 (O17#ST14); 검증 결과 · result (O29.result) | 레슨 관리 연결 · ST14 (O17#ST14) ← UNLINKED | I-023 [LINKED_APPLIED_SCOPE] |
| K-016 | I | base_design | (정확 관계 해제 결과 확보 OR 불명 확인) | 레슨 관리 연결 · ST14 (O17#ST14); 외부 계정 연결 · ST14 (O16#ST14); 정리 처리 기록 · result (O45.result) | 제공 정보 (O42) ← 해제 결과와 남은 외부 대상/다른 관계/확인 정보 | — |
| K-017 | U | external_support_unverified | 종료 관계 재연결 의사 AND 정확 O16 또는 O17 지정 | 외부 계정 연결 (O16); 레슨 관리 연결 (O17) | 요청 (O22) ← 새 연결 요청: 정확 레슨/계정·외부 계정/대상 관계 | — |
| K-018 | I | external_support_unverified | 새 연결 요청 수신 AND 정확 외부 대상·계정·근거 평가 | 외부 대상 지정 (O19); 외부 계정 (O14); 외부 관리 대상 (O15); 접근 권한 (O05); 플랫폼 업무 규칙 (O20); 증거 (O43) | 검증 결과 · result (O29.result) ← 실제 존재·안정 식별·소유·권한·지원·허용·중복 조건 각각 PX05 | — |
| K-019 | U | base_design | 서비스 이용 종료 의사 AND 정확 본인 계정 지정 | 자체 계정 (O01) | 요청 (O22) ← 자체 계정 논리 삭제 요청: account_id | — |
| K-020 | I | base_design | 계정 삭제 요청 수신 AND 본인 및 정리 영향 범위 평가 | 자체 계정 (O01); 접근 권한 (O05); 레슨 (O07); 개별 업무 (O25); 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 정리 대상 지정 (O44) | 검증 결과 · result (O29.result) ← 본인·권한·소유 레슨/업무/연결·필수 정리 조건 각각 PX05 | — |
| K-021 | I | base_design | 정확 계정 삭제 영향 평가 완료 | 정리 대상 지정 (O44); 검증 결과 · result (O29.result); 운영 기록 (O40) | 제공 정보 (O42) ← 내부 이용 종료·외부 등록물 잔존·필수 보존/파기 영향 및 확인 필요 사항 | — |
| K-022 | U | base_design | 정확 계정 삭제 영향 제공 AND 사용자 명시 확인 의사 | 정리 대상 지정 (O44); 제공 정보 (O42) | 제공 정보 · confirmation (O42.confirmation) ← 해당 본인 account_id 삭제 확인 근거 | — |
| K-023 | I | base_design | 정확 계정 ACTIVE AND 명시 삭제 확인 AND 본인·권한·필수 사전 조건 충족 | 요청 (O22); 검증 결과 · result (O29.result); 자체 계정 · ST11 (O01#ST11) | 명령 처리 기록 · accepted_evidence (O23.accepted_evidence) ← 삭제 수락의 정확 명령 식별과 시점; 자체 계정 · ST11 (O01#ST11) ← DELETING | — |
| K-024 | I | base_design | (계정/레슨/연결 종료 수락 OR 권한 상실 확인) AND 정확 영향 접근/업무 범위 식별 | 자체 계정 · ST11 (O01#ST11); 레슨 · ST12 (O07#ST12); 외부 계정 연결 · ST14 (O16#ST14); 레슨 관리 연결 · ST14 (O17#ST14); 접근 권한 (O05) | 접근 권한 · access_gate (O05.access_gate) ← 해당 접근 차단; 개별 업무 · execution_gate (O25.execution_gate) ← BLOCK [해당 종료 범위의 영향 받는 신규 업무] | — |
| K-025 | I | policy_pending | 수락 업무가 삭제 범위의 자료/레슨/권한에 의존 AND 충돌 조건 평가 | 정리 대상 지정 (O44); 개별 업무 (O25); 실행 근거 (O34); 접근 권한 (O05) | 정리 대상 지정 · conflict_plan (O44.conflict_plan) ← 정확 영향 업무의 안전 종료·보호 참조·정리 선후 조건, 세부 정책 미확정 | — |
| K-026 | I | base_design | 계정 DELETING AND 정확 소유 객체·참조·필수 정리 범위 지정 AND 각 정리 동작별 조건 충족 | 정리 대상 지정 · cleanup_scope (O44.cleanup_scope); 레슨 (O07); 외부 계정 연결 (O16); 레슨 관리 연결 (O17); 자료 참조 (O12); 개별 업무 (O25); 실행 근거 (O34) | — | K-005 [OWNED_ACTIVE_LESSON]; K-101 [VALID_COPY_IN_DELETE_SCOPE]; K-007 [VALID_LESSON_LINK]; K-102 [VALID_REFERENCE_IN_DELETE_SCOPE]; K-008 [LESSON_CLEANUP_READY]; K-006 [LESSON_CLEANUP_VERIFIED]; K-012 [VALID_ACCOUNT_LINK]; K-015 [REMAINING_VALID_TARGET_LINK] |
| K-027 | I | base_design | 계정 삭제 수락 AND 해당 계정 이용 권한 종료 | 인증 세션 · ST15 (O04#ST15); 접근 권한 (O05); 자체 계정 · ST11 (O01#ST11) | 인증 세션 · ST15 (O04#ST15) ← UNUSABLE; 접근 권한 · access_gate (O05.access_gate) ← 해당 자체 접근 범위 차단 | — |
| K-028 | I | base_design | 정확 계정 DELETING AND 필수 이용 종료·소유 객체 정리 증거 평가 | 정리 대상 지정 (O44); 정리 처리 기록 · result (O45.result); 레슨 · ST12 (O07#ST12); 외부 계정 연결 · ST14 (O16#ST14); 인증 세션 · ST15 (O04#ST15) | 검증 결과 · result (O29.result) ← 정확 정리 완료 요건별 PX05, 미완료/불명 구분 | — |
| K-029 | I | base_design | 정확 계정 삭제 결과 제공 경로 허용 AND 결과 근거 확보 | 자체 계정 · ST11 (O01#ST11); 정리 처리 기록 · result (O45.result) | 제공 정보 (O42) ← 논리 삭제/정리 결과 및 잔여 처리·실패·불명, 일반 접근 재허용 없음 | — |
| K-030 | I | base_design | (업무 종료 OR 복구 불가 오류 OR 세션 만료 OR 권한 상실/철회 OR 관련 접근 종료) AND 정확 영향 외부 세션 식별 | 인증 세션 · ST15 (O04#ST15); 개별 업무 · 업무 진행 상태 (O25#ST01); 접근 권한 (O05) | 인증 세션 · ST15 (O04#ST15) ← UNUSABLE; 목표 실행 단위 · execution_gate (O48.execution_gate) ← BLOCK [해당 세션에 의존하는 추가 효과] | — |
| K-031 | I | base_design | 정확 폐기 필요 세션 식별 AND 사용 차단 확인 AND 실제 정리 필요 | 인증 세션 · disposal_required (O04.disposal_required); 인증 세션 · ST15 (O04#ST15) | 인증 세션 · ST16 (O04#ST16) ← PENDING; 정리 처리 기록 (O45) ← 정확 세션 비밀/접근 자료 파기 시도 및 근거 기록 [실제 파기 시도 발생] | — |
| K-032 | I | external_support_unverified | 공식 서버측 철회 지원 확인 AND 허용 경로·권한·정확 세션 범위 확인 AND 철회 필요 | 인증 세션 (O04); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 요청 (O22) ← 정확 외부 로그아웃/토큰 철회 요청, 로컬 파기와 독립 | — |
| K-033 | X | external_context | (외부 플랫폼 만료 OR 외부 권한 철회 OR 허용된 철회 요청 실제 처리) | 요청 (O22); 접근 권한 (O05) | 접근 권한 · revocation_evidence (O05.revocation_evidence) ← 정확 외부 권한 상실/철회 근거, 내부 세션 폐기와 독립 | — |
| K-034 | I | base_design | 정확 폐기 대상 식별 AND 실제 정리 시도 결과 증거 평가 | 인증 세션 · ST16 (O04#ST16); 정리 처리 기록 · disposal_evidence (O45.disposal_evidence); 증거 (O43) | 검증 결과 · result (O29.result) ← 실제 비밀/접근 자료 폐기 증거 PX05, 부족이면 UNKNOWN/VIOLATED; 인증 세션 · ST16 (O04#ST16) ← DISPOSED [정확 세션 비밀 및 접근 자료의 실제 폐기 증거 충분; ST15 UNUSABLE] | — |
| K-035 | I | base_design | (폐기 확인 OR 폐기 오류 OR 폐기 불명) AND 정확 정리 근거 평가 | 정리 처리 기록 · result (O45.result); 정리 처리 기록 · disposal_evidence (O45.disposal_evidence); 증거 (O43) | 운영 기록 (O40) ← 비밀을 제외한 해당 폐기 결과·증거·오류 기록 | — |
| K-037 | I | base_design | 자료 정리/파기 필요성 검토 AND 정확 자료 및 참조 범위 확인 | 자료 참조 (O12); 저장본 (O08); 실행 근거 (O34); 운영 기록 (O40) | 검증 결과 · result (O29.result) ← 다른 저장본/레슨/업무 유효 참조·보존 근거·파기 가능 조건 각각 PX05 | — |
| K-038 | I | policy_pending | (논리 삭제 이후 OR 필수 파기 조건 발생) AND 보존/참조/보안 조건 검토 | 정리 대상 지정 · retention_basis (O44.retention_basis); 자료 참조 (O12); 운영 기록 (O40); 검증 결과 · result (O29.result) | 정리 대상 지정 · cleanup_scope (O44.cleanup_scope) ← 정확 실제 파기 또는 보존 대상 범위와 근거 | — |
| K-039 | I | policy_pending | 정확 실제 파기 대상 지정 AND 파기 근거 확정 AND 다른 유효 참조/보존 의무 없음 확인 | 정리 대상 지정 · cleanup_scope (O44.cleanup_scope); 검증 결과 · result (O29.result); 자료 참조 (O12) | 자료 · content_ref (O11.content_ref) ← 정확 자료 원문 파기 효과 [정리 대상이 O11 자료 원문이며 파기 허용]; 운영 기록 (O40) ← 정확 운영 기록 원문 파기 효과 [정리 대상이 O40 운영 기록이며 파기 허용]; 인증 세션 · secret_material_ref (O04.secret_material_ref) ← 정확 인증 접근 자료 파기 효과 [정리 대상이 O04 세션 접근 자료이며 파기 허용] | — |
| K-040 | I | policy_pending | 정확 실제 파기 시도 이후 AND 결과 근거 평가 | 정리 대상 지정 · cleanup_scope (O44.cleanup_scope); 정리 처리 기록 · physical_purge_evidence (O45.physical_purge_evidence); 증거 (O43) | 정리 처리 기록 · result (O45.result) ← 정확 파기 범위의 PX08 CONFIRMED/FAILED/UNKNOWN/UNDETERMINED | — |
| K-043 | I | policy_pending | 정확 운영 기록 보존/삭제 조건 확인 AND 권리·참조·보존 의무 검토 | 운영 기록 (O40); 정리 대상 지정 · retention_basis (O44.retention_basis); 검증 결과 · result (O29.result) | 운영 기록 (O40) ← 정확 기록 범위의 논리 삭제/물리 파기/비식별 중 허용된 효과 | — |
| K-044 | I | base_design | 생애주기 정리 처리 경계 AND 정확 근거 확보 | 정리 처리 기록 (O45); 증거 (O43) | 운영 기록 (O40) ← 최소 비민감 추적/정리 결과 기록, 삭제 원문 복원 금지 | — |
| K-101 | I | base_design | 상위 레슨 삭제 수락 AND 정확 유효 저장본이 삭제 범위 내 AND 보호 참조 조건 충족 | 저장본 · ST13 (O08#ST13); 정리 대상 지정 (O44); 검증 결과 · result (O29.result) | 저장본 · ST13 (O08#ST13) ← ABSENT | — |
| K-102 | I | base_design | 정확 참조 제거가 명시 삭제 범위 내 AND 다른 유효 참조 보호 | 자료 참조 (O12); 정리 대상 지정 (O44); 검증 결과 · result (O29.result) | 자료 참조 (O12) ← 해당 자료 참조 관계만 종료 | — |
| N16 | I | base_design | 정확 계정 DELETING AND 필수 이용 종료 및 소유 객체 정리 완료 확인 | 자체 계정 · ST11 (O01#ST11); 검증 결과 · result (O29.result); 정리 처리 기록 · result (O45.result) | 자체 계정 · ST11 (O01#ST11) ← DELETED | — |
| N17 | U | base_design | 본인의 정확 외부 접근 권한 철회 의사 | 접근 권한 (O05); 인증 세션 (O04) | 요청 (O22) ← 정확 외부 업무용 권한/세션 사용 종료 요청, 일반 실행 취소 아님 | — |
| N18 | I | policy_pending | 자체 세션 정리 정책 별도 확정 AND 정확 OWN 세션 UNUSABLE AND 정리 필요 조건 충족 | 인증 세션 · ST15 (O04#ST15); 인증 세션 · disposal_required (O04.disposal_required) | 인증 세션 · ST16 (O04#ST16) ← PENDING; 정리 처리 기록 (O45) ← 정확 자체 세션 접근 자료 파기 시도 및 근거 기록 [실제 파기 시도 발생] | — |
| N19 | I | policy_pending | 정리 결과 미확인 AND 허용된 확인 경로 및 정확 정리 대상 존재 | 정리 처리 기록 · result (O45.result); 정리 처리 기록 · evidence (O45.evidence) | — | — |
| L-001 | U | conditional_inactive | 조건부 기능 별도 승인 및 제공 AND 사용자 설정 의사 | — | 모니터링 설정 (O46) ← 정확 모니터링 대상·기간·범위·주기·알림 조건 후보 | — |
| L-002 | I | conditional_inactive | 별도 승인된 조건부 기능 설정 요청 수신 | 모니터링 설정 (O46); 플랫폼 업무 규칙 (O20); 접근 권한 (O05) | 검증 결과 · result (O29.result) ← 공개/인증 경로·플랫폼 허용·권한·보안·기간 각각 PX05 | — |
| L-003 | I | conditional_inactive | 별도 승인된 조건부 기능에서 인증 유지 필요 확인 | 모니터링 설정 (O46); 검증 결과 · result (O29.result); 문제 (O41) | 제공 정보 (O42) ← 정확 위험·범위·기간·권한·종료 조건 및 별도 승인 요청 | — |
| L-004 | U | conditional_inactive | 조건부 기능 별도 승인 AND 위험·범위 제공 AND 사용자 명시 유지 승인 | 모니터링 설정 (O46) | 승인 · scope_approval_evidence (O33.scope_approval_evidence) ← 정확 조건부 범위·기간·목적의 별도 승인 근거 | — |
| L-005 | I | conditional_inactive | 조건부 기능 별도 승인 AND 정확 허용·권한·보안·기간·명시 승인 모두 충족 | 모니터링 설정 (O46); 승인 (O33); 검증 결과 · result (O29.result) | 모니터링 설정 · activation_evidence (O46.activation_evidence) ← 승인 범위/기간 내 모니터링 활성화 근거 | — |
| L-006 | I | conditional_inactive | 조건부 모니터링 활성 AND 기간 내 AND 승인·권한·허용 경로 유효 | 모니터링 설정 (O46); 접근 권한 (O05); 플랫폼 업무 규칙 (O20) | 조회 처리 · response_ref (O37.response_ref) ← 정확 반복 조회의 응답/증거 참조, 외부 변경 없음 | — |
| L-007 | I | conditional_inactive | 조건부 관측 근거 확보 AND 알림 조건 충족 | 모니터링 처리 · change_ref (O47.change_ref); 증거 (O43) | 제공 정보 (O42) ← 정확 확인된 변화·출처·시점·필요 조치 | — |
| L-008 | U | conditional_inactive | (조건부 기능 이용 중 OR 조건부 인증 유지 승인 철회 의사) AND 정확 종료 범위 지정 | 모니터링 설정 (O46); 모니터링 처리 (O47) | 요청 (O22) ← 정확 모니터링 종료 또는 승인 철회 요청 | — |
| L-009 | I | conditional_inactive | (기간 만료 OR 명시 철회 OR 권한 상실 OR 정의된 종료 조건) AND 정확 조건부 범위 식별 | 모니터링 설정 (O46); 모니터링 처리 (O47); 접근 권한 (O05) | 모니터링 처리 · termination_evidence (O47.termination_evidence) ← 해당 자동 조회 종료 근거; 접근 권한 · access_gate (O05.access_gate) ← 해당 조건부 접근 범위 차단 | — |
| L-010 | I | conditional_inactive | 조건부 모니터링 종료 AND 정확 유지 세션 폐기 필요 | 인증 세션 · ST15 (O04#ST15); 모니터링 설정 (O46); 모니터링 처리 (O47) | — | K-031 [MONITOR_DISPOSAL_REQUIRED]; K-034 [MONITOR_DISPOSAL_CHECK] |
| N24 | U | conditional_inactive | 조건부 기능 별도 승인 및 위험 고지 AND 사용자 인증 유지 거절 의사 | 모니터링 설정 (O46); 승인 (O33) | 제공 정보 · selection_intent (O42.selection_intent) ← 해당 조건부 인증 유지 승인 거절 의도, 자동 인증 유지 없음 | — |
| N25 | U | conditional_inactive | 조건부 기능 결과 제공 AND 사용자 검토 의사 | 모니터링 처리 (O47); 제공 정보 (O42) | — | — |
| B-104 | U | policy_pending | 별도 미저장 로컬 복구 정책 승인 AND 필요성·보안·충돌 조건 충족 AND 사용자 복구 의사 | 편집 문맥 (O09); 저장본 (O08) | 제공 정보 · selection_intent (O42.selection_intent) ← 정확 미저장 작성 문맥의 로컬 복구 선택 의도; 저장 DRAFT와 구별 | — |
| B-105 | U | excluded | FALSE: DRAFT 직접 외부 업무 기준 사용은 제외 | — | — | — |

## 전수 검토: 통합 변형 24개

| ID | 주체 | 범위 | 조건 | 조회 대상 | 변화 대상·값 | 재사용 |
|---|---|---|---|---|---|---|
| D-002 ← B-010 | I | B | 정확 업무에 레슨 정보 필요 AND 소유·접근 확인 AND 명시 확정 LATEST 선택 | 저장본 · ST13 (O08#ST13); 저장본 · content (O08.content); 저장본 · change_ref (O08.change_ref) | — | — |
| B-003 ← B-017 | I | B | 사용자 입력 제공 AND 정확 편집 문맥과 필드·범위 확인 | 제공 정보 · payload (O42.payload); 편집 문맥 (O09); 레슨 정보 항목 · field_key (O10.field_key) | 레슨 정보 항목 · value_presence (O10.value_presence) ← VALUE (명시 제거이면 CLEAR); 레슨 정보 항목 · value (O10.value) ← 제공된 정확 값; VALUE일 때만 기록, CLEAR 시 기존 유효값 제거 | — |
| F-022 ← B-017 | I | B | 확인된 외부 정보 선택 AND 사용자 적용 의사 AND 정확 편집 문맥·필드·범위 확인 | 관측 사실 · observed_value (O38.observed_value); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 관측 사실 · 관측 사실의 판정 (O38#ST06); 증거 (O43); 제공 정보 · confirmation (O42.confirmation); 편집 문맥 (O09); 레슨 정보 항목 · field_key (O10.field_key) | 레슨 정보 항목 · value_presence (O10.value_presence) ← VALUE 또는 명시 CLEAR; 레슨 정보 항목 · value (O10.value) ← 사용자가 확인하고 선택한 실제 관측값; 미확인값 확정 금지 | — |
| D-008 ← D-007 | I | B | 준비 입력안 존재 AND 해당 필드 형식/범위 규칙 확보 | 업무 준비 정보 · mapped_values (O28.mapped_values); 업무 준비 정보 · media_representation (O28.media_representation); 플랫폼 업무 규칙 · field_rule (O20.field_rule) | 검증 결과 · result (O29.result) ← 정확 형식·길이·단위·규격 규칙별 PX05 | — |
| D-009 ← D-007 | I | B | 준비 값/자료 존재 AND 의미·상호 정합 검증 규칙 식별 | 업무 준비 정보 · mapped_values (O28.mapped_values); 업무 준비 정보 · media_representation (O28.media_representation); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 증거 (O43) | 검증 결과 · result (O29.result) ← 가격/시간·사실·상충 의미 규칙별 PX05 | — |
| D-010 ← D-007 | I | B | (출처 필요한 값 존재 OR AI 변환 사용) AND 해당 값과 출처 식별 | 업무 준비 정보 · provenance (O28.provenance); 업무 준비 정보 · mapped_values (O28.mapped_values); 증거 (O43) | 검증 결과 · result (O29.result) ← 해당 값의 출처/신뢰·사실 근거 PX05 | — |
| D-011 ← D-007 | I | B | 공유 프로필 또는 외부 대상 변경 후보 AND 정확 공유 범위 식별 | 외부 대상 지정 · shared_scope (O19.shared_scope); 레슨 관리 연결 (O17); 업무 목표 (O26); 승인 · scope_approval_evidence (O33.scope_approval_evidence) | 검증 결과 · result (O29.result) ← 영향 레슨/대상·필요 승인 범위 검증 PX05 | — |
| D-012 ← D-007 | I | B | 업무 입력 및 플랫폼 지원 규칙 확보 AND 정확 플랫폼·대상·효과 식별 | 업무 준비 정보 · mapped_values (O28.mapped_values); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 플랫폼 업무 규칙 · permission_check (O20.permission_check); 플랫폼 업무 규칙 · support_check (O20.support_check) | 검증 결과 · result (O29.result) ← 해당 플랫폼 제약·허용 조건·충돌 PX05 | — |
| D-023 ← D-007 | I | B | (보완/대안 선택 OR 관련 입력 변경) AND 영향받은 업무/필드/규칙 식별 | 업무 준비 정보 · mapped_values (O28.mapped_values); 보완안 · selected_option (O30.selected_option); 플랫폼 업무 규칙 · field_rule (O20.field_rule); 검증 결과 · result (O29.result) | 검증 결과 · result (O29.result) ← 영향받은 규칙의 새 PX05 결과; 이전 근거 보존 | — |
| G-020 ← G-010 | U | B | 변경 조건 재검토 완료 AND 정확 새 적용값/범위 제공 AND 사용자 새 명시 승인 | 업무 준비 정보 · mapped_values (O28.mapped_values); 업무 준비 정보 · media_representation (O28.media_representation); 업무 선택 집합 (O24); 외부 대상 지정 (O19); 업무 목표 (O26); 승인 · invalidation_evidence (O33.invalidation_evidence) | 승인 · scope_approval_evidence (O33.scope_approval_evidence) ← 새 정확 범위의 명시 승인 근거; 승인 · value_approval_evidence (O33.value_approval_evidence) ← 실제 적용값의 새 명시 정보 승인 근거; 필요한 경우 및 실제 승인한 경우만 | — |
| F-001 ← I-001 | U | V | 기존 등록물 관리/연결 의사 AND 조회 플랫폼·계정·범위 지정 | 외부 대상 지정 (O19); 외부 플랫폼 (O13); 외부 계정 (O14) | 요청 · payload (O22.payload) ← DISCOVERY 목록 조회 요청: 플랫폼·계정·대상 종류·범위 | — |
| J-015 ← I-001 | U | B | 수락 업무 ENDED 및 결과 UNKNOWN AND 사용자 후속 확인 의사 | 업무 결과 · 목표 달성 결과 (O39#ST03); 개별 업무 · 업무 진행 상태 (O25#ST01); 목표 실행 단위 (O48) | 요청 · payload (O22.payload) ← UNCONFIRMED_EFFECT 조회 요청: 정확 기존 업무/목표/효과·대상 범위, 재실행 아님 | — |
| F-002 ← I-003 | I | V | 목록 조회 목적 및 정확 계정/종류/범위 지정 AND 허용 경로·필요 권한 확인 | 조회 처리 · target_scope (O37.target_scope); 조회 처리 · requested_facts (O37.requested_facts); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 접근 권한 (O05) | 조회 처리 · response_ref (O37.response_ref) ← 해당 목록 조회의 실제 응답/증거 참조; 부재 추정 금지 | — |
| F-007 ← I-003 | I | V | 정확 기존 대상 참조 확인 AND 관리 상세 경로 허용 및 필요 권한 확인 | 조회 처리 · target_scope (O37.target_scope); 외부 관리 대상 (O15); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 접근 권한 (O05) | 조회 처리 · response_ref (O37.response_ref) ← 정확 대상의 관리 상세 응답/증거 참조 | — |
| I-004 ← I-003 | I | V | 정확 공개 범위 확인 필요 AND 허용된 공개 경로 확인 | 조회 처리 · target_scope (O37.target_scope); 조회 처리 · requested_facts (O37.requested_facts); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition) | 조회 처리 · response_ref (O37.response_ref) ← 정확 공개 상세/목록 응답·증거 참조; 관리 권한 추정 금지 | — |
| J-016 ← I-003 | I | V | 기존 효과 미확인 해소 조회 요청 AND 정확 원래 목표/대상 지정 AND 허용 경로·필요 새 인증 확인 | 목표 실행 단위 (O48); 업무 결과 · 목표 달성 결과 (O39#ST03); 조회 처리 · target_scope (O37.target_scope); 플랫폼 업무 규칙 · permission_condition (O20.permission_condition); 접근 권한 (O05) | 조회 처리 · response_ref (O37.response_ref) ← 원래 효과와 대응하는 후속 조회 응답/증거 참조; 외부 변경 없음 | — |
| I-008 ← I-007 | I | B | 정확 대상 존재 조회 근거 확보 AND 대상·범위·시점 검증 AND 적용 여부 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43); 외부 대상 지정 (O19) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← 정확 대상의 PRESENT/ABSENT/UNKNOWN/NOT_CHECKED; 목록 미표시·오류만으로 ABSENT 금지 | — |
| I-010 ← I-007 | I | B | 정확 외부 제출안 지정 AND 해당 제출 범위 조회 및 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43); 외부 대상 지정 (O19) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← 관측 상태 판정; 관측 사실 · observed_value (O38.observed_value) ← ST07 값 NOT_SUBMITTED/SUBMITTED/WITHDRAWN; APPLICABLE 및 PRESENT인 경우만 | — |
| I-011 ← I-007 | I | B | 정확 제출안 심사 결과 조회 AND 응답 및 적용 여부 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43); 외부 대상 지정 (O19) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← 관측 상태 판정; 관측 사실 · observed_value (O38.observed_value) ← ST08 값 PENDING/APPROVED/REJECTED; APPLICABLE 및 PRESENT인 경우만 | — |
| I-012 ← I-007 | I | B | 정확 외부 대상 및 공개 범위가 요청 항목에 포함 AND 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43); 외부 대상 지정 (O19) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← 관측 상태 판정; 관측 사실 · observed_value (O38.observed_value) ← ST09 값 VISIBLE/NOT_VISIBLE; APPLICABLE 및 PRESENT인 경우만 | — |
| I-013 ← I-007 | I | B | 정확 외부 대상 및 운영 범위가 요청 항목에 포함 AND 근거 평가 | 조회 처리 · response_ref (O37.response_ref); 관측 사실 · 관측 항목 적용 여부 (O38#ST05); 증거 (O43); 외부 대상 지정 (O19) | 관측 사실 · 관측 사실의 판정 (O38#ST06) ← 관측 상태 판정; 관측 사실 · observed_value (O38.observed_value) ← ST10 값 ACTIVE/INACTIVE; APPLICABLE 및 PRESENT인 경우만 | — |
| I-009 ← I-017 | I | B | 정확 CREATE 수락 목표 식별 AND 신규 반환 및 관측 증거 평가 | 목표 실행 단위 (O48); 실행 시도 (O35); 외부 대상 지정 (O19); 외부 처리 응답 (O36); 관측 사실 (O38); 증거 (O43) | 목표 실행 단위 · effect_assessment (O48.effect_assessment) ← 정확 생성 효과 및 현재 업무 인과 대응 확인/미발생/미확인; 제목 유사성만으로 확인 금지 | — |
| I-015 ← I-017 | I | V | 정확 BUMP 목표 식별 AND 동일 게시물의 전후/공식 결과 근거 평가 | 목표 실행 단위 (O48); 실행 시도 (O35); 관측 사실 (O38); 증거 (O43) | 목표 실행 단위 · effect_assessment (O48.effect_assessment) ← 동일 정확 대상의 갱신 효과와 업무 인과 대응 확인/미발생/미확인 | — |
| I-016 ← I-017 | I | V | 정확 DELETE 목표 식별 AND 대상/관계의 전후 및 삭제 처리 증거 평가 | 목표 실행 단위 (O48); 실행 시도 (O35); 관측 사실 (O38); 증거 (O43) | 목표 실행 단위 · effect_assessment (O48.effect_assessment) ← 정확 대상/관계 제거와 해당 업무 인과 대응 확인/미발생/미확인; 부재만으로 원인 확정 금지 | — |

## 추가 외부 맥락 후보 4개

| ID | 주체 | 범위 | 조건 | 조회 대상 | 변화 대상·값 | 재사용 |
|---|---|---|---|---|---|---|
| XQ06-01 ← M-001 | X | external_context | 정확 외부 제출 철회 요청이 실제 처리됨 AND 해당 submission_ref의 철회 사실 성립 | 요청 · payload (O22.payload); 외부 제출 건 · 외부 제출 상태 (O21#ST07) | 외부 제출 건 · 외부 제출 상태 (O21#ST07) ← WITHDRAWN [정확 제출안의 실제 철회] | — |
| XQ06-02 ← N22-R | X | external_context | 정확 프로필/서비스의 대표 지정 요청이 플랫폼에서 실제 처리됨 AND 정확 프로필의 대표 관계가 성립 | 요청 · payload (O22.payload); 외부 관리 대상 · external_relation (O15.external_relation); 외부 관리 대상 · parent_scope (O15.parent_scope) | 외부 관리 대상 · external_relation (O15.external_relation) ← 정확 프로필의 대표 서비스 지정 관계; 교체 시 이전/신규 관계별 구별 [플랫폼의 실제 대표 지정 효과 확인 범위] | — |
| XQ06-03 ← H-004 | X | external_context | 정확 외부 자료 첨부/업로드 요청이 플랫폼에서 실제 처리됨 AND 자료가 정확 외부 대상 또는 제출안의 첨부 범위에 실제 존재 | 요청 · payload (O22.payload); 외부 관리 대상 (O15); 외부 제출 건 (O21) | 외부 관리 대상 · content (O15.content) ← 정확 외부 관리 대상의 해당 첨부 항목/자료 참조 [실제 첨부 대상이 O15인 경우]; 외부 제출 건 · submission_content (O21.submission_content) ← 정확 외부 제출안의 해당 첨부 항목/자료 참조 [실제 첨부 대상이 O21인 경우] | — |
| XQ06-04 ← M-002 | X | external_context | 외부 초안 저장 요청이 플랫폼에서 실제 처리됨 AND 정확 외부 초안/제출안의 유효 식별·내용 성립 | 요청 · payload (O22.payload); 외부 제출 건 (O21) | 외부 제출 건 · submission_content (O21.submission_content) ← 정확 외부 초안의 실제 저장된 필드별 값 [해당 초안 저장 효과 성립]; 외부 제출 건 · 외부 제출 상태 (O21#ST07) ← NOT_SUBMITTED [해당 정확 초안이 플랫폼에서 아직 미제출 상태로 성립한 경우만] | — |

## 검사 결과

- PASS Q06-V01: 314개 원본 프로필 ID·순서·출력 수 대응 — 원본 314개/변경 위치 351개
- PASS Q06-V02: 24개 변형 정확 전개 — 기존 변형 계보 유지
- PASS Q06-V03: 대상 개념/슬롯/축 귀속 참조 — 논리 참조 유효성; 필드 의미 최소성 보증 아님
- PASS Q06-V04: 원래 범위 및 조건부 비활성 유지 — 12 조건부
- PASS Q06-V05: 제외 동작 무효 — B-105
- PASS Q06-V06: 변화 위치에 포괄적 placeholder 제거 — 명시 출력 및 상위 guard 참조
- PASS Q06-V07: 외부 실제 상태 변경 주체 — 외부 관측은 O38
- PASS Q06-V08: 삭제 수락 결과 혼용 제거 — PX02 ACCEPTED 없음
- PASS Q06-V09: 물리 파기 대상 지정자 변경 금지 — 실제 자료/기록/접근 자료
- PASS Q06-V10: 축의 명시 값 집합 적법성 — 상태 변경 값만 검사
- PASS Q06-V11: 저장본 종류 격리 — DRAFT/LATEST/APPLIED
- PASS Q06-V12: 원본 조건/효과/규칙 추적 — 원본 보존
- PASS Q06-V13: 복합 재사용 참조 — 정책 미결 예외 1개
- PASS Q06-V14: 조건 구조의 구문 검사 — 자연어 leaf; 실행 가능한 논리 검증 아님
- PASS Q06-V15: 명시 제거와 미입력 분리 — CLEAR 별도 효과
- PASS Q06-V16: 실제 외부 제출 철회·대표 서비스·첨부·외부 초안 효과의 맥락 후보 구분 — 기존 상위 효과 참조, 실제 자동화 활성화 없음
- PASS Q06-V17: 외부 관리 대상과 제출안 저장 대상 분리 — 정확 저장 범위별 선택 효과

핵심 논리 검사는 3값 논리의 입력 술어를 가정한 축약 참조 모델로 실행하였다. 실제 근거를 수집하고 술어를 산출하는 서비스 테스트는 수행하지 않았다.
