# 담당자별 개발 참조·물리 작업 공간·연결 지도

> **현행 공통 기준:** [DEV-BASELINE-20261202](DEV-BASELINE-20261202.md). RB-03 고정 설계와 코드 출발점, 개발·배포 기본 방향은 이 기준을 우선한다. 아래의 기존 자산·실행 예시 및 과거 검증 기록은 재현 근거이며 신규 제품 실행 승인이나 검증 완료를 뜻하지 않는다.

2026-12-02 / DEV-REFERENCE-PATH-MAP-20261202
**준비용 고정 참조 및 정적 경로 지도. 팀 확인 대기.** 기술 선정·새 구현 배정·제품 전환 아님. [준비 범위](WORKSPACE-PREP-20261202.md) · [자산 조사](ASSET-REVIEW-20261202.md) · [기계 판독 원장](DEVELOPER-REFERENCE-MAP.json).
- 기존 제품: `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`; 통합 설계 기준: `d81081486b7f14b277c367d5b1fdac882022b247`. 기존 파일/호출은 재사용 검토 근거, 최신 V0.3 입력·출력은 후보 계약. 서로 동일하다고 보지 않는다.
- 작업 시작 공통: [AGENTS.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/AGENTS.md) → [CURRENT 원본](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/docs/artifacts/state/current.json) → [활성 Phase](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/docs/human/phase-intents/PHASE-20261126-01.md) → 실제 배정 TASK/intent → [V0.3 README](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) → [최신 보완](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/reviews-20261202/R01-R03-R05-REVIEW-INTAKE-RB02.md) → 아래 담당 자료. 활성 TASK-055~059, 과거 구현 TASK 자동 활성화 금지. 팀 최종 ACK/official validator 미완. 모든 사람에게 전체 설계·역사 읽기를 강제하지 않는다.
- 공통 제품 루트 `product/lesson-registration/`, 아래 src 단축 표기는 `product/lesson-registration/src/lesson_registration/` 기준. web/는 제품 루트 기준. 모든 실제 경로와 blob은 JSON에 고정. branch 표시 파일은 main에 있다고 가정하지 말 것.

# 1. 담당별 빠른 참조
## R01 — 공통 작업 환경·계약 관리·조립·수용 검증
설계 읽기 순서: [README.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) → [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) → [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) → [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) → [validate-v03.py](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/validate-v03.py) → [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json). 공통 README와 최신 closeout을 먼저 읽는다. 기존 실험 분류 E01~03, E13~18([자산 조사](ASSET-REVIEW-20261202.md)).
| 기존 참고 파일 | 활용 목적 |
|---|---|
| [WORKSPACE.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/WORKSPACE.json) | 기존 package 경계 |
| [contracts/interfaces.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/interfaces.py) | 기존 공유 Protocol |
| [contracts/validation.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/validation.py) | 기존 계약 검사 |
| [src/lesson_registration/composition/wiring.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/composition/wiring.py) | Provider 주입·조립 |
| [dev.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/dev.py) | 기존 실행/소유권 검사 |
| [evidence/PRODUCT-GATE.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/evidence/PRODUCT-GATE.md) | 수용 검증과 supporting test 구분 |
작업 package: `common`. 계획: `product/lesson-registration/evidence/PLAN.md` (remote/kmong PLAN은 기존 별도 브랜치에만 있음). 관련 IF: 전체 공통 계약 변경 및 통합.

