# 프람피 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_PROMPIE_P01["PROMPIE-P01 · 대표 홈<br/>https://prompie.com/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P01_1["PROMPIE-P01.1 · 사이드 메뉴<br/>부모 PROMPIE-P01 · P01 사이드 메뉴<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P02["PROMPIE-P02 · 로그인 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P03["PROMPIE-P03 · 최초 전문가 준비 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P04["PROMPIE-P04 · 전문가 프로필<br/>https://prompie.com/partners/profile/me/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P05["PROMPIE-P05 · 기본 정보<br/>https://prompie.com/partners/profile/me/basic/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P06["PROMPIE-P06 · 프로필 제목<br/>https://prompie.com/partners/profile/me/basic/title/<br/>상태(사례): 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
  n_PROMPIE_P07["PROMPIE-P07 · 기본 정보 하위 폼 — 활동명<br/>부모 미확인 · https://prompie.com/partners/profile/me/basic/name/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P08["PROMPIE-P08 · 기본 정보 하위 폼 — 주소<br/>부모 미확인 · https://prompie.com/partners/profile/me/basic/address/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P09["PROMPIE-P09 · 기본 정보 하위 폼 — 가격 정보<br/>부모 미확인 · https://prompie.com/partners/profile/me/basic/price/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P10["PROMPIE-P10 · 기본 정보 하위 폼 — 연령대<br/>부모 미확인 · https://prompie.com/partners/profile/me/basic/age/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P11["PROMPIE-P11 · 기본 정보 하위 폼 — 사진<br/>부모 미확인 · https://prompie.com/partners/profile/me/basic/picture/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P12["PROMPIE-P12 · 위치 및 이동<br/>https://prompie.com/partners/profile/me/location/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P13["PROMPIE-P13 · 전문가 소개<br/>https://prompie.com/partners/profile/me/description/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P14["PROMPIE-P14 · 이력<br/>https://prompie.com/partners/profile/me/career/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P14_1["PROMPIE-P14.1 · 이력 추가·수정 양식<br/>부모 PROMPIE-P14 · P14 이력 추가 양식<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P15["PROMPIE-P15 · 제공 레슨 분야<br/>https://prompie.com/partners/profile/me/services/<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P15_1["PROMPIE-P15.1 · 하위 분야 체크 목록<br/>부모 PROMPIE-P15 · P15 하위 분야 체크 목록<br/>상태(사례): 로그인(보고) / 기존 보컬·랩 분야"]
  n_PROMPIE_P16["PROMPIE-P16 · 레슨 소개<br/>https://prompie.com/partners/profile/me/service-intro/?service_code={service_code}<br/>상태(사례): 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
  n_PROMPIE_P17["PROMPIE-P17 · 커리큘럼 수정<br/>부모 PROMPIE-P16 · P16 커리큘럼 수정 링크; 상대 경로 lesson/{id}/ 보고<br/>상태(사례): 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
  n_PROMPIE_P18["PROMPIE-P18 · 신규 커리큘럼 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P19["PROMPIE-P19 · 레슨 비용<br/>https://prompie.com/partners/profile/me/lesson-price/<br/>상태(사례): 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
  n_PROMPIE_P19_1["PROMPIE-P19.1 · 시간별 가격 행<br/>부모 PROMPIE-P19 · P19 시간별 가격 행<br/>상태(사례): 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
  n_PROMPIE_P19_2["PROMPIE-P19.2 · 저장 확인 안내 후보<br/>부모 PROMPIE-P19 · P19 레슨 비용 저장 완료 팝업(별도 주소 미확인)<br/>상태(사례): 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
  n_PROMPIE_P19_3["PROMPIE-P19.3 · 커리큘럼 삭제 확인 후보<br/>부모 PROMPIE-P19 · P19 삭제 제어만; 확인창 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P20["PROMPIE-P20 · FAQ<br/>https://prompie.com/partners/profile/me/faq/<br/>상태(사례): 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
  n_PROMPIE_P21["PROMPIE-P21 · 포트폴리오<br/>https://prompie.com/partners/profile/me/portfolio/<br/>상태(사례): 미확인 / 미확인"]
  n_PROMPIE_P22["PROMPIE-P22 · 링크 및 리뷰<br/>https://prompie.com/partners/profile/me/link-review/<br/>상태(사례): 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
  n_PROMPIE_P23["PROMPIE-P23 · 공개 프로필<br/>https://prompie.com/partners/profile/detail/{id}/<br/>상태(사례): 로그인 세션에서 조회(보고); 비로그인 미확인 / 공개 프로필, 기존 랩 레슨"]
  n_PROMPIE_P01 -.->|"PROMPIE-T001 · 공통 · 기존 관측·보고<br/>R05 기존 전문가 로그인<br/>전문가 메뉴 열기"| n_PROMPIE_P01_1
  n_PROMPIE_P01_1 -.->|"PROMPIE-T002 · 공통/R · 기존 관측·보고<br/>R05 기존 전문가<br/>내 프로필 관리 선택"| n_PROMPIE_P04
  x_n_PROMPIE_T003["PROMPIE-T003 · 도착 미확인"]:::unresolved
  n_PROMPIE_P02 -.->|"PROMPIE-T003 · 공통 · 미확인<br/>비로그인/만료 미관측<br/>로그인·작업 복귀"| x_n_PROMPIE_T003
  x_n_PROMPIE_T004["PROMPIE-T004 · 도착 미확인"]:::unresolved
  n_PROMPIE_P03 -.->|"PROMPIE-T004 · 공통 · 미확인<br/>최초 전문가 준비 미관측<br/>전문가 등록/인증"| x_n_PROMPIE_T004
  n_PROMPIE_P04 -.->|"PROMPIE-T005 · R/U · 기존 관측·보고<br/>기존 전문가<br/>기본 정보 선택"| n_PROMPIE_P05
  n_PROMPIE_P05 -.->|"PROMPIE-T006 · R/U · 기존 관측·보고<br/>P10/P11 기존 전문가<br/>제목 수정 선택"| n_PROMPIE_P06
  n_PROMPIE_P06 -.->|"PROMPIE-T007 · U · 기존 관측·보고<br/>P11 같은 값; P10 변경 별도<br/>제목 입력·확인"| n_PROMPIE_P05
  n_PROMPIE_P05 -.->|"PROMPIE-T008 · R/U · 후보<br/>기본 정보 활동명 수정 링크<br/>활동명 수정 선택"| n_PROMPIE_P07
  x_n_PROMPIE_T009["PROMPIE-T009 · 도착 미확인"]:::unresolved
  n_PROMPIE_P07 -.->|"PROMPIE-T009 · U · 미확인<br/>하위 폼 미확인<br/>활동명 입력·저장"| x_n_PROMPIE_T009
  n_PROMPIE_P05 -.->|"PROMPIE-T010 · R/U · 후보<br/>주소 수정 링크<br/>주소 수정 선택"| n_PROMPIE_P08
  x_n_PROMPIE_T011["PROMPIE-T011 · 도착 미확인"]:::unresolved
  n_PROMPIE_P08 -.->|"PROMPIE-T011 · U · 미확인<br/>하위 폼 미확인<br/>주소 입력·저장"| x_n_PROMPIE_T011
  n_PROMPIE_P05 -.->|"PROMPIE-T012 · R/U · 후보<br/>제안 가격 공개 설정 링크<br/>가격 정보 수정 선택"| n_PROMPIE_P09
  x_n_PROMPIE_T013["PROMPIE-T013 · 도착 미확인"]:::unresolved
  n_PROMPIE_P09 -.->|"PROMPIE-T013 · U · 미확인<br/>하위 폼 미확인<br/>가격 공개 설정 변경·저장"| x_n_PROMPIE_T013
  n_PROMPIE_P05 -.->|"PROMPIE-T014 · R/U · 후보<br/>연령대 표시 링크<br/>연령대 수정 선택"| n_PROMPIE_P10
  x_n_PROMPIE_T015["PROMPIE-T015 · 도착 미확인"]:::unresolved
  n_PROMPIE_P10 -.->|"PROMPIE-T015 · U · 미확인<br/>하위 폼 미확인<br/>연령대 공개 설정·저장"| x_n_PROMPIE_T015
  n_PROMPIE_P05 -.->|"PROMPIE-T016 · R/U · 후보<br/>프로필 사진 수정 링크<br/>사진 수정 선택"| n_PROMPIE_P11
  x_n_PROMPIE_T017["PROMPIE-T017 · 도착 미확인"]:::unresolved
  n_PROMPIE_P11 -.->|"PROMPIE-T017 · U · 미확인<br/>하위 폼 미확인<br/>사진 선택·저장"| x_n_PROMPIE_T017
  n_PROMPIE_P04 -.->|"PROMPIE-T018 · R/U · 기존 관측·보고<br/>R05 기존 전문가<br/>위치 및 이동 선택"| n_PROMPIE_P12
  x_n_PROMPIE_T019["PROMPIE-T019 · 도착 미확인"]:::unresolved
  n_PROMPIE_P12 -.->|"PROMPIE-T019 · U · 미확인<br/>R05 GET/DOM 보고<br/>이동·방문·온라인 및 거리 입력·저장"| x_n_PROMPIE_T019
  n_PROMPIE_P04 -.->|"PROMPIE-T020 · R/U · 기존 관측·보고<br/>R05 기존 전문가<br/>전문가 소개 선택"| n_PROMPIE_P13
  x_n_PROMPIE_T021["PROMPIE-T021 · 도착 미확인"]:::unresolved
  n_PROMPIE_P13 -.->|"PROMPIE-T021 · U · 미확인<br/>소개 GET 및 required 보고<br/>소개 입력·저장"| x_n_PROMPIE_T021
  n_PROMPIE_P04 -.->|"PROMPIE-T022 · R/U · 기존 관측·보고<br/>R05 기존 전문가<br/>이력 선택"| n_PROMPIE_P14
  n_PROMPIE_P14 -.->|"PROMPIE-T023 · U · 기존 관측·보고<br/>R05 기존 전문가<br/>경력·레슨지도 경험 추가"| n_PROMPIE_P14_1
  x_n_PROMPIE_T024["PROMPIE-T024 · 도착 미확인"]:::unresolved
  n_PROMPIE_P14_1 -.->|"PROMPIE-T024 · U · 미확인<br/>추가 양식까지<br/>내용·기간·종료일 없음·설명 입력 및 저장"| x_n_PROMPIE_T024
  n_PROMPIE_P04 -.->|"PROMPIE-T025 · C/R/D · 기존 관측·보고<br/>P5/R05 기존 제공 분야<br/>제공 레슨 분야 열기"| n_PROMPIE_P15
  n_PROMPIE_P15 -.->|"PROMPIE-T026 · C/R/D · 기존 관측·보고<br/>R05 음악 선택<br/>상위 카테고리 선택"| n_PROMPIE_P15_1
  x_n_PROMPIE_T027["PROMPIE-T027 · 도착 미확인"]:::unresolved
  n_PROMPIE_P15_1 -.->|"PROMPIE-T027 · C/D · 미확인<br/>기존 보컬 체크<br/>신규 분야 선택/기존 해제 후 저장"| x_n_PROMPIE_T027
  n_PROMPIE_P04 -.->|"PROMPIE-T028 · C/R/U/D · 기존 관측·보고<br/>기존 전문가<br/>레슨 소개 선택"| n_PROMPIE_P16
  x_n_PROMPIE_T029["PROMPIE-T029 · 도착 미확인"]:::unresolved
  n_PROMPIE_P16 -.->|"PROMPIE-T029 · U · 미확인<br/>레슨 소개 HTML required 보고<br/>레슨 소개 입력·저장"| x_n_PROMPIE_T029
  n_PROMPIE_P16 -.->|"PROMPIE-T030 · R/U · 기존 관측·보고<br/>P11 기존 커리큘럼<br/>커리큘럼 수정 선택"| n_PROMPIE_P17
  x_n_PROMPIE_T031["PROMPIE-T031 · 도착 미확인"]:::unresolved
  n_PROMPIE_P17 -.->|"PROMPIE-T031 · U · 미확인<br/>기존 수정 화면 읽기만<br/>커리큘럼 값 변경·저장"| x_n_PROMPIE_T031
  n_PROMPIE_P19 -.->|"PROMPIE-T032 · C · 후보<br/>기존 가격 화면 새 커리큘럼 버튼<br/>새 커리큘럼 추가"| n_PROMPIE_P18
  x_n_PROMPIE_T033["PROMPIE-T033 · 도착 미확인"]:::unresolved
  n_PROMPIE_P18 -.->|"PROMPIE-T033 · C · 미확인<br/>신규 폼 미관측<br/>신규 커리큘럼 입력·저장"| x_n_PROMPIE_T033
  n_PROMPIE_P04 -.->|"PROMPIE-T034 · R/C/U/D · 기존 관측·보고<br/>P10/P11 기존 랩/R05 별도 GET<br/>레슨 비용 선택"| n_PROMPIE_P19
  n_PROMPIE_P19 -.->|"PROMPIE-T035 · U/R · 이전 화면 (인과 별도)<br/>P10 기존 가격 행<br/>수정 상태 진입"| n_PROMPIE_P19_1
  s_n_PROMPIE_T036["PROMPIE-P19.1 · 동일 화면 상태<br/>70,000원 및 환산 표시 이상 사례"]:::substate
  n_PROMPIE_P19_1 -.->|"PROMPIE-T036 · U · 이전 화면 (인과 별도)<br/>P10 90분 기존 행<br/>시간·금액 입력"| s_n_PROMPIE_T036
  n_PROMPIE_P19_1 -.->|"PROMPIE-T037 · U · 이전 화면 (인과 별도)<br/>P10 가격 저장<br/>저장"| n_PROMPIE_P19_2
  n_PROMPIE_P19_2 -.->|"PROMPIE-T038 · R/U · 기존 관측·보고<br/>P10 저장 후 공개 프로필<br/>공개 프로필 확인"| n_PROMPIE_P23
  x_n_PROMPIE_T039["PROMPIE-T039 · 도착 미확인"]:::unresolved
  n_PROMPIE_P19_1 -.->|"PROMPIE-T039 · C · 후보<br/>+ 가격 행 추가 버튼 표시<br/>가격 행 추가"| x_n_PROMPIE_T039
  x_n_PROMPIE_T040["PROMPIE-T040 · 도착 미확인"]:::unresolved
  n_PROMPIE_P19_1 -.->|"PROMPIE-T040 · D · 후보<br/>- 행 제거 버튼 표시<br/>가격 행 제거"| x_n_PROMPIE_T040
  n_PROMPIE_P19 -.->|"PROMPIE-T041 · D · 후보<br/>커리큘럼 삭제 버튼 표시<br/>커리큘럼 삭제"| n_PROMPIE_P19_3
  x_n_PROMPIE_T042["PROMPIE-T042 · 도착 미확인"]:::unresolved
  n_PROMPIE_P19_3 -.->|"PROMPIE-T042 · D · 미확인<br/>확인창 미관측<br/>확인/취소"| x_n_PROMPIE_T042
  n_PROMPIE_P04 -.->|"PROMPIE-T043 · R/U · 기존 관측·보고<br/>P11/R05 기존 전문가<br/>FAQ 선택"| n_PROMPIE_P20
  s_n_PROMPIE_T044["PROMPIE-P20 · 동일 화면 상태<br/>문항 아래 표시 및 200 보고"]:::substate
  n_PROMPIE_P20 -.->|"PROMPIE-T044 · U · 기존 관측·보고<br/>P11 동일값 답변<br/>문항 수정·답변 입력 후 저장하기"| s_n_PROMPIE_T044
  n_PROMPIE_P04 -.->|"PROMPIE-T045 · R/U · 기존 관측·보고<br/>R05 섹션 GET/기존 표시<br/>포트폴리오 선택"| n_PROMPIE_P21
  x_n_PROMPIE_T046["PROMPIE-T046 · 도착 미확인"]:::unresolved
  n_PROMPIE_P21 -.->|"PROMPIE-T046 · U · 미확인<br/>폼 상세 미확인<br/>영상 링크 입력·저장"| x_n_PROMPIE_T046
  n_PROMPIE_P04 -.->|"PROMPIE-T047 · R/U · 기존 관측·보고<br/>R05 섹션 GET<br/>링크 및 리뷰 선택"| n_PROMPIE_P22
  x_n_PROMPIE_T048["PROMPIE-T048 · 도착 미확인"]:::unresolved
  n_PROMPIE_P22 -.->|"PROMPIE-T048 · U · 미확인<br/>링크/리뷰 저장 미확인<br/>외부 링크 편집·저장"| x_n_PROMPIE_T048
  n_PROMPIE_P04 -.->|"PROMPIE-T049 · R · 기존 관측·보고<br/>P10/P11 기존 전문가<br/>공개 프로필 보기"| n_PROMPIE_P23
  x_n_PROMPIE_T050["PROMPIE-T050 · 도착 미확인"]:::unresolved
  n_PROMPIE_P14 -.->|"PROMPIE-T050 · U · 미확인<br/>학력·교육 이수 목록/추가 진입만 관측<br/>학력·교육 이수 입력·저장"| x_n_PROMPIE_T050
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### PROMPIE-C — 신규 커리큘럼 또는 제공 레슨 분야 연결

- 기존 판정: 부분 확인; 사례: P5 기존 분야; P10/P11 기존 커리큘럼
- 관측 결과: 신규 추가 버튼과 기존 폼은 관측, 실제 신규 생성 화면/저장/조회 없음
- 동일 대상 한계: P04 기존 값으로 새 ID 생성 증거 아님
- 미확인: 새 커리큘럼/가격행/분야 연결 각각 생성 조건 및 결과 구분

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R05 분야 선택/조회 | PROMPIE-T025 → PROMPIE-T026 → PROMPIE-T027 | 하위 목록·기존 체크; 실제 신규 연결 미확인 |
| P10/P11 새 커리큘럼/가격행 버튼 후보 | PROMPIE-T034 → PROMPIE-T032 → PROMPIE-T033 → PROMPIE-T039 | 신규 폼·저장 미확인 |

### PROMPIE-R — 전문가 프로필/기존 커리큘럼 및 공개 수강료

- 기존 판정: 한정 결과 근거; 사례: P10/P11 지정 전문가; P5 별도
- 관측 결과: P01 가격행, P02/P03 공개 제목·수강료, P04 기존 폼 표시
- 동일 대상 한계: 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인
- 미확인: 비로그인 조회, 전체 제공 분야/커리큘럼 목록 및 원문

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| P5/R05 기존 관리 조회 | PROMPIE-T005 → PROMPIE-T025 → PROMPIE-T026 | 관리·분류 조회 별도 섹션 |
| P10/P11 공개/가격 조회 | PROMPIE-T034 → PROMPIE-T035 → PROMPIE-T049 | 기존 값 보고; 비로그인 미확인 |

### PROMPIE-U — 기존 프로필 제목·기존 커리큘럼 수강료

- 기존 판정: 한정 결과 근거; 사례: P10 변경·복구; P11 제목/FAQ 동일값 재저장 별도
- 관측 결과: P01 70,000원 입력, P02 시연 제목·90분 70,000원, P03 원래 제목·90분 65,000원
- 동일 대상 한계: 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존
- 미확인: 가격 환산 비정상 표시는 UI 현상으로 한정; 신규/다중 가격행·기타 구역 및 저장 오류

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| P11 기존 제목/FAQ 같은 값 재저장(독립 구역) | PROMPIE-T005 → PROMPIE-T006 → PROMPIE-T007 → PROMPIE-T043 → PROMPIE-T044 → PROMPIE-T049 | 표시 및 저장 보고 |
| P10 가격 변경·복원 사례 별도 | PROMPIE-T034 → PROMPIE-T035 → PROMPIE-T036 → PROMPIE-T037 → PROMPIE-T038 | 90분 가격 표시; 서버 계산 미확인 |
| 기존 커리큘럼 수정 폼 조회 | PROMPIE-T028 → PROMPIE-T030 → PROMPIE-T031 | 저장 미관측 |

### PROMPIE-D — 기존 커리큘럼 삭제 및 가격 행 제거

- 기존 판정: 버튼 확인; 사례: P10 기존 랩 커리큘럼
- 관측 결과: 확인창/실행/후속 조회 없음
- 동일 대상 한계: 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분
- 미확인: 커리큘럼 자체 삭제·가격행 제거·제공 분야 해제 각각 진입/효과

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 제공 분야 연결 해제 후보 | PROMPIE-T027 | 실제 제거 미확인 |
| 가격 행 제거/커리큘럼 삭제 후보 | PROMPIE-T040 → PROMPIE-T041 → PROMPIE-T042 | 버튼만; 실행·결과 미관측 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.
