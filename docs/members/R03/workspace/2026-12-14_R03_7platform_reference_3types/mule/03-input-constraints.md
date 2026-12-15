# 뮬 — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-P01 | 대표 홈 | https://www.mule.co.kr/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [MULE-P01](04-evidence.md#page-mule-p01) · 일부 확인 |
| MULE-P02 | 개인레슨 목록의 로그인 창 | https://www.mule.co.kr/bbs/info/lesson | 로그인 폼 표시 확인 | 기록 없음<br>하위: 기록 없음 | 아이디·비밀번호 로그인 진입 확인. 인증 결과·복귀·전체 필드 규격 미검증. | [MULE-P02](04-evidence.md#page-mule-p02) · 직접 화면 관측 |
| MULE-P03 | 개인레슨 게시판 | https://www.mule.co.kr/bbs/info/lesson | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [MULE-P03](04-evidence.md#page-mule-p03) · 이전 직접 기록(재판독 제한) |
| MULE-P04 | 개인레슨 글 작성하기 | https://www.mule.co.kr/bbs/info/lesson?v=w | 일부 필드 정의 | MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11, MULE-P04-F12<br>하위: MULE-P04.1 | 전체 필드·제약 및 조건별 입력 계약 — 실제 쓰기 요청 원문·서버 제약 미확보. 가격 0/1000 단위는 DOM 속성, 전화·외부 이미지 제약은 JS 보고. | [MULE-P04](04-evidence.md#page-mule-p04) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-003](../SOURCE_INDEX.md#source-raw-003), [RAW-005](../SOURCE_INDEX.md#source-raw-005) |
| MULE-P04.1 | 주소검색 | 부모 MULE-P04 · P04 주소검색 영역 | 일부 필드 정의 | MULE-P04.1-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 주소검색 팝업 원본 오연결 정정; 검색/취소 보고만, 결과 선택/반영·저장 미확인. | [MULE-P04.1](04-evidence.md#page-mule-p04-1) · 일부 확인 |
| MULE-P05 | 프리미엄 결제 | https://www.mule.co.kr/premium/lesson/{글번호} | 별도 범위 미결 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 프리미엄 1주 5,500원 표시 및 무료 분기 보고. 결제 입력 폼/전체 상품·요금 미관측; 결제 실행 금지. | [MULE-P05](04-evidence.md#page-mule-p05) · 일부 확인 |
| MULE-P06 | 게시글 상세 | https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [MULE-P06](04-evidence.md#page-mule-p06) · 이전 직접 기록(재판독 제한) |
| MULE-P06.1 | 삭제 확인 | 부모 MULE-P06 · P06 삭제 확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 포인트 차감 안내의 실제 잔액/비용 및 취소 분기 미확인; 확인/취소는 동작으로 다룸. | [MULE-P06.1](04-evidence.md#page-mule-p06-1) · 일부 확인 |
| MULE-P06.2 | 삭제 결과 안내 후보 | 부모 MULE-P06 · P06 동일 글 주소 재조회 및 P03 목록 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [MULE-P06.2](04-evidence.md#page-mule-p06-2) · 이전 직접 기록(재판독 제한) |
| MULE-P07 | 수정 화면 | https://www.mule.co.kr/bbs/info/lesson?idx={글번호}&…&v=w | 일부 확인 · 직접 열람 | 신규 정의 중 화면상 공통으로 확인된 참조: MULE-P04-F01 구분, F02 지역, F05 전화번호, F07 수강료, F08 메인사진 입력, F10 제목, F11 본문. 신규 제약의 수정 폼 적용은 별도 확인.<br>하위: 기록 없음 | 신규와 수정 모두 구분·지역·수강료·제목·본문 영역을 표시했다. 신규 수강료의 DOM은 min=0, step=1000이고 제목·구분은 HTML required 속성이 없었다. 신규에는 약관 동의 표시가 있었고, 수정에서는 해당 표시를 찾지 못했다. 수정 폼에는 기존 구분·제목·본문·수강료가 채워져 있었다. 수정에서 약관 검증이 면제되는지, 업로드 규격 및 저장 결과는 미확인. | [MULE-P07](04-evidence.md#page-mule-p07) · 직접 화면 관측 |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### MULE-P04 — 개인레슨 글 작성하기

URL/위치: `https://www.mule.co.kr/bbs/info/lesson?v=w`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-P04-F01 | 구분 | 선택 | 화면 별표; DOM required 없음 (required_in_record)<br>서버 필수: 미확인 | 기타레슨·베이스레슨·드럼레슨·이론/작편곡·보컬레슨·음향/믹싱/미디·건반/피아노·교환레슨·그외; 초기 빈 값(필수선택) | layer=dom; kind=choices; values=기타레슨, 베이스레슨, 드럼레슨, 이론/작편곡, 보컬레슨, 음향/믹싱/미디, 건반/피아노, 교환레슨, 그외; reported_list_complete=예; runtime_enforced=미확인<br>layer=dom; kind=dom_attributes; required_attribute=아니오; runtime_enforced=미확인 | DOM id=input-category; 실제 쓰기 키 미확인 | reported_not_runtime_verified | DOM 추출/화면 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F01](04-evidence.md#field-mule-p04-f01) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1837, G08-1838, G08-1839 |
| MULE-P04-F02 | 지역 | 선택 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 무관·서울·광주·대구·대전·부산·울산·인천·경기·강원·경남·경북·전남·전북·충남·충북·제주; 세종 없음; 기본 무관 | layer=dom; kind=choices; values=무관, 서울, 광주, 대구, 대전, 부산, 울산, 인천, 경기, 강원, 경남, 경북, 전남, 전북, 충남, 충북, 제주; reported_list_complete=예; runtime_enforced=미확인 | 미확인 | unknown | DOM 추출/화면 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F02](04-evidence.md#field-mule-p04-f02) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1840, G08-1841, G08-1842 |
| MULE-P04-F03 | 주소 | 주소 검색 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 등록 시 지도 표시 안내; 결과 반영/저장 미확인 | 기록 없음 | 미확인 | unknown | 화면/DOM 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F03](04-evidence.md#field-mule-p04-f03) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1843, G08-1844, G08-1845, G08-1846 |
| MULE-P04-F04 | 홈페이지 | URL | 선택 (optional_in_record)<br>서버 필수: 미확인 | 프로토콜 포함 전체 경로 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [MULE-P04-F04](04-evidence.md#field-mule-p04-f04) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1847, G08-1848, G08-1849 |
| MULE-P04-F05 | 전화번호 | 문자열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 9~11자리, 0504 안심번호 불가 JS 보고; 서버 검증 및 비노출 효과 미확인 | layer=js_report; kind=length; unit=characters; min=9; max=11; runtime_enforced=미확인<br>layer=js_report; kind=disallowed_prefix_or_type; value=0504 안심번호; runtime_enforced=미확인 | DOM input type=tel id=input-sell-tel | reported_not_runtime_verified | DOM 추출/JS 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F05](04-evidence.md#field-mule-p04-f05) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1850, G08-1851, G08-1852 |
| MULE-P04-F06 | 팩스 | 문자열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 전화/팩스 각각 적용 규칙 재확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [MULE-P04-F06](04-evidence.md#field-mule-p04-f06) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1853, G08-1854, G08-1855, G08-1856 |
| MULE-P04-F07 | 수강료 | 숫자 | 미확인 (unknown)<br>서버 필수: 미확인 | DOM min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 공란/서버 집행 미확인 | layer=dom; kind=numeric_range; unit=KRW; min=0; step=1000; runtime_enforced=미확인<br>layer=dom; kind=dom_attributes; type=number; max_attribute=미확인; runtime_enforced=미확인 | DOM input type=number; 실제 쓰기 키 미확인 | reported_not_runtime_verified | DOM 추출/화면 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F07](04-evidence.md#field-mule-p04-f07) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1857, G08-1858, G08-1859, G08-1860, G08-1861 |
| MULE-P04-F08 | 메인사진 | 파일 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내; accept 없음 보고, 파일 규격 미확인 | 기록 없음 | DOM id=input-main-img; 실제 쓰기 키 미확인 | reported_not_runtime_verified | DOM 추출/화면 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F08](04-evidence.md#field-mule-p04-f08) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1862, G08-1863, G08-1864, G08-1865 |
| MULE-P04-F09 | 사운드클라우드 | URL | 선택 (optional_in_record)<br>서버 필수: 미확인 | 전체 경로 안내; 형식·삽입 결과 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [MULE-P04-F09](04-evidence.md#field-mule-p04-f09) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1866, G08-1867, G08-1868, G08-1869 |
| MULE-P04-F10 | 제목 | 문자열 | 화면 별표; DOM required/maxlength 없음 (required_in_record)<br>서버 필수: 미확인 | 길이 및 서버 제약 미확인 | layer=dom; kind=dom_attributes; required_attribute=아니오; runtime_enforced=미확인 | DOM id=input-title; 실제 쓰기 키 미확인 | reported_not_runtime_verified | DOM 추출/화면 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F10](04-evidence.md#field-mule-p04-f10) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1870, G08-1871, G08-1872, G08-1873 |
| MULE-P04-F11 | 본문 | HTML | 미확인 (unknown)<br>서버 필수: 미확인 | 외부 이미지 주소 금지 JS 보고; 길이/첨부 미확인 | 기록 없음 | DOM contenteditable=true role=textbox; 실제 쓰기 키 미확인 | reported_not_runtime_verified | DOM/JS 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F11](04-evidence.md#field-mule-p04-f11) · 직접 근거(일부 속성) · [RAW-002](../SOURCE_INDEX.md#source-raw-002), [RAW-005](../SOURCE_INDEX.md#source-raw-005)<br>공백 G08-1874, G08-1875, G08-1876, G08-1877, G08-1878 |
| MULE-P04-F12 | 약관 동의 | 체크 | 화면 필수 (required_in_record)<br>서버 필수: 미확인 | 미동의 거부 실제 결과 미확인 | 기록 없음 | R05 사용자 정의 div.check-box; 실제 쓰기 키 미확인 | reported_not_runtime_verified | 화면/JS 보고<br>서버 수락 검증: 아니오 | [MULE-P04-F12](04-evidence.md#field-mule-p04-f12) · 간접 근거<br>공백 G08-1879, G08-1880, G08-1881, G08-1882 |

### MULE-P04.1 — 주소검색

URL/위치: `부모 MULE-P04 · P04 주소검색 영역`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MULE-P04.1-F01 | 도로명주소·건물명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 검색 조건/결과 선택 후 반영 미확인 | 기록 없음 | DOM id=search-map-text | reported_not_runtime_verified | R05 Elements/행동 보고; 스크린샷 X 유지<br>서버 수락 검증: 아니오 | [MULE-P04.1-F01](04-evidence.md#field-mule-p04-1-f01) · 간접 근거<br>공백 G08-1883, G08-1884, G08-1885, G08-1886 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| MULE-P04#cross_rule:1 | MULE-P04 | MULE-P04-F01 구분<br>MULE-P04-F02 지역<br>MULE-P04-F03 주소<br>MULE-P04-F04 홈페이지<br>MULE-P04-F05 전화번호<br>MULE-P04-F06 팩스<br>MULE-P04-F07 수강료<br>MULE-P04-F08 메인사진<br>MULE-P04-F09 사운드클라우드<br>MULE-P04-F10 제목<br>MULE-P04-F11 본문<br>MULE-P04-F12 약관 동의 | 별표와 DOM required 미표시는 구분; 메인사진 없으면 본문 첫 이미지 사용 안내; 서버 적용 미확인 | MULE-A004 구분·지역·내용·가격 등 입력 및 약관 동의<br>MULE-A008 입력·약관 동의 후 저장 | observed_or_reported_partial / 서버 집행 미확인 | [MULE-P04#cross_rule:1](04-evidence.md#cross-field-mule-p04-cross-rule-1) · 직접 근거(일부 속성; 이전 직접 판독 연결 보강)<br>공백 G08-1887 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
- 글쓰기 화면의 `작성 100P, 추천 50P`는 화면 표시이며 게시·추천 시 실제 잔액 변화를 확인한 근거가 아니다. 삭제 확인창의 `삭제시 포인트 100점과 추천당 50점이 차감됩니다` 역시 안내 문구와 실제 차감을 구분한다([MULE-T008–T016](04-evidence.md#transition-mule-t016)). 무료 게시 사례는 프리미엄 화면에서 `유료서비스 이용안함`을 선택한 분기이며, 유료 결제·가격 결과는 조사하지 않았다.

- 본문 편집기의 이미지 30MB 안내와 동영상 URL 입력은 R02의 별도 화면 기록이다. 메인사진 규격·첨부 서버 검증 및 본문과 메인사진의 대체 조건은 별도로 확인해야 한다. [교차 근거](04-evidence.md#보완-요청-재검토)

2026-12-15 직접 열람: 본인 글 상세에서 수정 선택. 상세와 수정 URL의 idx 일치 확인. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
