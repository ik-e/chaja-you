# WBS 상세 근거 — 과거 계획·실적·완료 기준

본문 [WBS](./02-wbs.md)의 상세 별첨이다. 2026-12-09 기준 이전 원고의 전체 수행 이력, 비활성 TASK 및 이전 WBS V0.8 가안의 28개 행을 보존한다. 계획 기간과 관측 시점을 혼동하지 않는다.

## 1. 전체 확인 시점 및 마감

```mermaid
%%{init: {"gantt":{"fontSize":15,"sectionFontSize":14,"barHeight":22,"barGap":7,"leftPadding":155,"rightPadding":42}}}%%
gantt
 title 확인 시점·교육 마감 (11/10–1/6)
 dateFormat YYYY-MM-DD
 axisFormat %m/%d
 todayMarker off
 section 기존 수행 기록 (기간 아님)
 킥오프·역할 논의 (11/10) :milestone, obs1, 2026-11-10, 0d
 초기 기획·WBS (11/12) :milestone, obs2, 2026-11-12, 0d
 기획 재검토·주제 탐색 (11/18) :milestone, obs3, 2026-11-18, 0d
 레슨 등록 후보 멘토링 (11/21) :milestone, obs4, 2026-11-21, 0d
 레슨 등록 주제 선정 (11/22) :milestone, obs5, 2026-11-22, 0d
 사용자·시장·권한 조사 착수 (11/23) :milestone, obs6, 2026-11-23, 0d
 크몽·숨고 독립 모의 구현 착수 (11/24) :milestone, obs7, 2026-11-24, 0d
 모델 비교·멘토링 (11/25) :milestone, obs8, 2026-11-25, 0d
 7개 플랫폼·사용자 행동 조사 착수 (11/26) :milestone, obs9, 2026-11-26, 0d
 통합 상세 설계 착수 (11/30) :milestone, obs10, 2026-11-30, 0d
 공통 설계·개발환경 정리 (12/02) :milestone, obs11, 2026-12-02, 0d
 제출물 5종·합성 보정 시험 (12/03) :milestone, obs12, 2026-12-03, 0d
 크몽 통합·플랫폼 조사 분담 (12/04) :milestone, obs13, 2026-12-04, 0d
 DB 재설계 착수 (12/05) :milestone, obs14, 2026-12-05, 0d
 MOCK 독립 검증 (12/08) :milestone, obs15, 2026-12-08, 0d
 신규 DB·기존 제품 검증 (12/08) :milestone, obs16, 2026-12-08, 0d
 인증·저장·AI 지원 시험 확인 (12/09) :milestone, obs17, 2026-12-09, 0d
 마지막 본 처리·기존 스키마 제약 검증 (12/09) :milestone, obs18, 2026-12-09, 0d
 선택형 추출 공급자 연결 검증 (12/09) :milestone, obs19, 2026-12-09, 0d
 로컬 시연 후보·최종 회귀 검증 (12/09) :milestone, obs20, 2026-12-09, 0d
 로컬 MOCK 시연 기준·범위 확정 및 작업 배정 (12/09) :milestone, obs21, 2026-12-09, 0d
 section 휴강·목표·교육 마감
 휴강 (12/07–12/08) :m0, 2026-12-07, 2d
 기획서·WBS 마감 (11/13) :milestone, m1, 2026-11-13, 0d
 API·DB 설계서 마감 (11/20) :milestone, m2, 2026-11-20, 0d
 상태 전이 설계서 마감 (11/27) :milestone, m3, 2026-11-27, 0d
 자기 성찰 결과서 마감 (12/04) :milestone, m4, 2026-12-04, 0d
 중간 발표 (12/10) :milestone, m5, 2026-12-10, 0d
 협업 아키텍처 마감 (12/11) :milestone, m6, 2026-12-11, 0d
 보안·Auto-Healing 마감 (12/18) :milestone, m7, 2026-12-18, 0d
 7개 플랫폼 MVP 내부 목표 (01/04) :milestone, m8, 2027-01-04, 0d
 웹·통합시험·배포 마감 (01/05) :milestone, m9, 2027-01-05, 0d
 최종 발표·코드·영상 마감 (01/06) :milestone, m10, 2027-01-06, 0d
```

