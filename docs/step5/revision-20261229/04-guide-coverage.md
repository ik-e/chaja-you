# 강사 가이드 요구 대응표

이 대응표는 고정 강사 가이드 snapshot `940a285075af7695cdb4cdffb02c45c77c851571`의 Step5 세 HTML 가이드에 대해, 검토용 문서에서 각 요구를 어디에 반영했는지와 현재 증거의 한계를 연결한다. 가이드 요구 충족 표시가 기능 검증 완료를 뜻하지는 않는다.

| 문서 / 절 | 필수 내용 대응 위치 | 구현·검증 근거 | 상태/경계 |
|---|---|---|---|
| 기능 설명서 1. UI/UX 명세 | [01 §1](01-web-application-features.md#1-uiux-명세), §6 | acdf frontend routes/UI modules; QA-01~26 | 5개 업무 화면군으로 구성; 실제 URL route 수와 구분 |
| 기능 설명서 2. 스트리밍 구현 결과 | [01 §2](01-web-application-features.md#2-스트리밍-구현-결과) | W03/W04 contracts, QA-20/30; backend/frontend source | LLM token SSE 근거 없음. 업무 상태 갱신·원격 browser viewer와 구분 |
| 기능 설명서 3. 가시화 구현 기록 | [01 §3](01-web-application-features.md#3-가시화-구현-기록) | QA-15~21, QA-30, monitoring config | 만료 오표시 등 결함도 같이 기재 |
| 기능 설명서 4. 배포 · 무중단 · 확장 | [01 §4](01-web-application-features.md#4-배포--무중단--확장), [03 §§1,4](03-deployment-architecture.md) | deploy run + single-cell compose/CDK | actual single-cell deploy only; no zero-downtime or autoscale proof |
| 기능 설명서 5. 배포 · 성능 결과 | [01 §5](01-web-application-features.md#5-배포--성능-결과) | deployment addendum + load README/fixtures | SHA/environment/duration separated; D20_LONG p95 misses target |
| 기능 설명서 6. 사용자 화면 명세 | [01 §6](01-web-application-features.md#6-사용자-화면-명세) | QA case IDs and API mappings | actual capture images not included |
| 기능 설명서 7. 시연 시나리오 | [01 §7](01-web-application-features.md#7-시연-시나리오) | QA-01~16, QA-30 | internal flow and failure demo; external writes not scripted |
| 기능 설명서 8. 화면 캡처 | [01 §8](01-web-application-features.md#8-화면-캡처) | fixed QA results, no publishable screen images | post-final-deploy capture checklist, no fabricated captures |
| 통합 테스트 1. 예외 테스트 결과 | [02 §1](02-integration-test-result.md#1-예외-테스트-결과) | QA-06/08/15/18~23/30; deploy smoke | PASS/FAIL/BLOCKED separated |
| 통합 테스트 2. 결함 조치 및 재검증 | [02 §2](02-integration-test-result.md#2-결함-조치-및-재검증) | QA fixed evidence only | Open rows retained; no unobserved fixes/closures |
| 통합 테스트 3. 연계 증빙 | [02 §3](02-integration-test-result.md#3-연계-증빙), [05](05-implementation-test-trace.md) | API contract, Postman assets, DB tests, frontend tests, CI, actual QA | R02/R03 attribution and full Newman run evidence missing; not invented |
| 통합 테스트 4. E2E 테스트 명세 및 결과 | [02 §4](02-integration-test-result.md#4-e2e-테스트-명세-및-결과) | QA IDs + load evidence | actual UI vs fixture separated; no browser concurrency claim |
| 통합 테스트 5. 결함 관리 | [02 §5](02-integration-test-result.md#5-결함-관리) | issue-level status with current observations | external unknown is not recast as fail/success; no retry |
| 통합 테스트 6. 요약 | [02 §6](02-integration-test-result.md#6-요약) | combined fixed evidence | readiness/coverage limits retained |
| 배포 설계 1. AWS 배포 구성 | [03 §1](03-deployment-architecture.md#1-aws-배포-구성) | CDK cell stacks, runtime compose, CI deploy evidence | static relation + one dev cell, not all paths independently proven |
| 배포 설계 2. 컨테이너 구성 | [03 §2](03-deployment-architecture.md#2-컨테이너-구성) | runtime/monitoring compose, Dockerfiles | dev vs local services differentiated |
| 배포 설계 3. GitHub Actions CI/CD | [03 §3](03-deployment-architecture.md#3-github-actions-cicd) | workflow and runs 52433008908 / 52436818570 | publish/deploy passed; delete/rollback not evidenced |
| 배포 설계 4. 오토스케일링 정책 | [03 §4](03-deployment-architecture.md#4-오토스케일링-정책) | single-cell compose/CDK | scale-up/out/cell-out described as unverified |
| 배포 설계 5. 배포 검증 결과 | [03 §5](03-deployment-architecture.md#5-배포-검증-결과) | actual run and 4-path smoke | authenticated end-to-end, monitoring post-metrics not in smoke |
| 배포 설계 6. 공통 식별자 · 팀별 적용 | [03 §6](03-deployment-architecture.md#6-공통-식별자--팀별-적용) | SHA/release/image/cell IDs | one dev cell evidence only |
| 배포 설계 7. 배포 구성 요소 | [03 §7](03-deployment-architecture.md#7-배포-구성-요소) | code/deployment manifests | active vs configured observability noted |
| 배포 설계 8. 배포 절차 | [03 §8](03-deployment-architecture.md#8-배포-절차) | workflow source and successful runs | rollback/delete not run |
| 배포 설계 9. 장애 및 보안 운영 | [03 §9](03-deployment-architecture.md#9-장애-및-보안-운영) | compose hardening, OIDC, secrets paths, monitoring files | implementation configuration is not equivalent to complete operational drill |

## 세부 평가 기준 대조

### 기능 설명서 평가 관점

| 가이드 세부 기준 | 문서 위치와 현재 반영 | 남은 판단 |
|---|---|---|
| 사용자 경험: 화면을 업무 순서로, 표시 요소/버튼 동작/대기·오류 상태까지 구체화 | [01 §§1,6](01-web-application-features.md)에서 UI-01..05, L/W API 연결과 QA 결과 | 실제 screen capture는 없음. `UI-01` 등은 업무 화면군 ID이며 route 개수 주장이 아님 |
| Streaming: endpoint/transport, event types+fields, first response latency, disconnect/reconnect | [01 §2](01-web-application-features.md#2-스트리밍-구현-결과)에 실제 `GET /works/{work_id}` W04, immediate first call, 1.5–5s/15s polling, 12 consecutive failure pause/manual check와 상태 응답 fields 기재 | LLM token SSE/WebSocket 없음. W04 latency 및 사용자가 보는 첫 상태 시간은 미측정. 재시작 후 복원은 E2E-08 미실행 |
| 정보 전달: agent/work 단계, Tool·근거·시간, 사용자에게 숨기는 내용 | [01 §3](01-web-application-features.md#3-가시화-구현-기록), [05](05-implementation-test-trace.md)에서 status/effect separation | same work ID의 상세 per-stage elapsed/tool artifact가 fixed QA에 없으므로 시간·추론 문장을 만들지 않음 |
| 운영 안정성: 배포 주소·버전, real/mock model, p95/errors/completion, raw result, cost | [01 head/§5](01-web-application-features.md) 및 [05](05-implementation-test-trace.md) | D20_LONG fail 유지. W03 model cost estimate는 별도 `ddffd7...` evidence이며 billed cost/current `acdf...` 비용 아님 |
| 사용자 화면·시연·캡처 ID | UI-01..05, E2E-01..07 및 CAP-UI-01..05 in 01/02/05 | final-deploy capture 미촬영. 실패 화면도 after fix 같은 ID 재촬영해야 함 |

### 통합 테스트 평가 관점

| 가이드 세부 기준 | 문서 위치와 현재 반영 | 남은 판단 |
|---|---|---|
| 실행 시점/배포·local 환경/browser/tool/version/test period | [02 head](02-integration-test-result.md), [05 trace](05-implementation-test-trace.md) | per-case evidence 환경은 표에 분리. source baseline `ddffd7...`, `5bb1dd1...`, deployed `acdf410...` are not interchangeable |
| 재현 가능한 case ID/preconditions/action/observable expected+actual/evidence | [02 §§1,4](02-integration-test-result.md) 및 [05](05-implementation-test-trace.md) | 고정 QA 보고서 원문 links, fixtures/CI run links 일부. 신규 E2E-08/09 are definitions only |
| edge case coverage: auth, input, concurrency, tools, LLM output, guardrails, streaming, cost | [02 §1 exception map](02-integration-test-result.md#1-예외-테스트-결과) | 실제/fixture/미실행을 줄별 분리. SSE edge N/A; restart test pending; guardrail evidence earlier AI baseline |
| defect lifecycle: observed symptom→cause→action/SHA→same case re-run | [02 §§2,5](02-integration-test-result.md) | no fixed post-fix deployment rerun; defects remain Open. severity/owner not assigned without source evidence |
| E2E smoke has screen evidence and failure scenario; summary uses honest denominator | [01 §7](01-web-application-features.md#7-시연-시나리오), [02 §§4,6](02-integration-test-result.md) | E2E-01..07 observed/mapped, E2E-08/09 NOT RUN; do not express one aggregate pass rate |
| same ID joins API/UI/test/defect/evidence | [05 ID table](05-implementation-test-trace.md) | stable screen IDs UI-01..05; QA IDs fixed; new restart IDs E2E-08/09 |

### 배포 아키텍처 평가 관점

| 가이드 세부 기준 | 문서 위치와 현재 반영 | 남은 판단 |
|---|---|---|
| version/environment and `[구현]`/`[설계]` labels | [03 head/§1/§2/§7](03-deployment-architecture.md) labels actual deployed/configured/candidate areas | concrete ECR digest string unavailable; show immutable resolution and source SHA, no fabricated digest |
| request-path diagram, AWS/VPC/external boundary, direction, names, ports, telemetry | [03 §1](03-deployment-architecture.md#1-aws-배포-구성) Mermaid and roles | ports/physical boundary labels beyond fixed evidence are not invented. CDK infra is offline candidate, not provisioned by this CI run |
| why deployment service is appropriate by load/cost/operations | [03 §1 selection rationale](03-deployment-architecture.md#1-aws-배포-구성) | workload facts summarized; actual monthly cost and original architecture decision are absent |
| container image/tag/role/health and secrets | [03 §§2,7](03-deployment-architecture.md) | API/worker digest pinning, health paths, host Caddy distinguished from container. Caddy image publication does not mean runtime container |
| CI/Build/CD trigger/file, run evidence, failure/rollback | [03 §§3,5,8](03-deployment-architecture.md) | one publish and one deploy success evidence. Failed/rollback run not in fixed evidence; code path exists but not recorded as exercised |
| autoscale metrics/threshold/duration/min/max/cooldown/rate/cost | [03 §4](03-deployment-architecture.md#4-오토스케일링-정책) explicitly says no active policy/values | no capacity policy to invent. scale-up/out/cell-out unverified |
| stage transition gates and operator recovery | [03 §§8,9](03-deployment-architecture.md) | release gate and candidate stop path documented; active in-memory work/viewer restart tests absent |
| shared IDs and lifecycle records | [03 §6](03-deployment-architecture.md#6-공통-식별자--팀별-적용), [05](05-implementation-test-trace.md) | UI/API/QA/E2E/DEP/LOAD/AI prefixes glossary aligns across this set |

## 공통 가이드 조건 체크

| 공통 조건 | 반영 위치 | 확인 상태 |
|---|---|---|
| 머리말의 URL/시각/문서버전/source SHA/image tag/environment/기간/status | 01, 02, 03 머리말 | image concrete digest 공개 근거가 없어 미기재로 표시 |
| 5개 주요 페이지 사용자 흐름/API/상태 | 01 §§1,6 | 화면군 및 route 관계 기재; 다섯 개 route로 오해되지 않게 명시 |
| SSE/LLM streaming과 W04·remote viewer 구분 | 01 §2 | 구현 주장을 제한하고 transport 미확인 경계 표시 |
| platform 조회·상세·import·create/update/delete support 및 실검증 구분 | 02 §§1,3~6; 05 | QA별 확인 범위와 외부 effect 분리; CRUD 전면 검증 주장 없음 |
| 외부 게시글형 역변환 제외 | 02 §6; 05 | 제외 범위로 명시 |
| 20VU가 실제 browser 20개가 아님 | 01 §5; 02 §4; 05 | 반복 명시 |
| W04 first/foreground/background/failure behavior | 01 §2; 05 W04 code mapping | source-derived cadence stated; not confused with token stream |
| process-local work/viewer lifecycle and restart gates | 03 §§2,8,9; 02 E2E-08/09 | transient-vs-durable boundary documented; restart cases not run |
| exact API/source/evidence baselines and shared test ID vocabulary | 05 glossary; 06 version consistency checklist | acdf runtime; 5bb1 load; ddffd AI provider test remain separated |
| 실제/합성/미검증 시험 및 코드 SHA 구분 | 02 §§3,4; 05 | 각 증거 행에 분류/환경/SHA |
| 실제 QA 정상·오류·미확인 포함 | 01, 02, 05 | QA-01~31 중 주요 범위, 실패/blocked/unknown을 포함 |
| 캡처에 화면 ID/test ID/release/time, 민감값 차단 | 01 §8; 06 | 증거 없는 이미지는 생성하지 않고 캡처 목록 제공 |
| A/B 통합 후 수치·상태·화면 업데이트 | 06 | 정확한 신규 개발 상태/branch가 fixed evidence에 없어 후속 갱신으로 남김 |
