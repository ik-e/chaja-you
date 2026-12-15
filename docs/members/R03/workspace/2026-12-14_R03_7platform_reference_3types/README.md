# 7개 플랫폼 레퍼런스 — R03

기준일: 2026-12-14 · [R01 지시](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R01 기존 작성 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md)

**형식 완성 / 팀 검증용. 플랫폼 조사 완료·실행 가능 승인 아님.** 기존 REF-STEP08의 정의를 세 가지 의미 단위로 연결해 제공한다. 새 플랫폼 조사나 외부 저장/제출/삭제를 하지 않았고, 기존 판정을 승격하지 않았다.

## 플랫폼별 3종 레퍼런스

| 플랫폼 | 페이지 전이도 | 페이지 및 전이 정의표 | 입력 폼 및 제약 정의표 | 지원 근거 |
| --- | --- | --- | --- | --- |
| 크몽 | [24+2 페이지 / 45 전이](kmong/01-page-flow.md) | [45 동작 / 4 CRUD / 10 결과](kmong/02-page-transition.md) | [56 필드 / 5 복합 제약](kmong/03-input-constraints.md) | [정의별 근거](kmong/04-evidence.md) |
| 탈잉 | [23+2 페이지 / 46 전이](taling/01-page-flow.md) | [46 동작 / 4 CRUD / 9 결과](taling/02-page-transition.md) | [30 필드 / 5 복합 제약](taling/03-input-constraints.md) | [정의별 근거](taling/04-evidence.md) |
| 숨고 | [22+0 페이지 / 34 전이](soomgo/01-page-flow.md) | [34 동작 / 4 CRUD / 9 결과](soomgo/02-page-transition.md) | [20 필드 / 3 복합 제약](soomgo/03-input-constraints.md) | [정의별 근거](soomgo/04-evidence.md) |
| 프람피 | [29+0 페이지 / 50 전이](prompie/01-page-flow.md) | [50 동작 / 4 CRUD / 12 결과](prompie/02-page-transition.md) | [38 필드 / 3 복합 제약](prompie/03-input-constraints.md) | [정의별 근거](prompie/04-evidence.md) |
| 뮬 | [10+0 페이지 / 18 전이](mule/01-page-flow.md) | [18 동작 / 4 CRUD / 5 결과](mule/02-page-transition.md) | [13 필드 / 1 복합 제약](mule/03-input-constraints.md) | [정의별 근거](mule/04-evidence.md) |
| 힙합플레이야 | [13+0 페이지 / 22 전이](hiphopplaya/01-page-flow.md) | [22 동작 / 4 CRUD / 5 결과](hiphopplaya/02-page-transition.md) | [15 필드 / 1 복합 제약](hiphopplaya/03-input-constraints.md) | [정의별 근거](hiphopplaya/04-evidence.md) |
| 힙합LE | [13+1 페이지 / 25 전이](hiphople/01-page-flow.md) | [25 동작 / 4 CRUD / 6 결과](hiphople/02-page-transition.md) | [9 필드 / 2 복합 제약](hiphople/03-input-constraints.md) | [정의별 근거](hiphople/04-evidence.md) |

## 검토 범위

| 플랫폼 | 폴더 | 공식 페이지 | 후보 | 입력 필드 | 복합 조건 | 동작 | 전이 | CRUD | 결과 규칙 | 업무 결과 요약 | 정의 합계 | 공백 | 3기준 충족 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 크몽 | kmong | 24 | 2 | 56 | 5 | 45 | 45 | 4 | 10 | 4 | 195 | 485 | 0 |
| 탈잉 | taling | 23 | 2 | 30 | 5 | 46 | 46 | 4 | 9 | 4 | 169 | 427 | 0 |
| 숨고 | soomgo | 22 | 0 | 20 | 3 | 34 | 34 | 4 | 9 | 4 | 130 | 354 | 0 |
| 프람피 | prompie | 29 | 0 | 38 | 3 | 50 | 50 | 4 | 12 | 4 | 190 | 524 | 0 |
| 뮬 | mule | 10 | 0 | 13 | 1 | 18 | 18 | 4 | 5 | 4 | 73 | 191 | 0 |
| 힙합플레이야 | hiphopplaya | 13 | 0 | 15 | 1 | 22 | 22 | 4 | 5 | 4 | 86 | 223 | 0 |
| 힙합LE | hiphople | 13 | 1 | 9 | 2 | 25 | 25 | 4 | 6 | 4 | 89 | 219 | 0 |
| 합계 | - | 134 | 5 | 181 | 20 | 240 | 240 | 28 | 56 | 28 | 932 | 2423 | 0 |

