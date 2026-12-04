# R03 KM-T01~T10 증거표 (12/3 크몽 최초 등록, R03 몫)

기준 지시: `docs/human/responses/HRESP-20261203-03_kmong-first-registration-work-order.md`. 이 표는 R03이 자기 영역의 실제 코드로 실행한 결과이며 **보고만으로 PASS 처리하지 않도록 실행 명령과 시험 이름을 붙였다.** 다른 담당자의 PASS·ACK를 대신하지 않는다.

- 기준 커밋: `9df0bf03658281855d5cad093c50887fa4ad8c6f` (브랜치 `r03/dev-baseline-20261202`에 12/3 병합한 `main` 포함)
- 환경: Windows 11, Python 3.12, PostgreSQL 14.24, psycopg 3.2.10, 시험마다 임시 PostgreSQL을 만들고 끝나면 정리
- 실행: `uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python product/lesson-registration/tests/modules/app/postgres/run_all.py` → 16개 모듈 전체 PASS. 기존 회귀 `uv run --locked --python 3.12 --group app --group verification python dev.py test r03-app` 272건 PASS.
- 수준(L1 독립, L2 직접 합의된 연결, L3 통합 완료): **아래 PASS는 모두 L1**이다. 직접 ACK가 있는 연결(L2)은 아직 없고 L3(CD-08)는 달성하지 않았다.
- stub 사용: 정보 준비는 `mock_ports.MockPreparer`(T02는 R02 실제 `PreparationProvider`에 고정 가짜 추출기), 인증·실행은 `MockRuntime`·`MockExecutor`, 판정은 **R03의 `RuleEvaluator`**(독립 관측으로 판정)에 관측만 `MockObserver`/시험용 가짜를 쓴다. 화면은 사용하지 않았다.

| 시험 | R03 판정 | 수준 | 막힌 부분(BLOCKED/NOT_RUN) |
|---|---|---|---|
| T01 정상 E2E | PASS | L1 | R05 실제 실행기·독립 확인(BLOCKED), R04 화면(NOT_RUN) |
| T02 누락·잘못된 값·충돌 | PASS | L1, 요금제 오류 전달 범위는 R02–R03 L2(R02 ACK `46c731a7`) | R04 화면 표시(ACK 전), 원본·구조화 답변 변환 전체 합의(대조 대기), PR #79 병합 전 |
| T03 저장·복원·확정·경합 | PASS | L1 | 화면 표시(NOT_RUN) |
| T04 인증 실패·만료·종료 | PASS | L1 | R05 실제 세션 종료(BLOCKED) |
| T05 승인 범위 | PASS | L1 | 화면 미리보기(NOT_RUN) |
| T06 외부 실패·미도달 | PASS | L1 | R05 실제 보고(BLOCKED) |
| T07 응답 유실·관측 불명 | PASS(불명 유지) | L1 | 독립 readback(R05 `observe`, BLOCKED) |
| T08 중복·키 충돌 | PASS | L1 | — |
| T09 재시작·복구 | PASS | L1 | — |
| T10 계약·보안 경계 | PASS(HTTP·DB·비밀) | L1 | Runtime/Adapter·UI 입출력(BLOCKED/NOT_RUN), 운영용 인증 없음 |

## 시험별 근거

각 시험은 `tests/modules/app/postgres/` 아래 모듈의 시험이다. 입력은 합성 fixture(`dev.fixtures()["kmong"]`, 합성 레슨 내용), 초기 상태는 시험마다 비어 있는 임시 DB다.

**T01 정상 E2E.** 접수 확정 시 R03이 새 상품 대상을 만들고 반영값을 기록한다(`test_rule_evaluator.test_a_confirmed_submission_names_the_product_and_records_its_facts`). 절차: 레슨 저장·확정 → 크몽 업무 생성 → 값 입력 → 인증 → 승인·수락 → 작업자 실행·판정 → 집계·이력 → 종료. 기대: 승인 입력·요청 key가 연결되고 접수 확인이 결과로 표시됨. 실제: PASS. 근거 `test_integration.test_full_user_flow_over_http`, `test_deploy.test_full_flow_through_a_real_server_with_its_worker_and_a_restart`(실제 서버 프로세스·소켓). 한계: 독립 확인은 MOCK 판정기이며 R05의 독립 readback이 아니다.