마름모는 확인 기록의 날짜 또는 마감이다. 작업 기간, 실제 공수 또는 완료를 뜻하지 않는다. 앞선 검토 기록에서 취합한 과거 시점 중 개별 원본 날짜를 아직 대조하지 않은 것은 2절에 표시한다. 아래 3절의 현재 TASK에는 확정 시작/종료일 또는 공수가 없으므로 임의 막대를 그리지 않는다.

## 2. 수행 실적 전체

| 확인 시점 | 작업/관측 | 담당 기록 | 관측 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 2026-11-10 | 킥오프·역할 논의 | R01·팀 | 후보·역할·조사 방향 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-12 | 초기 기획·WBS | R01 | 초기 WBS 작성 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-18 | 기획 재검토·주제 탐색 | R01·팀 | 기존 개발 보류, 신규 주제 탐색 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-21 | 레슨 등록 후보 멘토링 | R01·팀 | 레슨 등록 지원 후보 검토 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-22 | 레슨 등록 주제 선정 | R01·팀 | 개인 음악 레슨 강사 대상 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-23 | 사용자·시장·권한 조사 착수 | R01·팀 | 문제·기능·시장·기술 조사 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-24 | 크몽·숨고 독립 모의 구현 착수 | R03·R04·R05 | 플랫폼별 기술 검증 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-25 | 모델 비교·멘토링 | R02·팀 | 정보 추출 실험, 7개 플랫폼 설계 논의 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-26 | 7개 플랫폼·사용자 행동 조사 착수 | R02·R04·R05 | 전체 사용자 행동·7개 플랫폼 조사 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-11-30 | 통합 상세 설계 착수 | R01·팀 | API·데이터·UI·외부 실행 설계 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-02 | 공통 설계·개발환경 정리 | R01·팀 | 공통 API·DB·입출력·PG 환경 기준 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-03 | 제출물 5종·합성 보정 시험 | R01·R02 | 기획/WBS/API/DB/상태전이 제출·보정 CI | [제출·당시 관측](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/state/current.json) |
| 2026-12-04 | 크몽 통합·플랫폼 조사 분담 | R03·R05 | 통합 위임 및 7개 외부 계약 조사 | [분담 기록](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-063.json) |
| 2026-12-05 | DB 재설계 착수 | R01 | 4개 관리 단위 중심 재검토 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-08 | MOCK 독립 검증 | R01·팀 | 모의 접수·관측, 승인 상세값 등 결함 확인 | [이전 관측 정리](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json) |
| 2026-12-08 | 신규 DB·기존 제품 검증 | R01 | DB28 기본 14건·기존 PG 366건·브라우저 2건 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 인증·저장·AI 지원 시험 확인 | R01 | 합성 인증 재시작 복원·저장 3건·AI 로컬 대역 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 마지막 본 처리·기존 스키마 제약 검증 | R01 | 마지막 DRAFT 보존/만료, 기존 PG14 367/367, migration 5건과 선택 모듈 회귀 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 선택형 추출 공급자 연결 검증 | R01 | 로컬 공급자 설정·배포 24/24·추출기 6/6·루프백 HTTP 통과 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 로컬 시연 후보·최종 회귀 검증 | R01 | 독립 요청·승인·실행, 보존 인증, 주소·자료 승인, 모의 브라우저 및 확장 검증; 기존 PG14 회귀 20개 모듈·374/374 | [시험 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json) |
| 2026-12-09 | 로컬 MOCK 시연 기준·범위 확정 및 작업 배정 | R01 | 완료 | [TASK-066](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-066.json) |
| 2026-12-09 | 편집본·최신본·합성 인증 재사용·실행 관찰 검증 | R03 | 검토 중 | [TASK-068 결과](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/evaluations/EVIDENCE-TASK-068-20261209.json) |
| 2026-12-09 | 인증 재사용·관찰 독립 검증 | R05 | 기준 후보 GAP 2건 | [독립 실행 기록](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) |

이전 관측 정리의 A01–A14 등은 개별 시점의 최초 원본/정확 기간 재확인이 필요한 이력이다. A20은 제출 문서 편집 작업이므로 제품 실적으로 계산하지 않는다. 12/9의 374건 회귀는 d609c006 후보에서 확인한 기존 PostgreSQL 시험이지 목표 4테이블 이관·7개 플랫폼 수용 또는 현재 05592441의 전수 재검증이 아니다.

## 3. 현재 TASK의 원본 완료 기준

