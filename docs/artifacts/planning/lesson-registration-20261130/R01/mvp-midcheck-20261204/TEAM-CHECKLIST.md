# MVP 중간점검 — R02·R03·R05 및 R01 담당별 점검

R01 / TASK-058 하위 검증 참고 · 2026-12-04 · [공통 검증 원장](verification.json) · [R04 체크리스트](R04-CHECKLIST.md). 기존 TASK와 CD/KM-T, R05 R-C01~08만 적용. 기존 시험 재사용, 변경 영향·미검증만 보완. 담당자 합의 및 실제 실행 권한 변경 없음.

## 공통 사용법

- 현재 고정 MOCK은 STANDARD·DELUXE·PREMIUM 세 등급 fixture. 기존 전체 유효 fixture 유지, STANDARD 월4회/60분/총20만 VAT 포함을 대표 경계 확인용으로 사용한다. 단일/이중 요금제 지원은 별도 profile·근거 검증 필요. [현행 profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [UI fixture](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/web/js/kmong-form.js).
- 실제 크몽 화면 가격 최소 5,000원/1,000원 단위와 현행 MOCK 가격 최소 0은 구분. 자동화/실제 등록 승인이 아니며 실험 L4는 별도.
- 증거 고정: main 55df3aac39b9494653f43caa76617412aab4905a; R03 87c526537f286eb91785bba7c7c05fe447e8c82b; R05 4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44. 실제 하나의 조립·검증 후보 아님. 과거 보고와 코드 assertion의 정적 대조이며 최신 동일 조합 판정은 모두 NOT_RUN.
- 결과는 기존 TASK/담당 progress에 MC-ID와 세부 확인 ID, 정확 SHA/환경/fixture/명령, 실제 출력·후상태·verdict/근거, 미해결 후속 담당을 기록. 이미 유효한 증거가 있으면 반복 실행 강제 없음. 범위 외 또는 IF 미합의는 해당 구간만 분리.
- R03의 한시 위임(크몽 Runtime/Adapter/관측) 유지; R05는 실제 조사·근거 인계. R04는 Discord 전달 완료 R01 보고, 다른 담당자 전달 및 실행·직접 ACK 별도.

## R02 — 9개 세부 확인

재현: `uv run --locked --python 3.12 python dev.py test r02-preparation` (product/lesson-registration, 기존 locked 환경). [PR79](https://github.com/ik-e/chaja-you/pull/79) 기준 결과와 새 후보를 구별.

### PREP-01 · MC-02 / MC-12 / MC-42 · P1 / CORE_SLICE
- [ ] **조건:** 정형 답변과 라벨 없는 원문, 명시 제목·원문 인용·모델이 발명한 후보
  - **기대:** 확인된 필드/인용 보존; 미확인 후보 자동 승격/값 생성 금지. 자유형식 모델 기능 전체 수용은 별도
  - **기존 근거/한계:** provider 시험 코드 존재; PR79 전체 준비 62건 보고. 실제 모델 A/B·현재 전체 조합 미확인
  - **근거:** [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R02 PR79 62개 독립 시험 보고](https://github.com/ik-e/chaja-you/pull/79)
  - **관련 시험:** `test_verbatim_source_text_is_retained_for_final_review`, `test_unlabelled_source_text_does_not_become_a_title`, `test_ungrounded_candidate_is_never_returned`

  - **최신 판정:** NOT_RUN

### PREP-02 · MC-02 / MC-12 / MC-13 · P0 / CORE
- [ ] **조건:** 필수값 누락, 정의 밖 모델 필드, 모델 오류 또는 불신 profile
  - **기대:** 차단 issue와 정확 범위, 입력·근거 유지, ready=false 또는 계약상 typed failure; 임의 필드 노출·외부 실행 없음
  - **기존 근거/한계:** R02 코드·62건 보고; AH 공동 검증은 별도
  - **근거:** [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R02 PR79 62개 독립 시험 보고](https://github.com/ik-e/chaja-you/pull/79) · [R02 AH 보고](https://github.com/ik-e/chaja-you/pull/84)
  - **관련 시험:** `test_missing_fields_block_both_platforms`, `test_unknown_model_field_blocks_without_discarding_known_fact_or_exposing_field`, `test_model_unavailable_is_safe_typed_failure`, `test_untrusted_profile_and_bad_model_response_fail_closed`
  - **연결:** R03 HTTP typed 오류, R04 수정 경로
  - **최신 판정:** NOT_RUN

### PREP-03 · MC-03 / MC-12 / MC-18 · P0 / CORE
- [ ] **조건:** 현재 세 요금제 fixture: 각 등급별 제목/설명/금액/기간/회차/회당시간/작업일/수정횟수; STANDARD 50→60; 30/540 및 범위 밖
  - **기대:** 고정 profile 규격·tier 고유성/순서 및 값 그대로 보존; 특정 시간 오류 /packages/{i}/minutes_per_session; 정상값 60; 다른 tier 보존; 금액/VAT/기간 혼동 금지
  - **기존 근거/한계:** PR79 새 규격 62건 보고, T02a 별도 화면 조합 PASS; 실제 플랫폼 가격·단일 tier 미확인
  - **근거:** [R02 현행 고정 3-tier MOCK profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R02 PR79 62개 독립 시험 보고](https://github.com/ik-e/chaja-you/pull/79) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_kmong_valid_answers_and_three_package_profile`, `test_kmong_mock_rules_block_repeated_tier`, `test_kmong_mock_minutes_issue_points_to_input_without_changing_value`
  - **연결:** R03 IF-03 / R04 IF-07
  - **최신 판정:** NOT_RUN

### PREP-04 · MC-03 / MC-12 / MC-18 · P0 / CORE
- [ ] **조건:** 원문 VAT 별도/금액 후보 두 개/단위 없는 숫자/정확 VAT 포함 금액과 확인 답변
  - **기대:** 가격의 포함세액·단위·귀속 확인; 충돌/근거 부족 차단·원문/입력값 보존; 임의 환산·tier 발명 없음
  - **기존 근거/한계:** provider 관련 시험 존재; PR79 62건의 과거 결과, 최신 조합 확인 필요
  - **근거:** [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R02 PR79 62개 독립 시험 보고](https://github.com/ik-e/chaja-you/pull/79)
  - **관련 시험:** `test_numeric_evidence_with_wrong_or_missing_unit_is_not_promoted`, `test_two_source_price_candidates_keep_both_and_block`, `test_vat_excluded_source_conflicts_with_vat_inclusive_answer`, `test_matching_price_with_explicit_vat_inclusive_answer_is_ready`

  - **최신 판정:** NOT_RUN

### PREP-05 · MC-03 / MC-12 / MC-19 · P0 / CORE
- [ ] **조건:** 온라인/오프라인, 누락/잘못된 지역쌍 및 공개 확인 bool
  - **기대:** 오프라인 정확 지역 요구, 온라인에 지역을 발명하지 않음; 확인 여부≠실제 공개 필드; 값/출처 보존 및 준비 오류
  - **기존 근거/한계:** provider 지역 차단·profile 검증, T05 원본 비교 보고. UI 추가 계약 미합의
  - **근거:** [R02 현행 고정 3-tier MOCK profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)
  - **관련 시험:** `test_kmong_offline_requires_explicit_region`
  - **연결:** R03/R04 추가 표시 계약
  - **최신 판정:** NOT_RUN

### PREP-06 · MC-05 / MC-13 / MC-20 / MC-21 · P0 / CORE
- [ ] **조건:** 이미지 0장/규격 652x488 불일치/권리 미확인/정상, 같은 자료 바뀜
  - **기대:** 이미지 역할/순서/권리·자료 정확성 유지; 승인 전에 /main_images 차단 및 새 검토. R03 이미 차단 구현; R02가 동일 이슈를 반환하면 중복 금지
  - **기존 근거/한계:** provider fixture 이미지 크기 검사, R03 권리 차단 21/21·364/364 보고. R02 독립 권리 이슈 반환은 미확인이며 별도 신규 강제 구현 아님
  - **근거:** [R02 현행 고정 3-tier MOCK profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [PG test_r02_adapter.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)
  - **관련 시험:** `test_unconfirmed_image_rights_block_acceptance_until_reprepared`, `test_previously_ready_image_with_unconfirmed_rights_cannot_be_accepted`
  - **연결:** R03/R04 준비·승인·UI 연결
  - **최신 판정:** NOT_RUN

### PREP-07 · MC-08 / MC-12 / MC-23 · P0 / CORE
- [ ] **조건:** 중첩 요금제 수정, 동일/다른 부모값, 원문과 답변 충돌
  - **기대:** 변경된 정확 항목만 바뀌고 나머지 tier/원문/이전 승인 보존; 근거·충돌 보존; 새로운 준비·검토
  - **기존 근거/한계:** 중첩/충돌 준비 시험 코드 존재; API/화면 전체 경로 별도
  - **근거:** [R02 provider](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_r03_nested_edit_reuses_parent_answer_and_preserves_other_packages`, `test_nested_answer_with_parent_preserves_other_packages_and_input`, `test_nested_answer_against_source_is_blocked_even_with_parent`

  - **최신 판정:** NOT_RUN

### PREP-08 · MC-17 / MC-18 / MC-19 / MC-20 / MC-21 / MC-22 · P0 / CORE
- [ ] **조건:** 동일 목표의 title/description/category/delivery/recruitment/process/preparation/packages/region/main_images 준비 원본
  - **기대:** 서버 검토 필드 및 상세 표시와 원본 동일; 기간·지역·자료는 typed 계약 직접 합의/검증; 누락 값 추정 금지; 적용값 확인 불가면 승인 차단
  - **기존 근거/한계:** 6그룹 매핑 합의, 추가 3항목 형식 미합의·표시 GAP; R02 독립 구현과 별개
  - **근거:** [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92) · [PG test_r02_adapter.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_r02_preview_values_use_prepared_input_and_fit_the_pinned_contract`
  - **연결:** R03 제공자/R04 소비자
  - **최신 판정:** NOT_RUN

### PREP-09 · MC-12 / MC-13 / MC-29 / MC-34 · P0 / CORE
- [ ] **조건:** 준비 모듈 일시 오류, 재요청 및 변경 키; 동일 프로필/정확 조합
  - **기대:** 안전 typed failure, 새 효과 0; 허용 재실행에서 준비 입력 보존; 양방향 IF 직접 확인
  - **기존 근거/한계:** PR84 62건/AH04 기존 근거, R03 AH03 시험; 최신 공동 ACK 및 실행 별도
  - **근거:** [R02 AH 보고](https://github.com/ik-e/chaja-you/pull/84) · [PG test_autoheal.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_autoheal.py) · [R02 provider 시험 코드](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/product/lesson-registration/tests/modules/preparation/test_provider.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_ah03_preparation_down_refuses_the_edit_whole_and_the_same_request_works_later`
  - **연결:** IF-03/07, AH-03/04
  - **최신 판정:** NOT_RUN

## R03 — 13개 세부 확인

재현: 기존 [KM-T 시험 기록](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)의 PG `postgres/run_all.py`, `dev.py test r05-remote`, `dev.py test r05-kmong`, 정상·시나리오 E2E 명령과 환경을 사용. R04 최신 web/ 조합, 정확 fixture, 실제 내부 포트 및 MOCK만.

### APP-01 · MC-06 / MC-07 / MC-08 / MC-09 / MC-10 · P0 / CORE_SLICE
- [ ] **조건:** 신규/편집/확정/다른 탭 변경/응답 유실/동일 키 동시 확정, legacy NULL는 적용 범위 확인
  - **기대:** 정확 lesson/edit/generation/revision 및 영수증·현재값 분리; 3본 불변, 원자·멱등, 닫힌 초안 보호; legacy 유효 저장에만 토큰 확립
  - **기존 근거/한계:** PG test_lessons/foundation, R03 525회 경합 보고 및 이전 R01 CI; 최신 조합·UI 연결 필요
  - **근거:** [PG test_lessons.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_lessons.py) · [PG test_foundation.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_foundation.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R01 이전 독립 PG/adapter/remote/브라우저 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383)
  - **관련 시험:** `test_lost_response_keeps_past_receipt_and_current_draft_separate`, `test_concurrent_same_key_latest_commit_makes_one_revision_and_one_receipt`, `test_legacy_draft_without_token_is_readable_and_normalised_only_by_a_valid_save`

  - **최신 판정:** NOT_RUN

### APP-02 · MC-11 / MC-12 / MC-13 · P0 / CORE
- [ ] **조건:** W01/W02 정확 PL01 REGISTER, 최신본, 사용자 보완, 지원 밖 목표/없는 레슨/잘못된 키
  - **기대:** 정확 목표·값·scope·준비 출력; 준비만 하고 수락/외부 효과 없음; 오류 typed, 입력 유지; replay 준비 반복 금지
  - **기존 근거/한계:** test_works 및 R02 어댑터 코드/PG 보고; 실제 연결 IF별 범위 확인
  - **근거:** [PG test_works.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_works.py) · [PG test_r02_adapter.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_create_and_replay_does_not_prepare_again`, `test_unsupported_goal_and_bad_lesson_create_nothing`, `test_user_answers_are_preserved_across_edits`, `test_issue_field_path_and_value_survive_unchanged_through_http_shape`

  - **최신 판정:** NOT_RUN

### APP-03 · MC-05 / MC-13 / MC-21 · P0 / CORE
- [ ] **조건:** rights false/미제공, 이전 ready로 보관된 업무, 준비/승인 재요청
  - **기대:** ready/eligible=false, basis 없음 또는 NOT_READY; acceptance/attempt/접수0; 보완 새 검토 후 정상 승인, adapter 방어 유지
  - **기존 근거/한계:** test_r02_adapter 21/21 및 PG 364/364 R03 보고; R04 화면/직접 연결 별도
  - **근거:** [PG test_r02_adapter.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_unconfirmed_image_rights_block_acceptance_until_reprepared`, `test_previously_ready_image_with_unconfirmed_rights_cannot_be_accepted`

  - **최신 판정:** NOT_RUN

### APP-04 · MC-17 / MC-18 / MC-19 / MC-20 / MC-21 / MC-22 / MC-23 · P0 / CORE
- [ ] **조건:** 온라인/오프라인 3-tier, 모든 준비값·첨부, 검토 누락/변경; UI와 직접 API 승인
  - **기대:** 준비→표시→basis→고정 원본→실행/독립 관측 정확 일치, 미표시 필수/적용값 수락 차단, stale/review_changed·재동의; 계약 밖 필드 최소 합의
  - **기존 근거/한계:** T05 9/10 값과 7행/3행 일부 비교 PASS 보고; 전체 표시 및 승인 차단 GAP
  - **근거:** [PG test_r02_adapter.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py) · [PG test_accept.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_accept.py) · [R03 E2E scenario assertions](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_ready_values_bind_into_the_approval_and_are_frozen`, `test_r02_preview_values_use_prepared_input_and_fit_the_pinned_contract`, `test_full_acceptance_freezes_inputs_and_matches_schema`
  - **연결:** R02/R04 직접 합의/검증
  - **최신 판정:** NOT_RUN

### APP-05 · MC-14 / MC-15 / MC-16 / MC-33 · P0 / CORE
- [ ] **조건:** 인증 OPEN/FINISH/REFRESH/CLOSE, 만료, 계정/owner 불일치, grant 반복·경합, 접근 폐기 실패
  - **기대:** 정확 계정/업무/generation/owner/expiry, single-use; 이전 grant 차단, 안전 종료·정리, 비밀 저장·로그 없음; 인증≠승인
  - **기존 근거/한계:** PG/remote 코드, T04a/b와 이전 CI 보고; 최신 IF 확인 미완
  - **근거:** [PG test_exec.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_exec.py) · [PG test_viewer_grant.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_viewer_grant.py) · [PG test_agreements.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_agreements.py) · [원격 인증 Viewer 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/remote/test_auth_viewer.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R01 이전 독립 PG/adapter/remote/브라우저 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383)
  - **관련 시험:** `test_wrong_account_blocks`, `test_close_then_new_generation_blocks_the_old_one`, `test_concurrent_presentations_let_exactly_one_through`, `test_cleanup_report_never_reopens_a_blocked_access`, `test_input_fenced_after_finish_and_audit_has_no_typed_text`
  - **연결:** R04 Viewer 소비자; R03 위임 제공자 범위
  - **최신 판정:** NOT_RUN

### APP-06 · MC-24 / MC-29 / MC-33 · P0 / CORE
- [ ] **조건:** 미수락·수락0·같은 키 동일/상이 내용·두 키 동시 수락/실행
  - **기대:** 정확 수락/영수증 상태 및 후상태; 승인 없음 실행0, claim/수락1, key 충돌 409, 재조회 실행 증가 없음
  - **기존 근거/한계:** PG test_accept/exec/foundation/autoheal 및 T08 보고; 정확 최신 후보 재현
  - **근거:** [PG test_accept.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_accept.py) · [PG test_exec.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_exec.py) · [PG test_foundation.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_foundation.py) · [PG test_autoheal.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_autoheal.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_zero_acceptance_is_committed_and_freezes_nothing`, `test_concurrent_duplicate_accepts_admit_once`, `test_different_keys_race_only_one_admits`, `test_concurrent_dispatch_claims_once`, `test_ah01_rereading_the_result_changes_nothing`

  - **최신 판정:** NOT_RUN

### APP-07 · MC-04 / MC-25 · P0 / CORE
- [ ] **조건:** 현재 세 요금제 합성 fixture 일대일·1:1 각각 별도 업무, 온라인/오프라인, 이미지 1~3장 지원 범위 확인
  - **기대:** 권한·승인·모의 제출1·정확 독립 상품 ID/제목/적용값/자료 관측; 실제 플랫폼 수락 주장 금지, ! 거절 유지
  - **기존 근거/한계:** Adapter 64/64·강화 T02b 및 T01 보고; main 화면 조합 T02a/b/06 PASS 보고. 동일 최종 조합 아님
  - **근거:** [크몽 Adapter 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/kmong/test_adapter.py) · [R03 E2E scenario assertions](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_colon_title_is_accepted_by_the_mock_only`, `test_offline_single_image_end_to_end`, `test_online_three_images_no_region`

  - **최신 판정:** NOT_RUN

### APP-08 · MC-16 / MC-24 / MC-26 / MC-33 · P0 / CORE
- [ ] **조건:** 접근 철회·계정 불일치·permit 미허용·실행 직전 값 변경·사용자 직접 제출 선택
  - **기대:** 정확 최신 권한과 frozen 범위 검사; 미도달/실패 분리, 이미 보낸 효과 취소 주장 금지; 신규 제출0
  - **기존 근거/한계:** PG agreements/exec와 adapter 차단 시험; T04b/T06 보고
  - **근거:** [PG test_agreements.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_agreements.py) · [PG test_exec.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_exec.py) · [크몽 Adapter 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/kmong/test_adapter.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_access_revoked_after_the_claim_but_before_sending_is_not_reached`, `test_held_goal_ends_as_not_reached_when_the_instructor_submits_directly`, `test_granted_permit_is_checked_immediately_before_review_submission`, `test_change_after_review_is_blocked_immediately_before_submit`

  - **최신 판정:** NOT_RUN

### APP-09 · MC-26 / MC-27 / MC-28 / MC-31 · P0 / CORE
- [ ] **조건:** 명시 거절+독립 미접수, 거절만, 접수 후 응답 유실+readback 성공/실패/값 불일치/제출 전 조회 장애
  - **기대:** 근거 있는 실패/확인, 부족·충돌은 UNKNOWN, 무전송 NOT_REACHED; 중복 제출 금지; 정확 reason_code·effect와 반영 보호
  - **기존 근거/한계:** T06/T07b/c/d, rule evaluator/adapter 시험 보고; 최신 동일 조합 필요
  - **근거:** [PG test_rule_evaluator.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_rule_evaluator.py) · [크몽 Adapter 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/kmong/test_adapter.py) · [R03 E2E scenario assertions](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_an_explicit_refusal_with_an_independent_no_receipt_reading_is_a_proven_failure`, `test_an_explicit_refusal_alone_never_proves_failure`, `test_lost_submit_response_is_unknown_then_no_resubmit_and_readback_resolves`, `test_readback_mismatch_is_never_success`

  - **최신 판정:** NOT_RUN

### APP-10 · MC-27 / MC-29 / MC-30 · P0 / CORE
- [ ] **조건:** 서버 재시작 전후 수락/claim/접수/응답 유실·재시도
  - **기대:** 정확 고정 입력/영수증·근거 유지; in-memory 세션 소실은 명시 미도달/불명으로 안전 종료; 기존 효과 재제출 없음
  - **기존 근거/한계:** T09 결과, PG result/autoheal 코드 및 기존 CI; 운영 재기동/세션 보존 증명 아님
  - **근거:** [PG test_result.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_result.py) · [PG test_autoheal.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_autoheal.py) · [PG test_exec.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_exec.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R01 이전 독립 PG/adapter/remote/브라우저 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383)
  - **관련 시험:** `test_interrupted_claim_becomes_unknown_and_is_not_rerun`, `test_ah04_lost_accept_response_and_repeats_send_the_effect_once`, `test_executor_failure_leaves_unknown_and_is_never_retried`

  - **최신 판정:** NOT_RUN

### APP-11 · MC-25 / MC-28 / MC-31 / MC-32 / MC-33 · P0 / CORE
- [ ] **조건:** 정확 상품/타 상품 및 계정, 서로 다른 필드, 부분 확인/실패/불명, 이력·영수증·조회 장애
  - **기대:** 정확 owner/target/binding/field만 독립 확인된 APPLIED; 다른 근거·미확인/삭제 대상 반영 금지; reason_code/시점/상태 typed; 비밀 로그 없음
  - **기존 근거/한계:** test_result/evaluator 및 T10 보고; 화면 전체 결과 분기 별도
  - **근거:** [PG test_result.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_result.py) · [PG test_rule_evaluator.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_rule_evaluator.py) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **관련 시험:** `test_applied_values_are_kept_per_target_and_per_field`, `test_applied_rejects_foreign_targets_and_unconfirmed_effects`, `test_history_is_typed_ordered_scoped_and_paged`, `test_a_product_bound_to_another_lesson_is_never_rebound`

  - **최신 판정:** NOT_RUN

### APP-12 · MC-10 / MC-36 / MC-37 · P1 / APPLICABILITY
- [ ] **조건:** 관리 종료 선후 경합, 이미 수락된 업무, 공유 자료, 레슨/계정 구분
  - **기대:** LC-01~05의 신규 사용 차단·기존 승인/관측 보존; 외부 삭제/일괄 물리 파기 아님. 현재 최초 등록 범위와 기존 구현 영향 분리
  - **기존 근거/한계:** PG test_retire/accept 코드 존재, 설계 28장면; 현재 제품 UI 신규 작업 강제 아님
  - **근거:** [PG test_retire.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_retire.py) · [PG test_accept.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_accept.py) · [PG test_result.py](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/postgres/test_result.py)
  - **관련 시험:** `test_acceptance_and_retirement_race_has_one_consistent_winner`, `test_shared_data_and_other_lessons_are_protected`, `test_retired_lesson_keeps_results_but_gets_no_applied_copy`

  - **최신 판정:** NOT_RUN

### APP-13 · MC-34 / MC-35 · P0 / CORE
- [ ] **조건:** 최종 후보 최신 main + 각 담당 exact SHA, 실제 내부 모듈/합성 크몽
  - **기대:** 20 PG 모듈, 준비/웹/remote/adapter 및 정상·필수 오류 재현, 변경 영향/ACK 기록, R01 독립 CD-08; L4 별도
  - **기존 근거/한계:** 이전 R01 CI 361/361, R03 364/364/64/64 별도, 최신 조립·전체 PASS 미확인
  - **근거:** [R01 이전 독립 PG/adapter/remote/브라우저 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R03 E2E scenario assertions](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)


  - **최신 판정:** NOT_RUN

## R05 — 6개 세부 확인

기존 [TASK-063 조사 정본](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json)을 갱신/참조한다. 신규 경쟁 통합 코드·실서비스 실행 강제 없음.

### RES-01 · MC-03 / MC-04 / MC-38 · P0 / CORE
- [ ] **조건:** 크몽 제목 10~30 안내·콜론, 가격 5천 이상/천원 단위 실제 화면, 현재 합성 규격 비교
  - **기대:** 안내/실제 저장·제출 수락/합성 규격 차이를 분리, 근거·날짜·scope·담당자 전달. 합의 없는 MOCK 규격 개정 강제하지 않음
  - **기존 근거/한계:** 실제 화면 관측/PR91; 실제 콜론·가격 저장 미확인. MOCK min0, 3-tier
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json) · [R02 현행 고정 3-tier MOCK profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)

  - **연결:** R02/R03 입력 제약 인계
  - **최신 판정:** NOT_RUN

### RES-02 · MC-05 / MC-17 / MC-18 / MC-19 / MC-20 / MC-38 · P0 / CORE
- [ ] **조건:** 실제 설명/분류/요금제/기간/지역 공개 범위/이미지 규격·수락 제약
  - **기대:** 관찰 화면의 필수·조건·값 경계, 실제 공개/권리/수락 범위를 구별. single/dual 가능성 및 3-tier 합성 범위 구분; 확인 안 된 값 발명 금지
  - **기존 근거/한계:** 53규칙 포함 조사; 실제 저장·제출 경계 일부 미확인
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json) · [R02 현행 고정 3-tier MOCK profile](https://github.com/ik-e/chaja-you/blob/55df3aac39b9494653f43caa76617412aab4905a/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)


  - **최신 판정:** NOT_RUN

### RES-03 · MC-25 / MC-26 / MC-27 / MC-28 / MC-31 / MC-38 · P0 / CORE
- [ ] **조건:** 크몽 임시저장/승인 전/심사중/승인/공개·독립 대상 확인·실패/응답 불명
  - **기대:** 정확 상품 ID와 접수 근거, '승인 전'만으로 접수 증명 금지. 외부 실제 결과/권한·자동화와 합성 관측 구별
  - **기존 근거/한계:** 임시저장 화면에서도 승인 전 관측; 실제 접수·동일 대상 조회 후속
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)


  - **최신 판정:** NOT_RUN

### RES-04 · MC-14 / MC-15 / MC-16 / MC-33 / MC-34 · P0 / CORE
- [ ] **조건:** 플랫폼 인증·계정 선행 조건, 직접 허용/대리 자동 입력/세션 인계 및 위험
  - **기대:** 운영사 공식 허용 미확인 HOLD, 계정 소유자 동의와 분리; 위임 중 R03 구현·시험과 R05 조사·인계 분리; 직접 IF 확인만 기록
  - **기존 근거/한계:** R05 권한 HOLD, 7플랫폼 조사. R03 MOCK 위임 확인은 R05 직접 ACK가 아님
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)


  - **최신 판정:** NOT_RUN

### RES-05 · MC-39 · P1 / LATER
- [ ] **조건:** 7개×등록/갱신/삭제/조회, 34목표·8HOLD·243 재사용 그룹
  - **기대:** 각 업무 경로·상태·전이·필드·효과·readback·오류/복구·권한을 확인/부분/미확인으로 분류, 원본 R-C01~08 유지
  - **기존 근거/한계:** 4f76f2e9: 115근거·28부분확인·53필드 규칙·52전이; R-C01/R-C08 보고 PASS, 전체 R-C02~07 inconclusive
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json)


  - **최신 판정:** NOT_RUN

### RES-06 · MC-39 / MC-41 · P1 / LATER
- [ ] **조건:** 숨고 추가/설정 저장/공개 태그·기본 공개 URL, 힙합플레이야/힙합LE 단일 게시 표본
  - **기대:** 정확 표본 범위·공개/실제 요청 수신·삭제 후 접근과 복구 구분, 네트워크/서버 내부 상태 추정 금지; 전체 플랫폼 효과 일반화 금지
  - **기존 근거/한계:** 숨고 신규 공개 태그까지 추가 확인; 게시판 각각 1건 등록·수정·삭제 관찰; 기타 조건 미확인
  - **근거:** [R05 조사 정본 4f76f2e9](https://github.com/ik-e/chaja-you/blob/4f76f2e9424fd8fd8e103bf0f5584d323bcb4f44/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-platform-transition-research-20261204.json)


  - **최신 판정:** NOT_RUN

## R01 — 1개 세부 확인

### QA-01 · MC-34 / MC-35 · P0 / CORE
- [ ] **조건:** 최종 동일 코드 조합, 관련 MC/담당 세부 체크 및 정확 시험 근거
  - **기대:** 기존 CD-01~08, KM-T01~10 충족 여부만 판정; 영향 IF 직접 ACK, 차단결함 없음, R01 독립 재현, 실제 외부 효과 별도
  - **기존 근거/한계:** 이전 후보 CI PASS/GAP 범위만 재사용; 최신 CD-08 보류
  - **근거:** [R01 이전 독립 PG/adapter/remote/브라우저 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383) · [R03 KM-T 결과](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [R02/R03/R04 표시 협의](https://github.com/ik-e/chaja-you/pull/92)


  - **최신 판정:** NOT_RUN

## 원자 행동 추적 한계

기존 trace-v03 349개 action의 SVO·mode·story·API·screen을 원장에 보존하고, story 기반 323개 후보 및 26개 HOLD/조건부/제외를 구분했다. 개별 action 전후조건과 시험 assertion의 전수 의미 판정이 완료됐다는 뜻은 아니다. MC 항목과 담당별 세부 확인을 기본으로 해당 조건에서 필요한 action만 읽는다. 별도 승인/프로세스 추가 없음.
