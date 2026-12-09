# WBS

찾아you · 2026.12.09

## 1. 간트 차트 (계획 및 실적)

프로젝트 기간 2026.11.10–2027.01.06. 크몽·탈잉·숨고·프람피·뮬·힙합플레이야·힙합LE 7개 플랫폼의 지원 가능한 등록·수정/갱신·삭제·조회가 제품 MVP 목표다. 내부 목표 1/4, 교육 마감 1/5–6 및 중간 발표 12/10은 기존에 확인한 일정이다. 12/7–8은 휴강이다. 실제 작업 기간과 구분한다.

### 계획 기간

다음 막대는 이전 [WBS V0.8 계획](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/planning/lesson-registration-20261123/wbs-v0.8-candidate.json)의 날짜가 명시된 10개 작업 창이다. 당시 미확정 가안이며 현재 배정이나 실제 수행 기간이 아니다. 현재 시연 일정과 1/4 MVP 목표는 4절을 우선한다.

```mermaid
%%{init: {"gantt":{"fontSize":17,"sectionFontSize":15,"barHeight":26,"barGap":8,"leftPadding":120,"rightPadding":45}}}%%
gantt
 title 이전 V0.8 계획 (미확정 가안)
 dateFormat YYYY-MM-DD
 axisFormat %m/%d
 todayMarker off
 section 이전 계획
 DLV-05 상태 전이 설계서 (11/26–11/27) :p0, 2026-11-26, 2d
 합성 공급자 연계 (11/26–11/30) :p1, 2026-11-26, 5d
 PREP 인계 (11/30–12/04) :p2, 2026-11-30, 5d
 DLV-06 자기 성찰 결과서 (11/30–12/04) :p3, 2026-11-30, 5d
 동일 후보 수용 시험 22건 (12/04–12/08) :p4, 2026-12-04, 5d
 협업 구조·AI 협업 후보 (12/09–12/11) :p5, 2026-12-09, 3d
 보안·Auto-Healing (12/14–12/18) :p6, 2026-12-14, 5d
 대화형 웹 앱 (12/21–12/24) :p7, 2026-12-21, 4d
 통합 시험·배포 설계 (12/28–12/31) :p8, 2026-12-28, 4d
 최종 발표·코드·영상 (12/31–01/04) :p9, 2026-12-31, 5d
```

### 수행 실적

확인된 시점은 아래와 같다. 개별 작업의 실제 시작·종료 기간과는 구분하며, 최초 원본 날짜를 재확인하지 못한 과거 관측은 상세 근거에 표시한다.

| 확인 시점 | 작업/관측 | 담당 기록 | 관측 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 2026-11-22 | 레슨 등록 주제 선정 | R01·팀 | 개인 음악 레슨 강사 대상 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-30 | 통합 상세 설계 착수 | R01·팀 | API·데이터·UI·외부 실행 설계 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-05 | DB 재설계 착수 | R01 | 4개 관리 단위 중심 재검토 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-09 | 로컬 시연 후보·최종 회귀 검증 | R01 | 독립 요청·승인·실행, 보존 인증, 주소·자료 승인, 모의 브라우저 및 확장 검증; 기존 PG14 회귀 20개 모듈·374/374 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 편집본·최신본·합성 인증 재사용·실행 관찰 검증 | R03 | 검토 중 | [TASK-068 결과](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/evaluations/EVIDENCE-TASK-068-20261209.json) |
| 2026-12-09 | 인증 재사용·관찰 독립 검증 | R05 | 기준 후보 GAP 2건 | [독립 실행 기록](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) |

[전체 23개 수행 관측 및 과거 일정](./wbs-schedule-evidence.md).

## 2. 일정 관리 규칙

