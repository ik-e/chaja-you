# R05 숨고 레슨 주요 경로 클릭 흐름 — 기존 영상과 로그인 화면 실측

- 작성 2026-12-14 · 원 촬영 2026-12-10 · 로그인된 기존 계정의 가림 영상
- 기존 팀 영상에서 클릭 전후 이미지를 발췌했다. S09–S14는 2026-12-14 23:44–23:48 KST에 실제로 클릭한 단계다.
- 각 쌍은 동작 부분만 잘라 개인정보를 제외했다. 빨간 테두리는 기존 클릭 또는 선택 위치다. URL은 공개 패턴으로 정규화했다.
- team은 과거 영상 범위의 근거다. 저장·게시·삭제 결과의 새 실측은 포함되지 않는다.

[통합 레퍼런스](R05-SOOMGO-REFERENCE-INTEGRATED-20261214.md) · [JSON](R05-SOOMGO-REFERENCE-INTEGRATED-20261214.json)

## 1. 한눈에 보기

~~~mermaid
flowchart LR
  N1["SOOMGO-P01 대표 홈<br/>/"]
  N2["SOOMGO-P06 고수 프로필<br/>/profile"]
  N3["SOOMGO-P06.1 내 소개 편집"]
  N4["SOOMGO-P07 제공 서비스 관리<br/>/profile/services"]
  N5["SOOMGO-P07.1 서비스 추가"]
  N6["SOOMGO-P07.1.1 검색·선택 상태"]
  N7["SOOMGO-P07.1.2 대표 서비스 해제 차단 안내"]
  N1 -->|"S01 프로필"| N2
  N2 -->|"S02 내 소개 편집"| N3
  N2 -->|"S03 제공 서비스"| N4
  N4 -->|"S04 서비스 추가"| N5
  N5 -->|"S05 서비스 검색"| N6
  N6 -->|"S06 보컬 레슨"| N7
~~~

## 2. 전체 단계

| 단계 | 출발 URL | 요소·동작 | 도착 URL | 탭 | 결과 | 영상 시각 |
| --- | --- | --- | --- | --- | --- | --- |
| [S01](#s01) | `https://soomgo.com/` | 프로필 · 상단 링크 / 클릭 | `https://soomgo.com/profile` | same_tab | 기존 고수 홈에서 관리 프로필 표시 | [1-1 9.00–13.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| [S02](#s02) | `https://soomgo.com/profile` | 내 소개 편집 · 프로필 버튼 / 클릭 | `https://soomgo.com/profile` · 부모 URL | same_tab | 같은 URL에 소개 편집 팝업 표시 | [1-2-1 2.00–5.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) |
| [S03](#s03) | `https://soomgo.com/profile` | 제공 서비스 · 프로필 행 / 클릭 | `https://soomgo.com/profile/services` | same_tab | 기존 서비스 목록과 편집·삭제 아이콘 표시 | [2-1 1.70–3.50초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) |
| [S04](#s04) | `https://soomgo.com/profile/services` | 서비스 추가 · 버튼 / 클릭 | `https://soomgo.com/profile/services` · 부모 URL | same_tab | 같은 URL에 서비스 분류·검색·선택 팝업 표시 | [2-1 3.50–5.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) |
| [S05](#s05) | `https://soomgo.com/profile/services` · 부모 URL | 서비스 검색 · 텍스트 입력 / 보컬 입력 | `https://soomgo.com/profile/services` · 부모 URL | same_tab | 보컬 레슨과 보컬 공연이 구분되어 표시 | [2-2 0.50–4.50초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| [S06](#s06) | `https://soomgo.com/profile/services` · 부모 URL | 보컬 레슨 · 체크 모양 버튼 / 해제 시도 | `https://soomgo.com/profile/services` · 부모 URL | same_tab | 대표 서비스 해제 차단과 체크·3/20 유지 | [2-2 6.60–7.30초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| [S07](#s07) | `https://soomgo.com/profile/services` · 부모 URL | 보컬 공연 · 체크 모양 버튼 / 선택 | `https://soomgo.com/profile/services` · 부모 URL | same_tab | 임시 선택 수 3/20→4/20와 등록하기 활성 | [2-2 11.60–13.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| [S08](#s08) | `https://soomgo.com/profile/services` · 부모 URL | 보컬 공연 · 체크 모양 버튼 / 선택 해제 | `https://soomgo.com/profile/services` · 부모 URL | same_tab | 임시 3/20으로 복귀, 등록하기 색 유지 | [2-2 13.70–16.30초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |

## 3. 단계별 캡처

### S01

**프로필** · 클릭. 기존 고수 홈에서 관리 프로필 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S01 이전](soomgo-click-flow-20261214/S01-1before.jpg) | ![S01 이후](soomgo-click-flow-20261214/S01-2after.jpg) |

### S02

**내 소개 편집** · 클릭. 같은 URL에 소개 편집 팝업 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S02 이전](soomgo-click-flow-20261214/S02-1before.jpg) | ![S02 이후](soomgo-click-flow-20261214/S02-2after.jpg) |

### S03

**제공 서비스** · 클릭. 기존 서비스 목록과 편집·삭제 아이콘 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S03 이전](soomgo-click-flow-20261214/S03-1before.jpg) | ![S03 이후](soomgo-click-flow-20261214/S03-2after.jpg) |

### S04

**서비스 추가** · 클릭. 같은 URL에 서비스 분류·검색·선택 팝업 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S04 이전](soomgo-click-flow-20261214/S04-1before.jpg) | ![S04 이후](soomgo-click-flow-20261214/S04-2after.jpg) |

