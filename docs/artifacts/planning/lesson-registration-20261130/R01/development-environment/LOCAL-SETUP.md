# 공통 로컬 개발환경 구축 안내

> **현행 공통 기준:** [DEV-BASELINE-20261202](DEV-BASELINE-20261202.md). RB-03 고정 설계와 코드 출발점, 개발·배포 기본 방향은 이 기준을 우선한다. 아래의 기존 자산·실행 예시 및 과거 검증 기록은 재현 근거이며 신규 제품 실행 승인이나 검증 완료를 뜻하지 않는다.

2026-12-02 / DEV-LOCAL-READINESS-20261202 / **준비용 · 실제 설치/실행 미검증**
[개발 참조 지도](DEVELOPER-REFERENCE-MAP.md) · [준비 범위](WORKSPACE-PREP-20261202.md) · [환경 확인 원장](LOCAL-READINESS.json).
R01 지시대로 신규 라이브러리/프레임워크/실행 기술은 담당 구현자가 PLAN에서 선택. 아래 기존 명령은 이전 자산을 재현하는 방법이며 신규 stack 확정 또는 제품 개발 승인 아님.

## 1. 준비 순서와 기준
1. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md), CURRENT/활성 Phase와 실제 배정 TASK 확인. 새 구현 TASK는 아직 확정/활성화하지 않는다.
2. 기존 checkout을 보존: git status --short, git branch --show-current, git rev-parse HEAD, git worktree list. 미커밋 변경이 있으면 본인이 별도로 보존; reset/clean/강제 병합 금지. git fetch origin으로 접근 가능한 고정 commit 확인. 기존 repository가 없다면 승인된 GitHub clone을 개인이 선택한 위치에 생성한다.
3. 아래 명령은 현재 저장소 루트에서 실행. 이미 존재하는 경로는 재사용 전 HEAD/상태를 확인하고, 이름 충돌이면 새 이름 사용. 참조 worktree는 쓰지 않는다는 규칙이지 OS 강제 read-only는 아님.
```sh
git fetch origin
git worktree add --detach ../chaja-you-design d81081486b7f14b277c367d5b1fdac882022b247
git worktree add --detach ../chaja-you-base 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8
```
기존 구현 branch-specific 자산은 해당 담당자만 필요 시 추가:
```sh
git worktree add --detach ../chaja-you-app-ref d36ef0255e653824f21695e70aa13b52346204e8
git worktree add --detach ../chaja-you-remote-ref cdaf044604c27256e55b25b2396e4171029322d1
git worktree add --detach ../chaja-you-kmong-ref 52fe04091c4586f1e9aaa00058849b115bf9a39d
```
세 종류: design=RB-03 고정 참조, base/role ref=이전 제품 재현, work=활성 TASK 배정 후 새 구현. 공통 코드 출발점은 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0` (기존 제품 167개 blob 일치). 새 구현은 활성 TASK/권한이 확인된 후 위 공통 코드 출발점에서 owner별 branch/worktree를 만들거나 기존 branch의 안전한 이관을 협의한다. 기존 owner branch 강제 갱신 없음. 현행 CURRENT/TASK를 먼저 확인하며 보류 TASK 자동 활성화 금지.

## 2. 기존 로컬 환경 재현
대상 checkout의 `product/lesson-registration/`로 이동(저장소 루트의 별도 pyproject 사용 금지). 기존 Git, uv, Python 3.12 전제. 버전과 운영체제는 본인 PC에서 기록. uv/Python 미설치 시 담당자가 설치 절차를 작성. Windows PowerShell과 POSIX shell 모두 아래 실행 명령 사용 가능하나 설치/브라우저 시스템 의존성은 개별 검증 필요.
```sh
git rev-parse HEAD
uv --version
uv sync --locked --python 3.12
uv run --locked --python 3.12 python --version
uv run --locked --python 3.12 python dev.py doctor
```
기존 app/verification/remote group은 역할별 안내 참고. group 추가 후 필요한 group을 유지한 동일 uv run 명령 사용. 기존 README와 dev.py/pyproject에 존재하는 명령/옵션을 정적으로 확인. lock 실패·missing dependency·기존 pin 오류면 기록 후 중단, 임의로 uv lock 갱신하지 않는다. 기존 doctor는 2026-11-24 source pin/소유 경로/합성 이미지 확인, 최신 V0.3 검증이 아님.
| 기존 작업 패키지 | 설치 | 독립 시험 |
|---|---|---|
| common | `uv sync --locked --python 3.12` | `uv run --locked --python 3.12 python dev.py test common` |
| r02-preparation | `uv sync --locked --python 3.12` | `uv run --locked --python 3.12 python dev.py test r02-preparation` |
| r03-app | `uv sync --locked --python 3.12 --group app --group verification` | `uv run --locked --python 3.12 --group app --group verification python dev.py test r03-app` |
| r04-web | `uv sync --locked --python 3.12` | `uv run --locked --python 3.12 python dev.py test r04-web` |
| r04-soomgo | `uv sync --locked --python 3.12` | `uv run --locked --python 3.12 python dev.py test r04-soomgo` |
| r05-remote | `uv sync --locked --python 3.12 --all-groups` | `uv run --locked --python 3.12 --all-groups python dev.py test r05-remote` |
| r05-kmong | `uv sync --locked --python 3.12 --all-groups` | `uv run --locked --python 3.12 --all-groups python dev.py test r05-kmong` |
app/R05 독립 source_ref는 LOCAL-READINESS.json에 고정. R05 browser 설치는 기존 remote 그룹 재현에 한정, 실제 OS 의존성 부족은 owner가 확인(기존 Ubuntu 24.04 CI에서는 --with-deps 사용). main의 placeholder 시험을 remote/kmong 구현 성공으로 보고하지 않는다. 전체 시험은 기존 제품 기준 `uv run --locked --python 3.12 --all-groups python dev.py test all`; 브라우저 실제 시험이 존재할 때 설치 필요. 서로 다른 branch의 코드가 연결됐다고 간주하지 않는다.
기존 path guard: `uv run --locked --python 3.12 python dev.py check-changes <package> --base <approved-package-base-sha>`. 실제 배정된 package에만 사용, 과거 ref 비교는 새 작업 검증 아님. runner는 소유 경로 밖 문서 변경도 실패 처리하므로 산출물/문서 변경은 별도 검토하고 억지로 우회하지 않는다.

## 3. 독립 실행/연결 방법
- 고정 replay (R01/R04): `uv run --locked --python 3.12 python dev.py serve api --platform soomgo --port 0` (kmong 가능). 출력 loopback URL의 /_dev/fixtures; 고정 요청만 허용. 실제 상태 전이 없음.
- 중립 합성 사이트 (R05): `uv run --locked --python 3.12 python dev.py serve mock --port 0` 출력 URL의 /mock. 합성 로그인·저장·receipt 확인용; 실제 플랫폼 및 Runtime 동작 아님.
- R03 HTTP (기존 main 또는 별도 app ref, 별개 실행): `uv run --locked --python 3.12 --group app --group verification python tests/modules/app/mock_server.py --platform kmong --origin http://localhost:5173`. 출력된 API URL, 정확 UI origin, X-Mock-Owner: demo-a (시험 전용), 임시 SQLite, fake PREP/execution. 실제 Viewer 없음. 다음 UI origin 선택은 R04/R03 협의.
- 실제 코드 확인: web/app.js는 fetch(path) 상대 URL과 catch 시 synthetic 200 성공 fallback이 있음. Python web/api/client.py와 실제 브라우저 JS 경로는 구별. 별도 정적 파일 제공만으로 API 연결된다고 주장 금지. R04는 API base 또는 same-origin 연결 계획 및 실패를 실패로 표시하는 browser 시험 제출. 확인되지 않은 frontend 실행 명령을 강제하지 않음.
- 신규 V0.3 mock/stub, PostgreSQL setup, full UI/remote composition은 구현자 계획 이후 연결. 현재 old mocks의 shape/경로를 새 계약 fixture로 사용하지 않음.