| TASK | 원본 완료 기준 |
| --- | --- |
| TASK-066 | 사용자가 제시한 순서와 인증 미동의 시 폐기 정책이 HRESP 원문 및 Phase Intent에 반영되어 있다. |
| TASK-066 | 각 담당 TASK에 단일 owner, 완료 조건, 검증 질문, 선행 의존성과 MOCK 한계가 있다. |
| TASK-066 | CURRENT는 새 시연 Phase와 활성 TASK를 가리키며 이전 미완료 설계 업무의 정산·취소를 주장하지 않는다. |
| TASK-066 | 프로젝션 및 문서 참조 검사가 통과한다. |
| TASK-067 | 가이드·진행 단계·현재 패널·버튼이 동일한 백엔드 상태와 가능한 다음 동작을 설명한다. |
| TASK-067 | 임시저장은 편집본 저장만 의미하고, 편집본 불러오기 및 최신본 확정과 구별된다. |
| TASK-067 | 미확인/오류 응답을 완료 또는 성공으로 보여 주지 않는다. |
| TASK-067 | 인증 저장 동의는 사용자 선택과 보존 결과를 보여 주되 비밀값은 표시하지 않는다. |
| TASK-067 | 접수된 레슨 수정 후 새 등록 준비라는 현재 MOCK 의미를 사용자가 오해하지 않도록 표시한다. |
| TASK-068 | 임시저장 요청은 편집본만 갱신하고 최신본 확정 요청은 그 편집본을 최신본으로 만든다. |
| TASK-068 | 재진입 후 불러온 내용이 서버 편집본과 일치한다. |
| TASK-068 | 최신본 확정은 성공 응답 및 서버 재조회로 확인한 경우에만 UI에 확정 표시된다. |
| TASK-068 | 오류·충돌·네트워크 미확인 상태가 성공으로 표시되지 않는다. |
| TASK-068 | 요청/응답 근거가 R04 UI 작업 및 R01 통합 검증에 제공된다. |
| TASK-069 | 동의하지 않은 상태는 보존되지 않으며 재진입/새 작업에서 인증 확인이 다시 필요하다. |
| TASK-069 | 동의한 상태의 보존 확인이 서버/저장소 응답으로 확인되고 민감값은 노출되지 않는다. |
| TASK-069 | 새 작업·새 브라우저 문맥에서 실제 인증 상태를 복원하고 로그인을 생략하는 것이 관찰된다. |
| TASK-069 | 보존 API의 성공만 있고 실제 새 문맥 재사용이 확인되지 않으면 통과 처리하지 않고 GAP을 보고한다. |
| TASK-069 | 자동화 패널에서 실행 중 실제 프레임이 보이고 완료 후 상태가 오해 없이 표현된다. |
| TASK-070 | 시나리오를 고정된 local MOCK 실행환경에서 처음부터 끝까지 수행하고 명령·후보 SHA·실행 날짜를 기록한다. |
| TASK-070 | 편집본 복원, 임시/최신 저장 구분, 인증 무동의 폐기, 인증 동의 후 새 문맥 재사용, automation observer, 결과 정확성을 각기 판정한다. |
| TASK-070 | API/화면/observer 결과 차이와 발표 중 혼동 가능성이 없거나, 남은 항목을 명시해 시연 가능 여부를 제한한다. |
| TASK-070 | 실제 외부 플랫폼 효과가 없고 민감 인증정보가 증거에 포함되지 않는다. |
| TASK-070 | 증거가 없거나 모순된 항목은 합격 대신 미확인/GAP으로 보고한다. |

## 4. 이전 미완료 의무 및 완료 기록

