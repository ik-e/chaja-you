# 뮬 — 페이지 및 전이 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 페이지·하위 화면 및 접근 상태

공식 ID와 추가 후보를 구분한다. 주소는 기록된 값/패턴이며 현재 접속 성공의 증명이 아니다. 실제 관측 조건과 필요 조건은 별도 열이다.

| 페이지 ID | 화면/구분 | URL·진입 위치 | 실제 관측 사례 (별도) | 필요 접근 조건 | 범위·한계 | 전이·폼 참조 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-P01 | 대표 홈 · 페이지 | https://www.mule.co.kr/ | S08 · U / U: 로그인=로그인(12/10 홈 캡처) / 계정=회원 계정; 신규 여부 미확인 / 준비=미확인 / 등록물=홈에서 미확인 / 기타=개인레슨 메뉴 표시<br>S14 · R05 MULE-P01: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; 대표 홈 자체 관측과 구분 | 진입: 기록 없음<br>출발: MULE-T001<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [MULE-P01](04-evidence.md#page-mule-p01) · 일부 확인<br>공백 G08-1791, G08-1792, G08-1793, G08-1794 |
| MULE-P02 | 로그인 화면 후보 · 페이지 후보 | URL/진입 위치 미확인 | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 MULE-P02: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 로그인·인증 만료 후 복귀 미확인; 회원 로그인 세션만 관측 | 진입: 기록 없음<br>출발: MULE-T002<br>폼: 폼 존재/규격 미확인 | [MULE-P02](04-evidence.md#page-mule-p02) · 미확보<br>공백 G08-1795, G08-1796, G08-1797, G08-1798 |
| MULE-P03 | 개인레슨 게시판 · 페이지 | https://www.mule.co.kr/bbs/info/lesson | S08 · M5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 권한 관측; 인증·준비 항목 미확인 / 등록물=새 글 작성 세션; 시작시 본인 글 없음 보고 / 기타=개인레슨, 보컬레슨<br>S14 · R05 MULE-P03: 로그인=로그인 / 계정=기존 계정 / 준비=글쓰기 접근 가능. 추가 준비·권한 규칙 미확인 / 등록물=게시판 기존 글 목록, 작성 대상은 새 글 | 미확인 / not_established | www 유무 주소 표기 차이; 동일 경로 리다이렉트/정규화 미검증.<br>개인레슨 목록 → 글쓰기 진입 보고; 동일 글 조회·수정 경로 STEP03 | 진입: MULE-T001, MULE-T012, MULE-T018<br>출발: MULE-T003, MULE-T011<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [MULE-P03](04-evidence.md#page-mule-p03) · 이전 직접 기록(재판독 제한)<br>공백 G08-1799, G08-1800, G08-1801, G08-1802, G08-1803 |
| MULE-P04 | 개인레슨 글 작성하기 · 페이지 | https://www.mule.co.kr/bbs/info/lesson?v=w | S08 · M11 / D: 로그인=로그인(로그아웃 표시) / 계정=기존 로그인 회원; 가입 시점 미확인 / 준비=글쓰기 접근; 준비 항목 미확인 / 등록물=새 글(기존 글 없음 기록) / 기타=구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음<br>S14 · R05 MULE-P04: 로그인=로그인 / 계정=기존 계정 / 준비=글쓰기 접근 가능, 영상에서 약관 동의. 기타 준비 영향 미확인 / 등록물=신규 보컬레슨 글 작성 | 미확인 / not_established | www 유무 및 끝 & 차이 보존. R03 직접 이동 읽기 전용과 R05 약관 동의 사례 분리.<br>12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; 읽기 전용; R05 무료 게시 세션과 별개 | 진입: MULE-T003, MULE-T004, MULE-T006<br>출발: MULE-T004, MULE-T005, MULE-T008<br>폼: 일부 필드 정의 | [MULE-P04](04-evidence.md#page-mule-p04) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-003](../SOURCE_INDEX.md#source-raw-003), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1804, G08-1805, G08-1806, G08-1807, G08-1808 |
| MULE-P04.1 | 주소검색 · 영역 | 부모 MULE-P04 · P04 주소검색 영역 | S08 · M5 / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 권한 관측; 인증·준비 항목 미확인 / 등록물=새 글 작성 세션; 시작시 본인 글 없음 보고 / 기타=개인레슨, 보컬레슨<br>S14 · R05 MULE-P04.1: 로그인=로그인 / 계정=기존 계정 / 준비=글쓰기 접근 가능, 영상에서 약관 동의. 기타 준비 영향 미확인 / 등록물=신규 보컬레슨 글 작성 | 미확인 / not_established | STEP05 주소검색 스크린샷 △→X(부모 글쓰기 화면). R05 주소검색 열기·취소 및 Elements 요약은 별개; 주소 선택/저장 미확인.<br>주소검색 열기→취소→원래 안내 복귀 기록; 실제 주소 적용 및 등록 경로 영향 미확인; 영상 시각 없음(12/11 수동 기록) | 진입: MULE-T005<br>출발: MULE-T006, MULE-T007<br>폼: 일부 필드 정의 | [MULE-P04.1](04-evidence.md#page-mule-p04-1) · 일부 확인<br>공백 G08-1809, G08-1810, G08-1811, G08-1812, G08-1813 |
| MULE-P05 | 프리미엄 결제 · 페이지 | https://www.mule.co.kr/premium/lesson/{글번호} | S08 · M5POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=게시/삭제 접근 기록; 인증·준비 미확인 / 등록물=신규 시연 글, 무료 게시 분기(보고) / 기타=프리미엄 안내; 유료 결제 없음; 차감 안내<br>S14 · R05 MULE-P05: 로그인=로그인 / 계정=기존 계정 / 준비=약관 동의·저장 후 프리미엄 화면 진입 / 등록물=새 글 저장 흐름, 무료 선택 뒤 상세 표시 | 미확인 / not_established | 프리미엄 진입 주소, 유료 결제 미실행. 무료 게시 결과와 구분.<br>작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; 유료 결제 미확인, 비용 안내만 관측 | 진입: MULE-T008<br>출발: MULE-T009, MULE-T010<br>폼: 별도 범위 미결 | [MULE-P05](04-evidence.md#page-mule-p05) · 일부 확인<br>공백 G08-1814, G08-1815, G08-1816, G08-1817, G08-1818 |
| MULE-P06 | 게시글 상세 · 페이지 | https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} | S08 · M5POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=게시/삭제 접근 기록; 인증·준비 미확인 / 등록물=신규 시연 글, 무료 게시 분기(보고) / 기타=프리미엄 안내; 유료 결제 없음; 차감 안내<br>S14 · R05 MULE-P06: 로그인=로그인 / 계정=기존 계정 / 준비=본인 글에 삭제 버튼 표시 / 등록물=방금 무료 게시한 본인 글 | 미확인 / not_established | R04/R01 상세 주소와 기존 보고의 /m/lesson/{id} 동치 미확인. 동일 글 식별 검증 필요.<br>무료 선택 후 글 상세 표시 보고; 동일 게시글 식별·수정 경로 검증 STEP03 | 진입: MULE-T009, MULE-T011, MULE-T017<br>출발: MULE-T012, MULE-T013, MULE-T015<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [MULE-P06](04-evidence.md#page-mule-p06) · 이전 직접 기록(재판독 제한)<br>공백 G08-1819, G08-1820, G08-1821, G08-1822, G08-1823 |
| MULE-P06.1 | 삭제 확인 · 팝업 | 부모 MULE-P06 · P06 삭제 확인 | S08 · M5POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=게시/삭제 접근 기록; 인증·준비 미확인 / 등록물=신규 시연 글, 무료 게시 분기(보고) / 기타=프리미엄 안내; 유료 결제 없음; 차감 안내<br>S14 · R05 MULE-P06.1: 로그인=로그인 / 계정=기존 계정 / 준비=본인 글에 삭제 버튼 표시 / 등록물=방금 무료 게시한 본인 글 | 미확인 / not_established | 삭제 확인·포인트 차감 안내 보고; 100점 및 추천당 50점 안내; 실제 잔액 미확인 | 진입: MULE-T015<br>출발: MULE-T016, MULE-T017<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [MULE-P06.1](04-evidence.md#page-mule-p06-1) · 일부 확인<br>공백 G08-1824, G08-1825, G08-1826, G08-1827 |
| MULE-P06.2 | 삭제 결과 안내 후보 · 알림 후보 | 부모 MULE-P06 · P06 동일 글 주소 재조회 및 P03 목록 | S08 · M10POST / T: 로그인=로그인(보고) / 계정=회원 계정; 신규 여부 미확인 / 준비=글쓰기 권한; 기타 준비 미확인 / 등록물=신규 시연 글 삭제 후 조회(보고) / 기타=포인트 안내; 정확 대상 확인 STEP03<br>S14 · R05 MULE-P06.2: 로그인=로그인 / 계정=기존 계정 / 준비=본인 글 삭제 확인 진행 / 등록물=삭제 완료 안내. 동일 대상 재조회 미확인 | 미확인 / not_established | 목록 복귀 URL과 기존 상세 재조회 기록은 분리. R05 동일 대상 재조회 미확인. 영상 색인의 길이·구간 불일치 재확인 필요.<br>삭제 후 글 없음 안내 및 목록 복귀 기록; 대상 식별·삭제 완료 판단 STEP03 | 진입: MULE-T016<br>출발: MULE-T018<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [MULE-P06.2](04-evidence.md#page-mule-p06-2) · 이전 직접 기록(재판독 제한)<br>공백 G08-1828, G08-1829, G08-1830, G08-1831, G08-1832 |
| MULE-P07 | 수정 화면 후보 · 페이지 후보 | URL/진입 위치 미확인 | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 MULE-P07: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 기존 글 수정 진입·저장 경로 미관측; 기능 없음으로 단정 금지 | 진입: MULE-T013<br>출발: MULE-T014<br>폼: 폼 존재/규격 미확인 | [MULE-P07](04-evidence.md#page-mule-p07) · 미확보<br>공백 G08-1833, G08-1834, G08-1835, G08-1836 |

## 2. 공통 동작 정의

기존 동작 ID는 유지한다. 필드 참조는 관련 정의이며 모두 실제 입력/전송되었다는 뜻이 아니다. 행위자·버튼의 정확 selector/좌표가 원본에서 확인되지 않은 경우 새로 추정하지 않는다.

| 동작 ID | 소속 화면 | 목적 | 동작 대상·행동 | 관측/후보 상태 | 조건 | 관련 입력 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-A001 | MULE-P01 | 공통/R | 개인레슨 메뉴 선택 | 후보 | 기존 로그인 홈·개인레슨 메뉴 표시 | 기록 없음 | [MULE-A001](04-evidence.md#action-mule-a001) · 일부 확인<br>공백 G08-1890, G08-1891 |
| MULE-A002 | MULE-P02 | 공통 | 로그인·작업 복귀 | 미확인 | 비로그인/만료 미관측 | 기록 없음 | [MULE-A002](04-evidence.md#action-mule-a002) · 미확보<br>공백 G08-1894, G08-1895 |
| MULE-A003 | MULE-P03 | C | 글쓰기 | 기존 관측·보고 | R05 기존 로그인 회원 | 기록 없음 | [MULE-A003](04-evidence.md#action-mule-a003) · 간접 근거<br>공백 G08-1898, G08-1899 |
| MULE-A004 | MULE-P04 | C | 구분·지역·내용·가격 등 입력 및 약관 동의 | 기존 관측·보고 | M5/R04 별도 새 글 | MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11, MULE-P04-F12 | [MULE-A004](04-evidence.md#action-mule-a004) · 간접 근거<br>공백 G08-1902, G08-1903 |
| MULE-A005 | MULE-P04 | C | 주소검색 열기 | 기존 관측·보고 | R05 12/11 읽기 전용 | 기록 없음 | [MULE-A005](04-evidence.md#action-mule-a005) · 간접 근거<br>공백 G08-1906, G08-1907 |
| MULE-A006 | MULE-P04.1 | C | 취소 | 기존 관측·보고 | R05 검색 창 | 기록 없음 | [MULE-A006](04-evidence.md#action-mule-a006) · 간접 근거<br>공백 G08-1910, G08-1911 |
| MULE-A007 | MULE-P04.1 | C | 주소 검색·결과 선택 | 미확인 | 실제 선택 미관측 | MULE-P04.1-F01 | [MULE-A007](04-evidence.md#action-mule-a007) · 미확보<br>공백 G08-1914, G08-1915 |
| MULE-A008 | MULE-P04 | C | 입력·약관 동의 후 저장 | 기존 관측·보고 | M5/R04 무료 게시 별도 사례 | MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11, MULE-P04-F12 | [MULE-A008](04-evidence.md#action-mule-a008) · 간접 근거<br>공백 G08-1918, G08-1919 |
| MULE-A009 | MULE-P05 | C | 유료서비스 이용안함 | 기존 관측·보고 | M5 무료 분기 | 기록 없음 | [MULE-A009](04-evidence.md#action-mule-a009) · 간접 근거<br>공백 G08-1922, G08-1923 |
| MULE-A010 | MULE-P05 | C | 결제하기 | 미확인 | 유료 안내 1주 5,500원 사례 | 기록 없음 | [MULE-A010](04-evidence.md#action-mule-a010) · 미확보<br>공백 G08-1926, G08-1927 |
| MULE-A011 | MULE-P03 | R | 대상 글 열기 | 기존 관측·보고 | M10POST 기존 게시글 | 기록 없음 | [MULE-A011](04-evidence.md#action-mule-a011) · 간접 근거<br>공백 G08-1930, G08-1931 |
| MULE-A012 | MULE-P06 | R | 개인레슨 목록 확인 | 기존 관측·보고 | M10POST 무료 게시 | 기록 없음 | [MULE-A012](04-evidence.md#action-mule-a012) · 간접 근거<br>공백 G08-1934, G08-1935 |
| MULE-A013 | MULE-P06 | U | 수정 버튼 클릭 | 후보 | M10POST 수정 버튼 표시 | 기록 없음 | [MULE-A013](04-evidence.md#action-mule-a013) · 일부 확인<br>공백 G08-1938, G08-1939 |
| MULE-A014 | MULE-P07 | U | 변경 입력·저장 | 미확인 | 수정 화면 미관측 | 기록 없음 | [MULE-A014](04-evidence.md#action-mule-a014) · 미확보<br>공백 G08-1942, G08-1943 |
| MULE-A015 | MULE-P06 | D | 삭제 선택 | 기존 관측·보고 | M5/M10POST 본인 무료 글 별도 | 기록 없음 | [MULE-A015](04-evidence.md#action-mule-a015) · 간접 근거<br>공백 G08-1946, G08-1947 |
| MULE-A016 | MULE-P06.1 | D | 삭제 확인 | 기존 관측·보고 | M5/M10POST 별도 | 기록 없음 | [MULE-A016](04-evidence.md#action-mule-a016) · 간접 근거<br>공백 G08-1950, G08-1951 |
| MULE-A017 | MULE-P06.1 | D | 취소 | 후보 | 확인창 취소 버튼 | 기록 없음 | [MULE-A017](04-evidence.md#action-mule-a017) · 일부 확인<br>공백 G08-1954, G08-1955 |
| MULE-A018 | MULE-P06.2 | D/R | 목록 복귀·기존 주소 재조회 | 기존 관측·보고 | M10POST | 기록 없음 | [MULE-A018](04-evidence.md#action-mule-a018) · 간접 근거<br>공백 G08-1958, G08-1959 |

## 3. 목적별 전이 정의

같은 전이가 여러 목적에 적용되는 경우 목적별 행을 분리하되 ID는 동일하게 참조한다. 업무의 목표 대상은 CRUD 요약의 대상이며, 해당 전이의 실제 대상 상태는 사례 조건에 한정된다. 사용자/플랫폼 행위자 표기는 기존 행동 문구로 명시되는 범위만 기록하며 자동 전이의 원인은 별도 미확인일 수 있다.

### 공통 — 로그인·공통 준비

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-T001 | MULE-A001 | MULE-P01 | 기존 로그인 홈·개인레슨 메뉴 표시 | 개인레슨 메뉴 선택 | MULE-P03 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson | 목록 진입 후보 | 후보 / 일부 확인 | 홈부터 목록 연속 경로 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T001](04-evidence.md#transition-mule-t001) · 일부 확인<br>공백 G08-1888, G08-1889 |
| MULE-T002 | MULE-A002 | MULE-P02 | 비로그인/만료 미관측 | 로그인·작업 복귀 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 인증/복귀 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T002](04-evidence.md#transition-mule-t002) · 미확보<br>공백 G08-1892, G08-1893 |

### C — 개인레슨 신규 게시글(무료 게시 사례)

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-T003 | MULE-A003 | MULE-P03 | R05 기존 로그인 회원 | 글쓰기 | MULE-P04 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson?v=w | 개인레슨 작성 폼 | 기존 관측·보고 / 간접 근거 | 신규 계정 권한 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T003](04-evidence.md#transition-mule-t003) · 간접 근거<br>공백 G08-1896, G08-1897 |
| MULE-T004 | MULE-A004 | MULE-P04 | M5/R04 별도 새 글 | 구분·지역·내용·가격 등 입력 및 약관 동의 | MULE-P04 · same_page_state · https://www.mule.co.kr/bbs/info/lesson?v=w | 작성값 표시 | 기존 관측·보고 / 간접 근거 | 서버 허용·필수 전체 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T004](04-evidence.md#transition-mule-t004) · 간접 근거<br>공백 G08-1900, G08-1901 |
| MULE-T005 | MULE-A005 | MULE-P04 | R05 12/11 읽기 전용 | 주소검색 열기 | MULE-P04.1 · page_or_subscreen · 부모 MULE-P04 · P04 주소검색 영역 | 검색·취소 표시 | 기존 관측·보고 / 간접 근거 | 원본 주소 팝업 캡처 미확보 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T005](04-evidence.md#transition-mule-t005) · 간접 근거<br>공백 G08-1904, G08-1905 |
| MULE-T006 | MULE-A006 | MULE-P04.1 | R05 검색 창 | 취소 | MULE-P04 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson?v=w | 원래 주소검색 버튼 상태 | 기존 관측·보고 / 간접 근거 | 실제 주소 선택 및 반영 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T006](04-evidence.md#transition-mule-t006) · 간접 근거<br>공백 G08-1908, G08-1909 |
| MULE-T007 | MULE-A007 | MULE-P04.1 | 실제 선택 미관측 | 주소 검색·결과 선택 | 도착 미확인 · unresolved · 미확인 | 반영 미확인 | 미확인 / 미확보 | 저장 및 지도 결과 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T007](04-evidence.md#transition-mule-t007) · 미확보<br>공백 G08-1912, G08-1913 |
| MULE-T008 | MULE-A008 | MULE-P04 | R04 신규 게시 시연 사례 | 입력·약관 동의 후 저장 | MULE-P05 · page_or_subscreen · https://www.mule.co.kr/premium/lesson/69982326 | 프리미엄 안내; URL 경로의 ID 확인 | 직접 영상 관측 / 생성 요청·응답 원문 없음 | ID 발급 시점·요청 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T008](04-evidence.md#transition-mule-t008) · 직접 영상 관측<br>공백 G08-1916, G08-1917 |
| MULE-T009 | MULE-A009 | MULE-P05 | R04 신규 게시 시연; 프리미엄 안내의 무료 분기 표시 | `유료서비스 이용안함` 선택 | MULE-P06 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson?v=v&idx=69982326 | 무료 선택 뒤 같은 ID의 상세 제목·가격 표시 | 직접 영상 관측 / 서버 효과 원문 없음 | 유료 선택·실제 결제 비용·전 게시글 일반화 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T009](04-evidence.md#transition-mule-t009) · 직접 영상 관측<br>공백 G08-1920, G08-1921 |
| MULE-T010 | MULE-A010 | MULE-P05 | 유료 안내 1주 5,500원 사례 | 결제하기 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 유료 결제 미실행, 실행 금지 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T010](04-evidence.md#transition-mule-t010) · 미확보<br>공백 G08-1924, G08-1925 |

### R — 개인레슨 목록/해당 게시글 상세

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-T001 | MULE-A001 | MULE-P01 | 기존 로그인 홈·개인레슨 메뉴 표시 | 개인레슨 메뉴 선택 | MULE-P03 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson | 목록 진입 후보 | 후보 / 일부 확인 | 홈부터 목록 연속 경로 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T001](04-evidence.md#transition-mule-t001) · 일부 확인<br>공백 G08-1888, G08-1889 |
| MULE-T011 | MULE-A011 | MULE-P03 | R04 신규 시연 게시; 직접 상세 주소 | 대상 글 열기 | MULE-P06 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson?v=v&idx=69982326 | 제목·서울·수강료 240,000원 표시 | 직접 영상 관측 | 비로그인 공개 조건·canonical URL 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T011](04-evidence.md#transition-mule-t011) · 직접 영상 관측<br>공백 G08-1928, G08-1929 |
| MULE-T012 | MULE-A012 | MULE-P06 | R04 동일 시연 제목·작성자·날짜를 목록에서 확인 | 개인레슨 목록 확인 | MULE-P03 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson | 제목 일치 행 표시; 화면상 행 번호 `53,814` | 직접 화면 관측; 상세 URL ID는 `69982326` | 목록 행 번호와 URL `idx` 식별자 매핑 미확인; 동일 제목만으로 같은 ID 단정 금지 — 기존 관측의 범위 및 원본 제약 | [MULE-T012](04-evidence.md#transition-mule-t012) · 직접 화면 관측<br>공백 G08-1932, G08-1933 |
| MULE-T018 | MULE-A018 | MULE-P06.2 | M10POST | 목록 복귀·기존 주소 재조회 | MULE-P03 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson | 글 없음 안내/목록 기록 | 기존 관측·보고 / 간접 근거 | 동일 주소와 목록 위치 연속 검증 미완 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T018](04-evidence.md#transition-mule-t018) · 간접 근거<br>공백 G08-1956, G08-1957 |

### U — 기존 개인레슨 게시글 수정

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-T013 | MULE-A013 | MULE-P06 | R04 본인 시연 상세 `idx=69982326`; `수정` 제어 표시 | 수정 버튼 클릭 | MULE-P07 · page_or_subscreen · URL/진입 위치 미확인 | 해당 상세의 수정 제어 확인; 수정 폼은 미확인 | 직접 영상 관측(버튼만) | 클릭·도착 URL·수정 폼·기존값·필드 차이 미관측 — 기존 관측의 범위 및 원본 제약 | [MULE-T013](04-evidence.md#transition-mule-t013) · 직접 영상 관측(버튼만)<br>공백 G08-1936, G08-1937 |
| MULE-T014 | MULE-A014 | MULE-P07 | 수정 화면 미관측 | 변경 입력·저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 동일 글 재조회 및 권한 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T014](04-evidence.md#transition-mule-t014) · 미확보<br>공백 G08-1940, G08-1941 |

### D — 본인 게시글 삭제

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-T015 | MULE-A015 | MULE-P06 | R04 본인 시연 글 `idx=69982326`의 상세; 삭제 제어 표시 | 삭제 선택 | MULE-P06.1 · page_or_subscreen · 부모 MULE-P06 · 상세의 삭제 확인 | 포인트 안내문이 있는 확인창 표시 | 직접 영상 관측 / 차감 안내만 관측 | 확인 취소 분기·실제 포인트 변화 미확인 — 기존 관측의 범위 및 원본 제약 | [MULE-T015](04-evidence.md#transition-mule-t015) · 직접 영상 관측<br>공백 G08-1944, G08-1945 |
| MULE-T016 | MULE-A016 | MULE-P06.1 | R04 시연 삭제 확인창의 동일 대상 | 삭제 확인 | MULE-P06.2 · page_or_subscreen · 부모 MULE-P06 · 동일 상세 주소 및 P03 목록 재조회 | 목록 복귀 뒤 같은 `idx=69982326` 주소에 `존재하지 않는 글입니다` 표시 | 직접 영상 관측 / UI 결과 | 실제 포인트 차감·HTTP/영구 삭제·목록 행 번호와 ID 관계 미확인 — 기존 관측의 범위 및 원본 제약 | [MULE-T016](04-evidence.md#transition-mule-t016) · 직접 영상 관측<br>공백 G08-1948, G08-1949 |
| MULE-T017 | MULE-A017 | MULE-P06.1 | 확인창 취소 버튼 | 취소 | MULE-P06 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} | 기존 상세 유지 후보 | 후보 / 일부 확인 | 취소 실행 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [MULE-T017](04-evidence.md#transition-mule-t017) · 일부 확인<br>공백 G08-1952, G08-1953 |
| MULE-T018 | MULE-A018 | MULE-P06.2 | R04 삭제 결과; 대상 `idx=69982326` | 개인레슨 목록 재조회 | MULE-P03 · page_or_subscreen · https://www.mule.co.kr/bbs/info/lesson | 목록 화면에서 시연 제목 행 미표시 | 직접 화면 관측 / 목록은 제목 기반 대조 | 목록 행 번호 `53,814`와 URL `idx` 관계, 페이지 전체 범위 미확인 — 기존 관측의 범위 및 원본 제약 | [MULE-T018](04-evidence.md#transition-mule-t018) · 직접 화면 관측<br>공백 G08-1956, G08-1957 |

## 4. CRUD 대상·결과 확인 기준

완료 판단 조건(제안)과 기존 관측 결과는 별개다. 신규 저장, 심사 접수, 공개, 수정, 삭제·취소·중지는 서로 다른 효과로 구분한다.

### MULE-C — 개인레슨 신규 게시글(무료 게시 사례)

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 개인레슨 신규 게시글(무료 게시 사례) / M10/M10POST 기존 가입 18년차·인증 표시; M5 별도 |
| 기존 관측 행동 | 약관 동의·저장→프리미엄 안내→무료 게시/목록·상세 보고; R05 무료 선택 별도 |
| 실제 기존 관측 결과 | M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소 |
| 동일 대상 한계 | 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지 |
| 요청/응답 범위 | R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외 |
| 관련 페이지 | MULE-P03, MULE-P04, MULE-P04.1, MULE-P05, MULE-P06 |
| 관련 전이 | MULE-T003, MULE-T004, MULE-T005, MULE-T006, MULE-T007, MULE-T008, MULE-T009, MULE-T010 |
| 관련 필드 | MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11, MULE-P04-F12, MULE-P04.1-F01 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 프리미엄 유료 분기, 작성자 로그인과 별개 공개 접근, 동일 ID 전체 기록/오류 처리 |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | MULE-G01, MULE-G02, MULE-G03 |
| 업무·결과 요약 근거 | [MULE-C](04-evidence.md#workflow-mule-c) · 일부 확인 / [MULE-C](04-evidence.md#crud-result-summary-mule-c) · 일부 확인<br>공백 G08-1970, G08-1971 / G08-1972 |

- R05 M5 무료 게시 흐름: MULE-T003 → MULE-T004 → MULE-T008 → MULE-T009 — 무료 선택 뒤 상세 표시; 실제 요청 미확인
- M10POST R04 목록·상세 별도: MULE-T012 — 목록 표시; R05 사례와 합치지 않음
- 주소검색 취소 별도 읽기 사례: MULE-T005 → MULE-T006 → MULE-T007 — 주소 적용 미확인
- 유료 분기 미관측: MULE-T010 — 결제 실행 없음

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-C-RES01 | 무료 개인레슨 게시 · M10POST 무료 게시, M5POST 별도 | MULE-P04, MULE-P05, MULE-P06, MULE-P03<br>동작 MULE-A008, MULE-A009, MULE-A012<br>전이 MULE-T008, MULE-T009, MULE-T012<br>관련 필드 MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11, MULE-P04-F12 | 저장 뒤 유료서비스 이용안함 분기 및 같은 신규 글 번호/주소와 제목·본문·수강료를 상세/목록에서 확인. | description=M01 목록, M02 상세 동일 제목/지역/240,000원 및 공유주소 기록. R05 무료 분기 뒤 상세 보고.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=M10/M10POST 기존 가입 18년차·인증 표시; M5 별도; identity_limit=시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; request_response_limit=R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외; new_raw_review_this_stage=아니오 | 프리미엄 안내 페이지 도달만으로 무료 게시 성공 불가.<br>동일 글 ID 연속 및 canonical/공유 URL 관계, 공개 접근 조건 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [MULE-C-RES01](04-evidence.md#result-mule-c-res01) · 간접 근거<br>공백 G08-1960, G08-1961 |
| MULE-C-RES02 | 유료 프리미엄 등록 · 결제·노출 요청은 무료 게시와 다른 결과 | MULE-P05, MULE-P06<br>동작 MULE-A010<br>전이 MULE-T010<br>관련 필드 기록 없음 | 승인된 유료 요청이 있다면 동일 글에 대한 결제 완료 및 프리미엄 노출/기간 확인 경로 필요. 실제 실행은 범위 밖. | description=1주 5,500원 안내 사례; 실제 유료 결제 미관측.; support_scope=미관측; prior_operation_judgment=한정 결과 근거; case_scope=M10/M10POST 기존 가입 18년차·인증 표시; M5 별도; identity_limit=시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; request_response_limit=R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외; new_raw_review_this_stage=아니오 | 무료 상세 게시 및 가격 안내는 결제 완료 아님.<br>유료 결제 조건·결과·노출·환불/포인트 영향 미확인; 범위 결정 필요. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [MULE-C-RES02](04-evidence.md#result-mule-c-res02) · 미확보<br>공백 G08-1962, G08-1963 |

### MULE-R — 개인레슨 목록/해당 게시글 상세

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 개인레슨 목록/해당 게시글 상세 / M10POST |
| 기존 관측 행동 | 목록→상세 보고 |
| 실제 기존 관측 결과 | M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL |
| 동일 대상 한계 | 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록 |
| 요청/응답 범위 | 원시 목록/상세 GET 미확보; R05 제외 |
| 관련 페이지 | MULE-P01, MULE-P03, MULE-P06, MULE-P06.2 |
| 관련 전이 | MULE-T001, MULE-T011, MULE-T012, MULE-T018 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 비로그인 조회, 정확한 canonical URL과 공유 URL 관계 확인 |
| 입력 완전성 | N/A 후보 또는 입력 미확인 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 원시 목록/상세 GET 미확보; R05 제외 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | MULE-G01, MULE-G05 |
| 업무·결과 요약 근거 | [MULE-R](04-evidence.md#workflow-mule-r) · 일부 확인 / [MULE-R](04-evidence.md#crud-result-summary-mule-r) · 일부 확인<br>공백 G08-1973, G08-1974 / G08-1975 |

- M10POST 기존 글 목록/상세: MULE-T011 → MULE-T012 — 제목·가격 및 목록 기록

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-R-RES01 | 개인레슨 목록 및 상세 조회 · M10POST 기존 글 조회 | MULE-P03, MULE-P06<br>동작 MULE-A011, MULE-A012<br>전이 MULE-T011, MULE-T012<br>관련 필드 기록 없음 | 요청 글의 ID·제목·가격·본문을 정상 목록 및 상세에서 확인. 공유 주소와 상세 주소 관계는 별도 검증. | description=M01/M02 제목 및 수강료, 공유주소 기록.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=M10POST; identity_limit=목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록; request_response_limit=원시 목록/상세 GET 미확보; R05 제외; new_raw_review_this_stage=아니오 | 목록 순번을 글 ID로 간주하거나 필터 결과를 전체 조회로 간주 금지.<br>비로그인 조회 및 두 주소 패턴 관계·원시 GET 미확보. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [MULE-R-RES01](04-evidence.md#result-mule-r-res01) · 간접 근거<br>공백 G08-1964, G08-1965 |

### MULE-U — 기존 개인레슨 게시글 수정

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 기존 개인레슨 게시글 수정 / M10POST |
| 기존 관측 행동 | M03 수정 버튼 확인, 클릭 미관측 |
| 실제 기존 관측 결과 | 수정 화면/저장/변경값 재조회 없음 |
| 동일 대상 한계 | 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행 |
| 요청/응답 범위 | 수정 요청/응답 없음 |
| 관련 페이지 | MULE-P06, MULE-P07 |
| 관련 전이 | MULE-T013, MULE-T014 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 버튼·구조 / 결과 미관측 / 수정 화면 진입, 폼·권한·제약, 동일 ID 변경값 재조회 |
| 입력 완전성 | 미관측 / 수정/삭제 진입 및 실제 폼/조건 미관측 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 수정 요청/응답 없음 |
| 기존 판정 / 세 기준 모두 충족 | 버튼 확인 / 아니오 |
| 공백 후보 묶음 | MULE-G01, MULE-G04 |
| 업무·결과 요약 근거 | [MULE-U](04-evidence.md#workflow-mule-u) · 일부 확인 / [MULE-U](04-evidence.md#crud-result-summary-mule-u) · 일부 확인<br>공백 G08-1976, G08-1977 / G08-1978 |

- 수정 버튼 후보: MULE-T013 → MULE-T014 — 수정 폼·저장 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-U-RES01 | 기존 개인레슨 게시글 수정 · 기존 본인 글 | MULE-P07, MULE-P06<br>동작 MULE-A013, MULE-A014<br>전이 MULE-T013, MULE-T014<br>관련 필드 기록 없음 | 실제 수정 화면·저장 경로 확인 후 같은 게시글 ID에서 요청한 변경값 재조회. | description=수정 버튼 후보 외 수정 폼·저장·변경 결과 없음.; support_scope=버튼·구조만; prior_operation_judgment=버튼 확인; case_scope=M10POST; identity_limit=기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행; request_response_limit=수정 요청/응답 없음; new_raw_review_this_stage=아니오 | 신규 글 재등록을 기존 글 수정 성공으로 판단 금지.<br>수정 화면·권한·기존 값 복원 및 저장 미관측. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [MULE-U-RES01](04-evidence.md#result-mule-u-res01) · 일부 확인<br>공백 G08-1966, G08-1967 |

### MULE-D — 본인 게시글 삭제

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 본인 게시글 삭제 / M10POST 및 M5POST 별도 |
| 기존 관측 행동 | R04/R05 포인트 차감 확인→삭제 안내 보고 |
| 실제 기존 관측 결과 | M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치) |
| 동일 대상 한계 | M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만 |
| 요청/응답 범위 | 쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인 |
| 관련 페이지 | MULE-P03, MULE-P06, MULE-P06.1, MULE-P06.2 |
| 관련 전이 | MULE-T015, MULE-T016, MULE-T017, MULE-T018 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 부분 / 전체 미충족 / 동일 글 주소/영상 시간 연결, 목록 위치 재대조, 실제 차감. 삭제 실패 재시도 조건 |
| 입력 완전성 | N/A 후보(확정 아님) / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인 |
| 기존 판정 / 세 기준 모두 충족 | 부분 확인 / 아니오 |
| 공백 후보 묶음 | MULE-G01, MULE-G05 |
| 업무·결과 요약 근거 | [MULE-D](04-evidence.md#workflow-mule-d) · 일부 확인 / [MULE-D](04-evidence.md#crud-result-summary-mule-d) · 일부 확인<br>공백 G08-1979, G08-1980 / G08-1981 |

- M5/M10POST 각 삭제 사례: MULE-T015 → MULE-T016 → MULE-T018 — 삭제 메시지·목록/주소 재조회 보고; 동일 ID·포인트 미확인
- 취소 후보: MULE-T017 — 미실행

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-D-RES01 | 본인 게시글 삭제 및 부가 효과 확인 · M10POST와 M5POST 분리 | MULE-P06, MULE-P06.1, MULE-P06.2, MULE-P03<br>동작 MULE-A015, MULE-A016, MULE-A018<br>전이 MULE-T015, MULE-T016, MULE-T018<br>관련 필드 기록 없음 | 대상 ID 확인→삭제 확인 뒤 같은 주소의 부재 안내 및 동일 범위 목록 부재 확인. 포인트 안내와 실제 잔액 변화는 별개 결과. | description=M04 존재하지 않는 글 화면; M05 다른 스크롤 범위; 삭제 메시지·차감 안내 보고.; support_scope=부분 근거; prior_operation_judgment=부분 확인; case_scope=M10POST 및 M5POST 별도; identity_limit=M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만; request_response_limit=쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인; new_raw_review_this_stage=아니오 | 다른 글의 오류 또는 목록 일부 부재만으로 삭제 확정 금지; 포인트 실제 차감 미확인.<br>M04 주소/ID 없음, 동일 목록 범위 비교 불가 및 실제 포인트 잔액 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [MULE-D-RES01](04-evidence.md#result-mule-d-res01) · 일부 확인<br>공백 G08-1968, G08-1969 |

