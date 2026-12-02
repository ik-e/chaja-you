# 개발환경 준비 — 기존 자산 전수 목록 및 재사용 조사 (R01)
2026-12-02 / 조사 1차 / DEV-ASSET-INVENTORY-20261202
**INVENTORY_COMPLETE / TARGETED_CONTENT_REVIEW / NO_ENV_CHANGE / NOT_RUN**
기존 제품 `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`, 통합 설계 후보 `c17e86a284bee63359a9d93ca31f20847675749c`. 최종 설계 및 D05/제품 전환/실행 승인 전 환경 조사만 수행. 운영 문서 전용 `r01/implementation-plan-v03-20261202`에 보존; main, 통합 설계 검토 브랜치, 팀원 브랜치, 제품 코드·lock·CI·TASK 변경 없음.

## 범위 및 원본
[전수 경로/파일 blob 원장](ASSET-INVENTORY-20261202.json): main tree 1208 blobs, truncated=false. 그룹별 경로 분류는 조사 색인으로 내용 승인 아님. 팀원 브랜치 비교는 pinned main 대비 ahead/behind(기능 성과가 아님), 명시 owner tip 및 변경 경로 대조. 실제 개인 로컬/미커밋 자료, 접근하지 않은 외부 공간 및 과거 모든 커밋, 개별 파일 전수 본문/코드 검사·실행은 제외. 주요 문서/시험 근거를 읽어 아래처럼 재사용 후보 분류. 이전 주제 PoC는 필요 시 기술 패턴만 참조, 현재 레슨 제품에 import 금지.
| 경로 그룹 | 파일 수 |
|---|---:|
| operations_root | 23 |
| workflow | 17 |
| other_inventory_only | 451 |
| legacy_design | 120 |
| planning_authority | 87 |
| research_runs | 25 |
| member_record | 241 |
| R03_probes | 41 |
| submission_pg | 12 |
| product | 167 |
| prototype | 5 |
| tools | 19 |

## 브랜치 조사
| 브랜치 | SHA | 앞섬/뒤처짐 | 조치 후보 |
|---|---|---|---|
| r01/product-integration | `93efce5c` | 0/269 | No unique changes; preserve old branch, prepare new shared base. |
| r02/product-preparation | `d9c66040` | 0/290 | Use main preparation and latest R02 review, not old tip. |
| r03/product-app | `972f8266` | 8/125 | 16 changed paths: documentation, probes, no product changes in diff. |
| r03/lesson-draft-api | `d36ef025` | 14/125 | 27 changed paths incl lesson API/store and L1-L8; reported 272 tests; transition OG-D1~4. |
| r04/product-web | `65aed371` | 0/373 | No unique changes; main has UI. |
| r04/product-soomgo | `65aed371` | 0/373 | Same tip as compared r04/product-web; main has Soomgo. |
| r05/product-remote | `cdaf0446` | 9/267 | 17 changed paths runtime/viewer/test; main placeholder. |
| r05/product-kmong | `52fe0409` | 7/267 | 16 changed paths adapter/mock/test; main placeholder. |
| jangsangok | `3761affa` | 11/2 | 3 changed paths R02 latest DB/IF review. |
| choiduna | `98b446cb` | 0/374 | No unique changes relative main. |
| akaraywon | `04a1ab54` | 3/19 | 2 daily records, no new product/browser proof. |
| Imdahyeok | `6b90bcbf` | 67/464 | R05 original PoC and 7 platform research; selectively retain proof/test patterns. No whole merge. |
R04 두 제품 브랜치는 동일 tip이라 같은 비교 결과. 기존 owner branch를 강제 변경/삭제/일괄 병합 금지. 이전 common base, 최신 main, V0.3 후보, 신규 구현 기준선 별도 표기. 독립 snapshot+선별 파일/commit 검증으로 승격.