## R02 — 정보 준비·데이터 의미·물리 데이터 제약 검토
설계 읽기 순서: [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) → [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) → [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) → [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) → [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) → [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json). 공통 README와 최신 closeout을 먼저 읽는다. 기존 실험 분류 E04~05, E13, E17([자산 조사](ASSET-REVIEW-20261202.md)).
| 기존 참고 파일 | 활용 목적 |
|---|---|
| [src/lesson_registration/preparation/provider.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/provider.py) | 기존 PreparationProvider.prepare |
| [src/lesson_registration/preparation/deadline.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/deadline.py) | timeout 후보 |
| [src/lesson_registration/preparation/openai_extractor.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/preparation/openai_extractor.py) | 모델 호출 경계 |
| [fixtures/source/preparation-cases.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/source/preparation-cases.json) | 합성 원본/준비 |
| [fixtures/source/model-evaluation-cases.json](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/source/model-evaluation-cases.json) | 합성 평가 |
| [tests/modules/preparation/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/preparation/PLAN.md) | 기존 계획과 실패 근거 |
| [evidence/OPENAI-EXPERIMENT.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/evidence/OPENAI-EXPERIMENT.md) | 실제 모델 호출 통제 |
작업 package: `r02-preparation`. 계획: `product/lesson-registration/tests/modules/preparation/PLAN.md` (remote/kmong PLAN은 기존 별도 브랜치에만 있음). 관련 IF: IF-02, IF-03, IF-04, IF-07, IF-08.

## R03 — 자체 API·업무 조정·상태·영속화·결과
설계 읽기 순서: [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) → [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) → [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) → [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) → [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) → [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) → [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) → [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json). 공통 README와 최신 closeout을 먼저 읽는다. 기존 실험 분류 E06~08, E13, E17([자산 조사](ASSET-REVIEW-20261202.md)).
| 기존 참고 파일 | 활용 목적 |
|---|---|
| [src/lesson_registration/app/http/api.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/http/api.py) | 기존 HTTP 진입 |
| [src/lesson_registration/app/coordinator.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/coordinator.py) | 업무 조정 |
| [src/lesson_registration/app/knowledge.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/knowledge.py) | I1 registry |
| [src/lesson_registration/app/result.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/result.py) | I5 기존 evaluator |
| [src/lesson_registration/app/store/atomic.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/store/atomic.py) | SQLite 원자 처리 |
| [src/lesson_registration/app/http/viewer_composition.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/app/http/viewer_composition.py) | Viewer와 own identity 조립 |
| [tests/modules/app/mock_server.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/app/mock_server.py) | 독립 HTTP mock |
| [src/lesson_registration/app/lessons.py](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/lessons.py) | 레슨 API 고유 구현, 전환 조건 검토 |
| [src/lesson_registration/app/http/lessons.py](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/http/lessons.py) | 고유 HTTP route |
| [tests/modules/app/PLAN.md](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/tests/modules/app/PLAN.md) | L1~L8 검증과 미검증 |
작업 package: `r03-app`. 계획: `product/lesson-registration/tests/modules/app/PLAN.md` (remote/kmong PLAN은 기존 별도 브랜치에만 있음). 관련 IF: IF-01, IF-02, IF-03, IF-05, IF-06, IF-08.

## R04 — 사용자 화면·API 소비·기존 숨고 어댑터
설계 읽기 순서: [R04-INTERACTION-CHECKLIST.md](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) → [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) → [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) → [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) → [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json). 공통 README와 최신 closeout을 먼저 읽는다. 기존 실험 분류 E09~10, E15, E17([자산 조사](ASSET-REVIEW-20261202.md)).
| 기존 참고 파일 | 활용 목적 |
|---|---|
| [web/app.js](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/app.js) | 화면 로직 |
| [web/api/client.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/api/client.py) | 구 HTTP client |
| [web/index.html](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/web/index.html) | 화면 진입 |
| [tests/modules/web/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/web/PLAN.md) | 기존 UI 계획/검증 |
| [src/lesson_registration/platforms/soomgo/bridge.py](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/src/lesson_registration/platforms/soomgo/bridge.py) | 숨고 gateway 연결 |
| [fixtures/platforms/soomgo/service_detail.html](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/fixtures/platforms/soomgo/service_detail.html) | 합성 조회 화면 |
| [tests/modules/soomgo/PLAN.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/tests/modules/soomgo/PLAN.md) | 숨고 독립 시험 |
작업 package: `r04-web`, `r04-soomgo`. 계획: `product/lesson-registration/tests/modules/web/PLAN.md`, `product/lesson-registration/tests/modules/soomgo/PLAN.md` (remote/kmong PLAN은 기존 별도 브랜치에만 있음). 관련 IF: IF-01, IF-06, IF-07, IF-08.

