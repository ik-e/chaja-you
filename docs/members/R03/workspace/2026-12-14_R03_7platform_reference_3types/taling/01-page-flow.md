# 탈잉 — 페이지 전이도

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 전체 페이지 전이도

노드는 페이지/동일 URL 하위 상태, 연결선은 기존 전이 ID·목적·조건·행동이다. 표시된 상태는 관측 사례이며 보편적 접근 조건이 아니다. 전체 사례·URL·실제 결과 및 근거는 02에서 확인한다. **점선**은 관측 보고/화면·후보/미확인 등 동일 대상 연속 인과가 검증되지 않은 전이이다. 미확인 도착과 동일 화면 변화 노드는 공식 신규 페이지 ID가 아니다. 홈부터 이어지는 선이 있다고 해서 전체 경로가 실행 검증된 것은 아니다.

```mermaid
flowchart TD
  %% 기존 관측/보고는 연속 실행이나 보편 조건을 증명하지 않음.
  n_TALING_P01["TALING-P01 · 대표 홈<br/>https://taling.me/<br/>상태(사례): 미확인 / 미확인"]
  n_TALING_P02["TALING-P02 · 로그인 화면 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_TALING_P03["TALING-P03 · 탈잉 스튜디오<br/>https://studio.taling.me/talent<br/>상태(사례): 로그인(보고) / 미확인"]
  n_TALING_P04["TALING-P04 · 튜터 프로필<br/>https://studio.taling.me/profile<br/>상태(사례): 로그인 / 클래스 0건(후속 목록 보고)"]
  n_TALING_P04_1["TALING-P04.1 · 이력 추가<br/>부모 TALING-P04 · P04 이력 추가 팝업<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P04_2["TALING-P04.2 · 클래스 장소 추가<br/>부모 TALING-P04 · P04 클래스 장소 추가 팝업<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P05["TALING-P05 · 내 클래스<br/>https://studio.taling.me/talent<br/>상태(사례): 로그인 / 클래스 0건; 취소 뒤 0건"]
  n_TALING_P05_1["TALING-P05.1 · 클래스 만들기 메뉴<br/>부모 TALING-P05 · P05 클래스 만들기 메뉴<br/>상태(사례): 로그인 / 클래스 0건; 취소 뒤 0건"]
  n_TALING_P05_2["TALING-P05.2 · 생성 창<br/>https://studio.taling.me/talent#create-talent-p2p<br/>상태(사례): 로그인 / 클래스 0건; 취소 뒤 0건"]
  n_TALING_P06["TALING-P06 · 클래스 편집<br/>https://studio.taling.me/talent/{talentId}<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_1["TALING-P06.1 · 기본 정보<br/>부모 TALING-P06 · P06 기본 정보 탭<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_2["TALING-P06.2 · 클래스 소개<br/>부모 TALING-P06 · P06 클래스 소개 탭<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_3["TALING-P06.3 · 회차·커리큘럼<br/>https://studio.taling.me/talent/{talentId}?tab=p2pCurriculum<br/>상태(사례): 로그인(보고) / 기존 오프라인 1:1 보컬 클래스 TEMP"]
  n_TALING_P06_4["TALING-P06.4 · 인원·수강료<br/>https://studio.taling.me/talent/{talentId}?tab=p2pPricing<br/>상태(사례): 로그인(보고) / 기존 오프라인 1:1 보컬 클래스 TEMP"]
  n_TALING_P06_5["TALING-P06.5 · 기타 설정<br/>부모 TALING-P06 · P06 기타 설정 탭<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_6["TALING-P06.6 · 공지사항<br/>부모 TALING-P06 · P06 공지사항 탭<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_7["TALING-P06.7 · 일정·장소<br/>부모 TALING-P06 · P06 일정·장소 탭; 오픈 전 잠김<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_8["TALING-P06.8 · 저장 안내<br/>부모 TALING-P06 · P06 저장 안내<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P06_9["TALING-P06.9 · 심사 제출 화면 후보<br/>부모 TALING-P06 · P06 제출 버튼만; 실제 제출 화면 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_TALING_P06_10["TALING-P06.10 · 클래스 삭제 확인<br/>부모 TALING-P06 · P06 삭제 확인 팝업<br/>상태(사례): 로그인(보고) / 본인 오프라인 TEMP 클래스"]
  n_TALING_P07["TALING-P07 · 수강생 미리보기<br/>부모 TALING-P06 · P06 미리보기 버튼과 수강생 화면<br/>상태(사례): 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
  n_TALING_P08["TALING-P08 · 공개 클래스 후보<br/>URL/진입 위치 미확인<br/>상태(사례): 미확인 / 미확인"]
  n_TALING_P09["TALING-P09 · 파트너스 지원 설문 후보<br/>부모 미확인 · 별도 지원 설문 영상; 재진입 주소 및 필수 선행 여부 미확인<br/>상태(사례): 미확인(외부 설문) / 클래스 등록물 해당 여부 미확인"]
  n_TALING_P04_ADD01["TALING-P04.ADD01 · 튜터 프로필 사진 선택·확인 영역 [추가 후보]<br/>부모 TALING-P04; 별도 URL 미확인 / 부모 후보 TALING-P04<br/>상태(사례): 로그인 / 클래스 0건(후속 목록 보고)"]
  n_TALING_P04_ADD02["TALING-P04.ADD02 · 튜터 소개 편집·확인 영역 [추가 후보]<br/>부모 TALING-P04; 별도 URL 미확인 / 부모 후보 TALING-P04<br/>상태(사례): 로그인 / 클래스 0건(후속 목록 보고)"]
  n_TALING_P01 -.->|"TALING-T001 · 공통 · 기존 관측·보고<br/>R05 로그인 기존 튜터<br/>스튜디오 진입"| n_TALING_P03
  x_n_TALING_T002["TALING-T002 · 도착 미확인"]:::unresolved
  n_TALING_P02 -.->|"TALING-T002 · 공통 · 미확인<br/>로그인/만료 사례 미확인<br/>로그인 및 원래 작업 복귀"| x_n_TALING_T002
  n_TALING_P03 -.->|"TALING-T003 · 공통 · 기존 관측·보고<br/>R05 기존 튜터<br/>프로필·계정 관리 선택"| n_TALING_P04
  n_TALING_P03 -.->|"TALING-T004 · 공통/R · 기존 관측·보고<br/>R05 스튜디오 내 클래스 동일 URL<br/>클래스 관리 선택"| n_TALING_P05
  n_TALING_P04 -.->|"TALING-T005 · 공통 · 후보<br/>T10PRE 준비 전후 캡처<br/>프로필 사진 선택"| n_TALING_P04_ADD01
  n_TALING_P04_ADD01 -.->|"TALING-T006 · 공통 · 기존 관측·보고<br/>T10PRE 준비 전후<br/>사진 선택/확인 후 저장(보고)"| n_TALING_P04
  n_TALING_P04 -.->|"TALING-T007 · 공통 · 후보<br/>T10PRE 준비 전후<br/>튜터 소개 편집"| n_TALING_P04_ADD02
  n_TALING_P04_ADD02 -.->|"TALING-T008 · 공통 · 기존 관측·보고<br/>T10PRE 및 T11 별도<br/>소개 입력·확인/저장"| n_TALING_P04
  x_n_TALING_T009["TALING-T009 · 도착 미확인"]:::unresolved
  n_TALING_P04 -.->|"TALING-T009 · 공통 · 미확인<br/>전화 인증 이미 완료 표시<br/>전화 인증/소셜 링크 편집"| x_n_TALING_T009
  n_TALING_P04 -.->|"TALING-T010 · 공통 · 이전 화면 (인과 별도)<br/>T11 기존 튜터<br/>이력 추가 열기"| n_TALING_P04_1
  n_TALING_P04_1 -.->|"TALING-T011 · 공통 · 기존 관측·보고<br/>T11 증빙 없이 닫음<br/>파일 선택 안내 확인 후 닫기"| n_TALING_P04
  n_TALING_P04 -.->|"TALING-T012 · 공통 · 기존 관측·보고<br/>T11 기존 튜터<br/>클래스 장소 추가"| n_TALING_P04_2
  n_TALING_P04_2 -.->|"TALING-T013 · 공통 · 기존 관측·보고<br/>T11 주소 검색 및 장소 추가 보고<br/>주소 검색·상세 입력·저장"| n_TALING_P04
  n_TALING_P05 -.->|"TALING-T014 · C · 기존 관측·보고<br/>T11AM 준비된 튜터 0건<br/>클래스 만들기 메뉴"| n_TALING_P05_1
  n_TALING_P04 -.->|"TALING-T015 · C · 기존 관측·보고<br/>R05 튜터 프로필에서 시작<br/>상단 클래스 만들기 메뉴 열기"| n_TALING_P05_1
  n_TALING_P05_1 -.->|"TALING-T016 · C · 기존 관측·보고<br/>기존 튜터 오프라인<br/>오프라인 선택"| n_TALING_P05_2
  x_n_TALING_T017["TALING-T017 · 도착 미확인"]:::unresolved
  n_TALING_P05_1 -.->|"TALING-T017 · C · 미확인<br/>멤버십/VOD/전자책 선택지 표시<br/>다른 운영 유형 선택"| x_n_TALING_T017
  n_TALING_P05_2 -.->|"TALING-T018 · C · 기존 관측·보고<br/>T11AM 읽기 전용 0건<br/>취소"| n_TALING_P05
  n_TALING_P05_2 -.->|"TALING-T019 · C · 기존 관측·보고<br/>T10/T11 오후 별도; 준비된 튜터<br/>클래스명 입력 후 클래스 만들기"| n_TALING_P06
  n_TALING_P05 -.->|"TALING-T020 · R/U · 기존 관측·보고<br/>T10OLD/T11/R05 기존 임시저장 별도<br/>클래스명 클릭"| n_TALING_P06
  n_TALING_P06 -.->|"TALING-T021 · C/R/U · 기존 관측·보고<br/>기존 오프라인 임시저장<br/>기본 정보 탭 선택"| n_TALING_P06_1
  s_n_TALING_T022["TALING-P06.1 · 동일 화면 상태<br/>하위 카테고리/값 변경"]:::substate
  n_TALING_P06_1 -.->|"TALING-T022 · C/U · 기존 관측·보고<br/>T11/R05 기존 오프라인<br/>카테고리·명칭·썸네일·대상 입력"| s_n_TALING_T022
  n_TALING_P06 -.->|"TALING-T023 · C/R/U · 기존 관측·보고<br/>T11/R05 기존/신규 구분<br/>클래스 소개 탭 선택"| n_TALING_P06_2
  s_n_TALING_T024["TALING-P06.2 · 동일 화면 상태<br/>서식 값 변경"]:::substate
  n_TALING_P06_2 -.->|"TALING-T024 · C/U · 기존 관측·보고<br/>T11 기존 편집<br/>요약·상세 소개 입력"| s_n_TALING_T024
  n_TALING_P06 -.->|"TALING-T025 · C/R/U · 기존 관측·보고<br/>T11/R05 오프라인<br/>회차·커리큘럼 탭 열기"| n_TALING_P06_3
  s_n_TALING_T026["TALING-P06.3 · 동일 화면 상태<br/>4회 입력 시 4칸 표시"]:::substate
  n_TALING_P06_3 -.->|"TALING-T026 · C/U · 이전 화면 (인과 별도)<br/>T5OLD/T11 별도<br/>회차 입력 및 설명/파일 입력"| s_n_TALING_T026
  n_TALING_P06_3 -.->|"TALING-T027 · C/R/U · 이전 화면 (인과 별도)<br/>T5OLD 저장 전 사례<br/>인원·수강료 탭 이동"| n_TALING_P06_4
  n_TALING_P06 -.->|"TALING-T028 · C/R/U · 기존 관측·보고<br/>기존 오프라인<br/>인원·수강료 탭 선택"| n_TALING_P06_4
  s_n_TALING_T029["TALING-P06.4 · 동일 화면 상태<br/>총 수강료 계산 표시"]:::substate
  n_TALING_P06_4 -.->|"TALING-T029 · C/U · 기존 관측·보고<br/>T11 1:1; R05 별도<br/>인원·회당 시간·시간당 가격 입력"| s_n_TALING_T029
  n_TALING_P06 -.->|"TALING-T030 · C/R/U · 기존 관측·보고<br/>T11 기존 오프라인<br/>기타 설정 탭 선택"| n_TALING_P06_5
  s_n_TALING_T031["TALING-P06.5 · 동일 화면 상태<br/>입력값 변경"]:::substate
  n_TALING_P06_5 -.->|"TALING-T031 · C/U · 기존 관측·보고<br/>T11 기존 오프라인<br/>승인 메시지·태그 입력"| s_n_TALING_T031
  n_TALING_P06 -.->|"TALING-T032 · C/R/U · 기존 관측·보고<br/>T11 기존 오프라인<br/>공지사항 탭 선택"| n_TALING_P06_6
  s_n_TALING_T033["TALING-P06.6 · 동일 화면 상태<br/>내용 표시 변경"]:::substate
  n_TALING_P06_6 -.->|"TALING-T033 · C/U · 기존 관측·보고<br/>T11 기존 오프라인<br/>공지사항 입력"| s_n_TALING_T033
  n_TALING_P06 -.->|"TALING-T034 · C/R/U · 이전 화면 (인과 별도)<br/>임시저장, 오픈 전<br/>일정·장소 탭 접근 시도"| n_TALING_P06_7
  x_n_TALING_T035["TALING-T035 · 도착 미확인"]:::unresolved
  n_TALING_P06_7 -.->|"TALING-T035 · C/U · 미확인<br/>오픈 상태 미관측<br/>일정·장소 입력 및 저장"| x_n_TALING_T035
  n_TALING_P06 -.->|"TALING-T036 · C/U · 이전 화면 (인과 별도)<br/>T11 오후 기존/생성된 임시저장<br/>변경사항 저장"| n_TALING_P06_8
  n_TALING_P06_8 -.->|"TALING-T037 · R/U · 이전 화면 (인과 별도)<br/>T11 45,000원 사례; R05 50,000원 별도<br/>저장 후 가격 탭 조회"| n_TALING_P06_4
  n_TALING_P06_8 -.->|"TALING-T038 · R · 기존 관측·보고<br/>T11 저장 후<br/>목록 돌아가기"| n_TALING_P05
  n_TALING_P06 -.->|"TALING-T039 · C/R/U · 기존 관측·보고<br/>T11 임시저장<br/>미리보기 선택"| n_TALING_P07
  n_TALING_P06 -.->|"TALING-T040 · C/U · 후보<br/>저장 뒤 심사 버튼 활성<br/>심사 제출하기"| n_TALING_P06_9
  n_TALING_P06_9 -.->|"TALING-T041 · C/R/U · 후보<br/>심사 미실행<br/>심사 결과 및 공개 클래스 조회"| n_TALING_P08
  x_n_TALING_T042["TALING-T042 · 도착 미확인"]:::unresolved
  n_TALING_P08 -.->|"TALING-T042 · R · 미확인<br/>공개 클래스 시연 미관측<br/>공개 대상 조회"| x_n_TALING_T042
  n_TALING_P06 -.->|"TALING-T043 · D · 이전 화면 (인과 별도)<br/>T10 본인 TEMP<br/>클래스 삭제"| n_TALING_P06_10
  n_TALING_P06_10 -.->|"TALING-T044 · D · 기존 관측·보고<br/>T10 본인 TEMP; T11AM 다음날 별도<br/>예, 삭제할게요"| n_TALING_P05
  n_TALING_P06_10 -.->|"TALING-T045 · D · 후보<br/>취소 버튼 표시<br/>취소"| n_TALING_P06
  x_n_TALING_T046["TALING-T046 · 도착 미확인"]:::unresolved
  n_TALING_P09 -.->|"TALING-T046 · 공통 · 별도 범위<br/>R04 파트너스 별도 지원 설문<br/>지원 설문 입력·제출"| x_n_TALING_T046
  classDef candidate stroke:#a66b22,stroke-dasharray:5 3;
  classDef unresolved stroke:#a05b50,stroke-dasharray:5 3;
  classDef substate stroke:#50817a;
  class n_TALING_P04_ADD01 candidate;
  class n_TALING_P04_ADD02 candidate;
```