| TASK | 작업 | 담당 | 기록 상태 | 당시 기한 | 선행 | 갱신일 | 현재 적용 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [TASK-058](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-058.json) | 공통 설계 기준·용어·상세 설계 통합 및 검증 | R01 | 진행 중 | 2026-12-04 | 없음 | 2026-12-04 | 이전 단계 비활성 |
| [TASK-059](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-059.json) | 사용자 스토리 독립 도출 및 누락 검토 (R03) | R03 | 진행 중 | 2026-11-26 | 없음 | 2026-11-26 | 이전 단계 비활성 |
| [TASK-060](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-060.json) | 데이터·DB·정보 준비 상세 설계 | R02 | 할 일 | 2026-12-04 | 없음 | 2026-11-30 | 이전 단계 비활성 |
| [TASK-061](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-061.json) | 시스템 업무·상태·API 및 오류 대응 상세 설계 | R03 | 할 일 | 2026-12-04 | 없음 | 2026-12-04 | 이전 단계 비활성 |
| [TASK-062](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-062.json) | 사용자 스토리·사용자 흐름·UI 상세 설계 | R04 | 할 일 | 2026-12-04 | 없음 | 2026-11-30 | 이전 단계 비활성 |
| [TASK-063](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-063.json) | 외부 플랫폼 업무·실행·인증/보안 상세 설계 | R05 | 할 일 | 미확정 | 없음 | 2026-12-04 | 이전 단계 비활성 |
| [TASK-065](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-065.json) | 크몽 임시 통합 후보 독립 재현 및 검증 | R01 | 완료 | 미확정 | TASK-061 | 2026-12-04 | 완료 기록 |

이전 상태값은 원본에 보존된 기록이다. 상태가 '진행 중' 또는 '할 일'인 이전 TASK는 현행 활성 작업으로 해석하지 않는다. 전체 비활성 목록: TASK-028, TASK-029, TASK-030, TASK-031, TASK-032, TASK-043, TASK-044, TASK-045, TASK-046, TASK-047, TASK-048, TASK-049, TASK-050, TASK-051, TASK-052, TASK-053, TASK-054, TASK-055, TASK-056, TASK-057, TASK-059, TASK-058, TASK-060, TASK-061, TASK-062, TASK-063. 기존 TASK의 담당·기한·상태를 수정하지 않았다. 개별 파일은 [운영 정본](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/state/current.json) 참조.

## 5. 이전 전체 계획 V0.8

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

