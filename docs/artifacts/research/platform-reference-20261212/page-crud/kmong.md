# 크몽 — URL 중심 CRUD 레퍼런스

[공통 작성 형식](FORMAT.md) · [JSON 원본](kmong.json) · [이전 관측 자료](../kmong.json)

작성본_공동검증전 · 2026-12-14 · R01. 로그인된 전문가의 레슨 서비스 1건을 대상으로 한다. 같은 gigId의 상태, 관리본, 공개본 및 존재를 확인한다. 아래는 JSON의 사람이 읽는 보기이며 신규 외부 실행 결과가 아니다.

## 1. 대표 페이지 전환

```mermaid
flowchart TD
    H["홈 /"] -.->|서비스 관리 진입| M["내 서비스 /my-gigs"]
    M -->|C 서비스 등록하기| N["신규 등록 /my-gigs/new"]
    N -.->|제목·카테고리 → 다음| E["편집 /my-gigs/edit/ID"]
    E -->|U 기존 TEMP 임시저장| M
    E -.->|제출 확인·심사 접수| M
    M -->|R/U 기존 TEMP 편집| E
    M -.->|R 상태 탭·대상 확인| M
    M -.->|R 판매중 제목 링크| P["공개 /gig/ID"]
    M -->|D 더보기 → 삭제| D["동일 URL 삭제 확인 팝업"]
    D -.->|네 → 결과 재조회| M
    D -.->|아니오·닫기| M
```

실선은 한정된 관측 사례에 연결된 전이, 점선은 부분·보고·미확인 전이. 신규 입력 폼에서 edit URL로 이동하는 시점과 삭제 결과는 미확인. 인증 및 준비 분기와 모든 하위 화면은 아래 표에 포함한다.

## 2. 페이지·하위 화면 (기존 ID 유지)

| ID | 화면 | URL (kmong.com 기준) | 판정 | 상위 | 화면 식별 |
| --- | --- | --- | --- | --- | --- |
| KMONG-P01 | 대표 홈 | `/` | 확인 | — | — |
| KMONG-P01.1 | 계정 메뉴 | `/` | 상위 참조 | KMONG-P01 | 계정 아이콘 메뉴 |
| KMONG-P02 | 로그인 화면 후보 | 미확인 | 미확인 | — | — |
| KMONG-P03 | 전문가 관리 화면 후보 | 미확인 | 미확인 | — | 마이크몽/전문가 관리 진입 후보 |
| KMONG-P04 | 전문가 인증 | 미확인 | 미확인 | — | 전문가 인증 진입 |
| KMONG-P05 | 프로필 관리 | 미확인 | 간접 진입 | — | 계정 메뉴→프로필 관리 |
| KMONG-P06 | 내 서비스 | `/my-gigs` | 확인 | — | 내 서비스 |
| KMONG-P06.1 | 상태별 목록 | `/my-gigs?statusType={statusType}` | 확인 | KMONG-P06 | 전체/승인 전/판매중/비승인/판매 중지 탭 |
| KMONG-P06.2 | 제출 취소 확인 | `/my-gigs` | 상위 참조 | KMONG-P06 | 제출 취소하기 |
| KMONG-P06.3 | 더보기 메뉴 | `/my-gigs` | 상위 참조 | KMONG-P06 | 해당 서비스 행의 더보기 버튼(aria-label=더보기) |
| KMONG-P06.4 | 삭제 확인 | `/my-gigs` | 상위 참조 | KMONG-P06 | 서비스를 삭제하시겠어요? |
| KMONG-P07 | 신규 등록 | `/my-gigs/new` | 확인 | — | 어떤 카테고리의 서비스를 등록하시나요? |
| KMONG-P08 | 서비스 편집 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 확인 | — | 등록·편집 입력 영역 |
| KMONG-P08.1 | 제목 편집 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 제목 편집→변경하기 |
| KMONG-P08.2 | 상세 정보 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 상세 정보 |
| KMONG-P08.2.1 | 지역 조건부 폼 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08.2 | 진행 방식/협의 가능 여부 |
| KMONG-P08.3 | 가격 정보 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 가격 정보 |
| KMONG-P08.3.1 | 패키지·추가 가격 옵션 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08.3 | 패키지 설정/추가 가격 |
| KMONG-P08.4 | 판매 핵심 정보 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 판매 핵심 정보 |
| KMONG-P08.5 | 추가 정보 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 추가 정보 |
| KMONG-P08.6 | 임시저장 안내 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 지금까지 작성한 내용이 저장됐어요 |
| KMONG-P08.7 | 제출 확인 | `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}` | 상위 참조 | KMONG-P08 | 제출 확인란 2개 |
| KMONG-P08.8 | 제출 결과·오류 안내 후보 | 미확인 | 미확인 | KMONG-P08 | 오류/심사 접수 결과 |
| KMONG-P09 | 공개 서비스 | `/gig/{gigId}` | 확인 | — | 서비스 제목 링크 |

