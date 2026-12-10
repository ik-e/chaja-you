# TASK-048 · R01 공통 설계·통합 작업 계획 및 검토

기준: [현재 TASK](../../../docs/artifacts/tasks/TASK-048.json), [Phase](../../../docs/human/phase-intents/PHASE-20261125-01.md), [논리 계약](../../../docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json), [현재 배정](../WORKSPACE.json). 2026-11-25. R01만 공통 경계·통합; 팀원 구현/실서비스 실행 금지.

## 순서와 완료 조건

| 단계 | 산출물 | 상태/판정 기준 |
| --- | --- | --- |
| 1. 정합성 | 전용 설계 JSON 라우팅, 채택/고정 원본 일치, 기존 문서 재생성 | 재생성/검증 CI 통과; 과거 원본 보존 |
| 2. 코드 경계 | [binding](../contracts/IMPLEMENTATION-BINDING.json), [Python Protocol](../contracts/interfaces.py), [viewer](../contracts/viewer.d.ts) | R01 방향 승인; 초기 공유 계약, 담당자 세부 확인 |
| 3. 공통 검증 | [표준 스키마 검사](../contracts/validation.py), [시험](../tests/contract/standard_schema/test_contracts.py) | Python 3.12 CI 10/10·72 payload 통과; replay/결함 주입만 |
| 4. 조립 구조 | [wiring](../src/lesson_registration/composition/wiring.py), [replay provider](../stubs/replay_ports.py) | 기본 명시 주입 및 synthetic wiring 시험 통과; 실제 연결은 팀원 결과 뒤 |
| 5. 실행 환경 | 공통 dependency lock, provider/launch config, 격리·오류 처리 | 선택 근거와 공수 확인 후 R01 결정 |
| 6. 점진 통합 | R03 app + I2/I3/I4 fake → 실제 provider → 크몽 → 숨고 | 같은 후보 버전의 실제 관측; 22개 수용 시험은 별도 |
| 7. 수용 | 공통 V1 gate의 전체 22개 ID | T5-08 실제 모델 포함. 실행 전 not_run, 실패/누락 구분 |

## 승인된 방향과 담당자 추가 검토

