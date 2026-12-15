# 뮬 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_MULE_P01["MULE-P01 · 대표 홈<br/>https://www.mule.co.kr/<br/>상태(사례): 로그인(12/10 홈 캡처) / 홈에서 미확인"]
  n_MULE_P02["MULE-P02 · 개인레슨 목록의 로그인 창<br/>https://www.mule.co.kr/bbs/info/lesson<br/>비로그인 사례"]
  n_MULE_P03["MULE-P03 · 개인레슨 게시판<br/>https://www.mule.co.kr/bbs/info/lesson<br/>상태(사례): 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
  n_MULE_P04["MULE-P04 · 개인레슨 글 작성하기<br/>https://www.mule.co.kr/bbs/info/lesson?v=w<br/>상태(사례): 로그인(로그아웃 표시) / 새 글(기존 글 없음 기록)"]
  n_MULE_P04_1["MULE-P04.1 · 주소검색<br/>부모 MULE-P04 · P04 주소검색 영역<br/>상태(사례): 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
  n_MULE_P05["MULE-P05 · 프리미엄 결제<br/>https://www.mule.co.kr/premium/lesson/{글번호}<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06["MULE-P06 · 게시글 상세<br/>https://www.mule.co.kr/bbs/info/lesson?v=v#38;idx={글번호}<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06_1["MULE-P06.1 · 삭제 확인<br/>부모 MULE-P06 · P06 삭제 확인<br/>상태(사례): 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
  n_MULE_P06_2["MULE-P06.2 · 삭제 결과 안내 후보<br/>부모 MULE-P06 · P06 동일 글 주소 재조회 및 P03 목록<br/>상태(사례): 로그인(보고) / 신규 시연 글 삭제 후 조회(보고)"]
  n_MULE_P07["MULE-P07 · 수정 화면<br/>https://www.mule.co.kr/bbs/info/lesson?idx={글번호}&amp;…&amp;v=w<br/>본인 글 기존값 표시"]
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
  x_n_MULE_T009["MULE-T009 · 첫 도착 미확인"]:::unresolved
  n_MULE_P05 -.->|"MULE-T009 · C · 유료서비스 이용안함<br/>이후 목록과 같은 ID 상세 관측"| x_n_MULE_T009
  x_n_MULE_T010["MULE-T010 · 도착 미확인"]:::unresolved
  n_MULE_P05 -.->|"MULE-T010 · C · 미확인<br/>유료 안내 1주 5,500원 사례<br/>결제하기"| x_n_MULE_T010
  n_MULE_P03 -.->|"MULE-T011 · R · 기존 관측·보고<br/>M10POST 기존 게시글<br/>대상 글 열기"| n_MULE_P06
  n_MULE_P06 -.->|"MULE-T012 · R · 기존 관측·보고<br/>M10POST 무료 게시<br/>개인레슨 목록 확인"| n_MULE_P03
  n_MULE_P06 -->|"MULE-T013 · U · 수정 URL 진입<br/>동일 글 ID와 기존값 확인"| n_MULE_P07
  x_n_MULE_T014["MULE-T014 · 도착 미확인"]:::unresolved
  n_MULE_P07 -.->|"MULE-T014 · U · 기존값이 채워진 수정 폼 확인<br/>변경 저장과 재조회 미검증"| x_n_MULE_T014
  n_MULE_P06 -.->|"MULE-T015 · D · 기존 관측·보고<br/>M5/M10POST 본인 무료 글 별도<br/>삭제 선택"| n_MULE_P06_1
  n_MULE_P06_1 -.->|"MULE-T016 · D · R04 영상<br/>삭제 확인 뒤 목록 복귀, 같은 idx 재조회 시 부재 안내"| n_MULE_P06_2
  n_MULE_P06_1 -.->|"MULE-T017 · D · 후보<br/>확인창 취소 버튼<br/>취소"| n_MULE_P06
  n_MULE_P06_2 -.->|"MULE-T018 · D/R · 삭제 후 목록 화면 대조<br/>시연 제목 미표시, 목록 ID 대응 미확인"| n_MULE_P03
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### MULE-C — 개인레슨 신규 게시글(무료 게시 사례)

- 기존 판정: 한정 결과 근거; 사례: M10/M10POST 기존 가입 18년차·인증 표시; M5 별도
- 관측 결과: R04 영상에서 신규 폼 저장 후 프리미엄 안내의 무료 선택, `/bbs/info/lesson?v=v&idx=69982326` 상세 제목·가격, 삭제 뒤 같은 `idx`의 존재하지 않는 글 화면을 순서대로 확인
- 동일 대상 한계: 영상 URL의 `idx=69982326` 및 프리미엄 경로 ID는 연결됨. 목록 캡처는 같은 제목·작성자·날짜를 보이나 행 번호 `53,814`와 URL ID가 달라 식별자 체계 연결은 미확인
- 미확인: 유료 분기, 공개/비로그인 접근, 서버 요청·응답 및 목록 행 번호와 URL ID의 매핑

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R04 영상 무료 게시 흐름 | MULE-T003 → MULE-T004 → MULE-T008 → MULE-T009 | 프리미엄 페이지에서 `유료서비스 이용안함` 선택; 이후 목록 및 상세 URL ID `69982326` 확인. 첫 도착 URL과 실제 요청은 미확인. |
| R04 목록 화면 대조 | MULE-T012 | 제목 일치; 화면 행 번호 `53,814`는 상세 URL ID와 별도 체계로 보여 동일 ID 매핑 미확인 |
| 주소검색 취소 별도 읽기 사례 | MULE-T005 → MULE-T006 → MULE-T007 | 주소 적용 미확인 |
| 유료 분기 미관측 | MULE-T010 | 결제 실행 없음 |

### MULE-R — 개인레슨 목록/해당 게시글 상세

- 기존 판정: 한정 결과 근거; 사례: M10POST
- 관측 결과: 상세 URL `https://www.mule.co.kr/bbs/info/lesson?v=v&idx=69982326`; 영상의 목록은 같은 제목·작성자·날짜를 표시
- 동일 대상 한계: 상세 ID는 확인. 목록 행 번호 `53,814`와 `idx=69982326` 간 매핑은 근거가 없어 제목 기반 연결만 유지
- 미확인: 비로그인 조회, 공유 URL 정규화 및 목록 번호와 URL ID의 대응

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| M10POST 기존 글 목록/상세 | MULE-T011 → MULE-T012 | 제목·가격 및 목록 기록 |

### MULE-U — 기존 개인레슨 게시글 수정

- 기존 판정: 버튼 확인; 사례: M10POST
- 관측 결과: 기존 로그인 세션에서 본인 글 상세 → 수정 폼 진입을 직접 확인했다. [수정 URL 및 입력 비교](04-evidence.md#live-form-observation)
- 동일 대상: 상세와 수정 화면의 게시글 ID가 같았다. 저장은 실행하지 않았다.
- 미확인: 신규·수정 폼의 전체 제약, 권한 분기, 같은 ID의 저장 결과.

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 수정 폼 진입 | MULE-T013 → MULE-T014 | 수정 폼 확인, 저장 미확인 |

### MULE-D — 본인 게시글 삭제

- 기존 판정: 부분 확인; 사례: M10POST 및 M5POST 별도
- 관측 결과: 영상에서 삭제 확인창에 포인트 차감 안내가 표시된 뒤 목록으로 돌아가고, 기존 URL `idx=69982326` 재열기 시 `존재하지 않는 글입니다` 화면 확인
- 동일 대상 한계: 상세/삭제 후 재조회는 동일 `idx=69982326`; 삭제 전후 목록은 제목 기준으로만 대조 가능하며 행 번호 매핑 미확인
- 미확인: 안내된 포인트가 실제 차감되었는지, 저장소/서버 영구 삭제 여부, 삭제 실패 재시도 조건

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R04 영상 삭제 사례 | MULE-T015 → MULE-T016 → MULE-T018 | 확인창·목록 복귀·동일 `idx=69982326` 부재 화면 직접 연결; 실제 포인트 잔액은 미확인 |
| 취소 후보 | MULE-T017 | 미실행 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.

2026-12-15 직접 열람: 본인 글 상세에서 수정 선택. 상세와 수정 URL의 idx 일치 확인. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