## R05 — 외부 인증·접근·원격 브라우저·크몽 어댑터
설계 읽기 순서: [contract-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) → [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) → [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) → [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) → [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json). 공통 README와 최신 closeout을 먼저 읽는다. 기존 실험 분류 E11~12, E15, E17([자산 조사](ASSET-REVIEW-20261202.md)).
| 기존 참고 파일 | 활용 목적 |
|---|---|
| [src/lesson_registration/remote/runtime.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/runtime.py) | RemoteRuntime 인증·실행 |
| [src/lesson_registration/remote/gateway.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/gateway.py) | ExecutionGateway/BoundGateway |
| [src/lesson_registration/remote/transport.py](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/transport.py) | Viewer HTTP/WS router |
| [src/lesson_registration/remote/viewer.js](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/src/lesson_registration/remote/viewer.js) | Viewer client module |
| [tests/modules/remote/PLAN.md](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/tests/modules/remote/PLAN.md) | 원격 mock 검증 |
| [src/lesson_registration/platforms/kmong/runtime_binding.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/src/lesson_registration/platforms/kmong/runtime_binding.py) | mock_runtime_binding |
| [src/lesson_registration/platforms/kmong/profile.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/src/lesson_registration/platforms/kmong/profile.py) | mock profile |
| [fixtures/platforms/kmong/mock_kmong.py](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py) | 모의 사이트 |
| [tests/modules/kmong/PLAN.md](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/tests/modules/kmong/PLAN.md) | 크몽 조합 검증 |
| [contracts/SESSION-SECURITY.md](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/product/lesson-registration/contracts/SESSION-SECURITY.md) | 접근/비밀/폐기 기존 제약 |
작업 package: `r05-remote`, `r05-kmong`. 계획: `product/lesson-registration/tests/modules/remote/PLAN.md`, `product/lesson-registration/tests/modules/kmong/PLAN.md` (remote/kmong PLAN은 기존 별도 브랜치에만 있음). 관련 IF: IF-04, IF-05, IF-06, IF-08.

