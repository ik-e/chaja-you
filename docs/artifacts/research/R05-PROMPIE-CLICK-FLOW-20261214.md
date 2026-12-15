# R05 프람피 레슨 주요 경로 클릭 흐름 — 기존 영상과 로그인 화면 실측

- 작성 2026-12-14 · 원 촬영 2026-12-10 · 로그인된 기존 계정의 가림 영상
- 기존 팀 영상에서 클릭 전후 이미지를 발췌했다. S08–S14는 2026-12-14 23:44–23:48 KST에 실제로 클릭한 단계다.
- 각 쌍은 동작 부분만 잘라 개인정보를 제외했다. 빨간 테두리는 기존 클릭 또는 선택 위치다. URL은 공개 패턴으로 정규화했다.
- team은 과거 영상 범위의 근거다. 저장·게시·삭제 결과의 새 실측은 포함되지 않는다.

[통합 레퍼런스](R05-PROMPIE-REFERENCE-INTEGRATED-20261214.md) · [JSON](R05-PROMPIE-REFERENCE-INTEGRATED-20261214.json)

## 1. 한눈에 보기

~~~mermaid
flowchart LR
  N1["PROMPIE-P01 대표 홈<br/>/"]
  N2["PROMPIE-P01.2 상단 전문가 메뉴"]
  N3["PROMPIE-P04 전문가 프로필<br/>/partners/profile/me/"]
  N4["PROMPIE-P13 전문가 소개<br/>/partners/profile/me/description/"]
  N5["PROMPIE-P12 위치 및 이동<br/>/partners/profile/me/location/"]
  N6["PROMPIE-P05 기본 정보<br/>/partners/profile/me/basic/"]
  N7["PROMPIE-P15 제공 레슨 분야<br/>/partners/profile/me/services/"]
  N8["PROMPIE-P15.1 하위 분야 체크 목록"]
  N1 -->|"S01 전문가"| N2
  N2 -->|"S02 전문가 프로필"| N3
  N3 -->|"S03 소개"| N4
  N5 -->|"S04 기본 정보"| N6
  N3 -->|"S05 제공 레슨 분야 수정"| N7
  N7 -->|"S07 음악"| N8
~~~

## 2. 전체 단계

| 단계 | 출발 URL | 요소·동작 | 도착 URL | 탭 | 결과 | 영상 시각 |
| --- | --- | --- | --- | --- | --- | --- |
| [S01](#s01) | `https://prompie.com/` | 전문가 · 상단 메뉴 / 메뉴 노출 | `https://prompie.com/` · 부모 URL | same_tab | 전문가 하위 메뉴 표시 | [1-1 0.20–2.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| [S02](#s02) | `https://prompie.com/` · 부모 URL | 전문가 프로필 · 메뉴 링크 / 선택 | `https://prompie.com/partners/profile/me/` | same_tab | 전문가 관리 화면 표시 | [1-1 2.00–4.80초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| [S03](#s03) | `https://prompie.com/partners/profile/me/` | 소개 · 관리 탭 / 클릭 | `https://prompie.com/partners/profile/me/description/` | same_tab | 소개 편집 영역과 저장하기 표시 | [1-2-2 0.10–3.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4) |
| [S04](#s04) | `https://prompie.com/partners/profile/me/location/` | 기본 정보 · 관리 탭 / 클릭 | `https://prompie.com/partners/profile/me/basic/` | same_tab | 기본 정보 항목별 수정 링크가 나타남 | [1-2-1 0.30–2.70초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) |
| [S05](#s05) | `https://prompie.com/partners/profile/me/` | 제공 레슨 분야 수정 · 프로필 구역 버튼 / 클릭 | `https://prompie.com/partners/profile/me/services/` | same_tab | 현재 서비스와 카테고리 선택이 보이는 관리 화면 | [2-1-1 1.50–3.30초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4) |
| [S06](#s06) | `https://prompie.com/partners/profile/me/services/` | 세부 서비스 선택 · 선택 상자 / 열기 | `https://prompie.com/partners/profile/me/services/` | same_tab | 상위 선택지 목록 표시 | [2-1-2 2.50–5.00초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4) |
| [S07](#s07) | `https://prompie.com/partners/profile/me/services/` | 음악 · 선택 상자 항목 / 선택 | `https://prompie.com/partners/profile/me/services/` · 부모 URL | same_tab | 음악 하위 체크 목록 표시 | [2-2 2.15–2.50초](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |

## 3. 단계별 캡처

### S01

**전문가** · 메뉴 노출. 전문가 하위 메뉴 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S01 이전](prompie-click-flow-20261214/S01-1before.jpg) | ![S01 이후](prompie-click-flow-20261214/S01-2after.jpg) |

### S02

**전문가 프로필** · 선택. 전문가 관리 화면 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S02 이전](prompie-click-flow-20261214/S02-1before.jpg) | ![S02 이후](prompie-click-flow-20261214/S02-2after.jpg) |

### S03

**소개** · 클릭. 소개 편집 영역과 저장하기 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S03 이전](prompie-click-flow-20261214/S03-1before.jpg) | ![S03 이후](prompie-click-flow-20261214/S03-2after.jpg) |

### S04

**기본 정보** · 클릭. 기본 정보 항목별 수정 링크가 나타남.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S04 이전](prompie-click-flow-20261214/S04-1before.jpg) | ![S04 이후](prompie-click-flow-20261214/S04-2after.jpg) |

### S05

**제공 레슨 분야 수정** · 클릭. 현재 서비스와 카테고리 선택이 보이는 관리 화면.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S05 이전](prompie-click-flow-20261214/S05-1before.jpg) | ![S05 이후](prompie-click-flow-20261214/S05-2after.jpg) |