## 4. 로컬 자원과 종료
제품 상대 경로 .venv/, .local/ 및 .env/.env.* 는 기존 ignore 대상(비밀 없는 설정 예시만 공유 가능; 기존 product ignore는 .env.example도 무시할 수 있으니 필요하면 owner 검토). 후보 .local/config/, .local/db/, .local/logs/, .local/browser/는 필수 디렉터리나 자동 생성 결과 아님. 실제 DB/파일/브라우저 profile은 작업별 격리; 임시 경로는 테스트가 지정하고 종료 후 확인. loopback만, 기존 dev server 포트 0 자동 할당, UI origin/포트는 정확히 기록하고 중복 방지.
환경 변수: LR_ENVIRONMENT=mock (기존 runner 기본 mock); live/actual 거절. 예전 실제 모델용 OPENAI_API_KEY/OPENAI_MODEL은 기본 독립 시험에 불필요; 설정/호출/비용 승인 금지. 개발자 DB 연결과 기타 새 변수 이름은 담당자 PLAN에서 결정, secret 값 기록 금지. 모의 owner와 실제 사용자 인증 구별.
종료는 본인이 시작한 서버 터미널 Ctrl+C; R03 mock_server의 TemporaryDirectory는 정상 종료 시 정리, 강제 종료 시 잔여 확인 필요. UI·Runtime worker/WS/브라우저 종료를 별도 확인, 자기 PID/자원만 정리, 다른 팀원 포트/DB/프로필 삭제 금지. SQL 실험 DB 정리는 정확 자신의 disposable 이름/데이터임을 확인한 뒤만. 공유 CI/실제 플랫폼 접근/계정 비밀 저장 금지.
worktree 제거는 깨끗한 본인 참조 worktree에 한정; 변경/미추적 파일 보존 확인 전 삭제하지 않는다.

## 5. 담당자 반환할 계획/근거
[환경 확인 원장](LOCAL-READINESS.json)의 package 필드와 역할별 안내의 제출 양식 사용. 기술 및 도구/버전, 설치/run/stop/health/test 명령, 실제 cwd·repo-relative 설정/데이터 경로, 포트/DB 이름과 격리, 모의 의존성/fixture, IF 영향, 실패·미실행·근거를 기록. 절대 개인 경로/비밀은 공개 기록 제외. 공통 설정/lock/계약/fixture/API는 영향 제공자·소비자와 R01 검토, 내부 구현은 owner 자율. 실제 로컬 확인이 없는 경우 NOT_RUN 유지.
