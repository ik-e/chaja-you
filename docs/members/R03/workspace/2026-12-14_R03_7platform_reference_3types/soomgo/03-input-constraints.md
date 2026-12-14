# 숨고 — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P01 | 대표 홈 | https://soomgo.com/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P01](04-evidence.md#page-soomgo-p01) · 일부 확인 |
| SOOMGO-P01.1 | 고수 계정 메뉴 | 부모 SOOMGO-P01 · P01 고수 계정 메뉴 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P01.1](04-evidence.md#page-soomgo-p01-1) · 일부 확인 |
| SOOMGO-P02 | 로그인 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 실제 로그인/복귀 입력 및 권한별 제한 미확인. | [SOOMGO-P02](04-evidence.md#page-soomgo-p02) · 미확보 |
| SOOMGO-P03 | 고객 모드 홈 | 부모 SOOMGO-P01.1 · P01.1 고객 전환(11/24) | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P03](04-evidence.md#page-soomgo-p03) · 일부 확인 |
| SOOMGO-P03.1 | 고객 계정 메뉴 | 부모 SOOMGO-P03 · P03 고객 계정 메뉴 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P03.1](04-evidence.md#page-soomgo-p03-1) · 이전 직접 기록(재판독 제한) |
| SOOMGO-P04 | 최초 고수 준비 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 최초 고수 등록 전체 양식·본인인증 전후 및 필수 준비 미관측. | [SOOMGO-P04](04-evidence.md#page-soomgo-p04) · 미확보 |
| SOOMGO-P05 | 고수 요청·견적 홈 | 부모 SOOMGO-P03.1 · P03.1 고수 전환(11/24) | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P05](04-evidence.md#page-soomgo-p05) · 직접 근거(일부 속성) · [RAW-008](../SOURCE_INDEX.md#source-raw-008) |
| SOOMGO-P06 | 고수 프로필 | https://soomgo.com/profile | 하위 폼 참조 | 기록 없음<br>하위: SOOMGO-P06.1, SOOMGO-P06.2, SOOMGO-P06.3, SOOMGO-P06.4, SOOMGO-P06.5, SOOMGO-P06.6 | 전체 필드·제약 및 조건별 입력 계약 — 프로필 자체 가격 없음은 관측 범위 한정. 대표/일반 서비스 및 마켓 가격 자원 별개. | [SOOMGO-P06](04-evidence.md#page-soomgo-p06) · 직접 근거(일부 속성) · [RAW-009](../SOURCE_INDEX.md#source-raw-009) |
| SOOMGO-P06.1 | 내 소개 편집 | 부모 SOOMGO-P06 · P06 내 소개 편집 | 일부 필드 정의 | SOOMGO-P06.1-F01, SOOMGO-P06.1-F02, SOOMGO-P06.1-F03, SOOMGO-P06.1-F04, SOOMGO-P06.1-F05, SOOMGO-P06.1-F06, SOOMGO-P06.1-F07, SOOMGO-P06.1-F08, SOOMGO-P06.1-F09, SOOMGO-P06.1-F10, SOOMGO-P06.1-F11<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 각 필수 여부·직원수 전체 선택지·URL 형식·시간 조합 검증 및 실제 저장 원문 미확보. | [SOOMGO-P06.1](04-evidence.md#page-soomgo-p06-1) · 일부 확인 |
| SOOMGO-P06.2 | 서비스 상세 설명 | 부모 SOOMGO-P06 · P06 서비스 상세 설명 | 일부 필드 정의 | SOOMGO-P06.2-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [SOOMGO-P06.2](04-evidence.md#page-soomgo-p06-2) · 이전 직접 기록(재판독 제한) |
| SOOMGO-P06.3 | 경력 | 부모 SOOMGO-P06 · P06 경력 편집 | 일부 필드 정의 | SOOMGO-P06.3-F01, SOOMGO-P06.3-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 경력 0/10 카운터만; 이력 상세 폼·범위·첨부 미확인. | [SOOMGO-P06.3](04-evidence.md#page-soomgo-p06-3) · 일부 확인 |
| SOOMGO-P06.4 | 활동 지역·범위 | 부모 SOOMGO-P06 · P06 활동 지역·범위 | 일부 필드 정의 | SOOMGO-P06.4-F01, SOOMGO-P06.4-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 지역 편집 팝업 원본 오연결 정정; 활동 반경 정확 옵션·주소 저장 미확인. | [SOOMGO-P06.4](04-evidence.md#page-soomgo-p06-4) · 일부 확인 |
| SOOMGO-P06.5 | 포트폴리오 | 부모 SOOMGO-P06 · P06 포트폴리오 진입; 별도 주소 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 포트폴리오 팝업 관측 있으나 전체 필드/파일 한도 미확인. | [SOOMGO-P06.5](04-evidence.md#page-soomgo-p06-5) · 직접 근거(일부 속성) · [RAW-009](../SOURCE_INDEX.md#source-raw-009) |
| SOOMGO-P06.6 | 기타 프로필 구역 | 부모 SOOMGO-P06 · P06 기타 구역 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 학력/사진·동영상/질문답변/본인인증/사업자·자격증/결제·정산/세금계산서/대표 서비스 등 하위 구역 전체 입력 미확인. 민감값 제외. | [SOOMGO-P06.6](04-evidence.md#page-soomgo-p06-6) · 일부 확인 |
| SOOMGO-P07 | 제공 서비스 관리 | https://soomgo.com/profile/services | 하위 폼 참조 | 기록 없음<br>하위: SOOMGO-P07.1, SOOMGO-P07.1.1, SOOMGO-P07.1.2 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [SOOMGO-P07](04-evidence.md#page-soomgo-p07) · 일부 확인 |
| SOOMGO-P07.1 | 서비스 추가 | 부모 SOOMGO-P07 · P07 서비스 추가 팝업 | 하위 폼 참조 | 기록 없음<br>하위: SOOMGO-P07.1.1 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [SOOMGO-P07.1](04-evidence.md#page-soomgo-p07-1) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007) |
| SOOMGO-P07.1.1 | 검색·선택 상태 | 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 일부 필드 정의 | SOOMGO-P07.1.1-F01, SOOMGO-P07.1.1-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 전체 서비스 목록 및 카테고리별 제약, 20개 상한 실제 집행·저장 계약 미확인. | [SOOMGO-P07.1.1](04-evidence.md#page-soomgo-p07-1-1) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007) |
| SOOMGO-P07.1.2 | 대표 서비스 해제 차단 안내 | 부모 SOOMGO-P07.1 · P07.1 대표 해제 차단 조건 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 대표 서비스 해제 차단 기록; 별도 입력 필드 없음 후보, 일반 해제 성공과 대체 대표 지정 조건 미확인. | [SOOMGO-P07.1.2](04-evidence.md#page-soomgo-p07-1-2) · 일부 확인 |
| SOOMGO-P08 | 서비스별 질문지 | 부모 SOOMGO-P07 · P07 서비스별 질문지(11/24) | 일부 필드 정의 | SOOMGO-P08-F01, SOOMGO-P08-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 미디·컴퓨터작곡 질문지의 프로그램/목적만 관측. 선택지·정확 타입·필수·다른 분야별 질문·저장 키 미확인. | [SOOMGO-P08](04-evidence.md#page-soomgo-p08) · 일부 확인 |
| SOOMGO-P09 | 공개 프로필 | https://soomgo.com/profile/users/{id}?from=my_info_preview | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [SOOMGO-P09](04-evidence.md#page-soomgo-p09) · 이전 직접 기록(재판독 제한) |
| SOOMGO-P10 | 마켓 상품 관리 | https://soomgo.com/mypage/market/my-products | 별도 범위 미결 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 마켓 상품 별도 자원; 해당 CRUD 포함 여부 미결정, 판매중 가격 표시만. | [SOOMGO-P10](04-evidence.md#page-soomgo-p10) · 일부 확인 |
| SOOMGO-P11 | 스마트견적 | https://soomgo.com/instant-match | 별도 범위 미결 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 스마트견적 별도 자원; 자동 견적 입력/가격 전체 조건 미확인. | [SOOMGO-P11](04-evidence.md#page-soomgo-p11) · 일부 확인 |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### SOOMGO-P06.1 — 내 소개 편집

URL/위치: `부모 SOOMGO-P06 · P06 내 소개 편집`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.1-F01 | 활동명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 30자 maxlength; 공란 저장 미확인 | layer=dom_report; kind=length; unit=characters; max=30; runtime_enforced=미확인 | DOM input name=nickName; 저장 nickName | reported_not_runtime_verified | DOM 발췌/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F01](04-evidence.md#field-soomgo-p06-1-f01) · 간접 근거<br>공백 G08-1011, G08-1012, G08-1013, G08-1014 |
| SOOMGO-P06.1-F02 | 한 줄 소개 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 80자 maxlength; 공란 저장 미확인 | layer=dom_report; kind=length; unit=characters; max=80; runtime_enforced=미확인 | DOM textarea name=introduce; 저장 intro | reported_not_runtime_verified | DOM 발췌/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F02](04-evidence.md#field-soomgo-p06-1-f02) · 간접 근거<br>공백 G08-1015, G08-1016, G08-1017, G08-1018 |
| SOOMGO-P06.1-F03 | 연락 시작 시간 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 24개, 1시간 단위; 고객 연락 가능 시간, 레슨 가능 시간과 동일성 미확인 | layer=ui_report; kind=choice_count_and_step; choice_count=24; step=1; unit=hour; runtime_enforced=미확인 | basic.callStartTm | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F03](04-evidence.md#field-soomgo-p06-1-f03) · 간접 근거<br>공백 G08-1019, G08-1020, G08-1021, G08-1022 |
| SOOMGO-P06.1-F04 | 연락 종료 시간 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 24개, 1시간 단위; 시간 조합 검증 미확인 | layer=ui_report; kind=choice_count_and_step; choice_count=24; step=1; unit=hour; runtime_enforced=미확인 | basic.callEndTm | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F04](04-evidence.md#field-soomgo-p06-1-f04) · 간접 근거<br>공백 G08-1023, G08-1024, G08-1025, G08-1026 |
| SOOMGO-P06.1-F05 | 직원 수 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 본인 포함 직원 수; 클래스 참여 인원 아님; 전체 선택지 미확인 | 기록 없음 | additional.staffs | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F05](04-evidence.md#field-soomgo-p06-1-f05) · 간접 근거<br>공백 G08-1027, G08-1028, G08-1029, G08-1030 |
| SOOMGO-P06.1-F06 | 홈페이지 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F06](04-evidence.md#field-soomgo-p06-1-f06) · 간접 근거<br>공백 G08-1031, G08-1032, G08-1033, G08-1034 |
| SOOMGO-P06.1-F07 | Facebook 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F07](04-evidence.md#field-soomgo-p06-1-f07) · 간접 근거<br>공백 G08-1035, G08-1036, G08-1037, G08-1038 |
| SOOMGO-P06.1-F08 | X 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F08](04-evidence.md#field-soomgo-p06-1-f08) · 간접 근거<br>공백 G08-1039, G08-1040, G08-1041, G08-1042 |
| SOOMGO-P06.1-F09 | Instagram 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F09](04-evidence.md#field-soomgo-p06-1-f09) · 간접 근거<br>공백 G08-1043, G08-1044, G08-1045, G08-1046 |
| SOOMGO-P06.1-F10 | 블로그 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F10](04-evidence.md#field-soomgo-p06-1-f10) · 간접 근거<br>공백 G08-1047, G08-1048, G08-1049, G08-1050 |
| SOOMGO-P06.1-F11 | 카카오스토리 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 형식/선택 조건 미확인 | 기록 없음 | links[].type/url | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.1-F11](04-evidence.md#field-soomgo-p06-1-f11) · 간접 근거<br>공백 G08-1051, G08-1052, G08-1053, G08-1054 |

### SOOMGO-P06.2 — 서비스 상세 설명

URL/위치: `부모 SOOMGO-P06 · P06 서비스 상세 설명`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.2-F01 | 서비스 상세 설명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최소 30자 R04 보고, 200자 이상 권장(R04/R05); 서버 최소값 미확인 | layer=ui_report; kind=length; unit=characters; min=30; runtime_enforced=미확인<br>layer=ui; kind=recommended_length; min=200; unit=characters; runtime_enforced=미확인 | serviceDescription | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P06.2-F01](04-evidence.md#field-soomgo-p06-2-f01) · 간접 근거<br>공백 G08-1055, G08-1056, G08-1057, G08-1058 |

### SOOMGO-P06.3 — 경력

URL/위치: `부모 SOOMGO-P06 · P06 경력 편집`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.3-F01 | 총 경력 기간 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 범위 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [SOOMGO-P06.3-F01](04-evidence.md#field-soomgo-p06-3-f01) · 간접 근거<br>공백 G08-1059, G08-1060, G08-1061, G08-1062, G08-1063 |
| SOOMGO-P06.3-F02 | 경력사항 | 목록 | 미확인 (unknown)<br>서버 필수: 미확인 | 0/10 카운터; 상세 폼 미확인 | layer=ui; kind=counter_display; limit_displayed=10; enforcement=미확인; runtime_enforced=미확인 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [SOOMGO-P06.3-F02](04-evidence.md#field-soomgo-p06-3-f02) · 간접 근거<br>공백 G08-1064, G08-1065, G08-1066, G08-1067, G08-1068 |

### SOOMGO-P06.4 — 활동 지역·범위

URL/위치: `부모 SOOMGO-P06 · P06 활동 지역·범위`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P06.4-F01 | 활동 지역 | 주소 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 편집 미관측 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [SOOMGO-P06.4-F01](04-evidence.md#field-soomgo-p06-4-f01) · 간접 근거<br>공백 G08-1069, G08-1070, G08-1071, G08-1072 |
| SOOMGO-P06.4-F02 | 활동 가능 범위 | 숫자/선택 미확인 | 미확인 (unknown)<br>서버 필수: 미확인 | km 단위 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [SOOMGO-P06.4-F02](04-evidence.md#field-soomgo-p06-4-f02) · 간접 근거<br>공백 G08-1073, G08-1074, G08-1075, G08-1076 |

### SOOMGO-P07.1.1 — 검색·선택 상태

URL/위치: `부모 SOOMGO-P07.1 · P07.1 검색·선택`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.1-F01 | 서비스 검색 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 검색 결과 변화; autocomplete off | 기록 없음 | 미확인 | unknown | 화면/DOM 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P07.1.1-F01](04-evidence.md#field-soomgo-p07-1-1-f01) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007)<br>공백 G08-1077, G08-1078, G08-1079, G08-1080 |
| SOOMGO-P07.1.1-F02 | 제공 서비스 선택 | 복수 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 3/20→4/20 표시; 상한 집행 미확인; 대표 서비스 해제 차단; 선택 원복 후 등록 활성 유지 | layer=ui; kind=counter_display; limit_displayed=20; enforcement=미확인; runtime_enforced=미확인 | 미확인 | unknown | 화면/행동 보고<br>서버 수락 검증: 아니오 | [SOOMGO-P07.1.1-F02](04-evidence.md#field-soomgo-p07-1-1-f02) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007)<br>공백 G08-1081, G08-1082, G08-1083, G08-1084, G08-1085 |

### SOOMGO-P08 — 서비스별 질문지

URL/위치: `부모 SOOMGO-P07 · P07 서비스별 질문지(11/24)`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P08-F01 | 사용 프로그램 | 선택(정확 유형 미확인) | 미확인 (unknown)<br>서버 필수: 미확인 | 미디·컴퓨터작곡 레슨 질문지 관측 사례; 전체 선택지·단일/복수 여부 및 다른 레슨 분기 미확인 | 기록 없음 | 미확인 | unknown | R03 STEP05 44행; 11_service_detail_configuration_full.png<br>서버 수락 검증: 아니오 | [SOOMGO-P08-F01](04-evidence.md#field-soomgo-p08-f01) · 일부 확인<br>공백 G08-1086, G08-1087, G08-1088, G08-1089, G08-1090, G08-1091 |
| SOOMGO-P08-F02 | 레슨 목적 | 선택(정확 유형 미확인) | 미확인 (unknown)<br>서버 필수: 미확인 | 미디·컴퓨터작곡 레슨 질문지 관측 사례; 전체 선택지·단일/복수 여부 및 저장 결과 미확인 | 기록 없음 | 미확인 | unknown | R03 STEP05 44행; 11_service_detail_configuration_full.png<br>서버 수락 검증: 아니오 | [SOOMGO-P08-F02](04-evidence.md#field-soomgo-p08-f02) · 일부 확인<br>공백 G08-1092, G08-1093, G08-1094, G08-1095, G08-1096, G08-1097 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P07.1.1#cross_rule:1 | SOOMGO-P07.1.1 | SOOMGO-P07.1.1-F02 제공 서비스 선택 | 선택/해제에 따라 선택 수 및 버튼 상태 변화; 3→4→3/20 원복과 활성 유지 | SOOMGO-A024 미선택 보컬 공연 선택<br>SOOMGO-A025 다시 해제<br>SOOMGO-A026 대표 서비스 체크 해제 시도<br>SOOMGO-A028 등록하기(신규 선택/일반 해제 조건) | observed_or_reported_partial / 서버 집행 미확인 | [SOOMGO-P07.1.1#cross_rule:1](04-evidence.md#cross-field-soomgo-p07-1-1-cross-rule-1) · 일부 확인<br>공백 G08-1098 |
| SOOMGO-P07.1.2#cross_rule:2 | SOOMGO-P07.1.2 | SOOMGO-P07.1.1-F02 제공 서비스 선택 | 대표 서비스 해제 차단; 일반 서비스 해제/저장은 미확인 | SOOMGO-A026 대표 서비스 체크 해제 시도<br>SOOMGO-A027 차단 뒤 체크 상태 확인 | observed_or_reported_partial / 서버 집행 미확인 | [SOOMGO-P07.1.2#cross_rule:2](04-evidence.md#cross-field-soomgo-p07-1-2-cross-rule-2) · 일부 확인<br>공백 G08-1099 |
| SOOMGO-P08#cross_rule:3 | SOOMGO-P08 | SOOMGO-P08-F01 사용 프로그램<br>SOOMGO-P08-F02 레슨 목적 | 레슨 분야별 질문지; 미디 프로그램·목적 한 사례 | SOOMGO-A031 프로그램·목적 선택 후 저장 | observed_or_reported_partial / 서버 집행 미확인 | [SOOMGO-P08#cross_rule:3](04-evidence.md#cross-field-soomgo-p08-cross-rule-3) · 일부 확인<br>공백 G08-1100 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
