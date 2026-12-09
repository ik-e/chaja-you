# 중간 발표 전 제출 문서 — 최신 원고 검토 안내

2026-12-09. 공식 제출 전 Markdown 검토본. [최신 문서 목록](./README.md)에서 01–06 본문, API·DB 별첨을 읽는다. 기존 7개 PDF(51페이지)는 이전 da4fcecf 원고의 검수본으로 최신 원고와 다르다. PDF 페이지 번호로 최신 원고를 검토하지 않는다.

| 역할 | 우선 확인 |
| --- | --- |
| R01 | 서비스 범위·정본 투영·교육 가이드·최종 제출 여부 |
| R03 | API/DB와 실제 시험 범위, 편집본·최신본 상태 |
| R04 | 기획·WBS, UI/사용자 흐름 및 시연 일치 |
| R05 | 플랫폼 근거, 인증·실행·관측 범위 |
| R02 | 복귀 또는 가능한 경우 정보 추출 근거; 필수 응답 아님 |

이 범위는 기존 검토 안내를 유지한 것이며 새로운 작업 배정이 아니다. 기존 R03 4건/R05 3건 의견과 반영 기록은 [R03](./midterm-r03-review-20261209.json), [R05](./midterm-r05-review-20261209.json)에 보존한다. 최신 원고에 대한 팀원 확인은 아직 없다.

최신 [TASK-068](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-068.json)은 검토 중이다. R03 로컬 MOCK 후보의 검증과 R04/R05 확인, TASK-070 전체 시연 판정은 별개다. 7개 플랫폼 MVP 목표·외부 실행·신규 HTTP·DB28 전체 이관, 실제 모델 성찰·가이드 적합성 및 WBS 일정/공수의 공백을 완료로 표현하지 않는다.

[이번 정본 경계 보완 검증](./projection-remediation-qa-20261209.json) · [이전 팀 검토 기록](https://github.com/ik-e/chaja-you/blob/6eac5b175f49174a83131da0cec1480eedc3f7f5/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/TEAM-REVIEW.md) · [기존 PDF 검수](./midterm-pdf-review-manifest-20261209.json).

[가이드 체크리스트 재검증](./midterm-guide-compliance-recheck-20261209.md). R05는 기준 후보 05592441에서 T69-03 새 레슨 인증 재사용 및 T69-04 관찰 프레임 GAP을 보고했다. R03 게시 수정 후보 55f55aaa의 자체 재실행은 PASS 1·GAP 0·FAIL 0(59초)이며, R05 독립 재검증·R04 최종 대조·TASK-070 통합 판정은 남았다. [R05 근거](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) · [R03 근거](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/evaluations/EVIDENCE-TASK-068-20261209.json) · [Draft PR #98](https://github.com/ik-e/chaja-you/pull/98).