## 3. CRUD 요청 결과

| 업무 | 요청 결과 | 전이 ID 순서 | 판정 | 완료 기준 |
| --- | --- | --- | --- | --- |
| C | 신규 임시저장 | T08 → T09 → T23 → T24 | 부분 | 신규 gigId와 TEMP 및 저장값 확인 |
| C | 신규 심사 접수 | T08 → T09 → T25 → T26 | 부분 | 신규 gigId와 WAITING 확인; 기존 TEMP 제출 보고를 신규 등록 완료로 세지 않음 |
| C | 공개 | T08 → T09 → T25 → T26 → T34 | 미확인 | 동일 gigId SELLING 및 공개 내용 확인 |
| R | 상태·존재 조회 | T30 → T31 | 부분 | gigId 일치 및 실제 상태 확인; 목록 href 직접 확인, 상태 탭 전수 미관측 |
| R | 관리본 조회 | T32 | 관측 | 기존 TEMP 저장값 확인 |
| R | 공개본 조회 | T33 | 부분 | 동일 gigId 공개 내용 확인; href만 확인 |
| U | 기존 TEMP 수정·임시저장 | T32 → T21 → T22 → T32 | 관측 | 동일 gigId 변경값 재조회 일치 |
| U | 판매중 수정·공개 반영 | T35 → T25 → T26 → T34 | 미확인 | 같은 ID의 요청 변경값 공개본 확인; 실제 재심사 흐름 미확인 |
| U | 제출 취소 | T28 → T29 | 보고 | WAITING→TEMP; 삭제 아님 |
| D | 삭제 | T36 → T37 → T39 → T40 | 부분 | 동일 ID의 실제 삭제 결과 및 재조회 부재 확인 |
| D | 취소 | T36 → T37 → T38 | 부분 | 대상 유지; 팝업 닫힘 확인 |

## 4. 페이지 간 전이·버튼·조건

