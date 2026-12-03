# 개발 작업 환경 준비 — 범위 재정의

> **현행 공통 기준:** [DEV-BASELINE-20261202](DEV-BASELINE-20261202.md). RB-03 고정 설계와 코드 출발점, 개발·배포 기본 방향은 이 기준을 우선한다. 아래의 기존 자산·실행 예시 및 과거 검증 기록은 재현 근거이며 신규 제품 실행 승인이나 검증 완료를 뜻하지 않는다.

2026-12-02 / DEV-WORKSPACE-PREP-20261202 / 준비 후보. 기술 선정이나 구현 착수 승인 아님.

R01 지시: 기술·세부 구현은 구현자가 계획한다. 공통 개발환경은 각자가 참고해야 할 자료, 로컬 작업 공간, 정확한 물리 경로, 소유권, 상호 계약과 변경 영향, 설치·실행·검증 안내를 정리한다. [기존 조사](ASSET-REVIEW-20261202.md)의 후속 기술 선정 중심 순서는 대체하되 조사 근거는 보존한다.

## 1. 참조
기존 제품 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8, 통합 상세 설계 기준 d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) → [CURRENT](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/docs/artifacts/state/current.json) → 활성 Phase·본인 TASK/intent → [통합 설계 README](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) → 관련 계약·기존 코드·실험. main의 활성 TASK-055~059, PHASE-20261126-01 확인. 기존 048~054는 과거 배정이며 자동 활성화 금지. 공통 코드 출발점은 현행 기준 문서 참조; 신규 구현 TASK 활성화 별도. 이전 설계/PoC는 참고 근거일 뿐 현재 요구사항 아님.
| 담당 | 우선 검토할 설계 |
|---|---|
| R01 | [README.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) · [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) · [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json) |
| R02 | [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) · [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) · [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) · [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) |
| R03 | [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) · [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) · [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) · [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) |
| R04 | [R04-INTERACTION-CHECKLIST.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) · [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) · [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) |
| R05 | [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) · [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) · [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) · [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) |

## 2. 로컬 작업 공간 후보
절대 경로는 팀원 PC에 맞게 선택. 기존 변경을 먼저 보존하고 git status 확인. 기존 checkout 루트에서 이름 충돌이 없을 경우:
```sh
git fetch origin
git worktree add --detach ../chaja-you-design d81081486b7f14b277c367d5b1fdac882022b247
git worktree add --detach ../chaja-you-base 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8
```
design은 읽기 전용으로 취급할 검토 후보, base는 기존 제품 재현용. 승인된 새 구현 공통 SHA/배정 이후 package별 별도 branch/worktree. 기존 owner branch를 삭제·강제 reset·일괄 병합하지 않음.
기존 환경만 재현: product/lesson-registration에서 uv sync --locked --python 3.12, uv run --locked --python 3.12 python dev.py doctor, uv run --locked --python 3.12 python dev.py test <package>. app/remote/verification group은 기존 README 참고. 기존 doctor는 구 pin 확인이며 V0.3 검증 아님. 각 구현자는 신규 기술/의존성/OS 전제/설치·실행·중지·시험 명령을 PLAN에 작성; 공통 변경만 영향 담당자와 협의. .venv/ 및 .local/은 checkout별 격리. .local/config, db, logs, browser 후보, 포트/DB/프로필 충돌 방지. 실제 자격증명·로그·브라우저 상태 커밋 금지. 실제 외부/유료 호출 HOLD. PostgreSQL 기존 목표 유지, 설치/driver/실행 방법은 담당자가 계획.

