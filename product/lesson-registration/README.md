# 제품 작업 공간 · 이전 구현 기준선 보존

R01은 공통 계약·개발 환경·통합만 담당한다. 플랫폼별 실행기는 R04(숨고), R05(크몽) 담당으로 별도 TASK 배정. R05 수신과 공수 추정은 확인했으며 다른 담당자의 수신·착수 및 가용성과 세부 일정은 협의한다. [당시 구현 단계](../../docs/human/phase-intents/PHASE-20261125-01.md) · [배정 근거](../../docs/human/responses/HRESP-20261125-01_product-task-assignment.md) · [bootstrap CI](https://github.com/ik-e/chaja-you/actions/runs/45525881756).

- [현행 설계 기준](../../docs/design/lesson-registration/CURRENT-DESIGN.md) · [AI 현행 인덱스](../../docs/design/lesson-registration/CURRENT-DESIGN.json) · [채택 전 고정 검토 스냅샷](https://github.com/ik-e/chaja-you/blob/d68406b895b344819eb7ed6c3524167789bfdb84/docs/design/lesson-registration/README.md)
- [공통 계약](https://github.com/ik-e/chaja-you/blob/197987047ea9a305072bba3fdff816c5c37b0157/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json) · [결정 추적](https://github.com/ik-e/chaja-you/blob/197987047ea9a305072bba3fdff816c5c37b0157/docs/artifacts/design/lesson-registration-20261124/trace-index-v0.9.json)
- [작업 공간 정본](WORKSPACE.json) · [replay 예시](fixtures/shared/replay.json). 원본 설계 파일을 복사해 별도 정본으로 만들지 않는다.

## 현행 실행 경계

이하 패키지/계약/pin/시험은 기존 구현 기준선과 책임 이력이다. 현재 [CURRENT](../../CURRENT.md) 및 [현행 Phase](../../docs/human/phase-intents/PHASE-20261130-01.md) · [4주차 운영 의도](../../docs/human/responses/HRESP-20261130-03_week4_design_to_implementation.md) 우선. TASK-048~054 신규 구현 보류; 12/2 영역별 설계 검토 및 R01의 명시적 재개/활성 상태 동기화 후 12/3부터 승인된 mock 영역만 진행 목표. 다른 owner 원본 변경 금지, R05 외부 IF 잠정, 실제 플랫폼 로그인·인증정보 취급·외부 실행·P2 활성 금지. 기존 코드·시험 근거와 WORKSPACE 이전 Phase pin 보존.

## 승인된 공통 구현 계약 (이전 기준선)

[공통 구현 규격](contracts/README.md) · [R01 결정](../../docs/human/responses/HRESP-20261125-02_common-implementation-binding.md) · [실행 근거](https://github.com/ik-e/chaja-you/actions/runs/45527624382). 기존 논리 계약과 pin은 유지한다. 각자 main의 승인된 공통 기준선을 자신의 브랜치에 병합하고 기준 SHA를 기록한 뒤 담당 영역만 수정한다. 세부 기술/실행 환경과 공수는 담당자 검토 후 조정한다.

## 작업 공간 / 독립 검증

| 패키지 | 담당 후보 | 담당 경로 | 계약·시험 | 독립 시험 |
|---|---|---|---|---|
| common | R01 | `WORKSPACE.json`, `README.md`, `dev.py`, `pyproject.toml`, `uv.lock`, `.gitignore`, `contracts/`, `src/lesson_registration/__init__.py`, `src/lesson_registration/composition/`, `fixtures/shared/`, `tests/contract/`, `tests/integration/`, `stubs/`, `evidence/`, `src/lesson_registration/platforms/__init__.py` | 공통 계약 핀·공통 fixture/stub·composition·통합 시험; 플랫폼 실행기 구현 제외; CS-01, CS-07, CS-08, CS-09; T5-03, T5-13, DV-04 | `uv run --locked --python 3.12 python dev.py test common` |
| r02-preparation | R02 | `src/lesson_registration/preparation/`, `fixtures/source/`, `tests/modules/preparation/` | PrepareInput→Preparation; AI 후보·근거·누락/충돌 검사; 12/4 인계 후보, 실제 모델/역량 확인; CS-01, CS-02; AT-01, T5-08, T6-02 | `uv run --locked --python 3.12 python dev.py test r02-preparation` |
| r03-app | R03 | `src/lesson_registration/app/`, `tests/modules/app/` | H1~H9·CO·KNOW·STORE·RESULT; 원자 수락/admit/observe/fence와 API; 별도 브라우저·PREP 구현 제외; CS-01, CS-02, CS-03, CS-05, CS-06; T5-01, T5-05, T5-06, T5-11, T5-12, T6-01, DV-01 | `uv run --locked --python 3.12 python dev.py test r03-app` |
| r04-web | R04 | `web/`, `tests/modules/web/` | H1~H9 및 Viewer의 소비자; 화면·접속/승인/결과 UI; 서버·remote 구현 제외; CS-02, CS-03, CS-04, CS-06; AT-02, T5-05, T6-02, DV-05 | `uv run --locked --python 3.12 python dev.py test r04-web` |
| r04-soomgo | R04 | `src/lesson_registration/platforms/soomgo/`, `fixtures/platforms/soomgo/`, `tests/modules/soomgo/` | 숨고 adapter 및 합성 플랫폼 페이지/fixture; 서비스 설정 관측; 원격 runtime·공통 상태 변경 금지; CS-01, CS-05, CS-06; AT-05, T5-13, DV-03, DV-04 | `uv run --locked --python 3.12 python dev.py test r04-soomgo` |
| r05-remote | R05 | `src/lesson_registration/remote/`, `tests/modules/remote/` | I3/I4 facade·runtime gateway·viewer client·STORE 호출; 실제 플랫폼별 업무 규칙 제외; CS-04, CS-05, CS-07; AT-02, AT-03, T5-02, T5-12, DV-02, DV-05 | `uv run --locked --python 3.12 python dev.py test r05-remote` |
| r05-kmong | R05 | `src/lesson_registration/platforms/kmong/`, `fixtures/platforms/kmong/`, `tests/modules/kmong/` | 크몽 adapter 및 합성 플랫폼 페이지/fixture; 접수 readback; runtime·공통 상태 변경 금지; CS-01, CS-05, CS-06; AT-04, T5-13, DV-03, DV-04 | `uv run --locked --python 3.12 python dev.py test r05-kmong` |

공통 파일은 R01 소유; 플랫폼 상위 `__init__.py` 포함. 각 팀원은 자기 디렉터리만 수정. 공통 계약/의존성 변경은 R01에게 제안. 정식 TASK를 확인하고 자기 작업 브랜치에서 진행한다. 브랜치는 활성화 커밋을 기준으로 생성한다. R01에게 크몽 구현을 자동 인계하지 않는다.

## 로컬 실행

PD-01~08 방향 및 초기 공통 제품 lock을 적용한다. Python 3.12 / Ubuntu 24.04에서 [최소 기술 검증](evidence/physical-ci-20261125.json)이 통과했다. 실제 제품 구현과 담당자 OS 검증은 별도. 새 checkout마다 별도 .venv와 임시 실행 상태.

```sh
cd product/lesson-registration
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py doctor
uv run --locked --python 3.12 python dev.py smoke
uv run --locked --all-groups --python 3.12 python dev.py test all
```

### 담당자별 의존성 그룹

- 기본 설치: jsonschema 4.25.1; R02 등 별도 그룹이 필요 없으면 기본 명령 사용.
- R03 app/API: `uv sync --locked --python 3.12 --group app --group verification`, `uv run --locked --group app --group verification python dev.py test r03-app`.
- R05 remote: `uv sync --locked --python 3.12 --group remote`, `uv run --locked --group remote python -m playwright install chromium`, `uv run --locked --group remote python dev.py test r05-remote`. Linux 시스템 의존성이 없으면 지원 Ubuntu 24.04에서 `uv run --locked --group remote python -m playwright install --with-deps chromium` 사용. 브라우저 시험이 필요한 다른 담당자도 remote 그룹 사용. 실제 서비스 접근 금지.
- 전체 환경: `uv sync --locked --all-groups --python 3.12`. 브라우저 제품 시험은 해당 브라우저 설치 필요. [독립 기술 probe](evidence/probe_physical.py)는 `uv run --locked --all-groups python evidence/probe_physical.py`로 재현한다. AI SDK/Node 프런트 의존성은 담당자 제안 및 검토 후 별도 반영.
- [세부 공동 경계 협의](contracts/INTERFACE-REVIEW.md) 기준으로 기존 PLAN에 적용 SHA, 호환/변경 요청, 시험 결과를 기록한다.

UI 팀: 별도 터미널에서 `uv run --locked --python 3.12 python dev.py serve api --platform soomgo --port 0` (또는 kmong). 출력한 loopback URL을 UI 개발 설정으로 전달. `/_dev/fixtures`에서 정확한 요청/응답 조회. H1~H9는 합성 replay이며 고정 입력 외에는 거절한다; multipart/임의 수정/상태 전이 구현 없음. 브라우저 UI 통합의 실제 CORS/동일 origin 구성은 R04/R03의 제품 개발에서 검증한다.

원격 팀: `uv run --locked --python 3.12 python dev.py serve mock --port 0` 출력 URL의 `/mock`에서 합성 sign-in, 합성 값 저장, 독립 receipt 확인. 실제 플랫폼 모의 페이지가 아니며 원격 실행기 보안도 입증하지 않는다. 플랫폼 담당자는 자기 플랫폼 mock 및 fixture를 직접 구체화한다. R02·R03·플랫폼 팀의 공통 의존성 대체는 `dev.replay(platform, case, value)`를 사용하고, 정상·누락·unknown의 실제 구현 시험을 추가한다.

`python dev.py check-changes <package> --base <승인된-제품-기준-commit>`는 해당 패키지 소유 경로만 변경했는지 검사한다. R04/R05는 패키지별 분리 브랜치가 기본 후보. R01은 통합 브랜치에서 각 모듈의 변경을 검토. TASK 배정 범위 내에서만 실행하며 결과는 구현 근거와 구별한다.

## 격리와 검증의 한계

- 포트 0, 127.0.0.1만 사용. DB·로그·브라우저 프로필은 각 테스트의 임시 경로 또는 .local/에 저장하고 커밋하지 않는다. 실제 credentials/외부 접속 금지.
- 제품의 실제 보안 경계·승인·중복 방지·DB 트랜잭션·LLM·브라우저 제어·실플랫폼 성공은 이 bootstrap으로 입증되지 않는다.
- 기존 22개 제품 수용 시험은 미실행. bootstrap 시험은 경로/fixture/replay의 연결 확인일 뿐. 실제 기능 담당자가 자신의 단위/계약 시험을 추가하고, R01은 독립 구현이 연결된 동일 후보로 통합 검증한다.
- 검토 결과 문제가 있으면 accepted schema/profile/ports를 수정하고 pin, fixture, 시험을 함께 갱신한다. 변경 대상 추적은 기존 IT-19 및 V0.9 인덱스 참조.

## 배정 현황

| TASK | 담당 | 패키지 | 브랜치 |
| --- | --- | --- | --- |
| [TASK-048](../../docs/artifacts/tasks/TASK-048.json) | R01 | common | r01/product-integration |
| [TASK-049](../../docs/artifacts/tasks/TASK-049.json) | R02 | r02-preparation | r02/product-preparation |
| [TASK-050](../../docs/artifacts/tasks/TASK-050.json) | R03 | r03-app | r03/product-app |
| [TASK-051](../../docs/artifacts/tasks/TASK-051.json) | R04 | r04-web | r04/product-web |
| [TASK-052](../../docs/artifacts/tasks/TASK-052.json) | R04 | r04-soomgo | r04/product-soomgo |
| [TASK-053](../../docs/artifacts/tasks/TASK-053.json) | R05 | r05-remote | r05/product-remote |
| [TASK-054](../../docs/artifacts/tasks/TASK-054.json) | R05 | r05-kmong | r05/product-kmong |

공통 bootstrap CI는 통과했다. R05는 수신/7근무일 추정 보고. 다른 담당자 수신·공수, 담당자별 환경 및 실제 22개 제품 시험은 별도 확인/미실행. TASK 결과 갱신은 제품 경로 소유권 검사와 분리한 문서 갱신으로 처리한다.

## 공통 기준선 갱신 확인 (2026-11-25)

[공통 물리 방향](contracts/PHYSICAL-BINDING.json) · [잠정 WBS](../../docs/artifacts/planning/lesson-registration-20261123/wbs-v0.6-candidate.json) · [R01 PLAN](evidence/PLAN.md). 제품 pyproject.toml/uv.lock이 초기 공통 환경의 정본이다. 후보 환경은 이력 전용. R05 수신 확인 및 7근무일 추정 보고; 타 owner 공수/PLAN 별도 확인.

팀원은 main에 통합된 공통 기준만 사용한다. 자신의 변경을 먼저 커밋/보존한 뒤 `git fetch origin`, `git merge origin/main`으로 공통 변경을 병합한다. 충돌 시 강제 reset/rebase하지 말고 관련 owner/R01에게 공유한다. 적용한 main SHA를 PLAN에 기록하고 갱신된 제품 lock으로 `uv sync --locked --python 3.12`, `uv run --locked --python 3.12 python dev.py doctor`, `uv run --locked --python 3.12 python dev.py test <package>`, `uv run --locked --python 3.12 python dev.py check-changes <package> --base <적용한-main-SHA>` 실행. 공동 계약 이견은 signature/예제/시험으로 반환한다. 팀원 브랜치를 강제로 갱신하지 않는다.

## 실제 합성 API 및 제품 수용 검증 (11/25)

R03의 [Mock API 실행기](tests/modules/app/README.md)는 main에 반영되었다. 기존 `dev.py serve api` 고정 replay와 구분한다. 아래 명령으로 실제 FastAPI/SQLite + 명시적 합성 provider를 시작한다(실제 AI/Viewer/플랫폼 없음).

```sh
uv run --locked --group app --group verification python tests/modules/app/mock_server.py --platform soomgo --origin http://localhost:8080
```

출력된 loopback URL, 정확한 UI origin, 합성 owner 헤더로 R04가 실제 HTTP 연동. [제품 수용 시험 실행기](evidence/PRODUCT-GATE.md)는 pinned 22개 gate와 합성 supporting probe를 분리. 실제 제품 전체 case 0개; preflight 통과만으로 제품 성공 아님. 담당자 진행/공수는 [팀 근거](evidence/team-checkpoint-20261125.json) 참조.