| 전이 ID | 업무 | 출발 | 조건 | 행동 | 도착 | 결과 | 판정 | 데이터 처리 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KMONG-T01 | P | KMONG-P01 | 로그인 완료 | 계정 메뉴 열기 | KMONG-P01.1 | 계정 메뉴 표시 | 관측 | — | HOME |
| KMONG-T02 | P | KMONG-P01.1 | 전문가 모드 | 서비스 등록·편집 진입 | KMONG-P06 | 내 서비스 도착 | 부분 | — | HOME, LIVE_LIST |
| KMONG-T03 | P | KMONG-P01.1 | 해당 경유가 필요한 경우 | 전문가 관리 진입 | KMONG-P03 | 관리 화면 후보 | 미확인 | — | HOME |
| KMONG-T04 | P | KMONG-P01.1 | 인증 필요 조건 미확인 | 전문가 인증 진입 | KMONG-P04 | 인증 화면 | 부분 | — | R05_영상 |
| KMONG-T05 | P | KMONG-P01.1 | 프로필 준비 필요 조건 미확인 | 프로필 관리 선택 | KMONG-P05 | 프로필 화면 | 부분 | — | R05_영상 |
| KMONG-T06 | P | KMONG-P04 | 필수 인증 완료 조건 미확인 | 인증 후 서비스 관리 진입 | KMONG-P06 | 등록 가능 여부 미확인 | 미확인 | — | 미확보 |
| KMONG-T07 | P | KMONG-P05 | 필수 준비 항목 미확인 | 프로필 준비 후 서비스 관리 진입 | KMONG-P06 | 등록 가능 여부 미확인 | 미확인 | — | 미확보 |
| KMONG-T08 | C | KMONG-P06 | 로그인 전문가; 등록 제한 확인 | 서비스 등록하기 클릭 | KMONG-P07 | 신규 제목·카테고리 화면 | 관측 | — | NEW_VIDEO, LIVE_NEW, LIVE_LIST |
| KMONG-T09 | C | KMONG-P07 | 필수 제목·분류 유효; 신규 URL/ID 생성 시점 미확인 | 제목 입력 및 카테고리 선택 후 다음 클릭 | KMONG-P08 | 등록 입력 폼; 편집 URL과 동일한지는 미확인 | 부분 | — | CATEGORY_VIDEO, R05_영상, LIVE_NEW |
| KMONG-T10 | C/U | KMONG-P08 | 제목 변경 필요 | 제목 편집 열기 | KMONG-P08.1 | 제목 입력 팝업 | 관측 | — | R04_재입력 |
| KMONG-T11 | C/U | KMONG-P08.1 | 10~30자 및 허용문자 | 제목 입력 → 변경하기 | KMONG-P08 | 기존 TEMP 제목 즉시 저장 보고 | 관측 | PUT draft 모듈 전체 스냅샷 보고; TITLE.title | R04_재입력, R04_이전 |
| KMONG-T12 | C/U | KMONG-P08 | 등록·편집 폼 표시 | 상세 정보 영역 이동 | KMONG-P08.2 | 상세 입력 영역 | 관측 | — | R04_재입력, R05_영상 |
| KMONG-T13 | C/U | KMONG-P08.2 | 온라인/오프라인, 협의 여부 | 진행 방식/협의 여부 선택 | KMONG-P08.2.1 | 지역/상세주소/온라인 장소 입력 분기 | 부분 | — | R05_영상, R04_재입력 |
| KMONG-T14 | C/U | KMONG-P08.2 | 허용 형식·개수·규격 | 이미지 파일 선택 | KMONG-P08.2 | 파일 업로드 후 폼 반영 | 관측 | POST 업로드 200 보고; 이미지 모듈에 파일 참조 | R04_재입력 |
| KMONG-T15 | C/U | KMONG-P08 | 등록·편집 폼 표시 | 가격 정보 영역 이동 | KMONG-P08.3 | 가격 입력 영역 | 관측 | — | R04_재입력, R05_영상 |
| KMONG-T16 | C/U | KMONG-P08.3 | 단일/패키지·옵션 선택 | 패키지 설정/추가 가격 클릭 | KMONG-P08.3.1 | 활성 등급 및 추가 필드 변경 | 부분 | — | R05_영상, R04_재입력 |
| KMONG-T17 | C/U | KMONG-P08 | 등록·편집 폼 표시 | 판매 핵심 정보 영역 이동 | KMONG-P08.4 | 키워드·FAQ·요청사항 입력 | 관측 | — | R04_재입력 |
| KMONG-T18 | C/U | KMONG-P08.4 | 행 추가 시 질문·답변유형 조건부 필수 | FAQ/요청사항 추가·삭제 및 답변 유형 선택 | KMONG-P08.4 | 입력 구조 변경; 선택지 조건 미확인 | 부분 | — | R04_재입력, R04_직접재판독 |
| KMONG-T19 | C/U | KMONG-P08 | 등록·편집 폼 표시 | 추가 정보 영역 이동 | KMONG-P08.5 | 요약·커리큘럼·시간 입력 | 관측 | — | R04_재입력 |
| KMONG-T20 | C/U | KMONG-P08.5 | 모듈별 개수·범위; 시간 조합 조건 미확인 | 요약/커리큘럼/가능 시간 추가·변경 | KMONG-P08.5 | 입력 구조 변경 | 부분 | — | R04_재입력 |
| KMONG-T21 | U | KMONG-P08 | 기존 TEMP | 임시 저장하기 클릭 | KMONG-P08.6 | 저장 안내·TEMP 유지 | 관측 | PUT draft 200 보고; isOverwritable:false, items[{type,valueData}] 20개 모듈 | R04_재입력, R04_이전 |
| KMONG-T22 | U | KMONG-P08.6 | 기존 TEMP 저장 후 | 내 서비스 목록 확인 | KMONG-P06 | 최근 임시저장 시각 갱신 | 관측 | — | R04_재입력, LIST |
| KMONG-T23 | C | KMONG-P08 | 신규 작성 | 신규 임시 저장하기 클릭 | KMONG-P08.6 | 신규 외부 ID·저장 결과 확인 필요 | 미확인 | — | R05_영상 |
| KMONG-T24 | C | KMONG-P08.6 | 신규 저장 성공 시 | 내 서비스 목록에서 신규 대상 확인 | KMONG-P06 | 신규 gigId/상태 확인 필요 | 미확인 | — | 미확보 |
| KMONG-T25 | C/U | KMONG-P08 | 제출 조건 충족; 기존 TEMP 보고 | 제출하기 클릭 | KMONG-P08.7 | 확인란 2개 팝업 | 보고 | — | SUBMIT_REPORT |
| KMONG-T26 | C/U | KMONG-P08.7 | 기존 TEMP, 보유·당일 제출 한도 | 확인란 선택 → 제출하기 | KMONG-P06 | 기존 TEMP→WAITING 보고; 신규 최초 제출 미확인 | 보고 | POST 제출 200 보고; 정확한 API URL 공개본 가림 | SUBMIT_REPORT |
| KMONG-T27 | C/U | KMONG-P08.7 | 요청 실패/차단 | 제출 중 오류 | KMONG-P08.8 | 오류 결과/정상 화면 경로 미확인 | 부분 | — | SUBMIT_REPORT |
| KMONG-T28 | U | KMONG-P06 | WAITING | 제출 취소 선택 | KMONG-P06.2 | 취소 확인 팝업 | 보고 | — | SUBMIT_REPORT |
| KMONG-T29 | U | KMONG-P06.2 | 기존 WAITING | 제출 취소하기 | KMONG-P06 | TEMP 복귀; 당일 제출 수 복원 안 됨 보고 | 보고 | PUT 취소 200 보고 | SUBMIT_REPORT |
| KMONG-T30 | R | KMONG-P06 | 로그인 전문가 | 전체/상태 탭 선택 | KMONG-P06.1 | 상태별 목록; href 확인, 전수 클릭 미확인 | 부분 | — | LIVE_LIST, NW_LIST |
| KMONG-T31 | R | KMONG-P06.1 | 대상 ID 보유 또는 신규 결과에서 취득 | gigId로 대상 행 식별 | KMONG-P06.1 | 상태·가격·제목·존재 여부 확인 | 관측 | — | LIVE_LIST, LIST |
| KMONG-T32 | R/U | KMONG-P06 | 기존 편집 가능 TEMP | 대상 편집하기/최근 임시저장 내역 클릭 | KMONG-P08 | 관리본 조회 및 수정 준비 | 관측 | GET draft/status/authentication; 실제 읽기 3종 | R04_재입력, EDIT, LIVE_LIST, NW_EDIT |
| KMONG-T33 | R | KMONG-P06 | 공개 서비스; 동일 gigId | 판매중 대상 제목 링크 클릭 | KMONG-P09 | 공개본 조회 가능 경로; 이번 클릭 미관측 | 부분 | — | LIVE_LIST |
| KMONG-T34 | C | KMONG-P06 | WAITING→SELLING | 심사 승인 후 동일 대상 공개 확인 | KMONG-P09 | 공개 URL 및 실제 내용 확인 | 미확인 | — | LIVE_LIST |
| KMONG-T35 | U | KMONG-P06 | SELLING | 판매중 서비스 편집하기 | KMONG-P08 | 수정 및 재심사 조건 미확인 | 부분 | — | LIVE_LIST |
| KMONG-T36 | D | KMONG-P06 | TEMP에서 관측 | 대상 행의 더보기 클릭 | KMONG-P06.3 | 삭제 메뉴 표시 | 관측 | — | LIVE_DELETE |
| KMONG-T37 | D | KMONG-P06.3 | 삭제 메뉴 제공 | 삭제 클릭 | KMONG-P06.4 | 동일 URL 확인 팝업 | 관측 | — | LIVE_DELETE |
| KMONG-T38 | D | KMONG-P06.4 | 삭제 취소 | 아니오/아니요/닫기 | KMONG-P06 | 팝업 닫힘 예상; 버튼만 확인 | 부분 | — | LIVE_DELETE |
| KMONG-T39 | D | KMONG-P06.4 | 별도 사용자 승인·실행 허용 및 삭제 가능 상태 | 네 클릭 | KMONG-P06 | 삭제 요청 및 동일 대상 부재 재조회 필요 | 미확인 | 정적 DELETE 발견 보고, URL 가림; 실제 요청·응답·도착 미확인 | LIVE_DELETE, STATIC_DELETE |
| KMONG-T40 | D | KMONG-P06 | 삭제 성공 후 | gigId 재조회 | KMONG-P06.1 | 전체 목록 및 해당 공개 주소(있다면)로 대상 부재 확인; 실제 미관측 | 미확인 | — | 미확보 |