## 자산별 분류 (KEEP=환경/패턴 재사용, ADAPT=변경·대조 후 승격, ARCHIVE=역사 근거, NEW=준비 필요, HOLD=실행 제한)
| ID | 자산/근거 (main 기준, 별도 ref 명시) | 판정 | 사용·제약 |
|---|---|---|---|
| E01 | product/lesson-registration/pyproject.toml, uv.lock, evidence/physical-ci-20261125.json, contracts/PHYSICAL-BINDING.json | KEEP | Python 3.12, jsonschema 4.25.1, FastAPI 0.128.2, uvicorn 0.48.0, websockets 16.0, Playwright 1.57.0, HTTPX 0.28.1, Chromium 143.0.7499.4 build v1200. Ubuntu 24.04 기술 probe 4/4; ubuntu-latest 당시 26.04 설치 실패. Windows 포함 팀별 재현 필요. 변경 이유 없으면 기존 lock 유지. |
| E02 | 루트 pyproject.toml/uv.lock/.python-version, AGENTS.md, docs/development, product AGENTS.md/WORKSPACE.json/WORK-PACKAGES.md/dev.py | KEEP+ADAPT | 루트는 공통 tooling(pytest/ruff), 제품 런타임 lock 별도. 7개 package·path guard·doctor·smoke·test·check-changes 재사용, 구 pin/권위·새 브랜치/role 범위는 합의 후 변경. |
| E03 | product contracts/ 및 fixtures/shared/·stubs/replay_ports.py·composition/wiring.py·tests/contract | ADAPT | 정확 canonical digest, injection, schema/golden vectors, fixture/replay 보존. 기존 11/24 H1~H9·I1~5와 V0.3 40 route/5 port는 일대일 아님. immutable old pins, new candidate profile 분리; fake 자동 fallback 금지. |
| E04 | R02 preparation/provider.py, openai_extractor.py, deadline.py, reflection.py; tests/modules/preparation/PLAN.md, fixtures/source | ADAPT | 근거 추출/가격·단위/충돌 보존, explicit provider injection, timeout·늦은 결과, parent/leaf cases. PLAN 55 tests 보고; D05 최초 1/5 성공, 4 오류/실패; 44 earlier CI 별개. I2 최신 정확 field/source/clear/partial 계약. Reflection 미채택 후보. |
| E05 | docs/artifacts/runs/RUN-TASK-049-OPENAI-20261125.json, evidence/OPENAI-EXPERIMENT.md | KEEP evidence / HOLD live | 실제 모델 합성 5개씩 3/5 및 4/5, 공통 price_conflict 오류, snapshot·총비용 미확인. 재현/평가 데이터, token/latency 기록만 재사용. 비용·권한 별도 승인, 기본 CI key-free fake. |
| E06 | R03 main app/ 및 tests/modules/app/mock_server.py, runtime-integration-evidence.json | ADAPT | 실제 FastAPI/SQLite+합성 PREP/runtime; HTTP launcher, 201 tests 보고, worker/STORE·runtime/viewer composition·ownership·fence 시험 패턴. 기존 mock-owner header는 시험 전용. |
| E07 | R03 lesson-draft-api d36ef02 / tests/modules/app/PLAN.md, app/lessons.py, L1~L8 | ADAPT | 272 tests 보고, 임시 SQLite/loopback; token/closed draft/target identity/summary 변이 검출. 정확 과거 명령 영수증, 확정/폐기 분리, 필드 근거, 실제 연결, 종료/30일 보존 차이 OG-D1~4/M05 유지. |
| E08 | R03 docs/members/R03/workspace/test/ (README, verification.json, probe scripts, 11/30 OpenAPI/SQLite/trace) | ARCHIVE+ADAPT tests | 크몽 모의 PoC 19 tests, Skyvern 로컬 mock 입력·첨부·영수증 보고. 현재 채택 runtime 아님; 실제 conditional live CLI 절대 활성화하지 않음. 후속 56/57 중첩 가격 시험은 contract 기대 차이 대조, 과거 실패 무시 금지. |
| E09 | R04 main web/·tests/modules/web, evidence/r04-progress-20261125.json, team-integration-checkpoint-20261125.json | ADAPT | HTML/JS·5 구성요소/API client; 9 unit/string tests, 실제 browser E2E 미확인. 후속 보고 URL grant 제거/backoff; synthetic fallback·route/revision·origin·실제 mount 대조. 신규 framework 근거 전 추가하지 않음. |
| E10 | R04 main platforms/soomgo/·fixtures/platforms/soomgo·tests/modules/soomgo | ADAPT | 6 독립 tests 당시 기록. actual persisted mock state/independent readback, target identity/permit/unknown 보완 후 사용; 실제 숨고 활성화 금지. |
| E11 | R05 Imdahyeok 6b90bcb / docs/members/R05/workspace/remote-browser-poc/README.md·DESIGN.md·evidence/results.json | ARCHIVE+ADAPT tests | 원격 화면/직접 로그인/동일 세션/뷰어 분리/입력 격리/TTL/비밀 비노출 PoC, 11개 시험 보고. 초기 Linux Python3.13/Chrome153, Docker daemon 불가로 Docker 미검증. 과거 cancel/login-only auto-start와 URL token·screen 증거 규칙은 현재 정책으로 재사용 불가. |
| E12 | R05 cdaf044 / remote/ 및 tests/modules/remote, 52fe040 / kmong/ 및 fixture/tests | ADAPT | 독립 owner 코드 main 미반영. R05 이전 고정 조합 CI 30/37, actual Chromium + mock, HTTP/UI 전체 아님. 현재 tip 재실행 필요. I3/I4 generation/READ-only/permit/cleanup/independent evidence 및 실제 security gate. |
| E13 | HRESP-20261126-02_submission-and-postgresql-direction.md, .github/workflows/submission-postgres-check.yml, docs/step2/submission-v1/check_postgres.sh | KEEP pattern + NEW | 사용자 승인 목표는 PostgreSQL, 기존 SQLite는 독립 모의/이력. PG16 제출용 CI는 이전 스키마 초기화·이관·FK 검사 패턴; 최신 native-schema-v03.sql 실행 증거가 아님. PG 버전/driver/container/OS 실제 기술 probe 및 역할/lock/rollback/load 필요. |
| E14 | evidence/product_gate.py, PRODUCT-GATE.md, INTEGRATION-INTAKE.md, product-gate-readiness/preflight records; lesson-product-bootstrap/lesson-physical-probe/lesson-r05-snapshot/combination workflows | ADAPT | 기존 22 gate는 당시 0/22 전체 case 등록, supporting only. 합성/mock/actual 구분, isolated tests와 exact pinned owner tree·artifact 재현 패턴. V0.3 수용 사례 매핑, official validator 158 cases 및 PG smoke 신규 연결. |
| E15 | .gitignore, product/.gitignore, contracts/SESSION-SECURITY.md, .env.example (path only) | KEEP+ADAPT | mock-only, loopback, temp DB/log/profile/secret 제외, Viewer 메모리 grant/same-origin, session block vs disposal. .env.example 실제 내용·개인 환경 확인 필요. 운영 인증/egress/격리와 실제 세션 보안은 HOLD. |
| E16 | prototype/lesson-registration/README.md, test-harness/CONTRACT.md, 5 prototype docs | ARCHIVE | 이미 보존용 공간으로 지정. 테스트 목적/재현 패턴만 제품으로 선별. |
| E17 | latest design c17e86a, R02 jangsangok 3761aff, R03 d36ef02, R04 04a1ab5, R05 platform research | ADAPT | 고정 V0.3 아직 팀 ACK·공식 validator 미완. 기존 구현과 새 후보 혼합 금지. R02 39 Python PASS는 이전 SHA, 수정본 158 집중 JS 기록. R04 최신 daily는 검증 근거 아님. |
| E18 | 로컬 PostgreSQL·계정별 DB/port/temp, 공통 새 mock contract, role setup, Windows/Linux, offline test, CI | NEW | PG schema init/tear down/reset, restricted writer, driver 선택, V0.3 fixture/stub/profile와 회귀, boot/doctor/health checks, secret-free model, log/incident trace, version inventory. 실제 환경 준비와 승격 별도. |

