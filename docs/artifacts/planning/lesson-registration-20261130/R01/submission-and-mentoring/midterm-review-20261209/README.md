# 중간발표 팀 검토용 초안 V33

2026-12-09 · R01 · 검토용(공식 제출 또는 제품 수용 아님)

**[현재 검토 대상 V33 HTML](./chajayou_midterm_review_v33.html)** — Download raw file로 받아 브라우저에서 열어 확인. [V27 고정본](https://github.com/ik-e/chaja-you/blob/a4d70a321df6af9de6e0969755516e335fea5f4e/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v27.html) · [Q&A 문항 대응 및 검증 기록](./QA-V28-REVIEW.md)

[V28 고정본](https://github.com/ik-e/chaja-you/blob/747e06507117a642e90152c2a247f4f8682fa597/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v28.html) · [V29 의견 반영 및 검증](./V29-REVIEW.md)

V29: 9장 수치 문장 삭제, 10장 등록 대상 확정/로그인 생략, 11장 팀원 명칭 및 독립 검증의 구체 개선 사례 대응.

본문 14장·목차 1장·상세 29장, 전체 44장. 기존 본문 제목·전개·18분20초 배정 유지. R03 45문항 노트 연결, R05 확보 의견 6개와 PR 검토 반영. 신규 Q27 실제 모델 시험, Q28 제한 보정, Q29 AI 구조 비교. 최신 TASK-070 로컬 MOCK 접수 3건·로그인 2회·회귀 491건(LF 원본 복원 조건), 후속 CRLF 정규화 수정 후 R02 62건 별도 통과. [PR #103](https://github.com/ik-e/chaja-you/pull/103)은 검토 중.

V30 정적 검사 및 88개 단계 DOM 전환, 변경 장표 8·11 overflow 검사, Q&A 복귀·노트 조작 확인. R05 전체 16문항 및 R04 원문 전수 대조, 전체 장표 육안 검토·전체 링크·현장 리허설은 미완료. V25 검증을 현행본에 적용하지 않음. R01 확정 전 병합하지 않으며 기존 설계·제품 코드·TASK는 변경하지 않음.

## V25 이전 검토 이력(당시 상태)

### V25 기록

2026-12-09 · R01 · 검토용(공식 제출 또는 제품 수용 아님)

**[현재 검토 대상: 발표 HTML V25 고정본](https://github.com/ik-e/chaja-you/blob/44d30e84a646c5d135def26598a50bc45ff3e339/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v25.html)** — GitHub 파일 화면에서 Download raw file을 선택한 뒤 브라우저에서 열어 검토합니다. 별도 실행 서버가 필요하지 않습니다. 화살표/Space로 전개, F 전체 화면, N 발표자 노트, O 장표 목록, Q 질의응답 이동 및 본문 복귀.

### 범위와 검토 요청

본문 14장(마지막 장은 감사합니다) 및 Q&A 6장(미확정, 발표 순서 제외). V24의 본문 구성과 전개 순서를 유지하면서 R03·R05의 검토 의견을 반영했습니다. Q&A는 이후 별도 보완합니다. 검토 중에는 HTML을 직접 수정하지 말고 PR에 장표 번호와 근거, 개선 의견을 남겨 주세요.

- 공통: 문제 정의에서 최종 목표까지의 흐름, 어색한 제목·용어 및 불필요한 문장, 읽기 어려운 장표, 사실과 증거의 일치 여부.
- R03: 6~10장 시스템 동작·구현 상태·시연 흐름과 서버/Runtime의 일치.
- R04: 5~10장 이용 흐름·UI 동작·전개 및 실제 시연 화면의 일치.
- R05: 6~12장 외부 플랫폼 지원 범위, 인증·자동화·결과 확인과 독립 검증 근거.
- R02: 참여 가능한 때 플랫폼별 정보/제약 및 지원 범위의 사실관계 확인(부재 중 즉시 검토 요구 없음).

검토 결과는 장표 번호 / 관찰 내용 / 권장 수정 / 근거(가능한 경우)로 남겨 주세요. 별도 TASK 생성이나 공통 설계 변경 요청이 아닙니다.

### 검증 및 한계

- 로컬 Chromium: 본문 14장 + Q&A 6장, 전개 상태 66개 검사, 상자/텍스트 자식 영역 및 가로 넘침 검사 0건. 3·4·6장 라벨 한 줄 표시 확인, 11개 키보드 조작 및 3개 해상도 검사 통과. 수정 장표 렌더링 육안 확인. 검증 환경의 파일 URL 제한으로 동일 HTML 소스를 set_content로 로드해 검사했으며 실제 발표 장비에서는 별도 리허설 필요.
- 잠정 배정 시간 18분 20초(4장 80초→60초, 시연 4분 30초 유지), 20분 기준 여유 1분 40초. 실제 발표·시연 리허설 시간 미측정.
- HTML Git blob `5ec20ccbbf2b4f1bba4ce274a95aaa45f6367e78`, SHA-256 `d0145db5f5387c026f8e4227c668911a4aed749fcbf46cd6fa48e2f3a132be68`. 로컬 검증 파일과 저장소 파일의 동일 Git blob 확인.
- 시연은 크몽 로컬 MOCK 범위. 실제 플랫폼 효과·제품 완료 판정과 구분합니다. [시연 통합 검증 TASK-070](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/tasks/TASK-070.json)은 이 초안의 게시로 완료되지 않습니다.
- 기존 제출물·설계·제품 코드·TASK/공통 원장 변경 없음. 팀 검토 및 R01 후속 확정 전에는 병합하지 않습니다.

### V24 → V25 검토 의견 반영

기준: [V24 고정본](https://github.com/ik-e/chaja-you/blob/ff4f19053301ce30f08b94242204103358a3b142/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v24.html) (이전 검토 대상, 현행 아님). R01 승인에 따라 기존 PR 안에서 보완. 3·4·6·10장 화면, 3·4·8·9·10장 노트/근거, 전역 키보드 처리만 변경. Q&A 6장 자체는 변경하지 않음.

| 출처 | 대상 | 처리 |
| --- | --- | --- |
| R05 | 3~5장 지원 범위 | 3장 'MVP 지원 목표: 7개 플랫폼', 4장 '승인 후 등록 지원'. 5·9장 기존 화면 유지. 실제 지원·실행 범위와 목표 구분. |
| R05 | 6장 배치 | 원격 실행기 연결의 작업 / 결과 라벨 폭 조정, 한 줄 확인. |
| R03 | 4장 차별점 | 범용 AI의 문구 생성/정리를 넘어 원본 재사용·플랫폼별 검증·승인·실행·결과 확인을 연결한다는 설명 노트 보완. 비교 우위 실측 주장 없음. |
| R03 | 8장 노트 | WBS 참조를 20장(Q&A 6번)으로 정정. |
| R03·R05 | 10장 | 최신본 확정/크몽 규격 확인, 최종 미리보기 및 승인/자동 등록, B 크몽 인증 확인/로그인 입력 생략. |
| R03·R05 | 9~10장 근거 | R03 TASK-068 보고 및 R05 독립 재검증 기록 연결. 05592441은 과거 후보로 표시, 최종 리허설 후보로 오인 금지. |
| R05 | 시간 | 4장 60초 잠정 배정, 전체 실측 후 확정. |
| R05 | 키보드 | 버튼 등에 초점이 있는 경우 Enter/Space 기본 동작 유지, 일반 화면에서 기존 전개 단축키 유지. |

남은 사항: TASK-070 통합 시연 판정과 최종 후보 SHA에 맞춘 실행 안내 링크 교체, 실제 리허설 시간 확정, Q&A 별도 보완. 사용자 지정 5단계 표시/14장 본문/6장 보조자료 구조 및 제품 설계·정본은 유지.


## V30 반영 및 검증

[검증 기록](./V30-REVIEW.md) · [V29 고정본](https://github.com/ik-e/chaja-you/blob/3de9c970047b1779e3e391cb553b3bed10cad7c6/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v29.html)

8장 범례 통합 및 향후 계획 명시. 11장 TASK-069 두 독립 검증 사례의 발견 증상·구현 원인·개선 및 재검증 대응. 이전 V29 설명은 변경 이력으로 보존하며 V30 검증 결과를 우선한다.

## V31 반영 및 검증

[검증 기록](./V31-REVIEW.md) · [V30 고정본](https://github.com/ik-e/chaja-you/blob/5fdd7dcf95d90f86ea763e6851bcc7d2b5b9eca9/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/midterm-review-20261209/chajayou_midterm_review_v30.html)

6장의 Google SSO·AI 모델 카드에서 검증 상태 보조 문구만 삭제. 다른 본문 및 Q&A·노트 불변. PDF 9페이지만 변경되었고 다른 20페이지의 렌더링은 동일. 전체 현행 검증 범위는 V30 기록과 V31 변경 검증을 함께 참조.

## V32 변경

9장 ‘지원 가능한 등록, 수정 및 갱신, 삭제, 조회’에서 ‘및 갱신’만 삭제. 10장 보조 문구는 검토 중으로 변경하지 않음. 44장 및 본문 58개 전개 단계 유지. 9장 최종 화면 Chromium 렌더링 및 JavaScript 오류 0건 확인. 첨부 HTML과 Git blob 일치. PDF·팀 드라이브·대시보드 변경 없음.

## V33 변경

- 10장 화면만 수정: 크몽 규격 확인 보조 문구 3개 삭제, ‘승인 및 자동 등록’을 주 단계로 통합, 임시저장·복원/보존 안 함/인증 폐기/보존 동의/인증 재사용으로 축약. ‘접수 확인’으로 통일하며 크몽 MOCK 표제 유지.
- 실제 규격 검사·미리보기·사용자 승인·인증/권한 재확인·만료 처리와 모의 접수 범위는 기존 발표자 노트에 보존. 서비스 설계·구현 변경 아님.
- 44장/본문 58단계 및 18분20초 유지. 10장 외 모든 슬라이드 및 노트·근거 불변. Chromium 1600×968 10장 전체 15단계 전환·텍스트 영역 검사 0건·JS 오류 0건. 첨부본과 Git blob 일치.
- V32 보존. PDF 생성 및 구글 드라이브·대시보드 변경 없음.