| 항목 | 기준 |
| --- | --- |
| 계획과 실적 | 계획 창·실제 관측일·마감·실제 작업 기간을 구별한다. |
| 작업 상태 | 운영 TASK의 owner·status·due·선행 관계를 기준으로 표시한다. |
| 진척률 | 전체 작업 분해와 완료 판정의 분모가 확정되지 않아 전체 진척률은 미산출이다. |
| 지연 및 변경 | 현행 TASK/Phase와 근거 기록으로 확인한다. 전체 작업별 실제 기간·공수·부하·검토 시간·버퍼는 미확정이다. |

새 일정이나 작업 배정을 정의하는 규칙이 아니라 현재 기록을 읽는 기준이다.

## 3. 작업 계획표

현재 운영 정본은 [PHASE-20261209-01](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/human/phase-intents/PHASE-20261209-01.md)이다. 재설계 확장·실제 외부 접속/효과·운영 배포는 시연 준비 범위 밖이다. 이전 단계 의무는 취소하지 않고 비활성으로 보존한다.

### 현재 시연 준비

| ID | 작업명 | 담당 | 기간 / 기한 | 선행 | 산출물 | 상태 |
| --- | --- | --- | --- | --- | --- | --- |
| [TASK-066](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-066.json) | 로컬 MOCK 시연 기준·범위 확정 및 작업 배정 | R01 | 미확정 / 미확정 | 없음 | 시연 기준 문서·후속 TASK·작업 인덱스 | 완료 |
| [TASK-067](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-067.json) | 시연 UI의 백엔드 상태·단계 안내·버튼 정합성 | R04 | 미확정 / 미확정 | TASK-066 | 화면 구현 변경; 관련 UI 회귀 검증 및 TASK 결과 근거 | 할 일 |
| [TASK-068](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-068.json) | 시연 편집본·최신본 및 결과의 API 상태 정합성 | R03 | 미확정 / 미확정 | TASK-066 | 최소 API 상태 연결 수정(필요 시); 요청/응답 및 서버 상태 검증 근거 | 검토 중 |
| [TASK-069](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-069.json) | 합성 인증 보존·재사용 경계와 새 문맥 Runtime 제약 독립 확인 | R05 | 미확정 / 미확정 | TASK-066 | 보존/폐기/재사용의 실제 상태 추적; Runtime 제약 및 관련 인터페이스 근거를 R03에 인계; 검증/GAP 보고 | 할 일 |
| [TASK-070](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-070.json) | 로컬 MOCK 발표 시나리오 통합 실행 및 시연 준비 판정 | R01 | 미확정 / 미확정 | TASK-067, TASK-068, TASK-069 | TASK-070 실행 기록; 요약된 시연 절차와 발표자 주의사항; 시연 readiness 및 미확인/GAP 판정 | 할 일 |

