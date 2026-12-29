# 구현·시험·증빙 추적표

기준 저장소 `ik-e/chaja-you`. 제품 코드의 조사 기준은 개발 배포 commit `acdf410cc1db2abccd405c3567b98e41eeef00bd`; 고정 시험 묶음은 evidence commit `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11`의 `docs/submissions/evidence-20261229/`다. 코드에 있는 테스트는 테스트 정의 근거이며, 실행 결과로 수치를 제시할 때는 고정 report/run evidence가 있어야 한다.

## 화면·업무·API 추적

| 화면/기능 | 업무 계약·구현 경계 | 실제 QA | fixture/자동 시험 자산 | 확인 판정 |
|---|---|---|---|---|
| UI-01 레슨 목록/초안 | frontend `ui/pages/lessons.js`, lesson API/service + PostgreSQL | QA-01/02/13/14 | backend `tests/r03/test_lesson_api.py`, `test_lesson_api_postgres.py`; Postman runtime smoke assets | 초안 저장/복원/내부 삭제 PASS. 총 테스트 pass 수는 이번 문서에서 주장하지 않음 |
| UI-02 레슨 편집 | `ui/lesson/editor.js`, fields/edit-view; lesson mutation/read | QA-03~08 | frontend unit tests; backend lesson/material tests | media/preview and collision observed; direct click save QA-06 FAIL |
| UI-03 준비/동의 | preparation service; W01 prepare, consent/target scope | QA-05/09~12, QA-25 | `test_preparation.py`, `test_platform_full_form_preview.py`, W01 Postman fixtures | 준비·차단 분기는 관측. 외부 등록 성공 아님 |
| UI-04 작업 진행 | work admission/accept, W02 read, W03 execution, W04 status, browser viewer | QA-15/20/21/27~31 | `test_work_admission.py`, `test_work_concurrency.py`, `test_work_recovery.py`, `test_work_interaction.py`, W03-ready fixture | 접수/업무 상태와 외부 effect는 분리. 만료 UI 결함/unknown 기록 |
| UI-05 계정/플랫폼 | identity/session, platform READ/detail/import, policy/consent | QA-15~26 | `test_identity_api.py`, `test_identity_postgres.py`, `test_session_codec.py`, platform service tests | 일부 실제 플랫폼 흐름 관측. 계정 간 실사용자 격리는 미검증 |
| 배포/운영 | CDK cell stacks, runtime compose, OIDC deploy workflow | deployment evidence runs 52433008908 / 52436818570 | workflow offline tests and compose parse | 단일 dev cell 배포 및 read-only smoke PASS; HA/rollback/autoscale 미검증 |

| 업무 계약 ID | 실제 HTTP method/path (frontend API client) | 사용자 화면 연결 | 시험 연결 |
|---|---|---|---|
| L01/L02/L03 | `POST /lessons`; `GET /lessons`; `GET /lessons/{lesson_id}` | UI-01 목록·새 레슨 및 UI-02 open | QA-01/02/14 |
| L04/L05/L06/L07 | `PUT /lessons/{lesson_id}/draft`; `PUT /lessons/{lesson_id}/latest`; `DELETE /lessons/{lesson_id}`; `DELETE /lessons/{lesson_id}/draft` | UI-02 저장, UI-01 내부 삭제 | QA-06/07/13/14 |
| P01/W01 | `GET /platforms`; `POST /preparations` | UI-03 지원·준비·차단 미리보기 | QA-09~12/25 |
| W02/W03/W04 | `POST /external-targets/observe`; `POST /executions`; `GET /works/{work_id}` | UI-04 조회/실행·상태 | QA-15~21/27~31 |
| W02 cancel | `POST /works/{work_id}/cancel-login` | UI-04 로그인 대기 취소 | QA-15/20. W03 cancellation does not exist in this contract evidence |
| I01/F01 | `POST /imports`; `POST /materials/uploads`; `GET /materials/{file_id}` | UI-01/UI-05 import and UI-02 media | QA-03/04/16/17/24/25 |

