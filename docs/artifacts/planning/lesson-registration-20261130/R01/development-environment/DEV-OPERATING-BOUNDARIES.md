# 개발 운영 책임 및 협의 경계

> **현행 공통 기준:** [DEV-BASELINE-20261202](DEV-BASELINE-20261202.md). RB-03 고정 설계와 코드 출발점, 개발·배포 기본 방향은 이 기준을 우선한다. 아래의 기존 자산·실행 예시 및 과거 검증 기록은 재현 근거이며 신규 제품 실행 승인이나 검증 완료를 뜻하지 않는다.

2026-12-02 / R01 방향 기록 / 준비용. 기존 협업 규칙을 구체화하며 신규 구현 승인이나 별도 관리 체계를 추가하지 않는다.
[현행 협업 규칙](https://github.com/ik-e/chaja-you/blob/16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8/docs/development/GitHub_코드_관리_협업_규칙.md) §1~6과 [개발 참조 지도](DEVELOPER-REFERENCE-MAP.md)를 적용. DEV-D01~10은 이번 개발 운영 제안 번호이며 과거 제품 설계 D01~08과 별개.

## D01 우선순위 규칙만
공통 판단 순서: 사용자 문제 해결/핵심 서비스 가치, 다른 담당자의 필수 선행 의존 해소, 해당 기능의 필수 정확성·안전 조건 함께 충족. 그 안의 구체 구현·통합 순서, 작업 크기, 재사용 판단은 각 담당자와 관련 협의자가 결정. 안전 조건을 나중으로 미루거나 외부 HOLD를 해제하지 않는다.

## D04 책임 경계
기존 WORKSPACE 기준 7개 package/32 소유 경로를 재사용 후보로 유지. 정확 경로와 참조는 [지도](DEVELOPER-REFERENCE-MAP.json) 참조. 단일 TASK/파일에 한 명의 직접 수정 책임자. 다른 팀원의 파일에는 직접 수정하지 않고 owner와 조율.
| 역할 | 기존 책임 범위 |
|---|---|
| R01 / common | `WORKSPACE.json` · `README.md` · `dev.py` · `pyproject.toml` · `uv.lock` · `.gitignore` · `contracts/` · `src/lesson_registration/__init__.py` · `src/lesson_registration/composition/` · `fixtures/shared/` · `tests/contract/` · `tests/integration/` · `stubs/` · `evidence/` · `src/lesson_registration/platforms/__init__.py` · `AGENTS.md` · `WORK-PACKAGES.md` |
| R02 / r02-preparation | `src/lesson_registration/preparation/` · `fixtures/source/` · `tests/modules/preparation/` |
| R03 / r03-app | `src/lesson_registration/app/` · `tests/modules/app/` |
| R04 / r04-web | `web/` · `tests/modules/web/` |
| R04 / r04-soomgo | `src/lesson_registration/platforms/soomgo/` · `fixtures/platforms/soomgo/` · `tests/modules/soomgo/` |
| R05 / r05-remote | `src/lesson_registration/remote/` · `tests/modules/remote/` |
| R05 / r05-kmong | `src/lesson_registration/platforms/kmong/` · `fixtures/platforms/kmong/` · `tests/modules/kmong/` |
R02는 데이터 의미·제약·정보 준비, R03은 기존 app/store 쓰기 경계와 HTTP/CO/RESULT. 신규 PostgreSQL 구현 파일 배분은 R02/R03 직접 협의 후 기록, 이 문서가 새 배정을 확정하지 않는다. R01은 공통 경로의 owner 및 전체 제품 경계 책임으로서 필요한 변경에만 참여.

## D05 계약 변경
| 계약 | 제공 → 소비 | 영향 |
|---|---|---|
| IF-01 | R03 → R04 | A/W routes + exchange schema; Problem; receipt vs current; 0/partial accepted |
| IF-02 | R02 → R03 | 3 copies; exact command key; field proof; ownership; retirement |
| IF-03 | R02 → R03 | I2 prepared fields/required/origin/issue; partial PATCH vs explicit CLEAR; stale/timeout |
| IF-04 | R05 → R02 | I1 verified registry/profile rules and native account/target scope, evidence, units |
| IF-05 | R05 → R03 | I4 immutable accepted scope, READ vs WRITE, permits, dispatch, actual attempt, independent observation |
| IF-06 | R05 → R03/R04 | I3/W03 exact generation, current owner/same origin, memory-only grant, CLOSED/BLOCKED unusable vs cleanup |
| IF-07 | R02 → R04 | I2-derived projected requirements and exact field issue/correction, UI input preservation |
| IF-08 | R03 → R02/R04/R05 | I5 scoped evidence/effect/goal; UNKNOWN-only rejudgment; READ follow-up; A17 env + W05/W06 |
관련 제공·소비 owner가 변경 이유, 정확 대상/입출력·상태/오류·영향, 호환 여부와 필요한 검증을 직접 협의. 필요한 경우 R04의 숨고 규칙 등 실제 영향 owner도 포함. 합의 후 책임자가 공통 계약/코드/fixture 등 관련 원본을 일관되게 변경하고 기존 TASK/PR에 근거 기록. 확정 전 기존 승인 계약 유지. 의미 있는 변경은 기존 PR 규칙 적용. R01은 공통 파일을 변경할 때 해당 owner로 참여하거나, 합의 불가 및 제품 범위·공통 정책 변경 시 판단. 모든 변경에 R01 승인·보고·새 문서 요구하지 않음. 현재 IF 직접 ACK는 대기.

## 나머지
- D02 작업 분할, D03 재사용, D06 개발/통합 순서, D07 완료 검증 방법, D08 AI 작업 관리: 구현자가 기존 요구사항·수용 기준·보안·소유권 안에서 계획하고 책임. 관련 의존성만 협의. 별도 R01 강제 계획/검증 서식 추가 없음.
- D09 부재 대응: 실제 막힘이나 인계 필요 발생 시 해당 상황에 맞춰 조율.
- D10: 담당자 자체 판단 → 영향 담당자 직접 협의 → 합의가 안 될 때 R01 최종 조정. 기존 제품 범위/필수 정책/공식 릴리스에 대한 R01 결정권 유지.
- 기존 설계 합의·신규 TASK/구현 기준선 확정 및 실제 외부 승인 별도. 기존 기준 검증/보안·GitHub 권한 유지.
구조화 원장: [DEV-OPERATING-BOUNDARIES.json](DEV-OPERATING-BOUNDARIES.json).
