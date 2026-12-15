# 힙합플레이야 — 페이지 및 전이 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 페이지·하위 화면 및 접근 상태

공식 ID와 추가 후보를 구분한다. 주소는 기록된 값/패턴이며 현재 접속 성공의 증명이 아니다. 실제 관측 조건과 필요 조건은 별도 열이다.

| 페이지 ID | 화면/구분 | URL·진입 위치 | 실제 관측 사례 (별도) | 필요 접근 조건 | 범위·한계 | 전이·폼 참조 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P01 | 대표 홈 · 페이지 | https://hiphopplaya.com/ | S08 · H10 / T: 로그인=로그인(H10) / 계정=기존 회원 계정(H10 보고) / 준비=실명 안내 표시; 실제 인증 상태·사전 준비 미확인 / 등록물=신규 시연 글 작성 / 기타=대표 홈 및 계정 메뉴 표시<br>S14 · R05 HIPHOPPLAYA-P01: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 녹화 중 새 탭 홈→계정 메뉴 기록; 홍보 게시판까지 홈에서 이동한 전 구간 미확인 | 진입: 기록 없음<br>출발: HIPHOPPLAYA-T001, HIPHOPPLAYA-T002<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P01](04-evidence.md#page-hiphopplaya-p01) · 일부 확인<br>공백 G08-1982, G08-1983, G08-1984, G08-1985 |
| HIPHOPPLAYA-P01.1 | 계정 메뉴 · 메뉴 | 부모 HIPHOPPLAYA-P01 · P01 계정 메뉴 | S08 · H10 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 표시; 실제 인증 상태·사전 준비 미확인 / 등록물=신규 시연 글 작성 / 기타=홍보 분류; 직접 로그인, 글 옵션 선택 기록<br>S14 · R05 HIPHOPPLAYA-P01.1: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 쪽지함·내가 쓴 글·로그아웃 표시 기록; 선택 후 실제 본인 글 목록 도착은 별도 확인 | 진입: HIPHOPPLAYA-T001<br>출발: HIPHOPPLAYA-T003<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P01.1](04-evidence.md#page-hiphopplaya-p01-1) · 일부 확인<br>공백 G08-1986, G08-1987, G08-1988, G08-1989 |
| HIPHOPPLAYA-P02 | 로그인 페이지 | https://hiphopplaya.com/g2/bbs/login.php | 비로그인 사례 | 직접 화면 관측 | 비로그인 작성 주소 접근 시 alert 표시 후 로그인 페이지로 이동했다. 로그인 주소의 url 쿼리는 홍보 작성 주소를 가리켰고 실제 로그인 이후 복귀는 미검증이다. | 진입: HIPHOPPLAYA-T006<br>출발: HIPHOPPLAYA-T004<br>폼: 로그인 폼 표시 확인 | [HIPHOPPLAYA-P02](04-evidence.md#page-hiphopplaya-p02) · 직접 화면 관측<br>공백 G08-1990, G08-1991, G08-1992, G08-1993, G08-1994 |
| HIPHOPPLAYA-P03 | 내가 쓴 글 · 페이지 후보 | 부모 HIPHOPPLAYA-P01.1 · P01.1 내가 쓴 글 메뉴만; 진입 미확인 | S08 · H10POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 확인 보고; 인증 완료 여부 미확인 / 등록물=신규 시연 공개 글 및 삭제 대상(보고) / 기타=홍보; 동일 글 결과 검증 STEP03<br>S14 · R05 HIPHOPPLAYA-P03: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | R04 본인 글 목록 재조회 보고; 정확 URL·독립 페이지 형태 미확인 | 진입: HIPHOPPLAYA-T003<br>출발: HIPHOPPLAYA-T016<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P03](04-evidence.md#page-hiphopplaya-p03) · 일부 확인<br>공백 G08-1995, G08-1996, G08-1997, G08-1998 |
| HIPHOPPLAYA-P04 | 홍보 게시판 · 페이지 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | S08 · H5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 접근; 실명 인증/준비 상태 미확인 / 등록물=신규 작성 폼 / 기타=홍보 게시판; 등록 미실행<br>S14 · R05 HIPHOPPLAYA-P04: 로그인=A 로그인 / B 비로그인(12/11) / 계정=A 기존 계정 / B 미확인 / 준비=A 작성 폼 접근 / B 로그인 필요. 실명·추가 준비 미확인 / 등록물=게시판 기존 글 목록. 테스트 게시 결과 미확인 | 미확인 / not_established | R05 A 로그인 작성 접근 / B 비로그인 차단 사례 분리.<br>홍보 목록 → 글쓰기 진입 기록; 계정별 비로그인 분기 별도 | 진입: HIPHOPPLAYA-T002, HIPHOPPLAYA-T015, HIPHOPPLAYA-T020, HIPHOPPLAYA-T022<br>출발: HIPHOPPLAYA-T005, HIPHOPPLAYA-T007, HIPHOPPLAYA-T014, HIPHOPPLAYA-T022<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P04](04-evidence.md#page-hiphopplaya-p04) · 이전 직접 기록(재판독 제한)<br>공백 G08-1999, G08-2000, G08-2001, G08-2002, G08-2003 |
| HIPHOPPLAYA-P04.1 | 로그인 안내 · 알림/이동 | 부모 HIPHOPPLAYA-P04 · P04 비로그인 글쓰기 안내; 실제 주소/형태 미확인 | S08 · H5OUT / T: 로그인=비로그인(보고) / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=글쓰기 시 로그인 안내/이동 보고<br>S14 · R05 HIPHOPPLAYA-P04.1: 로그인=비로그인 / 계정=미확인 / 준비=글쓰기 차단·로그인 필요 안내 / 등록물=미확인 | 미확인 / not_established | 비로그인 글쓰기 시 로그인 화면 전환 보고; 정확 안내 형태·인증 복귀 미확인 | 진입: HIPHOPPLAYA-T005<br>출발: HIPHOPPLAYA-T006<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P04.1](04-evidence.md#page-hiphopplaya-p04-1) · 일부 확인<br>공백 G08-2004, G08-2005, G08-2006, G08-2007 |
| HIPHOPPLAYA-P05 | 글쓰기 · 페이지 | https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise | S08 · H5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 접근; 실명 인증/준비 상태 미확인 / 등록물=신규 작성 폼 / 기타=홍보 게시판; 등록 미실행<br>S14 · R05 HIPHOPPLAYA-P05: 로그인=로그인 / 계정=기존 계정 / 준비=작성 폼 접근 가능. 실명·추가 준비 미확인 / 등록물=신규 글 작성 중. 게시·수동 저장 미확인 | 미확인 / not_established | 제목·본문 편집기·분류·등록 버튼 기록; R05 작성 관측은 게시 미실행; R04 등록 사례 별도 | 진입: HIPHOPPLAYA-T007, HIPHOPPLAYA-T008<br>출발: HIPHOPPLAYA-T008, HIPHOPPLAYA-T009, HIPHOPPLAYA-T012<br>폼: 일부 필드 정의 | [HIPHOPPLAYA-P05](04-evidence.md#page-hiphopplaya-p05) · 일부 확인<br>공백 G08-2008, G08-2009, G08-2010, G08-2011 |
| HIPHOPPLAYA-P05.1 | 글 옵션·임시저장/불러오기 · 영역 | 부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구 | S08 · H5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 접근; 실명 인증/준비 상태 미확인 / 등록물=신규 작성 폼 / 기타=홍보 게시판; 등록 미실행<br>S14 · R05 HIPHOPPLAYA-P05.1: 로그인=로그인 / 계정=기존 계정 / 준비=작성 폼 접근 가능. 실명·추가 준비 미확인 / 등록물=신규 글 작성 중. 게시·수동 저장 미확인 | 미확인 / not_established | STEP05 구독자 알림 방지·검색 노출 방지 선택 화면 확인, 효과 미확인.<br>글 옵션 및 하단 버튼 표시 기록; 옵션 적용·수동 임시저장/복원 미확인 | 진입: HIPHOPPLAYA-T009, HIPHOPPLAYA-T010<br>출발: HIPHOPPLAYA-T010, HIPHOPPLAYA-T011<br>폼: 일부 필드 정의 | [HIPHOPPLAYA-P05.1](04-evidence.md#page-hiphopplaya-p05-1) · 일부 확인<br>공백 G08-2012, G08-2013, G08-2014, G08-2015, G08-2016 |
| HIPHOPPLAYA-P05.2 | 실명 정보 안내 · 알림 | 부모 HIPHOPPLAYA-P05 · P05 실명 안내 | S08 · H10 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 표시; 실제 인증 상태·사전 준비 미확인 / 등록물=신규 시연 글 작성 / 기타=홍보 분류; 직접 로그인, 글 옵션 선택 기록<br>S14 · R05 HIPHOPPLAYA-P05.2: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 실명 안내 표시와 실제 인증 완료/공개 효과는 별개.<br>글 등록 → 실명 정보 알림 확인 보고; 해당 계정 관측; 모든 계정에 필수인지 미확인 | 진입: HIPHOPPLAYA-T012<br>출발: HIPHOPPLAYA-T013<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P05.2](04-evidence.md#page-hiphopplaya-p05-2) · 일부 확인<br>공백 G08-2017, G08-2018, G08-2019, G08-2020, G08-2021 |
| HIPHOPPLAYA-P06 | 글 보기 · 페이지 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} | S08 · H10POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 확인 보고; 인증 완료 여부 미확인 / 등록물=신규 시연 공개 글 및 삭제 대상(보고) / 기타=홍보; 동일 글 결과 검증 STEP03<br>S14 · R05 HIPHOPPLAYA-P06: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 신규 글 등록 후 글 보기→홍보 목록 기록; 수정 화면·대상별 권한 미확인 | 진입: HIPHOPPLAYA-T013, HIPHOPPLAYA-T014, HIPHOPPLAYA-T016, HIPHOPPLAYA-T021<br>출발: HIPHOPPLAYA-T015, HIPHOPPLAYA-T017, HIPHOPPLAYA-T019<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P06](04-evidence.md#page-hiphopplaya-p06) · 직접 근거(일부 속성) · [RAW-014](../SOURCE_INDEX.md#source-raw-014)<br>공백 G08-2022, G08-2023, G08-2024, G08-2025 |
| HIPHOPPLAYA-P06.1 | 삭제 확인 · 팝업 | 부모 HIPHOPPLAYA-P06 · P06 삭제 확인 | S08 · H10POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 확인 보고; 인증 완료 여부 미확인 / 등록물=신규 시연 공개 글 및 삭제 대상(보고) / 기타=홍보; 동일 글 결과 검증 STEP03<br>S14 · R05 HIPHOPPLAYA-P06.1: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 본인 글 삭제 확인(복구 불가 문구) 기록; 취소 분기 미확인 | 진입: HIPHOPPLAYA-T019<br>출발: HIPHOPPLAYA-T020, HIPHOPPLAYA-T021<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P06.1](04-evidence.md#page-hiphopplaya-p06-1) · 일부 확인<br>공백 G08-2026, G08-2027, G08-2028, G08-2029 |
| HIPHOPPLAYA-P07 | 수정 화면 후보 · 페이지 후보 | URL/진입 위치 미확인 | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 HIPHOPPLAYA-P07: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 기존 글 수정 화면 및 전이 미관측; 미지원 확정 금지 | 진입: HIPHOPPLAYA-T017<br>출발: HIPHOPPLAYA-T018<br>폼: 폼 존재/규격 미확인 | [HIPHOPPLAYA-P07](04-evidence.md#page-hiphopplaya-p07) · 미확보<br>공백 G08-2030, G08-2031, G08-2032, G08-2033 |
| HIPHOPPLAYA-P08 | 글 없음 안내 화면 후보 · 화면 후보 | 기존 상세 주소 재조회 보고 · R04 영상에서 오류 화면 미확인 | S08 · H10POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=실명 안내 확인 보고; 인증 완료 여부 미확인 / 등록물=신규 시연 공개 글 및 삭제 대상(보고) / 기타=홍보; 동일 글 결과 검증 STEP03<br>S14 · R05 HIPHOPPLAYA-P08: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 글 주소 오류 메시지 뒤 목록 이동 보고; 이전 사전 검토에서 종료 스크린샷은 목록; 동일 대상·알림 구간 대조 STEP03 | 별도 재조회 보고. 관측된 목록 복귀는 T020 참조<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPPLAYA-P08](04-evidence.md#page-hiphopplaya-p08) · 일부 확인<br>공백 G08-2034, G08-2035, G08-2036, G08-2037 |

## 2. 공통 동작 정의

기존 동작 ID는 유지한다. 필드 참조는 관련 정의이며 모두 실제 입력/전송되었다는 뜻이 아니다. 행위자·버튼의 정확 selector/좌표가 원본에서 확인되지 않은 경우 새로 추정하지 않는다.

| 동작 ID | 소속 화면 | 목적 | 동작 대상·행동 | 관측/후보 상태 | 조건 | 관련 입력 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-A001 | HIPHOPPLAYA-P01 | 공통 | 계정 메뉴 열기 | 이전 화면 (인과 별도) | H10 기존 로그인 회원 | 기록 없음 | [HIPHOPPLAYA-A001](04-evidence.md#action-hiphopplaya-a001) · 이전 직접 기록(재판독 제한)<br>공백 G08-2097, G08-2098 |
| HIPHOPPLAYA-A002 | HIPHOPPLAYA-P01 | 공통/R | 홍보 게시판 메뉴 진입 | 후보 | 대표 홈/홍보 목록 별도 | 기록 없음 | [HIPHOPPLAYA-A002](04-evidence.md#action-hiphopplaya-a002) · 일부 확인<br>공백 G08-2101, G08-2102 |
| HIPHOPPLAYA-A003 | HIPHOPPLAYA-P01.1 | 공통/R | 내가 쓴 글 선택 | 후보 | 내가 쓴 글 메뉴 표시 | 기록 없음 | [HIPHOPPLAYA-A003](04-evidence.md#action-hiphopplaya-a003) · 일부 확인<br>공백 G08-2105, G08-2106 |
| HIPHOPPLAYA-A004 | HIPHOPPLAYA-P02 | 공통 | 로그인·원래 작성 복귀 | 미확인 | 비로그인 글쓰기 차단 보고 | 기록 없음 | [HIPHOPPLAYA-A004](04-evidence.md#action-hiphopplaya-a004) · 미확보<br>공백 G08-2109, G08-2110 |
| HIPHOPPLAYA-A005 | HIPHOPPLAYA-P04 | 공통/C | 글쓰기 | 기존 관측·보고 | R05 12/11 비로그인 | 기록 없음 | [HIPHOPPLAYA-A005](04-evidence.md#action-hiphopplaya-a005) · 간접 근거<br>공백 G08-2113, G08-2114 |
| HIPHOPPLAYA-A006 | HIPHOPPLAYA-P04.1 | 공통 | 로그인 안내 경로 진행 | 기존 관측·보고 | R05 비로그인 | 기록 없음 | [HIPHOPPLAYA-A006](04-evidence.md#action-hiphopplaya-a006) · 간접 근거<br>공백 G08-2117, G08-2118 |
| HIPHOPPLAYA-A007 | HIPHOPPLAYA-P04 | C | 글쓰기 | 기존 관측·보고 | R05 로그인 기존 회원 | 기록 없음 | [HIPHOPPLAYA-A007](04-evidence.md#action-hiphopplaya-a007) · 간접 근거<br>공백 G08-2121, G08-2122 |
| HIPHOPPLAYA-A008 | HIPHOPPLAYA-P05 | C | 카테고리·제목·본문·첨부 입력 | 기존 관측·보고 | H10/R05 별도 작성 | HIPHOPPLAYA-P05-F01, HIPHOPPLAYA-P05-F02, HIPHOPPLAYA-P05-F03, HIPHOPPLAYA-P05-F04 | [HIPHOPPLAYA-A008](04-evidence.md#action-hiphopplaya-a008) · 간접 근거<br>공백 G08-2125, G08-2126 |
| HIPHOPPLAYA-A009 | HIPHOPPLAYA-P05 | C | 글 옵션·임시저장 도구 확인 | 기존 관측·보고 | R05 작성폼/H10 별도 | 기록 없음 | [HIPHOPPLAYA-A009](04-evidence.md#action-hiphopplaya-a009) · 간접 근거<br>공백 G08-2129, G08-2130 |
| HIPHOPPLAYA-A010 | HIPHOPPLAYA-P05.1 | C | 옵션 체크·하위 입력 | 기존 관측·보고 | H10 알림방지·검색 노출방지 선택; R05 HTML | HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11 | [HIPHOPPLAYA-A010](04-evidence.md#action-hiphopplaya-a010) · 간접 근거<br>공백 G08-2133, G08-2134 |
| HIPHOPPLAYA-A011 | HIPHOPPLAYA-P05.1 | C | 임시저장·연습장 가져오기 | 미확인 | 임시저장 도구 표시 | 기록 없음 | [HIPHOPPLAYA-A011](04-evidence.md#action-hiphopplaya-a011) · 미확보<br>공백 G08-2137, G08-2138 |
| HIPHOPPLAYA-A012 | HIPHOPPLAYA-P05 | C | 글 등록 | 기존 관측·보고 | H10 R04 본인 계정 | HIPHOPPLAYA-P05-F01, HIPHOPPLAYA-P05-F02, HIPHOPPLAYA-P05-F03, HIPHOPPLAYA-P05-F04, HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11 | [HIPHOPPLAYA-A012](04-evidence.md#action-hiphopplaya-a012) · 간접 근거<br>공백 G08-2141, G08-2142 |
| HIPHOPPLAYA-A013 | HIPHOPPLAYA-P05.2 | C | 확인 | 기존 관측·보고 | H10 실명 안내 사례 | 기록 없음 | [HIPHOPPLAYA-A013](04-evidence.md#action-hiphopplaya-a013) · 간접 근거<br>공백 G08-2145, G08-2146 |
| HIPHOPPLAYA-A014 | HIPHOPPLAYA-P04 | R | 대상 글 열기 | 기존 관측·보고 | H10POST | 기록 없음 | [HIPHOPPLAYA-A014](04-evidence.md#action-hiphopplaya-a014) · 간접 근거<br>공백 G08-2149, G08-2150 |
| HIPHOPPLAYA-A015 | HIPHOPPLAYA-P06 | R | 홍보 목록 조회 | 이전 화면 (인과 별도) | H10POST | 기록 없음 | [HIPHOPPLAYA-A015](04-evidence.md#action-hiphopplaya-a015) · 이전 직접 기록(재판독 제한)<br>공백 G08-2153, G08-2154 |
| HIPHOPPLAYA-A016 | HIPHOPPLAYA-P03 | R | 작성 글 선택 | 후보 | 본인 목록 경로 불명 | 기록 없음 | [HIPHOPPLAYA-A016](04-evidence.md#action-hiphopplaya-a016) · 일부 확인<br>공백 G08-2157, G08-2158 |
| HIPHOPPLAYA-A017 | HIPHOPPLAYA-P06 | U | 수정 클릭 | 후보 | H10POST 수정 버튼 표시 | 기록 없음 | [HIPHOPPLAYA-A017](04-evidence.md#action-hiphopplaya-a017) · 일부 확인<br>공백 G08-2161, G08-2162 |
| HIPHOPPLAYA-A018 | HIPHOPPLAYA-P07 | U | 변경 입력·저장 | 미확인 | 수정 폼 미관측 | 기록 없음 | [HIPHOPPLAYA-A018](04-evidence.md#action-hiphopplaya-a018) · 미확보<br>공백 G08-2165, G08-2166 |
| HIPHOPPLAYA-A019 | HIPHOPPLAYA-P06 | D | 삭제 선택 | 기존 관측·보고 | H10POST 본인 글 | 기록 없음 | [HIPHOPPLAYA-A019](04-evidence.md#action-hiphopplaya-a019) · 간접 근거<br>공백 G08-2169, G08-2170 |
| HIPHOPPLAYA-A020 | HIPHOPPLAYA-P06.1 | D | 삭제 확인 | R04 영상 직접 관측 | 홍보 목록 복귀. 동일 상세 주소 재조회는 별도 보고. | 기록 없음 | [HIPHOPPLAYA-A020](04-evidence.md#action-hiphopplaya-a020) · 간접 근거<br>공백 G08-2173, G08-2174 |
| HIPHOPPLAYA-A021 | HIPHOPPLAYA-P06.1 | D | 취소 | 후보 | 취소 선택지 | 기록 없음 | [HIPHOPPLAYA-A021](04-evidence.md#action-hiphopplaya-a021) · 일부 확인<br>공백 G08-2177, G08-2178 |
| HIPHOPPLAYA-A022 | HIPHOPPLAYA-P04 | D/R | 홍보 목록 표시 범위 대조 | 이전 화면 (인과 별도) | H10POST | 기록 없음 | [HIPHOPPLAYA-A022](04-evidence.md#action-hiphopplaya-a022) · 이전 직접 기록(재판독 제한)<br>공백 G08-2181, G08-2182 |

## 3. 목적별 전이 정의

같은 전이가 여러 목적에 적용되는 경우 목적별 행을 분리하되 ID는 동일하게 참조한다. 업무의 목표 대상은 CRUD 요약의 대상이며, 해당 전이의 실제 대상 상태는 사례 조건에 한정된다. 사용자/플랫폼 행위자 표기는 기존 행동 문구로 명시되는 범위만 기록하며 자동 전이의 원인은 별도 미확인일 수 있다.

### 공통 — 로그인·공통 준비

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-T001 | HIPHOPPLAYA-A001 | HIPHOPPLAYA-P01 | H10 기존 로그인 회원 | 계정 메뉴 열기 | HIPHOPPLAYA-P01.1 · page_or_subscreen · 부모 HIPHOPPLAYA-P01 · P01 계정 메뉴 | 내가 쓴 글·로그아웃 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 전체 홈 경로 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T001](04-evidence.md#transition-hiphopplaya-t001) · 이전 직접 기록(재판독 제한)<br>공백 G08-2095, G08-2096 |
| HIPHOPPLAYA-T002 | HIPHOPPLAYA-A002 | HIPHOPPLAYA-P01 | 대표 홈/홍보 목록 별도 | 홍보 게시판 메뉴 진입 | HIPHOPPLAYA-P04 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 홍보 목록 후보 | 후보 / 일부 확인 | 홈부터 목록 연속 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T002](04-evidence.md#transition-hiphopplaya-t002) · 일부 확인<br>공백 G08-2099, G08-2100 |
| HIPHOPPLAYA-T003 | HIPHOPPLAYA-A003 | HIPHOPPLAYA-P01.1 | 내가 쓴 글 메뉴 표시 | 내가 쓴 글 선택 | HIPHOPPLAYA-P03 · page_or_subscreen · 부모 HIPHOPPLAYA-P01.1 · P01.1 내가 쓴 글 메뉴만; 진입 미확인 | 본인 글 목록 후보 | 후보 / 일부 확인 | 정확 URL·실제 진입 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T003](04-evidence.md#transition-hiphopplaya-t003) · 일부 확인<br>공백 G08-2103, G08-2104 |
| HIPHOPPLAYA-T004 | HIPHOPPLAYA-A004 | HIPHOPPLAYA-P02 | 비로그인 글쓰기 차단 보고 | 로그인·원래 작성 복귀 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 실제 인증 완료·복귀 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T004](04-evidence.md#transition-hiphopplaya-t004) · 미확보<br>공백 G08-2107, G08-2108 |
| HIPHOPPLAYA-T005 | HIPHOPPLAYA-A005 | HIPHOPPLAYA-P04 | R05 12/11 비로그인 | 글쓰기 | HIPHOPPLAYA-P04.1 · page_or_subscreen · 부모 HIPHOPPLAYA-P04 · P04 비로그인 글쓰기 안내; 실제 주소/형태 미확인 | 로그인 필요 안내 | 기존 관측·보고 / 간접 근거 | 안내 형태/URL 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T005](04-evidence.md#transition-hiphopplaya-t005) · 간접 근거<br>공백 G08-2111, G08-2112 |
| HIPHOPPLAYA-T006 | HIPHOPPLAYA-A006 | HIPHOPPLAYA-P04.1 | R05 비로그인 | 로그인 안내 경로 진행 | HIPHOPPLAYA-P02 · page_or_subscreen · URL/진입 위치 미확인 | 로그인 화면 보고 | 기존 관측·보고 / 간접 근거 | 인증 완료 후 복귀 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T006](04-evidence.md#transition-hiphopplaya-t006) · 간접 근거<br>공백 G08-2115, G08-2116 |

### C — 홍보 게시글 신규 등록

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-T005 | HIPHOPPLAYA-A005 | HIPHOPPLAYA-P04 | R05 12/11 비로그인 | 글쓰기 | HIPHOPPLAYA-P04.1 · page_or_subscreen · 부모 HIPHOPPLAYA-P04 · P04 비로그인 글쓰기 안내; 실제 주소/형태 미확인 | 로그인 필요 안내 | 기존 관측·보고 / 간접 근거 | 안내 형태/URL 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T005](04-evidence.md#transition-hiphopplaya-t005) · 간접 근거<br>공백 G08-2111, G08-2112 |
| HIPHOPPLAYA-T007 | HIPHOPPLAYA-A007 | HIPHOPPLAYA-P04 | R05 로그인 기존 회원 | 글쓰기 | HIPHOPPLAYA-P05 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise | 작성 폼 표시 | 기존 관측·보고 / 간접 근거 | 실명/추가 권한 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T007](04-evidence.md#transition-hiphopplaya-t007) · 간접 근거<br>공백 G08-2119, G08-2120 |
| HIPHOPPLAYA-T008 | HIPHOPPLAYA-A008 | HIPHOPPLAYA-P05 | H10/R05 별도 작성 | 카테고리·제목·본문·첨부 입력 | HIPHOPPLAYA-P05 · same_page_state · https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise | 입력값 변화; 공란 검사 JS 보고 | 기존 관측·보고 / 간접 근거 | 실제 허용·거부·첨부 한도 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T008](04-evidence.md#transition-hiphopplaya-t008) · 간접 근거<br>공백 G08-2123, G08-2124 |
| HIPHOPPLAYA-T009 | HIPHOPPLAYA-A009 | HIPHOPPLAYA-P05 | R05 작성폼/H10 별도 | 글 옵션·임시저장 도구 확인 | HIPHOPPLAYA-P05.1 · page_or_subscreen · 부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구 | 옵션 및 도구 표시 | 기존 관측·보고 / 간접 근거 | 실제 저장/불러오기 효과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T009](04-evidence.md#transition-hiphopplaya-t009) · 간접 근거<br>공백 G08-2127, G08-2128 |
| HIPHOPPLAYA-T010 | HIPHOPPLAYA-A010 | HIPHOPPLAYA-P05.1 | H10 알림방지·검색 노출방지 선택; R05 HTML | 옵션 체크·하위 입력 | HIPHOPPLAYA-P05.1 · same_page_state · 부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구 | 선택 상태/조건부 입력 표시 | 기존 관측·보고 / 간접 근거 | 설문·경고·시리즈 전체 분기 및 효과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T010](04-evidence.md#transition-hiphopplaya-t010) · 간접 근거<br>공백 G08-2131, G08-2132 |
| HIPHOPPLAYA-T011 | HIPHOPPLAYA-A011 | HIPHOPPLAYA-P05.1 | 임시저장 도구 표시 | 임시저장·연습장 가져오기 | 도착 미확인 · unresolved · 미확인 | 실제 임시저장/복구 미확인 | 미확인 / 미확보 | 실행·응답/동일 초안 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T011](04-evidence.md#transition-hiphopplaya-t011) · 미확보<br>공백 G08-2135, G08-2136 |
| HIPHOPPLAYA-T012 | HIPHOPPLAYA-A012 | HIPHOPPLAYA-P05 | H10 R04 본인 계정; 홍보 분류·제목·본문 입력 완료 | 글 등록 | HIPHOPPLAYA-P05.2 · same-page modal · 부모 HIPHOPPLAYA-P05 · `write.php?bo_table=advertise` | 실명 정보 안내창 표시; 계좌명과 실명 정보 일치 입력 안내 | 직접 영상 관측 / 한 계정 사례 | 모든 계정에 적용되는 조건, 안내 발생 원인·프로필 변경 효과 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T012](04-evidence.md#transition-hiphopplaya-t012) · 직접 영상 관측<br>공백 G08-2139, G08-2140 |
| HIPHOPPLAYA-T013 | HIPHOPPLAYA-A013 | HIPHOPPLAYA-P05.2 | H10 실명 안내창; 확인 버튼 표시 | 확인 | HIPHOPPLAYA-P06 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=176485 | 같은 세션에서 상세 제목·본문 표시; `wr_id=176485` 확인 | 직접 영상 관측 / 실제 POST 원문 없음 | 확인 버튼만으로 실명 정보 입력·저장 완료를 의미하지 않음 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T013](04-evidence.md#transition-hiphopplaya-t013) · 직접 영상 관측<br>공백 G08-2143, G08-2144 |

### R — 홍보 목록 및 해당 글 상세

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-T002 | HIPHOPPLAYA-A002 | HIPHOPPLAYA-P01 | 대표 홈/홍보 목록 별도 | 홍보 게시판 메뉴 진입 | HIPHOPPLAYA-P04 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 홍보 목록 후보 | 후보 / 일부 확인 | 홈부터 목록 연속 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T002](04-evidence.md#transition-hiphopplaya-t002) · 일부 확인<br>공백 G08-2099, G08-2100 |
| HIPHOPPLAYA-T003 | HIPHOPPLAYA-A003 | HIPHOPPLAYA-P01.1 | 내가 쓴 글 메뉴 표시 | 내가 쓴 글 선택 | HIPHOPPLAYA-P03 · page_or_subscreen · 부모 HIPHOPPLAYA-P01.1 · P01.1 내가 쓴 글 메뉴만; 진입 미확인 | 본인 글 목록 후보 | 후보 / 일부 확인 | 정확 URL·실제 진입 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T003](04-evidence.md#transition-hiphopplaya-t003) · 일부 확인<br>공백 G08-2103, G08-2104 |
| HIPHOPPLAYA-T014 | HIPHOPPLAYA-A014 | HIPHOPPLAYA-P04 | R04 같은 게시 세션; 홍보 목록에 시연 제목 표시 | 대상 글 열기 | HIPHOPPLAYA-P06 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=176485 | 제목·시각·본문 가격 표시 | 직접 영상 관측 | 목록 행과 `wr_id`의 데이터 매핑 원문 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T014](04-evidence.md#transition-hiphopplaya-t014) · 직접 영상 관측<br>공백 G08-2147, G08-2148 |
| HIPHOPPLAYA-T015 | HIPHOPPLAYA-A015 | HIPHOPPLAYA-P06 | H10POST | 홍보 목록 조회 | HIPHOPPLAYA-P04 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 동일 제목·시각 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 동일 ID/연속 이동 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T015](04-evidence.md#transition-hiphopplaya-t015) · 이전 직접 기록(재판독 제한)<br>공백 G08-2151, G08-2152 |
| HIPHOPPLAYA-T016 | HIPHOPPLAYA-A016 | HIPHOPPLAYA-P03 | 본인 목록 경로 불명 | 작성 글 선택 | HIPHOPPLAYA-P06 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} | 상세 후보 | 후보 / 일부 확인 | 실제 선택 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T016](04-evidence.md#transition-hiphopplaya-t016) · 일부 확인<br>공백 G08-2155, G08-2156 |
| HIPHOPPLAYA-T022 | HIPHOPPLAYA-A022 | HIPHOPPLAYA-P04 | H10POST 삭제 직후 홍보 목록의 표시 범위 | 홍보 목록의 인접 행 대조 | HIPHOPPLAYA-P04 · 목록 상태 확인 · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 해당 범위에 시연 제목 미표시. 기존 상세 주소 재조회는 P08 참조 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 원인·동일 ID/본인 전체 목록 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T022](04-evidence.md#transition-hiphopplaya-t022) · 이전 직접 기록(재판독 제한)<br>공백 G08-2179, G08-2180 |

### U — 기존 홍보 게시글 수정

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-T017 | HIPHOPPLAYA-A017 | HIPHOPPLAYA-P06 | R04 본인 상세 `wr_id=176485`; `수정` 버튼 표시 | 수정 클릭 | HIPHOPPLAYA-P07 · page_or_subscreen · URL/진입 위치 미확인 | 수정 제어 표시; 수정 폼 후보 | 직접 영상 관측(버튼만) | 수정 버튼 클릭·편집 URL·폼 내용·저장 결과 미관측 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T017](04-evidence.md#transition-hiphopplaya-t017) · 직접 영상 관측(버튼만)<br>공백 G08-2159, G08-2160 |
| HIPHOPPLAYA-T018 | HIPHOPPLAYA-A018 | HIPHOPPLAYA-P07 | 수정 폼 미관측 | 변경 입력·저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 동일 ID 재조회 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T018](04-evidence.md#transition-hiphopplaya-t018) · 미확보<br>공백 G08-2163, G08-2164 |

### D — 본인 홍보 게시글 삭제

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-T019 | HIPHOPPLAYA-A019 | HIPHOPPLAYA-P06 | R04 본인 상세 `wr_id=176485` | 삭제 선택 | HIPHOPPLAYA-P06.1 · page_or_subscreen · 부모 HIPHOPPLAYA-P06 · 삭제 확인 화면 | 삭제 확인 선택창 표시 | 직접 영상 관측 | 삭제 외부 효과·취소 분기 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T019](04-evidence.md#transition-hiphopplaya-t019) · 직접 영상 관측<br>공백 G08-2167, G08-2168 |
| HIPHOPPLAYA-T020 | HIPHOPPLAYA-A020 | HIPHOPPLAYA-P06.1 | 삭제 확인창에서 계속 진행; 대상 `wr_id=176485` | 삭제 확인 | HIPHOPPLAYA-P04 · URL 변경 · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 삭제 확인 직후 홍보 목록으로 복귀. 같은 wr_id 상세의 별도 재조회는 P08의 기존 보고에 기록. | R04 영상 직접 관측 / P08은 별도 보고 | 동일 URL 오류 프레임·HTTP·전체 본인 글 목록은 원본 영상에서 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPPLAYA-T020](04-evidence.md#transition-hiphopplaya-t020) · 영상+보고<br>공백 G08-2171, G08-2172 |
| HIPHOPPLAYA-T021 | HIPHOPPLAYA-A021 | HIPHOPPLAYA-P06.1 | 취소 선택지 | 취소 | HIPHOPPLAYA-P06 · page_or_subscreen · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} | 글 보기 유지 후보 | 후보 / 일부 확인 | 실제 취소 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T021](04-evidence.md#transition-hiphopplaya-t021) · 일부 확인<br>공백 G08-2175, G08-2176 |
| HIPHOPPLAYA-T022 | HIPHOPPLAYA-A022 | HIPHOPPLAYA-P04 | H10POST 삭제 직후 홍보 목록의 표시 범위 | 홍보 목록의 인접 행 대조 | HIPHOPPLAYA-P04 · 목록 상태 확인 · https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 해당 범위에 시연 제목 미표시. 기존 상세 주소 재조회는 P08 참조 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 원인·동일 ID/본인 전체 목록 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPPLAYA-T022](04-evidence.md#transition-hiphopplaya-t022) · 이전 직접 기록(재판독 제한)<br>공백 G08-2179, G08-2180 |


### 조건별 출발·도착과 결과 판정 보완

- **실명 안내 분기** — 홍보 글쓰기 `https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise`에서 제출한 R04 계정에 실명 안내가 표시됐다. 확인 후 같은 세션의 상세 `/g2/bbs/board.php?bo_table=advertise&wr_id=176485`로 이동했다. 안내가 없는 계정, 창을 닫은 경우, 계정 정보가 저장됐는지는 미확인이다. [R04 영상](../SOURCE_INDEX.md#source-ref-0eee180fd8fc)
- **삭제 판정** — 출발 대상은 위 상세의 복합 키 `advertise/176485`. 확인 이후 영상으로 확인된 주소는 `/g2/bbs/board.php?bo_table=advertise` 목록이다. 기존 상세 주소의 부재는 보고에만 있으며, 목록 화면 파일명으로 같은 주소 재조회나 삭제 집행을 확인할 수 없다. [교차 근거](04-evidence.md#보완-요청-재검토) · [삭제 후 목록](../SOURCE_INDEX.md#source-ref-15605cab20c7)


### 조건별 출발·도착과 결과 판정 보완

- **실명 안내 분기** — 홍보 글쓰기 `https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise`에서 제출한 R04 계정에 실명 안내가 표시됐다. 확인 후 같은 세션의 상세 `/g2/bbs/board.php?bo_table=advertise&wr_id=176485`로 이동했다. 안내가 없는 계정, 창을 닫은 경우, 계정 정보가 저장됐는지는 미확인이다. [R04 영상](../SOURCE_INDEX.md#source-ref-0eee180fd8fc)
- **삭제 판정** — 출발 대상은 위 상세의 복합 키 `advertise/176485`. 확인 이후 영상으로 확인된 주소는 `/g2/bbs/board.php?bo_table=advertise` 목록이다. 기존 상세 주소의 부재는 보고에만 있으며, 목록 화면 파일명으로 같은 주소 재조회나 삭제 집행을 확인할 수 없다. [교차 근거](04-evidence.md#보완-요청-재검토) · [삭제 후 목록](../SOURCE_INDEX.md#source-ref-15605cab20c7)

## 4. CRUD 대상·결과 확인 기준

완료 판단 조건(제안)과 기존 관측 결과는 별개다. 신규 저장, 심사 접수, 공개, 수정, 삭제·취소·중지는 서로 다른 효과로 구분한다.

### HIPHOPPLAYA-C — 홍보 게시글 신규 등록

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 홍보 게시글 신규 등록 / H10 기존 회원(가입일 과거); H5 신규 작성만 별도 |
| 기존 관측 행동 | 글 등록→실명 안내 확인→글 보기→목록 보고 |
| 실제 기존 관측 결과 | H01 상세 제목/작성시각/본문 가격; H02 같은 제목과 시각 목록 표시 |
| 동일 대상 한계 | 제목+시각 일치; wr_id 원값 및 전체 POST 연속 미확인 |
| 요청/응답 범위 | R05 작성 HTML GET 요약 및 write_update.php 폼 POST 정적 구조; R04 실제 쓰기 원시 자료 미확보 |
| 관련 페이지 | HIPHOPPLAYA-P04, HIPHOPPLAYA-P04.1, HIPHOPPLAYA-P05, HIPHOPPLAYA-P05.1, HIPHOPPLAYA-P05.2, HIPHOPPLAYA-P06 |
| 관련 전이 | HIPHOPPLAYA-T005, HIPHOPPLAYA-T007, HIPHOPPLAYA-T008, HIPHOPPLAYA-T009, HIPHOPPLAYA-T010, HIPHOPPLAYA-T011, HIPHOPPLAYA-T012, HIPHOPPLAYA-T013 |
| 관련 필드 | HIPHOPPLAYA-P05-F01, HIPHOPPLAYA-P05-F02, HIPHOPPLAYA-P05-F03, HIPHOPPLAYA-P05-F04, HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 실명 안내 발생 조건, 비로그인 복귀, 옵션/임시 저장 상태, 동일 ID 요청 연결 |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R05 작성 HTML GET 요약 및 write_update.php 폼 POST 정적 구조; R04 실제 쓰기 원시 자료 미확보 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | HIPHOPPLAYA-G01, HIPHOPPLAYA-G02, HIPHOPPLAYA-G03 |
| 업무·결과 요약 근거 | [HIPHOPPLAYA-C](04-evidence.md#workflow-hiphopplaya-c) · 일부 확인 / [HIPHOPPLAYA-C](04-evidence.md#crud-result-summary-hiphopplaya-c) · 일부 확인<br>공백 G08-2193, G08-2194 / G08-2195 |

- R05 로그인 작성 구조: HIPHOPPLAYA-T007 → HIPHOPPLAYA-T008 → HIPHOPPLAYA-T009 → HIPHOPPLAYA-T010 — 작성·옵션 화면; 게시 미실행
- H10 R04 게시 사례 별도: HIPHOPPLAYA-T012 → HIPHOPPLAYA-T013 → HIPHOPPLAYA-T015 — 실명 안내 확인 뒤 글/목록 보고
- 비로그인 차단: HIPHOPPLAYA-T005 → HIPHOPPLAYA-T006 → HIPHOPPLAYA-T004 — 로그인 후 복귀 미확인
- 임시저장 도구: HIPHOPPLAYA-T011 — 실행·복구 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-C-RES01 | 홍보 게시글 신규 등록 · H10 기존 계정; H5 작성만 별도 | HIPHOPPLAYA-P05, HIPHOPPLAYA-P05.2, HIPHOPPLAYA-P06, HIPHOPPLAYA-P04<br>동작 HIPHOPPLAYA-A012, HIPHOPPLAYA-A013, HIPHOPPLAYA-A015<br>전이 HIPHOPPLAYA-T012, HIPHOPPLAYA-T013, HIPHOPPLAYA-T015<br>관련 필드 HIPHOPPLAYA-P05-F01, HIPHOPPLAYA-P05-F02, HIPHOPPLAYA-P05-F03, HIPHOPPLAYA-P05-F04, HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11 | 동일 신규 wr_id 및 글 제목·본문·분류를 상세와 목록에서 대조. 실명 안내가 발생한 경우 해당 사례의 확인 후 결과 연결. | description=H01/H02 제목·작성시각·본문 가격/목록 일치. H10 게시 보고.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=H10 기존 회원(가입일 과거); H5 신규 작성만 별도; identity_limit=제목+시각 일치; wr_id 원값 및 전체 POST 연속 미확인; request_response_limit=R05 작성 HTML GET 요약 및 write_update.php 폼 POST 정적 구조; R04 실제 쓰기 원시 자료 미확보; new_raw_review_this_stage=아니오 | 실명 확인 안내 또는 글쓰기 폼만으로 게시 성공 불가.<br>실명 안내 조건·실제 POST 및 동일 wr_id 연속 미확보. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPPLAYA-C-RES01](04-evidence.md#result-hiphopplaya-c-res01) · 직접 근거(일부 속성) · [RAW-014](../SOURCE_INDEX.md#source-raw-014)<br>공백 G08-2183, G08-2184 |
| HIPHOPPLAYA-C-RES02 | 신규 글 임시저장·불러오기 · 게시와 분리한 초안 처리 요청 | HIPHOPPLAYA-P05.1, HIPHOPPLAYA-P05<br>동작 HIPHOPPLAYA-A009, HIPHOPPLAYA-A010, HIPHOPPLAYA-A011<br>전이 HIPHOPPLAYA-T009, HIPHOPPLAYA-T010, HIPHOPPLAYA-T011<br>관련 필드 HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11 | 임시 저장한 내용 및 같은 초안 식별·재접근/불러오기 일치 확인 경로 필요. | description=임시저장 제어 및 JS 함수 보고; 실제 저장·복구 결과 없음.; support_scope=버튼·구조만; prior_operation_judgment=한정 결과 근거; case_scope=H10 기존 회원(가입일 과거); H5 신규 작성만 별도; identity_limit=제목+시각 일치; wr_id 원값 및 전체 POST 연속 미확인; request_response_limit=R05 작성 HTML GET 요약 및 write_update.php 폼 POST 정적 구조; R04 실제 쓰기 원시 자료 미확보; new_raw_review_this_stage=아니오 | 버튼 존재나 JS 함수가 실제 저장 성공을 뜻하지 않음.<br>수동/자동 저장 성공 및 불러오기 조건 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPPLAYA-C-RES02](04-evidence.md#result-hiphopplaya-c-res02) · 일부 확인<br>공백 G08-2185, G08-2186 |

### HIPHOPPLAYA-R — 홍보 목록 및 해당 글 상세

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 홍보 목록 및 해당 글 상세 / H10POST |
| 기존 관측 행동 | 홍보 목록/글 보기 접근 보고 |
| 실제 기존 관측 결과 | H01 상세, H02 목록 같은 제목/시각 |
| 동일 대상 한계 | 동일 제목+시각, wr_id 연속성 미확인 |
| 요청/응답 범위 | R05 HTML GET 요약; 실제 해당 객체 응답 원문 미확보 |
| 관련 페이지 | HIPHOPPLAYA-P01, HIPHOPPLAYA-P01.1, HIPHOPPLAYA-P03, HIPHOPPLAYA-P04, HIPHOPPLAYA-P06, HIPHOPPLAYA-P08 |
| 관련 전이 | HIPHOPPLAYA-T002, HIPHOPPLAYA-T003, HIPHOPPLAYA-T014, HIPHOPPLAYA-T015, HIPHOPPLAYA-T016, HIPHOPPLAYA-T022 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 로그아웃 조회·본인 글 목록 전체 확인 |
| 입력 완전성 | N/A 후보 또는 입력 미확인 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R05 HTML GET 요약; 실제 해당 객체 응답 원문 미확보 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | HIPHOPPLAYA-G01, HIPHOPPLAYA-G05 |
| 업무·결과 요약 근거 | [HIPHOPPLAYA-R](04-evidence.md#workflow-hiphopplaya-r) · 일부 확인 / [HIPHOPPLAYA-R](04-evidence.md#crud-result-summary-hiphopplaya-r) · 일부 확인<br>공백 G08-2196, G08-2197 / G08-2198 |

- H10POST 홍보 목록/상세: HIPHOPPLAYA-T014 → HIPHOPPLAYA-T015 — 제목 및 시각 일치 화면
- 본인 글 조회 후보: HIPHOPPLAYA-T003 → HIPHOPPLAYA-T016 — 진입·목록 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-R-RES01 | 홍보 목록·글 상세 조회 · H10POST 관측 로그인 세션 | HIPHOPPLAYA-P04, HIPHOPPLAYA-P06<br>동작 HIPHOPPLAYA-A014, HIPHOPPLAYA-A015<br>전이 HIPHOPPLAYA-T014, HIPHOPPLAYA-T015<br>관련 필드 기록 없음 | 요청한 글 ID·제목·본문을 상세에서 확인하고 목록의 동일 대상과 대조. | description=H01/H02 동일 제목·시각 및 상세/목록 기록.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=H10POST; identity_limit=동일 제목+시각, wr_id 연속성 미확인; request_response_limit=R05 HTML GET 요약; 실제 해당 객체 응답 원문 미확보; new_raw_review_this_stage=아니오 | 같은 제목만으로 동일 글을 확정하지 않음.<br>wr_id 연속성·비로그인 및 내가 쓴 글 전체 조회 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPPLAYA-R-RES01](04-evidence.md#result-hiphopplaya-r-res01) · 직접 근거(일부 속성) · [RAW-014](../SOURCE_INDEX.md#source-raw-014)<br>공백 G08-2187, G08-2188 |

### HIPHOPPLAYA-U — 기존 홍보 게시글 수정

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 기존 홍보 게시글 수정 / H10POST |
| 기존 관측 행동 | H01/H03 수정 버튼 확인만 |
| 실제 기존 관측 결과 | 수정 페이지/저장/재조회 없음 |
| 동일 대상 한계 | 제목·시각으로 해당 글 특정 가능, 수정 연결 미실행 |
| 요청/응답 범위 | 수정 실제 요청/응답 없음 |
| 관련 페이지 | HIPHOPPLAYA-P06, HIPHOPPLAYA-P07 |
| 관련 전이 | HIPHOPPLAYA-T017, HIPHOPPLAYA-T018 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 버튼·구조 / 결과 미관측 / 수정 클릭→입력→저장→동일 글 재조회, 자동 저장/실명 조건 |
| 입력 완전성 | 미관측 / 수정/삭제 진입 및 실제 폼/조건 미관측 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 수정 실제 요청/응답 없음 |
| 기존 판정 / 세 기준 모두 충족 | 버튼 확인 / 아니오 |
| 공백 후보 묶음 | HIPHOPPLAYA-G01, HIPHOPPLAYA-G04 |
| 업무·결과 요약 근거 | [HIPHOPPLAYA-U](04-evidence.md#workflow-hiphopplaya-u) · 일부 확인 / [HIPHOPPLAYA-U](04-evidence.md#crud-result-summary-hiphopplaya-u) · 일부 확인<br>공백 G08-2199, G08-2200 / G08-2201 |

- 수정 버튼 후보: HIPHOPPLAYA-T017 → HIPHOPPLAYA-T018 — 수정 폼·저장 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-U-RES01 | 기존 홍보 글 수정 · 기존 본인 글 | HIPHOPPLAYA-P07, HIPHOPPLAYA-P06<br>동작 HIPHOPPLAYA-A017, HIPHOPPLAYA-A018<br>전이 HIPHOPPLAYA-T017, HIPHOPPLAYA-T018<br>관련 필드 기록 없음 | 실제 수정 진입·저장 경로 확인 후 같은 wr_id의 변경값 재조회. | description=수정 버튼 후보; 기존 수정 폼 및 실행 결과 없음.; support_scope=버튼·구조만; prior_operation_judgment=버튼 확인; case_scope=H10POST; identity_limit=제목·시각으로 해당 글 특정 가능, 수정 연결 미실행; request_response_limit=수정 실제 요청/응답 없음; new_raw_review_this_stage=아니오 | 자동 저장·신규 글 게시와 기존 글 수정 구분.<br>수정 권한/입력 폼·저장/재조회 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPPLAYA-U-RES01](04-evidence.md#result-hiphopplaya-u-res01) · 직접 근거(일부 속성) · [RAW-014](../SOURCE_INDEX.md#source-raw-014)<br>공백 G08-2189, G08-2190 |

### HIPHOPPLAYA-D — 본인 홍보 게시글 삭제

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 본인 홍보 게시글 삭제 / H10POST |
| 기존 관측 행동 | 삭제 확인→확인→오류 안내 및 목록 이동 보고 |
| 실제 기존 관측 결과 | H04 홍보 목록 복귀, H02의 14:54 행 인접 위치에서 사라짐. 오류 팝업은 없음 |
| 동일 대상 한계 | 목록 부분 비교 가능하나 같은 wr_id 재조회 화면/원본 연속 미확인 |
| 요청/응답 범위 | R04 삭제 시각 보고; 실제 요청/응답 없음 |
| 관련 페이지 | HIPHOPPLAYA-P04, HIPHOPPLAYA-P06, HIPHOPPLAYA-P06.1, HIPHOPPLAYA-P08 |
| 관련 전이 | HIPHOPPLAYA-T019, HIPHOPPLAYA-T020, HIPHOPPLAYA-T021, HIPHOPPLAYA-T022 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 부분 / 전체 미충족 / 오류 메시지 프레임 및 동일 주소, 내가 쓴 글 목록과 동일 ID 대조 |
| 입력 완전성 | N/A 후보(확정 아님) / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R04 삭제 시각 보고; 실제 요청/응답 없음 |
| 기존 판정 / 세 기준 모두 충족 | 부분 확인 / 아니오 |
| 공백 후보 묶음 | HIPHOPPLAYA-G01, HIPHOPPLAYA-G05 |
| 업무·결과 요약 근거 | [HIPHOPPLAYA-D](04-evidence.md#workflow-hiphopplaya-d) · 일부 확인 / [HIPHOPPLAYA-D](04-evidence.md#crud-result-summary-hiphopplaya-d) · 일부 확인<br>공백 G08-2202, G08-2203 / G08-2204 |

- H10POST 삭제 사례: HIPHOPPLAYA-T019 → HIPHOPPLAYA-T020 → HIPHOPPLAYA-T022 — 목록 인접 위치 부재; 동일 ID/오류 팝업 미확인
- 취소 후보: HIPHOPPLAYA-T021 — 미실행

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-D-RES01 | 본인 홍보 글 삭제 · H10POST | HIPHOPPLAYA-P06, HIPHOPPLAYA-P06.1, HIPHOPPLAYA-P08, HIPHOPPLAYA-P04<br>동작 HIPHOPPLAYA-A019, HIPHOPPLAYA-A020, HIPHOPPLAYA-A022<br>전이 HIPHOPPLAYA-T019, HIPHOPPLAYA-T020, HIPHOPPLAYA-T022<br>관련 필드 기록 없음 | 같은 글 ID의 삭제 후 기존 주소 부재 안내 및 같은 분류/범위의 목록에서 부재 확인. | description=H04 홍보 목록 복귀 및 인접 행에서 시연 글 부재, 글 없음은 기존 보고에 의존.; support_scope=부분 근거; prior_operation_judgment=부분 확인; case_scope=H10POST; identity_limit=목록 부분 비교 가능하나 같은 wr_id 재조회 화면/원본 연속 미확인; request_response_limit=R04 삭제 시각 보고; 실제 요청/응답 없음; new_raw_review_this_stage=아니오 | 목록 일부 부재·다른 분류·권한 오류로 삭제 성공 단정 금지.<br>동일 wr_id 주소와 오류 프레임 및 본인 글 목록 전체 재조회 미확보. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPPLAYA-D-RES01](04-evidence.md#result-hiphopplaya-d-res01) · 일부 확인<br>공백 G08-2191, G08-2192 |


2026-12-15 직접 열람: 홍보 목록의 글쓰기를 눌러 기존 로그인 세션에서 신규 작성 폼에 도달했다. [경로·입력 대조 근거](04-evidence.md#live-form-observation)

수정 폼 비교 참고: 국내 게시판에서는 같은 `wr_id`의 `w=u` 수정 폼과 채워진 기존값을 확인했다. 홍보 게시판의 수정 진입은 별도 미확인으로 유지한다. [국내 게시판 관측 근거](04-evidence.md#hiphopplaya-domestic-edit-reference)