### S06

**세부 서비스 선택** · 열기. 상위 선택지 목록 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S06 이전](prompie-click-flow-20261214/S06-1before.jpg) | ![S06 이후](prompie-click-flow-20261214/S06-2after.jpg) |

### S07

**음악** · 선택. 음악 하위 체크 목록 표시.

| 누르기 전 | 누른 뒤 |
| --- | --- |
| ![S07 이전](prompie-click-flow-20261214/S07-1before.jpg) | ![S07 이후](prompie-click-flow-20261214/S07-2after.jpg) |

## 4. 알게 된 점

독립된 레슨 공고에 가장 가까운 대상은 분야 아래의 커리큘럼과 가격 행이다. 제공 분야 연결은 요청 수신과 프로필 자원에 관한 별도 C/D이다. 기존 커리큘럼 가격은 레슨 비용 화면에서 수정·공개 반영 관측. 신규 커리큘럼이 모이는 URL과 생성 결과는 미확인.

## 5. 한계

기존과 현재 화면이 달라졌는지, 신규 가입·인증의 경로, 저장과 실제 CRUD 반영은 해당 화면의 안전한 추가 관측이 필요하다. 카테고리 전수 대조의 범위는 통합본 5절에 기록했다.

## 6. 로그인 화면 클릭 실측

2026-12-14 23:44–23:48 KST · 로그인한 기존 전문가 계정. 로그인된 Chrome 창에서 실제로 클릭하고 클릭 전후 주소와 화면 문구를 확인했다. 저장·등록·삭제 버튼은 실행하지 않았다.

2026-12-15 09:10–09:19 KST에 같은 경로를 재실측하여 가림 스크린샷 7쌍을 추가했다. 촬영 전에 화면 표시용 CSS로 계정 정보·프로필 값·사진을 가리고 Chrome 계정 표시도 제외했다. 빨간 테두리는 클릭 직전 위치다. 이전 단계의 도착 화면이 다음 출발 화면과 같으면 같은 촬영본을 사용했다.

