# 힙합LE — 페이지 및 전이 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 페이지·하위 화면 및 접근 상태

공식 ID와 추가 후보를 구분한다. 주소는 기록된 값/패턴이며 현재 접속 성공의 증명이 아니다. 실제 관측 조건과 필요 조건은 별도 열이다.

| 페이지 ID | 화면/구분 | URL·진입 위치 | 실제 관측 사례 (별도) | 필요 접근 조건 | 범위·한계 | 전이·폼 참조 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-P01 | 대표 홈 · 페이지 | https://hiphople.com/ | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 HIPHOPLE-P01: 로그인=로그인 / 계정=기존 계정 / 준비=목록·쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=레슨 목록/작성 폼 관측. 본인 게시 완료 미확인 | 미확인 / not_established | STEP05 대표 홈 스크린샷 △→X(글쓰기 화면). R01 대표 URL은 위치만, R05 메뉴 관측 별개.<br>거래·장터 메뉴는 글쓰기 GNB에 확인되나 대표 홈 출발 경로 미확인; 홈 URL 후보 | 진입: 기록 없음<br>출발: HIPHOPLE-T001, HIPHOPLE-T002<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P01](04-evidence.md#page-hiphople-p01) · 일부 확인<br>공백 G08-2205, G08-2206, G08-2207, G08-2208, G08-2209 |
| HIPHOPLE-P02 | 권한 오류 화면의 로그인 창 | https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 비로그인 사례 | 직접 화면 관측 | 비로그인 상태로 쓰기 URL 접근 시 같은 URL에 권한 오류와 아이디·비밀번호 로그인 창이 함께 표시됐다. | 진입: 기록 없음<br>출발: HIPHOPLE-T003<br>폼: 로그인 폼 표시 확인 | [HIPHOPLE-P02](04-evidence.md#page-hiphople-p02) · 직접 화면 관측<br>공백 G08-2210, G08-2211, G08-2212, G08-2213 |
| HIPHOPLE-P03 | 거래·장터 · 페이지 | 부모 HIPHOPLE-P01 · P01 거래·장터 메뉴 및 레슨 탭 영상; 홈 출발 실제 전이 별도 | S08 · L5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 권한 접근; 준비 항목 미확인 / 등록물=신규 폼; 이전 자동저장 상태는 별도 기술 사례 / 기타=레슨 목록에서 진입; 초기 레슨 분류<br>S14 · R05 HIPHOPLE-P03: 로그인=로그인 / 계정=기존 계정 / 준비=목록·쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=레슨 목록/작성 폼 관측. 본인 게시 완료 미확인 | 미확인 / not_established | 거래·장터 → 레슨 탭 선택 기록; 전체 목록과 레슨 목록 구분 | 진입: HIPHOPLE-T001<br>출발: HIPHOPLE-T004<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P03](04-evidence.md#page-hiphople-p03) · 이전 직접 기록(재판독 제한)<br>공백 G08-2214, G08-2215, G08-2216, G08-2217 |
| HIPHOPLE-P04 | 레슨 목록 · 페이지 | https://hiphople.com/market/category/27718911 | S08 · L5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 권한 접근; 준비 항목 미확인 / 등록물=신규 폼; 이전 자동저장 상태는 별도 기술 사례 / 기타=레슨 목록에서 진입; 초기 레슨 분류<br>S14 · R05 HIPHOPLE-P04: 로그인=로그인 / 계정=기존 계정 / 준비=목록·쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=레슨 목록/작성 폼 관측. 본인 게시 완료 미확인 | 미확인 / not_established | 레슨 목록 → 쓰기 진입 시 초기 레슨 분류 표시 기록; 직접 쓰기 초기 분류 없음 사례는 L10 별도 | 진입: HIPHOPLE-T004, HIPHOPLE-T016, HIPHOPLE-T025<br>출발: HIPHOPLE-T005, HIPHOPLE-T015<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P04](04-evidence.md#page-hiphople-p04) · 이전 직접 기록(재판독 제한)<br>공백 G08-2218, G08-2219, G08-2220, G08-2221 |
| HIPHOPLE-P05 | 쓰기 · 페이지 | https://hiphople.com/index.php?mid=market&act=dispBoardWrite | S08 · L10 / D: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기 권한; 기타 준비 미확인 / 등록물=신규 시연 글 작성 / 기타=직접 진입 초기 분류 없음·가격 칸 표시<br>S14 · R05 HIPHOPLE-P05: 로그인=로그인 / 계정=기존 계정 / 준비=쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=A 레슨 목록에서 신규 작성 / B 직접 진입 시 이전 자동 저장본 | 미확인 / not_established | 목록에서 진입 시 초기 레슨 분류 vs 직접 쓰기 초기 분류 없음. 직접 진입 URL은 영상에서 확인. 레슨 목록에서 진입할 때의 전체 주소는 미확인.<br>직접 글쓰기 초기 분류 없음·가격 칸·공개 표시 직접 확인; R05 레슨 탭 진입은 초기 레슨 분류, 자동저장 여부 별도 | 진입: HIPHOPLE-T005, HIPHOPLE-T007, HIPHOPLE-T012<br>출발: HIPHOPLE-T006, HIPHOPLE-T008, HIPHOPLE-T010, HIPHOPLE-T012, HIPHOPLE-T013, HIPHOPLE-T014<br>폼: 일부 필드 정의 | [HIPHOPLE-P05](04-evidence.md#page-hiphople-p05) · 이전 직접 기록(재판독 제한)<br>공백 G08-2222, G08-2223, G08-2224, G08-2225, G08-2226 |
| HIPHOPLE-P05.1 | 자동 저장 복구 확인 · 브라우저 확인창 | 부모 HIPHOPLE-P05 · P05 자동저장 복구 확인창 | S08 · L5AUTO / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=인증·준비 미확인 / 등록물=이전 자동 저장본 있음(보고) / 기타=복구 확인창; 실제 복원 미확인<br>S14 · R05 HIPHOPLE-P05.1: 로그인=로그인 / 계정=기존 계정 / 준비=쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=A 레슨 목록에서 신규 작성 / B 직접 진입 시 이전 자동 저장본 | 미확인 / not_established | 복구 확인창과 실제 복구 성공 별개.<br>기존 자동 저장본 있을 때 복구 확인창 보고; 자동 저장 알림 별도 관측 기록; 복구/취소 실제 실행·복원 결과 미확인, 알림과 복구창 구분 | 진입: HIPHOPLE-T006<br>출발: HIPHOPLE-T007<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P05.1](04-evidence.md#page-hiphople-p05-1) · 일부 확인<br>공백 G08-2227, G08-2228, G08-2229, G08-2230, G08-2231 |
| HIPHOPLE-P05.2 | 분류·가격 표시 · 영역 | 부모 HIPHOPLE-P05 · P05 분류·가격 표시 | S08 · L10 / D: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기 권한; 기타 준비 미확인 / 등록물=신규 시연 글 작성 / 기타=직접 진입 초기 분류 없음·가격 칸 표시<br>S14 · R05 HIPHOPLE-P05.2: 로그인=로그인 / 계정=기존 계정 / 준비=목록·쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=레슨 목록/작성 폼 관측. 본인 게시 완료 미확인 | 미확인 / not_established | 직접 진입 분류 없음에도 가격 칸 표시; 레슨 선택 후 가격 칸 유지 기록; 레슨 목록 진입 L5와 분리; 가격 서버 검증 미확인 | 진입: HIPHOPLE-T010, HIPHOPLE-T011<br>출발: HIPHOPLE-T011<br>폼: 일부 필드 정의 | [HIPHOPLE-P05.2](04-evidence.md#page-hiphople-p05-2) · 이전 직접 기록(재판독 제한)<br>공백 G08-2232, G08-2233, G08-2234, G08-2235 |
| HIPHOPLE-P06 | 게시글 상세 · 페이지 | https://hiphople.com/market/{글번호} | S08 · L10POST / T: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기/삭제 접근 기록; 준비 미확인 / 등록물=신규 시연 공개 글/삭제 대상(보고) / 기타=레슨 분류; 별도 삭제 확인<br>S14 · R05 HIPHOPLE-P06: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 등록 후 제목·가격 표시 → 레슨 목록 기록; 개별 글 수정 경로 미확인 | 진입: HIPHOPLE-T014, HIPHOPLE-T015, HIPHOPLE-T018, HIPHOPLE-T023<br>출발: HIPHOPLE-T016, HIPHOPLE-T019, HIPHOPLE-T021<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P06](04-evidence.md#page-hiphople-p06) · 이전 직접 기록(재판독 제한)<br>공백 G08-2236, G08-2237, G08-2238, G08-2239 |
| HIPHOPLE-P07 | 수정 화면 · 페이지 | https://hiphople.com/index.php?search_target=nick_name&search_keyword={작성자검색값}&mid=market&document_srl={글번호}&act=dispBoardWrite | 기존 로그인 회원의 본인 글 · 2026-12-15 표본 | 직접 화면 관측 / 한 계정 | 거래·장터 ‘내가 쓴 글’ 검색 결과에서 본인 레슨 글을 열고 수정 선택. 상세 경로의 글 번호와 수정 URL의 document_srl 일치 확인. 기존값 표시와 등록·저장 제어를 확인했다. | 진입: HIPHOPLE-T019<br>출발: HIPHOPLE-T020<br>폼: 일부 확인 | [HIPHOPLE-P07](04-evidence.md#page-hiphople-p07) · 직접 화면 관측<br>공백 G08-2240, G08-2241, G08-2242, G08-2243 |
| HIPHOPLE-P08 | 삭제 확인 · 별도 확인 화면 | 부모 HIPHOPLE-P06 · P06 삭제 버튼→별도 확인 화면 | S08 · L10POST / T: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기/삭제 접근 기록; 준비 미확인 / 등록물=신규 시연 공개 글/삭제 대상(보고) / 기타=레슨 분류; 별도 삭제 확인<br>S14 · R05 HIPHOPLE-P08: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 글 상세 → 삭제 → 별도 삭제 확인 화면 기록; 취소 동작 및 결과 재조회 STEP03 | 진입: HIPHOPLE-T021<br>출발: HIPHOPLE-T022, HIPHOPLE-T023<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P08](04-evidence.md#page-hiphople-p08) · 직접 근거(일부 속성) · [RAW-015](../SOURCE_INDEX.md#source-raw-015)<br>공백 G08-2244, G08-2245, G08-2246, G08-2247 |
| HIPHOPLE-P09 | 회원 정보 · 페이지 | 부모 HIPHOPLE-P01 · P01 회원 정보 화면 확보; 홈에서 진입 경로 미확인 | S08 · L10 / T: 로그인=로그인(L10) / 계정=기존 일반 회원 Lv.1(L10) / 준비=글쓰기 권한; 기타 준비 미확인 / 등록물=이전 작성 글 표시; 시연 글은 별도 관측 / 기타=직접 진입 초기 분류 없음·가격 칸 표시<br>S14 · R05 HIPHOPLE-P09: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | STEP05 기존 회원 Lv.1과 이전 작성 글 표시. 홈→회원정보 진입 및 별도 주소 미확인.<br>녹화 중 별도 탭 회원 정보 확인 기록; 일반 회원 Lv.1 보고; 가입 일시·준비 요구 미확인 | 진입: HIPHOPLE-T002<br>출발: HIPHOPLE-T017<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P09](04-evidence.md#page-hiphople-p09) · 일부 확인<br>공백 G08-2248, G08-2249, G08-2250, G08-2251, G08-2252 |
| HIPHOPLE-P10 | 작성 글 · 페이지 | 부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인 | S08 · L10POST / T: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기/삭제 접근 기록; 준비 미확인 / 등록물=신규 시연 공개 글/삭제 대상(보고) / 기타=레슨 분류; 별도 삭제 확인<br>S14 · R05 HIPHOPLE-P10: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 삭제 후 작성 글 목록 확인 기록; 실제 목록 조회·동일 글 부재 STEP03 | 진입: HIPHOPLE-T017, HIPHOPLE-T024<br>출발: HIPHOPLE-T018<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P10](04-evidence.md#page-hiphople-p10) · 이전 직접 기록(재판독 제한)<br>공백 G08-2253, G08-2254, G08-2255, G08-2256 |
| HIPHOPLE-P11 | 글 부재 안내 화면 후보 · 화면 후보 | 부모 HIPHOPLE-P06 · P06 동일 글 주소 및 P04 목록 재조회 | S08 · L10POST / T: 로그인=로그인(보고) / 계정=일반 회원 Lv.1(보고); 신규 여부 미확인 / 준비=글쓰기/삭제 접근 기록; 준비 미확인 / 등록물=신규 시연 공개 글/삭제 대상(보고) / 기타=레슨 분류; 별도 삭제 확인<br>S14 · R05 HIPHOPLE-P11: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 대상 없음 알림 뒤 목록 이동 기록(별도 404 아님); 이전 사전 검토에서 결과 캡처는 목록; 알림·대상 ID 대조 필요 | 진입: HIPHOPLE-T022<br>출발: HIPHOPLE-T024, HIPHOPLE-T025<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [HIPHOPLE-P11](04-evidence.md#page-hiphople-p11) · 일부 확인<br>공백 G08-2257, G08-2258, G08-2259, G08-2260 |
| HIPHOPLE-P05.3 | 편집기 자동 저장 안내 · 추가 후보 [추가 후보] | P05 → 편집기 자동 저장 안내 / 부모 후보 HIPHOPLE-P05 | S14 · 로그인=로그인 / 계정=기존 계정 / 준비=쓰기 접근 가능. 추가 준비 요건 미확인 / 등록물=A 레슨 목록에서 신규 작성 / B 직접 진입 시 이전 자동 저장본 | 미확인 / 미확인 | 안내 표시; 실제 자동저장 응답·복구·수동 저장 미확인 | 진입: HIPHOPLE-T008<br>출발: HIPHOPLE-T009<br>폼: 폼 존재/규격 미확인 | [HIPHOPLE-P05.3](04-evidence.md#page-candidate-hiphople-p05-3) · 일부 확인<br>공백 G08-2261, G08-2262 |

## 2. 공통 동작 정의

기존 동작 ID는 유지한다. 필드 참조는 관련 정의이며 모두 실제 입력/전송되었다는 뜻이 아니다. 행위자·버튼의 정확 selector/좌표가 원본에서 확인되지 않은 경우 새로 추정하지 않는다.

| 동작 ID | 소속 화면 | 목적 | 동작 대상·행동 | 관측/후보 상태 | 조건 | 관련 입력 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-A001 | HIPHOPLE-P01 | 공통/R | 거래·장터 진입 | 후보 | 상단 거래·장터 메뉴 표시 기록 | 기록 없음 | [HIPHOPLE-A001](04-evidence.md#action-hiphople-a001) · 일부 확인<br>공백 G08-2302, G08-2303 |
| HIPHOPLE-A002 | HIPHOPLE-P01 | 공통/R | 회원 정보 열기 | 후보 | L10 별도 탭 회원 정보 화면 | 기록 없음 | [HIPHOPLE-A002](04-evidence.md#action-hiphople-a002) · 일부 확인<br>공백 G08-2306, G08-2307 |
| HIPHOPLE-A003 | HIPHOPLE-P02 | 공통 | 로그인·원래 작성 복귀 | 미확인 | 비로그인/만료 미관측 | 기록 없음 | [HIPHOPLE-A003](04-evidence.md#action-hiphople-a003) · 미확보<br>공백 G08-2310, G08-2311 |
| HIPHOPLE-A004 | HIPHOPLE-P03 | R | 레슨 탭 선택 | 기존 관측·보고 | R05 로그인 장터 | 기록 없음 | [HIPHOPLE-A004](04-evidence.md#action-hiphople-a004) · 간접 근거<br>공백 G08-2314, G08-2315 |
| HIPHOPLE-A005 | HIPHOPLE-P04 | C | 쓰기 | 기존 관측·보고 | R05 레슨 목록 시작 | 기록 없음 | [HIPHOPLE-A005](04-evidence.md#action-hiphople-a005) · 간접 근거<br>공백 G08-2318, G08-2319 |
| HIPHOPLE-A006 | HIPHOPLE-P05 | C | 쓰기 화면 직접 진입 시 복구 확인창 표시 | 기존 관측·보고 | L5AUTO 직접 진입, 이전 자동 저장본 존재 | 기록 없음 | [HIPHOPLE-A006](04-evidence.md#action-hiphople-a006) · 간접 근거<br>공백 G08-2322, G08-2323 |
| HIPHOPLE-A007 | HIPHOPLE-P05.1 | C | 확인 또는 취소 | 후보 | 복구창 선택지 | 기록 없음 | [HIPHOPLE-A007](04-evidence.md#action-hiphople-a007) · 일부 확인<br>공백 G08-2326, G08-2327 |
| HIPHOPLE-A008 | HIPHOPLE-P05 | C | 자동 저장 안내 확인 | 기존 관측·보고 | R05 작성 화면 | 기록 없음 | [HIPHOPLE-A008](04-evidence.md#action-hiphople-a008) · 간접 근거<br>공백 G08-2330, G08-2331 |
| HIPHOPLE-A009 | HIPHOPLE-P05.3 | C | 자동 저장 완료/불러오기 확인 | 미확인 | 안내만 | 기록 없음 | [HIPHOPLE-A009](04-evidence.md#action-hiphople-a009) · 미확보<br>공백 G08-2334, G08-2335 |
| HIPHOPLE-A010 | HIPHOPLE-P05 | C | 분류·가격 영역 확인 | 이전 화면 (인과 별도) | L10 직접 분류 없음; R05 레슨 목록 진입 별도 | 기록 없음 | [HIPHOPLE-A010](04-evidence.md#action-hiphople-a010) · 이전 직접 기록(재판독 제한)<br>공백 G08-2338, G08-2339 |
| HIPHOPLE-A011 | HIPHOPLE-P05.2 | C | 레슨 분류 선택·가격 문자열 입력 | 기존 관측·보고 | R05 작성 중 | HIPHOPLE-P05.2-F01, HIPHOPLE-P05.2-F02 | [HIPHOPLE-A011](04-evidence.md#action-hiphople-a011) · 간접 근거<br>공백 G08-2342, G08-2343 |
| HIPHOPLE-A012 | HIPHOPLE-P05 | C | 제목·본문·파일·태그·공개 설정 입력 | 기존 관측·보고 | L10/R05 작성 폼 별도 | HIPHOPLE-P05-F01, HIPHOPLE-P05-F02, HIPHOPLE-P05-F03, HIPHOPLE-P05-F04, HIPHOPLE-P05-F05, HIPHOPLE-P05-F06, HIPHOPLE-P05-F07 | [HIPHOPLE-A012](04-evidence.md#action-hiphople-a012) · 간접 근거<br>공백 G08-2346, G08-2347 |
| HIPHOPLE-A013 | HIPHOPLE-P05 | C | 임시 저장/불러오기 | 미확인 | 수동 저장/불러오기 도구 | 기록 없음 | [HIPHOPLE-A013](04-evidence.md#action-hiphople-a013) · 미확보<br>공백 G08-2350, G08-2351 |
| HIPHOPLE-A014 | HIPHOPLE-P05 | C | 등록 | 기존 관측·보고 | L10 직접 쓰기 및 레슨 선택 | HIPHOPLE-P05-F01, HIPHOPLE-P05-F02, HIPHOPLE-P05-F03, HIPHOPLE-P05-F04, HIPHOPLE-P05-F05, HIPHOPLE-P05-F06, HIPHOPLE-P05-F07, HIPHOPLE-P05.2-F01, HIPHOPLE-P05.2-F02 | [HIPHOPLE-A014](04-evidence.md#action-hiphople-a014) · 간접 근거<br>공백 G08-2354, G08-2355 |
| HIPHOPLE-A015 | HIPHOPLE-P04 | R | 레슨 목록에서 대상 글 열기 | 기존 관측·보고 | L10POST | 기록 없음 | [HIPHOPLE-A015](04-evidence.md#action-hiphople-a015) · 간접 근거<br>공백 G08-2358, G08-2359 |
| HIPHOPLE-A016 | HIPHOPLE-P06 | R | 레슨 목록 확인 | 이전 화면 (인과 별도) | L10POST | 기록 없음 | [HIPHOPLE-A016](04-evidence.md#action-hiphople-a016) · 이전 직접 기록(재판독 제한)<br>공백 G08-2362, G08-2363 |
| HIPHOPLE-A017 | HIPHOPLE-P09 | R | 작성 글 조회 | 기존 관측·보고 | L10 회원 정보 별도 탭 | 기록 없음 | [HIPHOPLE-A017](04-evidence.md#action-hiphople-a017) · 간접 근거<br>공백 G08-2366, G08-2367 |
| HIPHOPLE-A018 | HIPHOPLE-P10 | R | 대상 글 선택 | 후보 | 작성 글 목록 | 기록 없음 | [HIPHOPLE-A018](04-evidence.md#action-hiphople-a018) · 일부 확인<br>공백 G08-2370, G08-2371 |
| HIPHOPLE-A019 | HIPHOPLE-P06 | U | 수정 클릭 | 직접 브라우저 관측 | 기존 로그인 세션의 본인 글. 수정 클릭 전후 같은 글 ID와 기존값 표시 확인 | 기록 없음 | [HIPHOPLE-A019](04-evidence.md#action-hiphople-a019) · 직접 브라우저 관측<br>공백 G08-2374, G08-2375 |
| HIPHOPLE-A020 | HIPHOPLE-P07 | U | 변경 입력·저장 | 저장 미실행 | 본인 글의 수정 폼 초기값과 저장 제어 관측. 실제 변경·저장·재조회 미확인 | 기록 없음 | [HIPHOPLE-A020](04-evidence.md#action-hiphople-a020) · 미확보<br>공백 G08-2378, G08-2379 |
| HIPHOPLE-A021 | HIPHOPLE-P06 | D | 삭제 선택 | 이전 화면 (인과 별도) | L10POST 본인 글 | 기록 없음 | [HIPHOPLE-A021](04-evidence.md#action-hiphople-a021) · 직접 근거(일부 속성) · [RAW-015](../SOURCE_INDEX.md#source-raw-015)<br>공백 G08-2382, G08-2383 |
| HIPHOPLE-A022 | HIPHOPLE-P08 | D | 삭제 확인 후 기존 상세 주소의 부재 알림 확인 | R04 영상 직접 관측 | L10POST | 기록 없음 | [HIPHOPLE-A022](04-evidence.md#action-hiphople-a022) · 간접 근거<br>공백 G08-2386, G08-2387 |
| HIPHOPLE-A023 | HIPHOPLE-P08 | D | 취소 | 후보 | 취소 제어 표시 | 기록 없음 | [HIPHOPLE-A023](04-evidence.md#action-hiphople-a023) · 일부 확인<br>공백 G08-2390, G08-2391 |
| HIPHOPLE-A024 | HIPHOPLE-P11 | D/R | 작성 글 첫 페이지 확인 | 이전 화면 (인과 별도) | L10POST 삭제 후 | 기록 없음 | [HIPHOPLE-A024](04-evidence.md#action-hiphople-a024) · 이전 직접 기록(재판독 제한)<br>공백 G08-2394, G08-2395 |
| HIPHOPLE-A025 | HIPHOPLE-P11 | D/R | 레슨 목록 표시 범위 대조 | R04 영상과 레슨 목록 화면 확인 | 목록 ID 대응·전체 페이지 미확인 | 기록 없음 | [HIPHOPLE-A025](04-evidence.md#action-hiphople-a025) · 일부 확인<br>공백 G08-2398, G08-2399 |

## 3. 목적별 전이 정의

같은 전이가 여러 목적에 적용되는 경우 목적별 행을 분리하되 ID는 동일하게 참조한다. 업무의 목표 대상은 CRUD 요약의 대상이며, 해당 전이의 실제 대상 상태는 사례 조건에 한정된다. 사용자/플랫폼 행위자 표기는 기존 행동 문구로 명시되는 범위만 기록하며 자동 전이의 원인은 별도 미확인일 수 있다.

### 공통 — 로그인·공통 준비

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-T001 | HIPHOPLE-A001 | HIPHOPLE-P01 | 상단 거래·장터 메뉴 표시 기록 | 거래·장터 진입 | HIPHOPLE-P03 · page_or_subscreen · 부모 HIPHOPLE-P01 · P01 거래·장터 메뉴 및 레슨 탭 영상; 홈 출발 실제 전이 별도 | 장터 화면 후보 | 후보 / 일부 확인 | 대표 홈 시작 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T001](04-evidence.md#transition-hiphople-t001) · 일부 확인<br>공백 G08-2300, G08-2301 |
| HIPHOPLE-T002 | HIPHOPLE-A002 | HIPHOPLE-P01 | L10 별도 탭 회원 정보 화면 | 회원 정보 열기 | HIPHOPLE-P09 · page_or_subscreen · 부모 HIPHOPLE-P01 · P01 회원 정보 화면 확보; 홈에서 진입 경로 미확인 | 회원 정보 후보 | 후보 / 일부 확인 | 홈에서 실제 진입 경로 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T002](04-evidence.md#transition-hiphople-t002) · 일부 확인<br>공백 G08-2304, G08-2305 |
| HIPHOPLE-T003 | HIPHOPLE-A003 | HIPHOPLE-P02 | 비로그인/만료 미관측 | 로그인·원래 작성 복귀 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 인증/복귀 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T003](04-evidence.md#transition-hiphople-t003) · 미확보<br>공백 G08-2308, G08-2309 |

### C — 장터 레슨 게시글 신규 등록

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-T005 | HIPHOPLE-A005 | HIPHOPLE-P04 | R05 레슨 목록 시작 | 쓰기 | HIPHOPLE-P05 · page_or_subscreen · https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 초기 분류 레슨인 작성 폼 | 기존 관측·보고 / 간접 근거 | 직접 진입과 구별 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T005](04-evidence.md#transition-hiphople-t005) · 간접 근거<br>공백 G08-2316, G08-2317 |
| HIPHOPLE-T006 | HIPHOPLE-A006 | HIPHOPLE-P05 | L5AUTO 직접 진입, 이전 자동 저장본 존재 | 쓰기 화면 직접 진입 시 복구 확인창 표시 | HIPHOPLE-P05.1 · page_or_subscreen · 부모 HIPHOPLE-P05 · P05 자동저장 복구 확인창 | 복구 여부 안내 | 기존 관측·보고 / 간접 근거 | 실제 자동 저장 성공/복구 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T006](04-evidence.md#transition-hiphople-t006) · 간접 근거<br>공백 G08-2320, G08-2321 |
| HIPHOPLE-T007 | HIPHOPLE-A007 | HIPHOPLE-P05.1 | 복구창 선택지 | 확인 또는 취소 | HIPHOPLE-P05 · page_or_subscreen · https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 복구/미복구 후보 | 후보 / 일부 확인 | 두 분기 실제 결과 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T007](04-evidence.md#transition-hiphople-t007) · 일부 확인<br>공백 G08-2324, G08-2325 |
| HIPHOPLE-T008 | HIPHOPLE-A008 | HIPHOPLE-P05 | R05 작성 화면 | 자동 저장 안내 확인 | HIPHOPLE-P05.3 · page_or_subscreen · P05 → 편집기 자동 저장 안내 / 부모 후보 HIPHOPLE-P05 | 안내·숨은 상태 필드 표시(추가 후보) | 기존 관측·보고 / 간접 근거 | 실제 저장 응답 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T008](04-evidence.md#transition-hiphople-t008) · 간접 근거<br>공백 G08-2328, G08-2329 |
| HIPHOPLE-T009 | HIPHOPLE-A009 | HIPHOPLE-P05.3 | 안내만 | 자동 저장 완료/불러오기 확인 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 안내를 실제 저장 성공으로 간주 금지 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T009](04-evidence.md#transition-hiphople-t009) · 미확보<br>공백 G08-2332, G08-2333 |
| HIPHOPLE-T010 | HIPHOPLE-A010 | HIPHOPLE-P05 | L10 직접 분류 없음; R05 레슨 목록 진입 별도 | 분류·가격 영역 확인 | HIPHOPLE-P05.2 · page_or_subscreen · 부모 HIPHOPLE-P05 · P05 분류·가격 표시 | 진입에 따라 분류 없음/레슨; 가격 칸 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 서버 필수·분류별 가격 규칙 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T010](04-evidence.md#transition-hiphople-t010) · 이전 직접 기록(재판독 제한)<br>공백 G08-2336, G08-2337 |
| HIPHOPLE-T011 | HIPHOPLE-A011 | HIPHOPLE-P05.2 | R05 작성 중 | 레슨 분류 선택·가격 문자열 입력 | HIPHOPLE-P05.2 · same_page_state · 부모 HIPHOPLE-P05 · P05 분류·가격 표시 | 문자·숫자·쉼표 입력 표시 | 기존 관측·보고 / 간접 근거 | 실제 서버 수락/공란 의미 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T011](04-evidence.md#transition-hiphople-t011) · 간접 근거<br>공백 G08-2340, G08-2341 |
| HIPHOPLE-T012 | HIPHOPLE-A012 | HIPHOPLE-P05 | L10/R05 작성 폼 별도 | 제목·본문·파일·태그·공개 설정 입력 | HIPHOPLE-P05 · same_page_state · https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 입력값 표시; JS 검사 보고 | 기존 관측·보고 / 간접 근거 | 첨부 즉시 업로드 영향·실제 허용 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T012](04-evidence.md#transition-hiphople-t012) · 간접 근거<br>공백 G08-2344, G08-2345 |
| HIPHOPLE-T013 | HIPHOPLE-A013 | HIPHOPLE-P05 | 수동 저장/불러오기 도구 | 임시 저장/불러오기 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 자동 저장과 수동 실행 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T013](04-evidence.md#transition-hiphople-t013) · 미확보<br>공백 G08-2348, G08-2349 |
| HIPHOPLE-T014 | HIPHOPLE-A014 | HIPHOPLE-P05 | R04 직접 쓰기; 레슨 선택 및 제목·가격·본문 입력 | 등록 | HIPHOPLE-P06 · page_or_subscreen · https://hiphople.com/market/33839079 | 같은 주소의 상세에 제목·가격 문자열 표시 | 직접 영상 관측 / POST 원문 없음 | 같은 ID 생성 시점과 실제 쓰기 응답·목록 행 연결은 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPLE-T014](04-evidence.md#transition-hiphople-t014) · 직접 영상 관측<br>공백 G08-2352, G08-2353 |

### R — 레슨 목록·게시글 상세·작성 글

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-T001 | HIPHOPLE-A001 | HIPHOPLE-P01 | 상단 거래·장터 메뉴 표시 기록 | 거래·장터 진입 | HIPHOPLE-P03 · page_or_subscreen · 부모 HIPHOPLE-P01 · P01 거래·장터 메뉴 및 레슨 탭 영상; 홈 출발 실제 전이 별도 | 장터 화면 후보 | 후보 / 일부 확인 | 대표 홈 시작 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T001](04-evidence.md#transition-hiphople-t001) · 일부 확인<br>공백 G08-2300, G08-2301 |
| HIPHOPLE-T002 | HIPHOPLE-A002 | HIPHOPLE-P01 | L10 별도 탭 회원 정보 화면 | 회원 정보 열기 | HIPHOPLE-P09 · page_or_subscreen · 부모 HIPHOPLE-P01 · P01 회원 정보 화면 확보; 홈에서 진입 경로 미확인 | 회원 정보 후보 | 후보 / 일부 확인 | 홈에서 실제 진입 경로 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T002](04-evidence.md#transition-hiphople-t002) · 일부 확인<br>공백 G08-2304, G08-2305 |
| HIPHOPLE-T004 | HIPHOPLE-A004 | HIPHOPLE-P03 | R05 로그인 장터 | 레슨 탭 선택 | HIPHOPLE-P04 · page_or_subscreen · https://hiphople.com/market/category/27718911 | 레슨 목록 표시 | 기존 관측·보고 / 간접 근거 | 출발 URL 독립 여부 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T004](04-evidence.md#transition-hiphople-t004) · 간접 근거<br>공백 G08-2312, G08-2313 |
| HIPHOPLE-T015 | HIPHOPLE-A015 | HIPHOPLE-P04 | L10POST | 레슨 목록에서 대상 글 열기 | HIPHOPLE-P06 · page_or_subscreen · https://hiphople.com/market/{글번호} | 상세 제목·가격 표시 | 기존 관측·보고 / 간접 근거 | 비로그인 및 목록 필터 조건 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T015](04-evidence.md#transition-hiphople-t015) · 간접 근거<br>공백 G08-2356, G08-2357 |
| HIPHOPLE-T016 | HIPHOPLE-A016 | HIPHOPLE-P06 | L10POST | 레슨 목록 확인 | HIPHOPLE-P04 · page_or_subscreen · https://hiphople.com/market/category/27718911 | 같은 제목·가격 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 동일 ID 및 연속 전이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T016](04-evidence.md#transition-hiphople-t016) · 이전 직접 기록(재판독 제한)<br>공백 G08-2360, G08-2361 |
| HIPHOPLE-T017 | HIPHOPLE-A017 | HIPHOPLE-P09 | L10 회원 정보 별도 탭 | 작성 글 조회 | HIPHOPLE-P10 · page_or_subscreen · 부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인 | 작성 글 목록 보고 | 기존 관측·보고 / 간접 근거 | 정확 URL·페이지네이션 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T017](04-evidence.md#transition-hiphople-t017) · 간접 근거<br>공백 G08-2364, G08-2365 |
| HIPHOPLE-T018 | HIPHOPLE-A018 | HIPHOPLE-P10 | 작성 글 목록 | 대상 글 선택 | HIPHOPLE-P06 · page_or_subscreen · https://hiphople.com/market/{글번호} | 상세 후보 | 후보 / 일부 확인 | 실제 선택·대상 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T018](04-evidence.md#transition-hiphople-t018) · 일부 확인<br>공백 G08-2368, G08-2369 |
| HIPHOPLE-T024 | HIPHOPLE-A024 | HIPHOPLE-P11 | L10POST 삭제 후 | 작성 글 첫 페이지 확인 | HIPHOPLE-P10 · page_or_subscreen · 부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인 | 시연 글 부재 화면 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 전체 목록/페이지네이션 및 ID 대조 미완 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T024](04-evidence.md#transition-hiphople-t024) · 이전 직접 기록(재판독 제한)<br>공백 G08-2392, G08-2393 |
| HIPHOPLE-T025 | HIPHOPLE-A025 | HIPHOPLE-P11 | R04 영상에서 삭제 후 레슨 탭 목록 화면 표시. L04 정지 화면은 전체 장터 사례. | 레슨 목록 표시 범위 대조 | HIPHOPLE-P04 · page_or_subscreen · https://hiphople.com/market/category/27718911 | 보이는 레슨 목록 범위에서 시연 제목 미표시 | 직접 화면 관측 / 목록 ID 대응 미확인 | 동일 ID 링크와 전체 페이지 부재 및 정확한 목록 도달 동작 미확인 | [HIPHOPLE-T025](04-evidence.md#transition-hiphople-t025) · 일부 확인<br>공백 G08-2396, G08-2397 |

### U — 기존 레슨 게시글 수정

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-T019 | HIPHOPLE-A019 | HIPHOPLE-P06 | 기존 로그인 회원의 본인 글 상세 · 2026-12-15 별도 표본 | 수정 링크 클릭 | HIPHOPLE-P07 · URL 변경 · https://hiphople.com/index.php?search_target=nick_name&search_keyword={작성자검색값}&mid=market&document_srl={글번호}&act=dispBoardWrite | 거래·장터 ‘내가 쓴 글’ 검색 결과에서 본인 레슨 글을 열고 수정 선택. 상세 경로의 글 번호와 수정 URL의 document_srl 일치 확인. | 직접 브라우저 관측 | 다른 계정·권한 분기와 수정 저장 결과는 미확인 | [HIPHOPLE-T019](04-evidence.md#transition-hiphople-t019) · 직접 브라우저 관측<br>공백 G08-2372, G08-2373 |
| HIPHOPLE-T020 | HIPHOPLE-A020 | HIPHOPLE-P07 | 2026-12-15 본인 수정 폼 열람 완료. 저장 미실행 | 변경 입력·저장 | 도착 미확인 · unresolved · 미확인 | 수정 폼 초기값 확인. 실제 저장과 같은 ID 변경값 재조회 미확인 | 미확인 / 미확보 | 동일 ID 변경 반영 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T020](04-evidence.md#transition-hiphople-t020) · 미확보<br>공백 G08-2376, G08-2377 |

### D — 본인 레슨 게시글 삭제

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-T021 | HIPHOPLE-A021 | HIPHOPLE-P06 | R04 본인 상세 `https://hiphople.com/market/33839079`; `삭제` 제어 표시 | 삭제 선택 | HIPHOPLE-P08 · page_or_subscreen · 같은 상세에서 별도 확인 화면 표시 | 확인 화면에 동일 글 제목·가격 및 삭제/취소 제어 표시 | 직접 영상·스크린샷 관측 | 서버 요청·삭제 결과는 확인창 표시만으로 확정하지 않음 — 기존 관측의 범위 및 원본 제약 | [HIPHOPLE-T021](04-evidence.md#transition-hiphople-t021) · 직접 근거(일부 속성) · [RAW-015](../SOURCE_INDEX.md#source-raw-015)<br>공백 G08-2380, G08-2381 |
| HIPHOPLE-T022 | HIPHOPLE-A022 | HIPHOPLE-P08 | R04 시연 대상 URL ID `33839079`; 삭제 확인 후 화면 진행 | 삭제 확인 뒤 기존 상세 주소 상태 확인 | HIPHOPLE-P11 · 부재 알림 · https://hiphople.com/market/33839079 | 기존 상세 ID 33839079에서 대상 없음 알림 표시. 레슨 목록 화면 확인은 T025에 기록. | R04 영상 직접 관측 / UI 알림 | 알림의 정확한 의미·영구 삭제·HTTP·전체 목록 및 ID 대조 미확인 — 기존 관측의 범위 및 원본 제약 | [HIPHOPLE-T022](04-evidence.md#transition-hiphople-t022) · 직접 영상 관측<br>공백 G08-2384, G08-2385 |
| HIPHOPLE-T023 | HIPHOPLE-A023 | HIPHOPLE-P08 | 취소 제어 표시 | 취소 | HIPHOPLE-P06 · page_or_subscreen · https://hiphople.com/market/{글번호} | 상세 유지 후보 | 후보 / 일부 확인 | 실제 취소 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T023](04-evidence.md#transition-hiphople-t023) · 일부 확인<br>공백 G08-2388, G08-2389 |
| HIPHOPLE-T024 | HIPHOPLE-A024 | HIPHOPLE-P11 | L10POST 삭제 후 | 작성 글 첫 페이지 확인 | HIPHOPLE-P10 · page_or_subscreen · 부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인 | 시연 글 부재 화면 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 전체 목록/페이지네이션 및 ID 대조 미완 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [HIPHOPLE-T024](04-evidence.md#transition-hiphople-t024) · 이전 직접 기록(재판독 제한)<br>공백 G08-2392, G08-2393 |
| HIPHOPLE-T025 | HIPHOPLE-A025 | HIPHOPLE-P11 | R04 영상에서 삭제 후 레슨 탭 목록 화면 표시. L04 정지 화면은 전체 장터 사례. | 레슨 목록 표시 범위 대조 | HIPHOPLE-P04 · page_or_subscreen · https://hiphople.com/market/category/27718911 | 보이는 레슨 목록 범위에서 시연 제목 미표시 | 직접 화면 관측 / 목록 ID 대응 미확인 | 동일 ID 링크와 전체 페이지 부재 및 정확한 목록 도달 동작 미확인 | [HIPHOPLE-T025](04-evidence.md#transition-hiphople-t025) · 일부 확인<br>공백 G08-2396, G08-2397 |


### 조건별 출발·도착과 결과 판정 보완

- **등록과 계정 준비** — R04 기존 회원의 신규 쓰기 주소는 `https://hiphople.com/index.php?mid=market&act=dispBoardWrite`이고, 레슨 선택 후 상세 `https://hiphople.com/market/33839079`가 표시됐다. R05의 레슨 목록 진입 사례는 분류가 미리 선택됐다. 가입 안내의 6일째 접근과 장터 2일 정정은 별도의 조건이며 서버 집행은 미확인이다. [교차 근거](04-evidence.md#보완-요청-재검토)
- **복구 분기** — 이전 자동저장본이 있던 L5AUTO 사례에서 쓰기 화면에 복구 확인창이 표시됐다고 기록됐다. 확인은 기존 초안 값 복원, 취소는 이어쓰지 않은 폼 상태를 각각 비교해야 한다. 두 선택의 결과 URL·값·초안 지속성은 확인되지 않았다. [복구 결과 규칙](04-evidence.md#result-hiphople-c-res03)


### 조건별 출발·도착과 결과 판정 보완

- **등록과 계정 준비** — R04 기존 회원의 신규 쓰기 주소는 `https://hiphople.com/index.php?mid=market&act=dispBoardWrite`이고, 레슨 선택 후 상세 `https://hiphople.com/market/33839079`가 표시됐다. R05의 레슨 목록 진입 사례는 분류가 미리 선택됐다. 가입 안내의 6일째 접근과 장터 2일 정정은 별도의 조건이며 서버 집행은 미확인이다. [교차 근거](04-evidence.md#보완-요청-재검토)
- **복구 분기** — 이전 자동저장본이 있던 L5AUTO 사례에서 쓰기 화면에 복구 확인창이 표시됐다고 기록됐다. 확인은 기존 초안 값 복원, 취소는 이어쓰지 않은 폼 상태를 각각 비교해야 한다. 두 선택의 결과 URL·값·초안 지속성은 확인되지 않았다. [복구 결과 규칙](04-evidence.md#result-hiphople-c-res03)

## 4. CRUD 대상·결과 확인 기준

완료 판단 조건(제안)과 기존 관측 결과는 별개다. 신규 저장, 심사 접수, 공개, 수정, 삭제·취소·중지는 서로 다른 효과로 구분한다.

### HIPHOPLE-C — 장터 레슨 게시글 신규 등록

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 장터 레슨 게시글 신규 등록 / L10/L10POST 기존 회원 Lv.1(보고); L5AUTO 별도 |
| 기존 관측 행동 | 레슨 분류→제목·가격·본문→등록→상세/레슨 목록 보고 |
| 실제 기존 관측 결과 | L01 레슨 상세 및 회당/월 가격 문자열, L02 레슨 탭 동일 제목·가격 |
| 동일 대상 한계 | 제목과 가격 문자열 일치, 문서 ID 연속 미확인 |
| 요청/응답 범위 | R05 HTML GET·procBoardInsertDocument/자동 저장 정적 구조 보고; 실제 POST/응답 원문 없음 |
| 관련 페이지 | HIPHOPLE-P04, HIPHOPLE-P05, HIPHOPLE-P05.1, HIPHOPLE-P05.2, HIPHOPLE-P05.3, HIPHOPLE-P06 |
| 관련 전이 | HIPHOPLE-T005, HIPHOPLE-T006, HIPHOPLE-T007, HIPHOPLE-T008, HIPHOPLE-T009, HIPHOPLE-T010, HIPHOPLE-T011, HIPHOPLE-T012, HIPHOPLE-T013, HIPHOPLE-T014 |
| 관련 필드 | HIPHOPLE-P05-F01, HIPHOPLE-P05-F02, HIPHOPLE-P05-F03, HIPHOPLE-P05-F04, HIPHOPLE-P05-F05, HIPHOPLE-P05-F06, HIPHOPLE-P05-F07, HIPHOPLE-P05.2-F01, HIPHOPLE-P05.2-F02 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 자동 저장 복구와 신규 등록 구별, 등록 제한/실제 서버 가격 검증 및 동일 ID |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R05 HTML GET·procBoardInsertDocument/자동 저장 정적 구조 보고; 실제 POST/응답 원문 없음 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | HIPHOPLE-G01, HIPHOPLE-G02, HIPHOPLE-G03 |
| 업무·결과 요약 근거 | [HIPHOPLE-C](04-evidence.md#workflow-hiphople-c) · 일부 확인 / [HIPHOPLE-C](04-evidence.md#crud-result-summary-hiphople-c) · 일부 확인<br>공백 G08-2412, G08-2413 / G08-2414 |

- R05 레슨 목록 진입: HIPHOPLE-T004 → HIPHOPLE-T005 → HIPHOPLE-T010 → HIPHOPLE-T011 → HIPHOPLE-T012 — 초기 레슨 분류; 게시 미실행
- R04 L10 직접 쓰기 별도: HIPHOPLE-T010 → HIPHOPLE-T014 → HIPHOPLE-T016 — 초기 분류 없음→레슨 선택, 등록·상세/목록 보고
- L5AUTO 별도: HIPHOPLE-T006 → HIPHOPLE-T007 → HIPHOPLE-T008 → HIPHOPLE-T009 → HIPHOPLE-T013 — 자동 저장 안내와 복구 결과 분리

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-C-RES01 | 장터 레슨 신규 게시 · L10 기존 일반회원 Lv.1, L5AUTO 별도 | HIPHOPLE-P05, HIPHOPLE-P05.2, HIPHOPLE-P06, HIPHOPLE-P04<br>동작 HIPHOPLE-A010, HIPHOPLE-A011, HIPHOPLE-A014, HIPHOPLE-A016<br>전이 HIPHOPLE-T010, HIPHOPLE-T011, HIPHOPLE-T014, HIPHOPLE-T016<br>관련 필드 HIPHOPLE-P05.2-F01, HIPHOPLE-P05.2-F02, HIPHOPLE-P05-F01, HIPHOPLE-P05-F02, HIPHOPLE-P05-F03, HIPHOPLE-P05-F04, HIPHOPLE-P05-F05, HIPHOPLE-P05-F06, HIPHOPLE-P05-F07 | 같은 신규 문서 ID의 상세와 레슨 목록에서 요청한 제목·가격 문자열·본문·분류 대조. | description=L01/L02 상세 및 목록 제목·가격 문자열 일치; 직접 진입/레슨 탭 초기값 별도.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=L10/L10POST 기존 회원 Lv.1(보고); L5AUTO 별도; identity_limit=제목과 가격 문자열 일치, 문서 ID 연속 미확인; request_response_limit=R05 HTML GET·procBoardInsertDocument/자동 저장 정적 구조 보고; 실제 POST/응답 원문 없음; new_raw_review_this_stage=아니오 | 자동 저장 알림 및 글쓰기 화면 진입은 게시 완료 아님.<br>문서 ID 연속·실제 POST·분류 및 가격 서버 조건 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPLE-C-RES01](04-evidence.md#result-hiphople-c-res01) · 간접 근거<br>공백 G08-2400, G08-2401 |
| HIPHOPLE-C-RES02 | 임시저장 · 게시와 다른 신규 초안 저장 결과 | HIPHOPLE-P05, HIPHOPLE-P05.3<br>동작 HIPHOPLE-A008, HIPHOPLE-A009, HIPHOPLE-A013<br>전이 HIPHOPLE-T008, HIPHOPLE-T009, HIPHOPLE-T013<br>관련 필드 기록 없음 | 초안 저장 이후 해당 초안의 식별과 재조회로 입력 내용 유지 확인 경로 필요. | description=편집기 자동저장 안내 및 숨은 상태 필드, 수동 저장 버튼 기록; 실제 저장 응답 없음.; support_scope=버튼·구조만; prior_operation_judgment=한정 결과 근거; case_scope=L10/L10POST 기존 회원 Lv.1(보고); L5AUTO 별도; identity_limit=제목과 가격 문자열 일치, 문서 ID 연속 미확인; request_response_limit=R05 HTML GET·procBoardInsertDocument/자동 저장 정적 구조 보고; 실제 POST/응답 원문 없음; new_raw_review_this_stage=아니오 | 안내 표시·숨은 필드·등록 POST 구조만으로 저장 성공 불가.<br>실제 저장 응답·초안 식별 및 지속성 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPLE-C-RES02](04-evidence.md#result-hiphople-c-res02) · 일부 확인<br>공백 G08-2402, G08-2403 |
| HIPHOPLE-C-RES03 | 이전 초안 복구 또는 취소 · L5AUTO 이전 자동 저장본 보유, 직접 쓰기 진입 | HIPHOPLE-P05.1, HIPHOPLE-P05<br>동작 HIPHOPLE-A006, HIPHOPLE-A007<br>전이 HIPHOPLE-T006, HIPHOPLE-T007<br>관련 필드 기록 없음 | 복구 요청이면 같은 초안의 제목·내용 복원 확인, 취소 요청이면 현재 입력 상태 확인. 이후 신규 게시와 분리. | description=복구 여부 확인창 보고; 실제 확인/취소 동작 결과 미확인.; support_scope=부분 근거; prior_operation_judgment=한정 결과 근거; case_scope=L10/L10POST 기존 회원 Lv.1(보고); L5AUTO 별도; identity_limit=제목과 가격 문자열 일치, 문서 ID 연속 미확인; request_response_limit=R05 HTML GET·procBoardInsertDocument/자동 저장 정적 구조 보고; 실제 POST/응답 원문 없음; new_raw_review_this_stage=아니오 | 복구 확인창을 복구 성공 또는 기존 게시글 수정으로 판단 금지.<br>복구/취소 후 값·초안 상태·서버 응답 미관측. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPLE-C-RES03](04-evidence.md#result-hiphople-c-res03) · 일부 확인<br>공백 G08-2404, G08-2405 |

### HIPHOPLE-R — 레슨 목록·게시글 상세·작성 글

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 레슨 목록·게시글 상세·작성 글 / L10POST |
| 기존 관측 행동 | 레슨 목록→상세 및 작성 글 조회 보고 |
| 실제 기존 관측 결과 | L01/L02 동일 시연 제목·가격, L05 기존 작성 글 목록(삭제 뒤) |
| 동일 대상 한계 | 제목/가격 대조. 게시 당시 ID, 전체 작성 글·비로그인 조건 미확인 |
| 요청/응답 범위 | 원시 해당 게시글/목록 응답 없음 |
| 관련 페이지 | HIPHOPLE-P01, HIPHOPLE-P03, HIPHOPLE-P04, HIPHOPLE-P06, HIPHOPLE-P09, HIPHOPLE-P10, HIPHOPLE-P11 |
| 관련 전이 | HIPHOPLE-T001, HIPHOPLE-T002, HIPHOPLE-T004, HIPHOPLE-T015, HIPHOPLE-T016, HIPHOPLE-T017, HIPHOPLE-T018, HIPHOPLE-T024, HIPHOPLE-T025 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 정확한 동일 ID와 작성 글 페이지네이션 및 공개 조회 |
| 입력 완전성 | N/A 후보 또는 입력 미확인 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 원시 해당 게시글/목록 응답 없음 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | HIPHOPLE-G01, HIPHOPLE-G05 |
| 업무·결과 요약 근거 | [HIPHOPLE-R](04-evidence.md#workflow-hiphople-r) · 일부 확인 / [HIPHOPLE-R](04-evidence.md#crud-result-summary-hiphople-r) · 일부 확인<br>공백 G08-2415, G08-2416 / G08-2417 |

- L10POST 레슨 목록·상세: HIPHOPLE-T015 → HIPHOPLE-T016 — 제목·가격 표시
- 회원 정보 및 작성 글 별도: HIPHOPLE-T017 → HIPHOPLE-T018 — 작성 글 첫 페이지와 검색 제어 표시 확인. 대상 행 선택은 미확인.

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-R-RES01 | 레슨 목록·상세 및 작성 글 조회 · L10POST | HIPHOPLE-P04, HIPHOPLE-P06, HIPHOPLE-P09, HIPHOPLE-P10<br>동작 HIPHOPLE-A015, HIPHOPLE-A016, HIPHOPLE-A017, HIPHOPLE-A018<br>전이 HIPHOPLE-T015, HIPHOPLE-T016, HIPHOPLE-T017, HIPHOPLE-T018<br>관련 필드 기록 없음 | 요청 문서 ID·가격 문자열·내용과 목록 분류 대조. 작성 글 목록 조회 시 범위/페이지 확인. | description=L01/L02 제목·가격, L05 작성 글 목록 일부. 기존 일반 회원 화면 별도.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=L10POST; identity_limit=제목/가격 대조. 게시 당시 ID, 전체 작성 글·비로그인 조건 미확인; request_response_limit=원시 해당 게시글/목록 응답 없음; new_raw_review_this_stage=아니오 | 전체 장터와 레슨 탭을 동일 조회 범위로 사용 금지.<br>정확한 문서 ID·전체 작성 글·비로그인 접근 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPLE-R-RES01](04-evidence.md#result-hiphople-r-res01) · 간접 근거<br>공백 G08-2406, G08-2407 |

### HIPHOPLE-U — 기존 레슨 게시글 수정

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 기존 레슨 게시글 수정 / L10POST |
| 기존 관측 행동 | L01 수정 링크 표시만 |
| 실제 기존 관측 결과 | 수정 화면·저장·재조회 없음. 자동 저장 안내는 기존 게시글 수정 성공 아님 |
| 동일 대상 한계 | 기존 글 제목 확인, 수정 경로 미실행 |
| 요청/응답 범위 | 수정 원시 요청/응답 없음 |
| 관련 페이지 | HIPHOPLE-P06, HIPHOPLE-P07 |
| 관련 전이 | HIPHOPLE-T019, HIPHOPLE-T020 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 버튼·구조 / 결과 미관측 / 수정 폼·기존 데이터 복원·동일 ID 저장 및 공개 반영 |
| 입력 완전성 | 미관측 / 수정/삭제 진입 및 실제 폼/조건 미관측 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 수정 원시 요청/응답 없음 |
| 기존 판정 / 세 기준 모두 충족 | 버튼 확인 / 아니오 |
| 공백 후보 묶음 | HIPHOPLE-G01, HIPHOPLE-G04 |
| 업무·결과 요약 근거 | [HIPHOPLE-U](04-evidence.md#workflow-hiphople-u) · 일부 확인 / [HIPHOPLE-U](04-evidence.md#crud-result-summary-hiphople-u) · 일부 확인<br>공백 G08-2418, G08-2419 / G08-2420 |

- 수정 링크 후보: HIPHOPLE-T019 → HIPHOPLE-T020 — 수정 폼·저장 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-U-RES01 | 기존 레슨 게시글 수정 · 기존 본인 글 | HIPHOPLE-P07, HIPHOPLE-P06<br>동작 HIPHOPLE-A019, HIPHOPLE-A020<br>전이 HIPHOPLE-T019, HIPHOPLE-T020<br>관련 필드: HIPHOPLE-P05-F01 제목, HIPHOPLE-P05-F03 첨부 입력, HIPHOPLE-P05-F04 태그, HIPHOPLE-P05.2-F01 분류, HIPHOPLE-P05.2-F02 가격 | 실제 수정 폼·저장 경로 확인 후 동일 문서 ID에서 요청한 가격 문자열·제목·본문 변경값 재조회. | 기존 로그인 세션에서 본인 상세와 수정 폼의 동일 ID 및 초기값 표시를 직접 확인했다. 저장은 미실행이다. | 권한별 진입, 수정 폼 전체 필드·제약, 실제 저장 직후 화면 및 동일 ID 변경값 재조회는 미확인. | [HIPHOPLE-U-RES01](04-evidence.md#result-hiphople-u-res01) · 일부 확인<br>공백 G08-2408, G08-2409 |

### HIPHOPLE-D — 본인 레슨 게시글 삭제

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 본인 레슨 게시글 삭제 / L10POST |
| 기존 관측 행동 | L03 동일 제목의 별도 삭제 확인 화면. 확인 실행 및 대상 없음 알림은 보고 |
| 실제 기존 관측 결과 | L04 전체 장터 목록(레슨 탭 아님), L05 작성 글 첫 페이지에는 시연 글 없음 |
| 동일 대상 한계 | L03 대상 제목/가격 일치. L04 동일 문서 ID/오류 알림 없음, 전체 목록 비교 부적절 |
| 요청/응답 범위 | R04 삭제 행동 보고, 실제 HTTP 미확보 |
| 관련 페이지 | HIPHOPLE-P04, HIPHOPLE-P06, HIPHOPLE-P08, HIPHOPLE-P10, HIPHOPLE-P11 |
| 관련 전이 | HIPHOPLE-T021, HIPHOPLE-T022, HIPHOPLE-T023, HIPHOPLE-T024, HIPHOPLE-T025 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 부분 / 전체 미충족 / 대상 없음 알림 프레임, 동일 ID, 레슨 탭 재조회 및 작성 글 전체 검색 |
| 입력 완전성 | N/A 후보(확정 아님) / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R04 삭제 행동 보고, 실제 HTTP 미확보 |
| 기존 판정 / 세 기준 모두 충족 | 부분 확인 / 아니오 |
| 공백 후보 묶음 | HIPHOPLE-G01, HIPHOPLE-G05 |
| 업무·결과 요약 근거 | [HIPHOPLE-D](04-evidence.md#workflow-hiphople-d) · 일부 확인 / [HIPHOPLE-D](04-evidence.md#crud-result-summary-hiphople-d) · 일부 확인<br>공백 G08-2421, G08-2422 / G08-2423 |

- L10POST 본인 글 삭제: HIPHOPLE-T021 → HIPHOPLE-T022. 레슨 목록은 HIPHOPLE-T025, 작성 글 확인은 HIPHOPLE-T024 — 같은 ID 부재 알림, 레슨 목록에 보이는 범위와 작성 글 첫 페이지의 제목을 각각 대조
- 레슨 탭 목록 범위 대조: HIPHOPLE-T025 — 영상의 레슨 탭과 L04 전체 장터 정지 화면은 별개. 목록 ID 대응과 전체 페이지 미확인.
- 취소 후보: HIPHOPLE-T023 — 미실행

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-D-RES01 | 본인 레슨 게시글 삭제 · L10POST | HIPHOPLE-P06, HIPHOPLE-P08, HIPHOPLE-P11, HIPHOPLE-P10, HIPHOPLE-P04<br>동작 HIPHOPLE-A021, HIPHOPLE-A022, HIPHOPLE-A024, HIPHOPLE-A025<br>전이 HIPHOPLE-T021, HIPHOPLE-T022, HIPHOPLE-T024, HIPHOPLE-T025<br>관련 필드 기록 없음 | 같은 문서 ID의 확인 화면 및 삭제 후 정상 권한에서 기존 주소 부재 안내, 레슨 탭과 작성 글 범위에서 부재 확인. | description=L03 확인 화면, L04 전체 장터, L05 작성 글 첫 페이지 부재. R04 영상은 동일 ID 33839079의 대상 없음 알림 및 레슨 탭 복귀를 보여준다.; support_scope=부분 근거; prior_operation_judgment=부분 확인; case_scope=L10POST; identity_limit=L03 대상 제목/가격 일치. L04 동일 문서 ID/오류 알림 없음, 전체 목록 비교 부적절; request_response_limit=R04 삭제 행동 보고, 실제 HTTP 미확보; new_raw_review_this_stage=아니오 | 전체 장터 일부와 레슨 탭 혼용 또는 첫 페이지 부재만으로 삭제 확정 금지.<br>L04 정지 화면은 전체 장터이고, 별도 영상은 같은 문서 ID의 오류 알림을 보여준다. 작성 글 전체 조회와 삭제 지속성은 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [HIPHOPLE-D-RES01](04-evidence.md#result-hiphople-d-res01) · 직접 근거(일부 속성) · [RAW-015](../SOURCE_INDEX.md#source-raw-015)<br>공백 G08-2410, G08-2411 |


2026-12-15 직접 열람: 거래·장터 ‘내가 쓴 글’ 검색 결과에서 본인 레슨 글을 열고 수정 선택. 상세 경로의 글 번호와 수정 URL의 document_srl 일치 확인. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