## 2. CRUD별 관측 구간 및 결과 경계

연결된 ID는 02의 전이 정의 참조다. 서로 다른 사례의 구간을 이어 붙여 실행 절차로 판단하지 않는다.

### TALING-C — 새 오프라인 클래스 생성·심사·공개

- 기존 판정: 부분 확인; 사례: T10PRE→T10OLD; T11AM 취소 및 T11 별도
- 관측 결과: T04 모든 클래스 1건/임시 저장, 운영 중 0건. T07 심사 제출 가능 안내만
- 동일 대상 한계: 시연 클래스명 및 날짜 일치; ID 가려져 신규 POST와 목록 완전 연결 미확인
- 미확인: 새 초안 생성 결과와 공개 등록 구분; 실제 접수/심사/오픈, 다른 운영 유형 및 준비 미완료별 차단

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| T11AM 읽기 전용 취소 | TALING-T014 → TALING-T016 → TALING-T018 | 0건 유지; 생성하지 않음 |
| R05 기존 튜터 프로필에서 메뉴 진입 | TALING-T015 → TALING-T016 | 생성창까지, 성공 순간 미확인 |
| T10/T11 오후 생성 사례(별도, 동일 세션으로 합치지 않음) | TALING-T019 → TALING-T036 → TALING-T038 | 초안 생성/저장 보고; 공개 아님 |
| 심사·공개 후보 | TALING-T040 → TALING-T041 → TALING-T042 | 미실행 |