| 기존 WBS ID | TASK | 작업 | 담당 | 기존 계획 창/목표 | 당시 공수(일) | 당시 기록 |
| --- | --- | --- | --- | --- | --- | --- |
| DES-055 | TASK-055 | 전체 사용자 스토리 및 7개 플랫폼 독립 조사 | R02 | 11/26 목표, 독립 결과·근거·미확인 | 미확정 | 26 stories/14 events/15 evidence; cross_links 0, A1\~A5 inconclusive |
| DES-056 | TASK-056 | 전체 사용자 스토리 및 7개 플랫폼 독립 조사 | R04 | 11/26 목표, 독립 결과·근거·미확인 | 미확정 | template_only |
| DES-057 | TASK-057 | 전체 사용자 스토리 및 7개 플랫폼 독립 조사 | R05 | 11/26 목표, 독립 결과·근거·미확인 | 미확정 | template_only |
| DES-058 | TASK-058 | 스토리/7개 비교 및 범위→논리 DB/ERD | R01 | 11/26 목표(근거 부족 시 미확정 구분), A1\~D4 설계 입력 반영 | 미확정 | 통합 DB 원본 미작성 |
| PG-PLAN | 별도 TASK 미기재 | PostgreSQL 물리 스키마·migration·환경·검증/공수 영향 검토 | R01 | 11/27 검토 후보, 재개 및 일정 별도 결정 | 미확정 | 당시 가안 |
| API-NEXT | 별도 TASK 미기재 | 확정 DB/스토리 기반 API·인증·timeout·상태 계약 입력 및 후속 설계 | R01 | 설계 이후, 일자/공수 미확정 | 미확정 | 당시 가안 |
| RESUME-PLAN | 별도 TASK 미기재 | 048\~054 재개·의존성·실제 PostgreSQL 전환 및 전체 gate 재기준화 판단 | R01 | 11/27 일정 재검토 후보, 구현은 승인 후 | 미확정 | 당시 가안 |
| C01 | TASK-048 | PD, lock, interfaces, common tests/baseline | R01 | R01 exact combination CI 30/37, product preflight; actual conformance, full gate registration and acceptance remain | 미확정 | historical_or_review_candidate_not_active |
| P01 | TASK-049 | Preparation/actual model | R02 | PR49/50 main; PR51/52 draft actual experiment report, quality/expense design and R03 H5/timeout/12/4 handoff pending | 미확정 | historical_or_review_candidate_not_active |
| A01 | TASK-050 | App/API/STORE/RESULT | R03 | R03 actual composition plan: WS owner, stable slot, approved asset/lease, STORE/permit/fence; 191 CI, earlier 3 MD | 11 | historical_or_review_candidate_not_active |
| U01 | TASK-051 | UI and viewer | R04 | R04 366cea92 partial UI improvement 9 CI; actual H1\~H9/Viewer module and fail-closed state; residual unknown | 미확정 | historical_or_review_candidate_not_active |
| S01 | TASK-052 | Soomgo adapter | R04 | initial 3 MD; adapter/STORE bridge 6 CI, actual independent persisted state/unknown/BoundGateway correction; residual unknown | 미확정 | historical_or_review_candidate_not_active |
| R00 | TASK-053 | Both PLAN and interfaces; runtime contract priority | R05 | PLAN/initial boundary reported; detailed D01\~04 conformance remains | 0.5 | historical_or_review_candidate_not_active |
| K01 | TASK-054 | Kmong independent mock/adapter | R05 | actual Runtime/adapter/CO combined 37/37 independent CI; actual R03 owner/slot/approved asset and D01\~03 pending | 2.5 | historical_or_review_candidate_not_active |
| R01 | TASK-053 | Runtime fake STORE and mock browser | R05 | latest Chromium/Viewer/Runtime 30/30 independent combination CI; actual App/WS integration and safety boundary pending | 3 | historical_or_review_candidate_not_active |
| R02 | TASK-053 | STORE connection and integration | R05 | earlier R05 combined remaining 3\~3.5 days; latest 30/37 reproduced, revised estimate and actual composition pending; dates unconfirmed | 1 | historical_or_review_candidate_not_active |
| I01 | TASK-048 | Progressive kmong integration | R01 | R03 actual App composition; first vertical supporting combined Runtime/adapter/CO 37/37; actual I2/UI/slot/asset boundaries pending; 12/4 candidate | 미확정 | historical_or_review_candidate_not_active |
| I02 | TASK-048 | Soomgo integration, regression and mock gate | R01 | 12/8 target at risk; gate remains all 22 required tests, partial demo only if incomplete | 미확정 | historical_or_review_candidate_not_active |
| DOC-05 | 별도 TASK 미기재 | DLV-05 단일 에이전트 상태 전이 설계서 | R01 | 2026-11-26 – 2026-11-27 | 미확정 | historical_or_review_candidate_not_active |
| I-STUB | 별도 TASK 미기재 | 합성 provider로 HTTP/UI/저장/조회 접점 선행 통합 | R03 | 2026-11-26 – 2026-11-30 | 미확정 | historical_or_review_candidate_not_active |
| P-HAND | 별도 TASK 미기재 | PREP 인계 | R02 | 2026-11-30 – 2026-12-04 | 미확정 | historical_or_review_candidate_not_active |
| DOC-06 | 별도 TASK 미기재 | DLV-06 자기 성찰 로직 테스트 결과서 | R01 | 2026-11-30 – 2026-12-04 | 미확정 | historical_or_review_candidate_not_active |
| GATE-ALL | 별도 TASK 미기재 | 동일 후보 22개 전체 제품 수용 시험 | R01 | 2026-12-04 – 2026-12-08 | 미확정 | historical_or_review_candidate_not_active |
| DOC-07 | 별도 TASK 미기재 | 협업 아키텍처: 역할 분리·필요 시 AI 협업 후보 구현 | R01 | 2026-12-09 – 2026-12-11 | 미확정 | historical_or_review_candidate_not_active |
| DOC-08-09 | 별도 TASK 미기재 | 보안 가드레일 및 Auto-Healing | R01 | 2026-12-14 – 2026-12-18 | 미확정 | historical_or_review_candidate_not_active |
| DOC-10 | 별도 TASK 미기재 | 대화형 웹 앱 | R04 | 2026-12-21 – 2026-12-24 | 미확정 | historical_or_review_candidate_not_active |
| DOC-11-12 | 별도 TASK 미기재 | 통합 테스트 및 배포 아키텍처 | R01 | 2026-12-28 – 2026-12-31 | 미확정 | historical_or_review_candidate_not_active |
| FINAL | 별도 TASK 미기재 | 최종 발표·소스·시연영상 | R01 | 2026-12-31 – 2027-01-04 | 미확정 | historical_or_review_candidate_not_active |

