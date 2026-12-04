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

## 12/4 KM-T01~T10 결과표 (같은 코드 조합, 실제 브라우저, MOCK)
- **조합과 기준**: 코드 커밋 `bac27477`(브랜치 `r03/kmong-integration-20261204`) = R01 통합 브랜치 `0b81d5c5`(main + R05 원본 41개 경로, R05 브랜치 원본과 동일 확인) 위의 R03 임시 담당 변경. R05 원본 브랜치와 main 제품 코드에는 쓰지 않았다.
- **재현 명령**(제품 폴더 `product/lesson-registration`, Chromium 필요: `playwright install chromium-headless-shell`, PostgreSQL 14 서버 바이너리 `PG_BIN`):
  - 정상 흐름: `uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema python tests/modules/app/e2e_kmong_first_registration.py`
  - 시나리오 전체: 같은 명령에서 `e2e_kmong_scenarios.py` (특정 시험만: 끝에 `KM-T06` 처럼 ID를 붙임)
  - R03 전체: `uv run --locked --python 3.12 --group app --with jsonschema python tests/modules/app/postgres/run_all.py` (20개 모듈)
  - R05: `uv run --locked --python 3.12 --group app --group remote python dev.py test r05-kmong` (63) / `r05-remote` (37)
- **환경**: 임시 PostgreSQL 14 클러스터, 합성 로컬 크몽 사이트(`fixtures/platforms/kmong/mock_kmong.py`), 실제 `pg_serve`(`LR_PORTS=integration`, `LR_R05_PORTS=...host_ports:build`, `LR_WEB_DIR`=R04 `web/`), Playwright(Chromium headless shell 1200). 합성 사이트의 일회용 비밀번호만 쓰며 실제 계정·플랫폼·로그인 정보는 없다. 합성 사이트의 장애 스위치(`submit`: 커밋 전 실패·명시 거절·커밋 후 응답 유실, `readback`: 조회 실패, `tamper_readback`: 조회 값 변조)로 외부 장애를 만든다.
- **결과**: 시나리오 13개 중 통과 12, GAP 1, 실패 0. R03 전체 20개 모듈 통과, KM-T01 16단계 통과.

