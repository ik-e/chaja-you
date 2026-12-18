# 프람피 — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P01 | 대표 홈 | https://prompie.com/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [PROMPIE-P01](04-evidence.md#page-prompie-p01) · 일부 확인 |
| PROMPIE-P01.1 | 사이드 메뉴 | 부모 PROMPIE-P01 · P01 사이드 메뉴 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [PROMPIE-P01.1](04-evidence.md#page-prompie-p01-1) · 일부 확인 |
| PROMPIE-P02 | 로그인 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 이 페이지의 전체 입력 원본 또는 정확한 하위 화면 관측이 없어 필드 정의 불가. | [PROMPIE-P02](04-evidence.md#page-prompie-p02) · 미확보 |
| PROMPIE-P03 | 최초 전문가 준비 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 최초 전문가 등록 및 인증 전체 폼 미관측. | [PROMPIE-P03](04-evidence.md#page-prompie-p03) · 미확보 |
| PROMPIE-P04 | 전문가 프로필 | https://prompie.com/partners/profile/me/ | 하위 폼 참조 | 기록 없음<br>하위: PROMPIE-P05, PROMPIE-P12, PROMPIE-P13, PROMPIE-P14, PROMPIE-P15, PROMPIE-P16, PROMPIE-P19, PROMPIE-P20, PROMPIE-P21, PROMPIE-P22 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [PROMPIE-P04](04-evidence.md#page-prompie-p04) · 일부 확인 |
| PROMPIE-P05 | 기본 정보 | https://prompie.com/partners/profile/me/basic/ | 하위 폼 참조 | 기록 없음<br>하위: PROMPIE-P06, PROMPIE-P07, PROMPIE-P08, PROMPIE-P09, PROMPIE-P10, PROMPIE-P11 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [PROMPIE-P05](04-evidence.md#page-prompie-p05) · 일부 확인 |
| PROMPIE-P06 | 프로필 제목 | https://prompie.com/partners/profile/me/basic/title/ | 일부 필드 정의 | PROMPIE-P06-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [PROMPIE-P06](04-evidence.md#page-prompie-p06) · 일부 확인 |
| PROMPIE-P07 | 기본 정보 하위 폼 — 활동명 | 부모 미확인 · https://prompie.com/partners/profile/me/basic/name/ | 일부 필드 정의 | PROMPIE-P07-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 상위 활동명 표시/수정 링크 및 하위 URL 후보뿐, 실제 하위 입력 폼 미확보. | [PROMPIE-P07](04-evidence.md#page-prompie-p07) · 일부 확인 |
| PROMPIE-P08 | 기본 정보 하위 폼 — 주소 | 부모 미확인 · https://prompie.com/partners/profile/me/basic/address/ | 일부 필드 정의 | PROMPIE-P08-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 주소 표시 범위 안내뿐; 실제 주소 검색/상세주소/저장 미확인. | [PROMPIE-P08](04-evidence.md#page-prompie-p08) · 일부 확인 |
| PROMPIE-P09 | 기본 정보 하위 폼 — 가격 정보 | 부모 미확인 · https://prompie.com/partners/profile/me/basic/price/ | 일부 필드 정의 | PROMPIE-P09-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 제안 가격 공개 설정과 커리큘럼 가격 구분; 개별 폼 원본 미확보. | [PROMPIE-P09](04-evidence.md#page-prompie-p09) · 일부 확인 |
| PROMPIE-P10 | 기본 정보 하위 폼 — 연령대 | 부모 미확인 · https://prompie.com/partners/profile/me/basic/age/ | 일부 필드 정의 | PROMPIE-P10-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 연령대 공개 폼 원본 및 선택지 미확인. | [PROMPIE-P10](04-evidence.md#page-prompie-p10) · 일부 확인 |
| PROMPIE-P11 | 기본 정보 하위 폼 — 사진 | 부모 미확인 · https://prompie.com/partners/profile/me/basic/picture/ | 일부 필드 정의 | PROMPIE-P11-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 사진 하위 폼 원본 및 파일 규격 미확인. | [PROMPIE-P11](04-evidence.md#page-prompie-p11) · 일부 확인 |
| PROMPIE-P12 | 위치 및 이동 | https://prompie.com/partners/profile/me/location/ | 일부 필드 정의 | PROMPIE-P12-F01, PROMPIE-P12-F02, PROMPIE-P12-F03<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [PROMPIE-P12](04-evidence.md#page-prompie-p12) · 일부 확인 |
| PROMPIE-P13 | 전문가 소개 | https://prompie.com/partners/profile/me/description/ | 일부 필드 정의 | PROMPIE-P13-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [PROMPIE-P13](04-evidence.md#page-prompie-p13) · 일부 확인 |
| PROMPIE-P14 | 이력 | https://prompie.com/partners/profile/me/career/ | 일부 필드 정의 | PROMPIE-P14-F01, PROMPIE-P14-F02<br>하위: PROMPIE-P14.1 | 전체 필드·제약 및 조건별 입력 계약 — 학력·교육 이수 상세 양식 전체 미확보. | [PROMPIE-P14](04-evidence.md#page-prompie-p14) · 일부 확인 |
| PROMPIE-P14.1 | 이력 추가·수정 양식 | 부모 PROMPIE-P14 · P14 이력 추가 양식 | 일부 필드 정의 | PROMPIE-P14.1-F01, PROMPIE-P14.1-F02, PROMPIE-P14.1-F03, PROMPIE-P14.1-F04, PROMPIE-P14.1-F05<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 시작·종료 연월 범위와 종료일 없음 선택 효과 및 저장 결과 미확인. | [PROMPIE-P14.1](04-evidence.md#page-prompie-p14-1) · 일부 확인 |
| PROMPIE-P15 | 제공 레슨 분야 | https://prompie.com/partners/profile/me/services/ | 일부 필드 정의 | PROMPIE-P15-F01<br>하위: PROMPIE-P15.1 | 전체 필드·제약 및 조건별 입력 계약 — R01/R04 대분류 열거와 R05 결합 표기 차이; 실제 전체 코드 및 선택지 그룹화 미확인. | [PROMPIE-P15](04-evidence.md#page-prompie-p15) · 일부 확인 |
| PROMPIE-P15.1 | 하위 분야 체크 목록 | 부모 PROMPIE-P15 · P15 하위 분야 체크 목록 | 일부 필드 정의 | PROMPIE-P15.1-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 음악 하위 36개 응답 수 보고만; 원문/전체 코드·상한·저장 결과 미확인. | [PROMPIE-P15.1](04-evidence.md#page-prompie-p15-1) · 일부 확인 |
| PROMPIE-P16 | 레슨 소개 | https://prompie.com/partners/profile/me/service-intro/?service_code={service_code} | 일부 필드 정의 | PROMPIE-P16-F01<br>하위: PROMPIE-P17, PROMPIE-P18 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [PROMPIE-P16](04-evidence.md#page-prompie-p16) · 일부 확인 |
| PROMPIE-P17 | 커리큘럼 수정 | 부모 PROMPIE-P16 · P16 커리큘럼 수정 링크; 상대 경로 lesson/{id}/ 보고 | 일부 필드 정의 | PROMPIE-P17-F01, PROMPIE-P17-F02, PROMPIE-P17-F03, PROMPIE-P17-F04, PROMPIE-P17-F05, PROMPIE-P17-F06, PROMPIE-P17-F07, PROMPIE-P17-F08, PROMPIE-P17-F09, PROMPIE-P17-F10, PROMPIE-P17-F11<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 물리 입력칸 17개 보고와 논리 필드 11종 차이; 반복 단계 3쌍 관측, 추가·삭제·전체 제약 및 실제 저장 미확인. | [PROMPIE-P17](04-evidence.md#page-prompie-p17) · 이전 직접 기록(재판독 제한) |
| PROMPIE-P18 | 신규 커리큘럼 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 신규 커리큘럼 폼 미관측; 기존 수정 폼의 제약을 그대로 적용하지 않음. | [PROMPIE-P18](04-evidence.md#page-prompie-p18) · 미확보 |
| PROMPIE-P19 | 레슨 비용 | https://prompie.com/partners/profile/me/lesson-price/ | 일부 필드 정의 | PROMPIE-P19-F01, PROMPIE-P19-F02<br>하위: PROMPIE-P19.1 | 전체 필드·제약 및 조건별 입력 계약 — 가격 행 추가/제거·새 커리큘럼 컨트롤만; 가격 저장 원문 및 행 식별·환산 규칙 미확인. | [PROMPIE-P19](04-evidence.md#page-prompie-p19) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013) |
| PROMPIE-P19.1 | 시간별 가격 행 | 부모 PROMPIE-P19 · P19 시간별 가격 행 | 일부 필드 정의 | PROMPIE-P19.1-F01, PROMPIE-P19.1-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 90분/70,000원 환산 표시 이상 사례; 실제 서버 저장/반올림·행 추가 삭제 결과 미확인. | [PROMPIE-P19.1](04-evidence.md#page-prompie-p19-1) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013) |
| PROMPIE-P19.2 | 저장 확인 안내 후보 | 부모 PROMPIE-P19 · P19 레슨 비용 저장 완료 팝업(별도 주소 미확인) | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [PROMPIE-P19.2](04-evidence.md#page-prompie-p19-2) · 일부 확인 |
| PROMPIE-P19.3 | 커리큘럼 삭제 확인 후보 | 부모 PROMPIE-P19 · P19 삭제 제어만; 확인창 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 삭제 제어만; 확인창·입력 및 실제 삭제 미확인. | [PROMPIE-P19.3](04-evidence.md#page-prompie-p19-3) · 일부 확인 |
| PROMPIE-P20 | FAQ | https://prompie.com/partners/profile/me/faq/ | 일부 필드 정의 | PROMPIE-P20-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — **2026-12-18 보완: 고정 문항 16개·`faq_id` 1~16·5개 그룹·전 문항 15~1,000자 관측**(`../../TASK-072_prompie-faq-fixed-questions-observation-20261218.md`). 서버 길이 거부·저장/삭제 효과는 미확인. | [PROMPIE-P20](04-evidence.md#page-prompie-p20) · 일부 확인 |
| PROMPIE-P21 | 포트폴리오 | https://prompie.com/partners/profile/me/portfolio/ | 일부 필드 정의 | PROMPIE-P21-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 영상 링크 외 전체 포트폴리오 양식 미확인. | [PROMPIE-P21](04-evidence.md#page-prompie-p21) · 일부 확인 |
| PROMPIE-P22 | 링크 및 리뷰 | https://prompie.com/partners/profile/me/link-review/ | 일부 필드 정의 | PROMPIE-P22-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 외부 링크/리뷰 요청 전체 양식 미확인. | [PROMPIE-P22](04-evidence.md#page-prompie-p22) · 일부 확인 |
| PROMPIE-P23 | 공개 프로필 | https://prompie.com/partners/profile/detail/{id}/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [PROMPIE-P23](04-evidence.md#page-prompie-p23) · 이전 직접 기록(재판독 제한) |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### PROMPIE-P06 — 프로필 제목

URL/위치: `https://prompie.com/partners/profile/me/basic/title/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P06-F01 | 제목 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 30자 안내 | layer=ui; kind=length; unit=characters; max=30; runtime_enforced=미확인 | 미확인 | unknown | 화면/저장 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P06-F01](04-evidence.md#field-prompie-p06-f01) · 간접 근거<br>공백 G08-1388, G08-1389, G08-1390, G08-1391 |

### PROMPIE-P07 — 기본 정보 하위 폼 — 활동명

URL/위치: `부모 미확인 · https://prompie.com/partners/profile/me/basic/name/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P07-F01 | 활동명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 규격 미확인; 하위 화면 후보 | 기록 없음 | 미확인 | unknown | 상위 표시/수정 진입 후보<br>서버 수락 검증: 아니오 | [PROMPIE-P07-F01](04-evidence.md#field-prompie-p07-f01) · 간접 근거<br>공백 G08-1392, G08-1393, G08-1394, G08-1395, G08-1396 |

### PROMPIE-P08 — 기본 정보 하위 폼 — 주소

URL/위치: `부모 미확인 · https://prompie.com/partners/profile/me/basic/address/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P08-F01 | 주소 | 주소 | 미확인 (unknown)<br>서버 필수: 미확인 | 읍면동까지 표시 안내; 실제 입력 규격 미확인 | 기록 없음 | 미확인 | unknown | 상위 표시/수정 진입 후보<br>서버 수락 검증: 아니오 | [PROMPIE-P08-F01](04-evidence.md#field-prompie-p08-f01) · 간접 근거<br>공백 G08-1397, G08-1398, G08-1399, G08-1400, G08-1401 |

### PROMPIE-P09 — 기본 정보 하위 폼 — 가격 정보

URL/위치: `부모 미확인 · https://prompie.com/partners/profile/me/basic/price/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P09-F01 | 제안 가격 공개 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 선택 조건 미확인; 레슨 비용과 별개 | 기록 없음 | 미확인 | unknown | 상위 표시/수정 진입 후보<br>서버 수락 검증: 아니오 | [PROMPIE-P09-F01](04-evidence.md#field-prompie-p09-f01) · 간접 근거<br>공백 G08-1402, G08-1403, G08-1404, G08-1405, G08-1406 |

### PROMPIE-P10 — 기본 정보 하위 폼 — 연령대

URL/위치: `부모 미확인 · https://prompie.com/partners/profile/me/basic/age/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P10-F01 | 연령대 공개 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 선택 조건 미확인 | 기록 없음 | 미확인 | unknown | 상위 표시/수정 진입 후보<br>서버 수락 검증: 아니오 | [PROMPIE-P10-F01](04-evidence.md#field-prompie-p10-f01) · 간접 근거<br>공백 G08-1407, G08-1408, G08-1409, G08-1410, G08-1411 |

### PROMPIE-P11 — 기본 정보 하위 폼 — 사진

URL/위치: `부모 미확인 · https://prompie.com/partners/profile/me/basic/picture/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P11-F01 | 프로필 사진 | 파일 | 미확인 (unknown)<br>서버 필수: 미확인 | 파일 규격 미확인 | 기록 없음 | 미확인 | unknown | 상위 표시/수정 진입 후보<br>서버 수락 검증: 아니오 | [PROMPIE-P11-F01](04-evidence.md#field-prompie-p11-f01) · 간접 근거<br>공백 G08-1412, G08-1413, G08-1414, G08-1415, G08-1416 |

### PROMPIE-P12 — 위치 및 이동

URL/위치: `https://prompie.com/partners/profile/me/location/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P12-F01 | 진행 방식 | 복수 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 의뢰인 위치 이동/전문가 위치 방문/온라인 화상; R05 DOM 값 location_client/location_partner/location_online 보고, 저장 수락 미확인 | layer=dom_report; kind=choices; values=의뢰인 위치 이동, 전문가 위치 방문, 온라인 화상; reported_list_complete=예; runtime_enforced=미확인 | DOM name=travel_option; 실제 전송 미확인 | reported_not_runtime_verified | DOM 발췌 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P12-F01](04-evidence.md#field-prompie-p12-f01) · 간접 근거<br>공백 G08-1417, G08-1418, G08-1419, G08-1420, G08-1421 |
| PROMPIE-P12-F02 | 이동 거리 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 5/10/25km/전국; 표시 조건·저장 미확인 | layer=dom_report; kind=choices; values=5km, 10km, 25km, 전국; reported_list_complete=예; runtime_enforced=미확인 | 미확인 | unknown | DOM 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P12-F02](04-evidence.md#field-prompie-p12-f02) · 간접 근거<br>공백 G08-1422, G08-1423, G08-1424, G08-1425, G08-1426 |
| PROMPIE-P12-F03 | 지역 | 주소 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 규격 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P12-F03](04-evidence.md#field-prompie-p12-f03) · 간접 근거<br>공백 G08-1427, G08-1428, G08-1429, G08-1430, G08-1431 |

### PROMPIE-P13 — 전문가 소개

URL/위치: `https://prompie.com/partners/profile/me/description/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P13-F01 | 소개 | 문자열 | HTML required (required_in_record)<br>서버 필수: 미확인 | 50~10,000자 안내(R05); minlength/maxlength 속성 없음 | layer=ui; kind=length; unit=characters; min=50; max=10000; runtime_enforced=미확인<br>layer=dom_report; kind=dom_attributes; required_attribute=예; minlength_attribute=미확인; maxlength_attribute=미확인; runtime_enforced=미확인 | DOM textarea id=id_text name=text; 실제 저장 미확인 | reported_not_runtime_verified | DOM/화면 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P13-F01](04-evidence.md#field-prompie-p13-f01) · 간접 근거<br>공백 G08-1432, G08-1433, G08-1434 |

### PROMPIE-P14 — 이력

URL/위치: `https://prompie.com/partners/profile/me/career/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P14-F01 | 학력 | 목록 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 폼 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14-F01](04-evidence.md#field-prompie-p14-f01) · 간접 근거<br>공백 G08-1435, G08-1436, G08-1437, G08-1438, G08-1439 |
| PROMPIE-P14-F02 | 교육 이수 | 목록 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 폼 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14-F02](04-evidence.md#field-prompie-p14-f02) · 간접 근거<br>공백 G08-1440, G08-1441, G08-1442, G08-1443, G08-1444 |

### PROMPIE-P14.1 — 이력 추가·수정 양식

URL/위치: `부모 PROMPIE-P14 · P14 이력 추가 양식`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P14.1-F01 | 경력/레슨지도 내용 | 문자열 | 필수 표시 (required_in_record)<br>서버 필수: 미확인 | 길이 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14.1-F01](04-evidence.md#field-prompie-p14-1-f01) · 간접 근거<br>공백 G08-1445, G08-1446, G08-1447, G08-1448 |
| PROMPIE-P14.1-F02 | 시작 연월 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 범위 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14.1-F02](04-evidence.md#field-prompie-p14-1-f02) · 간접 근거<br>공백 G08-1449, G08-1450, G08-1451, G08-1452, G08-1453 |
| PROMPIE-P14.1-F03 | 종료 연월 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 범위 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14.1-F03](04-evidence.md#field-prompie-p14-1-f03) · 간접 근거<br>공백 G08-1454, G08-1455, G08-1456, G08-1457, G08-1458 |
| PROMPIE-P14.1-F04 | 종료일 없음 | 체크 | 미확인 (unknown)<br>서버 필수: 미확인 | 종료 연월 제어 미확인 | 기록 없음 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14.1-F04](04-evidence.md#field-prompie-p14-1-f04) · 간접 근거<br>공백 G08-1459, G08-1460, G08-1461, G08-1462, G08-1463 |
| PROMPIE-P14.1-F05 | 상세설명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 200자 안내 | layer=ui; kind=length; unit=characters; max=200; runtime_enforced=미확인 | 미확인 | unknown | 화면<br>서버 수락 검증: 아니오 | [PROMPIE-P14.1-F05](04-evidence.md#field-prompie-p14-1-f05) · 간접 근거<br>공백 G08-1464, G08-1465, G08-1466, G08-1467 |

### PROMPIE-P15 — 제공 레슨 분야

URL/위치: `https://prompie.com/partners/profile/me/services/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P15-F01 | 상위 카테고리 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | R01/R04 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목; R05 외국어·스포츠·댄스(결합 표기)·음악·예술·요리(결합 표기)·실무교육·교과목; 선택지 그룹화/코드 재확인 | 기록 없음 | DOM select id=category_2; GET 하위 목록, 저장 키 미확인 | reported_not_runtime_verified | DOM 보고; 표기 차이<br>서버 수락 검증: 아니오 | [PROMPIE-P15-F01](04-evidence.md#field-prompie-p15-f01) · 간접 근거<br>공백 G08-1468, G08-1469, G08-1470, G08-1471, G08-1472 |

### PROMPIE-P15.1 — 하위 분야 체크 목록

URL/위치: `부모 PROMPIE-P15 · P15 하위 분야 체크 목록`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P15.1-F01 | 하위 레슨 | 복수 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 음악 36개 응답 보고, 보컬-레슨 code; 전체 선택지·최대 개수 미확인 | 기록 없음 | DOM checkbox data-code=보컬-레슨; 저장 미확인 | reported_not_runtime_verified | DOM/GET 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P15.1-F01](04-evidence.md#field-prompie-p15-1-f01) · 간접 근거<br>공백 G08-1473, G08-1474, G08-1475, G08-1476, G08-1477 |

### PROMPIE-P16 — 레슨 소개

URL/위치: `https://prompie.com/partners/profile/me/service-intro/?service_code={service_code}`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P16-F01 | 레슨 소개 | 문자열 | HTML required 보고 (required_in_record)<br>서버 필수: 미확인 | 50~10,000자 안내(R04) | layer=ui; kind=length; unit=characters; min=50; max=10000; runtime_enforced=미확인 | DOM textarea name=text; 실제 저장 미확인 | reported_not_runtime_verified | DOM/화면 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P16-F01](04-evidence.md#field-prompie-p16-f01) · 간접 근거<br>공백 G08-1478, G08-1479, G08-1480 |

### PROMPIE-P17 — 커리큘럼 수정

URL/위치: `부모 PROMPIE-P16 · P16 커리큘럼 수정 링크; 상대 경로 lesson/{id}/ 보고`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P17-F01 | 커리큘럼 제목 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 관측값 10자, 한도 미확인 | 기록 없음 | title | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F01](04-evidence.md#field-prompie-p17-f01) · 간접 근거<br>공백 G08-1481, G08-1482, G08-1483, G08-1484 |
| PROMPIE-P17-F02 | 목적 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 자유 문장 | 기록 없음 | purpose | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F02](04-evidence.md#field-prompie-p17-f02) · 간접 근거<br>공백 G08-1485, G08-1486, G08-1487 |
| PROMPIE-P17-F03 | 수준 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 자유 문장 | 기록 없음 | level | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F03](04-evidence.md#field-prompie-p17-f03) · 간접 근거<br>공백 G08-1488, G08-1489, G08-1490 |
| PROMPIE-P17-F04 | 장소 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 자유 문장 | 기록 없음 | location | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F04](04-evidence.md#field-prompie-p17-f04) · 간접 근거<br>공백 G08-1491, G08-1492, G08-1493 |
| PROMPIE-P17-F05 | 기간/횟수 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 자유 문장 | 기록 없음 | period | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F05](04-evidence.md#field-prompie-p17-f05) · 간접 근거<br>공백 G08-1494, G08-1495, G08-1496 |
| PROMPIE-P17-F06 | 인원 | 단일 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 개인/소그룹 2~4/대그룹 5명 이상 | layer=form_report; kind=choices; values=개인, 소그룹 2~4, 대그룹 5명 이상; reported_list_complete=예; runtime_enforced=미확인 | type | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F06](04-evidence.md#field-prompie-p17-f06) · 간접 근거<br>공백 G08-1497, G08-1498, G08-1499 |
| PROMPIE-P17-F07 | 1회 시간 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 15,30,45,60,90,120,150,180,240,300분 | layer=form_report; kind=choices; values=15, 30, 45, 60, 90, 120, 150, 180, 240, 300; reported_list_complete=예; runtime_enforced=미확인 | time_select | reported_not_runtime_verified | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F07](04-evidence.md#field-prompie-p17-f07) · 간접 근거<br>공백 G08-1500, G08-1501, G08-1502 |
| PROMPIE-P17-F08 | 1회 비용 | 숫자 | 미확인 (unknown)<br>서버 필수: 미확인 | 원 단위; 시간당 환산 표시 | 기록 없음 | 미확인 | unknown | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F08](04-evidence.md#field-prompie-p17-f08) · 간접 근거<br>공백 G08-1503, G08-1504, G08-1505, G08-1506 |
| PROMPIE-P17-F09 | 레슨 설명 | 본문 | 미확인 (unknown)<br>서버 필수: 미확인 | 한도 미확인 | 기록 없음 | 미확인 | unknown | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F09](04-evidence.md#field-prompie-p17-f09) · 간접 근거<br>공백 G08-1507, G08-1508, G08-1509, G08-1510, G08-1511 |
| PROMPIE-P17-F10 | 단계별 제목 | 문자열 반복 | 미확인 (unknown)<br>서버 필수: 미확인 | 3개 쌍 관측; 전체 반복 한도 미확인 | 기록 없음 | 미확인 | unknown | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F10](04-evidence.md#field-prompie-p17-f10) · 간접 근거<br>공백 G08-1512, G08-1513, G08-1514, G08-1515, G08-1516 |
| PROMPIE-P17-F11 | 단계별 설명 | 본문 반복 | 미확인 (unknown)<br>서버 필수: 미확인 | 3개 쌍 관측; 전체 반복 한도 미확인 | 기록 없음 | 미확인 | unknown | 화면/폼 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P17-F11](04-evidence.md#field-prompie-p17-f11) · 간접 근거<br>공백 G08-1517, G08-1518, G08-1519, G08-1520, G08-1521 |

### PROMPIE-P19 — 레슨 비용

URL/위치: `https://prompie.com/partners/profile/me/lesson-price/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P19-F01 | 커리큘럼 타이틀 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 10자 DOM 보고; 커리큘럼 수정 제목과 별개 | layer=dom_report; kind=length; unit=characters; max=10; runtime_enforced=미확인 | 미확인 | unknown | DOM 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P19-F01](04-evidence.md#field-prompie-p19-f01) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013)<br>공백 G08-1522, G08-1523, G08-1524, G08-1525 |
| PROMPIE-P19-F02 | 참고 사항 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 500자 DOM 보고 | layer=dom_report; kind=length; unit=characters; max=500; runtime_enforced=미확인 | 미확인 | unknown | DOM 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P19-F02](04-evidence.md#field-prompie-p19-f02) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013)<br>공백 G08-1526, G08-1527, G08-1528, G08-1529 |

### PROMPIE-P19.1 — 시간별 가격 행

URL/위치: `부모 PROMPIE-P19 · P19 시간별 가격 행`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P19.1-F01 | 1회당 수업시간 | 선택 | 미확인 (unknown)<br>서버 필수: 미확인 | 15,30,45,60,90,120,150,180,240,300분 | layer=dom_report; kind=choices; values=15, 30, 45, 60, 90, 120, 150, 180, 240, 300; reported_list_complete=예; runtime_enforced=미확인 | 미확인 | unknown | DOM 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P19.1-F01](04-evidence.md#field-prompie-p19-1-f01) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013)<br>공백 G08-1530, G08-1531, G08-1532, G08-1533 |
| PROMPIE-P19.1-F02 | 1회당 레슨비용 | 금액 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 10자; 쉼표 자동; 수치 한도 미확인 | layer=dom_report; kind=length; unit=characters; max=10; runtime_enforced=미확인 | 미확인 | unknown | DOM/화면 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P19.1-F02](04-evidence.md#field-prompie-p19-1-f02) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013)<br>공백 G08-1534, G08-1535, G08-1536, G08-1537, G08-1538 |

### PROMPIE-P20 — FAQ

URL/위치: `https://prompie.com/partners/profile/me/faq/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P20-F01 | 문항별 답변 | 문자열 반복 | 미확인 (unknown)<br>서버 필수: 미확인 | 정해진 문항별 15~1,000자; 실제 거부 미시험 | layer=ui_report; kind=length; unit=characters; min=15; max=1000; runtime_enforced=미확인 | R04 POST /api/partners/profile/me/faq/ faq_answer_text, faq_id=4 한 사례(원문 미확보) | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P20-F01](04-evidence.md#field-prompie-p20-f01) · 간접 근거<br>공백 G08-1539, G08-1540, G08-1541 |

### PROMPIE-P21 — 포트폴리오

URL/위치: `https://prompie.com/partners/profile/me/portfolio/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P21-F01 | 영상 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 전체 입력 폼 미확인 | 기록 없음 | 미확인 | unknown | 화면 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P21-F01](04-evidence.md#field-prompie-p21-f01) · 간접 근거<br>공백 G08-1542, G08-1543, G08-1544, G08-1545, G08-1546 |

### PROMPIE-P22 — 링크 및 리뷰

URL/위치: `https://prompie.com/partners/profile/me/link-review/`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P22-F01 | 외부 링크 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 전체 입력 폼 미확인 | 기록 없음 | 미확인 | unknown | 화면 보고<br>서버 수락 검증: 아니오 | [PROMPIE-P22-F01](04-evidence.md#field-prompie-p22-f01) · 간접 근거<br>공백 G08-1547, G08-1548, G08-1549, G08-1550, G08-1551 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| PROMPIE-P15.1#cross_rule:1 | PROMPIE-P15.1 | PROMPIE-P15-F01 상위 카테고리<br>PROMPIE-P15.1-F01 하위 레슨 | 상위 카테고리 선택→하위 목록 조회/체크; 신규 연결 저장 미확인 | PROMPIE-A027 신규 분야 선택/기존 해제 후 저장 | observed_or_reported_partial / 서버 집행 미확인 | [PROMPIE-P15.1#cross_rule:1](04-evidence.md#cross-field-prompie-p15-1-cross-rule-1) · 일부 확인<br>공백 G08-1552 |
| PROMPIE-P17#cross_rule:2 | PROMPIE-P17 | PROMPIE-P17-F10 단계별 제목<br>PROMPIE-P17-F11 단계별 설명 | 단계별 제목/설명 3쌍 관측; 반복/전체 폼 미확인 | PROMPIE-A031 커리큘럼 값 변경·저장 | observed_or_reported_partial / 서버 집행 미확인 | [PROMPIE-P17#cross_rule:2](04-evidence.md#cross-field-prompie-p17-cross-rule-2) · 일부 확인<br>공백 G08-1553 |
| PROMPIE-P19.1#cross_rule:3 | PROMPIE-P19.1 | PROMPIE-P19.1-F01 1회당 수업시간<br>PROMPIE-P19.1-F02 1회당 레슨비용 | 커리큘럼별 시간/가격 복수 행; 환산 표시 이상 및 추가/제거 서버 규칙 미확인 | PROMPIE-A036 시간·금액 입력<br>PROMPIE-A037 저장<br>PROMPIE-A039 가격 행 추가<br>PROMPIE-A040 가격 행 제거 | observed_or_reported_partial / 서버 집행 미확인 | [PROMPIE-P19.1#cross_rule:3](04-evidence.md#cross-field-prompie-p19-1-cross-rule-3) · 직접 근거(일부 속성) · [RAW-013](../SOURCE_INDEX.md#source-raw-013)<br>공백 G08-1554 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
