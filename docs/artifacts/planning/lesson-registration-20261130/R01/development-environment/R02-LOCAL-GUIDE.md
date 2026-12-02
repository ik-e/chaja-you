# R02 개발환경 안내 — 데이터·정보 준비

> [현행 공통 개발 기준](DEV-BASELINE-20261202.md) 우선. RB-03의 변경 영향 및 미합의 IF 확인, 현재 Phase/TASK·소유 경계 준수. 기존 재현 명령은 구 제품용이며 실제 로컬 PASS 또는 신규 구현 승인 아님.
2026-12-02 / **준비용, 구현자 PLAN 및 로컬 검증 대기**. 신규 기술 선택은 담당자. [공통 구축 절차](LOCAL-SETUP.md) · [전체 참조/경로 지도](DEVELOPER-REFERENCE-MAP.md) · [환경 확인 원장](LOCAL-READINESS.json).
## 1. 참조
기존 main 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8; 고정 상세 설계 기준 (RB-03) d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) 및 활성 Phase/TASK 확인. 아래 파일은 해당 역할 우선 순위; 최종 설계 승인/새 TASK 아님. 공통 코드 출발점 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 기존 main/source ref는 재현 근거.
- [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json)
- [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql)
- [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json)
- [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json)
기존 참고 구현·실험:
- [src/lesson_registration/preparation/provider.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/provider.py) — 기존 PreparationProvider.prepare
- [src/lesson_registration/preparation/deadline.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/deadline.py) — timeout 후보
- [src/lesson_registration/preparation/openai_extractor.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/openai_extractor.py) — 모델 호출 경계
- [fixtures/source/preparation-cases.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/source/preparation-cases.json) — 합성 원본/준비
- [fixtures/source/model-evaluation-cases.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/source/model-evaluation-cases.json) — 합성 평가
- [tests/modules/preparation/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/preparation/PLAN.md) — 기존 계획과 실패 근거
- [evidence/OPENAI-EXPERIMENT.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/evidence/OPENAI-EXPERIMENT.md) — 실제 모델 호출 통제
## 2. 물리 경로
### r02-preparation
기존 source ref: `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `src/lesson_registration/preparation/` · `fixtures/source/` · `tests/modules/preparation/`. PLAN: `tests/modules/preparation/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py test r02-preparation
```
기존 실행: No standalone server needed for legacy unit tests; fake extractor injected by tests.. 범위: legacy independent module; no paid model.
preparation + fixtures/source + tests/modules/preparation. 신규 DB 작업이 필요하면 공동 결정 전 별도 합성 probe, 기존 R03 소유 코드에 쓰지 않음.
## 3. 연결 및 변화 영향
- IF-02: R02 → R03; 3 copies; exact command key; field proof; ownership; retirement; DDL/sample and scoped write/receipt/CAS/retirement tests; R02/R03 write-path responsibility pending
- IF-03: R02 → R03; I2 prepared fields/required/origin/issue; partial PATCH vs explicit CLEAR; stale/timeout; provider injection + exact mock input/output + preservation/error
- IF-04: R05 → R02; I1 verified registry/profile rules and native account/target scope, evidence, units; pinned rule examples/identity/field evidence; R04 for Soomgo-specific inputs; no live activation
- IF-07: R02 → R04; I2-derived projected requirements and exact field issue/correction, UI input preservation; R03 HTTP is actual transport; compare prepared fields/blocked state and preserve input
- IF-08: R03 → R02/R04/R05; I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06; end-state/proof fixtures; exact target fields, no result replay, ACTUAL/MOCK separate
기존 preparation/provider.py와 source fixtures의 fake extractor부터 검증. model_smoke.py 등 실제 모델 호출 금지(별도 승인). PostgreSQL은 목표로 유지하되 설치/driver/테스트 선택은 R02/R03 협의. R02 데이터 의미·제약·준비 로직, R03 기존 app/store 쓰기 책임; 새 DB 파일 소유권 합의 필요.
## 4. 역할별 확인
누락·충돌/가격 단위/정확 필드, 부분 PATCH와 CLEAR, timeout 및 늦은 결과 보존, 3본/영수증/DDL 정합성. R03/R04/R05용 입력·출력 fixture와 인계(부재 전 가능한 범위).
## 5. 담당자 계획 반환 (작성/실행 전)
- 기준 commit, package/TASK, OS 및 도구/버전, 실제 cwd의 repo-relative 위치:
- 설치 명령, run/healthcheck/stop 명령 및 종료 확인:
- 로컬 포트/origin, DB/파일/브라우저 profile 및 임시 경로, 초기화/정리:
- 설정 키 이름/필수 여부 및 기본 mock 값 (secret 값 금지):
- 독립 fixture/stub, 제공/소비 계약 및 변경 필요:
- 시험 명령·기대·실제 결과 PASS/FAIL/NOT_RUN·근거/막힘:
- 변경 파일의 owner 확인 및 공유 변경 협의:
현재 이 안내에서 실제 팀원 PC 설치/실행/시험 없음. 과거 브랜치 통과 기록을 이 환경 PASS로 사용 금지. 새 stack·신규 코드는 담당자가 별도 계획하고 구현 배정 후 실행.
