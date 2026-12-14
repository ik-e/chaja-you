# 탈잉 — 입력 폼 및 제약 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 화면별 입력 폼 범위

폼이 없는 것으로 확정되지 않은 화면은 미관측/미확인으로 둔다. 하위 화면의 공통 폼은 ID를 참조하며 복제하지 않는다.

| 페이지 ID | 화면 | URL·진입 위치 | 폼 상태 | 필드 ID/하위 참조 | 미확인 정보 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| TALING-P01 | 대표 홈 | https://taling.me/ | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P01](04-evidence.md#page-taling-p01) · 일부 확인 |
| TALING-P02 | 로그인 화면 후보 | URL/진입 위치 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 로그인 방식·실제 인증 입력·복귀 및 계정 유형별 제한 미확인. | [TALING-P02](04-evidence.md#page-taling-p02) · 미확보 |
| TALING-P03 | 탈잉 스튜디오 | https://studio.taling.me/talent | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P03](04-evidence.md#page-taling-p03) · 일부 확인 |
| TALING-P04 | 튜터 프로필 | https://studio.taling.me/profile | 일부 필드 정의 | TALING-P04-F01, TALING-P04-F02, TALING-P04-F03, TALING-P04-F04, TALING-P04-F05, TALING-P04-F06<br>하위: TALING-P04.1, TALING-P04.2 | 전체 필드·제약 및 조건별 입력 계약 — 사진·전화 인증·소개 준비는 관측/보고; 각각의 미충족 시 차단 및 사진 세부 규격 미확인. 소셜 링크 정확 위치/저장 미확인. | [TALING-P04](04-evidence.md#page-taling-p04) · 이전 직접 기록(재판독 제한) |
| TALING-P04.1 | 이력 추가 | 부모 TALING-P04 · P04 이력 추가 팝업 | 일부 필드 정의 | TALING-P04.1-F01, TALING-P04.1-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 이력 자체는 권장 표시; 입력 시 텍스트·증빙 요구 보고. 이력 유형별 하위 폼·파일 규격 및 서버 제약 미확인. | [TALING-P04.1](04-evidence.md#page-taling-p04-1) · 일부 확인 |
| TALING-P04.2 | 클래스 장소 추가 | 부모 TALING-P04 · P04 클래스 장소 추가 팝업 | 일부 필드 정의 | TALING-P04.2-F01, TALING-P04.2-F02, TALING-P04.2-F03, TALING-P04.2-F04<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 주소검색/건물명/상세주소 각각 필수 여부와 길이·정확한 선택 흐름 미확인. | [TALING-P04.2](04-evidence.md#page-taling-p04-2) · 일부 확인 |
| TALING-P05 | 내 클래스 | https://studio.taling.me/talent | 하위 폼 참조 | 기록 없음<br>하위: TALING-P05.1, TALING-P05.2 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [TALING-P05](04-evidence.md#page-taling-p05) · 직접 근거(일부 속성) · [RAW-003](../SOURCE_INDEX.md#source-raw-003), [RAW-004](../SOURCE_INDEX.md#source-raw-004) |
| TALING-P05.1 | 클래스 만들기 메뉴 | 부모 TALING-P05 · P05 클래스 만들기 메뉴 | 일부 필드 정의 | TALING-P05.1-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 다른 운영 방식의 하위 입력 규격 미관측; 오프라인에 한정. | [TALING-P05.1](04-evidence.md#page-taling-p05-1) · 직접 근거(일부 속성) · [RAW-003](../SOURCE_INDEX.md#source-raw-003) |
| TALING-P05.2 | 생성 창 | https://studio.taling.me/talent#create-talent-p2p | 일부 필드 정의 | TALING-P05.2-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 화면 10~30자 vs DOM maxlength만; 버튼 회색 표시와 disabled=false 차이; 실제 공란/허용 문자 거부 미확인. | [TALING-P05.2](04-evidence.md#page-taling-p05-2) · 직접 근거(일부 속성) · [RAW-001](../SOURCE_INDEX.md#source-raw-001), [RAW-003](../SOURCE_INDEX.md#source-raw-003), [RAW-004](../SOURCE_INDEX.md#source-raw-004) |
| TALING-P06 | 클래스 편집 | https://studio.taling.me/talent/{talentId} | 하위 폼 참조 | 기록 없음<br>하위: TALING-P06.1, TALING-P06.2, TALING-P06.3, TALING-P06.4, TALING-P06.5, TALING-P06.6, TALING-P06.7 | 전체 필드·제약 및 조건별 입력 계약 — 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | [TALING-P06](04-evidence.md#page-taling-p06) · 이전 직접 기록(재판독 제한) |
| TALING-P06.1 | 기본 정보 | 부모 TALING-P06 · P06 기본 정보 탭 | 일부 필드 정의 | TALING-P06.1-F01, TALING-P06.1-F02, TALING-P06.1-F03, TALING-P06.1-F04, TALING-P06.1-F05<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 상·하위 분류 전체, 썸네일 대표/커버/isAgree 정확 대응·첨부 서버 조건 미확인. | [TALING-P06.1](04-evidence.md#page-taling-p06-1) · 이전 직접 기록(재판독 제한) |
| TALING-P06.2 | 클래스 소개 | 부모 TALING-P06 · P06 클래스 소개 탭 | 일부 필드 정의 | TALING-P06.2-F01, TALING-P06.2-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 상세 소개 HTML 길이·이미지 개수·허용 태그 미확인. | [TALING-P06.2](04-evidence.md#page-taling-p06-2) · 일부 확인 |
| TALING-P06.3 | 회차·커리큘럼 | https://studio.taling.me/talent/{talentId}?tab=p2pCurriculum | 일부 필드 정의 | TALING-P06.3-F01, TALING-P06.3-F02, TALING-P06.3-F03<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 회차 상한·첨부 필수·심사 후 제한의 실제 집행 미확인. | [TALING-P06.3](04-evidence.md#page-taling-p06-3) · 이전 직접 기록(재판독 제한) |
| TALING-P06.4 | 인원·수강료 | https://studio.taling.me/talent/{talentId}?tab=p2pPricing | 일부 필드 정의 | TALING-P06.4-F01, TALING-P06.4-F02, TALING-P06.4-F03<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 그룹 하위 필드·시간당 가격 한도/시간 선택 범위·계산 반올림·서버 제약 미확인. 저장 전 1회 표시/저장 뒤 4회 사례 구분. | [TALING-P06.4](04-evidence.md#page-taling-p06-4) · 직접 근거(일부 속성) · [RAW-012](../SOURCE_INDEX.md#source-raw-012) |
| TALING-P06.5 | 기타 설정 | 부모 TALING-P06 · P06 기타 설정 탭 | 일부 필드 정의 | TALING-P06.5-F01, TALING-P06.5-F02<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 영상 영역 표시 확인, 입력 유형·URL/파일 규격·필수·저장 키 불명; 별도 필드 후보로 유지. | [TALING-P06.5](04-evidence.md#page-taling-p06-5) · 일부 확인 |
| TALING-P06.6 | 공지사항 | 부모 TALING-P06 · P06 공지사항 탭 | 일부 필드 정의 | TALING-P06.6-F01<br>하위: 기록 없음 | 전체 필드·제약 및 조건별 입력 계약 — 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | [TALING-P06.6](04-evidence.md#page-taling-p06-6) · 일부 확인 |
| TALING-P06.7 | 일정·장소 | 부모 TALING-P06 · P06 일정·장소 탭; 오픈 전 잠김 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 오픈 후 탭 활성 안내만; 전체 일정·장소 폼/조건 및 실제 저장 미관측. | [TALING-P06.7](04-evidence.md#page-taling-p06-7) · 이전 직접 기록(재판독 제한) |
| TALING-P06.8 | 저장 안내 | 부모 TALING-P06 · P06 저장 안내 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P06.8](04-evidence.md#page-taling-p06-8) · 일부 확인 |
| TALING-P06.9 | 심사 제출 화면 후보 | 부모 TALING-P06 · P06 제출 버튼만; 실제 제출 화면 미확인 | 폼 존재/규격 미확인 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 심사 제출 버튼/활성 표시만; 제출 화면 및 추가 확인 입력 미관측. | [TALING-P06.9](04-evidence.md#page-taling-p06-9) · 일부 확인 |
| TALING-P06.10 | 클래스 삭제 확인 | 부모 TALING-P06 · P06 삭제 확인 팝업 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P06.10](04-evidence.md#page-taling-p06-10) · 이전 직접 기록(재판독 제한) |
| TALING-P07 | 수강생 미리보기 | 부모 TALING-P06 · P06 미리보기 버튼과 수강생 화면 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P07](04-evidence.md#page-taling-p07) · 일부 확인 |
| TALING-P08 | 공개 클래스 후보 | URL/진입 위치 미확인 | 별도 업무 입력 미관측 (없음 확정 아님) | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | [TALING-P08](04-evidence.md#page-taling-p08) · 미확보 |
| TALING-P09 | 파트너스 지원 설문 후보 | 부모 미확인 · 별도 지원 설문 영상; 재진입 주소 및 필수 선행 여부 미확인 | 별도 범위 미결 | 기록 없음<br>하위: 기록 없음 | 독립 입력 폼 존재/전체 입력 및 제약 — 파트너스 외부 설문(3단 10문항) 별도 범위. 클래스 CRUD 선행 여부 미확정; 핵심 필드에 포함하지 않음. | [TALING-P09](04-evidence.md#page-taling-p09) · 일부 확인 |
| TALING-P04.ADD01 | 튜터 프로필 사진 선택·확인 영역 | 부모 TALING-P04; 별도 URL 미확인 / 부모 후보 TALING-P04 | 하위 폼 참조 | 기록 없음<br>하위: TALING-P04 | 전체 필드·제약 및 조건별 입력 계약 — 상위 P04 튜터 사진 참조; 별도 화면/모달·개별 준비 차단 여부 미확인. 후보 ID 유지. | [TALING-P04.ADD01](04-evidence.md#page-candidate-taling-p04-add01) · 일부 확인 |
| TALING-P04.ADD02 | 튜터 소개 편집·확인 영역 | 부모 TALING-P04; 별도 URL 미확인 / 부모 후보 TALING-P04 | 하위 폼 참조 | 기록 없음<br>하위: TALING-P04 | 전체 필드·제약 및 조건별 입력 계약 — 상위 P04 튜터 소개 참조; 별도 화면/모달·개별 준비 차단 여부 미확인. 후보 ID 유지. | [TALING-P04.ADD02](04-evidence.md#page-candidate-taling-p04-add02) · 일부 확인 |

## 2. 개별 필드 및 제약

필수/선택/조건부는 기존 화면·보고의 문구를 따른다. `identifier_or_payload_report`는 화면 식별자 또는 데이터 키에 대한 기존 기록이며 둘을 동일한 식별자로 간주하지 않는다. 데이터 타입·입력 방식은 기록된 범위에서만 명시한다. UI/DOM/JS/메타 제약은 실제 서버 수락·거부를 증명하지 않는다.

### TALING-P04 — 튜터 프로필

URL/위치: `https://studio.taling.me/profile`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P04-F01 | 튜터 사진 | 이미지 | 선행 조건으로 보고 (reported_preparation_condition)<br>서버 필수: 미확인 | 세부 규격 및 항목별 차단 결과 미확인 | 기록 없음 | 미확인 | unknown | 화면 보고<br>서버 수락 검증: 아니오 | [TALING-P04-F01](04-evidence.md#field-taling-p04-f01) · 간접 근거<br>공백 G08-0591, G08-0592, G08-0593, G08-0594, G08-0595 |
| TALING-P04-F02 | 전화 인증 | 인증 | 선행 조건으로 보고 (reported_preparation_condition)<br>서버 필수: 미확인 | 상세 인증 절차 및 차단 조건 미확인; 완료 표시와 실제 인증 수행 구분 | 기록 없음 | 미확인 | unknown | 화면 보고<br>서버 수락 검증: 아니오 | [TALING-P04-F02](04-evidence.md#field-taling-p04-f02) · 간접 근거<br>공백 G08-0596, G08-0597, G08-0598, G08-0599, G08-0600 |
| TALING-P04-F03 | 튜터 소개 | 문자열 | 선행 조건으로 보고 (reported_preparation_condition)<br>서버 필수: 미확인 | 50~500자 보고 | layer=report; kind=length; unit=characters; min=50; max=500; runtime_enforced=미확인 | intro | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P04-F03](04-evidence.md#field-taling-p04-f03) · 간접 근거<br>공백 G08-0601, G08-0602, G08-0603 |
| TALING-P04-F04 | 인스타그램 주소 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 소셜 미디어 입력칸 보고; 실제 저장, 정확 위치 및 URL 제약 미확인 | 기록 없음 | 미확인 | unknown | R04 상세보고 146행; 프로필 상위 매핑 잠정<br>서버 수락 검증: 아니오 | [TALING-P04-F04](04-evidence.md#field-taling-p04-f04) · 일부 확인<br>공백 G08-0604, G08-0605, G08-0606, G08-0607, G08-0608, G08-0609 |
| TALING-P04-F05 | 유튜브 주소 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 소셜 미디어 입력칸 보고; 실제 저장, 정확 위치 및 URL 제약 미확인 | 기록 없음 | 미확인 | unknown | R04 상세보고 146행; 프로필 상위 매핑 잠정<br>서버 수락 검증: 아니오 | [TALING-P04-F05](04-evidence.md#field-taling-p04-f05) · 일부 확인<br>공백 G08-0610, G08-0611, G08-0612, G08-0613, G08-0614, G08-0615 |
| TALING-P04-F06 | 블로그 주소 | URL | 미확인 (unknown)<br>서버 필수: 미확인 | 소셜 미디어 입력칸 보고; 실제 저장, 정확 위치 및 URL 제약 미확인 | 기록 없음 | 미확인 | unknown | R04 상세보고 146행; 프로필 상위 매핑 잠정<br>서버 수락 검증: 아니오 | [TALING-P04-F06](04-evidence.md#field-taling-p04-f06) · 일부 확인<br>공백 G08-0616, G08-0617, G08-0618, G08-0619, G08-0620, G08-0621 |

### TALING-P04.1 — 이력 추가

URL/위치: `부모 TALING-P04 · P04 이력 추가 팝업`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P04.1-F01 | 증빙 파일 | 파일 | 필수 안내 (required_in_record)<br>서버 필수: 미확인 | 심사 5~7일 안내; 최대 10MB 화면 재판독; 전체 형식 미확인; 이력 자체는 권장 | layer=r03_prior_screenshot_review; kind=file_size; max=10; unit=MB; scope=displayed_limit; runtime_enforced=미확인 | 미확인 | unknown | R04 보고/R03 STEP05 화면 재판독<br>서버 수락 검증: 아니오 | [TALING-P04.1-F01](04-evidence.md#field-taling-p04-1-f01) · 간접 근거<br>공백 G08-0622, G08-0623, G08-0624, G08-0625 |
| TALING-P04.1-F02 | 이력 텍스트 | 문자열 | 팝업 내부 필수 보고 (required_in_record)<br>서버 필수: 미확인 | 텍스트 및 증빙 파일 모두 필수라는 R04 기록; 길이·전체 이력 유형·저장 결과 미확인; 이력 자체는 권장 | 기록 없음 | 미확인 | unknown | R04 상세보고 146행; R03 STEP05 31행<br>서버 수락 검증: 아니오 | [TALING-P04.1-F02](04-evidence.md#field-taling-p04-1-f02) · 일부 확인<br>공백 G08-0626, G08-0627, G08-0628, G08-0629, G08-0630 |

### TALING-P04.2 — 클래스 장소 추가

URL/위치: `부모 TALING-P04 · P04 클래스 장소 추가 팝업`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P04.2-F01 | 우편번호 | 주소 검색 | 미확인 (unknown)<br>서버 필수: 미확인 | 검색 선택 | 기록 없음 | zipcode | reported_not_runtime_verified | 저장 보고<br>서버 수락 검증: 아니오 | [TALING-P04.2-F01](04-evidence.md#field-taling-p04-2-f01) · 간접 근거<br>공백 G08-0631, G08-0632, G08-0633 |
| TALING-P04.2-F02 | 주소 | 문자열/검색 결과 | 미확인 (unknown)<br>서버 필수: 미확인 | 주소 검색 | 기록 없음 | address | reported_not_runtime_verified | 저장 보고<br>서버 수락 검증: 아니오 | [TALING-P04.2-F02](04-evidence.md#field-taling-p04-2-f02) · 간접 근거<br>공백 G08-0634, G08-0635, G08-0636 |
| TALING-P04.2-F03 | 건물명 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 입력 방식 미확인 | 기록 없음 | buildingName | reported_not_runtime_verified | 저장 보고<br>서버 수락 검증: 아니오 | [TALING-P04.2-F03](04-evidence.md#field-taling-p04-2-f03) · 간접 근거<br>공백 G08-0637, G08-0638, G08-0639, G08-0640 |
| TALING-P04.2-F04 | 상세주소 | 문자열 | 미확인 (unknown)<br>서버 필수: 미확인 | 상세 입력 | 기록 없음 | detailAddress | reported_not_runtime_verified | 저장 보고<br>서버 수락 검증: 아니오 | [TALING-P04.2-F04](04-evidence.md#field-taling-p04-2-f04) · 간접 근거<br>공백 G08-0641, G08-0642, G08-0643 |

### TALING-P05.1 — 클래스 만들기 메뉴

URL/위치: `부모 TALING-P05 · P05 클래스 만들기 메뉴`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P05.1-F01 | 운영 방식 | 단일 선택 | 필수 (required_in_record)<br>서버 필수: 미확인 | 멤버십·오프라인·VOD·전자책; JS subscription/p2p/vod/ebook 보고; 오프라인 이외 폼 미확인 | layer=dom_report; kind=choices; values=멤버십, 오프라인, VOD, 전자책; reported_list_complete=예; runtime_enforced=미확인 | 미확인 | unknown | DOM/JS 보고<br>서버 수락 검증: 아니오 | [TALING-P05.1-F01](04-evidence.md#field-taling-p05-1-f01) · 직접 근거(일부 속성) · [RAW-003](../SOURCE_INDEX.md#source-raw-003)<br>공백 G08-0644, G08-0645, G08-0646, G08-0647 |

### TALING-P05.2 — 생성 창

URL/위치: `https://studio.taling.me/talent#create-talent-p2p`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P05.2-F01 | 클래스명 | 문자열 | 화면 필수 표시; DOM required 없음 (required_in_record)<br>서버 필수: 미확인 | 10~30자 안내; 한글/알파벳/숫자/쉼표/마침표/대시/공백; DOM maxlength=30, minlength·required·pattern 없음; 괄호 제거 보고 | layer=ui; kind=length; unit=characters; min=10; max=30; runtime_enforced=미확인<br>layer=dom; kind=length; unit=characters; max=30; runtime_enforced=미확인<br>layer=dom; kind=dom_attributes; required_attribute=아니오; minlength_attribute=미확인; pattern_attribute=미확인; runtime_enforced=미확인 | DOM input[type=text][name=title]; POST /studio/talent title(별도 R04 저장 보고) | reported_not_runtime_verified | DOM 추출/R04 저장 보고<br>서버 수락 검증: 아니오 | [TALING-P05.2-F01](04-evidence.md#field-taling-p05-2-f01) · 직접 근거(일부 속성) · [RAW-001](../SOURCE_INDEX.md#source-raw-001), [RAW-004](../SOURCE_INDEX.md#source-raw-004)<br>공백 G08-0648, G08-0649 |

### TALING-P06.1 — 기본 정보

URL/위치: `부모 TALING-P06 · P06 기본 정보 탭`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.1-F01 | 상위 카테고리 | 선택 | 필수 (required_in_record)<br>서버 필수: 미확인 | 취미·문화 관측; 전체 선택지 미확인 | 기록 없음 | PATCH /studio/talent/{id}/common mainCategory | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.1-F01](04-evidence.md#field-taling-p06-1-f01) · 간접 근거<br>공백 G08-0650, G08-0651, G08-0652 |
| TALING-P06.1-F02 | 하위 카테고리 | 선택 | 필수 (required_in_record)<br>서버 필수: 미확인 | 보컬·작곡작사·악기 관측; 상위 종속; 전체 선택지 미확인 | 기록 없음 | PATCH /studio/talent/{id}/common subCategory | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.1-F02](04-evidence.md#field-taling-p06-1-f02) · 간접 근거<br>공백 G08-0653, G08-0654, G08-0655 |
| TALING-P06.1-F03 | 클래스명 | 문자열 | 필수 (required_in_record)<br>서버 필수: 미확인 | 10~30자; 생성 창 제한 안내 참조(편집 DOM 동일성 미확인) | layer=ui_report_edit_mapping_not_confirmed; kind=length; unit=characters; min=10; max=30; runtime_enforced=미확인 | PATCH /studio/talent/{id}/common title | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.1-F03](04-evidence.md#field-taling-p06-1-f03) · 간접 근거<br>공백 G08-0656, G08-0657, G08-0658 |
| TALING-P06.1-F04 | 클래스 썸네일 | 이미지 배열 | 필수 (required_in_record)<br>서버 필수: 미확인 | 1~10장, 대표 이미지 필수; 파일당 10MB, jpg/jpeg/png, 권장 1280×720; 금지 이미지 안내 | layer=ui; kind=count; unit=images; min=1; max=10; runtime_enforced=미확인<br>layer=ui; kind=file_size; max=10; unit=MB; scope=per_file; runtime_enforced=미확인<br>layer=ui; kind=file_formats; values=jpg, jpeg, png; runtime_enforced=미확인<br>layer=ui; kind=recommended_dimensions; width_px=1280; height_px=720; runtime_enforced=미확인 | POST /studio/talent/{id}/media/image multipart thumbnail/covers/isAgree; 각 대응 재확인 | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.1-F04](04-evidence.md#field-taling-p06-1-f04) · 간접 근거<br>공백 G08-0659, G08-0660, G08-0661 |
| TALING-P06.1-F05 | 클래스 대상 | 문자열 | 필수 (required_in_record)<br>서버 필수: 미확인 | 50~500자; R05 Elements minlength=50, maxlength=500 보고; R04 12/10 최소 원본 미보존 | layer=dom_report; kind=length; unit=characters; min=50; max=500; runtime_enforced=미확인 | p2pTalentInfo.target | reported_not_runtime_verified | DOM 발췌/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.1-F05](04-evidence.md#field-taling-p06-1-f05) · 간접 근거<br>공백 G08-0662, G08-0663, G08-0664 |

### TALING-P06.2 — 클래스 소개

URL/위치: `부모 TALING-P06 · P06 클래스 소개 탭`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.2-F01 | 클래스 요약 | 문자열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 최대 200자 | layer=ui; kind=length; unit=characters; max=200; runtime_enforced=미확인 | p2pTalentInfo.content | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.2-F01](04-evidence.md#field-taling-p06-2-f01) · 간접 근거<br>공백 G08-0665, G08-0666 |
| TALING-P06.2-F02 | 상세 소개 | 서식 HTML | 필수 (required_in_record)<br>서버 필수: 미확인 | 글·이미지 배치; 상세 한도 미확인 | 기록 없음 | p2pTalentInfo.introduction | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.2-F02](04-evidence.md#field-taling-p06-2-f02) · 간접 근거<br>공백 G08-0667, G08-0668, G08-0669 |

### TALING-P06.3 — 회차·커리큘럼

URL/위치: `https://studio.taling.me/talent/{talentId}?tab=p2pCurriculum`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.3-F01 | 회차 | 정수 | 필수 (required_in_record)<br>서버 필수: 미확인 | 회 단위; 범위 미확인; 회차 수만큼 설명칸 생성 | 기록 없음 | p2pTalentInfo.totalSession | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.3-F01](04-evidence.md#field-taling-p06-3-f01) · 간접 근거<br>공백 G08-0670, G08-0671, G08-0672 |
| TALING-P06.3-F02 | 회차별 설명 | 문자열(반복) | 필수 (required_in_record)<br>서버 필수: 미확인 | 50~500자; 회차 수만큼 | layer=ui; kind=length; unit=characters; min=50; max=500; runtime_enforced=미확인 | p2pTalentInfo.curriculum[].description | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.3-F02](04-evidence.md#field-taling-p06-3-f02) · 간접 근거<br>공백 G08-0673, G08-0674 |
| TALING-P06.3-F03 | 회차별 파일/썸네일 | 파일(반복) | 미확인 (unknown)<br>서버 필수: 미확인 | 최대 10MB 안내; 형식·필수 미확인 | layer=ui; kind=file_size; max=10; unit=MB; scope=displayed_limit; runtime_enforced=미확인 | p2pTalentInfo.curriculum[].thumbnail | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.3-F03](04-evidence.md#field-taling-p06-3-f03) · 간접 근거<br>공백 G08-0675, G08-0676, G08-0677, G08-0678 |

### TALING-P06.4 — 인원·수강료

URL/위치: `https://studio.taling.me/talent/{talentId}?tab=p2pPricing`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.4-F01 | 참여인원 | 단일 선택 | 필수 (required_in_record)<br>서버 필수: 미확인 | 1:1/그룹; 1:1 값 2(R04 보고); 그룹 하위 필드 미확인 | layer=ui; kind=choices; values=1:1, 그룹; reported_list_complete=예; runtime_enforced=미확인 | p2pTalentInfo.groupAvailable | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.4-F01](04-evidence.md#field-taling-p06-4-f01) · 직접 근거(일부 속성) · [RAW-012](../SOURCE_INDEX.md#source-raw-012)<br>공백 G08-0679, G08-0680, G08-0681 |
| TALING-P06.4-F02 | 1회당 클래스 시간 | 숫자 | 필수 (required_in_record)<br>서버 필수: 미확인 | 시간 단위; 범위 미확인 | 기록 없음 | p2pTalentInfo.classTimePerSession | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.4-F02](04-evidence.md#field-taling-p06-4-f02) · 직접 근거(일부 속성) · [RAW-012](../SOURCE_INDEX.md#source-raw-012)<br>공백 G08-0682, G08-0683, G08-0684 |
| TALING-P06.4-F03 | 시간당 가격 | 숫자 | 필수 (required_in_record)<br>서버 필수: 미확인 | 원; 최소 5,000원 안내 보고(원본 미보존); 실제 거부 미확인 | layer=report_original_not_retained; kind=numeric_range; unit=KRW; min=5000; runtime_enforced=미확인 | p2pTalentInfo.price.price | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.4-F03](04-evidence.md#field-taling-p06-4-f03) · 직접 근거(일부 속성) · [RAW-012](../SOURCE_INDEX.md#source-raw-012)<br>공백 G08-0685, G08-0686, G08-0687 |

### TALING-P06.5 — 기타 설정

URL/위치: `부모 TALING-P06 · P06 기타 설정 탭`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.5-F01 | 승인 메시지 | 문자열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 최대 500자 | layer=ui; kind=length; unit=characters; max=500; runtime_enforced=미확인 | p2pTalentInfo.message | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.5-F01](04-evidence.md#field-taling-p06-5-f01) · 간접 근거<br>공백 G08-0688, G08-0689 |
| TALING-P06.5-F02 | 태그 | 문자열 배열 | 선택 (optional_in_record)<br>서버 필수: 미확인 | 최대 10개 | layer=ui; kind=count; unit=items; max=10; runtime_enforced=미확인 | tag[] | reported_not_runtime_verified | 화면/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.5-F02](04-evidence.md#field-taling-p06-5-f02) · 간접 근거<br>공백 G08-0690, G08-0691 |

### TALING-P06.6 — 공지사항

URL/위치: `부모 TALING-P06 · P06 공지사항 탭`

| 필드 ID | 명칭·의미 | 형식/타입(기록) | 필수·선택·조건 | 허용값/범위/규격 | 구조화 제약(기존 층위) | 화면 식별 정보/데이터 키 보고 | 식별 확인 상태 | 근거 층위/서버 수락 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TALING-P06.6-F01 | 공지사항 | 문자열 | 선택(화면 표시) (optional_in_record)<br>서버 필수: 미확인 | 1000자 카운터 | layer=ui; kind=length; unit=characters; max=1000; runtime_enforced=미확인 | p2pTalentInfo.regionContent | reported_not_runtime_verified | 화면 재판독/저장 보고<br>서버 수락 검증: 아니오 | [TALING-P06.6-F01](04-evidence.md#field-taling-p06-6-f01) · 간접 근거<br>공백 G08-0692, G08-0693 |

## 3. 복합 제약 및 적용 행동

복합 제약의 기존 REF06 식별자(`page_id#cross_rule:n`)를 보존한다. 관련 필드·동작은 기존 규칙 문구와 동일 화면/관련 화면의 정의를 대조해 연결한 탐색용 참조이며, 새로운 관측 사실이나 완전한 규칙을 의미하지 않는다. 필드가 아직 정의되지 않은 경우 ID를 새로 만들지 않는다.

| 복합 제약 ID | 화면 | 관련 필드(참조) | 조건·효과(기존 문구) | 적용 행동(참조) | 검증 범위 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| TALING-P05.2#cross_rule:1 | TALING-P05.2 | TALING-P05.2-F01 클래스명 | 화면 10~30자와 DOM maxlength=30, required/minlength 없음; 버튼 회색과 disabled=false 별개 | TALING-A019 클래스명 입력 후 클래스 만들기 | observed_or_reported_partial / 서버 집행 미확인 | [TALING-P05.2#cross_rule:1](04-evidence.md#cross-field-taling-p05-2-cross-rule-1) · 직접 근거(일부 속성) · [RAW-001](../SOURCE_INDEX.md#source-raw-001), [RAW-004](../SOURCE_INDEX.md#source-raw-004)<br>공백 G08-0694 |
| TALING-P06.1#cross_rule:2 | TALING-P06.1 | TALING-P06.1-F01 상위 카테고리<br>TALING-P06.1-F02 하위 카테고리 | 상위 카테고리에 따라 하위 선택 목록 | TALING-A022 카테고리·명칭·썸네일·대상 입력 | observed_or_reported_partial / 서버 집행 미확인 | [TALING-P06.1#cross_rule:2](04-evidence.md#cross-field-taling-p06-1-cross-rule-2) · 일부 확인<br>공백 G08-0695 |
| TALING-P06.3#cross_rule:3 | TALING-P06.3 | TALING-P06.3-F01 회차<br>TALING-P06.3-F02 회차별 설명<br>TALING-P06.3-F03 회차별 파일/썸네일 | 회차 수에 따라 설명칸 생성; 심사 후 회차 변경 불가 안내, 실제 집행 미확인 | TALING-A026 회차 입력 및 설명/파일 입력 | observed_or_reported_partial / 서버 집행 미확인 | [TALING-P06.3#cross_rule:3](04-evidence.md#cross-field-taling-p06-3-cross-rule-3) · 일부 확인<br>공백 G08-0696 |
| TALING-P06.4#cross_rule:4 | TALING-P06.4 | TALING-P06.3-F01 회차<br>TALING-P06.4-F02 1회당 클래스 시간<br>TALING-P06.4-F03 시간당 가격 | 시간당 가격×회당 시간×총 횟수=총 수강료 표시; 저장 전 1회/45,000원과 저장 뒤 4회/180,000원은 저장 단계 구분 | TALING-A029 인원·회당 시간·시간당 가격 입력 | observed_or_reported_partial / 서버 집행 미확인 | [TALING-P06.4#cross_rule:4](04-evidence.md#cross-field-taling-p06-4-cross-rule-4) · 직접 근거(일부 속성) · [RAW-012](../SOURCE_INDEX.md#source-raw-012)<br>공백 G08-0697 |
| TALING-P06.7#cross_rule:5 | TALING-P06.7 | 필드 ID 미정/상태 조건 | 클래스 오픈 이후 일정·장소 탭 사용 가능 안내; 실제 폼 미확인 | TALING-A035 일정·장소 입력 및 저장 | observed_or_reported_partial / 서버 집행 미확인 | [TALING-P06.7#cross_rule:5](04-evidence.md#cross-field-taling-p06-7-cross-rule-5) · 일부 확인<br>공백 G08-0698 |

## 4. 검증 유의사항

- 입력 폼의 전체 필드 및 대표 분기 완전성은 확정되지 않았다.
- 필수 표시와 DOM required, JS 검사와 서버 집행, 실제 업로드/저장 결과를 구별한다.
- REF07의 원문 문구 차이는 별도 근거 문서에 기록한다. 문구 차이 자체를 오류나 신규 조사 필요로 판정하지 않는다.