## 5. 페이지별 입력 규격

기존 56개 필드 정의를 유지한다. 선행 프로필 필드 5개 포함. 하위 조건부 영역의 동일 필드는 중복 정의하지 않는다. 관측한 보컬·랩 레슨 조건에 한정하며 화면/서버 메타/JS의 제한과 실제 서버 거부를 구별한다.

### KMONG-P05 프로필 관리

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P05-F01 | 활동 지역 | 선택 | 미확인 | 전체 옵션 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |
| KMONG-P05-F02 | 총 경력 | 선택 | 미확인 | 기간 조건 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |
| KMONG-P05-F03 | 학력 | 목록 | 미확인 | 하위 폼 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |
| KMONG-P05-F04 | 소개 | 문자열 | 미확인 | 길이 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |
| KMONG-P05-F05 | 상세 경력 | 목록 | 미확인 | 하위 폼 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |

### KMONG-P07 신규 등록

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P07-F01 | 제목 | 문자열 | 필수 표시 | 10~30자; 허용 특수문자 : + - # / . ( ) | 제출 필드 미확인 | R04_이전, R05_영상, R05_기술, LIVE_NEW |
| KMONG-P07-F02 | 카테고리 1차 | 선택 | 필수 | 취미 레슨 관측 code 15; 최상위 18개 보고, 전체 선택지 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, LIVE_NEW |
| KMONG-P07-F03 | 카테고리 2차 | 선택 | 필수 | 보컬·랩 레슨 관측 code 1507 | 미확인 | R04_이전, R05_영상, R05_기술, LIVE_NEW |
| KMONG-P07-F04 | 카테고리 3차 | 선택 | 하위 분류가 있는 경우 조건부; 보컬/랩 기존 조사 필수 | 보컬 150701(R05), 랩 150702(R04 기존 초안); 신규 랩 경로와 타 분류 규격 미확인 | 미확인 | R04_이전, R05_영상, R05_기술 |