| W04 polling property | Code evidence at deploy source | Test asset/result status |
|---|---|---|
| Immediate initial call | [frontend work-state.js](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/frontend/src/core/work-state.js) `watchWork()` calls `check()` before returning; [work-run.js](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/frontend/src/ui/pages/work-run.js) starts it | `frontend/tests/unit/work-state.test.mjs` is present as test source; this task did not execute it |
| Foreground delay 1.5s→5s | `nextDelay(checks,false) = min(5000,1500+(checks-1)*350)` | Source-derived behavior, no new test run |
| Hidden/background delay 15s | `nextDelay(checks,true) = 15000`; visibility is read when scheduling the next timer | Source-derived behavior, no new test run |
| Pause and manual check | `MAX_FAILURES=12`; 12 consecutive non-ok responses pause timer; UI action “지금 상태 확인” calls `watch.check()` | Source-derived behavior. Whether UI resume/reconnect is reliable after process restart is E2E-08, not run |
| Terminal/missing | `ended` and `NOT_FOUND` stop watcher; W04 payload and target progress are assembled from DB records plus current `LiveWork` lease | `work_status.py`, `work-state.test.mjs`; restart behavior not verified here |

업무/transport 상태 memory trace: API [`work_runtime.py`](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/backend/app/services/work_runtime.py) `Services.live_work` owns process-local leases and the live `ViewerGrant`; API [`works.py`](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/backend/app/api/works.py) launches `BackgroundTasks` in the API process. PostgreSQL accepted/claim/END records are durable. Browser Worker [`viewer.py`](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/backend/app/adapters/browser/viewer.py) owns Playwright login viewer sessions in a separate process-local dictionary. [`work_status.py`](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/backend/app/services/work_status.py) requires a current lease for unresolved goals/tasks. API lease, API task, worker page/session and durable operation rows are distinct state layers; a restart case must name which process is restarted.

## 시험 결과 및 고정 출처