출처: [WBS V0.8 후보](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/planning/lesson-registration-20261123/wbs-v0.8-candidate.json). 원본 자체가 draft_unconfirmed이며 이전 계획의 공수·완료를 새 일정으로 승격하지 않는다. 특히 날짜 변경(12/10 발표 등)은 1절의 최신 확인 일정이 우선한다. 1/4 목표까지의 7개 플랫폼 잔여 작업별 최신 날짜, 주간 공수, 실제 가용량, 검토 시간 및 임계 경로는 정본에서 재산정되어야 한다. 현재 확정된 값 없음. R02 부재 기간 및 실제 가용성은 기존 팀 협의 사항으로 확인한다.

## 6. 이전 검토 기록

전체 일정을 확정하기 위해 필요한 계획 공백은 남아 있다. 이전 검토용 55개 작업 및 S11/T05A, 일별 공수 조정은 [이전 검토 가안](https://github.com/ik-e/chaja-you/blob/dd2015764d838ace45095754f37a308c1c1bcb7a/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/midterm-wbs-detail-evidence-20261209.json)에 보존하지만 공식 WBS의 확정 계획으로 사용하지 않는다. R03/R05의 의견은 실제 이관/전환, 인계 및 가용성 검토가 필요하다는 근거로 보존한다. 새로운 날짜·담당·공수·완료 기준을 제출 문서에서 정하지 않는다.

[이전 원고](https://github.com/ik-e/chaja-you/blob/f3da3413258a3543ee26ec048aad99b4a524118c/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/02-wbs.md).

## 7. 12/3 공식 제출 당시의 작업 계획

[기존 공식 WBS](https://github.com/ik-e/chaja-you/blob/78606dca8e7798318b9d1b0346b2c42962d7cc9d/docs/step1/submission-rb03/WBS_제출본.md)의 결과물 중심 작업 분해 8개 및 목표 창이다. 현재 TASK와 일정으로 승격하지 않는다.

| WBS 행 | 결과물/작업 | 당시 담당(기존 TASK) | 선행/연결 조건 | 당시 완료 증거 | 목표 창(이전) |
| --- | --- | --- | --- | --- | --- |
| 1.1 | 공통 계약·합성 fixture·시험 조합 | R01 / TASK-058 | RB-03 및 승인 변경 | 동일 SHA, fixture·CD/KM-T 시험 조건 | 12/3 |
| 1.2 | 실제 PREP·필수값·가격/자료 검증 | R02 / TASK-060 | 1.1의 정확 규칙; 독립 fixture 가능 | KM-T02/T05 및 I2 인계, 누락/충돌 차단 | 12/3, 12/4 인계 목표 |
| 1.3 | 실제 업무/API·저장·영수증·결과 판정 | R03 / TASK-061 | 1.1; 1.2/1.5와 직접 IF ACK 후 연결 | 실행 명령·API/저장·경합·불명 근거, KM-T03/T06–09 | 12/3 |
| 1.4 | 원본·승인·결과 웹 UI | R04 / TASK-062 | 1.1; 1.3과 직접 IF ACK | 브라우저 정상/오류·UI/API 맵, KM-T01/T02/T05/T06 | 12/3 |
| 1.5 | 격리 Runtime·크몽 adapter·독립 관측 | R05 / TASK-063 | 1.1; 1.3/1.4와 직접 IF ACK | 합성 인증/실패/불명/관측, KM-T04/T06/T07/T10 | 12/3, 가용성 확인 필요 |
| 1.6 | 공동 mock 수용 판정 | R01 / TASK-058 | 1.2–1.5 실제 모듈 연결 및 해당 IF 직접 ACK | CD-08 및 동일 후보 KM-T01–10 전부 PASS; 아니면 부분/BLOCKED 기록 | 12/3 목표 |
| 2.1 | 개정 문서·자기 성찰 결과·인계 근거 | R01 제출 준비 / R02 PREP 근거 | 1.1 및 실제 담당 결과; 문서 독립 작성 가능 | DLV-01–06 초안 검토; DLV-06 실제 시험 기록 별도 | 12/4 목표 |
| 2.2 | 중간발표 PT와 검증된 시연 | R01 발표 준비 / 각 기존 TASK 증거 | 1.6 실제 도달 수준, 2.1, 시연환경 | 실제 표시/파일/시간/재현/실패 대체 확인 | 12/8; 12/7 리허설 후보 |

당시 핵심 경로는 1.1 → 1.2–1.5(직접 IF 합의) → 1.6 → 2.2이며 2.1 초안 및 독립 시험은 병렬 가능했다. 12/3 제출본 자체에서도 실제 공수·버퍼는 미확인이었다.

## 8. 12/8 재설계 추진 순서 및 완료 기준

[구현 순서 원본](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)은 R01이 설계 브랜치에서 승인한 구현 우선순위다. 운영 TASK의 담당·기한 또는 완료 상태를 바꾸지 않는다. 원본 작성 당시 상태와 현재 검증 기록을 구별한다.

| ID | 우선순위 | 작업 | 선행 | 원본 기록 상태 | 원본 완료 기준 |
| --- | --- | --- | --- | --- | --- |
| R1 | P0 | 설계 변경분 확정 및 실제 DB/API 검증 | 없음 | OPEN | Tested minimal DB/API contract and code delta; concrete failure evidence and decisions preserved. |
| R2 | P0 | 기존 제품 후보 재검증 및 남은 결함 보완 | 없음 | CANDIDATE_NOT_RUNTIME_VERIFIED | Independent F01–F03 rerun with actual same candidate, product-level valid input and receipt. |
| R3 | P1 | Google SSO 및 DB/API/작업 처리 최소 변경 | R1 | OPEN | Existing flows pass and affected new contracts implemented and PG14 verified. |
| R4 | P1_FIRST_NEW_EXTERNAL_PATH | 서버 인증 보존·재사용 구현 | R1 exact storage and auth contract | OPEN | Synthetic/MOCK server retained path verified independently; separate actual activation gate. |
| R5 | P2 | 통합 검증 및 MVP 수용 | R2; R3; R4 | OPEN | Evidence reviewed by affected owners, actual gate outcomes recorded without counting supporting probes as product pass. Any actual platform test needs explicit authorization and conditions. |
| R6 | P3 | 공통 기준 채택/배포 및 확장 | R5 | HOLD_UNTIL_VERIFIED | Shared adoption and permitted rollout based on evidence, not inferred from this decision. |

| ID | 원본 세부 작업 |
| --- | --- |
| R1 | 39Q/55W classification exists; verify affected 257 branches by actual use, no rewrite of unrelated baseline; run PG14 DB28 DDL, safe ID/reference/record writer, receipt ordering, acceptance/entry protection and recovery cases; derive concrete changes for 40 routes, existing wire compatibility, SSO callback/creation/session, preparation and approval continuations; validate JSON Schema and minimal data needs |
| R2 | F01 full description implemented candidate; frozen package period missing; F02 public address scope and actual authorized asset preview open; fail closed incomplete approval; F03 MOCK title validation candidate; run PG/HTTP/browser regression and no invalid external effect |
| R3 | Reuse PG/HTTP/worker/runtime modules; adapt only changed account, lesson/copy, operations and identity contracts; End independent work at user action; use existing ref/target/content rather than mandatory generic key; avoid dedicated wait queue; Control capacity, admission order, exclusive same effect scope, unknown effect handling; queue only if required; Preserve current data and migration/compatibility; no forced UUID rewrite |
| R4 | Reuse remote runtime / viewer / pg_auth / isolated contexts; Implement consent, encrypted secret storage and safe refs, export/restore, identity recheck, expiry/reauth, renewal, revoke/delete; no long-lived browser requirement; Test synthetic restoration after process restart, multi-user isolation, stale update, permission denial, no secret logs, cleanup and missing/corrupt state; per-platform actual feasibility and permission before live |
| R5 | Common PG14 Python3.12 locked baseline, full API/UI/browser end-to-end on exact snapshot; Normal first Kmong MOCK receipt + error/partial/unknown/no duplicate, restore/revoke, concurrent users, response loss/restart; Existing 22 official product acceptance cases remain 0 registered full cases in pinned gate; implement and execute applicable formal cases, report scope separately; T5-08 actual model requires approval |
| R6 | Review actual migration, security/storage deployment, capacity, consent/retention UI, platform-specific auth limitations; Coordinate affected R02/R03/R04/R05, integrate design/product after gates; separate actual live authorization; Expand additional supported platforms in approved scope; local and transfer remain deferred |

실제 외부 실행·팀 공통 채택·배포는 별도 승인 및 검증이 필요하다.
