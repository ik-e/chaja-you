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
| 고수 프로필 공통 정보 vs 서비스별 정보와 식별 방법 | [§8-3](#s83) · [§8-1](#s81) | 확인 |
| 서비스별 질문지(우선) — 문항·선택지·코드, 진입·닫기·저장 규칙 | [§8-2](#s82) | 확인(저장 결과는 X01) |
| 제공 서비스 추가·수정·삭제의 전이와 결과 확인 | [§8-1](#s81) · [§8-5](#s85) · 전이 T025·T101~T104 | 확인(열기·닫기) / 미확인(저장·삭제, X02) |
| 레슨 카테고리 전체와 실제 선택값·식별값 | [§8-6](#s86) · [§8-5](#s85) | 확인(306 서비스, 서비스 id 키) |
| 프로필·상세 설명·경력·학력·활동 지역 폼과 제약 | [§8-4](#s84) | 확인(DOM) / 미확인(서버 검증) |
| 실행이 필요한 항목 분리 | [§8-8](#s88) | X01~X07 |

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

실선은 팀 자료에서 관측된 전이, 점선은 일부 확인 또는 미확인이다. 현재 탭에서 변하는 팝업·옵션은 정의표에도 있다.

### 주요 읽기·입력 진입

~~~mermaid
flowchart LR
  N1["SOOMGO-P01 대표 홈<br/>/"]
  N2["SOOMGO-P06 고수 프로필<br/>/profile"]
  N3["SOOMGO-P06.1 내 소개 편집"]
  N4["SOOMGO-P07 제공 서비스 관리<br/>/profile/services"]
  N5["SOOMGO-P07.1 서비스 추가"]
  N6["SOOMGO-P07.1.1 검색·선택 상태"]
  N7["SOOMGO-P07.1.2 대표 서비스 해제 차단 안내"]
  N1 -->|"T010 S01 R"| N2
  N2 -->|"T011 S02 U"| N3
  N2 -->|"T019 S03 R"| N4
  N4 -->|"T021 S04 C/D"| N5
  N6 -->|"T022 S06 D"| N7
  N5 -->|"T027 S05 C"| N6
~~~

### 저장·제거 및 결과 재조회

~~~mermaid
flowchart LR
  N1["SOOMGO-P03.1 고객 계정 메뉴"]
  N2["SOOMGO-P04 최초 고수 준비 화면 후보"]
  N3["SOOMGO-P06.1 내 소개 편집"]
  N4["SOOMGO-P06 고수 프로필<br/>/profile"]
  N5["SOOMGO-P06.2 서비스 상세 설명"]
  N6["SOOMGO-P07.1.1 검색·선택 상태"]
  N7["SOOMGO-P07 제공 서비스 관리<br/>/profile/services"]
  N8["SOOMGO-P08 서비스별 질문지"]
  N9["SOOMGO-P09 공개 프로필<br/>/profile/users/{userId}"]
  N1 -.->|"T007 공통"| N2
  N3 -->|"T012 U"| N4
  N5 -->|"T014 U"| N4
  N6 -.->|"T023 C"| N7
  N8 -.->|"T026 C/U"| N7
  N7 -.->|"T030 C/R"| N9
~~~

## 2. 페이지·하위 화면 및 전이 규칙

| 페이지 ID | 화면 | 유형·상위 | 관측 URL | 관측 상태·접근 조건 | 판정 | 근거 | 남은 범위 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P01 | 대표 홈 | url | `https://soomgo.com/` | https://soomgo.com/ · 로그인된 기존 고수 계정 | team | E001 · E002 · E003 · E004 · R01 · R3 · S01 | 비로그인·세션 만료 때 홈의 로그인 진입과 복귀 · 현재 자료의 홈 전환은 로그인된 기존 계정에서 시작했다. |
| SOOMGO-P01.1 | 고수 계정 메뉴 | ui_state · SOOMGO-P01 | `https://soomgo.com/` · 부모 URL | SOOMGO-P01의 고수 계정 메뉴 · 기존 고수 로그인 | team | E005 · E006 · E007 · R01 · R3 | 전환할 수 없는 권한 조건·실패 응답 · 이미 두 모드를 사용할 수 있는 계정의 화면 흐름만 기록됐다. |
| SOOMGO-P02 | 로그인 화면 후보 | candidate | 미확인 | 독립 로그인 URL·인증 방식 미확인 | unknown | E008 · E004 · R01 · R3 | 로그인·재인증 입력 필드, 실패, 세션 만료·복귀 경로 · R04·R05의 해당 시연은 기존 세션에서 진행했다. |
| SOOMGO-P03 | 고객 모드 홈 | url | `https://soomgo.com/` | https://soomgo.com/ · 기존 고수 계정이 고객 모드인 상태 | team | E009 · E010 · E007 · R01 · R3 | 고수 미등록 고객의 최초 전환 결과 · R04·R05의 모드 전환은 기등록 계정이다. |
| SOOMGO-P03.1 | 고객 계정 메뉴 | ui_state · SOOMGO-P03 | `https://soomgo.com/` · 부모 URL | SOOMGO-P03 계정 메뉴 · 로그인된 고객 모드 | team | E011 · E012 · E007 · R01 · R3 | 고수 권한이 없는 계정의 추가 인증·가입 화면 · 기존 권한 계정의 전환 화면만 확보했다. |
| SOOMGO-P04 | 최초 고수 준비 화면 후보 | candidate | 미확인 | 최초 고수 준비 화면의 고정 URL과 대상 계정 미확인 | unknown | E013 · E007 · E014 · R01 · R3 | 최초 등록 필수값·본인인증·서류·준비 완료 후 CRUD 권한 · 기존 고수 모드의 프로필 완성도와 인증 표시를 관측했지만 최초 가입 케이스가 없다. |
| SOOMGO-P05 | 고수 요청·견적 홈 | url | `https://soomgo.com/` | https://soomgo.com/ 고수 헤더 · 요청·견적 화면 https://soomgo.com/requests/received (R04 11/24) | team | E015 · E016 · E017 · E018 · R01 · R3 | 요청·견적 목록의 응답·필터 전이, 프로필이나 제공 서비스 CRUD의 필수 경유 여부 · R04는 요청·견적 화면을 촬영했고 R05는 홈에서 프로필로 갔다. 필수 경유를 증명한 자료는 없다. |
| SOOMGO-P06 | 고수 프로필 | url | `https://soomgo.com/profile` | https://soomgo.com/profile · 로그인된 기존 고수 | team | E019 · E020 · E021 · E022 · E023 · E004 · E024 · R01 · R3 · S01 · S02 · S03 | 미준비 계정에서 메뉴 차단, 전체 조회 본문, 프로필 자체 생성·삭제 · 기존 고수 프로필 진입 자료와 일부 GET 기록만 있으며 전체 작업 결과를 확인한 것은 아니다. |
| SOOMGO-P06.1 | 내 소개 편집 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06의 내 소개 편집 팝업 · 로그인된 기존 고수 | team | E025 · E026 · E027 · E023 · E004 · E028 · E029 · E030 · R01 · R3 · S02 | 활동명·직원 수·링크 변경·공란·길이·형식 서버 거부, 닫기 확인창 조건 · R04의 서로 다른 값 변경은 한 줄 소개·연락 시간에만 해당한다. 다음 날 일부 값은 동일값 재저장으로 확인했고 R05는 편집창 열기·닫기까지다. |
| SOOMGO-P06.2 | 서비스 상세 설명 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06의 서비스 상세 설명 팝업 · 기존 고수 | team | E031 · E032 · E029 · E024 · E033 · R01 · R3 | 변경된 다른 값의 실제 반영, 최소 길이·금지 형식·공란 거부, 프로필 공통과 카테고리별 설명 구분 · R04는 기존 값을 지우고 같은 값만 저장했다. R05 영상은 편집 화면까지만 보여준다. |
| SOOMGO-P06.3 | 경력 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06 경력 영역·편집창 · 별도 URL 미확인 | team | E034 · E035 · E027 · E014 · R01 · R3 | 기간 전체 범위·경력 항목 하위 폼, 추가·삭제·저장과 상한 집행 · R05는 기간과 추가 버튼까지 관측했고 저장한 경력 항목 자료는 없다. |
| SOOMGO-P06.4 | 활동 지역·범위 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06 활동 지역·활동 가능 범위 · 같은 페이지 | team | E036 · E037 · E038 · E027 · E039 · E024 · R01 · R3 | 주소 검색·좌표 매핑, 거리 선택지와 필수 여부, 저장·공개 반영 · 영상과 보고는 지도 팝업·표시 상태를 보여준다. 변경 저장 후 결과는 없다. |
| SOOMGO-P06.5 | 포트폴리오 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06 포트폴리오 영역 · 별도 작성 URL 미확인 | team | E040 · E041 · E023 · E042 · E043 · R01 · R3 | 글쓰기·영상 업로드 개별 폼, 파일 규격, 저장·삭제 결과와 조회 본문 · 기존 캡처는 선택 팝업까지이며 R05 네트워크 기록은 본문을 보존하지 않았다. |
| SOOMGO-P06.6 | 기타 프로필 구역 | ui_state · SOOMGO-P06 | `https://soomgo.com/profile` · 부모 URL | SOOMGO-P06 기타 영역과 대표 서비스 선택 팝업 | team | E044 · E045 · E046 · E024 · E047 · R01 · R3 | 대표 서비스 변경·해제 영향, 다른 섹션의 전체 필드·권한·저장 및 민감 영역 공개 범위 · 팀 자료는 해당 구역의 노출·일부 팝업까지만 있다. 보안·정산 원값이나 검증 자료를 재구성하지 않았다. |
| SOOMGO-P07 | 제공 서비스 관리 | url | `https://soomgo.com/profile/services` | https://soomgo.com/profile/services · 기존 고수 계정 | team | E048 · E049 · E050 · E051 · E052 · R01 · R3 · S03 · S04 | 휴지통 클릭 후 확인·삭제 결과, 추천 버튼의 실제 동작·신규 등록 저장과 조회 본문 · 목록과 아이콘 관측은 있으나 삭제 확인·실제 저장·재조회가 없다. |
| SOOMGO-P07.1 | 서비스 추가 | ui_state · SOOMGO-P07 | `https://soomgo.com/profile/services` · 부모 URL | SOOMGO-P07의 서비스 추가 팝업 · 같은 URL | team | E053 · E054 · E055 · E050 · E052 · R01 · R3 · S04 · S05 | 등록하기 실제 요청·응답·오류, 신규 서비스 반영, 일반 서비스의 삭제 분기 · R05는 클릭 가능한 표시까지, R04 11/24는 폼과 검색까지 확인했다. |
| SOOMGO-P07.1.1 | 검색·선택 상태 | ui_state · SOOMGO-P07.1 | `https://soomgo.com/profile/services` · 부모 URL | SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | team | E056 · E057 · E027 · E052 · R01 · R3 · S05 · S06 · S07 · S08 | 검색 규칙·결과 전체, 20개 한도 실제 집행, 버튼 활성 정확한 조건과 신규 보컬 레슨 저장 · R03이 R05 같은 영상의 해제 구간을 보완했다. 끝 구간까지 등록하기를 클릭하지 않았다. |
| SOOMGO-P07.1.2 | 대표 서비스 해제 차단 안내 | result_state · SOOMGO-P07.1 | `https://soomgo.com/profile/services` · 부모 URL | SOOMGO-P07.1 대표 서비스 선택 해제 경고 · 기존 대표 보컬 레슨 | team | E058 · E059 · E052 · R01 · R3 · S06 | 대표 변경 뒤 이전 대표 해제, 일반 서비스 삭제, 차단 시 서버 요청 · 대표 서비스의 한 UI 분기만 실행했고 일반 서비스 삭제를 시험하지 않았다. |
| SOOMGO-P08 | 서비스별 질문지 | candidate | 미확인 | /profile/services의 서비스별 세부 항목 팝업 · R04 11/24 미디/컴퓨터작곡 레슨 사례 | partial | E060 · E061 · E062 · R01 · R3 | 보컬 레슨 질문지, 팝업 진입 경로 전체, 필수·조합·저장 결과와 통신 · 직접 캡처는 미디/컴퓨터작곡 레슨 상단만 보여준다. 다른 다섯 문항은 R04 서술이며 저장 전후 원본은 없다. |
| SOOMGO-P09 | 공개 프로필 | url_pattern | `https://soomgo.com/profile/users/{userId}?from=my_info_preview` | https://soomgo.com/profile/users/{userId}?from=my_info_preview · R04 로그인 고수가 미리보기로 진입 | team | E063 · E064 · E004 · E028 · E024 · E065 · E066 · R01 · R3 | 비로그인 직접 조회·검색 노출·없어진 대상 응답, 신규 서비스 등록 뒤 공개 반영 · 미리보기 URL과 공개 화면은 관측했다. 비로그인 제3자의 별도 접근, 신규 제공 서비스 저장 사례는 없다. |
| SOOMGO-P10 | 마켓 상품 관리 | url | `https://soomgo.com/mypage/market/my-products` | https://soomgo.com/mypage/market/my-products · R04 기존 고수 계정 | team | E067 · E024 · E033 · E014 · R01 · R3 | 마켓 상품 상세, 생성·가격 수정·판매 검수·삭제, 보컬 레슨 제공 서비스와의 관계 · R04가 나의 상품 관리의 목록만 읽었다. 상품 행의 상세 진입 및 쓰기를 실행하지 않았다. |
| SOOMGO-P11 | 스마트견적 | url | `https://soomgo.com/instant-match` | https://soomgo.com/instant-match · R04 기존 고수 메뉴 | team | E068 · E024 · E033 · E069 · E014 · R01 · R3 | 자동 견적 폼 전체·가격 정책·저장·발송, 레슨 제공 서비스 CRUD 선행 여부 · R04 자료는 화면 진입·읽기이고 저장이나 실제 견적 발송 자료가 없다. |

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

### C

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T017 | SOOMGO-P06 → SOOMGO-P06.5 | 포트폴리오의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 포트폴리오 추가 유형 선택지 열기 · unconfirmed / 포트폴리오 추가 유형 선택지 열기 | not_recorded | 선택창 관측 · 작성 화면 미확인 | partial | E043 · E019 · E040 · R5 |
| SOOMGO-T021 | SOOMGO-P07 → SOOMGO-P07.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 서비스 추가 열기 · 버튼 / 서비스 추가 | same_url_ui_state | 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다. | live | E048 · E053 · R5 · S04 · [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) |
| SOOMGO-T023 | SOOMGO-P07.1.1 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 · 동일 계정과 대상의 현재 상태를 대조 | 등록하기 후 같은 목록 재조회 · unconfirmed / 등록하기 후 같은 목록 재조회 | not_recorded | 실제 등록·반영 미확인 | partial | E052 · E056 · E048 · R5 |
| SOOMGO-T025 | SOOMGO-P07 → SOOMGO-P08 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 미디/컴퓨터작곡 레슨 세부 설정 열기 · unconfirmed / 미디/컴퓨터작곡 레슨 세부 설정 열기 | not_recorded | 팝업 상단 직접 확인 · 행 연필 경로는 R04 서술 | partial | E062 · E061 · E048 · E060 · R5 |
| SOOMGO-T026 | SOOMGO-P08 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · /profile/services의 서비스별 세부 항목 팝업 · R04 11/24 미디/컴퓨터작곡 레슨 사례 · 동일 계정과 대상의 현재 상태를 대조 | 질문지 저장 및 같은 서비스 재조회 · unconfirmed / 질문지 저장 및 같은 서비스 재조회 | not_recorded | 미확인 | unknown | E062 · E060 · E048 · R5 |
| SOOMGO-T027 | SOOMGO-P07.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07의 서비스 추가 팝업 · 같은 URL | 서비스 검색 보컬 입력 · 텍스트 입력 / 서비스 검색 | same_url_ui_state | 보컬 레슨과 보컬 공연이 구분되어 표시 | team | S05 · R5 |
| SOOMGO-T028 | SOOMGO-P07.1.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 보컬 공연 선택 · 체크 모양 버튼 / 보컬 공연 | same_url_ui_state | 임시 선택 수 3/20→4/20와 등록하기 활성 | team | S07 · R5 |
| SOOMGO-T029 | SOOMGO-P07.1.1 → SOOMGO-P07.1.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 보컬 공연 선택 해제 · 체크 모양 버튼 / 보컬 공연 | same_url_ui_state | 임시 3/20으로 복귀, 등록하기 색 유지 | team | S08 · R5 |
| SOOMGO-T030 | SOOMGO-P07 → SOOMGO-P09 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 · unconfirmed / 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 | not_recorded | 신규 연결이 어느 공개 영역에 나타나는지 미확인 | unknown | R01 · R3 · GUIDE |

### R

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T009 | SOOMGO-P01 → SOOMGO-P05 | 고수 요청·견적 홈의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 고수 요청·견적 메뉴 선택 · unconfirmed / 고수 요청·견적 메뉴 선택 | not_recorded | R04 별도 페이지 관측 | team | E018 · E001 · E015 · R5 |
| SOOMGO-T010 | SOOMGO-P01 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · https://soomgo.com/ · 로그인된 기존 고수 계정 | 고수 홈에서 프로필 메뉴 선택 · 상단 링크 / 프로필 | same_tab | 고수 프로필에 내 소개 편집과 제공 서비스가 표시됐다. | live | E001 · E019 · R5 · S01 · [S09](R05-SOOMGO-CLICK-FLOW-20261214.md#s09) |
| SOOMGO-T019 | SOOMGO-P06 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile · 로그인된 기존 고수 | 제공 서비스 관리 열기 · 프로필 행 / 제공 서비스 | same_tab | 제공 서비스 페이지에 기존 보컬 레슨과 서비스 추가가 표시됐다. | live | E051 · E019 · E048 · R5 · S03 · [S12](R05-SOOMGO-CLICK-FLOW-20261214.md#s12) |
| SOOMGO-T020 | SOOMGO-P06 → SOOMGO-P09 | 공개 프로필의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 미리보기 열기 · unconfirmed / 미리보기 열기 | not_recorded | 로그인된 고수의 공개 화면 조회 관측 | team | E065 · E066 · E019 · E063 · R5 |
| SOOMGO-T030 | SOOMGO-P07 → SOOMGO-P09 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 · unconfirmed / 신규 제공 서비스 연결을 저장한 뒤 공개 프로필 다시 확인 | not_recorded | 신규 연결이 어느 공개 영역에 나타나는지 미확인 | unknown | R01 · R3 · GUIDE |

### U

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T011 | SOOMGO-P06 → SOOMGO-P06.1 | 내 소개 편집의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 내 소개 편집 열기 · 프로필 버튼 / 내 소개 편집 | same_url_ui_state | 숨고 활동명·한 줄 소개·연락 가능 시간·직원수·링크와 비활성 저장 버튼이 표시됐다. | live | E030 · E023 · E019 · E025 · R5 · S02 · [S10](R05-SOOMGO-CLICK-FLOW-20261214.md#s10) |
| SOOMGO-T012 | SOOMGO-P06.1 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · SOOMGO-P06의 내 소개 편집 팝업 · 로그인된 기존 고수 · 동일 계정과 대상의 현재 상태를 대조 | 내 소개 저장 후 돌아가기 · unconfirmed / 내 소개 저장 후 돌아가기 | not_recorded | R04 변경·복구와 동일값 재저장 관측 | team | E028 · E029 · E025 · E019 · R5 |
| SOOMGO-T013 | SOOMGO-P06 → SOOMGO-P06.2 | 서비스 상세 설명의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 서비스 상세 설명 편집 열기 · unconfirmed / 서비스 상세 설명 편집 열기 | not_recorded | 편집 팝업 관측 | team | E019 · E031 · R5 |
| SOOMGO-T014 | SOOMGO-P06.2 → SOOMGO-P06 | 고수 프로필의 계정·프로필 · SOOMGO-P06의 서비스 상세 설명 팝업 · 기존 고수 · 동일 계정과 대상의 현재 상태를 대조 | 같은 상세 설명 재입력 후 저장하고 재열기 · unconfirmed / 같은 상세 설명 재입력 후 저장하고 재열기 | not_recorded | R04 동일값 재저장만 관측 | team | E029 · E033 · E031 · E019 · R5 |
| SOOMGO-T015 | SOOMGO-P06 → SOOMGO-P06.3 | 경력의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 경력 영역 열기 · unconfirmed / 경력 영역 열기 | not_recorded | 기간과 경력사항 카운터 관측 | team | E019 · E034 · R5 |
| SOOMGO-T016 | SOOMGO-P06 → SOOMGO-P06.4 | 활동 지역·범위의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 활동 지역 팝업 열기 · unconfirmed / 활동 지역 팝업 열기 | not_recorded | 지도와 저장 버튼 표시 관측 | team | E019 · E036 · R5 |
| SOOMGO-T018 | SOOMGO-P06 → SOOMGO-P06.6 | 기타 프로필 구역의 계정·프로필 · https://soomgo.com/profile · 로그인된 기존 고수 | 대표 서비스 후보 열기 · unconfirmed / 대표 서비스 후보 열기 | not_recorded | 선택 팝업 관측 · 변경 미확인 | partial | E019 · E044 · R5 |
| SOOMGO-T025 | SOOMGO-P07 → SOOMGO-P08 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 미디/컴퓨터작곡 레슨 세부 설정 열기 · unconfirmed / 미디/컴퓨터작곡 레슨 세부 설정 열기 | not_recorded | 팝업 상단 직접 확인 · 행 연필 경로는 R04 서술 | partial | E062 · E061 · E048 · E060 · R5 |
| SOOMGO-T026 | SOOMGO-P08 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · /profile/services의 서비스별 세부 항목 팝업 · R04 11/24 미디/컴퓨터작곡 레슨 사례 · 동일 계정과 대상의 현재 상태를 대조 | 질문지 저장 및 같은 서비스 재조회 · unconfirmed / 질문지 저장 및 같은 서비스 재조회 | not_recorded | 미확인 | unknown | E062 · E060 · E048 · R5 |

### D

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T021 | SOOMGO-P07 → SOOMGO-P07.1 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 | 서비스 추가 열기 · 버튼 / 서비스 추가 | same_url_ui_state | 팝업에 서비스 검색, 선택한 서비스 3/20, 비활성 등록하기 버튼이 표시됐다. | live | E048 · E053 · R5 · S04 · [S13](R05-SOOMGO-CLICK-FLOW-20261214.md#s13) |
| SOOMGO-T022 | SOOMGO-P07.1.1 → SOOMGO-P07.1.2 | 같은 고수의 제공 서비스 연결과 대상 서비스 · SOOMGO-P07.1 검색·선택 영역 · 기존 대표 보컬 레슨 포함 | 대표 보컬 레슨 체크 해제 시도 · 체크 모양 버튼 / 보컬 레슨 | same_url_ui_state | 대표 서비스 해제 차단과 체크·3/20 유지 차단 및 체크 유지 관측 | team | E052 · E056 · E058 · R5 · S06 |
| SOOMGO-T024 | SOOMGO-P07 → SOOMGO-P07 | 같은 고수의 제공 서비스 연결과 대상 서비스 · https://soomgo.com/profile/services · 기존 고수 계정 · 동일 계정과 대상의 현재 상태를 대조 | 일반 서비스 휴지통 선택 후 삭제 및 목록 재조회 · unconfirmed / 일반 서비스 휴지통 선택 후 삭제 및 목록 재조회 | not_recorded | 휴지통 표시 관측 · 삭제 및 재조회 미확인 | partial | E051 · E048 · R5 |

### 로그인 화면에서 추가로 확인한 전이

| 전이 ID | 출발 → 도착 | 대상·조건 | 동작·요소 | 탭 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T031 | SOOMGO-P06.1 → SOOMGO-P06 | 고수 프로필 · 로그인한 기존 고수 계정 | 상단 닫기 클릭 · 머리글 아이콘 / 상단 닫기 | same_url_ui_state | 편집 화면이 닫히고 고수 프로필이 표시됐다. | live | [S11](R05-SOOMGO-CLICK-FLOW-20261214.md#s11) |
| SOOMGO-T032 | SOOMGO-P07.1 → SOOMGO-P07 | 제공 서비스 관리 · 로그인한 기존 고수 계정 | 상단 닫기 클릭 · 머리글 아이콘 / 상단 닫기 | same_url_ui_state | 추가 팝업이 닫히고 기존 제공 서비스 목록이 표시됐다. | live | [S14](R05-SOOMGO-CLICK-FLOW-20261214.md#s14) |

### 목적별 결과 확인 기준

| 목적 | 대상 | 관측 결과 | 완료 확인 방법 | 근거 |
| --- | --- | --- | --- | --- |
| C | 제공 서비스 추가 | 신규 등록 결과 미확인 | 검색, 선택 수 변화와 등록 버튼 활성까지 확인됐다. 실제로 등록하기를 누르고 새 카테고리가 목록에 나타나는지, 필요한 경우 공개 프로필에도 표시되는지 확인해야 한다. 최초 고수 등록과 프로필 자체 생성은 별도 미확인이다. | E052 · E051 |
| R | 고수 프로필·제공 서비스 조회 | 로그인 관리 화면·미리보기 확인 | R05 목록과 대표 서비스 표시, R04 관리 화면에서 미리보기로 공개 프로필 표시를 확인했다. 같은 프로필의 값과 서비스 목록을 대조한다. 로그인 없이 직접 URL로 조회하거나 검색으로 찾을 수 있는지는 미확인이다. | E028 · E033 · E023 |
| U | 프로필 편집과 서비스별 설정 | 소개·연락시간 변경 및 복구 확인 · 상세 설명은 동일값 저장 확인 | R04 12/10 소개와 연락 시간의 변경·복구를 화면으로 확인했다. R04 12/11에는 소개 팝업 및 상세 설명의 같은 값 재입력·저장 요청과 재조회를 확인했다. 서비스별 질문지 저장과 대표 서비스 변경은 미확인이다. | E004 · E028 · E029 · E062 |
| D | 제공 서비스 삭제 | 대표 해제 차단 확인 · 일반 삭제 미확인 | 대표 보컬 레슨에서 차단 문구와 체크 유지를 확인했다. 일반 삭제 성공은 저장 후 같은 목록에서 해당 서비스가 없어지는지 확인해야 한다. 프로필 자체 삭제는 자료가 없다. | E052 · E051 |

## 3. 입력 폼 및 제약

버튼과 진입 링크는 별도 행으로 묶었다. 서버 필수·거부 여부는 해당 검증 자료가 있을 때만 표시했다.

### SOOMGO-P06.1 내 소개 편집

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.1-F01 | 활동명 | 문자열 | 미확인 | 화면 카운터와 DOM 최대 30자. input name=nickName, maxlength=30 (R05 DOM 기록) | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F02 | 한 줄 소개 | 문자열 | 미확인 | 화면 카운터와 DOM 최대 80자. 요청 보고의 키는 intro. textarea name=introduce, maxlength=80 (R05 DOM 기록) | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F03 | 연락 시작 시간 | 선택 | 미확인 | 24개, 1시간 단위. 고객 연락 가능 시간이며 수업 시간으로 해석할 근거는 없다. 시간 조합 검증 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · E070 · R3F |
| SOOMGO-P06.1-F04 | 연락 종료 시간 | 선택 | 미확인 | 24개, 1시간 단위. 고객 연락 가능 시간이며 수업 시간으로 해석할 근거는 없다. 시간 조합 검증 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · E070 · R3F |
| SOOMGO-P06.1-F05 | 직원 수 | 선택 | 미확인 | 본인 포함 직원 수. 선택 범위·공란 저장 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F06 | 홈페이지 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F07 | Facebook 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F08 | X 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F09 | Instagram 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F10 | 블로그 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |
| SOOMGO-P06.1-F11 | 카카오스토리 링크 | URL | 미확인 | 해당 채널 링크 입력란. 허용 URL 형식, 입력값 저장 및 필수 여부 미확인. 정확한 DOM 식별값 미확인 | E027 · E030 · E029 · R3F |

### SOOMGO-P06.2 서비스 상세 설명

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.2-F01 | 서비스 상세 설명 | 문자열 | 미확인 | R05 영상에서 200자 이상 작성 권장 안내 확인. 30자 최소는 R04 재점검 보고의 기록이며 서버 집행과 공란 거부 미확인. 정확한 DOM 식별값 미확인 | E027 · E024 · E029 · E071 · R3F |

### SOOMGO-P06.3 경력

> **2차 보완:** 경력 `/profile/career`, 학력 `/profile/education`, 추가 모달 필드·제약은 [§8-4](#s84).

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.3-F01 | 총 경력 기간 | 선택 | 미확인 | 기간 전체 선택 범위 미확인. 정확한 DOM 식별값 미확인 | E027 · E014 · R3F |
| SOOMGO-P06.3-F02 | 경력사항 | 목록 | 미확인 | 추가 버튼과 0/10 카운터 표시. 하위 폼과 10개 제한 집행 미확인. 정확한 DOM 식별값 미확인 | E027 · E014 · R3F |

### SOOMGO-P06.4 활동 지역·범위

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.4-F01 | 활동 지역 | 주소 | 미확인 | R05 영상에서 지도·검색 입력과 저장하기 확인. 주소 확정·공개 반영 미확인. 정확한 DOM 식별값 미확인 | E036 · E037 · E039 · E024 · R3F |
| SOOMGO-P06.4-F02 | 활동 가능 범위 | 숫자/선택 미확인 | 미확인 | 전국 이동 가능 또는 거리 표시 사례. 전체 선택지와 단위 변환·저장 미확인. 정확한 DOM 식별값 미확인 | E036 · E037 · E039 · E024 · R3F |

### SOOMGO-P07.1.1 검색·선택 상태

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.1-F01 | 서비스 검색 | 문자열 | 미확인 | 보컬 검색에서 보컬 레슨·보컬 공연 별도 표시. 검색어 길이 및 결과 범위 미확인. input type=text, autocomplete=off | E027 · E052 · R3F · S05 |
| SOOMGO-P07.1.1-F02 | 제공 서비스 선택 | 복수 선택 | 미확인 | 버튼으로 서비스 항목 복수 선택. 3/20→4/20→3/20 관측. 서버 상한과 등록 미확인. 검색 결과 항목과 선택된 항목은 button | E027 · E052 · R3F · S06 · S07 · S08 |

### SOOMGO-P06.6 기타 프로필 구역

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.6-F01 | 대표 서비스 선택 | 기등록 서비스 후보 선택 | 미확인 | 기등록 제공 서비스가 후보이며 하나의 대표가 화면에 표시됐다. 변경 결과·제약 미확인. 정확한 DOM 식별값 미확인 | E044 · E045 · E014 · E027 · R3F |

### SOOMGO-P08 서비스별 질문지

> **2차 보완:** 아래 7개 행은 미디/컴퓨터작곡 레슨(추정) 질문지 사례로 재분류했다. 질문지는 서비스마다 다르므로 보컬 251·랩 46의 실제 문항·코드는 [§8-2](#s82)를 따른다.

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P08-F01 | 사용 프로그램 | 체크 선택 | 미확인 | 고수와 상담 후 결정 / Logic Pro X / Cubase / Ableton / FL Studio / GarageBand. 정확한 DOM 식별값 미확인 | E062 · E061 · R3F |
| SOOMGO-P08-F02 | 레슨 목적 | 체크 선택 | 미확인 | 취미 / 입시 준비 / 작업 준비. 정확한 DOM 식별값 미확인 | E062 · E061 · R3F |
| SOOMGO-P08-F03 | 건반 연주 여부 | 선택 | 미확인 | 연주 가능 / 코드만 가능 / 불가. 정확한 DOM 식별값 미확인 | E061 · R3F |
| SOOMGO-P08-F04 | 레슨생 연령대 | 선택 | 미확인 | 10대 미만 / 10대 / 20대 / 30대 / 40대 / 50대 이상. 정확한 DOM 식별값 미확인 | E061 · R3F |
| SOOMGO-P08-F05 | 레슨생 성별 | 선택 | 미확인 | 남자 / 여자. 정확한 DOM 식별값 미확인 | E061 · R3F |
| SOOMGO-P08-F06 | 레슨 형태 | 선택 | 미확인 | 개인 / 그룹 / 온라인·화상 / 학원. 정확한 DOM 식별값 미확인 | E061 · R3F |
| SOOMGO-P08-F07 | 진행 방식 | 선택 | 미확인 | 상관없음 / 고수 위치 방문 / 레슨생 위치 방문 / 온라인 원격. 정확한 DOM 식별값 미확인 | E061 · R3F |
| SOOMGO-P08-F08 | 저장하기 | 버튼 | 해당 없음 | 캡처는 비활성 상태. 활성 조건·제출 필수 조합과 결과 미확인. 정확한 DOM 식별값 미확인 | E062 · R3F |

### SOOMGO-P06.5 포트폴리오

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.5-F01 | 포트폴리오 진입 유형 | 동작 선택 | 해당 없음 | 글쓰기 또는 영상 올리기. 뒤의 입력·첨부·저장 조건 미확인. 정확한 DOM 식별값 미확인 | E043 · E042 · R3F |

### SOOMGO-P07.1 서비스 추가

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1-F01 | 등록하기 | 버튼 | 해당 없음 | 촬영한 초기 상태에서 비활성. 미선택 보컬 공연 선택 후 활성, 그 항목을 해제해 3/20으로 돌아간 뒤에도 활성 표시 유지. 정확한 DOM 식별값 미확인 | E052 · E027 · R3F |

### SOOMGO-P07.1.2 대표 서비스 해제 차단 안내

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.2-F01 | 기존 대표 보컬 레슨 해제 | 해제 시도 | 해당 없음 | 차단 안내 표시와 기존 체크 및 3/20 유지. 일반 서비스 삭제 조건은 미확인. 정확한 DOM 식별값 미확인 | E052 · E027 · R3F |

### SOOMGO-P10 마켓 상품 관리

| 필드 ID | 항목 | 형식 | 필수 | 조건·식별 정보 | 근거 |
| --- | --- | --- | --- | --- | --- |
| SOOMGO-P10-F01 | 판매중 상품 가격 | 목록 표시 | 해당 없음 | R04 판매중 상품 목록의 300,000원~ 표시 사례. 입력 제한 및 견적 가격과의 관계 미확인. 정확한 DOM 식별값 미확인 | E024 · E033 · R3F |

## 4. 복합 제약

| 규칙 | 화면 | 조건·결과 | 근거 |
| --- | --- | --- | --- |
| SOOMGO-C01 | SOOMGO-P06.1 | 소개 닉네임·한 줄 소개의 표시 한도와 DOM 속성을 확인했다. 연락 시작·종료는 각각 시간 선택이며 날짜·레슨 예약 가능 시간으로 해석할 근거가 없다. 공란·서버 오류 및 링크별 필수 여부 미확인. | R5 |
| SOOMGO-C02 | SOOMGO-P06.2 | 서비스 상세 설명의 200자 이상 작성 권장과 R04 기록의 최소 30자 안내를 구분한다. 다른 값 저장·경계값 집행 미확인. | R5 · R3F |
| SOOMGO-C03 | SOOMGO-P07.1 | 제공 서비스는 공식 안내 최대 20개. 기존 3→4→3/20 사례를 확인했으며 20개 경계와 실제 저장은 미확인. | GUIDE · S07 · S08 |
| SOOMGO-C04 | SOOMGO-P07.1.1 | 검색 결과의 보컬 레슨과 보컬 공연은 다른 제공 서비스다. 보컬 공연을 선택·되돌리면 개수는 원래로 돌아오지만 등록 버튼은 활성 표시 유지. 서버 영속 상태 증거가 아님. | S05 · S07 · S08 |
| SOOMGO-C05 | SOOMGO-P07.1.2 | 대표 서비스는 해제 차단 사례 확인. 공식 안내상 삭제하려면 대표를 먼저 변경해야 하고, 필수인증 서비스가 포함될 경우 대표는 그 집합에서 선택한다. 이번 작업의 대표 변경·일반 삭제는 미확인. | S06 · GUIDE |
| SOOMGO-C06 | SOOMGO-P08 | 질문지는 서비스별로 다르다. 미디/컴퓨터작곡 레슨의 프로그램과 목적 화면을 보컬·랩 질문지로 재사용하지 않는다. 선택 조합과 저장 미확인. | R5 · R3F |

## 5. 카테고리 1→2→3 대응표

> **2차 보완:** 레슨 관련 표시 대분류 2개 전체(306 서비스)와 식별 규칙은 [§8-6](#s86), JSON `category_mapping.rows` 412행. 아래 표는 12/14 공개 예상금액 기준 기록이다.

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
| 카테고리 전체와 저장 유효성 | 고수 화면 레슨 관련 1·2차 부모, 전체 분류와 실제 선택 ID; 공개 가격 URL 슬러그와 고수 ID의 동일성. | 이용자 공개 예상금액 카탈로그의 음악 구역만 전부 목록화. 공급자 관리 팝업의 전체 트리·ID·승인 제약과 동치 미확인. | CAT · R5N |
| 새 대상·쓰기·제거 실행 | 외부 쓰기 결과와 상태·실패 분기의 재조회. 기존 보고가 있는 값은 해당 계정·사례에 한정. | 이번 작업의 실행 범위는 읽기. 저장·다음·삭제·인증을 실행한 새 근거가 없음. | R5 · R01 |

페이지 22개 · 전이 32개 · 입력/값 정의 26개 · 제어 요소 5개. 전이 판정은 live 6개 · team 15개 · partial 5개 · unknown 6개.

## 8. 2차 보완 상세 (2026-12-15)

R01 12/15 피드백 반영분이다. 로그인된 기존 고수 계정에서 **읽기만** 했다(클릭·DOM·SSR 구조). 저장·등록·삭제·고객 전환은 하지 않았고, 건드린 폼은 [나가기] 또는 페이지 이탈로 폐기했다. 판정: **확인**(이번 DOM·UI 실측) · **보고**(기존 팀 자료) · **추정**(근거에서 유도, 미실행) · **미확인**(실행 확인 필요 목록 §8-8).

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
| 연필 버튼 | `button.css-bvcadb`, 텍스트·aria-label 없음 → 대상은 **행 순서**로 식별 |

캡처: [연필 위치](soomgo-supplement-20261215/s2-01-services-pencil.jpg)

<a id="s82"></a>
### 8-2. 서비스별 질문지(세부 항목) — 확인

- 진입: 행의 연필 → **URL 변화 없음**, 같은 화면 모달. 제목 = 서비스명. 본문 "세부 항목을 선택해 주세요 / 우선 받고 싶은 요청을 선택해 주세요 / 선택한 항목에 맞는 고객 요청을 우선 받을 수 있어요. 선택하지 않은 항목의 요청도 계속 받아요."
- 입력: 모든 문항이 **체크박스 복수 선택**. `value` = 숫자 코드, `name` 없음, `id` 동적, `required` 없음 → 0개 선택 저장 허용은 **추정**, 실행 확인 X01.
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
| 서비스 상세 설명 | /profile 모달 | `textarea`(name·maxlength 없음) placeholder "최소 30자 이상 입력해 주세요" · 카운터 "현재 n자" · TIP 200자 이상 · [저장하기] 처음 비활성 |
| 경력 | `/profile/career` | 총 경력 기간 select(-1, 1~40년) · 경력사항 n/10 · [+ 추가하기] → 모달: 경력 타이틀* `name=title` 20자 · 시작 연월* 연(2026~1960)+월 · 종료 연월* + '현재 진행 중' · 상세 설명 `textarea name=description` 40자 · [등록] 처음 비활성 |
| 학력 | `/profile/education` | 학력 n/10 · [추가하기] → 모달: 학교명* `name=school` 50자 · 전공명 `name=major` 20자 · 입학 연월* 연(2027~1960)+월 · 졸업 연월* + '현재 재학 중' · 증빙 자료 `input type=file` · [등록] |
| 활동 가능 범위 | /profile 모달 | `input type=range` 0~12 ↔ 2·5·10·15·20·25·30·35·40·50·75·100Km·전국. API distance=km(10 ↔ 단계 2). 전국의 API 값 미확인(X06) |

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
| X01 | 질문지 저장 | 체크 변경 → 저장하기 → 행 상태 '설정됨' 전환·재열기 유지 확인, 0개 저장 허용 여부 | 외부 저장 |
| X02 | 제공 서비스 추가·삭제 | 등록하기, 휴지통, 추천 칩(+) 즉시 추가 여부, 21개째 거부 | 외부 저장·삭제 |
| X03 | 다른 레슨 서비스 질문지 | 보컬·랩 외 서비스는 추가해야 질문지가 열림 → X02 이후 | X02 의존 |
| X04 | 고객 요청서 문항 대조 | 비로그인 별도 브라우저 또는 고객 모드에서 /hire/보컬 문항·코드 비교 | 계정 모드 변경 |
| X05 | 경력·학력 등록·수정·삭제 | 결과·서버 검증(공란·미래 연월)·'현재 진행 중' 처리 | 외부 저장 |
| X06 | 활동 범위 '전국' 값 | 저장 후 distance 값 | 외부 저장 |
| X07 | 상세 설명 30자 미만 | 29자 저장 시 거부 여부 | 외부 저장 |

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
