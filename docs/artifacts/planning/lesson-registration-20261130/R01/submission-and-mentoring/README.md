# 12/2 멘토링·제출·중간발표 준비

2026-12-02 · 찾아you · R01. 설계 기준 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`.

## 현재 멘토링 자료 — 검토 목적별 대표 문서

Notion 멘토님 피드백 공간에서 프로젝트 맥락·진행 상황·검토 질문을 안내하고 의견을 받는다. 아래 네 링크는 현재 Notion에 연결된 정확한 검토 버전이다. 모든 자료를 순서대로 읽거나 별도 통합 검토본을 먼저 읽을 필요가 없다.

| 읽는 목적 | 고정 검토 자료 |
|---|---|
| 기획·서비스 요구사항 배경 | [기획안 V1.2](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.md) — 11/26 후속 설계의 기초 및 당시 기획 가설 |
| 플랫폼 조사·설계 도출 근거 | [7개 플랫폼 통합 분석서](https://github.com/ik-e/chaja-you/blob/4ee0860d3f95736b02dfeb3aad1eb00588e3b344/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/PLATFORM-ANALYSIS-MENTOR-20261202.md) — 공통·고유 정보, 업무·제약, 설계 반영 |
| 사용자 행동·정상·오류·예외 흐름 검토 | **[사용자 스토리 설계서](https://github.com/ik-e/chaja-you/blob/9c5bdf4e57cfa9e477020c156086f816bd608e3d/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/USER-STORY-MENTOR-RB03.md)** — 14개 이용 상황의 화면·행동별 검토 |
| 데이터 구조·필드·관계 검토 | **[DB 논리·물리 설계서](https://github.com/ik-e/chaja-you/blob/9c5bdf4e57cfa9e477020c156086f816bd608e3d/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/DB-DESIGN-MENTOR-RB03.md)** — ERD, 9개 테이블·97개 컬럼, 제약·예시·부하 검토 |

Notion의 의견과 팀의 설계 판단·반영 결과는 구분한다. 현재 공유된 고정 문서를 수정하지 않고 후속 변경은 새 검토 revision과 함께 안내한다. 공식 제출·접수, 실행 승인 또는 실제 제품 수용을 의미하지 않는다.

## 피드백 판단 및 적용 — 12/9 보완 후보

[12/9 통합 피드백 원장](FEEDBACK-TRACE-20261209.json) · [수정 전 검증 기록](FEEDBACK-TRACE-AUDIT-20261209.json) · [보완 후 재검증](FEEDBACK-TRACE-RECHECK-20261209.json). 82개 출처 단위(기존 63, 강사 일일 5, 멘토 댓글 9, 회의 요약 5), 20개 주제. 79개 적용 판단(수용 37, 부분 28, 대체 7, 기존 문서/설계 수준 충족 6, 보류 1)과 긍정 평가 3개를 구분한다. 이 숫자는 구현 완료율이 아니다. 원래 63개 의견 및 판단은 보존한다. 11/27 형식 권고는 중복 가능 보조 출처로 직접 연결했다.

현재 조회는 각 항목의 `current_review`와 그룹의 `current_review`를 사용한다. 기존 12/3 판단/owner/상태는 이력이다. `task_links`의 direct_scope_only는 현재 시연 범위만, reference_only는 참고이며 작업 배정·의무가 아니다. PHASE-20261209-01 / TASK-067~070 시연 우선, 전체 설계 확대 보류. 신규 API/DB 문서 상세 보완은 정적 검증 근거이며 실제 v2/이관 완료가 아니다. 실제 PT/PDF, 시연 통합, PG16/교육 조건, 실제 강사 업무, operations 예외 설명은 기존 작업에서 확인한다. 댓글 9개/페이지 10개 차이 및 원음성·요약 중복은 미확인. 외부 답변·제출·제품·TASK 변경 없음.

## 피드백 판단 및 적용 — 12/3 (이력)

[INTENT-GOV-002](../../../../../human/INTENT.md#intent-gov-002--근거-기반-피드백-판단-및-선택적-반영)과 저장소 실행 지침에 따라 [통합 피드백 원장](FEEDBACK-TRACE-20261203.json)의 `observations`(63개 출처), `dispositions`(개별 판단), `groups`(19개 대응 주제), `follow_up_items`(6개 기존 작업 후속 참고), `pending_decisions`(이번 검토에서 신규 반환 0건)를 사용한다. 의견 수용과 실제 변경·검증·제출을 구별한다. 기존 승인 설계와 실제 진행을 기준으로 관련 TASK·상세설계·구현 계획·검증 및 제출 준비에서 피드백을 필요한 때 참고하고, 실제로 필요한 변경만 적용한다. 이미 정한 정책이나 위임한 세부 사항을 별도 선결 결정·신규 TASK로 만들거나 모든 피드백을 즉시 반영하지 않는다. 실제 중요한 상위 변경·공식 필수 조건 충돌·미해결 공유 계약·별도 권한 필요가 확인될 때만 권한자에게 반환한다. 기존 승인·HOLD·검증/공식 제출 조건과 과거 원장 및 Notion 고정 검토 자료는 유지한다.


## 제출 개정 후보 S2.0-RB03 — 12/3

공식 접수와 별개인 제출용 개정 후보 7개. 기존 멘토링 고정 참조·S1.0 제출 후보는 유지한다. [제출물 상태 인덱스](../../../../../submissions/README.md)에서 개정 후보와 이전 후보를 함께 확인한다.

| ID | 개정 후보 | 작성 상태 |
| --- | --- | --- |
| DLV-01 | [기획서·요구사항 명세서](../../../../../step1/submission-rb03/기획서_제출본.md) | S2.0-RB03 초안 작성·참조 검사 완료; 요구사항의 최종 의미 검토 및 실제 수용 근거 대기 |
| DLV-02 | [WBS](../../../../../step1/submission-rb03/WBS_제출본.md) | S2.0-RB03 초안 작성·참조 검사 완료; 담당 실적·잔여 공수·공식 양식 검토 대기 |
| DLV-03 | [API 설계서](../../../../../step2/submission-rb03/API_설계_문서.md) | S2.0-RB03 40 API 개정 후보; 실제 HTTP·IF 검증 및 상세 예시 검토 대기 |
| DLV-04 | [DB 설계서](../../../../../step2/submission-rb03/데이터베이스_스키마_설계서.md) | S2.0-RB03 9관계·97컬럼 개정 후보; 실제 PG·권한·성능 검증 및 형식 검토 대기 |
| DLV-05 | [단일 에이전트 상태 전이 설계서](../../../../../step3/submission-rb03/단일에이전트_상태전이그래프_설계서.md) | S2.0-RB03 9개 항목 개념 설계 후보; 실제 구현 노드·실행 근거 검토 대기 |
| DLV-06 | [자기 성찰 테스트 결과서](../../../../../step3/submission-rb03/자기성찰_테스트결과서.md) | S2.0-RB03 8개 항목 시험 계획; 실제 A/B 결과 미확인 |
| DLV-13 | [중간발표 내용 초안](../../../../../step4/submission-rb03/중간발표_내용초안.md) | S2.0-RB03 10개 장표 내용 초안; PPT·실제 시연·리허설 대기 |

정형 원본: [SUBMISSION-REVIEW-SOURCE-RB03-STEP1.json](SUBMISSION-REVIEW-SOURCE-RB03-STEP1.json) · [SUBMISSION-REVIEW-SOURCE-RB03-STEP2.json](SUBMISSION-REVIEW-SOURCE-RB03-STEP2.json) · [SUBMISSION-REVIEW-SOURCE-RB03-STEP3-MIDTERM.json](SUBMISSION-REVIEW-SOURCE-RB03-STEP3-MIDTERM.json). 실제 A/B·PPT·리허설 및 제출 접수는 별도.

## 중간발표 현재 작업 — 12/4

[발표 판단 원장](MIDTERM-DECISION-TRACE-20261203.json)의 PRES-E-41~56 및 [R01 입력](../../../../../human/responses/HRESP-20261203-06_midterm-decision-trace.md)을 현재 제작·판단 참조로 사용한다. 본편은 21장 작업 기준(3/3/9/4/2; 2/2/7/7/1분+여유 1분), 실제 장표 수·시간은 검증 후 조정한다. 12/4 S02/S06/S08/S09/S15/S17 부분 검토본 제작 및 렌더·영역·파일·노트 검사 완료. 후속 전체 흐름 긍정·세부 디자인 피드백을 받아 S02/S06/S09 개선 후보 3장을 별도 제작·렌더 검토·구조 검사했다(전체 디자인 미확정). 이어 제목 상단 고정형의 단조로움에 대한 피드백으로 S02/S06/S09의 내용 유지·구도 변주 후보 3장을 별도 제작·렌더 교정했다. 기존 S2.0-RB03 내용 초안은 당시 제출용 후보로 유지한다. 전체 디자인/최신 WBS·성과·실제 시연·대체자료·부록·리허설·공식 제출은 대기. [최신 독립 CI](https://github.com/ik-e/chaja-you/actions/runs/47264050383)는 3a305ad7 MOCK 범위, L3 보류/L4 미실행이며 실제 등록 성공으로 표현하지 않는다. PPTX 바이너리는 이번 대화 산출물이며 이 저장소에는 판단·검증 기록을 보존한다.

## 별도 작업 목적

| 읽는 목적 | 문서 |
|---|---|
| 교육 과제 제출 관리 | [제출물 현행화 계획](SUBMISSION-UPDATE-PLAN-20261202.md) — 작성 당시 제출 상태·보완 우선순위 |
| 중간 발표 준비 | [중간발표 준비안](MIDTERM-PREPARATION-20261202.md) — 당시 발표 구성 및 시연 기준 |

<details>
<summary>선택 상세 자료 및 정형 추적 근거</summary>

- [176개 세부 흐름](USER-STORY-FLOWS-RB03.md) · [스토리 추적 원장](USER-STORY-PROJECTION-RB03.json)
- [JSONB 사전 인덱스](DB-JSON-INDEX-RB03.md) (11개 세부 사전의 진입점) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md) · [DB 추적 원장](DB-DESIGN-PROJECTION-RB03.json)
- [준비 작업 원장](SUBMISSION-MENTORING-PREP-20261202.json) — 최초 작성 당시의 계획과 검증 한계. 이후 Notion의 공유 상태·실제 공식 접수를 판정하지 않는다.

</details>

<details>
<summary>이전 검토 구성 — 비교·이력용</summary>

- [이전 사용자 스토리·DB 통합 검토본](MENTORING-DESIGN-BRIEF-20261202.md) — 이전 내부 요약. 현재 Notion의 기본 검토 문서가 아니며 이전 멘토 의견 분류에 팀의 설계 판단이 포함된 부분은 현재 Notion의 구분을 우선한다.
- [이전 통합 검토 인덱스 고정본](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/README.md) · [기존 상세 자료 묶음 고정본](https://github.com/ik-e/chaja-you/tree/9c5bdf4e57cfa9e477020c156086f816bd608e3d/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/)

</details>

2026-12-02 동기화: 변경된 Notion 검토 구성 및 신규 플랫폼 통합 분석서를 기존 인덱스에 반영했다. 이미 공유한 네 문서, 상세 자료, 정형 원장, 제출·발표 준비 자료와 설계 계약의 본문은 변경하지 않았다. Notion 페이지 자체의 편집, 전달·피드백 접수·공식 제출 여부의 변경은 이번 작업에 포함하지 않는다.
