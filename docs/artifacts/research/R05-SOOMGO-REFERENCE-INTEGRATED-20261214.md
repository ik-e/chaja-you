# 숨고 플랫폼 레퍼런스 — R05 통합 검토본

**상태 — 2차 보완(2026-12-15) 반영 · 기존 팀 근거와 공개 분류 조회 대조 · 로그인 화면 클릭·URL 실측 추가 · 개인정보 가림 전후 캡처 추가**

[JSON 원본](R05-SOOMGO-REFERENCE-INTEGRATED-20261214.json) · [R05 클릭 흐름과 캡처](R05-SOOMGO-CLICK-FLOW-20261214.md) · [R01 공통 형식](https://github.com/ik-e/chaja-you/blob/6e6850565e62aeb4ab2884379759c85be9ab7571/docs/artifacts/research/R01-KMONG-PLATFORM-REFERENCE-20261214.md)

이번 검토에서 공고에 가장 가까운 범위는 고수 프로필과 제공 서비스 연결이다. 공식 안내에서 제공 서비스 연결은 요청서 수신 대상을 정하는 작업이다. 신규 제공 서비스의 등록 UI는 /profile/services의 추가 팝업이지만 독립 레슨 상품이나 생성 후 새 ID의 근거는 없다. 마켓 상품·스마트견적·받은 요청의 견적 발송은 별도 자원이다.

## 적용 원칙

- 전이의 목적, 출발 화면, 계정 상태, 대상과 누를 요소를 함께 확인한다. 페이지 이름과 실제 URL, UI 라벨과 DOM/전송 키를 구별한다.
- 로그인 후 클릭 실측은 S09–S14에 기록했다. 그 이전 단계의 이미지 쌍은 기존 R05 가림 영상에서 발췌했다.
- live는 이번 로그인 화면의 클릭·결과 확인, team은 기존 팀 근거, partial은 화면·조건·결과 중 일부만 확인, unknown은 미확인이다. 공개 분류 응답의 조회 범위는 별도로 표시했다.
- 사용자의 등록 준비, 기존 자원의 읽기, 저장·삭제 같은 쓰기는 각각 별도 근거로 판정한다. 실제 쓰기의 이번 재현은 미실행이다.

## 2차 보완 요약 (2026-12-15) — R01 피드백 반영

| 요청 | 반영 위치 | 판정 |
| --- | --- | --- |
| 고수 프로필 공통 정보 vs 서비스별 정보와 식별 방법 | [8-3](#s83) · [8-1](#s81) | 확인 |
| 서비스별 질문지(우선) — 문항·선택지·코드, 진입·닫기·저장 규칙 | [8-2](#s82) | 확인(저장 결과는 X01) |
| 제공 서비스 추가·수정·삭제의 전이와 결과 확인 | [8-1](#s81) · [8-5](#s85) · 전이 T025·T101~T104 | 확인(열기·닫기) / 미확인(저장·삭제, X02) |
| 레슨 카테고리 전체와 실제 선택값·식별값 | [8-6](#s86) · [8-5](#s85) | 확인(306 서비스, 서비스 id 키) |
| 프로필·상세 설명·경력·학력·활동 지역 폼과 제약 | [8-4](#s84) | 확인(DOM) / 미확인(서버 검증) |
| 실행이 필요한 항목 분리 | [8-8](#s88) | X01~X07 |

아직 모르는 것 전부: [8-12 미확인 전체 목록](#s811) · 승인 실행 결과: [8-10](#s810r)·[8-11](#s812r)

판정 기준: **확인**(이번 로그인 화면 DOM·UI 실측) · **보고**(기존 팀 자료) · **추정**(근거에서 유도, 미실행) · **미확인**(실행 확인 필요). 저장·등록·삭제·고객 전환은 하지 않았다.


## 0. 필수 등록 준비 (SOOMGO-READY-01)

아래 도식은 작업 선행 조건이다. 실제 플랫폼 전이는 1절과 2절에서 확인한다.

~~~mermaid
flowchart TD
  A["작업 요청"] --> B{"로그인 확인?"}
  B -->|"아니오 또는 미확인"| C["사용자가 로그인"]
  B -->|"확인"| D{"관리 접근과 대상 확인?"}
  D -->|"미완료 또는 미확인"| E["고수 전환·본인인증·조건부 서류는 사용자 수행"]
  D -->|"확인"| F["고수 프로필 및 제공 서비스 열람"]
~~~

| 준비 조건 | 확인 기준 | 담당 | 비고 | 근거 |
| --- | --- | --- | --- | --- |
| 로그인 완료 | 본인 계정 관리 화면 또는 권한 표시를 확인 | 사용자 직접 로그인 | 신규·만료 흐름 미확인 | R5 · R01 |
| 고수 전환·본인인증 | 고수 모드·관리 접근 및 본인인증 완료 표시를 각각 확인 | 사용자 직접 등록·인증 | 필수인증 서비스는 서류 승인과 대표 지정 분기가 있음. 최초 동작과 전체 서비스별 인증 집행은 미확인 | PREP · R01 · R5 |
| 대상·등록물 상태 식별 | 고수 프로필·대표 여부 및 동일 제공 서비스 연결을 대조 | 사용자 준비 확인, 관리 화면은 읽기만 | 준비 상태의 변경과 쓰기 실행은 이 작업에서 검증하지 않음 | R01 · R5 · GUIDE |

## 1. 전이도

실선은 확인(live) 또는 팀 자료(team)로 관측된 전이, 점선은 일부 확인(partial) 또는 미확인(unknown)이다. 같은 URL에서 열리는 창·대화상자는 노드에 URL을 적지 않았다(2장 표의 URL 판정 참고).

### 직접 확인한 전이 (live 28개)

~~~mermaid
flowchart LR
  N1["SOOMGO-P01 대표 홈<br/>/"]
  N2["SOOMGO-P06 고수 프로필<br/>/profile"]
  N3["SOOMGO-P06.1 내 소개 편집"]
  N4["SOOMGO-P06.2 서비스 상세 설명"]
  N5["SOOMGO-P06.3 경력<br/>/profile/career"]
  N6["SOOMGO-P07 제공 서비스 관리<br/>/profile/services"]
  N7["SOOMGO-P07.1 서비스 추가"]
  N8["SOOMGO-P08 서비스별 질문지(세부 항목)"]
  N9["SOOMGO-P08.1 질문지 나가기 확인"]
  N10["SOOMGO-P06.7 학력<br/>/profile/education"]
  N11["SOOMGO-P06.7.1 학력 추가 모달"]
  N12["SOOMGO-P06.3.1 경력 추가 모달"]
  N13["SOOMGO-P06.4.1 활동 가능 범위 모달"]
  N14["SOOMGO-P13 공개 카테고리<br/>/categories/{category1Slug}"]
  N15["SOOMGO-P12 고객 요청서 진입<br/>/hire/{serviceSlug}"]
  N16["SOOMGO-P05.1 받은 요청<br/>/requests/received"]
  N1 -->|"T010 R"| N2
  N2 -->|"T011 U"| N3
  N3 -->|"T012 U"| N2
  N2 -->|"T013 U"| N4
  N4 -->|"T014 U"| N2
  N2 -->|"T015 U"| N5
  N2 -->|"T019 R"| N6
  N6 -->|"T021 C/D"| N7
  N6 -->|"T024 D"| N6
  N6 -->|"T025 C/U"| N8
  N8 -->|"T026 C/U"| N6
  N3 -->|"T031 U"| N2
  N7 -->|"T032 C/D"| N6
  N8 -->|"T101 U"| N6
  N8 -->|"T102 U"| N9
  N9 -->|"T103 U"| N6
  N2 -->|"T105 공통"| N10
  N10 -->|"T106 C"| N11
  N5 -->|"T107 C"| N12
  N2 -->|"T108 U"| N13
  N12 -->|"T110 C"| N5
  N14 -->|"T111 R"| N15
  N15 -->|"T112 공통"| N16
  N6 -->|"T113 D"| N6
  N6 -->|"T114 D"| N6
  N13 -->|"T115 U"| N2
  N7 -->|"T116 C"| N6
  N5 -->|"T117 C/U/D"| N2
~~~

### 팀 자료·일부 확인·미확인 전이 (21개)

~~~mermaid
flowchart LR
  N1["SOOMGO-P01 대표 홈<br/>/"]
  N2["SOOMGO-P01.1 고수 계정 메뉴"]
  N3["SOOMGO-P03 고객 모드 홈<br/>/"]
  N4["SOOMGO-P03.1 고객 계정 메뉴"]
  N5["SOOMGO-P02 로그인 화면 후보"]
  N6["SOOMGO-P06 고수 프로필<br/>/profile"]
  N7["SOOMGO-P04 최초 고수 준비 화면 후보"]
  N8["SOOMGO-P05 고수 요청·견적 홈<br/>/"]
  N9["SOOMGO-P06.4 활동 지역·범위"]
  N10["SOOMGO-P06.5 포트폴리오"]
  N11["SOOMGO-P06.6 기타 프로필 구역"]
  N12["SOOMGO-P09 공개 프로필<br/>/profile/users/{userId}?from=my_info_preview"]
  N13["SOOMGO-P07.1.1 검색·선택 상태"]
  N14["SOOMGO-P07.1.2 대표 서비스 해제 차단 안내"]
  N15["SOOMGO-P07 제공 서비스 관리<br/>/profile/services"]
  N16["SOOMGO-P07.1 서비스 추가"]
  N17["SOOMGO-P08.1 질문지 나가기 확인"]
  N18["SOOMGO-P08 서비스별 질문지(세부 항목)"]
  N19["SOOMGO-P06.7.1 학력 추가 모달"]
  N20["SOOMGO-P06.7 학력<br/>/profile/education"]
  N1 -->|"T001 공통"| N2
  N2 -->|"T002 공통"| N3
  N3 -->|"T003 공통"| N4
  N4 -->|"T004 공통"| N1
  N1 -.->|"T005 공통"| N5
  N5 -.->|"T006 공통"| N6
  N4 -.->|"T007 공통"| N7
  N7 -.->|"T008 공통"| N6
  N1 -->|"T009 R"| N8
  N6 -->|"T016 U"| N9
  N6 -.->|"T017 C"| N10
  N6 -.->|"T018 U"| N11
  N6 -->|"T020 R"| N12
  N13 -->|"T022 D"| N14
  N13 -.->|"T023 C"| N15
  N16 -->|"T027 C"| N13
  N13 -->|"T028 C"| N13
  N13 -->|"T029 C"| N13
  N15 -.->|"T030 C/R"| N12
  N17 -.->|"T104 U"| N18
  N19 -.->|"T109 C"| N20
~~~

## 2. 페이지·하위 화면 및 전이 규칙

URL 판정: **확인(직접 이동)** 이번에 그 URL로 직접 이동 · **확인(같은 URL 창·대화상자)** 부모 URL 그대로 창만 열림을 직접 봄 · **보고(…)** 팀 자료에 기록, 이번에 다시 열지 않음 · **추정(…)** 정적 스크립트 근거 · **미확인(미방문)** 아직 가 보지 못함(이유 표기).

| 페이지 ID | 화면 | 유형·상위 | URL | URL 판정 | 관측 상태·접근 조건 | 판정 | 근거 | 남은 범위 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P01 | 대표 홈 | url | `/` | 확인(직접 이동) | https://soomgo.com/ · 로그인된 기존 고수 계정 | team | E001 · E002 · E003 · E004 · R01 · R3 · S01 · [S09](R05-SOOMGO-CLICK-FLOW-20261214.md#s09) | 비로그인·세션 만료 때 홈의 로그인 진입과 복귀 · 현재 자료의 홈 전환은 로그인된 기존 계정에서 시작했다. |
| SOOMGO-P01.1 | 고수 계정 메뉴 | ui_state · SOOMGO-P01 | `/` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P01의 고수 계정 메뉴 · 기존 고수 로그인 | team | E005 · E006 · E007 · R01 · R3 | 전환할 수 없는 권한 조건·실패 응답 · 이미 두 모드를 사용할 수 있는 계정의 화면 흐름만 기록됐다. |
| SOOMGO-P02 | 로그인 화면 후보 | candidate | 미확인 | 미확인(미방문) — 로그인 화면 미방문 — 처음부터 로그인된 상태로 작업 | 로그인 화면 미방문(로그인된 상태로만 작업) | unknown | E008 · E004 · R01 · R3 | 로그인·재인증 입력 필드, 실패, 세션 만료·복귀 경로 · R04·R05의 해당 시연은 기존 세션에서 진행했다. |
| SOOMGO-P03 | 고객 모드 홈 | url | `/` | 보고(직접 이동) | https://soomgo.com/ · 기존 고수 계정이 고객 모드인 상태 | team | E009 · E010 · E007 · R01 · R3 | 고수 미등록 고객의 최초 전환 결과 · R04·R05의 모드 전환은 기등록 계정이다. |
| SOOMGO-P03.1 | 고객 계정 메뉴 | ui_state · SOOMGO-P03 | `/` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P03 계정 메뉴 · 로그인된 고객 모드 | team | E011 · E012 · E007 · R01 · R3 | 고수 권한이 없는 계정의 추가 인증·가입 화면 · 기존 권한 계정의 전환 화면만 확보했다. |
| SOOMGO-P04 | 최초 고수 준비 화면 후보 | candidate | 미확인 | 미확인(미방문) — 최초 고수 준비 화면 미방문 — 이미 고수인 계정이라 이 화면이 나오지 않음 | 최초 고수 준비 화면 미방문(기존 고수 계정) | unknown | E013 · E007 · E014 · R01 · R3 | 최초 등록 필수값·본인인증·서류·준비 완료 후 CRUD 권한 · 기존 고수 모드의 프로필 완성도와 인증 표시를 관측했지만 최초 가입 케이스가 없다. |
| SOOMGO-P05 | 고수 요청·견적 홈 | url | `/` | 보고(직접 이동) | https://soomgo.com/ 고수 헤더 · 요청·견적 화면 https://soomgo.com/requests/received (R04 11/24) | team | E015 · E016 · E017 · E018 · R01 · R3 | 요청·견적 목록의 응답·필터 전이, 프로필이나 제공 서비스 CRUD의 필수 경유 여부 · R04는 요청·견적 화면을 촬영했고 R05는 홈에서 프로필로 갔다. 필수 경유를 증명한 자료는 없다. |
| SOOMGO-P06 | 고수 프로필 | url | `/profile` | 확인(직접 이동) | https://soomgo.com/profile · 로그인된 기존 고수 | team | E019 · E020 · E021 · E022 · E023 · E004 · E024 · R01 · R3 · S01 · S02 · S03 · [S09](R05-SOOMGO-CLICK-FLOW-20261214.md#s09) · [S10](R05-SOOMGO-CLICK-FLOW-20261214.md#s10) · [S11](R05-SOOMGO-CLICK-FLOW-20261214.md#s11) · [S12](R05-SOOMGO-CLICK-FLOW-20261214.md#s12) | 미준비 계정에서 메뉴 차단, 전체 조회 본문, 프로필 자체 생성·삭제 · 기존 고수 프로필 진입 자료와 일부 GET 기록만 있으며 전체 작업 결과를 확인한 것은 아니다. |
| SOOMGO-P06.1 | 내 소개 편집 | ui_state · SOOMGO-P06 | `/profile` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P06의 내 소개 편집 팝업 · 로그인된 기존 고수 | team | E025 · E026 · E027 · E023 · E004 · E028 · E029 · E030 · R01 · R3 · S02 · [S10](R05-SOOMGO-CLICK-FLOW-20261214.md#s10) · [S11](R05-SOOMGO-CLICK-FLOW-20261214.md#s11) | 활동명·직원 수·링크 변경·공란·길이·형식 서버 거부, 닫기 확인창 조건 · R04의 서로 다른 값 변경은 한 줄 소개·연락 시간에만 해당한다. 다음 날 일부 값은 동일값 재저장으로 확인했고 R05는 편집창 열기·닫기까지다. |
| SOOMGO-P06.2 | 서비스 상세 설명 | ui_state · SOOMGO-P06 | `/profile` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P06의 서비스 상세 설명 팝업 · 기존 고수 | team | E024 · E029 · E031 · E032 · E033 · [L2-04](#s84) · R01 · R3 | 변경된 다른 값의 실제 반영, 최소 길이·금지 형식·공란 거부, 프로필 공통과 카테고리별 설명 구분 · R04는 기존 값을 지우고 같은 값만 저장했다. R05 영상은 편집 화면까지만 보여준다. |
| SOOMGO-P06.3 | 경력 | url · SOOMGO-P06 | `/profile/career` | 확인(직접 이동) | 프로필의 '경력' 행 클릭 | live | [L2-04](#s84) · [L3-01](#s812r) | 총 경력 기간 select + 경력사항 n/10 + [+ 추가하기] + 페이지 하단 [저장하기]. 모달 [등록]은 목록에만 추가(요청 없음, 새로고침 시 사라짐) → [저장하기] = PUT /v2/user/{id}/profile {career} 후 /profile로 이동(확인). |
| SOOMGO-P06.4 | 활동 지역·범위 | ui_state · SOOMGO-P06 | `/profile` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P06 활동 지역·활동 가능 범위 · 같은 페이지 | team | E036 · E037 · E038 · E027 · E039 · E024 · R01 · R3 | 주소 검색·좌표 매핑, 거리 선택지와 필수 여부, 저장·공개 반영 · 영상과 보고는 지도 팝업·표시 상태를 보여준다. 변경 저장 후 결과는 없다. |
| SOOMGO-P06.5 | 포트폴리오 | ui_state · SOOMGO-P06 | `/profile` | 보고(같은 URL 선택창) — 선택창은 /profile 같은 URL. 그 뒤 글쓰기·영상 작성 화면의 URL은 미방문 | SOOMGO-P06 포트폴리오 선택창(같은 URL) · 작성 화면은 미방문 | team | E040 · E041 · E023 · E042 · E043 · R01 · R3 | 글쓰기·영상 업로드 개별 폼, 파일 규격, 저장·삭제 결과와 조회 본문 · 기존 캡처는 선택 팝업까지이며 R05 네트워크 기록은 본문을 보존하지 않았다. |
| SOOMGO-P06.6 | 기타 프로필 구역 | ui_state · SOOMGO-P06 | `/profile` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P06 기타 영역과 대표 서비스 선택 팝업 | team | E044 · E045 · E046 · E024 · E047 · R01 · R3 | 대표 서비스 변경·해제 영향, 다른 섹션의 전체 필드·권한·저장 및 민감 영역 공개 범위 · 팀 자료는 해당 구역의 노출·일부 팝업까지만 있다. 보안·정산 원값이나 검증 자료를 재구성하지 않았다. |
| SOOMGO-P07 | 제공 서비스 관리 | url · SOOMGO-P06 | `/profile/services` | 확인(직접 이동) | 로그인 + 고수 모드 | live | [L2-01](#s81) · [L2-IMG1](soomgo-supplement-20261215/s2-01-services-pencil.jpg) · S05 | 행마다 서비스명 · '세부 항목 설정됨\|미설정 · 요청 받는 중' · 연필(세부 항목) · 휴지통(삭제). 추천 서비스 칩은 즉시 추가 가능성이 있어 미클릭. |
| SOOMGO-P07.1 | 서비스 추가 | ui_state · SOOMGO-P07 | `/profile/services` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P07의 서비스 추가 팝업 · 같은 URL | team | E053 · E054 · E055 · E050 · E052 · R01 · R3 · S04 · S05 · [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) · [S14](R05-SOOMGO-CLICK-FLOW-20261214.md#s14) | 등록하기 실제 요청·응답·오류, 신규 서비스 반영, 일반 서비스의 삭제 분기 · R05는 클릭 가능한 표시까지, R04 11/24는 폼과 검색까지 확인했다. |
| SOOMGO-P07.1.1 | 검색·선택 상태 | ui_state · SOOMGO-P07.1 | `/profile/services` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | team | E056 · E057 · E027 · E052 · R01 · R3 · S05 · S06 · S07 · S08 | 검색 규칙·결과 전체, 20개 한도 실제 집행, 버튼 활성 정확한 조건과 신규 보컬 레슨 저장 · R03이 R05 같은 영상의 해제 구간을 보완했다. 끝 구간까지 등록하기를 클릭하지 않았다. |
| SOOMGO-P07.1.2 | 대표 서비스 해제 차단 안내 | result_state · SOOMGO-P07.1 | `/profile/services` | 보고(같은 URL 창·대화상자) — 부모 화면과 같은 URL | SOOMGO-P07.1 대표 서비스 선택 해제 경고 · 기존 대표 보컬 레슨 | team | E058 · E059 · E052 · R01 · R3 · S06 | 대표 변경 뒤 이전 대표 해제, 일반 서비스 삭제, 차단 시 서버 요청 · 대표 서비스의 한 UI 분기만 실행했고 일반 서비스 삭제를 시험하지 않았다. |
| SOOMGO-P08 | 서비스별 질문지(세부 항목) | same_url_modal · SOOMGO-P07 | `/profile/services` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 제공 서비스 행의 연필 클릭. URL 변화 없음 | live | [L2-02](#s82) · [L2-IMG2](soomgo-supplement-20261215/s2-02-questionnaire-vocal.jpg) · [L2-IMG4](soomgo-supplement-20261215/s2-04-questionnaire-rap.jpg) | 질문·선택지·코드는 서비스마다 다르다(8-2). 저장 결과와 서버 검증은 미실행. |
| SOOMGO-P09 | 공개 프로필 | url_pattern | `/profile/users/{userId}?from=my_info_preview` | 보고(직접 이동) — {userId}는 개인 식별값이라 가림 | https://soomgo.com/profile/users/{userId}?from=my_info_preview · R04 로그인 고수가 미리보기로 진입 | team | E063 · E064 · E004 · E028 · E024 · E065 · E066 · R01 · R3 | 비로그인 직접 조회·검색 노출·없어진 대상 응답, 신규 서비스 등록 뒤 공개 반영 · 미리보기 URL과 공개 화면은 관측했다. 비로그인 제3자의 별도 접근, 신규 제공 서비스 저장 사례는 없다. |
| SOOMGO-P10 | 마켓 상품 관리 | url | `/mypage/market/my-products` | 보고(직접 이동) | https://soomgo.com/mypage/market/my-products · R04 기존 고수 계정 | team | E067 · E024 · E033 · E014 · R01 · R3 | 마켓 상품 상세, 생성·가격 수정·판매 검수·삭제, 보컬 레슨 제공 서비스와의 관계 · R04가 나의 상품 관리의 목록만 읽었다. 상품 행의 상세 진입 및 쓰기를 실행하지 않았다. |
| SOOMGO-P11 | 스마트견적 | url | `/instant-match` | 보고(직접 이동) | https://soomgo.com/instant-match · R04 기존 고수 메뉴 | team | E068 · E024 · E033 · E069 · E014 · R01 · R3 | 자동 견적 폼 전체·가격 정책·저장·발송, 레슨 제공 서비스 CRUD 선행 여부 · R04 자료는 화면 진입·읽기이고 저장이나 실제 견적 발송 자료가 없다. |
| SOOMGO-P08.1 | 질문지 나가기 확인 | same_url_dialog · SOOMGO-P08 | `/profile/services` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 질문지에서 체크를 바꾼 뒤 X | live | [L2-02](#s82) · [L2-IMG3](soomgo-supplement-20261215/s2-03-leave-confirm.jpg) | '변경된 내용은 저장되지 않고 사라져요 / 정말 나가시겠어요?' [나가기]=폐기 [계속하기]=모달 유지. 변경 없이 X는 확인창 없이 닫힘. |
| SOOMGO-P06.3.1 | 경력 추가 모달 | same_url_modal · SOOMGO-P06.3 | `/profile/career` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | [+ 추가하기] | live | [L2-04](#s84) | [등록] 처음 비활성. 저장 미실행. |
| SOOMGO-P06.7 | 학력 | url · SOOMGO-P06 | `/profile/education` | 확인(직접 이동) | 프로필의 '학력' 행 클릭 | live | [L2-04](#s84) | 학력 n/10 목록 + [추가하기] |
| SOOMGO-P06.7.1 | 학력 추가 모달 | same_url_modal · SOOMGO-P06.7 | `/profile/education` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | [추가하기] | live | [L2-04](#s84) | [등록]. 저장 미실행. |
| SOOMGO-P06.4.1 | 활동 가능 범위 모달 | same_url_modal · SOOMGO-P06 | `/profile` | 확인(같은 URL 창·대화상자) — 부모 화면과 같은 URL | 프로필의 '활동 가능 범위' 행 클릭 | live | [L2-04](#s84) | 지도 + range 0~12. 변경 후 X는 확인창([계속하기]가 주 버튼, 나가기는 작은 글씨 — P08.1과 배치 반대). |
| SOOMGO-P12 | 고객 요청서 진입 | url | `/hire/{serviceSlug}` | 확인(직접 이동) — {serviceSlug}는 서비스·분류마다 바뀌는 값 | 공개 카테고리의 서비스 링크. 고수 모드면 '고객으로 전환' 안내 모달 | partial | [L2-07](#s87) | 고수 모드에서 [취소] → /requests/received 이동. 고객 전환은 계정 모드 변경이라 미실행(실행 확인 필요 X04). |
| SOOMGO-P13 | 공개 카테고리 | url | `/categories/{category1Slug}` | 확인(직접 이동) — {category1Slug}는 서비스·분류마다 바뀌는 값 | 비로그인 가능(공개) | live | [L2-06](#s86) | 표시 대분류 11개 → 중분류 → 서비스. 서비스 링크 /hire/{serviceSlug} |
| SOOMGO-P05.1 | 받은 요청 | url · SOOMGO-P05 | `/requests/received` | 확인(직접 이동) | 고수 모드. 고객 요청서 전환 안내의 [취소] 도착지 | live | [L2-07](#s87) | 요청 목록(개인 요청 내용은 미기록) |

URL 미확인(미방문) 2개: SOOMGO-P02 로그인 화면 후보, SOOMGO-P04 최초 고수 준비 화면 후보. 나머지는 모두 URL이 확인 또는 보고됐다.

### 공통

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T001 | SOOMGO-P01 → SOOMGO-P01.1 | 고수 계정 메뉴의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 프로필 또는 계정 메뉴 중 계정 메뉴 열기 · unconfirmed / 프로필 또는 계정 메뉴 중 계정 메뉴 열기 | not_recorded | 관측 | team | E001 · E005 · R5 |
| SOOMGO-T002 | SOOMGO-P01.1 → SOOMGO-P03 | 고객 모드 홈의 계정·프로필 · SOOMGO-P01의 고수 계정 메뉴 · 기존 고수 로그인 | 기존 고수가 고객 전환 선택 · unconfirmed / 기존 고수가 고객 전환 선택 | not_recorded | R04 기존 계정에서 관측 | team | E007 · E005 · E009 · R5 |
| SOOMGO-T003 | SOOMGO-P03 → SOOMGO-P03.1 | 고객 계정 메뉴의 계정·프로필 · https://soomgo.com/ · 기존 고수 계정이 고객 모드인 상태 | 고객 계정 메뉴 열기 · unconfirmed / 고객 계정 메뉴 열기 | not_recorded | 관측 | team | E007 · E009 · E011 · R5 |
| SOOMGO-T004 | SOOMGO-P03.1 → SOOMGO-P01 | 대표 홈의 계정·프로필 · SOOMGO-P03 계정 메뉴 · 로그인된 고객 모드 | 고수 전환 선택 · unconfirmed / 고수 전환 선택 | not_recorded | 기등록 고수의 전환 관측 | team | E007 · E011 · E001 · R5 |
| SOOMGO-T005 | SOOMGO-P01 → SOOMGO-P02 | 로그인 화면 후보의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 세션 없음 또는 만료 때 로그인 진입 · unconfirmed / 세션 없음 또는 만료 때 로그인 진입 | not_recorded | 미확인 | unknown | E001 · E008 · R5 |
| SOOMGO-T006 | SOOMGO-P02 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · 독립 로그인 URL·인증 방식 미확인 | 로그인 후 고수 화면 재진입 또는 원래 화면 복귀 · unconfirmed / 로그인 후 고수 화면 재진입 또는 원래 화면 복귀 | not_recorded | 미확인 | unknown | E008 · E019 · R5 |
| SOOMGO-T007 | SOOMGO-P03.1 → SOOMGO-P04 | 최초 고수 준비 화면 후보의 계정·프로필 · SOOMGO-P03 계정 메뉴 · 로그인된 고객 모드 | 고수 미등록 고객이 최초 전환 · unconfirmed / 고수 미등록 고객이 최초 전환 | not_recorded | 미확인 | unknown | E011 · E013 · R5 |
| SOOMGO-T008 | SOOMGO-P04 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · 최초 고수 준비 화면의 고정 URL과 대상 계정 미확인 | 최초 가입·인증·준비 완료 후 프로필 진입 · unconfirmed / 최초 가입·인증·준비 완료 후 프로필 진입 | not_recorded | 미확인 | unknown | E013 · E019 · R5 |
| SOOMGO-T105 | SOOMGO-P06 → SOOMGO-P06.7 | 학력 · 로그인된 기존 계정, 해당 화면 | 학력 행 클릭 · div(행) / 학력 `/profile 행 텍스트 '학력'` | same_tab | URL /profile/education | live | [L2-04](#s84) |
| SOOMGO-T112 | SOOMGO-P12 → SOOMGO-P05.1 | 고객 전환 안내 · 로그인된 기존 계정, 해당 화면 | 취소 · button / 취소 | same_tab | URL /requests/received (받은 요청) | live | [L2-07](#s87) |

### C

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T017 | SOOMGO-P06 → SOOMGO-P06.5 | 포트폴리오의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 포트폴리오 추가 유형 선택지 열기 · unconfirmed / 포트폴리오 추가 유형 선택지 열기 | not_recorded | 선택창 관측 · 작성 화면 미확인 | partial | E043 · E019 · E040 · R5 |
| SOOMGO-T021 | SOOMGO-P07 → SOOMGO-P07.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 서비스 추가 열기 · 버튼 / 서비스 추가 | same_url_ui_state | 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다. | live | E048 · E053 · R5 · S04 · [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) |
| SOOMGO-T023 | SOOMGO-P07.1.1 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 · 동일 계정과 대상의 현재 상태를 대조 | 등록하기 후 같은 목록 재조회 · button / 등록하기 | same_url_ui_state | 실제 등록·반영 미확인 | partial | E048 · E052 · E056 · [L2-02](#s82) · R5 |
| SOOMGO-T025 | SOOMGO-P07 → SOOMGO-P08 | 행의 서비스(id는 SSR services[] 순서로 대응) · https://soomgo.com/profile/services · 기존 고수 계정 | 제공 서비스 행의 연필 클릭 → 해당 서비스의 세부 항목 모달 · button(아이콘) / 연필 `행 안 첫 번째 아이콘 버튼(연필). 연필·휴지통 모두 class css-bvcadb라 class만으로 고르면 휴지통이 잡힐 수 있음` | same_url_ui_state | 질문지 모달. 열기 요청 GET /v1/services/{serviceId}/questions + /v1/preference-requests/services/{serviceId}/settings. 보컬 251·작사 914 실측(3차), 랩 46 2차 열람. | live | E048 · E060 · E061 · E062 · [L2-02](#s82) · [L3-01](#s812r) · R5 |
| SOOMGO-T026 | SOOMGO-P08 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · /profile/services의 서비스별 세부 항목 팝업 · R04 11/24 미디/컴퓨터작곡 레슨 사례 · 동일 계정과 대상의 현재 상태를 대조 | 질문지 저장 → 목록 재조회 · button[type=submit] / 저장하기 | same_url_ui_state | 토스트 "세부 항목을 수정했습니다", 창 닫힘, 행 상태 갱신(0개면 미설정). 요청: /v1/preference-requests/services/{serviceId}/settings → 목록 /v1/preference-requests/services 재조회 | live | E048 · E060 · E062 · [L2-02](#s82) · [L2-08](#s810r) · R5 |
| SOOMGO-T027 | SOOMGO-P07.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07의 서비스 추가 팝업 · 같은 URL | 서비스 검색 보컬 입력 · 텍스트 입력 / 서비스 검색 | same_url_ui_state | 보컬 레슨과 보컬 공연이 구분되어 표시 | team | S05 · R5 |
| SOOMGO-T028 | SOOMGO-P07.1.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 보컬 공연 선택 · 체크 모양 버튼 / 보컬 공연 | same_url_ui_state | 임시 선택 수 3/20→4/20와 등록하기 활성 | team | S07 · R5 |
| SOOMGO-T029 | SOOMGO-P07.1.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 보컬 공연 선택 해제 · 체크 모양 버튼 / 보컬 공연 | same_url_ui_state | 임시 3/20으로 복귀, 등록하기 색 유지 | team | S08 · R5 |
| SOOMGO-T030 | SOOMGO-P07 → SOOMGO-P09 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 · unconfirmed / 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 | not_recorded | 신규 연결이 어느 공개 영역에 나타나는지 미확인 | unknown | R01 · R3 · GUIDE |
| SOOMGO-T032 | SOOMGO-P07.1 → SOOMGO-P07 | 제공 서비스 관리 · 로그인한 기존 고수 계정 | 상단 닫기 클릭 · 머리글 아이콘 / 상단 닫기 | same_url_ui_state | 추가 팝업이 닫히고 기존 제공 서비스 목록이 표시됐다. | live | [S14](R05-SOOMGO-CLICK-FLOW-20261214.md#s14) |
| SOOMGO-T106 | SOOMGO-P06.7 → SOOMGO-P06.7.1 | 학력 항목 · 로그인된 기존 계정, 해당 화면 | 추가하기 · button / 추가하기 | same_url_ui_state | 학력 모달 | live | [L2-04](#s84) |
| SOOMGO-T107 | SOOMGO-P06.3 → SOOMGO-P06.3.1 | 경력 항목 · 로그인된 기존 계정, 해당 화면 | + 추가하기 · button / + 추가하기 | same_url_ui_state | 경력 모달 | live | [L2-04](#s84) |
| SOOMGO-T109 | SOOMGO-P06.7.1 → SOOMGO-P06.7 | 학력 항목 · 로그인된 기존 계정, 해당 화면 | 등록 · button / 등록 | same_url_ui_state | 목록 n+1(예상) | unknown |  |
| SOOMGO-T110 | SOOMGO-P06.3.1 → SOOMGO-P06.3 | 경력 항목 · 로그인된 기존 계정, 해당 화면 | 등록 · button / 등록 | same_url_ui_state | 목록에만 추가(요청 없음) — 저장은 T117 | live | [L3-01](#s812r) |
| SOOMGO-T116 | SOOMGO-P07.1 → SOOMGO-P07 | 서비스 추가 · 로그인된 기존 계정, 해당 화면 | [등록하기] · button / 등록하기 | same_url_ui_state | 토스트 "서비스가 추가됐어요." · PUT /v2/user/{id}/profile {services} → 새 행 "세부 항목 미설정" | live | [L3-01](#s812r) |
| SOOMGO-T117 | SOOMGO-P06.3 → SOOMGO-P06 | 경력 목록 · 로그인된 기존 계정, 해당 화면 | 페이지 [저장하기] · button / 저장하기 | same_tab | PUT /v2/user/{id}/profile {career} → /profile 이동 | live | [L3-01](#s812r) |

### R

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T009 | SOOMGO-P01 → SOOMGO-P05 | 고수 요청·견적 홈의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 고수 요청·견적 메뉴 선택 · unconfirmed / 고수 요청·견적 메뉴 선택 | not_recorded | R04 별도 페이지 관측 | team | E018 · E001 · E015 · R5 |
| SOOMGO-T010 | SOOMGO-P01 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 고수 홈에서 프로필 메뉴 선택 · 상단 링크 / 프로필 | same_tab | 고수 프로필에 내 소개 편집과 제공 서비스가 표시됐다. | live | E001 · E019 · R5 · S01 · [S09](R05-SOOMGO-CLICK-FLOW-20261214.md#s09) |
| SOOMGO-T019 | SOOMGO-P06 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile · 로그인된 기존 고수 | 제공 서비스 관리 열기 · 프로필 행 / 제공 서비스 | same_tab | 제공 서비스 페이지에 기존 보컬 레슨과 서비스 추가가 표시됐다. | live | E051 · E019 · E048 · R5 · S03 · [S12](R05-SOOMGO-CLICK-FLOW-20261214.md#s12) |
| SOOMGO-T020 | SOOMGO-P06 → SOOMGO-P09 | 공개 프로필의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 미리보기 열기 · unconfirmed / 미리보기 열기 | not_recorded | 로그인된 고수의 공개 화면 조회 관측 | team | E065 · E066 · E019 · E063 · R5 |
| SOOMGO-T030 | SOOMGO-P07 → SOOMGO-P09 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 · unconfirmed / 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 | not_recorded | 신규 연결이 어느 공개 영역에 나타나는지 미확인 | unknown | R01 · R3 · GUIDE |
| SOOMGO-T111 | SOOMGO-P13 → SOOMGO-P12 | 서비스 · 로그인된 기존 계정, 해당 화면 | 서비스 링크 · a / 서비스명 `a[href^='/hire/']` | same_tab | 고수 모드: 고객 전환 안내 모달 | live | [L2-07](#s87) |

### U

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T011 | SOOMGO-P06 → SOOMGO-P06.1 | 내 소개 편집의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 내 소개 편집 열기 · 프로필 버튼 / 내 소개 편집 | same_url_ui_state | 숨고 활동명·한 줄 소개·연락 가능 시간·직원수·링크와 비활성 저장 버튼이 표시됐다. | live | E030 · E023 · E019 · E025 · R5 · S02 · [S10](R05-SOOMGO-CLICK-FLOW-20261214.md#s10) |
| SOOMGO-T012 | SOOMGO-P06.1 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · SOOMGO-P06의 내 소개 편집 팝업 · 로그인된 기존 고수 · 동일 계정과 대상의 현재 상태를 대조 | 내 소개 저장 후 돌아가기 · button / 저장 | same_url_ui_state | PUT /v2/user/{id}/profile (nickName,intro,basic,additional,links 전체 전송) 200, 창 닫힘·프로필 즉시 반영 | live | E019 · E025 · E028 · E029 · [L2-04](#s84) · [L2-08](#s810r) · R5 |
| SOOMGO-T013 | SOOMGO-P06 → SOOMGO-P06.2 | 서비스 상세 설명의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 서비스 상세 설명 편집 열기 · div(행) / 서비스 상세 설명 `/profile 행 텍스트 '서비스 상세 설명'` | same_url_ui_state | 편집 팝업 관측 | live | E019 · E031 · [L2-04](#s84) · R5 |
| SOOMGO-T014 | SOOMGO-P06.2 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · SOOMGO-P06의 서비스 상세 설명 팝업 · 기존 고수 · 동일 계정과 대상의 현재 상태를 대조 | 같은 상세 설명 재입력 후 저장하고 재열기 · button / 저장하기 | same_url_ui_state | PUT /v2/user/{id}/profile {serviceDescription} 성공, 창 닫힘 | live | E019 · E029 · E031 · E033 · [L2-04](#s84) · [L2-08](#s810r) · R5 |
| SOOMGO-T015 | SOOMGO-P06 → SOOMGO-P06.3 | 경력의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 경력 영역 열기 · div(행) / 경력 `/profile 행 텍스트 '경력'` | same_tab | 기간과 경력사항 카운터 관측 | live | E019 · E034 · [L2-04](#s84) · R5 |
| SOOMGO-T016 | SOOMGO-P06 → SOOMGO-P06.4 | 활동 지역·범위의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 활동 지역 팝업 열기 · div(행) / 활동 지역 `/profile 행 텍스트 '활동 지역'` | same_url_ui_state | 지도와 저장 버튼 표시 관측 | team | E019 · E036 · [L2-04](#s84) · R5 |
| SOOMGO-T018 | SOOMGO-P06 → SOOMGO-P06.6 | 기타 프로필 구역의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 대표 서비스 후보 열기 · div(행) / 대표 서비스 `/profile 행 텍스트 '대표 서비스'` | same_url_ui_state | 선택 팝업 관측 · 변경 미확인 | partial | E019 · E044 · [L2-04](#s84) · R5 |
| SOOMGO-T025 | SOOMGO-P07 → SOOMGO-P08 | 행의 서비스(id는 SSR services[] 순서로 대응) · https://soomgo.com/profile/services · 기존 고수 계정 | 제공 서비스 행의 연필 클릭 → 해당 서비스의 세부 항목 모달 · button(아이콘) / 연필 `행 안 첫 번째 아이콘 버튼(연필). 연필·휴지통 모두 class css-bvcadb라 class만으로 고르면 휴지통이 잡힐 수 있음` | same_url_ui_state | 질문지 모달. 열기 요청 GET /v1/services/{serviceId}/questions + /v1/preference-requests/services/{serviceId}/settings. 보컬 251·작사 914 실측(3차), 랩 46 2차 열람. | live | E048 · E060 · E061 · E062 · [L2-02](#s82) · [L3-01](#s812r) · R5 |
| SOOMGO-T026 | SOOMGO-P08 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · /profile/services의 서비스별 세부 항목 팝업 · R04 11/24 미디/컴퓨터작곡 레슨 사례 · 동일 계정과 대상의 현재 상태를 대조 | 질문지 저장 → 목록 재조회 · button[type=submit] / 저장하기 | same_url_ui_state | 토스트 "세부 항목을 수정했습니다", 창 닫힘, 행 상태 갱신(0개면 미설정). 요청: /v1/preference-requests/services/{serviceId}/settings → 목록 /v1/preference-requests/services 재조회 | live | E048 · E060 · E062 · [L2-02](#s82) · [L2-08](#s810r) · R5 |
| SOOMGO-T031 | SOOMGO-P06.1 → SOOMGO-P06 | 고수 프로필 · 로그인한 기존 고수 계정 | 상단 닫기 클릭 · 머리글 아이콘 / 상단 닫기 | same_url_ui_state | 편집 화면이 닫히고 고수 프로필이 표시됐다. | live | [S11](R05-SOOMGO-CLICK-FLOW-20261214.md#s11) |
| SOOMGO-T101 | SOOMGO-P08 → SOOMGO-P07 | 질문지 모달 · 로그인된 기존 계정, 해당 화면 | 변경 없이 X · button(아이콘) / X `모달 머리글 닫기` | same_url_ui_state | 모달 닫힘, 목록 유지 | live | [L2-02](#s82) |
| SOOMGO-T102 | SOOMGO-P08 → SOOMGO-P08.1 | 질문지 모달 · 로그인된 기존 계정, 해당 화면 | 체크 변경 후 X · button(아이콘) / X `모달 머리글 닫기` | same_url_ui_state | 나가기 확인창 | live | [L2-02](#s82) · [L2-IMG3](soomgo-supplement-20261215/s2-03-leave-confirm.jpg) |
| SOOMGO-T103 | SOOMGO-P08.1 → SOOMGO-P07 | 변경분 · 로그인된 기존 계정, 해당 화면 | 나가기 · button / 나가기 `확인창 주 버튼(보라)` | same_url_ui_state | 변경 폐기, 요청 없음 | live | [L2-02](#s82) |
| SOOMGO-T104 | SOOMGO-P08.1 → SOOMGO-P08 | 변경분 · 로그인된 기존 계정, 해당 화면 | 계속하기 · button(텍스트) / 계속하기 `확인창 보조` | same_url_ui_state | 모달 유지 | partial | [L2-02](#s82) |
| SOOMGO-T108 | SOOMGO-P06 → SOOMGO-P06.4.1 | 활동 가능 범위 · 로그인된 기존 계정, 해당 화면 | 행 클릭 · div(행) / 활동 가능 범위 `/profile 행 텍스트` | same_url_ui_state | 범위 모달 | live | [L2-04](#s84) |
| SOOMGO-T115 | SOOMGO-P06.4.1 → SOOMGO-P06 | 활동 범위 · 로그인된 기존 계정, 해당 화면 | [저장하기] · button / 저장하기 | same_url_ui_state | PUT /v2/user/{id}/profile {basic} → 창 닫힘, 행 "{n}Km 이동 가능"/"전국 이동 가능" | live | [L2-08](#s810r) |
| SOOMGO-T117 | SOOMGO-P06.3 → SOOMGO-P06 | 경력 목록 · 로그인된 기존 계정, 해당 화면 | 페이지 [저장하기] · button / 저장하기 | same_tab | PUT /v2/user/{id}/profile {career} → /profile 이동 | live | [L3-01](#s812r) |

### D

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T021 | SOOMGO-P07 → SOOMGO-P07.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 서비스 추가 열기 · 버튼 / 서비스 추가 | same_url_ui_state | 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다. | live | E048 · E053 · R5 · S04 · [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) |
| SOOMGO-T022 | SOOMGO-P07.1.1 → SOOMGO-P07.1.2 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 대표 보컬 레슨 체크 해제 시도 · 체크 모양 버튼 / 보컬 레슨 | same_url_ui_state | 대표 서비스 해제 차단과 체크·3/20 유지 차단 및 체크 유지 관측 | team | E052 · E056 · E058 · R5 · S06 |
| SOOMGO-T024 | SOOMGO-P07 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 휴지통(행 두 번째 버튼) → 삭제 확인창 진입 · button(아이콘) / 휴지통 `행 안 두 번째 아이콘 버튼(class css-bvcadb)` | same_url_ui_state | 확인창 "서비스를 삭제할까요? 스마트견적을 이용 중인 서비스라면 견적 발송이 중지돼요. [취소][삭제]" | live | E048 · E051 · [L2-02](#s82) · [L3-01](#s812r) · R5 |
| SOOMGO-T032 | SOOMGO-P07.1 → SOOMGO-P07 | 제공 서비스 관리 · 로그인한 기존 고수 계정 | 상단 닫기 클릭 · 머리글 아이콘 / 상단 닫기 | same_url_ui_state | 추가 팝업이 닫히고 기존 제공 서비스 목록이 표시됐다. | live | [S14](R05-SOOMGO-CLICK-FLOW-20261214.md#s14) |
| SOOMGO-T113 | SOOMGO-P07 → SOOMGO-P07 | 삭제 확인창 · 로그인된 기존 계정, 해당 화면 | [취소] · button / 취소 `확인창 보조 버튼` | same_url_ui_state | 확인창 닫힘, 요청 없음, 서비스 유지 | live | [L2-08](#s810r) |
| SOOMGO-T114 | SOOMGO-P07 → SOOMGO-P07 | 삭제 확인창 · 로그인된 기존 계정, 해당 화면 | [삭제] · button / 삭제 `확인창 주 버튼` | same_url_ui_state | 토스트 "서비스가 삭제됐어요." · PUT /v2/user/{id}/profile {services} + PUT /v1/preference-requests/services/{serviceId}/settings {questions} → 목록에서 행 제거 | live | [L3-01](#s812r) |
| SOOMGO-T117 | SOOMGO-P06.3 → SOOMGO-P06 | 경력 목록 · 로그인된 기존 계정, 해당 화면 | 페이지 [저장하기] · button / 저장하기 | same_tab | PUT /v2/user/{id}/profile {career} → /profile 이동 | live | [L3-01](#s812r) |

### 목적별 결과 확인 기준

| 목적 | 대상 | 관측 결과 | 완료 확인 방법 | 근거 |
| --- | --- | --- | --- | --- |
| C | 제공 서비스 추가 | 신규 등록 결과 미확인 | 검색, 선택 수 변화와 등록 버튼 활성까지 확인됐다. 실제로 등록하기를 누르고 새 카테고리가 목록에 나타나는지, 필요한 경우 공개 프로필에도 표시되는지 확인해야 한다. 최초 고수 등록과 프로필 자체 생성은 별도 미확인이다. | E052 · E051 |
| R | 고수 프로필·제공 서비스 조회 | 로그인 관리 화면·미리보기 확인 | R05 목록과 대표 서비스 표시, R04 관리 화면에서 미리보기로 공개 프로필 표시를 확인했다. 같은 프로필의 값과 서비스 목록을 대조한다. 로그인 없이 직접 URL로 조회하거나 검색으로 찾을 수 있는지는 미확인이다. | E028 · E033 · E023 |
| U | 프로필 편집과 서비스별 설정 | 소개·연락시간 변경 및 복구 확인 · 상세 설명은 동일값 저장 확인 | R04 12/10 소개와 연락 시간의 변경·복구를 화면으로 확인했다. R04 12/11에는 소개 팝업 및 상세 설명의 같은 값 재입력·저장 요청과 재조회를 확인했다. 서비스별 질문지 저장과 대표 서비스 변경은 미확인이다. | E004 · E028 · E029 · E062 |
| D | 제공 서비스 삭제 | 대표 해제 차단 확인 · 일반 삭제 미확인 | 대표 보컬 레슨에서 차단 문구와 체크 유지를 확인했다. 일반 삭제 성공은 저장 후 같은 목록에서 해당 서비스가 없어지는지 확인해야 한다. 프로필 자체 삭제는 자료가 없다. | E052 · E051 |
| U | 서비스별 질문지 저장 | 미실행 | 저장 후 P07 행 상태가 '세부 항목 미설정'→'설정됨'으로 바뀌는지, 다시 연필을 열어 체크가 유지되는지 확인. 요청은 /v1/preference-requests/services 계열로 추정(경로만 관측). | [L2-01](#s81) · [L2-02](#s82) |

## 3. 입력 폼 및 제약

버튼과 진입 링크도 같은 표에 넣었다. 서버 필수·거부 여부는 실행 근거가 있을 때만 표시했다.

### SOOMGO-P06.1 내 소개 편집

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.1-F01 | 활동명 | 문자열 | 아님(서버 허용 — 빈 값 저장 200) | 화면 카운터와 DOM 최대 30자. input name=nickName, maxlength=30 (R05 DOM 기록) | 확인(저장 실행·원복) | E027 · E029 · E030 · [L2-08](#s810r) · R3F |
| SOOMGO-P06.1-F02 | 한 줄 소개 | 문자열 | 아님(서버 허용 — 빈 값 저장 200) | 화면 카운터와 DOM 최대 80자. 요청 보고의 키는 intro. 비우면 프로필 머리말에 기본 문구 "{활동명} 고수의 {대표 서비스} 서비스"가 대신 표시됨. textarea name=introduce, maxlength=80 (R05 DOM 기록) | 확인(저장 실행·원복) | E027 · E029 · E030 · [L2-08](#s810r) · R3F |
| SOOMGO-P06.1-F03 | 연락 시작 시간 | 선택(커스텀) | 아님(미설정 -1 저장 상태로 운영 중 — 현재 계정이 미선택으로 저장됨) | 24개: 오전 12시~오전 11시, 오후 12시~오후 11시(1시간 단위). API callStartTm, 미설정 -1. 버튼 '시간 선택' 커스텀 드롭다운(native select 아님) | 확인(저장 요청에 미설정 값이 함께 전송·200) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F04 | 연락 종료 시간 | 선택(커스텀) | 아님(미설정 -1 저장 상태로 운영 중 — 현재 계정이 미선택으로 저장됨) | 24개, 시작과 같은 목록. API callEndTm, 미설정 -1. 시작>종료 조합 검증 미확인. 버튼 '시간 선택' | 확인(저장 요청에 미설정 값이 함께 전송·200) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F05 | 직원 수 | 선택(커스텀) | 아님(미설정 -1 저장 상태로 운영 중 — 현재 계정이 미선택으로 저장됨) | 10개: 직원 1명 (본인포함)/2/3/4/5/10/20/30/40/50명. API additional.staffs, 미설정 -1. 버튼 '직원수 선택' | 확인(저장 요청에 미설정 값이 함께 전송·200) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F06 | 홈페이지 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=homepage. input type=text, name 없음, placeholder 'mywebsite.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F07 | Facebook 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=facebook. input type=text, name 없음, placeholder 'facebook.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F08 | X 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=twitter. input type=text, name 없음, placeholder 'x.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F09 | Instagram 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=instagram. input type=text, name 없음, placeholder 'instagram.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F10 | 블로그 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=blog. input type=text, name 없음, placeholder 'blog.naver.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-P06.1-F11 | 카카오스토리 링크 | URL 문자열 | 아님(빈 링크로 저장 200) | maxlength 없음, URL 형식 검사 속성 없음. API links[].type=kakaostory. input type=text, name 없음, placeholder 'story.kakao.com' | 확인(저장 실행) | E027 · [L2-04](#s84) · [L2-08](#s810r) |

### SOOMGO-P06.2 서비스 상세 설명

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.2-F01 | 서비스 상세 설명 | 문자열(여러 줄) | 아님(30자 미만도 저장됨) | placeholder '최소 30자 이상 입력해 주세요', 카운터 '현재 n자', maxlength 없음, TIP 200자 이상 권장. 프로필 공통 1개 값(API serviceDescription) — 서비스별 아님. 29자 저장 시 [저장하기] 활성, PUT /v2/user/{id}/profile {serviceDescription} 성공. textarea, name 없음 / [저장하기] 처음 비활성 | 확인(29자 저장 실행·원복) — 30자 최소는 안내 문구일 뿐 서버 미집행 | [L2-04](#s84) · [L2-08](#s810r) |

### SOOMGO-P06.3 경력

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.3-F01 | 총 경력 기간 | 선택 | 미확인 | -1(미선택), 1~40년. API additional.career. select(native) | 확인 | [L2-04](#s84) |
| SOOMGO-P06.3-F02 | 경력사항 목록 | 목록 | 아님(추정) | n/10. 항목 클릭 = 수정 창, × = "경력 삭제 — 경력을 삭제하시면 다시 복구할 수 없습니다. [삭제하겠습니다] 취소". 수정 창 닫기 확인 "그만 두시겠어요? 작성중인 경력사항이 저장되지 않고 사라집니다." 모든 변경은 페이지 [저장하기]로 저장. [+ 추가하기] 버튼 | 확인(승인 실행) | [L2-04](#s84) · [L3-01](#s812r) |

### SOOMGO-P06.4 활동 지역·범위

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.4-F01 | 활동 지역 | 주소 | 미확인 | R05 영상에서 지도·검색 입력과 저장하기 확인. 주소 확정·공개 반영 미확인. 정확한 DOM 식별값 미확인 | partial | E036 · E037 · E039 · E024 · R3F |

### SOOMGO-P06.5 포트폴리오

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.5-F01 | 포트폴리오 진입 유형 | 동작 선택 | 해당 없음 | 글쓰기 또는 영상 올리기. 뒤의 입력·첨부·저장 조건 미확인. 정확한 DOM 식별값 미확인 | partial | E043 · E042 · R3F |

### SOOMGO-P06.6 기타 프로필 구역

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.6-F01 | 대표 서비스 선택 | 기등록 서비스 후보 선택 | 미확인 | 기등록 제공 서비스가 후보이며 하나의 대표가 화면에 표시됐다. 변경 결과·제약 미확인. 정확한 DOM 식별값 미확인 | partial | E044 · E045 · E014 · E027 · R3F |

### SOOMGO-P07.1 서비스 추가

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1-F01 | 등록하기 | 버튼 | 해당 없음 | 촬영한 초기 상태에서 비활성. 미선택 보컬 공연 선택 후 활성, 그 항목을 해제해 3/20으로 돌아간 뒤에도 활성 표시 유지. 정확한 DOM 식별값 미확인 | team | E052 · E027 · R3F |

### SOOMGO-P07.1.1 검색·선택 상태

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.1-F01 | 서비스 검색 | 문자열 | 미확인 | 보컬 검색에서 보컬 레슨·보컬 공연 별도 표시. 검색어 길이 및 결과 범위 미확인. input type=text, autocomplete=off | partial | E027 · E052 · R3F · S05 |
| SOOMGO-P07.1.1-F02 | 제공 서비스 선택 | 복수 선택 | 미확인 | 버튼으로 서비스 항목 복수 선택. 3/20→4/20→3/20 관측. 서버 상한과 등록 미확인. 검색 결과 항목과 선택된 항목은 button | partial | E027 · E052 · R3F · S06 · S07 · S08 |

### SOOMGO-P07.1.2 대표 서비스 해제 차단 안내

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.2-F01 | 기존 대표 보컬 레슨 해제 | 해제 시도 | 해당 없음 | 차단 안내 표시와 기존 체크 및 3/20 유지. 일반 서비스 삭제 조건은 미확인. 정확한 DOM 식별값 미확인 | partial | E052 · E027 · R3F |

### SOOMGO-P08 서비스별 질문지(세부 항목)

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P08-S251-Q1 | [보컬 레슨] 레슨받는 목적이 무엇인가요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 취미 / 2 음치 탈출 / 4 오디션 준비 / 5 음반 준비 / 3 입시 준비. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S251-Q2 | [보컬 레슨] 어떤 레슨 형태를 원하시나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 개인 레슨 / 2 그룹 레슨 / 4 온라인/화상 레슨 / 3 학원. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S251-Q3 | [보컬 레슨] 어떻게 진행하기 원하시나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 어떤 방식이든 상관없어요. / 2 고수가 있는 곳으로 갈게요. / 3 제가 있는 곳으로 와주세요. / 4 온라인/화상 수업 원해요.. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S251-Q4 | [보컬 레슨] 레슨생의 연령대는 어떻게 되나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 10대 미만 / 2 10대 / 3 20대 / 4 30대 / 5 40대 / 6 50대 이상. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S251-Q5 | [보컬 레슨] 레슨생의 성별은 무엇인가요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 남자 / 2 여자. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S251-Q6 | [보컬 레슨] 선호하는 고수의 성별이 있나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 남 / 2 여. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S46-Q1 | [랩 레슨] 레슨을 받는 목적이 무엇인가요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 취미 / 2 입시 준비 / 3 오디션 준비 / 4 음반 준비. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S46-Q2 | [랩 레슨] 레슨생의 연령대는 어떻게 되나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 10대 미만 / 2 10대 / 3 20대 / 4 30대 / 5 40대 / 6 50대 이상. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S46-Q3 | [랩 레슨] 레슨생의 성별은 무엇인가요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 남자 / 2 여자. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S46-Q4 | [랩 레슨] 어떻게 진행하기 원하시나요? | 체크박스 복수 선택 | 아님(0개 저장 허용 확인) | 1 온라인/화상 수업 원해요. / 2 제가 있는 곳으로 와주세요. / 3 고수가 있는 곳으로 갈게요. / 4 어떤 방식이든 상관없어요.. 선택지 순서와 코드 순서가 다를 수 있음(화면 순서대로 기재). input[type=checkbox] value=코드, name 없음, id 동적, required 없음 — 문항은 모달 내 순서로 식별 | 확인(코드·라벨) / 추정(비필수) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-F99 | 저장하기 | 버튼 | 해당 없음 | 처음 비활성, 체크 변경 시 활성. 저장 → 토스트 "세부 항목을 수정했습니다", 창 닫힘, 다시 열면 유지. 0개 선택 저장도 허용 → 행 상태가 "세부 항목 미설정"으로 바뀜. button[type=submit] '저장하기' | 확인(저장 실행·원복) | [L2-02](#s82) · [L2-08](#s810r) |
| SOOMGO-P08-S914-Q1 | [작사 레슨] 레슨받는 목적이 무엇인가요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 2 작사가 데뷔 / 1 취미 / 3 오디션/공모전 준비 input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-S914-Q2 | [작사 레슨] 어떤 레슨 형태를 원하시나요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 1 개인 레슨 / 2 그룹 레슨 / 3 온라인/화상 레슨 / 4 학원 input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-S914-Q3 | [작사 레슨] 어떻게 진행하기 원하시나요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 1 어떤 방식이든 상관없어요. / 5 온라인/화상 수업 원해요. / 2 고수가 있는 곳으로 갈게요. / 3 제가 있는 곳으로 와주세요. / 4 카페/스터디룸 등 대여공간 원해요. input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-S914-Q4 | [작사 레슨] 레슨생의 연령대는 어떻게 되나요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 1 10대 미만 / 2 10대 / 3 20대 / 4 30대 / 5 40대 / 6 50대 이상 input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-S914-Q5 | [작사 레슨] 레슨생의 성별은 무엇인가요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 1 남자 / 2 여자 input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-S914-Q6 | [작사 레슨] 선호하는 고수의 성별이 있나요? | 체크박스 복수 선택 | 아님(보컬에서 0개 저장 허용 확인) | 1 남 / 2 여 input[type=checkbox] value=코드 | 확인(열람) | [L3-01](#s812r) |
| SOOMGO-P08-F08 | 저장하기 | 버튼 | 해당 없음 | 캡처는 비활성 상태. 활성 조건·제출 필수 조합과 결과 미확인. 정확한 DOM 식별값 미확인 | partial | E062 · R3F |

### SOOMGO-P10 마켓 상품 관리

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P10-F01 | 판매중 상품 가격 | 목록 표시 | 해당 없음 | R04 판매중 상품 목록의 300,000원~ 표시 사례. 입력 제한 및 견적 가격과의 관계 미확인. 정확한 DOM 식별값 미확인 | partial | E024 · E033 · R3F |

### SOOMGO-P06.3.1 경력 추가 모달

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.3.1-F01 | 경력 타이틀 | 문자열 | 필수(* 표시) | maxlength 20. 예시 '회사명, 직함'. input name=title | 확인 | [L2-04](#s84) |
| SOOMGO-P06.3.1-F02 | 시작 연월 | 연·월 선택 | 필수(* 표시) | 연 -1, 2026~1960(67개) / 월은 연 선택 전 비어 있음 → 연 선택 후 1~12. select 2개 | 확인 | [L2-04](#s84) |
| SOOMGO-P06.3.1-F03 | 종료 연월 | 연·월 선택 + 체크 | 필수(* 표시) / '현재 진행 중' 대체 | "현재 진행 중" 체크 시 종료 연·월 select 제거, 목록 표기 "2020년 1월 - 현재 · 7년". select 2개 + checkbox | 확인(승인 실행) — "현재 진행 중" 체크 시 종료 연월 select가 사라짐(5→3) | [L2-04](#s84) · [L3-01](#s812r) |
| SOOMGO-P06.3.1-F04 | 상세 설명 | 문자열 | 아님 | maxlength 40. textarea name=description | 확인 | [L2-04](#s84) |

### SOOMGO-P06.7 학력

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.7-F01 | 학력 목록 | 목록 | 아님(추정) | n/10 카운터. [추가하기] 버튼 | 확인(표시) | [L2-04](#s84) |

### SOOMGO-P06.7.1 학력 추가 모달

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.7.1-F01 | 학교명 | 문자열 | 필수(* 표시) | maxlength 50. input name=school | 확인 | [L2-04](#s84) |
| SOOMGO-P06.7.1-F02 | 전공명 | 문자열 | 아님 | maxlength 20. input name=major | 확인 | [L2-04](#s84) |
| SOOMGO-P06.7.1-F03 | 입학 연월 | 연·월 선택 | 필수(* 표시) | 연 -1, 2027~1960 / 월은 연 선택 후 1~12. select 2개 | 확인 | [L2-04](#s84) |
| SOOMGO-P06.7.1-F04 | 졸업 연월 | 연·월 선택 + 체크 | 필수(* 표시) / '현재 재학 중' 대체 | 입학 연도 이상만 선택 가능(입학 2020 → 졸업 2026~2020). select 2개 + checkbox | 확인 | [L2-04](#s84) |
| SOOMGO-P06.7.1-F05 | 증빙 자료 | 파일 | 아님 | 허용 형식·크기 미확인. input type=file | 확인(존재) / 미확인(제약) | [L2-04](#s84) |

### SOOMGO-P06.4.1 활동 가능 범위 모달

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.4-F02 | 활동 가능 범위 | 범위 슬라이더 | 미확인 | range 0~12 step1 ↔ 2·5·10·15·20·25·30·35·40·50·75·100Km·전국. API basic.distance는 km 수, 전국=1000(확인). 저장 PUT /v2/user/{id}/profile body {basic}. input type=range min=0 max=12, datalist distance-list | 확인(저장 실행·원복) — 전국 = distance 1000 | [L2-04](#s84) · [L2-08](#s810r) |

### 재분류한 항목

- SOOMGO-P08-F01 사용 프로그램, SOOMGO-P08-F02 레슨 목적, SOOMGO-P08-F03 건반 연주 여부, SOOMGO-P08-F04 레슨생 연령대, SOOMGO-P08-F05 레슨생 성별, SOOMGO-P08-F06 레슨 형태, SOOMGO-P08-F07 진행 방식
- 이유: E061·E062 캡처는 '사용 프로그램/Logic Pro/건반 연주' 문항으로 보아 미디/컴퓨터작곡 레슨(594 추정)의 질문지 사례다. 질문지는 서비스마다 문항·선택지·코드가 달라 P08 고정 필드로 쓰지 않고, 8-2 서비스별 정의(service_questionnaires)로 옮겼다. (추정(서비스 594 대응은 미실행 대조))


## 4. 복합 제약

| 규칙 | 화면 | 조건·결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- |
| SOOMGO-C01 | SOOMGO-P06.1 | 소개 닉네임·한 줄 소개의 표시 한도와 DOM 속성을 확인했다. 연락 시작·종료는 각각 시간 선택이며 날짜·레슨 예약 가능 시간으로 해석할 근거가 없다. 공란·서버 오류 및 링크별 필수 여부 미확인. | partial | R5 |
| SOOMGO-C02 | SOOMGO-P06.2 | 서비스 상세 설명의 200자 이상 작성 권장과 R04 기록의 최소 30자 안내를 구분한다. 다른 값 저장·경계값 집행 미확인. | partial | R5 · R3F |
| SOOMGO-C03 | SOOMGO-P07.1 | 제공 서비스는 공식 안내 최대 20개. 기존 3→4→3/20 사례를 확인했으며 20개 경계와 실제 저장은 미확인. | partial | GUIDE · S07 · S08 |
| SOOMGO-C04 | SOOMGO-P07.1.1 | 검색 결과의 보컬 레슨과 보컬 공연은 다른 제공 서비스다. 보컬 공연을 선택·되돌리면 개수는 원래로 돌아오지만 등록 버튼은 활성 표시 유지. 서버 영속 상태 증거가 아님. | partial | S05 · S07 · S08 |
| SOOMGO-C05 | SOOMGO-P07.1.2 | 대표 서비스는 해제 차단 사례 확인. 공식 안내상 삭제하려면 대표를 먼저 변경해야 하고, 필수인증 서비스가 포함될 경우 대표는 그 집합에서 선택한다. 이번 작업의 대표 변경·일반 삭제는 미확인. | partial | S06 · GUIDE |
| SOOMGO-C06 | SOOMGO-P08 | 질문지는 서비스별로 다르다. 미디/컴퓨터작곡 레슨의 프로그램과 목적 화면을 보컬·랩 질문지로 재사용하지 않는다. 선택 조합과 저장 미확인. | partial | R5 · R3F |
| SOOMGO-C101 | SOOMGO-P08 | 질문지의 [저장하기]는 체크 상태가 바뀌면 활성이 되고 되돌려도 유지된다. 0개 선택 저장도 허용되며, 그러면 행 상태가 "세부 항목 미설정"으로 바뀐다(확인). 즉 "설정됨"은 체크가 1개 이상 저장된 상태다. | 확인(승인 실행) | [L2-02](#s82) · [L2-04](#s84) · [L2-08](#s810r) |
| SOOMGO-C102 | SOOMGO-P08 | 같은 의미의 선택지도 서비스별로 코드·순서가 다르다(보컬 진행 방식 '온라인/화상'=4, 랩=1). 질문 수도 다르다(보컬 6, 랩 4). 서비스 id 단위 매핑 필요. | 확인 | [L2-02](#s82) · [L2-04](#s84) |
| SOOMGO-C103 | SOOMGO-P06.7.1 | 입학 연도 선택 전 월 목록은 비어 있고, 선택하면 1~12가 생긴다. 졸업 연도는 입학 연도 이상으로 좁혀진다. 경력 폼의 월도 같은 방식. | 확인 | [L2-02](#s82) · [L2-04](#s84) |
| SOOMGO-C104 | SOOMGO-P07.1 | 서비스 추가 모달은 기등록 포함 '선택한 서비스 n/20'을 표시한다(상한 20 표시). 서버 상한과 대표 서비스 해제 차단은 기존 기록(T022). | 확인(표시) | [L2-02](#s82) · [L2-04](#s84) |
| SOOMGO-C105 | SOOMGO-P06 | 서비스 상세 설명·한 줄 소개·연락 시간·결제 수단·질문답변·경력·학력은 프로필 공통(1개 값)이다. 서비스별로 다른 값은 제공 서비스 목록과 질문지 체크뿐이다. | 확인(SSR 구조) | [L2-02](#s82) · [L2-04](#s84) |
| SOOMGO-C106 | SOOMGO-P08.1 | 나가기 확인창은 화면마다 버튼 배치가 다르다: 질문지는 [나가기]가 주 버튼, 활동 가능 범위는 [계속하기]가 주 버튼. 자동화 시 라벨로 찾아야 한다. | 확인 | [L2-02](#s82) · [L2-04](#s84) |
| SOOMGO-C107 | SOOMGO-P06.1 | 내 소개 편집의 [저장]은 활동명·한 줄 소개·연락 시간·직원 수·링크 전체를 한 번에 PUT한다(body nickName,intro,basic,additional,links). 활동명·한 줄 소개를 비워도 서버가 받아들인다(200). 등록 대행 시 빈 값이 그대로 공개되므로 클라이언트에서 막아야 한다. | 확인(승인 실행·원복) | [L2-08](#s810r) |
| SOOMGO-C108 | SOOMGO-P06 | 프로필 값은 화면별로 다른 범위만 PUT /v2/user/{id}/profile로 보낸다: 활동 범위 {basic}, 상세 설명 {serviceDescription}, 내 소개 {nickName,intro,basic,additional,links}. 활동 범위 전국 = distance 1000. | 확인 | [L2-08](#s810r) |

## 5. 카테고리 1→2→3 대응표

> **2차 보완:** 레슨 관련 표시 대분류 2개 전체(306 서비스)와 식별 규칙은 [8-6](#s86), JSON `category_mapping.rows` 412행. 아래 표는 12/14 공개 예상금액 기준 기록이다.

2026-12-14 조회 기준 · 고수 프로필 제공 서비스의 1→2→3 전체는 미확인. 공개 예상금액은 교차 대조 범위.

이용자 공개 예상금액 카탈로그의 음악 구역만 전부 목록화. 공급자 관리 팝업의 전체 트리·ID·승인 제약과 동치 미확인.

| 1차 | 2차 | 3차 | 확인한 코드 | 근거 |
| --- | --- | --- | --- | --- |
| 미확인 | 음악 | 보컬 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 랩 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 디제잉 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 미디/컴퓨터작곡 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 시창청음/화성학 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 작곡/편곡 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 작사 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 음향/레코딩 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 비트박스 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 지휘 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 성악 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 성우 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 판소리 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 미확인 | 음악 | 아쟁 레슨 | 미확인 → 미확인 → 미확인 | CAT |
| 이사/청소 | 이사 | 국내 이사 | 미확인 → 미확인 → 미확인 | S04 |
| 미확인 | 미확인 | 보컬 공연 | 미확인 → 미확인 → 미확인 | S05 · S07 |

판매자 화면과 공개 조회 코드의 범위가 일치하는지 확인되기 전에는 확인하지 못한 ID를 변환값으로 사용하지 않는다.

## 6. 근거와 정의 연결

| R05 재판독 단계 | 재사용 위치 | 대응하는 정의 |
| --- | --- | --- |
| [S01](R05-SOOMGO-CLICK-FLOW-20261214.md#s01) | [1-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) | SOOMGO-P01, SOOMGO-P06, SOOMGO-T010 |
| [S02](R05-SOOMGO-CLICK-FLOW-20261214.md#s02) | [1-2-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) | SOOMGO-P06, SOOMGO-P06.1, SOOMGO-T011 |
| [S03](R05-SOOMGO-CLICK-FLOW-20261214.md#s03) | [2-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) | SOOMGO-P06, SOOMGO-P07, SOOMGO-T019 |
| [S04](R05-SOOMGO-CLICK-FLOW-20261214.md#s04) | [2-1 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) | SOOMGO-P07, SOOMGO-P07.1, SOOMGO-T021 |
| [S05](R05-SOOMGO-CLICK-FLOW-20261214.md#s05) | [2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) | SOOMGO-P07.1, SOOMGO-P07.1.1, SOOMGO-T027, SOOMGO-P07.1.1-F01, SOOMGO-C04 |
| [S06](R05-SOOMGO-CLICK-FLOW-20261214.md#s06) | [2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) | SOOMGO-P07.1.1, SOOMGO-P07.1.2, SOOMGO-T022, SOOMGO-P07.1.1-F02, SOOMGO-C05 |
| [S07](R05-SOOMGO-CLICK-FLOW-20261214.md#s07) | [2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) | SOOMGO-P07.1.1, SOOMGO-T028, SOOMGO-P07.1.1-F02, SOOMGO-C03, SOOMGO-C04 |
| [S08](R05-SOOMGO-CLICK-FLOW-20261214.md#s08) | [2-2 영상](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) | SOOMGO-P07.1.1, SOOMGO-T029, SOOMGO-P07.1.1-F02, SOOMGO-C03, SOOMGO-C04 |

| 근거 ID | 출처와 범위 |
| --- | --- |
| MODEL | [R01 크몽 통합본 공통 형식](https://github.com/ik-e/chaja-you/blob/6e6850565e62aeb4ab2884379759c85be9ab7571/docs/artifacts/research/R01-KMONG-PLATFORM-REFERENCE-20261214.md) |
| RULES | [프로젝트 레퍼런스 정의와 검증 기준](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R01 | [R01 플랫폼 초안. R03 관측 조건·경로 대조](https://github.com/ik-e/chaja-you/blob/1ffc9db11995aa3d6ba9ad227e7ad8ddf131891d/docs/artifacts/research/platform-reference-20261212/page-crud/r03-based-20261214/soomgo.json) |
| R3FLOW | [R03 기존 전이도](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/soomgo/01-page-flow.md) |
| R3 | [R03 기존 페이지·조건·전이](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/soomgo/02-page-transition.md) |
| R3F | [R03 기존 입력 필드와 제약](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/soomgo/03-input-constraints.md) |
| R3E | [R03 기존 정의별 근거 색인](https://github.com/ik-e/chaja-you/blob/99f66b7abea03d2efabf7e4f80a0f1e7ff2b3f97/docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/soomgo/04-evidence.md) |
| R5 | [R05 이전 페이지 레퍼런스. 당시 팀 자료의 종합](R05-SOOMGO-PLATFORM-REFERENCE-20261214.json) |
| R5N | [R05 당시 읽기 요청 기록](R05-NETWORK-API-OBSERVATION-20261211.md?plain=1#L76) |
| R4 | [R04 기존 요구/응답·정적 관측. 전송 추정과 별도](../../members/R04/workspace/2026-12-09_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%97%B0%EA%B3%84_API_DB_%EC%97%AD%EB%B6%84%EC%84%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_%EA%B3%B5%EA%B0%9C%EB%B3%B8.md?plain=1#L375) |
| PREP | [숨고 공식 고수 가입과 필수인증 구분](https://help.soomgo.com/hc/ko/articles/360043519391) |
| GUIDE | [숨고 공식 제공 서비스·요청 수신·제거·대표 제한](https://help.soomgo.com/hc/ko/articles/360045393371) |
| CAT | [숨고 공개 예상금액 카탈로그 음악 구역. 고수 등록 폼의 입력 ID는 별도](https://soomgo.com/prices) |
| S01 | [R05 기존 영상 1-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) |
| S02 | [R05 기존 영상 1-2-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) |
| S03 | [R05 기존 영상 2-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) |
| S04 | [R05 기존 영상 2-1의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) |
| S05 | [R05 기존 영상 2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| S06 | [R05 기존 영상 2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| S07 | [R05 기존 영상 2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| S08 | [R05 기존 영상 2-2의 전후 프레임 재판독](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) |
| E001 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L115) |
| E002 | [R05 1-1 00:00–00:09](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:00–00:09 |
| E003 | [R04 11/24 고수 홈](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L19) |
| E004 | [R04 12/10 변경·공개 조회·복구 구간표](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EC%88%A8%EA%B3%A0_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L78) |
| E005 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L116) |
| E006 | [R05 1-1 00:02–00:09](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:02–00:09 |
| E007 | [R04 11/24 고객↔고수 모드 전환](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L31) |
| E008 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L117) |
| E009 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L118) |
| E010 | [R05 1-1 00:01–00:11.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:01–00:11.50 |
| E011 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L119) |
| E012 | [R05 1-1 00:02–00:11.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:02–00:11.50 |
| E013 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L120) |
| E014 | [R01 숨고 통합 검토](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| E015 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L121) |
| E016 | [R05 1-1 00:08–00:16.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:08–00:16.50 |
| E017 | [R04 11/24 요청·견적](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L184) |
| E018 | [R04 요청·견적 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/15_requests_received_quotes.png) |
| E019 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L122) |
| E020 | [R05 1-1 00:11.50–00:29.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:11.50–00:29.50 |
| E021 | [R05 1-2-1 00:00–00:34.10](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) · 1-2-1 00:00–00:34.10 |
| E022 | [R05 2-1 00:00–00:05](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) · 2-1 00:00–00:05 |
| E023 | [R05 NW-SG-01 GET 관측](R05-NETWORK-API-OBSERVATION-20261211.md?plain=1#L76) |
| E024 | [R04 12/11 동일 값 재저장 구간표](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%EC%88%A8%EA%B3%A0_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L67) |
| E025 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L123) |
| E026 | [R05 1-2-1 00:03–00:14](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) · 1-2-1 00:03–00:14 |
| E027 | [R05 입력·화면 전이 관측](R05-LESSON-REGISTRATION-CROSSCHECK-20261210.md?plain=1#L252) |
| E028 | [R04 12/10 영상 · 변경 00:03–00:27 / 저장·반영 00:44–01:01 / 복구 01:01–01:22](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_%EC%88%A8%EA%B3%A0_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) |
| E029 | [R04 12/11 PUT 200과 결과 확인 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%EC%88%A8%EA%B3%A0_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L47) |
| E030 | [R04 내 소개 편집 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/02_intro_modal_open.png) |
| E031 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L124) |
| E032 | [R05 1-2-3 00:00–00:11.90](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-3_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%83%81%EC%84%B8_%EC%84%A4%EB%AA%85_%ED%8E%B8%EC%A7%91.mp4) · 1-2-3 00:00–00:11.90 |
| E033 | [R04 12/11 영상 · 소개 00:06–00:17 / 상세 설명 00:17–00:40 / 미리보기 00:40–00:57 / 별도 가격 화면 00:57–01:18](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%EC%88%A8%EA%B3%A0_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4) |
| E034 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L125) |
| E035 | [R05 1-2-2 00:00–00:04.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-2_%EA%B2%BD%EB%A0%A5_%EC%9E%85%EB%A0%A5_%ED%99%94%EB%A9%B4.mp4) · 1-2-2 00:00–00:04.50 |
| E036 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L126) |
| E037 | [R05 1-2-1 00:21–00:28](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) · 1-2-1 00:21–00:28 |
| E038 | [R05 2-1 00:00–00:02](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) · 2-1 00:00–00:02 |
| E039 | [R04 11/24 활동 지역·이동 반경](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L195) |
| E040 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L127) |
| E041 | [R05 1-1 00:17–00:21](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:17–00:21 |
| E042 | [R04 11/24 포트폴리오](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L203) |
| E043 | [R04 포트폴리오 진입 팝업 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/17_portfolio_settings.png) |
| E044 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L128) |
| E045 | [R05 1-2-1 00:28–00:34.00](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) · 1-2-1 00:28–00:34.00 |
| E046 | [R05 1-1 00:16–00:21](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-1_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4) · 1-1 00:16–00:21 |
| E047 | [R04 11/24 프로필 허브](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L75) |
| E048 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L129) |
| E049 | [R05 2-1 00:00–00:07.25](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) · 2-1 00:00–00:07.25 |
| E050 | [R04 11/24 제공 서비스 목록·추가](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L105) |
| E051 | [R04 미디/컴퓨터작곡 레슨 목록 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/08_profile_services_page.png) |
| E052 | [R03 R05 영상 재판독 · 00:04–00:16.50](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md?plain=1#L30) |
| E053 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L130) |
| E054 | [R05 2-1 00:04–00:07.25](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-1_%EC%A0%9C%EA%B3%B5_%EC%84%9C%EB%B9%84%EC%8A%A4%EC%99%80_%EC%84%9C%EB%B9%84%EC%8A%A4_%EC%B6%94%EA%B0%80_%EC%A7%84%EC%9E%85.mp4) · 2-1 00:04–00:07.25 |
| E055 | [R05 2-2 00:00–00:16.70](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) · 2-2 00:00–00:16.70 |
| E056 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L131) |
| E057 | [R05 2-2 00:02–00:15.50](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) · 2-2 00:02–00:15.50 |
| E058 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L132) |
| E059 | [R05 2-2 00:05–00:11](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/2-2_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EA%B2%80%EC%83%89%EA%B3%BC_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4) · 2-2 00:05–00:11 |
| E060 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L133) |
| E061 | [R04 11/24 미디 질문지 세부 보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L140) |
| E062 | [R04 미디/컴퓨터작곡 레슨 질문지 상단 캡처](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/11_service_detail_configuration_full.png) |
| E063 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L134) |
| E064 | [R05 1-2-1 00:10–00:19](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EC%88%A8%EA%B3%A0/1-2-1_%EB%82%B4_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91%EA%B3%BC_%ED%94%84%EB%A1%9C%ED%95%84_%EB%AF%B8%EB%A6%AC%EB%B3%B4%EA%B8%B0.mp4) · 1-2-1 00:10–00:19 |
| E065 | [R04 변경값 공개 프로필 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/09_preview_public_profile_after.png) |
| E066 | [R04 복구값 공개 프로필 캡처](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/12_restore_verified_public.png) |
| E067 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L135) |
| E068 | [R05 체크리스트 원행](R05-PAGE-TRANSITION-CHECKLIST-20261214.md?plain=1#L136) |
| E069 | [R04 11/24 스마트견적](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-11-24_%EC%88%A8%EA%B3%A0_%EA%B3%A0%EC%88%98%EC%A0%84%ED%99%98_%EB%B0%8F_%EB%93%B1%EB%A1%9D%EC%A0%88%EC%B0%A8_%ED%99%94%EB%A9%B4%EC%8A%A4%ED%81%AC%EB%A6%B0%EC%83%B7_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L176) |
| E070 | [R04 연락 시간 24개 선택지](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EC%88%A8%EA%B3%A0_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md?plain=1#L136) |
| E071 | [R04 상세 설명 30자 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_%EC%88%A8%EA%B3%A0_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md?plain=1#L80) |

### 로그인 화면에서 확인한 근거

2026-12-15 09:21–09:26 KST에 경로를 다시 클릭하여 개인정보를 먼저 가린 전후 스크린샷 6쌍을 추가했다. 직전 이미지의 빨간 테두리는 클릭 위치다.

| 단계 | 확인 방식 | 연결 정의 |
| --- | --- | --- |
| [S09](R05-SOOMGO-CLICK-FLOW-20261214.md#s09) | [클릭 전](soomgo-click-flow-20261214/S09-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S09-2after.jpg) · 화면 문구와 주소 | SOOMGO-P01, SOOMGO-P06, SOOMGO-T010 |
| [S10](R05-SOOMGO-CLICK-FLOW-20261214.md#s10) | [클릭 전](soomgo-click-flow-20261214/S10-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S10-2after.jpg) · 화면 문구와 주소 | SOOMGO-P06, SOOMGO-P06.1, SOOMGO-T011 |
| [S11](R05-SOOMGO-CLICK-FLOW-20261214.md#s11) | [클릭 전](soomgo-click-flow-20261214/S11-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S11-2after.jpg) · 화면 문구와 주소 | SOOMGO-P06.1, SOOMGO-P06, SOOMGO-T031 |
| [S12](R05-SOOMGO-CLICK-FLOW-20261214.md#s12) | [클릭 전](soomgo-click-flow-20261214/S12-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S12-2after.jpg) · 화면 문구와 주소 | SOOMGO-P06, SOOMGO-P07, SOOMGO-T019 |
| [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) | [클릭 전](soomgo-click-flow-20261214/S13-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S13-2after.jpg) · 화면 문구와 주소 | SOOMGO-P07, SOOMGO-P07.1, SOOMGO-T021 |
| [S14](R05-SOOMGO-CLICK-FLOW-20261214.md#s14) | [클릭 전](soomgo-click-flow-20261214/S14-1before.jpg) · [클릭 후](soomgo-click-flow-20261214/S14-2after.jpg) · 화면 문구와 주소 | SOOMGO-P07.1, SOOMGO-P07, SOOMGO-T032 |

## 7. 미확인 범위와 검증

| 항목 | 부족한 정보 | 이유 | 근거 |
| --- | --- | --- | --- |
| 카테고리 저장 유효성 | 선택한 분류로 실제 저장했을 때 수락·반영 여부(실행 확인 필요 목록) | 2차 보완에서 카테고리 전체·선택값은 확인(8-4/8-6). 남은 것은 저장 시 서버의 분류 수락. | CAT · R5N |
| 새 대상·쓰기·제거 실행 | 외부 쓰기 결과와 상태·실패 분기의 재조회. 기존 보고가 있는 값은 해당 계정·사례에 한정. | 이번 작업의 실행 범위는 읽기. 저장·다음·삭제·인증을 실행한 새 근거가 없음. | R5 · R01 |
| 2차 보완 이후 남은 미확인 | execution_required_20261215 X01~X07 | 외부 저장·삭제·계정 모드 변경은 승인 없이 실행하지 않음(R01 규칙). | R01 |

페이지 30개(URL 미확인 2개) · 전이 49개 · 입력/값 정의 46개. 전이 판정은 live 28개 · team 11개 · partial 4개 · unknown 6개. 미확인 항목 전체는 [8-12](#s811).


## 8. 2차 보완 상세 (2026-12-15)

R01 12/15 피드백 반영분이다. 로그인된 기존 고수 계정에서 **읽기만** 했다(클릭·DOM·SSR 구조). 저장·등록·삭제·고객 전환은 하지 않았고, 건드린 폼은 [나가기] 또는 페이지 이탈로 폐기했다. 판정: **확인**(이번 DOM·UI 실측) · **보고**(기존 팀 자료) · **추정**(근거에서 유도, 미실행) · **미확인**(실행 확인 필요 목록 8-8).

<a id="s81"></a>
### 8-1. 제공 서비스 목록과 식별값 — 확인

| 항목 | 내용 |
| --- | --- |
| 화면 | `https://soomgo.com/profile/services` 제목 '제공 서비스' · 안내 "서비스별 세부 항목을 설정하면 조건에 맞는 요청을 우선 받을 수 있어요." |
| 행 구성 | 서비스명 / 상태 "세부 항목 설정됨\|미설정 · 요청 받는 중" / 연필 버튼(세부 항목) / 휴지통 버튼(삭제) |
| 행 → 서비스 id | SSR `__NEXT_DATA__` queryKey `["my-profile",{userId},"detail"]` 의 `services[]` 순서와 화면 행 순서가 같다(관측 3건). 화면에는 id가 없다. |
| `services[]` 항목 | `id, name, slug, isForceAuth, isForceLicense, category1{id,name,slug}, category2{id,name,slug}` |
| 관측 예 | 46 랩 레슨(slug 랩, 미설정) · 251 보컬 레슨(slug 보컬, 설정됨, 대표 서비스) · 651 반려견 산책(레슨 범위 밖) |
| 추천 서비스 칩 | 13개(+음향/레코딩 레슨 등). 누르면 바로 추가될 수 있어 **미클릭** → X02 |
| 연필 버튼 | 행 안 **첫 번째** 아이콘 버튼(텍스트·aria-label 없음). 두 번째는 휴지통이며 **둘 다 class `css-bvcadb`** → class만으로 고르면 휴지통이 잡힌다. 대상 서비스는 **행 순서**로 식별 |

캡처: [연필 위치](soomgo-supplement-20261215/s2-01-services-pencil.jpg)

<a id="s82"></a>
### 8-2. 서비스별 질문지(세부 항목) — 확인

- 진입: 행의 연필 → **URL 변화 없음**, 같은 화면 모달. 제목 = 서비스명. 본문 "세부 항목을 선택해 주세요 / 우선 받고 싶은 요청을 선택해 주세요 / 선택한 항목에 맞는 고객 요청을 우선 받을 수 있어요. 선택하지 않은 항목의 요청도 계속 받아요."
- 입력: 모든 문항이 **체크박스 복수 선택**. `value` = 숫자 코드, `name` 없음, `id` 동적, `required` 없음 → **0개 선택 저장도 허용됨(확인, 8-10)**. 0개로 저장하면 행이 "세부 항목 미설정"이 된다.
- [저장하기] `button[type=submit]`: 처음 비활성 → 체크를 바꾸면 활성(원래대로 되돌려도 활성 유지).
- 닫기: 변경 없음 → 바로 닫힘 / 변경 있음 → 확인창 "변경된 내용은 저장되지 않고 사라져요 · 정말 나가시겠어요?" **[나가기]**(주 버튼, 폐기) · 계속하기.
- 기존 P08 필드 7개(사용 프로그램·Logic Pro·건반 연주 …)는 미디/컴퓨터작곡 레슨(594 **추정**)의 사례라 고정 필드에서 빼고 `reclassified_20261215`로 옮겼다.

**보컬 레슨 (service 251, 세부 항목 설정됨)** — 코드는 화면 순서대로 적었다.

| # | 문항 | 선택지(코드 라벨) |
| --- | --- | --- |
| Q1 | 레슨받는 목적이 무엇인가요? | 1 취미 · 2 음치 탈출 · 4 오디션 준비 · 5 음반 준비 · 3 입시 준비 |
| Q2 | 어떤 레슨 형태를 원하시나요? | 1 개인 레슨 · 2 그룹 레슨 · 4 온라인/화상 레슨 · 3 학원 |
| Q3 | 어떻게 진행하기 원하시나요? | 1 어떤 방식이든 상관없어요. · 2 고수가 있는 곳으로 갈게요. · 3 제가 있는 곳으로 와주세요. · 4 온라인/화상 수업 원해요. |
| Q4 | 레슨생의 연령대는 어떻게 되나요? | 1 10대 미만 · 2 10대 · 3 20대 · 4 30대 · 5 40대 · 6 50대 이상 |
| Q5 | 레슨생의 성별은 무엇인가요? | 1 남자 · 2 여자 |
| Q6 | 선호하는 고수의 성별이 있나요? | 1 남 · 2 여 |

**랩 레슨 (service 46, 세부 항목 미설정)**

| # | 문항 | 선택지(코드 라벨) |
| --- | --- | --- |
| Q1 | 레슨을 받는 목적이 무엇인가요? | 1 취미 · 2 입시 준비 · 3 오디션 준비 · 4 음반 준비 |
| Q2 | 레슨생의 연령대는 어떻게 되나요? | 1 10대 미만 · 2 10대 · 3 20대 · 4 30대 · 5 40대 · 6 50대 이상 |
| Q3 | 레슨생의 성별은 무엇인가요? | 1 남자 · 2 여자 |
| Q4 | 어떻게 진행하기 원하시나요? | 1 온라인/화상 수업 원해요. · 2 제가 있는 곳으로 와주세요. · 3 고수가 있는 곳으로 갈게요. · 4 어떤 방식이든 상관없어요. |

**변환 규칙(확인):** 문항 수(보컬 6·랩 4), 문구, 코드 순서가 서비스마다 다르다. '온라인/화상'은 보컬 Q3=4, 랩 Q4=1. 변환 테이블은 `(service_id, 문항, 코드)` 단위로 둔다. JSON `service_questionnaires`에 같은 내용이 있다.
**추정:** 문구가 고객 요청서 문체와 같아 고객 견적 요청 질문에서 파생된 것으로 보인다 → X04에서 대조.

캡처: [보컬 질문지](soomgo-supplement-20261215/s2-02-questionnaire-vocal.jpg) · [나가기 확인](soomgo-supplement-20261215/s2-03-leave-confirm.jpg) · [랩 질문지](soomgo-supplement-20261215/s2-04-questionnaire-rap.jpg)

<a id="s83"></a>
### 8-3. 프로필 공통 정보 vs 서비스별 정보 — 확인

| 구분 | 값 | 식별 |
| --- | --- | --- |
| 프로필 공통(계정당 1개) | 활동명, 한 줄 소개(intro), **서비스 상세 설명(serviceDescription — 서비스별 아님)**, 활동 지역(addr1·addr2·lat·lng), 활동 범위(distance), 연락 시간(callStartTm·callEndTm, 미설정 -1), 결제 수단(1 숨고페이·2 카드결제·3 계좌이체·4 현금결제), 직원 수(staffs), 총 경력(career), 질문답변 5개(고정 질문 id 1~5), 링크 6종, 경력·학력 목록, 사진·동영상, 자격증 | 로그인 계정 |
| 서비스별 | 제공 여부, 세부 항목(질문지 체크), 대표 서비스(mainService 1개) | `services[].id` (+slug) |

완성도 점수(`requiredFillItemsScore`): default 5 · mainService 5 · profileImgUrl 5 · mediaUrls 10 · intro 5 · serviceDescription 10 · basic.selfCert 5 · basic.paymentMethod 5 · qna 10 · review 10 · settlement 10 · portfolio 10 · careerEducation 10.

<a id="s84"></a>
### 8-4. 프로필 하위 폼 — 확인(DOM) / 미확인(서버 검증)

프로필 행은 `a`·`button`이 아니라 **div 클릭**이다. 경력·학력은 별도 URL, 나머지는 같은 URL 모달.

| 화면 | URL·형태 | 필드(식별 · 제약) |
| --- | --- | --- |
| 내 소개 편집 | /profile 모달 | 활동명 `input name=nickName` 30자 · 한 줄 소개 `textarea name=introduce` 80자 · 연락 시작/종료 커스텀 선택 24개(오전 12시~오후 11시) · 직원수 10개(1명(본인포함)~50명) · 링크 6개 `input`(name·maxlength 없음, placeholder mywebsite.com / facebook.com / x.com / instagram.com / blog.naver.com / story.kakao.com) · [저장] 처음 비활성 · required 속성 없음 |
| 서비스 상세 설명 | /profile 모달 | `textarea`(name·maxlength 없음) placeholder "최소 30자 이상 입력해 주세요" · 카운터 "현재 n자" · TIP 200자 이상 · [저장하기] 처음 비활성 · **29자도 저장됨 — 30자 최소는 안내뿐**(확인, 8-10) |
| 경력 | `/profile/career` | 총 경력 기간 select(-1, 1~40년) · 경력사항 n/10 · [+ 추가하기] → 모달: 경력 타이틀* `name=title` 20자 · 시작 연월* 연(2026~1960)+월 · 종료 연월* + '현재 진행 중' · 상세 설명 `textarea name=description` 40자 · [등록] 처음 비활성 |
| 학력 | `/profile/education` | 학력 n/10 · [추가하기] → 모달: 학교명* `name=school` 50자 · 전공명 `name=major` 20자 · 입학 연월* 연(2027~1960)+월 · 졸업 연월* + '현재 재학 중' · 증빙 자료 `input type=file` · [등록] |
| 활동 가능 범위 | /profile 모달 | `input type=range` 0~12 ↔ 2·5·10·15·20·25·30·35·40·50·75·100Km·전국. API distance=km(10 ↔ 단계 2), **전국 = 1000**(확인, 8-10) |

복합 제약(확인): 연도를 고르기 전 월 목록은 비어 있다 · 졸업 연도는 입학 연도 이상으로 좁혀진다(입학 2020 → 졸업 2026~2020) · 나가기 확인창은 화면마다 버튼 배치가 다르다(질문지: [나가기]가 주 버튼 / 활동 범위: [계속하기]가 주 버튼) → 자동화는 라벨로 찾을 것.

<a id="s85"></a>
### 8-5. 서비스 추가 모달 ↔ 공개 카테고리 — 확인(음악이론/보컬) / 부분(나머지)

- /profile/services → [서비스 추가] → 같은 URL 모달. 검색 `input`(placeholder '서비스를 빠르게 찾아보세요') · 대분류 탭 11개 · 중분류 · 서비스 행(커스텀 체크, `input` 없음) · '선택한 서비스 n/20'(기등록 포함, ⓧ 제거) · [등록하기] 처음 비활성.
- 취미/자기계발 탭의 중분류 19개 이름·순서가 공개 `/categories`와 같다. 음악이론/보컬 12개 서비스(보컬, 미디/컴퓨터작곡, 성악, 작곡/편곡, 랩, 시창청음/화성학, 음향/레코딩, 디제잉, 작사, 성우, 지휘, 비트박스)는 이름·순서까지 같다. 탭 전체 항목 수 233~235(텍스트 추출 경계 차이)로 공개 233과 사실상 같다.
- 캡처: [서비스 추가 모달](soomgo-supplement-20261215/s2-05-add-service-modal.jpg)

<a id="s86"></a>
### 8-6. 공개 카테고리 전체 트리 — 확인

- 표시 대분류 11개: 59 이사/청소 · 61 설치/수리 · 58 인테리어 · 63 외주 · 57 이벤트/뷰티 · 56 취업/직무 · **55 과외**(slug 과외A) · **54 취미/자기계발**(slug 취미-자기계발A) · 64 자동차 · 62 법률/금융 · 60 기타
- URL: `/categories/{c1Slug}` → 중분류 → 서비스 → 서비스 링크 `/hire/{serviceSlug}`
- 레슨 관련 2개 대분류 전수: 취미/자기계발 19 중분류 233행, 과외 11 중분류 179행, 같은 서비스가 양쪽에 중복 106개, **합집합 306개**.
- **표시 분류와 내부 분류는 다르다:** 보컬 레슨 251은 표시상 54>211 음악이론/보컬과 55>228 음악 두 곳, 프로필 내부 분류는 c1 29 '레슨' / c2 66 '음악이론/보컬'. → **변환·등록 키는 서비스 id(+slug)**, 표시 분류 id는 탐색용.
- 전체 행(대분류 id, 중분류 id, 서비스 id, 이름)은 JSON `category_mapping.rows` 412행. 아래는 축약본(′ = ' 레슨'·' 과외'·' 강습' 생략).

<details><summary>취미/자기계발(54) 19개 중분류 · 233행</summary>

- **악기** (209): 9 기타′, 13 바이올린′, 32 피아노/키보드′, 10 드럼′, 8 플룻′, 19 베이스기타′, 25 첼로′, 27 클라리넷′, 18 비올라′, 23 오보에′, 11 리코더′, 17 바순′, 29 트럼펫′, 20 색소폰′, 12 우쿨렐레′, 22 오르간′, 26 콘트라베이스′, 35 호른′, 30 트롬본′, 28 타악기′, 24 오카리나′, 33 하모니카′, 34 하프′, 36 튜바′, 1389 칼림바′, 21 아코디언′, 31 팬플룻′, 16 만돌린′
- **음악이론/보컬** (211): 251 보컬′, 594 미디/컴퓨터작곡′, 48 성악′, 426 작곡/편곡′, 46 랩′, 53 시창청음/화성학′, 599 음향/레코딩′, 683 디제잉′, 914 작사′, 49 성우′, 51 지휘′, 257 비트박스′
- **미술/드로잉** (218): 1161 디지털드로잉′, 427 소묘/드로잉′, 429 만화/웹툰/애니′, 983 아동미술′, 428 미술회화′, 115 동양화′, 114 팝아트′, 123 조소′
- **취업 준비 컨설팅** (223): 421 이력서/자소서 컨설팅, 423 면접 컨설팅, 404 스피치 컨설팅, 681 취업 컨설팅, 1245 포트폴리오 컨설팅, 899 커리어 컨설팅, 422 인적성/필기시험 컨설팅, 898 해외취업 컨설팅
- **사진/영상** (225): 431 영상 촬영/편집′, 430 사진촬영/편집′
- **구기 스포츠** (213): 101 축구′, 90 농구′, 72 골프′, 97 야구′, 103 테니스′, 94 볼링′, 93 배드민턴′, 73 당구′, 102 탁구′, 99 족구′, 96 스쿼시/라켓볼′, 92 배구′, 1515 하키′
- **댄스** (210): 56 방송댄스′, 435 스트릿댄스′, 55 발레′, 65 한국무용′, 66 현대무용′, 15 댄스스포츠′, 1249 라인댄스′, 952 얼반댄스′, 57 밸리댄스′, 601 아르헨티나탱고′, 58 살사댄스′, 62 줌바댄스′, 64 폴댄스′, 61 재즈댄스′, 63 탭댄스′, 1300 바차타댄스′, 405 훌라댄스′, 59 스윙댄스′, 1220 플라멩코댄스′
- **투자/N잡** (222): 668 주식′, 1202 재테크/부동산′, 1266 구매대행′, 1271 암호화폐′, 1239 선물′, 1339 파워블로거′, 1436 공유숙박 컨설팅(셰어/게스트하우스 등), 1162 국내오픈마켓 컨설팅, 994 유튜브크리에이터′, 391 공인중개사 준비, 1163 해외오픈마켓 컨설팅
- **연기/마술** (212): 70 연기′, 69 뮤지컬′, 1236 연출′, 68 마술′
- **피트니스** (215): 88 퍼스널트레이닝(PT), 664 필라테스, 85 요가, 1292 영양/식단 관리, 799 음악 줄넘기, 1313 스포츠지도사 준비, 1424 건강운동관리사 준비, 677 크로스핏, 83 스피닝, 1349 에어로빅′
- **스포츠** (216): 95 수영′, 91 마라톤/육상′, 1224 자전거/사이클′, 596 스케이트보드′, 669 인라인스케이트′, 87 클라이밍/암벽등반′, 100 체조′, 84 승마′, 1287 양궁/국궁′, 1238 사격′
- **취미/생활** (224): 432 글쓰기′, 667 게임′, 441 타로카드′, 424 바둑′, 1192 글씨교정′, 1232 낚시′, 425 체스′, 1281 포커′, 1433 서예′, 1206 큐브′, 1279 다도′, 657 수어′, 1218 드론′, 1237 다트′, 1262 저글링′, 1305 장기′
- **요리/조리** (220): 153 베이킹′, 152 커피′, 419 요리/조리′, 655 칵테일′, 654 와인′, 1263 차(Tea)′, 1359 위스키′, 1267 푸드카빙′, 1255 전통주′, 1252 수제맥주′, 1431 초콜릿′
- **공예** (219): 436 뜨개질/위빙′, 437 바느질/재봉틀′, 144 천연비누/화장품′, 663 플라워/꽃꽂이′, 440 도자공예′, 1191 라탄공예′, 439 디퓨저/향수′, 126 가죽공예′, 143 캘리그라피′, 1432 레진아트′, 446 가구/목공예′, 447 금속/악세사리공예′, 1398 업사이클링′, 590 풍선아트′, 1221 LED플라워′, 1211 매듭공예′, 438 캔들/석고공예′, 140 자수′, 979 마크라메′, 1210 펠트공예′, 142 종이공예′, 1350 미니어처′, 1355 클레이아트′, 129 냅킨/포크아트′, 139 유리공예′, 133 리본/포장공예′, 1356 마카쥬′, 666 샌드아트′, 1259 네온공예′, 1440 스트링아트′
- **계절 스포츠** (217): 108 스노우보드′, 593 프리다이빙′, 110 스키′, 673 스쿠버다이빙′, 111 아이스스케이트′, 931 스노클링′, 658 웨이크보드′, 674 서핑′, 679 수상스키′, 598 요트′, 946 패들보드(SUP)′, 1438 카누/카약′
- **패션/미용** (221): 387 뷰티/미용′, 908 패션디자인′, 1251 모델′, 910 퍼스널쇼퍼, 1435 타투이스트 준비, 1299 퍼스널컬러자격증 준비
- **격투 스포츠** (214): 81 복싱′, 77 태권도′, 911 종합격투기′, 76 주짓수′, 104 펜싱′, 74 검도′, 442 킥복싱/무에타이′, 918 호신술′, 75 유도′, 78 합기도′, 659 공수도(가라데)′, 591 중국무술′, 261 파쿠르′, 592 쌍절곤′, 416 택견′
- **국악** (208): 7 가야금′, 44 해금′, 37 거문고′, 39 대금′, 38 단소′, 40 사물놀이′, 47 민요′, 42 피리′, 54 판소리′, 41 아쟁′, 43 태평소′, 1276 정가′, 1275 소금′, 1282 생황′
- **기타 취미/자기계발** (226): 600 사주/명리학′, 597 정리정돈/수납′, 1212 농사′, 1400 인테리어 기술교육

</details>

<details><summary>과외(55) 11개 중분류 · 179행</summary>

- **국내 입시** (233): 248 검정고시′, 407 과학′, 409 국어′, 1258 논문 컨설팅, 448 논술′, 1399 대학원입시 컨설팅, 876 대학입시 컨설팅, 883 대학입시자소서 컨설팅, 408 사회′, 1274 속독′, 406 수학′, 617 영어′, 1394 자기주도학습 코칭, 595 주산/암산′, 1209 체대입시 준비, 1264 토론′, 893 편입′, 249 한문′
- **유학 준비** (236): 904 ACT′, 905 AP′, 630 EJU′, 913 GED′, 901 GMAT′, 900 GRE′, 1269 IB′, 1380 LSAT′, 881 유학 컨설팅
- **영어** (237): 1201 G-TELP′, 636 IELTS′, 643 OPIc′, 902 SAT′, 641 TEPS′, 642 TOEFL′, 646 TOEIC/speaking/writing′, 878 비즈니스 영어, 933 화상영어/전화영어 회화
- **제2외국어** (235): 629 DELE′, 632 DELF/DALF′, 633 FLEX′, 634 HSK′, 637 JLPT′, 638 JPT′, 639 SJPT′, 640 TCF′, 676 TORFL′, 644 TSC′, 1309 ZD′, 656 네덜란드어′, 607 독일어(독어)′, 608 라틴어′, 609 러시아어′, 610 몽골어′, 611 베트남어′, 880 비즈니스 일본어, 879 비즈니스 중국어, 613 스와힐리어′, 614 스웨덴어′, 615 스페인어′, 616 아랍어′, 618 이탈리아어′, 1352 인도네시아어/말레이시아어′, 619 일본어(일어)′, 620 중국어′, 621 체코어′, 622 태국어′, 623 터키어′, 624 포르투갈어′, 625 폴란드어′, 626 프랑스어(불어)′, 627 헝가리어′, 1408 히브리어′, 628 힌디어′
- **미술** (232): 115 동양화′, 1161 디지털드로잉′, 429 만화/웹툰/애니′, 428 미술회화′, 1433 서예′, 427 소묘/드로잉′, 123 조소′, 114 팝아트′
- **음악** (228): 7 가야금′, 37 거문고′, 9 기타′, 38 단소′, 39 대금′, 10 드럼′, 683 디제잉′, 46 랩′, 11 리코더′, 16 만돌린′, 594 미디/컴퓨터작곡′, 47 민요′, 17 바순′, 13 바이올린′, 19 베이스기타′, 251 보컬′, 18 비올라′, 257 비트박스′, 40 사물놀이′, 20 색소폰′, 1282 생황′, 48 성악′, 49 성우′, 1275 소금′, 53 시창청음/화성학′, 41 아쟁′, 21 아코디언′, 22 오르간′, 23 오보에′, 24 오카리나′, 12 우쿨렐레′, 599 음향/레코딩′, 426 작곡/편곡′, 914 작사′, 1276 정가′, 51 지휘′, 25 첼로′, 1389 칼림바′, 26 콘트라베이스′, 27 클라리넷′, 28 타악기′, 43 태평소′, 36 튜바′, 29 트럼펫′, 30 트롬본′, 54 판소리′, 31 팬플룻′, 8 플룻′, 42 피리′, 32 피아노/키보드′, 33 하모니카′, 34 하프′, 44 해금′, 35 호른′
- **체육** (231): 72 골프′, 90 농구′, 91 마라톤/육상′, 92 배구′, 93 배드민턴′, 94 볼링′, 1238 사격′, 95 수영′, 84 승마′, 111 아이스스케이트 강습, 97 야구′, 1287 양궁/국궁′, 1224 자전거/사이클′, 101 축구′, 102 탁구′, 77 태권도′, 103 테니스′, 104 펜싱′
- **무용/댄스** (229): 15 댄스스포츠′, 1249 라인댄스′, 1300 바차타댄스′, 55 발레′, 56 방송댄스′, 57 밸리댄스′, 58 살사댄스′, 59 스윙댄스′, 435 스트릿댄스′, 601 아르헨티나탱고′, 952 얼반댄스′, 61 재즈댄스′, 62 줌바댄스′, 100 체조′, 63 탭댄스′, 64 폴댄스′, 1220 플라멩코댄스′, 65 한국무용′, 66 현대무용′, 405 훌라댄스′
- **공연** (230): 69 뮤지컬′, 70 연기′, 1236 연출′
- **영상/사진** (234): 430 사진촬영/편집′, 431 영상 촬영/편집′
- **아동 교육** (238): 983 아동미술′, 1387 유아 방문수업

</details>

<a id="s87"></a>
### 8-7. 고객 요청서 진입 — 부분

- 공개 카테고리의 서비스 링크 `/hire/{slug}`(예: /hire/보컬)를 고수 모드에서 열면 "요청서 작성하기 — 요청서 작성은 고객으로 전환 후 이용할 수 있는 기능입니다." [고객으로 전환하기] [취소].
- 계정 모드 변경이라 **고객 전환은 하지 않았다.** [취소] → `/requests/received`(받은 요청)로 이동(확인).

<a id="s88"></a>
### 8-8. 실행 확인 필요 (승인 후 진행)

| ID | 항목 | 방법 | 미실행 이유 |
| --- | --- | --- | --- |
| X01 ✅ | 질문지 저장 (완료 8-10) | 체크 변경 → 저장하기 → 행 상태 '설정됨' 전환·재열기 유지 확인, 0개 저장 허용 여부 | 외부 저장 |
| X02 | 제공 서비스 추가·삭제 | 등록하기, 휴지통, 추천 칩(+) 즉시 추가 여부, 21개째 거부 | 외부 저장·삭제 |
| X03 | 다른 레슨 서비스 질문지 | 보컬·랩 외 서비스는 추가해야 질문지가 열림 → X02 이후 | X02 의존 |
| X04 | 고객 요청서 문항 대조 | 비로그인 별도 브라우저 또는 고객 모드에서 /hire/보컬 문항·코드 비교 | 계정 모드 변경 |
| X05 | 경력·학력 등록·수정·삭제 | 결과·서버 검증(공란·미래 연월)·'현재 진행 중' 처리 | 외부 저장 |
| X06 ✅ | 활동 범위 '전국' 값 (완료 8-10) | 저장 후 distance 값 | 외부 저장 |
| X07 ✅ | 상세 설명 30자 미만 (완료 8-10) | 29자 저장 시 거부 여부 | 외부 저장 |

<a id="s89"></a>
### 8-9. 2차 보완 수치

| 항목 | 12/14 | 12/15 |
| --- | --- | --- |
| 페이지 | 22 | 29 |
| 전이 | 32 | 44 |
| 요소 미확인 전이 | 22 | 12 |
| 탭 미기록 전이 | 22 | 12 |
| 필드 | 26 | 40 |
| 필수 미확인 필드 | 26 | 17 |
| URL 없는 근거 | 33 | 0 |
| 카테고리 행 | 16(음악 일부) | 412(306 서비스) |

<a id="s810r"></a>
### 8-10. 승인 실행 결과 — 묶음 B 숨고 프로필 값 (2026-12-15 11:40~11:55)

팀장 승인 후 실제 저장을 했다. 원래 값은 브라우저 탭의 세션 저장소에만 보관했고(문서·출력에 미기록), 각 항목마다 **테스트 저장 → 결과 확인 → 원래 값 재저장 → 새로고침 후 원래 값과 같은지 확인** 순서로 진행했다. 모든 항목이 원래 상태로 돌아갔다.

| ID | 실행 | 결과 | 요청 | 원복 |
| --- | --- | --- | --- | --- |
| X01 | 보컬 레슨 질문지에 '취미' 추가 저장 → 다시 열어 확인 → 전부 해제(0개) 저장 | 토스트 "세부 항목을 수정했습니다", 창 닫힘, 다시 열면 유지. **0개 저장도 허용**되고 행 상태가 "세부 항목 미설정"으로 바뀜 | 열기: `GET /v1/services/251/questions`, `/v1/preference-requests/services/251/settings` · 저장: `/v1/preference-requests/services/251/settings` → `/v1/preference-requests/services` 재조회 | '개인 레슨'만 체크로 재저장, 새로고침 후 23개 체크 상태 원래와 동일·행 "설정됨" |
| X06 | 활동 가능 범위를 전국(12)으로 저장 | 행 "전국 이동 가능". **전국 = `distance: 1000`** | `PUT /v2/user/{id}/profile` body `{basic}` | 10Km(`distance: 10`) 재저장 확인 |
| X07 | 서비스 상세 설명을 29자로 저장 | [저장하기] 활성, **저장 성공** — "최소 30자"는 안내 문구일 뿐 서버가 막지 않음 | `PUT /v2/user/{id}/profile` body `{serviceDescription}` | 원문 346자 재저장, 새로고침 후 원문과 동일 |
| 추가 | 내 소개 편집에서 활동명을 비우고 저장 | **저장 성공(200)**, 프로필 머리말에서 이름이 사라짐 | `PUT /v2/user/{id}/profile` body `{nickName,intro,basic,additional,links}` (폼 전체) | 원래 활동명 재저장, 새로고침 후 동일 |
| 추가 | 한 줄 소개를 비우고 저장 | **저장 성공(200)**, 머리말에 기본 문구 "{활동명} 고수의 {대표 서비스} 서비스"가 대신 표시 | 위와 같음 | 원문 재저장, 새로고침 후 동일 |

정리(확인):
- 숨고 서버는 활동명·한 줄 소개 빈 값, 상세 설명 30자 미만, 질문지 0개 선택을 모두 받아들인다. 등록 대행 시 이 검증은 **우리 쪽에서** 해야 한다.
- 내 소개 [저장]은 화면의 값 전체를 한 번에 보낸다. 연락 시간·직원 수 미설정(-1)과 빈 링크도 그대로 저장된 상태로 운영 중이라 필수가 아니다.
- 화면별 저장 범위: 활동 범위 `{basic}` / 상세 설명 `{serviceDescription}` / 내 소개 `{nickName,intro,basic,additional,links}`.

진행 중 사고 1건: 질문지 연필을 class(`css-bvcadb`)로 고르다 같은 class인 휴지통이 눌려 삭제 확인창("서비스를 삭제할까요? 스마트견적을 이용 중인 서비스라면 견적 발송이 중지돼요. [취소][삭제]")이 열렸다. 바로 [취소]했고 요청은 없었으며 서비스 3개가 그대로인 것을 확인했다. 이 확인창 문구는 삭제 경로(T024) 근거로 함께 기록했다.

미실행: 묶음 C(서비스 추가·삭제 X02·X03), 묶음 D(경력·학력 X05, 고객 전환 X04)는 승인 범위 밖이라 하지 않았다.

<a id="s812r"></a>
### 8-11. 3차 승인 실행 결과 (2026-12-15 15:40~15:55)

팀장 승인(12:18 피드백) 후 시험용 대상만 만들고 지웠다. 기존 서비스 3개와 프로필 값은 건드리지 않았고, 끝에 새로고침해서 원래 상태를 확인했다.

| ID | 실행 | 결과 | 요청 | 원복·재조회 |
| --- | --- | --- | --- | --- |
| X02 | 서비스 추가 → 취미/자기계발 > 음악이론/보컬 > 작사 레슨 → [등록하기] | 토스트 "서비스가 추가됐어요.", 새 행 "세부 항목 미설정" | `PUT /v2/user/{id}/profile {services}` | — |
| X03 | 작사 레슨 행 첫째 버튼(연필) | 질문지 6문항(아래). 진행 방식에 "카페/스터디룸 등 대여공간"이 더 있고 '온라인/화상'=5 → 서비스마다 코드가 다름을 재확인 | `GET /v1/services/914/questions`, `/v1/preference-requests/services/914/settings` | 변경 없이 닫음 |
| X02 | 작사 레슨 행 둘째 버튼(휴지통) → 확인창 [삭제] | 토스트 "서비스가 삭제됐어요." | `PUT /v2/user/{id}/profile {services}` + `PUT /v1/preference-requests/services/914/settings {questions}` | 새로고침 → 랩·보컬·반려견 산책 3개 |
| X05 | 경력 [+ 추가하기] → 타이틀 "테스트", 2020년 1월, "현재 진행 중" → [등록] | 목록에 "2020년 1월 - 현재 · 7년" 표시, 토스트 "경력이 추가되었습니다." **하지만 요청이 없고 새로고침하면 사라짐** | 없음 | — |
| X05 | 다시 추가 → 페이지 하단 [저장하기] | `/profile`로 이동, 경력 1/10 유지 | `PUT /v2/user/{id}/profile {career}` | — |
| X05 | 항목 클릭(=수정 창) → 닫기 / × → "경력 삭제" [삭제하겠습니다] → [저장하기] | 수정 창 닫기 확인 "그만 두시겠어요? 작성중인 경력사항이 저장되지 않고 사라집니다." / 삭제 확인 "경력을 삭제하시면 다시 복구할 수 없습니다." | `PUT /v2/user/{id}/profile {career}` | 새로고침 → 0/10 |

작사 레슨(914) 질문지: Q1 목적 2 작사가 데뷔·1 취미·3 오디션/공모전 준비 / Q2 형태 1 개인·2 그룹·3 온라인/화상·4 학원 / Q3 진행 1 상관없음·5 온라인/화상·2 고수가 있는 곳·3 제가 있는 곳·4 카페/스터디룸 등 대여공간 / Q4 연령 1~6 / Q5 성별 1 남자·2 여자 / Q6 고수 성별 1 남·2 여.

질문지 검증 범위: 보컬 251 = 열람·저장·0개 저장·원복(확인) / 랩 46·작사 914 = 열람(확인) / **그 외 서비스 = 미검증**.

미실행: X04(고객 모드 전환), 학력 등록·삭제(경력과 같은 구조로 추정), 카테고리 축약 명칭(′)의 실제 명칭 교체는 다음 회차.

**행동 대상 식별 규칙 (두 플랫폼 공통, 3차 보완)**
1. class·좌표만으로 고르지 않는다. 대상 텍스트(행 이름·커리큘럼 제목)로 행을 먼저 찾는다.
2. 그 행 안에서 버튼의 **순서와 라벨**로 동작을 고른다. 숨고 제공 서비스 행은 연필·휴지통이 모두 class `css-bvcadb`라서, 첫째=연필, 둘째=휴지통이다(2차 오식별 사고 근거).
3. 누른 뒤 열린 창의 제목·문구에 대상 이름이 있는지 확인한다(예: 프람피 "[{제목}] 레슨을 삭제 하시겠습니까?"). 다르면 취소한다.
4. 저장·삭제 후에는 새로고침해서 목록을 다시 읽어 확인한다.

**플랫폼이 허용하는 입력 vs 우리 서비스가 요구할 제약 (숨고)**

| 항목 | 숨고가 허용(실측) | 우리 서비스 요구(제안) |
| --- | --- | --- |
| 활동명 | 빈 값 저장됨, 30자 | 필수 1~30자 |
| 한 줄 소개 | 빈 값 저장됨(기본 문구로 대체), 80자 | 필수 10~80자 |
| 서비스 상세 설명 | 29자도 저장됨(30자는 안내뿐) | 필수 200자 이상 권장, 최소 30자 |
| 질문지 | 0개 선택 저장됨(→ 미설정) | 서비스별 최소 1개 이상 체크 |
| 활동 범위 | 0~12단계, 전국=1000 | 단계값 그대로 매핑 |
| 경력 | 모달 [등록]만으로는 저장 안 됨 | 대행 시 반드시 페이지 [저장하기]까지 실행 후 재조회 |

<a id="s811"></a>
### 8-12. 미확인 전체 목록

아직 모르는 것을 한곳에 모았다. 화면 미방문 2개 · 저장·삭제 실행 필요 3개 · 필드 7개 · 이동 경로 13개. "필요 조건"이 **읽기만**인 항목은 승인 없이 다시 열어 확인할 수 있고, **저장·삭제 승인 필요**·**신규 계정 필요**는 사용자 승인이나 준비가 있어야 한다.

**① 들어가 보지 못한 화면 (2)**

| 페이지 | 화면 | 못 본 이유 | 확인 방법 | 필요 조건 |
| --- | --- | --- | --- | --- |
| SOOMGO-P02 | 로그인 화면 후보 | 로그인 화면 미방문 — 처음부터 로그인된 상태로 작업 | 로그아웃 상태(또는 시크릿 창)에서 숨고 로그인 화면을 열어 URL·입력 칸만 기록 | 읽기만 — 로그인 정보 입력은 사용자가 직접 |
| SOOMGO-P04 | 최초 고수 준비 화면 후보 | 최초 고수 준비 화면 미방문 — 이미 고수인 계정이라 이 화면이 나오지 않음 | 고수 등록을 하지 않은 별도 계정으로 고수 전환 화면 진입 | 신규 계정 필요 · 가입·인증은 사용자가 직접 |

**② 저장·삭제를 해 봐야 아는 것 (3)** — 자세한 내용은 실행 확인 필요 표(완료 항목 제외)

| ID | 항목 | 필요 조건 |
| --- | --- | --- |
| X03 | 다른 레슨 서비스의 질문지 | X02 의존 |
| X04 | 고객 요청서 문항 대조 | 계정 모드 변경 |
| X05 | 경력·학력 등록·수정·삭제 | 저장·삭제 승인 필요 |

**③ 필수 여부·제약이 미확인인 필드 (7)** — 저장 시도 필요(서버 검증) 7

| 필드 | 항목 | 화면 | 모르는 것 | 확인 방법 | 필요 조건 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.3-F01 | 총 경력 기간 | SOOMGO-P06.3 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| SOOMGO-P06.4-F01 | 활동 지역 | SOOMGO-P06.4 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| SOOMGO-P06.4-F02 | 활동 가능 범위 | SOOMGO-P06.4.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| SOOMGO-P07.1.1-F01 | 서비스 검색 | SOOMGO-P07.1.1 | 필수 여부 | 검색 입력이라 필수 개념이 없을 가능성이 높음 — 등록하기에 영향이 없는지만 확인 | 저장 시도 필요(서버 검증) |
| SOOMGO-P07.1.1-F02 | 제공 서비스 선택 | SOOMGO-P07.1.1 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| SOOMGO-P06.6-F01 | 대표 서비스 선택 | SOOMGO-P06.6 | 필수 여부 | DOM에 required 표시가 없어 화면만으로는 판정 불가 → 빈 값 저장 시도 | 저장 시도 필요(서버 검증) |
| SOOMGO-P06.7.1-F05 | 증빙 자료 | SOOMGO-P06.7.1 | 확인(존재) / 미확인(제약) | 판정 칸의 미확인 부분을 저장·경계값 입력으로 확인 | 저장 시도 필요(서버 검증) |

**④ 누를 요소·탭·결과가 미기록인 이동 경로 (13)** — 읽기만으로 확인 가능(다시 열어 클릭) 5 · 저장·전환 승인 필요 2 · 저장·전환 승인 필요(고객 모드 전환 상태에서만 열림) 2 · 화면 미방문 4

| 전이 | 경로 | 동작 | 빠진 것 | 필요 조건 |
| --- | --- | --- | --- | --- |
| SOOMGO-T001 | SOOMGO-P01 → SOOMGO-P01.1 | 프로필 또는 계정 메뉴 중 계정 메뉴 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| SOOMGO-T002 | SOOMGO-P01.1 → SOOMGO-P03 | 기존 고수가 고객 전환 선택 | 누를 요소·탭 | 저장·전환 승인 필요 |
| SOOMGO-T003 | SOOMGO-P03 → SOOMGO-P03.1 | 고객 계정 메뉴 열기 | 누를 요소·탭 | 저장·전환 승인 필요(고객 모드 전환 상태에서만 열림) |
| SOOMGO-T004 | SOOMGO-P03.1 → SOOMGO-P01 | 고수 전환 선택 | 누를 요소·탭 | 저장·전환 승인 필요(고객 모드 전환 상태에서만 열림) |
| SOOMGO-T005 | SOOMGO-P01 → SOOMGO-P02 | 세션 없음 또는 만료 때 로그인 진입 | 누를 요소·탭·결과 | 화면 미방문 |
| SOOMGO-T006 | SOOMGO-P02 → SOOMGO-P06 | 로그인 후 고수 화면 재진입 또는 원래 화면 복귀 | 누를 요소·탭·결과 | 화면 미방문 |
| SOOMGO-T007 | SOOMGO-P03.1 → SOOMGO-P04 | 고수 미등록 고객이 최초 전환 | 누를 요소·탭·결과 | 화면 미방문 |
| SOOMGO-T008 | SOOMGO-P04 → SOOMGO-P06 | 최초 가입·인증·준비 완료 후 프로필 진입 | 누를 요소·탭·결과 | 화면 미방문 |
| SOOMGO-T009 | SOOMGO-P01 → SOOMGO-P05 | 고수 요청·견적 메뉴 선택 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| SOOMGO-T017 | SOOMGO-P06 → SOOMGO-P06.5 | 포트폴리오 추가 유형 선택지 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| SOOMGO-T020 | SOOMGO-P06 → SOOMGO-P09 | 미리보기 열기 | 누를 요소·탭 | 읽기만으로 확인 가능(다시 열어 클릭) |
| SOOMGO-T030 | SOOMGO-P07 → SOOMGO-P09 | 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 | 누를 요소·탭·결과 | 저장·전환 승인 필요 |
| SOOMGO-T109 | SOOMGO-P06.7.1 → SOOMGO-P06.7 | 등록 | 결과 | 읽기만으로 확인 가능(다시 열어 클릭) |
