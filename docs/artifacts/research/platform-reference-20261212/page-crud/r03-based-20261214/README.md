# R03 산출물 기반 7개 플랫폼 레퍼런스 — R01 작업본

[합의된 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 크몽 예시](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/kmong.md).

**공동/독립 검증 전.** R03 공식 ID 134개, 추가 후보 2개와 기존 크몽 신규 폼 후보 1개를 분리했다. 플랫폼별 전이도, 페이지·전이 정의표, 입력 폼·제약 정의표를 JSON 원본과 Markdown 표현으로 작성했다. R03 관측 판정은 유지하고 기존 R01·R04/R05 통합 자료의 추가 필드·행동을 출처와 함께 보완했다. 새 플랫폼 조사나 R03의 산출물 수정은 하지 않았다.

| 플랫폼 | 문서 | JSON | 공식 화면 | 별도 후보 | 전이 행 | 입력 정의 | 복합 조건 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 크몽 | [도식·정의표](kmong.md) | [JSON](kmong.json) | 24 | 1 | 29 | 70 | 13 |
| 탈잉 | [도식·정의표](taling.md) | [JSON](taling.json) | 23 | 2 | 37 | 26 | 10 |
| 숨고 | [도식·정의표](soomgo.md) | [JSON](soomgo.json) | 22 | 0 | 30 | 18 | 5 |
| 프람피 | [도식·정의표](prompie.md) | [JSON](prompie.json) | 29 | 0 | 36 | 38 | 9 |
| 뮬 | [도식·정의표](mule.md) | [JSON](mule.json) | 10 | 0 | 13 | 13 | 3 |
| 힙합플레이야 | [도식·정의표](hiphopplaya.md) | [JSON](hiphopplaya.json) | 13 | 0 | 15 | 15 | 6 |
| 힙합LE | [도식·정의표](hiphople.md) | [JSON](hiphople.json) | 13 | 0 | 16 | 9 | 6 |


합계: 공식 화면 134, 후보 3, 전이 행 176, 입력 정의 189, 복합 조건 기록 52. 행 수는 완료율이 아니며 CRUD별 표현과 반복 폼을 포함한다.

## 기존 경로 판정

| 플랫폼 | C 등록 | R 조회 | U 수정 | D 삭제 |
| --- | --- | --- | --- | --- |
| 크몽 | 부분 | 결과 기록 | 결과 기록 | 미관측 |
| 탈잉 | 부분 | 결과 기록 | 결과 기록 | 결과 기록 |
| 숨고 | 부분 | 결과 기록 | 결과 기록 | 부분 |
| 프람피 | 부분 | 결과 기록 | 결과 기록 | 부분 |
| 뮬 | 결과 기록 | 결과 기록 | 미관측 | 결과 기록 |
| 힙합플레이야 | 결과 기록 | 결과 기록 | 미관측 | 결과 기록 |
| 힙합LE | 결과 기록 | 결과 기록 | 미관측 | 결과 기록 |


기존 R01 통합 자료의 경로 판정을 재표현한 것으로 Golden Case 및 대표 분기 전체 충족을 뜻하지 않는다. R03 STEP05 세부 전이 판정은 페이지 표에서 유지한다.

## 우선 공백

- 크몽: 신규 생성·심사/공개·삭제·판매중 수정, 필드/버튼 식별, 추가 옵션 조건.
- 탈잉: 심사/공개·운영 중 관리, 그룹·일정·장소 조건, 생성/삭제 동일 ID.
- 숨고: 서비스 연결/해제 영속 결과, 질문지, 레슨 대상 범위 결정(프로필·마켓·견적 분리).
- 프람피: 분야/커리큘럼/가격 행 신규·삭제 및 등록 대상 범위 결정.
- 게시글형 3개: 수정 화면·저장·동일 ID 결과, 삭제 동일 ID 및 조건부 폼·비용/옵션.

## 검증 및 적용 경계

구조 검사: 7 플랫폼, 28 CRUD 결과 정의, 134 공식 ID 및 후보 3개, 모든 전이 출발/도착 및 필드 소속 ID 유효. JSON에서 도식 및 표 파생. 내용 검증은 제출 문서 및 기존 구조화 기록의 대조까지이며 원천 영상 전수 재판독, HTML/DOM/HAR 원문, 서버 집행, 외부 실행 및 독립 검증 미수행. 관측 조건은 필수 접근 조건으로 확정하지 않는다. 기존 원본과 R01 크몽 예시·DB·TASK는 변경하지 않는다. 작업본 검토 후 채택하고 중복 정본을 유지하지 않는다.