### S05

**서비스 검색** · 보컬 입력. 보컬 레슨과 보컬 공연이 구분되어 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S05 이전](soomgo-click-flow-20261214/S05-1before.jpg) | ![S05 이후](soomgo-click-flow-20261214/S05-2after.jpg) |

### S06

**보컬 레슨** · 해제 시도. 대표 서비스 해제 차단과 체크·3/20 유지.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S06 이전](soomgo-click-flow-20261214/S06-1before.jpg) | ![S06 이후](soomgo-click-flow-20261214/S06-2after.jpg) |

### S07

**보컬 공연** · 선택. 임시 선택 수 3/20→4/20와 등록하기 활성.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S07 이전](soomgo-click-flow-20261214/S07-1before.jpg) | ![S07 이후](soomgo-click-flow-20261214/S07-2after.jpg) |

### S08

**보컬 공연** · 선택 해제. 임시 3/20으로 복귀, 등록하기 색 유지.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S08 이전](soomgo-click-flow-20261214/S08-1before.jpg) | ![S08 이후](soomgo-click-flow-20261214/S08-2after.jpg) |

## 4. 알게 된 점

이번 검토에서 공고에 가장 가까운 범위는 고수 프로필과 제공 서비스 연결이다. 공식 안내에서 제공 서비스 연결은 요청서 수신 대상을 정하는 작업이다. 신규 제공 서비스의 등록 UI는 /profile/services의 추가 팝업이지만 독립 레슨 상품이나 생성 후 새 ID의 근거는 없다. 마켓 상품·스마트견적·받은 요청의 견적 발송은 별도 자원이다.

## 5. 한계

기존과 현재 화면이 달라졌는지, 신규 가입·인증의 경로, 저장과 실제 CRUD 반영은 해당 화면의 안전한 추가 관측이 필요하다. 카테고리 전수 대조의 범위는 통합본 5절에 기록했다.

## 6. 로그인 화면 클릭 실측

2026-12-14 23:44–23:48 KST · 로그인한 기존 고수 계정. 로그인된 Chrome 창에서 실제로 클릭하고 클릭 전후 주소와 화면 문구를 확인했다. 저장·등록·삭제 버튼은 실행하지 않았다.

2026-12-15 09:21–09:26 KST에 같은 경로를 재실측하여 가림 스크린샷 6쌍을 추가했다. 촬영 전에 화면 표시용 CSS로 계정 정보·프로필 값·사진을 가리고 Chrome 계정 표시도 제외했다. 빨간 테두리는 클릭 직전 위치다. 이전 단계의 도착 화면이 다음 출발 화면과 같으면 같은 촬영본을 사용했다.

