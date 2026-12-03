# R05 개발환경 안내 — 원격 Runtime·크몽

> [현행 공통 개발 기준](DEV-BASELINE-20261202.md) 우선. RB-03의 변경 영향 및 미합의 IF 확인, 현재 Phase/TASK·소유 경계 준수. 기존 재현 명령은 구 제품용이며 실제 로컬 PASS 또는 신규 구현 승인 아님.
2026-12-02 / **준비용, 구현자 PLAN 및 로컬 검증 대기**. 신규 기술 선택은 담당자. [공통 구축 절차](LOCAL-SETUP.md) · [전체 참조/경로 지도](DEVELOPER-REFERENCE-MAP.md) · [환경 확인 원장](LOCAL-READINESS.json).
## 1. 참조
기존 main 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8; 고정 상세 설계 기준 (RB-03) d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) 및 활성 Phase/TASK 확인. 아래 파일은 해당 역할 우선 순위; 최종 설계 승인/새 TASK 아님. 공통 코드 출발점 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 기존 main/source ref는 재현 근거.
- [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json)
- [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json)
- [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)
기존 참고 구현·실험:
- [src/lesson_registration/remote/runtime.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/runtime.py) — RemoteRuntime 인증·실행
- [src/lesson_registration/remote/gateway.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/gateway.py) — ExecutionGateway/BoundGateway
- [src/lesson_registration/remote/transport.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/transport.py) — Viewer HTTP/WS router
- [src/lesson_registration/remote/viewer.js](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/viewer.js) — Viewer client module
- [tests/modules/remote/PLAN.md](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/tests/modules/remote/PLAN.md) — 원격 mock 검증
- [src/lesson_registration/platforms/kmong/runtime_binding.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/src/lesson_registration/platforms/kmong/runtime_binding.py) — mock_runtime_binding
- [src/lesson_registration/platforms/kmong/profile.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/src/lesson_registration/platforms/kmong/profile.py) — mock profile
- [fixtures/platforms/kmong/mock_kmong.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py) — 모의 사이트
- [tests/modules/kmong/PLAN.md](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/tests/modules/kmong/PLAN.md) — 크몽 조합 검증
- [contracts/SESSION-SECURITY.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/SESSION-SECURITY.md) — 접근/비밀/폐기 기존 제약
## 2. 물리 경로
### r05-remote
기존 source ref: `cdaf044604c27256e55b25b2396e4171029322d1`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `src/lesson_registration/remote/` · `tests/modules/remote/`. PLAN: `tests/modules/remote/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12 --all-groups
uv run --locked --python 3.12 --all-groups python -m playwright install chromium
uv run --locked --python 3.12 --all-groups python dev.py test r05-remote
```
기존 실행: uv run --locked --python 3.12 python dev.py serve mock --port 0. 범위: legacy separate runtime branch, browser+mock; neutral bootstrap server is not a full runtime.

### r05-kmong
기존 source ref: `52fe04091c4586f1e9aaa00058849b115bf9a39d`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `src/lesson_registration/platforms/kmong/` · `fixtures/platforms/kmong/` · `tests/modules/kmong/`. PLAN: `tests/modules/kmong/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12 --all-groups
uv run --locked --python 3.12 --all-groups python -m playwright install chromium
uv run --locked --python 3.12 --all-groups python dev.py test r05-kmong
```
기존 실행: Use adapter-owned fixtures/platforms/kmong/mock_kmong.py via tests; no live site.. 범위: legacy separate adapter branch; cross-branch combination is separate.
remote/ + tests/modules/remote/, kmong src/lesson_registration/platforms/kmong/ + fixtures/platforms/kmong/ + tests/modules/kmong/. mock platform only, browser install/version/OS 기록.
## 3. 연결 및 변화 영향
- IF-04: R05 → R02; I1 verified registry/profile rules and native account/target scope, evidence, units; pinned rule examples/identity/field evidence; R04 for Soomgo-specific inputs; no live activation
- IF-05: R05 → R03; I4 immutable accepted scope, READ vs WRITE, permits, dispatch, actual attempt, independent observation; synthetic execution+effect/unknown/no duplicate+fence; no direct product writer
- IF-06: R05 → R03/R04; I3/W03 exact generation, current owner/same origin, memory-only grant, CLOSED/BLOCKED unusable vs cleanup; attach/finish/revoke/detach race, no grant URL/secret, old gen deny
- IF-08: R03 → R02/R04/R05; I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06; end-state/proof fixtures; exact target fields, no result replay, ACTUAL/MOCK separate
main placeholder 대신 remote cdaf0446, kmong 52fe0409 별도 ref에서 재현. 합성 사이트·BrowserContext 및 실제 브라우저 시험 구분. 동일 브랜치 조합은 별도 승인된 integration tree에서 수행. 예전 auth token/auto-start/cancel 정책은 신규 V0.3와 대조. 실제 외부 로그인/계정/유료 실행 금지.
## 4. 역할별 확인
I3 exact owner/access/generation, same-origin memory-only viewer, detach/finish/revoke, cleanup proof, I4 READ-only/permit/dispatch/unknown 및 독립 readback, prior_query_ref. PID/profile/DB/port cleanup, 실제 HOLD.
## 5. 담당자 계획 반환 (작성/실행 전)
- 기준 commit, package/TASK, OS 및 도구/버전, 실제 cwd의 repo-relative 위치:
- 설치 명령, run/healthcheck/stop 명령 및 종료 확인:
- 로컬 포트/origin, DB/파일/브라우저 profile 및 임시 경로, 초기화/정리:
- 설정 키 이름/필수 여부 및 기본 mock 값 (secret 값 금지):
- 독립 fixture/stub, 제공/소비 계약 및 변경 필요:
- 시험 명령·기대·실제 결과 PASS/FAIL/NOT_RUN·근거/막힘:
- 변경 파일의 owner 확인 및 공유 변경 협의:
현재 이 안내에서 실제 팀원 PC 설치/실행/시험 없음. 과거 브랜치 통과 기록을 이 환경 PASS로 사용 금지. 새 stack·신규 코드는 담당자가 별도 계획하고 구현 배정 후 실행.