상태 갱신일: 2026-12-09. TASK별 원본 산출물은 ID 링크에서 확인할 수 있다. [작업별 완료 기준](./wbs-schedule-evidence.md#3-현재-task의-원본-완료-기준).

R04·R03·R05는 각 TASK-066 기준에 종속되어 독립 진행 가능하다. 공유 인터페이스 변경은 영향 담당자와 조정하고, 통합 검증 TASK-070은 067–069 결과 후 실행한다. TASK-068은 정본상 검토 중이다. TASK-069의 운영 정본 상태는 할 일이며 독립 실행 기록에서 기준 후보 GAP 2건이 보고되었다. 등록 상태를 임의 변경하지 않는다.

R05의 기준 후보 05592441에서 새 레슨 로그인 생략(T69-03)과 보존 실행 관찰 프레임(T69-04)이 GAP이었다. R03은 [수정 커밋 55f55aaa](https://github.com/ik-e/chaja-you/commit/55f55aaa77dcdb014fd29209f3e0988cd71260ca) 및 [Draft PR #98](https://github.com/ik-e/chaja-you/pull/98)을 게시했다. 게시 후 R03 재실행에서 PASS 1·GAP 0·FAIL 0(59초)을 보고했다. R05 독립 재검증, R04 최종 UI 대조와 TASK-070 통합 판정은 남아 있다. [R05 기준 후보 결과](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) · [R03 수정 후보 결과](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/evaluations/EVIDENCE-TASK-068-20261209.json).

정본에서 시작·종료 기간, 공수, 담당별 가용량 및 검토·버퍼 시간을 확정하지 않았으므로 전체 자원 기반 핵심 경로는 계산하지 않는다.

```mermaid
flowchart TD
 T66["TASK-066 · R01<br/>기준 확정 완료"] --> T67["TASK-067 · R04<br/>UI"]
 T66 --> T68["TASK-068 · R03<br/>API·상태 검토 중"]
 T66 --> T69["TASK-069 · R05<br/>인증·실행환경"]
 T67 --> T70["TASK-070 · R01<br/>통합 시연 검증"]
 T68 --> T70
 T69 --> T70
```

### 이전 계획과 남은 범위

이전 V0.8의 28개 계획 행은 가안으로 보존하며 현행 배정과 구별한다. [이전 계획·비활성 TASK 및 완료 기록](./wbs-schedule-evidence.md). 7개 플랫폼 MVP까지의 전체 잔여 작업별 날짜·공수·검토/버퍼·대체 인계는 미확정이다.

### 재설계 이후 작업의 선행 관계

[12/8 승인된 구현 우선순위](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)의 R1–R6. 설계 브랜치의 추진 순서이며 새 TASK 배정·기간 확정이 아니다.

| ID | 작업 | 선행 | 원본 우선순위 |
| --- | --- | --- | --- |
| R1 | 설계 변경분 확정 및 실제 DB/API 검증 | 없음 | P0 |
| R2 | 기존 제품 후보 재검증 및 남은 결함 보완 | 없음 | P0 |
| R3 | Google SSO 및 DB/API/작업 처리 최소 변경 | R1 | P1 |
| R4 | 서버 인증 보존·재사용 구현 | R1 exact storage and auth contract | P1_FIRST_NEW_EXTERNAL_PATH |
| R5 | 통합 검증 및 MVP 수용 | R2; R3; R4 | P2 |
| R6 | 공통 기준 채택/배포 및 확장 | R5 | P3 |

이전 제출본의 8개 작업, 당시 핵심 경로 및 인계 조건과 위 단계별 원본 완료 기준은 [상세 일정](./wbs-schedule-evidence.md)에 보존했다. 12/9 실제 시연 의존 관계는 TASK-066–070을 우선한다. 전체 자원 기반 임계 경로·공수·버퍼는 미확정이다.

## 4. 마일스톤

| 일정 | 내용 | 상태(이전 확인 기준) |
| --- | --- | --- |
| 2026-12-07 – 2026-12-08 | 휴강 | 확정 |
| 2026-11-13 | 기획서·WBS 마감 | 제출 |
| 2026-11-20 | API·DB 설계서 마감 | 제출 |
| 2026-11-27 | 상태 전이 설계서 마감 | 제출 |
| 2026-12-04 | 자기 성찰 결과서 마감 | 작성 중 |
| 2026-12-10 | 중간 발표 | 별도 제작 |
| 2026-12-11 | 협업 아키텍처 마감 | 작성 중 |
| 2026-12-18 | 보안·Auto-Healing 마감 | 작성 중 |
| 2027-01-04 | 7개 플랫폼 MVP 내부 목표 | 목표 |
| 2027-01-05 | 웹·통합시험·배포 마감 | 예정 |
| 2027-01-06 | 최종 발표·코드·영상 마감 | 예정 |

12/3 S2.0-RB03 기획서·WBS·API·DB·단일 에이전트 PDF 5종은 Drive 공유 및 대시보드 등록을 확인한 실적이다. 자기 성찰은 당시 공식 제출 미확인이다. [제출 관측 기록](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/state/current.json)의 submission_refresh 참조.

마감 상태는 이전 대시보드 확인과 검토 기록에 따른 표시이며 이번 검증에서 대시보드 재조회는 하지 않았다. 공식 파일/링크 제출 및 강사 확인과 제품 완료는 별개다.

[상세 일정과 검증 기준](./wbs-schedule-evidence.md).