**T02 누락·잘못된 값·충돌.** 기대: 사용자에게 누락·제약과 수정 경로를 주고 승인 전에 차단하며 값을 만들어 넣지 않음. 실제: PASS. 근거 `test_works.test_user_answers_are_preserved_across_edits`, `test_works.test_information_goal_without_lesson_is_blocked_not_failed`, `test_r02_adapter.test_real_provider_blocks_an_unlisted_session_time_and_keeps_the_value`(R02 실제 모듈, 회당 60분이 막히고 값 60 보존, 수락은 NOT_READY), `test_r02_adapter.test_issue_field_path_and_value_survive_unchanged_through_http_shape`. **L2 증거(R02–R03, IF-03 요금제 오류 전달 범위):** R02가 `46c731a7`(PR #79 머리, 미병합)로 범위를 ACK했다(R02 보고): `field_key=platform.packages`, `field_path`는 모듈이 반환한 `/packages` 또는 `/packages/{번호}/minutes_per_session` 그대로, 60분 오류는 `blocking=true`·`gate=INFORMATION`, 강사 입력 유지. 같은 revision으로 R02의 두 파일(`provider.py`, `test_provider.py`)을 R03 트리에 얹어 `test_r02_adapter.test_acked_pricing_error_scope_reaches_the_http_response`(실제 HTTP: 업무 생성→답변 수정→업무 조회)가 PASS했고 R02 자체 시험 40건도 PASS했다. 응답은 `{code: invalid, field_path: /packages/0/minutes_per_session, field_key: platform.packages, blocking: true, gate: INFORMATION}`이고 입력 60은 보존된다. 이 시험은 R02 변경이 없는 트리에서는 건너뛴다(병합 뒤 자동으로 실행). R04가 그 칸 옆에 표시하는 부분은 R04 ACK 전이라 L2에 포함하지 않는다. 같은 합성 입력의 전체 변환 대조 자료는 `IF-03-COMPARE.json`이다. 한계: 이슈에는 문구가 없고 화면이 `(code, field_path)`로 문구를 정한다. 항목 키 대응표는 R02 답변 전.

**T03 저장·복원·확정·경합.** 기대: 편집본·최신본·반영본 분리, 오래된 재요청에 당시 결과와 현재 상태를 혼동하지 않음. 실제: PASS. 근거 `test_lessons`(응답 유실 뒤 과거 영수증과 현재 초안 분리, 확정이 초안을 닫지 않음, 같은 키 동시 저장 1회, 토큰 없는 기존 초안), `test_integration.test_many_writers_one_lesson_keep_the_generation_counter_consistent`, `test_result.test_applied_values_are_kept_per_target_and_per_field`.

**T04 인증 실패·만료·세션 종료.** 기대: 실행 금지 또는 안전 종료, 타 사용자 접근 차단, 비밀 미보존. 실제: PASS. 근거 `test_exec`(계정 불일치 차단, 닫힘·만료 세대 복구 불가, 열람 토큰 한 번만·저장 안 함, 철회·만료·권한 거부 시 보류), `test_agreements.test_closing_the_screen_does_not_stop_accepted_work_but_revoking_does`, `test_agreements.test_cleanup_report_never_reopens_a_blocked_access`. 한계: 실제 브라우저 세션 정리는 R05 연결 전.

**T05 사용자 승인 범위.** 기대: 승인한 대상·값·자료만 수락·실행, 변경은 차단. 실제: PASS. 근거 `test_accept`(전체·일부·0건 수락, digest·동의·최신본 변경 거절), `test_r02_adapter.test_ready_values_bind_into_the_approval_and_are_frozen`(R02 값이 승인 digest에 묶이고 동결됨).

**T06 외부 명시 실패·목표 미도달.** 기대: 상태·원인·근거 표시, 성공 반영값으로 기록하지 않음. 실제: PASS. 근거 `test_rule_evaluator.test_a_goal_that_was_never_sent_is_not_reached_without_looking`(보내지 않은 목표는 실행기 자신의 시도 기록을 근거로 미도달, 관측 호출 없음), `test_result.test_failed_and_not_reached`, `test_result.test_partial_effects_keep_confirmed_values_and_fail_the_goal`, `test_result.test_contradictory_proposals_are_rejected_and_nothing_is_written`. 한계: 보고·판정 모두 MOCK.

**T07 응답 유실·관측 불명.** 기대: unknown 유지 또는 근거 기반 판정, 자동 재제출 금지. 실제: PASS. 근거 `test_rule_evaluator`(관측 실패·접수 사실 없음·근거 없음·상품 미지목·값 불일치가 모두 불명이고 재실행 없음, 새 관측으로 사후 재판정), `test_result.test_unknown_blocks_rerun_and_allows_unknown_only_rejudgment`, `test_exec.test_executor_failure_leaves_unknown_and_is_never_retried`, `test_integration.test_revocation_during_an_in_flight_effect_leaves_the_attempt_unknown`. 한계: 독립 readback(`observe`)은 R05와 형태를 합의하지 못했다(R05 ACK 대기).

**T08 중복 요청·key 충돌.** 기대: 같은 key·같은 의미는 기존 영수증, 다른 내용은 충돌, 중복 효과 없음. 실제: PASS. 근거 `test_works.test_create_and_replay_does_not_prepare_again`, `test_accept.test_replay_before_stale_and_no_second_acceptance`, `test_accept.test_concurrent_duplicate_accepts_admit_once`, `test_retire.test_replay_returns_the_original_receipt`, `test_integration.test_special_command_keys_round_trip_exactly`.

**T09 저장·업무 재시작·복구.** 기대: 수락·승인 입력·결과·근거 보존, 불명 재실행 금지. 실제: PASS. 근거 `test_deploy.test_full_flow_through_a_real_server_with_its_worker_and_a_restart`(재시작 뒤 같은 영수증·실행 기록 2건), `test_result.test_interrupted_claim_becomes_unknown_and_is_not_rerun`, `test_integration.test_state_survives_a_new_server_instance`.

**T10 계약·보안 경계.** 기대: 실제 HTTP·DB·Port·UI·Runtime 입출력, 상태 전이·오류 계약, 권한·owner, 비밀 로그 금지. 실제: HTTP·DB·owner·비밀은 PASS. 근거 모든 응답을 `exchange-v03.json` 스키마로 검증(`test_http`, `test_integration` 등), 소유자 격리 시험들, `test_deploy.test_server_refuses_unsafe_configuration_without_leaking_the_connection_string`, `test_integration.test_database_outage_is_a_safe_error_not_a_crash`, `test_exec`(열람 토큰 평문이 DB·영수증에 없음). 한계: 운영용 인증이 없고(합성 헤더·loopback), 프록시를 거친 왕복과 Runtime/Adapter·UI 입출력은 시험하지 못했다.

## 기존 SQLite 시험의 간헐 실패 (지시문의 CD-05/08 확인 항목)

- 시험: `tests/modules/app/test_l2_lesson_confirm.py`의 `test_simultaneous_confirms_with_one_key_create_one_revision_and_one_receipt` (기존 SQLite 코드).
- 재현: 같은 시험만 600회 반복해 7회 실패(약 1.2%). 전체 시험 모음에서는 약 10회 중 2회 실패했다.
- 원인: 실패는 항상 `results[0] != results[1]`이다. 한 호출이 확정 영수증을 받고 다른 호출이 "예약 중(`state: reserved`, 202)" 응답을 받는다. 예약을 먼저 커밋하고 개정은 두 번째 트랜잭션에서 쓰는 이 설계에서, 동시에 들어온 두 번째 호출자가 아직 확정되지 않은 예약을 보는 것은 **정상 동작**이다. 시험이 두 결과가 항상 같다고 가정한 것이 틀린 점이다.
- 정합성: 실패한 경우에도 개정은 1건, 영수증은 1건이었다(시험의 나머지 단언은 통과). 데이터 손상이나 중복 효과가 아니다.
- 새 경로와의 관계: 새 PostgreSQL 경로는 SQLite를 쓰지 않고 예약과 확정이 한 트랜잭션이라 이런 중간 응답이 없다(`test_works.test_concurrent_same_create_writes_once`, `test_accept.test_concurrent_duplicate_accepts_admit_once` 등 동시 요청이 모두 같은 영수증을 받음). 따라서 새 경로의 CD-05/08에는 영향이 없다고 본다.
- 조치: 기존 SQLite 코드와 시험은 수정하지 않는다(삭제·수정하지 않는다는 결정). 시험 가정 오류이므로 R01 판단에 필요하면 이 기록을 근거로 한다.

## 자동 복구 시험 AH-01·03·04 (R02 요청, `postgres/test_autoheal.py`, MOCK, L1)
R03의 실제 HTTP 흐름과 PostgreSQL에서 확인한다. R02가 추천한 방식(저장값과 실행 건수 전후 비교)을 그대로 썼다.
- **AH-04 수락 응답 유실·중복 제출**: 같은 요청을 6번 보내도 수락 기록은 1건이고 같은 `command_id`를 돌려준다. 승인된 레슨·준비값(`accepted_inputs`)은 처음과 같다. 6건을 동시에 보내도 1건이고, 작업자를 3번 돌려도 모의 외부 효과는 1번 전송된다.
- **AH-01 결과 보는 중 연결 끊김·재접속**: 작업 요약·이력·작업 조회를 5번씩 반복해도 응답이 같고 실행·판정·인증 호출 횟수가 전후 같다. 재조회는 저장된 결과만 읽는다.
- **AH-03 준비 모듈 불가**: 서버는 `503 MODEL_UNAVAILABLE`로 해당 수정을 통째로 거절한다. **이번 입력은 서버에 저장되지 않고** 이전 저장값과 변경 번호는 그대로다(승인 가능한 상태도 아니다). 입력 보존은 화면 몫이며, 모듈이 돌아온 뒤 같은 요청 키·같은 입력으로 다시 보내면 정상 처리된다(실패한 요청은 키를 소모하지 않는다). 오류 문구를 이 동작에 맞게 고쳤다("이번 입력은 저장되지 않았고 이전에 저장된 내용은 그대로입니다. 화면의 입력을 유지한 채 다시 시도해 주세요").
- 한계: 모두 MOCK 포트다. AH-03의 "늦게 온 AI 답이 다음 결과에 섞이지 않음"은 R02 모듈의 마감 처리(R02 시험)와 R03의 준비 토큰·세대 확인이 함께 맡으며, 이 시험은 R03 쪽(실패 시 저장 변경 없음)만 증명한다. 화면 쪽 확인은 R04 연결 뒤에 한다. 기존 Auto-Healing 결과서(H1-H9, SQLite 시절)의 not_run 항목과는 별개의 기록이다.

## 같은 요청 키의 동시 최신본 확정 저장 (R01 17:40 요청, `test_lessons`, PostgreSQL, L1)
옛 SQLite 시험이 약 1.2%로 놓쳤던 경우를 PostgreSQL 경로에서 직접 시험한다.
- **시험**: `test_concurrent_same_key_latest_commit_makes_one_revision_and_one_receipt`. 호출자 8개가 같은 요청 키·같은 내용으로 동시에 `CREATE`, `UPDATE_CONTENT`, `FROM_DRAFT` 확정 저장을 각각 보낸다. 이를 25회 반복한다(방식당 25회).
- **확인한 것**: 모든 호출자가 같은 확정 영수증(`command_id`)을 받는다(`200`, 중간 "예약 중" 응답 없음). 레슨의 최신본 개정은 정확히 하나만 늘고(1→, 2), 해당 키의 `LATEST_COMMIT` 영수증은 정확히 1건이다.
- **결과**: 시험 모음에 한 번, 추가로 6번 더 실행해 합계 525회(8개 호출자씩) 모두 통과했다. 중복 개정과 중복 영수증은 한 건도 없었다.
- **의미**: PostgreSQL 경로는 예약과 확정이 한 트랜잭션이라 옛 SQLite 시험의 "두 번째 호출자가 예약 중(202)을 받는" 중간 상태가 없다. 기존 SQLite 시험은 수정하지 않고 보존한다.

## KM-T01 정상 흐름, 실제 브라우저 (12/4, 같은 코드 조합, MOCK, L3 후보)
- **실행**: `tests/modules/app/e2e_kmong_first_registration.py` (명령은 파일 머리말). 임시 PostgreSQL 14, 합성 크몽 사이트, 실제 `pg_serve`(`LR_PORTS=integration`, `LR_R05_PORTS=...host_ports:build`, `LR_WEB_DIR`로 R04 `web/` 서비스)를 띄우고 Playwright(Chromium)로 R04 화면을 조작한다. 합성 사이트의 일회용 비밀번호만 쓰며 실제 계정·플랫폼은 없다.
- **조합**: R03 main `bec1ada8` + R01 통합 브랜치 `0b81d5c5`(R05 원본 41개 경로) + R03 브랜치 `r03/kmong-integration-20261204`의 변경(같은 출처 화면 서비스, 접속권→접근 조회, R05 연결 함수의 `resolve_access`).
- **결과 16단계 모두 통과**: 화면이 서버 자기 주소에서 열림, 소유자 쿠키(HttpOnly), 기본 정보·진행·가격 입력(R02 준비 60분 통과), 실제 R05 Viewer가 R03 일회용 접속권으로 모달에 붙음, 합성 로그인(사람이 Viewer 캔버스에 입력), 접속권이 브라우저 저장소에 없음, 서버 확인(계정 일치·작업 권한 `GRANTED`), 동의 전 제출 잠금, 승인, 제출 1건, 화면의 "크몽 심사 접수를 확인했습니다"(접수 줄만 확인, 심사·공개는 대기), 다시 읽어도 실행 1건, PostgreSQL에 `ENDED/CONFIRMED`와 승인값(60분 요금제·대표 이미지) 고정, 이력에 `OBSERVATION`·`JUDGMENT`·`ATTEMPT`·`ACCEPTANCE`.
- **발견(규격 불일치)**: 화면의 자동 입력 제목 "처음 시작하는 보컬 1:1 레슨"은 콜론을 포함하는데 합성 크몽은 제목에 `0-9 A-Z a-z 한글 공백 + - # / . ( )`만 허용한다(R05의 실제 크몽 등록 화면 관찰, `TITLE_CHARS`). R02 프로필의 제목 규칙은 "10~30자, 허용 문자 재확인"이라는 문구뿐이어서 준비 단계가 통과시키고, 로그인·승인 뒤 실행 단계에서 `VALIDATION_FAILED: title: 허용되지 않은 문자`로 거절되어 화면에는 "접수 여부 확인 못 함(불명)"으로 나왔다(제출 0건, 자동 재실행 없음은 확인). 조치 제안: R02 프로필·준비 검사에 제목 허용 문자 추가(준비 단계에서 `/title` 오류), R04 예시 제목에서 콜론 제거. 이 시험은 강사가 허용되는 제목을 직접 입력하는 경로로 통과시켰다.
- **R03이 고친 것**: 실행기가 예외를 던지면 R03은 안전하게 "불명"으로 두는데 원인이 로그에 없어서, 예외 종류와 짧은 메시지(200자)만 서버 로그에 남기도록 했다(요청·값·접속권은 남기지 않음).
