# R01 로컬 재설계 구현·검증 핸드오프

2026-12-08 · **로컬 후보 인계 / 구현·실행 전**

## 목적 및 권한

기존 구현에서 변경이 필요한 부분만 구현하고 실제 로컬 실행으로 검증한다. 정상 코드, 기존 테스트, 플랫폼 규칙과 모의 사이트를 재사용한다. 별도 설계 검증을 반복하지 말고 실제 반례에 따라 설계를 보완한다. 로컬에서 서버를 실행해 검증하는 것이며 사용자 PC용 로컬 실행기를 신규 구현한다는 의미가 아니다.

상위/제품 AGENTS, CURRENT/state, WORK-CONTEXT, TASK-058 및 영향 TASK-060~063 확인. 팀 공식 기준/다른 owner 원본/실제 실행 승인/main은 변경하지 않는다. 관련 owner와 공유 IF·파일 소유권을 확인하고, 같은 파일 동시 수정 금지. 국소 기술 판단 자율, 중요한 사용자 의도·범위·정책·완료 조건 변경만 R01 판단. 필요시 기존 TASK 등록 규칙 준수.

## 고정 참조

- 제품 기준: [153db7c1e26e49228531491ad189c858dfbb1eb8](https://github.com/ik-e/chaja-you/commit/153db7c1e26e49228531491ad189c858dfbb1eb8) · r01/product-integration-20261208
- 설계 기준: [9b0b93678fa9cec5536c3abb91b991945111cbb2](https://github.com/ik-e/chaja-you/tree/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/) · r01/design-integration-20261208
- 당시 main: [0e3439b453241360a8516194bb6888f1f00f8054](https://github.com/ik-e/chaja-you/commit/0e3439b453241360a8516194bb6888f1f00f8054)
- [작업 단위·파일·시험 완료 조건 JSON](local-implementation-handoff-v01.json)

필요한 설계 자료:
- [README.md](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md)
- [effective-policy-v04.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json)
- [repair-decisions-v01.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/repair-decisions-v01.json)
- [implementation-order-v01.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [db28-candidate-v02.sql](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db28-candidate-v02.sql)
- [integrated-schema-v04.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)
- [io-binding-v04.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json)
- [writer-contract-v01.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json)
- [retained-auth-contract-v01.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/retained-auth-contract-v01.json)
- [api-transition-v02.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/api-transition-v02.json)
- [r1-repair-verification-v02.json](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/r1-repair-verification-v02.json)
- [r1-repair-verify.py](https://github.com/ik-e/chaja-you/blob/9b0b93678fa9cec5536c3abb91b991945111cbb2/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/r1-repair-verify.py)

기존 제품 [결함 보완 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json), [제품 수용 기준](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/PRODUCT-GATE.md), [WORKSPACE](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/WORKSPACE.json). 이전 제품 F01~03과 재설계 F01~08은 다른 ID. 95/95는 제한 정적/모델 검사, 실제 PG/HTTP/브라우저 성공 아님. 기존 공식 완전 제품 case 등록 0/22, 기능 구현률과 다름.

## 로컬 작업 트리

기존 로컬 수정 보존, git status와 branch/path 존재 및 owner 진행 확인. 아래는 신규 경로에 대한 예시. 기존 브랜치가 있으면 HEAD/차이 확인 후 재사용하거나 새 이름을 기록한다. 강제 reset/clean/rebase 금지. 두 후보를 병합할 필요 없음.

```sh
git fetch origin
git cat-file -t 153db7c1e26e49228531491ad189c858dfbb1eb8
git cat-file -t 9b0b93678fa9cec5536c3abb91b991945111cbb2
git worktree add -b r01/redesign-implementation-20261208 ../chaja-you-redesign-impl 153db7c1e26e49228531491ad189c858dfbb1eb8
git worktree add --detach ../chaja-you-redesign-ref 9b0b93678fa9cec5536c3abb91b991945111cbb2
```

설계 worktree는 참조용으로 유지. 필요한 경우 git show <design-sha>:<path> 사용. H0에서 실제 함수/파일별 계획을 작성하고 구현 및 시험을 이어간다. 단순 계획 보고에 멈추지 않는다. 실제 장애/정책 충돌은 별도 기록.

## 불변 조건

- 무상태성 우선; 작업의 독립 종료; 필요 사실만 저장. WAIT/범용 요청키/별도 큐 제품 및 테이블 강제 없음.
- UUID 레슨 식별, 3본 독립, all-null 금지, 마지막 본 논리 만료, 서버 접수 순서.
- 서버 보존 우선, 실제 인증 비밀 분리·암호화, 별도 보존/접근/변경 권한, 브라우저 단기 수명.
- 4/28, /v2, accounts/operations bigint 및 준비 END 보존 방식은 구현 후보. 단순하고 검증 가능한 호환 대안은 근거 기록. 사용자 의도·범위·정책 변경은 R01 판단; 국소 기술 선택 자율.
- 실제 실행과 설계/합성/구조 시험 결과 구별; 기존 제품 F01~03과 재설계 F01~08 구별.

마지막 본 삭제 시 데이터는 보존하며 retired_at만 갱신. 다른 본이 남으면 지정 본만 제거. 외부 삭제/조회 실패만으로 레슨 자동 만료 금지. 소유권 및 protected refs 확인. 새 레슨 UUID는 클라이언트 생성, 최초 유효 저장에서만 DB 행 생성. 명시 CREATE와 UPDATE 구분. 동일 UUID 다른 내용 CREATE는 덮어쓰기 금지.

## 작업 순서와 변경 대상

### H0. 기존 구현 기준선·변경 영향 분석

실제 checkout 상태/소유권/환경 확인, 고정 제품 후보 기존 테스트 실행. 실제 호출 관계 및 함수 단위 KEEP/CHANGE/REMOVE/ADD 계획, 기존 실패와 새 회귀 구별. 계획만 작성하고 멈추지 말고 이후 작업 수행.

**완료 조건:** 고정 SHA, 환경, 실제 명령/시험 결과, 파일·함수별 계획과 근거. 미실행·실패 별도.

확인 경로(실제 함수 영향은 H0에서 확정):
- `AGENTS.md`
- `docs/artifacts/state/current.json`
- `docs/design/lesson-registration/WORK-CONTEXT.json`
- `product/lesson-registration/AGENTS.md`
- `product/lesson-registration/WORKSPACE.json`
- `product/lesson-registration/dev.py`
- `product/lesson-registration/evidence/pg-reproduction.sh`
- `product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json`

### H1. 계정·DB·레슨 쓰기/삭제

기존 PG와 DB28 후보 대조, 실제 필요한 변경 및 기존 데이터 호환성 확보. Google SSO는 모의 OIDC와 검증된 subject로 시험. 기존 lesson UUID를 클라이언트가 먼저 생성하고 최초 유효 저장에서만 행 생성, 명시 CREATE/UPDATE 구별. 동일 레슨 접수 순서, 다른 본 보존, 마지막 본 명시 삭제는 내용을 남기고 retired_at만 변경. all-null 금지 유지. 일반 조회/수정에서 만료 제외, 자동 부활 금지.

**완료 조건:** 실제 PG14 제약/CRUD/rollback, 두 계정 격리, 같은 UUID 중복·서로 다른 UUID 동일 내용, 동시 저장/삭제 및 3본 독립, 마지막 본 만료, SSO 검증 전 계정 미생성.

확인 경로(실제 함수 영향은 H0에서 확정):
- `product/lesson-registration/src/lesson_registration/app/store/postgres.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_lessons.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_retire.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_auth.py`
- `product/lesson-registration/src/lesson_registration/app/pg_admin.py`
- `product/lesson-registration/src/lesson_registration/app/pg_serve.py`
- `product/lesson-registration/src/lesson_registration/app/http/api.py`
- `product/lesson-registration/src/lesson_registration/app/http/lessons.py`
- `product/lesson-registration/src/lesson_registration/app/http/lessons_v03.py`
- `product/lesson-registration/tests/modules/app/postgres/test_foundation.py`
- `product/lesson-registration/tests/modules/app/postgres/test_lessons.py`
- `product/lesson-registration/tests/modules/app/postgres/test_retire.py`

### H2. 독립 준비·승인·실행·API

사용자 입력/승인 전 독립 작업 종료, 새 요청은 기존 preparation/operation ID와 필요 입력 전달. 기존 worker와 claim 재사용. 범용 request_key/receipt state 의무 제거 후보를 기존 클라이언트 호환과 함께 처리. 실제 작업 순서/용량/충돌 및 동일 효과 단일 수행권. 현재 외부 상태 비교, 불명 효과 추가 쓰기 차단, 기존 결과 조회와 새 실행 구별. 정확 승인값 고정. 미지원 외부 갱신·삭제 신규 경로 HOLD.

**완료 조건:** 실제 서비스 PG/HTTP 시험: 준비 종료→재시작→새 보완, 정확 승인/실행값, 잘못된 승인 차단, 수락 후 유실/claim 경합/전송 전후 장애, 동일 효과 1회, 불명 재실행 금지, 순서 및 기존 wire 호환.

확인 경로(실제 함수 영향은 H0에서 확정):
- `product/lesson-registration/src/lesson_registration/app/store/pg_works.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_worker.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_exec.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_result.py`
- `product/lesson-registration/src/lesson_registration/app/store/postgres.py`
- `product/lesson-registration/src/lesson_registration/app/http/api.py`
- `product/lesson-registration/src/lesson_registration/app/contract.py`
- `product/lesson-registration/src/lesson_registration/app/r02_adapter.py`
- `product/lesson-registration/src/lesson_registration/preparation/provider.py`
- `product/lesson-registration/src/lesson_registration/composition/wiring.py`
- `product/lesson-registration/tests/modules/app/postgres/test_works.py`
- `product/lesson-registration/tests/modules/app/postgres/test_accept.py`
- `product/lesson-registration/tests/modules/app/postgres/test_exec.py`
- `product/lesson-registration/tests/modules/app/postgres/test_result.py`
- `product/lesson-registration/tests/modules/app/postgres/test_http.py`
- `product/lesson-registration/tests/modules/app/postgres/test_r02_adapter.py`

### H3. 서버 인증 보존·재사용 우선 구현

기존 임시 원격 인증 유지. REMOTE_RETAINED부터 구현: 합성 직접 로그인→별도 보존 승인→격리 암호화 저장→비밀 아닌 위치 참조→실행 브라우저 종료→새 컨텍스트 복원 및 정확 계정/현재 권한 검증. 만료·철회·갱신 경쟁·저장과 참조 publication 실패·실제 폐기 구분. 로컬 실행/인증 전달 후순위. 실제 플랫폼·실제 OAuth·유료 모델은 별도 승인 전 사용 금지.

**완료 조건:** MOCK 서버/브라우저 재시작 후 실제 합성 세션 복원, 두 사용자 격리, 오계정/만료/손상 차단, revoke/refresh race, 저장 후 DB 실패 정리, 비밀 노출 없음, 임시 인증 회귀.

확인 경로(실제 함수 영향은 H0에서 확정):
- `product/lesson-registration/src/lesson_registration/remote/runtime.py`
- `product/lesson-registration/src/lesson_registration/remote/browser.py`
- `product/lesson-registration/src/lesson_registration/remote/pg_auth_port.py`
- `product/lesson-registration/src/lesson_registration/remote/access_bindings.py`
- `product/lesson-registration/src/lesson_registration/remote/gateway.py`
- `product/lesson-registration/src/lesson_registration/remote/viewer.py`
- `product/lesson-registration/src/lesson_registration/app/store/pg_auth.py`
- `product/lesson-registration/src/lesson_registration/app/http/viewer_composition.py`
- `product/lesson-registration/src/lesson_registration/composition/wiring.py`
- `product/lesson-registration/tests/modules/app/postgres/test_expiry.py`
- `product/lesson-registration/tests/modules/app/postgres/test_viewer_grant.py`
- `product/lesson-registration/tests/modules/app/postgres/test_viewer_route.py`

### H4. 기존 결함 보완 및 UI·플랫폼 통합

기존 제품 F01–F03(전체 설명, 요금 기간, 공개 주소 범위, 실제 이미지, 제목 MOCK 검증) 보완/재검증. 현재 사용자 입력으로 대체하거나 추정하지 않고 실제 준비값·검토값·승인값·실행값 일치. 기존 준비/adapter/Viewer/프로필 최대한 재사용. 마지막 본 만료 안내, UUID/새 준비/승인/인증 UI 연결. 관련 owner와 공유 IF 협의.

**완료 조건:** 실제 PG+브라우저+MOCK adapter 최초 크몽 등록/독립 접수 확인, 값 정확 일치 및 효과 1회, 오류·잘못된 승인·재조회, 기존 UI 동작. demo/dev 해제를 제품 성공으로 계산 금지.

확인 경로(실제 함수 영향은 H0에서 확정):
- `product/lesson-registration/web/js/api.js`
- `product/lesson-registration/web/js/auth.js`
- `product/lesson-registration/web/js/login.js`
- `product/lesson-registration/web/js/lessons.js`
- `product/lesson-registration/web/js/write.js`
- `product/lesson-registration/web/js/works.js`
- `product/lesson-registration/web/js/review.js`
- `product/lesson-registration/web/js/review-values.js`
- `product/lesson-registration/web/js/result.js`
- `product/lesson-registration/web/js/viewer-host.js`
- `product/lesson-registration/web/dev/e2e_review_values_r03.py`
- `product/lesson-registration/src/lesson_registration/platforms/kmong/`
- `product/lesson-registration/src/lesson_registration/platforms/soomgo/`

### H5. 통합 회귀·고정 후보 및 독립 검증 인계

실제 회귀/공식 gate별 완전 시나리오 증거. 22개 공식 gate 유지; supporting probe와 구별. T5-08 실제 모델 별도 승인 전 NOT_RUN. 후보 고정 및 독립 검증 자료 반환. main 병합/팀 채택 별도.

**완료 조건:** 후보 SHA, 변경 파일/함수, 환경/명령/입력/예상·관측/판정, 실제 효과 수, 기존 실패/회귀, 미해결 사항 및 기술 판단. 미실행은 PASS 아님.

확인 경로(실제 함수 영향은 H0에서 확정):
- `product/lesson-registration/evidence/PRODUCT-GATE.md`
- `product/lesson-registration/evidence/product_gate.py`
- `product/lesson-registration/tests/integration/`
- `docs/development/INDEPENDENT-VERIFICATION.md`

H0 이후 기존 제품 결함 확인과 서버 인증 MOCK 실험은 관련 계약 범위에서 병렬 가능하나 동일 파일 수정 직렬화. 검증 가능한 기존 구현을 우선 재사용.

## 실행 기준

공통 Python 3.12, PG14 실제 patch, jsonschema 4.25.1, psycopg[binary] 3.2.10, product uv.lock. Node/Playwright 버전 기록. LR_ENVIRONMENT=mock, disposable DB, loopback only, 실제 플랫폼/실계정/실제 OAuth/유료 모델 금지. 운영 DSN 금지. 비밀 출력/커밋 금지.

```sh
cd ../chaja-you-redesign-impl/product/lesson-registration
uv sync --locked --all-groups --python 3.12
uv run --locked --all-groups --python 3.12 python dev.py doctor
uv run --locked --all-groups --python 3.12 python dev.py test all
uv run --locked --all-groups --python 3.12 python evidence/product_gate.py --mode inventory
uv run --locked --all-groups --python 3.12 python evidence/product_gate.py --mode probe --output .local/product-gate.json
```

기존 실제 PostgreSQL runner: tests/modules/app/postgres/run_all.py (PG_BIN 등 플랫폼 설정 확인). Linux 비root: [PG 재현 스크립트](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/pg-reproduction.sh). 실제 [웹/브라우저 시험 방법](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/web/README.md) 참조. 제품 기존 DDL과 새 DB28은 별도 disposable DB/스키마에서 시험. 새 설계 worktree의 r1-repair-verify.py는 해당 디렉터리 schema/SQL/fixture를 읽으므로 공통 Python 환경으로 실행한다. --dsn은 disposable PG14만. 이 시험은 실제 writer/동시성/장애 시험을 대체하지 않는다. 기존 환경 부재/실패는 기록하고 억지 pass 금지. 공식 acceptance는 완전 실제 case만 등록, T5-08은 별도 승인 전 NOT_RUN.

## 결과 반환

ZIP 대신 별도 GitHub 후보 커밋 URL과 검증 근거. 각 변경 단위별로 목적, 입력 SHA, 파일·함수 변경 및 근거, 실제 명령/환경/입력/기대·관측/판정(PASS/FAIL/NOT_RUN/BLOCKED), 실제 MOCK 효과 수, 기존 실패와 회귀 구별, 남은 문제/기술 판단을 구조화 JSON에 기록. 프로젝트의 기존 정본 위치를 사용하고 비민감 증거만 커밋. 상세 로컬 로그는 .local 또는 checkout 밖. main 병합, 팀 채택, 배포는 별도. 독립 검증은 고정 후보와 기준만 새 세션에 전달.

현재 이 문서는 구현/실제 시험 결과가 아니다. 새 로컬 branch는 제안이며 아직 생성하지 않았다. 개별 blob 전수 수집 대신 위 고정 commit을 사용한다.
