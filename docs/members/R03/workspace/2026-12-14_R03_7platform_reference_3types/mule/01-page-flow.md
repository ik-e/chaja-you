# 뮬 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_MULE_P01["MULE-P01 · 대표 홈<br/>https://www.mule.co.kr/<br/>상태(사례): 로그인(12/10 홈 캡처) / 홈에서 미확인"]
  n_MULE_P02["MULE-P02 · 로그인 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_MULE_P03["MULE-P03 · 개인레슨 게시판<br/>https://www.mule.co.kr/bbs/info/lesson<br/>상태(사례): 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
  n_MULE_P04["MULE-P04 · 개인레슨 글 작성하기<br/>https://www.mule.co.kr/bbs/info/lesson?v=w<br/>상태(사례): 로그인(로그아웃 표시) / 새 글(기존 글 없음 기록)"]
  n_MULE_P04_1["MULE-P04.1 · 주소검색<br/>부모 MULE-P04 · P04 주소검색 영역<br/>상태(사례): 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
  n_MULE_P05["MULE-P05 · 프리미엄 결제<br/>https://www.mule.co.kr/premium/lesson/{글번호}<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06["MULE-P06 · 게시글 상세<br/>https://www.mule.co.kr/bbs/info/lesson?v=v#38;idx={글번호}<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06_1["MULE-P06.1 · 삭제 확인<br/>부모 MULE-P06 · P06 삭제 확인<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06_2["MULE-P06.2 · 삭제 결과 안내 후보<br/>부모 MULE-P06 · P06 동일 글 주소 재조회 및 P03 목록<br/>상태(사례): 로그인(보고) / 신규 시연 글 삭제 후 조회(보고)"]
  n_MULE_P07["MULE-P07 · 수정 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_MULE_P01 -.->|"MULE-T001 · 공통/R · 후보<br/>기존 로그인 홈·개인레슨 메뉴 표시<br/>개인레슨 메뉴 선택"| n_MULE_P03
  x_n_MULE_T002["MULE-T002 · 도착 미확인"]:::unresolved
  n_MULE_P02 -.->|"MULE-T002 · 공통 · 미확인<br/>비로그인/만료 미관측<br/>로그인·작업 복귀"| x_n_MULE_T002
  n_MULE_P03 -.->|"MULE-T003 · C · 기존 관측·보고<br/>R05 기존 로그인 회원<br/>글쓰기"| n_MULE_P04
  s_n_MULE_T004["MULE-P04 · 동일 화면 상태<br/>작성값 표시"]:::substate
  n_MULE_P04 -.->|"MULE-T004 · C · 기존 관측·보고<br/>M5/R04 별도 새 글<br/>구분·지역·내용·가격 등 입력 및 약관 동의"| s_n_MULE_T004
  n_MULE_P04 -.->|"MULE-T005 · C · 기존 관측·보고<br/>R05 12/11 읽기 전용<br/>주소검색 열기"| n_MULE_P04_1
  n_MULE_P04_1 -.->|"MULE-T006 · C · 기존 관측·보고<br/>R05 검색 창<br/>취소"| n_MULE_P04
  x_n_MULE_T007["MULE-T007 · 도착 미확인"]:::unresolved
  n_MULE_P04_1 -.->|"MULE-T007 · C · 미확인<br/>실제 선택 미관측<br/>주소 검색·결과 선택"| x_n_MULE_T007
  n_MULE_P04 -.->|"MULE-T008 · C · 기존 관측·보고<br/>M5/R04 무료 게시 별도 사례<br/>입력·약관 동의 후 저장"| n_MULE_P05
  n_MULE_P05 -.->|"MULE-T009 · C · 기존 관측·보고<br/>M5 무료 분기<br/>유료서비스 이용안함"| n_MULE_P06
  x_n_MULE_T010["MULE-T010 · 도착 미확인"]:::unresolved
  n_MULE_P05 -.->|"MULE-T010 · C · 미확인<br/>유료 안내 1주 5,500원 사례<br/>결제하기"| x_n_MULE_T010
  n_MULE_P03 -.->|"MULE-T011 · R · 기존 관측·보고<br/>M10POST 기존 게시글<br/>대상 글 열기"| n_MULE_P06
  n_MULE_P06 -.->|"MULE-T012 · R · 기존 관측·보고<br/>M10POST 무료 게시<br/>개인레슨 목록 확인"| n_MULE_P03
  n_MULE_P06 -.->|"MULE-T013 · U · 후보<br/>M10POST 수정 버튼 표시<br/>수정 버튼 클릭"| n_MULE_P07
  x_n_MULE_T014["MULE-T014 · 도착 미확인"]:::unresolved
  n_MULE_P07 -.->|"MULE-T014 · U · 미확인<br/>수정 화면 미관측<br/>변경 입력·저장"| x_n_MULE_T014
  n_MULE_P06 -.->|"MULE-T015 · D · 기존 관측·보고<br/>M5/M10POST 본인 무료 글 별도<br/>삭제 선택"| n_MULE_P06_1
  n_MULE_P06_1 -.->|"MULE-T016 · D · 기존 관측·보고<br/>M5/M10POST 별도<br/>삭제 확인"| n_MULE_P06_2
  n_MULE_P06_1 -.->|"MULE-T017 · D · 후보<br/>확인창 취소 버튼<br/>취소"| n_MULE_P06
  n_MULE_P06_2 -.->|"MULE-T018 · D/R · 기존 관측·보고<br/>M10POST<br/>목록 복귀·기존 주소 재조회"| n_MULE_P03
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### MULE-C — 개인레슨 신규 게시글(무료 게시 사례)

- 기존 판정: 한정 결과 근거; 사례: M10/M10POST 기존 가입 18년차·인증 표시; M5 별도
- 관측 결과: M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소
- 동일 대상 한계: 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지
- 미확인: 프리미엄 유료 분기, 작성자 로그인과 별개 공개 접근, 동일 ID 전체 기록/오류 처리

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R05 M5 무료 게시 흐름 | MULE-T003 → MULE-T004 → MULE-T008 → MULE-T009 | 무료 선택 뒤 상세 표시; 실제 요청 미확인 |
| M10POST R04 목록·상세 별도 | MULE-T012 | 목록 표시; R05 사례와 합치지 않음 |
| 주소검색 취소 별도 읽기 사례 | MULE-T005 → MULE-T006 → MULE-T007 | 주소 적용 미확인 |
| 유료 분기 미관측 | MULE-T010 | 결제 실행 없음 |

### MULE-R — 개인레슨 목록/해당 게시글 상세

- 기존 판정: 한정 결과 근거; 사례: M10POST
- 관측 결과: M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL
- 동일 대상 한계: 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록
- 미확인: 비로그인 조회, 정확한 canonical URL과 공유 URL 관계 확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| M10POST 기존 글 목록/상세 | MULE-T011 → MULE-T012 | 제목·가격 및 목록 기록 |

### MULE-U — 기존 개인레슨 게시글 수정

- 기존 판정: 버튼 확인; 사례: M10POST
- 관측 결과: 수정 화면/저장/변경값 재조회 없음
- 동일 대상 한계: 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행
- 미확인: 수정 화면 진입, 폼·권한·제약, 동일 ID 변경값 재조회

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 수정 버튼 후보 | MULE-T013 → MULE-T014 | 수정 폼·저장 미확인 |

### MULE-D — 본인 게시글 삭제

- 기존 판정: 부분 확인; 사례: M10POST 및 M5POST 별도
- 관측 결과: M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치)
- 동일 대상 한계: M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만
- 미확인: 동일 글 주소/영상 시간 연결, 목록 위치 재대조, 실제 차감. 삭제 실패 재시도 조건

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| M5/M10POST 각 삭제 사례 | MULE-T015 → MULE-T016 → MULE-T018 | 삭제 메시지·목록/주소 재조회 보고; 동일 ID·포인트 미확인 |
| 취소 후보 | MULE-T017 | 미실행 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.