| ID | 결과 | 확인한 것 |
|---|---|---|
| KM-T01 | PASS | 화면 → R03 → R02 → R05 Viewer·Runtime·Adapter → 합성 크몽 → 독립 조회 → 화면 확정 표시, 제출 1건, 재조회가 실행을 늘리지 않음, 승인값 고정, 이력에 관측·판정·시도·수락 |
| KM-T02a | PASS | 50분은 승인 전에 차단, 입력값 유지, 회당 시간 칸 옆 안내, 로그인 잠금 |
| KM-T02b | **GAP → PASS(MOCK)** | 처음에는 제목의 콜론(`1:1`)을 R02 준비가 통과시켰고 합성 크몽은 실행 단계에서 거절했다. R01 15:43 결정으로 MOCK 허용 목록에 `:`를 추가한 뒤 `1:1`·`일대일` 모두 통과했다. 실제 크몽 수락은 미확인. [재시험](#km-t02b-mock-제목-콜론-허용-후-재시험) |
| KM-T03 | R03 시험 인용 | 편집본·최신본·반영본 분리와 영수증 계약: `test_lessons`, `test_works`, `test_accept`, `test_result`. 같은 키 동시 최신본 확정은 3방식×25회×8호출자를 7번 실행해 525회 중복 개정·영수증 0건 |
| KM-T04a | PASS | 사람이 로그인을 하지 않고 완료를 누르면 인증이 확인되지 않고 미리보기가 잠기며 제출 0건 |
| KM-T04b | PASS | 로그인 뒤 접근을 철회하면 실행이 보류(`AUTH_REQUIRED`)되어 제출 0건, 다른 소유자의 조회는 404 |
| KM-T05 | PASS | 크몽이 받은 제목·요금제·이미지가 승인 고정값과 같고, 수락 뒤 수정 요청은 거절(400) |
| KM-T06 | PASS | 크몽의 명시적 거절(422)은 `FAILED`로 판정되고 원인 `VALIDATION_FAILED`가 이력 항목의 `reason_code`에 남으며 화면에 "크몽이 접수 거부"로 표시된다. 제출 0건. 거절만으로는 실패로 증명하지 않고 독립 조회의 "접수 없음"이 함께 있어야 한다 |
| KM-T07 | PASS | 접수가 커밋된 뒤 응답이 유실돼도 독립 조회로 `CONFIRMED`, 제출 1건, 재제출 없음 |
| KM-T07b | PASS | 커밋 뒤 응답 유실과 조회 실패가 겹치면 불명 유지, 제출 1건, 재제출 없음 |
| KM-T07c | PASS | 조회 값이 승인과 다르면 확정하지 않음 |
| KM-T07d | PASS | 제출 전 조회가 막혀 중복 가능성을 배제할 수 없으면 실행기가 보내지 않음(제출 0건) |
| KM-T08 | PASS | 같은 키·같은 의미 요청은 같은 영수증, 같은 키에 다른 의미는 409 `IDEMPOTENCY_CONFLICT`, 제출 1건 |
| KM-T09 | PASS | 수락 뒤 실행 전 재시작: 승인값·결과·근거 보존, 재시작을 두 번 더 해도 재실행 없음. R05 로그인 세션은 메모리에만 있어 사라지므로 실행기가 "보내지 않음(NOT_REACHED)"으로 보고하고 강사는 다시 로그인해 새 목표로 진행 |
| KM-T10 | PASS | 작업 보기·성과 요약·이력이 계약 스키마와 일치, 다른 소유자 404, 허용되지 않은 출처 403, 소유자 없음 거절, 서버 로그와 저장소에 비밀번호·접속권 없음 |

### 이번 시험에서 찾아 고친 것
1. **이력 계약 위반(R03 결함)**: R05 관측을 이력에 올리는 `host.record_observation`이 계약이 요구하는 `query_ref`와 `observation`을 채우지 않아 이력 조회가 계약 검증에 실패했다(KM-T10이 발견). `fact`를 필수로 받아 계약 형식으로 채우고, 호스트 시험이 이력 응답 전체를 스키마로 검증하게 했다.
2. **명시적 거절의 사유 표시(KM-T06)**: R05 실행기가 확실한 거절(어댑터 `verdict=absent`)을 예외 대신 보고로 전달한다. 플랫폼이 답한 거절은 `ERROR`+원인 코드, 플랫폼에 묻기 전 로컬 검증 실패는 `NOT_REACHED`+원인 코드. 관찰기는 영수증이 없으면 `obs.submission=NOT_SUBMITTED`를 근거와 함께 돌려주고, R03 판정기는 거절 보고와 독립 조회의 접수 없음이 **함께** 있을 때만 `FAILED`로 판정한다. `unknown`·`confirmed` 오류는 계속 예외로 전파되어 불명으로 기록된다.
3. **재시작 뒤 세션 소실(KM-T09)**: 검증된 세션이 없다는 인증 오류는 페이지 동작 전이라 아무것도 보내지 않았으므로 불명이 아닌 "보내지 않음"으로 보고한다.
4. **진단**: 최초 구현은 예외 메시지 앞 200자를 기록했다. 제공자 예외에 입력이나 접속권이 포함될 수 있어 업무 내 목표 ID와 예외 타입만 기록하도록 수정했다. 합성 민감값이 든 예외를 발생시켜 로그 전체와 불명·재실행 금지 동작을 검증했다. PostgreSQL `test_exec.py` 23개 통과.
5. **연결 틈**(KM-T01 준비 단계에서 발견): R04 화면은 접속권을 `access_id` 없이 넘기고 계약의 `ViewerGrant`도 `access_id`를 담을 수 없으므로 R03이 접속권으로 접근을 찾아 주도록(`access_for_grant`) 했다.

### 열린 항목과 한계
- **KM-T02b**: 12/4 R01 후속 안내는 R05의 실제 화면 조사에서 콜론 허용 기록이 있다고 전했다. R02도 근거 대조 후 검증 기준을 맞추자고 회신했다. [PR #91](https://github.com/ik-e/chaja-you/pull/91)은 R05 조사 문서 PR이다. 제목 규칙을 맞춘 뒤 같은 입력으로 재실행한다.
- **R04 화면**: 이력 항목의 사유 필드는 `judgment.reason`이 아니라 `reason_code`다(계약에 `judgment.reason` 없음). 현재 화면은 "크몽이 접수 거부"를 표시하므로 이번 시험은 통과했지만, 사유 코드 자체를 읽도록 맞추는 것은 R04의 몫이다.
- **L3 판정**: 12/4 R01 후속 안내 기준 동일 조합 독립 재현 진행 중. 직접 합의(ACK)가 필요한 곳: R02(IF-03/07 준비값·키), R04(IF-01/06 화면·Viewer). R02는 준비값을 `platform.packages` / `/packages` / `VALUE`로 투영하고, 미리보기 계약에 자리가 없는 `period`까지 포함한 원래 준비값은 승인 기록에 고정하는 예시를 제안했다. R04 확인과 왕복 검증이 남아 있다.
- **L4(실제 크몽)**: 수행하지 않았다. 별도 R01 실행 승인 전까지 보류.
- **미검증**: Docker·VM·AWS, 운영 인증·TLS, R05 세션의 서버 재시작 복구(재로그인 필요), 실제 크몽 규격(합성 사이트 기준).

### TASK-061 후속 검증

기존 통합 후보 `17f64a4d`를 기준으로 R03 서버와 시험을 수정했다. R02 제안의 배열 순서와 요금제 값 매핑을 반영했다. `review.values`의 요금제는 승인 기록에 같이 남고, 실행에는 `period`를 포함한 원래 준비값을 사용한다. 출처는 실제 작업 입력의 `/platform.packages`로 기록한다. 기존 작업은 재준비 시 새 미리보기 형식을 받으며, 이미 승인한 입력은 변경하지 않는다.

| 실제 제출값 | 미리보기 대응 및 남은 확인 |
|---|---|
| `/title`, `/description` | R02가 제안한 `lesson.title`, `lesson.description`에 크몽 준비 문자열을 그대로 사용한다. 공통 레슨 원본과 값이 달라도 이 표시는 해당 목표의 승인용이다. |
| `/category_path` | `platform.category`에 준비된 경로 배열을 순서대로 사용한다. |
| `/delivery`, `/recruitment` | `lesson.delivery`의 `mode`, `recruitment`에 준비된 원래 값을 넣는다. 두 작업 입력을 모두 출처로 남긴다. |
| `/process`, `/preparation` | `lesson.procedure`, `lesson.client_preparation`에 각 원문을 한 항목짜리 배열로 담는다. |
| `/packages` | 현재 `platform.packages`에서 요금제 설명, 부가세 포함 금액, 회차, 회당 시간, 작업일, 수정 횟수 등을 제공한다. `period`는 승인 원본에 있지만 `Catalog_package`에 전용 속성이 없고 `price.basis=PACKAGE`로는 월 단위가 전달되지 않는다. |
| `/region` | 오프라인만 해당한다. `lesson.locations`에는 지역·상세 위치·주소를 담을 수 있으나, 준비 원본의 지역/구역 키와 `public_scope_confirmed`를 그대로 받는 형태는 없다. 공개 범위를 확인한 사실과 실제 주소 공개 여부의 의미를 구분해야 한다. 온라인은 지역을 내보내지 않는다. |
| `/main_images` | `lesson.materials`는 대표 이미지 역할과 순서를 표현한다. `synthetic-image`는 `material_id`의 UUID 형식에 맞지 않으며, 승인 자산과 연결되는 기존 자료 UUID나 확인된 공개 위치가 있는지는 별도 확인이 필요하다. |

검증 커밋 `220a4001`에서 R02의 매핑 제안을 실제 R02 준비 모듈과 합성 온라인·오프라인 입력에 대조했다. 참조한 `f2614999`의 교환 스키마는 고정본과 동일하다. 당시에는 시험 안에서만 6개 행을 변환했고 서버 응답에는 요금제만 있었다. 기존 스키마가 원래 `period`·합성 이미지 ID·지역 객체의 직접 삽입을 거절하는 것도 확인했다.

```powershell
uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/postgres/test_r02_adapter.py
```

**최소 보완 제안.** 표현이 부족한 값은 승인과 같은 준비 데이터를 읽어 대상별 검토 응답에 필요한 항목만 추가하는 방향을 검토한다. 범위는 요금제 등급별 `period`, 오프라인 지역·구역 및 공개 범위 확인, 대표 이미지 참조·순서·권리 확인이다. 서버는 이미 준비값을 승인 정보 digest에 포함한다. 해당 승인 기준의 값을 소유자에게만 제공하고, 기간을 월로 고정하거나 임의 이미지 ID·공개 URL을 만들지 않는다. 현재 `ReviewView`는 닫힌 형식이므로 새 속성 추가 시 R01과 계약 및 영향 범위를 확정한다. R04의 화면 연결과 필드별 표시 확인은 남아 있다.

- **CD-02/05 · KM-T05** PostgreSQL `test_r02_adapter.py` 18개 통과. 반대로 넣은 요금제 배열 순서, 미리보기 출처, 준비값 수정 시 지난 승인 거절, 동결된 미리보기와 준비값을 검증했다. 실제 브라우저 시나리오에서는 승인 전 HTTP 검토값과 승인 기록이 같고, 합성 크몽 접수의 제목과 전체 요금제(기간 포함)가 승인값과 일치했다. 접수 1건, 수락 뒤 수정은 HTTP 400이었다. KM-T01 정상 등록도 다시 통과했다. 실제 화면에 개별 값을 표시하는 범위는 별도 확인 대상이다.
- **CD-05 · KM-T10** 스키마, 소유자 격리, 출처, 비밀번호·접속권 비기록 검증 통과. `test_exec.py`는 제공자 예외 메시지에 합성 민감값이 있어도 로그에 기록하지 않고 기존 불명·재실행 금지 동작을 유지하는지 검사한다.
- **KM-T02b** 동일 합성 레슨에서 `1:1`과 `일대일`은 모두 R02 준비를 통과했다. 합성 폼은 `1:1`만 제목의 문자 오류로 거부했다. 브라우저 재실행도 GAP이었다. [R05 조사 PR #91](https://github.com/ik-e/chaja-you/pull/91)은 실제 PC 화면에 콜론이 허용 문자로 안내된다고 기록했다. 조사 근거와 합성 동작의 기준을 맞춘 뒤 종료 판정한다.

### KM-T05 전체 제출값 대조

기준은 `3a305ad7`의 제품 코드다. 격리된 PostgreSQL 14와 로컬 합성 크몽으로 브라우저 시험을 실행했다. 온라인 예시와 합성 상세주소 및 공개 범위 확인을 입력한 오프라인 예시를 각각 등록했다.

| 대조한 구간 | 온라인 | 오프라인 |
|---|---|---|
| 승인 직전 준비값과 승인 기록의 원본 | 제출 필드 9개 전체 일치 | 지역을 포함한 제출 필드 10개 전체 일치 |
| 승인 원본과 합성 사이트가 실제 받은 값 | 불일치 0개, 지역 미제출 | 불일치 0개, 지역·세부 주소·공개 범위 확인값 일치 |
| 대표 이미지 및 요금제 | 실제 업로드 파일의 SHA-256 일치, 세 요금제 전체와 `period` 일치 | 동일 |
| 접수 및 승인 후 수정 | 접수 1건, 유효한 목표 제외 요청은 409 `INVALID_PHASE` | 동일 |

합성 사이트는 지역을 생략한 온라인 등록을 `null`로 기록하고 요금제를 등급 순으로 기록한다. 접수값 비교는 이 표현 차이만 정규화한다. 두 예시에서 승인 직전 HTTP 검토값의 키는 `platform.packages` 하나였다. 서버 준비·승인·제출값의 일치는 확인했고, 요금제 외 값을 화면에서 승인 전에 확인할 수 있는지는 별도 검증이 필요하다.

같은 구성에서 접근 철회(KM-T04b), 전체 제출값 대조(KM-T05), 명시적 거절(KM-T06), 계약·격리·민감정보 경계(KM-T10)를 연달아 실행해 4개 모두 통과했다.

```powershell
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/e2e_kmong_scenarios.py KM-T05
```

### R03 서버와 R04 화면 조합 검증

R03 `b8374d4091a68cee99e0563027eba0acd610c501`과 R04 `c3e305694b825e38a9d95294a5b21e7649884b9d`를 시험했다. 분리된 R03 워크트리에 R04 커밋의 `product/lesson-registration/web/`만 덮어쓰고 해당 폴더가 R04 커밋과 일치하는지 Git으로 확인했다. 임시 PostgreSQL 14, Playwright Chromium, 동일 출처 Viewer와 합성 크몽을 사용했다.

| 시험 | 확인한 결과 |
|---|---|
| KM-T01 정상 등록 | 16단계 통과. 접수 1건, 독립 조회로 접수 확인, 다시 읽기로 추가 실행 0건. 심사·공개는 대기 표시. |
| KM-T05 승인 범위 | 온라인 9개·오프라인 10개 서버 준비값, 승인 원본, 합성 접수값이 모두 일치했다. 두 예시 각 접수 1건, 수락 뒤 목표 제외 요청은 409. 화면 요금제 3행의 등급·제목·금액·VAT·회당 시간·회차가 HTTP `review.values`와 일치했다. |
| KM-T06 명시적 거절 | 합성 접수 0건, 결과 `FAILED`. 이력 최상위 `reason_code`와 결과 화면의 `data-reason-code`가 모두 `VALIDATION_FAILED`이며 오류 안내 문구가 표시됐다. |

추가 확인에서 요금제는 서버 준비값으로 표시됐고, 제목 등 서버가 내려주지 않는 항목은 입력값 출처와 경고가 표시됐다. 요금제 설명 3개는 승인 화면에 보이지 않았다. 테이블은 등급·제목·총액·시간과 회차만 표시하며 작업일·수정 횟수·기간 확인 경로가 없었다. 이 조건에서도 동의 후 제출이 가능했다. 따라서 KM-T05의 서버 값 대조와 현재 요금제 행 검증은 통과했고, 전체 승인 표시 요건은 미충족이다. 이번 시험은 R03 교차 검증 기록이며 R04의 직접 IF-01·IF-06 ACK와 R01의 CD-08 판정은 대기 중이다.

재현할 때 R03 기준을 분리된 Git 워크트리에 체크아웃하고 `git restore --source c3e30569 --staged --worktree -- product/lesson-registration/web`로 화면만 적용한다. 제품 디렉터리에서 다음을 실행한다. 브라우저의 `[data-pkgs] tbody tr` 및 `[data-pkg-src="server"]`를 승인 전 GET 업무의 `review.values`와 대조하고, 거절 후 `[data-reason][data-reason-code="VALIDATION_FAILED"]`의 문구와 이력 사유를 확인한다.

```powershell
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/e2e_kmong_first_registration.py
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/e2e_kmong_scenarios.py KM-T05 KM-T06
```

### 서버 미리보기 확대와 승인 화면 대조

R03 `007328df`은 R02가 준비한 값 중 정확한 작업 답변을 확인할 수 있는 제목·설명·카테고리·진행 방식 및 모집 형태·진행 절차·준비 사항을 기존 `PlannedValue`로 제공한다. 요금제를 포함해 7개 검토 행이다. `lesson.delivery`에는 `/platform.delivery`와 `/platform.recruitment` 출처를 모두 기록한다. 크몽 제목은 `lesson.title`과 `/title`로 표현하되 값은 목표의 준비 제목을 사용한다. 출처가 특정되지 않은 준비값은 현재 투영 대상에서 제외한다.

- PostgreSQL `test_r02_adapter.py` 19개 통과. 실제 온라인·오프라인 `WorkView`의 값과 출처가 고정 스키마를 충족했다. 제목·요금제 수정 뒤 이전 검토 기준은 `REVIEW_CHANGED`로 반려됐고, 새 검토값·출처·준비 원본이 승인 기록에 고정됐다.
- R03 `007328dfe2a1caf68cddf153f7332f6a86012b1a`에 R04 PR #93으로 병합된 화면(`c3e30569`, `ab0342b7`의 `web/` 트리와 동일)을 얹었다. 위와 같은 별도 PostgreSQL 14·Chromium·합성 크몽 구성에서 KM-T05 온라인 사례와 오프라인 추가 사례가 통과했다. 승인 전 GET 업무에서 얻은 6개 추가 값과 요금제 3행을 화면의 서버 표시와 비교했다. 브라우저가 보낸 목표 ID·정보 digest·범위 digest·준비 토큰이 같은 응답의 검토 기준과 모두 일치했다. 승인 원본과 합성 접수값은 온라인 9개·오프라인 10개 모두 일치했고 접수는 각 1건이었다.
- R04 화면의 진행 방식 행에 서버 모집 형태가 들어가지만 모집 형태가 입력값 행에도 중복된다. 화면의 요금제 행에는 서버 응답에 있는 요금제 설명 3개·작업일·수정 횟수가 표시되지 않았고, 기존 계약에 없는 기간·지역 공개 범위·대표 이미지 역시 승인 화면에서 확인이 부족하다. 이 상태에서도 합성 제출 요청은 수락됐다. 전 항목의 승인 전 확인과 누락 시 차단 조건은 R04와 확인할 항목이다.
- 같은 조합에서 거절(KM-T06), 접수 응답 유실 후 조회 실패(KM-T07b), 재시작(KM-T09)이 통과했다. 각각 `FAILED`·`VALIDATION_FAILED`/접수 0건, `UNKNOWN`/접수 1건·재제출 없음, `NOT_REACHED`/접수 0건·승인 원본 유지였다. KM-T02b는 제목 규격 대조 중이어서 이번 검증 범위에 포함하지 않았다.

### 승인 전 추가 표시안

R03 협의안이다. `PL01` 신규 등록의 MOCK 프로필에 한정해, 계약으로 표현하기 어려운 값만 같은 `ReviewView`에 읽기 전용으로 제공하는 안을 검토한다. 응답 속성명 `platform_details`는 아래 예시용이다. 출처는 해당 목표의 `prep.prepared`, 기준은 같은 응답의 `basis`와 `latest_basis.profile_ref`다. 별도 수정·승인 원본을 만들 필요 없이 기존 `info_digest`가 준비값 전체를 포함한다. `ReviewView`는 추가 속성을 허용하지 않으므로 응답 스키마·검증기·R04 소비 코드와 미확인 항목의 수락 처리에 영향이 있다. 기존 저장 원본과 실행 Adapter 입력은 유지하는 안이며, 영향 담당자의 확인과 R01 채택이 필요하다.

| 준비값 | 표시 및 대조 방식 |
|---|---|
| `/packages/{i}/period` | `tier`와 `period`를 함께 제공한다. 화면은 `platform.packages[].key`와 짝을 맞춰 각 요금제의 회차 옆에 단위를 표시한다. 예시의 `month`와 4회는 ‘월 4회’다. 비어 있거나 해석할 수 없는 기간은 추가 확인이 필요하다. |
| `/region` | 오프라인에서만 원래 지역·구역 키, 상세주소, `public_scope_confirmed`를 제공한다. 화면에는 선택한 지역·주소와 강사의 **주소 공개 범위 확인**을 표시한다. 이는 외부 사이트에서 주소가 이미 공개됐다는 뜻이 아니다. 온라인 응답에는 지역을 생략한다. |
| `/main_images/{i}` | 준비값과 같은 자산 참조, 용도 `LISTING_MAIN`, 원래 배열 순서, 권리 확인값을 제공한다. 화면은 같은 이미지를 미리 보거나 식별 가능한 상세를 열 수 있어야 한다. 해시 비교는 내부에서 수행한다. 현재 실행용 `read_approved_asset`은 수락 후의 검증된 시도에 묶여 있으므로 승인 화면의 조회 통로로 사용하지 않는다. 소유자 범위에서 같은 이미지임을 확인할 방법은 R04와 협의한다. |

온라인 예시는 R02 I2의 합성 준비값에서 나온 아래 3개 등급과 대표 이미지다. 오프라인 예시는 같은 구조에 합성 주소를 담은 `region`을 추가한다. 두 조각 모두 새 응답 형식을 논의하기 위한 예시다.

```json
{
  "packages": [
    {"key": "STANDARD", "period": "month"},
    {"key": "DELUXE", "period": "month"},
    {"key": "PREMIUM", "period": "month"}
  ],
  "main_images": [
    {"asset_id": "synthetic-image", "role": "LISTING_MAIN", "position": 0, "rights_confirmed": true}
  ]
}
```

```json
{
  "region_key": "mock_region",
  "district_key": "mock_district",
  "detail_address": "합성 연습실",
  "public_scope_confirmed": true
}
```

| 사례 | 기대 결과 및 현재 확인 범위 |
|---|---|
| 온라인·오프라인 정상 | 해당 목표의 준비값과 표시값이 모두 일치할 때 같은 기준으로 승인한다. 준비 모듈에서 예시 원본과 두 모드의 지역 포함 여부를 확인했다. 보완 응답과 새 화면은 미구현이다. |
| 사용자가 필수값을 확인할 수 없음 | 서버에서 승인 요청을 수락하지 않고 화면에는 누락 항목과 재검토 경로를 표시한다. 준비 오류는 기존 `NOT_READY`, 준비가 됐어도 표시 조건이 충족되지 않는 경우는 `NOT_APPROVABLE` 적용을 검토한다. 기존 준비 시험에서 기간 누락, 오프라인 지역 누락, 대표 이미지 0장은 차단됐다. |
| 이미지 권리 미확인 | 승인 전에 차단해야 한다. 독립 PostgreSQL로 `rights_confirmed=false`를 시험한 결과 현재는 준비 `ready/eligible`과 수락을 통과하고 실행 어댑터의 값 검사에서 `rights_unknown`으로 차단됐다. 플랫폼 호출 없이 확인했다. R02 준비 규칙과 R03 승인 처리에서 차단 위치를 협의한다. |
| 기존 검토 후 기간·주소·이미지 변경 | 현재 선택 번호로 이전 승인 기준을 보내면 `REVIEW_CHANGED`를 반환하고 새 검토를 요청한다. 선택 번호 자체가 오래되면 `STALE_REVISION`을 먼저 받는다. 표시값을 고정한 채 준비 원본의 기간·주소·이미지 해시를 각각 바꾸면 기존 `info_digest`가 바뀌는 것을 확인했다. 수락이 끝난 기록은 기존 승인값을 유지한다. |
| 다른 소유자의 업무·이미지 조회 | 업무는 `NOT_FOUND`(HTTP 404)로 처리한다. PostgreSQL에서 다른 소유자의 업무 조회 차단을 확인했다. 승인 전에 사용할 이미지 조회 방식이 정해지면 동일한 격리를 시험한다. |

권리 미확인 차이는 `test_r02_adapter.py`와 동일한 PostgreSQL·R02 조합에서 합성 입력의 `main_images[0].rights_confirmed=false`로 만든다. 준비의 `review.ready`/`eligible`, `accept_work`의 수락 목표, 고정 준비 원본을 대상으로 한 크몽 어댑터 `profile.validate_values`의 `rights_unknown`을 차례로 관측한다.

### R04 사유 문구표 대조

PR #93의 문구 15종을 서버에서 사유를 전달하는 경로와 비교했다. Node에서 R04 `reasonText`를 실행해 전용 문구가 빠진 현재 서버 코드 9개도 원 코드와 일반 안내로 표시되는 것을 확인했다.

| 구분 | R03 확인 결과 |
|---|---|
| 현재 의미에 부합 | `VALIDATION_FAILED`, `PROFILE_CHANGED`, `UNSUPPORTED_TARGET`, `INVALID_REQUEST`, `WORKER_INTERRUPTED`, `EVIDENCE_INSUFFICIENT` |
| 인증·권한 적용 위치 구분 | `AUTH_REQUIRED`, `PERMISSION_DENIED`, `ACCOUNT_MISMATCH`는 실행 전 보류나 다른 경로에서도 발생한다. `ACCESS_REVOKED`는 접근 철회 기록이며, 최종 판정 사유로 항상 전달되는 것은 아니다. KM-T09는 인증 세션 소실 시 사유 코드 없이 `NOT_REACHED`가 될 수 있다. |
| 표현을 넓히거나 불확실성 유지 | `DUPLICATE_RISK`는 중복 위험을 차단한 위치에 따라 이전 시도가 있을 수 있다. `TARGET_AMBIGUOUS`는 기존 초안 외에 계정 내 목표 불일치도 포함한다. `EFFECT_UNKNOWN`은 전송 여부 자체가 불명일 수도 있다. `RUNTIME_ERROR`는 화면 구조와 통신 문제를 모두 포괄할 수 있다. |
| 범위 안내 | `ACTUAL_EXECUTION_HOLD`는 실제 실행 정책의 보류다. 합성 등록 시도의 실패 사유로 다루지 않는다. |
| 전용 문구 미등록 | `OBSERVATION_UNAVAILABLE`, `NOT_OBSERVED`, `REFUSAL_BUT_RECEIPT_SEEN`, `TARGET_NOT_IDENTIFIED`, `SUBMISSION_STATE_DISPUTED`, `VALUE_MISMATCH`, `PROOF_NOT_RECORDED`, `NO_ATTEMPT_RECORD`, `PER_EFFECT_OBSERVATION_REQUIRED`. 조회 실패·근거 부족·값 또는 상태 불일치에서는 접수 성공이나 실패를 단정하지 않고 원 코드를 남긴다. |

### PR #94 승인 거절·재검토 교차 검증

R03 `f30b66be4fd893d93e7e66465d09e0642ab42f89`와 [R04 PR #94](https://github.com/ik-e/chaja-you/pull/94)의 `7c8372cc880004af399048d4bc0d03b11f149759`를 조립했다. R04의 `web/`만 별도 워크트리에 적용했다. 화면 트리는 R04가 보고한 동작 코드 `b55bb49e`와 동일했다. Windows, 임시 PostgreSQL 14, Playwright Chromium, 동일 출처 Viewer와 합성 크몽에서 시험했다.

| 입력과 초기 상태 | 실행 후 관측 |
|---|---|
| 준비된 첫 요금제 금액 180,000원. 승인 전 다른 탭에서 190,000원으로 수정 | 오래된 선택 번호의 승인 요청: HTTP 409 `STALE_REVISION`. 승인·실행 없음. 화면이 190,000원과 변경 안내를 다시 표시하고 동의를 해제했다. |
| 위와 같은 시나리오에서 첫 승인 요청의 선택 번호만 최신으로 맞춤 | HTTP 200 응답의 목표별 결과는 `REVIEW_CHANGED`로 미수락이다. 이전 정보·범위 digest와 준비 토큰은 그대로 보냈다. 승인·실행 없음, 같은 가격 재조회와 동의 해제를 확인했다. |
| 새 금액을 확인하고 다시 동의 | 두 시나리오 모두 새 승인 기준과 승인 기록이 일치하고 `CONFIRMED`, 합성 접수 1건, 접수 금액 190,000원이었다. |
| 합성 크몽 명시적 거부 | R04-F1 통과. 결과 화면에 `VALIDATION_FAILED` 코드와 안내 문구가 표시됐다. |

위 조합에서 KM-T01 정상 등록, KM-T04b 접근 철회, KM-T10 계약·소유자 격리·민감정보 경계를 추가로 실행해 통과했다. KM-T04b는 제출 0건과 다른 소유자 조회 404를 확인했다. 현재 화면이 서버값으로 표시한 항목과 나머지 입력값을 구분하는 단계 확인이며, 대표 이미지·기간 등의 전체 승인 전 표시가 완료된 것은 아니다. IF-01·IF-06의 직접 ACK와 CD-08 판정은 별도다.

재현은 위와 같이 분리된 워크트리에서 R04 커밋의 화면만 적용한 뒤 제품 디렉터리에서 실행한다. `REVIEW_CHANGED` 경로는 R04-F3의 금액 변경 직후 첫 브라우저 승인 요청을 가로채 같은 업무 GET의 최신 `selection_change_no`만 `expected_selection_change_no`에 넣고, 두 digest와 준비 토큰은 바꾸지 않는 방식으로 시험했다. 정상 두 번째 승인 요청은 그대로 통과시켰다.

```powershell
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python web/dev/e2e_review_values_r03.py
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/e2e_kmong_first_registration.py
uv run --locked --python 3.12 --group app --group remote --group verification --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/e2e_kmong_scenarios.py KM-T04b KM-T10
```

### 종료 사유·브라우저 판정 보완 및 ACK 범위

R03 `91f6cb19`에서 강사가 직접 제출을 선택하거나 등록을 포기하고 실행 전 목표를 종료하면, 기존 ACTION 근거를 유지하면서 최종 JUDGMENT의 최상위 `reason_code`에도 각각 `DIRECT_SUBMISSION_CHOSEN`과 `USER_GAVE_UP`를 기록한다. 두 경우 모두 `NOT_REACHED`이며 직접 제출을 **선택한 사실**은 실제 제출을 확인한 근거가 아니다. PostgreSQL `test_agreements.py` 27개가 통과했고 두 종료 사유를 포함한 `HistoryView`도 고정 스키마를 통과했다. R04의 결과 처리 함수가 두 코드를 읽는 것은 Node에서 확인했다. 이 두 코드의 전용 사용자 문구는 R04가 정할 사항이다.

R03 하네스는 최신 화면에서 `data-booted="1"`을 기다린다. KM-T06은 JUDGMENT의 사유와 결과 화면에 보이는 `data-reason-code`가 모두 `VALIDATION_FAILED`인지 확인한다. R03에 포함된 이전 화면과 실행하면 서버는 `FAILED` 및 제출 0건을 기록하지만 화면 코드가 없으므로 GAP이다. `91f6cb19`에 [PR #94의 화면](https://github.com/ik-e/chaja-you/pull/94) `7c8372cc`만 얹은 별도 Windows·임시 PostgreSQL 14·Playwright Chromium 구성에서는 KM-T01·T04b·T06·T10과 R04-F3·F1이 모두 통과했다. 명령은 바로 위 절과 동일하며, 종료 사유 시험은 제품 경로에서 `uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/postgres/test_agreements.py`로 실행한다.

- R04 직접 IF-01 ACK의 대상은 R03 `b8374d40` + R04 `b55bb49e`이며, 화면이 부르는 13개 경로 및 당시 검토값·승인 기준·동의·사유 이력 범위다. IF-06은 이 조합에서 R04 소비자 쪽이 로그인·검증·철회 등을 직접 확인했다. R05 제공자 ACK와 이번 `91f6cb19` + `7c8372cc` 조합의 직접 확인 범위 갱신은 남아 있다. 6개 표시 매핑에 대한 R02의 후속 동의는 확인했으며, 기간·지역·이미지와 승인 차단 조건 합의는 별도다.
- 이미지 권리 확인의 승인 전 차단안은 R02 준비 단계에서 `/main_images`에 `rights_unknown` 차단 이슈를 반환하고, R03은 `NOT_READY`로 수락하지 않는 방식이다. `blocking=true`, `gate=INFORMATION`, `field_path=/main_images`가 현행 `PreparationIssue` 스키마에 맞는 것은 확인했다. `rights_confirmed=false`는 실행 요청 0건, 유효한 이미지로 수정하면 재준비·새 검토 조건이 기대 결과다. R04는 이미지 칸에서 이유를 보여주는 조건을 확인하고, 실행 Adapter의 권리 검증은 마지막 방어로 유지한다. 이 승인 전 차단은 협의안이었고, 아래 절에서 R03 쪽에 적용했다.

### 대표 이미지 권리 미확인의 승인 전 차단 적용

R03 담당 범위인 준비 Adapter와 승인 처리에 차단을 적용했다. 대상은 크몽 첫 등록(`PL01`·`REGISTER`·`kmong.product`)이다.

- **준비** — `R02PreparationAdapter`는 준비값 `main_images` 중 하나라도 `rights_confirmed`가 `true`가 아니면 `{"code":"rights_unknown","field_path":"/main_images","blocking":true,"gate":"INFORMATION"}`를 추가한다. 이에 따라 `review.ready`/`eligible`이 false가 되고 승인 기준(`basis`)을 내려주지 않는다. R02 결과에 `/main_images` 이하의 같은 차단 이슈가 이미 있으면 추가하지 않으므로, 이후 R02가 준비 규칙에서 직접 반환해도 호환된다. `WorkView` 고정 스키마는 통과했다.
- **승인** — `PgWorks`의 수락 판정이 고정된 준비값을 다시 검사한다. 이 변경 전에 `ready`로 저장된 검토라도 권리 미확인이면 `NOT_READY`로 수락하지 않는다.
- **결과** — 권리 미확인 상태에서는 수락 목표 0건, `ACCEPTANCE`·`ATTEMPT` 이력 0건이며, 입력한 준비값은 그대로 유지된다. 확인된 이미지로 다시 답하면 새 검토 기준이 생성되고 수락 1건이 된다. 실행 Adapter의 `rights_unknown` 검사는 마지막 방어로 유지한다.
- **시험** — 제품 경로에서 `uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python tests/modules/app/postgres/test_r02_adapter.py`를 실행해 21개가 통과했다. 새 시험은 `test_unconfirmed_image_rights_block_acceptance_until_reprepared`와 `test_previously_ready_image_with_unconfirmed_rights_cannot_be_accepted`다. `postgres/run_all.py`로 전체 PostgreSQL 20개 모듈, 364개 시험이 모두 통과했다.
- **남은 것** — R04의 이미지 칸 사유 표시와 R02 준비 규칙의 직접 반환 여부는 공유 후 확인한다. 브라우저 재시험은 하지 않았다.

### KM-T02b MOCK 제목 콜론 허용 후 재시험

R01이 12/4 15:43에 이번 모의 시험에 한해 크몽 MOCK 제목 허용 목록에 콜론을 추가하라고 결정했다. R03은 실제 저장·심사 제출 수락이 확인되지 않았다는 이유로 비동의했으며, 이 의견은 기록으로 남긴다. 공통 준비 단계의 제목 규칙은 바꾸지 않았다.

- **변경** — `fixtures/platforms/kmong/mock_kmong.py`의 `TITLE_CHARS`에 `:`만 추가했다. 그 밖의 문자 규칙과 길이 10~30자는 그대로다. KM-T02b는 두 제목을 같은 조건(온라인·60분·같은 자동 입력값)으로 끝까지 실행해, 결과 `CONFIRMED`, 접수 1건, 접수된 제목이 입력값과 같은지 확인하도록 바꿨다.
- **MOCK 결과** — `처음 시작하는 보컬 1:1 레슨`과 `처음 시작하는 보컬 일대일 레슨` 모두 `CONFIRMED`·접수 1건이었고, 접수된 제목이 입력값과 같았다. r05-kmong 단위 시험에 콜론 제목 접수 사례를 추가했고, 허용되지 않는 `!` 제목이 `VALIDATION_FAILED`·접수 0건이 되는 기존 시험도 유지돼 64개가 모두 통과했다(`uv run --locked --python 3.12 python dev.py test r05-kmong`).
- **기존 오류 처리** — 현재 브랜치에 포함된 이전 화면에서는 KM-T02a PASS, KM-T06은 서버 `FAILED`·`VALIDATION_FAILED`·접수 0건이지만 화면 코드가 없어 기존과 같은 GAP이었다. 별도 작업 트리에서 main `9885e586`(PR #94 병합)의 `web/`를 얹었을 때는 KM-T02a·T02b·T06이 모두 PASS였고, KM-T06 화면 코드는 `VALIDATION_FAILED`였다. 명령은 `... python tests/modules/app/e2e_kmong_scenarios.py KM-T02a KM-T02b KM-T06`이다.
- **합격 조건 강화(R01 후속 요청)** — R01 요청에 따라 KM-T02b는 두 제목 각각에 대해 단계별로 판정한다. ① 준비: `review.ready`이고 준비값 제목이 입력값과 같다. ② 인증: 로그인 패널이 확인 상태(`data-login-state=ok`)다. ③ 승인: 고정된 승인 원본(`accepted_inputs[goal].prepared_values.title`)이 입력값과 같다. ④ 모의 제출: 접수 정확히 1건. ⑤ 독립 접수 확인: 해당 목표의 `OBSERVATION` 이력 1건, `readback=confirmed`, 계약 관측값 `SUBMITTED`, `observed_title`과 상품 ID가 접수와 같다. ⑥ 결과 `CONFIRMED`. 승인 제목·접수 제목·조회 제목이 모두 같아야 한다. 이전 화면 조합에서 KM-T02a·T02b PASS, KM-T06은 기존과 같은 화면 코드 GAP이었다. main `9885e586` 화면 조합에서는 3개 모두 PASS였다. 강화 전 판정(결과·접수 건수·입력 제목 비교)은 R01 요청 이전 커밋 `5c8c5ba8`에 있다.
- **실제 플랫폼** — 실제 크몽에서 콜론 제목의 저장·심사 제출 수락 여부는 **미확인**이다. 이 PASS는 MOCK 결과일 뿐 실제 플랫폼 검증이 아니다. 실제 조사 결과에 따라 규칙을 보완한다.

### R04 작업 브랜치의 미리보기 수정 확인

[R04 작업공간 v0.4](https://github.com/ik-e/chaja-you/tree/7c8372cc/docs/members/R04/workspace)에서 보고한 진행 방식·모집 형태 합치기를 별도 환경에서 확인했다. R03 `0a7d719e`에 R04 `7c8372cc`의 `web/`만 적용한 뒤 위 KM-T05 명령으로 검증했다. PR #94의 병합과 별개로 고정 커밋을 사용했다.
시험 중 PR #94가 `9885e586`으로 main에 병합됐다. 시험한 `7c8372cc`의 `web/` 트리와 병합 커밋의 `web/` 트리가 동일한 것을 Git으로 확인했다.

- 온라인과 오프라인에서 브라우저의 서버 검토 행 7개를 승인 전 HTTP `review.values`와 대조했다. 제목·설명 요약·카테고리·진행 방식과 모집 형태·절차·준비 사항이 서버 값과 일치했다. 진행 방식과 모집 형태는 한 행에 표시됐고, 모집 형태의 입력값 행 중복은 사라졌다.
- 입력값 출처로만 표시된 것은 온라인에서 **대표 이미지**, 오프라인에서 **지역·상세주소와 대표 이미지**였다. 요금제 3행은 서버의 등급·제목·총액/VAT·회당 시간·회차와 일치했다. 설명 3개 및 작업일·수정 횟수·기간은 요금제 화면에 보이지 않았다.
- 브라우저가 보낸 목표 ID·정보 digest·범위 digest·준비 토큰이 같은 HTTP 검토 응답과 일치했다. 승인 원본과 합성 접수값은 온라인 9개·오프라인 10개 모두 일치했고 두 사례 각 1건만 접수됐다. 수락 이후 수정 요청은 두 경우 409였다. 이번 근거는 R03 교차 검증이며, 최종 표시 요건과 해당 조합의 IF 확인은 남아 있다.