## 우선 결함·운영 주의
1. 현재 WORKSPACE pin/AGENTS/README/CI는 구 설계 기준. 최신 검토 후보를 기존 승인 계약과 혼합하지 않도록 dual baseline manifest(기존 승인/새 준비 후보) 마련. 최종 설계 확정 후 권위·fixture·검사를 같이 전환.
2. 기존 TASK-048~054 JSON 일부는 진행 중으로 표시하지만 11/26 HRESP는 보류 유지라고 명시. 현재 배정/Phase와 동기화 전 옛 TASK 자동 활성화 금지.
3. R03/R05 고유 코드 별도 snapshot; 전체 branch merge/reset 금지. 새로운 통합 후보는 승인 후 재현 가능한 exact cherry-pick/선별 경로+diff/시험, 원본 유지.
4. R02 12/06~12/22 부재 대비 인계 권장(사용자 일정 맥락, 실제 가용 확인 별도). 준비 계약/fixture/오류/실험 재현 우선.
5. PostgreSQL 신규 환경은 synthetic-only; SQLite 코드 전환이나 schema 확정 완료를 주장하지 않음. 9/97 DDL의 실제 PG 실행, 역할별 OS·Docker 설치, fresh checkout 및 팀원별 테스트는 아직 NOT_RUN.
6. ACTUAL/MOCK, 원격 계정/Viewer secret, 유료 모델/외부 실행은 승인 없이는 비활성. 과거 PoC의 login-only auto start, 사용자 cancel, 실제 CLI, screenshot을 최신 정책으로 복사 금지.

## 다음 작업 후보 (아직 실행/승인 아님)
A) 기술 스택 유지·추가 결정표 및 dependency lock 증거. B) PG 기술 probe와 개발용 DB 초기화·격리. C) 역할별 준비 스크립트/doctor·offline mock provider·fixture, CI 고정 OS. D) 구 계약→V0.3 매핑과 기존 코드 선별 검토(최종 승인 별도). E) 새 공통 개발 기준선의 clean checkout 및 owner별 재현 확인. F) 승인 후 팀별 구현 배정 및 동일 후보 수용 시험.
이 조사에서는 실제 설치/CI/test/유료 모델/외부 로그인 실행하지 않았고 기존 코드 수정 없음. 확인한 경로 원장과 주요 문서의 과거 검증 결과만 사용. 모든 코드의 동작 재사용 적합성은 다음 단계.