| Test/evidence ID | 유형 / 환경 | 근거 SHA | 원본 결과 | 문서 사용 위치 |
|---|---|---|---|---|
| QA-01~05 | 실제 AWS dev UI, 시험 내부 레슨/미디어 | `acdf410...` | 초안 생성/복원/업로드/preview, 50→60분 조건 | 01 §1/6/7; 02 §1/4 |
| QA-06 | 실제 AWS dev UI | `acdf410...` | focus된 numeric input에서 저장 직접 클릭, PUT 없음; blur 후 저장 성공 | 01 §6/7; 02 §1/2 |
| QA-07~14 | 실제 AWS dev UI | `acdf410...` | 저장/준비/충돌/지원 조건/승인 전 UI/내부 삭제 | 01 §§1,6,7; 02 §§1,4 |
| QA-15~20 | 실제 AWS dev UI + 일부 work records | `acdf410...` | 인증/READ/import, 차단, W03 만료 오표시 및 cancel scope | 01/02; defect table |
| QA-21,26 | 실제 worker navigation/READ | `acdf410...` | 기존 D8 HTTP429; 별도 READ 접근 실패/상태 미확정; no retry | 01/02; blocked state |
| QA-22/23 | 실제 AWS dev auth UI | `acdf410...` | logout protected URL, first LOGIN_CSRF_INVALID, retry success; different account untested | 02 §§1,2,4 |
| QA-24/25 | 실제 platform read/import/prepare | `acdf410...` | Kmong partial import; Prompie import/prepare blocked due F10 privacy check | 02 §1/4; 06 update list |
| QA-27 | 실제 외부 CREATE temporary item | `acdf410...` | D8 HTTP200, effect confirmed, list 10→11 | 02 §1/4; not full field parity |
| QA-28 | actual external independent detail read | `acdf410...` | read success, package price field not observed | 02 §1/5 |
| QA-29 | external UPDATE price only | `acdf410...` | `EXTERNAL_SCOPE_UNRESOLVED`, not executed | 02 §1/2/5 |
| QA-30 | actual external UPDATE attempt | `acdf410...` | response lost at image input; effect unknown, no retry | 01/02; failure scenario |
| QA-31 | external cleanup DELETE | `acdf410...` | blocked by unresolved scope following unknown; item retained | 02 §§1,2,5 |
| CI publish | GitHub Actions run 52433008908 | source `acdf410...` | offline + publish_images success | 03 §§3,5 |
| CI deploy | GitHub Actions run 52436818570 | source `acdf410...` | offline + deploy_dev success; completed 2026-12-29 02:58:47 UTC | 01/03 |
| DEP-01 | image publish workflow | source `acdf410...`, run 52433008908 | offline + publish_images success | 03 §§3,5 |
| DEP-02 | runtime/assets deployment workflow | source `acdf410...`, run 52436818570 | offline + deploy_dev success | 03 §§3,5 |
| DEP-03 | read-only release smoke (four paths) | deployed release `acdf410...` | 4/4 HTTP 200; exact release ID | 01/03 |
| E2E-08 | synthetic login wait → API-only restart → W04/viewer reconnect | target deploy baseline `acdf410...`; proposed synthetic environment | NOT RUN; no progress/restore/result/reconnect claim | 02 §4; 06 checklist |
| E2E-09 | synthetic W03 effect claim → API restart → recovery/W04 | target baseline `acdf410...`; proposed deterministic mock + disposable PostgreSQL | NOT RUN; expected no duplicate effect and terminal UNKNOWN are acceptance criteria only | 02 §4; 06 checklist |
| AI-W03-MATRIX | actual-model structured W03 matrix and safety cases | baseline `ddffd7f0be379a2f7935f0e2a38746e406645160`, `gpt-6-luna`; fixed AI evidence folder | matrix 12/12, 9 actual-call cases + 3 pre-call blocks; security block 10/10/error class 9/10; 31 actual provider generations across matrix/service/paired evidence | 01 §5; 02 §§1,3 |
| LOAD-A | public HTTP GET, earlier deployed release | `5bb1dd1b3976d63eaf3fa9a98537bb91c1286eaf` (load report) | 120/120, no errors, p50 579ms / p95 860ms / p99 938ms | 01 §5; not attributed to acdf |
| LOAD-C1/C2 | isolated PostgreSQL + ASGI fixture | application baseline `5bb1dd1b3976d63eaf3fa9a98537bb91c1286eaf`; load harness commit `75bcdb4f6953be90435f662f163a42c6b7079c4b`; report frozen at evidence commit | 5/10 VU configured; actual peak concurrency 1; expected responses complete | 01 §5; not real user/browser workload |
| LOAD-D1/D2/D5/D10/D20 | isolated fixture | application baseline `5bb1dd1b3976d63eaf3fa9a98537bb91c1286eaf`; harness `75bcdb4f6953be90435f662f163a42c6b7079c4b` | 1/2/5/10/20 virtual users; D20 60/60 requests and 480/480 expected responses | 01 §5 |
| LOAD-D20_LONG | isolated fixture, 20 VU, 10 minutes | application baseline `5bb1dd1b3976d63eaf3fa9a98537bb91c1286eaf`; harness `75bcdb4f6953be90435f662f163a42c6b7079c4b`; test release marker shown in fixture is separate | 200/200 requests; 1600/1600 expected responses; duplicate 0; ASGI p95 2,202.069 ms > 2,000ms target; workflow p95 5,350ms | 01 §5; 02 §4/6; fail target |

## API/DB/자동 시험 근거 분류

| 자산 | 경로(배포 source SHA 기준) | 무엇을 뒷받침하는가 | 무엇을 뒷받침하지 않는가 |
|---|---|---|---|
| HTTP/API contract tests | `product/lesson-registration-next/backend/tests/r03/test_http_contract.py`, `test_request_models.py`, `test_ports_contract.py` | request/response shape, boundary contracts | 고정 환경에서 전체 API pass 수를 직접 산출한 결과 |
| Postman/Newman collections | `backend/tests/postman/runtime-*-collection.json` and matching environment JSON | 재실행 가능한 API 요청 시나리오 및 환경 구성 | 파일 존재만으로 Newman 실행 성공/전체 pass count |
| PostgreSQL constraints | `backend/database/schema/`, `test_lesson_api_postgres.py`, `test_identity_postgres.py`, `test_work_expiry_postgres.py` | DB schema/invariant and integration test definitions | 실제 AWS 모든 데이터·장애 상황의 검증 |
| Frontend tests | `frontend/tests/unit/*.test.mjs`, deployment workflow `node --test` | frontend unit test suite wired into offline CI | 실제 browser E2E or authenticated UI regression by itself |
| Actual AWS QA | evidence tree `QA-CLOUD`, `QA-LOGIN`, `QA-OBSERVATIONS` | dated observations and selected server state | all platforms/CRUD/field parity; independent validation of every team report |
| Team R02/R03 and coordinator | evidence tree observations and recorded QA cases | summarized team observations and case-level QA | owner-attributed test IDs not written in the fixed source; we do not assign anonymous rows to a person |