[사용자 승인](../../../docs/human/responses/HRESP-20261125-02_common-implementation-binding.md) · [검증 실행](https://github.com/ik-e/chaja-you/actions/runs/45527624382)

| ID | 권장 | 대안/판단 근거 | 남은 검토 |
| --- | --- | --- | --- |
| IB-01 | Python 3.12 동기 호출 Protocol, async/IPC bridge 내부 위임 | 기존 bootstrap 및 5개 포트; 서비스마다 RPC 강제하지 않음 | R02/R03/R05 호출 서명/worker 실행 방식 |
| IB-02 | 표준 JSON Schema 엔진, 원본 schema 유지 | 자체 checker·새 타입 정본의 드리프트 방지 | 제품 lock 반영 완료; 공통 서버 SchemaCatalog 재사용 기본, 실제 provider 연동 확인 |
| IB-03 | CO/Gateway store 권한 분리, Adapter에는 bound gateway | raw driver/store 노출은 계약 위반 위험 | R03/R05 트랜잭션/lease/operation manifest/target/digest |
| IB-04 | framework-neutral viewer contract | UI의 runtime 기술 결합 최소화 | R04/R05 transport·grant TTL/origin·owner 결합 |
| IB-05 | composition provider 명시 주입 | 완전한 가짜 app 작성하지 않음 | 실제 provider factory/공통 실행 명령 |

결정별 근거·선행 CS·대안·재검토 조건은 [구조화 결정](../contracts/IMPLEMENTATION-BINDING.json)에 기록. 초기 공통 인터페이스를 전달하고 정확한 통합 커밋과 채택 상태를 명시한다. 국소 구현은 담당자 자율. 기존 TASK, 논리 정본, 제품 범위 변경 없음.

## 실행

```sh
cd product/lesson-registration
uv run --locked --python 3.12 python dev.py doctor
uv run --locked --python 3.12 python dev.py test all
PYTHONPATH=.:src uv run --no-project --python 3.12 --with jsonschema==4.25.1 python -m unittest discover -s tests/contract/standard_schema -v
```

마지막 명령은 표준 스키마 도구의 독립 검증용이다(직접 버전 고정, 전이 의존성 전체 lock 미고정). 초기 공통 제품 pyproject/uv.lock은 후속 물리 CI를 근거로 반영(아래 갱신 기록). 명령은 POSIX runner 기준. Windows에서는 PYTHONPATH에 제품 root와 src를 설정하고 동일 명령 실행. 모든 replay 값·digest는 합성 예시이며 실제 인증, 원격 권한, 입출력 출처 또는 product proof가 아니다.

## 구현자가 반환할 공통 검토 사항

- R02: I2 실제 모델 호출의 동기 bridge/timeout 및 불확실성 표현; 인계.
- R03: registry/profile 조회, store accept/admit/observe/fence/finalize 원자 책임, HTTP launch/provider factory.
- R04: UI H1~H9 및 viewer mount, 숨고 adapter operation 등록.
- R05: runtime/adapter 분리, registry manifest/target/digest/lease, viewer transport와 크몽 작업량.
- R01: 공유 스택/락, 공통 물리 경계 확정 및 실제 provider 연결. 구체적 기술 선택은 각 담당자 근거 우선.

## 2026-11-25 공통 물리 방향 및 팀 공유

[승인](../../../docs/human/responses/HRESP-20261125-03_common-physical-direction.md) · [PD-01~08](../contracts/PHYSICAL-BINDING.json) · [잠정 WBS](../../../docs/artifacts/planning/lesson-registration-20261123/wbs-v0.6-candidate.json).

1. PD 방향 및 R05 수신/공수 기록을 현행 인덱스에 연결.
2. [독립 후보 환경](physical-env/pyproject.toml)과 [기술 probe](probe_physical.py)에서 Python 3.12 lock, ASGI HTTP/WS, thread bridge, SQLite 경쟁, schema, Chromium loopback/CDP 검증. 통과한 후보의 정확한 lock을 제품 경로에 반영하고 별도 회귀 검증.
3. R03/R05 STORE, R04/R05 operation manifest, R03/R04/R05 viewer, R02/R03 I2, 각 owner factory/config 및 서버 canonical digest golden vector를 기존 계약 기준으로 합의. 독립 구현은 대기하지 않는다.
4. 승인 lock/기술 probe 반영 후 공통 테스트·CI 회귀, 기준선 SHA와 README 절차 공유. 팀원 PLAN/가용성 취합 후 WBS 확정.
5. 실제 provider 도착 순서로 연결; 합성/기술 probe와 22개 제품 시험 분리.

R05: 053·054 수신 및 7근무일 추정, 11/27 인터페이스 협의 후보, 12/3 통합 후보. runtime 계약 우선. 실제 PLAN/착수 여부 미확인.

첫 후보 CI: [45534634454](https://github.com/ik-e/chaja-you/actions/runs/45534634454)에서 Python 3.12 의존성 해석/설치 통과, Ubuntu 26.04의 Chromium 미지원으로 브라우저 설치 실패·기술 probe 미실행. 지원 runner Ubuntu 24.04를 지정하여 재검증한다. 이전 로컬 관측 서술은 재현 근거 미확보로 검증에 사용하지 않는다.

담당자 공통 세부 합의는 [INTERFACE-REVIEW](../contracts/INTERFACE-REVIEW.md)를 사용한다. 서버 canonical byte primitive와 golden vectors/negative test 추가; 실제 digest 대상 선택·slot·profile readback과 팀원 동의는 별도. 독립 검증 명령: `uv run --locked --python 3.12 python dev.py test common`.

후속 검증: [물리 CI](https://github.com/ik-e/chaja-you/actions/runs/45534844447) 성공 (Python 3.12.3, 26 packages, Chromium build v1200, 4/4 기술 probe). [근거](physical-ci-20261125.json). 성공 로그의 정확한 lock과 동일 dependency spec을 제품 pyproject.toml/uv.lock에 반영. Linux 기술 검증과 owner 환경/실제 제품 안전 검증은 별도. 이전 후보 환경은 이력이며 제품 실행은 제품 lock 사용. 제품 lock 표준 스키마 검사는 `uv run --locked --python 3.12 python -m unittest discover -s tests/contract/standard_schema -v` (제품 root와 src를 PYTHONPATH에 추가). 실제 제품 22개 미실행.

R03 PLAN 확인: [고정 snapshot](https://github.com/ik-e/chaja-you/blob/e29fb6939f1ec49d9b4a89fbe2874bb6331498cf/product/lesson-registration/tests/modules/app/PLAN.md), 11인일 추정/12월 8일 일정 위험. [공통 접점 및 기존 계약 정합성 피드백](../contracts/INTERFACE-REVIEW.md#r03-plan-검토-2026-11-25), WBS 후보에 반영. R02/R04 PLAN 및 R05 실제 PLAN은 확인되지 않았으므로 일정 확정 금지.

R03 후속: [R01 결정](../../../docs/human/responses/HRESP-20261125-04_r03-app-followup.md) · [진행 근거](r03-progress-20261125.json) · [공동 반환 기준](../contracts/INTERFACE-REVIEW.md#r03-진행-보고-후속-2026-11-25). S8 착수 가능, 회귀 미확인. R03/R05 digest·operation·STORE/lease 예제 합의 → R01 공통 fixture 계산값 및 실패 벡터 갱신 → 통합 회귀. Viewer/I2/factory는 담당자 반환 후 결정. 잔여 공수·전체 PLAN/가용성 확인 후 WBS 확정, 추가 TASK 자동 배정 없음.

## D01~D06 세부 방향 및 보안 후보

[승인](../../../docs/human/responses/HRESP-20261125-05_common-detail-direction.md) · [후보](../contracts/DETAIL-CANDIDATE.json) · [인증 세션 보안](../contracts/SESSION-SECURITY.md). 기존 R03/R05 협의 대기 대신 R01이 reference와 실패 시험을 먼저 제공. 명령: `uv run --locked --python 3.12 python -m unittest discover -s tests/contract -p test_detail_candidate.py -v` (PYTHONPATH=.:src), 제품 lock의 all-groups 환경에서 `python evidence/probe_physical.py`. 실행 결과는 정확한 commit CI로 확인; 이전 채팅 13/13은 재현 근거 부재로 검증값 사용 금지. 기존 replay sentinel 유지, 계산값은 후보 test에서 실제 생성. 독립 모델·loopback probe와 실제 제품 22개/운영 보안은 분리. 담당자 차이 확인 후 현행 interfaces.py·manifest/slot/fixture 변경 여부를 확정.

후속: [공동 개발 기준](../contracts/CURRENT-BASELINE.md) 및 [R01 전달](../../../docs/human/responses/HRESP-20261125-08_common-baseline-release.md). 81ade0f 후보의 4개 CI 통과; R04 추가 구현이 반영된 최신 main과 함께 다시 검증. 실제 owner conformance 및 22개 gate 미확인. [OpenAI 실험 환경](OPENAI-EXPERIMENT.md)은 기관 Member 접근/예산/정책 확인 전 실제 호출 금지.

## 11/25 팀 후속 및 점진 통합 준비

[팀 고정 검토](team-checkpoint-20261125.json) · [제품 gate 실행 체계](PRODUCT-GATE.md). R02 실험 설계/수행 자율, R01 검토만; 실제 모델 오류 및 후속 비용 계획 확인. R03 합성 API 실행기 main 반영, R04 실제 UI/숨고 결과 검토 및 WBS 갱신, R05 고정 CI 15/32 통과. `evidence/product_gate.py`는 22 gate pin과 결과를 구분하고 합성 HTTP/CLI preflight를 수행한다. 완전한 gate case는 아직 0개. 관련 provider/보안/상태가 실제 연결된 이후 검증 case를 등록. 기본 CI에 실제 모델/플랫폼 호출 없음. R02/R04 잔여 공수, R05 갱신 공수·가용성 확인 전 일정 확정 금지.

## 11/25 최신 통합 인수

[팀 최신 체크포인트](team-integration-checkpoint-20261125.json) · [통합 인수 기준](INTEGRATION-INTAKE.md) · [22개 준비 목록](product-gate-readiness-20261125.json). Runtime 30/30·크몽 37/37 동일 고정 조합 독립 CI 통과(skip 0), 전체 제품 0/22. R03 실제 조립, R01 독립 검증·공통 변경 검토·수용 시험 등록 및 판정. R02 실제 실험 설계/비용 검토, R04 실제 UI/숨고 동작 보완. 모든 잔여 공수/가용성 갱신과 공식 제출 확인은 별도.

## 12/3 잠정 통합 대상 및 실행환경 (TASK-058)

현행 승인: [R01 잠정 적용 지시](../../../docs/human/responses/HRESP-20261203-05_provisional-integration-baseline.md), [G-KM-01/CD/KM-T 작업 지시](../../../docs/human/responses/HRESP-20261203-03_kmong-first-registration-work-order.md), [입출력 검증 보완](../../../docs/human/responses/HRESP-20261203-04_io-clarification-and-verification.md). 아래는 **현재 작업에 적용하는 준비 기준**이며 앞의 11/25 계획은 재현/역사 근거다. DEV-BASELINE 및 ENV-01~03, RB-03 d81081486b7f14b277c367d5b1fdac882022b247 유지. R01 승인 잠정 기준이며 직접 IF ACK 및 실제 시험 없이 연결 완료를 주장하지 않는다.

### 코드 조합과 인수

기준 main 관측 `35bc2e767041bc782825bf1a01f76bed850552dd` (12/3). 기존 `r01/product-integration`은 관측 시 main 대비 독자 커밋 0, 384개 뒤처짐. 안전한 fast-forward 계열로 재사용한다. 아래 SHA는 **발견된 후보/비교 근거이지 인수 확정이 아니다**. 이후 owner가 직접 전달한 정확한 SHA를 기존 PLAN/실행 근거에 기록하고 변경 경로·공유 의존성·IF revision·시험을 대조한다. owner별 코드 전체/과거 기획 변경을 무조건 병합하지 않는다.

| 영역 | 관측 기준 | 현재 적용/남은 확인 |
| --- | --- | --- |
| R02 PREP | [PR #79](https://github.com/ik-e/chaja-you/pull/79), `46c731a7d07d81472e3d1bed3fbd9dcec35c50b4` | 현행 준비 코드와 필드 오류 수정 후보. 62건 통과는 owner 보고. IF-03/07 및 동일 크몽 profile/fixture 확인 전 연결 확정 금지. |
| R03 API/Store | main `35bc2e7`, [DEPLOY-PG](../tests/modules/app/DEPLOY-PG.md) | 기존 PostgreSQL 실제 서버/DDL 도구/worker 재사용. 기존 `r03/product-app` HEAD 972f826은 코드 인수 확정으로 간주하지 않는다. |
| R04 UI | main `35bc2e7`의 `web/` | 기존 UI 재사용; RB-03 신규 API/owner/오류 표시 및 Viewer 계약 연결은 R04 확인. 관측된 `r04/product-web`은 main 조상; 현재 작업 중인 코드 인계 별도. |
| R05 Runtime | [원격 후보](https://github.com/ik-e/chaja-you/tree/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote) | 실제 remote 파일은 해당 후보, main은 초기 경로. R05 최신 인계 및 IF-05/06/08 확인. |
| R05 크몽 | [크몽 후보](https://github.com/ik-e/chaja-you/tree/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/src/lesson_registration/platforms/kmong) | 실제 adapter+합성 사이트 후보; main은 초기 경로. R05 최신 인계 및 IF-04/05/08 확인. |
| R01 | `composition/`, `fixtures/shared/`, `tests/integration/`, 공통 환경 및 기존 PLAN | 공통 조립·시험·판정만. 다른 owner 내부 구현/DDL은 위임된 책임 유지. |

### 잠정 환경과 연결 구조

- 로컬 통합 우선: Python 3.12, 기존 uv/uv.lock 및 app/remote/verification 그룹, FastAPI/Uvicorn, Playwright 1.57.0/Chromium 재사용. Ubuntu 24.04는 기존 Linux 검증 후보; R03의 Windows 11 등 담당자 로컬 OS를 강제 교체하지 않는다.
- PG 14.24 + psycopg[binary] 3.2.10은 R02/R03 보고 조합을 오늘 재현 후보로 사용. 공통 lock에는 아직 psycopg 없음. 실제 의존성/DDL 인계 확인 후 R01이 pyproject.toml/uv.lock을 함께 갱신·검증한다. 이 문서만으로 lock 변경 또는 운영 PG 버전 확정 아님.
- R03 `pg_admin` 빈 DB 적용/check, `pg_serve.build_services/build_app`, 기존 worker를 활용. `pg_serve` 기본 실행은 내부 MOCK 포트 사용이므로 독립 시험에만 인정. `composition/wiring.py` 기존 공통 경계는 이전 계약용이며 RB-03 호환 확인 후 재사용할 부분만 사용. 실제 통합 entry는 명시 registry, 실제 preparer/runtime/executor 및 승인된 판정 구현을 연결하고 누락·오류에 synthetic-success fallback 금지. 합성 모델 응답 및 R05 크몽 합성 사이트만 외부 대역으로 허용한다. 내부 대역이 남으면 L1/L2 또는 부분 연결.
- 현재 `pg_serve`는 loopback 전용, `X-Mock-Owner`는 합성 UUID, `ws="none"`. 그대로 실제 인증/Viewer 또는 원격 공개 진입점이 되지 않는다. R03/R04/R05의 합의된 RB-03 route/Viewer transport에 따라 같은 origin의 로컬 진입점을 구성. exact origin·source·owner·generation·expiry 검증, grant URL/log/storage 노출 금지, 접근 철회/화면 닫기/정리 분리. 기존 UI의 허용 origin 예외(문자열 null/빈 값 등)는 실제 연동 시 정확 origin 요구와 대조하며 R04가 수정 필요성을 판단한다. 서버 바인딩 제한을 약화해 해결하지 않는다.
- 설정: `LR_ENVIRONMENT=mock`, `LR_BIND=127.0.0.1`, `LR_DATABASE_URL`은 시험 전용 환경 변수, `LR_PORT`는 충돌 없는 값, worker 주기는 R03 설정. 동일 origin 프록시/정적 UI/WS 경로의 실제 포트는 각 owner 실행 사실 확인 후 고정. 실자격증명·개인자료·운영 DB·실플랫폼 경로 사용 금지. 공유 시험에는 격리된 DB/자료/브라우저 프로필·세션 및 명시 종료/초기화만 사용. 원래 `dev.py serve api`는 replay 서버라 L3 진입점이 아니다.
- 공통 fixture: R02/R05의 동일 synthetic profile revision, 동일 레슨·이미지·승인 입력 및 기대 접수/실패/응답 유실을 고정. 시간 규격 30~540분/15분 간격은 협의 제안으로 유지; 기존 mock 값과 신규 규격을 섞지 않고 합의된 범위/근거로 필요한 변경만 적용. 프로필 전체의 실플랫폼 최신성 또는 단일/다중 패키지 동등성 미확인.

### 실행 및 검증 순서

1. R01 통합 브랜치 최신 main 기준 준비. owner별 인수 SHA·적용 기준·실행 명령·변경 범위와 기존 직접 ACK 확인. 합의된 부분만 점진 조립. 미합의/미인수는 stub 독립 시험으로 표시하며 HOLD.
2. 공통 의존성 재현, PG 빈 시험 DB에 R02 관리 DDL 적용 및 pg_admin check/healthz, 시험 DB·자료 reset/종료 확인. 실제 공통 lock/DDL은 합의 및 시험 후 갱신.
3. R02–R03 실제 PREP/HTTP/DB 연결, 오류·원본 보존. R03–R05 실제 Runtime/Adapter 및 허가/실행/독립 readback/정리 연결. R04 UI·Viewer actual interface 연결. 준비된 접점부터 병행.
4. 동일 코드·fixture·환경에서 KM-T01 정상 전체 흐름 확인 후 KM-T02~10 실행(기존 순서 자율). CD-02/05/07의 실제 출력·후상태·근거·불변조건을 검증. 미충족 verdict는 FAIL/BLOCKED/NOT_RUN, owner/영향/다음 행동 및 재현 근거를 남긴다. L3는 실제 내부 모듈 전부, CD-01~08 및 관련 직접 ACK 충족·필수 시험 PASS·R01 판정 시만 인정. 기존 SQLite 경합 간헐 실패는 영향 확인 후 판정하며, 기존 검사·독립 회귀·합성 103/103과 실제 PG 통합을 분리.
5. 로컬 연결 성공 후 Docker 이미지/Compose를 재현 시험; 강사 SSH VM은 환경/권한/격리 확인 후, AWS는 기존 별도 배포 승인 후 검증. 운영 인증·TLS·실제 플랫폼 허용·비용/리소스는 이번 잠정 기준의 확정 사항이 아니다.

### 피드백과 결과 기록

기존 [INTENT-GOV-002](../../../docs/human/INTENT.md#intent-gov-002--근거-기반-피드백-판단-및-선택적-반영)에 따라 실제 코드/합의/재현 결과가 이 기준과 다르면 관련 owner 및 영향 소비자와 조정하고 필요한 변경만 기존 PLAN/실행 기록/공통 lock에 반영한다. 제안 수신과 채택·검증·병합은 별도. 기존 담당자 PLAN과 인계를 재사용하고 새 보고 의무/작업을 배정하지 않는다. R01의 Discord 전달 직접 보고는 확인; 메시지 원문/수신, 최종 인수 SHA, 전체 IF ACK, 실제 실행·L3·Docker·VM·AWS는 미확인. Discord 최신 탭은 이번 확인에 없었으므로 최신 협의는 담당자 보고로 확인한다.

### 12/3 기존 회귀 결함 관측 (환경 준비)

[5755d61의 공통 CI](https://github.com/ik-e/chaja-you/actions/runs/47017846560): 문서 projection 통과, R03 이전 SQLite `test_simultaneous_confirms_with_one_key_create_one_revision_and_one_receipt` 실패(동일 요청에서 `reserved`와 `committed` 응답 불일치). 기존 알려진 간헐 결함과 같은 시험/증상. 원인·현재 PG 경로 영향은 미확정. R03에 기존 TASK-061 범위에서 재현/영향 판단 요청 대상. 정상 통과 재실행만으로 원인 해결 또는 CD-05/08 PASS 처리하지 않는다. SQLite와 현재 PG 실제 실행 시험은 분리하며 기존 회귀 CI는 완화하지 않는다.

### 12/3 환경 준비 완료 (후속 범위 명확화)

R01의 [후속 지시](../../../docs/human/responses/HRESP-20261203-05_provisional-integration-baseline.md#후속-범위-명확화-123)에 따라 현재 환경 준비와 후속 실제 통합을 구분한다. 별도 조립 프레임워크·전수 fixture/시험 코드·새 관리 체계·배포 구성은 선행 작성하지 않는다. 아래 기존 환경과 명령으로 시작하고 담당자 인계에 맞춰 필요한 부분만 변경한다.

- 기준: [PR #82](https://github.com/ik-e/chaja-you/pull/82), main 병합 `603cd8b4dfd85a955fe9976e7e9102933260cc17`; 제품 내용 동일한 검증 대상 `fef0fc17d8894abdca2a1e335b2f9df25f5a8ddf`. main의 [문서](https://github.com/ik-e/chaja-you/actions/runs/47021198361)·[공통](https://github.com/ik-e/chaja-you/actions/runs/47021198344)·[제품 bootstrap](https://github.com/ik-e/chaja-you/actions/runs/47021198218) CI 모두 통과.
- [PostgreSQL 실제 재현](https://github.com/ik-e/chaja-you/actions/runs/47020789489): Ubuntu 22.04, CPython 3.12.12, uv 0.10.0, PostgreSQL 14.25, psycopg 3.2.10. 기존 R03 11개 모듈의 총 221회 시험 실행 모두 PASS, skip 0(모듈별 상속 시험의 반복 실행 포함). 실제 DB·HTTP·서버/worker 재시작 검증, 내부 포트는 MOCK. 14.24는 기존 공동 시험 후보이며 14.25는 실제 Linux 재현 결과; 운영 버전 확정 또는 담당자 OS/패치 변경 요구 아님. psycopg는 검증된 임시 overlay를 사용하고 공유 lock은 변경하지 않는다. 실제 필요 시만 공통 의존성을 조정한다.

**기존 실행 방법 (합성 전용)**

```sh
cd product/lesson-registration
uv sync --locked --all-groups --python 3.12
uv run --locked --all-groups --python 3.12 python dev.py doctor
# PostgreSQL 14 server binaries가 있는 Linux의 non-root 계정
bash evidence/pg-reproduction.sh
```

PG 바이너리 기본 경로 `/usr/lib/postgresql/14/bin`이 다르면 `PG_NATIVE_BIN`에 해당 디렉터리를 지정한다. 위 스크립트는 격리된 시험 DB·임시 실행 경로와 Windows 실행명 호환 처리 및 기존 R03 시험을 재사용한다. 기존 [DEPLOY-PG](../tests/modules/app/DEPLOY-PG.md)의 `pg_admin`/`pg_serve`를 개발용 서버 실행에 사용하며 시험 전용 DSN·loopback·MOCK을 유지한다. Runtime 연결 시 기존 remote 그룹 및 Playwright 설치 명령을 해당 owner PLAN에 따라 사용한다. 실제 모듈 연결은 기존 `build_services` 주입 지점에서 인계 시 수행한다.

환경 준비는 이 기준으로 종료하고 `r01/product-integration`을 main과 동기화하여 재사용한다. 이후 직접 ACK/owner 인계에 따라 필요한 실제 조립·통합 시험만 진행한다. 기존 SQLite 경합 결함은 최신 CI 통과에도 원인/영향 미해결; PG 재현 PASS는 해당 결함 수정이나 L3/KM-T01~10 전체 PASS가 아니다. 현재 외부 실제 실행·Docker·VM·AWS 및 모든 내부 모듈 연결은 미실행이며 후속 범위로 유지한다.

### 12/3 R03 인계 및 공통 의존성 채택

- R03 [인계 커밋](https://github.com/ik-e/chaja-you/commit/7a81457ed486de4593f3692b3b5a0f39087d98fc)은 main `66835b01cbcd40bfd11bec51a4f1ef8b0a094222`에 포함되어 있다. [DEPLOY-PG](../tests/modules/app/DEPLOY-PG.md), [KM-T 근거](../tests/modules/app/KM-T-EVIDENCE.md), [API-MAP](../tests/modules/app/API-MAP-R04.md), [R05 포트](../tests/modules/app/PORT-CONTRACT-R05.md), [IF-03 대조](../tests/modules/app/IF-03-COMPARE.json) 및 담당자 progress를 재사용한다. 16개 PG 모듈·legacy 272회 통과는 R03 보고; R02 가격 오류 전달만 제한 L2, 기타 L1/미연결. R03의 실제 입출력/인증/실행/관측과 R04 IF-01 연계 필요. 기존 SQLite 600회 중 7회는 담당자 재현 보고로, 정상 reserved 202 응답을 동시 확정과 같다고 가정한 시험 문제로 분석했다. 새 PG는 별도 단일 트랜잭션 경로; 현 PG 통합 선행 차단 제외, 원래 시험 변경/실패 은폐 금지.
- R01 Discord 전달 및 실행 지시: PostgreSQL **14 계열**, `psycopg[binary]==3.2.10` 공통 app 그룹 채택. [실제 uv lock 생성/설치 확인](https://github.com/ik-e/chaja-you/actions/runs/47026152119): uv 0.10.0, 기존 26개 package 버전 유지, psycopg/psycopg-binary 3.2.10 및 Windows용 tzdata 2026.6 추가, lock blob `6fdf74e5cb5290d7e6b2dde6c6ff3f3f724e36fb`, lock check·설치·pip check·binary import·doctor 통과. 새 lock에서 재현할 때는 `uv sync --locked --all-groups --python 3.12` 및 기존 `bash evidence/pg-reproduction.sh`를 사용(임시 --with 불필요). 16개 모듈 실행기는 R03 소유 원본을 그대로 사용하며 R02 PR #79 미적용 시 해당 가격 경로 시험 1건 skip을 미검증으로 명시. 신규 재현 실행 결과 및 main 반영은 해당 CI/커밋에서 확인한다.
- 프로필 세부 규격은 R02/R05가 조사·합의, R03/R04 소비자 확인 후 채택; 60/50분 등의 개별 값에 R01 반복 승인 불필요. 이번 변경에 플랫폼 profile/owner 코드 수정 없음. 기존 HOLD/정책·범위/안전과 실제 외부 실행 금지 유지. 담당자 연결 필요 시만 R01 공통 변경.

### 12/3 공통 lock 검증 정산

- 검증 SHA `7ccc3c8f47086611c93638c1e14a104d3751ca0d`: [PostgreSQL 재현](https://github.com/ik-e/chaja-you/actions/runs/47026890823) PASS, PostgreSQL 14.25 / psycopg 3.2.10 binary, 16/16 모듈, 총 312회 중 311 PASS·1 skip(PR #79 미적용 가격 오류 공동 HTTP 시험). skip을 통과 또는 L2 근거로 합산하지 않는다. [물리 환경 probe](https://github.com/ik-e/chaja-you/actions/runs/47026890775) PASS, [공통 CI](https://github.com/ik-e/chaja-you/actions/runs/47026890858)의 projection PASS, 기존 SQLite 동일 키 동시 확정 시험 1건 FAIL(`reserved`/`committed`). 실패를 지우거나 시험을 수정하지 않는다. R01이 Discord로 전달한 기존 결정에 따라 현 PG 통합의 선행 차단으로 사용하지 않는다.
- 최신 main `343b02e3ee0914ecbb0dc318cdd3b3225e7c9540`에는 R03의 `pg_integration.py` 및 `pg_serve` 명시 포트 조립/시험이 추가되었고 [문서](https://github.com/ik-e/chaja-you/actions/runs/47027795340)·[공통](https://github.com/ik-e/chaja-you/actions/runs/47027795328)·[bootstrap](https://github.com/ik-e/chaja-you/actions/runs/47027795330) CI PASS. 공통 lock 변경 6개 경로와 겹치지 않아 owner 변경을 보존하여 합친다. 합친 코드의 PG 재현 결과는 새 SHA의 CI에서 별도 확인한다. 기존 실행 안내의 `LR_PORTS=integration`, `LR_R05_PORTS=package.module:factory`, `/healthz` 포트 표시를 활용하고 R05 factory 및 R04 연결을 기다린다. 외부 실제 실행·L3 수용·새 설계/배포 작업은 아님.

### 12/3 R02 프로필 동기화 후보

R02/R05 합의 및 [R01 지시](../../../docs/human/responses/HRESP-20261203-05_provisional-integration-baseline.md#크몽-mock-프로필-공용-참조-동기화-123)에 따라 [PR #79](https://github.com/ik-e/chaja-you/pull/79)의 정확한 후보 `c7d939d299710726e1601a7dd87b7d80122a9ca6`의 네 변경 경로만 기존 통합 브랜치에 인수하여 WORKSPACE 프로필 pin을 `d2269247135fda97295964b657c3154704de5049`로 동기화한다. 11/25 `MANIFEST.json`과 고정 검토 뷰는 당시 commit `197987047ea9a305072bba3fdff816c5c37b0157`/blob `b0b2044526f63f0244d920f85b2d9676b94bbe72`의 역사 근거를 유지하고, 현행 실행 참조는 WORKSPACE의 승인 근거를 가진 정확한 pin으로 검증한다. 기존 profile의 크몽 MOCK fixture_rules 세 목록/설명 외 변경은 거부하고 다른 설계 파일의 drift 검사는 그대로 유지한다. R02 로컬 62건 보고는 후보 근거; 새 조합 CI, R03 HTTP 60분 정상/50분 오류, R04 표시 및 R05 동일 규격 실제 adapter 공동 확인은 별도. 팀원 브랜치, 실제 외부 효과, 고정 RB-03, 다른 플랫폼 및 공통 정책은 변경하지 않는다.

### 12/3 프로필 참조 동기화 검증 결과

[공통 CI](https://github.com/ik-e/chaja-you/actions/runs/47030206948) PASS on `a8d41a93be56afda1b40132f379ce0ebcaabbd3b`: 고정 검토본/현행 인덱스 검사, 문서 projection 63개, lock·doctor, R02 준비 시험 62건·R03 legacy 272건 및 기타 독립/기존 통합 회귀, 표준 schema/공통 경계 10개 PASS. 프로필 참조 불일치 해결 확인. 최신 R02 PR head `3b6ff47e6ec1d5663e4b6dcb8914d1976027bc17`의 네 변경 blob은 모두 인수 후보와 동일(새 main 병합에 따른 SHA 변경). 최신 main `297f95a6ec4dce577830035dfd7b1aee2771e870`의 제출 문서 변경 네 경로와 충돌 없음; 모두 보존하여 반영. 기존 SQLite 간헐 실패는 별도 보존(이번 통과는 결함 수정 아님). 신규 프로필의 PostgreSQL 공동 HTTP·R04 표시·R05 adapter 일치 및 실제 제품 L3 검증은 담당자 후속이며 이번 공용 참조 CI와 구분한다.


### 12/3 R01 부분 통합 재현 및 R05 후보 검증

- R01 지시: R02/R03 공동 확인 요청은 Discord 전달 완료(R01 직접 보고). R01은 기존 TASK-058 범위의 통합·검증을 진행한다. 다른 owner 원본/브랜치, 채택 계약, 실제 외부 실행 권한은 변경하지 않는다.
- 기준 main `37f43c75dca9d4eaf5c6509983ff1db989de1a13`: R02 PR #79, R03 동시 확정 시험 `b9b61c5052aa1ac1e59968fab80d748ee9278d70`, R04 PR #88 포함. 통합 브랜치를 이전 `f55aed72`에서 15개 커밋 fast-forward. 이후 main `80f3ba7f`의 발표 기록 변경은 별도, 제품 시험 SHA는 유지.
- PostgreSQL [재현 47068415990](https://github.com/ik-e/chaja-you/actions/runs/47068415990) (`f55aed72`): 20/20 모듈, 348/348 실행 PASS, skip 0. [최신 재현 47086045546](https://github.com/ik-e/chaja-you/actions/runs/47086045546) (`37f43c75`): PostgreSQL 14.25, psycopg 3.2.10 binary, 20/20 모듈, 349/349 실행 PASS, skip 0. 신규 동시 최신본 확정 시험 포함. 실제 R02 adapter/HTTP/DB 일부 연결 검증이며 다른 내부 MOCK 포트가 남아 L3 아님.
- R04 [PR #88](https://github.com/ik-e/chaja-you/pull/88) 보고: node 39건, 브라우저 11항목 PASS(실제 R02/R03/PG/R04, R05 대역). 독립 재현 [47086969986](https://github.com/ik-e/chaja-you/actions/runs/47086969986), 실행기 commit `462ced9808ac7c757a80bc5c4d530a64daf7f0ee`: R04 기존 walkthrough를 그대로 사용, ego-browser task lifecycle만 Playwright shim으로 대체, 격리 PG 및 loopback 전용. 결과 미확정. IF-01/06/07/08 관련 직접 협의 및 서버 review.values/항목 키 대응/실제 Viewer는 별도. 특히 입력 요약 대체 미리보기는 승인된 실행값 일치의 최종 증거가 아니다.
- R05 후보: remote `aab02d42ba6a7d1baa70dac95043b022e8c140d6`, kmong `d6c4bb0c23b790e2de153dcea8869cbd2898ec42`. [후보 조합 47086352027](https://github.com/ik-e/chaja-you/actions/runs/47086352027): 격리 checkout에서 담당 경로 41개만 조합, exact tree `6ae0f3fced4866469368ade1550d8867c7180a3e`, 공용 profile `d2269247` 및 lock `6fdf74e5` 유지, 환경/Chromium PASS. kmong 54/54 PASS, remote 37개 중 34 PASS/3 ERROR (test_transport의 test_actual_mount_login_finish_detach, test_browser_rapid_remount_and_immediate_dispose, test_r03_session_cookie_authenticates_http_and_actual_viewer). 세 시험은 새 화면에 없는 이전 selector .tab-btn[data-target="surface-auth"] 클릭 timeout. R04/R05와 현재 화면/Viewer에 맞는 시험 경계·실제 조합 확인 필요. 시험 오류를 runtime 결함 확정이나 성공으로 판정하지 않음. owner 인수/최신 PG 실제 R05 factory 연결 및 세션 정리/독립 관측 E2E는 미검증. R05 구현은 통합 브랜치 또는 main에 병합하지 않음.
- [공통 CI 47086045637](https://github.com/ik-e/chaja-you/actions/runs/47086045637): common 24, R02 62 PASS, SQLite 272 중 기존 reserved/committed 비교 1 FAIL, 이후 검사 미실행. projection은 submission-and-mentoring/README.md materialized design blob mismatch로 FAIL(발표 기록 변경과 고정 검토 자료 참조 충돌; 발표 작업과 별도 조정 필요). 이전 SQLite/문서 검사를 완화하지 않음. 최신 PG 경로 비차단과 전체 공통 CI 실패는 별도 기록.
- 다음: R04 독립 재현 결과 확인, R05 담당자에게 위 3개 재현 근거와 최신 SHA/인계 요청. R03/R04/R05가 동일 출처/owner/Viewer 연결 및 정리 조건을 협의하고 R02/R03/R04가 미리보기·키 대응을 확인. 관련 ACK 및 실제 시험 근거 확보 뒤 기존 pg_serve 조립을 사용하여 R05 실제 포트 공동 시험. R01은 공통 조합·검증·정산만 수행한다. L3 및 실제 외부 효과는 미확정.

- R04 독립 재현 정산: [47086969986](https://github.com/ik-e/chaja-you/actions/runs/47086969986) PASS, 11/11 항목. 실제 PG 14.25/9관계/97컬럼, healthz preparer=r02, registry/runtime/executor/judge=mock 확인. 50분 입력 유지·필드 오류·로그인 잠금, 60분 준비, grant 비저장, 승인 직후 미실행, 모의 CONFIRMED, 재조회 실행 1건 유지. R02/R03/R04 부분 연결 L2 재현 근거이며 실제 R05·Viewer·승인값 일치·전체 L3는 미검증. R01 전달용 근거는 위 CI 및 기존 owner 기록; Discord 후속 전달 여부는 사용자 확인 전 미기록.
- 발표 기록과 고정 검토 인덱스의 충돌은 main `5bdcd0d6552a498f028fadc7d1bda854b6894ce2`에서 원본 blob 복원 및 발표 trace 공통 envelope 정규화로 교정. 내용·기존 R01 직접 링크·검증기·공통 설계는 보존. CI 결과 확인 전 완료 판정하지 않음.

### 12/4 통합 작업 준비 및 상태 정산

- R01 지시: 12/3 G-KM-01의 미충족 구간을 오늘 계속 진행할 수 있도록 기존 TASK/기준/실행 계획·현행 상태를 정산. 신규 TASK, 범위·계약·완료 조건, 타 owner 원본 수정, 실제 외부 실행 승인 없음. [기존 작업 지시](../../../docs/human/responses/HRESP-20261203-03_kmong-first-registration-work-order.md)와 CD-01~08/KM-T01~10 유지. R01 세부 반복 승인이 아니라 제공자와 영향 소비자의 직접 합의·검증으로 연결하며 미합의 연결만 HOLD. 공통 정책·불변조건·미해결 충돌 및 L3 판정은 R01.
- 관측 기준 main `5b3aa7f3dffba7f34a559dd0347cbeb740b1335e`, 기존 R01 통합 `d50e122f15f617deaa74f854bb9be8b2293d0ad6`: 양방향 비교 main 고유 18개, 통합 고유 4개. 변경 경로는 겹치지 않음. main의 PR #89/#90 최신 UI/시연/발표 변경과 통합의 이전 재현 workflow 2개·이 PLAN 기록을 보존하는 병합 준비. 실제 동기화/검사는 해당 커밋과 CI로 확인. 현재 main의 공용 profile pin d2269247 및 lock 6fdf74e5 보존. main 문서/공통 검토 CI 성공 관측; 그 자체가 최신 제품 통합 검증은 아님.
- 근거 구분: PG [349/349 실행·20/20 모듈](https://github.com/ik-e/chaja-you/actions/runs/47086045546), 이전 R04 [11/11](https://github.com/ik-e/chaja-you/actions/runs/47086969986) R01 재현(내부 R05 대역); R04 [PR #89](https://github.com/ik-e/chaja-you/pull/89) 54개 node·7개 구조·32항목 브라우저 owner 보고, 새 화면 독립 재현 별도. R05 [후보 재현](https://github.com/ik-e/chaja-you/actions/runs/47086352027) kmong 54/54, remote 34/37 및 이전 UI selector 3 ERROR. 새 R04 harness 제공은 해결 준비이지 R05 재시험 PASS가 아님. R05 후보 `aab02d42`/`d6c4bb0c` 미병합; 최신 main PG host 연결 지점과 후보 factory/router 존재 확인, 실제 조합·직접 ACK 별도. R02 PR #84는 문서 제안 OPEN, 실제 전체 복구 검증 아님. R02/R05 progress 미보고, R03의 화면 미연결 보고는 이후 R04 증거와 시점 차이; 타 owner 보고를 대리 수정하지 않는다.

| 담당/협의 | 오늘 남은 핵심 작업 | 다음 확인 근거 |
|---|---|---|
| R01 | 최신 기준 동기화, 이전 고정 실행 보존, 최신 R04 walkthrough 독립 재현 및 공동 시험 조립 | exact SHA, 공통 pin/lock, CI 및 실제 결과; 다른 owner 경로 불변 |
| R02·R03·R04 | IF-03/07 및 관련 IF 직접 합의; 원본/준비 키 대응, review.values와 승인 digest/실행값 일치 및 입력 보존·복구 | 정확한 revision/값·경로와 HTTP/UI 왕복; 비어 있는 서버 미리보기의 입력 요약 대체를 최종 일치 근거로 사용 금지 |
| R03·R04·R05 | IF-01/06 및 관련 IF 직접 합의; 동일 출처 Viewer, grant/owner/세대/만료/종료 및 정리 | 실제 Viewer mount/finish/close, 격리·비기록·정리 시험; R04 W3 harness는 시험 준비 |
| R03·R05 | IF-04/05/08 등 실제 Runtime/Adapter·독립 관측 포트 인수/연결 | 합성 크몽 정상·거부·불명, 독립 readback, 중복 제출 금지; 담당자가 exact SHA/실행 명령/ACK 공유 |
| R01·전원 | 동일 실제 내부 조합에서 KM-T01~10, CD-01~08 재검증; 누락·미합의·실패는 BLOCKED/NOT_RUN/FAIL로 구분 | 필수 전부 PASS, 직접 ACK, 차단 결함 없음 및 R01 판정 시에만 L3; L4/운영 배포 별도 |

- 작업 순서: R02/R03/R04의 값 검증과 R03/R04/R05의 Viewer/실행 연결은 병행. 인수된 조합으로 정상 E2E 후 나머지 기존 시험 재사용·변경 영향 재검증. 기존 R04 W4~W9와 R03/R05 계약/시험을 재사용하며 새 관리 문서·중복 시험 요구하지 않음. 현재 loopback MOCK 및 합성 fixture/모델 대역만 허용; 실제 계정·플랫폼 호출·운영 인증/TLS·VM/AWS 미검증. Discord 최신 합의·수신 여부는 확인되지 않았으며 전달 완료를 기록하지 않는다.

### 12/4 R05 부재 임시 통합 책임

- [R01 지시](../../../docs/human/responses/HRESP-20261204-01_r03-temporary-kmong-integration.md) 및 R01 Discord 전달 보고. 12/4 한시 위임: R03(TASK-061)이 R05 부재 중 크몽 최초 등록 MOCK 통합에 필요한 Runtime/Viewer/Adapter/독립 관측의 임시 제공자·구현·수정·시험 책임을 맡는다. R02/R04 등 영향 담당자는 직접 ACK·검증, R03 겸임 구간은 역할별 계약·양방향 시험 및 R01 독립 검증. R05 본인 ACK로 기록하지 않는다. 원래 TASK-063·패키지 소유권·원본 브랜치·직접 보고 유지; 복귀 시 인계/권한 종료. 이 구간만 기존 부재 HOLD 예외, 미합의 연결만 HOLD. R03 착수/인수는 별도. 최신 R04 독립 브라우저 [47220127591](https://github.com/ik-e/chaja-you/actions/runs/47220127591) 32/32 PASS(R05 대역).
- 기존 R05 후보 remote `aab02d42ba6a7d1baa70dac95043b022e8c140d6` / kmong `d6c4bb0c23b790e2de153dcea8869cbd2898ec42`의 정확한 41개 변경 경로를 보존하여 기존 R01 통합 브랜치에 조립·인계. 기존 재현 kmong 54/54, remote 34/37; R04 `web/dev/viewer-harness.html`로 3건 selector 오류 재시험 및 실제 앱 Viewer 별도. R03 기존 `pg_integration.py`의 factory/host와 R05 `host_ports:build` 사용. R03/R02/R04 직접 협의로 준비/미리보기/승인/실행값 일치·인증·독립 관측 및 결과 정확성 검증. 정상 KM-T01 이후 나머지 기존 KM-T 및 CD, exact SHA/실행 명령·판정/미충족 인계. R01 독립 판정. 새로운 조립 프레임워크·전수 문서 재작성 불필요.
- 기능 우선: L3 필수, L4 실제 접수는 조건부 도전. 실제 실행은 별도 승인 전 금지; 계정/레슨/플랫폼 허용/보안·사용자 승인 게이트는 위 지시 참조. 기존 MOCK 실행 제한 및 R05 원본 유지. 복귀 시 인계·권한 종료 기록.

### 12/4 R05 작업 가능 후 조사·구현 분리

- [R01 후속 배정](../../../docs/human/responses/HRESP-20261204-02_r05-platform-transition-research.md): R05 연락 연결 및 작업 가능은 R01 보고. R05는 TASK-063에서 7개 플랫폼의 실제 외부 계약 보완 조사와 근거 인계를 담당한다. R03은 TASK-061 및 기존 위임에 따른 크몽 Runtime/Viewer/Adapter/독립 관측의 현재 통합 구현·수정·시험을 계속 담당한다. R05는 기존 코드 읽기/비교 및 조사 결과·변경 제안 전달만 하며 해당 통합 코드·시험·브랜치를 동시에 수정하거나 별도 경쟁 통합을 수행하지 않는다. R03은 전체 7개 재조사를 수행하지 않으며 구현에 필요한 질문/차이만 R05에 전달한다. R05 복귀 자체로 위임이 자동 종료되지 않으며, 인계·권한 복원은 R01이 별도 기록한다. R02/R04의 정보 준비/화면 책임 및 기존 R05 원본·소유권 유지. 기존 통합 후보 및 시험 유지, R05 조사 결과의 실제 규격/분기/제약/관측 차이는 R03에 즉시 인계하고 관련 owner와 직접 협의. 신규 조사 수신·착수·실측 결과 미확인. 실제 외부 실행 제한 그대로.

- 통합 후보 인계 근거: [`0b81d5c5`](https://github.com/ik-e/chaja-you/commit/0b81d5c5b86198d7910f6c287f50360eb708c5ae)에 R05 remote 20개/kmong 21개 원본 변경 blob과 기존 두 CI workflow를 exact 보존. [공통 CI 47237008942](https://github.com/ik-e/chaja-you/actions/runs/47237008942): projections PASS, bootstrap-and-boundary FAIL. [job 144718600366](https://github.com/ik-e/chaja-you/actions/runs/47237008942/job/144718600366) 로그에서 remote 37개 중 기존 `.tab-btn[data-target="surface-auth"]` locator 대기 30초 오류 3건 재현. 실제 앱과 기존 R04 harness 연결 조건 검토·재시험은 R03 임시 구현 책임이며 R05의 신규 조사 업무로 돌리지 않는다. 이후 시험 미실행/전체 L3 미검증은 PASS로 간주하지 않음. R05 추가 조사 배정 문서와 기존 41개 원본 코드/시험은 서로 다른 변경 경로이므로 동기화 시 보존. 새 배정의 Discord 전달/수신·착수 미확인.

### 12/4 R01 독립 재현 정산 및 후속 통합

- [TASK-065 독립 재현 근거](../../../docs/artifacts/tasks/TASK-065.json) 및 [공통 검토/승인 기준](../../../docs/human/responses/HRESP-20261204-03_kmong-independent-verification-and-review-values.md). 12/4 R01 로컬 독립 재현: R03 증거 커밋 17f64a4d(코드 bac27477) 고정, PG 20/20 모듈·381/381, kmong 63/63, remote 37/37, 정상 브라우저 E2E 16/16, 추가 시나리오 12 PASS·1 GAP·0 FAIL 보고. 합성 접수 1건 및 독립 확인, 준비 비이미지 값(선택 null 지역 제외)·이미지 digest 일치. R01 독립 재현 작업 완료, L3/CD-08 보류.
- L3 차단: T02b 제목 콜론 MOCK/실제 근거 충돌, 승인 전 review.values 빈 배열·입력 요약만으로 승인 가능(T05 전체 검토값 미검증), 영향 IF-03/07·IF-01/06 직접 ACK 미확인. 명시 거절 reason_code 표시와 예외 메시지 민감정보 누출 가능성은 CD-02/05/06 및 KM-T10 해당 시험으로 추가 확인. 실제 크몽 허용·실행 승인/운영 환경은 별도 L4·배포 조건. 최초 PG setup 오류 9건은 고정 설계 Git 객체 확보 후 재시험 통과 보고; 원로그 GitHub 보존 별도. 기존 SQLite 응답 비교 328/600 불일치(개정/명령 각 1건) 보존. 이전 0b81d5c5 CI 오류 기록은 당시 근거, 17f64a4d의 로컬 37/37은 후속 근거. R03 후보 코드 원본 유지, main 제품 병합 없음.
- 후속: R02/R03/R05 규격 근거 대조(T02b); R02/R03/R04 기존 PlannedValue 매핑 및 표현 불가 값만 typed 최소 변경안 협의, 동일 준비→검토→승인→실행/관측 정합성·누락/변경 안전성·reason_code·예외 로그 검증. 영향 IF 직접 ACK/검증, 공통 변경만 R01 결정. R03 후속 후보 인계 후 R01 기존 로컬/CI 독립 재검증. L3 gate 후 main 제품 반영; 실제 L4 권한/실행 별도. 신규 CI 구성 시 PG 래퍼 유효 범위 안에서 E2E, d810814 객체·GAP 집계 검증. 새로운 활성 TASK/시험 체계 강제 없음.

- 12/4 후속: R01이 R03에 완료분 커밋·푸시, 요금제 외 실제 제출 정보 전체/미표현 값 처리의 R02·R04 확인, R02·R05 제목 규격 협의 및 KM-T02b 재검증, 공통 변경만 제안하도록 전달 완료했다고 보고했다. 수신·직접 IF ACK는 별도. R03 후속 후보 3a305ad7 푸시 확인. R03 보고: 요금제 준비 연동 18개·실행 23개 PG 시험, KM-T01 정상 등록과 KM-T05/T10 통과, T02b GAP 유지. 코드 대조: 서버 요금제 projection/출처 및 승인 기록 고정, 가격 변경 시 기존 basis 거절 시험, 제공자 예외 문자열 대신 목표 ID·예외 타입만 기록 및 합성 민감값 예외 시험. UI 코드 미변경, period는 준비 원본에만 보존, 전체 제출값·실제 화면·이미지 참조 정합성 및 reason_code 표시·직접 IF ACK 미완료/미확인. 해당 신규 시험은 R03 보고이며 R01 독립 재현 아님. CD-08 보류; 후속 정확 후보를 로컬/CI에서 재검증. [R03 후속 증거](https://github.com/ik-e/chaja-you/blob/3a305ad7b7d187e14959af7bcc191520bd2c4c0d/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md).

- 12/4 R01 후속 후보 3a305ad7 독립 CI 2회 재현: PG 20/20 모듈·361/361·skip 0, kmong 63/63, remote 37/37, 정상 E2E 기동 확인+16단계 PASS, 추가 시나리오 12 PASS·1 GAP(T02b)·0 FAIL. 최초 정상 E2E Job 실패는 하네스 단계 집계 오류(시험 자체 ALL PASSED); 하네스 a9a9f113에서 재실행 Job PASS. 시나리오 Job exit 3은 의도된 GAP gate 미충족, 실패 단언 없음. KM-T05 title_equal/packages_equal/preview_equal=True·접수 1건·수락 후 수정 400, PG 준비 연동 18/18·실행 23/23, KM-T10 합성 비밀/권한 경계 통과. 서버 요금제 projection/승인·실행 및 예외 로그 개선을 시험 범위에서 독립 확인. 전체 필드/period/자료의 실제 UI 표시, 계약 기반 reason_code 표시 및 영향 IF 직접 ACK 미충족·미확인. R02 PR #92는 요금제·기간·이미지 등 인계 보고(직접 ACK 아님). 과거 17f64a4d의 PG 381/381은 로컬 보고 원문이며 현재 361/361과 20개 차이, 두 후보 사이 PG 시험 메서드 추가/삭제 없음; 과거 원로그 미확보로 차이 원인 미확정, 현행 CI 로그 361/361을 사용. L3/CD-08 보류, L4 별도; 실제 외부 접속/실행·제품 병합 없음. [최초 CI](https://github.com/ik-e/chaja-you/actions/runs/47263376457) · [최종 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383) · [하네스 교정](https://github.com/ik-e/chaja-you/commit/a9a9f113c550fe89df5abbac5e2661cbc407d5d7). 정확 후보 R03 `3a305ad7b7d187e14959af7bcc191520bd2c4c0d`; PostgreSQL 14.25, Python 3.12, uv 0.10.0, psycopg 3.2.10 binary, locked groups, Chromium; mock loopback. 후보 및 고정 설계 객체 검증과 git diff 무변경 확인. 기존 로컬 기록은 덮어쓰지 않는다. 5개 Job 중 4개 PASS, 1개 GAP로 nonzero. 새로운 활성 TASK/제품 코드 변경 없이 기존 TASK-058에 정산. [R02 인계 PR #92](https://github.com/ik-e/chaja-you/pull/92)는 검토 입력.

### 12/4 오후 로컬 환경 및 완료·검증 기준 적용

- [HRESP-20261204-04](../../../docs/human/responses/HRESP-20261204-04_local-completion-and-verification.md): 기존 G-KM-01/CD/KM-T의 담당별 적용. 입력/전상태 → 실제 코드 → 출력/후상태/부작용 비교, 정상·경계·오류·정합·복구·연결·회귀 시험. 정확 SHA/환경/명령·실제 결과/한계·협의 상태를 기존 근거에 공유. L1/L2 확보 및 완료분 순차 통합, 미합의 연결만 HOLD. R03 최종 후보 구성, R01 동일 조합 독립 검증/CD-08 판정. 신규 TASK·구현 방식·gate 강제 없음; L4 별도. R01 공지 전달 완료 보고. [공통 CI 47271619379](https://github.com/ik-e/chaja-you/actions/runs/47271619379) projections PASS, bootstrap-and-boundary 기존 SQLite 동시 확정 reserved/committed 응답 불일치 1 FAIL/272 실행 재발; PG 독립 CI와 분리. 제품 코드/시험 변경 없음.