## 사용 순서

1. CRUD 목적·대상·현재 상태를 02의 결과/업무 요약과 비교한다.
2. 01에서 가능한 페이지/전이 구간을 식별하고 02의 목적별 전이 행에서 접근 조건과 행동/도착/효과를 확인한다.
3. 03에서 개별 필드와 복합 조건을 대조하고 근거 링크를 통해 실제 지지 범위를 확인한다.
4. 정의의 공백은 04의 원래 G08 ID와 기존 후보 묶음에 연결되어 있다. 먼저 기존 원천으로 해결하고, 부족한 필수 정보만 승인 후 추가 조사한다. 다른 팀원이 독립 검증하기 전 완료 처리하지 않는다.

## 작성 결정 및 제한

- 플랫폼별 3개 Markdown 문서를 핵심으로 두었다(총 21개). 근거 색인, Mermaid 원문 및 분할도는 지원 파일이다. GitHub에서 01 문서를 열면 Mermaid 렌더링을 지원하는 환경에서 볼 수 있다.
- 전이도는 STEP08 JSON을 기준으로 전이 ID를 전수 생성했다. 동일 대상 인과가 검증되지 않은 연결은 점선으로 표시했다. 기존 그래프의 분할 구성을 재사용했다.
- 기존 모든 정의와 공백 ID, 공식/후보 구분, CRUD 기존 판정 및 출처의 검증 범위를 유지했다. 복합 제약의 관련 필드와 동작 참조는 기존 문구에서 도출한 탐색용 연결로, 새 관측이 아니다.
- 초기 산출물 작성 당시 정확성/충분성 판정, 신규 조사·실행, R01 승인 및 다른 팀원 독립 검증은 수행하지 않았다. 이번 12/15 범위의 제한적 재검토는 아래에 별도로 기록한다. Mermaid 실제 렌더링 검증은 수행하지 못했다.
- 2026-12-15에는 R01 보완 요청에 따라 뮬·힙합플레이야·힙합LE의 기존 전이·필드 정의와 연결된 R04 영상/스크린샷을 재판독하고, R05 교차검토 보고의 해당 플랫폼 기록 및 뮬 DOM 필드 JSON을 대조했다. URL·동일 대상 식별·특수 안내·수정/삭제 근거 설명을 보강했으며, 새 공식 ID나 새 보고서는 만들지 않았다. R05 원본 영상 자체의 재생, DOM/HTML/JS/네트워크 자료 전체 검토, 직접 편집 폼 관측, 서버 집행/지속성 및 팀 독립 검증은 완료되지 않았다.
- 원본 ZIP: `2026-12-14_REF-STEP08_R03_results (1).zip` (SHA-256 `953df18b9c308d79a4bf4a4eace80e20b080e0439e55c6d8d32a4b517912f002`). STEP08 플랫폼 JSON 원본을 재복제하지 않았다. 원본은 제공 ZIP에서 확인할 수 있다.

[구조 검증 결과](VALIDATION.md) · [공통 출처 색인](SOURCE_INDEX.md)

보완 요청 재검토 결과와 잔여 확인 범위는 [검증 기록](VALIDATION.md#보완-요청-재검토)과 각 플랫폼 근거 문서에 연결했다.