### KMONG-P08.1 제목 편집

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P08.1-F01 | 제목 | 문자열 | 필수 | 10~30자; 화면/JS 허용 특수문자 : + - # / . ( ); 금칙어 목록 별도 응답 | TITLE.title | R04_재입력, R05_영상, R05_기술 |

### KMONG-P08.2 상세 정보

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P08.2-F01 | 서비스 설명 | HTML | 필수 | 100~20,000자; 화면은 태그 제외 문자수 계산 보고 | DESCRIPTION.description | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F02 | 모집 형태 | 선택 | 필수 | 개인레슨·그룹교육·기업강의; 서버 메타 복수 제한 없음, R05 화면 단일 선택 기록과 차이 | METADATA.gigMetaGroups[].gigMetaGroupItems[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F03 | 메인 이미지 | 파일 배열 | 필수 | 1~4장; 화면 안내 652×488px, PNG/JPG. 실제 허용 규격 및 서버 집행 미확인 | MAIN_GALLERY.items[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F04 | 상세 이미지 | 파일 배열 | 선택 | 0~9장; 화면 안내 가로 652~2000px, 세로 3000px 이하, PNG/JPG/GIF | IMAGE_GALLERY.items[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F05 | 동영상 | 파일 배열 | 선택 | 0~6개; 화면 안내 MP4, 합계 500MB 이하. 실제 업로드 집행 미확인 | VIDEO_GALLERY.items[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F06 | 서비스 제공 절차 | HTML | 필수 | 50~20,000자 | DESCRIPTION_PROGRESS.description | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F07 | 의뢰인 준비사항 | HTML | 필수 | 50~20,000자 | DESCRIPTION_PREPARATION.description | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F08 | 진행 방식 | 선택 | 필수 표시 | 온라인/오프라인 | GIG_PLACE.places[].isOnline | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F09 | 협의 가능 | 선택 | 미확인 | 상세 위치 필수 조건에 영향 | GIG_PLACE.places[].isMutualAgreement | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F10 | 지역 | 선택 | 오프라인 필수 표시 | 최대 5개 장소 | GIG_PLACE.places[].rootPlaceId | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F11 | 상세 지역 | 선택 | 오프라인 필수 표시 | 상위 지역 종속 | GIG_PLACE.places[].subPlaceId | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F12 | 상세 주소 | 문자열 | 조건부 | 오프라인+협의 불가일 때 필수(JS 보고) | GIG_PLACE.places[].location | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.2-F13 | 온라인 미팅 장소 | 문자열 | 미확인 | 온라인 선택 시 표시 | 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### KMONG-P08.3 가격 정보

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P08.3-F01 | 패키지 설정 | 토글 | 미확인 | PACKAGE 3등급/SINGLE 1등급(JS 보고) | PACKAGE_OPTION_GROUP.packageType | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F02 | 패키지 제목 | 문자열 | 필수 | 1~20자 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F03 | 패키지 설명 | 문자열 | 필수 | 1~60자 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F04 | 금액(VAT 포함) | 숫자 | 필수 | 5,000~99,900,000원, 1,000원 단위 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F05 | 작업 기간 | 선택 | 필수 | 1~90일 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F06 | 수정 횟수 | 선택 | 필수 | 0~15회 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F07 | 1회당 레슨시간 | 선택 | 필수 | 30~540분, 15분 단위 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F08 | 레슨 횟수 | 선택 | 필수 | 1~50회 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F09 | 준비물 제공 포함 | 체크/수량 | 선택 | 1~30세트 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F10 | 강의실 제공 포함 | 체크/수량 | 선택 | 1~30시간 | PACKAGE_OPTION_GROUP.packages[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F11 | 빠른 작업 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 1~90일; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F12 | 추가 수정 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 0~15회; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F13 | 레슨 시간 추가 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 30~540분, 15분 단위; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F14 | 레슨 횟수 추가 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 1~50회; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F15 | 준비물 제공 비용 추가 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 1~30세트; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F16 | 강의실 제공 추가 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 1~30시간; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F17 | 맞춤 옵션 | 추가 옵션 | 선택 | R05 서버 제공 메타 보고: 메타 범위 없음; 활성화 후 하위 필드/저장 규칙 미확인 | PACKAGE_OPTION_GROUP.options[] | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| KMONG-P08.3-F18 | 수정 및 재진행 안내 | 문자열 | 메타 필수/화면 조건부 | 20~20,000자; 모든 수정 횟수가 0일 때 숨김/null 전송(JS), 서버 수락 미확인 | REVISION.revision | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### KMONG-P08.4 판매 핵심 정보

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P08.4-F01 | 검색 키워드 | 문자열 배열 | 선택 | 0~5개 각 20자 | SEARCH_KEYWORD.keywords[] | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F02 | FAQ 질문 | 문자열 반복 | 선택 | 최대 50건, 255자 | FAQ.faqs[].question | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F03 | FAQ 답변 | 문자열 반복 | 선택 | 최대 50건, 255자 | FAQ.faqs[].answer | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F04 | 요청할 질문 | 문자열 반복 | 조건부: 요청사항 행을 추가한 경우 화면 필수 표시 | 255자 | GIG_INSTRUCTION.gigInstructions[].content | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F05 | 요청사항 필수 설정 | 스위치 | 선택 | 실제 클릭 대상 스위치 | GIG_INSTRUCTION.gigInstructions[].isMandatory | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F06 | 답변유형 | 선택 | 조건부: 요청사항 행을 추가한 경우 화면 필수 표시 | 서술형 선택 확인, 전체 선택지 미확인 | GIG_INSTRUCTION.gigInstructions[].selectedType | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.4-F07 | 요청사항 선택지 | 배열 | 조건부 미확인 | 구체 조건 미확인 | GIG_INSTRUCTION.gigInstructions[].selections | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### KMONG-P08.5 추가 정보

| 필드 ID | 입력 | 형식 | 필수 | 조건·제약 | 데이터 매핑 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| KMONG-P08.5-F01 | 대상자 | 문자열 배열 | 선택 | 선택 모듈; 각각 입력 시 1~4개·1~50자 메타; 빈 상태 0/4 화면 직접 관측 | SUMMARY_RECOMMEND.items[].value | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F02 | 서비스 내용 | 문자열 배열 | 선택 | 선택 모듈; 각각 입력 시 1~4개·1~50자 메타; 빈 상태 0/4 화면 직접 관측 | SUMMARY_ACQUIRE.items[].value | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F03 | 준비물 | 문자열 배열 | 선택 | 선택 모듈; 각각 입력 시 1~4개·1~50자 메타; 빈 상태 0/4 화면 직접 관측 | SUMMARY_READY.items[].value | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F04 | 커리큘럼 설명 | 문자열 반복 | 선택 | 최대 20개, 20~500자 | CURRICULUM.curriculums[].description | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F05 | 커리큘럼 URL | 문자열 반복 | 미확인 | 형식/표시 조건 미확인 | CURRICULUM.curriculums[].url | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F06 | 가능 요일 | 선택 반복 | 선택 | 규격 메타 null | TIMETABLE.timetables[].dayOfWeek | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F07 | 가능 시작 시간 | 시간 반복 | 선택 | 요일별; 허용 범위 미확인 | TIMETABLE.timetables[].availableTimes[].startTime | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| KMONG-P08.5-F08 | 가능 종료 시간 | 시간 반복 | 선택 | 요일별; 조합 검증 미확인 | TIMETABLE.timetables[].availableTimes[].endTime | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

## 6. 결과 조회·제한·근거

- 목록의 상태 탭 URL: `/my-gigs?statusType=ALL|WAITING|SELLING|REJECTED|SUSPEND` (개별 쿼리 값). 등록 서비스 최대 100개, 하루 신규 제출 5개 안내 직접 확인. 승인 전 탭과 개별 상태는 구별한다.
- 동일 gigId의 관리본 URL에는 rootCategoryId/subCategoryId/thirdCategoryId가 포함된다. 공개 서비스 제목 href는 `/gig/{gigId}`이다.
- 삭제는 동일 목록 URL의 팝업. 정확한 DELETE 호출 URL과 응답은 미확인. 버튼 확인과 실제 삭제를 혼동하지 않는다.
- [R04 분석 보고]( https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L248 )의 가림 전 원본이 접근 가능하다면 필요한 JS URL/경로만 참조한다. SHA-256 미취득.

| 근거 ID | 참조 위치 | 접근·한계 |
| --- | --- | --- |
| R04_이전 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R04_이전 | 원본 내 연결 위치와 한계 참조; 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 |
| R05_영상 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R05_영상 | 원본 내 연결 위치와 한계 참조; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 |
| R05_기술 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R05_기술 | 원본 내 연결 위치와 한계 참조; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 |
| R03_대조 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R03_대조 | 원본 내 연결 위치와 한계 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 |
| R04_재입력 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R04_재입력 | 원본 내 연결 위치와 한계 참조; 요청 원문/행동 로그 임시 폴더; 영상·원문 직접 재판독 전 |
| R04_직접재판독 | [원본](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/kmong.json) 관측자료.R04_직접재판독 | 원본 내 연결 위치와 한계 참조; 원본의 직접 확인 범위에 한정 |
| HOME | [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) | 기존 가림 스크린샷; 해당 관측 조건 한정 |
| LIST | [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) | 기존 가림 스크린샷; 해당 관측 조건 한정 |
| EDIT | [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) | 기존 가림 스크린샷; 해당 관측 조건 한정 |
| NEW_VIDEO | [원본](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/2-1-2_신규_서비스_등록_폼_진입.mp4) | 영상 위치 기존 색인 확인; 이번 재생 미수행; 해당 관측 조건 한정 |
| CATEGORY_VIDEO | [원본](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/2-2_제목과_카테고리_선택.mp4) | 영상 위치 기존 색인 확인; 이번 재생 미수행; 해당 관측 조건 한정 |
| NW_LIST | [원본](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) 관측 자료 / NW-KM-01 | 공개 가림 구조 및 요청 기록; 등록 제한 등 GET 6종; 개별 상태 탭 전수 응답 및 삭제 쓰기 미포함 |
| NW_EDIT | [원본](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) 관측 자료 / NW-KM-02 | 공개 가림 구조 및 요청 기록; draft/status/authentication/categories/forbidden-keywords/places GET; 실제 삭제 요청 없음 |
| STATIC_DELETE | [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L248) | 공개본은 내부 경로 가림; DELETE 경로 발견 보고만; 정확한 URL 및 실제 요청 미검증. 원본 로컬 임시 폴더 현재 보존 여부 미확인 |
| SUBMIT_REPORT | [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L325-L341) | 보고서; 원시 요청/응답 원본 미보존 또는 접근 제한; 신규 최초 등록 아님 |
| LIVE_LIST | [원본](https://kmong.com/my-gigs) | 현재 브라우저 읽기 전용 확인. 동일 조건으로 재현 필요; 독립 재검증용 가림 캡처 미보존. 탭 및 공개 링크 클릭하지 않음. 개인 ID/닉네임 저장 안 함 |
| LIVE_NEW | [원본](https://kmong.com/my-gigs/new) | 현재 브라우저 읽기 전용 확인. 동일 조건으로 재현 필요; 입력/다음 미실행. 3차 분류 및 이후 주소는 기존 조사에 의존. 가림 캡처 미보존 |
| LIVE_DELETE | [원본](https://kmong.com/my-gigs) | 사용자가 더보기→삭제를 클릭해 연 화면을 읽기 전용 관측; 재현 시 최종 네 클릭 금지; 가림 캡처 미보존; JS 핸들러/요청 URL/실행 결과 미확인 |

## 7. 남은 공백

| ID | 업무 | 공백 | 보완 |
| --- | --- | --- | --- |
| G01 | 준비 | 홈에서 내 서비스까지 연속 경로, 인증/프로필 필수 조건 및 실제 URL | 기존 영상·현재 로그인 화면 읽기 |
| G02 | C | 신규 등록 다음 이후 URL, gigId 최초 생성 시점, 신규 저장·접수·공개 | 기존 영상/요청 원본 대조; 쓰기 추가 승인 없이 금지 |
| G03 | 입력 | 타 레슨 분류, 모집 형태 단일/복수, 추가 옵션·시간 조합, 제출 확인 조건, 서버 집행 | 기존 메타/스크린샷/JS 필요 부분 참조 |
| G04 | R | 상태 탭 실제 요청/응답 매핑, 동일 gigId 관리본·공개본 비교 | 기존 읽기 근거 및 실제 공개 href 확인 |
| G05 | U | SELLING 수정·재심사·공개 반영 조건 | 기존 자료 우선; 쓰기 별도 승인 |
| G06 | D | 상태별 삭제 제공, DELETE 정확한 URL/버튼 핸들러/응답, 결과 | R04 원본 접근 가능 여부 확인; 실제 삭제 미실행 |
| G07 | 근거 | 12/14 읽기 관측의 독립 대조 가능 가림 자료, JS 원본 URL 및 SHA-256 필요한 리소스 | 허용된 참조 위치 확보; 해시 미취득; 기존 자료 중복 수집 불필요 |

검증: 작성 AI 구조 검사 24 페이지, 56 필드, 40 전이, CRUD 4종, 근거 18개. 기존 원본/체크리스트 미변경. 팀원 독립 대조·실행 검증 및 DB 채택 전.
