# R04 개발환경 안내 — UI/UX·숨고

> [현행 공통 개발 기준](DEV-BASELINE-20261202.md) 우선. RB-03의 변경 영향 및 미합의 IF 확인, 현재 Phase/TASK·소유 경계 준수. 기존 재현 명령은 구 제품용이며 실제 로컬 PASS 또는 신규 구현 승인 아님.
2026-12-02 / **준비용, 구현자 PLAN 및 로컬 검증 대기**. 신규 기술 선택은 담당자. [공통 구축 절차](LOCAL-SETUP.md) · [전체 참조/경로 지도](DEVELOPER-REFERENCE-MAP.md) · [환경 확인 원장](LOCAL-READINESS.json).
## 1. 참조
기존 main 16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8; 고정 상세 설계 기준 (RB-03) d81081486b7f14b277c367d5b1fdac882022b247. [AGENTS](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) 및 활성 Phase/TASK 확인. 아래 파일은 해당 역할 우선 순위; 최종 설계 승인/새 TASK 아님. 공통 코드 출발점 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`; 기존 main/source ref는 재현 근거.
- [R04-INTERACTION-CHECKLIST.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md)
- [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json)
- [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json)
- [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)
- [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json)
기존 참고 구현·실험:
- [web/app.js](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/app.js) — 화면 로직
- [web/api/client.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/api/client.py) — 구 HTTP client
- [web/index.html](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/index.html) — 화면 진입
- [tests/modules/web/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/web/PLAN.md) — 기존 UI 계획/검증
- [src/lesson_registration/platforms/soomgo/bridge.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/platforms/soomgo/bridge.py) — 숨고 gateway 연결
- [fixtures/platforms/soomgo/service_detail.html](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/platforms/soomgo/service_detail.html) — 합성 조회 화면
- [tests/modules/soomgo/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/soomgo/PLAN.md) — 숨고 독립 시험
## 2. 물리 경로
### r04-web
기존 source ref: `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `web/` · `tests/modules/web/`. PLAN: `tests/modules/web/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py test r04-web
```
기존 실행: Existing static view only; actual API base/same-origin proxy and no-success-on-network-error need owner plan.. 범위: legacy unit/markup and client tests; not browser E2E.

### r04-soomgo
기존 source ref: `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`. 쓰기 후보(제품 루트 기준, 새 배정 전에는 읽기/검토만): `src/lesson_registration/platforms/soomgo/` · `fixtures/platforms/soomgo/` · `tests/modules/soomgo/`. PLAN: `tests/modules/soomgo/PLAN.md`.
기존 환경 재현 (해당 ref의 제품 루트):
```sh
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py test r04-soomgo
```
기존 실행: Use synthetic gateway and files under fixtures/platforms/soomgo/; not actual site.. 범위: legacy independent adapter.
web/ + tests/modules/web/, 숨고 src/lesson_registration/platforms/soomgo/ + fixtures/platforms/soomgo/ + tests/modules/soomgo/. UI 실행 명령/port는 담당자 계획; mock API는 R03와 exact origin.
## 3. 연결 및 변화 영향
- IF-01: R03 → R04; A/W routes + exchange schema; Problem; receipt vs current; 0/partial accepted; server fixture HTTP contract then consumer test
- IF-06: R05 → R03/R04; I3/W03 exact generation, current owner/same origin, memory-only grant, CLOSED/BLOCKED unusable vs cleanup; attach/finish/revoke/detach race, no grant URL/secret, old gen deny
- IF-07: R02 → R04; I2-derived projected requirements and exact field issue/correction, UI input preservation; R03 HTTP is actual transport; compare prepared fields/blocked state and preserve input
- IF-08: R03 → R02/R04/R05; I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06; end-state/proof fixtures; exact target fields, no result replay, ACTUAL/MOCK separate
web/app.js 상대 fetch 및 오류 시 모의 성공 fallback이 존재. UI 단독 표시와 실제 API/browser E2E를 분리한다. API 주소 또는 same-origin 조립과 no-fake-success 테스트를 R03와 협의. 기존 Python client는 브라우저 JS 자체 연결이 아니다. Viewer mount/dispose는 R05와 exact protocol 확인. 숨고 기존 adapter는 별도 package.
## 4. 역할별 확인
정확 입력 보존/오류 위치, legacy NULL draft, 20/22만 저장 충돌, 0/부분 수락, ACTUAL/MOCK, auth block vs cleanup, 네트워크 실패가 성공으로 표시되지 않음. 숨고 readback 및 unknown.
## 5. 담당자 계획 반환 (작성/실행 전)
- 기준 commit, package/TASK, OS 및 도구/버전, 실제 cwd의 repo-relative 위치:
- 설치 명령, run/healthcheck/stop 명령 및 종료 확인:
- 로컬 포트/origin, DB/파일/브라우저 profile 및 임시 경로, 초기화/정리:
- 설정 키 이름/필수 여부 및 기본 mock 값 (secret 값 금지):
- 독립 fixture/stub, 제공/소비 계약 및 변경 필요:
- 시험 명령·기대·실제 결과 PASS/FAIL/NOT_RUN·근거/막힘:
- 변경 파일의 owner 확인 및 공유 변경 협의:
현재 이 안내에서 실제 팀원 PC 설치/실행/시험 없음. 과거 브랜치 통과 기록을 이 환경 PASS로 사용 금지. 새 stack·신규 코드는 담당자가 별도 계획하고 구현 배정 후 실행.
