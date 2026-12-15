# 힙합LE — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_HIPHOPLE_P01["HIPHOPLE-P01 · 대표 홈<br/>https://hiphople.com/<br/>상태(사례): 미확인 / 미확인"]
  n_HIPHOPLE_P02["HIPHOPLE-P02 · 권한 오류 화면의 로그인 창<br/>https://hiphople.com/index.php?mid=market&amp;act=dispBoardWrite<br/>비로그인 사례"]
  n_HIPHOPLE_P03["HIPHOPLE-P03 · 거래·장터<br/>부모 HIPHOPLE-P01 · P01 거래·장터 메뉴 및 레슨 탭 영상; 홈 출발 실제 전이 별도<br/>상태(사례): 로그인(보고) / 신규 폼; 이전 자동저장 상태는 별도 기술 사례"]
  n_HIPHOPLE_P04["HIPHOPLE-P04 · 레슨 목록<br/>https://hiphople.com/market/category/27718911<br/>상태(사례): 로그인(보고) / 신규 폼; 이전 자동저장 상태는 별도 기술 사례"]
  n_HIPHOPLE_P05["HIPHOPLE-P05 · 쓰기<br/>https://hiphople.com/index.php?mid=market&act=dispBoardWrite<br/>상태(사례): 로그인(보고) / 신규 시연 글 작성"]
  n_HIPHOPLE_P05_1["HIPHOPLE-P05.1 · 자동 저장 복구 확인<br/>부모 HIPHOPLE-P05 · P05 자동저장 복구 확인창<br/>상태(사례): 로그인(보고) / 이전 자동 저장본 있음(보고)"]
  n_HIPHOPLE_P05_2["HIPHOPLE-P05.2 · 분류·가격 표시<br/>부모 HIPHOPLE-P05 · P05 분류·가격 표시<br/>상태(사례): 로그인(보고) / 신규 시연 글 작성"]
  n_HIPHOPLE_P06["HIPHOPLE-P06 · 게시글 상세<br/>https://hiphople.com/market/{글번호}<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
  n_HIPHOPLE_P07["HIPHOPLE-P07 · 수정 화면<br/>https://hiphople.com/index.php?search_target=nick_name&amp;search_keyword={작성자검색값}&amp;mid=market&amp;document_srl={글번호}&amp;act=dispBoardWrite<br/>본인 글 기존값 표시"]
  n_HIPHOPLE_P08["HIPHOPLE-P08 · 삭제 확인<br/>부모 HIPHOPLE-P06 · P06 삭제 버튼→별도 확인 화면<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
  n_HIPHOPLE_P09["HIPHOPLE-P09 · 회원 정보<br/>부모 HIPHOPLE-P01 · P01 회원 정보 화면 확보; 홈에서 진입 경로 미확인<br/>상태(사례): 로그인(L10) / 이전 작성 글 표시; 시연 글은 별도 관측"]
  n_HIPHOPLE_P10["HIPHOPLE-P10 · 작성 글<br/>부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
  n_HIPHOPLE_P11["HIPHOPLE-P11 · 글 부재 안내 화면 후보<br/>부모 HIPHOPLE-P06 · P06 동일 글 주소 및 P04 목록 재조회<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
  n_HIPHOPLE_P05_3["HIPHOPLE-P05.3 · 편집기 자동 저장 안내 [추가 후보]<br/>P05 → 편집기 자동 저장 안내 / 부모 후보 HIPHOPLE-P05<br/>상태(사례): 로그인 / A 레슨 목록에서 신규 작성 / B 직접 진입 시 이전 자동 저장본"]
  n_HIPHOPLE_P01 -.->|"HIPHOPLE-T001 · 공통/R · 후보<br/>상단 거래·장터 메뉴 표시 기록<br/>거래·장터 진입"| n_HIPHOPLE_P03
  n_HIPHOPLE_P01 -.->|"HIPHOPLE-T002 · 공통/R · 후보<br/>L10 별도 탭 회원 정보 화면<br/>회원 정보 열기"| n_HIPHOPLE_P09
  x_n_HIPHOPLE_T003["HIPHOPLE-T003 · 도착 미확인"]:::unresolved
  n_HIPHOPLE_P02 -.->|"HIPHOPLE-T003 · 공통 · 미확인<br/>비로그인/만료 미관측<br/>로그인·원래 작성 복귀"| x_n_HIPHOPLE_T003
  n_HIPHOPLE_P03 -.->|"HIPHOPLE-T004 · R · 기존 관측·보고<br/>R05 로그인 장터<br/>레슨 탭 선택"| n_HIPHOPLE_P04
  n_HIPHOPLE_P04 -.->|"HIPHOPLE-T005 · C · 기존 관측·보고<br/>R05 레슨 목록 시작<br/>쓰기"| n_HIPHOPLE_P05
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T006 · C · 기존 관측·보고<br/>L5AUTO 직접 진입, 이전 자동 저장본 존재<br/>쓰기 화면 직접 진입 시 복구 확인창 표시"| n_HIPHOPLE_P05_1
  n_HIPHOPLE_P05_1 -.->|"HIPHOPLE-T007 · C · 후보<br/>복구창 선택지<br/>확인 또는 취소"| n_HIPHOPLE_P05
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T008 · C · 기존 관측·보고<br/>R05 작성 화면<br/>자동 저장 안내 확인"| n_HIPHOPLE_P05_3
  x_n_HIPHOPLE_T009["HIPHOPLE-T009 · 도착 미확인"]:::unresolved
  n_HIPHOPLE_P05_3 -.->|"HIPHOPLE-T009 · C · 미확인<br/>안내만<br/>자동 저장 완료/불러오기 확인"| x_n_HIPHOPLE_T009
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T010 · C · 이전 화면 (인과 별도)<br/>L10 직접 분류 없음; R05 레슨 목록 진입 별도<br/>분류·가격 영역 확인"| n_HIPHOPLE_P05_2
  s_n_HIPHOPLE_T011["HIPHOPLE-P05.2 · 동일 화면 상태<br/>문자·숫자·쉼표 입력 표시"]:::substate
  n_HIPHOPLE_P05_2 -.->|"HIPHOPLE-T011 · C · 기존 관측·보고<br/>R05 작성 중<br/>레슨 분류 선택·가격 문자열 입력"| s_n_HIPHOPLE_T011
  s_n_HIPHOPLE_T012["HIPHOPLE-P05 · 동일 화면 상태<br/>입력값 표시; JS 검사 보고"]:::substate
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T012 · C · 기존 관측·보고<br/>L10/R05 작성 폼 별도<br/>제목·본문·파일·태그·공개 설정 입력"| s_n_HIPHOPLE_T012
  x_n_HIPHOPLE_T013["HIPHOPLE-T013 · 도착 미확인"]:::unresolved
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T013 · C · 미확인<br/>수동 저장/불러오기 도구<br/>임시 저장/불러오기"| x_n_HIPHOPLE_T013
  n_HIPHOPLE_P05 -.->|"HIPHOPLE-T014 · C · URL 변경<br/>레슨 선택·등록 뒤 상세 33839079"| n_HIPHOPLE_P06
  n_HIPHOPLE_P04 -.->|"HIPHOPLE-T015 · R · 기존 관측·보고<br/>L10POST<br/>레슨 목록에서 대상 글 열기"| n_HIPHOPLE_P06
  n_HIPHOPLE_P06 -.->|"HIPHOPLE-T016 · R · 이전 화면 (인과 별도)<br/>L10POST<br/>레슨 목록 확인"| n_HIPHOPLE_P04
  n_HIPHOPLE_P09 -.->|"HIPHOPLE-T017 · R · 기존 관측·보고<br/>L10 회원 정보 별도 탭<br/>작성 글 조회"| n_HIPHOPLE_P10
  n_HIPHOPLE_P10 -.->|"HIPHOPLE-T018 · R · 후보<br/>작성 글 목록<br/>대상 글 선택"| n_HIPHOPLE_P06
  n_HIPHOPLE_P06 -->|"HIPHOPLE-T019 · U · 수정 URL 진입<br/>동일 글 ID와 기존값 확인"| n_HIPHOPLE_P07
  x_n_HIPHOPLE_T020["HIPHOPLE-T020 · 도착 미확인"]:::unresolved
  n_HIPHOPLE_P07 -.->|"HIPHOPLE-T020 · U · 기존값이 채워진 수정 폼 확인<br/>변경 저장과 재조회 미검증"| x_n_HIPHOPLE_T020
  n_HIPHOPLE_P06 -.->|"HIPHOPLE-T021 · D · 이전 화면 (인과 별도)<br/>L10POST 본인 글<br/>삭제 선택"| n_HIPHOPLE_P08
  n_HIPHOPLE_P08 -.->|"HIPHOPLE-T022 · D · R04 영상<br/>같은 상세 ID 33839079 부재 알림"| n_HIPHOPLE_P11
  n_HIPHOPLE_P08 -.->|"HIPHOPLE-T023 · D · 후보<br/>취소 제어 표시<br/>취소"| n_HIPHOPLE_P06
  n_HIPHOPLE_P11 -.->|"HIPHOPLE-T024 · D/R · 이전 화면 (인과 별도)<br/>L10POST 삭제 후<br/>작성 글 첫 페이지 확인"| n_HIPHOPLE_P10
  n_HIPHOPLE_P11 -.->|"HIPHOPLE-T025 · D/R · 영상의 레슨 탭 표시 범위 대조<br/>동일 ID와 전체 페이지 미확인"| n_HIPHOPLE_P04
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
  class n_HIPHOPLE_P05_3 candidate;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### HIPHOPLE-C — 장터 레슨 게시글 신규 등록

- 기존 판정: 한정 결과 근거; 사례: L10/L10POST 기존 회원 Lv.1(보고); L5AUTO 별도
- 관측 결과: R04 영상에서 쓰기 URL `index.php?mid=market&act=dispBoardWrite` 등록 뒤 상세 URL `/market/33839079`에 제목·가격 표시
- 동일 대상 한계: 상세 URL에서 ID `33839079` 확인; 제목·가격은 레슨 목록에서도 일치하나 목록 DOM/요청의 문서 ID와 연결되지는 않음
- 미확인: 자동 저장 복구와 신규 등록 구별, 같은 ID의 목록 연결, 등록 제한·가격 서버 검증·실제 요청/응답

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R05 레슨 목록 진입 | HIPHOPLE-T004 → HIPHOPLE-T005 → HIPHOPLE-T010 → HIPHOPLE-T011 → HIPHOPLE-T012 | 초기 레슨 분류; 게시 미실행 |
| R04 L10 직접 쓰기 사례 | HIPHOPLE-T010 → HIPHOPLE-T014 → HIPHOPLE-T016 | 상세 `/market/33839079`의 제목·가격 확인; 목록 제목·가격은 일치하나 동일 ID 미확인 |
| L5AUTO 별도 | HIPHOPLE-T006 → HIPHOPLE-T007 → HIPHOPLE-T008 → HIPHOPLE-T009 → HIPHOPLE-T013 | 자동 저장 안내 및 복구 확인창 기록; 복구 확인/취소 뒤 값 복원은 미관측, 기존 게시글 수정과 별개 |

### HIPHOPLE-R — 레슨 목록·게시글 상세·작성 글

- 기존 판정: 한정 결과 근거; 사례: L10POST
- 관측 결과: 상세 URL `/market/33839079`와 레슨 목록에 같은 제목·가격이 표시됨; 게시글 상세 하단에 `수정`·`삭제` 제어가 표시됨
- 동일 대상 한계: 상세·삭제 확인 중 주소의 ID는 `33839079`; 목록 항목과 ID 대조 및 작성 글 전체/검색·페이지네이션은 미확인
- 미확인: 정확한 동일 ID와 작성 글 페이지네이션 및 공개 조회

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| L10POST 레슨 목록·상세 | HIPHOPLE-T015 → HIPHOPLE-T016 | 제목·가격 표시 |
| 회원 정보 및 작성 글 별도 | HIPHOPLE-T017 → HIPHOPLE-T018 | 목록 경로/실제 선택 미확인 |

### HIPHOPLE-U — 기존 레슨 게시글 수정

- 기존 판정: 버튼 확인; 사례: L10POST
- 관측 결과: 기존 로그인 세션에서 본인 글 상세 → 수정 폼 진입을 직접 확인했다. [수정 URL 및 입력 비교](04-evidence.md#live-form-observation)
- 동일 대상: 상세와 수정 화면의 게시글 ID가 같았다. 저장은 실행하지 않았다.
- 미확인: 신규·수정 폼의 전체 제약, 권한 분기, 같은 ID의 저장 결과.

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 수정 폼 진입 | HIPHOPLE-T019 → HIPHOPLE-T020 | 수정 폼 확인, 저장 미확인 |

### HIPHOPLE-D — 본인 레슨 게시글 삭제

- 기존 판정: 부분 확인; 사례: L10POST
- 관측 결과: 삭제 확인 화면에 제목·가격이 표시되고, 영상 주소 `/market/33839079`에서 삭제 뒤 `대상을 찾을 수 없습니다` 알림과 레슨 탭 목록을 확인; 목록 화면 범위에 시연 제목 없음
- 동일 대상 한계: 상세 URL과 삭제 확인 행동의 ID는 `33839079`; 목록 항목 ID 대조·전체 페이지 부재·HTTP 상태는 미확인
- 미확인: 알림 문구의 정확한 처리 의미와 지속성, 레슨 탭/작성 글 전체 검색, 삭제 후 같은 ID 직접 재조회 결과

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| L10POST 본인 글 삭제 | HIPHOPLE-T021 → HIPHOPLE-T022 → HIPHOPLE-T025 | 확인 화면·주소 ID `33839079`·알림·레슨 탭 목록의 제한된 화면을 연결; HTTP·전체 목록 미확인 |
| 작성 글 조회 | HIPHOPLE-T024 | 삭제 뒤 작성 글 첫 페이지 부재 보고; 전체 페이지/ID 대조 미확인 |
| 취소 후보 | HIPHOPLE-T023 | 미실행 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.

2026-12-15 직접 열람: 거래·장터 ‘내가 쓴 글’ 검색 결과에서 본인 레슨 글을 열고 수정 선택. 상세 경로의 글 번호와 수정 URL의 document_srl 일치 확인. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
