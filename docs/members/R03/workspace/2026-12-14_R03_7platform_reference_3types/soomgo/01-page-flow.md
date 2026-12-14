# 숨고 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_SOOMGO_P01["SOOMGO-P01 · 대표 홈<br/>https://soomgo.com/<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P01_1["SOOMGO-P01.1 · 고수 계정 메뉴<br/>부모 SOOMGO-P01 · P01 고수 계정 메뉴<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P02["SOOMGO-P02 · 로그인 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_SOOMGO_P03["SOOMGO-P03 · 고객 모드 홈<br/>부모 SOOMGO-P01.1 · P01.1 고객 전환(11/24)<br/>상태(사례): 로그인 / 고객 받은 견적 표시; 레슨 등록물 미확인"]
  n_SOOMGO_P03_1["SOOMGO-P03.1 · 고객 계정 메뉴<br/>부모 SOOMGO-P03 · P03 고객 계정 메뉴<br/>상태(사례): 로그인 / 고객 받은 견적 표시; 레슨 등록물 미확인"]
  n_SOOMGO_P04["SOOMGO-P04 · 최초 고수 준비 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_SOOMGO_P05["SOOMGO-P05 · 고수 요청·견적 홈<br/>부모 SOOMGO-P03.1 · P03.1 고수 전환(11/24)<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P06["SOOMGO-P06 · 고수 프로필<br/>https://soomgo.com/profile<br/>상태(사례): 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
  n_SOOMGO_P06_1["SOOMGO-P06.1 · 내 소개 편집<br/>부모 SOOMGO-P06 · P06 내 소개 편집<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P06_2["SOOMGO-P06.2 · 서비스 상세 설명<br/>부모 SOOMGO-P06 · P06 서비스 상세 설명<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P06_3["SOOMGO-P06.3 · 경력<br/>부모 SOOMGO-P06 · P06 경력 편집<br/>상태(사례): 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
  n_SOOMGO_P06_4["SOOMGO-P06.4 · 활동 지역·범위<br/>부모 SOOMGO-P06 · P06 활동 지역·범위<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P06_5["SOOMGO-P06.5 · 포트폴리오<br/>부모 SOOMGO-P06 · P06 포트폴리오 진입; 별도 주소 미확인<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P06_6["SOOMGO-P06.6 · 기타 프로필 구역<br/>부모 SOOMGO-P06 · P06 기타 구역<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P07["SOOMGO-P07 · 제공 서비스 관리<br/>https://soomgo.com/profile/services<br/>상태(사례): 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
  n_SOOMGO_P07_1["SOOMGO-P07.1 · 서비스 추가<br/>부모 SOOMGO-P07 · P07 서비스 추가 팝업<br/>상태(사례): 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
  n_SOOMGO_P07_1_1["SOOMGO-P07.1.1 · 검색·선택 상태<br/>부모 SOOMGO-P07.1 · P07.1 검색·선택<br/>상태(사례): 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
  n_SOOMGO_P07_1_2["SOOMGO-P07.1.2 · 대표 서비스 해제 차단 안내<br/>부모 SOOMGO-P07.1 · P07.1 대표 해제 차단 조건<br/>상태(사례): 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
  n_SOOMGO_P08["SOOMGO-P08 · 서비스별 질문지<br/>부모 SOOMGO-P07 · P07 서비스별 질문지(11/24)<br/>상태(사례): 로그인(보고) / 기존 고수 프로필"]
  n_SOOMGO_P09["SOOMGO-P09 · 공개 프로필<br/>https://soomgo.com/profile/users/{id}?from=my_info_preview<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P10["SOOMGO-P10 · 마켓 상품 관리<br/>https://soomgo.com/mypage/market/my-products<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P11["SOOMGO-P11 · 스마트견적<br/>https://soomgo.com/instant-match<br/>상태(사례): 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
  n_SOOMGO_P01 -.->|"SOOMGO-T001 · 공통 · 기존 관측·보고<br/>기존 고수 로그인<br/>계정 메뉴 열기"| n_SOOMGO_P01_1
  n_SOOMGO_P01_1 -.->|"SOOMGO-T002 · 공통 · 기존 관측·보고<br/>S24 기존 고수 사례<br/>고객 전환"| n_SOOMGO_P03
  n_SOOMGO_P03 -.->|"SOOMGO-T003 · 공통 · 이전 화면 (인과 별도)<br/>S24 기존 전환 가능 계정<br/>고객 계정 메뉴 열기"| n_SOOMGO_P03_1
  n_SOOMGO_P03_1 -.->|"SOOMGO-T004 · 공통 · 기존 관측·보고<br/>R05/S24 기존 고수 권한<br/>고수 전환"| n_SOOMGO_P05
  x_n_SOOMGO_T005["SOOMGO-T005 · 도착 미확인"]:::unresolved
  n_SOOMGO_P02 -.->|"SOOMGO-T005 · 공통 · 미확인<br/>비로그인/만료 미관측<br/>로그인 및 원래 경로 복귀"| x_n_SOOMGO_T005
  x_n_SOOMGO_T006["SOOMGO-T006 · 도착 미확인"]:::unresolved
  n_SOOMGO_P04 -.->|"SOOMGO-T006 · 공통 · 미확인<br/>신규 계정 미관측<br/>최초 고수 준비/인증"| x_n_SOOMGO_T006
  n_SOOMGO_P05 -.->|"SOOMGO-T007 · 공통/R · 기존 관측·보고<br/>기존 고수 모드<br/>프로필 열기"| n_SOOMGO_P06
  n_SOOMGO_P06 -.->|"SOOMGO-T008 · R/U · 이전 화면 (인과 별도)<br/>S10/S11/R05 별도 기존 고수<br/>내 소개 편집 열기"| n_SOOMGO_P06_1
  s_n_SOOMGO_T009["SOOMGO-P06.1 · 동일 화면 상태<br/>저장 버튼 활성 보고"]:::substate
  n_SOOMGO_P06_1 -.->|"SOOMGO-T009 · U · 기존 관측·보고<br/>S11 같은 값 재입력<br/>소개·연락시간 등 편집"| s_n_SOOMGO_T009
  n_SOOMGO_P06_1 -.->|"SOOMGO-T010 · U · 기존 관측·보고<br/>S10 변경·복구; S11 같은 값 재저장 별도<br/>저장"| n_SOOMGO_P06
  n_SOOMGO_P06 -.->|"SOOMGO-T011 · R/U · 기존 관측·보고<br/>기존 지정 고수<br/>서비스 상세 설명 편집 열기"| n_SOOMGO_P06_2
  n_SOOMGO_P06_2 -.->|"SOOMGO-T012 · U · 기존 관측·보고<br/>S11 같은 값 저장<br/>상세 설명 입력 후 저장하기"| n_SOOMGO_P06
  n_SOOMGO_P06 -.->|"SOOMGO-T013 · R/U · 기존 관측·보고<br/>R05 기존 고수<br/>경력 편집 열기"| n_SOOMGO_P06_3
  x_n_SOOMGO_T014["SOOMGO-T014 · 도착 미확인"]:::unresolved
  n_SOOMGO_P06_3 -.->|"SOOMGO-T014 · U · 미확인<br/>경력 영역만<br/>경력 입력·추가·저장"| x_n_SOOMGO_T014
  n_SOOMGO_P06 -.->|"SOOMGO-T015 · R/U · 기존 관측·보고<br/>R05 활동지역 팝업 사례<br/>활동 지역 편집 진입"| n_SOOMGO_P06_4
  x_n_SOOMGO_T016["SOOMGO-T016 · 도착 미확인"]:::unresolved
  n_SOOMGO_P06_4 -.->|"SOOMGO-T016 · U · 미확인<br/>지역·범위 변경 미검증<br/>지역/범위 입력·저장"| x_n_SOOMGO_T016
  n_SOOMGO_P06 -.->|"SOOMGO-T017 · R/U · 이전 화면 (인과 별도)<br/>S24 프로필 15%, 별도 사례<br/>포트폴리오 관리 열기"| n_SOOMGO_P06_5
  x_n_SOOMGO_T018["SOOMGO-T018 · 도착 미확인"]:::unresolved
  n_SOOMGO_P06_5 -.->|"SOOMGO-T018 · U · 미확인<br/>포트폴리오 폼 미완<br/>포트폴리오 입력·저장"| x_n_SOOMGO_T018
  n_SOOMGO_P06 -.->|"SOOMGO-T019 · R/U · 기존 관측·보고<br/>기존 고수<br/>대표 서비스·기타 편집 구역 열기"| n_SOOMGO_P06_6
  x_n_SOOMGO_T020["SOOMGO-T020 · 도착 미확인"]:::unresolved
  n_SOOMGO_P06_6 -.->|"SOOMGO-T020 · U · 미확인<br/>기타 프로필 구역<br/>대표 서비스 변경/다른 구역 저장"| x_n_SOOMGO_T020
  n_SOOMGO_P06 -.->|"SOOMGO-T021 · C/R/D · 기존 관측·보고<br/>기존 고수<br/>제공 서비스 관리 선택"| n_SOOMGO_P07
  n_SOOMGO_P07 -.->|"SOOMGO-T022 · C/D · 기존 관측·보고<br/>S3/R05 기존 대표 보컬, S24 별도<br/>서비스 추가"| n_SOOMGO_P07_1
  n_SOOMGO_P07_1 -.->|"SOOMGO-T023 · C/D · 기존 관측·보고<br/>R05 기존 대표 보컬 3/20<br/>서비스 검색"| n_SOOMGO_P07_1_1
  s_n_SOOMGO_T024["SOOMGO-P07.1.1 · 동일 화면 상태<br/>4/20 및 등록 버튼 활성"]:::substate
  n_SOOMGO_P07_1_1 -.->|"SOOMGO-T024 · C · 이전 화면 (인과 별도)<br/>S3 기존 3/20<br/>미선택 보컬 공연 선택"| s_n_SOOMGO_T024
  s_n_SOOMGO_T025["SOOMGO-P07.1.1 · 동일 화면 상태<br/>3/20, 버튼 활성 유지"]:::substate
  n_SOOMGO_P07_1_1 -.->|"SOOMGO-T025 · C · 이전 화면 (인과 별도)<br/>S3 이번에 선택한 공연<br/>다시 해제"| s_n_SOOMGO_T025
  n_SOOMGO_P07_1_1 -.->|"SOOMGO-T026 · D · 이전 화면 (인과 별도)<br/>S3 기존 대표 보컬<br/>대표 서비스 체크 해제 시도"| n_SOOMGO_P07_1_2
  n_SOOMGO_P07_1_2 -.->|"SOOMGO-T027 · D · 이전 화면 (인과 별도)<br/>S3 동일 대표 해제 차단 사례<br/>차단 뒤 체크 상태 확인"| n_SOOMGO_P07_1_1
  n_SOOMGO_P07_1_1 -.->|"SOOMGO-T028 · C/D · 후보<br/>등록하기 활성 관측; 실제 클릭 없음<br/>등록하기(신규 선택/일반 해제 조건)"| n_SOOMGO_P07
  x_n_SOOMGO_T029["SOOMGO-T029 · 도착 미확인"]:::unresolved
  n_SOOMGO_P07 -.->|"SOOMGO-T029 · D · 후보<br/>S24 휴지통 아이콘 표시<br/>일반 서비스 삭제 아이콘 클릭"| x_n_SOOMGO_T029
  n_SOOMGO_P07 -.->|"SOOMGO-T030 · C/U · 기존 관측·보고<br/>S24 미디·컴퓨터작곡 서비스<br/>서비스별 질문지 진입"| n_SOOMGO_P08
  x_n_SOOMGO_T031["SOOMGO-T031 · 도착 미확인"]:::unresolved
  n_SOOMGO_P08 -.->|"SOOMGO-T031 · C/U · 미확인<br/>S24 미디 질문지만<br/>프로그램·목적 선택 후 저장"| x_n_SOOMGO_T031
  n_SOOMGO_P06 -.->|"SOOMGO-T032 · R · 기존 관측·보고<br/>기존 고수 로그인<br/>미리보기"| n_SOOMGO_P09
  n_SOOMGO_P06 -.->|"SOOMGO-T033 · R · 별도 범위<br/>S11 별도 가격 자원 읽기<br/>마켓 상품 관리 이동"| n_SOOMGO_P10
  n_SOOMGO_P06 -.->|"SOOMGO-T034 · R · 별도 범위<br/>S11 별도 견적 자원 읽기<br/>스마트견적 진입"| n_SOOMGO_P11
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### SOOMGO-C — 제공 서비스 연결 추가(프로필 신규 생성 아님)

- 기존 판정: 부분 확인; 사례: S3/R05 기존 고수 본인 대표 보컬; S24 별도
- 관측 결과: 선택 상태 변경만 확인. 등록하기 클릭 및 제공 서비스 연결 유지 미확인
- 동일 대상 한계: 팝업 세션 하나에 대한 선택 상태. 새 영속 자원 식별자 없음
- 미확인: 미선택 실제 레슨 등록·질문지·연결 재조회, 최초 고수 준비, 일반 서비스와 대표 구분

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| S3/R05 기존 대표 보컬, 선택 UI | SOOMGO-T021 → SOOMGO-T022 → SOOMGO-T023 → SOOMGO-T024 → SOOMGO-T025 | 3→4→3/20; 저장 미실행 |
| 실제 연결 저장 후보 | SOOMGO-T028 | 영구 추가 미확인 |
| S24 미디 질문지 별도 | SOOMGO-T030 → SOOMGO-T031 | 질문지의 저장 미관측 |

### SOOMGO-R — 관리 프로필/공개 프로필, 제공 서비스 조회

- 기존 판정: 한정 결과 근거; 사례: S10 지정 고수 랩; S3/R05 대표 보컬 별도
- 관측 결과: S01 관리 프로필 대표 랩, S02/S03 공개 프로필 모양 및 연락 시간, S05 상세 설명
- 동일 대상 한계: 같은 프로필 사진/리뷰/대표 서비스로 한정 연결; 공개 URL의 {id} 원값 재기록 안 함
- 미확인: 로그아웃 공개 조회/서비스별 데이터·가격 자원 상세(별도 업무)

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 기존 고수 프로필/서비스 조회 | SOOMGO-T007 → SOOMGO-T021 | 기존 프로필·제공 서비스 표시 |
| S10/S11 로그인 미리보기 | SOOMGO-T032 | 공개 모양/값 확인; 비로그인 공개 미확인 |

### SOOMGO-U — 기존 고수 프로필 소개/연락시간, 상세 설명

- 기존 판정: 한정 결과 근거; 사례: S10 값 변경·복구; S11 같은 값 재저장 별도
- 관측 결과: S02 시연 소개와 10:00~22:00, S03 원래 소개와 00:00~00:00; S04/S05 설명 표시(전체 대조 불가)
- 동일 대상 한계: S01~S03 사진·리뷰·서비스 일치, 고정 ID 연속/비로그인 조회 미확인
- 미확인: 경력·활동 지역·포트폴리오 등 다른 구역, 동일 ID 재조회, S11 동일값 저장 인과관계

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| S11 같은 값 재저장 사례 | SOOMGO-T008 → SOOMGO-T009 → SOOMGO-T010 → SOOMGO-T011 → SOOMGO-T012 → SOOMGO-T032 | 두 팝업 별도 저장; 실제 값 변경은 S10 별도 |
| 기타 구역 진입·저장 공백 | SOOMGO-T013 → SOOMGO-T014 → SOOMGO-T015 → SOOMGO-T016 → SOOMGO-T017 → SOOMGO-T018 → SOOMGO-T019 → SOOMGO-T020 | 일부 폼/저장 미확인 |

### SOOMGO-D — 제공 서비스 연결 제거

- 기존 판정: 부분 확인; 사례: S3 기존 대표 보컬 레슨
- 관측 결과: 대표 서비스 삭제 불가 안내, 체크 유지·등록하기 회색(이전 R03 직접 대조). 신규 선택 취소는 기존 연결 삭제 아님
- 동일 대상 한계: 대표 서비스 대상 확인; 일반 서비스 실제 삭제 대상 없음
- 미확인: 대표 변경 후 일반 서비스 제거/저장/부재, 프로필 자체 삭제와 구분

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| S3 대표 해제 차단 | SOOMGO-T022 → SOOMGO-T023 → SOOMGO-T026 → SOOMGO-T027 | 실패/차단, 삭제 성공 아님 |
| 일반 서비스 제거 후보 | SOOMGO-T028 → SOOMGO-T029 | 실제 해제·저장·재조회 미확인 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.