# 2. 기존 물리 경로 확인
| package | owner | 실제 파일 수 | 쓰기 경로 (제품 루트 기준) |
|---|---|---:|---|
| common | R01 | 61 | `WORKSPACE.json` · `README.md` · `dev.py` · `pyproject.toml` · `uv.lock` · `.gitignore` · `contracts/` · `src/lesson_registration/__init__.py` · `src/lesson_registration/composition/` · `fixtures/shared/` · `tests/contract/` · `tests/integration/` · `stubs/` · `evidence/` · `src/lesson_registration/platforms/__init__.py` · `AGENTS.md` · `WORK-PACKAGES.md` |
| r02-preparation | R02 | 20 | `src/lesson_registration/preparation/` · `fixtures/source/` · `tests/modules/preparation/` |
| r03-app | R03 | 45 | `src/lesson_registration/app/` · `tests/modules/app/` |
| r04-web | R04 | 17 | `web/` · `tests/modules/web/` |
| r04-soomgo | R04 | 15 | `src/lesson_registration/platforms/soomgo/` · `fixtures/platforms/soomgo/` · `tests/modules/soomgo/` |
| r05-remote | R05 | 4 | `src/lesson_registration/remote/` · `tests/modules/remote/` |
| r05-kmong | R05 | 5 | `src/lesson_registration/platforms/kmong/` · `fixtures/platforms/kmong/` · `tests/modules/kmong/` |
167/167 tracked blobs가 7 package/32 경로 규칙에 정확히 하나씩 매핑됨. 미소유/중복/빈 prefix 0. 공통 parent와 __init__은 R01, 역할별 코드·시험·fixture는 해당 owner. .venv/.local은 tracked map 밖의 개인 작업 환경. 문서 및 workflow 공유 변경은 현행 협업 규칙을 따른다.
| 별도 고정 브랜치 | 변경 제품 경로 수 | main에 없는 경로 수 |
|---|---:|---:|
| app [d36ef025](https://github.com/ik-e/chaja-you/commit/d36ef0255e653824f21695e70aa13b52346204e8) | 12 | 10 |
| remote [cdaf0446](https://github.com/ik-e/chaja-you/commit/cdaf044604c27256e55b25b2396e4171029322d1) | 17 | 14 |
| kmong [52fe0409](https://github.com/ik-e/chaja-you/commit/52fe04091c4586f1e9aaa00058849b115bf9a39d) | 16 | 12 |
merge-base 비교의 제품 변경 경로 45개, 경로 중복 0 및 각각 기존 owner 일치; main 존재 여부는 별도 tree 대조. 파일 내용 동일 여부/병합 안전성은 검증 아님. 브랜치 보존, 승인 후 필요한 코드/시험만 선별.

# 3. 논리 컴포넌트 ↔ 물리 위치 후보
| 논리 | 협의 책임 | 기존 경로 및 후보 |
|---|---|---|
| AC01 | R04 | web/; remote/viewer.js (R05 provider) |
| AC02 | R03 + R01 composition | app/http/; composition/ |
| AC03 | R03 | app/coordinator.py; app/service.py; app/lessons.py (branch) |
| AC04 | R03 / rule input R02,R05 | app/knowledge.py |
| AC05 | R02 | preparation/ |
| AC06 | R03 | app/result.py |
| AC07 | R03 existing write gateway; R02 DB review | app/store/; app/gateway.py |
| AC08 | R05 runtime + R03 integration | remote/runtime.py; remote/gateway.py (branch); app/runtime_support.py |
| AC09 | R05 + existing R04 Soomgo | remote/; platforms/kmong/ (branches); platforms/soomgo/ |
| AC10 | R02/R03 pending implementation allocation | design native-schema-v03.sql; existing app/store/ (SQLite) |
| AC11 | R01 oversight / R03 existing state gateway | evidence/ (R01 test evidence, NOT production history); app/store/ and result/coordination; new internal code location by owner plan, no separate service assumed |
AC10의 native DDL은 설계 원본이며 현재 제품 SQLite schema.sql과 다름. R02/R03 실제 PostgreSQL 구현 파일의 책임 분배는 확인 필요. R01 공통 contract/schema pin과 데이터 사전/DDL을 중복 정본으로 만들지 않음. AC11 기존 증거/조정 경계 재사용, 새 서비스 강제 없음.

# 4. 포트와 변경 영향
| 포트 | 논리 흐름 | 과거 구현 연결 후보 | 영향 담당 |
|---|---|---|---|
| I1 | AC03→AC04 | app/coordinator.py → app/knowledge.py::Knowledge.resolve/get_profile | R03 registry; R02/R05 rule inputs, R04 Soomgo rule input as applicable |
| I2 | AC03→AC05 | app/coordinator.py → preparation/provider.py::PreparationProvider.prepare | R03→R02; shared contract R01 |
| I3 | AC03→AC08/AC09 | app/http/viewer_composition.py + app/runtime_support.py → remote/runtime.py::authenticate (branch) | R03/R05; R04 Viewer consumer |
| I4 | AC03→AC08/AC09 | app/runtime_support.py + app/gateway.py → remote/runtime.py::execute + remote/gateway.py (branch) | R03/R05; R04 adapter when Soomgo |
| I5 | AC03→AC06 | app/coordinator.py → app/result.py | R03; R02/R04/R05 downstream evidence/result |
| IF | 제공 → 소비 | 기존 제공 파일 | 기존 소비 파일 | 새 계약에서 맞출 내용 |
|---|---|---|---|---|
| IF-01 | R03 → R04 | app/http/api.py; app/http/lessons.py (branch) | web/api/client.py; web/app.js | A/W routes + exchange schema; Problem; receipt vs current; 0/partial accepted |
| IF-02 | R02 → R03 | V0.3 dictionary + native-schema (design); R02 preparation/ | app/store/; app/lessons.py (branch) | 3 copies; exact command key; field proof; ownership; retirement |
| IF-03 | R02 → R03 | preparation/provider.py::PreparationProvider.prepare | app/coordinator.py; app/ports.py | I2 prepared fields/required/origin/issue; partial PATCH vs explicit CLEAR; stale/timeout |
| IF-04 | R05 → R02 | platforms/kmong/profile.py (branch); adapter observations | preparation/provider.py; fixtures/source/ | I1 verified registry/profile rules and native account/target scope, evidence, units |
| IF-05 | R05 → R03 | remote/runtime.py::execute; remote/gateway.py (branch) | app/runtime_support.py; app/gateway.py; app/store/execution_gate.py | I4 immutable accepted scope, READ vs WRITE, permits, dispatch, actual attempt, independent observation |
| IF-06 | R05 → R03/R04 | remote/runtime.py::authenticate; remote/transport.py::viewer_router; remote/viewer.js (branch) | app/http/viewer_composition.py; web/app.js | I3/W03 exact generation, current owner/same origin, memory-only grant, CLOSED/BLOCKED unusable vs cleanup |
| IF-07 | R02 → R04 | preparation/provider.py; fixtures/source/ | web/app.js; web/components/prepare.html | I2-derived projected requirements and exact field issue/correction, UI input preservation |
| IF-08 | R03 → R02/R04/R05 | app/result.py; app/coordinator.py; app/store/; app/http/ (app) | preparation/; web/; remote/ (branch) | I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06 |
계약별 시험 방향:
- IF-01: server fixture HTTP contract then consumer test
- IF-02: DDL/sample and scoped write/receipt/CAS/retirement tests; R02/R03 write-path responsibility pending
- IF-03: provider injection + exact mock input/output + preservation/error
- IF-04: pinned rule examples/identity/field evidence; R04 for Soomgo-specific inputs; no live activation
- IF-05: synthetic execution+effect/unknown/no duplicate+fence; no direct product writer
- IF-06: attach/finish/revoke/detach race, no grant URL/secret, old gen deny
- IF-07: R03 HTTP is actual transport; compare prepared fields/blocked state and preserve input
- IF-08: end-state/proof fixtures; exact target fields, no result replay, ACTUAL/MOCK separate
I1~5 및 IF는 설계상의 계약 관계. 기존 파일의 일부 import/시그니처를 읽어 실제 연결 후보를 확인했지만 모든 호출 경로의 실행 그래프가 아님. JSON에는 현재 40 API ID/경로/TX 목록을 포함. 변경 시 (1) 현재/새 기준 SHA (2) 정확 파일·필드/API/port (3) 영향 소비자 (4) 예시·오류·회귀 조건 (5) 제공/소비자 ACK 기록. 내부 기술·구현은 소유권 안에서 자율.

# 5. 다음: 담당자 로컬 계획과 실행 안내
각 owner가 자신의 PLAN에 OS/설치 전제·도구 버전·설치/실행/종료·시험 명령, 포트/DB/작업 데이터 위치, fixture와 stub 주입 방법, 영향 계약, 외부/비용 승인 여부를 작성. 기존 `dev.py doctor`, `dev.py test <package>`, `dev.py check-changes <package> --base <approved-commit>` 사용 가능 여부는 실제 checkout에서 확인. 기존 lock/pin 명령을 새 V0.3 통과로 표현 금지. 공통 의존성 및 공용 설정 변화만 R01·영향 담당 협의. 로컬 절대 경로는 개인이 선택, 문서는 repo-relative 경로 제공. 실제 개발 시작점/배정은 별도 승인.
검증: main 167/167 및 별도 후보 45개 소유권 정적 대조, 활성 설계 11개 blob 고정, AC 11/I 5/IF 8/API 40 항목 매핑. 공식 validator·전체 import 분석·실제 로컬 설치/실행/테스트·신규 제품 호환성·팀 ACK는 NOT_RUN/PENDING. main/제품 코드/lock/CI/팀원 브랜치/TASK 변경 없음.