| 단계 | 출발 URL | 클릭 요소 | 도착 URL | 새 탭 | 결과 |
| --- | --- | --- | --- | --- | --- |
| [S08](#s08) | https://prompie.com/ | 전문가 (상단 메뉴 버튼) | https://prompie.com/ | 없음 | 전문가 메뉴가 펼쳐지고 전문가 프로필 링크가 표시됐다. |
| [S09](#s09) | https://prompie.com/ | 전문가 프로필 (메뉴 링크) | https://prompie.com/partners/profile/me/ | 없음 | 최종 주소는 /partners/profile/me/였다. 기본 정보·소개·위치 및 이동·제공 레슨 분야 링크가 표시됐다. |
| [S10](#s10) | https://prompie.com/partners/profile/me/ | 기본 정보 (관리 탭 링크) | https://prompie.com/partners/profile/me/basic/ | 없음 | 기본 정보 화면과 프로필 사진 항목이 표시됐다. |
| [S11](#s11) | https://prompie.com/partners/profile/me/basic/ | 소개 (관리 탭 링크) | https://prompie.com/partners/profile/me/description/ | 없음 | 소개 관리 화면과 소개 제목이 표시됐다. |
| [S12](#s12) | https://prompie.com/partners/profile/me/description/ | 위치 및 이동 (관리 탭 링크) | https://prompie.com/partners/profile/me/location/ | 없음 | 위치 및 이동 주소에 도착했고 제공 레슨 분야 링크가 표시됐다. |
| [S13](#s13) | https://prompie.com/partners/profile/me/location/ | 제공 레슨 분야 (관리 탭 링크) | https://prompie.com/partners/profile/me/services/ | 없음 | 기존 보컬·랩, 카테고리 선택, 서비스 선택, 저장하기가 표시됐다. |
| [S14](#s14) | https://prompie.com/partners/profile/me/services/ | 카테고리 선택 (콤보 상자) | https://prompie.com/partners/profile/me/services/ | 없음 | 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목의 상위 옵션 6개와 비활성 기본 문구인 세부 서비스 선택이 표시됐다. 값을 고르지 않고 Esc로 닫았다. |

### S08

- 클릭 전 · 로그인한 홈에 전문가 버튼이 표시됐다.
- 클릭 후 · 전문가 메뉴가 펼쳐지고 전문가 프로필 링크가 표시됐다.
- 연결 정의 · PROMPIE-P01, PROMPIE-P01.2, PROMPIE-T041

![S08 클릭 전 가림 화면](prompie-click-flow-20261214/S08-1before.jpg)

![S08 클릭 후 가림 화면](prompie-click-flow-20261214/S08-2after.jpg)

### S09

- 클릭 전 · 전문가 프로필 링크의 주소는 /partners/profile/였다.
- 클릭 후 · 최종 주소는 /partners/profile/me/였다. 기본 정보·소개·위치 및 이동·제공 레슨 분야 링크가 표시됐다.
- 연결 정의 · PROMPIE-P01.2, PROMPIE-P04, PROMPIE-T042

![S09 클릭 전 가림 화면](prompie-click-flow-20261214/S09-1before.jpg)

![S09 클릭 후 가림 화면](prompie-click-flow-20261214/S09-2after.jpg)

### S10

- 클릭 전 · 전문가 프로필에 기본 정보 링크가 표시됐다.
- 클릭 후 · 기본 정보 화면과 프로필 사진 항목이 표시됐다.
- 연결 정의 · PROMPIE-P04, PROMPIE-P05, PROMPIE-T005

![S10 클릭 전 가림 화면](prompie-click-flow-20261214/S10-1before.jpg)

![S10 클릭 후 가림 화면](prompie-click-flow-20261214/S10-2after.jpg)

### S11

- 클릭 전 · 기본 정보 화면에 소개 링크가 표시됐다.
- 클릭 후 · 소개 관리 화면과 소개 제목이 표시됐다.
- 연결 정의 · PROMPIE-P05, PROMPIE-P13, PROMPIE-T046

![S11 클릭 전 가림 화면](prompie-click-flow-20261214/S11-1before.jpg)

![S11 클릭 후 가림 화면](prompie-click-flow-20261214/S11-2after.jpg)

### S12

- 클릭 전 · 소개 화면에 위치 및 이동 링크가 표시됐다.
- 클릭 후 · 위치 및 이동 주소에 도착했고 제공 레슨 분야 링크가 표시됐다.
- 연결 정의 · PROMPIE-P13, PROMPIE-P12, PROMPIE-T047

![S12 클릭 전 가림 화면](prompie-click-flow-20261214/S12-1before.jpg)

![S12 클릭 후 가림 화면](prompie-click-flow-20261214/S12-2after.jpg)

### S13

- 클릭 전 · 위치 및 이동 화면에 제공 레슨 분야 링크가 표시됐다.
- 클릭 후 · 기존 보컬·랩, 카테고리 선택, 서비스 선택, 저장하기가 표시됐다.
- 연결 정의 · PROMPIE-P12, PROMPIE-P15, PROMPIE-T048

![S13 클릭 전 가림 화면](prompie-click-flow-20261214/S13-1before.jpg)

![S13 클릭 후 가림 화면](prompie-click-flow-20261214/S13-2after.jpg)

### S14

- 클릭 전 · 제공 레슨 분야 화면에 카테고리 선택 상자가 표시됐다.
- 클릭 후 · 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목의 상위 옵션 6개와 비활성 기본 문구인 세부 서비스 선택이 표시됐다. 값을 고르지 않고 Esc로 닫았다.
- 연결 정의 · PROMPIE-P15, PROMPIE-T044

![S14 클릭 전 가림 화면](prompie-click-flow-20261214/S14-1before.jpg)

![S14 클릭 후 가림 화면](prompie-click-flow-20261214/S14-2after.jpg)
