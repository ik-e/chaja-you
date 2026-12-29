# 힙합플레이야 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_HIPHOPPLAYA_P01["HIPHOPPLAYA-P01 · 대표 홈<br/>https://hiphopplaya.com/<br/>상태(사례): 로그인(H10) / 신규 시연 글 작성"]
  n_HIPHOPPLAYA_P01_1["HIPHOPPLAYA-P01.1 · 계정 메뉴<br/>부모 HIPHOPPLAYA-P01 · P01 계정 메뉴<br/>상태(사례): 로그인(보고) / 신규 시연 글 작성"]
  n_HIPHOPPLAYA_P02["HIPHOPPLAYA-P02 · 로그인 페이지<br/>https://hiphopplaya.com/g2/bbs/login.php<br/>비로그인 사례"]
  n_HIPHOPPLAYA_P03["HIPHOPPLAYA-P03 · 내가 쓴 글<br/>부모 HIPHOPPLAYA-P01.1 · P01.1 내가 쓴 글 메뉴만; 진입 미확인<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
  n_HIPHOPPLAYA_P04["HIPHOPPLAYA-P04 · 홍보 게시판<br/>https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise<br/>상태(사례): 로그인(보고) / 신규 작성 폼"]
  n_HIPHOPPLAYA_P04_1["HIPHOPPLAYA-P04.1 · 로그인 안내<br/>부모 HIPHOPPLAYA-P04 · P04 비로그인 글쓰기 안내; 실제 주소/형태 미확인<br/>상태(사례): 비로그인(보고) / 미확인"]
  n_HIPHOPPLAYA_P05["HIPHOPPLAYA-P05 · 글쓰기<br/>https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise<br/>상태(사례): 로그인(보고) / 신규 작성 폼"]
  n_HIPHOPPLAYA_P05_1["HIPHOPPLAYA-P05.1 · 글 옵션·임시저장/불러오기<br/>부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구<br/>상태(사례): 로그인(보고) / 신규 작성 폼"]
  n_HIPHOPPLAYA_P05_2["HIPHOPPLAYA-P05.2 · 실명 정보 안내<br/>부모 HIPHOPPLAYA-P05 · P05 실명 안내<br/>상태(사례): 로그인(보고) / 신규 시연 글 작성"]
  n_HIPHOPPLAYA_P06["HIPHOPPLAYA-P06 · 글 보기<br/>https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise#38;wr_id={id}<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
  n_HIPHOPPLAYA_P06_1["HIPHOPPLAYA-P06.1 · 삭제 확인<br/>부모 HIPHOPPLAYA-P06 · P06 삭제 확인<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
  n_HIPHOPPLAYA_P07["HIPHOPPLAYA-P07 · 수정 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_HIPHOPPLAYA_P08["HIPHOPPLAYA-P08 · 글 없음 안내 화면 후보<br/>P06 상세 URL 재조회 · bo_table=advertise, 동일 wr_id; URL 템플릿은 P06 참조 · 영상 미확인<br/>상태(사례): 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
  n_HIPHOPPLAYA_P01 -.->|"HIPHOPPLAYA-T001 · 공통 · 이전 화면 (인과 별도)<br/>H10 기존 로그인 회원<br/>계정 메뉴 열기"| n_HIPHOPPLAYA_P01_1
  n_HIPHOPPLAYA_P01 -.->|"HIPHOPPLAYA-T002 · 공통/R · 후보<br/>대표 홈/홍보 목록 별도<br/>홍보 게시판 메뉴 진입"| n_HIPHOPPLAYA_P04
  n_HIPHOPPLAYA_P01_1 -.->|"HIPHOPPLAYA-T003 · 공통/R · 후보<br/>내가 쓴 글 메뉴 표시<br/>내가 쓴 글 선택"| n_HIPHOPPLAYA_P03
  x_n_HIPHOPPLAYA_T004["HIPHOPPLAYA-T004 · 도착 미확인"]:::unresolved
  n_HIPHOPPLAYA_P02 -.->|"HIPHOPPLAYA-T004 · 공통 · 미확인<br/>비로그인 글쓰기 차단 보고<br/>로그인·원래 작성 복귀"| x_n_HIPHOPPLAYA_T004
  n_HIPHOPPLAYA_P04 -.->|"HIPHOPPLAYA-T005 · 공통/C · 기존 관측·보고<br/>R05 12/11 비로그인<br/>글쓰기"| n_HIPHOPPLAYA_P04_1
  n_HIPHOPPLAYA_P04_1 -.->|"HIPHOPPLAYA-T006 · 공통 · 기존 관측·보고<br/>R05 비로그인<br/>로그인 안내 경로 진행"| n_HIPHOPPLAYA_P02
  n_HIPHOPPLAYA_P04 -.->|"HIPHOPPLAYA-T007 · C · 기존 관측·보고<br/>R05 로그인 기존 회원<br/>글쓰기"| n_HIPHOPPLAYA_P05
  s_n_HIPHOPPLAYA_T008["HIPHOPPLAYA-P05 · 동일 화면 상태<br/>입력값 변화; 공란 검사 JS 보고"]:::substate
  n_HIPHOPPLAYA_P05 -.->|"HIPHOPPLAYA-T008 · C · 기존 관측·보고<br/>H10/R05 별도 작성<br/>카테고리·제목·본문·첨부 입력"| s_n_HIPHOPPLAYA_T008
  n_HIPHOPPLAYA_P05 -.->|"HIPHOPPLAYA-T009 · C · 기존 관측·보고<br/>R05 작성폼/H10 별도<br/>글 옵션·임시저장 도구 확인"| n_HIPHOPPLAYA_P05_1
  s_n_HIPHOPPLAYA_T010["HIPHOPPLAYA-P05.1 · 동일 화면 상태<br/>선택 상태/조건부 입력 표시"]:::substate
  n_HIPHOPPLAYA_P05_1 -.->|"HIPHOPPLAYA-T010 · C · 기존 관측·보고<br/>H10 알림방지·검색 노출방지 선택; R05 HTML<br/>옵션 체크·하위 입력"| s_n_HIPHOPPLAYA_T010
  x_n_HIPHOPPLAYA_T011["HIPHOPPLAYA-T011 · 도착 미확인"]:::unresolved
  n_HIPHOPPLAYA_P05_1 -.->|"HIPHOPPLAYA-T011 · C · 미확인<br/>임시저장 도구 표시<br/>임시저장·연습장 가져오기"| x_n_HIPHOPPLAYA_T011
  n_HIPHOPPLAYA_P05 -.->|"HIPHOPPLAYA-T012 · C · 같은 URL 안내창<br/>R04 시연에서 글 등록 후 실명 안내"| n_HIPHOPPLAYA_P05_2
  n_HIPHOPPLAYA_P05_2 -.->|"HIPHOPPLAYA-T013 · C · URL 변경<br/>안내 확인 뒤 상세 wr_id=176485"| n_HIPHOPPLAYA_P06
  n_HIPHOPPLAYA_P04 -.->|"HIPHOPPLAYA-T014 · R · 기존 관측·보고<br/>H10POST<br/>대상 글 열기"| n_HIPHOPPLAYA_P06
  n_HIPHOPPLAYA_P06 -.->|"HIPHOPPLAYA-T015 · R · 이전 화면 (인과 별도)<br/>H10POST<br/>홍보 목록 조회"| n_HIPHOPPLAYA_P04
  n_HIPHOPPLAYA_P03 -.->|"HIPHOPPLAYA-T016 · R · 후보<br/>본인 목록 경로 불명<br/>작성 글 선택"| n_HIPHOPPLAYA_P06
  n_HIPHOPPLAYA_P06 -.->|"HIPHOPPLAYA-T017 · U · 후보<br/>H10POST 수정 버튼 표시<br/>수정 클릭"| n_HIPHOPPLAYA_P07
  x_n_HIPHOPPLAYA_T018["HIPHOPPLAYA-T018 · 도착 미확인"]:::unresolved
  n_HIPHOPPLAYA_P07 -.->|"HIPHOPPLAYA-T018 · U · 미확인<br/>수정 폼 미관측<br/>변경 입력·저장"| x_n_HIPHOPPLAYA_T018
  n_HIPHOPPLAYA_P06 -.->|"HIPHOPPLAYA-T019 · D · 기존 관측·보고<br/>H10POST 본인 글<br/>삭제 선택"| n_HIPHOPPLAYA_P06_1
  n_HIPHOPPLAYA_P06_1 -.->|"HIPHOPPLAYA-T020 · D · 삭제 확인 뒤 홍보 목록 복귀"| n_HIPHOPPLAYA_P04
  n_HIPHOPPLAYA_P06_1 -.->|"HIPHOPPLAYA-T021 · D · 후보<br/>취소 선택지<br/>취소"| n_HIPHOPPLAYA_P06
  n_HIPHOPPLAYA_P04 -.->|"HIPHOPPLAYA-T022 · D/R · 목록 표시 범위 대조<br/>별도 상세 재조회는 P08 보고"| n_HIPHOPPLAYA_P04
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### HIPHOPPLAYA-C — 홍보 게시글 신규 등록

- 기존 판정: 한정 결과 근거; 사례: H10 기존 회원(가입일 과거); H5 신규 작성만 별도
- 관측 결과: R04 영상에서 `write.php?bo_table=advertise` 등록 후 실명 정보 안내창, 확인 후 `board.php?bo_table=advertise&wr_id=176485` 상세, 같은 게시판 목록을 확인
- 동일 대상 한계: 등록 직후 상세와 삭제 전 상세의 주소에서 `wr_id=176485`가 확인됨; 실제 등록 요청·응답 원문은 없음
- 미확인: 실명 안내가 나타나는 계정 조건·실명 입력/저장 효과, 비로그인 접근, 서버 쓰기 응답 및 모든 선택 옵션의 효과

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R05 로그인 작성 구조 | HIPHOPPLAYA-T007 → HIPHOPPLAYA-T008 → HIPHOPPLAYA-T009 → HIPHOPPLAYA-T010 | 작성·옵션 화면; 게시 미실행 |
| H10 R04 게시 사례 | HIPHOPPLAYA-T012 → HIPHOPPLAYA-T013 → HIPHOPPLAYA-T015 | 등록 뒤 실명 정보 안내 확인을 누르면 상세로 진행; 상세 URL ID `176485`; 이 안내가 모든 계정에 적용된다고 일반화하지 않음 |
| 비로그인 차단 | HIPHOPPLAYA-T005 → HIPHOPPLAYA-T006 → HIPHOPPLAYA-T004 | 로그인 후 복귀 미확인 |
| 임시저장 도구 | HIPHOPPLAYA-T011 | 실행·복구 미확인 |

### HIPHOPPLAYA-R — 홍보 목록 및 해당 글 상세

- 기존 판정: 한정 결과 근거; 사례: H10POST
- 관측 결과: 상세 URL `https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=176485`; 삭제 전 동일 URL 및 작성자 글 상세 재확인
- 동일 대상 한계: 등록 직후와 삭제 전 상세는 동일 `wr_id`; 게시판 목록에서 보인 제목·시각과의 DOM/응답 ID 매핑은 미확인
- 미확인: 로그아웃 조회·본인 글 목록 전체 확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| H10POST 홍보 목록/상세 | HIPHOPPLAYA-T014 → HIPHOPPLAYA-T015 | 제목 및 시각 일치 화면 |
| 본인 글 조회 후보 | HIPHOPPLAYA-T003 → HIPHOPPLAYA-T016 | 진입·목록 미확인 |

### HIPHOPPLAYA-U — 기존 홍보 게시글 수정

- 기존 판정: 버튼 확인; 사례: H10POST
- 관측 결과: 본인 게시글 `wr_id=176485` 상세에 `수정` 버튼 표시; 수정 클릭·수정 폼·저장·재조회는 없음
- 동일 대상 한계: 수정 제어 표시를 같은 상세 ID와 연결; 편집 URL은 관측되지 않음
- 미확인: 수정 URL·기존값 복원·신규 작성 폼과의 차이·권한/필드 제약·동일 ID 저장 결과

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 수정 버튼 후보 | HIPHOPPLAYA-T017 → HIPHOPPLAYA-T018 | 수정 폼·저장 미확인 |

### HIPHOPPLAYA-D — 본인 홍보 게시글 삭제

- 기존 판정: 부분 확인; 사례: H10POST
- 관측 결과: 삭제 확인 후 목록으로 복귀, 같은 제목 행이 보이지 않는 화면 확인; 삭제 대상 상세 주소는 `wr_id=176485`
- 동일 대상 한계: 삭제 전 같은 `wr_id`의 상세는 확인됨. 삭제 후 목록은 화면에 보이는 범위만 비교; 동일 URL 재조회와 응답은 원시 자료에서 확인되지 않음
- 미확인: 동일 URL 삭제 후 응답/오류 프레임, 전체 본인 글 조회, 게시물의 영구 삭제 여부

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| H10POST 삭제 사례 | HIPHOPPLAYA-T019 → HIPHOPPLAYA-T020 → HIPHOPPLAYA-T022 | 삭제 전 대상 상세 `wr_id=176485`, 확인 뒤 목록 복귀·화면 범위 내 제목 부재; 동일 URL 재조회는 미확인 |
| 취소 후보 | HIPHOPPLAYA-T021 | 미실행 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.

2026-12-15 직접 열람: 홍보 목록의 글쓰기를 눌러 기존 로그인 세션에서 신규 작성 폼에 도달했다. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
