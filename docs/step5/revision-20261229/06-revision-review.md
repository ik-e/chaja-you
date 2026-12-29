# 개정 검토 메모

## 작성 기준

- Step 4 수정 완료 기준은 corrected commit `0f02caa991bc8913e7eafa768742115012c5e7d3`다. 이 초안은 그 commit을 기준으로 만든 별도 Step 5 review branch의 문서다.
- 강사 가이드 snapshot: `940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/`의 기능 설명서·통합 테스트·배포 아키텍처 작성 가이드.
- 제품 소스 설명 기준: 배포 commit `acdf410cc1db2abccd405c3567b98e41eeef00bd`.
- 시험 evidence 기준: `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/`.
- 이번 산출물은 검토용 Markdown 초안이다. `docs/step5/revision-20261229/`에서 기존 제출 문서를 대체하지 않는다.
- 보완 기준: Step 5 prior review commit `2690634e98dc3f40544049ff0b0d12c57acdea41`; this revision stays on the same Step5-only branch.
- Step 1/2 existing submissions and Step 3/4 confirmed review docs were not changed.

## 작성 결과

| 파일 | 결과 | 핵심 검토 포인트 |
|---|---|---|
| [기능 설명서](01-web-application-features.md) | 가이드 8개 절 순서대로 작성 | five 업무 화면군, 업무 status·API, 토큰 streaming/W04/viewer 구분, 정상·실패 시연, 캡처 예정 목록 |
| [통합 테스트 결과서](02-integration-test-result.md) | 가이드 6개 절 순서대로 작성 | 실제/격리 시험 분리, QA-06 fail, W03/인증 결함 Open, CRUD·실플랫폼 경계 |
| [배포 아키텍처 및 운영 설계서](03-deployment-architecture.md) | 가이드 9개 절 순서대로 작성 | 실제 단일 개발 cell, CI publish/deploy, 자원/보안 경계, autoscale·rollback 미검증 |
| [가이드 요구 대응표](04-guide-coverage.md) | 8·6·9절 전부 연결 | 요구 절 → 초안 절 → 구현/시험 근거 → 제한 상태 |
| [구현·시험 추적표](05-implementation-test-trace.md) | 화면/업무/API/고정 QA 연결 | release/source/evidence SHA, 실제·fixture·미검증 분류와 결과 분모 |
| 이 메모 | 범위/갱신 조건 기록 | 제품 변경 및 최종 승인 전 추가해야 할 항목 |

## 고정 수치와 상태 해석 점검

| 항목 | 문서 반영 | 점검 결과 |
|---|---|---|
| 실제 dev source/release | `acdf410...`, dev URL, actions run IDs | 배포 검증 addendum와 일치 |
| read-only smoke | 4 경로 모두 HTTP 200 | 4/4로 기록, 인증 기능 결과와 분리 |
| 외부 플랫폼 동작 | QA-27 CREATE confirmed, QA-28 price field unobserved, QA-29 blocked, QA-30 update unknown, QA-31 cleanup blocked | 항목별 원본 상태 유지; 외부 full CRUD 성공 주장 없음 |
| public load A | 120/120, p95 860ms at prior release `5bb1dd1` | acdf 배포에 귀속하지 않음 |
| isolated D20 | 60/60 + 480/480 expected, 20 VU | 실제 브라우저 20개라고 하지 않음 |
| isolated D20_LONG | 200/200 + 1600/1600, duplicate 0, ASGI p95 2.202069s | 2s target fail 명시 |
| A/B 진행 수정 | 같은 QA를 다시 수행한 고정 evidence 없음 | Open/재검증 대기; 완료/Closed로 올리지 않음 |
| 캡처 | 공개 가능한 screenshot artifact 확인 안 됨 | 생성하지 않고 CAP-UI-01.. 목록만 기재 |
| W04 status refresh | `work-state.js`, `work-run.js` from `acdf410...` | immediate call; foreground 1.5→5s; hidden 15s; 12 consecutive failures pause + user manual check |
| process-local state | `LiveWork`/API BackgroundTasks and Browser Worker viewer sessions | durable DB rows distinguished from volatile API/worker process state; restart cases remain not run |
| W03 actual model/cost evidence | fixed AI evidence commit folder | 31 actual generations and estimated `$0.018115` at baseline `ddffd7...`; not current dev deploy cost, not billing, external write 0 |
| E2E restart cases | `E2E-08`, `E2E-09` | scenarios added as NOT RUN; product test code not changed or executed |

## 최종 A·B 통합·재배포 후 갱신 체크리스트

다음 근거가 준비될 때만 review copy를 갱신한다.

