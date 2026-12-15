# 힙합플레이야 — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P01 | 대표 홈 | https://hiphopplaya.com/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P01](04-evidence.md#page-hiphopplaya-p01) · 일부 확인 |
| HIPHOPPLAYA-P01.1 | 계정 메뉴 | 부모 HIPHOPPLAYA-P01 · P01 계정 메뉴 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P01.1](04-evidence.md#page-hiphopplaya-p01-1) · 일부 확인 |
| HIPHOPPLAYA-P02 | 로그인 페이지 | https://hiphopplaya.com/g2/bbs/login.php | 로그인 폼 표시 확인 | 기록 없음<br>하위: 기록 없음 | 아이디·비밀번호 로그인 진입 확인. 인증 결과·복귀·전체 필드 규격 미검증. | [HIPHOPPLAYA-P02](04-evidence.md#page-hiphopplaya-p02) · 직접 화면 관측 |
| HIPHOPPLAYA-P03 | 내가 쓴 글 | 부모 HIPHOPPLAYA-P01.1 · P01.1 내가 쓴 글 메뉴만; 진입 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P03](04-evidence.md#page-hiphopplaya-p03) · 일부 확인 |
| HIPHOPPLAYA-P04 | 홍보 게시판 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P04](04-evidence.md#page-hiphopplaya-p04) · 이전 직접 기록(재판독 제한) |
| HIPHOPPLAYA-P04.1 | 로그인 안내 | 부모 HIPHOPPLAYA-P04 · P04 비로그인 글쓰기 안내; 실제 주소/형태 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P04.1](04-evidence.md#page-hiphopplaya-p04-1) · 일부 확인 |
| HIPHOPPLAYA-P05 | 글쓰기 | https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise | 일부 필드 정의 | HIPHOPPLAYA-P05-F01, HIPHOPPLAYA-P05-F02, HIPHOPPLAYA-P05-F03, HIPHOPPLAYA-P05-F04<br>하위: HIPHOPPLAYA-P05.1 | 전체 필드·제약 및 조건별 입력 계약 — 홍보 게시판에 한정; 첨부 설정값 실제 수락/크기 범위·서버 POST 계약·본문 가격 형식 미확인. | [HIPHOPPLAYA-P05](04-evidence.md#page-hiphopplaya-p05) · 일부 확인 |
| HIPHOPPLAYA-P05.1 | 글 옵션·임시저장/불러오기 | 부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구 | 일부 필드 정의 | HIPHOPPLAYA-P05.1-F01, HIPHOPPLAYA-P05.1-F02, HIPHOPPLAYA-P05.1-F03, HIPHOPPLAYA-P05.1-F04, HIPHOPPLAYA-P05.1-F05, HIPHOPPLAYA-P05.1-F06, HIPHOPPLAYA-P05.1-F07, HIPHOPPLAYA-P05.1-F08, HIPHOPPLAYA-P05.1-F09, HIPHOPPLAYA-P05.1-F10, HIPHOPPLAYA-P05.1-F11<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 설문/경고/시리즈 하위 입력 전체·필수 조합과 알림/검색 노출 옵션 실제 효과, 수동 저장·복구 미확인. | [HIPHOPPLAYA-P05.1](04-evidence.md#page-hiphopplaya-p05-1) · 일부 확인 |
| HIPHOPPLAYA-P05.2 | 실명 정보 안내 | 부모 HIPHOPPLAYA-P05 · P05 실명 안내 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 실명 정보 안내 사례; 인증 필수/추가 입력 미확인. | [HIPHOPPLAYA-P05.2](04-evidence.md#page-hiphopplaya-p05-2) · 일부 확인 |
| HIPHOPPLAYA-P06 | 글 보기 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P06](04-evidence.md#page-hiphopplaya-p06) · 직접 근거(일부 속성) · [RAW-014](../SOURCE_INDEX.md#source-raw-014) |
| HIPHOPPLAYA-P06.1 | 삭제 확인 | 부모 HIPHOPPLAYA-P06 · P06 삭제 확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P06.1](04-evidence.md#page-hiphopplaya-p06-1) · 일부 확인 |
| HIPHOPPLAYA-P07 | 수정 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 기존 글 수정 폼 미관측; 신규 폼 동일성 미확인. | [HIPHOPPLAYA-P07](04-evidence.md#page-hiphopplaya-p07) · 미확보 |
| HIPHOPPLAYA-P08 | 글 없음 안내 화면 후보 | 기존 상세 주소 재조회 보고 · 영상 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPPLAYA-P08](04-evidence.md#page-hiphopplaya-p08) · 일부 확인 |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### HIPHOPPLAYA-P05 — 글쓰기

URL/위치: `https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P05-F01 | 카테고리 | 단일 선택 | HTML required/JS 검사 (required_in_record)<br>서버 필수: 미확인 | 음악홍보·구인·홍보; 초기 미선택 | layer=html_report; kind=choices; values=음악홍보, 구인, 홍보; reported_list_complete=예; runtime_enforced=미확인<br>layer=html_report; kind=dom_attributes; required_attribute=예; runtime_enforced=미확인 | HTML name=ca_name; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05-F01](04-evidence.md#field-hiphopplaya-p05-f01) · 간접 근거<br>공백 G08-2038, G08-2039, G08-2040 |
| HIPHOPPLAYA-P05-F02 | 제목 | 문자열 | HTML required (required_in_record)<br>서버 필수: 미확인 | maxlength 없음; 서버 길이 미확인 | layer=html_report; kind=dom_attributes; required_attribute=예; runtime_enforced=미확인 | HTML name=wr_subject; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05-F02](04-evidence.md#field-hiphopplaya-p05-f02) · 간접 근거<br>공백 G08-2041, G08-2042, G08-2043, G08-2044 |
| HIPHOPPLAYA-P05-F03 | 본문 | HTML | JS 공란 검사 (required_in_record)<br>서버 필수: 미확인 | TinyMCE; 공백 제거 후 공란이면 차단; 길이 미확인 | 기록 없음 | HTML name=wr_content; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05-F03](04-evidence.md#field-hiphopplaya-p05-f03) · 간접 근거<br>공백 G08-2045, G08-2046, G08-2047, G08-2048 |
| HIPHOPPLAYA-P05-F04 | 첨부 | 파일 | 미확인 (unknown)<br>서버 필수: 미확인 | HTML 설정값 200개/300MB(314572800 bytes); 실제 수락·동영상 조건 미확인 | layer=html_report; kind=upload_config; max_count=200; max_size_bytes=314572800; scope_of_size=not_established; runtime_enforced=미확인 | 편집기 업로드; 별도 file 입력 없음 보고 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05-F04](04-evidence.md#field-hiphopplaya-p05-f04) · 간접 근거<br>공백 G08-2049, G08-2050, G08-2051, G08-2052 |

### HIPHOPPLAYA-P05.1 — 글 옵션·임시저장/불러오기

URL/위치: `부모 HIPHOPPLAYA-P05 · P05 글 옵션·임시저장 도구`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P05.1-F01 | 설문조사 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택 | 기록 없음 | HTML name=do_poll; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F01](04-evidence.md#field-hiphopplaya-p05-1-f01) · 간접 근거<br>공백 G08-2053, G08-2054, G08-2055 |
| HIPHOPPLAYA-P05.1-F02 | 경고문구 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택 | 기록 없음 | HTML name=warning_checkbox; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F02](04-evidence.md#field-hiphopplaya-p05-1-f02) · 간접 근거<br>공백 G08-2056, G08-2057, G08-2058 |
| HIPHOPPLAYA-P05.1-F03 | 시리즈 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택 | 기록 없음 | HTML name=series_open; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F03](04-evidence.md#field-hiphopplaya-p05-1-f03) · 간접 근거<br>공백 G08-2059, G08-2060, G08-2061 |
| HIPHOPPLAYA-P05.1-F04 | 구독자 알림방지 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택; R04 선택 관측, 실제 효과 미확인 | 기록 없음 | HTML name=no_push; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS/화면 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F04](04-evidence.md#field-hiphopplaya-p05-1-f04) · 간접 근거<br>공백 G08-2062, G08-2063, G08-2064, G08-2065 |
| HIPHOPPLAYA-P05.1-F05 | 검색엔진 노출방지 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택; R04 선택 관측, 실제 효과 미확인 | 기록 없음 | HTML name=member_only; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS/화면 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F05](04-evidence.md#field-hiphopplaya-p05-1-f05) · 간접 근거<br>공백 G08-2066, G08-2067, G08-2068, G08-2069 |
| HIPHOPPLAYA-P05.1-F06 | 경고문구 종류 | 단일 선택 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 경고문구 옵션 하위; 스포일러·혐오자료·후방 주의 | layer=html_report; kind=choices; values=스포일러, 혐오자료, 후방 주의; reported_list_complete=예; runtime_enforced=미확인<br>layer=html_report; kind=visibility; when=경고문구 활성; runtime_enforced=미확인 | HTML name=wr_8; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F06](04-evidence.md#field-hiphopplaya-p05-1-f06) · 간접 근거<br>공백 G08-2070, G08-2071, G08-2072, G08-2073 |
| HIPHOPPLAYA-P05.1-F07 | 설문 질문 | 문자열 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 설문 활성 시 | layer=html_report; kind=visibility; when=설문 활성; runtime_enforced=미확인 | HTML name=wr_9; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F07](04-evidence.md#field-hiphopplaya-p05-1-f07) · 간접 근거<br>공백 G08-2074, G08-2075, G08-2076, G08-2077 |
| HIPHOPPLAYA-P05.1-F08 | 설문 기간 | 숫자 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 기본 15, maxlength=2, 최대 30일 안내 | layer=ui_report; kind=numeric_range; unit=days; max=30; runtime_enforced=미확인<br>layer=html_report; kind=length; unit=characters; max=2; runtime_enforced=미확인<br>layer=html_report; kind=default; value=15; runtime_enforced=미확인<br>layer=html_report; kind=visibility; when=설문 활성; runtime_enforced=미확인 | HTML name=PollTime; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F08](04-evidence.md#field-hiphopplaya-p05-1-f08) · 간접 근거<br>공백 G08-2078, G08-2079, G08-2080, G08-2081 |
| HIPHOPPLAYA-P05.1-F09 | 재투표 허용 | 체크 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 설문 활성 시 | layer=html_report; kind=visibility; when=설문 활성; runtime_enforced=미확인 | HTML name=allowRePoll; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F09](04-evidence.md#field-hiphopplaya-p05-1-f09) · 간접 근거<br>공백 G08-2082, G08-2083, G08-2084, G08-2085 |
| HIPHOPPLAYA-P05.1-F10 | 복수 투표 | 체크 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 설문 활성 시 | layer=html_report; kind=visibility; when=설문 활성; runtime_enforced=미확인 | HTML name=multiPoll; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F10](04-evidence.md#field-hiphopplaya-p05-1-f10) · 간접 근거<br>공백 G08-2086, G08-2087, G08-2088, G08-2089 |
| HIPHOPPLAYA-P05.1-F11 | 시리즈 제목 | 문자열 | 조건부 미확인 (conditional_or_unresolved)<br>서버 필수: 미확인 | 시리즈 활성 시 | layer=html_report; kind=visibility; when=시리즈 활성; runtime_enforced=미확인 | HTML name=wr_trackback; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPPLAYA-P05.1-F11](04-evidence.md#field-hiphopplaya-p05-1-f11) · 간접 근거<br>공백 G08-2090, G08-2091, G08-2092, G08-2093 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P05.1#cross_rule:1 | HIPHOPPLAYA-P05.1 | HIPHOPPLAYA-P05.1-F01 설문조사<br>HIPHOPPLAYA-P05.1-F02 경고문구<br>HIPHOPPLAYA-P05.1-F03 시리즈<br>HIPHOPPLAYA-P05.1-F06 경고문구 종류<br>HIPHOPPLAYA-P05.1-F07 설문 질문<br>HIPHOPPLAYA-P05.1-F08 설문 기간<br>HIPHOPPLAYA-P05.1-F09 재투표 허용<br>HIPHOPPLAYA-P05.1-F10 복수 투표<br>HIPHOPPLAYA-P05.1-F11 시리즈 제목 | 설문·경고·시리즈 선택별 하위 폼; 필수 조합/저장 미확인 | HIPHOPPLAYA-A010 옵션 체크·하위 입력 | observed_or_reported_partial / 서버 집행 미확인 | [HIPHOPPLAYA-P05.1#cross_rule:1](04-evidence.md#cross-field-hiphopplaya-p05-1-cross-rule-1) · 일부 확인<br>공백 G08-2094 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
- 등록 직후 실명 정보 안내창은 입력 폼의 필드가 아니라 제출 후 표시된 UI 안내다. 확인을 누른 뒤 같은 시연 글 상세로 이동한 화면은 있으나 실명·계좌값 입력 또는 계정 정보 저장은 관측되지 않았다([HIPHOPPLAYA-T012–T013](04-evidence.md#transition-hiphopplaya-t012)).

- 설문 활성 시 선택지 반복 입력 후보(`pollOptions[]`)가 정적 분석에 있다. 화면의 최소·최대 개수와 설문 필수 조합은 미확인이다. 공식 편집기 안내의 300MB·60초 표기는 실제 업로드 허용 범위와 구분한다. [교차 근거](04-evidence.md#보완-요청-재검토)

2026-12-15 직접 열람: 홍보 목록의 글쓰기를 눌러 기존 로그인 세션에서 신규 작성 폼에 도달했다. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
