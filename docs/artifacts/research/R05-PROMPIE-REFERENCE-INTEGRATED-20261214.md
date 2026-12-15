# 프람피 플랫폼 레퍼런스 — R05 통합 검토본

**상태 — 3차 후속 실측(2026-12-15) · 보컬 상세 등록·수정·삭제 확인 · [후속 검증](#s810)**

[JSON 원본](R05-PROMPIE-REFERENCE-INTEGRATED-20261214.json) · [R05 클릭 흐름과 캡처](R05-PROMPIE-CLICK-FLOW-20261214.md) · [R01 공통 형식](https://github.com/ik-e/chaja-you/blob/6e6850565e62aeb4ab2884379759c85be9ab7571/docs/artifacts/research/R01-KMONG-PLATFORM-REFERENCE-20261214.md)

독립된 레슨 공고에 가장 가까운 대상은 분야 아래의 커리큘럼과 가격 행이다. 제공 분야 연결은 요청 수신과 프로필 자원에 관한 별도 C/D이다. 기존 커리큘럼 가격은 레슨 비용 화면에서 수정·공개 반영 관측. 보컬 인라인 등록은 레슨 비용·레슨 소개·로그인 내 프로필에서 조회했다. 상세 등록도 설명 두 칸을 채운 사례에서 P16으로 이동했고, 같은 세 화면에서 조회할 수 있었다.

## 적용 원칙

- 전이의 목적, 출발 화면, 계정 상태, 대상과 누를 요소를 함께 확인한다. 페이지 이름과 실제 URL, UI 라벨과 DOM/전송 키를 구별한다.
- 로그인 후 클릭 실측은 S08–S14에 기록했다. 그 이전 단계의 이미지 쌍은 기존 R05 가림 영상에서 발췌했다.
- live는 이번 로그인 화면의 클릭·결과 확인, team은 기존 팀 근거, partial은 화면·조건·결과 중 일부만 확인, unknown은 미확인이다. 공개 분류 응답의 조회 범위는 별도로 표시했다.
- 사용자의 등록 준비, 기존 자원의 읽기, 저장·삭제 같은 쓰기는 각각 별도 근거로 판정한다. 3차 및 후속 실측은 보컬 시험 커리큘럼을 대상으로 했다.

## 2차 보완 요약 (2026-12-15) — R01 피드백 반영

| 요청 | 반영 위치 | 판정 |
| --- | --- | --- |
| 신규 커리큘럼 입력 폼(우선) — URL 전이와 전체 입력 형식 | [8-1](#s81) · [8-2](#s82) | 확인 |
| 커리큘럼별 입력 형식·필수·범위·복합 제약 | [8-1](#s81) · [8-2](#s82) | 확인(DOM·정적 JS) / 미확인(서버) |
| 프로필·제공 분야·커리큘럼·가격 행의 관계와 식별 | [8-3](#s83) | 확인(속성) / 미확인(실제 키 값) |
| 가격 행 추가·수정·삭제 조건, 행 수 제한, 중복 제한 | [8-3](#s83) | 1~10행 확인 / 중복 미확인(X02) |
| 기존 커리큘럼 수정·삭제 전이와 결과 확인 | [8-3](#s83) · [8-6](#s86) | 정적 분석 / 실행 X01·X04 |
| 공개 카테고리 ↔ 등록 폼 선택값 일치 | [8-4](#s84) | 확인 137/137 |

아직 모르는 것 전부: [8-8 미확인 전체 목록](#s88u) · 3차 실행: [8-9](#s89)·[8-10](#s810)·[8-11](#s811)

판정 기준: **확인** · **보고** · **추정** · **미확인**(위 8-6). 저장·삭제·제공 분야 변경은 하지 않았다.


## 0. 필수 등록 준비 (PROMPIE-READY-01)

아래 도식은 작업 선행 조건이다. 실제 플랫폼 전이는 1절과 2절에서 확인한다.

~~~mermaid
flowchart TD
  A["작업 요청"] --> B{"로그인 확인?"}
  B -->|"아니오 또는 미확인"| C["사용자가 로그인"]
  B -->|"확인"| D{"관리 접근과 대상 확인?"}
  D -->|"미완료 또는 미확인"| E["전문가 가입·인증·프로필 조건은 사용자 확인"]
  D -->|"확인"| F["전문가 프로필·분야·커리큘럼 열람"]
~~~

| 준비 조건 | 확인 기준 | 담당 | 비고 | 근거 |
| --- | --- | --- | --- | --- |
| 로그인 완료 | 본인 계정 관리 화면 또는 권한 표시를 확인 | 사용자 직접 로그인 | 신규·만료 흐름 미확인 | R5 · R01 |
| 전문가 준비 | 기존 전문가 관리 접근과 신규 준비 진행 여부를 구분 | 사용자 직접 등록·인증 | 초기 필수 프로필 완성도·정확한 인증 분기 미확인 | PREP · R01 · R5 |
| 대상·등록물 상태 식별 | 분야 코드 및 커리큘럼·가격 행 실제 존재 여부를 각각 대조 | 사용자 준비 확인, 관리 화면은 읽기만 | 준비 상태의 변경과 쓰기 실행은 이 작업에서 검증하지 않음 | R01 · R5 · GUIDE |

## 1. 전이도

실선은 확인(live) 또는 팀 자료(team)로 관측된 전이, 점선은 일부 확인(partial) 또는 미확인(unknown)이다. 같은 URL에서 열리는 창·대화상자는 노드에 URL을 적지 않았다(2장 표의 URL 판정 참고).

### 직접 확인한 전이 (live 28개)

~~~mermaid
flowchart LR
  N1["PROMPIE-P04 전문가 프로필<br/>/partners/profile/me/"]
  N2["PROMPIE-P05 기본 정보<br/>/partners/profile/me/basic/"]
  N3["PROMPIE-P15 제공 레슨 분야<br/>/partners/profile/me/services/"]
  N4["PROMPIE-P15.1 하위 분야 체크 목록"]
  N5["PROMPIE-P16 레슨 소개<br/>/partners/profile/me/service-intro/?service_code={service_code}"]
  N6["PROMPIE-P17 커리큘럼 수정<br/>/partners/profile/me/lesson/{id}/"]
  N7["PROMPIE-P19 레슨 비용<br/>/partners/profile/me/lesson-price/"]
  N8["PROMPIE-P19.4 레슨 비용 인라인 커리큘럼 폼"]
  N9["PROMPIE-P19.1 시간별 가격 행"]
  N10["PROMPIE-P19.2 저장 확인 안내"]
  N11["PROMPIE-P19.3 커리큘럼 삭제 확인(브라우저 confirm)"]
  N12["PROMPIE-P01 대표 홈<br/>/"]
  N13["PROMPIE-P01.2 상단 전문가 메뉴"]
  N14["PROMPIE-P13 전문가 소개<br/>/partners/profile/me/description/"]
  N15["PROMPIE-P12 위치 및 이동<br/>/partners/profile/me/location/"]
  N16["PROMPIE-P18 신규 커리큘럼 등록(커리큘럼 등록하기)<br/>/partners/profile/me/service-intro/{service_code}/lesson/add/"]
  N17["PROMPIE-P16.1 레슨 소개 커리큘럼 삭제 확인창"]
  N1 -->|"T005 R"| N2
  N3 -->|"T018 C/R"| N4
  N1 -->|"T020 R"| N5
  N5 -->|"T021 U/R"| N6
  N6 -->|"T022 U"| N5
  N7 -->|"T024 C"| N8
  N8 -->|"T025 C"| N7
  N9 -->|"T028 U"| N10
  N7 -->|"T030 D"| N11
  N11 -->|"T031 D/R"| N7
  N12 -->|"T041 공통"| N13
  N13 -->|"T042 공통"| N1
  N3 -->|"T044 C"| N3
  N2 -->|"T046 R/U"| N14
  N14 -->|"T047 R/U"| N15
  N15 -->|"T048 R"| N3
  N5 -->|"T101 C"| N16
  N16 -->|"T102 C"| N16
  N16 -->|"T104 C"| N16
  N16 -->|"T105 C"| N5
  N8 -->|"T107 C"| N7
  N3 -->|"T108 U"| N3
  N16 -->|"T109 C"| N16
  N6 -->|"T110 U"| N6
  N5 -->|"T111 D"| N17
  N17 -->|"T112 D/R"| N5
  N5 -->|"T113 R"| N7
  N5 -->|"T114 R"| N1
~~~

### 팀 자료·일부 확인·미확인 전이 (34개)

~~~mermaid
flowchart LR
  N1["PROMPIE-P01 대표 홈<br/>/"]
  N2["PROMPIE-P02 로그인 화면 후보"]
  N3["PROMPIE-P04 전문가 프로필<br/>/partners/profile/me/"]
  N4["PROMPIE-P03 최초 전문가 준비 화면 후보<br/>/partners/register/%EB%A0%88%EC%8A%A8/"]
  N5["PROMPIE-P05 기본 정보<br/>/partners/profile/me/basic/"]
  N6["PROMPIE-P06 프로필 제목<br/>/partners/profile/me/basic/title/"]
  N7["PROMPIE-P07 기본 정보 하위 폼 — 활동명<br/>/partners/profile/me/basic/name/"]
  N8["PROMPIE-P08 기본 정보 하위 폼 — 주소<br/>/partners/profile/me/basic/address/"]
  N9["PROMPIE-P09 기본 정보 하위 폼 — 가격 정보<br/>/partners/profile/me/basic/price/"]
  N10["PROMPIE-P10 기본 정보 하위 폼 — 연령대<br/>/partners/profile/me/basic/age/"]
  N11["PROMPIE-P11 기본 정보 하위 폼 — 사진<br/>/partners/profile/me/basic/picture/"]
  N12["PROMPIE-P12 위치 및 이동<br/>/partners/profile/me/location/"]
  N13["PROMPIE-P13 전문가 소개<br/>/partners/profile/me/description/"]
  N14["PROMPIE-P14 이력<br/>/partners/profile/me/career/"]
  N15["PROMPIE-P14.1 이력 추가·수정 양식"]
  N16["PROMPIE-P15 제공 레슨 분야<br/>/partners/profile/me/services/"]
  N17["PROMPIE-P15.1 하위 분야 체크 목록"]
  N18["PROMPIE-P19 레슨 비용<br/>/partners/profile/me/lesson-price/"]
  N19["PROMPIE-P19.1 시간별 가격 행"]
  N20["PROMPIE-P19.2 저장 확인 안내"]
  N21["PROMPIE-P20 FAQ<br/>/partners/profile/me/faq/"]
  N22["PROMPIE-P21 포트폴리오<br/>/partners/profile/me/portfolio/"]
  N23["PROMPIE-P22 링크 및 리뷰<br/>/partners/profile/me/link-review/"]
  N24["PROMPIE-P23 공개 프로필<br/>/partners/profile/detail/{id}/"]
  N25["PROMPIE-P01.1 사이드 메뉴"]
  N26["PROMPIE-P18 신규 커리큘럼 등록(커리큘럼 등록하기)<br/>/partners/profile/me/service-intro/{service_code}/lesson/add/"]
  N27["PROMPIE-P16 레슨 소개<br/>/partners/profile/me/service-intro/?service_code={service_code}"]
  N1 -.->|"T001 공통"| N2
  N2 -.->|"T002 공통"| N3
  N2 -.->|"T003 공통"| N4
  N4 -.->|"T004 공통"| N3
  N5 -->|"T006 U"| N6
  N6 -->|"T007 U"| N5
  N5 -.->|"T008 U"| N7
  N5 -.->|"T009 U"| N8
  N5 -.->|"T010 U"| N9
  N5 -.->|"T011 U"| N10
  N5 -.->|"T012 U"| N11
  N3 -.->|"T013 U/R"| N12
  N3 -->|"T014 U/R"| N13
  N3 -->|"T015 U/R"| N14
  N14 -.->|"T016 U"| N15
  N3 -->|"T017 C/R/D"| N16
  N17 -.->|"T019 C/D"| N16
  N3 -->|"T023 R"| N18
  N18 -->|"T026 U"| N19
  N19 -.->|"T027 C/D"| N19
  N20 -.->|"T029 U/R"| N18
  N3 -->|"T032 R"| N21
  N21 -->|"T033 U"| N21
  N21 -.->|"T034 D"| N21
  N3 -->|"T035 R"| N22
  N3 -->|"T036 R"| N23
  N3 -->|"T037 R"| N24
  N6 -->|"T038 U/R"| N24
  N20 -->|"T039 U/R"| N24
  N21 -->|"T040 U/R"| N24
  N12 -->|"T043 공통"| N5
  N25 -.->|"T045 R"| N3
  N26 -.->|"T103 D"| N26
  N26 -.->|"T106 공통"| N27
~~~

## 2. 페이지·하위 화면 및 전이 규칙

URL 판정: **확인(직접 이동)** 이번에 그 URL로 직접 이동 · **확인(같은 URL 창·대화상자)** 부모 URL 그대로 창만 열림을 직접 봄 · **보고(…)** 팀 자료에 기록, 이번에 다시 열지 않음 · **추정(…)** 정적 스크립트 근거 · **미확인(미방문)** 아직 가 보지 못함(이유 표기).

| 페이지 ID | 화면 | 유형·상위 | URL | URL 판정 | 관측 상태·접근 조건 | 판정 | 근거 | 남은 범위 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P01 | 대표 홈 | url | `/` | 확인(직접 이동) | https://prompie.com/ · 로그인된 기존 전문가 계정 | team | E001 · E002 · E003 · R01 · R3 · S01 · [S08](R05-PROMPIE-CLICK-FLOW-20261214.md#s08) | 비로그인 대표 홈에서 로그인으로 들어가는 정확한 경로와 복귀 · 팀 자료의 해당 영상은 기존 로그인 세션으로 시작했다. |
| PROMPIE-P01.1 | 사이드 메뉴 | ui_state · PROMPIE-P01 | `/` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 홈의 사이드 메뉴 · 기존 전문가 로그인 | team | E004 · E005 · E006 · R01 · R3 | 계정 유형·인증에 따른 메뉴 숨김, 접근 거부와 복귀 · 기존 전문가의 메뉴만 시연했다. |
| PROMPIE-P01.2 | 상단 전문가 메뉴 | ui_state · PROMPIE-P01 | `/` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 대표 홈 전문가 하위 메뉴 | team | R01 · R3 · S01 · S02 · [S08](R05-PROMPIE-CLICK-FLOW-20261214.md#s08) · [S09](R05-PROMPIE-CLICK-FLOW-20261214.md#s09) | 메뉴 열림 방식의 세부 이벤트와 계정별 노출 · 영상 전후 상태까지만 근거가 있다. |
| PROMPIE-P02 | 로그인 화면 후보 | candidate | 미확인 | 미확인(미방문) — 로그인 화면 미방문 — 처음부터 로그인된 상태로 작업 | 로그인 화면 미방문(로그인된 상태로만 작업) | unknown | E007 · E006 · R01 · R3 | 로그인 URL·인증 단계·필수 입력·오류·복귀 경로 · R04와 R05 영상은 로그인된 계정에서 시작했다. 기존 로그인 방식 요약은 이 사례의 실제 전이 근거로 부족하다. |
| PROMPIE-P03 | 최초 전문가 준비 화면 후보 | url | `/partners/register/%EB%A0%88%EC%8A%A8/` | 보고(직접 이동) — URL은 팀 자료에서 확인. 신규 가입 조건·완료 후 진입은 미확인 | URL 확인(팀 자료) · 신규 가입 조건·완료 후 관리 진입은 미확인 | unknown | E008 · E009 · R01 · R3 · PREP | 신규 가입 입력, 승인·인증 단계, 준비 필수 항목, 완료 후 CRUD 접근 조건 · 팀 자료는 이미 관리 메뉴를 볼 수 있는 기존 전문가 계정 사례다. |
| PROMPIE-P04 | 전문가 프로필 | url | `/partners/profile/me/` | 확인(직접 이동) | https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | live | E010 · E011 · E012 · E013 · E014 · E015 · E016 · R01 · R3 · S02 · S03 · S05 · [S09](R05-PROMPIE-CLICK-FLOW-20261214.md#s09) · [S10](R05-PROMPIE-CLICK-FLOW-20261214.md#s10) · [L3-03](#s89-read) · [L3-05](#s89-delete) · [L4-03](#s810-edit) · [L4-04](#s810-delete) | 로그인 내 프로필에서 상세 생성 시험 항목의 변경 제목과 삭제 후 부재 확인. R04 공개 주소는 P23. |
| PROMPIE-P05 | 기본 정보 | url | `/partners/profile/me/basic/` | 확인(직접 이동) | https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | team | E017 · E018 · E019 · E014 · R01 · R3 · S04 · [S10](R05-PROMPIE-CLICK-FLOW-20261214.md#s10) · [S11](R05-PROMPIE-CLICK-FLOW-20261214.md#s11) | 제목 외 항목별 편집 필드와 실제 저장, 입력 조건·오류 · R04 저장 시연은 제목만 수행했다. 항목별 경로 외 다섯 폼의 세부 원본은 확인되지 않았다. |
| PROMPIE-P06 | 프로필 제목 | url | `/partners/profile/me/basic/title/` | 보고(직접 이동) | https://prompie.com/partners/profile/me/basic/title/ · 기본 정보의 제목 수정 | team | E020 · E021 · E019 · E022 · E003 · E023 · E016 · R01 · R3 | 공란·31자 이상·문자 정책의 서버 거부, 실패 응답, 다른 항목과의 동시 수정 · 30자 최대는 R04 화면 기록이다. 성공 사례는 정해진 입력과 동일값이며 경계나 실패 사례는 없다. |
| PROMPIE-P07 | 기본 정보 하위 폼 — 활동명 | url | `/partners/profile/me/basic/name/` | 보고(직접 이동) | /partners/profile/me/basic/name/ · R01·R04 경로 보고 | partial | E024 · E021 · E014 · E009 · R01 · R3 | 활동명 길이·필수·허용 문자·중복 검사와 저장 결과 · 경로 목록과 기본 정보 화면만 확보됐다. |
| PROMPIE-P08 | 기본 정보 하위 폼 — 주소 | url | `/partners/profile/me/basic/address/` | 보고(직접 이동) | /partners/profile/me/basic/address/ · R01·R04 경로 보고 | partial | E025 · E021 · E026 · E027 · E014 · E009 · R01 · R3 | 주소 검색·상세주소 필드·유효값 및 저장·공개 범위의 실제 반영 · 기존 주소 표시·안내와 별도 이동 화면만 관측했고 주소 수정 폼·저장은 확보되지 않았다. |
| PROMPIE-P09 | 기본 정보 하위 폼 — 가격 정보 | url | `/partners/profile/me/basic/price/` | 보고(직접 이동) | /partners/profile/me/basic/price/ · R01·R04 경로 보고 | partial | E028 · E021 · E029 · E014 · E009 · R01 · R3 | 정확한 컨트롤·설정값·기본값·어떤 가격에 적용되는지·실제 저장 · 기본 정보 목록과 경로 보고만 있으며 독립 폼이나 공개 전후 대조 자료가 없다. |
| PROMPIE-P10 | 기본 정보 하위 폼 — 연령대 | url | `/partners/profile/me/basic/age/` | 보고(직접 이동) | /partners/profile/me/basic/age/ · R01·R04 경로 보고 | partial | E030 · E021 · E029 · E014 · E009 · R01 · R3 | 공개 선택지·기본값·본인인증 선행 조건·저장·공개 반영 · 항목 표시와 경로 보고만 있고 독립 폼·변경 촬영은 없다. |
| PROMPIE-P11 | 기본 정보 하위 폼 — 사진 | url | `/partners/profile/me/basic/picture/` | 보고(직접 이동) | /partners/profile/me/basic/picture/ · R01·R04 경로 보고 | partial | E031 · E021 · E029 · E014 · E009 · R01 · R3 | 파일 형식·용량·최소 해상도·자르기·교체·제거와 반영 · 독립 사진 폼이나 파일 첨부 전후 자료가 없다. |
| PROMPIE-P12 | 위치 및 이동 | url | `/partners/profile/me/location/` | 확인(직접 이동) | https://prompie.com/partners/profile/me/location/ · 기존 전문가 | team | E032 · E033 · E027 · E034 · R01 · R3 · S04 · [S12](R05-PROMPIE-CLICK-FLOW-20261214.md#s12) · [S13](R05-PROMPIE-CLICK-FLOW-20261214.md#s13) | 공란·조합 제한, 출장 체크에 따른 거리 필드 표시·필수 여부, 변경 저장과 반영 · 영상과 DOM 기록은 기존 표시·선택지까지다. 조합 변경 및 저장 결과는 없다. |
| PROMPIE-P13 | 전문가 소개 | url | `/partners/profile/me/description/` | 확인(직접 이동) | https://prompie.com/partners/profile/me/description/ · 프로필 공통 소개 | team | E035 · E036 · E027 · E014 · R01 · R3 · S03 · [S11](R05-PROMPIE-CLICK-FLOW-20261214.md#s11) · [S12](R05-PROMPIE-CLICK-FLOW-20261214.md#s12) | 50·10,000자 경계·공란의 서버 수락, 소개 수정 요청과 반영 · R05는 화면과 일부 DOM을 봤고 R04 재입력 대상에도 소개가 들어 있지 않다. |
| PROMPIE-P14 | 이력 | url | `/partners/profile/me/career/` | 보고(직접 이동) | https://prompie.com/partners/profile/me/career/ · 기존 전문가 | team | E037 · E038 · E039 · E027 · E014 · R01 · R3 | 학력·교육 이수 상세 폼과 검증, 이력별 수 제한, 수정·삭제 경로와 반영 · 목록과 경력 추가 양식 자료만 있고 실제 저장·삭제가 없다. |
| PROMPIE-P14.1 | 이력 추가·수정 양식 | ui_state · PROMPIE-P14 | `/partners/profile/me/career/` | 보고(같은 URL 양식) — 이력 화면 안에서 열리는 양식 | PROMPIE-P14 하위 양식(같은 URL) | partial | E040 · E041 · E027 · E042 · R01 · R3 | 종료일 없음 선택 시 종료 연월 처리, 날짜 범위·순서·상세설명 한도 집행과 반영 · 화면의 필수 표시와 안내만 확인했고 조합 변경 및 저장은 기록되지 않았다. |
| PROMPIE-P15 | 제공 레슨 분야 | url · PROMPIE-P04 | `/partners/profile/me/services/` | 확인(직접 이동) | 로그인 + 전문가 | live | [L2-04](#s84) · [L2-05](#s85) · [L5-01](#s811) | 현재 서비스 칩 + 카테고리 select + 하위 체크 + 하단 [저장하기]. 체크·칩 ×는 화면만 바뀌고 [저장하기](form POST)를 눌러야 저장(3차 확인 — 2차 "즉시 저장" 정적 판단 정정). 저장된 새 서비스는 칩 맨 앞. |
| PROMPIE-P15.1 | 하위 분야 체크 목록 | ui_state · PROMPIE-P15 | `/partners/profile/me/services/` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | PROMPIE-P15 음악을 선택한 상태 · 같은 화면의 하위 영역 | team | E047 · E044 · E048 · E027 · E046 · E049 · E042 · R01 · R3 · S07 | 다른 카테고리·전체 코드 목록, 최소·최대 선택 수, 중복 및 제거 저장의 제약 · 실제 분기 관측은 음악에 한정된다. 과거 1~9개 기록은 정적 관찰이며 현재 원문 및 제한 집행 자료가 없다. |
| PROMPIE-P16 | 레슨 소개 | url · PROMPIE-P04 | `/partners/profile/me/service-intro/?service_code={service_code}` | 확인(직접 이동) — {service_code}는 서비스·분류마다 바뀌는 값 | 로그인된 기존 전문가 · 보컬 레슨 | live | [L2-01](#s81) · [L3-01](#s89-p18) · [L3-03](#s89-read) · [L3-05](#s89-delete) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) · [L4-01](#s810-create) · [L4-03](#s810-edit) · [L4-04](#s810-delete) | 상세 등록·제목 수정 후 도착과 해당 카드 확인. 삭제 후 기존 2개 유지. 레슨 소개 텍스트 자체 저장과 빈 분야 동작 미확인. |
| PROMPIE-P17 | 커리큘럼 수정 | url · PROMPIE-P16 | `/partners/profile/me/lesson/{id}/` | 확인(직접 이동) — {id}는 개인 식별값이라 가림 | 로그인된 기존 전문가 · P16 보컬 시험 카드의 수정 링크로 접근 | live | E016 · E051 · E052 · E053 · E054 · [L3-03](#s89-read) · [L3-04](#s89-edit) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) · [L4-02](#s810-required) · [L4-03](#s810-edit) · [L5-01](#s811) · R01 · R3 | 수강목적(id_purpose)만 비우면 브라우저 필수 경고. 복구 후 제목 변경 성공, P16으로 이동. 다른 필드별 경계와 성공 응답 메타데이터 미확인. 3차 보완: 탭 제목 "서비스 레슨 등록", 머리말 "커리큘럼 등록하기". 신규 폼과 달리 레슨 설명이 required·최대 11,000자. 저장 후 같은 {id} 유지. |
| PROMPIE-P18 | 신규 커리큘럼 등록(커리큘럼 등록하기) | url · PROMPIE-P16 | `/partners/profile/me/service-intro/{service_code}/lesson/add/` | 확인(직접 이동) — {service_code}는 서비스·분류마다 바뀌는 값 | P16에서 '{서비스} 커리큘럼 추가하기' 클릭(같은 탭) | live | [L2-01](#s81) · [L2-02](#s82) · [L2-IMG4](prompie-supplement-20261215/p2-04-lesson-add-form-top.jpg) · [L2-IMG5](prompie-supplement-20261215/p2-05-lesson-add-price-rows.jpg) · [L3-01](#s89-p18) · [L4-01](#s810-create) | 앞선 두 차례 저장은 같은 주소의 입력 오류. 레슨 설명·단계 설명을 채운 시험값으로 저장하면 P16 도착 및 신규 카드 확인. 두 설명란 각각의 서버 필수 여부는 미확인. |
| PROMPIE-P19 | 레슨 비용 | url | `/partners/profile/me/lesson-price/` | 확인(직접 이동) | 로그인된 기존 전문가 · 보컬 레슨 가격 구역 | live | E003 · E015 · E056 · E057 · E058 · E059 · E060 · E061 · [L2-03](#s83) · [L2-IMG1](prompie-supplement-20261215/p2-01-lesson-price-add-btn.jpg) · [L3-02](#s89-inline) · [L3-05](#s89-delete) · [L4-03](#s810-edit) · [L4-04](#s810-delete) · R01 · R3 | 상세·인라인 생성 카드의 표시 및 삭제 후 부재 확인. 개별 가격 행 변경·금액 경계는 별도 미확인. |
| PROMPIE-P19.1 | 시간별 가격 행 | ui_state · PROMPIE-P19 | `/partners/profile/me/lesson-price/` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | PROMPIE-P19의 같은 커리큘럼 내 1회 시간·금액 행 | partial | E062 · E058 · E056 · E034 · E049 · R01 · R3 | 시간 중복·최소·최대 행 수, 마지막 행 삭제, ＋·− 적용과 저장 후 반영, 시간당 표시 계산·반올림 규칙 · 보고와 캡처의 기존 한 행 사례이며 추가·제거 및 실패 시연 자료가 없다. |
| PROMPIE-P19.2 | 저장 확인 안내 | result_state · PROMPIE-P19 | `/partners/profile/me/lesson-price/` | 보고(같은 URL 대화상자) — 저장 완료 안내창(sweetalert2) | PROMPIE-P19 저장 직후 완료 팝업 · 같은 페이지 | team | E063 · E022 · E003 · E059 · E060 · R01 · R3 | 저장 오류·다른 안내·확인 닫기의 세부 동작, 저장 전 취소 분기 · 원본은 저장 뒤 완료 팝업의 확인 버튼을 보여준다. 취소 버튼이나 오류 사례는 없다. |
| PROMPIE-P19.3 | 커리큘럼 삭제 확인(브라우저 confirm) | native_confirm · PROMPIE-P19 | `/partners/profile/me/lesson-price/` | 확인(같은 URL 브라우저 confirm) — "[{제목}] 레슨을 삭제 하시겠습니까?" — 3차 실행 | PROMPIE-P19·P16 삭제 버튼 → 브라우저 기본 confirm | live | E049 · E056 · E058 · E064 · [L5-01](#s811) · R01 · R3 | "[{제목}] 레슨을 삭제 하시겠습니까?" 확인 → DELETE /api/partners/profile/me/lesson/{id}/ 204. 레슨 소개(P16.1)와 같은 confirm·같은 요청. |
| PROMPIE-P20 | FAQ | url | `/partners/profile/me/faq/` | 보고(직접 이동) | https://prompie.com/partners/profile/me/faq/ · 기존 전문가 | team | E065 · E023 · E016 · E066 · E067 · R01 · R3 | 다른 값 저장 결과, 길이 경계·빈값·다른 문항 규칙, 답변 삭제의 요청·결과 · R04 12/11 한 건 같은 값 저장 사례다. 삭제는 선택하지 않았다. |
| PROMPIE-P21 | 포트폴리오 | url | `/partners/profile/me/portfolio/` | 보고(직접 이동) | https://prompie.com/partners/profile/me/portfolio/ · 기존 전문가 | partial | E068 · E069 · E015 · E014 · R01 · R3 | 전체 필드·링크 허용 주소·첨부 규격·추가/편집/삭제·저장 · R05는 페이지 GET, R04는 구역별 항목 요약만 제공한다. |
| PROMPIE-P22 | 링크 및 리뷰 | url | `/partners/profile/me/link-review/` | 보고(직접 이동) | https://prompie.com/partners/profile/me/link-review/ · 기존 전문가 | partial | E070 · E015 · E014 · R01 · R3 | 전체 URL 입력·필수·허용 형식, 리뷰 요청 조건·응답·편집·삭제 결과 · 탭 조회와 화면 구성을 기록했지만 개별 폼과 쓰기 결과는 없다. |
| PROMPIE-P23 | 공개 프로필 | url_pattern | `/partners/profile/detail/{id}/` | 확인(직접 이동) — {id}는 개인 식별값이라 가림 | https://prompie.com/partners/profile/detail/{id}/ · R04 기존 전문가가 내 프로필 보기로 확인 | team | E071 · E003 · E016 · E060 · E061 · E067 · R01 · R3 · [L3-03](#s89-read) | R04 /detail/{id}/ 팀 관측. 이번 직접 실측은 로그인 내 프로필의 /me/ 화면(P04). 비로그인 접근·검색 노출 미확인. |
| PROMPIE-P19.4 | 레슨 비용 인라인 커리큘럼 폼 | same_url_ui_state · PROMPIE-P19 | `/partners/profile/me/lesson-price/` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | P19 서비스 구역의 '새 커리큘럼 추가 ⊕'(a.curriculum-add) | live | [L2-03](#s83) · [L2-IMG2](prompie-supplement-20261215/p2-02-inline-curriculum-form.jpg) · [L2-IMG3](prompie-supplement-20261215/p2-03-inline-cancelled.jpg) · [L3-02](#s89-inline) | 제목·1회 시간(기본 60분)·비용·취소/저장. 실제 POST /api/partners/profile/me/{service_code}/curriculums/ HTTP 200. 본문 키는 L2-03 정적 근거. |
| PROMPIE-P16.1 | 레슨 소개 커리큘럼 삭제 확인창 | same_url_ui_state · PROMPIE-P16 | `/partners/profile/me/service-intro/?service_code={service_code}` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 보컬 시험 카드의 삭제하기 | live | [L3-05](#s89-delete) · [L4-04](#s810-delete) · [L5-01](#s811) | 새 시험 카드의 제목이 들어간 삭제 확인창과 확인·취소 표시. 취소 결과와 삭제 요청 메타데이터 미확인. 3차 보완: 이 확인창은 브라우저 기본 confirm이며 확인 시 DELETE /api/partners/profile/me/lesson/{id}/ → 204. |

URL 미확인(미방문) 1개: PROMPIE-P02 로그인 화면 후보. 나머지는 모두 URL이 확인 또는 보고됐다.

### 공통

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-T001 | PROMPIE-P01 → PROMPIE-P02 | 로그인 화면 후보의 계정·프로필 · https://prompie.com/ · 로그인된 기존 전문가 계정 | 세션 없음 또는 만료에서 로그인 · unconfirmed / 세션 없음 또는 만료에서 로그인 | not_recorded | 미확인 | unknown | E001 · E007 · E006 · R5 |
| PROMPIE-T002 | PROMPIE-P02 → PROMPIE-P04 | 전문가 프로필의 계정·프로필 · 로그인 화면 URL과 실제 입력 폼 미확인 | 로그인 후 전문가 관리 복귀 · unconfirmed / 로그인 후 전문가 관리 복귀 | not_recorded | 미확인 | unknown | E007 · E010 · E011 · E012 · E013 · E014 · E015 · E016 · R5 |
| PROMPIE-T003 | PROMPIE-P02 → PROMPIE-P03 | 최초 전문가 준비 화면 후보의 계정·프로필 · 로그인 화면 URL과 실제 입력 폼 미확인 | 신규 전문가 등록·준비 진입 · unconfirmed / 신규 전문가 등록·준비 진입 | not_recorded | 미확인 | unknown | E007 · E008 · E009 · R5 |
| PROMPIE-T004 | PROMPIE-P03 → PROMPIE-P04 | 전문가 프로필의 계정·프로필 · 최초 전문가 준비 URL·권한 조건 미확인 · 공개 시작 화면 주소 확인. 준비 완료·관리 진입은 미확인. | 준비 완료 후 전문가 관리 접근 · unconfirmed / 준비 완료 후 전문가 관리 접근 | not_recorded | 미확인 | unknown | E008 · E010 · E011 · E012 · E013 · E014 · E015 · E016 · R5 |
| PROMPIE-T041 | PROMPIE-P01 → PROMPIE-P01.2 | 상단 전문가 메뉴의 계정·프로필 · https://prompie.com/ · 로그인된 기존 전문가 계정 | 전문가 메뉴 노출 · 상단 메뉴 버튼 / 전문가 | same_url_ui_state | 전문가 메뉴가 펼쳐지고 전문가 프로필 링크가 표시됐다. | live | S01 · R5 · [S08](R05-PROMPIE-CLICK-FLOW-20261214.md#s08) |
| PROMPIE-T042 | PROMPIE-P01.2 → PROMPIE-P04 | 전문가 프로필의 계정·프로필 · 대표 홈 전문가 하위 메뉴 | 전문가 프로필 선택 · 메뉴 링크 / 전문가 프로필 | same_tab | 최종 주소는 /partners/profile/me/였다. 기본 정보·소개·위치 및 이동·제공 레슨 분야 링크가 표시됐다. | live | S02 · R5 · [S09](R05-PROMPIE-CLICK-FLOW-20261214.md#s09) |
| PROMPIE-T043 | PROMPIE-P12 → PROMPIE-P05 | 기본 정보의 계정·프로필 · https://prompie.com/partners/profile/me/location/ · 기존 전문가 | 기본 정보 클릭 · 관리 탭 / 기본 정보 | same_tab | 기본 정보 항목별 수정 링크가 나타남 | team | S04 · R5 |
| PROMPIE-T106 | PROMPIE-P18 → PROMPIE-P16 | — · 로그인된 기존 계정, 해당 화면 | 뒤로 · a / 뒤로 `상단 '< 뒤로'` | same_tab | 레슨 소개 | partial | [L2-01](#s81) |

### C

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-T017 | PROMPIE-P04 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 제공 레슨 분야와 기존 목록 표시 · 프로필 구역 버튼 / 제공 레슨 분야 수정 | same_tab | 현재 서비스와 카테고리 선택이 보이는 관리 화면 관측 | team | E010 · E043 · E013 · E044 · E045 · E027 · E046 · E042 · R5 · S05 |
| PROMPIE-T018 | PROMPIE-P15 → PROMPIE-P15.1 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/services/ · 보컬과 랩이 등록된 기존 전문가 | 카테고리 select 변경 → GET /partners/service/레슨/{data-code}/ → 하위 목록 렌더 · select / 세부 서비스 선택 `select.service-select` | same_url_ui_state | 음악 하위 체크 목록 표시 관측, GET 200 | live | E043 · E047 · E044 · E048 · E027 · E046 · E049 · E042 · R5 · S07 |
| PROMPIE-T019 | PROMPIE-P15.1 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · PROMPIE-P15 음악을 선택한 상태 · 같은 화면의 하위 영역 · 동일 계정과 대상의 현재 상태를 대조 | 분야 선택·해제 저장 뒤 같은 목록 재조회 · checkbox / span / 하위 분야 체크 · 현재 서비스 칩 × `하위 목록 checkbox[data-code] / .current-service` | same_tab | 미확인 | unknown | E013 · E027 · E042 · E043 · E044 · E045 · E046 · E047 · [L2-05](#s85) · R5 |
| PROMPIE-T024 | PROMPIE-P19 → PROMPIE-P19.4 | 커리큘럼과 해당 1회 시간·금액 행 · 로그인된 기존 전문가 · 보컬 레슨 | 서비스 구역의 '새 커리큘럼 추가 ⊕' 클릭 → 같은 화면에 인라인 폼 · a / ⊕ (새 커리큘럼 추가) `a.curriculum-add (서비스 구역 순서 = 보컬, 랩)` | same_url_ui_state | 보컬 구역의 ⊕ 클릭으로 같은 URL에 인라인 폼이 열림. | live | E016 · E052 · E055 · E056 · E057 · [L2-03](#s83) · [L2-IMG2](prompie-supplement-20261215/p2-02-inline-curriculum-form.jpg) · R5 · [L3-02](#s89-inline) |
| PROMPIE-T025 | PROMPIE-P19.4 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19.4 인라인 커리큘럼 폼(같은 URL) · 동일 계정과 대상의 현재 상태를 대조 | 보컬 인라인 저장 → POST /api/partners/profile/me/{service_code}/curriculums/ · button / 저장 `.curriculum-submit (정적 식별)` | same_url_ui_state | HTTP 200 및 ‘저장 되었습니다.’ → 확인 뒤 P19 보컬 구역에 제목·60분·10,000원 카드. | live | E055 · E057 · E058 · E003 · E056 · E059 · E060 · E061 · E015 · R5 · [L2-03](#s83) · [L3-02](#s89-inline) · [L3-03](#s89-read) |
| PROMPIE-T027 | PROMPIE-P19.1 → PROMPIE-P19.1 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19의 같은 커리큘럼 내 1회 시간·금액 행 | ＋ 또는 −로 시간별 가격 행 추가·제거 · a / ＋ / − `.price-add / .price-delete` | same_url_ui_state | 버튼 관측, 실행·저장 미확인 | partial | E062 · E058 · E056 · E034 · E049 · R5 |
| PROMPIE-T044 | PROMPIE-P15 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/services/ · 보컬과 랩이 등록된 기존 전문가 | 카테고리 선택 목록 열기 · 콤보 상자 / 카테고리 선택 | same_url_ui_state | 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목의 상위 옵션 6개와 비활성 기본 문구인 세부 서비스 선택이 표시됐다. 값을 고르지 않고 Esc로 닫았다. | live | S06 · R5 · [S14](R05-PROMPIE-CLICK-FLOW-20261214.md#s14) |
| PROMPIE-T101 | PROMPIE-P16 → PROMPIE-P18 | 선택 서비스 · 로그인된 기존 계정, 해당 화면 | '{서비스} 커리큘럼 추가하기' 클릭 · a / 보컬 레슨 커리큘럼 추가하기 `레슨 소개 하단 링크` | same_tab | URL …/service-intro/{service_code}/lesson/add/, 제목 '커리큘럼 등록하기' | live | [L2-01](#s81) · [L2-IMG4](prompie-supplement-20261215/p2-04-lesson-add-form-top.jpg) |
| PROMPIE-T102 | PROMPIE-P18 → PROMPIE-P18 | 가격 행 · 로그인된 기존 계정, 해당 화면 | ＋ 클릭 · a / ＋ `a.add-price` | same_url_ui_state | 가격 행 1→2, − 버튼 표시 | live | [L2-01](#s81) · [L2-IMG5](prompie-supplement-20261215/p2-05-lesson-add-price-rows.jpg) · [L2-IMG6](prompie-supplement-20261215/p2-06-price-row-limit-alert.jpg) |
| PROMPIE-T104 | PROMPIE-P18 → PROMPIE-P18 | 레슨 계획 단계 · 로그인된 기존 계정, 해당 화면 | ＋ 클릭 · a / ＋ `a.add-step` | same_url_ui_state | 단계 1→2 | live | [L2-01](#s81) |
| PROMPIE-T105 | PROMPIE-P18 → PROMPIE-P16 | 신규 커리큘럼 · 로그인된 기존 계정, 해당 화면 | 레슨 설명·단계 설명을 채운 상세 폼 저장하기 · button / 저장하기 `#save-lesson → form POST(같은 URL)` | same_tab | 레슨 설명과 단계 설명을 넣은 사례에서 P16 보컬 서비스 소개로 이동. 기존 링크 2개에 새 카드·수정 링크 1개 추가. | live | [L2-02](#s82) · [L3-01](#s89-p18) · [L4-01](#s810-create) |
| PROMPIE-T107 | PROMPIE-P19.4 → PROMPIE-P19 | 인라인 폼 · 로그인된 기존 계정, 해당 화면 | 취소 · a / 취소 `.curriculum-cancel` | same_url_ui_state | 폼 닫힘, ⊕ 복귀 | live | [L2-03](#s83) · [L2-IMG3](prompie-supplement-20261215/p2-03-inline-cancelled.jpg) |
| PROMPIE-T109 | PROMPIE-P18 → PROMPIE-P18 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 상세 폼 저장하기 클릭 · button / 저장하기 | same_tab | 동일 URL POST HTTP 200 두 번. ‘레슨 입력이 잘못되었습니다. 다시 한번 확인 후 입력해주세요.’ P16 재조회에서 생성 없음. | live | [L3-01](#s89-p18) |

### R

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-T005 | PROMPIE-P04 → PROMPIE-P05 | 기본 정보의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 기본 정보로 이동 · 관리 탭 링크 / 기본 정보 | same_tab | 기본 정보 화면과 프로필 사진 항목이 표시됐다. | live | E010 · E017 · E018 · E019 · E014 · R5 · [S10](R05-PROMPIE-CLICK-FLOW-20261214.md#s10) |
| PROMPIE-T013 | PROMPIE-P04 → PROMPIE-P12 | 위치 및 이동의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 위치 및 이동 관리 열기 · unconfirmed / 위치 및 이동 관리 열기 | not_recorded | 관측, 저장 미확인 | partial | E010 · E032 · E033 · E027 · E034 · R5 |
| PROMPIE-T014 | PROMPIE-P04 → PROMPIE-P13 | 전문가 소개의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 전문가 소개 편집 열기 · 관리 탭 / 소개 | same_tab | 소개 편집 영역과 저장하기 표시 관측, 저장 미확인 | team | E010 · E035 · E036 · E027 · E014 · R5 · S03 |
| PROMPIE-T015 | PROMPIE-P04 → PROMPIE-P14 | 이력의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 이력 관리 열기 · unconfirmed / 이력 관리 열기 | not_recorded | 관측 | team | E010 · E037 · E038 · E039 · E027 · E014 · R5 |
| PROMPIE-T017 | PROMPIE-P04 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 제공 레슨 분야와 기존 목록 표시 · 프로필 구역 버튼 / 제공 레슨 분야 수정 | same_tab | 현재 서비스와 카테고리 선택이 보이는 관리 화면 관측 | team | E010 · E043 · E013 · E044 · E045 · E027 · E046 · E042 · R5 · S05 |
| PROMPIE-T018 | PROMPIE-P15 → PROMPIE-P15.1 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/services/ · 보컬과 랩이 등록된 기존 전문가 | 카테고리 select 변경 → GET /partners/service/레슨/{data-code}/ → 하위 목록 렌더 · select / 세부 서비스 선택 `select.service-select` | same_url_ui_state | 음악 하위 체크 목록 표시 관측, GET 200 | live | E043 · E047 · E044 · E048 · E027 · E046 · E049 · E042 · R5 · S07 |
| PROMPIE-T020 | PROMPIE-P04 → PROMPIE-P16 | 레슨 소개의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 레슨 소개 관리 열기 · a / 레슨 소개 `상단 프로필 탭 링크` | same_tab | HTML 조회 관측 | live | E010 · E050 · E015 · E034 · E014 · E049 · R5 |
| PROMPIE-T021 | PROMPIE-P16 → PROMPIE-P17 | 커리큘럼과 해당 1회 시간·금액 행 · 로그인된 기존 전문가 · 보컬 레슨 | 같은 시험 카드의 수정 링크 주소를 확인하고 이동 · a / 수정하기 | same_tab | P17 /partners/profile/me/lesson/{id}/ 열림. 상세 생성 항목에서 제목·기본 필드·가격·설명·단계가 미리 채워짐. 이전 인라인 사례는 기본 상세 필드·단계가 비어 있었음. | live | E016 · E050 · E051 · E052 · E053 · E054 · [L2-02](#s82) · R5 · [L3-03](#s89-read) · [L3-04](#s89-edit) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) · [L4-01](#s810-create) · [L4-03](#s810-edit) |
| PROMPIE-T023 | PROMPIE-P04 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 레슨 비용 목록 열기 · unconfirmed / 레슨 비용 목록 열기 | not_recorded | 관측 | team | E010 · E057 · E058 · E003 · E056 · E059 · E060 · E061 · E015 · R5 |
| PROMPIE-T029 | PROMPIE-P19.2 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19 저장 직후 완료 팝업 · 같은 페이지 · 동일 계정과 대상의 현재 상태를 대조 | 저장 안내와 같은 화면의 가격 값 대조 · button / 확인 `sweetalert2 확인 버튼(.swal2-confirm)` | same_url_ui_state | 관측, 확인 버튼 이후 세부 동작 미확인 | partial | E003 · E015 · E056 · E057 · E058 · E059 · E060 · E061 · E063 · [L2-03](#s83) · R5 |
| PROMPIE-T031 | PROMPIE-P19.3 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19.3 브라우저 confirm · 동일 계정과 대상의 현재 상태를 대조 | 삭제 후 동일 대상의 부재 확인 · native confirm / 확인 `브라우저 기본 confirm` | same_url_ui_state | DELETE /api/partners/profile/me/lesson/{id}/ 204 → 레슨 비용·레슨 소개·내 프로필에서 사라짐 | live | E003 · E015 · E056 · E057 · E058 · E059 · E060 · E061 · E064 · [L2-03](#s83) · [L5-01](#s811) · R5 |
| PROMPIE-T032 | PROMPIE-P04 → PROMPIE-P20 | FAQ의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | FAQ 관리 열기 · unconfirmed / FAQ 관리 열기 | not_recorded | 관측 | team | E010 · E065 · E023 · E016 · E066 · E067 · R5 |
| PROMPIE-T035 | PROMPIE-P04 → PROMPIE-P21 | 포트폴리오의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 포트폴리오 표시 열기 · unconfirmed / 포트폴리오 표시 열기 | not_recorded | 화면·HTML 조회 관측 | team | E010 · E068 · E069 · E015 · E014 · R5 |
| PROMPIE-T036 | PROMPIE-P04 → PROMPIE-P22 | 링크 및 리뷰의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 링크 및 리뷰 열기 · unconfirmed / 링크 및 리뷰 열기 | not_recorded | HTML 조회 관측 | team | E010 · E070 · E015 · E014 · R5 |
| PROMPIE-T037 | PROMPIE-P04 → PROMPIE-P23 | 공개 프로필의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 내 프로필 보기에서 공개 화면 확인 · unconfirmed / 내 프로필 보기에서 공개 화면 확인 | not_recorded | R04 로그인 세션 조회 확인 | team | E010 · E071 · E003 · E016 · E060 · E061 · E067 · R5 |
| PROMPIE-T038 | PROMPIE-P06 → PROMPIE-P23 | 공개 프로필의 계정·프로필 · https://prompie.com/partners/profile/me/basic/title/ · 기본 정보의 제목 수정 · 동일 계정과 대상의 현재 상태를 대조 | 제목 저장 뒤 공개 화면에서 대조 · unconfirmed / 제목 저장 뒤 공개 화면에서 대조 | not_recorded | R04 변경·복구 확인 | team | E020 · E071 · E003 · E016 · E060 · E061 · E067 · R5 |
| PROMPIE-T039 | PROMPIE-P19.2 → PROMPIE-P23 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19 저장 직후 완료 팝업 · 같은 페이지 · 동일 계정과 대상의 현재 상태를 대조 | 가격 저장 뒤 공개 수강료 대조 · a / 내 프로필 보기 `상단 탭 링크` | same_tab | R04 변경·복구 확인 | team | E003 · E016 · E060 · E061 · E063 · E067 · E071 · [L2-03](#s83) · R5 |
| PROMPIE-T040 | PROMPIE-P20 → PROMPIE-P23 | 공개 프로필의 계정·프로필 · https://prompie.com/partners/profile/me/faq/ · 기존 전문가 · 동일 계정과 대상의 현재 상태를 대조 | FAQ 답변 저장 뒤 공개 화면 재조회 · unconfirmed / FAQ 답변 저장 뒤 공개 화면 재조회 | not_recorded | R04 같은 값 재저장 확인 | team | E065 · E071 · E003 · E016 · E060 · E061 · E067 · R5 |
| PROMPIE-T045 | PROMPIE-P01.1 → PROMPIE-P04 | 전문가 프로필의 계정·프로필 · 홈의 사이드 메뉴 · 기존 전문가 로그인 | 사이드 메뉴의 내 프로필 수정 선택 · unconfirmed / 사이드 메뉴의 내 프로필 수정 선택 | not_recorded | 별도 R03/R04 계정 메뉴 진입 보고 | partial | R01 · R3 · R3E |
| PROMPIE-T046 | PROMPIE-P05 → PROMPIE-P13 | 전문가 소개 · 로그인한 기존 전문가 계정 | 소개 클릭 · 관리 탭 링크 / 소개 | same_tab | 소개 관리 화면과 소개 제목이 표시됐다. | live | [S11](R05-PROMPIE-CLICK-FLOW-20261214.md#s11) |
| PROMPIE-T047 | PROMPIE-P13 → PROMPIE-P12 | 위치 및 이동 · 로그인한 기존 전문가 계정 | 위치 및 이동 클릭 · 관리 탭 링크 / 위치 및 이동 | same_tab | 위치 및 이동 주소에 도착했고 제공 레슨 분야 링크가 표시됐다. | live | [S12](R05-PROMPIE-CLICK-FLOW-20261214.md#s12) |
| PROMPIE-T048 | PROMPIE-P12 → PROMPIE-P15 | 제공 레슨 분야 · 로그인한 기존 전문가 계정 | 제공 레슨 분야 클릭 · 관리 탭 링크 / 제공 레슨 분야 | same_tab | 기존 보컬·랩, 카테고리 선택, 서비스 선택, 저장하기가 표시됐다. | live | [S13](R05-PROMPIE-CLICK-FLOW-20261214.md#s13) |
| PROMPIE-T112 | PROMPIE-P16.1 → PROMPIE-P16 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 시험 제목 일치 확인 후 확인 클릭 및 새로고침 · button / 확인 | same_tab | 확인 후 P16 새로고침에서 이번 시험 카드와 수정 링크가 사라졌고 기존 두 링크 유지. (정정: "기존 두 링크"는 Claude 시험 커리큘럼 테스트2·테스트3으로 15:40 삭제. 운영 커리큘럼은 0개) | live | [L3-05](#s89-delete) · [L4-04](#s810-delete) · [L5-01](#s811) |
| PROMPIE-T113 | PROMPIE-P16 → PROMPIE-P19 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 측정한 레슨 비용 URL 재조회 · 주소창 / 레슨 비용 URL | same_tab | 생성·제목 수정 뒤 보컬 카드 3개 및 시험 제목 확인. 삭제 뒤 재접속하여 기존 카드 2개만 표시됨. | live | [L3-02](#s89-inline) · [L3-05](#s89-delete) · [L4-03](#s810-edit) · [L4-04](#s810-delete) |
| PROMPIE-T114 | PROMPIE-P16 → PROMPIE-P04 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 내 프로필 보기 클릭 · a / 내 프로필 보기 | observed_route | 로그인 상태 /partners/profile/me/ 레슨 소개의 커리큘럼에 수정한 시험 제목 표시. 삭제 뒤 같은 URL에서 기존 2개만 표시. | live | [L3-03](#s89-read) · [L3-05](#s89-delete) · [L4-03](#s810-edit) · [L4-04](#s810-delete) |

### U

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-T006 | PROMPIE-P05 → PROMPIE-P06 | 프로필 제목의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 제목 수정 선택 · unconfirmed / 제목 수정 선택 | not_recorded | R04 확인 | team | E017 · E020 · E021 · E019 · E022 · E003 · E023 · E016 · R5 |
| PROMPIE-T007 | PROMPIE-P06 → PROMPIE-P05 | 기본 정보의 계정·프로필 · https://prompie.com/partners/profile/me/basic/title/ · 기본 정보의 제목 수정 | 확인 후 기본 정보 목록에서 제목 표시 · unconfirmed / 확인 후 기본 정보 목록에서 제목 표시 | not_recorded | R04 변경·복구와 재저장 확인 | team | E020 · E017 · E018 · E019 · E014 · R5 |
| PROMPIE-T008 | PROMPIE-P05 → PROMPIE-P07 | 기본 정보 하위 폼 — 활동명의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 활동명 수정 진입 · unconfirmed / 활동명 수정 진입 | not_recorded | 수정 표시와 경로 보고 | partial | E017 · E024 · E021 · E014 · E009 · R5 |
| PROMPIE-T009 | PROMPIE-P05 → PROMPIE-P08 | 기본 정보 하위 폼 — 주소의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 주소 수정 진입 · unconfirmed / 주소 수정 진입 | not_recorded | 수정 표시와 경로 보고 | partial | E017 · E025 · E021 · E026 · E027 · E014 · E009 · R5 |
| PROMPIE-T010 | PROMPIE-P05 → PROMPIE-P09 | 기본 정보 하위 폼 — 가격 정보의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 제안 가격정보 공개 설정 진입 · unconfirmed / 제안 가격정보 공개 설정 진입 | not_recorded | 수정 표시와 경로 보고 | partial | E017 · E028 · E021 · E029 · E014 · E009 · R5 |
| PROMPIE-T011 | PROMPIE-P05 → PROMPIE-P10 | 기본 정보 하위 폼 — 연령대의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 연령대 공개 설정 진입 · unconfirmed / 연령대 공개 설정 진입 | not_recorded | 수정 표시와 경로 보고 | partial | E017 · E030 · E021 · E029 · E014 · E009 · R5 |
| PROMPIE-T012 | PROMPIE-P05 → PROMPIE-P11 | 기본 정보 하위 폼 — 사진의 계정·프로필 · https://prompie.com/partners/profile/me/basic/ · 기존 전문가 | 사진 수정 진입 · unconfirmed / 사진 수정 진입 | not_recorded | 수정 표시와 경로 보고 | partial | E017 · E031 · E021 · E029 · E014 · E009 · R5 |
| PROMPIE-T013 | PROMPIE-P04 → PROMPIE-P12 | 위치 및 이동의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 위치 및 이동 관리 열기 · unconfirmed / 위치 및 이동 관리 열기 | not_recorded | 관측, 저장 미확인 | partial | E010 · E032 · E033 · E027 · E034 · R5 |
| PROMPIE-T014 | PROMPIE-P04 → PROMPIE-P13 | 전문가 소개의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 전문가 소개 편집 열기 · 관리 탭 / 소개 | same_tab | 소개 편집 영역과 저장하기 표시 관측, 저장 미확인 | team | E010 · E035 · E036 · E027 · E014 · R5 · S03 |
| PROMPIE-T015 | PROMPIE-P04 → PROMPIE-P14 | 이력의 계정·프로필 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 이력 관리 열기 · unconfirmed / 이력 관리 열기 | not_recorded | 관측 | team | E010 · E037 · E038 · E039 · E027 · E014 · R5 |
| PROMPIE-T016 | PROMPIE-P14 → PROMPIE-P14.1 | 이력 추가·수정 양식의 계정·프로필 · https://prompie.com/partners/profile/me/career/ · 기존 전문가 | 경력 혹은 레슨지도 경험 추가 양식 열기 · unconfirmed / 경력 혹은 레슨지도 경험 추가 양식 열기 | not_recorded | 관측, 저장 미확인 | partial | E037 · E040 · E041 · E027 · E042 · R5 |
| PROMPIE-T021 | PROMPIE-P16 → PROMPIE-P17 | 커리큘럼과 해당 1회 시간·금액 행 · 로그인된 기존 전문가 · 보컬 레슨 | 같은 시험 카드의 수정 링크 주소를 확인하고 이동 · a / 수정하기 | same_tab | P17 /partners/profile/me/lesson/{id}/ 열림. 상세 생성 항목에서 제목·기본 필드·가격·설명·단계가 미리 채워짐. 이전 인라인 사례는 기본 상세 필드·단계가 비어 있었음. | live | E016 · E050 · E051 · E052 · E053 · E054 · [L2-02](#s82) · R5 · [L3-03](#s89-read) · [L3-04](#s89-edit) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) · [L4-01](#s810-create) · [L4-03](#s810-edit) |
| PROMPIE-T022 | PROMPIE-P17 → PROMPIE-P16 | 커리큘럼과 해당 1회 시간·금액 행 · 로그인된 기존 전문가 · 보컬 레슨 · P17 | 수강목적을 원래 시험값으로 복구한 상태에서 제목만 바꾸고 저장하기 · button / 저장하기 `#save-lesson` | same_tab | P16 보컬 서비스 소개로 이동. 같은 수정 링크의 카드 제목이 테스트수정으로 바뀌고 레슨 비용·내 프로필에도 반영. | live | E014 · E015 · E034 · E049 · E050 · E051 · [L2-02](#s82) · R5 · [L3-04](#s89-edit) · [L4-03](#s810-edit) |
| PROMPIE-T026 | PROMPIE-P19 → PROMPIE-P19.1 | 커리큘럼과 해당 1회 시간·금액 행 · https://prompie.com/partners/profile/me/lesson-price/ · R04 기존 랩 레슨 | 기존 커리큘럼 비용 수정 → 시간·금액 편집 · a / 수정 `.price-modify` | same_url_ui_state | R04 기존 가격 행 편집 확인 | team | E034 · E049 · E056 · E057 · E058 · E062 · [L2-03](#s83) · R5 |
| PROMPIE-T028 | PROMPIE-P19.1 → PROMPIE-P19.2 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19의 같은 커리큘럼 내 1회 시간·금액 행 · 동일 계정과 대상의 현재 상태를 대조 | 기존 가격 입력의 저장 버튼 선택 · a / 저장 `.price-submit` | same_url_ui_state | "저장 되었습니다." — 같은 시간(60분) 2행도 허용(3차 실행) | live | E003 · E022 · E059 · E060 · E062 · E063 · [L5-01](#s811) · R5 |
| PROMPIE-T029 | PROMPIE-P19.2 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19 저장 직후 완료 팝업 · 같은 페이지 · 동일 계정과 대상의 현재 상태를 대조 | 저장 안내와 같은 화면의 가격 값 대조 · button / 확인 `sweetalert2 확인 버튼(.swal2-confirm)` | same_url_ui_state | 관측, 확인 버튼 이후 세부 동작 미확인 | partial | E003 · E015 · E056 · E057 · E058 · E059 · E060 · E061 · E063 · [L2-03](#s83) · R5 |
| PROMPIE-T033 | PROMPIE-P20 → PROMPIE-P20 | FAQ의 계정·프로필 · https://prompie.com/partners/profile/me/faq/ · 기존 전문가 · 동일 계정과 대상의 현재 상태를 대조 | 기존 답변 한 건을 같은 값으로 문항별 저장 · unconfirmed / 기존 답변 한 건을 같은 값으로 문항별 저장 | not_recorded | R04 POST 200과 결과 확인 | team | E065 · E023 · E016 · E066 · E067 · R5 |
| PROMPIE-T038 | PROMPIE-P06 → PROMPIE-P23 | 공개 프로필의 계정·프로필 · https://prompie.com/partners/profile/me/basic/title/ · 기본 정보의 제목 수정 · 동일 계정과 대상의 현재 상태를 대조 | 제목 저장 뒤 공개 화면에서 대조 · unconfirmed / 제목 저장 뒤 공개 화면에서 대조 | not_recorded | R04 변경·복구 확인 | team | E020 · E071 · E003 · E016 · E060 · E061 · E067 · R5 |
| PROMPIE-T039 | PROMPIE-P19.2 → PROMPIE-P23 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19 저장 직후 완료 팝업 · 같은 페이지 · 동일 계정과 대상의 현재 상태를 대조 | 가격 저장 뒤 공개 수강료 대조 · a / 내 프로필 보기 `상단 탭 링크` | same_tab | R04 변경·복구 확인 | team | E003 · E016 · E060 · E061 · E063 · E067 · E071 · [L2-03](#s83) · R5 |
| PROMPIE-T040 | PROMPIE-P20 → PROMPIE-P23 | 공개 프로필의 계정·프로필 · https://prompie.com/partners/profile/me/faq/ · 기존 전문가 · 동일 계정과 대상의 현재 상태를 대조 | FAQ 답변 저장 뒤 공개 화면 재조회 · unconfirmed / FAQ 답변 저장 뒤 공개 화면 재조회 | not_recorded | R04 같은 값 재저장 확인 | team | E065 · E071 · E003 · E016 · E060 · E061 · E067 · R5 |
| PROMPIE-T046 | PROMPIE-P05 → PROMPIE-P13 | 전문가 소개 · 로그인한 기존 전문가 계정 | 소개 클릭 · 관리 탭 링크 / 소개 | same_tab | 소개 관리 화면과 소개 제목이 표시됐다. | live | [S11](R05-PROMPIE-CLICK-FLOW-20261214.md#s11) |
| PROMPIE-T047 | PROMPIE-P13 → PROMPIE-P12 | 위치 및 이동 · 로그인한 기존 전문가 계정 | 위치 및 이동 클릭 · 관리 탭 링크 / 위치 및 이동 | same_tab | 위치 및 이동 주소에 도착했고 제공 레슨 분야 링크가 표시됐다. | live | [S12](R05-PROMPIE-CLICK-FLOW-20261214.md#s12) |
| PROMPIE-T108 | PROMPIE-P15 → PROMPIE-P15 | 현재 서비스 · 로그인된 기존 계정, 해당 화면 | 하위 체크 또는 칩 × 후 하단 [저장하기] · checkbox + button / 서비스 체크 · 저장하기 `input[type=checkbox][data-code] · 하단 "저장하기"` | same_tab | form POST·재로딩 후 칩 반영(새 서비스 맨 앞). 체크만으로는 저장 안 됨 | live | [L2-05](#s85) · [L5-01](#s811) |
| PROMPIE-T110 | PROMPIE-P17 → PROMPIE-P17 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · P18 상세로 만든 보컬 시험 항목. 다른 시험값은 유지. | 수강목적만 비운 상태로 저장하기 클릭 · button / 저장하기 | same_url_ui_state | 수강목적(id_purpose) 공란에서 ‘이 입력란을 작성하세요.’ 경고, P17에 머묾. 원래 값 복구 뒤 제목 변경 저장 성공(T022). | live | [L3-04](#s89-edit) · [L4-02](#s810-required) · [L4-03](#s810-edit) |

### D

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-T017 | PROMPIE-P04 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · https://prompie.com/partners/profile/me/ · 기존 전문가 로그인 | 제공 레슨 분야와 기존 목록 표시 · 프로필 구역 버튼 / 제공 레슨 분야 수정 | same_tab | 현재 서비스와 카테고리 선택이 보이는 관리 화면 관측 | team | E010 · E043 · E013 · E044 · E045 · E027 · E046 · E042 · R5 · S05 |
| PROMPIE-T019 | PROMPIE-P15.1 → PROMPIE-P15 | 같은 전문가의 제공 분야 연결과 대상 분야 코드 · PROMPIE-P15 음악을 선택한 상태 · 같은 화면의 하위 영역 · 동일 계정과 대상의 현재 상태를 대조 | 분야 선택·해제 저장 뒤 같은 목록 재조회 · checkbox / span / 하위 분야 체크 · 현재 서비스 칩 × `하위 목록 checkbox[data-code] / .current-service` | same_tab | 미확인 | unknown | E013 · E027 · E042 · E043 · E044 · E045 · E046 · E047 · [L2-05](#s85) · R5 |
| PROMPIE-T027 | PROMPIE-P19.1 → PROMPIE-P19.1 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19의 같은 커리큘럼 내 1회 시간·금액 행 | ＋ 또는 −로 시간별 가격 행 추가·제거 · a / ＋ / − `.price-add / .price-delete` | same_url_ui_state | 버튼 관측, 실행·저장 미확인 | partial | E062 · E058 · E056 · E034 · E049 · R5 |
| PROMPIE-T030 | PROMPIE-P19 → PROMPIE-P19.3 | 커리큘럼과 해당 1회 시간·금액 행 · https://prompie.com/partners/profile/me/lesson-price/ · R04 기존 랩 레슨 · 동일 계정과 대상의 현재 상태를 대조 | 커리큘럼 카드 삭제 클릭 후 확인 · button / 삭제 `.delete-btn[data-lesson-key][data-lesson-title]` | same_url_ui_state | 브라우저 confirm "[{제목}] 레슨을 삭제 하시겠습니까?" | live | E049 · E056 · E057 · E058 · E064 · [L5-01](#s811) · R5 |
| PROMPIE-T031 | PROMPIE-P19.3 → PROMPIE-P19 | 커리큘럼과 해당 1회 시간·금액 행 · PROMPIE-P19.3 브라우저 confirm · 동일 계정과 대상의 현재 상태를 대조 | 삭제 후 동일 대상의 부재 확인 · native confirm / 확인 `브라우저 기본 confirm` | same_url_ui_state | DELETE /api/partners/profile/me/lesson/{id}/ 204 → 레슨 비용·레슨 소개·내 프로필에서 사라짐 | live | E003 · E015 · E056 · E057 · E058 · E059 · E060 · E061 · E064 · [L2-03](#s83) · [L5-01](#s811) · R5 |
| PROMPIE-T034 | PROMPIE-P20 → PROMPIE-P20 | FAQ의 계정·프로필 · https://prompie.com/partners/profile/me/faq/ · 기존 전문가 · 동일 계정과 대상의 현재 상태를 대조 | FAQ 답변 삭제하기로 제거 · unconfirmed / FAQ 답변 삭제하기로 제거 | not_recorded | 버튼 관측, 결과 미확인 | partial | E065 · E023 · E016 · E066 · E067 · R5 |
| PROMPIE-T103 | PROMPIE-P18 → PROMPIE-P18 | 가격 행 · 로그인된 기존 계정, 해당 화면 | − 클릭 · a / − `a.delete-price` | same_url_ui_state | 행 제거 | partial | [L2-02](#s82) |
| PROMPIE-T111 | PROMPIE-P16 → PROMPIE-P16.1 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 생성 전후 링크를 대조한 동일 시험 카드의 삭제하기 클릭 · a / 삭제하기 | same_url_ui_state | 이번 상세 생성 후 수정한 카드에서 ‘[테스트수정] 레슨을 삭제 하시겠습니까?’와 확인·취소 표시. | live | [L3-05](#s89-delete) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) · [L4-04](#s810-delete) |
| PROMPIE-T112 | PROMPIE-P16.1 → PROMPIE-P16 | 보컬 레슨 시험 커리큘럼 · 로그인된 기존 전문가 · 보컬 레슨 | 시험 제목 일치 확인 후 확인 클릭 및 새로고침 · button / 확인 | same_tab | 확인 후 P16 새로고침에서 이번 시험 카드와 수정 링크가 사라졌고 기존 두 링크 유지. (정정: "기존 두 링크"는 Claude 시험 커리큘럼 테스트2·테스트3으로 15:40 삭제. 운영 커리큘럼은 0개) | live | [L3-05](#s89-delete) · [L4-04](#s810-delete) · [L5-01](#s811) |

### 목적별 결과 확인 기준

| 목적 | 대상 | 관측 결과 | 완료 확인 방법 | 근거 |
| --- | --- | --- | --- | --- |
| C | 전문 분야 연결 · 커리큘럼 및 가격 행 추가 | 보컬 커리큘럼의 인라인·상세 등록 성공. 전문 분야 신규 연결은 미확인. | 동일 서비스의 P16 신규 링크와 P19 가격 카드, 로그인 내 프로필의 커리큘럼을 대조한다. | E046 · E042 · E056 · E052 · [L3-02](#s89-inline) · [L3-03](#s89-read) · [L4-01](#s810-create) · [L4-03](#s810-edit) |
| R | 내 프로필 · 제공 분야 · 공개 프로필 조회 | 상세·인라인 시험 항목이 세 화면에서 조회되고 삭제 뒤 사라지는 것을 확인. | P16 신규 수정 링크, P19 카드, 로그인 프로필의 커리큘럼을 대조. 비로그인 접근 미확인. | E015 · E003 · E016 · [L3-03](#s89-read) · [L3-05](#s89-delete) · [L4-01](#s810-create) · [L4-03](#s810-edit) · [L4-04](#s810-delete) |
| U | 전문가 프로필 · 기존 레슨 비용 · FAQ 수정 | 시험 커리큘럼은 수강목적 공란이면 저장 차단, 유효 시험값 복구 후 제목 수정 성공. 기존 프로필·FAQ 관측은 팀 근거. | P17 경고와 주소 유지, 복구 후 P16 도착 및 같은 수정 링크의 제목과 P19·로그인 내 프로필 반영을 확인한다. | E072 · E003 · E023 · E016 · E053 · [L3-04](#s89-edit) · [L4-02](#s810-required) · [L4-03](#s810-edit) |
| D | 분야 · 커리큘럼 · 가격 행 · FAQ 답변 삭제 | 상세 폼으로 이번에 만든 시험 항목 1개만 삭제. 앞선 인라인 시험 삭제는 별도 기록. | 세 화면 재조회에서 해당 시험 항목 부재와 기존 두 항목 유지 확인. 삭제 요청 메타데이터는 미확인. | E027 · E056 · E066 · [L3-05](#s89-delete) · [L4-04](#s810-delete) |
| C | 신규 커리큘럼 | P18은 두 설명을 채운 사례에서 정상 생성. 이전 공란 오류와 P19.4 인라인 성공은 별도 관측. | P18 저장 뒤 P16 도착과 신규 수정 링크, 수정 화면 값, P19 및 내 프로필 반영을 대조했다. | [L2-01](#s81) · [L2-03](#s83) · [L3-01](#s89-p18) · [L3-02](#s89-inline) · [L3-03](#s89-read) · [L4-01](#s810-create) · [L4-03](#s810-edit) |

## 3. 입력 폼 및 제약

버튼과 진입 링크도 같은 표에 넣었다. 서버 필수·거부 여부는 실행 근거가 있을 때만 표시했다.

### PROMPIE-P05 기본 정보

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P05-F01 | 기본 정보 항목별 수정 | 진입 링크 | 해당 없음 | 사진·제목·활동명·주소·제안 가격 공개·연령대 공개가 각각 표시된다. 항목별 하위 화면의 저장 범위는 각 페이지에 기록했다. 정확한 DOM 식별값 미확인 | team | E029 · E014 · R3F |

### PROMPIE-P06 프로필 제목

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P06-F01 | 프로필 제목 | 한 줄 문자열 | 미확인 | 최대 30자 화면 관측. 30자 시연값 저장과 같은 값 재저장 사례가 있다. 빈값·초과·허용 문자 제한의 서버 거부 미확인. title | partial | E019 · E072 · E023 · R3F |

### PROMPIE-P07 기본 정보 하위 폼 — 활동명

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P07-F01 | 전문가 활동명 | 문자열 후보 | 미확인 | 기본 정보에 기존 활동명과 수정 링크 표시. 독립 폼의 길이·형식·중복 규칙 미확인. 정확한 DOM 식별값 미확인 | partial | E014 · E009 · R3F |

### PROMPIE-P08 기본 정보 하위 폼 — 주소

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P08-F01 | 주소 | 주소 후보 | 미확인 | 읍·면·동 단위까지 표시된다는 안내. 세부 입력의 단위·검색·유효성은 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E014 · R3F |

### PROMPIE-P09 기본 정보 하위 폼 — 가격 정보

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P09-F01 | 제안 가격정보 공개 | 설정 후보 | 미확인 | 기본 정보의 공개 설정 표시. 컨트롤과 선택값·적용 범위는 미확인. 정확한 DOM 식별값 미확인 | partial | E029 · E014 · R3F |

### PROMPIE-P10 기본 정보 하위 폼 — 연령대

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P10-F01 | 연령대 공개 | 설정 후보 | 미확인 | 본인인증 연령대 항목의 공개 여부를 다룬다고 보고됐다. 실제 선택값·기본 상태 미확인. 정확한 DOM 식별값 미확인 | partial | E029 · E014 · R3F |

### PROMPIE-P11 기본 정보 하위 폼 — 사진

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P11-F01 | 프로필 사진 | 이미지 항목 | 미확인 | 현재 사진과 수정 링크 관측. 업로드 규격과 편집·교체는 미확인. 정확한 DOM 식별값 미확인 | partial | E029 · E014 · R3F |

### PROMPIE-P12 위치 및 이동

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P12-F01 | 진행 방식 | 체크박스 3종 | 미확인 | 의뢰인 위치로 이동 location_client / 전문가 위치 방문 location_partner / 온라인·화상 location_online. 조합 제한과 조건부 저장 미확인. input type=checkbox name=travel_option | partial | E027 · R3F |
| PROMPIE-P12-F02 | 이동 거리 | 선택 | 미확인 | 5km / 10km / 25km / 전국. 정적 보고 값은 5 / 10 / 25 / -1. 출장 체크와 거리의 종속·저장 조건 미확인. distance (R04 정적 보고) | partial | E034 · E049 · R3F |
| PROMPIE-P12-F03 | 활동 지역 | 주소·지역 표시 | 미확인 | 지역 표시를 확인했다. 검색 및 거리와의 관계·저장 규칙 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E014 · R3F |

### PROMPIE-P13 전문가 소개

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P13-F01 | 전문가 소개 | 여러 줄 문자열 | HTML required | 화면 안내 50~10,000자. 관측한 요소에 minlength·maxlength는 표시되지 않았다. 길이 집행 및 서버 거부 미확인. textarea id=id_text name=text required | partial | E027 · R3F |

### PROMPIE-P14 이력

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P14-F01 | 학력·교육 이수·경력 구역 | 유형별 목록 | 해당 없음 | 유형별 추가·수정 진입 표시. 학력과 교육 이수 상세 폼·저장 조건 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · R3F |

### PROMPIE-P14.1 이력 추가·수정 양식

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P14.1-F01 | 경력 혹은 레슨지도 경험 | 문자열 | 화면 필수 표시 | 필수 표시를 확인했다. 길이와 공란 제출 결과 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E042 · R3F |
| PROMPIE-P14.1-F02 | 시작 연월 | 연·월 선택 | 미확인 | 허용 연월의 범위 및 시작·종료 순서 검증 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E042 · R3F |
| PROMPIE-P14.1-F03 | 종료 연월 | 연·월 선택 | 미확인 | 허용 연월 범위와 종료일 없음과의 상호 제어 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E042 · R3F |
| PROMPIE-P14.1-F04 | 종료일 없음 | 체크 | 미확인 | 체크 옵션의 표시 확인. 선택 시 종료 연월의 비활성화·전송 여부 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E042 · R3F |
| PROMPIE-P14.1-F05 | 경력 상세설명 | 여러 줄 문자열 | 미확인 | 최대 200자 화면 안내. 실제 차단과 공란 수락 미확인. 정확한 DOM 식별값 미확인 | partial | E027 · E042 · R3F |

### PROMPIE-P15 제공 레슨 분야

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P15-F01 | 제공 레슨 상위 카테고리 | 선택 | 해당 없음(조회용) | option 표시값/data-code: 외국어/외국어, 스포츠·댄스/스포츠-댄스, 음악/음악, 예술·요리/예술-요리, 실무교육/실무교육, 교과목/교과목-전공. 선택 시 GET /partners/service/레슨/{data-code}/ (JSON name·code·type). select.service-select (option[data-code]) | 확인 | [L2-04](#s84) · [L2-05](#s85) |

### PROMPIE-P15.1 하위 분야 체크 목록

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P15.1-F01 | 제공 레슨 하위 분야 | 복수 선택 | 최소 1 | 137개(8-4). 1~10개(정적 JS). 체크·해제는 화면만 바뀌고 하단 [저장하기]로 저장(3차 실행: 기타 레슨 추가 저장→해제 저장). checkbox data-code=서비스 code(예: 보컬-레슨) / 현재 서비스 칩 .current-service | 확인(3차 실행) / 1~10 한도는 정적 JS | [L2-04](#s84) · [L2-05](#s85) · [L5-01](#s811) |

### PROMPIE-P16 레슨 소개

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P16-F01 | 분야별 레슨 소개 | 여러 줄 문자열 | HTML required 보고 | R04가 50~10,000자 화면 안내를 보고했다. 분야별 선택과 실제 서버 범위·저장 미확인. P13은 공통 전문가 소개다. textarea name=text, service_code는 R04 정적 보고 | partial | E034 · E049 · E015 · R3F |

### PROMPIE-P17 커리큘럼 수정

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P17-F01 | 커리큘럼 제목 | 한 줄 문자열 | 미확인 | 기존 시험 제목 표시 및 수정 입력 가능. 제목만 변경하면 필수 입력 경고. 길이 경계 미확인. id_title | 확인(입력란) / 미확인(개별 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F02 | 수강 목적 | 한 줄 문자열 | 필수(브라우저 공란 검증) | 수강목적(id_purpose)만 비워 저장 시 ‘이 입력란을 작성하세요.’ 경고. 시험값 복구 후 저장 성공. 서버 허용 범위는 미확인. id_purpose | 확인(공란 차단) / 미확인(서버 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) · [L4-02](#s810-required) · [L4-03](#s810-edit) |
| PROMPIE-P17-F03 | 수강생 수준 | 한 줄 문자열 | 미확인 | 자유 문장 입력란과 기존값 확인. 표준 코드나 허용값 목록 미확인. id_level | 확인(입력란) / 미확인(개별 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F04 | 레슨 장소 | 한 줄 문자열 | 미확인 | 자유 문장 입력란. 주소 검색·좌표 연동 여부 미확인. id_location | 확인(입력란) / 미확인(개별 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F05 | 기간·횟수 | 한 줄 문자열 | 미확인 | 1달/4회 같은 자유 문장 표시. 숫자 분리 입력이나 값의 집행 조건 미확인. id_period | 확인(입력란) / 미확인(개별 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F06 | 모집 형태 | 라디오 3택 | 미확인 | 개인레슨 / 소그룹(2~4명) / 대그룹(5명 이상). 실제 전송 코드와 조합 검증 미확인. id_type_0 / id_type_1 / id_type_2 | 확인(입력란) / 미확인(개별 제약) | E053 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F07 | 1회당 수업시간 | 선택 | 미확인 | 15·30·45·60·90·120·150·180·240·300분. 캡처에서는 90분. 시간·금액 쌍 행의 개수·중복 제약 미확인. 시험 항목 60분·10,000원 표시. time_select | 확인(입력란) / 미확인(개별 제약) | E054 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F08 | 1회당 비용 | 금액 입력 | 미확인 | 원 단위와 시간당 환산 표기 관측. 허용 금액 및 이 폼의 최대 자릿수 미확인. 시험 항목 60분·10,000원 표시. 정확한 DOM 식별값 미확인 | 확인(입력란) / 미확인(개별 제약) | E054 · E052 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F09 | 레슨 설명 | 본문 | 미확인 | 설명 입력과 예시 보기 항목 표시. 본문 최대 길이·형식·저장 검증 미확인. 수정 화면은 required·maxlength 11,000(신규 10,000, required 없음). id_description | 확인(입력란) / 미확인(개별 제약) | E052 · E054 · [L3-04](#s89-edit) · [L5-01](#s811) · R3F |
| PROMPIE-P17-F10 | 단계별 제목 | 반복 문자열 | 미확인 | R04 보고의 단계별 제목·설명 3쌍 중 제목. 고정 개수·추가 및 제거 가능 여부 미확인. 시험 폼에서 입력란이 보이고 값은 비어 있음. 정확한 DOM 식별값 미확인 | 확인(입력란) / 미확인(개별 제약) | E052 · E016 · R3F · [L3-04](#s89-edit) |
| PROMPIE-P17-F11 | 단계별 설명 | 반복 본문 | 미확인 | R04 보고의 단계별 제목·설명 3쌍 중 설명. 항목별 형식·길이·최소 수 미확인. 시험 폼에서 입력란이 보이고 값은 비어 있음. 정확한 DOM 식별값 미확인 | 확인(입력란) / 미확인(개별 제약) | E052 · E016 · R3F · [L3-04](#s89-edit) |

### PROMPIE-P18 신규 커리큘럼 등록(커리큘럼 등록하기)

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P18-F01 | 제목 | 문자열 | 필수(required) | maxlength 20, placeholder '제목을 입력 해주세요' input name=title | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F02 | 수강목적 | 문자열 | 필수(required) | maxlength 20, 예 '입시, 취미, 자격증 및 시험 대비 등'. 자유 입력(코드 없음). input name=purpose | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F03 | 수강생 수준 | 문자열 | 필수(required) | maxlength 20, 예 '초보, 중급 고급, 무관'. 자유 입력. input name=level | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F04 | 레슨 장소 | 문자열 | 필수(required) | maxlength 20, 예 '스튜디오, 카페, 의뢰인 위치'. 주소 검색 연동 없음. input name=location | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F05 | 기간/횟수 | 문자열 | 필수(required) | maxlength 20, 예 '1개월, 주 3회'. 숫자 분리 없음. input name=period | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F06 | 모집 형태 | 단일 선택(radio) | 필수(required) | private=개인레슨 / small_group=소그룹(2~4명) / big_group=대그룹(5명이상) input type=radio name=type | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F07 | 1회당 수업시간(가격 행) | 선택 | 기본값 있음(60분) | 15·30·45·60·90·120·150·180·240·300(분). 전송 이름 price-N-time select.price-time-input(name 없음 → 제출 시 price-N-time 부여) | 확인(DOM·정적 JS) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F08 | 비용(가격 행) | 숫자 문자열 | 필수(required) | maxlength 10, 천 단위 콤마 표시, '(원/시간)' 환산 표기. 전송 이름 price-N-price input.price-price-input → price-N-price | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F09 | 가격 행 목록 | formset | 최소 1행(화면 기본) | ＋(a.add-price)/−(a.delete-price). 최대 10행 — 10행이 되는 ＋ 클릭(1행에서 9번째)에서 브라우저 기본 경고창 'prompie.com 내용: 레슨 비용은 10개까지 작성 가능합니다 [확인]' 표시(12/15 재현·캡처). 9행까지는 경고 없음, 10행 이후 ＋는 행 추가 안 됨. 자동화 시 dialog 처리 필요. 관리 필드 price-TOTAL_FORMS/INITIAL_FORMS/MIN_NUM_FORMS(0)/MAX_NUM_FORMS(10). Django formset prefix price | 확인(재현·캡처) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) · [L2-IMG6](prompie-supplement-20261215/p2-06-price-row-limit-alert.jpg) |
| PROMPIE-P18-F10 | 레슨 설명 | 문자열(여러 줄) | 필수(서버) — 화면엔 required 없음 | maxlength 10000, '고용률을 높여주는 예시 보기' 접이식 textarea name=description | 확인(3차: 단계 설명만 채운 재시도도 거부, 레슨 설명을 채우자 저장) | [L2-01](#s81) · [L2-02](#s82) · [L4-01](#s810-create) · [L5-01](#s811) |
| PROMPIE-P18-F11 | 레슨 계획 단계 제목 | 문자열 | 필수(required) | maxlength 50, 예 '레벨 테스트 및 목표 설정'. 전송 이름 step-N-title input(name 없음 → step-N-title) | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F12 | 레슨 계획 단계 설명 | 문자열(여러 줄) | 아님 | maxlength 1000. 전송 이름 step-N-text textarea → step-N-text | 확인(DOM·입력 사례) / 미확인(서버 개별 필수) | [L2-01](#s81) · [L2-02](#s82) · [L4-01](#s810-create) |
| PROMPIE-P18-F13 | 레슨 계획 단계 목록 | formset | 최소 1단계(화면 기본) | ＋(a.add-step)/−(a.delete-step). 최대 10 — alert '레슨 계획은 10개까지 작성 가능합니다'. 관리 필드 step-*. Django formset prefix step | 확인(DOM·정적 JS) / 미확인(서버 집행) | [L2-01](#s81) · [L2-02](#s82) |
| PROMPIE-P18-F14 | 저장하기 | 버튼 | 해당 없음 | 상세 폼 저장하기를 눌러 P16 도착 및 신규 카드 생성 확인. 앞선 공란 사례는 같은 주소 오류. #save-lesson | 확인(성공·실패 화면 분기) | [L2-01](#s81) · [L2-02](#s82) · [L3-01](#s89-p18) · [L4-01](#s810-create) |

### PROMPIE-P19 레슨 비용

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P19-F02 | 참고 사항 | 문자열 | 아님(추정) | maxlength 500, 자체 취소/저장. 저장 POST /api/partners/profile/me/price-note/(정적 분석). textarea + #partnerPriceNoteSubmit/#partnerPriceNoteModify/#partnerPriceNoteCancel | 확인(DOM·정적 JS) | [L2-03](#s83) |
| PROMPIE-P19-F01 | 커리큘럼 타이틀 | 목록 표시·문자열 보고 | 미확인 | 비용 목록에 제목이 표시된다. R04 자체검증의 레슨 비용 타이틀 최대 10자 DOM 보고는 이 화면의 제목 입력 위젯이나 P17 동일 한도를 입증하지 않는다. 정확한 DOM 식별값 미확인 | team | E056 · E034 · R3F |

### PROMPIE-P19.1 시간별 가격 행

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P19.1-F01 | 1회당 수업시간 | 선택 | 기본값 60분 | 15~300분 10개, 새 행 기본 60분. 같은 시간(60분) 2행 저장 허용 — "저장 되었습니다."(3차 실행) select.price-time | 확인(3차 실행) | [L2-03](#s83) · [L5-01](#s811) |
| PROMPIE-P19.1-F02 | 1회당 레슨비용 | 숫자 문자열 | 필수(클라이언트 메시지) | maxlength 10, keyup 시 콤마. 빈 값이면 '1회당 레슨비용을 입력 해주세요'. 전송 키 price_price(정수, uncomma 후 parseInt). input.price-price | 확인(정적 JS) | [L2-03](#s83) |
| PROMPIE-P19.1-F03 | 시간별 가격 행 | 목록 | 최소 1 | 최대 10 — '가격은 커리큘럼당 10개 이상 저장 할 수 없습니다.' / 1행 이하에서 삭제 불가 — '커리큘럼 가격은 최소 하나 이상 작성해야 합니다.' 행 추가 .price-add, 수정 .price-modify, 저장 .price-submit, 삭제 .price-delete(DELETE /api/partners/profile/me/lesson/, 확인 '[…] 레슨을 삭제 하시겠습니까?'). data-curriculum-key / data-lesson-key | 확인(3차: 1행에서 ⊖ → "커리큘럼 가격은 최소 하나 이상 작성해야 합니다.") / 10행 상한은 정적 JS·신규 폼 경고 | [L2-03](#s83) · [L5-01](#s811) |

### PROMPIE-P20 FAQ

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P20-F01 | FAQ 문항 | 플랫폼 고정 문항 | 해당 없음 | 정해진 질문의 답변을 문항별 수정한다. 저장 보고에 문항 ID가 포함됐다. 질문 자체의 사용자 편집 근거는 없다. faq_id (R04 요청 요약) | team | E066 · E023 · R3F |
| PROMPIE-P20-F02 | FAQ 답변 | 여러 줄 문자열 | 미확인 | 15~1,000자 안내 보고. 기존 답변과 같은 값 1건 저장·재조회 확인. 경계값 거부 미확인. faq_answer_text (R04 요청 요약) | partial | E066 · E014 · E023 · R3F |

### PROMPIE-P21 포트폴리오

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P21-F01 | 포트폴리오 영상 링크 등 | URL 후보 | 미확인 | R04 구역 요약에 영상 링크가 기록됐다. 전체 필드·허용 링크와 저장 결과 미확인. 정확한 DOM 식별값 미확인 | partial | E015 · E014 · R3F |

### PROMPIE-P22 링크 및 리뷰

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P22-F01 | 외부 링크·리뷰 요청 | 링크 입력·동작 후보 | 미확인 | R04 보고는 외부 링크와 리뷰 요청의 구역 진입까지다. 입력의 필수·형식·실행 결과 미확인. 정확한 DOM 식별값 미확인 | partial | E015 · E014 · R3F |

### PROMPIE-P19.4 레슨 비용 인라인 커리큘럼 폼

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P19.4-F01 | 커리큘럼 타이틀 | 문자열 | 필수(클라이언트 메시지) | maxlength 10(인라인 폼). 빈 값 '커리큘럼 제목을 입력해주세요.' P18 제목(20자)과 한도가 다르다. input.curriculum-title | 확인 | [L2-03](#s83) · [L3-02](#s89-inline) |
| PROMPIE-P19.4-F02 | 1회당 수업시간 | 선택 | 필수(클라이언트 메시지) | 기본 60분. 빈 값 '시간을 입력해주세요'. 전송 키 price_time. select.price-time | 확인 | [L2-03](#s83) · [L3-02](#s89-inline) |
| PROMPIE-P19.4-F03 | 1회당 레슨비용 | 숫자 문자열 | 필수(클라이언트 메시지) | maxlength 10(정적). POST /api/partners/profile/me/{service_code}/curriculums/ HTTP 200. 키 curriculum_title·price_time·price_price·service_code는 정적 분석. input.price-price | 확인(시험값 저장) / 미확인(서버 경계) | [L2-03](#s83) · [L3-02](#s89-inline) |


## 4. 복합 제약

| 규칙 | 화면 | 조건·결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- |
| PROMPIE-C01 | PROMPIE-P05 | 기본 정보 목록의 항목별 수정 링크와 실제 하위 폼을 구분한다. 제목 변경·반영은 R04 별도 사례고 활동명·주소·사진·연령대·제안가격의 세부 폼과 저장은 미확인. | partial | R01 · S04 · R5 |
| PROMPIE-C02 | PROMPIE-P12 | 진행 방식은 이동·방문·온라인의 복수 체크. 주소, 출장 선택 및 이동 거리의 조건부 표시·필수 규칙과 실제 저장은 미확인. | partial | R5 · R3F |
| PROMPIE-C03 | PROMPIE-P14.1 | 경력의 시작·종료 연월과 종료일 없음이 보인다. 종료일 없음 선택 시 종료 연월 초기화·비활성 및 저장 수락은 미확인. | partial | R5 · R3F |
| PROMPIE-C04 | PROMPIE-P15.1 | 최상위 레슨 범위에서 상위 분류 코드를 먼저 확정하고 같은 상위 코드의 응답에서 하위 코드 존재 여부를 확인한다. 표시명과 코드는 다를 수 있다. 분야 추가·해제 저장은 미확인. | partial | CAT · S06 · S07 · R5N |
| PROMPIE-C05 | PROMPIE-P17 | P17과 P18의 화면 입력이 대응한다. P17에서 수강목적만 비우면 클라이언트 검증이 저장을 차단한다. 해당 값을 복구하면 시험 항목의 제목 수정 저장이 성공했다. | 확인(화면 및 차단) | R5 · R3F · [L3-04](#s89-edit) · [L4-02](#s810-required) · [L4-03](#s810-edit) |
| PROMPIE-C06 | PROMPIE-P19.1 | 커리큘럼 하나에 1회 시간·금액 행 여러 개를 표시할 수 있다는 화면 안내. 같은 시간 중복, 마지막 행 제거, 최소·최대 행 수는 미확인. 기존 행 금액 변경만 R04에서 확인. | partial | R5 · R01 |
| PROMPIE-C07 | PROMPIE-P19.2 | 레슨 비용에는 저장 뒤 완료 안내가 표시됐다. R04의 기존 행 금액 변경·복구 사례이며 생성·삭제 확인이나 HTTP 성공 코드의 근거가 아니다. | partial | R5 · R01 |
| PROMPIE-C08 | PROMPIE-P20 | FAQ 저장은 문항별이다. R04는 답변 1건의 같은 값 재저장과 공개 표시만 대조했다. 변경 입력, 길이 오류, 삭제와 전체 응답은 미확인. | partial | R5 · R3F |
| PROMPIE-C101 | PROMPIE-P18 | 가격 행 1~10, 단계 1~10. 가격 행은 10행이 되는 ＋ 클릭에서 경고창 '레슨 비용은 10개까지 작성 가능합니다'가 뜨고 이후 추가되지 않는다(재현 확인). 단계는 같은 방식으로 '레슨 계획은 10개까지 작성 가능합니다'(정적 분석). formset MAX_NUM_FORMS=10, MIN_NUM_FORMS=0이지만 화면 기본 1행(서버 최소 미확인). | 확인(클라이언트) / 미확인(서버) | [L2-02](#s82) · [L2-03](#s83) · [L2-05](#s85) · [L2-IMG6](prompie-supplement-20261215/p2-06-price-row-limit-alert.jpg) |
| PROMPIE-C102 | PROMPIE-P18 | 가격·단계 입력은 name이 비어 있고 #save-lesson 클릭 때 price-N-time/price-N-price/step-N-title/step-N-text로 이름이 붙는다. 직접 POST로 대행할 때 이 규칙과 TOTAL_FORMS를 맞춰야 한다. | 확인(정적 JS) | [L2-02](#s82) · [L2-03](#s83) · [L2-05](#s85) |
| PROMPIE-C103 | PROMPIE-P19.4 | P19.4 인라인(제목 10자·서비스 코드 경로 POST)과 P18 상세 신규(제목 20자·자기 URL 폼)의 한도와 입력 구성이 다르다. 두 경로로 만든 별도 시험 항목이 P19·P16·로그인 내 프로필에 반영되는 것을 각각 확인했다. | 확인(입력 차이 및 두 생성 경로의 UI 반영) | [L2-02](#s82) · [L2-03](#s83) · [L2-05](#s85) · [L3-01](#s89-p18) · [L3-02](#s89-inline) · [L3-03](#s89-read) · [L4-01](#s810-create) · [L4-03](#s810-edit) · [L4-04](#s810-delete) |
| PROMPIE-C104 | PROMPIE-P19.1 | 가격 행 1행에서 ⊖는 "커리큘럼 가격은 최소 하나 이상 작성해야 합니다."로 막힘, 같은 시간 2행 저장 허용(3차 실행). 10행 상한은 정적 JS·신규 폼 경고. | 확인(3차 실행) | [L2-02](#s82) · [L2-03](#s83) · [L2-05](#s85) · [L5-01](#s811) |
| PROMPIE-C105 | PROMPIE-P15 | 제공 서비스 1~10개(정적 JS). 체크·칩 ×는 화면만 바뀌고 하단 [저장하기]를 눌러야 저장된다(3차 실행 — 이전 "즉시 저장" 정정). | 확인(3차 실행) | [L2-02](#s82) · [L2-03](#s83) · [L2-05](#s85) · [L5-01](#s811) |
| PROMPIE-C106 | PROMPIE-P16 | 분야·카드 제목 → 생성 전후의 수정 링크 id → 동일 카드의 버튼 라벨과 위치 순으로 작업 대상을 식별한다. 동명 제목이 있어도 새 링크를 기준으로 판단한다. | 확인(시험 항목 식별) | [L3-03](#s89-read) · [L3-05](#s89-delete) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) |
| PROMPIE-C107 | PROMPIE-P16 | 식별 키는 하나다: 수정 링크 /partners/profile/me/lesson/{id}/의 {id}(7자 영숫자) = 레슨 비용 data-curriculum-key = 삭제 버튼 data-lesson-key. 수정해도 유지된다(3차 실행). | 확인 | [L5-01](#s811) |
| PROMPIE-C108 | PROMPIE-P04 | 커리큘럼이 0개이면 내 프로필 수강료 정보에 "다른 사용자에게 보이지 않는 샘플입니다" 샘플이 보이고, 1개 이상이면 실제 커리큘럼(제목·시간·금액)이 보인다. 인라인으로 만든 커리큘럼은 레슨 소개 카드에 비용만 있고 기본 정보·단계는 비어 있다("등록된 레슨이 없습니다."). | 확인 | [L5-01](#s811) |

## 5. 카테고리 1→2→3 대응표

2026-12-14 조회 기준 · 공개 GET으로 레슨 루트의 상위 6개 및 하위 서비스 137개를 전수 확인.

레슨 이외 전문 서비스 루트 제외. 이 공개 GET은 이번에 직접 실행. 로그인 폼에서는 기존 R05 음악 한 분기와 대조했고 기타 다섯 분기 렌더링 및 저장은 미실행.

상위 분류별 하위 수는 외국어 37개, 스포츠·댄스 16개, 음악 36개, 예술·요리 19개, 실무교육 11개, 교과목 18개다.

| 1차 | 2차 | 3차 | 확인한 코드 | 근거 |
| --- | --- | --- | --- | --- |
| 레슨 | 외국어 | JPT 과외 | 레슨 → 외국어 → JPT-과외 | CAT · CAT1 |
| 레슨 | 외국어 | TEPS 과외 | 레슨 → 외국어 → TEPS-과외 | CAT · CAT1 |
| 레슨 | 외국어 | DELF·DALF 과외 | 레슨 → 외국어 → DELF-DALF-과외 | CAT · CAT1 |
| 레슨 | 외국어 | DELE 과외 | 레슨 → 외국어 → DELE-과외 | CAT · CAT1 |
| 레슨 | 외국어 | ZD 과외 | 레슨 → 외국어 → ZD-과외 | CAT · CAT1 |
| 레슨 | 외국어 | TestDaF 과외 | 레슨 → 외국어 → TestDaF-과외 | CAT · CAT1 |
| 레슨 | 외국어 | OPIc 영어 과외 | 레슨 → 외국어 → OPIc-영어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 미국 대학 입시 준비 | 레슨 → 외국어 → 미국-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 영어회화 과외 | 레슨 → 외국어 → 일대일-영어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 편입 영어 과외 | 레슨 → 외국어 → 편입-영어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | TOEIC Speaking 과외 | 레슨 → 외국어 → TOEIC-Speaking-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 영어 과외 | 레슨 → 외국어 → 종합-영어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | TOEIC 과외 | 레슨 → 외국어 → TOEIC-과외 | CAT · CAT1 |
| 레슨 | 외국어 | IELTS 과외 | 레슨 → 외국어 → IELTS-과외 | CAT · CAT1 |
| 레슨 | 외국어 | TOEFL 과외 | 레슨 → 외국어 → TOEFL-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 중국어 과외 | 레슨 → 외국어 → 종합-중국어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | HSK 과외 | 레슨 → 외국어 → HSK-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 중국어회화 과외 | 레슨 → 외국어 → 일대일-중국어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 중국 대학 입시 준비 | 레슨 → 외국어 → 중국-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | JLPT 과외 | 레슨 → 외국어 → JLPT-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 일본 대학 입시 준비 | 레슨 → 외국어 → 일본-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 일본어 과외 | 레슨 → 외국어 → 종합-일본어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 일본어회화 과외 | 레슨 → 외국어 → 일대일-일본어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 스페인어 과외 | 레슨 → 외국어 → 종합-스페인어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 스페인어회화 과외 | 레슨 → 외국어 → 일대일-스페인어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 스페인 대학 입시 준비 | 레슨 → 외국어 → 스페인-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 프랑스어회화 과외 | 레슨 → 외국어 → 일대일-프랑스어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 프랑스어 과외 | 레슨 → 외국어 → 종합-프랑스어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 프랑스 대학 입시 준비 | 레슨 → 외국어 → 프랑스-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 독일어 과외 | 레슨 → 외국어 → 종합-독일어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 독일 대학 입시 준비 | 레슨 → 외국어 → 독일-대학-입시-준비 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 독일어회화 과외 | 레슨 → 외국어 → 일대일-독일어회화-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 종합 러시아어 과외 | 레슨 → 외국어 → 종합-러시아어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 태국어 과외 | 레슨 → 외국어 → 태국어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 포르투갈어 과외 | 레슨 → 외국어 → 포르투갈어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 베트남어 과외 | 레슨 → 외국어 → 베트남어-과외 | CAT · CAT1 |
| 레슨 | 외국어 | 일대일 러시아어 회화 과외 | 레슨 → 외국어 → 일대일-러시아어회화-과외 | CAT · CAT1 |
| 레슨 | 스포츠·댄스 | 골프 레슨 | 레슨 → 스포츠-댄스 → 골프-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 발레 레슨 | 레슨 → 스포츠-댄스 → 발레-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 요가 레슨 | 레슨 → 스포츠-댄스 → 요가-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 필라테스 레슨 | 레슨 → 스포츠-댄스 → 필라테스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 퍼스널 트레이닝 | 레슨 → 스포츠-댄스 → 퍼스널-트레이닝 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 한국무용 레슨 | 레슨 → 스포츠-댄스 → 한국무용-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 댄스스포츠 레슨 | 레슨 → 스포츠-댄스 → 댄스스포츠-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 현대무용 레슨 | 레슨 → 스포츠-댄스 → 현대무용-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 취미 댄스 레슨 | 레슨 → 스포츠-댄스 → 취미-댄스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 재즈댄스 레슨 | 레슨 → 스포츠-댄스 → 재즈댄스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 방송댄스 레슨 | 레슨 → 스포츠-댄스 → 방송댄스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 스트릿댄스 레슨 | 레슨 → 스포츠-댄스 → 스트릿댄스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 수영 레슨 | 레슨 → 스포츠-댄스 → 수영-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 배구 레슨 | 레슨 → 스포츠-댄스 → 배구-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 테니스 레슨 | 레슨 → 스포츠-댄스 → 테니스-레슨 | CAT · CAT2 |
| 레슨 | 스포츠·댄스 | 볼링 레슨 | 레슨 → 스포츠-댄스 → 볼링-레슨 | CAT · CAT2 |
| 레슨 | 음악 | 디제잉 레슨 | 레슨 → 음악 → 디제잉-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 성악 레슨 | 레슨 → 음악 → 성악-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 클라리넷 레슨 | 레슨 → 음악 → 클라리넷-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 색소폰 레슨 | 레슨 → 음악 → 색소폰-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 비올라 레슨 | 레슨 → 음악 → 비올라-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 바순 레슨 | 레슨 → 음악 → 바순-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 하프 레슨 | 레슨 → 음악 → 하프-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 드럼 레슨 | 레슨 → 음악 → 드럼-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 바이올린 레슨 | 레슨 → 음악 → 바이올린-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 콘트라베이스·더블베이스 레슨 | 레슨 → 음악 → 콘트라베이스-더블베이스-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 우쿨렐레 레슨 | 레슨 → 음악 → 우쿨렐레-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 기타 레슨 | 레슨 → 음악 → 기타-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 피아노·키보드 레슨 | 레슨 → 음악 → 피아노-키보드-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 트롬본 레슨 | 레슨 → 음악 → 트롬본-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 오보에 레슨 | 레슨 → 음악 → 오보에-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 플룻 레슨 | 레슨 → 음악 → 플룻-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 호른 레슨 | 레슨 → 음악 → 호른-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 트럼펫 레슨 | 레슨 → 음악 → 트럼펫-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 일렉 기타 레슨 | 레슨 → 음악 → 일렉-기타-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 첼로 레슨 | 레슨 → 음악 → 첼로-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 판소리 레슨 | 레슨 → 음악 → 판소리-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 거문고 레슨 | 레슨 → 음악 → 거문고-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 가야금 레슨 | 레슨 → 음악 → 가야금-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 해금 레슨 | 레슨 → 음악 → 해금-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 대금 레슨 | 레슨 → 음악 → 대금-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 장구 레슨 | 레슨 → 음악 → 장구-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 태평소 레슨 | 레슨 → 음악 → 태평소-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 단소 레슨 | 레슨 → 음악 → 단소-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 피리 레슨 | 레슨 → 음악 → 피리-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 작곡·편곡 레슨 | 레슨 → 음악 → 작곡-편곡-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 미디·컴퓨터작곡 레슨 | 레슨 → 음악 → 미디-컴퓨터작곡-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 보컬 레슨 | 레슨 → 음악 → 보컬-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 랩 레슨 | 레슨 → 음악 → 랩-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 리코더 레슨 | 레슨 → 음악 → 리코더-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 시창청음·화성 레슨 | 레슨 → 음악 → 시창청음-화성-레슨 | CAT · CAT3 |
| 레슨 | 음악 | 베이스 기타 레슨 | 레슨 → 음악 → 베이스-기타-레슨 | CAT · CAT3 |
| 레슨 | 예술·요리 | 메이크업 레슨 | 레슨 → 예술-요리 → 메이크업-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 취미 공예 레슨 | 레슨 → 예술-요리 → 취미-공예-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 플라워·꽃꽂이 레슨 | 레슨 → 예술-요리 → 플라워-꽃꽂이-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 입시 미술 레슨 | 레슨 → 예술-요리 → 입시-미술-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 소묘·드로잉 레슨 | 레슨 → 예술-요리 → 소묘-드로잉-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 미술 회화 레슨 | 레슨 → 예술-요리 → 미술-회화-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 만화·웹툰 레슨 | 레슨 → 예술-요리 → 만화-웹툰-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 캘리그래피 레슨 | 레슨 → 예술-요리 → 캘리그래피-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 취미 미술 레슨 | 레슨 → 예술-요리 → 취미-미술-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 중식조리 레슨 | 레슨 → 예술-요리 → 중식조리-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 양식조리 레슨 | 레슨 → 예술-요리 → 양식조리-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 한식조리 레슨 | 레슨 → 예술-요리 → 한식조리-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 일식조리 레슨 | 레슨 → 예술-요리 → 일식조리-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 베이킹 레슨 | 레슨 → 예술-요리 → 베이킹-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 연기 레슨 | 레슨 → 예술-요리 → 연기-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 뮤지컬 레슨 | 레슨 → 예술-요리 → 뮤지컬-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 마술 레슨 | 레슨 → 예술-요리 → 마술-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 영상촬영 레슨 | 레슨 → 예술-요리 → 영상촬영-레슨 | CAT · CAT4 |
| 레슨 | 예술·요리 | 사진촬영 레슨 | 레슨 → 예술-요리 → 사진촬영-레슨 | CAT · CAT4 |
| 레슨 | 실무교육 | 코딩 레슨 | 레슨 → 실무교육 → 코딩-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 통계프로그램 레슨 | 레슨 → 실무교육 → 통계프로그램-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 온라인광고 레슨 | 레슨 → 실무교육 → 온라인광고-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 영상편집 레슨 | 레슨 → 실무교육 → 영상편집-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | PPT 디자인 레슨 | 레슨 → 실무교육 → PPT-디자인-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 일러스트레이터 레슨 | 레슨 → 실무교육 → 일러스트레이터-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 포토샵 레슨 | 레슨 → 실무교육 → 포토샵-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 스피치 레슨 | 레슨 → 실무교육 → 스피치-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 취업 컨설팅 레슨 | 레슨 → 실무교육 → 취업-컨설팅-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 경제·재테크 레슨 | 레슨 → 실무교육 → 경제-재테크-레슨 | CAT · CAT5 |
| 레슨 | 실무교육 | 엑셀 레슨 | 레슨 → 실무교육 → 엑셀-레슨 | CAT · CAT5 |
| 레슨 | 교과목 | 대학입시 컨설팅 | 레슨 → 교과목-전공 → 대학입시-컨설팅 | CAT · CAT6 |
| 레슨 | 교과목 | 고등 영어 과외 | 레슨 → 교과목-전공 → 고등-영어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 중등 영어 과외 | 레슨 → 교과목-전공 → 중등-영어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 초등 영어 과외 | 레슨 → 교과목-전공 → 초등-영어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 초등 국어 과외 | 레슨 → 교과목-전공 → 초등-국어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 고등 국어 과외 | 레슨 → 교과목-전공 → 고등-국어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 중등 국어 과외 | 레슨 → 교과목-전공 → 중등-국어-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 고등 수학 과외 | 레슨 → 교과목-전공 → 고등-수학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 초등 수학 과외 | 레슨 → 교과목-전공 → 초등-수학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 중등 수학 과외 | 레슨 → 교과목-전공 → 중등-수학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 초등 사회 과외 | 레슨 → 교과목-전공 → 초등-사회-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 한국사 과외 | 레슨 → 교과목-전공 → 한국사-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 고등 사회 과외 | 레슨 → 교과목-전공 → 고등-사회-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 고등 과학 과외 | 레슨 → 교과목-전공 → 고등-과학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 중등 과학 과외 | 레슨 → 교과목-전공 → 중등-과학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 초등 과학 과외 | 레슨 → 교과목-전공 → 초등-과학-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 중등 사회 과외 | 레슨 → 교과목-전공 → 중등-사회-과외 | CAT · CAT6 |
| 레슨 | 교과목 | 논술 레슨 | 레슨 → 교과목-전공 → 논술-레슨 | CAT · CAT6 |

판매자 화면과 공개 조회 코드의 범위가 일치하는지 확인되기 전에는 확인하지 못한 ID를 변환값으로 사용하지 않는다.

## 6. 근거와 정의 연결

| R05 재판독 단계 | 재사용 위치 | 대응하는 정의 |
| --- | --- | --- |
| [S01](R05-PROMPIE-CLICK-FLOW-20261214.md#s01) | [1-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) | PROMPIE-P01, PROMPIE-P01.2, PROMPIE-T041 |
| [S02](R05-PROMPIE-CLICK-FLOW-20261214.md#s02) | [1-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) | PROMPIE-P01.2, PROMPIE-P04, PROMPIE-T042 |
| [S03](R05-PROMPIE-CLICK-FLOW-20261214.md#s03) | [1-2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4) | PROMPIE-P04, PROMPIE-P13, PROMPIE-T014 |
| [S04](R05-PROMPIE-CLICK-FLOW-20261214.md#s04) | [1-2-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) | PROMPIE-P05, PROMPIE-P12, PROMPIE-T043, PROMPIE-C01 |
| [S05](R05-PROMPIE-CLICK-FLOW-20261214.md#s05) | [2-1-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4) | PROMPIE-P04, PROMPIE-P15, PROMPIE-T017 |
| [S06](R05-PROMPIE-CLICK-FLOW-20261214.md#s06) | [2-1-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4) | PROMPIE-P15, PROMPIE-T044, PROMPIE-P15-F01, PROMPIE-C04 |
| [S07](R05-PROMPIE-CLICK-FLOW-20261214.md#s07) | [2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) | PROMPIE-P15, PROMPIE-P15.1, PROMPIE-T018, PROMPIE-P15-F01, PROMPIE-P15.1-F01, PROMPIE-C04 |

| 근거 ID | 출처와 범위 |
| --- | --- |
| MODEL | [R01 크몽 통합본 공통 형식](https://github.com/ik-e/chaja-you/blob/6e6850565e62aeb4ab2884379759c85be9ab7571/docs/artifacts/research/R01-KMONG-PLATFORM-REFERENCE-20261214.md) |
| RULES | [프로젝트 레퍼런스 정의와 검증 기준](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R01 | [R01 플랫폼 초안. R03 관측 조건·경로 대조](https://github.com/ik-e/chaja-you/blob/1ffc9db11995aa3d6ba9ad227e7ad8ddf131891d/docs/artifacts/research/platform-reference-20261212/page-crud/r03-based-20261214/prompie.json) |
| R3FLOW | [R03 기존 전이도](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/prompie/01-page-flow.md) |
| R3 | [R03 기존 페이지·조건·전이](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/prompie/02-page-transition.md) |
| R3F | [R03 기존 입력 필드와 제약](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/prompie/03-input-constraints.md) |
| R3E | [R03 기존 정의별 근거 색인](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/prompie/04-evidence.md) |
| R5 | [R05 이전 페이지 레퍼런스. 당시 팀 자료의 종합](R05-PROMPIE-PLATFORM-REFERENCE-20261214.json) |
| R5N | [R05 당시 읽기 요청 기록](R05-NETWORK-API-OBSERVATION-20261211.md?plain=1#L80) |
| R4 | [R04 기존 요구/응답·정적 관측. 전송 추정과 별도](../../members/R04/workspace/2026-12-09_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%97%B0%EA%B3%84_API_DB_%EC%97%AD%EB%B6%84%EC%84%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_%EA%B3%B5%EA%B0%9C%EB%B3%B8.md?plain=1#L407) |
| PREP | [프람피 공개 전문가 등록 진입 화면. 요청 수신·제안 구조](https://prompie.com/partners/register/%EB%A0%88%EC%8A%A8/) |
| GUIDE | [프람피 공개 전문가 이용안내. 분야와 제안 업무의 관계](https://www.prompie.com/intro/partners/) |
| CAT | [2026-12-14 공개 무인증 GET 200; 레슨의 상위 6개 코드](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/) |
| S01 | [R05 기존 영상 1-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| S02 | [R05 기존 영상 1-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| S03 | [R05 기존 영상 1-2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4) |
| S04 | [R05 기존 영상 1-2-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) |
| S05 | [R05 기존 영상 2-1-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4) |
| S06 | [R05 기존 영상 2-1-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4) |
| S07 | [R05 기존 영상 2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| CAT1 | [2026-12-14 공개 무인증 GET 200; 외국어의 하위 37개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EC%99%B8%EA%B5%AD%EC%96%B4/) |
| CAT2 | [2026-12-14 공개 무인증 GET 200; 스포츠·댄스의 하위 16개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EC%8A%A4%ED%8F%AC%EC%B8%A0-%EB%8C%84%EC%8A%A4/) |
| CAT3 | [2026-12-14 공개 무인증 GET 200; 음악의 하위 36개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EC%9D%8C%EC%95%85/) |
| CAT4 | [2026-12-14 공개 무인증 GET 200; 예술·요리의 하위 19개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EC%98%88%EC%88%A0-%EC%9A%94%EB%A6%AC/) |
| CAT5 | [2026-12-14 공개 무인증 GET 200; 실무교육의 하위 11개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EC%8B%A4%EB%AC%B4%EA%B5%90%EC%9C%A1/) |
| CAT6 | [2026-12-14 공개 무인증 GET 200; 교과목의 하위 18개](https://prompie.com/partners/service/%EB%A0%88%EC%8A%A8/%EA%B5%90%EA%B3%BC%EB%AA%A9-%EC%A0%84%EA%B3%B5/) |
| E001 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L146) |
| E002 | [R05 1-1 00:00–00:03.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:00–00:03.50 |
| E003 | [R04 12/10 영상 · 제목 00:06–00:14 / 가격 00:14–00:22 / 저장·공개·복구 00:33–01:25](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) |
| E004 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L147) |
| E005 | [R05 1-1 00:01.50–00:05.60](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:01.50–00:05.60 |
| E006 | [R04 12/10 기존 세션·사이드 메뉴](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L132) |
| E007 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L148) |
| E008 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L149) |
| E009 | [R01 프람피 통합 검토](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| E010 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L150) |
| E011 | [R05 1-1 00:03–00:05.60](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:03–00:05.60 |
| E012 | [R05 1-2-1 00:00–00:05.77](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) · 1-2-1 00:00–00:05.77 |
| E013 | [R05 2-1-1 00:00–00:05.57](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4) · 2-1-1 00:00–00:05.57 |
| E014 | [R04 12/11 프로필 구역별 폼](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L74) |
| E015 | [R05 NW-PP-01·02 GET 관측 기록](R05-NETWORK-API-OBSERVATION-20261211.md?plain=1#L80) |
| E016 | [R04 12/11 영상 · 제목·FAQ 00:07–00:35 / 비용·커리큘럼 조회 00:35–00:49 / 공개 00:49–01:01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4) |
| E017 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L151) |
| E018 | [R05 1-2-1 00:00–00:05.70](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) · 1-2-1 00:00–00:05.70 |
| E019 | [R04 12/10 제목 편집](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L110) |
| E020 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L152) |
| E021 | [R05 1-2-1 00:02–00:05.70](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4) · 1-2-1 00:02–00:05.70 |
| E022 | [R04 12/10 제목·가격 저장 후 화면](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L150) |
| E023 | [R04 12/11 동일값 저장 POST 200 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L43) |
| E024 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L153) |
| E025 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L154) |
| E026 | [R05 1-3 00:00–00:12.30](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4) · 1-3 00:00–00:12.30 |
| E027 | [R05 폼·DOM·영상 대조](R05-LESSON-REGISTRATION-CROSSCHECK-20261210.md?plain=1#L302) |
| E028 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L155) |
| E029 | [R04 12/10 기본 정보 목록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L102) |
| E030 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L156) |
| E031 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L157) |
| E032 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L158) |
| E033 | [R05 1-3 00:00–00:12.25](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4) · 1-3 00:00–00:12.25 |
| E034 | [R04 위치·이동과 비용·소개 입력 관측](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md?plain=1#L281) |
| E035 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L159) |
| E036 | [R05 1-2-2 00:00–00:08.85](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4) · 1-2-2 00:00–00:08.85 |
| E037 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L160) |
| E038 | [R05 1-2-3 00:00–00:09.03](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4) · 1-2-3 00:00–00:09.03 |
| E039 | [R05 1-2-4 00:00–00:10.47](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4) · 1-2-4 00:00–00:10.47 |
| E040 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L161) |
| E041 | [R05 1-2-4 00:00–00:10.40](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4) · 1-2-4 00:00–00:10.40 |
| E042 | [R03 R05 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md?plain=1#L195) |
| E043 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L162) |
| E044 | [R05 2-1-2 00:00–00:11.07](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4) · 2-1-2 00:00–00:11.07 |
| E045 | [R05 2-2 00:00–00:08.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) · 2-2 00:00–00:08.50 |
| E046 | [R05 NW-PP-02 카테고리·음악 분야 응답](R05-NETWORK-API-OBSERVATION-20261211.md?plain=1#L85) |
| E047 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L163) |
| E048 | [R05 2-2 00:00–00:08.40](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) · 2-2 00:00–00:08.40 |
| E049 | [R04 12/09 정적 조사 · 관측과 가설 구분](../../members/R04/workspace/2026-12-09_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%97%B0%EA%B3%84_API_DB_%EC%97%AD%EB%B6%84%EC%84%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_%EA%B3%B5%EA%B0%9C%EB%B3%B8.md?plain=1#L407) |
| E050 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L164) |
| E051 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L165) |
| E052 | [R04 12/11 기존 커리큘럼 폼](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L89) |
| E053 | [R04 기존 커리큘럼 수정 화면 상단 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png) |
| E054 | [R04 기존 커리큘럼 비용과 레슨 설명 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/10_curriculum_edit_price.png) |
| E055 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L166) |
| E056 | [R04 가격 행 편집·추가·제거 컨트롤 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) |
| E057 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L167) |
| E058 | [R04 12/10 기존 비용 편집](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L119) |
| E059 | [R04 가격 저장 완료 안내 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/07_price_saved.png) |
| E060 | [R04 공개 수강료 90분 70,000원 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) |
| E061 | [R04 원래 제목·공개 수강료 복구 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png) |
| E062 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L168) |
| E063 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L169) |
| E064 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L170) |
| E065 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L171) |
| E066 | [R04 FAQ 편집·삭제하기·저장하기 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/06_faq_reentered.png) |
| E067 | [R04 공개 FAQ 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/12_public_profile_faq.png) |
| E068 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L172) |
| E069 | [R05 2-1-1 00:00–00:02](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4) · 2-1-1 00:00–00:02 |
| E070 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L173) |
| E071 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L174) |
| E072 | [R04 12/10 쓰기 요약](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L46) |

### 로그인 화면에서 확인한 근거

2026-12-15 09:10–09:19 KST에 경로를 다시 클릭하여 개인정보를 먼저 가린 전후 스크린샷 7쌍을 추가했다. 직전 이미지의 빨간 테두리는 클릭 위치다.

| 단계 | 확인 방식 | 연결 정의 |
| --- | --- | --- |
| [S08](R05-PROMPIE-CLICK-FLOW-20261214.md#s08) | [클릭 전](prompie-click-flow-20261214/S08-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S08-2after.jpg) · 화면 문구와 주소 | PROMPIE-P01, PROMPIE-P01.2, PROMPIE-T041 |
| [S09](R05-PROMPIE-CLICK-FLOW-20261214.md#s09) | [클릭 전](prompie-click-flow-20261214/S09-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S09-2after.jpg) · 화면 문구와 주소 | PROMPIE-P01.2, PROMPIE-P04, PROMPIE-T042 |
| [S10](R05-PROMPIE-CLICK-FLOW-20261214.md#s10) | [클릭 전](prompie-click-flow-20261214/S10-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S10-2after.jpg) · 화면 문구와 주소 | PROMPIE-P04, PROMPIE-P05, PROMPIE-T005 |
| [S11](R05-PROMPIE-CLICK-FLOW-20261214.md#s11) | [클릭 전](prompie-click-flow-20261214/S11-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S11-2after.jpg) · 화면 문구와 주소 | PROMPIE-P05, PROMPIE-P13, PROMPIE-T046 |
| [S12](R05-PROMPIE-CLICK-FLOW-20261214.md#s12) | [클릭 전](prompie-click-flow-20261214/S12-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S12-2after.jpg) · 화면 문구와 주소 | PROMPIE-P13, PROMPIE-P12, PROMPIE-T047 |
| [S13](R05-PROMPIE-CLICK-FLOW-20261214.md#s13) | [클릭 전](prompie-click-flow-20261214/S13-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S13-2after.jpg) · 화면 문구와 주소 | PROMPIE-P12, PROMPIE-P15, PROMPIE-T048 |
| [S14](R05-PROMPIE-CLICK-FLOW-20261214.md#s14) | [클릭 전](prompie-click-flow-20261214/S14-1before.jpg) · [클릭 후](prompie-click-flow-20261214/S14-2after.jpg) · 화면 문구와 주소 | PROMPIE-P15, PROMPIE-T044 |

| 3차 근거 | 관측 | 연결 |
| --- | --- | --- |
| [L3-01](#s89-p18) | P18 상세 저장 2회 POST HTTP 200, 동일 URL 오류와 목록 유지 | P18 · T105 · T109 · P18-F14 |
| [L3-02](#s89-inline) | P19.4 보컬 인라인 POST HTTP 200, 저장 확인 및 새 가격 카드 | P19 · P19.4 · T024 · T025 |
| [L3-03](#s89-read) | 생성 전후 P16 수정 링크 차집합과 로그인 내 프로필·P19 대조 | P04 · P16 · T021 · T113 · T114 |
| [L3-04](#s89-edit) | P17 실제 수정 URL과 P18 필드 대조, 제목만 저장 시 필수 입력 경고 | P17 · T021 · T022 · T110 |
| [L3-05](#s89-delete) | P16 삭제하기·확인 후 세 화면 재조회 및 기존 2개 유지 | P16.1 · T111 · T112 · T113 · T114 |
| [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) | P16의 시험 카드만 캡처. 테스트·60분·10,000원·등록된 레슨 없음 표시 | P16 · T021 · T111 |
| [L4-01](#s810-create) | 설명 두 칸을 채운 보컬 상세 등록 P18 성공과 P16 도착, 신규 수정 링크 1개 | P18 · P16 · T105 |
| [L4-02](#s810-required) | P17에서 수강목적(id_purpose)만 비워 저장 시 브라우저 필수 경고 | P17-F02 · T110 |
| [L4-03](#s810-edit) | 수강목적 복구 후 제목 수정 성공, 같은 수정 링크와 세 화면 표시 | P17 · T022 · T113 · T114 |
| [L4-04](#s810-delete) | 이번 시험 항목 삭제 후 레슨 소개·레슨 비용·내 프로필에서 기존 2개만 확인 | P16.1 · T111 · T112 · T113 · T114 |

## 7. 미확인 범위와 검증

| 항목 | 부족한 정보 | 이유 | 근거 |
| --- | --- | --- | --- |
| 카테고리 저장 유효성 | 선택한 분류로 실제 저장했을 때 수락·반영 여부(실행 확인 필요 목록) | 2차 보완에서 카테고리 전체·선택값은 확인(8-4/8-6). 남은 것은 저장 시 서버의 분류 수락. | CAT · R5N |
| 설명란 개별 서버 제약·정상 저장의 응답 메타데이터 | 레슨 설명·단계 설명 중 어느 칸이 앞선 오류에 영향을 줬는지, 개별 서버 필수 여부, 정상 생성·수정 상태 코드. | 보완 실험은 두 설명을 함께 채운 조합 하나가 성공했다. 수정은 수강목적 공란 차단과 복구 성공 범위만 직접 확인했다. | [L3-01](#s89-p18) · [L3-04](#s89-edit) · [L4-01](#s810-create) · [L4-02](#s810-required) · [L4-03](#s810-edit) |
| 삭제 요청·식별 속성·비로그인 공개 | 삭제 메타데이터, data-curriculum-key와 data-lesson-key의 수정 id 대응, 비로그인 조회. | 세 화면은 기존 로그인에서 재조회했다. 두 DOM 키와 삭제 요청 메타데이터는 관측되지 않았다. | [L2-03](#s83) · [L3-03](#s89-read) · [L3-05](#s89-delete) · [L4-04](#s810-delete) |

페이지 32개(URL 미확인 1개) · 전이 62개 · 입력/값 정의 55개. 전이 판정은 live 28개 · team 16개 · partial 13개 · unknown 5개. 미확인 항목 전체는 [8-8](#s88u).


## 8. 2차 보완 상세 (2026-12-15)

8-1~8-8은 2차 조사 기록을 바탕으로 정리했다. 3차 실행은 8-9에 기록했다. 2차에서는 로그인된 기존 전문가 계정에서 **읽기만** 했다(클릭·DOM·브라우저 안 정적 스크립트 분석). 저장·삭제·제공 분야 변경은 하지 않았고, 건드린 폼은 [취소] 또는 페이지 이탈로 폐기했다(이후 레슨 비용 화면에 커리큘럼이 생기지 않았음을 다시 확인). 판정: **확인** · **보고** · **추정** · **미확인**(8-6 실행 확인 필요).

<a id="s81"></a>
### 8-1. 신규 커리큘럼 입력 폼 — 확인

**경로**: 전문가 프로필 상단 탭 '레슨 소개' → `/partners/profile/me/service-intro/?service_code={service_code}` → 하단 링크 **'{서비스} 커리큘럼 추가하기'**(같은 탭) → **`/partners/profile/me/service-intro/{service_code}/lesson/add/`** (제목 '커리큘럼 등록하기', 예: service_code = 보컬-레슨, 경로에서는 퍼센트 인코딩).

폼: 단일 `form method=POST action=(같은 URL)` — 네이티브 제출, ajax 아님. 스크립트 `create_lesson.js`.

| 필드 ID | 항목 | 입력 | 필수 | 제약 | 전송 이름 |
| --- | --- | --- | --- | --- | --- |
| P18-F01 | 제목 | text | required | 20자 | `title` |
| P18-F02 | 수강목적 | text | required | 20자, 자유 입력(예: 입시, 취미, 자격증 및 시험 대비) | `purpose` |
| P18-F03 | 수강생 수준 | text | required | 20자(예: 초보, 중급 고급, 무관) | `level` |
| P18-F04 | 레슨 장소 | text | required | 20자(예: 스튜디오, 카페, 의뢰인 위치) | `location` |
| P18-F05 | 기간/횟수 | text | required | 20자(예: 1개월, 주 3회) | `period` |
| P18-F06 | 모집 형태 | radio | required | `private` 개인레슨 / `small_group` 소그룹(2~4명) / `big_group` 대그룹(5명이상) | `type` |
| P18-F07 | 1회당 수업시간 | select | 기본 60분 | 15·30·45·60·90·120·150·180·240·300 | `price-N-time` |
| P18-F08 | 비용 | text | required | 10자, 천 단위 콤마, '(원/시간)' 환산 표시 | `price-N-price` |
| P18-F09 | 가격 행 | formset | 화면 기본 1행 | ＋ `a.add-price` / − `a.delete-price`, **최대 10**(10행째에 경고창, 이후 추가 안 됨 — 확인) | 관리 필드 `price-TOTAL_FORMS` 등, MAX_NUM_FORMS=10 |
| P18-F10 | 레슨 설명 | textarea | 아님 | 10,000자, '고용률을 높여주는 예시 보기' | `description` |
| P18-F11 | 단계 제목 | text | required | 50자(예: 레벨 테스트 및 목표 설정) | `step-N-title` |
| P18-F12 | 단계 설명 | textarea | 아님 | 1,000자 | `step-N-text` |
| P18-F13 | 단계 목록 | formset | 화면 기본 1단계 | ＋ `a.add-step` / − `a.delete-step`, **최대 10** | 관리 필드 `step-*` |
| P18-F14 | 저장하기 | button | — | `#save-lesson` | — |

<a id="s82"></a>
### 8-2. 신규 폼의 동작 규칙 — 확인(정적 JS·DOM) / 미확인(서버)

- 가격·단계 입력은 화면에서 `name`이 비어 있다. `#save-lesson` 클릭 때 `price-N-time`, `price-N-price`, `step-N-title`, `step-N-text`로 이름을 붙이고 form을 제출한다(Django formset). **직접 대행 전송 시 이 이름 규칙과 TOTAL_FORMS를 맞춰야 한다.**
- ＋로 가격 행이 **10행이 되는 순간** 브라우저 기본 경고창(alert) **"prompie.com 내용: 레슨 비용은 10개까지 작성 가능합니다 [확인]"**이 뜬다(확인, 12/15 재현·캡처). 처음 1행에서 ＋ 8번(9행)까지는 경고 없음, 9번째 ＋(10행 생성)에서 경고. 10행 이후의 ＋는 행을 더 만들지 않는다(10→10). 경고창 캡처: [가격 행 10개 경고](prompie-supplement-20261215/p2-06-price-row-limit-alert.jpg). 단계는 "레슨 계획은 10개까지 작성 가능합니다"(정적 분석). 브라우저 자동화 시 dialog 처리가 필요하다.
- ＋ 클릭은 화면만 바뀌고 네트워크 요청이 없다(확인).
- 같은 시간 중복 검사는 스크립트에 없다 → 서버 거부 여부 미확인(X02).
- 3차 초기에는 상세 폼에서 동일 URL POST 200 오류가 두 번 났다. 8-10 후속에서는 설명 두 칸을 채워 P16으로 정상 이동했다. 앞선 오류의 개별 원인은 미확인이다. 실제 P17 수정 주소는 `/partners/profile/me/lesson/{id}/`이며 화면 입력 구성은 P18과 대응한다. [L3-01](#s89-p18) · [L3-04](#s89-edit)

캡처: [폼 상단](prompie-supplement-20261215/p2-04-lesson-add-form-top.jpg) · [가격 행 ＋ 후 2행](prompie-supplement-20261215/p2-05-lesson-add-price-rows.jpg)

<a id="s83"></a>
### 8-3. 레슨 비용 화면의 인라인 커리큘럼 폼 — 확인

`/partners/profile/me/lesson-price/` 의 서비스 구역(보컬 레슨·랩 레슨)마다 '새 커리큘럼 추가 ⊕'(`a.curriculum-add`, href 없음)가 있다. 누르면 **같은 화면에 인라인 폼**이 열린다(URL·네트워크 변화 없음).

| 항목 | 인라인 폼(P19.4) | 등록 폼(P18) |
| --- | --- | --- |
| 진입 | 레슨 비용 ⊕ | 레슨 소개 '커리큘럼 추가하기' |
| 필드 | 커리큘럼 타이틀 · 1회당 수업시간(기본 60분) · 1회당 레슨비용 | 제목·기본 정보 5개·모집 형태·가격 행·설명·단계 |
| 제목 한도 | **10자** `input.curriculum-title` | **20자** `title` |
| 저장 | ajax POST `/api/partners/profile/me/{service_code}/curriculums/` HTTP 200 (본문 키는 2차 정적 분석) [L3-02](#s89-inline) | form POST(같은 URL) |
| 빈 값 메시지 | "커리큘럼 제목을 입력해주세요." · "시간을 입력해주세요" · "1회당 레슨비용을 입력 해주세요" | HTML required |
| 닫기 | [취소] `.curriculum-cancel` → 폼 닫힘(확인) | '< 뒤로' |

기존 커리큘럼의 가격 행(P19.1, `lesson_price.js`): 추가 `.price-add` · 수정 `.price-modify` · 저장 `.price-submit` · 삭제 `.price-delete` → DELETE `/api/partners/profile/me/lesson/` · 커리큘럼 삭제 `.delete-btn` 확인 "[…] 레슨을 삭제 하시겠습니까?". 제약: **행 10개 초과 차단**("가격은 커리큘럼당 10개 이상 저장 할 수 없습니다.") · **1행 이하 삭제 차단**("커리큘럼 가격은 최소 하나 이상 작성해야 합니다."). 참고 사항: textarea 500자, POST `/api/partners/profile/me/price-note/`.

식별: 서비스 `data-service-code` → 커리큘럼 `data-curriculum-key` → 가격 행 `data-lesson-key`. 3차는 실제 수정 링크로 시험 항목을 식별했다. 두 data 속성의 실제 값과 수정 id의 대응은 미확인이다.

캡처: [⊕ 위치](prompie-supplement-20261215/p2-01-lesson-price-add-btn.jpg) · [인라인 폼](prompie-supplement-20261215/p2-02-inline-curriculum-form.jpg) · [취소 후](prompie-supplement-20261215/p2-03-inline-cancelled.jpg)

**관계(확인/추정):** 전문가 프로필 1 → 제공 서비스 service_code 1~10 → 서비스 소개 텍스트 1 + 커리큘럼 n(`curriculum_key`) → 가격 행 1~10(`lesson_key`: 시간·금액). 보컬 인라인 생성은 두 관리 화면과 로그인 내 프로필에서 조회 확인했다. 후속 상세 폼의 성공 후 연결은 [8-10](#s810)에서 확인했다.

<a id="s84"></a>
### 8-4. 제공 레슨 분야 선택값 ↔ 공개 분류 — 확인 137/137

`/partners/profile/me/services/`: '현재 서비스' 칩(#보컬 레슨 × · #랩 레슨 ×) + 카테고리 select + 서비스 선택 목록. select를 바꾸면 **GET `/partners/service/레슨/{data-code}/`** (JSON 배열 `name, code, type=service`)로 하위 목록을 불러온다. 6개 상위를 모두 조회했다.

| select 표시값 | data-code | 하위 수 | 공개 분류와 비교 |
| --- | --- | --- | --- |
| 외국어 | 외국어 | 37 | 일치 |
| 스포츠·댄스 | 스포츠-댄스 | 16 | 일치 |
| 음악 | 음악 | 36 | 일치 |
| 예술·요리 | 예술-요리 | 19 | 일치 |
| 실무교육 | 실무교육 | 11 | 일치 |
| 교과목 | 교과목-전공 | 18 | 일치(공개 표기 '교과목·전공') |

- 이름·code 137개 모두 5장 대응표와 같다. **표시값으로 요청하면 빈 배열**이 오므로 반드시 data-code를 쓴다.
- 하위 code = 이름의 공백·'·'·'/'를 '-'로 바꾼 값. 예외 1건: '일대일 러시아어 회화 과외' → `일대일-러시아어회화-과외`.

<a id="s85"></a>
### 8-5. 제공 레슨 분야 변경 규칙 — 확인(정적 JS) / 미확인(서버)

- (3차 정정, 8-11) 칩 ×·하위 체크는 화면만 바뀌고 하단 **[저장하기]**를 눌러야 저장된다. 2차의 "즉시 form submit"은 정적 분석 오독.
- 선택 수 **1~10개**: 10개 초과 시 alert(…10개 이상의 서비스를 선택…), 0개 시 "최소한 한 개 이상의 서비스를 선택하셔야 합니다."
- 기존 '1~9개' 정적 보고는 `beforeService.length > 9` 조건을 잘못 읽은 것으로 보인다(추가 직전 9개 초과 차단 = 최대 10).

<a id="s86"></a>
### 8-6. 실행 확인 필요 (승인 후 진행)



| ID | 항목 | 방법 | 상태 |
| --- | --- | --- | --- |
| X01 | 신규 커리큘럼 저장(P18·P19.4 각각) | P18 상세 정상 생성과 P17 수강목적 공란 경고·복구 뒤 제목 수정, P16 도착 및 세 화면 조회. | 실행 확인. 두 설명란 각각의 서버 필수 여부·성공 응답 상태 코드는 미확인. |
| X02 | 가격 행 수정·삭제·중복 시간 | 같은 시간 2행 저장 시 서버 거부 여부, 10행 저장, 마지막 행 삭제. | 외부 저장·삭제 |
| X03 ✅ | 제공 레슨 분야 추가·해제 (완료 8-11) | [저장하기]로 저장됨 확인. 11개째·0개 거부는 정적 JS. | 외부 저장 |
| X04 | 커리큘럼 삭제 | P16 시험 카드 삭제 확인 → P16·P19·로그인 내 프로필 재조회. | 이번 상세 시험 항목도 삭제와 세 화면 부재 확인. 삭제 요청 메타데이터는 미확인. |
| X05 | 서버 검증 | 필수 공란·글자 수 초과·비숫자 금액 직접 전송 시 응답. | 외부 저장 |

<a id="s87"></a>
### 8-7. 2차 보완 수치

| 항목 | 12/14 | 12/15 |
| --- | --- | --- |
| 페이지 | 30 | 31 |
| 전이 | 48 | 56 |
| 요소 미확인 전이 | 37 | 24 |
| 탭 미기록 전이 | 37 | 24 |
| 필드 | 38 | 55 |
| 필수 미확인 필드 | 33 | 27 |
| URL 없는 근거 | 43 | 0 |
| 등록 폼 ↔ 공개 분류 대조 | 음악 1개 분기 | 6개 분기 137/137 |

남은 요소·탭 미확인 전이는 대부분 이번에 다시 열지 않은 기본 정보·이력·FAQ·링크 화면이다(신규 커리큘럼·레슨 비용·제공 분야 경로는 모두 채움).

<a id="s88u"></a>
### 8-8. 미확인 전체 목록

아직 모르는 것을 한곳에 모았다. 화면 미방문 1개 · 저장·삭제 실행 필요 2개 · 필드 39개 · 이동 경로 25개. "필요 조건"이 **읽기만**인 항목은 승인 없이 다시 열어 확인할 수 있고, **저장·삭제 승인 필요**·**신규 계정 필요**는 사용자 승인이나 준비가 있어야 한다.

**① 들어가 보지 못한 화면 (1)**

| 페이지 | 화면 | 못 본 이유 | 확인 방법 | 필요 조건 |
| --- | --- | --- | --- | --- |
| PROMPIE-P02 | 로그인 화면 후보 | 로그인 화면 미방문 — 처음부터 로그인된 상태로 작업 | 로그아웃 상태(또는 시크릿 창)에서 프람피 로그인 화면을 열어 URL·입력 칸만 기록 | 읽기만 — 로그인 정보 입력은 사용자가 직접 |

**② 저장·삭제를 해 봐야 아는 것 (2)** — 자세한 내용은 실행 확인 필요 표(완료 항목 제외)

| ID | 항목 | 필요 조건 |
| --- | --- | --- |
| X02 | 가격 행 수정·삭제·중복 시간 | 저장·삭제 승인 필요 |
| X05 | 서버 검증 | 저장·삭제 승인 필요 |

**③ 필수 여부·제약이 미확인인 필드 (39)** — 저장 시도 필요(서버 검증) 39

| 필드 | 항목 | 화면 | 모르는 것 | 확인 방법 | 필요 조건 |
| --- | --- | --- | --- | --- | --- |
| PROMPIE-P06-F01 | 프로필 제목 | PROMPIE-P06 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P07-F01 | 전문가 활동명 | PROMPIE-P07 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P08-F01 | 주소 | PROMPIE-P08 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P09-F01 | 제안 가격정보 공개 | PROMPIE-P09 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P10-F01 | 연령대 공개 | PROMPIE-P10 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P11-F01 | 프로필 사진 | PROMPIE-P11 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P12-F01 | 진행 방식 | PROMPIE-P12 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P12-F02 | 이동 거리 | PROMPIE-P12 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P12-F03 | 활동 지역 | PROMPIE-P12 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P14.1-F02 | 시작 연월 | PROMPIE-P14.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P14.1-F03 | 종료 연월 | PROMPIE-P14.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P14.1-F04 | 종료일 없음 | PROMPIE-P14.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P14.1-F05 | 경력 상세설명 | PROMPIE-P14.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F01 | 커리큘럼 제목 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F02 | 수강 목적 | PROMPIE-P17 | 확인(공란 차단) / 미확인(서버 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F03 | 수강생 수준 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F04 | 레슨 장소 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F05 | 기간·횟수 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F06 | 모집 형태 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F07 | 1회당 수업시간 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F08 | 1회당 비용 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F09 | 레슨 설명 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F10 | 단계별 제목 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P17-F11 | 단계별 설명 | PROMPIE-P17 | 필수 여부 · 확인(입력란) / 미확인(개별 제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P20-F02 | FAQ 답변 | PROMPIE-P20 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P21-F01 | 포트폴리오 영상 링크 등 | PROMPIE-P21 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P22-F01 | 외부 링크·리뷰 요청 | PROMPIE-P22 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F01 | 제목 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F02 | 수강목적 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F03 | 수강생 수준 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F04 | 레슨 장소 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F05 | 기간/횟수 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F06 | 모집 형태 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F08 | 비용(가격 행) | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F09 | 가격 행 목록 | PROMPIE-P18 | 확인(재현·캡처) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F11 | 레슨 계획 단계 제목 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F12 | 레슨 계획 단계 설명 | PROMPIE-P18 | 확인(DOM·입력 사례) / 미확인(서버 개별 필수) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P18-F13 | 레슨 계획 단계 목록 | PROMPIE-P18 | 확인(DOM·정적 JS) / 미확인(서버 집행) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |
| PROMPIE-P19.4-F03 | 1회당 레슨비용 | PROMPIE-P19.4 | 확인(시험값 저장) / 미확인(서버 경계) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |

**④ 누를 요소·탭·결과가 미기록인 이동 경로 (25)** — 화면 미방문 3 · 신규 계정 필요(최초 전문가 등록 흐름) 1 · 읽기만으로 확인 가능(다시 열어 클릭) 16 · 저장·전환 승인 필요 5

| 전이 | 경로 | 동작 | 빠진 것 | 필요 조건 |
| --- | --- | --- | --- | --- |
| PROMPIE-T001 | PROMPIE-P01 → PROMPIE-P02 | 세션 없음 또는 만료에서 로그인 | 누를 요소·탭·결과 | 화면 미방문 |
| PROMPIE-T002 | PROMPIE-P02 → PROMPIE-P04 | 로그인 후 전문가 관리 복귀 | 누를 요소·탭·결과 | 화면 미방문 |
| PROMPIE-T003 | PROMPIE-P02 → PROMPIE-P03 | 신규 전문가 등록·준비 진입 | 누를 요소·탭·결과 | 화면 미방문 |
| PROMPIE-T004 | PROMPIE-P03 → PROMPIE-P04 | 준비 완료 후 전문가 관리 접근 | 누를 요소·탭·결과 | 신규 계정 필요(최초 전문가 등록 흐름) |
| PROMPIE-T006 | PROMPIE-P05 → PROMPIE-P06 | 제목 수정 선택 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T007 | PROMPIE-P06 → PROMPIE-P05 | 확인 후 기본 정보 목록에서 제목 표시 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T008 | PROMPIE-P05 → PROMPIE-P07 | 활동명 수정 진입 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T009 | PROMPIE-P05 → PROMPIE-P08 | 주소 수정 진입 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T010 | PROMPIE-P05 → PROMPIE-P09 | 제안 가격정보 공개 설정 진입 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T011 | PROMPIE-P05 → PROMPIE-P10 | 연령대 공개 설정 진입 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T012 | PROMPIE-P05 → PROMPIE-P11 | 사진 수정 진입 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T013 | PROMPIE-P04 → PROMPIE-P12 | 위치 및 이동 관리 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T015 | PROMPIE-P04 → PROMPIE-P14 | 이력 관리 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T016 | PROMPIE-P14 → PROMPIE-P14.1 | 경력 혹은 레슨지도 경험 추가 양식 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T019 | PROMPIE-P15.1 → PROMPIE-P15 | 분야 선택·해제 저장 뒤 같은 목록 재조회 | 결과 | 저장·전환 승인 필요 |
| PROMPIE-T023 | PROMPIE-P04 → PROMPIE-P19 | 레슨 비용 목록 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T032 | PROMPIE-P04 → PROMPIE-P20 | FAQ 관리 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T033 | PROMPIE-P20 → PROMPIE-P20 | 기존 답변 한 건을 같은 값으로 문항별 저장 | 누를 요소·탭 | 저장·전환 승인 필요 |
| PROMPIE-T034 | PROMPIE-P20 → PROMPIE-P20 | FAQ 답변 삭제하기로 제거 | 누를 요소·탭 | 저장·전환 승인 필요 |
| PROMPIE-T035 | PROMPIE-P04 → PROMPIE-P21 | 포트폴리오 표시 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T036 | PROMPIE-P04 → PROMPIE-P22 | 링크 및 리뷰 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T037 | PROMPIE-P04 → PROMPIE-P23 | 내 프로필 보기에서 공개 화면 확인 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| PROMPIE-T038 | PROMPIE-P06 → PROMPIE-P23 | 제목 저장 뒤 공개 화면에서 대조 | 누를 요소·탭 | 저장·전환 승인 필요 |
| PROMPIE-T040 | PROMPIE-P20 → PROMPIE-P23 | FAQ 답변 저장 뒤 공개 화면 재조회 | 누를 요소·탭 | 저장·전환 승인 필요 |
| PROMPIE-T045 | PROMPIE-P01.1 → PROMPIE-P04 | 사이드 메뉴의 내 프로필 수정 선택 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |

<a id="s89"></a>
### 8-9. 3차 초기 실측 — 보컬 레슨 X01·X04 (2026-12-15)

상세 저장과 수정의 후속 성공 결과는 [8-10](#s810)에서 확인할 수 있다.

이미 로그인된 기존 전문가 계정에서 시험했다. 시작 시 기존 보컬 커리큘럼 두 개를 수정 링크로 식별했다. **(정정, 8-11) 이 두 개는 운영 항목이 아니라 Claude가 같은 시각 만든 시험 커리큘럼 테스트2·테스트3이었고 15:40에 삭제했다. 운영 커리큘럼은 0개다.** 이번에 생성된 시험 항목은 인라인 1건이며, 삭제 후 기존 두 항목이 유지됐다.

| 범위 | 실행 | 결과 | 요청 | 원복·재조회 | 근거 |
| --- | --- | --- | --- | --- | --- |
| X01 · P18 | 지정 값으로 저장 버튼 2회 | 같은 URL · ‘레슨 입력이 잘못되었습니다. 다시 한번 확인 후 입력해주세요.’ | POST `/partners/profile/me/service-intro/{service_code}/lesson/add/` · HTTP 200 두 번 | 각 시도 후 기존 링크 두 개. 설명란을 채우는 재시도는 연결 종료로 제출 전 중단. | [L3-01](#s89-p18) |
| X01 · P19.4 | 보컬 구역 ⊕ → 테스트 · 60분 · 10,000원 저장 | ‘저장 되었습니다.’ 및 같은 P19 주소에서 새 카드 | POST `/api/partners/profile/me/{service_code}/curriculums/` · HTTP 200 | 레슨 소개, 레슨 비용, 로그인 내 프로필에서 시험 항목 확인. | [L3-02](#s89-inline) · [L3-03](#s89-read) · [L3-06](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg) |
| X01 · P17 | 새 항목 수정 화면 → 제목만 테스트2 → 저장 | ‘이 입력란을 작성하세요.’ 브라우저 경고 | 전송 메타데이터 관측 없음 | 레슨 소개 재조회에서 원래 시험 제목 유지. | [L3-04](#s89-edit) |
| X04 · P16 | 시험 카드 삭제하기 → ‘[테스트] 레슨을 삭제 하시겠습니까?’ → 확인 | 시험 카드와 수정 링크 제거 | 요청 메서드·경로·상태 미확인 | 세 화면에서 부재와 기존 두 항목 유지 확인. | [L3-05](#s89-delete) |

<a id="s89-p18"></a>
**상세 신규 폼 P18**

제목·수강목적·수준·장소·기간·단계 제목에 시험값을 넣고, 개인레슨·60분·10,000원을 입력했다. 레슨 설명과 단계 설명을 비워 저장한 사례 두 번에서 같은 일반 오류가 나왔다. 첫 요청에서 관측한 본문 키는 `title` · `purpose` · `level` · `location` · `period` · `type` · `price-TOTAL_FORMS` · `price-0-time` · `price-0-price` · `step-TOTAL_FORMS` · `step-0-title` · `step-0-text` · `description`이다. 오류 원인과 성공 저장 조건은 미확인이다.

<a id="s89-inline"></a>
**인라인 P19.4**

실제 보컬 저장 요청은 서비스 코드가 들어간 경로였다. P19 URL을 유지한 채 저장 확인을 받은 후, 시험 카드에 60분과 10,000원이 표시됐다. 본문 키는 2차 정적 분석 자료에 한정한다. [레슨 소개 시험 카드 캡처](prompie-supplement-20261215/p2-07-inline-created-curriculum-card.jpg)

<a id="s89-read"></a>
**세 화면 대조**

| 화면 | 관측 URL | 생성 후 | 삭제 후 |
| --- | --- | --- | --- |
| 레슨 소개 P16 | `/partners/profile/me/service-intro/?service_code={service_code}` | 새 수정 링크와 카드, 60분·10,000원 | 시험 링크·카드 부재, 기존 링크 2개 |
| 레슨 비용 P19 | `/partners/profile/me/lesson-price/` | 보컬 카드 2→3, 시험 제목·시간·비용 | 3→2, 시험 카드 부재 |
| 내 프로필 보기 P04 | `/partners/profile/me/` | 로그인 상태의 레슨 소개에 시험 커리큘럼 표시 | 재조회에서 시험 항목 부재, 기존 2개 유지 |

<a id="s89-edit"></a>
**신규 P18과 수정 P17의 관계**

상세 신규 URL은 `/partners/profile/me/service-intro/{service_code}/lesson/add/`, 수정은 `/partners/profile/me/lesson/{id}/`였다. 제목·수강목적·수준·장소·기간·모집 형태·가격 행·설명·단계 입력은 두 화면에서 대응했다. 인라인으로 생성한 항목은 제목과 가격이 채워졌고, 상세 기본정보와 단계는 비어 있었다. 제목만 수정해 저장하자 브라우저 필수 경고가 표시됐다. 차단 필드의 정확한 이름과 성공 조건은 미확인이다.

<a id="s89-delete"></a>
**행동 대상 식별 규칙**

1. 서비스 구역과 카드 제목을 확인하고, 생성 전에는 없던 수정 링크의 가린 식별자로 시험 카드를 특정한다.
2. 같은 카드의 수정하기·삭제하기 위치와 라벨을 대조한다. 삭제 확인창에서도 시험 제목을 확인한다.
3. 승인된 시험 항목만 삭제한 뒤 레슨 소개·레슨 비용·로그인 내 프로필을 다시 읽어 기존 항목 보존과 시험 항목 부재를 각각 확인한다.

data-curriculum-key와 data-lesson-key의 이름은 2차 자료에서 확인했다. 이들의 값과 수정 링크 식별자의 관계, 실제 삭제 요청, 비로그인 공개 URL은 3차 미확인이다.

**프람피 입력 허용 범위와 찾아you 입력 제안**

| 항목 | 프람피 관측 | 찾아you 제안(팀 논의용) |
| --- | --- | --- |
| 커리큘럼 제목 | 인라인 10자, 상세 20자(정적 DOM). 인라인의 시험 제목은 실제 저장. | 공통 모델의 제목을 보존하고 선택한 경로의 길이 한도를 전송 전에 검사. |
| 1회 시간·금액 | 인라인 60분·10,000원 1행 저장 확인. 허용 경계 미확인. | 시간은 분, 금액은 원 단위로 각각 관리. |


<a id="s810"></a>
### 8-10. 상세 등록·수정 후속 실측 (2026-12-15)

같은 보컬 분야에서 상세 폼으로 시험 항목 하나를 만들었다. 생성 전후의 새 수정 링크로 대상을 식별했고, 수정 후에도 같은 링크를 유지했다. 기존 항목과 구분하기 위해 수정 제목은 테스트수정으로 정했다.

<a id="s810-create"></a>
**상세 폼 P18 저장 성공**

이전 시험의 제목·수강목적·수준·장소·기간·단계 제목(테스트), 개인레슨, 60분, 10,000원을 유지했다. 레슨 설명에는 “검증용 레슨 설명입니다. 보컬 기초 발성과 호흡을 연습하는 시험 항목입니다.”, 단계 설명에는 “검증용 단계 설명입니다. 호흡과 발성 상태를 확인하고 짧은 구절을 연습합니다.”를 넣었다. 저장을 누르자 P16 보컬 레슨 소개 `/partners/profile/me/service-intro/?service_code=보컬-레슨`로 이동했고, 기존 수정 링크 두 개에 시험 링크 한 개가 추가됐다. 새 카드와 수정 폼에서 설명·단계 설명을 다시 확인했다. 앞선 실패와 비교해 두 설명을 함께 바꿨으므로, 각각의 필수 여부나 앞선 오류의 특정 원인은 이 결과만으로 판단할 수 없다.

<a id="s810-required"></a>
**수강목적 필수 경고**

P17에서 시험 제목을 바꾼 상태로 수강목적 `id_purpose`만 비웠다. 다른 기본 정보와 가격·레슨 설명·단계 입력은 유지했다. 저장하기에서 브라우저가 “이 입력란을 작성하세요.”를 표시했고 같은 수정 화면에 머물렀다. 수강목적의 공란 차단을 확인했다.

<a id="s810-edit"></a>
**수정 저장 성공**

수강목적을 원래 시험값으로 복구하고 제목을 테스트수정으로 저장하자 P16으로 돌아왔다. 이전과 동일한 수정 링크의 카드 제목이 바뀌었고 레슨 비용과 로그인 내 프로필에도 새 제목이 표시됐다.

<a id="s810-delete"></a>
**시험 항목 삭제 및 세 화면 재조회**

새 수정 링크에 연결된 시험 카드의 삭제하기를 눌렀다. 확인창에서 “[테스트수정] 레슨을 삭제 하시겠습니까?”를 대조한 뒤 확인했다.

| 화면 | 재조회 주소 | 관측 결과 | 근거 |
| --- | --- | --- | --- |
| 레슨 소개 P16 | `/partners/profile/me/service-intro/?service_code=보컬-레슨` | 새로고침 뒤 시험 수정 링크·카드 0개, 기존 링크 2개 | [L4-04](#s810-delete) |
| 레슨 비용 P19 | `/partners/profile/me/lesson-price/` | 보컬 시험 카드 0개, 기존 카드 2개 | [L4-04](#s810-delete) |
| 로그인 내 프로필 P04 | `/partners/profile/me/` | 레슨 소개의 시험 커리큘럼 0개, 기존 항목 2개 | [L4-04](#s810-delete) |

본문 원문이나 개인 식별값 없이 UI와 URL의 전후 상태로 판정했다. 이번 정상 저장·수정 및 삭제 요청의 상태 코드는 관측하지 못했다.

| 실행 | 결과 | 요청 | 원복·재조회 |
| --- | --- | --- | --- |
| P18 상세 저장 | P16 도착, 시험 카드 및 수정 링크 생성 | 성공 요청 상태 코드 미확인 | 해당 시험 항목만 최종 삭제 |
| P17 수강목적 공란 저장 | 브라우저 필수 경고 · P17 유지 | 네트워크 요청 미확인 | 수강목적을 원래 시험값으로 복구 |
| P17 제목 수정 저장 | P16 도착, 기존 시험 링크의 제목 수정 | 성공 요청 상태 코드 미확인 | 세 화면에 변경 제목 확인 |
| P16 시험 항목 삭제 | 확인 후 시험 항목 제거 | 메서드·경로·상태 미확인 | 세 화면에서 시험 항목 부재, 기존 두 항목 유지 |

<a id="s811"></a>
### 8-11. 3차 보완 실행 — 8-9·8-10에 없는 결과 (2026-12-15 12:30~15:45)

8-9·8-10(Codex)과 같은 시간대에 별도 시험 커리큘럼으로 진행했다. 겹치는 결과(상세 저장 거부·성공, 인라인 생성, 세 화면 대조, 삭제 확인창 문구)는 위 절을 따르고, 여기에는 새 결과만 적는다.

| 범위 | 실행 | 결과 | 요청 | 원복·재조회 |
| --- | --- | --- | --- | --- |
| P18 레슨 설명 | 단계 설명만 채우고 재시도 → 레슨 설명까지 채우고 저장 | 단계 설명만으로는 같은 거부, 레슨 설명을 채우자 성공 → **레슨 설명은 서버 필수**(화면엔 required 없음) | form POST | — |
| P17 수정 폼 | 카드 [수정하기] → 필드 비교 | 탭 제목 "서비스 레슨 등록". 신규와 같은 필드에 값이 채워짐. **레슨 설명만 required·최대 11,000자**(신규는 required 없음·10,000) | — | — |
| 식별 키 | 수정 링크·레슨 비용·삭제 버튼 비교 | 수정 링크 `{id}` = 레슨 비용 `data-curriculum-key` = 삭제 `data-lesson-key`(7자 영숫자), 수정 후에도 유지 | — | — |
| X02 최소 행 | 레슨 비용 [수정] → 1행에서 ⊖ | "커리큘럼 가격은 최소 하나 이상 작성해야 합니다." | 없음 | — |
| X02 중복 시간 | ⊕로 60분 2행(10,000/20,000) → [저장] | **"저장 되었습니다." — 같은 시간 중복 허용** | 가격 저장(ajax) | 커리큘럼 삭제로 함께 제거 |
| 인라인 카드 | 인라인으로 만든 항목을 레슨 소개에서 확인 | 카드에 비용만 있고 기본 정보 비어 있음, 커리큘럼 "등록된 레슨이 없습니다." | `POST /api/partners/profile/me/{service_code}/curriculums/` body `curriculum_title, price_time, price_price` → 200 | — |
| X04 삭제 요청 | 레슨 비용 삭제 / 레슨 소개 삭제하기 | 둘 다 브라우저 기본 confirm "[{제목}] 레슨을 삭제 하시겠습니까?" | **`DELETE /api/partners/profile/me/lesson/{id}/` → 204** (두 경로 동일) | 세 화면 '테스트' 0건. 내 프로필은 "다른 사용자에게 보이지 않는 샘플입니다" 샘플로 복귀 |
| X03 제공 분야 | 음악 > 기타 레슨 체크 | 칩만 추가, **새로고침하면 사라짐** | 없음 | — |
| X03 제공 분야 | 체크 후 하단 [저장하기] | 저장됨(칩 맨 앞 "기타 레슨") | form POST | 칩 × → [저장하기] → 보컬·랩 2개 확인 |

사고 1건: 레슨 소개의 삭제 확인창이 브라우저 기본 confirm이라 도구가 멈춰 시험 커리큘럼 테스트2·테스트3이 약 3시간 남았다(이 시간에 Codex가 8-9·8-10을 기록하면서 이 둘을 "기존 항목"으로 봄). 15:40에 확인창 문구에 해당 시험 제목이 있을 때만 확인하도록 처리해 삭제했고, 세 화면 재조회로 원복을 확인했다.

**행동 대상 식별 규칙 보완**: 8-9의 규칙에 더해 ① 시험 항목은 생성 전 키 목록과 비교해 새로 생긴 키로만 특정하고(이번처럼 다른 시험 항목이 섞일 수 있음), ② 브라우저 confirm 문구의 `[{제목}]`이 대상 제목과 같을 때만 확인한다.

**입력 허용 범위 vs 찾아you 제안 (추가)**

| 항목 | 프람피 관측 | 찾아you 제안 |
| --- | --- | --- |
| 레슨 설명 | 신규 폼 화면엔 필수 표시 없음, 서버는 빈 값 거부 / 수정 폼은 required·11,000자 | 필수, 10,000자 이하 |
| 가격 행 시간 | 같은 시간 중복 저장됨 | 시간 중복 금지 |
| 인라인 생성 | 제목·시간·금액만으로 생성되어 기본 정보 빈 채로 노출 | 대행은 상세 폼으로만 생성 |
| 제공 분야 | 체크만으로 저장 안 됨 | 대행 시 [저장하기] 후 재조회 |

미실행: 레슨 비용 화면 10행 저장, 금액 비숫자 입력의 서버 응답.