| 확인 대상 | 추가로 필요한 자료 | 반영 위치 / 판정 조건 |
|---|---|---|
| 실제 시험 조건 | public-safe browser/OS version, automation/manual method, tester role/count, fixture/account preparation and data reset method | 02 head/§1, 05 per-case row; no account credentials or personal details. Only add values supported by run evidence |
| 최종 버전 머리말 | deployed source SHA, release ID, API/worker actual digest tags, AWS region/environment, verification time, workflow run IDs | 01/02/03 머리말·03 §§5/6; 3개 문서가 동일 release를 가리키고 immutable image evidence가 첨부될 때 |
| 화면 캡처 | final deployed UI-01..05; normal and failure/restart status where available; each image name has screen ID, QA/E2E ID, URL, timestamp, SHA | 01 §8 + 02 §4 + 05 trace; include address bar/visible release evidence where safe; redact account, lesson/platform identifiers, cookies/tokens |
| QA-06/08 regression | pre/post source SHA, exact pointer/focus action, browser console/network request count, reload value, collision regression result | 02 §§1/2/5 and 05; close DEF-UI-01 only after same direct-click case passes on final deployed version |
| W03/auth QA | same QA-20/21/23/27..31 IDs and cases; W03 expiration/cancel/429/no-retry/unknown states; CSRF case cause/action/retest | 02 §§1/2/5 and 05; show effect state, DB applied state, independent read separately; no retry for UNKNOWN |
| E2E-08 login-wait restart | synthetic W02 interaction_required setup, which process restarted, viewer websocket disconnect/reconnect trace, W04 before/after payload, result/status query, work admission/effect counts | 02 §4 + 05; add observed result only after isolated test runs. Show durable ID vs volatile lease/viewer state and no duplicate work |
| E2E-09 effect-claim restart | deterministic mock adapter, disposable PostgreSQL fixture and controlled restart point after durable claim; claim/END rows; W04 terminal result; mock effect-call count | 02 §4 + 05; only mark confirmed when same claim persists and no duplicate effect occurs. Never use real platform write |
| CI | offline, publish, deploy run result; for rollback claim, failing release/run + rollback log and observed restored version | 03 §§3/5/8 + 05 DEP IDs; successful run alone supports deploy, not rollback/no-downtime |
| Load test | source + harness SHA, raw requests/summary/resource samples, stage duration/VU/peak concurrent request count, response/error/completion denominator, target/p95 | 01 §5 + 02 §4 + 05 LOAD rows; preserve `D20_LONG` target fail until same criterion is remeasured; 20 VU stays virtual-user fixture unless actual browsers used |
| Deployment environment | public release smoke evidence, CloudFront domain, region, cell, runtime API/worker digest evidence, DB/S3 reference type, monitor/alert snapshot and dates | 03 §§1/2/5/6/7; label configured vs deployed; no secret values; distinguish `acdf410...` old evidence from final deployment |
| Operational recovery/scale | release-gate decision on active work, API/worker restart behavior, W04/viewer restore, current alerts/thresholds, autoscale min/max/cooldown and actual scale test if any | 03 §§4/8/9 and E2E-08/09; no 200-only health inference; absent policy/outcome remains not configured/unverified |
| Platform support & remaining limits | per platform list/detail/import/create/update/delete source capability + date/environment actual evidence, plus explicit unsupported/blocked/missing fields | 02 §§1/3/5/6 + 05 platform table; posted-page reverse import remains excluded; no blanket CRUD support claim |
| AI model and cost | if reusing fixed W03 result: cite `ddffd7...` manifest/model/tokens/cost estimate; if documenting final app usage, provide its own source/environment/provider records and billing qualification | 01 §5, 02 §3, 05 AI-W03-MATRIX; do not transfer old 31 calls or estimate to final deployment |
| Team evidence | source report/run artifact with R02/R03/coordinator attribution, test ID, test date, source SHA, environment, raw result | 02 §3 + 05; only assign owner when original evidence does |
| Newman/DB/frontend outputs | exact command/workflow run ID, source SHA, test count/pass/fail/skip output, environment | 02 §§3/4 + 05; test asset presence is not a result |

## 정적 검토 결과와 남은 한계

- 세 문서에 요청된 8/6/9 절을 정확히 유지했다. 대응표가 모든 절을 파일 내 anchor로 연결한다.
- Mermaid 배포 관계도는 Mermaid CLI 12.2.0으로 임시 SVG 렌더링 성공을 확인했다. 그림은 구성요소의 소스/manifest 관계를 표시하며, 배포 중 모든 network path, failover 및 operator runbook이 시험됐다는 뜻은 아니다.
- evidence URL은 고정 commit을 가리킨다. repo-local source 경로는 배포 SHA와 함께 표기했다.
- QA 결과를 대표 성공률로 합산하지 않았다. 서로 다른 분모/환경/작업 결과를 표별 유지했다.
- fixed evidence에 직접 기재되지 않은 concrete image digest, Newman execution count, owner별 시험 귀속, screenshot, autoscaling/rollback outcome을 만들지 않았다.
- 최신 가이드의 세부 평가 항목을 사용자 경험/정보 전달/운영 안정성, E2E/예외·결함, 구성 문서화/배포 선택 근거로 재대조하고 대응표에 남은 근거 공백을 표시했다. 특히 monthly AWS cost, first W04 latency, 실패/rollback run, final screenshots, process restart E2E는 evidence 부족으로 채점 증거가 아직 없다.

세 제출 문서의 일관성 기준: 문서 버전 `revision-20261229 / 0.2`; 현재 dev release `acdf410cc1db2abccd405c3567b98e41eeef00bd`; AWS URL/region `https://drt2b3ypckvmm.cloudfront.net/` / `ap-northeast-2`; UI IDs `UI-01..UI-05`; actual QA IDs `QA-01..QA-31`; mapped/fixture scenarios `E2E-01..E2E-07`; restart cases `E2E-08/09` NOT RUN; deployment `DEP-01..DEP-03`; load baselines `5bb1dd1...` and harness `75bcdb4...`; AI model evidence baseline `ddffd7...`/31 generations. No single pass-rate denominator spans these different test environments.

## 검토용 변경 경계

이번 산출물은 Step 5 review branch의 문서 6개뿐이다. 제품 코드, 기존 Step 1~4 제출 문서, 공식 제출본 및 main에는 변경을 적용하지 않는다. PDF/PPT/제출은 이 브랜치 결과의 사용자 최종 검토 뒤 별도 요청에서 다룬다.
