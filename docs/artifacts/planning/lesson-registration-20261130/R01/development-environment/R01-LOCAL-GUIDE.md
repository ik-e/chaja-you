# R01 개발환경 안내 — 공통 환경·통합

> [현행 공통 개발 기준](DEV-BASELINE-20261202.md) 우선. RB-03의 변경 영향 및 미합의 IF 확인, 현재 Phase/TASK·소유 경계 준수. 기존 재현 명령은 구 제품용이며 실제 로컬 PASS 또는 신규 구현 승인 아님.
2026-12-02 / **준비용, 구현자 PLAN 및 로컬 검증 대기**. 신규 기술 선택은 담당자. [공통 구축 절차](LOCAL-SETUP.md) · [전체 참조/경로 지도](DEVELOPER-REFERENCE-MAP.md) · [환경 확인 원장](LOCAL-READINESS.json).
## 1. 참조
기존 main 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8; 고정 상세 설계 기준 (RB-03) d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) 및 활성 Phase/TASK 확인. 아래 파일은 해당 역할 우선 순위; 최종 설계 승인/새 TASK 아님. 공통 코드 출발점 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 기존 main/source ref는 재현 근거.
- [README.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md)
- [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)
- [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json)
- [validate-v03.py](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/validate-v03.py)
- [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json)
기존 참고 구현·실험:
- [WORKSPACE.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/WORKSPACE.json) — 기존 package 경계
- [contracts/interfaces.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/interfaces.py) — 기존 공유 Protocol
- [contracts/validation.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/validation.py) — 기존 계약 검사
- [src/lesson_registration/composition/wiring.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/composition/wiring.py) — Provider 주입·조립
- [dev.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/dev.py) — 기존 실행/소유권 검사
- [evidence/PRODUCT-GATE.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/evidence/PRODUCT-GATE.md) — 수용 검증과 supporting test 구분
## 2. 물리 경로
### common
기존 source ref: `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `WORKSPACE.json` · `README.md` · `dev.py` · `pyproject.toml` · `uv.lock` · `.gitignore` · `contracts/` · `src/lesson_registration/__init__.py` · `src/lesson_registration/composition/` · `fixtures/shared/` · `tests/contract/` · `tests/integration/` · `stubs/` · `evidence/` · `src/lesson_registration/platforms/__init__.py` · `AGENTS.md` · `WORK-PACKAGES.md`. PLAN: `evidence/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py test common
```
기존 실행: uv run --locked --python 3.12 python dev.py smoke. 범위: bootstrap only.
공통 test runner, shared fixture/stub, composition, pinned design 참조. 통합 실행은 승인된 동일 후보만.
## 3. 연결 및 변화 영향
- R01은 전체 I1~I5/IF-01~08와 공유 계약/설정/의존성/fixture/조립에 대한 변경 관리. 개별 구현 소유자는 해당 영향 확인.
공유 WORKSPACE/계약/fixture/stub/composition/runner/CI는 R01 조정. 개별 모듈 기술을 선정하지 않음. 기존 bootstrap과 최신 설계 공식 validator, 제품 수용 시험을 별도 결과로 기록. 신규 공통 baseline과 setup 문서 갱신은 팀 계획/ACK 후. 기존 22 gate는 이전 기준, 158 집중 회귀는 공식 validator 아님.
## 4. 역할별 확인
공통 reference pin·owner path, smoke replay, package별 setup/run/test/stop, 명시 의존성 주입 및 영향 검토. R02/R03 DB 경계 승인 확인.
## 5. 담당자 계획 반환 (작성/실행 전)
- 기준 commit, package/TASK, OS 및 도구/버전, 실제 cwd의 repo-relative 위치:
- 설치 명령, run/healthcheck/stop 명령 및 종료 확인:
- 로컬 포트/origin, DB/파일/브라우저 profile 및 임시 경로, 초기화/정리:
- 설정 키 이름/필수 여부 및 기본 mock 값 (secret 값 금지):
- 독립 fixture/stub, 제공/소비 계약 및 변경 필요:
- 시험 명령·기대·실제 결과 PASS/FAIL/NOT_RUN·근거/막힘:
- 변경 파일의 owner 확인 및 공유 변경 협의:
현재 이 안내에서 실제 팀원 PC 설치/실행/시험 없음. 과거 브랜치 통과 기록을 이 환경 PASS로 사용 금지. 새 stack·신규 코드는 담당자가 별도 계획하고 구현 배정 후 실행.