| 단계 | 출발 URL | 클릭 요소 | 도착 URL | 새 탭 | 결과 |
| --- | --- | --- | --- | --- | --- |
| [S09](#s09) | https://soomgo.com/ | 프로필 (상단 링크) | https://soomgo.com/profile | 없음 | 고수 프로필에 내 소개 편집과 제공 서비스가 표시됐다. |
| [S10](#s10) | https://soomgo.com/profile | 내 소개 편집 (프로필 버튼) | https://soomgo.com/profile | 없음 | 숨고 활동명·한 줄 소개·연락 가능 시간·직원수·링크와 비활성 저장 버튼이 표시됐다. |
| [S11](#s11) | https://soomgo.com/profile | 상단 닫기 (머리글 아이콘) | https://soomgo.com/profile | 없음 | 편집 화면이 닫히고 고수 프로필이 표시됐다. |
| [S12](#s12) | https://soomgo.com/profile | 제공 서비스 (프로필 행) | https://soomgo.com/profile/services | 없음 | 제공 서비스 페이지에 기존 보컬 레슨과 서비스 추가가 표시됐다. |
| [S13](#s13) | https://soomgo.com/profile/services | 서비스 추가 (버튼) | https://soomgo.com/profile/services | 없음 | 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다. |
| [S14](#s14) | https://soomgo.com/profile/services | 상단 닫기 (머리글 아이콘) | https://soomgo.com/profile/services | 없음 | 추가 팝업이 닫히고 기존 제공 서비스 목록이 표시됐다. |

### S09

- 클릭 전 · 고수 홈 상단에 프로필 링크가 표시됐다.
- 클릭 후 · 고수 프로필에 내 소개 편집과 제공 서비스가 표시됐다.
- 연결 정의 · SOOMGO-P01, SOOMGO-P06, SOOMGO-T010

![S09 클릭 전 가림 화면](soomgo-click-flow-20261214/S09-1before.jpg)

![S09 클릭 후 가림 화면](soomgo-click-flow-20261214/S09-2after.jpg)

### S10

- 클릭 전 · 고수 프로필에 내 소개 편집 버튼이 표시됐다.
- 클릭 후 · 숨고 활동명·한 줄 소개·연락 가능 시간·직원수·링크와 비활성 저장 버튼이 표시됐다.
- 연결 정의 · SOOMGO-P06, SOOMGO-P06.1, SOOMGO-T011

![S10 클릭 전 가림 화면](soomgo-click-flow-20261214/S10-1before.jpg)

![S10 클릭 후 가림 화면](soomgo-click-flow-20261214/S10-2after.jpg)

### S11

- 클릭 전 · 내 소개 편집 머리글에 이름 없는 아이콘 버튼이 표시됐다.
- 클릭 후 · 편집 화면이 닫히고 고수 프로필이 표시됐다.
- 연결 정의 · SOOMGO-P06.1, SOOMGO-P06, SOOMGO-T031

![S11 클릭 전 가림 화면](soomgo-click-flow-20261214/S11-1before.jpg)

![S11 클릭 후 가림 화면](soomgo-click-flow-20261214/S11-2after.jpg)

### S12

- 클릭 전 · 프로필에 제공 서비스 행과 기존 레슨 요약이 표시됐다.
- 클릭 후 · 제공 서비스 페이지에 기존 보컬 레슨과 서비스 추가가 표시됐다.
- 연결 정의 · SOOMGO-P06, SOOMGO-P07, SOOMGO-T019

![S12 클릭 전 가림 화면](soomgo-click-flow-20261214/S12-1before.jpg)

![S12 클릭 후 가림 화면](soomgo-click-flow-20261214/S12-2after.jpg)

### S13

- 클릭 전 · 제공 서비스 목록에 서비스 추가 버튼이 표시됐다.
- 클릭 후 · 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다.
- 연결 정의 · SOOMGO-P07, SOOMGO-P07.1, SOOMGO-T021

![S13 클릭 전 가림 화면](soomgo-click-flow-20261214/S13-1before.jpg)

![S13 클릭 후 가림 화면](soomgo-click-flow-20261214/S13-2after.jpg)

### S14

- 클릭 전 · 서비스 추가 머리글에 이름 없는 아이콘 버튼이 표시됐다.
- 클릭 후 · 추가 팝업이 닫히고 기존 제공 서비스 목록이 표시됐다.
- 연결 정의 · SOOMGO-P07.1, SOOMGO-P07, SOOMGO-T032

![S14 클릭 전 가림 화면](soomgo-click-flow-20261214/S14-1before.jpg)

![S14 클릭 후 가림 화면](soomgo-click-flow-20261214/S14-2after.jpg)