## Platform operation support and evidence boundary

| 플랫폼 | 조회/상세 | 가져오기 | CREATE/UPDATE/DELETE | 이번 고정 QA 판정 |
|---|---|---|---|---|
| 크몽 | 새 목록/상세 조회 일부 확인. QA-28 가격 상세 필드는 미관측 | QA-24 부분 필드 import | QA-27 임시 CREATE confirmed; QA-29 미실행; QA-30 UPDATE unknown; QA-31 DELETE 차단 | 부분 검증; 외부 전체 CRUD 미검증 |
| 프람피 | 사용자 로그인 후 목록/커리큘럼 조회 | QA-25 1/1 import | W01 수정 준비는 F10 privacy/mapping 차단; 외부 write 미검증 | READ/import 일부 확인 |
| 숨고 | QA-16 READ 1건 | 1/1; full field equivalence 미확인 | 외부 write 없음 | 흐름 확인, 전체 동치 미검증 |
| 힙합플레이야 | QA-21/26 접근·조회 실패/불확정; earlier 429 | 미검증 | 이 evidence 범위에서 없음 | BLOCKED/미검증 |
| 뮬 | QA-18 read path not verified | 미검증 | 없음 | BLOCKED; 로그인도 시작 안 함 |
| 힙합LE | QA-19 external access failure | 미검증 | 없음 | BLOCKED; 재로그인 요청 안 함 |

게시글형 페이지의 역변환은 지원 결과로 세지 않고 범위에서 제외한다. UI/API 코드의 기능 가능성과 이 표의 실플랫폼 검증 결과는 다르다.

## 추적 보존 원칙

1. 실제 배포 테스트는 source SHA `acdf410...`와 environment/dev URL을 함께 기록한다.
2. `5bb1dd1` public load와 격리 C/D harness를 acdf의 실제 브라우저 성능으로 합치지 않는다.
3. AI W03 호출 matrix는 AI evidence 영역이며 외부 사이트 write 성공률로 바꾸지 않는다.
4. `confirmed`, `failed`, `not_reached`, `unknown`, DB write 실패 및 UI 표시 상태는 원본 enum/관측에 맞춰 분리한다.
5. 캡처는 화면 ID·QA ID·release SHA·시각을 기록하고 민감정보를 제거한 뒤 추가한다.

## 공통 ID/버전 용어

| 이름 | 의미 | 공통 사용 |
|---|---|---|
| UI-01..UI-05 | 다섯 사용자 업무 화면군 ID | 기능 설명서·통합 E2E·캡처 |
| L01..L07, P01, W01..W04, I01, F01 | 실제 API client의 contract IDs and HTTP routes | UI/API trace |
| QA-01..QA-31 | fixed actual AWS QA observation IDs | observed results; do not renumber or reassign |
| E2E-01..E2E-07 | existing mapped actual/fixture scenarios in this draft | environment and source differ by row; no aggregate pass rate |
| E2E-08/09 | newly specified restart scenarios | both NOT RUN |
| DEP-01/02/03 | image publish / deploy / 4-path read-only smoke | deployed source `acdf410...` |
| LOAD-A / LOAD-C* / LOAD-D* | public GET / isolated PostgreSQL-ASGI fixture workload | app baseline `5bb1dd1...`, harness `75bcdb4...` as applicable; not current release load |
| AI-W03-MATRIX | prior actual provider/model evidence | test baseline `ddffd7...`; separate from deployment `acdf410...` |
| `confirmed` / `unknown` / `not_reached` | external effect state | distinct from HTTP acceptance and DB applied state |