## 3. 물리 경로
기존 main WORKSPACE.json의 경로를 우선 재사용하는 후보. repo-root 기준.
| package | owner | 경로 | PLAN |
|---|---|---|---|
| common | R01 | `product/lesson-registration/WORKSPACE.json` · `product/lesson-registration/README.md` · `product/lesson-registration/dev.py` · `product/lesson-registration/pyproject.toml` · `product/lesson-registration/uv.lock` · `product/lesson-registration/.gitignore` · `product/lesson-registration/contracts/` · `product/lesson-registration/src/lesson_registration/__init__.py` · `product/lesson-registration/src/lesson_registration/composition/` · `product/lesson-registration/fixtures/shared/` · `product/lesson-registration/tests/contract/` · `product/lesson-registration/tests/integration/` · `product/lesson-registration/stubs/` · `product/lesson-registration/evidence/` · `product/lesson-registration/src/lesson_registration/platforms/__init__.py` · `product/lesson-registration/AGENTS.md` · `product/lesson-registration/WORK-PACKAGES.md` | `product/lesson-registration/evidence/PLAN.md` |
| r02-preparation | R02 | `product/lesson-registration/src/lesson_registration/preparation/` · `product/lesson-registration/fixtures/source/` · `product/lesson-registration/tests/modules/preparation/` | `product/lesson-registration/tests/modules/preparation/PLAN.md` |
| r03-app | R03 | `product/lesson-registration/src/lesson_registration/app/` · `product/lesson-registration/tests/modules/app/` | `product/lesson-registration/tests/modules/app/PLAN.md` |
| r04-web | R04 | `product/lesson-registration/web/` · `product/lesson-registration/tests/modules/web/` | `product/lesson-registration/tests/modules/web/PLAN.md` |
| r04-soomgo | R04 | `product/lesson-registration/src/lesson_registration/platforms/soomgo/` · `product/lesson-registration/fixtures/platforms/soomgo/` · `product/lesson-registration/tests/modules/soomgo/` | `product/lesson-registration/tests/modules/soomgo/PLAN.md` |
| r05-remote | R05 | `product/lesson-registration/src/lesson_registration/remote/` · `product/lesson-registration/tests/modules/remote/` | `product/lesson-registration/tests/modules/remote/PLAN.md` |
| r05-kmong | R05 | `product/lesson-registration/src/lesson_registration/platforms/kmong/` · `product/lesson-registration/fixtures/platforms/kmong/` · `product/lesson-registration/tests/modules/kmong/` | `product/lesson-registration/tests/modules/kmong/PLAN.md` |
R02 데이터 정의·DB 설계와 R03 기존 app/store/의 실행 저장 책임은 분리. 실제 DB 구현 파일의 책임은 R02/R03 합의 후 확정, 중복 DDL 정본/쓰기 경계 금지. 기존 R04 숨고 및 R05 remote/크몽 배정은 재사용 검토 근거, 신규 TASK 아님. 타 owner 경로와 공유 설정/lock/fixture/contract는 직접 수정 금지. 공유 파일은 R01과 영향 owner 확인. 기술 선택과 파일 소유권 변경은 구별.

## 4. 상호 영향
| 계약 | 제공→소비 | 확인 내용 |
|---|---|---|
| IF-01 | R03 → R04 | HTTP API, 오류, 영수증/현재값, 결과 |
| IF-02 | R02 → R03 | DB 구조·제약·저장·종료 |
| IF-03 | R02 → R03 | 정보 준비, 출처, 필드, 오류 |
| IF-04 | R05 → R02 | 외부 대상, 플랫폼 규칙, 증거 |
| IF-05 | R05 → R03 | 실행·READ/WRITE·효과·관측 |
| IF-06 | R05 → R03/R04 | 인증·Viewer·세대·폐기 |
| IF-07 | R02 → R04 | 입력 보존·보완·비교 |
| IF-08 | R03 → R02/R04/R05 | 결과·근거·후속 조회·집계 |
위 계약은 최신 후보, 직접 ACK 대기. 다음 단계에서 실제 경로별 import/call/API/schema/fixture/port 의존을 표시. data/API/오류/상태/권한/공통 dependency 변경은 관련 제공·소비자 확인. 각자 내부 구현·기술은 담당 경계 안에서 자율. independent mock/stub는 명시 주입, 통합은 동일 후보에서 검증.

## 5. 마무리할 준비 순서
(1) 담당자별 필수 참조 목록 및 기존 재사용 코드/실험 링크 (2) 물리 경로·쓰기 권한·공유 변경 영향 정리 및 R02/R03 DB 경계 확인 (3) 담당자 로컬 설정 및 실행/검증 계획 수집 (4) 공용 진입점과 setup/run/test/stop 안내·환경 예시·독립 mock 연결 (5) clean checkout 및 담당별 재현 (6) 최종 설계·배정·계약/경로 검사 동기화, 개발 기준선 배포.
실제 로컬 설치, 테스트, 신규 기술 선정, 코드/lock/CI, TASK 변경 없음. 기존 main 경로/설계 파일 목록을 읽고 구조만 정리함. 실제 개발환경 구축과 경로별 상세 의존성 확인은 후속 준비 단계.
