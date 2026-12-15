# 힙합LE — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-P01 | 대표 홈 | https://hiphople.com/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P01](04-evidence.md#page-hiphople-p01) · 일부 확인 |
| HIPHOPLE-P02 | 권한 오류 화면의 로그인 창 | https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 로그인 폼 표시 확인 | 기록 없음<br>하위: 기록 없음 | 아이디·비밀번호 로그인 진입 확인. 인증 결과·복귀·전체 필드 규격 미검증. | [HIPHOPLE-P02](04-evidence.md#page-hiphople-p02) · 직접 화면 관측 |
| HIPHOPLE-P03 | 거래·장터 | 부모 HIPHOPLE-P01 · P01 거래·장터 메뉴 및 레슨 탭 영상; 홈 출발 실제 전이 별도 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P03](04-evidence.md#page-hiphople-p03) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P04 | 레슨 목록 | https://hiphople.com/market/category/27718911 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P04](04-evidence.md#page-hiphople-p04) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P05 | 쓰기 | https://hiphople.com/index.php?mid=market&act=dispBoardWrite | 일부 필드 정의 | HIPHOPLE-P05-F01, HIPHOPLE-P05-F02, HIPHOPLE-P05-F03, HIPHOPLE-P05-F04, HIPHOPLE-P05-F05, HIPHOPLE-P05-F06, HIPHOPLE-P05-F07<br>하위: HIPHOPLE-P05.2 | 전체 필드·제약 및 조건별 입력 계약 — 장터 레슨 쓰기 폼; 파일 허용 실제 결과·공개 범위 서버 처리·숨은 자동저장 상태·서버 POST 미확인. | [HIPHOPLE-P05](04-evidence.md#page-hiphople-p05) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P05.1 | 자동 저장 복구 확인 | 부모 HIPHOPLE-P05 · P05 자동저장 복구 확인창 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 자동저장 복구 확인창; 실제 복구/취소 미확인; 숨은 상태는 사용자 입력 아님. | [HIPHOPLE-P05.1](04-evidence.md#page-hiphople-p05-1) · 일부 확인 |
| HIPHOPLE-P05.2 | 분류·가격 표시 | 부모 HIPHOPLE-P05 · P05 분류·가격 표시 | 일부 필드 정의 | HIPHOPLE-P05.2-F01, HIPHOPLE-P05.2-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 레슨 목록 진입과 직접 진입의 초기 분류 차이; 가격은 문자열. 분류 없음 및 가격 공란 서버 수용 미확인. | [HIPHOPLE-P05.2](04-evidence.md#page-hiphople-p05-2) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P06 | 게시글 상세 | https://hiphople.com/market/{글번호} | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P06](04-evidence.md#page-hiphople-p06) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P07 | 수정 화면 | https://hiphople.com/index.php?search_target=nick_name&search_keyword={작성자검색값}&mid=market&document_srl={글번호}&act=dispBoardWrite | 일부 확인 · 직접 열람 | 신규 정의 중 화면상 공통으로 확인된 참조: HIPHOPLE-P05-F01 제목, HIPHOPLE-P05-F03 첨부 입력, HIPHOPLE-P05-F04 태그, HIPHOPLE-P05.2-F01 분류, HIPHOPLE-P05.2-F02 가격. 신규 제약의 수정 폼 적용은 별도 확인.<br>하위: 기록 없음 | 직접 신규 폼에서 제목·가격·태그가 비어 있었고 수정 폼에서는 레슨 분류·제목·가격·태그가 채워져 있었다. 양쪽에 `category_srl`, `title`, `extra_vars1`, `Filedata`, `tags`가 보였으며 수정에서도 버튼 표시는 `등록`이었다. 가격·제목의 HTML required는 없었다. 실제 제출 필수성, 편집기 본문 값과 첨부 유지·삭제·서버 저장 결과는 미검증. | [HIPHOPLE-P07](04-evidence.md#page-hiphople-p07) · 직접 화면 관측 |
| HIPHOPLE-P08 | 삭제 확인 | 부모 HIPHOPLE-P06 · P06 삭제 버튼→별도 확인 화면 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P08](04-evidence.md#page-hiphople-p08) · 직접 근거(일부 속성) · [RAW-015](../SOURCE_INDEX.md#source-raw-015) |
| HIPHOPLE-P09 | 회원 정보 | 부모 HIPHOPLE-P01 · P01 회원 정보 화면 확보; 홈에서 진입 경로 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P09](04-evidence.md#page-hiphople-p09) · 일부 확인 |
| HIPHOPLE-P10 | 작성 글 | 부모 HIPHOPLE-P09 · P09 작성 글 선택 보고; 상위 주소 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P10](04-evidence.md#page-hiphople-p10) · 이전 직접 기록(재판독 제한) |
| HIPHOPLE-P11 | 글 부재 안내 화면 후보 | 부모 HIPHOPLE-P06 · P06 동일 글 주소 및 P04 목록 재조회 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [HIPHOPLE-P11](04-evidence.md#page-hiphople-p11) · 일부 확인 |
| HIPHOPLE-P05.3 | 편집기 자동 저장 안내 | P05 → 편집기 자동 저장 안내 / 부모 후보 HIPHOPLE-P05 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 자동 저장 안내 표시, 실제 자동저장·복원·수동 저장 미확인. 숨은 상태 필드는 사용자 입력이 아님. | [HIPHOPLE-P05.3](04-evidence.md#page-candidate-hiphople-p05-3) · 일부 확인 |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### HIPHOPLE-P05 — 쓰기

URL/위치: `https://hiphople.com/index.php?mid=market&act=dispBoardWrite`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-P05-F01 | 제목 | 문자열 | JS required (required_in_record)<br>서버 필수: 미확인 | 1~250자 JS; DOM maxlength/required 없음 | layer=js_report; kind=length; unit=characters; min=1; max=250; runtime_enforced=미확인<br>layer=html_report; kind=dom_attributes; required_attribute=아니오; maxlength_attribute=미확인; runtime_enforced=미확인 | HTML name=title; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F01](04-evidence.md#field-hiphople-p05-f01) · 간접 근거<br>공백 G08-2263, G08-2264, G08-2265 |
| HIPHOPLE-P05-F02 | 본문 | HTML | JS required (required_in_record)<br>서버 필수: 미확인 | CKEditor; 길이 미확인 | 기록 없음 | HTML name=content(숨은 필드); 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F02](04-evidence.md#field-hiphople-p05-f02) · 간접 근거<br>공백 G08-2266, G08-2267, G08-2268, G08-2269 |
| HIPHOPLE-P05-F03 | 사진 및 파일 첨부 | 파일 배열 | 미확인 (unknown)<br>서버 필수: 미확인 | 선택 즉시 업로드 설정; 장터 10MB/파일·20MB 합계 R04 응답 보고; accept 없음, 실제 거부 미확인 | layer=r04_response_report; kind=file_size; max=10; unit=MB; scope=per_file_market; runtime_enforced=미확인<br>layer=r04_response_report; kind=file_size; max=20; unit=MB; scope=total_market; runtime_enforced=미확인 | HTML name=Filedata multiple data-auto-upload=true; 실제 POST 미확인 | reported_not_runtime_verified | HTML/응답 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F03](04-evidence.md#field-hiphople-p05-f03) · 간접 근거<br>공백 G08-2270, G08-2271, G08-2272, G08-2273, G08-2274 |
| HIPHOPLE-P05-F04 | 태그 | 문자열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 쉼표 구분; 길이/개수 미확인 | 기록 없음 | HTML name=tags; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F04](04-evidence.md#field-hiphople-p05-f04) · 간접 근거<br>공백 G08-2275, G08-2276, G08-2277, G08-2278 |
| HIPHOPLE-P05-F05 | 엮인글 허용 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택 | 기록 없음 | HTML name=allow_trackback; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F05](04-evidence.md#field-hiphople-p05-f05) · 간접 근거<br>공백 G08-2279, G08-2280, G08-2281 |
| HIPHOPLE-P05-F06 | 알림 | 체크 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 기본 미선택 | 기록 없음 | HTML name=notify_message; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F06](04-evidence.md#field-hiphople-p05-f06) · 간접 근거<br>공백 G08-2282, G08-2283, G08-2284 |
| HIPHOPLE-P05-F07 | 공개 범위 | 단일 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | PUBLIC 하나, 기본 선택 | layer=html_report; kind=choices; values=PUBLIC; reported_list_complete=예; runtime_enforced=미확인 | HTML name=status; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05-F07](04-evidence.md#field-hiphople-p05-f07) · 간접 근거<br>공백 G08-2285, G08-2286, G08-2287, G08-2288 |

### HIPHOPLE-P05.2 — 분류·가격 표시

URL/위치: `부모 HIPHOPLE-P05 · P05 분류·가격 표시`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-P05.2-F01 | 분류 | 선택 | JS required (required_in_record)<br>서버 필수: 미확인 | 분류 없음·판매·구매·레슨·믹스마스터·영상·아트워크·디자인·장소·구인구직·기타; 레슨 목록 진입 시 레슨, 직접 진입 시 분류 없음; 서버 거부 미확인 | layer=html_report; kind=choices; values=분류 없음, 판매, 구매, 레슨, 믹스마스터, 영상, 아트워크, 디자인, 장소, 구인구직, 기타; reported_list_complete=예; runtime_enforced=미확인 | HTML name=category_srl; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS/화면 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05.2-F01](04-evidence.md#field-hiphople-p05-2-f01) · 간접 근거<br>공백 G08-2289, G08-2290, G08-2291, G08-2292 |
| HIPHOPLE-P05.2-F02 | 가격 | 문자열 | 필수 검사 대상 아님 (not_in_client_required_check)<br>서버 필수: 미확인 | 숫자·문자·쉼표 혼합 입력 관측; 공란·서버 검사 미확인 | 기록 없음 | HTML name=extra_vars1; 실제 POST 미확인 | reported_not_runtime_verified | HTML/JS/화면 보고<br>서버 수락 검증: 아니오 | [HIPHOPLE-P05.2-F02](04-evidence.md#field-hiphople-p05-2-f02) · 간접 근거<br>공백 G08-2293, G08-2294, G08-2295, G08-2296, G08-2297 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| HIPHOPLE-P05.2#cross_rule:1 | HIPHOPLE-P05.2 | HIPHOPLE-P05.2-F01 분류<br>HIPHOPLE-P05.2-F02 가격 | 레슨 목록에서 진입 시 레슨, 직접 진입 시 분류 없음; 두 사례 모두 가격 칸 표시 | HIPHOPLE-A011 레슨 분류 선택·가격 문자열 입력 | observed_or_reported_partial / 서버 집행 미확인 | [HIPHOPLE-P05.2#cross_rule:1](04-evidence.md#cross-field-hiphople-p05-2-cross-rule-1) · 일부 확인<br>공백 G08-2298 |
| HIPHOPLE-P05.1#cross_rule:2 | HIPHOPLE-P05.1 | 필드 ID 미정/상태 조건 | 이전 자동 저장본이 있는 경우 복구 확인; 실제 복원 미확인 | HIPHOPLE-A007 확인 또는 취소 | observed_or_reported_partial / 서버 집행 미확인 | [HIPHOPLE-P05.1#cross_rule:2](04-evidence.md#cross-field-hiphople-p05-1-cross-rule-2) · 일부 확인<br>공백 G08-2299 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
- 동일 계정·유사 게시물의 간격은 장터 고정 공지의 **2일 정정**을 안내 기준으로 기록한다. 상세 하단에는 3일 문구가 남아 있다. 가입 안내의 **신청일로부터 6일째**는 별도의 계정 준비 조건이다. 서버 기산점·제한 적용은 미확인이다. [교차 근거](04-evidence.md#보완-요청-재검토)
- 자동저장 안내와 복구 확인창은 별도 `L5AUTO` 사례다. 확인/취소 후 복원값·지속성은 관측되지 않았으며, 이를 신규 등록이나 기존 글 수정으로 간주하지 않는다([HIPHOPLE-T006–T009](04-evidence.md#transition-hiphople-t006), [HIPHOPLE-C-RES03](04-evidence.md#result-hiphople-c-res03)).

- 작성 글 목록의 제목 검색 기준·검색어 입력·검색 버튼·페이지 선택은 조회 범위에 영향을 주는 기존 후보 `V07-06`이다. 표시를 확인했으며 검색 실행이나 전체 페이지 검증은 하지 않았다. [교차 근거](04-evidence.md#보완-요청-재검토)

2026-12-15 직접 열람: 거래·장터 ‘내가 쓴 글’ 검색 결과에서 본인 레슨 글을 열고 수정 선택. 상세 경로의 글 번호와 수정 URL의 document_srl 일치 확인. [경로·입력 대조 근거](04-evidence.md#live-form-observation)