### TALING-R — 내 클래스/편집 및 수강생 미리보기

- 기존 판정: 한정 결과 근거; 사례: T10OLD/T11 별도
- 관측 결과: T04 상태/등록일, T05/T06 가격, T07 기본정보 표시. 미리보기는 이전 영상 기록
- 동일 대상 한계: T04 시연 클래스와 T11 재입력 별도. 공개 운영 클래스와 동일시 금지
- 미확인: 운영 중 클래스 공개 조회, 정확한 미리보기 URL 및 원시 목록 응답

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| T11 기존 TEMP 조회 | TALING-T020 → TALING-T039 | 편집 및 미리보기; 공개 아님 |
| 공개 클래스 후보 | TALING-T042 | 미관측 |

### TALING-U — 기존 TEMP 클래스 정보·회차/수강료

- 기존 판정: 한정 결과 근거; 사례: T11 오후; T5OLD R03 이전 대조 별도
- 관측 결과: T06 총4회/180,000원 및 제출 버튼 활성(여전히 임시 저장); T07 기본정보 재열기 표시
- 동일 대상 한계: T05/T06/T07 같은 제목; 실제 ID 및 정확한 저장 요청 원문 미확보. T5OLD와 혼합 금지
- 미확인: 수강료 재열기 시 값 및 API 매핑, 오픈 후 일정·장소·회차 변경 제한/운영 중 수정

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| T11 오후 여섯 탭의 수정·저장(탭 전환은 편집 상위 문맥 공유) | TALING-T020 → TALING-T021 → TALING-T022 → TALING-T023 → TALING-T024 → TALING-T025 → TALING-T026 → TALING-T028 → TALING-T029 → TALING-T030 → TALING-T031 → TALING-T032 → TALING-T033 → TALING-T036 → TALING-T037 → TALING-T039 | 저장 후 4회·180,000원; 목록/재조회 별도 확인 필요 |
| T5OLD 저장 전 가격 불일치(별도) | TALING-T026 → TALING-T027 | 회차 4 입력 후 가격 화면 총 1회 표시 |
| T11 오픈 전 잠김 | TALING-T034 → TALING-T035 | 오픈 이후 편집 미확인 |

### TALING-D — 본인 임시 저장 클래스

- 기존 판정: 한정 결과 근거; 사례: T10OLD, T11AM 다음날 0건 관측
- 관측 결과: T02 확인창과 T03 0건, 다음날 0건 관측 JSON. 목록 결과 근거만 한정 인정
- 동일 대상 한계: T02 시연 클래스명과 T04 일치. ID 직접 URL 재접근·실제 DELETE 원문 없음
- 미확인: 운영 중/심사 중 삭제 조건, 동일 ID 상세 재접근, 직접 재생 구간 확인. 서버 물리 삭제 여부는 단정 금지

| 구간 | 전이 ID | 범위·한계 |
| --- | --- | --- |
| T10 기존 TEMP 삭제 보고 | TALING-T043 → TALING-T044 | 목록 0건; T11AM 다음날 0건 별도 |
| 취소 후보 | TALING-T045 | 미실행 |

## 3. 보기 안내

전체 전이도의 작은 화면 가독성을 위해 동일 전이 집합을 기존 분할도 단위로 나눈 파일을 `diagrams/`에 제공한다. 전체도와 분할도는 같은 전이 정의에서 생성했다.
