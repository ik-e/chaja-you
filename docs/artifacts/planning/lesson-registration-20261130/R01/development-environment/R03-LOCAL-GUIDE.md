# R03 개발환경 안내 — API·시스템 동작·저장

> [현행 공통 개발 기준](DEV-BASELINE-20261202.md) 우선. RB-03의 변경 영향 및 미합의 IF 확인, 현재 Phase/TASK·소유 경계 준수. 기존 재현 명령은 구 제품용이며 실제 로컬 PASS 또는 신규 구현 승인 아님.
2026-12-02 / **준비용, 구현자 PLAN 및 로컬 검증 대기**. 신규 기술 선택은 담당자. [공통 구축 절차](LOCAL-SETUP.md) · [전체 참조/경로 지도](DEVELOPER-REFERENCE-MAP.md) · [환경 확인 원장](LOCAL-READINESS.json).
## 1. 참조
기존 main 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8; 고정 상세 설계 기준 (RB-03) d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) 및 활성 Phase/TASK 확인. 아래 파일은 해당 역할 우선 순위; 최종 설계 승인/새 TASK 아님. 공통 코드 출발점 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 기존 main/source ref는 재현 근거.
- [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json)
- [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)
- [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json)
- [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql)
- [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json)
- [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json)
기존 참고 구현·실험:
- [src/lesson_registration/app/http/api.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/http/api.py) — 기존 HTTP 진입
- [src/lesson_registration/app/coordinator.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/coordinator.py) — 업무 조정
- [src/lesson_registration/app/knowledge.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/knowledge.py) — I1 registry
- [src/lesson_registration/app/result.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/result.py) — I5 기존 evaluator
- [src/lesson_registration/app/store/atomic.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/store/atomic.py) — SQLite 원자 처리
- [src/lesson_registration/app/http/viewer_composition.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/http/viewer_composition.py) — Viewer와 own identity 조립
- [tests/modules/app/mock_server.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/app/mock_server.py) — 독립 HTTP mock
- [src/lesson_registration/app/lessons.py](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/lessons.py) — 레슨 API 고유 구현, 전환 조건 검토
- [src/lesson_registration/app/http/lessons.py](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/http/lessons.py) — 고유 HTTP route
- [tests/modules/app/PLAN.md](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/tests/modules/app/PLAN.md) — L1~L8 검증과 미검증
## 2. 물리 경로
### r03-app
기존 source ref: `d36ef0255e653824f21695e70aa13b52346204e8`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `src/lesson_registration/app/` · `tests/modules/app/`. PLAN: `tests/modules/app/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12 --group app --group verification
uv run --locked --python 3.12 --group app --group verification python dev.py test r03-app
```
기존 실행: uv run --locked --python 3.12 --group app --group verification python tests/modules/app/mock_server.py --platform kmong --origin http://localhost:5173. 범위: legacy app HTTP/SQLite, synthetic providers; app branch and main each tested separately.
app/ + tests/modules/app/; R02/R05 의존성은 explicit fake injection; R04 HTTP contract 제공. DB write boundary와 local db reset/lock protocol 계획.
## 3. 연결 및 변화 영향
- IF-01: R03 → R04; A/W routes + exchange schema; Problem; receipt vs current; 0/partial accepted; server fixture HTTP contract then consumer test
- IF-02: R02 → R03; 3 copies; exact command key; field proof; ownership; retirement; DDL/sample and scoped write/receipt/CAS/retirement tests; R02/R03 write-path responsibility pending
- IF-03: R02 → R03; I2 prepared fields/required/origin/issue; partial PATCH vs explicit CLEAR; stale/timeout; provider injection + exact mock input/output + preservation/error
- IF-05: R05 → R03; I4 immutable accepted scope, READ vs WRITE, permits, dispatch, actual attempt, independent observation; synthetic execution+effect/unknown/no duplicate+fence; no direct product writer
- IF-06: R05 → R03/R04; I3/W03 exact generation, current owner/same origin, memory-only grant, CLOSED/BLOCKED unusable vs cleanup; attach/finish/revoke/detach race, no grant URL/secret, old gen deny
- IF-08: R03 → R02/R04/R05; I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06; end-state/proof fixtures; exact target fields, no result replay, ACTUAL/MOCK separate
기존 main과 d36ef025 app ref를 별개 checkout에서 비교한다. mock_server는 실제 HTTP/임시 SQLite, fake providers, Viewer 없음. 최신 40 API 및 9관계에 기존 H1~H9·L1~L8을 자동 대응하지 않음. PostgreSQL driver/tx/이관은 R02와 구현 계획에 명시.
## 4. 역할별 확인
정확 과거 receipt vs current draft, 확정/폐기 분리, target/field evidence, 종료 및 보존, 부분 수락/환경/불명 재실행 차단. Mock API origin 및 failure injection, 56/57 기존 부분 수정 실패 대조.
## 5. 담당자 계획 반환 (작성/실행 전)
- 기준 commit, package/TASK, OS 및 도구/버전, 실제 cwd의 repo-relative 위치:
- 설치 명령, run/healthcheck/stop 명령 및 종료 확인:
- 로컬 포트/origin, DB/파일/브라우저 profile 및 임시 경로, 초기화/정리:
- 설정 키 이름/필수 여부 및 기본 mock 값 (secret 값 금지):
- 독립 fixture/stub, 제공/소비 계약 및 변경 필요:
- 시험 명령·기대·실제 결과 PASS/FAIL/NOT_RUN·근거/막힘:
- 변경 파일의 owner 확인 및 공유 변경 협의:
현재 이 안내에서 실제 팀원 PC 설치/실행/시험 없음. 과거 브랜치 통과 기록을 이 환경 PASS로 사용 금지. 새 stack·신규 코드는 담당자가 별도 계획하고 구현 배정 후 실행.
