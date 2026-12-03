# 문서 전수 1차 분류 · 2026-12-02

- 기준 main: [334b6a4](https://github.com/ik-e/chaja-you/commit/334b6a4c88d81fd1bb9ee9710eb22394ec776ee5)
- 상태: **분류 검토용 스냅샷. 원본 이동·삭제·TASK 변경·설계 승인 없음.**
- 파일별 경로·blob·사용 목적·책임 단서·경로 보호·판정 근거: [정형 목록](document-inventory-20261202.json).
- 범위: main docs/ 1,051개 전체, 루트 MD 6개, 제품/PoC MD 및 WORKSPACE/계약/증거 JSON. 현행 고정 설계·평가·개발/제출/독립 설계 묶음 및 R03 진행 증거는 별도 버전 단위로 확인. 같은 경로의 여러 버전을 중복 행으로 집계할 수 있다. 모든 77개 브랜치 또는 미커밋 파일 전수는 아니다.

## 분류 결과

| 범위 | 행 수 | ACTIVE | REFERENCE | CANDIDATE | ARCHIVED |
|---|---:|---:|---:|---:|---:|
| main 전체 docs/ 및 루트·제품 문서 | 1113 | 86 | 661 | 44 | 322 |
| 채택 공통 설계 묶음 | 68 | 27 | 37 | 0 | 4 |
| 서비스 평가 기준 묶음 | 35 | 18 | 4 | 0 | 13 |
| 통합 상세 설계·검토 기록 묶음 | 43 | 12 | 23 | 0 | 8 |
| 개발환경·제출/멘토링 묶음 | 50 | 42 | 6 | 2 | 0 |
| 독립 설계 비교·재사용 근거 묶음 | 139 | 0 | 139 | 0 | 0 |
| DEV-BASELINE의 고정 상세 설계 pin | 11 | 11 | 0 | 0 | 0 |
| 현행 R03 9단계 보고의 실행 기록 | 9 | 0 | 9 | 0 | 0 |
| 합계(버전 행) | 1468 | 196 | 879 | 46 | 347 |

ACTIVE는 현행 조회·작업에 필요한 문서라는 의미이며 제품 기능 채택/실제 실행 승인과 동일하지 않다. ARCHIVED는 내용의 사용 목적 분류이며 실제 이동 승인이나 삭제 완료가 아니다.

## main 영역별 분류

| 영역 | 파일 | ACTIVE | REFERENCE | CANDIDATE | ARCHIVED |
|---|---:|---:|---:|---:|---:|
| docs 루트 | 2 | 2 | 0 | 0 | 0 |
| docs/adr | 9 | 9 | 0 | 0 | 0 |
| docs/archive | 46 | 0 | 0 | 0 | 46 |
| docs/artifacts | 338 | 28 | 120 | 31 | 159 |
| docs/charter | 3 | 3 | 0 | 0 | 0 |
| docs/deliverables | 47 | 1 | 7 | 10 | 29 |
| docs/design | 27 | 1 | 21 | 0 | 5 |
| docs/development | 3 | 3 | 0 | 0 | 0 |
| docs/discord | 4 | 1 | 3 | 0 | 0 |
| docs/guidelines | 120 | 2 | 51 | 0 | 67 |
| docs/human | 66 | 7 | 53 | 0 | 6 |
| docs/ideas | 5 | 2 | 0 | 3 | 0 |
| docs/meetings | 34 | 1 | 33 | 0 | 0 |
| docs/members | 295 | 1 | 294 | 0 | 0 |
| docs/project | 2 | 1 | 0 | 0 | 1 |
| docs/public | 4 | 2 | 2 | 0 | 0 |
| docs/research | 3 | 1 | 2 | 0 | 0 |
| docs/review | 5 | 1 | 4 | 0 | 0 |
| docs/step1 | 5 | 3 | 0 | 0 | 2 |
| docs/step2 | 16 | 3 | 13 | 0 | 0 |
| docs/step3 | 3 | 3 | 0 | 0 | 0 |
| docs/step4 | 4 | 4 | 0 | 0 | 0 |
| docs/submissions | 10 | 1 | 2 | 0 | 7 |
| product/ 문서·원장 | 51 | 0 | 51 | 0 | 0 |
| prototype/ 문서·원장 | 5 | 0 | 5 | 0 | 0 |
| 루트 문서 | 6 | 6 | 0 | 0 | 0 |

## 경로 보호 및 후속 확인

| 경로 보호 | main 파일 수 | 의미 |
|---|---:|---|
| KEEP_ACTIVE | 71 | 현재 진입/운영/작업 참조; 이동 금지. |
| KEEP_DEPENDENCY | 255 | 현재 생성기·검증기·manifest·업무 연결 또는 잠재 의존성. 경로 유지. |
| KEEP_OWNER | 572 | 팀원/사람/외부 원본, 승인 없이 이동·삭제 금지. |
| KEEP_PIN | 0 | 고정 Git commit/blob 경로, 원본 및 ref 보존. |
| KEEP_ARCHIVE | 161 | 이미 보존된 이력/불변 원본 유지. |
| REVIEW_BEFORE_MOVE | 44 | 아카이브 후보, 다음 단계 역참조·owner·도구 검사 후 이동 가능성 판단. |
| REVIEW_BEFORE_CLASS_CHANGE | 10 | 상세 상태·권위 확인 전 이동/삭제 금지. |

- main 아카이브 이동 검토 후보 44개. **아직 이동 확정 대상 아님.** 기존 아카이브 46개 그대로 유지.
- 담당자/의미 확인이 필요한 main 행 433개. 이 수는 전체 파일을 본문 검토 완료한 개수가 아니다. 특히 팀원별 workspace/daily/원본은 공용 조회 분류만 하고 실제 활성 여부·물리 정리는 owner에게 남긴다.
- 이전 11/24~26 설계와 이전 제품의 PROJECT/spec/WBS/제출 원본은 기존 생성·검증 의존성과 manifest가 있어 과거 정보라도 경로를 보호한다.
- DEV-BASELINE이 정한 11개 상세 설계 blob을 고정 커밋과 대조했다. 실제 설계/제품 시험을 재실행한 것은 아니다.
- 다음 단계: 각 이동 후보의 역참조(Markdown/JSON/코드/CI/생성기/현행 branch), 남은 고유 근거와 책임을 확인한다. 활성 진입점/문서 관리 규칙의 오래된 안내를 정리하고, 검증된 후보만 선별 이동한다.

기존 [문서 관리 규칙](../문서_관리_규칙.md)과 [현행 상태](../../CURRENT.md)를 따른다. 이 기록은 단일 시점 분류 결과이며 새로운 관리 정본이 아니다.

## 사람용 프로젝션 열람 목적 재분류

- R01의 2026-12-02 요청: [INTENT-OPS-003](../human/INTENT.md#intent-ops-003--사람의-주의-집중). 동일 독자·목적의 대표 문서 우선, 한 문서 안에 이해·판단 맥락을 제공하며 상세 근거는 선택 열람.
- 재대조 기준: [main 8884bc0](https://github.com/ik-e/chaja-you/commit/8884bc0fd1aec8d8affa8f158fef36f928cda92a), [멘토링 정리 fb40682](https://github.com/ik-e/chaja-you/commit/fb4068205369052c9bbf1c1c8860543475ccb761), 다른 6개 기존 고정 ref 유지. 재귀 tree 8개 모두 응답 누락·truncation 없음. 기존 1,468행 누락 0, 멘토링 파일 변경 2, main에 조사 목록 2개 추가로 총 **1,470 버전 행**. 동일 경로의 다른 revision은 별개 행이다.
- 기존 lifecycle 분류와 별도로 열람 목적을 전수 1차 분류했다. 파일별 결과는 기존 [정형 목록](document-inventory-20261202.json)의 human_projection_audit에 기존 row 인덱스별 코드 및 2개 추가 행으로 기록했다. 다음은 경로·상태·owner/역할 기반 분류 결과로서 내용 전체 정밀 판정이나 삭제 허용이 아니다.

| 열람 역할 | 버전 행 |
|---|---:|
| 목적별 사람 검토 대표 | 5 |
| 진입·탐색 경로 | 40 |
| 공식 제출/준비·발표 | 12 |
| 사람 입력·결정 원본/표현 | 64 |
| 담당 구현·검증 계약/가이드 | 19 |
| 선택 상세 검토·근거/추적 | 189 |
| 개인·담당자 원본/기록 | 294 |
| AI 구조화 원본·외부/비문서 자료 | 307 |
| 이력·대체 자료 | 486 |
| 미채택·보류 후보 | 46 |
| 운영 정책·규칙 | 8 |
| 합계 | 1470 |

**대표 문서/경로 정리:** [사람 작업 공간](../human/README.md)을 목적별 진입점으로 사용한다. 일반 프로젝트 목적/현황/결정 요청/평가/제출은 PROJECT·CURRENT·review·EVAL·submissions의 기존 문서를 유지하고, 멘토와 팀 설계 일반 검토는 [통합 검토본](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/MENTORING-DESIGN-BRIEF-20261202.md) 하나를 대표로 한다. 중간발표·공식 제출은 별도 목적에 맞는 자료를 사용한다. 사용자 스토리 전체 상세본, 176개 흐름, DB 상세·JSONB 사전·검증 원장 등은 선택 자료로 유지한다. 이전 설계 인덱스는 재현·영향 분석 경로로 구별한다. 생성형 팀 검토 화면 첫머리의 개별 원본 링크 나열은 숨은 출처 주석과 본문 작업별 링크로 대체한다.

**보존 및 한계:** owner/사람 입력·공식 제출·계약·검증 원본의 내용과 경로 및 기존 상태는 보존한다. 개별 중복 본문/역참조 전수 판정, 전체 미병합 브랜치 및 미커밋 파일, 실제 삭제·이동·생성기 실행은 이번 재분류만으로 완료되지 않는다. 후속 정리는 대표 문서의 중복 범위와 생성·역참조 의존성이 확인된 경우에 한해 진행하며, AI용 정본 또는 고유 근거를 삭제하지 않는다.

### 중복 내용 확인 및 현행 진입점 보완 (후속)

- [main 3ebba77](https://github.com/ik-e/chaja-you/commit/3ebba775a377d1a1c81f8d757c004e3e76789c43) 기준 추가 문서 13개, 변경 6개를 대조. 총 1483 버전 행.
- 동일 blob의 서로 다른 경로 묶음 77개, Markdown 포함 18개. 원본 보존·재현·owner 책임을 고려하여 자동 삭제하지 않는다. 정확한 경로는 정형 목록 human_projection_followup에 기록.
- [프로젝션 개선 커밋](https://github.com/ik-e/chaja-you/commit/cc84e64f2bbae28bb2a1fdf6570bfb3707072c78): CURRENT/review의 공통 목록 중복 제거, EVAL에서 현행 7개 기준 직접 생성, 개발 안내에서 역할별 선택. 팀원 기록 및 설계 계약 변경 없음.
- 의미상 중복 본문과 역참조 전체 판정은 남아 있다. 생성기 실행 검증은 별도 확인한다.

## 12/2 통합 정산 — 최신 멘토링 구성 반영

- [main 2c8f7f7](https://github.com/ik-e/chaja-you/commit/2c8f7f77aeff22cabd3d65ed1702da521a55f833) 기준 기존 8개 scope 및 후속 추가 경로 1,485 버전 행, main 문서 경로 1,129개. 이전 후속 목록 대비 변경 37개, 추가 1개(12/2 중간발표 강사 가이드), 누락 0. 이전 분류와 관측값은 보존한다. 위의 통합 검토본 대표 지정은 당시 구성으로 보존하고 아래 최신 구성으로 대체한다.
- [PR #74](https://github.com/ik-e/chaja-you/pull/74)~[#78](https://github.com/ik-e/chaja-you/pull/78) main 통합. [#78 문서 검사](https://github.com/ik-e/chaja-you/actions/runs/46871470694) 46개 진입점·상대 링크 667개·고정 참조 47개·누락 0개·11 tests PASS; [공통 회귀 검사](https://github.com/ik-e/chaja-you/actions/runs/46871470525) PASS. 전체 문서의 의미·anchor·외부 URL까지 검증한 것은 아니다.
- [현재 목적별 멘토링 인덱스](https://github.com/ik-e/chaja-you/blob/e59198d980195e12c8a0f92e7cb8666a72ee28bc/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/README.md): 별도 묶음 24개(대표 3, 안내 1, 제출·발표 2, 스토리 상세 1, DB 상세 13, 정형 원장 3, 이전 통합 요약 이력 1). 다른 scope 기획안 V1.2 포함 총 4개 현재 공유 문서 보호. Notion은 맥락·피드백, GitHub는 고정 목적별 검토본. 이전 통합 요약은 이력이며 필수 열람 아님. 설계·실행·공식 제출 승인 변경 없음.
- [#77 참조 조사](https://github.com/ik-e/chaja-you/actions/runs/46851074578): 후보 54개 중 literal 경로/파일명 참조 53개, 나머지 1개도 이전 제출 README의 고유 맥락 보존. 논리 아카이브 44개, 미채택 후보 10개 기존 경로 유지. 당시 동일 blob 77묶음(마크다운 18묶음) 보존. 실제 이동/삭제 없음. 무참조 증명 아님.
- 브랜치 82개 관측, R01 main 조상 종료 후보 10개, 분기된 기존 HEAD 보존 4개. 세부 목록 정형 원장 closeout_20261202. 다른 owner·고정 참조·미확인 브랜치 보존. 원격 삭제 및 태그 생성 미실행. 새 정산 PR은 생성하지 않으며 의미 변경 없는 문서 정리는 기존 AGENTS 원칙으로 처리한다.
- 정리 작업의 남은 범위: 채택된 현행 설계/개발 자료의 main 배치 및 관리 경계 검토, 최신 실행 근거와 운영 상태 동기화, 공식 제출·발표 자료 보완(별도 과제), 종료 브랜치 실제 정리(도구 제약). 팀원/미병합 원본과 Notion 유지. 모든 문서 의미상 중복·모든 외부 링크 및 미커밋 자료를 검증한 것은 아니다.

## 12/2 설계 자료 사용 역할 구분

[현행 설계 진입점](../design/README.md)을 우선한다. 기존 조사 원장 507개 설계 관련 버전 행의 열람/사용 역할을 `design_usage_review_20261202`에 추가했다. 고정 ref와 원래 분류는 변경하지 않았다.

| 기준 | 현재 사용 범위 | 이전 자료 처리 |
| --- | --- | --- |
| 공통 설계 | 12/1 채택 기준과 catalog의 35개 고정 참조의 지정 역할 | R1·후보·중간 검토 및 명시 재사용 원본 보존 |
| 통합 상세 | RB-03 정확한 11개 DEV-BASELINE pin + 현재 검토 공지 | RB-01/02, v0.1/v0.2는 이전 기준; 승인·실행 확대 금지 |
| 서비스 평가 | V0.3 및 V0.3.1 보완, 현재 상세 측정·수용/운영 설계 | 초기 설계와 검증 결과 보존 |
| 개발 환경 | 고정 DEV-BASELINE과 관련 안내 | 배포 후보 및 실제 시험과 구분 |
| 독립 상세 설계 | 8개 활성 RB-03 자료에서 파일명이 확인된 독립안 12개는 명시 재사용·근거 참조 대상으로 보호 | 나머지 127개 버전 행은 기본 열람 제외, 비교/간접 의존 가능성 보존 |
| 11/24–26 이전 설계 | A1–A4, H6/H8 등 명시 유지된 조건·기존 구현 비교만 | 99개 이전 설계 원본과 21개 이전 설계 뷰의 경로 보존; CURRENT-DESIGN 파일명 호환 유지, 제목과 생성기에서 이력 명시 |

상세 역할별 분류는 정형 원장의 기존 row 인덱스 및 정확한 pin으로 조회한다. 독립안 파일명 참조는 직접 이름의 확인이며 전체 의존성 폐쇄나 승인 입증이 아니다. 새 설계 기준·제품 코드·TASK·Notion 공유 자료 수정 없음. 이번 단계는 논리적인 구분이며 물리 이동·삭제·설계 브랜치 일괄 병합 없음.

## 12/2 후속 — 현행 원본 main 배치 및 설계 이력 보관

- [현행 작업 배치 원장](../design/lesson-registration/WORKING-BASELINE-20261202.json): 공통·RB-03·서비스 평가·개발·멘토링 및 12개 재사용 자료를 원래 경로에 배치(209개); 상세 pin 11개 원본 동일. 기존 main 경로 보존.
- [설계 이력 보관](../archive/design-history-20261202/README.md) / [원장](../archive/design-history-20261202/manifest.json): 독립 설계 139개 정확한 원본 사본 및 공통 결정 원장의 대체 revision 1개. 독립안 중 127개는 현행 경로에 추가하지 않음. 기존 44개 논리 보관 후보 및 26개 현행 묶음 안의 이전 자료는 참조 보호 때문에 경로 유지. 승인·TASK·제품 코드·Notion 및 다른 담당 branch 미변경.
- 첫 배치 commit [69dd46a](https://github.com/ik-e/chaja-you/commit/69dd46ad42675fcaf64015fe21ef270a1d1506aa)의 문서 CI는 native design JSON을 기존 generic artifact envelope로 검사하여 실패. 정형 원본의 필드/내용을 변경하거나 전체 경로를 검사에서 제외하지 않고, 기존 설계 검증 방식처럼 배치 원장에 등재된 정확한 source commit/blob 및 working/archived 파일을 별도 검증하는 경계를 추가. 미등재 AI 산출물에 대한 기존 검사는 유지. 실제 제품 검증과 최종 승인과는 별개.

## 12/2 후속 — 과거 자료 참조 검토 및 선별 이동

- [기준 commit cde27c5](https://github.com/ik-e/chaja-you/commit/cde27c5e6525126d6d85e21c1052090213fe14e5) [문서 검사](https://github.com/ik-e/chaja-you/actions/runs/46876365938) PASS: 46개 진입점, 상대 링크 692개, 고정 참조 39개, 누락 0개, 15 tests, 생성 문서 56개 최신. 직전 [문서 CI](https://github.com/ik-e/chaja-you/actions/runs/46875573477) 및 [공통 회귀 CI](https://github.com/ik-e/chaja-you/actions/runs/46875573423) 모두 PASS.
- UTF-8 1,591개 추적 파일 조사(비텍스트 79개 제외, 분류 원장 제외). 70개 후보 중 새 현행 묶음 이력 26개, 기존 보관 후보 44개. 현행 묶음의 이전 공통 설계 후보 2개 및 이전 상세 회귀 스크립트 2개는 비이력 문서·코드의 literal 참조 0건 및 현행 catalog/detail pin 미포함 확인 후 exact blob 이동. 4개 이전 경로 제거, 원본 ref와 archive 경로 보존. 66개는 참조 보호. 구체적인 파일별 검사 수치와 사유는 [보관 원장](../archive/design-history-20261202/manifest.json)의 relocation_review에 보존한다.
- 실제 동적 참조, 전체 미병합 branch·로컬 미커밋 작업·owner 사용이 없는 것까지 증명하지 않으므로 다른 66개를 추가 이동하지 않는다. 기존 코드/생성기·팀원 기록·고정 승인·Notion 미변경. 물리적 분리 후 설계 참조 경로 205개 유지.
