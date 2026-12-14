# 크몽 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_KMONG_P01["KMONG-P01 · 대표 홈<br/>https://kmong.com/<br/>상태(사례): 로그인(K10) / 홈에서 대상 등록물 상태 미확인"]
  n_KMONG_P01_1["KMONG-P01.1 · 계정 메뉴<br/>부모 KMONG-P01 · P01 계정 메뉴<br/>상태(사례): 로그인 / 기존 TEMP(랩 레슨)"]
  n_KMONG_P02["KMONG-P02 · 로그인 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P03["KMONG-P03 · 전문가 관리 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P04["KMONG-P04 · 전문가 인증<br/>https://kmong.com/my_profile/seller/certifications<br/>상태(사례): 로그인(보고) / 미확인"]
  n_KMONG_P05["KMONG-P05 · 프로필 관리<br/>부모 KMONG-P01.1 · P01.1 프로필 관리 메뉴 및 진입 영상<br/>상태(사례): 로그인(보고) / 미확인"]
  n_KMONG_P06["KMONG-P06 · 내 서비스<br/>https://kmong.com/my-gigs<br/>상태(사례): 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
  n_KMONG_P06_1["KMONG-P06.1 · 상태별 목록<br/>부모 KMONG-P06 · P06 상태 탭<br/>상태(사례): 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
  n_KMONG_P06_2["KMONG-P06.2 · 제출 취소 확인<br/>부모 KMONG-P06 · P06 제출 취소 확인<br/>상태(사례): 로그인(보고) / 기존 TEMP→WAITING→TEMP(보고)"]
  n_KMONG_P06_3["KMONG-P06.3 · 더보기 메뉴 후보<br/>부모 KMONG-P06 · P06 더보기 버튼만<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P06_4["KMONG-P06.4 · 삭제 확인 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P07["KMONG-P07 · 신규 등록<br/>https://kmong.com/my-gigs/new<br/>상태(사례): 로그인(보고) / 신규 등록 폼; 생성 시점 미확인"]
  n_KMONG_P08["KMONG-P08 · 서비스 편집<br/>https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}#38;subCategoryId={subCategoryId}#38;thirdCategoryId={thirdCategoryId}<br/>상태(사례): 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
  n_KMONG_P08_1["KMONG-P08.1 · 제목 편집<br/>부모 KMONG-P08 · P08 제목 편집<br/>상태(사례): 로그인 / 기존 TEMP(랩 레슨)"]
  n_KMONG_P08_2["KMONG-P08.2 · 상세 정보<br/>부모 KMONG-P08 · P08 상세 정보<br/>상태(사례): 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
  n_KMONG_P08_2_1["KMONG-P08.2.1 · 지역 조건부 폼<br/>부모 KMONG-P08.2 · P08.2 지역 조건부 폼<br/>상태(사례): 로그인(보고) / 기존 보컬 TEMP 편집"]
  n_KMONG_P08_3["KMONG-P08.3 · 가격 정보<br/>부모 KMONG-P08 · P08 가격 정보<br/>상태(사례): 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
  n_KMONG_P08_3_1["KMONG-P08.3.1 · 패키지·추가 가격 옵션<br/>부모 KMONG-P08.3 · P08.3 패키지·추가 옵션<br/>상태(사례): 로그인(보고) / 기존 보컬 TEMP 편집"]
  n_KMONG_P08_4["KMONG-P08.4 · 판매 핵심 정보<br/>부모 KMONG-P08 · P08 판매 핵심 정보<br/>상태(사례): 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
  n_KMONG_P08_5["KMONG-P08.5 · 추가 정보<br/>부모 KMONG-P08 · P08 추가 정보<br/>상태(사례): 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
  n_KMONG_P08_6["KMONG-P08.6 · 임시저장 안내<br/>부모 KMONG-P08 · P08 임시저장 안내<br/>상태(사례): 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
  n_KMONG_P08_7["KMONG-P08.7 · 제출 확인<br/>부모 KMONG-P08 · P08 제출 확인 보고<br/>상태(사례): 로그인(보고) / 기존 TEMP→WAITING→TEMP(보고)"]
  n_KMONG_P08_8["KMONG-P08.8 · 제출 결과·오류 안내 후보<br/>부모 KMONG-P08 · P08 오류 보고; 정상 결과 화면 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P09["KMONG-P09 · 공개 서비스 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_KMONG_P03_1["KMONG-P03.1 · 전문가 정보(계정 설정) [추가 후보]<br/>https://kmong.com/my_profile/seller/settings / 부모 후보 KMONG-P03<br/>상태(사례): 로그인 / 미확인"]
  n_KMONG_P08_9["KMONG-P08.9 · 미리보기 결과 후보 [추가 후보]<br/>부모 KMONG-P08; 별도 URL 미확인 / 부모 후보 KMONG-P08<br/>상태(사례): 로그인 / 신규 보컬 레슨 작성 중. 새 초안 상태 미확인"]
  n_KMONG_P01 -.->|"KMONG-T001 · 공통 · 기존 관측·보고<br/>K10/R05 로그인 기존 계정<br/>계정 메뉴 열기"| n_KMONG_P01_1
  n_KMONG_P01 -.->|"KMONG-T002 · 공통 · 기존 관측·보고<br/>R05 비로그인 사례<br/>로그인 진입"| n_KMONG_P02
  n_KMONG_P02 -.->|"KMONG-T003 · 공통 · 기존 관측·보고<br/>R05 기존 계정 Google 연동 사례<br/>Google 계정 선택 및 연동 안내 진행"| n_KMONG_P01
  n_KMONG_P01_1 -.->|"KMONG-T004 · 공통 · 기존 관측·보고<br/>R05 기존 전문가<br/>전문가 정보 선택"| n_KMONG_P03_1
  n_KMONG_P03_1 -.->|"KMONG-T005 · 공통 · 기존 관측·보고<br/>R05 기존 전문가 설정<br/>인증 정보 열기"| n_KMONG_P04
  n_KMONG_P01_1 -.->|"KMONG-T006 · 공통 · 후보<br/>K10 메뉴와 R05 별도 마이크몽 사례<br/>전문가 관리 메뉴 선택"| n_KMONG_P03
  n_KMONG_P03 -.->|"KMONG-T007 · 공통/R · 기존 관측·보고<br/>R05 마이크몽 관리 기존 계정<br/>서비스 등록·편집 메뉴 선택"| n_KMONG_P06
  n_KMONG_P01_1 -.->|"KMONG-T008 · 공통 · 기존 관측·보고<br/>R05 기존 전문가<br/>프로필 관리 진입"| n_KMONG_P05
  x_n_KMONG_T009["KMONG-T009 · 도착 미확인"]:::unresolved
  n_KMONG_P04 -.->|"KMONG-T009 · 공통 · 미확인<br/>인증 미완료/신규 계정 미관측<br/>인증 입력·제출(정확 동작 미정)"| x_n_KMONG_T009
  x_n_KMONG_T010["KMONG-T010 · 도착 미확인"]:::unresolved
  n_KMONG_P05 -.->|"KMONG-T010 · 공통 · 미확인<br/>기존 전문가 관리 접근 보고<br/>프로필 값 편집·저장 시도 대상"| x_n_KMONG_T010
  n_KMONG_P06 -.->|"KMONG-T011 · R · 기존 관측·보고<br/>K11/R05 기존 TEMP·판매중 목록 별도<br/>상태 탭·목록 조회"| n_KMONG_P06_1
  x_n_KMONG_T012["KMONG-T012 · 도착 미확인"]:::unresolved
  n_KMONG_P06_1 -.->|"KMONG-T012 · R · 미확인<br/>기존 상태 탭 표시<br/>다른 상태 탭 선택"| x_n_KMONG_T012
  n_KMONG_P06 -.->|"KMONG-T013 · C · 기존 관측·보고<br/>R05 K5NEW 기존 전문가<br/>서비스 등록하기"| n_KMONG_P07
  s_n_KMONG_T014["KMONG-P07 · 동일 화면 상태<br/>취미→보컬·랩→보컬 레슨 종속 목록"]:::substate
  n_KMONG_P07 -.->|"KMONG-T014 · C · 기존 관측·보고<br/>R05 신규 보컬 작성<br/>제목 입력·상위/하위 카테고리 선택"| s_n_KMONG_T014
  n_KMONG_P07 -.->|"KMONG-T015 · C · 기존 관측·보고<br/>R05 K5NEW 제목·분류 설정 후<br/>다음 클릭"| n_KMONG_P08
  n_KMONG_P06 -.->|"KMONG-T016 · R/U · 기존 관측·보고<br/>K10/K11 기존 랩 TEMP; R05 기존 보컬 별도<br/>기존 대상 편집 열기"| n_KMONG_P08
  n_KMONG_P08 -.->|"KMONG-T017 · U · 이전 화면 (인과 별도)<br/>K10 기존 TEMP<br/>제목 편집 팝업 열기"| n_KMONG_P08_1
  n_KMONG_P08_1 -.->|"KMONG-T018 · U · 기존 관측·보고<br/>K10/K11 기존 TEMP; 리허설 별도<br/>제목 입력 후 변경하기"| n_KMONG_P08
  n_KMONG_P08 -.->|"KMONG-T019 · C/R/U · 기존 관측·보고<br/>R04 기존 랩/R05 보컬 별도<br/>상세 정보 구역 열기"| n_KMONG_P08_2
  s_n_KMONG_T020["KMONG-P08.2 · 동일 화면 상태<br/>화면 입력값 변화; 저장은 상위 편집"]:::substate
  n_KMONG_P08_2 -.->|"KMONG-T020 · C/U · 기존 관측·보고<br/>기존 TEMP/신규 입력 사례 구분<br/>설명 입력·모집 형태 선택·미디어 입력"| s_n_KMONG_T020
  n_KMONG_P08_2 -.->|"KMONG-T021 · C/U · 기존 관측·보고<br/>K5OLD 기존 보컬<br/>지역 설정 영역 진입"| n_KMONG_P08_2_1
  s_n_KMONG_T022["KMONG-P08.2.1 · 동일 화면 상태<br/>온라인 미팅 장소 vs 지역·상세 지역·주소; 협의 불가일 때 상세 주소 필수(JS 보고)"]:::substate
  n_KMONG_P08_2_1 -.->|"KMONG-T022 · C/U · 이전 화면 (인과 별도)<br/>K5OLD 기존 보컬; 랩 사례 별도<br/>온라인/오프라인 전환·협의 여부 선택"| s_n_KMONG_T022
  n_KMONG_P08 -.->|"KMONG-T023 · C/R/U · 기존 관측·보고<br/>R04 기존 랩/R05 기존 보컬<br/>가격 정보 열기"| n_KMONG_P08_3
  n_KMONG_P08_3 -.->|"KMONG-T024 · C/U · 기존 관측·보고<br/>기존 TEMP<br/>패키지 옵션 열기"| n_KMONG_P08_3_1
  s_n_KMONG_T025["KMONG-P08.3.1 · 동일 화면 상태<br/>ON 세 등급; OFF STANDARD 활성, 나머지 회색"]:::substate
  n_KMONG_P08_3_1 -.->|"KMONG-T025 · C/U · 이전 화면 (인과 별도)<br/>K5OLD 기존 보컬<br/>패키지 ON/OFF 전환"| s_n_KMONG_T025
  s_n_KMONG_T026["KMONG-P08.3.1 · 동일 화면 상태<br/>패키지별 표시값 변화"]:::substate
  n_KMONG_P08_3_1 -.->|"KMONG-T026 · C/U · 기존 관측·보고<br/>기존 활성 패키지<br/>가격·기간·횟수 입력 및 옵션 선택"| s_n_KMONG_T026
  s_n_KMONG_T027["KMONG-P08.3 · 동일 화면 상태<br/>모두 0이면 숨김/null 구조 보고"]:::substate
  n_KMONG_P08_3 -.->|"KMONG-T027 · C/U · 기존 관측·보고<br/>R04 메타/JS 보고<br/>수정 횟수 설정·수정 및 재진행 안내 입력"| s_n_KMONG_T027
  n_KMONG_P08 -.->|"KMONG-T028 · C/R/U · 기존 관측·보고<br/>R04/R05 기존 편집·신규 입력 사례 구분<br/>판매 핵심 정보 펼치기"| n_KMONG_P08_4
  s_n_KMONG_T029["KMONG-P08.4 · 동일 화면 상태<br/>추가된 질문·답변 유형의 화면 필수 표시"]:::substate
  n_KMONG_P08_4 -.->|"KMONG-T029 · C/U · 기존 관측·보고<br/>선택 모듈<br/>키워드 입력·FAQ/요청사항 행 추가·필수 스위치·답변 유형 선택"| s_n_KMONG_T029
  n_KMONG_P08 -.->|"KMONG-T030 · C/R/U · 기존 관측·보고<br/>R04 K11 재입력/R05 별도<br/>추가 정보 펼치기"| n_KMONG_P08_5
  s_n_KMONG_T031["KMONG-P08.5 · 동일 화면 상태<br/>값 표시 변경; 저장은 P08"]:::substate
  n_KMONG_P08_5 -.->|"KMONG-T031 · C/U · 기존 관측·보고<br/>기존 TEMP<br/>대상·내용·준비물·커리큘럼·가능 시간 입력"| s_n_KMONG_T031
  n_KMONG_P08 -.->|"KMONG-T032 · U · 이전 화면 (인과 별도)<br/>K10/K11 기존 TEMP(신규 아님)<br/>임시 저장하기"| n_KMONG_P08_6
  n_KMONG_P08_6 -.->|"KMONG-T033 · U/R · 기존 관측·보고<br/>K10/K11 기존 TEMP<br/>내 서비스로 이동 후 대상 확인"| n_KMONG_P06
  n_KMONG_P08 -.->|"KMONG-T034 · C · 후보<br/>K5NEW 신규 폼까지 관측<br/>신규 임시 저장하기"| n_KMONG_P08_6
  n_KMONG_P08 -.->|"KMONG-T035 · C/U · 기존 관측·보고<br/>K09 별도 기존 TEMP<br/>제출하기"| n_KMONG_P08_7
  n_KMONG_P08_7 -.->|"KMONG-T036 · C/U · 기존 관측·보고<br/>K09 기존 TEMP; 원본 미보존<br/>확인란 체크·제출"| n_KMONG_P08_8
  n_KMONG_P08_8 -.->|"KMONG-T037 · R · 기존 관측·보고<br/>K09 기존 TEMP 제출 사례<br/>내 서비스 상태 조회"| n_KMONG_P06
  n_KMONG_P06 -.->|"KMONG-T038 · U · 기존 관측·보고<br/>K09 기존 WAITING<br/>제출 취소 선택"| n_KMONG_P06_2
  n_KMONG_P06_2 -.->|"KMONG-T039 · U · 기존 관측·보고<br/>K09 WAITING<br/>제출 취소 확인"| n_KMONG_P06
  n_KMONG_P06 -.->|"KMONG-T040 · D · 후보<br/>더보기 버튼 관측<br/>더보기 열기"| n_KMONG_P06_3
  n_KMONG_P06_3 -.->|"KMONG-T041 · D · 후보<br/>삭제 항목 자체 미확인<br/>삭제 항목 선택(존재 시)"| n_KMONG_P06_4
  x_n_KMONG_T042["KMONG-T042 · 도착 미확인"]:::unresolved
  n_KMONG_P06_4 -.->|"KMONG-T042 · D · 미확인<br/>삭제 확인 미관측<br/>삭제 확인/취소"| x_n_KMONG_T042
  n_KMONG_P08 -.->|"KMONG-T043 · C/R/U · 후보<br/>R05 추가 후보; 실제 화면 없음<br/>미리보기(지원 확인 필요)"| n_KMONG_P08_9
  n_KMONG_P08_8 -.->|"KMONG-T044 · C/R/U · 후보<br/>심사·공개 신규 대상 미관측<br/>공개 결과 확인"| n_KMONG_P09
  x_n_KMONG_T045["KMONG-T045 · 도착 미확인"]:::unresolved
  n_KMONG_P09 -.->|"KMONG-T045 · R · 미확인<br/>실제 공개 상세 미관측<br/>공개 대상 조회"| x_n_KMONG_T045
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
  class n_KMONG_P03_1 candidate;
  class n_KMONG_P08_9 candidate;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### KMONG-C — 신규 레슨 서비스

- 기존 판정: 부분 확인; 사례: K5NEW; K09/K10/K11은 기존 TEMP로 분리
- 관측 결과: K03은 기존 초안 저장 안내, K09 TEMP→WAITING→TEMP 보고뿐. SELLING 공개 신규 대상 미확인
- 동일 대상 한계: 신규/기존 대상 연결 불가. K03 기존 편집 식별자만 확인
- 미확인: 신규 생성 시점, 동일 ID, 임시저장/심사 접수/판매중 공개를 단계별 확인; 신규 준비 조건 미확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| R05 K5NEW 신규 작성까지만 | KMONG-T013 → KMONG-T014 → KMONG-T015 | 신규 폼 관측; 저장 미실행 |
| 신규 작성 후 저장·공개 확인 후보 | KMONG-T034 → KMONG-T044 → KMONG-T045 | 신규 저장, 심사 결과 및 공개 미입증 |
| R04 K09 기존 초안 제출 별도(신규 경로의 성공 근거 아님) | KMONG-T035 → KMONG-T036 → KMONG-T037 | 기존 TEMP→WAITING 보고; 공개 미확인 |

### KMONG-R — 내 서비스 목록 및 기존 TEMP 편집

- 기존 판정: 한정 결과 근거; 사례: K10/K11, K5OLD 별도
- 관측 결과: K01 기존 편집, K05 기존 추가 정보; STEP02 KS1 목록의 승인 전/판매중 건수 및 최근 저장 내역
- 동일 대상 한계: 대상 식별은 K03 주소 패턴/편집 맥락. 목록-상세 전체 연속 영상 미재생
- 미확인: 공개 상세 동일 시연 대상, 상태 필터 전환 및 전 계정 조건 미확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| K10/K11 또는 R05 기존 TEMP(각각 별도) | KMONG-T011 → KMONG-T016 | 목록과 편집 화면의 제한 조회 |
| 공개 상세 후보 | KMONG-T045 | 공개 시연 대상 미확인 |

### KMONG-U — 기존 TEMP 제목·가격 및 추가정보

- 기존 판정: 한정 결과 근거; 사례: K10 기존 랩 초안; K11 재입력; K3 저장차단 별도
- 관측 결과: K02 190,000원, K03 저장 완료 안내/190,000원, K04 180,000원; K05 추가정보 재조회 표시
- 동일 대상 한계: K03 주소는 확인. K04 주소창 없음; 동일 ID 연속성·변경값 재열기 동작은 영상 구간표/보고 의존
- 미확인: 제목 버튼 즉시 쓰기와 임시저장 분리; 판매중 수정/재심사와 심사 대기 중 제한 미확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| K10/K11 기존 TEMP 편집·저장 사례(각각 별도) | KMONG-T016 → KMONG-T017 → KMONG-T018 → KMONG-T032 → KMONG-T033 → KMONG-T016 | 재조회 후보 흐름, 이전 기록의 동일 대상 연속 검증 미완 |
| K09 기존 WAITING 별도 | KMONG-T038 → KMONG-T039 | 제출 취소, TEMP 복귀 보고; 삭제 아님 |

### KMONG-D — 기존 서비스 자체 삭제

- 기존 판정: 미확인; 사례: 대상 상태 및 진입 미확인
- 관측 결과: 삭제 결과 없음; 제출 취소/판매중지/커리큘럼 행 삭제는 별개
- 동일 대상 한계: 삭제 대상 ID 없음
- 미확인: 메뉴 열기 및 지원되는 삭제 의미, TEMP/공개 분기, 동일 서비스 부재 확인

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| 더보기 UI 기반 미관측 후보 | KMONG-T040 → KMONG-T041 → KMONG-T042 | 실제 삭제 전이 전체 미확인 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.
